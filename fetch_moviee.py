from datetime import datetime, timedelta
import json
import time
import requests

URL = "https://moviee.co.kr/api/TicketApi/GetPlayTimeList"

# 필요하면 다른 영화관(tId)도 추가할 수 있습니다.
MOVIEE_BRANCHES = {
    "영화공간주안": "122",
}

HEADERS = {
    "accept": "application/json, text/javascript, */*; q=0.01",
    "accept-language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    "content-type": "application/json; charset=UTF-8",
    "referer": "https://moviee.co.kr/Theater/Index?thsynid=122",
    "user-agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "x-requested-with": "XMLHttpRequest",
}


def fetch_moviee_day(t_id: str, yyyy_mm_dd: str):
    params = {
        "tId": t_id,
        "mId": "",
        "playDt": yyyy_mm_dd,
        "ntId": "",
        "gId": "",
    }
    res = requests.get(URL, params=params, headers=HEADERS, timeout=15)
    res.raise_for_status()
    return res.json()


def main():
    today = datetime.now()
    results = {}

    for i in range(7):
        day_str = (today + timedelta(days=i)).strftime("%Y-%m-%d")
        results[day_str] = {}
        for branch_name, t_id in MOVIEE_BRANCHES.items():
            print(f"[{day_str}] {branch_name}(tId={t_id}) 수집 중...")
            try:
                results[day_str][t_id] = fetch_moviee_day(t_id, day_str)
            except Exception as e:
                print(f"  오류 발생 ({branch_name}): {e}")
                results[day_str][t_id] = {}
            time.sleep(0.4)

    with open("moviee_schedule.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("완료! moviee_schedule.json 파일이 생성되었습니다.")


if __name__ == "__main__":
    main()