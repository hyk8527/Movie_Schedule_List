from datetime import datetime, timedelta
import json
import time
import requests

URL = "https://www.lottecinema.co.kr/LCWS/Ticketing/TicketingData.aspx"

LOTTE_BRANCHES = {
    "롯데시네마 광명아울렛": "1|2|3025",
    "롯데시네마 부천(신중동역)": "1|2|3011",
}

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    "Origin": "https://www.lottecinema.co.kr",
    "Referer": "https://www.lottecinema.co.kr/NLCHS/Cinema/Detail?divisionCode=1&detailDivisionCode=2&cinemaID=3025",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
}


def fetch_lotte_day(cinema_id: str, yyyy_mm_dd: str) -> dict:
    payload_obj = {
        "MethodName": "GetPlaySequence",
        "channelType": "HO",
        "osType": "W",
        "osVersion": HEADERS["User-Agent"],
        "playDate": yyyy_mm_dd,
        "cinemaID": cinema_id,
        "representationMovieCode": "",
    }
    # multipart/form-data로 paramList 필드 전송
    files = {
        "paramList": (None, json.dumps(payload_obj, ensure_ascii=False)),
    }
    res = requests.post(URL, headers=HEADERS, files=files, timeout=15)
    res.raise_for_status()
    return res.json()


def main():
    today = datetime.now()
    results = {}

    for i in range(7):
        day_str = (today + timedelta(days=i)).strftime("%Y-%m-%d")
        results[day_str] = {}
        for branch_name, cinema_id in LOTTE_BRANCHES.items():
            print(f"[{day_str}] {branch_name}({cinema_id}) 수집 중...")
            try:
                results[day_str][cinema_id] = fetch_lotte_day(cinema_id, day_str)
            except Exception as e:
                print(f"  오류 발생 ({branch_name}): {e}")
                results[day_str][cinema_id] = {}
            time.sleep(0.4)

    with open("lotte_schedule.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("완료! lotte_schedule.json 파일이 생성되었습니다.")


if __name__ == "__main__":
    main()