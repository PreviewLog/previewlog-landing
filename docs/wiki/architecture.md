# 시스템 구조 (Architecture)

## 1. 디렉터리 및 파일 구조

배포 대상 정적 웹 루트는 `site/` 디렉터리입니다.

```
previewlog-landing/
├── AGENTS.md                  # AI 에이전트 위키 메모리 운영 규칙
├── docs/wiki/                 # 위키 메모리 문서 보관소
│   ├── README.md
│   ├── context.md
│   ├── decisions.md
│   ├── architecture.md
│   └── roadmap.md
├── site/                      # 공개 정적 웹 사이트 배포 루트
│   ├── index.html             # 메인 랜딩페이지
│   ├── landing.css            # 메인 및 하위 페이지 공통 하이브리드 라이트·반응형 스타일
│   ├── subpages.css           # 요구사항·설치·변경사항·정책 문서 레이아웃
│   ├── landing.js             # 실제 실행 화면의 컷 요약·대사 검토 전환
│   ├── main.js                # 네비게이션, FAQ, 대기자 폼 제출 처리
│   ├── privacy.html           # 개인정보 처리방침
│   ├── terms.html             # 이용약관
│   ├── refund.html            # 환불 및 구독 정책
│   ├── refund-policy.html     # 데스크톱 앱 연동용 정책 사본
│   ├── requirements.html      # 시스템 요구사항 상세
│   ├── install.html           # 설치 가이드
│   ├── changelog.html         # 변경 기록
│   ├── business.html          # 기업·단체 구매 안내
│   ├── 404.html               # 존재하지 않는 주소 안내 (Worker가 404 상태로 프록시)
│   ├── robots.txt             # 검색엔진 크롤러 안내 및 사이트맵 경로
│   ├── sitemap.xml            # 정규 URL 사이트맵 (scripts/generate_sitemap.py 로 생성)
│   ├── _redirects             # Cloudflare Pages 리다이렉트 규칙
│   ├── _headers               # Cloudflare Pages 응답 헤더 (이미지·파비콘 캐시)
│   └── assets/                # 브랜드 로고 및 정적 그래픽 에셋
│       ├── screenshots/       # 앱 화면·출력물 캡처 4종. WebP 우선 + PNG 폴백 2벌 유지
│       ├── brand/logos/       # 로고 원본(2172×724)과 표시용 450px WebP·PNG 2벌
│       └── brand/og/          # 소셜 공유용 1200×630 OG 이미지(og-default.png)
├── scripts/
│   ├── generate_sitemap.py    # site/*.html 에서 sitemap.xml 생성 (--check 로 최신 여부만 확인)
│   └── update_checksum.py     # 운영 DMG 의 SHA-256 을 install.html 에 반영 (--check 지원)
└── apps-script/               # Google Sheets 연동 대기자 수집 스크립트 초안
```

## 2. 호스팅 및 배포 파이프라인

- **호스팅**: Cloudflare Pages (`previewlog-landing.pages.dev`)
- **빌드 및 배포 방식**:
  - Direct Upload 방식으로 관리되며, `npx wrangler pages deploy site --project-name previewlog-landing --branch main`으로 운영 Pages에 즉시 반영됩니다.
  - Framework Preset: `None`
  - Build Command: (없음 / 순수 정적 파일)
  - Build Output Directory: `site`
- **도메인 라우팅 (`previewlog.bldnex.com`)**:
  - `previewlog.bldnex.com`은 Cloudflare Worker `previewlog-license-server`에 연결되어 있습니다.
  - 데스크톱 앱의 라이선스, 인증, Paddle 결제 웹훅, R2 릴리스 다운로드 요청은 Worker가 직접 처리합니다.
  - 대기자 등록 요청(`POST /api/waitlist`)은 Worker가 직접 수신하여 Cloudflare D1(`waitlist` 테이블)에 기록하고, 중복 등록 검사 및 Resend 관리자 알림을 처리합니다.
  - 정적 웹 라우트(`/`, `/privacy`, `/terms`, `/refund` 등)는 Worker가 `previewlog-landing.pages.dev`로 투명하게 역방향 프록시(Reverse Proxy)합니다.
  - 304 Not Modified 및 리다이렉트 응답을 보존하여 브라우저 캐시를 효율적으로 활용합니다.
  - 어느 라우트에도 걸리지 않는 요청 중 브라우저 문서 요청(`GET`/`HEAD` + `Accept: text/html`, `/api/`·`/admin/` 제외)은 Pages의 `/404.html`을 가져와 404 상태로 돌려줍니다. Pages 접근 실패 시 Worker 인라인 최소 HTML로 대체하며, API·관리자 네임스페이스는 기존 `{"error":"not found"}` JSON을 유지합니다.

## 3. 대기자 등록 파이프라인 (`/api/waitlist`)

- 메인 랜딩은 `landing.css`와 `landing.js`를 사용합니다. 메뉴·FAQ·등록 처리는 기존 `main.js`를 공유합니다.
- 요구사항·환불 정책·설치 안내·개인정보 처리방침·변경사항·이용약관과 앱 연동용 `refund-policy.html` 사본은 `landing.css`와 `subpages.css`를 함께 사용하며 별도 스크립트 없이 동작합니다.
- 메인 콘텐츠는 스크롤 등장 애니메이션에 의존하지 않고 기본 표시됩니다. 예시 UI는 외부 서비스나 실제 분석·영상 재생을 호출하지 않습니다.
- 첫 화면은 컷 요약 PNG를 기본으로 표시하며 대사 검토 버튼 클릭 시 전환합니다. 컷 요약을 우선 로딩하고 대사 검토는 지연 로딩합니다. 원본 확대 링크는 제공하지 않습니다.
- 결과물 섹션은 왼쪽 캡처·오른쪽 설명의 2열이며 900px 이하에서는 세로 배치합니다. 왼쪽에서 검토본·선택본을 전환하고 landing.js의 독립된 출력물 버튼 그룹이 표시 상태를 제어합니다. 이미지는 지연 로딩하며 확대 링크 없이 표시합니다.

- **클라이언트**: `site/main.js`의 `.waitlist-form` 이벤트 핸들러가 동일 출처 `POST /api/waitlist`로 JSON 페이로드 전송.
- **서버 처리**:
  - Honeypot 봇 필터링 (히든 필드 입력 시 무응답 가상 성공 반환)
  - 이메일 및 필수 동의 서버 검증
  - D1 `waitlist` 테이블 조회 후 중복 여부 확인
  - 신규 등록 시 `created_at` Unix 초 단위 저장
  - 신규 등록 시 Resend API를 통해 관리자(`BILLING_ALERT_EMAIL`) 비동기 알림 전송 (`ctx.waitUntil`)
- **관리자 조회**: `GET /admin/waitlist` (Bearer `ADMIN_API_SECRET` 인증 필요)
