import subprocess
import sys
from datetime import datetime

SCRIPTS = [
    "fetch_cgv.py",
    "fetch_lotte.py",
    "fetch_mega.py",
    "fetch_moviee.py",
    "merge_clean.py",
]


def run_script(script_name: str) -> bool:
    print(f"\n--- [{script_name}] 실행 시작 ---")
    try:
        subprocess.run(
            [sys.executable, script_name],
            check=True,
        )
        print(f"--- [{script_name}] 완료 ---")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[오류] {script_name} 실행 중 문제 발생 (코드 {e.returncode})")
        return False


def main():
    start_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"=== 상영시간표 자동 갱신 시작 ({start_at}) ===")

    for script in SCRIPTS:
        # 한 극장 API가 일시적으로 막히거나 오류가 나도 나머지 극장과 merge_clean.py는 계속 진행되도록 구성
        run_script(script)

    end_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n=== 상영시간표 갱신 종료 ({end_at}) ===")


if __name__ == "__main__":
    main()