"""Dashboard路由"""
from fastapi import APIRouter, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from web.services.scraper_service import ScraperService
from web.utils.decorators import login_required, get_current_user
from core.link_parser import LinkParser

router = APIRouter()
templates = Jinja2Templates(directory="web/templates")

@router.get("/dashboard")
@login_required
async def dashboard(request: Request):
    current_user = get_current_user(request)
    tasks = ScraperService.get_all_tasks()[:50]  # 最近50个任务

    # 解析显示用
    task_list = []
    for t in tasks:
        task_list.append({
            "id": t.id,
            "asin": t.asin,
            "original_url": t.original_url,
            "status": t.status.value,
            "review_count": t.review_count,
            "error": t.error,
            "created_at": t.created_at,
            "completed_at": t.completed_at
        })

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "current_user": current_user,
        "tasks": task_list
    })

@router.post("/dashboard/submit")
@login_required
async def submit_links(request: Request, urls: str = Form(...)):
    lines = [l.strip() for l in urls.strip().splitlines() if l.strip()]

    results = []
    for line in lines:
        parsed = LinkParser.parse(line)
        if parsed:
            task = ScraperService.add_task(parsed.original)
            results.append({"url": line, "asin": parsed.asin, "success": True})
        else:
            results.append({"url": line, "asin": "", "success": False, "error": "无法解析链接"})

    # 启动执行器
    ScraperService.start_executor()

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "current_user": get_current_user(request),
        "tasks": [ScraperService.get_all_tasks()[:50]],
        "submit_results": results
    })