import html
import json
import os


def format_date(date_str: str) -> str:
    s = str(date_str).strip()
    if len(s) == 8 and s.isdigit():
        return f"{s[:4]}-{s[4:6]}-{s[6:]}"
    return s


def format_time(hhmm: str) -> str:
    s = str(hhmm).strip()
    if not s:
        return ""
    if ":" in s:
        return s[:5]
    s = s.zfill(4)
    return f"{s[:2]}:{s[2:]}"


def format_moviee_rating(grade: str) -> str:
    g = str(grade or "").strip()
    mapping = {
        "00": "전체관람가",
        "전체": "전체관람가",
        "12": "12세이상관람가",
        "15": "15세이상관람가",
        "19": "청소년관람불가",
        "청불": "청소년관람불가",
    }
    return mapping.get(g, g)


def detect_cgv_version(item: dict) -> str:
    sbt = html.unescape((item.get("sbtdivNm") or "").strip())
    if sbt in {"자막", "더빙"}:
        return sbt
    expo = html.unescape(item.get("expoProdNm") or "")
    if "더빙" in expo:
        return "더빙"
    if "자막" in expo:
        return "자막"
    return sbt


def detect_lotte_version(item: dict) -> str:
    name_kr = html.unescape((item.get("TranslationDivisionNameKR") or "").strip())
    if name_kr:
        return name_kr

    code = item.get("TranslationDivisionCode")
    if code == 50 or str(code) == "50":
        return "더빙"
    if code == 100 or str(code) == "100":
        return "자막"

    movie_kr = html.unescape(item.get("MovieNameKR") or "")
    movie_us = html.unescape(item.get("MovieNameUS") or "")
    if "더빙" in movie_kr or "Dub" in movie_us:
        return "더빙"
    if "자막" in movie_kr or "Sub" in movie_us:
        return "자막"
    return ""


def detect_mega_version(item: dict) -> str:
    kind = html.unescape((item.get("playKindNm") or "").strip())
    if "더빙" in kind:
        return "더빙"
    if "자막" in kind:
        return "자막"
    return ""


def detect_moviee_version(item: dict) -> str:
    sub = html.unescape((item.get("SUBTITLE") or "").strip())
    if sub and sub != "2D":
        return sub
    title = html.unescape((item.get("M_NM") or "").strip())
    if "더빙" in title:
        return "더빙"
    if "자막" in title:
        return "자막"
    return ""


def extract_cgv_items_from_day(entry) -> list:
    if isinstance(entry, dict) and isinstance(entry.get("data"), list):
        return entry["data"]
    collected = []
    if isinstance(entry, dict):
        for _, branch_payload in entry.items():
            if isinstance(branch_payload, dict) and isinstance(branch_payload.get("data"), list):
                collected.extend(branch_payload["data"])
    return collected


def load_cgv_cleaned(cgv_path: str = "cgv_schedule.json") -> list:
    if not os.path.exists(cgv_path):
        print(f"참고: {cgv_path} 파일이 없어 CGV 데이터는 건너뜁니다.")
        return []

    with open(cgv_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    records = []
    for date_key, day_entry in sorted(raw.items()):
        formatted_date = format_date(date_key)
        for item in extract_cgv_items_from_day(day_entry):
            start_str = format_time(item.get("scnsrtTm", ""))
            end_str = format_time(item.get("scnendTm", ""))
            if not start_str:
                continue
            movie_title = html.unescape(item.get("expoProdNm") or item.get("movNm") or "제목 미상")
            theater = html.unescape(item.get("siteNm", "CGV"))
            hall = html.unescape(item.get("scnsNm", ""))
            rating = html.unescape(item.get("cratgClsNm", ""))
            version = detect_cgv_version(item)

            records.append({
                "date": format_date(item.get("scnYmd") or formatted_date),
                "theater": theater,
                "movie": movie_title,
                "hall": hall,
                "start": start_str,
                "end": end_str,
                "rating": rating,
                "version": version,
            })
    return records


def load_lotte_cleaned(lotte_path: str = "lotte_schedule.json") -> list:
    if not os.path.exists(lotte_path):
        print(f"참고: {lotte_path} 파일이 없어 롯데시네마 데이터는 건너뜁니다.")
        return []

    with open(lotte_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    records = []
    for date_key, cinemas_dict in sorted(raw.items()):
        fallback_date = format_date(date_key)
        if not isinstance(cinemas_dict, dict):
            continue

        for _, payload in cinemas_dict.items():
            if not isinstance(payload, dict):
                continue
            seq_items = (payload.get("PlaySeqs") or {}).get("Items") or []
            for item in seq_items:
                start_str = format_time(item.get("StartTime", ""))
                end_str = format_time(item.get("EndTime", ""))
                if not start_str:
                    continue

                cinema_kr = html.unescape(item.get("CinemaNameKR") or "광명아울렛")
                theater = f"롯데시네마 {cinema_kr}" if not cinema_kr.startswith("롯데시네마") else cinema_kr
                movie_title = html.unescape(item.get("MovieNameKR") or "제목 미상")
                hall = html.unescape(item.get("ScreenNameKR") or "")
                rating_raw = html.unescape(str(item.get("ViewGradeNameKR") or "")).strip()
                rating = f"{rating_raw}세이상관람가" if rating_raw in {"12", "15"} else rating_raw
                version = detect_lotte_version(item)

                records.append({
                    "date": format_date(item.get("PlayDt") or fallback_date),
                    "theater": theater,
                    "movie": movie_title,
                    "hall": hall,
                    "start": start_str,
                    "end": end_str,
                    "rating": rating,
                    "version": version,
                })
    return records


def load_mega_cleaned(mega_path: str = "mega_schedule.json") -> list:
    if not os.path.exists(mega_path):
        print(f"참고: {mega_path} 파일이 없어 메가박스 데이터는 건너뜁니다.")
        return []

    with open(mega_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    records = []
    for date_key, branches_dict in sorted(raw.items()):
        fallback_date = format_date(date_key)
        if not isinstance(branches_dict, dict):
            continue

        for _, payload in branches_dict.items():
            if not isinstance(payload, dict):
                continue
            mega_map = payload.get("megaMap") or {}
            form_list = mega_map.get("movieFormList") or []
            for item in form_list:
                start_str = format_time(item.get("playStartTime", ""))
                end_str = format_time(item.get("playEndTime", ""))
                if not start_str:
                    continue

                brch_nm = html.unescape(item.get("brchNm") or "광명AK플라자")
                theater = f"메가박스 {brch_nm}" if not brch_nm.startswith("메가박스") else brch_nm
                movie_title = html.unescape(item.get("movieNm") or item.get("rpstMovieNm") or "제목 미상")
                hall = html.unescape(item.get("theabExpoNm") or "")
                rating = html.unescape(item.get("admisClassCdNm") or "")
                version = detect_mega_version(item)

                records.append({
                    "date": format_date(item.get("playDe") or fallback_date),
                    "theater": theater,
                    "movie": movie_title,
                    "hall": hall,
                    "start": start_str,
                    "end": end_str,
                    "rating": rating,
                    "version": version,
                })
    return records


def load_moviee_cleaned(moviee_path: str = "moviee_schedule.json") -> list:
    if not os.path.exists(moviee_path):
        print(f"참고: {moviee_path} 파일이 없어 moviee 데이터는 건너뜁니다.")
        return []

    with open(moviee_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    records = []
    for date_key, theaters_dict in sorted(raw.items()):
        fallback_date = format_date(date_key)
        if not isinstance(theaters_dict, dict):
            continue

        for _, payload in theaters_dict.items():
            if not isinstance(payload, dict):
                continue
            res_data = payload.get("ResData")
            if not isinstance(res_data, dict):
                continue
            rows = res_data.get("Table") or []
            for item in rows:
                start_str = format_time(item.get("PLAY_TIME", ""))
                end_str = format_time(item.get("END_TIME", ""))
                if not start_str:
                    continue

                t_nm = html.unescape((item.get("T_NM") or "영화공간주안").strip()).replace("  ", " ")
                if t_nm == "영화공간 주안":
                    theater = "영화공간주안"
                else:
                    theater = t_nm

                movie_title = html.unescape((item.get("M_NM") or "제목 미상").strip())
                hall = html.unescape((item.get("TS_NM") or "").strip())
                rating = format_moviee_rating(item.get("GRADE"))
                version = detect_moviee_version(item)

                records.append({
                    "date": format_date(item.get("PLAY_DT") or fallback_date),
                    "theater": theater,
                    "movie": movie_title,
                    "hall": hall,
                    "start": start_str,
                    "end": end_str,
                    "rating": rating,
                    "version": version,
                })
    return records


def main():
    cgv_records = load_cgv_cleaned("cgv_schedule.json")
    lotte_records = load_lotte_cleaned("lotte_schedule.json")
    mega_records = load_mega_cleaned("mega_schedule.json")
    moviee_records = load_moviee_cleaned("moviee_schedule.json")

    merged = cgv_records + lotte_records + mega_records + moviee_records
    with open("clean_schedule.json", "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)

    print(
        f"합치기 완료! CGV {len(cgv_records)}건 + 롯데시네마 {len(lotte_records)}건 + "
        f"메가박스 {len(mega_records)}건 + 영화공간주안 {len(moviee_records)}건 = 총 {len(merged)}건"
    )


if __name__ == "__main__":
    main()