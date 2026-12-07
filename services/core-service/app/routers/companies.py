import asyncio
import uuid
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status

from app.core.config import settings
from app.core.deps import get_current_recruiter
from app.core.storage import LOGO_DIR, UPLOAD_URL_PREFIX
from app.models.user import User
from app.schemas.company import CompanyCreateSchema, CompanyResponseSchema, CompanyUpdateSchema
from app.services import cloudinary_service
from app.services.company_service import CompanyService
from app.services.cv_service import read_limited
from app.services.cv_utils import CVError

router = APIRouter()

ALLOWED_LOGO_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


def _is_valid_image_bytes(data: bytes) -> bool:
    if len(data) < 12:
        return False
    return (
        data.startswith(b"\x89PNG\r\n\x1a\n")
        or data.startswith(b"\xff\xd8\xff")
        or (data.startswith(b"RIFF") and data[8:12] == b"WEBP")
        or data.startswith((b"GIF87a", b"GIF89a"))
    )


@router.post(
    "/logo",
    summary="Upload logo doanh nghiệp (Cloudinary, tự động fallback lưu cục bộ)",
)
async def upload_company_logo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_recruiter),
):
    filename = file.filename or ""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_LOGO_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Chỉ hỗ trợ ảnh logo định dạng PNG, JPG, JPEG, WEBP hoặc GIF.",
        )

    max_bytes = settings.LOGO_MAX_SIZE_MB * 1024 * 1024
    try:
        data = await read_limited(file, max_bytes)
    except CVError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)

    if not _is_valid_image_bytes(data):
        raise HTTPException(status_code=400, detail="File tải lên không phải ảnh hợp lệ.")

    file_id = uuid.uuid4().hex
    stored_name = f"{file_id}{ext}"
    content_type = ALLOWED_LOGO_TYPES[ext]

    cloud_url = await cloudinary_service.upload_bytes(
        data=data,
        filename=stored_name,
        content_type=content_type,
        subfolder=f"logos/{current_user.id}",
        resource_type="image",
        public_id=file_id,
    )
    if cloud_url:
        return {
            "logo_url": cloud_url,
            "storage": "cloudinary",
            "filename": filename,
            "size": len(data),
        }

    # Fallback lưu cục bộ
    def _write() -> None:
        LOGO_DIR.mkdir(parents=True, exist_ok=True)
        (LOGO_DIR / stored_name).write_bytes(data)

    await asyncio.to_thread(_write)
    return {
        "logo_url": f"{UPLOAD_URL_PREFIX}/logos/{stored_name}",
        "storage": "local",
        "filename": filename,
        "size": len(data),
    }


@router.post(
    "",
    response_model=CompanyResponseSchema,
    status_code=status.HTTP_201_CREATED,
    responses={
        401: {"description": "Chưa đăng nhập hoặc token hết hạn"},
        403: {"description": "Không phải tài khoản RECRUITER"},
        409: {"description": "Tên doanh nghiệp đã tồn tại"},
    },
)
async def create_company(
    data: CompanyCreateSchema,
    current_user: User = Depends(get_current_recruiter),
):
    return await CompanyService.create_company(data, current_user)


@router.get("", response_model=List[CompanyResponseSchema])
async def list_companies(skip: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100)):
    return await CompanyService.get_all_companies(skip=skip, limit=limit)


@router.get("/{company_id}", response_model=CompanyResponseSchema)
async def get_company(company_id: str):
    return await CompanyService.get_company_by_id(company_id)


@router.put(
    "/{company_id}",
    response_model=CompanyResponseSchema,
    responses={
        401: {"description": "Chưa đăng nhập"},
        403: {"description": "Không có quyền sở hữu công ty này"},
        409: {"description": "Tên doanh nghiệp bị trùng"},
    },
)
async def update_company(
    company_id: str,
    data: CompanyUpdateSchema,
    current_user: User = Depends(get_current_recruiter),
):
    return await CompanyService.update_company(company_id, data, current_user)
