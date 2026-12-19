# 한장 (HANJANG) — 동네 가게 원페이지 홈페이지

동네 가게(미용실·필라테스·카페 등)를 위한 한 장짜리 홈페이지 제작 서비스의 판매 페이지와 제작 예시입니다.

- 판매 페이지: https://hanjangpage.kr/
- 예시: [미용실](demo/salon/) · [필라테스](demo/pilates/) · [카페](demo/cafe/)
- 납품 전 자동 검사: `qa/check.py` → 결과 `qa/report.json`
- 브라우저 실측(가로 스크롤·콘솔 오류·인터랙션·HTTP 200): `qa/verify.py` → 결과 `qa/live_report.json`

## 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 판매 페이지 — 히어로(업종 전환 미리보기) · 최근 제작 사례(미래가그려짐) · 문제 · 검색 노출 시뮬레이터 · 해결 3단계 · 예시 3종 · 견적 시뮬레이터 · 포함/불포함 · 품질 검사 · 가격(묶음 89,000원 `#bundle` 포함)·비교표 · 진행 과정 · 가이드 · FAQ |
| `demo/salon/` | 미용실 예시 — 시술 카테고리 필터, 예약 시간 선택 + 문의 바텀시트, 영업 상태·영업시간·오시는 길·주소 복사 |
| `demo/pilates/` | 필라테스 예시 — 요일별 시간표 탭, 수업 필터, 주 2/3회 수강료 전환, 체험 신청 모달 |
| `demo/cafe/` | 카페 예시 — 메뉴 카테고리 필터, 실시간 영업 상태, 단체석 인원 선택 + 문의 바텀시트, 주소 복사 |
| `salon.html` · `cafe.html` · `pilates.html` | 옛 주소 리다이렉트 (검색·외부 링크 보존) |
| `salon/` · `pilates/` · `cafe/` | 짧은 주소(hanjangpage.kr/salon/ 등) — `demo/` 예시로 즉시 이동. 랜딩·명함에 쓰는 주소 |
| `preview/` | 실제 매장 공개 정보로 만든 맞춤 무료 시안 20곳 (noindex,nofollow · 검색 비노출) — 소리차 · 오봉살롱 · 헤어광 · 뮈에 · 자작나무공방 · DASAL · SOMAD · 시옷 화실 · 네일구슬 · 곰곰네일 · 필라테스 누마 · 카페디구앙 · 소소다방 · 이엠필라테스 · 오홀리압 · 쥬네일 · 뷰티앤유 · 칠링네일 · 네일무다 · 꼼꼼하개. 예시 3종과 같은 엔진(영업 상태·예약/문의 바텀시트·주소 복사·모바일 바) |
| `guide/` | 소상공인 검색 유입 가이드 16편 + 목록 (`style.css` 공용) — 업종별: 네일샵·필라테스·카페·애견미용·미용실·공방·피부관리실·학원·음식점·헬스장 + 가격표 게시(음식점 vs 미용업) |
| `note/` | 한장 노트 — 사장님이 읽기 좋게 줄인 5편 허브 + 글 4편(1편 플레이스 홈페이지 칸, 2편 QR 메뉴판, 4편 모바일 청첩장 6가지, 5편 돌잔치·개업 초대장 링크). 3편(가격표 게시)은 `guide/price-label/`. OG 카드 이미지는 `assets/note/` |
| `sitemap.xml` · `robots.txt` · `llms.txt` | 검색엔진·AI 검색용 (preview/는 robots에서 차단, llms.txt에 서비스·가이드 요약) |
| `terms/` · `privacy/` | 이용약관 · 개인정보처리방침 (전자상거래법 제10조·제13조 표시, PG 심사용). 스타일은 `assets/legal.css` 공용 |
| `assets/payapp.js` | 페이앱(PayApp) 직접결제 스위치 — 아래 「페이앱 직접결제 켜기」 참고 |
| `7cd68c3b13792b4fc22fa8776817f31b.txt` | IndexNow 키 파일 (네이버·Bing에 변경 URL 통보) |
| `qa/check.py` | 12개 항목 정적 검사 스크립트 (외부 라이브러리 없음) |
| `qa/report.json` | 예시 3종 정적 검사 결과 |
| `qa/verify.py` | Playwright 실측 검증 (390/1280 가로 스크롤, 콘솔 오류, 인터랙션, HTTP 상태) |
| `qa/v390.html` | 390px 뷰포트 검사용 화면 — `?h=높이&scroll=위치&src=주소` 로 모바일 폭(390px)에서 라이브 페이지를 iframe으로 띄워 확인 (noindex) |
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

## 페이앱(PayApp) 직접결제 — 라이브 켜짐 (2026-12-18 기준)

`assets/payapp.js` 맨 위 두 곳으로 켜고 끕니다.

1. `PAYAPP_LIVE` — **현재 `true`**, 라이브에 켜져 있음
2. `PAYAPP_LINKS` — 베이직·스탠다드·프리미엄 3종 링크 연결 완료

| 상품 | 금액 | 페이앱 결제 링크 |
| --- | --- | --- |
| 홈페이지 + 홍보 릴스 1편 묶음 | 89,000원 | https://www.payapp.kr/L/z4qjs9 |
| 베이직 | 39,000원 | https://www.payapp.kr/L/z4qeR9 |
| 스탠다드 | 69,000원 | https://www.payapp.kr/L/z4qeSF |
| 프리미엄 | 119,000원 | https://www.payapp.kr/L/z4qeTD |

- 묶음 89,000원 = 한장 스탠다드 원페이지(69,000원) + 30초 홍보 릴스 1편(29,000원) → 단품 합계 98,000원에서 9,000원 절약(부가세 포함). 대표 상품이라 가격 섹션 맨 위 `#bundle` 카드·페이앱 블록 첫 버튼(`data-payapp="bundle"`)·히어로·상단 바·최종 CTA에 연결했습니다. 크몽에는 묶음 상품이 없어 한장 `#913871`·릴스 `#923003`을 따로 주문합니다(각각 주문 시 98,000원 + 결제 수수료 4.5% 부가세 포함).
- 해외 시안 20페이지(preview/*/index.html · en/index.html)의 `#offer` 배너는 해외 발급 카드에게 **PayPal 비즈니스 인보이스 즉시 발송**(US$149, 메일 big140730@gmail.com 또는 카톡 open.kakao.com/o/sCN37U1i)을 안내합니다. PayPal 계정은 2026-12-18 개설(컴퍼니(jun), big140730@gmail.com)했고 paypal.me 링크는 만들지 않았습니다. 상세: `docs/overseas-payment-2026-12-18.md`

- 지금 라이브(`https://hanjangpage.kr/`)에는 결제 버튼이 나옵니다. 가격 섹션에 「카드·간편결제로 바로 주문」 블록과 묶음 89,000원 · 베이직 39,000원 · 스탠다드 69,000원 · 프리미엄 119,000원 버튼, 이용약관(`terms/`)·개인정보처리방침(`privacy/`) 동의 체크가 나옵니다. 동의 전에는 버튼을 눌러도 결제 페이지로 넘어가지 않습니다. `#bundle` 카드의 직접 결제 버튼은 같은 페이앱 링크(`z4qjs9`)로 바로 연결됩니다.
- 링크가 비어 있는 상품만 버튼에서 빠지고, 셋 다 비면 블록 전체가 숨습니다. 크몽 동선(가격 카드 CTA · `kpay` 블록)은 그대로 유지됩니다.
- 끄려면 `PAYAPP_LIVE: false` 로 바꿉니다. 블록이 `hidden` 이 되어 결제 버튼이 전혀 나오지 않고, 링크는 그대로 둬도 됩니다.
- 검증: `tmp/payapp_test/payapp_test.py` 패턴(꺼짐·켜짐 두 상태를 각각 렌더링)으로 콘솔 오류 0 · 가로 스크롤 0 · 동의 게이트 동작을 확인했습니다(2026-12-18).

## 원칙

- 외부 CDN·폰트·스크립트 요청 없음 — 폰트는 시스템 스택(Pretendard → Apple SD Gothic Neo → Noto Sans KR → Malgun Gothic), 이미지·아이콘은 모두 로컬
- 본문 HTML — 예시 3종 38.6~49.1KB, 랜딩 86.4KB / gzip 전송 기준 11.5~22.3KB. 이미지는 WebP로 변환해 지연 로딩
- 지어낸 후기·별점·검증되지 않은 수치 없음. 검색 노출 시뮬레이터는 재현 화면임을 명시
- 예시 3종은 가상의 업체이며, 페이지 하단에 그 사실을 표시. 사진은 직접 생성한 이미지
- `preview/`의 맞춤 시안은 해당 매장이 공개한 정보만 사용하고, 확인되지 않은 값은 자리표시자로 두며, 상·하단에 무료 시안임을 표시한다. 요청 시 즉시 내린다.
- 예약 바텀시트는 결제·예약 시스템이 아니라 **문의 문장을 만들어 문자·전화로 넘기는** 도구 (정적 페이지 원칙 유지)
