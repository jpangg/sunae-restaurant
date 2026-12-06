"""카카오 로컬 API로 중심점 반경 안의 음식점(FD6)·카페(CE7)를 모은다.

사용: python3 fetch.py OUT.json                       # 수내역 반경 1000m (기본)
      python3 fetch.py OUT.json --center X,Y,이름 --radius 500
"""
import argparse, json, math, os, sys, time, urllib.parse, urllib.request

KEY = os.environ.get("KAKAO_REST_API_KEY", "")
BASE = "https://dapi.kakao.com/v2/local"


def get(path, **params):
    url = f"{BASE}/{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Authorization": f"KakaoAK {KEY}"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(1 + attempt)
                continue
            raise


def center():
    d = get("search/keyword.json", query="수내역", category_group_code="SW8")
    s = d["documents"][0]
    return float(s["x"]), float(s["y"]), s["place_name"]


def search_rect(cat, x1, y1, x2, y2, depth=0):
    found, page = [], 1
    while True:
        d = get("search/category.json", category_group_code=cat,
                rect=f"{x1},{y1},{x2},{y2}", page=page, size=15)
        found += d["documents"]
        if d["meta"]["is_end"]:
            break
        page += 1
    if d["meta"]["total_count"] > 45 and depth < 6:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        found = []
        for a, b, c, e in [(x1, y1, mx, my), (mx, y1, x2, my), (x1, my, mx, y2), (mx, my, x2, y2)]:
            found += search_rect(cat, a, b, c, e, depth + 1)
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default="places.json")
    ap.add_argument("--center", help="X,Y,이름 (경도,위도,표시 이름). 없으면 수내역")
    ap.add_argument("--radius", type=int, default=1000)
    args = ap.parse_args()
    RADIUS, OUT = args.radius, args.out
    if args.center:
        x, y, name = args.center.split(",", 2)
        cx, cy = float(x), float(y)
    else:
        cx, cy, name = center()
    dlat = RADIUS / 111320
    dlon = RADIUS / (111320 * math.cos(math.radians(cy)))
    places = {}
    for cat in ("FD6", "CE7"):
        for p in search_rect(cat, cx - dlon, cy - dlat, cx + dlon, cy + dlat):
            px, py = float(p["x"]), float(p["y"])
            dist = math.hypot((px - cx) * 111320 * math.cos(math.radians(cy)), (py - cy) * 111320)
            if dist <= RADIUS:
                p["distance_m"] = round(dist)
                places[p["id"]] = p
    rows = sorted(places.values(), key=lambda p: p["distance_m"])
    json.dump({"center": {"name": name, "x": cx, "y": cy, "radius": RADIUS}, "places": rows},
              open(OUT, "w"), ensure_ascii=False, indent=1)
    print(f"{name} ({cy:.5f},{cx:.5f}): {len(rows)} places -> {OUT}")


if __name__ == "__main__":
    main()
