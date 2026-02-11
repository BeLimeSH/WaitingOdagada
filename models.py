from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from database import Base

class Guest(BaseModel):
    name: str
    phone: str
    party_size: int

class WaitingResponse(BaseModel):
    message: str
    wait_num: int   # 대기번호
    pre_wait: int   # 내 앞에 대기하고 있는 팀의 수

# DB 테이블과 1:1 매핑되는 클래스
class WaitingEntity(Base):
    __tablename__ = "waiting_list"

    id = Column(Integer, primary_key=True, index=True) # 자동 증가 ID
    name = Column(String)
    phone = Column(String)
    party_size = Column(Integer)
    wait_num = Column(Integer)
    created_at = Column(DateTime, default=datetime.now)