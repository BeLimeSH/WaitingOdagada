from fastapi import FastAPI, Depends
from manager import wm  # manager 파일의 wm 인스턴스를 가져옴
#DB 연결하면서 추가하는 import
from sqlalchemy.orm import Session
import models
from database import engine, SessionLocal

# 서버 시작 시 테이블 자동 생성 (자바의 ddl-auto: create 같은 기능)
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# DB 세션 의존성 주입 함수
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/waiting", response_model=models.WaitingResponse)
def register_waiting(guest: models.Guest, db: Session = Depends(get_db) ):
    wait_num, pre_wait = wm.add_guest(guest)

    return {
        "message": "접수 완료",
        "wait_num": wait_num,
        "pre_wait": pre_wait
    }

@app.get("/waiting/all")
def get_all():
    return {"waiting_list": wm.get_all()}