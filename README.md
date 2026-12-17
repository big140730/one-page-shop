# 한장 (HANJANG) — 동네 가게 원페이지 홈페이지

동네 가게(미용실·필라테스·카페 등)를 위한 한 장짜리 홈페이지 제작 서비스의 판매 페이지와 제작 예시입니다.

- 판매 페이지: https://hanjangpage.kr/
- 예시: [미용실](demo/salon/) · [필라테스](demo/pilates/) · [카페](demo/cafe/)
- 납품 전 자동 검사: `qa/check.py` → 결과 `qa/report.json`
- 브라우저 실측(가로 스크롤·콘솔 오류·인터랙션·HTTP 200): `qa/verify.py` → 결과 `qa/live_report.json`

## 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 판매 페이지 — 히어로(업종 전환 미리보기) · 문제 · 검색 노출 시뮬레이터 · 해결 3단계 · 예시 3종 · 견적 시뮬레이터 · 포함/불포함 · 품질 검사 · 가격·비교표 · 진행 과정 · 가이드 · FAQ |
| `demo/salon/` | 미용실 예시 — 시술 카테고리 필터, 예약 시간 선택 + 문의 바텀시트, 영업 상태·영업시간·오시는 길·주소 복사 |
| `demo/pilates/` | 필라테스 예시 — 요일별 시간표 탭, 수업 필터, 주 2/3회 수강료 전환, 체험 신청 모달 |
| `demo/cafe/` | 카페 예시 — 메뉴 카테고리 필터, 실시간 영업 상태, 단체석 인원 선택 + 문의 바텀시트, 주소 복사 |
| `salon.html` · `cafe.html` · `pilates.html` | 옛 주소 리다이렉트 (검색·외부 링크 보존) |
| `preview/` | 실제 매장 공개 정보로 만든 맞춤 무료 시안 20곳 (noindex,nofollow · 검색 비노출) — 소리차 · 오봉살롱 · 헤어광 · 뮈에 · 자작나무공방 · DASAL · SOMAD · 시옷 화실 · 네일구슬 · 곰곰네일 · 필라테스 누마 · 카페디구앙 · 소소다방 · 이엠필라테스 · 오홀리압 · 쥬네일 · 뷰티앤유 · 칠링네일 · 네일무다 · 꼼꼼하개. 예시 3종과 같은 엔진(영업 상태·예약/문의 바텀시트·주소 복사·모바일 바) |
| `guide/` | 소상공인 검색 유입 가이드 12편 + 목록 (`style.css` 공용) — 업종별: 네일샵·필라테스·카페·애견미용·미용실·공방·피부관리실·학원 |
| `sitemap.xml` · `robots.txt` · `llms.txt` | 검색엔진·AI 검색용 (preview/는 robots에서 차단, llms.txt에 서비스·가이드 요약) |
| `terms/` · `privacy/` | 이용약관 · 개인정보처리방침 (전자상거래법 제10조·제13조 표시, PG 심사용). 스타일은 `assets/legal.css` 공용 |
| `7cd68c3b13792b4fc22fa8776817f31b.txt` | IndexNow 키 파일 (네이버·Bing에 변경 URL 통보) |
| `qa/check.py` | 12개 항목 정적 검사 스크립트 (외부 라이브러리 없음) |
| `qa/report.json` | 예시 3종 정적 검사 결과 |
| `qa/verify.py` | Playwright 실측 검증 (390/1280 가로 스크롤, 콘솔 오류, 인터랙션, HTTP 상태) |
| `assets/img/` | 예시 페이지용 이미지 (직접 생성 → WebP, 800/1400px) |
| `assets/og.png` | 공유 미리보기 이미지 (1200×630, 직접 제작) |

## 검사 실행

```bash
# 정적 검사 (예시 3종 12/12 통과해야 종료 코드 0)
python3 qa/check.py

# 브라우저 실측 — 라이브
pip install playwright && playwright install chromium
BASE_URL=https://hanjangpage.kr python3 qa/verify.py

# 브라우저 실측 — 로컬 파일
SHOT_DIR=qa/shots python3 qa/verify.py
```

`verify.py`는 메인·예시 3종·가이드·맞춤 시안을 390px/1280px로 열어 가로 스크롤·콘솔 오류·깨진 이미지를 확인하고, 업종 전환·검색 시뮬레이터·견적 계산·메뉴 필터·예약 시트·맞춤 시안 문의 시트/필터/주소 복사를 실제로 클릭해 검증합니다. 결과는 `qa/live_report.json`에 남습니다. 시안 3차 4곳은 `qa/verify_previews4.py`(결과 `qa/preview4_report.json`), 5차 3곳(칠링네일·네일무다·꼼꼼하개)은 `qa/verify_previews5.py`(결과 `qa/preview5_report.json`)로 따로 검증합니다.

## 원칙

- 외부 CDN·폰트·스크립트 요청 없음 — 폰트는 시스템 스택(Pretendard → Apple SD Gothic Neo → Noto Sans KR → Malgun Gothic), 이미지·아이콘은 모두 로컬
- 본문 HTML — 예시 3종 38.6~49.1KB, 랜딩 86.4KB / gzip 전송 기준 11.5~22.3KB. 이미지는 WebP로 변환해 지연 로딩
- 지어낸 후기·별점·검증되지 않은 수치 없음. 검색 노출 시뮬레이터는 재현 화면임을 명시
- 예시 3종은 가상의 업체이며, 페이지 하단에 그 사실을 표시. 사진은 직접 생성한 이미지
- `preview/`의 맞춤 시안은 해당 매장이 공개한 정보만 사용하고, 확인되지 않은 값은 자리표시자로 두며, 상·하단에 무료 시안임을 표시한다. 요청 시 즉시 내린다.
- 예약 바텀시트는 결제·예약 시스템이 아니라 **문의 문장을 만들어 문자·전화로 넘기는** 도구 (정적 페이지 원칙 유지)
