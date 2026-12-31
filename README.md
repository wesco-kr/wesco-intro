# WESCO 사업소개서

순간정전 보상장치 TSP® 25년 전문기업 — 책(사례집) 형식의 온라인 회사소개서.

**Live**: https://intro.wesco.works/

## 구성
- 14쪽 고정 판형(1120×720) — 표지 · 회사 소개 · 연혁(주요 이력만 표시, 단추로 전체) · 설비가 멈추는 이유 · 사고 손실 · 사양서 요구 · 동작 원리 · TSP vs UPS · 라인업 · 적용 방식(개별, 그룹, 중앙보상) · Sag-VIEWER · 글로벌 레퍼런스 · 글로벌 네트워크 · 뒷표지 (2026-09-15 축약판 → 09-17 3쪽 추가. 연혁은 대표이사 TI Malaysia 브리프(2026-06) 기준)
- 5개국어(한·영·중·일·베) — `i18n/<lang>.json`. 언어마다 정적 페이지가 따로 있다: `/`(한), `/en/`, `/zh-cn/`, `/ja/`, `/vi/` (아래 「언어별 회사소개서 페이지」). 상단 언어 버튼은 해당 페이지로 이동, 옛 `/?lang=en` 링크는 `/en/`으로 넘어간다
- 발표 모드(`p` 키 또는 `?present=1`) — 한 쪽씩 전체화면, ←→ 키·스와이프
- 이펙트(등장·카운트업·SLD 순간정전 시연) — 상단 버튼으로 끄기, `prefers-reduced-motion` 존중
- 디자인 컨셉: 「웜 스톤과 아이보리로 구성한 산업 전문서」(Astra 설계, 2026-09)

## 파일
| 경로 | 역할 |
|---|---|
| `index.html` | 본체 — 스타일·14쪽·스크립트 단일 파일 |
| `i18n.js`, `i18n/*.json` | 다국어 사전·적용기 |
| `tools/extract_i18n.py` | `index.html` → `i18n/ko.json` 키 추출 |
| `tools/check_i18n.py` | 4개 언어 누락·잉여·한글 잔존·태그 검사 |
| `tools/build_home_pages.py` | `index.html` + `i18n/<lang>.json` → `en/` `zh-cn/` `ja/` `vi/` `index.html` 생성, `sitemap.xml` 회사소개서 항목과 `sitemap-naver.xml` 갱신 |
| `tools/build_naver_sitemap.py` | `sitemap.xml` → `sitemap-naver.xml`(네이버 서치어드바이저용 표준 Sitemap 0.9: `<loc>` `<lastmod>` `<changefreq>` `<priority>`만, 같은 URL 수·순서). `build_home_pages.py`·`build_video_library.py`가 함께 실행하고 `check_search_content.py`가 검증 |
| `tools/render_book.py` | 쪽별 PNG 렌더 + 넘침 검사 (`RENDER_BASE=http://127.0.0.1:8765` 로 http 경유 시 다국어) |
| `images/ci/` | 글로벌 레퍼런스 고객사 CI 106종(반도체·디스플레이·자동차·PCB·화학·2차전지·기타). 기본 `실적 CI.pptx`(2021-09) + 대표이사 Micron 브리프 2026 Ver 2.0E(2026-07)의 최신 10종(tsmc·UMC·Corning·Kia 신CI·HL Mando·Renault Korea·SK on·LG Energy Solution·SAMSUNG SDI·LG Innotek), 모두 `13.영업자료/제안자료/대표이사_출장_260609/`. 사내 자료에 로고가 없던 5종은 웹에서 수집 — onsemi(위키미디어 커먼즈 `Onsemi logo 2021.svg`), Nanya(nanya.com), Mosel Vitelic/MVC(moselvitelic.com), KINSUS(kinsus.com.tw), SI-FLEX(siflex.co.kr). 흰 배경 투명화. 미확보: LG-TORAY·Volta·MAX CHIP(사이트 접속 불가) |
| `images/company/ems_factory.jpg` | 뒷표지(연락처) EMS 공장 외관 사진 — 2026 간결판 회사소개서 2장과 같은 사진. PC는 오른쪽 위 250×274, 휴대폰은 문구 아래 전체 폭 |
| `images/proof/install_semi_2026.jpg` | 회사소개(p2) 현장 사진 — 원본 `13.영업자료/사진/설치사진/3상/WD-2026-CIP-50K.jpg`(2026 설치, 150kVA). 구 `install_semi.jpg`(2010년대)는 구 시안 `all-new-intro.html`(261030 `_build/`로 이동)만 참조 |
| `images/og-image.jpg` | 링크 미리보기(카카오톡·메신저·SNS) 이미지 1200×630 — 워드마크 + TSP 라인업(`product/lineup_wide.png`) + 핵심 수치. 생성 `tools/make_og.py`(Pillow, 나눔스퀘어) |
| `images/world-map.png` | 글로벌 네트워크 지도 밑그림 — 본사→대리점 연결선·라벨은 `index.html` 안 SVG 오버레이(픽셀 실측 좌표) |
| `blog/` | 기술 자료 글 (별도 유지, 생성기 `~/apps/wesco-blog/publish/build_blog.py`) |
| `launcher.js` | 공용 사이트 런처. 다른 wesco.works 사이트도 `<script src="https://intro.wesco.works/launcher.js?v=1" defer data-mount="[data-wesco-launcher]">` 한 줄로 같은 서랍을 붙인다 |
| `images/film/product_*.webp` | 05쪽 적용 전후 영상 카드 그림(언어별). 영상은 단추를 누를 때만 youtube-nocookie로 불러온다(`film.id`) |
| `sites.json` | WESCO 공개 사이트 목록 — 상단 「WESCO 사이트」 서랍과 뒷표지 「다음 단계」 카드가 이 한 파일을 읽는다. 사이트가 늘면 여기만 고친다. 사내·거래처 전용 시스템(quote·works·partner·cs)은 넣지 않는다 |

`_build/` 는 렌더 산출물·작업 로그로 git 에 올리지 않는다.

## 언어별 회사소개서 페이지 (261211)

- 원본은 한국어 `index.html` 하나다. `en/index.html`, `zh-cn/index.html`, `ja/index.html`, `vi/index.html`은 생성물이므로 직접 고치지 않는다.
- `index.html`이나 `i18n/*.json`을 고치면 `python tools/build_home_pages.py`를 다시 실행한다. 사전 문구를 HTML에 미리 넣고(`i18n.js` applyDict와 같은 규칙), `<html lang>`, 자기 canonical, og, JSON-LD WebPage, 5개 언어 + x-default hreflang, 상대 경로(`../`)를 맞춘다. `sitemap.xml`의 회사소개서 5개 항목과 `sitemap-naver.xml`도 함께 갱신한다.
- `sitemap-naver.xml`은 `sitemap.xml`에서 파생되는 파일이다. 네이버 서치어드바이저가 구글용 확장 태그(`<video:video>`, `<xhtml:link>`)를 거부해 별도 파일로 두며, 직접 고치지 말고 `sitemap.xml`을 갱신한 뒤 `python tools/build_naver_sitemap.py`(또는 `--check`)를 실행한다. `tools/build_home_pages.py`와 `tools/build_video_library.py`는 `sitemap.xml`을 쓸 때 이 파일도 다시 쓰고, `tools/check_search_content.py`는 검사 전에 최신화한 뒤 표준 태그만 있는지 확인한다. 다른 곳(블로그 자동발행 등)이 `sitemap.xml`을 바꿀 때도 커밋 전에 `python tools/build_naver_sitemap.py`를 실행하거나 `check_search_content.py`를 돌리면 함께 갱신된다. `robots.txt`에는 `sitemap.xml`과 `sitemap-naver.xml` 두 줄이 모두 등록돼 있다.
- `python tools/build_home_pages.py --check`(그리고 `check_search_content.py`, `tests/test_home_pages.py`)는 생성물이 낡았거나 lang, canonical, 번역 제목, H1, 상호 hreflang이 어긋나면 실패한다.
- 중국어는 간체 사전만 있어 `/zh-cn/`(hreflang `zh`) 하나다. 번체 영상 페이지의 회사소개서 링크도 `/zh-cn/`으로 간다.
- 블로그 생성기(`~/apps/wesco-blog/publish/build_blog.py`)도 `sitemap.xml` 첫 항목과 상단 메뉴 홈 링크를 만든다. 그쪽 `SITEMAP_ROOT_ENTRIES`, `topbar()`, `NAV_SCRIPT`도 같은 주소(`/en/` 등)를 써야 한다.

## 상단 메뉴 정본 (261030)

공용 사이트 서랍과 회사소개서의 다음 단계 카드에서 문의·카탈로그로 이동하면 `s`에 사용한 경로를 남긴다. `launcher_intro`, `launcher_blog`, `launcher_videos`, `launcher_tsp`는 각각 회사소개서·블로그·영상·TSP 페이지의 공통 메뉴 경로이며, 특정 검색엔진이나 개별 영상의 유입을 증명하지 않는다. 그 밖의 호스트는 `site_launcher`로 구분한다. TSP 페이지에 이미 유효한 `s`가 있거나 목적 링크에 명시된 `s`가 있으면 이를 유지한다. 쿠키나 브라우저 기록은 사용하지 않는다. 261227부터 `tsp.wesco.works/`(QR, 옛 링크)가 회사소개서로 넘어오므로, 회사소개서 주소에 유효한 `s`가 있으면 상단 문의 단추, 표지의 적용 검토와 카탈로그 단추(`index.html` 끝의 entry tag 스크립트), 서랍(`launcher.js`)이 모두 그 값을 넘긴다. 없을 때만 `nav_intro`, `intro_review`, `intro_catalog`, `launcher_*`를 쓴다. 261231부터 일본어는 일본어 접수 화면(`/jp/`)으로 연결한다. 접수 화면을 먼저 배포한 뒤 이 저장소를 반영해야 한다. 옛 링크(`/en/?back=ja`)로 들어온 방문만 `back=ja`를 유지한다. 기존 본문 영상별 문의 코드는 그대로다. `node --test tools/tests/test_launcher_source.cjs`로 실제 사이트 목록의 링크를 검사한다.

| 순서 | 한국어 | English | 주소 |
|---|---|---|---|
| 1 | 회사소개서 | Company Profile | `/` (en `/en/`, cn `/zh-cn/`, jp `/ja/`, vn `/vi/`) |
| 2 | 기술 자료 | Technical Guides | `/blog/` (en `/blog/en/`) |
| 3 | 영상 | Videos | `/videos/` |
| 4 | 문의하기(빨강) | Contact us | `https://tsp.wesco.works/{ko\|en\|cn\|vn}/#contact` (jp는 en + `back=ja`) |

블로그는 `build_blog.py`의 `topbar()`, 영상 페이지는 각 `index.html` 헤더와 `videos/watch.css`, 회사소개서는 `index.html`의 `bar.*` 키(`i18n/*.json`), 서랍은 `sites.json`. 한 곳을 바꾸면 나머지도 같이 맞춘다.

## 기술 자료·영상 검색 경로

- `blog/`는 외부 피드가 아닌 정적 HTML이다. 한국어·영어 목록에서 기초, 반도체·디스플레이, 일반 제조업 자료로 이동하며 각 글의 관련 영상과 영상 페이지의 관련 기술 자료를 서로 연결한다.
- 블로그 공통 탐색 스타일은 `blog/discovery.css`에 있다. 외부 도구로 글을 다시 생성할 때 이 스타일, 영상 메뉴, 관련 영상 링크를 유지한다.
- 블로그의 보조 영상은 iframe으로 유지한다. 검증된 `VideoObject`는 `videos/`와 `en/videos/`의 개별 시청 페이지에 두며, `sitemap.xml`의 영상 제목·설명·썸네일·게시일·재생시간·플레이어 URL은 해당 페이지와 일치시킨다. YouTube 시청 페이지 URL을 실제 영상 파일의 `contentUrl`로 사용하지 않는다.
- `python tools/check_search_content.py`로 내부 링크, canonical, 영상 사이트맵, `sitemap-naver.xml` 및 언어별 연결을 검사한다. 배포 전 `--base origin/main`을 붙이면 기존 글 본문·Article/FAQ·iframe·문의 추적 링크가 보존됐는지도 검사한다.
- 탐색 링크 변경만으로 글의 최초 발행일을 새 날짜로 바꾸지 않는다. 검색 노출·색인 여부는 배포 여부와 구분해 Search Console에서 확인한다.

### 자동 블로그 발행과 영상 추천의 공통 기준

- `videos/blog-video-links.json`에 글 slug별 추천과 신규 글의 기본 추천을 명시한다. 최신 3종은 `film:before-after`, `film:singlephase`, `film:threephase`로 선택하며 실제 경로·표제는 항상 `videos/library.json`에서 읽는다. 기존 제품·실제 데모·회사소개 추천은 `legacy:*` 항목에 명시한 공개 시청 페이지와 제목을 사용한다. 기존 글의 선택을 유지하며, 여러 영상에 연결될 수 있는 `relatedBlogs`를 역산해 대표 추천을 정하지 않는다.
- 외부 블로그 프로그램도 최신 사이트 checkout의 `tools/blog_video_links.py`를 호출한다. `get_related_video(site_root, slug, locale)`의 `locale`은 `ko` 또는 `en`이며 반환값은 `{"path": "/videos/.../", "label": "영상으로 확인: ..."}`이다. `path`와 `label`을 HTML escape한 뒤 `<a class="rel discovery-video" ...>`를 한 개 렌더링한다. 영상 ID·제목·추천 목록을 외부 프로그램에 다시 하드코딩하지 않는다.
- 모듈은 네트워크나 쓰기 작업 없이 공개 JSON과 대상 페이지를 읽는다. 미등록 slug는 명시된 기본 추천을 사용한다. 파일·선택 항목·지원 언어·시청 페이지가 누락되거나 잘못되면 `BlogVideoConfigError`로 중단하며 구버전 값으로 조용히 되돌리지 않는다.
- 발행 순서는 최신 원격 기준 반영 → 원고 렌더링(공통 추천 함수 호출) → `python tools/check_search_content.py --base <렌더링 전 기준 커밋>` → 커밋·배포다. 외부 생성기가 기존 글을 다시 만들 때도 본문·발행일·정정 내용과 공통 메뉴를 보존해야 한다. 기존 검사기는 추천 경로와 표시 문구를 정확히 대조하여, 같은 언어의 옛 영상으로 돌아간 경우도 거부한다.
- `python -m unittest discover -s tools/tests -p "test_blog_video_links.py"`로 신규 글, 기존 최신 18개·legacy 29개 추천, 누락된 카탈로그, 잘못된 매핑과 구버전 링크 회귀를 검사한다. 영상 생성기의 `update_blog_links()`도 같은 함수를 사용하며 추천 요소가 없거나 중복되면 중단한다. 블로그 발행만을 위해 영상 페이지·메뉴 전체를 다시 생성할 필요는 없다.

## 다국어 영상 자료실

- `/videos/`에서 적용 전후·단상 설치·삼상 설치 공개 영상 18편을 6개 언어로 선택한다. 기존 제품·데모·회사소개 시청 페이지 6개는 유지한다.
- 공개 영상 정보는 `videos/library.json`, 번역된 화면 문구는 `videos/library-copy.json`, 승인된 썸네일은 `videos/thumbnails/`에 있다. 로컬 검토본과 공개본이 다른 경우 반드시 공개 영상의 메타데이터를 사용한다.
- `python tools/build_video_library.py`로 목록, 개별 시청 페이지, 관련 블로그 영상 링크, 영상 사이트맵(`sitemap.xml`·`sitemap-naver.xml`)을 다시 만든다. `python tools/check_search_content.py --base origin/main`으로 검증한다.
- 언어 필터 없이도 정적 HTML에 모든 영상 링크가 남는다. 각 시청 페이지의 상담·카탈로그 링크는 기존 `tsp.wesco.works` 경로와 영상별 `s` 값을 사용한다. 번체·일본어 페이지는 문의창의 지원 언어를 명시한다.
- `videos/library-learning.json`은 18편의 언어별 학습 요약과, 공개된 설치 영상 12편의 확정 자막 기반 대본·시간별 목차를 담는다. 소개 영상 6편은 개념 설명만 제공하며 새 발화 대본을 만들지 않는다. 언어별 최종 편집본의 자막·챕터를 사용하고, 다른 언어의 시간을 그대로 복사하지 않는다.
- 대본은 자바스크립트 없이도 HTML에 포함된다. 시간 링크는 해당 시청 페이지의 `?t=초#player`로 이동하고 `videos/watch.js`가 같은 영상의 시작 위치를 설정한다. 구조화된 `Clip`은 화면에 표시되는 검증된 목차와 같은 제목·시작 시각을 사용한다.
- 공개가 승인되어 실제 게시된 영상의 발화 내용만 학습 본문으로 제공한다. 미게시 제작·번역 대본, 생성 비용, 승인 내역, 로컬 파일 경로와 내부 제작 기록은 이 공개 저장소에 넣지 않는다. 구조화된 데이터와 사이트맵의 추가는 Google 색인·노출의 보장이 아니다.

## 데이터 출처
WESCO-사업소개서-2025-Ver3.5 · 검증 수치만 사용(50,000+ Units · 900+ Companies · 15+ Countries · 2001년 설립)
글로벌 네트워크 거점은 `13.영업자료/대리점 관리/WESCO-대리점 LIST-V3.0.xlsx` 기준 — 대외 페이지에는 국가·도시만 표기하고 대리점 회사명은 넣지 않는다.

## Contact
- 영업: sh.han@wesco.co.kr
- 대표: wesco@wesco.co.kr
- 사이트: https://www.wesco.co.kr

## 자세히 보기 팝업 (261231)

- 04, 05, 06, 07, 08, 10쪽은 화면에 제목, 한 줄 설명, 그림만 두고 상세 설명은 `.pop`(HTML 기본 `popover`)에 둔다. 새 설명이 생기면 화면이 아니라 팝업에 넣는다.
- 표지 단추와 05쪽 영상은 제품 소개 영상이다. 언어별 영상과 표지 그림은 `i18n/*.json`의 `film.*` 키로 정한다.
- 국문 제품명은 «순간정전보상장치 TSP®»로 통일한다.
