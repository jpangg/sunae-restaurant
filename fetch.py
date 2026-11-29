import json, math, os, sys, time, urllib.parse, urllib.request

KEY = os.environ.get("KAKAO_REST_API_KEY", "")
BASE = "https://dapi.kakao.com/v2/local"
RADIUS = 1000
OUT = sys.argv[1] if len(sys.argv) > 1 else "places.json"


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
    json.dump({"center": {"name": name, "x": cx, "y": cy}, "places": rows},
              open(OUT, "w"), ensure_ascii=False, indent=1)
    print(f"{name} ({cy:.5f},{cx:.5f}): {len(rows)} places -> {OUT}")


if __name__ == "__main__":
    main()
