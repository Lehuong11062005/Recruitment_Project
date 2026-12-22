from datetime import datetime
from typing import Optional, List, Dict, Any
from beanie import Document, PydanticObjectId
from pydantic import BaseModel, Field


class MatchingWeights(BaseModel):
    skill_weight: float = 0.50
    semantic_weight: float = 0.35
    experience_weight: float = 0.15


class JobPosting(Document):
    company_id: PydanticObjectId          # FK tham chiếu companies
    recruiter_id: PydanticObjectId        # FK tham chiếu users (Người tạo tin)
    title: str
    description: str
    required_skills: List[PydanticObjectId] = []  # FK tham chiếu skills_taxonomy
    level: Optional[str] = "MID"                  # "JUNIOR", "MID", "SENIOR"
    experience_required: int = 0
    salary: Optional[Dict[str, Any]] = None       # {"min": 1000, "max": 2000, "currency": "VND"}
    location: Optional[str] = None
    matching_weights: Optional[MatchingWeights] = Field(default_factory=MatchingWeights)
    job_embedding_vector: Optional[List[float]] = None
    embedding_model: Optional[str] = "paraphrase-multilingual-MiniLM-L12-v2"
    views_count: int = 0
    applications_count: int = 0
    hiring_quantity: int = Field(default=1, ge=1)         # Số lượng cần tuyển (đủ sẽ tự đóng tin)
    hired_count: int = Field(default=0, ge=0)             # Số ứng viên đã trúng tuyển (HIRED)
    max_applications: Optional[int] = Field(default=None, ge=1)  # Giới hạn CV nộp vào (None = không giới hạn)
    status: str = "OPEN"                          # "OPEN", "CLOSED", "HIDDEN"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = None

    class Settings:
        name = "job_postings"
        indexes = [
            [("title", "text"), ("description", "text")],
            [("company_id", 1), ("deleted_at", 1)],
            [("recruiter_id", 1)],
        ]
