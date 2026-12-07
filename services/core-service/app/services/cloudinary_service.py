"""Upload media/files lên Cloudinary qua Signed REST API (không cần thêm thư viện ngoài).

Nếu chưa cấu hình CLOUDINARY_* hoặc gặp lỗi mạng/API, hàm trả về None để hệ thống
tự động fallback lưu file cục bộ trong thư mục uploads/.
"""
import asyncio
import hashlib
import logging
import time
from pathlib import Path
from typing import Dict, Optional

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


def is_cloudinary_configured() -> bool:
    return bool(
        settings.CLOUDINARY_CLOUD_NAME
        and settings.CLOUDINARY_API_KEY
        and settings.CLOUDINARY_API_SECRET
    )


def _sign_params(params: Dict[str, str], api_secret: str) -> str:
    serialized = "&".join(f"{k}={params[k]}" for k in sorted(params) if params[k] != "")
    return hashlib.sha1(f"{serialized}{api_secret}".encode("utf-8")).hexdigest()


async def upload_bytes(
    data: bytes,
    filename: str,
    content_type: str,
    subfolder: str,
    resource_type: str = "auto",
    public_id: Optional[str] = None,
) -> Optional[str]:
    """Upload bytes lên Cloudinary; trả về secure_url hoặc None nếu cần fallback local."""
    if not is_cloudinary_configured():
        return None

    clean_sub = subfolder.strip("/")
    folder = f"{settings.CLOUDINARY_FOLDER}/{clean_sub}" if clean_sub else settings.CLOUDINARY_FOLDER
    timestamp = str(int(time.time()))

    sign_payload: Dict[str, str] = {
        "folder": folder,
        "timestamp": timestamp,
    }
    if public_id:
        sign_payload["public_id"] = public_id

    signature = _sign_params(sign_payload, settings.CLOUDINARY_API_SECRET)
    url = f"https://api.cloudinary.com/v1_1/{settings.CLOUDINARY_CLOUD_NAME}/{resource_type}/upload"

    form_data = {
        **sign_payload,
        "api_key": settings.CLOUDINARY_API_KEY,
        "signature": signature,
    }

    try:
        async with httpx.AsyncClient(timeout=settings.CLOUDINARY_TIMEOUT_SECONDS) as client:
            resp = await client.post(
                url,
                data=form_data,
                files={"file": (filename, data, content_type)},
            )
        resp.raise_for_status()
        payload = resp.json()
        secure_url = payload.get("secure_url")
        if isinstance(secure_url, str) and secure_url.startswith("https://"):
            return secure_url
        logger.warning("Cloudinary response missing secure_url: %s", payload)
        return None
    except (httpx.HTTPError, ValueError) as exc:
        logger.warning("Cloudinary upload failed (%s), falling back to local storage: %s", subfolder, exc)
        return None


async def download_url_to_path(url: str, target_path: Path) -> bool:
    """Tải file từ URL (vd Cloudinary) về đường dẫn cục bộ nếu bản local chưa tồn tại."""
    if not url or not url.startswith(("https://", "http://")):
        return False
    try:
        async with httpx.AsyncClient(timeout=settings.CLOUDINARY_TIMEOUT_SECONDS, follow_redirects=True) as client:
            resp = await client.get(url)
        resp.raise_for_status()
        content = resp.content
        if not content:
            return False

        def _write() -> None:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_bytes(content)

        await asyncio.to_thread(_write)
        return True
    except (httpx.HTTPError, OSError) as exc:
        logger.warning("Failed to fetch remote file (%s): %s", url, exc)
        return False
