from datetime import datetime, timedelta
import json
import time
import requests

URL = "https://www.megabox.co.kr/on/oh/ohc/Brch/schedulePage.do"

MEGA_BRANCHES = {
    "광명AK플라자": "0029",
    "부천스타필드시티": "4221",
}

HEADERS = {
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    "Content-Type": "application/json; charset=UTF-8",
    "Origin": "https://www.megabox.co.kr",
    "Referer": "https://www.megabox.co.kr/theater/time?brchNo=0029",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "X-Requested-With": "XMLHttpRequest",
}


def create_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(HEADERS)
    try:
        session.get("https://www.megabox.co.kr/theater/time?brchNo=0029", timeout=15)
    except Exception:
        pass
    return session


def fetch_mega_day(session: requests.Session, brch_no: str, brch_nm: str, yyyymmdd: str) -> dict:
    payload = {
        "masterType": "brch",
        "brchNo": brch_no,
        "brchNm": brch_nm,
        "firstAt": "N",
        "playDe": yyyymmdd,
        "brchNo1": brch_no,
        "crtDe": yyyymmdd,
    }
    res = session.post(URL, json=payload, timeout=15)
    res.raise_for_status()
    return res.json()


def main():
    today = datetime.now()
    session = create_session()
    results = {}

    for i in range(7):
        day_str = (today + timedelta(days=i)).strftime("%Y%m%d")
        results[day_str] = {}
        for brch_nm, brch_no in MEGA_BRANCHES.items():
            print(f"[{day_str}] 메가박스 {brch_nm}({brch_no}) 수집 중...")
            try:
                results[day_str][brch_no] = fetch_mega_day(session, brch_no, brch_nm, day_str)
            except Exception as e:
                print(f"  오류 발생 ({brch_nm}): {e}")
                results[day_str][brch_no] = {}
            time.sleep(0.5)

    with open("mega_schedule.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("완료! mega_schedule.json 파일이 생성되었습니다.")


if __name__ == "__main__":
    main()
