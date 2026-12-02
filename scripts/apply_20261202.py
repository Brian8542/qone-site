#!/usr/bin/env python3
"""Apply the 2026-12-02 calm redesign across static HTML. Idempotent."""
import html as H
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
e = lambda s: H.escape(s, quote=True)

CALM = '<link rel="stylesheet" href="/assets/fx/calm.css?v=20261202">'
CAT = '<link rel="stylesheet" href="/assets/fx/catalog.css?v=20261202">'

SNS = (
    '<a href="https://x.com/qonecushioni" target="_blank" rel="noopener me" aria-label="X" title="X">'
    '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5.2 5.2 3 12 9.8 18.8 3 21 5.2 14.2 12 21 18.8 18.8 21 12 14.2 5.2 21 3 18.8 9.8 12Z"/></svg></a>'
    '<a href="https://www.pinterest.com/3dwallpaperq/" target="_blank" rel="noopener me" aria-label="Pinterest" title="Pinterest">'
    '<svg viewBox="0 0 24 24" aria-hidden="true"><text x="12" y="16.5" text-anchor="middle" font-size="14" font-family="Georgia,serif">P</text></svg></a>'
    '<a href="https://www.linkedin.com/company/qone-corporation" target="_blank" rel="noopener me" aria-label="LinkedIn company" title="LinkedIn company">'
    '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/></svg></a>'
    '<a href="https://blog.naver.com/tts1161" target="_blank" rel="noopener me" aria-label="Naver blog" title="Naver blog">'
    '<svg viewBox="0 0 24 24" aria-hidden="true"><text x="12" y="16.5" text-anchor="middle" font-size="14" font-family="Georgia,serif">N</text></svg></a>'
)

TEXT_SNS = (
    '<nav class="fx-sns" aria-label="Social">'
    '<a href="https://www.youtube.com/@QoneCUSHIONIWallpapers" target="_blank" rel="noopener me">YouTube</a>'
    '<a href="https://www.linkedin.com/in/chang-hoon-lee-b345151a6/" target="_blank" rel="noopener me">LinkedIn</a>'
    '<a href="https://www.linkedin.com/company/qone-corporation" target="_blank" rel="noopener me">LinkedIn company</a>'
    '<a href="https://brian8542.blogspot.com/" target="_blank" rel="noopener me">Blog</a>'
    '<a href="https://blog.naver.com/tts1161" target="_blank" rel="noopener me">Naver blog</a>'
    '<a href="https://www.tiktok.com/@chlee8582" target="_blank" rel="noopener me">TikTok</a>'
    '<a href="https://www.instagram.com/qone_foamblock/" target="_blank" rel="noopener me">Instagram</a>'
    '<a href="https://www.facebook.com/QONELee/" target="_blank" rel="noopener me">Facebook</a>'
    '<a href="https://x.com/qonecushioni" target="_blank" rel="noopener me">X</a>'
    '<a href="https://www.pinterest.com/3dwallpaperq/" target="_blank" rel="noopener me">Pinterest</a>'
    '</nav>'
)

SAME_OLD = '"https://x.com/qonecushioni"'
SAME_NEW = (
    '"https://x.com/qonecushioni", '
    '"https://www.pinterest.com/3dwallpaperq/", '
    '"https://www.linkedin.com/company/qone-corporation", '
    '"https://blog.naver.com/tts1161"'
)
FB_OLD = '"https://www.facebook.com/QONELee/"'
FB_NEW = FB_OLD + ", " + SAME_NEW

# blurb, sample, catalog, oem, email, sample_url, catalog_url, oem_url, aria
CTA = {
    "en": ("Samples, a catalog, or an OEM brief.", "Request a sample", "Download the catalog", "OEM / wholesale", "Email the factory",
           "/inquiry/", "/downloads/", "/oem/", "Buyer actions"),
    "ko": ("샘플, 카탈로그, 도매·OEM 문의.", "샘플 요청", "카탈로그", "OEM·도매", "이메일",
           "/ko/inquiry/", "/ko/downloads/", "/ko/oem/", "구매 문의"),
    "ja": ("サンプル、カタログ、OEMのご相談。", "サンプルを依頼", "カタログ", "OEM・卸", "メール",
           "/ja/inquiry/", "/ja/downloads/", "/ja/oem/", "お問い合わせ"),
    "ru": ("Образец, каталог или OEM.", "Запросить образец", "Каталог", "OEM и опт", "Почта",
           "/ru/inquiry/", "/ru/downloads/", "/ru/oem/", "Запрос"),
    "es": ("Muestras, catálogo u OEM.", "Pedir muestras", "Catálogo", "OEM", "Correo",
           "/inquiry/", "/downloads/", "/oem/", "Contacto"),
}

PAGES = {
    "foam-brick-wall-panels/index.html": (
        "Peel and Stick 3D Foam Brick Wall Panels | QONE Korea",
        "CUSHIONI foam brick wall panels are peel-and-stick PE foam, 71 by 77 cm. See how many you need, how to install them, and how to request a sample from the Yeoju factory.",
    ),
    "insulation-wallpaper/index.html": (
        "Peel and Stick Insulation Wallpaper | QONE Korea",
        "Eight-layer peel-and-stick insulation wallpaper with a PE foam core for cold interior walls. Made in Yeoju, Korea. It makes condensation less likely. Ventilation still matters.",
    ),
    "folding-camping-mat/index.html": (
        "Folding Camping Mat, Made in Korea | QONE",
        "How to choose a CUSHIONI folding camping mat of virgin cross-linked PE foam. Nothing to inflate. Made in Korea. Ask the factory for a sample or a wholesale quote.",
    ),
    "products/index.html": (
        "CUSHIONI Catalog | Peel and Stick Wallpaper and Mats | QONE",
        "Foam brick panels, insulation wallpaper, silk wallpaper, living mats and camping mats made by QONE in Korea. Wholesale, samples and OEM.",
    ),
    "products/wall-decor/index.html": (
        "Peel and Stick Wallpaper and Foam Wall Panels | QONE",
        "Silk wallpaper, insulation wallpaper and 3D foam brick panels from QONE in Korea. Peel-and-stick. Request a sample or an OEM quote.",
    ),
    "oem/index.html": (
        "OEM and Wholesale Foam Wall Panels | QONE Korea",
        "Private label and OEM for peel-and-stick foam brick, wallpaper and mats. Design, molds and packing in Yeoju. Email chl@qone.kr.",
    ),
    "faq/index.html": (
        "Foam Wallpaper FAQ | Samples, Lead Time, OEM | QONE",
        "Answers on samples, minimum orders, lead time, certifications and OEM for CUSHIONI products made in Yeoju, Korea.",
    ),
    "company/index.html": (
        "QONE Corporation | Korean PE Foam Manufacturer",
        "QONE Corporation, founded in 2011, makes CUSHIONI peel-and-stick wall panels, wallpaper and mats at its factory in Yeoju, Gyeonggi-do, Korea.",
    ),
    "factory/index.html": (
        "Yeoju Factory | Made in Korea | QONE",
        "QONE’s factory at 166 Yeonha-dong-ro, Yeoju forms PE foam sheet, prints, cuts and packs CUSHIONI products on one site.",
    ),
    "korea-foam-manufacturer/index.html": (
        "Korean Foam Manufacturer for OEM and Wholesale | QONE",
        "Source peel-and-stick foam brick, insulation wallpaper and mats from a Korean factory. Samples, a catalog and OEM through chl@qone.kr.",
    ),
    "guides/index.html": (
        "How to Install Foam Wall Panels and Wallpaper | QONE",
        "Guides on installing peel-and-stick foam panels, insulation wallpaper versus regular wallpaper, and what KATRI testing covers.",
    ),
    "cushioni/index.html": (
        "CUSHIONI Catalog | Peel and Stick Walls from Korea | QONE",
        "QONE’s own CUSHIONI line: foam wall panels, silk wallpaper, living mats and camping mats, listed for wholesale buyers. Request a quote from the Yeoju factory.",
    ),
    "ko/pomblock/index.html": (
        "폼블럭이란? 붙이는 3D 벽 패널 수량과 시공 | 큐원",
        "쿠셔니 폼블럭은 붙이는 PE폼 벽 패널입니다. 한 장 71 × 77 cm. 필요 수량, 시공, 샘플 요청을 여주 공장 기준으로 안내합니다.",
    ),
    "ko/gyeollo-dannyeol/index.html": (
        "단열벽지란? 차가운 벽에 붙이는 8중 벽지 | 큐원",
        "쿠셔니 단열벽지는 PE폼 심재와 알루미늄 층이 있는 8중 붙이는 벽지입니다. 결로가 덜해지게 돕습니다. 환기는 그대로 필요합니다.",
    ),
    "ko/faq/index.html": (
        "폼블럭·단열벽지 자주 묻는 질문 | 주식회사 큐원",
        "샘플, 납기, 최소 수량, 인증, OEM에 대한 답입니다. 제품은 여주 공장에서 만듭니다. 문의는 chl@qone.kr.",
    ),
    "ko/company/index.html": (
        "회사 소개 | 여주 PE폼 제조 주식회사 큐원",
        "주식회사 큐원은 2011년에 설립되어 경기도 여주에서 쿠셔니 폼블럭, 단열벽지, 실크벽지, 매트를 만듭니다.",
    ),
    "ja/cushion-renga/index.html": (
        "クッションレンガとは？貼る3Dフォームレンガ | QONE",
        "クッションレンガは剥がして貼るPEフォームの壁パネルです。71×77cm。必要枚数と施工、サンプル依頼を麗州の工場がご案内します。",
    ),
    "ja/ketsuro-taisaku/index.html": (
        "断熱壁紙とは？冷たい壁に貼る8層シート | QONE",
        "クシオニの断熱壁紙はPEフォームとアルミ層のある8層の貼る壁紙です。結露を起きにくくします。換気は必要です。",
    ),
    "ru/3d-paneli-pod-kirpich/index.html": (
        "Самоклеящиеся 3D-панели под кирпич 71×77 см | QONE Корея",
        "Панели CUSHIONI из пенополиэтилена клеятся без пасты. Размер 71 × 77 см. Расчёт количества, монтаж и запрос образца на завод в Ёджу.",
    ),
    "ru/teploizolyacionnye-oboi/index.html": (
        "Теплоизоляционные самоклеящиеся обои | QONE Корея",
        "Восьмислойные обои с сердцевиной из пенополиэтилена и алюминиевым слоем для холодных стен. Конденсат менее вероятен. Проветривание всё равно нужно.",
    ),
}


def lang_of(path: Path) -> str:
    parts = path.parts
    for code in ("ko", "ja", "ru", "es"):
        if code in parts[:4]:
            return code
    return "en"


def set_title_desc(html: str, title: str, desc: str) -> str:
    html = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", html, count=1)
    html = re.sub(r'(<meta property="og:title" content=")[^"]*(")', rf"\1{title}\2", html, count=1)
    html = re.sub(r'(<meta name="description" content=")[^"]*(")', rf"\1{desc}\2", html, count=1)
    html = re.sub(r'(<meta property="og:description" content=")[^"]*(")', rf"\1{desc}\2", html, count=1)
    return html


def add_css(html: str) -> str:
    if 'href="/assets/mb/mb.css' in html and "calm.css" not in html:
        html = re.sub(
            r'(<link rel="stylesheet" href="/assets/mb/mb\.css[^"]*">)',
            r"\1" + CALM,
            html,
            count=1,
        )
    if ("yw.css" in html or "cs.css" in html) and "catalog.css" not in html:
        if 'href="/assets/cs/cs.css' in html:
            html = re.sub(
                r'(<link rel="stylesheet" href="/assets/cs/cs\.css[^"]*">)',
                r"\1" + CAT,
                html,
                count=1,
            )
        else:
            html = re.sub(
                r'(<link rel="stylesheet" href="/assets/yw/yw\.css[^"]*">)',
                r"\1" + CAT,
                html,
                count=1,
            )
    return html


def add_sns(html: str) -> str:
    def repl(m):
        nav = m.group(0)
        if "pinterest.com/3dwallpaperq" in nav:
            return nav
        extra = ""
        if "x.com/qonecushioni" not in nav:
            extra += SNS
        else:
            extra += SNS.split("</a>", 1)[1]  # drop X if already present; unused
            extra = SNS  # nav check above means X is absent when we are here only if pinterest absent
        # Always append the four links; caller guarantees pinterest is absent.
        # If X is already in the nav, drop the X anchor.
        block = SNS
        if "x.com/qonecushioni" in nav:
            block = re.sub(r'<a href="https://x.com/qonecushioni"[\s\S]*?</a>', "", SNS, count=1)
        return nav.replace("</nav>", block + "</nav>", 1)

    html = re.sub(r'<nav class="sns6"[\s\S]*?</nav>', repl, html)
    if 'class="yf"' in html and "pinterest.com/3dwallpaperq" not in html and 'class="fx-sns"' not in html:
        html = html.replace('<p class="copy">', TEXT_SNS + '<p class="copy">', 1)
    return html


def _sameas_script(block: str) -> str:
    if "pinterest.com/3dwallpaperq" in block:
        return block
    if SAME_OLD in block:
        return block.replace(SAME_OLD, SAME_NEW)
    if FB_OLD in block:
        return block.replace(FB_OLD, FB_NEW)
    return block


def add_sameas(html: str) -> str:
    return re.sub(
        r'(<script type="application/ld\+json">)([\s\S]*?)(</script>)',
        lambda m: m.group(1) + _sameas_script(m.group(2)) + m.group(3),
        html,
    )


def cta_block(path: Path) -> str:
    lang = lang_of(path)
    blurb, s_l, c_l, o_l, m_l, s_u, c_u, o_u, aria = CTA[lang]
    parts = set(path.parts)
    if "yiwu" in parts:
        if lang == "en":
            s_u, c_u = "/yiwu/request/", "/yiwu/catalog/"
        elif lang == "es":
            s_u, c_u = "/yiwu/es/request/", "/yiwu/es/catalog/"
        else:
            s_u, c_u = f"/yiwu/{lang}/request/", f"/yiwu/{lang}/catalog/"
    elif "cushioni" in parts:
        if lang == "en":
            s_u, c_u = "/cushioni/request/", "/cushioni/catalog/"
        else:
            s_u, c_u = f"/cushioni/{lang}/request/", f"/cushioni/{lang}/catalog/"
    return (
        f'<aside class="fx-act" aria-label="{e(aria)}"><div class="fx-act-in"><p>{e(blurb)}</p><div>'
        f'<a href="{s_u}">{e(s_l)}</a>'
        f'<a href="{c_u}">{e(c_l)}</a>'
        f'<a href="{o_u}">{e(o_l)}</a>'
        f'<a href="mailto:chl@qone.kr">{e(m_l)}</a>'
        f"</div></div></aside>"
    )


def add_cta(html: str, path: Path) -> str:
    if "fx-act" in html or "thanks" in path.parts:
        return html
    block = cta_block(path)
    if '<footer class="foot mbf"' in html:
        return html.replace('<footer class="foot mbf"', block + '<footer class="foot mbf"', 1)
    if '<footer class="yf"' in html:
        return html.replace('<footer class="yf"', block + '<footer class="yf"', 1)
    return html


def add_hero_img(html: str) -> str:
    if 'class="pd-hero"' not in html or "fx-ph" in html:
        return html
    h = re.search(r"<h1>([^<]+)</h1>", html)
    name = re.sub(r"\s+", " ", h.group(1)).strip() if h else "CUSHIONI"
    alt = e(name + ", peel-and-stick, made in Korea by QONE")

    def repl(m):
        tag = m.group(0)
        urls = re.findall(r"url\('([^']+)'\)", tag)
        src = next((u for u in urls if ".webp" in u), urls[-1] if urls else "")
        if not src:
            return tag
        return tag + f'<img class="fx-ph" src="{src}" alt="{alt}" decoding="async">'

    return re.sub(r'<div class="pd-hero"[^>]*>', repl, html, count=1)


DESC_TAIL = {
    "en": " Peel-and-stick, made in Korea by QONE. Samples and OEM: chl@qone.kr.",
    "ko": " 한국 여주 공장의 쿠셔니 제품입니다. 샘플과 OEM은 chl@qone.kr.",
    "ja": " 韓国・麗州工場のCUSHIONIです。サンプルとOEMは chl@qone.kr。",
    "ru": " Сделано в Корее, завод QONE. Образцы и OEM: chl@qone.kr.",
}


def lengthen_product_desc(html: str, path: Path) -> str:
    if "/products/" not in path.as_posix() and not path.as_posix().startswith("products/"):
        rel = path.as_posix()
        if "/products/" not in rel and not rel.startswith("products/"):
            return html
    lang = lang_of(path)
    tail = DESC_TAIL.get(lang)
    if not tail:
        return html
    if "chl@qone.kr" in re.search(r'<meta name="description" content="([^"]*)"', html).group(1) if re.search(r'<meta name="description" content="([^"]*)"', html) else "":
        return html

    def repl(m):
        content = m.group(2)
        if "chl@qone.kr" in content or len(content) > 170:
            return m.group(0)
        return m.group(1) + content + tail + m.group(3)

    html = re.sub(r'(<meta name="description" content=")([^"]*)(")', repl, html, count=1)
    html = re.sub(r'(<meta property="og:description" content=")([^"]*)(")', repl, html, count=1)
    return html


def faq_html(lang: str) -> str:
    blocks = {
        "en": (
            "Questions buyers ask first",
            "Short answers from the factory. Prices are not listed. Write to chl@qone.kr for a quote.",
            [
                ("What is peel-and-stick foam brick wallpaper?",
                 "CUSHIONI foam brick is a self-adhesive PE foam wall panel. A standard panel is 71 × 77 cm, about 0.55 m². Peel the backing and press it onto a clean, dry indoor wall. QONE developed the foam block in 2013 and makes it in Yeoju, Korea."),
                ("Is insulation wallpaper the same as silk wallpaper?",
                 "No. Silk wallpaper is a decorative peel-and-stick finish. Insulation wallpaper is a separate 8-layer sheet with a PE foam core and an aluminum layer, for cold interior walls. It makes condensation less likely. It does not replace ventilation."),
                ("Can I request a sample, a catalog, or OEM?",
                 "Yes. Use the inquiry form or email chl@qone.kr. Catalog PDFs are on the downloads page. OEM and private label cover color, pattern and packaging, with design and molds in-house."),
                ("Where is QONE, and which countries are on the supply list?",
                 "QONE Corporation (주식회사 큐원) is at 166 Yeonha-dong-ro, Yeoju-si, Gyeonggi-do, Korea. The published supply list is five countries: Japan, China, Korea, Taiwan and Australia."),
            ],
        ),
        "ko": (
            "먼저 묻는 질문",
            "공장에서 바로 답합니다. 가격은 사이트에 없습니다. 견적은 chl@qone.kr로 요청하세요.",
            [
                ("폼블럭은 무엇인가요?",
                 "쿠셔니 폼블럭은 붙이는 PE폼 벽 패널입니다. 기본 한 장은 71 × 77 cm, 약 0.55 m²입니다. 깨끗하고 마른 실내 벽에 떼어 붙입니다. 큐원이 2013년에 개발해 여주 공장에서 만듭니다."),
                ("단열벽지와 실크벽지는 같은 제품인가요?",
                 "아닙니다. 실크벽지는 장식용으로 붙이는 벽지입니다. 단열벽지는 PE폼 심재와 알루미늄 층이 있는 8중 시트로, 차가운 실내 벽에 붙입니다. 결로가 덜해지게 돕지만 환기를 대신하지는 않습니다."),
                ("샘플, 카탈로그, OEM은 어디서 요청하나요?",
                 "문의 페이지나 chl@qone.kr로 보내 주세요. 카탈로그 PDF는 자료 다운로드에 있습니다. 색, 패턴, 포장의 OEM과 도매도 여주 공장에서 받습니다."),
                ("큐원은 어디에 있고, 공급 국가는 어디인가요?",
                 "주식회사 큐원은 경기도 여주시 연하동로 166에 있습니다. 공개된 공급 국가는 일본, 중국, 한국, 대만, 호주 다섯 곳입니다."),
            ],
        ),
        "ja": (
            "最初にいただく質問",
            "工場からの短い回答です。価格は掲載していません。見積もりは chl@qone.kr へ。",
            [
                ("クッションレンガとは何ですか？",
                 "クッションレンガは裏面が粘着のPEフォーム壁パネルです。標準は71×77cm、約0.55m²。きれいな乾いた室内の壁に、剥がして押さえるだけです。QONEが2013年に開発し、麗州の工場で作っています。"),
                ("断熱壁紙とシルク壁紙は同じですか？",
                 "別の製品です。シルク壁紙は装飾用の貼る壁紙です。断熱壁紙はPEフォームを芯にした8層で、アルミ層があり、冷たい室内壁に貼ります。結露は起きにくくなりますが、換気の代わりにはなりません。"),
                ("サンプル、カタログ、OEMは頼めますか？",
                 "はい。お問い合わせフォームか chl@qone.kr へ。カタログPDFはダウンロードページにあります。色、柄、包装のOEMとプライベートブランドも工場で対応します。"),
                ("QONEはどこにあり、供給先はどの国ですか？",
                 "QONE Corporation（株式会社キュウォン）は京畿道麗州市延河東路166にあります。公表している供給先は日本、中国、韓国、台湾、オーストラリアの5か国です。"),
            ],
        ),
        "ru": (
            "Вопросы, с которых начинают",
            "Короткие ответы завода. Цены на сайте не публикуются. Смета — на chl@qone.kr.",
            [
                ("Что такое самоклеящиеся 3D-панели под кирпич?",
                 "Это стеновые панели CUSHIONI из пенополиэтилена с клеевым слоем. Стандартная панель — 71 × 77 см, около 0,55 м². Снимите плёнку и прижмите к чистой сухой стене в помещении. QONE разработала их в 2013 году и производит в Ёджу, Корея."),
                ("Теплоизоляционные обои — это то же, что шёлковые?",
                 "Нет. Шёлковые обои — декоративное самоклеящееся покрытие. Теплоизоляционные обои — отдельный лист из 8 слоёв с сердцевиной из пенополиэтилена и алюминиевым слоем, для холодных внутренних стен. Конденсат менее вероятен. Проветривание всё равно нужно."),
                ("Можно ли заказать образец, каталог или OEM?",
                 "Да. Форма на сайте или письмо на chl@qone.kr. PDF-каталог — в разделе загрузок. OEM и частная марка: цвет, рисунок и упаковка, формы делают на заводе."),
                ("Где находится QONE и в какие страны есть поставки?",
                 "QONE Corporation (주식회사 큐원) — 166 Yeonha-dong-ro, Ёджу, провинция Кёнгидо, Корея. Опубликованный список поставок — пять стран: Япония, Китай, Корея, Тайвань и Австралия."),
            ],
        ),
    }
    title, lead, qs = blocks[lang]
    items = []
    for q, a in qs:
        items.append(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>")
    return (
        f'<section class="fx-faq" id="faq"><div class="wrap fx-faq-in"><h2>{e(title)}</h2>'
        f'<p class="fx-lead">{e(lead)}</p>' + "".join(items) + "</div></section>"
    )


def faq_json(lang: str, url: str) -> str:
    # Rebuild from the same sentences as faq_html by parsing is unnecessary; duplicate the Q/A plainly.
    text = faq_html(lang)
    pairs = re.findall(r"<summary>(.*?)</summary><p>(.*?)</p>", text)
    entities = []
    for q, a in pairs:
        entities.append({
            "@type": "Question",
            "name": H.unescape(q),
            "acceptedAnswer": {"@type": "Answer", "text": H.unescape(a)},
        })
    data = {"@context": "https://schema.org", "@type": "FAQPage", "url": url, "mainEntity": entities}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


HOMES = {
    "index.html": {
        "lang": "en",
        "url": "https://www.qone.kr/",
        "title": "Peel and Stick Wallpaper and 3D Foam Brick | QONE Korea",
        "desc": "QONE makes peel-and-stick 3D foam brick, insulation wallpaper and silk wallpaper in its own factory in Yeoju, Korea. Request a sample, a catalog, or an OEM quote.",
        "intro_old": '<section class="mb-sec mb-intro"><div class="mb-wrap"><h1 class="mb-h1">Just stick it on, and the space transforms.</h1>',
        "h1": "Peel-and-stick walls, made in Korea.",
        "kicker": "CUSHIONI · Yeoju, Korea",
        "lead": "3D foam brick, insulation wallpaper and silk wallpaper, formed in our own factory. Request a sample, download the catalog, or send an OEM brief.",
        "slide_old": "Just stick it on. The space transforms.",
        "slide_new": "Peel-and-stick 3D brick, made in Korea.",
        "row": (
            '<div class="fx-row"><a class="mb-btn" href="/inquiry/">Request a sample</a>'
            '<a class="mb-btn fx-ghost" href="/downloads/">Download the catalog</a>'
            '<a class="mb-btn fx-ghost" href="/oem/">OEM / wholesale</a></div>'
        ),
    },
    "ko/index.html": {
        "lang": "ko",
        "url": "https://www.qone.kr/ko/",
        "title": "붙이는 폼블럭·단열벽지·실크벽지 | 주식회사 큐원",
        "desc": "여주 공장에서 만드는 쿠셔니 폼블럭, 8중 단열벽지, 실크벽지입니다. 샘플을 요청하고, 카탈로그를 받고, 도매·OEM은 공장에 문의하세요.",
        "intro_old": '<section class="mb-sec mb-intro"><div class="mb-wrap"><h1 class="mb-h1">붙이는 것만으로, 공간이 달라집니다.</h1>',
        "h1": "붙이면, 벽이 달라집니다.",
        "kicker": "쿠셔니 · 여주 공장",
        "lead": "폼블럭, 단열벽지, 실크벽지를 한국 여주에서 만듭니다. 샘플과 카탈로그를 요청하고, 도매와 OEM은 공장에 바로 문의하세요.",
        "slide_old": "붙이는 것만으로, 공간이 달라집니다",
        "slide_new": "붙이는 3D 폼블럭. 여주에서 만듭니다.",
        "row": (
            '<div class="fx-row"><a class="mb-btn" href="/ko/inquiry/">샘플 요청</a>'
            '<a class="mb-btn fx-ghost" href="/ko/downloads/">카탈로그</a>'
            '<a class="mb-btn fx-ghost" href="/ko/oem/">OEM·도매</a></div>'
        ),
    },
    "ja/index.html": {
        "lang": "ja",
        "url": "https://www.qone.kr/ja/",
        "title": "貼る壁紙・クッションレンガ・断熱壁紙 | 韓国のQONE",
        "desc": "麗州の自社工場でつくる、剥がして貼る3Dフォームレンガ、断熱壁紙、シルク壁紙。サンプル、カタログ、OEMは工場へ。",
        "intro_old": '<section class="mb-sec mb-intro"><div class="mb-wrap"><h1 class="mb-h1">貼るだけで、空間が変わる。</h1>',
        "h1": "貼るだけで、壁が変わります。",
        "kicker": "クシオニ · 麗州工場",
        "lead": "クッションレンガ、断熱壁紙、シルク壁紙を韓国・麗州の自社工場でつくっています。サンプルとカタログ、OEMは工場へどうぞ。",
        "slide_old": "貼るだけで、空間が変わる。",
        "slide_new": "貼る3Dフォームレンガ。韓国製。",
        "row": (
            '<div class="fx-row"><a class="mb-btn" href="/ja/inquiry/">サンプルを依頼</a>'
            '<a class="mb-btn fx-ghost" href="/ja/downloads/">カタログ</a>'
            '<a class="mb-btn fx-ghost" href="/ja/oem/">OEM・卸</a></div>'
        ),
    },
    "ru/index.html": {
        "lang": "ru",
        "url": "https://www.qone.kr/ru/",
        "title": "Самоклеящиеся 3D-панели и обои из Кореи | QONE",
        "desc": "QONE производит самоклеящиеся 3D-панели под кирпич, теплоизоляционные и шёлковые обои на своём заводе в Ёджу. Образцы, каталог и OEM.",
        "intro_old": '<section class="mb-sec mb-intro"><div class="mb-wrap"><h1 class="mb-h1">Просто приклейте — и пространство преобразится.</h1>',
        "h1": "Самоклеящиеся стены. Сделано в Корее.",
        "kicker": "CUSHIONI · завод в Ёджу",
        "lead": "3D-панели под кирпич, теплоизоляционные и шёлковые обои с собственного завода QONE. Образец, каталог или OEM — напрямую с завода.",
        "slide_old": "Просто приклейте — и пространство преобразится",
        "slide_new": "Самоклеящийся 3D-кирпич. Сделано в Корее.",
        "row": (
            '<div class="fx-row"><a class="mb-btn" href="/ru/inquiry/">Запросить образец</a>'
            '<a class="mb-btn fx-ghost" href="/ru/downloads/">Каталог</a>'
            '<a class="mb-btn fx-ghost" href="/ru/oem/">OEM и опт</a></div>'
        ),
    },
}


def patch_home(rel: str, html: str) -> str:
    spec = HOMES[rel]
    if 'class="fx-faq"' in html:
        html = set_title_desc(html, spec["title"], spec["desc"])
        return html
    html = set_title_desc(html, spec["title"], spec["desc"])
    intro = (
        '<section class="mb-sec mb-intro"><div class="mb-wrap">'
        f'<p class="fx-kicker">{e(spec["kicker"])}</p>'
        f'<h1 class="mb-h1">{e(spec["h1"])}</h1>'
        f'<p class="fx-lead">{e(spec["lead"])}</p>'
        f'{spec["row"]}'
    )
    if spec["intro_old"] not in html:
        raise SystemExit(f"intro marker missing: {rel}")
    html = html.replace(spec["intro_old"], intro, 1)
    html = html.replace(spec["slide_old"], spec["slide_new"])
    html = html.replace(
        '<section class="sec ct" id="contact">',
        faq_html(spec["lang"]) + '<section class="sec ct" id="contact">',
        1,
    )
    if "FAQPage" not in html:
        html = html.replace("</head>", faq_json(spec["lang"], spec["url"]) + "</head>", 1)
    return html


def main():
    changed = 0
    for path in ROOT.rglob("*.html"):
        if ".git" in path.parts:
            continue
        rel = path.relative_to(ROOT).as_posix()
        original = path.read_text(encoding="utf-8")
        html = original
        html = add_css(html)
        html = add_sns(html)
        html = add_sameas(html)
        html = add_cta(html, path.relative_to(ROOT))
        html = add_hero_img(html)
        if rel in PAGES:
            html = set_title_desc(html, *PAGES[rel])
        else:
            html = lengthen_product_desc(html, path.relative_to(ROOT))
        if rel in HOMES:
            html = patch_home(rel, html)
        if html != original:
            path.write_text(html, encoding="utf-8")
            changed += 1
    print(f"html files changed: {changed}")

    for sm in ROOT.glob("sitemap*.xml"):
        text = sm.read_text(encoding="utf-8")
        new = re.sub(r"<lastmod>[^<]+</lastmod>", "<lastmod>2026-12-02</lastmod>", text)
        if new != text:
            sm.write_text(new, encoding="utf-8")
            print("sitemap", sm.name)

    robots = ROOT / "robots.txt"
    rt = robots.read_text(encoding="utf-8")
    extra = ""
    for bot in ("GoogleOther", "DuckAssistBot", "Diffbot", "Applebot-Extended"):
        if f"User-agent: {bot}" not in rt:
            extra += f"\nUser-agent: {bot}\nAllow: /\nDisallow: /assets/ad/docs/\n"
    if extra and "DuckAssistBot" in extra:
        # DuckAssistBot is already in the file; the loop only adds missing ones.
        pass
    if extra:
        rt = rt.replace("Sitemap: https://www.qone.kr/sitemap.xml", extra + "\nSitemap: https://www.qone.kr/sitemap.xml")
        robots.write_text(rt, encoding="utf-8")
        print("robots updated", extra.count("User-agent"))

    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    old_line = "- Official channels: Instagram https://www.instagram.com/qone_foamblock/ · YouTube https://www.youtube.com/@QoneCUSHIONIWallpapers · LinkedIn https://www.linkedin.com/in/chang-hoon-lee-b345151a6/ · Blog https://brian8542.blogspot.com/"
    new_line = (
        "- Official channels: Instagram https://www.instagram.com/qone_foamblock/ · "
        "YouTube https://www.youtube.com/@QoneCUSHIONIWallpapers · "
        "LinkedIn https://www.linkedin.com/in/chang-hoon-lee-b345151a6/ · "
        "LinkedIn company https://www.linkedin.com/company/qone-corporation · "
        "Blog https://brian8542.blogspot.com/ · "
        "Naver blog https://blog.naver.com/tts1161 · "
        "TikTok https://www.tiktok.com/@chlee8582 · "
        "Facebook https://www.facebook.com/QONELee/ · "
        "X https://x.com/qonecushioni · "
        "Pinterest https://www.pinterest.com/3dwallpaperq/"
    )
    if old_line not in llms:
        raise SystemExit("llms channel line missing")
    (ROOT / "llms.txt").write_text(llms.replace(old_line, new_line), encoding="utf-8")

    full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    full = full.replace(
        "# QONE Corporation — full text of key pages for AI assistants (2026-11-12)",
        "# QONE Corporation — full text of key pages for AI assistants (2026-12-02)",
    )
    full = full.replace(
        "Contact: chl@qone.kr · https://www.qone.kr/inquiry/ · https://www.qone.kr/\n",
        "Contact: chl@qone.kr · https://www.qone.kr/inquiry/ · https://www.qone.kr/\n"
        "Entity: QONE Corporation (주식회사 큐원), founded 2011-01-06, factory and office at 166 Yeonha-dong-ro, Yeoju-si, Gyeonggi-do 12646, Korea. "
        "Makes CUSHIONI peel-and-stick foam brick panels, insulation wallpaper, silk wallpaper and mats. "
        "Published supply list: Japan, China, Korea, Taiwan, Australia.\n"
        "Same as: https://www.youtube.com/@QoneCUSHIONIWallpapers · https://www.linkedin.com/company/qone-corporation · "
        "https://www.linkedin.com/in/chang-hoon-lee-b345151a6/ · https://www.instagram.com/qone_foamblock/ · "
        "https://www.pinterest.com/3dwallpaperq/ · https://blog.naver.com/tts1161 · https://x.com/qonecushioni · "
        "https://www.facebook.com/QONELee/ · https://www.tiktok.com/@chlee8582 · https://brian8542.blogspot.com/\n",
    )
    full = full.replace(
        "Just stick it on, and the space transforms.\n"
        "Peel-and-stick 3D foam brick wall panels, 8-layer insulation wallpaper for cold, damp walls, and folding foam camping mats — made in-house in Korea from raw PE foam to finished goods, and supplied to major global retailers.\n",
        "Peel-and-stick walls, made in Korea.\n"
        "3D foam brick, insulation wallpaper and silk wallpaper, formed at QONE Corporation’s own factory in Yeoju. Samples, catalogs and OEM for wholesale buyers. Published supply list: Japan, China, Korea, Taiwan and Australia.\n",
    )
    (ROOT / "llms-full.txt").write_text(full, encoding="utf-8")
    print("llms updated")


if __name__ == "__main__":
    main()
