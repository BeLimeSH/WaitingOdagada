from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "오다가다 웨이팅 서버가 시작되었습니다!"}

@app.get("/items/{item_id}")
def read_item(item_id: int):
    return {"item_id": item_id, "status": "available"}