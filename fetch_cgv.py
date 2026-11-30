from datetime import datetime, timedelta
import json
import time
from playwright.sync_api import sync_playwright

CGV_BRANCHES = {
    "CGV 소풍": "0143",
    "CGV 부천": "0015",
    "CGV 광명역": "0348",
}


def main():
    today = datetime.now()
    target_days = [(today + timedelta(days=i)).strftime("%Y%m%d") for i in range(7)]
    results = {d: {} for d in target_days}

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"],
        )
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            locale="ko-KR",
            extra_http_headers={
                "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
            },
        )
        page = context.new_page()

        print("CGV 접속 중...")
        try:
            page.goto("https://www.cgv.co.kr/cnm/cgvChart/showTime", wait_until="networkidle", timeout=30000)
        except Exception as e:
            print(f"  페이지 이동 경고: {e}")
        page.wait_for_timeout(2000)

        for day_str in target_days:
            for branch_name, site_no in CGV_BRANCHES.items():
                print(f"[{day_str}] {branch_name}({site_no}) 수집 중...")
                api_url = (
                    f"https://www.cgv.co.kr/api/v1/booking/searchMovScnInfo"
                    f"?coCd=A420&siteNo={site_no}&scnYmd={day_str}&rtctlScopCd=08"
                )
                try:
                    resp = context.request.get(
                        api_url,
                        headers={
                            "Accept": "application/json, text/plain, */*",
                            "Referer": "https://www.cgv.co.kr/cnm/cgvChart/showTime",
                        },
                        timeout=20000,
                    )
                    print(f"  상태코드: {resp.status}")
                    if resp.ok:
                        data = resp.json()
                        results[day_str][site_no] = data
                        items = data.get("data") if isinstance(data, dict) else None
                        print(f"  응답 항목 수: {len(items) if isinstance(items, list) else '구조확인필요'}")
                    else:
                        print(f"  본문 일부: {resp.text()[:150]}")
                        results[day_str][site_no] = {}
                except Exception as e:
                    print(f"  오류 발생 ({branch_name}): {e}")
                    results[day_str][site_no] = {}
                time.sleep(0.5)

        browser.close()

    with open("cgv_schedule.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("완료! cgv_schedule.json 파일이 생성되었습니다.")


if __name__ == "__main__":
    main()
