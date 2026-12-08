import re
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from pymongo.errors import DuplicateKeyError

from app.core.deps import get_current_user
from app.models.skill import SkillsTaxonomy
from app.models.user import User
from app.schemas.user import SkillResponse

router = APIRouter()


class SkillCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    category: Optional[str] = Field(default="Other", max_length=60)


@router.post(
    "",
    response_model=SkillResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Thêm kỹ năng mới vào skills_taxonomy (trả về bản ghi cũ nếu đã tồn tại)",
)
async def create_skill(
    body: SkillCreateRequest,
    _user: User = Depends(get_current_user),
):
    clean_name = re.sub(r"\s+", " ", body.name.strip())
    if not clean_name:
        raise HTTPException(status_code=422, detail="Tên kỹ năng không được để trống.")
    clean_category = (body.category or "Other").strip() or "Other"

    existing = await SkillsTaxonomy.find_one(
        {"name": {"$regex": f"^{re.escape(clean_name)}$", "$options": "i"}}
    )
    if existing is not None:
        return SkillResponse(id=existing.id, name=existing.name, category=existing.category)

    skill = SkillsTaxonomy(name=clean_name, category=clean_category)
    try:
        await skill.insert()
    except DuplicateKeyError:
        existing = await SkillsTaxonomy.find_one(
            {"name": {"$regex": f"^{re.escape(clean_name)}$", "$options": "i"}}
        )
        if existing is not None:
            return SkillResponse(id=existing.id, name=existing.name, category=existing.category)
        raise HTTPException(status_code=409, detail="Kỹ năng này đã tồn tại.")

    return SkillResponse(id=skill.id, name=skill.name, category=skill.category)


@router.get("", response_model=List[SkillResponse],
            summary="Danh sách kỹ năng chuẩn (skills_taxonomy) cho bộ chọn tag ở Frontend")
async def list_skills(
    q: Optional[str] = Query(default=None, description="Lọc theo tên (không phân biệt hoa thường)"),
    category: Optional[str] = Query(default=None, description="Lọc theo nhóm: Frontend, Backend, AI..."),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=50, ge=1, le=200),
    skip: Optional[int] = Query(default=None, ge=0, deprecated=True),
):
    flt: dict = {}
    if q:
        flt["name"] = {"$regex": re.escape(q), "$options": "i"}
    if category:
        flt["category"] = category
    offset = skip if skip is not None else (page - 1) * limit
    skills = await SkillsTaxonomy.find(flt).sort("name").skip(offset).limit(limit).to_list()
    return [SkillResponse(id=s.id, name=s.name, category=s.category) for s in skills]


@router.get("/categories", response_model=List[str], summary="Các nhóm kỹ năng để làm tab/bộ lọc")
async def list_categories():
    categories = await SkillsTaxonomy.get_motor_collection().aggregate(
        [
            {"$match": {"category": {"$nin": [None, ""]}}},
            {"$group": {"_id": "$category"}},
            {"$sort": {"_id": 1}},
        ]
    ).to_list(length=None)
    return [item["_id"] for item in categories]
