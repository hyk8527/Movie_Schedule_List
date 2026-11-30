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
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            locale="ko-KR",
        )
        page = context.new_page()

        # 1. 먼저 CGV 메인/예매 페이지에 접속해 정상 브라우저 쿠키·토큰 확보
        print("CGV 페이지 접속 및 세션 초기화 중...")
        page.goto("https://cgv.co.kr/cnm/cgvChart/showTime", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2500)

        # 2. 확보된 브라우저 컨텍스트 안에서 API 직접 호출
        for day_str in target_days:
            for branch_name, site_no in CGV_BRANCHES.items():
                print(f"[{day_str}] {branch_name}({site_no}) 수집 중...")
                api_url = (
                    f"https://cgv.co.kr/api/v1/booking/searchMovScnInfo"
                    f"?coCd=A420&siteNo={site_no}&scnYmd={day_str}&rtctlScopCd=08"
                )
                try:
                    data = page.evaluate(
                        """async (url) => {
                            const res = await fetch(url, {
                                headers: { "Accept": "application/json, text/plain, */*" }
                            });
                            if (!res.ok) throw new Error("HTTP " + res.status);
                            return await res.json();
                        }""",
                        api_url,
                    )
                    results[day_str][site_no] = data
                except Exception as e:
                    print(f"  오류 발생 ({branch_name}): {e}")
                    results[day_str][site_no] = {}
                time.sleep(0.4)

        browser.close()

    with open("cgv_schedule.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("완료! cgv_schedule.json 파일이 생성되었습니다.")


if __name__ == "__main__":
    main()
