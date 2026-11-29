# 수내역 반경 1km 음식점·술집·간식·카페

카카오 로컬 API로 수내역(경기 성남시 분당구, 신분당선/수인분당선) 반경 1km 안의 음식점(FD6)과 카페(CE7)를 조회한 결과입니다. 2026-11-30에 조회했습니다.

- 전체 777곳: 음식점 485곳, 술집 49곳, 간식 64곳, 카페 179곳
- 술집·간식은 카카오 분류상 음식점(FD6) 중 업종이 "술집", "간식"(베이커리·아이스크림·떡 등)인 곳을 지도에서 따로 나눈 것입니다. `places.json` 원본은 카카오 분류 그대로입니다.
- 거리는 역 좌표 기준 직선거리이고, 1km 이내만 남겼습니다.

## 파일

| 파일 | 내용 |
|---|---|
| `update.py` | 월간 갱신 스크립트. `fetch.py`를 돌리고 지도 데이터·README·조회일을 갱신합니다. |
| `fetch.py` | 조회 스크립트. 한 구역 결과가 45건을 넘으면 구역을 4등분해 다시 검색합니다. |
| `places.json` | 카카오 API 원본 응답에 `distance_m`을 더해 거리순으로 정렬한 데이터 |
| `map/index.html` | 검색·필터 가능한 Leaflet 지도와 목록 (`map/places.json`을 읽음) |

## 다시 조회하기

매달 1일에 자동으로 다시 조회해 이 저장소를 갱신합니다. 직접 돌릴 때는:

```bash
export KAKAO_REST_API_KEY=...   # 카카오 REST API 키 (커밋하지 마세요)
python3 update.py   # fetch.py 실행 + map/places.json, README 개수, 조회일 갱신
```

401/403이 나오면 카카오 개발자 콘솔에서 해당 앱의 '카카오맵' 사용 설정이 켜져 있는지 확인하세요.

지도 페이지: https://jpangg.github.io/sunae-restaurant/map/ (GitHub Pages, OpenStreetMap 배경). 로컬에서 볼 때는 `fetch()`로 데이터를 읽기 때문에 로컬 서버(`python3 -m http.server`)로 열어야 합니다.
