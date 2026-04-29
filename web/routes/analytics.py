"""分析路由"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from web.services.analytics_service import AnalyticsService
from web.utils.decorators import login_required, get_current_user

router = APIRouter()
templates = Jinja2Templates(directory="web/templates")

@router.get("/analytics")
@login_required
async def analytics_page(request: Request):
    current_user = get_current_user(request)

    stats = AnalyticsService.get_basic_stats()
    keywords = AnalyticsService.get_keyword_analysis()
    sentiment = AnalyticsService.get_sentiment_analysis()
    trend = AnalyticsService.get_time_trend()

    return templates.TemplateResponse("analytics.html", {
        "request": request,
        "current_user": current_user,
        "stats": stats,
        "keywords": keywords,
        "sentiment": sentiment,
        "trend": trend
    })
