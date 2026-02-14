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

# DB 세션 의존성 주입 함수
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    import models  # 순환 참조 방지를 위해 함수 안에서 임포트!
    Base.metadata.create_all(bind=engine)