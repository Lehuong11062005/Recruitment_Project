"""Thư mục lưu file upload (CV, logo công ty, tệp chat) và mount các thư mục công khai."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import settings

UPLOAD_ROOT: Path = settings.UPLOAD_DIR
CV_DIR: Path = UPLOAD_ROOT / "cvs"
LOGO_DIR: Path = UPLOAD_ROOT / "logos"
CHAT_DIR: Path = UPLOAD_ROOT / "chat"
UPLOAD_URL_PREFIX = "/uploads"


def ensure_upload_dirs() -> None:
    CV_DIR.mkdir(parents=True, exist_ok=True)
    LOGO_DIR.mkdir(parents=True, exist_ok=True)
    CHAT_DIR.mkdir(parents=True, exist_ok=True)


def mount_public_uploads(app: FastAPI) -> None:
    """Chỉ mount /uploads/logos và /uploads/chat; giữ /uploads/cvs riêng tư qua API có phân quyền."""
    ensure_upload_dirs()
    app.mount(f"{UPLOAD_URL_PREFIX}/logos", StaticFiles(directory=LOGO_DIR), name="upload_logos")
    app.mount(f"{UPLOAD_URL_PREFIX}/chat", StaticFiles(directory=CHAT_DIR), name="upload_chat")


def mount_uploads(app: FastAPI) -> None:
    """Giữ tương thích ngược nếu có nơi gọi mount_uploads."""
    mount_public_uploads(app)
