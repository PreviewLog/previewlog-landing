# 결정 기록 (Decisions)

## 2026-12-01 — 설치 파일 SHA-256 체크섬 공개와 갱신 자동화

- **체크섬 출처**: `updates/latest.json`에는 Tauri 업데이터용 Ed25519 서명만 있고 DMG 체크섬은 없습니다. 운영에 실제로 서빙되는 DMG(`/download/mac`이 가리키는 파일)를 받아 계산합니다.
  - v0.1.53 (`PreviewLog_0.1.53_aarch64.dmg`, 414MB): `7d8c1e67582d06a63064b72bcfa8b400b22e6a5ba86b9c8a8c5de78299b43d32`
- **표기 위치**: `install.html`의 "02 파일 다운로드" 단계 뒤, Windows 안내 앞에 `notice-box#checksum`으로 둡니다. 검증 명령(`shasum -a 256 …`)과 값, 불일치 시 문의 안내를 함께 적습니다.
- **갱신 자동화(`scripts/update_checksum.py`)**: 릴리스마다 손으로 적으면 값이 옛 버전에 머무르기 쉽습니다. 운영 `latest.json`의 버전과 `/download/mac`이 가리키는 파일을 함께 읽어 버전·파일명·해시를 한 번에 맞춥니다.
  - `--dmg <경로>`로 이미 받아 둔 파일을 쓸 수 있고, `--check`는 쓰지 않고 최신인지만 알립니다(배포 전 점검용).
  - **이 환경의 python 은 인증서 번들이 없어 `urllib` 이 SSL 검증에서 막힙니다.** 네트워크 호출은 `curl` 로 합니다. `scripts/generate_sitemap.py`는 네트워크를 쓰지 않아 해당되지 않습니다.
- **표기 스타일(`subpages.css`)**: 64자 해시가 모바일에서 넘치지 않도록 `#checksum code`에 `overflow-wrap: anywhere`와 `word-break: break-all`을 주고, 값은 `user-select: all`로 한 번에 선택되게 합니다.
- **릴리스할 때**: 새 버전을 올린 뒤 `python3 scripts/update_checksum.py`를 돌리고 배포합니다. `--check`가 실패하면 표기가 옛 버전이라는 뜻입니다.

## 2026-12-01 — 구조화 데이터의 출시 상태를 바로잡는다 (PreOrder → InStock)

- **오류**: 구조화 데이터를 처음 넣을 때 두 Offer 의 `availability`를 `PreOrder`로 적었습니다. 그러나 같은 날 macOS 정식 출시(v0.1.53)가 반영되어 페이지는 "정식 출시 · macOS"를 표시하고 다운로드 버튼도 열려 있었습니다. 페이지 내용과 구조화 데이터가 어긋난 채로 배포되어 있었습니다.
- **수정**: 두 Offer 모두 `https://schema.org/InStock`으로 바꾸고, 출시된 제품에 맞는 항목을 더했습니다.
  - `softwareVersion: "0.1.53"`
  - `downloadUrl: https://previewlog.bldnex.com/download/mac`
  - `releaseNotes: https://previewlog.bldnex.com/changelog`
- **재발 방지**: `availability`·`softwareVersion`은 페이지의 출시 문구·`changelog.html`의 LATEST 버전과 함께 움직입니다. 출시 상태나 버전을 바꿀 때 `index.html`의 JSON-LD도 같이 고칩니다. 구조화 데이터가 페이지 내용과 다르면 검색엔진 정책 위반입니다.

## 2026-12-01 — 네이버 수집 준비: `robots.txt` 에 Yeti 명시

- **배경**: 네이버 서치어드바이저 소유권 확인에 이어 웹페이지 수집을 요청하기 전, 크롤러 접근을 점검했습니다.
- **기존 상태로도 허용**되어 있었습니다(`User-agent: *` + `Allow: /`). 차단 요소는 없었습니다.
- **Yeti 블록을 따로 명시**했습니다. robots.txt는 **가장 구체적인 `User-agent` 블록만 적용**하므로, `Yeti` 블록을 만들면 Yeti는 `*` 블록을 보지 않습니다. 따라서 블록 안에 `Allow: /`를 반드시 함께 둡니다(비워두면 의도와 달라질 수 있음). 동작은 기존과 같고, 서치어드바이저 진단에서 허용 의도가 분명해지는 것이 목적입니다.
- `Sitemap:` 줄은 `User-agent` 블록에 속하지 않는 전역 선언이라 위치를 바꾸지 않았습니다.
- **배포 직후 운영 도메인에서 한동안 구버전이 보였습니다.** Worker 프록시 경로의 Cloudflare 엣지 캐시 때문이며, ETag는 이미 새 파일과 같았고 수십 초 뒤 정상 반영됐습니다. 배포 직후 검증에서 구버전이 보이면 잠시 뒤 다시 확인합니다.
- **콘솔 작업 완료(2026-12-01)**: 소유확인 → 사이트맵 제출(`/sitemap.xml`) → 웹페이지 수집 요청(8개 URL)을 모두 진행했습니다. 색인 반영은 네이버 처리 대기이며 수일이 걸립니다.
  - 요청한 URL: `/`, `/install`, `/requirements`, `/business`, `/changelog`, `/refund`, `/privacy`, `/terms`.
  - 제외: `/404`(noindex), `/refund-policy`(→ `/refund` 301·canonical).

## 2026-12-01 — 검색엔진 최적화 3차: 운영 감사, 정적 에셋 캐시(`_headers`), 네이버 소유권 확인

- **운영 Lighthouse 감사(모바일)**: `/`와 `/requirements` 모두 **SEO·접근성·모범사례 100점, 실패 0건**(각 57건·54건 통과). 성능 실측은 **LCP 684ms, CLS 0.00**입니다.
- **정적 에셋 캐시(`site/_headers` 신설)**: 모든 정적 파일이 Cloudflare Pages 기본값인 `public, max-age=0, must-revalidate`로 나가고 있어 재방문마다 조건부 요청(304) 왕복이 발생했습니다.
  - `/assets/*`·`/favicon.ico`·`/favicon.png`에 `public, max-age=86400, stale-while-revalidate=604800`을 적용했습니다. 같은 이름으로 이미지를 교체한 이력이 있어(2026-10-14 스크린샷 교체) 1년 `immutable`은 쓰지 않았습니다.
  - **CSS·JS·HTML은 기본값을 유지합니다**. 파일명에 해시가 없어 캐시를 늘리면 새 HTML과 옛 CSS가 섞일 수 있습니다. ETag 304로 충분히 빠릅니다.
- **네이버 서치어드바이저 소유권 확인**: `index.html`에 `<meta name="naver-site-verification" content="536088fb…">`을 추가하고 배포했습니다. 루트 페이지에만 둡니다.
- **Lighthouse의 이미지 제안은 따르지 않습니다**: `ImageDelivery`가 로고 450×150 → 150×50, `read-only-share` 846×946 → 670×749로 줄이라고 제안하지만, 이는 **DPR을 고려하지 않은 1x 기준**입니다. 지금 해상도는 레티나 대응을 위한 의도적 선택이며, 따르면 고DPI 화면에서 흐려집니다. 추정 절감도 FCP·LCP 모두 0ms입니다.
- **남은 렌더 블로킹**: `landing.css`(자체 필수 CSS)와 Google Fonts CSS 2건, FCP 추정 절감 62ms입니다. 폰트를 self-host 하거나 CSS를 인라인하면 줄일 수 있으나 유지보수 비용이 더 커 보류합니다.

## 2026-12-01 — 사이트맵을 손으로 고치지 않고 생성한다 (`scripts/generate_sitemap.py`)

- **배경**: `sitemap.xml`을 손으로 유지해 왔습니다. 페이지가 늘거나 `lastmod`가 바뀔 때 갱신을 빠뜨리기 쉬운 구조였습니다.
- **생성 규칙**: 페이지가 스스로 선언한 내용만 근거로 삼습니다.
  - `site/*.html`을 훑어 `<link rel="canonical">` 값을 URL로 씁니다. 같은 canonical이 여러 번 나오면 한 번만 싣습니다.
  - `<meta name="robots" ... noindex ...>`가 있으면 제외합니다.
  - `_redirects`의 리다이렉트 출발지(`.html` 유무 모두)는 제외합니다.
  - `lastmod`는 git의 마지막 커밋 날짜(`%cs`)를 쓰고, 커밋되지 않은 변경이 있으면 파일 수정 날짜를 씁니다.
  - `priority`·`changefreq`는 스크립트 안 `HINTS` 표에서 경로별로 지정하고, 표에 없으면 `0.5 / monthly`를 씁니다. 출력은 priority 내림차순 → URL 순으로 정렬합니다.
- **현재 결과(8개 URL)**: `/`(1.0) · `/install`·`/requirements`(0.8) · `/business`·`/changelog`·`/refund`(0.7) · `/privacy`·`/terms`(0.5).
  - 제외 2건: `404.html`(noindex·canonical 없음), `refund-policy.html`(`_redirects` 출발지·noindex). 두 건 모두 조건이 이중으로 걸립니다.
  - 기존 수동 사이트맵과 **URL 집합은 동일**하며, 정렬 순서만 바뀌었습니다.
- **사용법**: `python3 scripts/generate_sitemap.py`로 갱신하고, `--check`를 주면 쓰지 않고 현재 파일이 최신인지만 알립니다(배포 전 점검용).
- **페이지를 추가할 때**: canonical만 올바로 넣으면 자동으로 실립니다. 우선순위를 따로 주려면 `HINTS`에 한 줄 더합니다.

## 2026-12-01 — 브랜드 로고 표시용 에셋 분리 (전 페이지 340KB 절감)

- **문제**: 헤더·푸터가 2172×724 로고 원본(357KB)을 `width="150"`(모바일 132px, 서브페이지 모바일 120px)로 축소 표시하고 있었습니다. 10개 페이지 전부에서 표시 크기의 약 14배 해상도를 내려받던 셈입니다.
- **표시용 에셋 신설**: 최대 표시 폭 150px의 3배(레티나 3x)인 **450×150**으로 리사이즈해 두 벌을 둡니다.
  - `previewlog-logo-light-450.webp` — **무손실**(`cwebp -lossless -z 9`) 16.9KB. 손실 q90은 8.7KB였으나 로고는 글자 가장자리 선명도가 중요하고 차이가 8KB에 불과해 무손실을 택했습니다.
  - `previewlog-logo-light-450.png` — 폴백 29.0KB.
  - 원본 `previewlog-logo-light.png`는 **삭제하지 않고 보존**합니다. OG 이미지 생성 등 고해상도가 필요한 작업의 소스이며, `index.html` JSON-LD의 `Organization.logo`도 원본 URL(2172×724)을 그대로 가리킵니다.
- **적용**: 10개 HTML(`404.html` 포함)의 로고를 `<picture>` + `<source type="image/webp">` + PNG `<img>` 폴백으로 교체했습니다.
  - CLS 방지를 위해 없던 `height` 속성을 추가했습니다(로고 비율 정확히 3:1 → `150×50`, 푸터 `140×47`).
  - `.brand picture`·`.site-footer picture`에 `display: block`을 추가했습니다(`landing.css`).
  - 기존 `><img` 줄바꿈 트릭은 `picture`를 블록으로 만들며 불필요해져 일반 들여쓰기로 정리했습니다.
- **효과**: 첫 화면 이미지 합계 **859.9KB → 97.3KB (89% 감소)**. 서브페이지는 1장당 로고만으로 **339.6KB** 절감됩니다.
- **검증**: 데스크톱에서 렌더 150×50 / natural 450×150 = 정확히 3.00x, 모바일 390px에서 120×40 = 3.75x로 레티나 선명도를 확보했습니다. 네트워크에서 WebP만 받고 PNG 요청은 발생하지 않음을 확인했습니다.
- **참고**: `previewlog-logo-dark.png`(258KB)는 현재 어느 HTML·CSS에서도 참조하지 않습니다.

## 2026-12-01 — 이미지 WebP 전환(LCP 개선)과 HTML 404 페이지 신설

- **스크린샷 WebP 전환(`index.html`, `landing.css`)**: 앱 화면·출력물 캡처 4종을 `cwebp -q 82 -m 6`으로 WebP 변환하고 `<picture>` + `<source type="image/webp">` + PNG `<img>` 폴백 구조로 교체했습니다.
  - 합계 1,026KB → 187KB(**82% 감소**). LCP 이미지 `cut-summary`는 345KB → 43KB.
  - 품질 검증: 원본과 q82를 동일 영역(텍스트·타임코드 밀집부) 크롭 비교해 가독성 저하가 없음을 확인했습니다. PNG 원본은 폴백용으로 계속 보관합니다.
  - 기존 `width`/`height`/`loading`/`fetchpriority` 속성은 그대로 유지하고, `.capture-panel picture`·`.output-capture picture`에 `display: block`을 추가해 인라인 여백이 생기지 않게 했습니다.
  - LCP 이미지에 `<link rel="preload" as="image" type="image/webp" fetchpriority="high">`를 추가했습니다(`type` 지정으로 WebP 미지원 브라우저는 내려받지 않음).
- **404 페이지 신설(`site/404.html`)**: 기존에는 존재하지 않는 주소로 들어오면 Worker가 `{"error":"not found"}` JSON을 그대로 노출했습니다(상태 코드 404 자체는 정상이라 색인 문제는 아니었고, 방문자 경험·신뢰도 문제).
  - 서브페이지 레이아웃(`landing.css` + `subpages.css`)을 따르며 홈·설치·요구사항·변경사항·기업 구매·환불 정책 6개 복귀 링크와 지원 이메일을 안내합니다.
  - 임의 깊이 경로에서 서빙되므로 CSS·이미지·링크를 모두 **절대 경로**로 작성합니다(상대 경로 금지).
  - 색인 대상이 아니므로 `robots: noindex, follow`를 넣고 `sitemap.xml`에는 넣지 않습니다.
  - `notice-box` 내부 링크에 링크 스타일이 없어 복귀 링크가 본문처럼 보이던 문제를 `.notfound-page` 한정 규칙으로 해결했습니다(`subpages.css`).
- **Worker 404 분기(`previewlog-license-server`, `src/index.ts` 최종 fallback)**: 어느 라우트에도 걸리지 않는 요청 중 `GET`/`HEAD` + `Accept: text/html`이고 `/api/`·`/admin/`로 시작하지 않으면 Pages의 `/404.html`을 가져와 404 상태로 반환합니다. Pages 접근 실패 시 인라인 최소 HTML로 대체하고, API·관리자 네임스페이스는 기존 JSON을 유지합니다(데스크톱 앱과 스크립트가 본문을 파싱하므로).
  - 회귀 테스트 `server/test/not_found_page.test.ts` 4건 추가. Worker 전체 214건 통과, `tsc --noEmit` 통과.
- **보류**: 헤더·푸터 로고가 전 페이지에서 2172×724 PNG 357KB 원본을 150px 폭으로 표시합니다. 리사이즈·WebP 전환 시 모든 페이지에서 추가 절감이 가능하나 이번 범위에서는 제외했습니다.

## 2026-12-01 — 검색엔진 최적화 2차: 구조화 데이터(JSON-LD)·전 페이지 소셜 메타·OG 전용 이미지

- **구조화 데이터(`index.html`)**: `schema.org` JSON-LD `@graph`로 `Organization`(BLDNEX), `WebSite`, `WebPage`, `SoftwareApplication`, `FAQPage` 5개 노드를 선언했습니다.
  - `SoftwareApplication`: `applicationCategory: MultimediaApplication`, `operatingSystem: macOS 15 Sequoia 이상 (Apple Silicon)`, 내보내기·분석 기능 6종 `featureList`, `softwareHelp`(설치 안내) 연결.
  - `offers`: 14일 무료 체험(`0 KRW`)과 얼리버드 연간 구독(`132000 KRW`, `priceValidUntil: 2027-02-28`) 2종을 가격 카드 표기와 동일하게 선언하고, 미출시 상태이므로 `availability`는 `PreOrder`로 표기합니다.
  - `FAQPage`: 페이지에 실제로 노출되는 FAQ 7개 문답을 그대로 사용합니다(본문과 불일치 시 구조화 데이터 위반이므로 FAQ 수정 시 함께 갱신).
  - 근거 없는 `aggregateRating`·`review`는 선언하지 않습니다.
- **BreadcrumbList(하위 7개 페이지)**: `PreviewLog → 해당 페이지` 2단 경로를 JSON-LD로 선언했습니다.
- **소셜 메타 전면 적용**: 기존에 `index.html`에만 있던 Open Graph·Twitter Card를 `requirements`·`install`·`changelog`·`business`·`refund`·`terms`·`privacy` 7개 페이지에 추가했습니다. 각 페이지의 `title`·`description`·canonical URL을 그대로 사용합니다.
- **OG 전용 이미지 신설**: 비율이 맞지 않던 로고 원본(2172×724) 대신 흰 배경에 로고를 배치한 `site/assets/brand/og/og-default.png`(1200×630)를 생성해 전 페이지 `og:image`·`twitter:image`로 사용하고, `og:image:width/height/alt`와 `og:locale=ko_KR`을 명시했습니다. Twitter Card는 `summary` → `summary_large_image`로 전환했습니다.
- **중복 색인 차단**: `/refund`로 301되는 앱 연동용 사본 `refund-policy.html`에 `robots: noindex, follow`를 추가했습니다(canonical은 기존대로 `/refund` 유지).
- **사이트맵**: 8개 URL의 `lastmod`를 `2026-12-01`로 갱신했습니다.
- **보류**: 내부 링크의 `./*.html` 표기는 운영에서 클린 URL로 308 리다이렉트됩니다. 클린 URL 직접 링크로 바꾸면 리다이렉트 1홉을 줄일 수 있으나 로컬 `file://` 미리보기가 깨지므로 이번 작업에서는 변경하지 않았습니다.

## 2026-11-25 — 사업장 이전에 따른 판매자 표시정보 갱신

- 사업자등록번호는 유지하고 주소를 `경기도 이천시 경충대로2762번길 29-107, 102-가16호(관고동, 삼승)`으로 갱신했습니다.
- 통신판매업 신고번호를 `2026-경기이천-0808`으로 갱신했습니다.
- 법적 페이지 4종에 반영하고 Cloudflare Pages 운영본에서 확인했습니다.

## 2026-11-17 — 섹션 간 중복 완전 해소 (A안: `02` 하단 6칸 아코디언 제거 + FAQ 중복 정리)
- **배경**: `index.html` 내에서 프록시 생성, 화자 분리, 대사 편집, 로컬 보안, 분석 시간 수치가 여러 섹션(`01`, `02` 상단 카드, `02` 하단 6칸 아코디언, `03`, `FAQ`)에 걸쳐 3~4회 반복 노출되던 문제를 해소하기 위해 사용자 선택(A안 + FAQ 중복 정리)을 반영했습니다.
- **반영 범위 (`site/index.html`)**:
  - **Hero 리드 & 캡처 캡션**: 기존 유지.
  - **01 / SHARE & EXPORT (`#outputs`)**: 효용 중심 3개 카드(`검토본 — 전체 촬영본 파악`, `선택본 — OK 컷과 핵심 대사 정리`, `가편집 타임라인과 자막`) 유지.
  - **02 / YOUR REVIEW WORKFLOW (`#features`)**: 상단 3단 카드(`01 / PROXY & SCENE`, `02 / SPEAKER & SEARCH`, `03 / EDIT & QC`)만 깔끔하게 유지하고, 상단 카드 및 타 섹션과 100% 중복되던 하단 6칸 아코디언(`<details class="advanced">`)을 제거했습니다.
  - **03 / LOCAL BY DEFAULT (`#requirements`)**: 로컬 보안과 사양·분석 소요 시간 요약 담당.
  - **FAQ 중복 정리**:
    - 바로 위 `03` 사양 패널의 `분석 시간` 줄과 중복되던 FAQ 1번("촬영본 1시간을 분석하는 데 시간이 얼마나 걸리나요?")을 제거.
    - 본문 `02` 상단 카드와 겹치던 화자 분리·대사 수정 일반 설명 대신, 본문에서 다루지 않은 실무 심화 질문 2가지(**"여러 대의 마이크를 쓴 다채널 촬영본이나 외부 전사 파일도 쓸 수 있나요?"**, **"옵션을 바꿔 다시 분석하거나 재전사하면 수정한 내용이 날아가나요?"**)로 재구성하여 본문과의 중복을 완전히 없앴습니다.

## 2026-11-04 — 공식 고객지원 이메일(`support@bldnex.com`) 전환 및 반영
- **배경**: Cloudflare Email Routing을 통해 `bldnex.com` 도메인 메일(`support@bldnex.com`, `billing@bldnex.com`, `contact@bldnex.com`, `sk@bldnex.com`)이 개설됨에 따라, 기존 임시 Gmail 주소(`bldnex.dev@gmail.com`)를 공식 고객지원 주소인 `support@bldnex.com`으로 전환했습니다.
- **반영 범위**:
  - `site/index.html` (FAQ 고객지원 안내), `site/terms.html`, `site/privacy.html`, `site/refund.html`, `site/refund-policy.html`의 고객지원 이메일 표기 및 `mailto:` 링크를 `support@bldnex.com`으로 일괄 변경했습니다.

## 2026-11-03 — 해상도·포맷별 예상 분석 소요 시간 표(촬영본 1시간 기준, M1 Max 32GB / M5 Max 36GB) 추가
- **배경**: 사용자가 촬영본 1시간(60분) 분량에 대해 화면 설명과 음성 전사·화자 분리를 모두 실행했을 때의 해상도·코덱(720p/1080p/2160p, H.264/ProRes) 및 칩셋(Apple M1 Max 32GB, Apple M5 Max 36GB)별 실측·추정 소요 시간 데이터를 제공했습니다.
- **반영 범위**:
  - `site/requirements.html`: `02 / ANALYSIS TIME ESTIMATES (예상 분석 소요 시간 — 촬영본 1시간 기준)` 섹션(`#analysis-time`)과 6행 비교 표를 신설했습니다.
  - `site/index.html`: `03 / LOCAL BY DEFAULT` 사양 패널에 프록시 기준을 주 표기로, 원본 기준을 괄호 표기로 한 `분석 시간` 요약 항목(`프록시(720p) 1시간당 약 3~16분 (1080p~4K 원본 약 5~45분 · M5 Max~M1 Max 기준)`) 및 상세 표 이동 링크(`./requirements.html#analysis-time`)를 추가하고, FAQ 최상단에 `"촬영본 1시간을 분석하는 데 시간이 얼마나 걸리나요?"` 질문을 신설했습니다.

## 2026-11-02 — 사이트 전체 타이포그래피 스케일(`--text-*` 디자인 토큰) 통합 및 위계 정돈
- **배경**: 기존 `landing.css` 및 `subpages.css`에서 최소 14px 규칙을 맞춘 뒤 본문 설명과 보조 캡션·배지가 모두 `14px`로 평준화되어 위계가 약해졌고, 제목 크기 또한 `18px / 19px / 20px / 22px / 24px / 25px / 26px / 28px / 29px / 36px` 등 임의의 수치가 파편화되어 있었습니다.
- **결정 및 반영 내용 (`site/landing.css`, `site/subpages.css`)**:
  - `:root`에 최소 `14px` 규칙을 준수하는 9단계 타이포그래피 스케일 토큰을 정의해 메인 및 하위 7개 페이지 전체에 일관되게 적용했습니다.
    - `--text-xs (14px)`: 아이브로우(`.eyebrow`), 배지(`.file-type`, `.qc-tags`), 보조 캡션(`.fine`), 푸터 및 법적 고지
    - `--text-sm (15px)`: 카드 본문(`.export-list p`, `.workflow-grid p`, `.advanced p`, `.compatibility-grid p`), FAQ 답변, 사양 표, 버튼 및 메뉴
    - `--text-base (16px)`: 섹션 리드 문단(`.section-heading > p`), 아코디언 요약 제목(`summary`), 세부 기능 소제목(`.advanced b`, `.notice-box b`)
    - `--text-lg (18px)`: 히어로 리드 문구(`.lede`)
    - `--text-xl (20px)`: 카드 제목(`h3`), 사양 패널 제목(`.spec-panel h3`), 약관·요구사항 소제목(`.legal-doc h3`) 일원화
    - `--text-2xl (24px)`: 서브페이지 섹션 제목(`.legal-doc h2`, `.requirements-section-heading h2`, `.format-box h2`, `.guide-grid h2`) 일원화
    - `--text-3xl (clamp(28px, 3vw, 38px))`: 메인 섹션 제목(`h2`) 및 하단 배너 제목(`.download-card h2`)
    - `--text-4xl (clamp(32px, 4vw, 48px))`: 서브페이지 히어로 제목(`.subpage-hero h1`) 및 가격 표기(`.pricing-grid h3`)
    - `--text-hero (clamp(34px, 4.5vw, 56px))`: 메인 히어로 헤드라인(`.hero h1`, 과도했던 66px 상한을 56px로 정돈해 2줄 국문 밸런스 개선)

## 2026-11-02 — 앱 최신 업그레이드 기능(검토본·선택본, XML·Word·PDF 출력, 온디바이스 화자 분리, 대사·TC 정밀 편집, 프록시 생성, 검토 이어받기) 반영 (A안: 사전 공개 유지)
- **배경**: 데스크톱 앱이 최근 업그레이드되면서 공식 출력 문서 용어가 `검토본`·`선택본`으로 개편되고, Word(`.docx`)·PDF·FCP7 XML(v5) 러프컷 타임라인 출력, 로컬 AI 화자 분리 및 화자 검토 패널, 대사·타임코드 정밀 편집(줄 분할·병합·추가, 단어 일괄 치환), 편집용 프록시 자동 채택·생성, 재분석 시 검토 이어받기 기능이 탑재되었습니다. 또한 화자 분리 모델 통합으로 기본 전사 번들 용량이 약 610 MB로 변경되었습니다.
- **적용 범위 (사용자 선택 A안)**:
  - 출시 알림 받기(사전 공개) 상태와 기존 캡처 이미지 파일은 유지하되(새 캡처 이미지는 추후 별도 제공 예정), 사이트 전반의 기능·용어·사양을 최신 코드 및 문서 기준으로 전면 반영했습니다(로컬 반영 후 검토).
- **세부 변경 내역**:
  - `site/index.html`:
    - **메타 태그 & 히어로 리드(`.lede`)**: 촬영 원본·프록시 지원, 화자별 한국어 대사, Word·PDF 문서 및 Premiere·Resolve 편집 타임라인(XML) 내보내기를 명시.
    - **01 / SHARE & EXPORT (`#outputs`)**: 헤드라인을 `"프리뷰 문서부터 가편집 타임라인까지, 필요한 형식으로 바로 넘기세요."`로 정돈해 공유 문서(`검토본`/`선택본`)와 가편집 타임라인(`XML`) 직행의 두 가지 핵심 효용을 자연스럽게 전달. 탭 버튼 및 캡처 설명을 `검토본` / `선택본`으로 변경하고 출력 카드 3종을 ① `검토본 (HTML · PDF · Word)`, ② `선택본 (HTML · PDF · Word · CSV · XML, 컷과 대사·컷만·대사만 3종 양식)`, ③ `타임라인 · 자막 · 마커 (XML · SRT · VTT · CSV, FCP7 V1/V2 시퀀스 및 카메라 타임코드 DF/NDF 지원)`으로 개편.
    - **02 / YOUR REVIEW WORKFLOW (`#features`) — 헤드라인 자연화 및 메인 3단 카드·하단 6종 세부 기능 역할 분리**:
      - 섹션 헤드라인을 번역투였던 `"자동으로 정리하고, 내 판단으로 다듬으세요."`에서 `"초안은 AI가 빠르게 정리하고, 중요한 대사와 컷만 손쉽게 골라내세요."`로 변경.
      - 상단 메인 카드: ① `01 / PROXY & SCENE (프록시 준비와 장면 자동 정리 — 원본 투입·_Proxy.mov 생성·장면 분할·중복 컷 묶기·화면 설명)`, ② `02 / SPEAKER & SEARCH (온디바이스 화자 분리와 통합 탐색)`, ③ `03 / EDIT & QC (정밀 대사 편집과 품질 경고 확인)`.
      - 하단 `<details class="advanced" open>` (`실무 작업 시간을 줄여주는 6가지 디테일`): 상단 카드와 문장 중복 없이 3×2 그리드 6개 항목(① 화자 검토 패널과 전사 교체, ② 편집용 프록시(`_Proxy.mov`) 사양, ③ 인접 줄 밀어내기 타임코드 편집, ④ 다채널 오디오 선별·재전사, ⑤ 맞춤형 선택본 양식과 TC 기준, ⑥ 재분석 시 검토 이어받기)으로 정리.
    - **03 / LOCAL BY DEFAULT & 04 / TRY IT WITH YOUR FOOTAGE & FAQ**:
      - `03 (#requirements)` 헤드라인을 `"외부 업로드 걱정 없이, 내 Mac 안에서 안전하게 처리합니다."`로, `04 (#pricing)` 헤드라인을 `"14일 동안 충분히 써보고, 마음에 들 때 시작하세요."`로 다듬어 연속되던 '촬영본' 반복을 없애고 섹션별 핵심 가치를 명확히 전달.
      - 로컬 처리 범위에 AI 화자 분리와 편집용 프록시 생성을 명시하고, 본문과 문장이 겹치지 않도록 FAQ를 실무 도입 질문 중심(프록시 NLE 편집 호환 여부, 다인 인터뷰·다채널 화자 분리, AI 전사·타임코드 수정 범위 및 검토 이어받기, XML·자막·마커 연동)으로 차별화.
  - `site/requirements.html`:
    - **시스템 요구사항 표**: 저장 공간 내 `음성 전사·화자 분리 모델 약 610 MB` 반영, 권장 입력에 원본 폴더 및 카메라 프록시 자동 채택·앱 내 편집용 프록시 생성 지원 명시.
    - **02 / MEDIA FORMATS & PROXY WORKFLOW**: **편집용 프록시 자동 채택 · 생성** 항목을 독립 소제목으로 신설해 카메라 프록시 검증 채택 및 `Proxies/*_Proxy.mov`(H.264 + 24-bit 다채널 PCM) 생성 사양을 명시.
    - **03 / EDITORIAL EXPORTS**: 기존 2개 카드(SRT·VTT, CSV)에 `XML (FCP7 xmeml v5) — 편집 타임라인 (선택본)` 및 `DOCX · PDF · HTML — 검토본 · 선택본 문서` 카드를 추가해 4개 카드(2×2 그리드)로 확장하고, 파일 내 타임코드와 카메라 타임코드(Source In/Out, 드롭프레임 포함) 선택 지원 및 Final Cut Pro(10/11) 사용자의 `.fcpxml` 변환(DaVinci Resolve 또는 SendToX 경유) 호환 안내를 명시.

## 2026-10-16 — 본사 사이트(bldnex.com)와의 시각적 분리를 위한 하이브리드 라이트 테마 전환
- **배경**: 본사 스튜디오 사이트(`bldnex.com`)가 딥 다크 테마(`#0a0b0d`)를 사용하고 있어, 기존 다크 배경(`#111318`)의 PreviewLog 사이트가 본사 사이트와 너무 비슷해 보인다는 피드백이 제기되었습니다.
- **결정 및 설계 방향 (하이브리드 라이트 테마)**:
  - **기본 배경 및 타이포그래피**: 페이지 기본 배경을 화이트(`#ffffff`)와 교차 섹션용 쿨그레이(`#f3f6fb`), 카드 패널(`#f7f9fc`)로 전환하고, 본문 텍스트에 딥 네이비(`#0f172a`) 및 슬레이트 그레이(`#4b586c`), 포인트 컬러에 선명한 블루(`#1d63dc`)를 적용했습니다.
  - **섹션별 명암 대비(입체감) 유지**:
    - **히어로 앱 쇼케이스(`.workspace.product-capture`) 및 출력물 캡처(`.output-gallery`)**: 실제 실행 화면(`cut-summary.png`, `dialogue-review.png`)과 출력물 캡처(`read-only-share.png`, `edit-reference.png`) 모두 색상을 인위적으로 바꾸지 않고 원본 다크 프레임(`#171b22`) 안에서 실제 색상이 그대로 또렷하게 보이도록 유지했습니다.
    - **작업 흐름(`#features`)**: 전체 폭(full-bleed) 쿨그레이(`#f3f6fb`) 교차 배경 위에 화이트 카드를 배치했습니다.
    - **가격(`#pricing`)**: `.shell` 컨테이너 좌우 배경이 잘려 보이지 않도록 섹션 배경은 화이트로 유지하고, 두 개의 가격 카드(`.pricing-grid article`)에 출시 알림 배너와 동일한 딥 네이비 그라데이션(`#162235 ~ #0f172a`, 연간 구독 카드 `#1c3558 ~ #0f172a` + `#60a5fa` 보더)을 적용해 입체감을 주었습니다.
    - **출시 알림 섹션(`.download-card`)**: 딥 네이비 스튜디오 배너(`#0f172a` ~ `#17253b`) 내부에 화이트 폼 카드(`.waitlist-card`)를 배치하여 시선 집중도를 높였습니다.
  - **로고 및 메타태그 동기화**: 메인 및 하위 페이지 총 8개 HTML의 헤더·푸터 로고를 밝은 배경용(`previewlog-logo-light.png`)으로 교체하고, `<meta name="theme-color" content="#ffffff" />`로 통일했습니다.

## 2026-10-15 — 심볼 마크 전용 파비콘 적용 (영문 표기 워드마크 제외)
- **배경**: 기존 파비콘으로 가로형 전체 로고(`previewlog-logo-light.png`, 2172×724)가 지정되어 있어 브라우저 탭에서 영문 텍스트가 축소·압축되어 시인성이 떨어지는 문제가 있었습니다. 이에 사용자 요청에 따라 영문 워드마크("PreviewLog")를 제외한 왼쪽 심볼 마크만을 파비콘으로 적용하도록 정돈했습니다.
- **반영 범위**:
  - `site/assets/brand/logos/previewlog-symbol.png`: 원본 심볼 마크(재생 큐+타임라인+코랄 플레이헤드)를 투명 배경 512×512 정사각형 캔버스 중앙에 배치한 고해상도 파비콘 에셋 생성.
  - `site/favicon.ico` 및 `site/favicon.png`: 브라우저 기본 요청 호환을 위한 멀티사이즈(16/32/48) ICO 및 루트 PNG 생성.
  - 전체 8개 HTML 페이지의 `<link rel="icon">` 경로를 `./assets/brand/logos/previewlog-symbol.png`로 갱신.
  - 제품 라이선스 서버 템플릿 연계: `server/src/legal/homepage.ts`, `checkout.ts`, `terms.ts`, `privacy.ts`, `refund_policy.ts`에 `https://previewlog.bldnex.com/assets/brand/logos/previewlog-symbol.png` 파비콘 태그 적용.
  - 관리자 페이지 연계: `server/admin/index.html`에 파비콘 태그 적용 및 `favicon.png`, `favicon.ico` 에셋 동기화.
- **파비콘 시인성 극대화 (여백 완전 제거)**:
  - 브라우저 탭 바에서 타 사이트 대비 작아 보이는 현상을 해결하기 위해, 기존 캔버스 좌우 28px 패딩을 0px로 완전히 제거하고 심볼의 가로 폭을 512px(100%) 끝까지 꽉 채워 이전 대비 약 +26% 볼륨을 확장했습니다.
  - ICO 에셋(16x16, 32x32, 48x48) 역시 가로를 100% 꽉 채우도록 재생성하여 브라우저 탭에서의 선명도와 가독성을 개선했습니다.

## 2026-10-14 — v0.1.13 최신 실행 화면 및 출력물 스크린샷 4종 교체
- **배경**: 데스크톱 앱 최신 v0.1.13 빌드 기준의 실제 실행 화면 및 출력물 스크린샷이 제공되었습니다.
- **반영 범위**:
  - `site/assets/screenshots/cut-summary.png`: 컷 요약 화면 교체 (1404x1009)
  - `site/assets/screenshots/dialogue-review.png`: 대사 검토 화면 교체 (1404x1006)
  - `site/assets/screenshots/read-only-share.png`: 읽기 전용 공유본 교체 (846x946)
  - `site/assets/screenshots/edit-reference.png`: 편집 참고 목록 교체 (851x948)
  - `site/index.html`: 변경된 이미지 크기에 맞춰 `img` 태그의 `width` / `height` 속성을 갱신하여 레이아웃 시프트(CLS)를 방지했습니다.
- **배포 및 검증**: GitHub `main`에 커밋·푸시(`5f9a908`) 후 Cloudflare Pages 프로덕션 배포(`https://14092526.previewlog-landing.pages.dev`)를 완료했습니다. 운영 도메인(`https://previewlog.bldnex.com`)에서 HTTP 200 및 이미지 4종 정상 서빙을 확인했습니다.

## 2026-10-13 — 사업자등록번호와 고객지원 전화번호 공개 정보 정합성 보완
- **배경**: 공개 법적 페이지에 고객지원 전화번호(`010-5605-0939`)와 통신판매업 신고번호는 반영되어 있었지만, 사업자등록번호(`374-02-03692`)가 빠져 있었습니다.
- **반영 범위**: `site/terms.html`, `site/privacy.html`, `site/refund.html`, `site/refund-policy.html`의 사업자 표시 정보에 사업자등록번호를 추가했습니다. 고객지원 전화번호는 `010-5605-0939`로 유지했습니다.
- **배포 및 검증**: GitHub `main`에 커밋·푸시 후 Cloudflare Pages 프로덕션 배포를 진행하고, 운영 도메인 네 개의 법적 페이지에서 사업자등록번호·통신판매업 신고번호·전화번호를 확인합니다.

## 2026-10-13 — 고객지원 대표 전화번호 반영
- **배경**: 공식 고객지원 전화번호(`010-5605-0939`)가 확인되었습니다.
- **반영 범위**:
  - `site/terms.html`, `site/privacy.html`, `site/refund.html`, `site/refund-policy.html`의 사업자 표시 정보에서 기존 "전화번호는 확인 후 추가로 공개(게시)합니다" 문구를 `전화번호: 010-5605-0939`(`tel:` 링크 포함)로 갱신했습니다.
- **배포 및 검증**: GitHub `main`에 커밋·푸시(`a340e72`) 후 Cloudflare Pages에 프로덕션 배포(`https://97052714.previewlog-landing.pages.dev`)를 완료했습니다. 운영 도메인(`https://previewlog.bldnex.com/terms`, `/privacy`, `/refund`)에서 HTTP 200 및 변경된 전화번호 정상 서빙을 확인했습니다.

## 2026-10-13 — 통신판매업 신고번호 반영
- **배경**: 공식 통신판매업 신고번호(`2026-경기여주-00296`)가 확인되었습니다.
- **반영 범위**:
  - `site/terms.html`, `site/privacy.html`, `site/refund.html`, `site/refund-policy.html`의 사업자 표시 정보에 `통신판매업 신고번호: 2026-경기여주-00296`를 명시했습니다.
  - 기존 "전화번호와 통신판매업 신고 정보는 확인 후 추가로 공개(게시)합니다" 문구를 "전화번호는 확인 후 추가로 공개(게시)합니다"로 정돈했습니다.
- **배포 및 검증**: GitHub `main`에 커밋·푸시(`95012ec`) 후 Cloudflare Pages에 프로덕션 배포(`https://eb4f10f9.previewlog-landing.pages.dev`)를 완료했습니다. 운영 도메인(`https://previewlog.bldnex.com/terms`, `/privacy`, `/refund`)에서 HTTP 200 및 변경된 통신판매업 신고번호 정상 노출을 확인했습니다.

## 2026-10-12 — 화면 분석 모델 4bit 양자화 모델 교체에 따른 웹사이트 스펙 정정
- **배경**: 제품 저장소(`previewlog`)에서 화면 분석 모델이 기존 비양자화 `Qwen3-VL-4B-Instruct`(약 8.9 GB, 피크 RSS 8.90 GiB)에서 MLX 최적화 4bit 양자화 모델인 `mlx-community/Qwen3-VL-4B-Instruct-4bit`(revision `2fd8dacb`, 약 2.9 GB, 피크 RSS 3.59~4.74 GiB)로 정식 교체되었습니다. 70장 블라인드 평가에서 60승 10패로 품질이 우수하고 프레임당 추론 속도도 약 1.7초에서 0.8초로 2배 이상 향상되었습니다.
- **웹사이트 스펙 정정**:
  - `site/index.html` (L276): 화면 분석 모델 저장공간 표기를 `약 8.9 GB`에서 `약 2.9 GB`로 정정했습니다.
  - `site/requirements.html` (L71-73): 화면 분석 모델 저장공간 표기를 `약 8.9 GB`에서 `약 2.9 GB`로 정정했습니다.
  - 음성 전사 모델(약 575 MB) 및 앱 번들(약 0.5 GB)을 포함하여 총 모델 다운로드 용량이 약 3.5 GB 수준(총 설치 약 3.9 GB 내외)으로 감소한 최신 카탈로그 실측을 일치시켰습니다.
- **배포 및 검증**: GitHub `main`에 커밋·푸시(`826e5ec`) 후 Cloudflare Pages에 프로덕션 배포(`https://ffc6f4ee.previewlog-landing.pages.dev`)를 완료했습니다. 운영 도메인(`https://previewlog.bldnex.com`, `https://previewlog.bldnex.com/requirements`)에서 HTTP 200 및 변경된 2.9 GB 표기가 즉시 정상 서비스됨을 확인했습니다.
- **메모리 표기 유지**: 4bit 도입으로 작업 세트가 약 3.8 GiB 수준으로 낮아졌으나, 제품 기획 내부 기준에 따라 8 GB 실기기 압박 테스트 전까지는 기존 권장 사양인 `최소 8 GB · 16 GB 권장` 표기를 유지합니다.

## 2026-10-09 — SEO 필수 파일(robots.txt, sitemap.xml) 신설 및 클린 canonical URL 통일
- **robots.txt**: 모든 검색엔진 크롤러 접근 허용(`Allow: /`) 및 sitemap 경로(`https://previewlog.bldnex.com/sitemap.xml`)를 명시한 `site/robots.txt`를 생성했습니다.
- **sitemap.xml**: 메인 및 6개 서브페이지의 정규 클린 URL(`/`, `/requirements`, `/install`, `/changelog`, `/refund`, `/terms`, `/privacy`)을 표준 XML 스키마로 등록한 `site/sitemap.xml`을 생성했습니다.
- **canonical URL 정합성**: 하위 7개 HTML 페이지 내 `<link rel="canonical">` 태그를 308 리다이렉트가 발생하는 `.html` 대신 실제 서빙되는 클린 URL로 통일하여 검색엔진 색인 효율을 개선했습니다.
- **Worker 프록시 연계**: `previewlog-license-server` Worker의 `isLandingRoute`에 `robots.txt`, `sitemap.xml` 및 `.xml` 확장자 프록시 라우팅을 추가하고 배포 완료했습니다.

## 2026-10-09 — 미사용 레거시 CSS 정리 (styles.css, tokens.css 삭제)
- 다크 NLE 테마 전면 개편 이전의 구 라이트 테마 시절 잔여 파일인 `site/styles.css` (41KB) 및 `site/tokens.css` (1.9KB)를 삭제했습니다.
- 8개 HTML 페이지가 모두 `landing.css` 및 `subpages.css`만을 사용하므로 기능적 영향이 없으며, 배포 번들 약 43KB를 절감했습니다.

## 2026-10-09 — Git main 브랜치 병합 (feat/real-app-screenshots Fast-forward)
- 실제 앱 스크린샷 4종 반영, 14px 텍스트 가독성 개선, 쉼표 정합성 최적화, OG 이미지 절대 경로화, 레거시 CSS 정리 작업이 완료된 `feat/real-app-screenshots` 브랜치를 `main` 브랜치에 Fast-forward 병합하고 원격 저장소(`origin/main`)에 푸시하여 저장소 기준선을 통일했습니다.

## 2026-10-09 — Cloudflare Worker /refund-policy.html 404 라우팅 예외 해결
- `previewlog-license-server` Worker의 `isLandingRoute` 및 fallback 분기에 `/refund-policy.html`을 등록하여, 해당 경로 접근 시 404 JSON 에러 대신 Pages의 `/refund` 프록시 응답(301/200)을 제공하도록 수정 및 배포 완료했습니다.
- 테스트(`test/legal_pages.test.ts`)를 추가하고 운영 환경 배포 후 HTTP 200 정상 반환을 확인했습니다.

## 2026-10-09 — 소셜 공유(Open Graph & Twitter) 이미지 절대 경로 전환
- 카카오톡, Slack, Twitter/X 등 소셜 공유 봇의 스크랩 규격에 맞추어 `site/index.html` 내 `og:image` 및 `twitter:image` 경로를 상대 경로(`content="./assets/..."`)에서 절대 URL(`https://previewlog.bldnex.com/assets/brand/logos/previewlog-logo-light.png`)로 변경했습니다.

## 2026-10-07 — 문장부호 정합성 최적화 (3단 명사 나열 쉼표 A안 적용)
- 사용자 결정(A안)에 따라 대사 검토 캡션 및 FAQ 1번 답변 내 병렬 명사 3개 나열 구조(`A와 B, C`)를 균등한 쉼표 나열(`A, B, C`)로 정돈했습니다.
  - Hero 대사 검토 캡션: `화면 설명, 대사, 품질 경고를 한곳에서 검토하세요.`
  - FAQ 1번 답변: `네. 전사, 화면 설명, 품질 경고는 검토를 돕는 보조 결과입니다.`

## 2026-10-07 — 텍스트 가독성 최적화 (최소 14px 전면 적용 및 자간·줄간격 개선)
- **최소 폰트 사이즈 14px 규칙 준수**: 랜딩(`landing.css`) 및 서브페이지(`subpages.css`) 전반에서 14px 미만(10px~13px)이던 모든 텍스트(`.eyebrow`, `.fine`, `.mono`, `.example-tag`, `.view-switch button`, `.capture-panel figcaption`, `.file-type`, `.spec-panel dl`, `.license-notes`, `.waitlist-privacy-notice`, `.footer-links` 등)을 모바일 포함 최소 14px 이상으로 일괄 상향했습니다.
- **국문 자간(Letter-spacing) 최적화**: 본문 `body`에 미세 음수 자간(`-0.012em`)을 적용해 Noto Sans KR의 단어 결속력을 높였으며, 헤드라인의 과도한 음수 자간(`-0.055em`, `-0.045em`)을 `-0.028em ~ -0.03em`으로 완화하여 한글 받침 겹침 및 답답함을 해소했습니다.
- **줄간격(Line-height) 호흡 안정화**: 헤드라인 2줄 배치 시 받침과 윗글자 간격을 고려하여 H1 줄간격을 `1.2 -> 1.25`로, H2를 `1.32`로 미세 상향하고, 작은 텍스트 줄바꿈 시 `1.6~1.7` 줄간격을 보장했습니다.
- **기호 정합성 확인**: 가운뎃점(`·`), 외부/스크롤 화살표(`↗`/`↓`/`←`), 온점 표기 규칙의 일관성을 검증했습니다.

## 2026-10-07 — 대기자 폼 버튼 디자인 토큰(블루) 원복
- 사용자 피드백에 따라 코랄 오렌지(`.button-coral`) 액센트 스타일을 제거하고, 사이트 디자인 토큰 및 전체 UI 톤과 일치하는 기본 블루 버튼(`.button`, `#327bea`)으로 원복했습니다.
- 통일된 레이블("출시 알림 받기 ↗") 및 피드백 메시지 처리는 그대로 유지됩니다.

## 2026-10-07 — 랜딩페이지 디자인 및 카피 정밀 고도화
- **CTA 버튼 스타일 및 레이블 일관화**: 대기자 폼 버튼에 `.button-coral` (코랄 오렌지 액센트 `#ea5a47`) 및 `.button-large` 스타일을 적용해 시인성을 강화하고, 레이블을 사이트 전반과 일치하도록 "출시 알림 받기 ↗"로 통일했습니다. `main.js`의 처리 상태 및 완료 피드백 메시지도 "출시 알림 신청" 어휘로 일치시켰습니다.
- **카피 디테일 통일**:
  - 결과물 포맷 태그: `SRT · VTT / CSV`의 슬래시를 가운뎃점으로 통일(`SRT · VTT · CSV`).
  - 고객지원 이메일: FAQ 5번의 대문자 링크(`BLDNEX.DEV@GMAIL.COM`)를 소문자(`bldnex.dev@gmail.com`)로 변경.
  - 무료 체험 정책 문구: 가격 카드 부가 설명을 히어로와 일치하도록 "체험 종료 후 자동 결제 없음"으로 통일.
- **레거시 코드 정리**:
  - `landing.css`에서 실제 스크린샷 도입으로 사용되지 않게 된 구 CSS 일러스트레이션(`.scene-art`, `.paper`, `.cuts-panel` 등 약 230줄) 제거.
  - `main.js`에서 구 마크업 클래스를 참조하던 미사용 `IntersectionObserver` 코드 제거.

## 2026-10-07 — 실제 캡처 버전 커밋·푸시·운영 배포
- 사용자 요청으로 `47b6cc5`를 `feat/real-app-screenshots`에 커밋·푸시하고 Cloudflare Pages production에 배포했습니다. Git main 병합은 수행하지 않았습니다.
- 배포: https://cd458d1d.previewlog-landing.pages.dev
- 운영 도메인 HTML·CSS·JS 및 캡처 PNG 4종의 HTTP 200과 로컬 파일 바이트 일치를 확인했습니다.

## 2026-10-07 — 컷 요약 기본 표시
- 사용자 요청으로 첫 화면의 기본 선택을 컷 요약으로 변경했습니다. 대사 검토는 클릭 시 표시하며 이미지 로딩 우선순위도 컷 요약에 맞췄습니다.

## 2026-10-07 — 출력물 중복 제목 제거
- 사용자 요청으로 출력물 탭 아래의 제목과 “실제 출력물 캡처” 문구를 두 화면에서 제거했습니다. 상단 탭과 캡처 표시만 유지합니다.

## 2026-10-07 — 출력물 캡처·설명 2열 배치
- 사용자 요청에 따라 왼쪽에 전환 가능한 캡처, 오른쪽에 형식별 설명을 세로 배치했습니다. 900px 이하에서는 캡처와 설명을 세로로 표시합니다.

## 2026-10-07 — 출력물 보기 전환
- 사용자 요청에 따라 읽기 전용 공유본·편집 참고 목록을 한 영역에서 버튼으로 전환합니다. 기본은 공유본이며 앱 화면 전환과 독립적으로 동작합니다. 확대 링크는 제공하지 않습니다.

## 2026-10-07 — 원본 크게 보기 제거
- 사용자 요청에 따라 앱 화면·출력물 4종의 원본 크게 보기 링크와 이미지 클릭 확대 링크를 모두 제거했습니다. 이미지와 화면 전환은 유지합니다.

## 2026-10-07 — 실제 공유본·편집 참고 목록 캡처 반영
- 사용자 제공 읽기 전용 공유본과 편집 참고 목록 PNG로 결과물 섹션의 가상 문서를 교체했습니다.
- 데스크톱 2열·모바일 1열로 두 출력물을 표시하고 원본 확대 링크를 제공합니다. 캡처 내용은 그대로 보존하며 실제 출력물 캡처임을 표시합니다.
- 이미지 링크는 PNG 원본 보기이며 다운로드 가능한 HTML/PDF 문서로 표시하지 않습니다. 기존 형식별 설명과 정책은 유지합니다. 로컬 반영, 운영 미배포.

## 2026-10-07 — 사용자 제공 실제 실행 화면 반영
- 사용자가 제공한 컷 요약·대사 검토 PNG를 첫 화면의 구성 예시 대신 사용합니다. 실제 UI 내용은 원본 그대로 보존하고 반응형 크기와 다크 프레임을 적용했습니다.
- 두 화면 전환 버튼과 새 탭에서 원본 크게 보기 링크를 제공합니다. 가상 대사·타임코드 조작 예시는 제거했으며 HTML 공유 자료 예시는 계속 예시로 표시합니다.
- 작업 브랜치: `feat/real-app-screenshots`. 운영 배포는 별도이며 이번 변경은 로컬 반영입니다.

## 2026-10-07 — 다크 랜딩 운영 배포
- 사용자 배포 요청에 따라 main `75d1751`의 정적 파일을 Cloudflare Pages production에 Direct Upload했습니다.
- 배포 URL: https://3c1c68bd.previewlog-landing.pages.dev
- 운영 도메인의 메인·푸터 페이지와 신규 CSS/JS 반영을 확인했습니다. `/refund-policy.html`의 Worker 404는 별도 경로 이슈로 기록했으며 Worker는 변경하지 않았습니다.

## 2026-10-07 — main 병합 및 정적 빌드 검증
- 사용자 요청에 따라 `feat/review-workflow-landing`의 변경을 main에 병합했습니다.
- 프로젝트는 별도 컴파일/빌드 명령이 없으며 `site/`가 배포 산출물입니다. JavaScript 문법과 HTML·정적 링크를 검증했습니다. 운영 Direct Upload 배포는 이번 병합·푸시·빌드 요청에서 실행하지 않았습니다.

## 2026-10-07 — HTML 공유본 설명 수정
- 사용자 지정 문구 “앱 설치 없이 확인하는 공유본. 촬영본을 한눈에 파악하고 모든 대사를 검토할 수 있습니다.”를 ‘브라우저로 함께 검토’ 카드에 반영했습니다.

## 2026-10-07 — 품질 경고 항목 명칭 구체화
- 사용자 요청에 따라 품질 검토 카드의 설명과 배지를 “흐림 / 노출 과다 / 노출 부족 / 무음 / 오디오 클리핑”으로 통일했습니다.

## 2026-10-07 — 글로벌 가격 세금 별도 안내
- 메인 연간 구독 카드에 “글로벌 USD 100/년 · 국가별 부가세 별도”를 명시했습니다. 기존 환불 정책의 국가별 세금 계산 안내와 일치하도록 가격 표시를 보완했습니다.

## 2026-10-07 — Apple Silicon M1 이상 지원 확정
- 사용자 확인에 따라 Intel Mac은 제외하고 Apple Silicon M1 이상 Mac만 지원 대상으로 안내합니다.
- 메인·설치 안내·시스템 요구사항·대기자 플랫폼 선택의 기존 M1 이상 표기가 이 결정과 일치함을 확인했습니다. Intel 지원 여부 확인은 완료되었습니다.

## 2026-10-07 — 설치 안내 간소화 및 모델 용량 정정
- 시스템 확인은 사양 페이지로 안내하고, 다운로드와 설치는 실제 사용자 행동만 설명합니다.
- 첫 실행 문구는 사용자 요청대로 “로그인 후 체험이나 구독을 시작하고, 모델 관리 화면에서 필요한 모델을 다운로드한 후 분석을 시작합니다.”로 변경했습니다.
- 요구사항과 메인의 잘못된 총 용량을 앱 약 0.5 GB / 전사 모델 약 575 MB / 화면 분석 모델(Qwen3-VL) 약 8.9 GB로 구분했습니다. 모델 카탈로그를 근거로 사용했습니다.
- 권장 입력을 480p 이상의 프록시 · AAC 또는 PCM으로 변경했습니다.

## 2026-10-07 — 전체 페이지 다크 스타일 재점검
- 푸터 연결 페이지 재점검 요청에 따라 로컬에서 모든 내부 푸터 링크와 8개 HTML 페이지의 실제 배경색을 확인했습니다.
- 기존 푸터 연결 페이지는 다크 스타일이 적용되어 있었으며, 별도 앱 연동용 `refund-policy.html` 사본에 남아 있던 밝은 스타일을 수정했습니다. 정책 본문은 유지했습니다.
- 사용자 화면의 밝은 페이지 현상 자체는 재현되지 않았습니다. 운영 사이트에는 아직 배포하지 않았으며 로컬 확인과 운영 반영을 구분합니다.

## 2026-10-07 — 하위 페이지 다크 스타일 통일
- 사용자 요청으로 요구사항·환불 정책·설치 안내·개인정보 처리방침·변경사항·이용약관 6개 페이지에 메인과 같은 차콜 배경, 파란 강조색, 공통 헤더/푸터를 적용했습니다.
- 요구사항은 핵심 사양 카드와 호환성 카드, 설치 안내는 단계별 카드, 정책 문서는 목차와 읽기 폭을 조정했습니다. 모바일 개인정보 표는 표 영역 안에서 가로 스크롤할 수 있습니다.
- 정책 본문 및 개정일은 유지합니다. 메인 가격 카드의 불필요한 부정 안내인 “월간·평생 라이선스 없음”은 제거하고 단일 연간 구독 표기는 유지했습니다. 환불 정책 본문의 상품 조건은 변경하지 않았습니다.

## 2026-10-07 — 검토 흐름 중심 다크 랜딩 구현 및 브랜치 관리
- 사용자 승인에 따라 `feat/review-workflow-landing` 브랜치에서 개선안을 구현합니다. 이후 작업은 브랜치로 관리하며 이번 작업에서 운영 배포는 수행하지 않습니다.
- 기존 헤드라인을 유지하고, 첫 화면 → HTML 공유 자료 → 자동 정리·검색/수정·QC → 로컬 처리/지원 환경 → 가격 → FAQ → 출시 알림 순으로 재구성했습니다.
- 차콜 배경, 파란 선택 상태, 밝은 공유 문서 예시로 제품 검토 화면과 전달 자료를 구분했습니다. 근거 없는 처리 시간·정확도 수치 및 프록시–원본 연결 소개를 제거했습니다.
- 발견한 제품 저장소 스크린샷은 프로토타입이므로 실제 앱 화면으로 게시하지 않았습니다. 랜딩 UI와 공유 자료에는 구성 예시·예시 데이터임을 명시했습니다. 영상 재생을 흉내 내지 않고 보기 전환과 타임코드 선택만 제공합니다.
- 연간 가격은 VAT 포함 132,000원을 주 표기로, 공급가 120,000원과 VAT 10%를 보조 표기로 제공합니다. 기존 체험·라이선스 정책과 대기자 API 계약을 유지합니다.

## 2026-10-07 — 프록시–원본 연결 소개 제외
- 사용자 지시에 따라 기능 소개 문서의 `프록시-원본 연결` 항목을 랜딩 개선안 및 향후 콘텐츠 구성에서 제외합니다.
- 제외 범위는 저용량 프록시 검토와 원본 읽기 전용 보호를 묶은 소개, 선택 컷의 원본 화질 재추출 설명 및 해당 시각화입니다.
- 이번 변경은 개선안의 콘텐츠 범위 확정이며, 제품 기능 삭제를 의미하지 않습니다. 제품 원문 문서와 운영 사이트는 이번 작업에서 수정하지 않았습니다.

## 2026-10-06 — 디렉터리 단일화 (`site/`)
- 배포 테스트용으로 임시 생성되었던 `deploy/` 디렉터리를 제거하고 모든 소스 및 배포 대상 디렉터리를 `site/`로 일원화했습니다.

## 2026-10-06 — FOUC 제거 및 CTA 일원화
- 자바스크립트(`main.js`) 런타임에서 버튼 텍스트를 "출시 알림 받기"로 치환하던 코드를 제거하여 첫 렌더링 시 깜빡임(FOUC)을 방지하고, HTML 원본 마크업 단계에서 CTA를 통일했습니다.

## 2026-10-06 — 헤드라인 A안 채택
- 히어로 메인 헤드라인을 직관적이고 고통 중심적인 카피인 **"촬영본 10시간, 처음부터 다 보지 마세요"**로 확정 적용했습니다.

## 2026-10-06 — 법적 정책 페이지 독립 신설
- Paddle 및 전자상거래 규격에 맞추어 `site/privacy.html`, `site/terms.html`, `site/refund.html`, `site/refund-policy.html` 및 `site/_redirects`를 구축했습니다.
- 구매 직후 환불 접수 원칙, 법령상 보장되는 권리, 결제 후 7일 이내 미활성화 시 전액 청약철회, 연 1회 기기 변경 제한 명문화.

## 2026-10-06 — 전문 NLE 다크 인터페이스 비주얼 개편
- 밋밋하고 AI가 생성한 듯했던 목업 비주얼을 탈피하여, 실제 영상 편집실에서 사용하는 macOS 다크 NLE 룩앤필(창 상단 제어 바, 비디오 필름스트립, 무음 경고 구간이 포함된 오디오 파형 타임라인, Whisper Korean 인스펙터, CoreML 뱃지)로 전면 개편했습니다.

## 2026-10-06 — Cloudflare 배포 및 Worker 프록시 연동
- GitHub `PreviewLog/previewlog-landing` 레포지토리를 Cloudflare Pages(`previewlog-landing`)에 배포했습니다.
- `previewlog.bldnex.com` 도메인은 기존 라이선스 서버 Worker(`previewlog-license-server`)에서 정적 라우트를 투명 역방향 프록시하여 서비스하도록 연결했습니다.

## 2026-10-06 — 304 Not Modified 캐시 통과 처리
- 브라우저 새로고침(F5) 시 `If-None-Match` 조건부 요청에 대해 업스트림 Pages가 304를 반환할 때, `proxyRes.ok`(200~299만 true) 검사로 인해 404로 빠져 스타일이 깨지던 결함을 `proxyRes.status < 400` 조건으로 수정해 완전 해결했습니다.

## 2026-10-06 — 다운로드 섹션 2단 그리드 대기자 등록 카드 개편
- `.download-card` 내부를 좌측 텍스트 정보(`.download-info`)와 우측 독립 카드 형태의 대기자 등록창(`.waitlist-card`)으로 분리하고, 2단 그리드(`minmax(0, 1.15fr) minmax(360px, 440px)`)를 적용하여 뷰포트 변화에도 우측에 안정적으로 고정되도록 디자인을 정돈했습니다.

## 2026-10-06 — 대기자 등록 자체 엔드포인트(`POST /api/waitlist`) 및 D1 연동
- 구글 스프레드시트(Apps Script `no-cors`) 의존성을 제거하고, 빌드넥스 본사 인프라 철학과 일치하는 Cloudflare Worker + D1 기반의 자체 엔드포인트(`POST /api/waitlist`)로 단일화했습니다.
- `previewlog-license-server` Worker에서 `POST /api/waitlist`를 직접 수신하여 D1 `waitlist` 테이블에 보관하며, `main.js`는 표준 JSON 통신을 통해 중복 등록(`duplicate: true`) 및 성공 여부를 정밀하게 피드백합니다.
- 운영자 조회를 위한 인증 보호 엔드포인트(`GET /admin/waitlist`)와 허니팟(honeypot) 봇 필터링, Resend 관리자 알림 연동을 포함했습니다.

## 2026-10-06 — 관리자 대시보드(`previewlog-admin`) 대기자 관리 UI 및 CSV 내보내기 도입
- `previewlog-admin.bldnex.com` 관리자 대시보드에 독립적인 [대기자 명단] 탭을 구축했습니다.
- 브라우저 localStorage에 보관되는 `ADMIN_API_SECRET`을 통해 대기자 현황 테이블 조회 및 UTF-8 BOM 지원 원클릭 CSV 다운로드가 가능합니다.
- 빌드넥스 본사 사이트(`bldnex.com`)와의 무리한 DB 통합 없이 PreviewLog 단독 관리자 GUI 내에서 운영을 완결하도록 결정했습니다.

## 2026-10-06 — 기능 설명 및 내보내기 카피 현실화 (자막과 마커)
- 추상적인 'NLE 연동' 표현 대신 실제 데스크톱 앱 내보내기 기능 명칭 및 사양에 맞춰 카피를 정밀하게 일치시켰습니다.
- 히어로 플로팅 노트: "자막과 편집 마커" (Premiere · DaVinci Resolve 연동)
- 내보내기(Outputs) EDITORIAL 카드: 제목을 "자막과 마커"로 변경하고, "촬영 파일마다 자막(SRT·VTT)과 편집 마커(CSV)를 냅니다. Premiere·DaVinci Resolve 같은 편집 프로그램으로 가져갈 때 씁니다."로 수정.
- 가격(Pricing) 포함 내역: "자체 포함 HTML · 자막(SRT·VTT)과 편집 마커(CSV)"로 명시.

## 2026-10-06 — 자막(SRT·VTT) 및 마커(CSV) 편집 도구 호환성 안내 기준 수립
- 제품 기획 검토 결과에 따라 내보내기 파일의 NLE 호환성 가이드를 `context.md` 및 `site/requirements.html`에 명문화했습니다.
- 자막: Premiere Pro와 DaVinci Resolve 공통 자막 트랙 호환 포맷으로 SRT를 기본 권장, VTT는 DaVinci Resolve 지원(Premiere는 SRT 권장).
- 마커: CSV에 컷·대사 위치, 색상, 설명, QC 내용을 기록하며 버전별 편차에 따라 외부 가져오기 도구 또는 타임코드 인덱스로 활용하도록 정리.
- `requirements.html` 내 라이선스 기기 정책 문구(2대 동시 사용 오기재)를 단일 진실 공급원(1대 등록, 연 1회 교체)에 맞게 정정.
