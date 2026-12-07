from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.database import init_db
from app.core.storage import mount_public_uploads
from app.routers import (
    admin,
    ai_analysis,
    applications,
    auth,
    chat,
    companies,
    jobs,
    notifications,
    skills,
    users,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(
    title="Recruitment Platform - Core Service",
    description="Backend xử lý nghiệp vụ chính và cơ sở dữ liệu MongoDB",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users / Profile"])
app.include_router(skills.router, prefix="/api/v1/skills", tags=["Skills"])
app.include_router(jobs.router, prefix="/api/v1/jobs", tags=["Jobs"])
app.include_router(applications.router, prefix="/api/v1/applications", tags=["Applications"])
app.include_router(companies.router, prefix="/api/v1/companies", tags=["Company Profile"])
app.include_router(ai_analysis.router, prefix="/api/v1/ai-analysis", tags=["AI Analysis"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["Notifications"])
app.include_router(chat.router, prefix="/api/v1/conversations", tags=["Chat"])
app.include_router(chat.ws_router, tags=["Chat WebSocket"])  # ws://localhost:8001/ws/chat/{conversation_id}?token={jwt}
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])

# Chỉ mount /uploads/logos và /uploads/chat; CV vẫn riêng tư qua GET /api/v1/applications/{id}/cv
mount_public_uploads(app)

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "healthy", "service": "core-service"}
