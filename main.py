from fastapi import FastAPI
# static 파일 연결
from fastapi.staticfiles import StaticFiles
# 라우터 등록
from routers import waiting, web
import database

app = FastAPI()

# static 폴더 연결 (자바의 ResourceHandler 설정과 비슷해)
app.mount("/static", StaticFiles(directory="static"), name="static")

# 서버 시작 시 테이블 생성
database.create_tables()

# 라우터 등록
app.include_router(waiting.router)
app.include_router(web.router)