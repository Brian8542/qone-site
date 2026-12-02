# Changelog — 2 December 2026

Redesign of the static QONE site toward a calm, paper-and-charcoal home-decor layout. Shared CSS and one HTML pass. No URL was removed. No new email, phone, price, certification, statistic, award, or customer name was added. No new Costco wording, logo, or color was added. Supply list remains five countries. No sound-proofing language. The word 한빛 is not used.

Screenshots of the English and Korean homes, before and after, desktop and mobile, are attached to the pull request.

## Shared on every HTML page

- `assets/fx/calm.css` loads after `assets/mb/mb.css` on pages that use the main header. Paper background `#F7F5F2`, ink `#2A2826`, Cormorant Garamond for English and Russian display (already available), Pretendard for Korean, Hiragino Mincho for Japanese. Pill buttons. The navy bar becomes a translucent paper bar and the logo is no longer inverted. The rainbow gradient is turned off. Warehouse-chip red and blue are overridden to ink where that chip already existed.
- `assets/fx/catalog.css` loads after the CUSHIONI or Yiwu stylesheet. Same paper and ink tokens. Yellow and blue pegboard tokens are neutralized. The existing “WAREHOUSE CLUB” label is recolored charcoal; the words are unchanged.
- A buyer bar (`.fx-act`) sits above the footer, except on thank-you pages. English: sample `/inquiry/`, catalog `/downloads/`, OEM `/oem/`, email `chl@qone.kr`. Korean, Japanese, and Russian use the localized inquiry, downloads, and OEM URLs. CUSHIONI and Yiwu pages point sample and catalog at their own request and catalog paths. `/costco/` pages, which are Korean but not under `/ko/`, use the Korean bar and `/ko/inquiry/`, `/ko/downloads/`, `/ko/oem/`.
- Footer social row keeps YouTube, LinkedIn (personal), Blogger, TikTok, Instagram, and Facebook, and adds X `https://x.com/qonecushioni`, Pinterest `https://www.pinterest.com/3dwallpaperq/`, LinkedIn company `https://www.linkedin.com/company/qone-corporation`, and Naver blog `https://blog.naver.com/tts1161`. Catalog footers that had no icon row get the same links as text.
- Organization `sameAs` in JSON-LD gains those three new profiles next to the existing X URL. 1,419 JSON-LD blocks parse.
- Product heroes that were only a CSS `background-image` now also include `<img class="fx-ph">` with alt text “{product name}, peel-and-stick, made in Korea by QONE”.
- Product meta descriptions that were short and did not already name the factory email gain one factual tail: made in Korea, samples and OEM at `chl@qone.kr`.

## Sitemap, robots, llms

- `lastmod` in `sitemap.xml`, `sitemap-index.xml`, and `sitemap-en.xml`, `sitemap-ko.xml`, `sitemap-ja.xml`, `sitemap-ru.xml`, `sitemap-es.xml` is `2026-12-02`. `sitemap-images.xml` has no `lastmod` field.
- `robots.txt` already allowed GPTBot, ClaudeBot, PerplexityBot, Google-Extended, and the other agents listed in the file. Added `GoogleOther` and `Diffbot` with the same allow rules. `/assets/ad/docs/` stays disallowed.
- `llms.txt` official-channels line now includes the LinkedIn company page, the Naver blog, X, and Pinterest. The five-country supply list and the existing retailer facts in that file were already there and were not extended.
- `llms-full.txt` header date is 2026-12-02. A short entity block (name, Yeoju address, what is made, five-country supply list, `chl@qone.kr`, the same social URLs) was added. The old home blurb was replaced with the new English lead. The rest of the November dump was left in place so it would not drift from pages that were not rewritten.

## Home copy

### English `/`

- Title before: `Foam Brick Wall Panels & Insulation Wallpaper | QONE Korea`
- Title after: `Peel and Stick Wallpaper and 3D Foam Brick | QONE Korea`
- Description before: `QONE makes peel-and-stick 3D foam brick wall panels, 8-layer insulation wallpaper and folding foam camping mats in its own factory in Korea — supplier to major.`
- Description after: `QONE makes peel-and-stick 3D foam brick, insulation wallpaper and silk wallpaper in its own factory in Yeoju, Korea. Request a sample, a catalog, or an OEM quote.`
- H1 before: `Just stick it on, and the space transforms.`
- H1 after: `Peel-and-stick walls, made in Korea.`
- Lead after: `3D foam brick, insulation wallpaper and silk wallpaper, formed in our own factory. Request a sample, download the catalog, or send an OEM brief.`
- First hero slide subhead before: `Just stick it on. The space transforms.`
- First hero slide subhead after: `Peel-and-stick 3D brick, made in Korea.`
- New FAQ heading: `Questions buyers ask first.` Four answers: what foam brick is (71×77 cm, developed 2013, Yeoju), insulation wallpaper versus silk wallpaper, how to request a sample or OEM, and where QONE is (five-country supply list).

### Korean `/ko/`

- Title before: `폼블럭·단열벽지·캠핑매트 제조공장 | 주식회사 큐원 QONE`
- Title after: `붙이는 폼블럭·단열벽지·실크벽지 | 주식회사 큐원`
- Description before led with retailer and export history. Description after: `여주 공장에서 만드는 쿠셔니 폼블럭, 8중 단열벽지, 실크벽지입니다. 샘플을 요청하고, 카탈로그를 받고, 도매·OEM은 공장에 문의하세요.`
- H1 before: `붙이는 것만으로, 공간이 달라집니다.`
- H1 after: `붙이면, 벽이 달라집니다.`
- Lead after: `폼블럭, 단열벽지, 실크벽지를 한국 여주에서 만듭니다. 샘플과 카탈로그를 요청하고, 도매와 OEM은 공장에 바로 문의하세요.`
- The retailer logos already in the trust section were not edited.

### Japanese `/ja/`

- Title after: `貼る壁紙・クッションレンガ・断熱壁紙 | 韓国のQONE`
- H1 before: `貼るだけで、空間が変わる。`
- H1 after: `貼るだけで、壁が変わります。`
- Lead after: `クッションレンガ、断熱壁紙、シルク壁紙を韓国・麗州の自社工場でつくっています。サンプルとカタログ、OEMは工場へどうぞ。`

### Russian `/ru/`

- Title before (truncated): `3D-панели под кирпич и теплоизоляционные обои от | QONE`
- Title after: `Самоклеящиеся 3D-панели и обои из Кореи | QONE`
- H1 before: `Просто приклейте — и пространство преобразится.`
- H1 after: `Самоклеящиеся стены. Сделано в Корее.`
- Lead after: `3D-панели под кирпич, теплоизоляционные и шёлковые обои с собственного завода QONE. Образец, каталог или OEM — напрямую с завода.`

## Guides, company, catalog (titles and descriptions)

Bodies of these pages were not rewritten. Titles and meta descriptions were.

| Page | After title | After description (short) |
|---|---|---|
| `/foam-brick-wall-panels/` | Peel and Stick 3D Foam Brick Wall Panels \| QONE Korea | 71 by 77 cm PE foam panels; how many, how to install, how to request a sample |
| `/insulation-wallpaper/` | Peel and Stick Insulation Wallpaper \| QONE Korea | 8-layer sheet, PE foam core, condensation less likely, ventilation still needed |
| `/folding-camping-mat/` | Folding Camping Mat, Made in Korea \| QONE | Virgin cross-linked PE foam, nothing to inflate |
| `/products/` | CUSHIONI Catalog \| Peel and Stick Wallpaper and Mats \| QONE | Foam brick, insulation, silk, mats; wholesale, samples, OEM |
| `/products/wall-decor/` | Peel and Stick Wallpaper and Foam Wall Panels \| QONE | Silk, insulation, and 3D foam brick from Korea |
| `/oem/` | OEM and Wholesale Foam Wall Panels \| QONE Korea | Design, molds, and packing in Yeoju; `chl@qone.kr` |
| `/faq/` | Foam Wallpaper FAQ \| Samples, Lead Time, OEM \| QONE | Samples, minimum orders, lead time, certifications, OEM |
| `/company/` | QONE Corporation \| Korean PE Foam Manufacturer | Founded 2011, Yeoju, Gyeonggi-do |
| `/factory/` | Yeoju Factory \| Made in Korea \| QONE | Sheet, print, cut, and pack at 166 Yeonha-dong-ro |
| `/korea-foam-manufacturer/` | Korean Foam Manufacturer for OEM and Wholesale \| QONE | Source from the Korean factory; `chl@qone.kr` |
| `/guides/` | How to Install Foam Wall Panels and Wallpaper \| QONE | Install guides, insulation versus regular wallpaper, KATRI |
| `/cushioni/` | CUSHIONI Catalog \| Peel and Stick Walls from Korea \| QONE | Quote from the Yeoju factory |
| `/ko/pomblock/` | 폼블럭이란? 붙이는 3D 벽 패널 수량과 시공 \| 큐원 | 71 × 77 cm, 수량과 시공, 샘플 |
| `/ko/gyeollo-dannyeol/` | 단열벽지란? 차가운 벽에 붙이는 8중 벽지 \| 큐원 | 8중 시트, 결로는 덜해지고 환기는 필요 |
| `/ko/faq/` | 폼블럭·단열벽지 자주 묻는 질문 \| 주식회사 큐원 | 샘플, 납기, 인증, OEM, `chl@qone.kr` |
| `/ko/company/` | 회사 소개 \| 여주 PE폼 제조 주식회사 큐원 | 2011년 설립, 여주 |
| `/ja/cushion-renga/` | クッションレンガとは？貼る3Dフォームレンガ \| QONE | 71×77 cm, 枚数と施工, サンプル |
| `/ja/ketsuro-taisaku/` | 断熱壁紙とは？冷たい壁に貼る8層シート \| QONE | 8層, 結露は起きにくく, 換気は必要 |
| `/ru/3d-paneli-pod-kirpich/` | Самоклеящиеся 3D-панели под кирпич 71×77 см \| QONE Корея | Размер, монтаж, образец на завод в Ёджу |
| `/ru/teploizolyacionnye-oboi/` | Теплоизоляционные самоклеящиеся обои \| QONE Корея | 8 слоёв, конденсат менее вероятен, проветривание нужно |

Example, foam brick guide. Title before: `Foam Brick Wall Panels (Peel & Stick) | QONE`. Description before: `Foam brick wall panels are self-adhesive 3D PE foam panels that recreate brick, stone and wood texture. Light, cuttable and tool-free.` The H1 on that page was already specific and was left as written.

Example, product `Classic Foam Block`. Description before: `A generously sized foam block that covers walls fast with a classic, premium pattern.` Description after adds: `Peel-and-stick, made in Korea by QONE. Samples and OEM: chl@qone.kr.`

## Checks run

- 1,419 `application/ld+json` blocks: `json.loads` succeeded on all of them.
- Internal link check over `href`, `src`, and `srcset` on 959 HTML files (85,051 local references): 0 missing files. External and `mailto:` links were not fetched.
- Search for 한빛, soundproof, sound-dampening, sound-proof, 방음, 흡음, 防音, 吸音, тишина, 生活音: no matches.
- Diff review: the word Costco / 코스트코 was not introduced on pages that did not already contain it. It was removed from the Korean home meta description. Existing logos and the `/costco/` section remain.

## Skipped, and why

- Full rewrite of product bodies. They are numerous, already factual, and easy to over-claim. Shared type, alt text, meta tails, and the action bar cover them.
- Deleting the duplicated inline CSS. The calm layer overrides it. Removing the inline block could leave a page unstyled if a selector was missed.
- Opening PDF catalogs to crawlers. The disallow is intentional.
- New Costco pages, colors, or sentences. Out of scope and explicitly forbidden.
- Prices, MOQ, payment terms, or legal copy. Not published, and not requested as new content.
- A Spanish rewrite of `/yiwu/`. Those pages received the calm tokens and a Spanish action bar only.
- A line-by-line rewrite of `llms-full.txt`. Only the header, entity facts, and the home excerpt changed, so the dump cannot contradict the new home.
