from datetime import datetime, timedelta
import json
import time
import requests

CO_CD = "A420"

# 여기에 보고 싶은 CGV 지점들을 추가하세요 ("지점별칭": "siteNo")
CGV_BRANCHES = {
    "CGV 소풍": "0143",
    "CGV 부천": "0015",
    "CGV 광명역": "0348",
    # 예시: "CGV 부천": "XXXX",
    # 예시: "CGV 인천": "XXXX",
}

HEADERS = {
    "accept": "application/json",
    "accept-language": "ko-KR",
    "referer": "https://cgv.co.kr/cnm/movieBook/cinema",
    "user-agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
}


def get_schedule_for_date(site_no: str, yyyymmdd: str):
    url = "https://cgv.co.kr/api/v1/booking/searchMovScnInfo"
    params = {
        "coCd": CO_CD,
        "siteNo": site_no,
        "scnYmd": yyyymmdd,
        "rtctlScopCd": "08",
    }
    res = requests.get(url, params=params, headers=HEADERS, timeout=15)
    res.raise_for_status()
    return res.json()


def main():
    today = datetime.now()
    # 구조: { "20261130": { "0143": { ...응답... }, ... } }
    all_raw = {}

    for i in range(7):
        day_str = (today + timedelta(days=i)).strftime("%Y%m%d")
        all_raw[day_str] = {}

        for branch_name, site_no in CGV_BRANCHES.items():
            print(f"[{day_str}] {branch_name}({site_no}) 수집 중...")
            try:
                all_raw[day_str][site_no] = get_schedule_for_date(site_no, day_str)
            except Exception as e:
                print(f"  오류 발생 ({branch_name}): {e}")
                all_raw[day_str][site_no] = {"data": []}
            time.sleep(0.4)

    with open("cgv_schedule.json", "w", encoding="utf-8") as f:
        json.dump(all_raw, f, ensure_ascii=False, indent=2)

    print("완료! cgv_schedule.json에 지점별 데이터가 저장되었습니다.")


if __name__ == "__main__":
    main()