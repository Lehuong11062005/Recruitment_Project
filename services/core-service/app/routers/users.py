import re
import unicodedata

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse

from app.core.deps import get_current_candidate
from app.models.user import User
from app.schemas.user import CVUploadResponse, ProfileResponse, ProfileUpdate
from app.services import cv_service, profile_service
from app.services.cv_utils import CVError

router = APIRouter()


def _build_profile_pdf_filename(full_name: str | None) -> str:
    text = (full_name or "").replace("đ", "d").replace("Đ", "D")
    ascii_name = "".join(
        ch for ch in unicodedata.normalize("NFD", text) if unicodedata.category(ch) != "Mn"
    )
    slug = re.sub(r"[^A-Za-z0-9]+", "_", ascii_name).strip("_")
    return f"Ho_So_{slug or 'Ung_Vien'}.pdf"


@router.get("/me/profile", response_model=ProfileResponse, summary="Xem hồ sơ cá nhân (UC-C2)")
async def get_my_profile(user: User = Depends(get_current_candidate)):
    return profile_service.to_profile_response(user)


@router.get(
    "/me/profile/export-pdf",
    response_class=Response,
    responses={200: {"content": {"application/pdf": {}}}},
    summary="Xuất hồ sơ ứng viên thành PDF",
)
async def export_my_profile(user: User = Depends(get_current_candidate)):
    pdf = await profile_service.export_profile_pdf(user)
    filename = _build_profile_pdf_filename(user.full_name)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "private, no-store",
        },
    )


@router.put("/me/profile", response_model=ProfileResponse,
            summary="Cập nhật hồ sơ cá nhân - chỉ gửi trường cần đổi (UC-C2)")
async def update_my_profile(data: ProfileUpdate, user: User = Depends(get_current_candidate)):
    user = await profile_service.update_profile(user, data)
    return profile_service.to_profile_response(user)


@router.delete("/me/profile", response_model=ProfileResponse,
               summary="Xóa trắng nội dung hồ sơ (UC-C2)")
async def reset_my_profile(user: User = Depends(get_current_candidate)):
    user = await profile_service.reset_profile(user)
    return profile_service.to_profile_response(user)


@router.get("/me/cv", response_class=FileResponse,
            summary="Xem trước file CV PDF hiện tại trong hồ sơ (UC-C3)")
async def get_my_cv(user: User = Depends(get_current_candidate)):
    try:
        path = await cv_service.resolve_my_cv_file_path(user)
    except CVError as e:
        raise HTTPException(e.status_code, e.message)
    return FileResponse(
        path,
        media_type="application/pdf",
        content_disposition_type="inline",
        filename="cv_ung_vien.pdf",
        headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "private, no-store"},
    )


@router.post("/me/cv", response_model=CVUploadResponse,
             summary="Upload CV PDF, thay CV cũ nếu có; AI gợi ý kỹ năng (UC-C3)")
async def upload_my_cv(file: UploadFile = File(...), user: User = Depends(get_current_candidate)):
    try:
        return await cv_service.upload_cv(user, file)
    except CVError as e:
        raise HTTPException(e.status_code, e.message)
