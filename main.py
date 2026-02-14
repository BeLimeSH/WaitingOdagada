from fastapi import FastAPI, Depends, HTTPException, Request, Form, Path
from manager import wm  # manager 파일의 wm 인스턴스를 가져옴
import models
#DB 연결하면서 추가하는 import
from sqlalchemy.orm import Session
from database import engine, SessionLocal
#프론트엔드 추가
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
# static 파일 연결
from fastapi.staticfiles import StaticFiles

# 서버 시작 시 테이블 자동 생성 (자바의 ddl-auto: create 같은 기능)
models.Base.metadata.create_all(bind=engine)

# 템플릿 엔진 설정
templates = Jinja2Templates(directory="templates")

app = FastAPI()

# DB 세션 의존성 주입 함수
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# static 폴더 연결 (자바의 ResourceHandler 설정과 비슷해)
app.mount("/static", StaticFiles(directory="static"), name="static")


# 1. 홈 화면 (index.html)
@app.get("/", response_class=HTMLResponse)
def read_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# 2. 대기 관리 화면 (waiting.html)
@app.get("/waiting-page", response_class=HTMLResponse)
def read_waiting_page(request: Request, db: Session = Depends(get_db)):
    guests = db.query(models.WaitingEntity).filter(models.WaitingEntity.is_canceled == False).all()
    return templates.TemplateResponse("waiting.html", {"request": request, "guests": guests})

# 3. 등록 후 리다이렉트 경로 수정
@app.post("/waiting/web")
def register_waiting_web(
    name: str = Form(...), 
    phone: str = Form(...), 
    party_size: int = Form(...), 
    db: Session = Depends(get_db)
):
    # (등록 로직 생략...)
    
    # 등록 후 메인(/)이 아니라 대기 페이지(/waiting-page)로 리다이렉트!
    return RedirectResponse(url="/waiting-page", status_code=303)


# [CREATE] 대기 등록
@app.post("/waiting", response_model=models.WaitingResponse)
def register_waiting(guest: models.Guest, db: Session = Depends(get_db) ):
    # 1. 오늘 총 몇 팀이 왔는지 계산해서 다음 대기 번호 부여
    total_today = db.query(models.WaitingEntity).count()
    new_wait_num = total_today + 1
    
    # 2. 내 앞에 대기 중인 팀 수 계산 (단순화해서 전체 카운트로)
    #pre_wait = db.query(models.WaitingEntity).count()
    # 수정 후: 아직 입장하지 않은(is_entered=False) 손님만 카운트!
    pre_wait = db.query(models.WaitingEntity).filter(models.WaitingEntity.is_entered == False).count()

    # 3. DB 엔티티 객체 생성
    db_guest = models.WaitingEntity(
        name=guest.name,
        phone=guest.phone,
        party_size=guest.party_size,
        wait_num=new_wait_num,
        privacy_agreement=guest.privacy_agreement # 추가!
    )

    # 4. DB에 저장 (Commit)
    db.add(db_guest)
    db.commit()
    db.refresh(db_guest) # 저장 후 자동 생성된 ID 등을 다시 읽어옴

    return {
        "message": "DB에 안전하게 저장되었습니다!",
        "wait_num": db_guest.wait_num,
        "pre_wait": pre_wait
    }

# [READ] 전체 명단 조회
@app.get("/waiting/all")
def get_all_waiting(db: Session = Depends(get_db)):

    # filter 조건을 추가해서 취소되지 않은(is_canceled == False) 사람만 가져오기
    all_guests = db.query(models.WaitingEntity).filter(
        models.WaitingEntity.is_canceled == False
    ).all()
    
    return {"waiting_list": all_guests}

# [READ] 취소된 명단만 조회
@app.get("/waiting/canceled")
def get_canceled_waiting(db: Session = Depends(get_db)):
    # is_canceled가 True인 데이터만 필터링
    canceled_guests = db.query(models.WaitingEntity).filter(
        models.WaitingEntity.is_canceled == True
    ).all()
    
    return {"canceled_list": canceled_guests}

# [UPDATE] DTO를 사용한 정보 수정 및 입장 처리
@app.patch("/waiting/{wait_num}", response_model=models.WaitingResponse)
def update_guest(
    wait_num: int, 
    update_data: models.GuestUpdate, # 여기서 DTO를 받음
    db: Session = Depends(get_db)
):
    # 1. 대상 찾기
    guest = db.query(models.WaitingEntity).filter(
        models.WaitingEntity.wait_num == wait_num
    ).first()

    if not guest:
        raise HTTPException(status_code=404, detail="손님을 찾을 수 없습니다.")

    # 2. DTO에서 들어온 값만 골라서 엔티티에 덮어쓰기 (자바의 ModelMapper 역할)
    # update_data.dict(exclude_unset=True)는 실제로 클라이언트가 보낸 값만 추출해줘.
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(guest, key, value) # guest.name = value 같은 동작을 동적으로 수행

    # 3. 저장 및 반영
    db.commit()
    db.refresh(guest)

    # 응답 규격에 맞춰 리턴
    return {
        "message": "정보 수정 완료",
        "wait_num": guest.wait_num,
        "pre_wait": db.query(models.WaitingEntity).filter(
            models.WaitingEntity.is_entered == False,
            models.WaitingEntity.id < guest.id # 나보다 먼저 온 사람만
        ).count()
    }

# [UPDATE] 입장 완료 처리 전용 API
@app.patch("/waiting/enter/{wait_num}")
def enter_guest(
    wait_num: int, 
    db: Session = Depends(get_db)
):
    # 1. 취소되지 않았고, 아직 입장하지 않은 손님 중 번호가 일치하는 대상 찾기
    guest = db.query(models.WaitingEntity).filter(
        models.WaitingEntity.wait_num == wait_num,
        models.WaitingEntity.is_canceled == False,
        models.WaitingEntity.is_entered == False
    ).first()

    # 2. 예외 처리 (자바의 throw new IllegalStateException 느낌)
    if not guest:
        raise HTTPException(
            status_code=404, 
            detail="입장 처리 가능한 대기 번호가 아닙니다."
        )

    # 3. 입장 상태로 변경
    guest.is_entered = True
    
    db.commit()
    db.refresh(guest)

    return {"message": f"{guest.name}님의 입장 처리가 완료되었습니다."}

# [DELETE] 대기 취소 (논리 삭제 버전)
@app.delete("/waiting/{wait_num}")
def cancel_waiting(
    wait_num: int, 
    db: Session = Depends(get_db)
):
    # 1. 취소되지 않았고, 입장하지 않은 손님 찾기
    guest = db.query(models.WaitingEntity).filter(
        models.WaitingEntity.wait_num == wait_num,
        models.WaitingEntity.is_canceled == False
    ).first()

    if not guest:
        raise HTTPException(status_code=404, detail="취소 가능한 대기 내역이 없습니다.")

    # 2. 물리 삭제 대신 상태값 변경 (Update와 동일)
    guest.is_canceled = True
    
    db.commit()
    db.refresh(guest)

    return {"message": f"{guest.name}님의 대기가 정상적으로 취소되었습니다."}

# [UPDATE] 취소된 대기 복구
@app.patch("/waiting/restore/{wait_num}")
def restore_waiting(
    wait_num: int, 
    db: Session = Depends(get_db)
):
    # 1. 취소된 데이터 중에서 해당 번호 찾기
    guest = db.query(models.WaitingEntity).filter(
        models.WaitingEntity.wait_num == wait_num,
        models.WaitingEntity.is_canceled == True
    ).first()

    if not guest:
        raise HTTPException(status_code=404, detail="복구할 수 있는 취소 내역이 없습니다.")

    # 2. 상태 되돌리기
    guest.is_canceled = False
    
    db.commit()
    db.refresh(guest)

    return {"message": f"{guest.name}님의 대기가 다시 활성화되었습니다."}

# [DELETE] 모든 대기 데이터 일괄 삭제 (영업 종료용)
@app.delete("/waiting/clear-all")
def clear_all_data(db: Session = Depends(get_db)):
    try:
        # 1. 테이블의 모든 행 삭제 (DELETE FROM waiting_list)
        num_deleted = db.query(models.WaitingEntity).delete()
        
        # 2. 커밋
        db.commit()
        
        return {"message": f"영업 종료 처리 완료. 총 {num_deleted}건의 데이터가 완전히 삭제되었습니다."}
    except Exception as e:
        db.rollback() # 에러 나면 롤백하는 센스!
        raise HTTPException(status_code=500, detail="일괄 삭제 중 오류가 발생했습니다.")

