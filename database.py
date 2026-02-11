from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. DB 파일 경로 설정 (현재 폴더에 odagada.db 파일이 생김)
SQLALCHEMY_DATABASE_URL = "sqlite:///./odagada.db"

# 2. 엔진 생성
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# 3. 세션 팩토리 (DB 연결 통로)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Entity들이 상속받을 기본 클래스
Base = declarative_base()