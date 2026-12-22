from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse
import httpx

from app.config import settings

router = APIRouter()


@router.api_route(
    "/{path:path}",
    methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    include_in_schema=False,
)
async def proxy_core(path: str, request: Request):
    # Tao URL dich tu CORE_URL va duong dan request.
    url = f"{settings.CORE_URL.rstrip('/')}/{path.lstrip('/')}"

    # Doc request body.
    body = await request.body()

    # Khong chuyen header Host va Accept-Encoding cua trinh duyet sang Core Service
    # de tranh proxy cloud (Render/Cloudflare) nen br/zstd ma httpx khong giai nen.
    headers = dict(request.headers)
    headers.pop("host", None)
    headers.pop("accept-encoding", None)
    headers["accept-encoding"] = "identity"

    # Chuyen tiep request, bao gom query params.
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
            content={"detail": "Core Service hiện không phản hồi."},
        )
    # Preserve file download and cache directives from Core.
    response_headers = {
        name: response.headers[name]
        for name in ("content-disposition", "cache-control")
        if name in response.headers
    }
    return Response(
        content=response.content,
        status_code=response.status_code,
        media_type=response.headers.get("content-type"),
        headers=response_headers,
    )
