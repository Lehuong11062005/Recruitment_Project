from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse
import httpx

from app.config import settings
from app.core.security import verify_token

router = APIRouter()

@router.api_route(
    "/api/v1/ai/{path:path}",
    methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    dependencies=[Depends(verify_token)],
    include_in_schema=False,
)
async def proxy_ai(path: str, request: Request):
    url = f"{settings.AI_URL.rstrip('/')}/api/v1/ai/{path.lstrip('/')}"
    # 1. BẮT BUỘC: await để lấy dữ liệu bytes thật
    body = await request.body()

    # 2. Loại bỏ header host và accept-encoding của trình duyệt để tránh lệch cổng
    # và tránh proxy cloud nén br/zstd mà httpx không giải nén được
    headers = dict(request.headers)
    headers.pop("host", None)
    headers.pop("accept-encoding", None)
    headers["accept-encoding"] = "identity"

    # 3. Chuyển tiếp toàn bộ method, query params và body
    try:
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=request.method,
                url=url,
                headers=headers,
                params=request.query_params,
                content=body,
                timeout=60.0,
            )
    except httpx.RequestError:
        return JSONResponse(
            status_code=502,
            content={"detail": "AI Service hiện không phản hồi."},
        )

    # 4. Trả nguyên status code, content và headers về cho client/frontend
    return Response(
        content=response.content,
        status_code=response.status_code,
        media_type=response.headers.get("content-type"),
    )