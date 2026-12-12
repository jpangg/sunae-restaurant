"""월간 갱신: 지역(SITES)마다 카카오 로컬 API로 다시 조회하고 데이터·지도·README를 갱신한다.

지역마다 폴더가 하나씩 있다 (수내역은 저장소 최상위, 태남프라자는 taenam/, 청담르엘은 cheongdam/).
  places.json      카카오 API 결과 (거리순)
  first_seen.json  카카오 장소 id → 처음 발견한 날짜. 지도는 가장 최근 갱신에서 처음 발견된 곳을 NEW로 표시
  map/index.html   지도 페이지 (모든 지역이 최상위 map/index.html 과 같은 파일을 씀)
  map/site.json    지도 페이지 설정 (중심 좌표·이름·반경·조회일)
  map/places.json  지도 페이지용 데이터
buildings.json 은 도로명주소 → 건물(상가) 이름 캐시 (모든 지역 공용). 처음 보는 주소만 조회한다.

사용: KAKAO_REST_API_KEY=... python3 update.py              # 모든 지역 재조회 + 갱신
      KAKAO_REST_API_KEY=... python3 update.py taenam       # 한 지역만
      KAKAO_REST_API_KEY=... python3 update.py --no-fetch   # 재조회 없이 지도 데이터만 다시 만들기
"""
import collections, datetime, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ROOT, *a)

SITES = [
    {"key": "sunae", "dir": ".", "center": None, "radius": 1000, "min_places": 100,
     "name": "수내역", "title": "수내역 반경 1km 음식점·술집·간식·카페",
     "sub": "성남시 분당구 · 신분당선/수인분당선 수내역 기준 직선거리", "area": "분당", "readme": "- 전체"},
    {"key": "taenam", "dir": "taenam", "center": "127.106442646126,37.3710624569728,태남프라자",
     "radius": 500, "min_places": 50,
     "name": "태남프라자", "title": "정자동 태남프라자 반경 500m 음식점·술집·간식·카페",
     "sub": "성남시 분당구 정자동 · 태남프라자(정자일로 234) 기준 직선거리", "area": "분당", "readme": "- 태남프라자 500m: 전체"},
    {"key": "cheongdam", "dir": "cheongdam", "center": "127.058931216448,37.5218560684487,청담르엘",
     "radius": 1000, "min_places": 100,
     "name": "청담르엘", "title": "청담르엘 반경 1km 음식점·술집·간식·카페",
     "sub": "서울 강남구 청담동 · 청담르엘아파트(학동로 607) 기준 직선거리", "area": "청담", "readme": "- 청담르엘 1km: 전체"},
]


def load(path, default):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else default


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=0)
        f.write("\n")


def group(p):
    if p["category_group_code"] == "CE7":
        return "카페"
    top = p["category_name"].replace("음식점 > ", "").split(" > ")[0]
    return {"술집": "술집", "간식": "간식"}.get(top, "음식점")


def dong(p):
    m = re.search(r"(\S+동)(?:\s|$)", p["address_name"])
    return m.group(1) if m else ""


def buildings(places):
    """도로명주소별 건물 이름. buildings.json 캐시에 없는 주소만 API로 조회."""
    sys.path.insert(0, ROOT)
    from fetch import get
    cache = load(P("buildings.json"), {})
    for a in sorted({p["road_address_name"] for p in places if p["road_address_name"]} - cache.keys()):
        docs = get("search/address.json", query=a)["documents"]
        cache[a] = ((docs[0].get("road_address") or {}).get("building_name") or "").strip() if docs else ""
    dump(P("buildings.json"), dict(sorted(cache.items())))
    return cache


def write_map(site, places, first_seen, date):
    d = P(site["dir"], "map")
    os.makedirs(d, exist_ok=True)
    if site["dir"] != ".":
        shutil.copyfile(P("map", "index.html"), os.path.join(d, "index.html"))
    bld = buildings(places)
    rows = [{"i": p["id"], "f": first_seen.get(p["id"], ""), "n": p["place_name"], "g": p["category_group_code"],
             "c": p["category_name"].replace("음식점 > ", ""), "d": p["distance_m"],
             "a": p["road_address_name"] or p["address_name"], "dg": dong(p),
             "b": bld.get(p["road_address_name"], ""), "t": p["phone"], "u": p["place_url"],
             "x": round(float(p["x"]), 6), "y": round(float(p["y"]), 6)} for p in places]
    with open(os.path.join(d, "places.json"), "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n")
    c = load(P(site["dir"], "places.json"), {}).get("center", {})
    dump(os.path.join(d, "site.json"), {
        "name": site["name"], "title": site["title"], "sub": site["sub"], "date": date,
        "lat": c.get("y"), "lng": c.get("x"), "radius": site["radius"], "area": site["area"]})


def summary(site, places):
    cnt = collections.Counter(group(p) for p in places)
    return (f"{site['readme']} {len(places)}곳: 음식점 {cnt['음식점']}곳, 술집 {cnt['술집']}곳, "
            f"간식 {cnt['간식']}곳, 카페 {cnt['카페']}곳")


def update_site(site, today, fetch):
    places_path = P(site["dir"], "places.json")
    fs_path = P(site["dir"], "first_seen.json")
    first_seen = load(fs_path, {})
    if not fetch:
        date = load(P(site["dir"], "map", "site.json"), {}).get("date") or today
        write_map(site, load(places_path, {})["places"], first_seen, date)
        print(f"[{site['name']}] 지도 데이터를 다시 만들었습니다 (재조회 없음).")
        return
    os.makedirs(P(site["dir"]), exist_ok=True)
    cmd = [sys.executable, P("fetch.py"), places_path, "--radius", str(site["radius"])]
    if site["center"]:
        cmd += ["--center", site["center"]]
    subprocess.run(cmd, check=True)
    places = load(places_path, {})["places"]
    if len(places) < site["min_places"]:
        sys.exit(f"[{site['name']}] 결과가 {len(places)}곳뿐이라 갱신을 중단합니다 (API 오류 의심).")
    new_ids = [p["id"] for p in places if p["id"] not in first_seen]
    for i in new_ids:
        first_seen[i] = today
    dump(fs_path, dict(sorted(first_seen.items())))
    write_map(site, places, first_seen, today)

    line = summary(site, places)
    readme = open(P("README.md"), encoding="utf-8").read()
    readme = re.sub(r"(" + re.escape(site["name"]) + r"[^\n]*?)\d{4}-\d{2}-\d{2}에 조회했습니다", rf"\g<1>{today}에 조회했습니다", readme)
    readme = re.sub(r"^" + re.escape(site["readme"]) + r" \d+곳:.*$", line, readme, flags=re.M)
    open(P("README.md"), "w", encoding="utf-8").write(readme)

    print(f"[{site['name']}] {today} {line}")
    print(f"[{site['name']}] 신규 {len(new_ids)}곳:" + ("" if len(new_ids) < len(places) else " (첫 조회라 신규로 치지 않음)"))
    if len(new_ids) < len(places):
        for p in places:
            if p["id"] in new_ids:
                print(f"  {p['distance_m']}m {p['place_name']} ({p['category_name']})")


def main():
    if not os.environ.get("KAKAO_REST_API_KEY"):
        sys.exit("KAKAO_REST_API_KEY 가 없습니다.")
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
    keys = [a for a in sys.argv[1:] if not a.startswith("--")]
    for site in SITES:
        if not keys or site["key"] in keys:
            update_site(site, today, "--no-fetch" not in sys.argv)


if __name__ == "__main__":
    main()
