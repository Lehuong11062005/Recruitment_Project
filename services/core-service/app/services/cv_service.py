"""UC-C3: lưu file CV PDF của ứng viên và nhờ AI Service gợi ý kỹ năng."""
import asyncio
import logging
import math
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import httpx
from fastapi import UploadFile

from app.core.config import settings
from app.core.storage import CV_DIR, UPLOAD_URL_PREFIX
from app.models.skill import SkillsTaxonomy
from app.models.user import CandidateProfile, User
from app.schemas.user import CVExtraction, CVUploadResponse, SuggestedSkill
from app.services import cloudinary_service
from app.services.cv_utils import (
    CVError,
    match_skill_names,
    parse_ai_skill_names,
    validate_pdf,
)

AI_PARSE_PATH = "/api/v1/ai/parse-cv"   # API AI Service cần cung cấp (UC-AI1)
_CHUNK = 1024 * 1024
logger = logging.getLogger(__name__)


async def read_limited(file: UploadFile, max_bytes: int) -> bytes:
    """Đọc từng khúc 1 MB, dừng ngay khi vượt giới hạn để không nạp file khổng lồ vào RAM."""
    buf = bytearray()
    while True:
        chunk = await file.read(_CHUNK)
        if not chunk:
            break
        buf.extend(chunk)
        if len(buf) > max_bytes:
            raise CVError(413, f"File quá lớn, tối đa {max_bytes // (1024 * 1024)} MB")
    return bytes(buf)


def _url_to_path(user_id, cv_url: Optional[str]) -> Optional[Path]:
    """Đổi cv_url (local /uploads/cvs/... hoặc Cloudinary https://...) thành đường dẫn cache cục bộ."""
    if not cv_url:
        return None
    prefix = f"{UPLOAD_URL_PREFIX}/cvs/{user_id}/"
    if cv_url.startswith(prefix):
        rel = cv_url[len(prefix):]
    elif cv_url.startswith(("https://", "http://")):
        rel = cv_url.split("?", 1)[0].rsplit("/", 1)[-1]
        if not rel or "/" in rel or "\\" in rel:
            return None
        if not rel.lower().endswith(".pdf"):
            rel = f"{rel}.pdf"
    else:
        return None
    user_root = (CV_DIR / str(user_id)).resolve()
    path = (user_root / rel).resolve()
    if user_root not in path.parents:
        return None
    return path


async def ensure_local_cv_path(user_id, cv_url: Optional[str]) -> Optional[Path]:
    """Lấy đường dẫn file CV cục bộ; nếu chưa có trên đĩa nhưng cv_url là link cloud thì tải về cache."""
    path = _url_to_path(user_id, cv_url)
    if path is None:
        return None
    if path.is_file():
        return path
    if cv_url and cv_url.startswith(("https://", "http://")):
        ok = await cloudinary_service.download_url_to_path(cv_url, path)
        if ok and path.is_file():
            return path
    return None


def get_my_cv_file_path(user: User) -> Path:
    """Trả về đường dẫn file PDF CV hiện tại trong hồ sơ ứng viên."""
    cv_url = user.profile.cv_url if user.profile else None
    path = _url_to_path(user.id, cv_url)
    if path is None or not path.is_file():
        raise CVError(404, "Không tìm thấy file CV trong hồ sơ")
    return path


async def resolve_my_cv_file_path(user: User) -> Path:
    """Phiên bản async của get_my_cv_file_path, có hỗ trợ tải từ Cloudinary nếu bản local chưa tồn tại."""
    cv_url = user.profile.cv_url if user.profile else None
    path = await ensure_local_cv_path(user.id, cv_url)
    if path is None or not path.is_file():
        raise CVError(404, "Không tìm thấy file CV trong hồ sơ")
    return path


async def _extract_with_ai(user: User, filename: str, data: bytes) -> CVExtraction:
    """Gọi AI Service; lỗi AI không làm hỏng việc upload CV."""
    if not settings.AI_URL:
        return CVExtraction(status="FAILED", message="Chưa cấu hình AI_URL nên chưa thể phân tích CV")
    url = settings.AI_URL.rstrip("/") + AI_PARSE_PATH
    try:
        async with httpx.AsyncClient(timeout=settings.AI_TIMEOUT_SECONDS) as client:
            resp = await client.post(url, files={"file": (filename, data, "application/pdf")})
        resp.raise_for_status()
        payload = resp.json()
        if not isinstance(payload, dict):
            raise ValueError("AI response is not a JSON object")
        if not isinstance(payload.get("parsed_text"), str):
            raise ValueError("AI response has no valid parsed_text")
        names = parse_ai_skill_names(payload)
        raw_embedding = payload.get("embedding_vector")
        if (
            not isinstance(raw_embedding, list)
            or any(
                not isinstance(value, (int, float)) or not math.isfinite(value)
                for value in raw_embedding
            )
        ):
            raise ValueError("AI response has no valid embedding_vector")
    except (httpx.HTTPError, ValueError) as exc:
        logger.warning("CV AI extraction failed (%s): %s", url, exc)
        return CVExtraction(status="FAILED", message="Không phân tích được CV lúc này, bạn có thể nhập kỹ năng thủ công")

    skills = await SkillsTaxonomy.find_all().to_list()
    matched = match_skill_names(
        names, [{"id": s.id, "name": s.name, "aliases": s.aliases} for s in skills]
    )
    if user.profile is not None:
        user.profile.candidate_embedding = [float(value) for value in raw_embedding]
        user.updated_at = datetime.utcnow()
        await user.update({"$set": {
            "profile.candidate_embedding": user.profile.candidate_embedding,
            "updated_at": user.updated_at,
        }})
    return CVExtraction(
        status="DONE",
        suggested_skills=[SuggestedSkill(id=m["id"], name=m["name"]) for m in matched],
    )


async def upload_cv(user: User, file: UploadFile) -> CVUploadResponse:
    filename = file.filename or ""
    data = await read_limited(file, settings.CV_MAX_SIZE_MB * 1024 * 1024)
    validate_pdf(filename, data, settings.CV_MAX_SIZE_MB * 1024 * 1024)

    # 1. Lưu bản local (vừa làm cache preview/AI, vừa làm fallback khi offline)
    user_dir = CV_DIR / str(user.id)
    new_name = f"{uuid.uuid4().hex}.pdf"
    new_path = user_dir / new_name

    def _write() -> None:
        user_dir.mkdir(parents=True, exist_ok=True)
        new_path.write_bytes(data)

    await asyncio.to_thread(_write)

    # 1b. Đẩy lên Cloudinary nếu đã cấu hình; lỗi hoặc offline thì dùng URL local
    cloud_url = await cloudinary_service.upload_bytes(
        data=data,
        filename=new_name,
        content_type="application/pdf",
        subfolder=f"cvs/{user.id}",
        resource_type="raw",
        public_id=new_name,
    )

    # 2. Cập nhật users.profile.cv_url; hỏng DB thì xóa file vừa lưu để khỏi mồ côi
    if user.profile is None:
        user.profile = CandidateProfile()
    old_path = _url_to_path(user.id, user.profile.cv_url)
    new_url = cloud_url or f"{UPLOAD_URL_PREFIX}/cvs/{user.id}/{new_name}"
    user.profile.cv_url = new_url
    user.updated_at = datetime.utcnow()
    try:
        await user.update({"$set": {
            "profile": user.profile.model_dump(), "updated_at": user.updated_at,
        }})
    except Exception:
        new_path.unlink(missing_ok=True)
        raise

    # 3. Xóa CV cũ (nếu có), rồi nhờ AI gợi ý kỹ năng
    if old_path is not None:
        old_path.unlink(missing_ok=True)
    extraction = await _extract_with_ai(user, filename, data)

    return CVUploadResponse(cv_url=new_url, filename=filename, size=len(data), extraction=extraction)
