"""评论列表路由"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fastapi import APIRouter, Request, Query
from fastapi.templating import Jinja2Templates

from database.store import DatabaseStore
from utils.decorators import login_required, get_current_user

router = APIRouter()
templates = Jinja2Templates(directory="web/templates")

@router.get("/reviews")
@login_required
async def reviews_page(
    request: Request,
    asin: str = Query(None),
    min_rating: int = Query(None, ge=1, le=5),
    max_rating: int = Query(None, ge=1, le=5),
    page: int = Query(1, ge=1)
):
    current_user = get_current_user(request)
    db = DatabaseStore()

    # 获取评论
    all_reviews = db.get_all_reviews()

    # 筛选
    if asin:
        all_reviews = [r for r in all_reviews if r.asin == asin]
    if min_rating:
        all_reviews = [r for r in all_reviews if r.rating >= min_rating]
    if max_rating:
        all_reviews = [r for r in all_reviews if r.rating <= max_rating]

    # 分页
    page_size = 20
    total = len(all_reviews)
    start = (page - 1) * page_size
    end = start + page_size
    reviews = all_reviews[start:end]

    # 获取所有ASIN列表（用于筛选）
    asins = list(set(r.asin for r in db.get_all_reviews()))

    db.close()

    return templates.TemplateResponse("reviews.html", {
        "request": request,
        "current_user": current_user,
        "reviews": reviews,
        "asins": asins,
        "filters": {
            "asin": asin,
            "min_rating": min_rating,
            "max_rating": max_rating
        },
        "pagination": {
            "page": page,
            "total": total,
            "pages": (total + page_size - 1) // page_size
        }
    })