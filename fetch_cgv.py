from datetime import datetime, timedelta
import json
import time
import requests

URL = "https://cgv.co.kr/api/v1/booking/searchMovScnInfo"

CGV_BRANCHES = {
    "CGV 소풍": "0143",
    "CGV 부천": "0015",
    "CGV 광명역": "0348",
}

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    "Origin": "https://cgv.co.kr",
    "Referer": "https://cgv.co.kr/cnm/cgvChart/showTime",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
}


def create_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(HEADERS)
    try:
        session.get("https://cgv.co.kr/cnm/cgvChart/showTime", timeout=15)
    except Exception:
        pass
    return session


def fetch_cgv_day(session: requests.Session, site_no: str, yyyymmdd: str) -> dict:
    params = {
        "coCd": "A420",
        "siteNo": site_no,
        "scnYmd": yyyymmdd,
        "rtctlScopCd": "08",
    }
    res = session.get(URL, params=params, timeout=15)
    res.raise_for_status()
    return res.json()


def main():
    today = datetime.now()
    session = create_session()
    results = {}

    for i in range(7):
        day_str = (today + timedelta(days=i)).strftime("%Y%m%d")
        results[day_str] = {}
        for branch_name, site_no in CGV_BRANCHES.items():
            print(f"[{day_str}] {branch_name}({site_no}) 수집 중...")
            try:
                results[day_str][site_no] = fetch_cgv_day(session, site_no, day_str)
            except Exception as e:
                print(f"  오류 발생 ({branch_name}): {e}")
                results[day_str][site_no] = {}
            time.sleep(0.5)

    with open("cgv_schedule.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("완료! cgv_schedule.json 파일이 생성되었습니다.")


if __name__ == "__main__":
    main()
