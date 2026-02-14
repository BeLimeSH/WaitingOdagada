from fastapi import APIRouter, Request, Depends, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from database import get_db
import models

router = APIRouter(tags=["Web Views"])
templates = Jinja2Templates(directory="templates")

# 1. 홈 화면 (index.html)
@router.get("/", response_class=HTMLResponse)
def read_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# 2. 대기 관리 화면 (waiting.html)
@router.get("/waiting-page", response_class=HTMLResponse)
def read_waiting_page(request: Request, db: Session = Depends(get_db)):
    guests = db.query(models.WaitingEntity).filter(models.WaitingEntity.is_canceled == False).all()
    return templates.TemplateResponse("waiting.html", {"request": request, "guests": guests})

# 3. 등록 후 리다이렉트 경로 수정
@router.post("/waiting/web")
def register_waiting_web(
    name: str = Form(...), 
    phone: str = Form(...), 
    party_size: int = Form(...), 
    db: Session = Depends(get_db)
):
    # (등록 로직 생략...)
    
    # 등록 후 메인(/)이 아니라 대기 페이지(/waiting-page)로 리다이렉트!
    return RedirectResponse(url="/waiting-page", status_code=303)
