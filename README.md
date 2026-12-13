# 한장 (HANJANG) — 동네 가게 원페이지 홈페이지

동네 가게(미용실·필라테스·카페 등)를 위한 한 장짜리 홈페이지 제작 서비스의 판매 페이지와 제작 예시입니다.

- 판매 페이지: https://big140730.github.io/one-page-shop/
- 예시: [미용실](demo/salon/) · [필라테스](demo/pilates/) · [카페](demo/cafe/)
- 납품 전 자동 검사: `qa/check.py` → 결과 `qa/report.json`

## 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 판매 페이지 (가격·예시·진행 과정·FAQ·신청 폼 연결) |
| `demo/salon/` | 미용실 예시 — 시술 가격표, 예약 안내, 오시는 길 |
| `demo/pilates/` | 필라테스 예시 — 주간 시간표, 체험 신청, 강사 소개 |
| `demo/cafe/` | 카페 예시 — 메뉴 카드, 영업시간, 단체석 |
| `preview/` | 실제 매장 공개 정보로 만든 맞춤 무료 시안 3종 (noindex, 검색 비노출) — `preview/soricha/` · `preview/obong/` · `preview/hairkwang/` |
| `guide/` | 소상공인 검색 유입 가이드 3편 + 목록 (`style.css` 공용) |
| `sitemap.xml` · `robots.txt` | 검색엔진용 (preview/는 robots에서 차단) |
| `qa/check.py` | 12개 항목 자동 검사 스크립트 (외부 라이브러리 없음) |
| `qa/report.json` | 예시 3종 검사 결과 |
| `assets/` | 썸네일·OG 이미지 |

## 검사 실행

```bash
python3 qa/check.py
```

예시 3종 모두 12/12 통과해야 종료 코드 0을 반환합니다.

## 원칙

- 외부 CDN·폰트·스크립트 요청 없음 (파일 하나로 열림, 페이지 30KB 이내)
- 지어낸 후기·별점·검증되지 않은 수치 없음
- 예시 3종은 가상의 업체이며, 페이지 하단에 그 사실을 표시함
- `preview/`의 맞춤 시안은 해당 매장이 공개한 정보만 사용하고, 확인되지 않은 값은 자리표시자로 두며, 상·하단에 무료 시안임을 표시한다. 요청 시 즉시 내린다.
