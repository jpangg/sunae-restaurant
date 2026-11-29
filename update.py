"""월간 갱신: 카카오 로컬 API로 다시 조회하고 places.json, map/places.json, first_seen.json, README, 지도 페이지의 조회일을 갱신한다.

first_seen.json 은 카카오 장소 id → 처음 발견한 날짜. 지도는 가장 최근 갱신에서 처음 발견된 곳을 NEW로 표시한다.

사용: KAKAO_REST_API_KEY=... python3 update.py
"""
import collections, datetime, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ROOT, *a)


def group(p):
    c = p["category_name"].replace("음식점 > ", "")
    if p["category_group_code"] == "CE7":
        return "카페"
    top = c.split(" > ")[0]
    return {"술집": "술집", "간식": "간식"}.get(top, "음식점")


def main():
    if not os.environ.get("KAKAO_REST_API_KEY"):
        sys.exit("KAKAO_REST_API_KEY 가 없습니다.")
    subprocess.run([sys.executable, P("fetch.py"), P("places.json")], check=True)
    places = json.load(open(P("places.json"), encoding="utf-8"))["places"]
    if len(places) < 100:
        sys.exit(f"결과가 {len(places)}곳뿐이라 갱신을 중단합니다 (API 오류 의심).")

    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
    fs_path = P("first_seen.json")
    first_seen = json.load(open(fs_path, encoding="utf-8")) if os.path.exists(fs_path) else {}
    new_ids = [p["id"] for p in places if p["id"] not in first_seen]
    for i in new_ids:
        first_seen[i] = today
    with open(fs_path, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(first_seen.items())), f, ensure_ascii=False, indent=0)
        f.write("\n")

    rows = [{"i": p["id"], "f": first_seen[p["id"]], "n": p["place_name"], "g": p["category_group_code"],
             "c": p["category_name"].replace("음식점 > ", ""), "d": p["distance_m"],
             "a": p["road_address_name"] or p["address_name"], "t": p["phone"], "u": p["place_url"],
             "x": round(float(p["x"]), 6), "y": round(float(p["y"]), 6)} for p in places]
    with open(P("map", "places.json"), "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n")

    cnt = collections.Counter(group(p) for p in places)
    summary = (f"- 전체 {len(places)}곳: 음식점 {cnt['음식점']}곳, 술집 {cnt['술집']}곳, "
               f"간식 {cnt['간식']}곳, 카페 {cnt['카페']}곳")

    readme = open(P("README.md"), encoding="utf-8").read()
    readme = re.sub(r"\d{4}-\d{2}-\d{2}에 조회했습니다", f"{today}에 조회했습니다", readme)
    readme = re.sub(r"^- 전체 \d+곳:.*$", summary, readme, flags=re.M)
    open(P("README.md"), "w", encoding="utf-8").write(readme)

    page = open(P("map", "index.html"), encoding="utf-8").read()
    page = re.sub(r"카카오 로컬 API \(\d{4}-\d{2}-\d{2} 조회\)", f"카카오 로컬 API ({today} 조회)", page)
    open(P("map", "index.html"), "w", encoding="utf-8").write(page)

    print(today, summary)
    print(f"신규 {len(new_ids)}곳:")
    for p in places:
        if p["id"] in new_ids:
            print(f"  {p['distance_m']}m {p['place_name']} ({p['category_name']})")


if __name__ == "__main__":
    main()
