from datetime import datetime

class WaitingManager:
    def __init__(self):
        self.waiting_db = []    # 자바의 List<Map> 혹은 List<Entity> 역할
        self.waiting_counter = 0
        self.last_reset_date = datetime.now().date()

    def check_reset(self):
        current_date = datetime.now().date()
        if current_date > self.last_reset_date:
            self.waiting_db.clear()
            self.waiting_counter = 0
            self.last_reset_date = current_date

    def add_guest(self, guest_data):
        # 1. 날짜가 바뀌었는지 먼저 확인하고 초기화
        self.check_reset()

        # 2. 고유 번호(wait_num) 발행
        self.waiting_counter += 1
        current_wait_num = self.waiting_counter
        
        # 3. Pydantic 객체를 파이썬 딕셔너리(Map)로 변환 후 번호 삽입
        new_entry = guest_data.dict()   # guest_data.dict()는 {name: "...", phone: "..."} 형태임
        new_entry["wait_num"] = current_wait_num

        # 4. 리스트(DB 대용) 맨 뒤에 추가
        self.waiting_db.append(new_entry)
        
        # 5. 내 앞에 몇 팀 있는지 계산 (현재 전체 수 - 1)
        current_pre_wait = len(self.waiting_db) - 1

        # 6. API에서 쓸 정보를 튜플(Tuple)로 반환
        return current_wait_num, current_pre_wait
    
    def get_guest_by_num(self, wait_num: int):
    # 리스트를 돌면서 번호가 일치하는 손님 찾기 (자바의 Stream/Filter 같은 느낌)
        for guest in self.waiting_db:
            if guest["wait_num"] == wait_num:
                return guest
        return None

    def get_all(self):
        return self.waiting_db

# 인스턴스를 하나 생성해서 공유해 사용함 (싱글톤처럼)
wm = WaitingManager()