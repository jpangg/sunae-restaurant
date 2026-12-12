# 수내역·태남프라자·청담르엘 주변 음식점·술집·간식·카페

카카오 로컬 API로 두 지역 주변의 음식점(FD6)과 카페(CE7)를 조회한 결과입니다. 거리는 중심점 기준 직선거리입니다.

## 수내역 반경 1km

수내역(경기 성남시 분당구, 신분당선/수인분당선) 기준. 수내역은 2026-12-01에 조회했습니다.

- 전체 779곳: 음식점 487곳, 술집 49곳, 간식 64곳, 카페 179곳
- 지도: https://jpangg.github.io/sunae-restaurant/map/
- 데이터: `places.json`, `first_seen.json`, `map/`

## 정자동 태남프라자 반경 500m

태남프라자(경기 성남시 분당구 정자일로 234, 정자동 8-4) 기준. 태남프라자는 2026-12-06에 조회했습니다.

- 태남프라자 500m: 전체 251곳: 음식점 138곳, 술집 23곳, 간식 27곳, 카페 63곳
- 지도: https://jpangg.github.io/sunae-restaurant/taenam/map/
- 데이터: `taenam/places.json`, `taenam/first_seen.json`, `taenam/map/`

## 청담르엘 반경 1km

청담르엘아파트(서울 강남구 학동로 607, 청담동 134-18) 기준. 청담르엘은 2026-12-12에 조회했습니다.

- 청담르엘 1km: 전체 440곳: 음식점 289곳, 술집 34곳, 간식 25곳, 카페 92곳
- 지도: https://jpangg.github.io/sunae-restaurant/cheongdam/map/
- 데이터: `cheongdam/places.json`, `cheongdam/first_seen.json`, `cheongdam/map/`

## 공통

- 술집·간식은 카카오 분류상 음식점(FD6) 중 업종이 "술집", "간식"(베이커리·아이스크림·떡 등)인 곳을 지도에서 따로 나눈 것입니다. `places.json` 원본은 카카오 분류 그대로입니다.
- 지도는 가장 최근 갱신에서 처음 발견된 곳을 **NEW**로 표시합니다. 지역별 첫 조회분은 신규로 치지 않습니다.

## 파일

| 파일 | 내용 |
|---|---|
| `update.py` | 월간 갱신 스크립트. 지역(`SITES`)마다 `fetch.py`를 돌리고 지도 데이터·README·조회일을 갱신합니다. |
| `fetch.py` | 조회 스크립트. 한 구역 결과가 45건을 넘으면 구역을 4등분해 다시 검색합니다. `--center X,Y,이름 --radius 500`으로 중심과 반경을 바꿀 수 있습니다. |
| `places.json` | 카카오 API 원본 응답에 `distance_m`을 더해 거리순으로 정렬한 데이터 (지역 폴더마다 하나) |
| `first_seen.json` | 카카오 장소 id별로 처음 발견한 날짜 (지역 폴더마다 하나) |
| `buildings.json` | 도로명주소별 건물(상가) 이름. 카카오 주소 검색 API로 처음 보는 주소만 조회해 쌓아 둡니다 (모든 지역 공용). 이름이 없는 건물도 많습니다. |
| `map/index.html` | 검색·필터 가능한 Leaflet 지도와 목록. 같은 폴더의 `site.json`(중심·반경·조회일)과 `places.json`을 읽습니다. `taenam/map/index.html`, `cheongdam/map/index.html`은 이 파일의 복사본입니다. |

## 다시 조회하기

매달 1일에 자동으로 다시 조회해 이 저장소를 갱신합니다. 직접 돌릴 때는:

```bash
export KAKAO_REST_API_KEY=...   # 카카오 REST API 키 (커밋하지 마세요)
python3 update.py               # 모든 지역 재조회 + 갱신
python3 update.py taenam        # 한 지역만
python3 update.py --no-fetch    # 재조회 없이 지도 데이터만 다시 만들기
```

401/403이 나오면 카카오 개발자 콘솔에서 해당 앱의 '카카오맵' 사용 설정이 켜져 있는지 확인하세요.

지도 페이지는 GitHub Pages(OpenStreetMap 배경)로 엽니다. 로컬에서 볼 때는 `fetch()`로 데이터를 읽기 때문에 로컬 서버(`python3 -m http.server`)로 열어야 합니다.
