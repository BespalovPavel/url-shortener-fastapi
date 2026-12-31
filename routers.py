from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Body, status, HTTPException
from dependencies import ShortURLServiceDep
from fastapi.responses import FileResponse, RedirectResponse
from core.exceptions import NoLongUrlFoundError, SlugAlreadyExistsError
from schemas import ShortenURLRequest


router = APIRouter(prefix="", tags=["api"])

INDEX_FILE = Path(__file__).parent / "static" / "index.html"

@router.get("/", include_in_schema=False)
async def index():
    return FileResponse(INDEX_FILE)

@router.post("/short_url")
async def generate_slug(
    payload: ShortenURLRequest,
    service: ShortURLServiceDep,
):
    new_slug = await service.generate_short_url(str(payload.long_url))
    return {"data": new_slug}
    
@router.get("/{slug}")
async def redirect_to_url(
    slug: str,
    service: ShortURLServiceDep,
):
    long_url = await service.get_url_by_slug(slug) 
    return RedirectResponse(url=long_url, status_code=status.HTTP_302_FOUND)