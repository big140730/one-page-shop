# 해외 시안 결제·문의 동선 점검 (2026-12-18)

해외 1·2탄 10곳(`onespa` `niena` `turan` `elllounge` `goongspa` `aspa` `sportmassage` `maibeauty` `otakuhair` `edenspa`)의 한국어·영어 20페이지를 점검하고, 시안을 본 매장이 바로 "진행"을 요청할 수 있는 배너를 넣었다.

## 1. 점검 결과 (2026-12-18 09:20 KST, 라이브 기준)

| 항목 | 결과 |
| --- | --- |
| 20페이지 HTTP | 전부 200 |
| 매장 CTA(카카오톡 채널·WhatsApp·예약 페이지·전화·지도·인스타) | 전 링크 200 — 죽은 링크 없음 |
| 시안 제작자에게 보내는 동선 | **없었음** (매장 자체 연락처만 있었다) |
| 가격 표기 | 페이지에 없음 (메일 본문에만 199,000원/US$149) |
| 페이앱 결제링크 | 39,000 / 69,000 / 119,000원 3종뿐 — 199,000원 없음 |

## 2. 보완 (커밋 `3232819`, `7acf43a`, `82d05a3`)

모든 페이지 `<footer>` 위에 "무료 시안 · 제작 문의" 배너를 넣었다(한국어판 한국어, `/en/` 영어).

- 199,000원 · 해외 결제 US$149 · 부가세 포함 · 유지비 월 0원
- 한국어·영어 두 개 언어 · 모바일 최적화 · 검색 등록 포함
- 버튼 3개
  1. **메일로 진행하기** — `mailto:big140730@gmail.com` (제목·본문 자동 완성: 매장명, 시안 주소, 사진·가격표, 결제 방법)
  2. **카카오톡으로 물어보기** — `https://open.kakao.com/o/sCN37U1i`
  3. **한국 발급 카드로 바로 결제** — `https://www.payapp.kr/L/z4qfCC` (199,000원)
- "한국 밖에서 발급한 카드는 회신 주시면 결제 방법을 함께 정하겠습니다" 안내
- 상단 시안 안내 바에 `제작 문의 →` / `Start your page →` 링크(`#offer`)

## 3. 페이앱(PayApp) 해외 결제 — 실제 페이지에서 확인한 사실

| 확인한 곳 | 내용 |
| --- | --- |
| `seller.payapp.kr/c/config` 결제 설정 | 결제수단은 신용카드·휴대전화·계좌이체·가상계좌·카카오페이·네이버페이·스마일페이·애플페이·페이코·위챗페이·내통장결제·토스페이. **해외결제/해외카드 항목 없음** |
| `seller.payapp.kr/g/link_reg` 결제링크 생성 | 결제 방식 선택이 **"국내결제(원화:KRW)" 하나뿐** |
| 결제 페이지 `payapp.kr/L/...` | 연락처(휴대전화, `0101234XXXX` 형식) 입력 필수 |
| 페이앱 고객센터(2026-12-17 갱신) | "페이앱에서는 현재 해외결제 서비스를 제공하고 있지 않습니다", "해외 신용카드(VISA/MASTER/AMEX 등)는 현재 이용이 불가합니다" |
| 공지 486 (2025-02-28) | 해외결제 서비스 일시 중단(해외 매입사 매입 거절) — 이후 복구 공지 없음 |

→ **해외 발급 카드는 페이앱으로 받을 수 없다.** 그래서 해외 매장에는 ① 메일·카톡 회신으로 확정 → ② 결제 방법 회신 안내를 기본 동선으로 두고, 한국 발급 카드 보유자용으로 199,000원 결제링크를 함께 걸었다. 페이앱 결제 페이지는 한국어 전용이라 영문 결제 화면은 만들 수 없다.

## 4. 199,000원 결제링크

- `https://www.payapp.kr/L/z4qfCC` — 상품 "한장 해외 매장 시안 · 원페이지 제작 (199,000원)", 상점명 "한장 (컴퍼니jun)", 등록 2026-12-18 09:41 KST
- 결제완료 안내: "big140730@gmail.com 으로 매장 사진과 가격표를 보내주시면 3일 안에 완성본 주소를 보내드립니다."

## 5. 재검증 명령

```bash
python3 tmp/hanjang_intl/verify_intl.py    # 5곳: 브랜드 0/0, 링크 200
python3 work_intl2/verify_intl2.py         # 5곳: 브랜드 0/0, noindex, 초안 본문
```

두 검증기 모두 시안 페이지의 `한장` 문자열 0건을 조건으로 하므로, 앞으로 페이지를 고칠 때 본문·주석에 `한장`을 넣으면 발송 전 검증이 실패한다.

## 6. 저녁 보완 — 결제 경로 분리 문구 (2026-12-18 19시)

해외 발급 카드로는 페이앱이 결제되지 않는데 배너의 가격 줄이 `199,000원 · 해외 결제 US$149`로 한 줄에 붙어 있어 오해가 남을 수 있었다. 20페이지(10곳 × 한·영) 배너를 두 경로로 나눠 고쳤다.

- **한국어판**
  - `국내 카드 199,000원` — 한국 발급 카드 · PayApp 바로 결제 · 부가세 포함
  - `해외 결제 US$149` — 해외 발급 카드(VISA·Mastercard·AMEX)는 PayApp 결제 불가 — 메일·카톡으로 회신 주시면 PayPal 인보이스 또는 해외송금을 안내
  - 버튼 아래: `국내 카드 결제(PayApp): 199,000원 결제 페이지` / `해외 카드 결제(US$149): 메일·카톡 회신 → PayPal 인보이스 또는 해외송금 안내`
- **영문판**
  - `US$149` — card issued outside Korea — reply by email or KakaoTalk and we send a PayPal invoice or bank-transfer details
  - `₩199,000` — card issued in Korea — pay on PayApp · VAT included
  - 버튼 아래: `Card issued in Korea only — pay on PayApp: pay ₩199,000` / `Card issued outside Korea (US$149): VISA, Mastercard and AMEX cannot be used on PayApp — reply by email or KakaoTalk for a PayPal invoice or bank transfer`
- 메일 버튼에 자동으로 채워지는 `결제 방법` 줄도 `국내 카드(PayApp) / 해외 카드(PayPal 인보이스) / 해외송금 중 ( )`(영문 `Korean card (PayApp) / PayPal invoice / bank transfer ( )`)로 바꿨다.
- 판매자 관점의 수취 방법 비교는 `documents/hanjang_20261218/intl_payment_options_20261218.md`에 정리했다.

## 7. 밤 보완 — PayPal 비즈니스 계정 개설 후 배너 문구 (2026-12-18 23시)

2026-12-18 22:16 KST PayPal 비즈니스 계정(`big140730@gmail.com`, 상호 `컴퍼니(jun)`, 사업자번호 106-40-74733, 기본 통화 USD)을 개설하고 카카오뱅크(`3333-03-9048385`) 계좌 연결을 신청했다(소액입금 확인은 2026-12-23 10:00 예약 — 계좌 인증은 아직 완료 전).

- 20페이지 배너의 「해외 결제 US$149」 줄을 **PayPal 비즈니스 인보이스 즉시 발송**으로 바꿨다 — 메일 big140730@gmail.com 또는 카톡(open.kakao.com/o/sCN37U1i)으로 요청하면 PayPal 비즈니스 인보이스(카드·PayPal 결제 링크)를 바로 보낸다.
- 한국어·영어 모두 해외 결제 항목을 첫 줄로 올리고, 국내 카드 199,000원(PayApp `z4qfCC`)은 그 아래에 두었다.
- 메일 버튼의 자동완성 본문 결제 방법 줄도 `해외 카드(PayPal 비즈니스 인보이스 즉시 발송) / 국내 카드(PayApp) / 해외송금 중`(영문 `PayPal business invoice (sent immediately) / Korean card (PayApp) / bank transfer`)으로 바꿨다.
- **paypal.me 링크는 만들지 않았다**(확인된 것이 없음). 페이지에는 `paypal.com` 링크를 넣지 않고, 계정 메일과 카톡으로 요청받아 인보이스를 보내는 동선만 둔다.
- `한장` 브랜드 문자열은 20페이지 모두 0건 유지. `verify_intl.py` / `verify_intl2.py`의 브랜드 0건·noindex·언어링크 조건은 그대로다.
