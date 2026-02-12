from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime
from database import Base
from typing import Optional

class Guest(BaseModel):
    name: str
    phone: str
    party_size: int
    privacy_agreement: bool = True # 등록할 때도 기본값 True

class WaitingResponse(BaseModel):
    message: str
    wait_num: int   # 대기번호
    pre_wait: int   # 내 앞에 대기하고 있는 팀의 수

# DB 테이블과 1:1 매핑되는 클래스
class WaitingEntity(Base):
    __tablename__ = "waiting_list"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    phone = Column(String)
    party_size = Column(Integer)
    wait_num = Column(Integer)
    is_entered = Column(Boolean, default=False)  # 기본값은 '미입장'
    is_canceled = Column(Boolean, default=False)  # <-- 논리 삭제를 위한 필드 추가!
    created_at = Column(DateTime, default=datetime.now)
    privacy_agreement = Column(Boolean, default=True) # 개인정보 동의 여부 추가 (기본값 True)

# 자바의 UpdateDTO 역할
class GuestUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None        # 추가
    party_size: Optional[int] = None
    is_entered: Optional[bool] = None
    is_canceled: Optional[bool] = None # 추가
    privacy_agreement: Optional[bool] = None # 수정 가능하게 추가