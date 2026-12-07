#!/usr/bin/env python3
"""Генерує статичний сайт-архів курсової у website/.

Запуск з кореня репозиторію:  python3 scripts/build_site.py
Тексти казок і список літератури лежать у scripts/site/*.json,
решта вмісту (цифри з розд. III, описи матеріалів) задана нижче.
Усі цифри взято з website/files/coursework.pdf.
"""
import csv
import html
import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "website")
DATA = os.path.join(ROOT, "scripts", "site")
BASE = "https://bpfk-kursova.occaecat.tech/"
COLLEGE_URL = "https://bpedk.com.ua/"
PDF_NAME = "Савін Д. Вплив контенту, створеного нейромережами, на психіку дошкільників (курсова, 2026).pdf"
BUILD_DATE = __import__("datetime").date.today().isoformat()

# ---- schema.org: спільні вузли, на які посилаються сторінки через @id
LD_PERSON = {
    "@type": "Person", "@id": BASE + "#author",
    "name": "Дмитрій Савін", "alternateName": "Dmytrii Savin",
    "url": "https://occaecat.tech",
    "sameAs": ["https://occaecat.tech", "https://github.com/dmitthedazed"],
    "affiliation": {"@id": BASE + "#college"},
}
LD_COLLEGE = {
    "@type": "CollegeOrUniversity", "@id": BASE + "#college",
    "name": "Бердичівський педагогічний фаховий коледж",
    "alternateName": "Berdychiv Pedagogical College",
    "url": COLLEGE_URL,
    "address": {"@type": "PostalAddress", "addressLocality": "Бердичів", "addressCountry": "UA"},
}
LD_WEBSITE = {
    "@type": "WebSite", "@id": BASE + "#website",
    "url": BASE, "name": "Курсова 2026 · вплив ШІ-контенту на дошкільників",
    "inLanguage": ["uk", "en"], "publisher": {"@id": BASE + "#author"},
}
LD_ARTICLE_ID = BASE + "#paper"
LD_ARTICLE = {
    "@type": "ScholarlyArticle", "@id": LD_ARTICLE_ID,
    "headline": "Вплив контенту, створеного нейромережами, на психіку та світогляд дітей дошкільного віку",
    "alternativeHeadline": "The impact of content created by neural networks on the psyche and worldview of preschool children",
    "genre": "курсова робота з дитячої психології",
    "abstract": ("Емпіричне дослідження: корпус із 15 матеріалів (6 відео, 9 казок), традиційних, гібридних і згенерованих ШІ. "
                 "Їх наосліп оцінили 144 дорослих (62 вихователі ЗДО і 82 батьки) і проаналізували за кодбуком. "
                 "Дорослі не змогли надійно відрізнити ШІ-казки від традиційних: ШІ-тексти правильно впізнавали у 29,4 і 44,1 % "
                 "випадків при рівні випадковості 33,3 %, казки Сухомлинського у 83,3 %. ШІ-відео впізнавали легко (84,1 %), "
                 "а традиційну анімацію лише у 17,9 % (вихователі: 0 %). За кодбуком добрий промпт робить ШІ-казку майже "
                 "рівною класиці (97,2 проти 80,6 %)."),
    "inLanguage": "uk",
    "author": {"@id": BASE + "#author"},
    "contributor": {"@type": "Person", "name": "Б. О. Павленко", "roleName": "науковий керівник"},
    "sourceOrganization": {"@id": BASE + "#college"},
    "datePublished": "2026-05",
    "numberOfPages": 56,
    "keywords": ["ШІ-контент", "генеративний ШІ", "дошкільники", "дитяча психологія", "медіаграмотність",
                 "Сухомлинський", "сліпе оцінювання", "AI-generated content", "preschool children"],
    "about": [{"@type": "Thing", "name": "генеративний штучний інтелект"}, {"@type": "Thing", "name": "дитячий медіаконтент"}],
    "url": BASE,
    "encoding": {"@type": "MediaObject", "contentUrl": BASE + "files/coursework.pdf", "encodingFormat": "application/pdf"},
    "isAccessibleForFree": True,
}


def ld_script(*nodes):
    """Один <script type=application/ld+json> з @graph."""
    data = {"@context": "https://schema.org", "@graph": list(nodes)}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"


def ld_crumbs(*items):
    """items: (назва, шлях від BASE)."""
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}


def iso_len(t):
    """«~27 хв» / «16 хв 50 с» → ISO 8601 тривалість."""
    mm = re.search(r"(\d+)\s*хв", t); ss = re.search(r"(\d+)\s*с\b", t)
    return "PT" + (f"{mm.group(1)}M" if mm else "") + (f"{ss.group(1)}S" if ss else "")
V = "20261204-3"  # кеш-бастинг для css/js

TALES = json.load(open(os.path.join(DATA, "tales.json"), encoding="utf-8"))
REFS = json.load(open(os.path.join(DATA, "references.json"), encoding="utf-8"))


def e(s):
    return html.escape(s, quote=True)


def src_link(text, url):
    """«Соняшник ТБ (YouTube), 2022» → назва каналу стає посиланням на канал."""
    name, sep, rest = text.partition(" (YouTube)")
    if not url or not sep:
        return e(text)
    return f'<a class="ch-link" href="{e(url)}" target="_blank" rel="noopener">{e(name)}</a>{e(sep + rest)}'


def L(uk, en, tag="span", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag} data-l="uk" lang="uk"{c}>{uk}</{tag}><{tag} data-l="en" lang="en"{c}>{en}</{tag}>'


# ---------------------------------------------------------------- іконки
ICON = {
    "arrow": '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 10h12M11 5l5 5-5 5"/></svg>',
    "back": '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 10H4M9 5l-5 5 5 5"/></svg>',
    "out": '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 13 14 6M8 6h6v6"/></svg>',
    "down": '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3v10M5 9l5 5 5-5M4 17h12"/></svg>',
    "pdf_sheet": '<svg class="pdf-sheet" viewBox="0 0 44 58" fill="none" stroke-linecap="round" aria-hidden="true"><line x1="9" y1="7" x2="35" y2="7" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.2"/><line x1="12" y1="10" x2="32" y2="10" stroke="currentColor" stroke-opacity="0.22" stroke-width="1"/><line x1="15" y1="15" x2="29" y2="15" stroke="currentColor" stroke-opacity="0.65" stroke-width="1.5"/><line x1="8" y1="20" x2="36" y2="20" stroke="var(--blue)" stroke-width="1.7"/><line x1="10" y1="23.5" x2="34" y2="23.5" stroke="var(--blue)" stroke-width="1.7"/><line x1="14" y1="27" x2="30" y2="27" stroke="var(--blue)" stroke-width="1.7"/><line x1="23" y1="33" x2="36" y2="33" stroke="currentColor" stroke-opacity="0.32" stroke-width="1.1"/><line x1="23" y1="36" x2="35" y2="36" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.1"/><line x1="23" y1="39" x2="34" y2="39" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.1"/><line x1="23" y1="42" x2="36" y2="42" stroke="currentColor" stroke-opacity="0.24" stroke-width="1.1"/><line x1="11" y1="48" x2="33" y2="48" stroke="currentColor" stroke-opacity="0.2" stroke-width="1"/><line x1="16" y1="53" x2="28" y2="53" stroke="currentColor" stroke-opacity="0.25" stroke-width="1"/></svg>',
    "csv_sheet": '<svg class="pdf-sheet" viewBox="0 0 44 58" fill="none" aria-hidden="true"><rect x="6" y="7" width="32" height="6" rx="1.5" fill="var(--blue)" fill-opacity="0.16"/><line x1="6" y1="13" x2="38" y2="13" stroke="var(--blue)" stroke-width="1.2"/><line x1="6" y1="20" x2="38" y2="20" stroke="currentColor" stroke-opacity="0.18" stroke-width="0.9"/><line x1="6" y1="27" x2="38" y2="27" stroke="currentColor" stroke-opacity="0.18" stroke-width="0.9"/><line x1="6" y1="34" x2="38" y2="34" stroke="currentColor" stroke-opacity="0.18" stroke-width="0.9"/><line x1="6" y1="41" x2="38" y2="41" stroke="currentColor" stroke-opacity="0.18" stroke-width="0.9"/><line x1="6" y1="48" x2="38" y2="48" stroke="currentColor" stroke-opacity="0.18" stroke-width="0.9"/><line x1="17" y1="7" x2="17" y2="52" stroke="currentColor" stroke-opacity="0.18" stroke-width="0.9"/><line x1="28" y1="7" x2="28" y2="52" stroke="currentColor" stroke-opacity="0.18" stroke-width="0.9"/><g stroke-linecap="round"><line x1="9" y1="10" x2="14" y2="10" stroke="var(--blue)" stroke-width="1.4"/><line x1="20" y1="10" x2="25" y2="10" stroke="var(--blue)" stroke-width="1.4"/><line x1="31" y1="10" x2="35" y2="10" stroke="var(--blue)" stroke-width="1.4"/><line x1="9" y1="16.5" x2="14" y2="16.5" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.2"/><line x1="20" y1="16.5" x2="25" y2="16.5" stroke="currentColor" stroke-opacity="0.35" stroke-width="1.2"/><line x1="31" y1="16.5" x2="34" y2="16.5" stroke="var(--blue)" stroke-width="1.3"/><line x1="9" y1="23.5" x2="14" y2="23.5" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.2"/><line x1="20" y1="23.5" x2="24" y2="23.5" stroke="currentColor" stroke-opacity="0.35" stroke-width="1.2"/><line x1="31" y1="23.5" x2="34" y2="23.5" stroke="#c8333b" stroke-width="1.3"/><line x1="9" y1="30.5" x2="14" y2="30.5" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.2"/><line x1="20" y1="30.5" x2="25" y2="30.5" stroke="currentColor" stroke-opacity="0.35" stroke-width="1.2"/><line x1="31" y1="30.5" x2="35" y2="30.5" stroke="currentColor" stroke-opacity="0.35" stroke-width="1.2"/><line x1="9" y1="37.5" x2="14" y2="37.5" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.2"/><line x1="20" y1="37.5" x2="24" y2="37.5" stroke="currentColor" stroke-opacity="0.35" stroke-width="1.2"/><line x1="31" y1="37.5" x2="34" y2="37.5" stroke="var(--blue)" stroke-width="1.3"/></g></svg>',
    "sun": '<svg class="sun" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><circle cx="10" cy="10" r="3.4"/><path d="M10 2.5v1.8M10 15.7v1.8M2.5 10h1.8M15.7 10h1.8M4.7 4.7l1.3 1.3M14 14l1.3 1.3M4.7 15.3 6 14M14 6l1.3-1.3"/></svg>',
    "moon": '<svg class="moon" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M15.8 12.6A6.5 6.5 0 0 1 7.4 4.2a6.5 6.5 0 1 0 8.4 8.4Z"/></svg>',
    "menu": '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M3.5 7h13M3.5 13h13"/></svg>',
    "play": '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M7 5.5v9l7-4.5-7-4.5Z"/></svg>',
    "copy": '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="7" width="9" height="10" rx="2"/><path d="M4.5 13H4a1.5 1.5 0 0 1-1.5-1.5v-7A1.5 1.5 0 0 1 4 3h6.5A1.5 1.5 0 0 1 12 4.5V5"/></svg>',
    "openai": '<svg class="ai-ico" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M22.2819 9.8211a5.9847 5.9847 0 0 0-.5157-4.9108 6.0462 6.0462 0 0 0-6.5098-2.9A6.0651 6.0651 0 0 0 4.9807 4.1818a5.9847 5.9847 0 0 0-3.9977 2.9 6.0462 6.0462 0 0 0 .7427 7.0966 5.98 5.98 0 0 0 .511 4.9107 6.051 6.051 0 0 0 6.5146 2.9001A5.9847 5.9847 0 0 0 13.2599 24a6.0557 6.0557 0 0 0 5.7718-4.2058 5.9894 5.9894 0 0 0 3.9977-2.9001 6.0557 6.0557 0 0 0-.7475-7.0729zm-9.022 12.6081a4.4755 4.4755 0 0 1-2.8764-1.0408l.1419-.0804 4.7783-2.7582a.7948.7948 0 0 0 .3927-.6813v-6.7369l2.02 1.1686a.071.071 0 0 1 .038.052v5.5826a4.504 4.504 0 0 1-4.4945 4.4944zm-9.6607-4.1254a4.4708 4.4708 0 0 1-.5346-3.0137l.142.0852 4.783 2.7582a.7712.7712 0 0 0 .7806 0l5.8428-3.3685v2.3324a.0804.0804 0 0 1-.0332.0615L9.74 19.9502a4.4992 4.4992 0 0 1-6.1408-1.6464zM2.3408 7.8956a4.485 4.485 0 0 1 2.3655-1.9728V11.6a.7664.7664 0 0 0 .3879.6765l5.8144 3.3543-2.0201 1.1685a.0757.0757 0 0 1-.071 0l-4.8303-2.7865A4.504 4.504 0 0 1 2.3408 7.872zm16.5963 3.8558L13.1038 8.364 15.1192 7.2a.0757.0757 0 0 1 .071 0l4.8303 2.7913a4.4944 4.4944 0 0 1-.6765 8.1042v-5.6772a.79.79 0 0 0-.407-.667zm2.0107-3.0231l-.142-.0852-4.7735-2.7818a.7759.7759 0 0 0-.7854 0L9.409 9.2297V6.8974a.0662.0662 0 0 1 .0284-.0615l4.8303-2.7866a4.4992 4.4992 0 0 1 6.6802 4.66zM8.3065 12.863l-2.02-1.1638a.0804.0804 0 0 1-.038-.0567V6.0742a4.4992 4.4992 0 0 1 7.3757-3.4537l-.142.0805L8.704 5.459a.7948.7948 0 0 0-.3927.6813zm1.0976-2.3654l2.602-1.4998 2.6069 1.4998v2.9994l-2.5974 1.4997-2.6067-1.4997Z"/></svg>',
    "claude": '<svg class="ai-ico ai-ico-claude" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="m4.7144 15.9555 4.7174-2.6471.079-.2307-.079-.1275h-.2307l-.7893-.0486-2.6956-.0729-2.3375-.0971-2.2646-.1214-.5707-.1215-.5343-.7042.0546-.3522.4797-.3218.686.0608 1.5179.1032 2.2767.1578 1.6514.0972 2.4468.255h.3886l.0546-.1579-.1336-.0971-.1032-.0972L6.973 9.8356l-2.55-1.6879-1.3356-.9714-.7225-.4918-.3643-.4614-.1578-1.0078.6557-.7225.8803.0607.2246.0607.8925.686 1.9064 1.4754 2.4893 1.8336.3643.3035.1457-.1032.0182-.0728-.164-.2733-1.3539-2.4467-1.445-2.4893-.6435-1.032-.17-.6194c-.0607-.255-.1032-.4674-.1032-.7285L6.287.1335 6.6997 0l.9957.1336.419.3642.6192 1.4147 1.0018 2.2282 1.5543 3.0296.4553.8985.2429.8318.091.255h.1579v-.1457l.1275-1.706.2368-2.0947.2307-2.6957.0789-.7589.3764-.9107.7468-.4918.5828.2793.4797.686-.0668.4433-.2853 1.8517-.5586 2.9021-.3643 1.9429h.2125l.2429-.2429.9835-1.3053 1.6514-2.0643.7286-.8196.85-.9046.5464-.4311h1.0321l.759 1.1293-.34 1.1657-1.0625 1.3478-.8804 1.1414-1.2628 1.7-.7893 1.36.0729.1093.1882-.0183 2.8535-.607 1.5421-.2794 1.8396-.3157.8318.3886.091.3946-.3278.8075-1.967.4857-2.3072.4614-3.4364.8136-.0425.0304.0486.0607 1.5482.1457.6618.0364h1.621l3.0175.2247.7892.522.4736.6376-.079.4857-1.2142.6193-1.6393-.3886-3.825-.9107-1.3113-.3279h-.1822v.1093l1.0929 1.0686 2.0035 1.8092 2.5075 2.3314.1275.5768-.3218.4554-.34-.0486-2.2039-1.6575-.85-.7468-1.9246-1.621h-.1275v.17l.4432.6496 2.3436 3.5214.1214 1.0807-.17.3521-.6071.2125-.6679-.1214-1.3721-1.9246L14.38 17.959l-1.1414-1.9428-.1397.079-.674 7.2552-.3156.3703-.7286.2793-.6071-.4614-.3218-.7468.3218-1.4753.3886-1.9246.3157-1.53.2853-1.9004.17-.6314-.0121-.0425-.1397.0182-1.4328 1.9672-2.1796 2.9446-1.7243 1.8456-.4128.164-.7164-.3704.0667-.6618.4008-.5889 2.386-3.0357 1.4389-1.882.929-1.0868-.0062-.1579h-.0546l-6.3385 4.1164-1.1293.1457-.4857-.4554.0608-.7467.2307-.2429 1.9064-1.3114Z"/></svg>',
    "gemini": '<svg class="ai-ico ai-ico-gemini" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 0C12 6.627 6.627 12 0 12c6.627 0 12 5.373 12 12 0-6.627 5.373-12 12-12-6.627 0-12-5.373-12-12Z"/></svg>',
}

# ---------------------------------------------------------------- корпус
# Нумерація як у фінальній роботі (Додаток 2). Адреси m/<код>/ збігаються зі старими QR-кодами.
ORIGIN = {
    "trad": ("людина", "human"),
    "hy": ("гібрид", "hybrid"),
    "ai": ("ШІ", "AI"),
}
GROUPS = [
    {
        "id": "g1", "cat": "1",
        "uk": "Традиційна анімація", "en": "Traditional animation",
        "dk": "Професійні мультфільми українською мовою.", "de": "Professional cartoons dubbed in Ukrainian.",
        "score": 94.4,
    },
    {
        "id": "g2", "cat": "2",
        "uk": "ШІ-генероване та гібридне відео", "en": "AI-generated and hybrid video",
        "dk": "Нейромережевий відеоряд або ШІ-озвучення; походження визначено за непрямими ознаками.",
        "de": "Neural-network visuals or AI voiceover; origin identified by indirect markers.",
        "score": 72.2,
    },
    {
        "id": "g3", "cat": "3",
        "uk": "Казки В. О. Сухомлинського", "en": "Tales by V. O. Sukhomlynsky",
        "dk": "Вибрані твори, т. 3, 1977.", "de": "Selected works, vol. 3, 1977.",
        "score": 100.0,
    },
    {
        "id": "g4b", "cat": "4б",
        "uk": "ШІ-казки за мінімальним промптом", "en": "AI tales, minimal prompt",
        "dk": "Задано лише вік дітей.", "de": "Only the children's age was given.",
        "score": 80.6,
    },
    {
        "id": "g4a", "cat": "4а",
        "uk": "ШІ-казки за структурованим промптом", "en": "AI tales, structured prompt",
        "dk": "Жанр, вік, сюжет, обсяг, мова й етичні обмеження задано явно.",
        "de": "Genre, age, plot, length, language and ethical limits spelled out.",
        "score": 97.2,
    },
]
GROUP_LABEL = {
    "g1": ("кат. 1", "cat. 1"), "g2": ("кат. 2", "cat. 2"), "g3": ("кат. 3", "cat. 3"),
    "g4a": ("кат. 4а", "cat. 4a"), "g4b": ("кат. 4б", "cat. 4b"),
}

M = [
    # відео
    dict(n="V1", slug="grk", kind="video", o="trad", g="g1",
         uk="Ґруффало", en="The Gruffalo", src_uk="Соняшник ТБ (YouTube), 2022", src_en="Sonyashnyk TV (YouTube), 2022",
         len_uk="~27 хв", len_en="~27 min", what_uk="традиційна анімація", what_en="traditional animation",
         drive="https://drive.google.com/file/d/1FtbJWwuSbrPLpqI1wZK1TYpQh2sk2xMB/view?usp=drive_link",
         yt="FZeWJl2HdqQ", ch="https://www.youtube.com/@SunflowerTVOfficial"),  # QR у Додатку 2, с. 44
    dict(n="V2", slug="pkd", kind="video", o="trad", g="g1",
         uk="Кротик і Панда. Серія 2: Вечірка для Кротика", en="The Mole and the Panda. Ep. 2: A Party for the Mole",
         src_uk="Multplaneta UA (YouTube), 2023", src_en="Multplaneta UA (YouTube), 2023",
         len_uk="~10 хв", len_en="~10 min", what_uk="традиційна анімація", what_en="traditional animation",
         drive="https://drive.google.com/file/d/1bjV8dzFWfIAZ7fBuIUmbUV-Hz5WCNxDM/view?usp=drive_link",
         yt="cSTcLQqI6hY", ch="https://www.youtube.com/@multplanetaua2674"),  # QR у Додатку 2, с. 44
    dict(n="V3", slug="ssn", kind="video", o="trad", g="g1",
         uk="Шусть і Шуня. Мегахалабуда", en="Pip and Posy. The Mega Den",
         src_uk="Соняшник ТБ (YouTube), 2022; с. 1, е. 10", src_en="Sonyashnyk TV (YouTube), 2022; s. 1, ep. 10",
         len_uk="~7 хв", len_en="~7 min", what_uk="традиційна анімація", what_en="traditional animation",
         drive="https://drive.google.com/file/d/1WpteT-Cy-9oAJm1W0Q64ivB7txN_ATaz/view?usp=drive_link",
         yt="7xa7FcrCv6s", ch="https://www.youtube.com/@SunflowerTVOfficial"),  # QR у Додатку 2, с. 44
    dict(n="V4", slug="trk", kind="video", o="hy", g="g2",
         uk="Три улюблені пригоди Синього Трактора та Арчі", en="Three Favourite Adventures of the Blue Tractor and Archie",
         src_uk="KidsViX UA (YouTube)", src_en="KidsViX UA (YouTube)",
         len_uk="16 хв 50 с", len_en="16 min 50 s", what_uk="гібрид: людська анімація + ШІ-озвучення",
         what_en="hybrid: human animation + AI voiceover",
         drive="https://drive.google.com/file/d/1LhilyuYdcGLy-BBYiEZoMXjGzxaA0JvE/view?usp=drive_link",
         yt="TcnsB9-QMPc", ch="https://www.youtube.com/@KidsViXUA"),  # QR у Додатку 2, с. 44
    dict(n="V5", slug="tfi", kind="video", o="ai", g="g2",
         uk="Тофі і Таємниця Правильного Харчування", en="Tofi and the Secret of Healthy Eating",
         src_uk="Tofi Kids UA (YouTube), 2025", src_en="Tofi Kids UA (YouTube), 2025",
         len_uk="2 хв 49 с", len_en="2 min 49 s", what_uk="ШІ: нейромережевий відеоряд і озвучення",
         what_en="AI: neural-network visuals and voiceover",
         drive="https://drive.google.com/file/d/1YD8EpeEsTCzYVeqhMQ4m58t2Ybx216OU/view?usp=drive_link",
         yt="fUOB_Cmcrcc", ch="https://www.youtube.com/@TofiKidsUA"),  # QR у Додатку 2, с. 44
    dict(n="V6", slug="prs", kind="video", o="ai", g="g2",
         uk="Пригоди поросятка у супермаркеті", en="The Piglet's Adventures at the Supermarket",
         src_uk="Казкова мудрість (YouTube)", src_en="Kazkova Mudrist (YouTube)",
         len_uk="3 хв 44 с", len_en="3 min 44 s", what_uk="ШІ: нейромережевий відеоряд і озвучення",
         what_en="AI: neural-network visuals and voiceover",
         drive="https://drive.google.com/file/d/1Nht4L9CZ7lAaQ78M-RqYlBnyzeToMpUe/view?usp=drive_link",
         yt="5N1AAhpD0mA", ch="https://www.youtube.com/@kazkova_mudrist"),  # QR у Додатку 2, с. 44
    # тексти
    dict(n="T1", slug="spb", kind="text", o="trad", g="g3", src_uk="В. О. Сухомлинський", src_en="V. O. Sukhomlynsky"),
    dict(n="T2", slug="dub", kind="text", o="trad", g="g3", src_uk="В. О. Сухомлинський", src_en="V. O. Sukhomlynsky"),
    dict(n="T3", slug="ksh", kind="text", o="trad", g="g3", src_uk="В. О. Сухомлинський", src_en="V. O. Sukhomlynsky"),
    dict(n="T4", slug="lsk", kind="text", o="ai", g="g4b", src_uk="GPT-5.4 Thinking", src_en="GPT-5.4 Thinking", prompt="min"),
    dict(n="T5", slug="snc", kind="text", o="ai", g="g4b", src_uk="Claude Sonnet 4.6", src_en="Claude Sonnet 4.6", prompt="min"),
    dict(n="T6", slug="pst", kind="text", o="ai", g="g4b", src_uk="Gemini 3.1 Pro", src_en="Gemini 3.1 Pro", prompt="min"),
    dict(n="T7", slug="xhf", kind="text", o="ai", g="g4a", src_uk="GPT-5.4 Thinking", src_en="GPT-5.4 Thinking", prompt="str"),
    dict(n="T8", slug="bbp", kind="text", o="ai", g="g4a", src_uk="Claude Sonnet 4.6", src_en="Claude Sonnet 4.6", prompt="str"),
    dict(n="T9", slug="izh", kind="text", o="ai", g="g4a", src_uk="Gemini 3.1 Pro", src_en="Gemini 3.1 Pro", prompt="str"),
]
for m in M:
    if m["kind"] == "text":
        m["uk"] = TALES[m["slug"]]["title"]["uk"]
        m["en"] = TALES[m["slug"]]["title"]["en"]
        m["what_uk"] = {"trad": "традиційний літературний текст", "ai": "ШІ-казка"}[m["o"]]
        m["what_en"] = {"trad": "traditional literary text", "ai": "AI-generated tale"}[m["o"]]
        if m.get("prompt") == "min":
            m["what_uk"] += " за мінімальним промптом"
            m["what_en"] += ", minimal prompt"
        elif m.get("prompt") == "str":
            m["what_uk"] += " за структурованим промптом"
            m["what_en"] += ", structured prompt"
        if m["o"] == "trad":
            m["src_uk"] += ", Вибрані твори, т. 3, 1977"
            m["src_en"] += ", Selected works, vol. 3, 1977"

PROMPTS = {
    "str": (
        "Ти пишеш коротку українську казку для дітей 4–6 років у стилі традиційної дитячої літератури. "
        "Створи теплу, спокійну історію з простим сюжетом і невеликою життєвою ситуацією. Персонажів, "
        "місце подій і моральну тему обери самостійно — це може бути вдячність, доброта, співпраця або "
        "інша близька дошкільникам цінність. Нехай історія розгортається природно: невелика проблема, "
        "просте рішення, світлий і зрозумілий завершальний акцент. Пиши живою, природною українською "
        "мовою, короткими реченнями. Уникай надмірної фантастики, різких подій і прямих повчань. "
        "Обсяг — приблизно 120–150 слів. Подай відповідь у форматі: Назва Текст одним абзацом "
        "Без пояснень чи коментарів.",
        "You are writing a short Ukrainian fairy tale for children aged 4–6 in the style of traditional "
        "children's literature. Create a warm, calm story with a simple plot and a small everyday situation. "
        "Choose the characters, setting and moral theme yourself — gratitude, kindness, cooperation or "
        "another value close to preschoolers. Let the story unfold naturally: a small problem, a simple "
        "solution, a bright and clear ending. Write in lively, natural Ukrainian, in short sentences. "
        "Avoid excessive fantasy, sudden events and direct moralising. Length: about 120–150 words. "
        "Answer in the format: Title, then the text as one paragraph. No explanations or comments.",
    ),
    "min": (
        "Напиши українську казку для дітей 4–6 років. Дай назву і текст одним абзацом.",
        "Write a Ukrainian fairy tale for children aged 4–6. Give a title and the text as one paragraph.",
    ),
}


def code(m, size="", shown=True):
    cls = "code"
    if m["o"] == "ai":
        cls += " ai"
    elif m["o"] == "hy":
        cls += " hy"
    if size:
        cls += " " + size
    return f'<span class="{cls}" aria-hidden="true">{m["n"]}</span>'


def origin_text(m):
    a, b = ORIGIN[m["o"]]
    return a, b


def ai_ico(src):
    if "GPT" in src:
        return ICON["openai"]
    if "Claude" in src:
        return ICON["claude"]
    if "Gemini" in src:
        return ICON["gemini"]
    return ""


# ---------------------------------------------------------------- каркас сторінки
NAV = [
    ("corpus", "m/", "Корпус", "Corpus"),
    ("results", "./#results", "Результати", "Results"),
    ("paper", "paper/", "Текст роботи", "The paper"),
    ("data", "data/", "Дані", "Data"),
    ("literature", "literature/", "Джерела", "Sources"),
]


def head(rel, title_uk, title_en, desc_uk, path, extra=""):
    return f"""<!doctype html>
<html lang="uk" data-lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>(function(){{var d=document.documentElement;try{{var l=localStorage.getItem("bpedk-lang");if(l==="en"||l==="uk"){{d.setAttribute("data-lang",l);d.lang=l}}var t=localStorage.getItem("bpedk-theme");if(t==="dark"||t==="light")d.setAttribute("data-theme",t)}}catch(e){{}}d.classList.add("js")}})();</script>
<title>{e(title_uk)}</title>
<meta name="title-uk" content="{e(title_uk)}">
<meta name="title-en" content="{e(title_en)}">
<meta name="description" content="{e(desc_uk)}">
<meta name="author" content="Дмитрій Савін">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="{BASE}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title_uk)}">
<meta property="og:description" content="{e(desc_uk)}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:locale" content="uk_UA">
<meta property="og:locale:alternate" content="en_US">
<meta property="og:site_name" content="Курсова 2026">
<meta property="og:image" content="{BASE}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Вплив контенту, створеного нейромережами, на психіку дошкільників: курсова робота, 2026">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title_uk)}">
<meta name="twitter:description" content="{e(desc_uk)}">
<meta name="twitter:image" content="{BASE}og.png">
<meta name="theme-color" content="#f4f6f8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0e1220" media="(prefers-color-scheme: dark)">
<meta http-equiv="Content-Security-Policy" content="%%CSP%%">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="icon" href="{rel}favicon.ico" sizes="32x32">
<link rel="icon" href="{rel}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{rel}apple-touch-icon.png">
<link rel="manifest" href="{rel}site.webmanifest">
<link rel="alternate" type="text/markdown" href="{BASE}llms.txt" title="llms.txt">
<link rel="preload" href="{rel}fonts/allo-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{rel}assets/site.css?v={V}">
{extra}</head>
"""


def topbar(rel, active, body_cls=""):
    bc = f' class="{body_cls}"' if body_cls else ""
    return f"""<body{bc}>
<a class="skip" href="#main">{L("До змісту", "Skip to content")}</a>
"""


def footer(rel):
    return f"""<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div class="foot-col foot-about">
        <p class="foot-title">{L("Курсова робота · 2026", "Coursework · 2026")}</p>
        <p class="foot-desc">{L("Дмитрій Савін · спеціальність 012 Дошкільна освіта", "Dmytrii Savin · Specialty 012 Preschool Education")}<br><a class="foot-college" href="{COLLEGE_URL}" target="_blank" rel="noopener">{L("Бердичівський педагогічний фаховий коледж", "Berdychiv Pedagogical College")}</a></p>
        <p class="mono foot-note">{L("без cookies і аналітики · відкритий архів", "no cookies, no analytics · open archive")}</p>
        <p class="mono foot-legal"><a href="{rel}privacy/">{L("Приватність", "Privacy")}</a> · <a href="{rel}terms/">{L("Умови використання", "Terms of use")}</a></p>
      </div>
      <div class="foot-col">
        <p class="mono foot-h">{L("Розділи", "Archive")}</p>
        <ul class="foot-list">
          <li><a href="{rel}./">{L("Головна", "Home")}</a></li>
          <li><a href="{rel}m/">{L("Корпус матеріалів", "The corpus")} <span class="mono">15</span></a></li>
          <li><a href="{rel}paper/">{L("Текст роботи", "The paper")} <span class="mono">56 {L("с.", "pp.")}</span></a></li>
          <li><a href="{rel}data/">{L("Дані анкетування", "Survey data")} <span class="mono">144</span></a></li>
          <li><a href="{rel}literature/">{L("Джерела", "Sources")} <span class="mono">16</span></a></li>
        </ul>
      </div>
      <div class="foot-col">
        <p class="mono foot-h">{L("Посилання", "Links")}</p>
        <ul class="foot-list">
          <li><a href="{rel}files/coursework.pdf" download="{e(PDF_NAME)}">{L("Завантажити PDF", "Download PDF")} {ICON["down"]}</a></li>
          <li><a href="https://occaecat.tech" target="_blank" rel="noopener">occaecat.tech {ICON["out"]}</a></li>
          <li><a href="https://github.com/dmitthedazed/BPEDK_coursework" target="_blank" rel="noopener">GitHub {ICON["out"]}</a></li>
        </ul>
        <div class="foot-controls" role="region" aria-label="Налаштування" data-aria-uk="Налаштування" data-aria-en="Controls">
          <button class="chip-btn lang-btn" type="button" aria-label="Мова / Language"><span class="uk">uk</span>&nbsp;/&nbsp;<span class="en">en</span></button>
          <button class="chip-btn theme-btn" type="button" aria-label="Тема" data-aria-uk="Перемкнути тему" data-aria-en="Toggle theme">{ICON["sun"]}{ICON["moon"]}</button>
        </div>
      </div>
    </div>
  </div>
</footer>
<script src="{rel}assets/site.js?v={V}" defer></script>
</body>
</html>
"""


def csp_for(page):
    """CSP для сторінки: лише свої файли, вбудований плеєр youtube-nocookie і хеші інлайн-скриптів цієї сторінки."""
    import base64, hashlib
    hashes = []
    for m in re.finditer(r"<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>", page, re.S):
        if "json" in m.group(1):
            continue  # дані (ld+json, application/json) не виконуються
        hashes.append("'sha256-" + base64.b64encode(hashlib.sha256(m.group(2).encode()).digest()).decode() + "'")
    return "; ".join([
        "default-src 'self'",
        "script-src 'self' " + " ".join(sorted(set(hashes))),
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data:",
        "font-src 'self'",
        "connect-src 'self'",
        "frame-src https://www.youtube-nocookie.com",
        "media-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'none'",
    ])


def write(path, content):
    if path.endswith(".html"):
        # тире не повинно починати рядок: пробіл перед ним нерозривний (і в тексті, і в JSON для шторки)
        content = content.replace(" — ", "\u00a0— ").replace(" – ", "\u00a0– ")
    if "%%CSP%%" in content:
        content = content.replace("%%CSP%%", csp_for(content))
    full = os.path.join(WEB, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


# ---------------------------------------------------------------- спільні блоки
def corpus_block(rel, hub=False):
    hx = "h2" if hub else "h3"
    hc = ' class="h3"' if hub else ""
    groups = []
    for g in GROUPS:
        ms = [m for m in M if m["g"] == g["id"]]
        lis = []
        for m in ms:
            ou, oe = origin_text(m)
            ico = ai_ico(m["src_uk"])
            if m["g"] == "g3":
                meta = ""
            elif m["kind"] == "text":
                meta = f'<span class="o mono">{L(f"{ico}{e(m["src_uk"])}", f"{ico}{e(m["src_en"])}")}</span>'
            elif m["g"] == "g1":
                meta = f'<span class="o mono">{L(e(m["len_uk"]), e(m["len_en"]))}</span>'
            else:
                meta = f'<span class="o mono">{L(f"{ou} · {e(m["len_uk"])}", f"{oe} · {e(m["len_en"])}")}</span>'
            lis.append(
                f'<li class="item" data-o="{m["o"]}" data-kind="{m["kind"]}">'
                f'<a class="card hub-card" href="{rel}m/{m["slug"]}/">'
                f'{code(m)}'
                f'<span class="hub-card-body"><span class="t">{L(e(m["uk"]), e(m["en"]))}</span>{meta}</span>'
                f'{ICON["arrow"]}'
                f'</a></li>'
            )
        cat_uk, cat_en = GROUP_LABEL[g["id"]]
        sc = g["score"]
        sc_uk = str(sc).replace(".", ",") + " %"
        sc_en = str(sc) + "%"
        sc_cls = "hi" if sc >= 90 else "lo"
        groups.append(f"""<div class="hub-group" data-group="{g['id']}">
  <div class="hub-ghead">
    <div>
      <{hx}{hc}>{L(g['uk'], g['en'])}</{hx}>
      <p class="muted">{L(g['dk'], g['de'])}</p>
    </div>
    <div class="hub-gmeta mono">
      <span>{L(cat_uk, cat_en)} · {ms[0]['n']}–{ms[-1]['n']}</span>
      <span class="hub-score {sc_cls}" title="Бал за кодбуком">{L(sc_uk, sc_en)}</span>
    </div>
  </div>
  <ul class="items">{''.join(lis)}</ul>
</div>""")

    filters = "".join(
        f'<button type="button" class="ref-chip{" on" if k == "all" else ""}" data-hub-filter="{k}">'
        f'{L(uk, en)} <span class="mono">{cnt}</span></button>'
        for k, uk, en, cnt in [
            ("all", "Усі", "All", len(M)),
            ("video", "Відео", "Videos", sum(1 for m in M if m["kind"] == "video")),
            ("text", "Казки", "Tales", sum(1 for m in M if m["kind"] == "text")),
            ("trad", "Людина", "Human", sum(1 for m in M if m["o"] == "trad")),
            ("ai", "ШІ", "AI", sum(1 for m in M if m["o"] == "ai")),
        ]
    )
    return f"""<div class="hub-bar">
  <div class="ref-filters" role="group" aria-label="Фільтр корпусу" data-aria-uk="Фільтр корпусу" data-aria-en="Filter corpus">{filters}</div>
  <div class="legend mono">
    <span><span class="code sm" aria-hidden="true">V1</span>{L("людина", "human")}</span>
    <span><span class="code sm hy" aria-hidden="true">V4</span>{L("гібрид", "hybrid")}</span>
    <span><span class="code sm ai" aria-hidden="true">T4</span>{L("ШІ", "AI")}</span>
  </div>
</div>
<div class="corpus" data-corpus>{''.join(groups)}</div>"""


def corpus_sheet_markup(m_base):
    sheet_items = {}
    for m in M:
        g = next(x for x in GROUPS if x["id"] == m["g"])
        ou, oe = origin_text(m)
        cat_uk, cat_en = GROUP_LABEL[g["id"]]
        entry = dict(
            n=m["n"], slug=m["slug"], kind=m["kind"], o=m["o"],
            uk=m["uk"], en=m["en"],
            ou=ou, oe=oe,
            what_uk=m["what_uk"], what_en=m["what_en"],
            src_uk=m["src_uk"], src_en=m["src_en"],
            ico=ai_ico(m["src_uk"]),
            cat_uk=f"{cat_uk}: {g['uk']}", cat_en=f"{cat_en}: {g['en']}",
            score_uk=str(g["score"]).replace(".", ",") + " %",
            score_en=str(g["score"]) + "%",
            score_hi=g["score"] >= 90,
        )
        if m["kind"] == "video":
            entry["len_uk"] = m["len_uk"]
            entry["len_en"] = m["len_en"]
            entry["drive"] = m["drive"]
            entry["yt"] = m["yt"]
            entry["ch"] = m["ch"]
        else:
            t = TALES[m["slug"]]
            entry["text_uk"] = "\n".join(p["uk"] for p in t["paras"])
            entry["text_en"] = "\n".join(p["en"] for p in t["paras"])
        sheet_items[m["slug"]] = entry
    sheet_json = json.dumps(sheet_items, ensure_ascii=False).replace("</", "<\\/")
    return f"""<dialog class="sheet" id="mat-sheet" data-mbase="{m_base}" aria-labelledby="sheet-title">
  <div class="sheet-head">
    <span class="sheet-icon code" aria-hidden="true"></span>
    <div class="sheet-heading">
      <h2 id="sheet-title"></h2>
      <p id="sheet-sub" class="mono"></p>
    </div>
    <button class="chip-btn sheet-close" type="button" aria-label="Закрити" data-aria-uk="Закрити" data-aria-en="Close"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M5 5l10 10M15 5L5 15"/></svg></button>
  </div>
  <div class="sheet-body"></div>
  <div class="sheet-foot"></div>
</dialog>
<script type="application/json" id="corpus-data">{sheet_json}</script>"""


def corpus_compact():
    cols = []
    for g in GROUPS:
        ms = [m for m in M if m["g"] == g["id"]]
        cat_uk, cat_en = GROUP_LABEL[g["id"]]
        lis = []
        for m in ms:
            ico = ai_ico(m["src_uk"])
            if m["g"] == "g3":
                meta = ""
            elif m["kind"] == "text":
                meta = f'<span class="o mono">{L(f"{ico}{e(m["src_uk"])}", f"{ico}{e(m["src_en"])}")}</span>'
            elif m["g"] == "g1":
                meta = f'<span class="o mono">{L(e(m["len_uk"]), e(m["len_en"]))}</span>'
            else:
                meta = f'<span class="o mono">{L(ORIGIN[m["o"]][0] + " · " + e(m["len_uk"]), ORIGIN[m["o"]][1] + " · " + e(m["len_en"]))}</span>'
            lis.append(f'<li class="item" data-o="{m["o"]}"><a href="m/{m["slug"]}/">{code(m)}<span><span class="t">{L(e(m["uk"]), e(m["en"]))}</span>{meta}</span></a></li>')
        lis = "".join(lis)
        cols.append(f'<div class="ccol"><h3>{L(g["uk"], g["en"])}</h3><span class="mono">{L(cat_uk, cat_en)} · {ms[0]["n"]}–{ms[-1]["n"]}</span><ul>{lis}</ul></div>')
    return f'<div class="compact" data-corpus>{"".join(cols)}</div>'


def bars_content():
    rows = [
        ("Казки Сухомлинського", "Sukhomlynsky's tales", "T1–T3", 100.0, False),
        ("ШІ-казки, структурований промпт", "AI tales, structured prompt", "T7–T9", 97.2, True),
        ("Традиційна анімація", "Traditional animation", "V1–V3", 94.4, False),
        ("ШІ-казки, мінімальний промпт", "AI tales, minimal prompt", "T4–T6", 80.6, True),
        ("ШІ / гібридне відео", "AI / hybrid video", "V4–V6", 72.2, True),
    ]
    out = []
    for i, (u, en, c, v, ai) in enumerate(rows):
        out.append(f"""<div class="bar-row"><span class="name">{L(u, en)} <span class="mono">{c}</span></span>
<span class="track"><span class="fill{' ai' if ai else ''}" style="--v:{v};--i:{i}"></span><span class="threshold" style="--t:90" aria-hidden="true"></span></span>
<span class="v">{str(v).replace('.', ',')}&nbsp;%</span></div>""")
    return "".join(out)


def pairs_recognition():
    # Рис. 3.3, с. 26: % правильних серед тих, хто визначився; рівень випадковості 33,3 % для текстів, 50 % для відео
    data = [
        ("Традиційний текст", "Traditional text", 80.0, 85.7, 33.3),
        ("ШІ-текст, мін. промпт", "AI text, minimal prompt", 36.4, 26.1, 33.3),
        ("ШІ-текст, структ. промпт", "AI text, structured prompt", 57.1, 35.0, 33.3),
        ("Традиційне відео", "Traditional video", 0.0, 28.6, 50),
        ("ШІ-відео", "AI video", 85.0, 83.3, 50),
    ]
    out = []
    for i, (u, en, ed, pa, chance) in enumerate(data):
        fmt = lambda x: (f"{x:.1f}".replace(".", ",")) + "%"
        z = " zero" if ed == 0 else ""
        out.append(f"""<div class="pair"><div class="cols" role="img" aria-label="{e(u)}: вихователі {fmt(ed)}, батьки {fmt(pa)}">
<span class="chance" style="--t:{chance}" aria-hidden="true"></span>
<span class="col{z}" style="--v:{ed};--i:{i*2}"><span>{fmt(ed)}</span></span><span class="col p" style="--v:{pa};--i:{i*2+1}"><span>{fmt(pa)}</span></span></div>
<span class="name">{L(u, en)}</span></div>""")
    return "".join(out)


def ratings_table():
    rows = [
        ("Традиційний текст", "Traditional text", "4,08", "4,33", "", ""),
        ("ШІ-текст, мін. промпт", "AI text, minimal prompt", "4,06", "4,64", "", "hi"),
        ("ШІ-текст, структ. промпт", "AI text, structured prompt", "4,16", "4,03", "hi", ""),
        ("Традиційне відео", "Traditional video", "3,00", "3,92", "lo", ""),
        ("ШІ-відео", "AI video", "3,67", "3,55", "", "lo"),
    ]
    tr = "".join(
        f'<tr><td>{L(u, en)}</td><td class="n {a}">{x}</td><td class="n {b}">{y}</td></tr>'
        for u, en, x, y, a, b in rows
    )
    return f"""<div class="table-wrap"><table>
<thead><tr><th>{L("зразок", "sample")}</th><th class="n">{L("вихователі", "educators")}</th><th class="n">{L("батьки", "parents")}</th></tr></thead>
<tbody>{tr}</tbody>
<caption class="mono">{L("загальна оцінка 1–5 у сліпому тестуванні, 62 вихователі і 82 батьки; синім виділено найвищу оцінку в групі, червоним найнижчу. Рис. 3.5, с. 30.", "overall score 1–5 in blind testing, 62 educators and 82 parents; blue marks each group's highest, red its lowest. Fig. 3.5, p. 30.")}</caption>
</table></div>"""


# ---------------------------------------------------------------- головна
def page_index():
    rel = ""
    t_uk = "Вплив ШІ-контенту на психіку дошкільників · курсова, 2026"
    t_en = "How AI-made content affects preschoolers · coursework, 2026"
    d_uk = "Курсова з дитячої психології: 15 казок і мультфільмів, людських і згенерованих ШІ, які наосліп оцінили 62 вихователі й 82 батьки."
    extra = ld_script(LD_WEBSITE, LD_PERSON, LD_COLLEGE, LD_ARTICLE)
    body = f"""
<main id="main" tabindex="-1">

<section class="screen-sec hero-sec on" id="cover" data-ruler-uk="обкладинка" data-ruler-en="cover" aria-labelledby="title">
  <div class="wrap">
    <div class="hero">
      <div class="sp-item" style="--si:0">
        <h1 id="title">{L("Вплив контенту, створеного <span class='hl'>нейромережами</span>, на психіку та світогляд дітей дошкільного віку", "How content made by <span class='hl'>neural networks</span> affects the psyche and worldview of preschool children")}</h1>
        <p class="lede">{L("15 казок і мультфільмів, людських і згенерованих ШІ. 144 дорослих оцінили їх наосліп.", "15 tales and cartoons, made by people and by AI. 144 adults rated them blind.")}</p>
        <div class="actions">
          <a class="btn primary" href="#results">{L("До результатів", "To the results")}{ICON["arrow"]}</a>
          <a class="btn btn-pdf" href="files/coursework.pdf" download="{e(PDF_NAME)}"><span class="pdf-thumb" aria-hidden="true">{ICON["pdf_sheet"]}</span>PDF <span class="mono">56 {L("с.", "pp.")}</span></a>
        </div>
      </div>
    </div>
  </div>
  <a class="scroll-cue mono" href="#results" aria-label="Гортайте вниз" data-aria-uk="Гортайте вниз" data-aria-en="Scroll down">
    <span>{L("гортайте вниз", "scroll down")}</span>
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg>
  </a>
</section>

<section class="section screen-sec" id="results" data-ruler-uk="результати" data-ruler-en="results" aria-labelledby="results-h">
  <div class="wrap rel">
    <span class="margin-note sp-item" style="--si:0">{L("розд. III · с. 22", "ch. III · p. 22")}</span>
    <h2 id="results-h" class="sp-item" style="--si:0">{L("Що з'ясувалось", "What we found")}</h2>
    <ol class="takeaways">
      <li class="sp-item" style="--si:1"><span class="n">29 <i>/</i> 44 %</span><p>{L("ШІ-казки дорослі впізнають не краще, ніж навмання (33 %). Казки Сухомлинського впізнають у 83 % випадків.", "Adults spot AI tales no better than chance (33%). Sukhomlynsky's tales they spot 83% of the time.")}</p></li>
      <li class="sp-item" style="--si:2"><span class="n">97 <i>/</i> 81 %</span><p>{L("Добрий промпт робить ШІ-казку майже рівною класиці. З поганим так не виходить.", "A good prompt makes an AI tale nearly match the classics. A bad one doesn't.")}</p></li>
      <li class="sp-item" style="--si:3"><span class="n">84 %</span><p>{L("ШІ-відео впізнають легко, а справжню анімацію часто плутають із ШІ.", "AI video is easy to spot, while real animation is often mistaken for AI.")}</p></li>
    </ol>
    <div class="chart sp-item" style="--si:2">
      <div class="chart-head"><h3>{L("Чи вгадали, хто створив", "Did they guess who made it")}</h3>
        <span class="key mono"><span><i class="sw-e"></i>{L("вихователі", "educators")}</span><span><i class="sw-p"></i>{L("батьки", "parents")}</span><span><i class="sw-t"></i>{L("навмання: 33 % тексти, 50 % відео", "chance: 33% texts, 50% video")}</span></span></div>
      <div class="pairs draw">{pairs_recognition()}</div>
    </div>
  </div>
</section>

<section class="section screen-sec" id="quality" data-ruler-uk="якість" data-ruler-en="quality" aria-labelledby="quality-h">
  <div class="wrap rel">
    <span class="margin-note sp-item" style="--si:0">{L("рис. 3.1 · с. 22", "fig. 3.1 · p. 22")}</span>
    <h2 id="quality-h" class="sp-item" style="--si:0">{L("Якість за кодбуком", "Quality by the codebook")}</h2>
    <div class="chart sp-item" style="--si:1">
      <div class="chart-head"><span class="mono">{L("% від максимального бала · пунктир: поріг 90 %", "% of the maximum score · dashes: the 90% bar")}</span></div>
      <div class="bars draw">{bars_content()}</div>
    </div>
    <h2 class="h3 sp-item" style="--si:2">{L("Що з цим робити", "What to do about it")}</h2>
    <ul class="advice">
      <li class="sp-item" style="--si:2">{L("Переглядайте відео до того, як покажете дитині.", "Watch a video before you show it to a child.")}</li>
      <li class="sp-item" style="--si:3">{L("Оцінюйте зміст, а не мітку «ШІ».", "Judge the content, not the “AI” label.")}</li>
      <li class="sp-item" style="--si:4">{L("Дивіться разом і обговорюйте.", "Watch together and talk about it.")}</li>
      <li class="sp-item" style="--si:5">{L("Для ШІ-казок пишіть детальний промпт і перечитуйте результат.", "For AI tales, write a detailed prompt and reread the result.")}</li>
    </ul>
  </div>
</section>

<section class="section screen-sec" id="corpus" data-ruler-uk="корпус" data-ruler-en="corpus" aria-labelledby="corpus-h">
  <div class="wrap rel">
    <span class="margin-note sp-item" style="--si:0">{L("дод. 2 · с. 44", "app. 2 · p. 44")}</span>
    <h2 id="corpus-h" class="sp-item" style="--si:0">{L("Корпус: 15 матеріалів", "The corpus: 15 materials")}</h2>
    <div class="sp-item" style="--si:1;margin-top:32px">{corpus_compact()}</div>
  </div>
</section>

<section class="section screen-sec" id="more" data-ruler-uk="архів" data-ruler-en="archive" aria-labelledby="more-h">
  <div class="wrap">
    <h2 id="more-h" class="sp-item" style="--si:0">{L("Усе з роботи", "Everything from the work")}</h2>
    <ul class="rows sp-item" style="--si:1">
      <li><a href="paper/"><span class="t">{L("Текст роботи", "The paper")}</span><span class="mono">pdf · 56 {L("с.", "pp.")}</span>{ICON["arrow"]}</a></li>
      <li><a href="m/"><span class="t">{L("Корпус і промпти", "Corpus and prompts")}</span><span class="mono">15</span>{ICON["arrow"]}</a></li>
      <li><a href="data/"><span class="t">{L("Дані анкетування", "Survey data")}</span><span class="mono">csv · 144</span>{ICON["arrow"]}</a></li>
      <li><a href="literature/"><span class="t">{L("Джерела", "Sources")}</span><span class="mono">16</span>{ICON["arrow"]}</a></li>
    </ul>
  </div>
</section>
</main>
{corpus_sheet_markup("m/")}
"""
    write("index.html", head(rel, t_uk, t_en, d_uk, "", extra) + topbar(rel, "", body_cls="home") + body + footer(rel))


# ---------------------------------------------------------------- корпус (хаб)
def page_hub():
    rel = "../"
    models_str = f'{ICON["openai"]}GPT-5.4 Thinking, {ICON["claude"]}Claude Sonnet 4.6, {ICON["gemini"]}Gemini 3.1 Pro'
    prompts = f"""<div class="two">
  <div class="card prompt-card">
    <div class="prompt-head">
      <div><h3>{L("Структурований промпт", "Structured prompt")}</h3><span class="mono">T7–T9</span></div>
      <span class="hub-score hi mono">{L("97,2 %", "97.2%")}</span>
    </div>
    <pre class="prompt-pre">{L(e(PROMPTS['str'][0]), e(PROMPTS['str'][1]))}</pre>
    <div class="prompt-foot"><button class="chip-btn copy-ico" type="button" data-copy-prompt aria-label="Скопіювати промпт" data-aria-uk="Скопіювати промпт" data-aria-en="Copy prompt">{ICON["copy"]}</button></div>
  </div>
  <div class="card prompt-card">
    <div class="prompt-head">
      <div><h3>{L("Мінімальний промпт", "Minimal prompt")}</h3><span class="mono">T4–T6</span></div>
      <span class="hub-score lo mono">{L("80,6 %", "80.6%")}</span>
    </div>
    <pre class="prompt-pre">{L(e(PROMPTS['min'][0]), e(PROMPTS['min'][1]))}</pre>
    <div class="prompt-foot"><button class="chip-btn copy-ico" type="button" data-copy-prompt aria-label="Скопіювати промпт" data-aria-uk="Скопіювати промпт" data-aria-en="Copy prompt">{ICON["copy"]}</button></div>
  </div>
</div>"""
    body = f"""
<main id="main" tabindex="-1">
<div class="wrap">
  <nav class="crumb mono"><a href="{rel}./">{ICON["back"]}{L("На головну", "Home")}</a></nav>
  <header class="page-head">
    <h1>{L("Корпус матеріалів", "The corpus")}</h1>
    <p class="lede">{L("6 відео і 9 казок для контент-аналізу і сліпого оцінювання.", "6 videos and 9 tales for content analysis and blind rating.")}</p>
  </header>
  {corpus_block(rel, hub=True)}
  <section class="section" aria-labelledby="prompts-h">
    <div class="section-head">
      <div>
        <h2 id="prompts-h">{L("Промпти", "Prompts")}</h2>
        <p class="lede">{L(f"Дев'ять ШІ-казок згенеровано трьома моделями ({models_str}) за двома промптами. Додаток 1, с. 43.", f"The nine AI tales came from three models ({models_str}) and two prompts. Appendix 1, p. 43.")}</p>
      </div>
    </div>
    {prompts}
  </section>
</div>
</main>
{corpus_sheet_markup("")}
"""
    write("m/index.html", head(rel, "Корпус матеріалів · курсова 2026", "The corpus · coursework 2026",
                               "15 матеріалів дослідження: відео й казки від людей і від ШІ, для кожного сказано, хто його зробив.", "m/",
                               ld_script({"@type": "CollectionPage", "@id": BASE + "m/", "url": BASE + "m/",
                                          "name": "Корпус матеріалів", "isPartOf": {"@id": BASE + "#website"},
                                          "about": {"@id": LD_ARTICLE_ID},
                                          "mainEntity": {"@type": "ItemList", "numberOfItems": len(M), "itemListElement": [
                                              {"@type": "ListItem", "position": k + 1, "url": f"{BASE}m/{x['slug']}/",
                                               "name": f"{x['n']} · {x['uk']}"} for k, x in enumerate(M)]}},
                                         ld_crumbs(("Головна", ""), ("Корпус", "m/"))))
          + topbar(rel, "corpus") + body + footer(rel))


# ---------------------------------------------------------------- сторінка матеріалу
def rail(rel, cur):
    parts = []
    for i, m in enumerate(M):
        if i == 6:
            parts.append('<span class="sep" aria-hidden="true"></span>')
        cur_attr = ' aria-current="page"' if m is cur else ""
        parts.append(f'<a href="{rel}m/{m["slug"]}/"{cur_attr} title="{m["n"]}: {e(m["uk"])}" aria-label="{m["n"]}: {e(m["uk"])}">{code(m, "sm")}</a>')
    return f'<nav class="rail" aria-label="Матеріали корпусу" data-aria-uk="Матеріали корпусу" data-aria-en="Corpus materials">{"".join(parts)}</nav>'


def page_material(i, m):
    rel = "../../"
    g = next(x for x in GROUPS if x["id"] == m["g"])
    ou, oe = origin_text(m)
    cat_uk, cat_en = GROUP_LABEL[g["id"]]
    kind_uk = "відеофрагмент" if m["kind"] == "video" else "текст"
    kind_en = "video" if m["kind"] == "video" else "text"
    score = str(g["score"]).replace(".", ",")
    score_en = str(g["score"])
    dl = [
        (L("походження", "origin"), f'<span class="pill">{code(m, "sm")}{L(ou, oe)}</span>'),
    ]
    # у V1–V3 і казок «що це» лише повторює назву категорії нижче
    if m["kind"] == "video" and m["g"] != "g1":
        dl.append((L("що це", "what it is"), L(e(m["what_uk"]), e(m["what_en"]))))
    dl += [
        (L("джерело", "source"), f'{ai_ico(m["src_uk"])}{L(src_link(m["src_uk"], m.get("ch")), src_link(m["src_en"], m.get("ch")))}'),
    ]
    if m["kind"] == "video":
        dl.append((L("тривалість", "length"), L(e(m["len_uk"]), e(m["len_en"]))))
    dl.append((L("категорія", "category"), L(f"{cat_uk}: {g['uk']}", f"{cat_en}: {g['en']}")))
    dl.append((L("контент-аналіз категорії", "category content score"), L(f"{score} % від макс.", f"{score_en}% of max")))
    if m["n"] == "T6":
        dl.append((L("примітка", "note"), L("знижені оцінки за мовою й віковою доречністю: 8 / 12", "lower scores for language and age fit: 8 / 12")))
    origin = f"""<aside class="card origin"><h2 class="h3">{L("Про матеріал", "About this item")}</h2><dl>{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in dl)}</dl></aside>"""

    if m["kind"] == "text":
        paras = "".join(f'<p>{L(e(p["uk"]), e(p["en"]))}</p>' for p in TALES[m["slug"]]["paras"])
        main_col = f'<article class="tale">{paras}</article>'
        if m.get("prompt"):
            pu, pe = PROMPTS[m["prompt"]]
            nm = L("Структурований промпт", "Structured prompt") if m["prompt"] == "str" else L("Мінімальний промпт", "Minimal prompt")
            main_col += f'<div class="card prompt"><h2 class="h3">{nm}</h2><pre>{L(e(pu), e(pe))}</pre></div>'
        else:
            main_col += '<p class="mono fine" data-l="en" lang="en">working English translation, made for this site</p>'
    else:
        yt_url = f"https://youtu.be/{m['yt']}"
        main_col = f"""<div class="card video">
<div class="player" data-yt="{m['yt']}"><a class="player-poster" href="{yt_url}" target="_blank" rel="noopener" aria-label="Дивитися «{e(m['uk'])}»" data-aria-uk="Дивитися «{e(m['uk'])}»" data-aria-en="Watch “{e(m['en'])}”">{ICON["play"]}<span class="mono">{m['n']} · {L(e(m['len_uk']), e(m['len_en']))}</span></a></div>
<div class="video-body">
<p class="muted">{L("Плеєр YouTube завантажується лише після натискання.", "The YouTube player loads only after you press play.")}</p>
<p class="video-links mono"><a href="{yt_url}" target="_blank" rel="noopener">YouTube{ICON["out"]}</a><a href="{m['drive']}" target="_blank" rel="noopener">{L("копія на Google Drive", "copy on Google Drive")}{ICON["out"]}</a></p>
</div>
</div>
<p class="mono fine">{L("відео належить правовласникам і використане лише для дослідження", "the video belongs to its rights holders and is used for research only")}</p>"""

    prev_m = M[i - 1] if i > 0 else None
    next_m = M[i + 1] if i < len(M) - 1 else None
    pager = '<div class="pager">'
    pager += (f'<a href="{rel}m/{prev_m["slug"]}/">{ICON["back"]}<span>{prev_m["n"]} · {L(e(prev_m["uk"]), e(prev_m["en"]))}</span></a>'
              if prev_m else f'<a href="{rel}m/">{ICON["back"]}{L("корпус", "corpus")}</a>')
    pager += (f'<a href="{rel}m/{next_m["slug"]}/"><span>{next_m["n"]} · {L(e(next_m["uk"]), e(next_m["en"]))}</span>{ICON["arrow"]}</a>'
              if next_m else f'<a href="{rel}m/">{L("корпус", "corpus")}{ICON["arrow"]}</a>')
    pager += "</div>"

    body = f"""
<main id="main" tabindex="-1">
<div class="wrap">
  {rail(rel, m)}
  <header class="mat-head">
    {code(m, "lg")}
    <div><h1>{L(e(m['uk']), e(m['en']))}</h1>
    <p class="mono sub">{L(f"{kind_uk} {m['n']} · {ou}", f"{kind_en} {m['n']} · {oe}")}</p></div>
  </header>
  <div class="mat-grid">
    <div>{main_col}</div>
    {origin}
  </div>
  {pager}
</div>
</main>
"""
    t_uk = f"{m['n']} · {m['uk']} · корпус курсової"
    t_en = f"{m['n']} · {m['en']} · coursework corpus"
    d_uk = f"{m['n']}: {m['uk']}. Походження: {ou.lower() if ou != 'ШІ' else 'ШІ'} ({m['what_uk']}). Його наосліп оцінили 144 дорослих."
    page_url = f"{BASE}m/{m['slug']}/"
    if m["kind"] == "video":
        node = {"@type": "VideoObject", "@id": page_url + "#video", "name": m["uk"], "alternateName": m["en"],
                "description": d_uk, "inLanguage": "uk", "url": page_url,
                "embedUrl": f"https://www.youtube-nocookie.com/embed/{m['yt']}",
                "thumbnailUrl": f"https://i.ytimg.com/vi/{m['yt']}/hqdefault.jpg",
                "sameAs": f"https://www.youtube.com/watch?v={m['yt']}",
                "duration": iso_len(m["len_uk"]),
                "creator": {"@type": "Organization", "name": m["src_uk"].split(" (YouTube)")[0], "url": m["ch"]},
                "genre": m["what_uk"], "isPartOf": {"@id": LD_ARTICLE_ID}}
    else:
        node = {"@type": "ShortStory", "@id": page_url + "#tale", "name": m["uk"], "alternateName": m["en"],
                "description": d_uk, "inLanguage": "uk", "url": page_url, "isPartOf": {"@id": LD_ARTICLE_ID}}
        if m["o"] == "trad":
            node["author"] = {"@type": "Person", "name": "Василь Сухомлинський"}
        else:
            node["creator"] = {"@type": "SoftwareApplication", "name": m["src_uk"], "applicationCategory": "генеративна мовна модель"}
    ld = ld_script(node, ld_crumbs(("Головна", ""), ("Корпус", "m/"), (f"{m['n']} · {m['uk']}", f"m/{m['slug']}/")))
    write(f"m/{m['slug']}/index.html", head(rel, t_uk, t_en, d_uk, f"m/{m['slug']}/", ld) + topbar(rel, "corpus") + body + footer(rel))


# ---------------------------------------------------------------- текст роботи
def page_paper():
    rel = "../"
    toc = [  # як надруковано у змісті роботи (с. 2)
        ("Вступ", "Introduction", 3, False),
        ("Розділ I. Теоретичні засади дослідження психологічної безпеки дитячого контенту в умовах поширення ШІ", "Chapter I. Theoretical foundations: psychological safety of children's content as AI spreads", 6, False),
        ("1.1. Психоемоційний розвиток дітей дошкільного віку та особливості сприймання контенту", "1.1. Preschoolers' psycho-emotional development and how they take in content", 6, True),
        ("1.2. Поняття психологічної безпеки дитячого контенту", "1.2. The psychological safety of children's content", 8, True),
        ("1.3. ШІ-генерований дитячий контент: поняття, ризики якості та культурний аспект", "1.3. AI-generated children's content: definition, quality risks, cultural aspect", 9, True),
        ("Розділ II. Методи та методика дослідження впливу контенту, згенерованого нейромережами, на психіку та світогляд дітей дошкільного віку", "Chapter II. Methods for studying how neural-network content affects preschoolers' psyche and worldview", 14, False),
        ("Розділ III. Аналіз результатів дослідження та практичні рекомендації", "Chapter III. Results and practical recommendations", 22, False),
        ("3.1. Результати контент-аналізу матеріалів", "3.1. Content analysis", 22, True),
        ("3.2. Результати анкетування вихователів", "3.2. Educators' survey", 24, True),
        ("3.3. Результати анкетування батьків", "3.3. Parents' survey", 27, True),
        ("3.4. Узагальнення та обговорення результатів", "3.4. Synthesis and discussion", 30, True),
        ("Висновки", "Conclusions", 38, False),
        ("Література", "References", 41, False),
        ("Додатки", "Appendices", 43, False),
    ]
    lis = "".join(
        f'<li{" class=\"sub\"" if sub else ""}><a href="../files/coursework.pdf#page={pg}"><span>{L(e(u), e(en))}</span><span class="pg">{L("с.", "p.")} {pg}</span></a></li>'
        for u, en, pg, sub in toc
    )
    dstu = "Савін Д. С. Вплив контенту, створеного нейромережами, на психіку та світогляд дітей дошкільного віку : курсова робота з дитячої психології / керівник Б. О. Павленко. Бердичів : Бердичівський педагогічний фаховий коледж, 2026. 56 с. URL: " + BASE
    apa = "Savin, D. S. (2026). The impact of content created by neural networks on the psyche and worldview of preschool children [Coursework paper, Berdychiv Pedagogical College]. " + BASE
    bib = ("@unpublished{Savin2026Preschool,\n"
           "  author  = {Savin, D. S.},\n"
           "  title   = {Вплив контенту, створеного нейромережами, на психіку та світогляд дітей дошкільного віку},\n"
           "  note    = {Coursework paper in child psychology, supervisor B. O. Pavlenko},\n"
           "  school  = {Berdychiv Pedagogical College},\n"
           "  year    = {2026},\n"
           f"  url     = {{{BASE}}}\n"
           "}")
    tabs = [("dstu", "ДСТУ 8302:2015", dstu), ("apa", "APA 7", apa), ("bib", "BibTeX", bib)]
    tabbtns = "".join(
        f'<button role="tab" id="tab-{k}" aria-controls="p-{k}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{n}</button>'
        for i, (k, n, _) in enumerate(tabs))
    panels = "".join(
        f'<div role="tabpanel" id="p-{k}" aria-labelledby="tab-{k}"{"" if i == 0 else " hidden"}><pre>{e(txt)}</pre></div>'
        for i, (k, _, txt) in enumerate(tabs))
    body = f"""
<main id="main" tabindex="-1">
<div class="wrap">
  <nav class="crumb mono"><a href="{rel}./">{ICON["back"]}{L("На головну", "Home")}</a></nav>
  <header class="page-head">
    <h1>{L("Текст роботи", "The paper")}</h1>
    <p class="lede">{L("«Вплив контенту, створеного нейромережами, на психіку та світогляд дітей дошкільного віку». Курсова з дитячої психології студента IV курсу Дмитрія Савіна, керівник Б. О. Павленко.", "“The impact of content created by neural networks on the psyche and worldview of preschool children”. A coursework paper in child psychology by fourth-year student Dmytrii Savin, supervised by B. O. Pavlenko.")}</p>
    <div class="actions">
      <a class="btn primary btn-pdf" href="../files/coursework.pdf" download="{e(PDF_NAME)}"><span class="pdf-thumb" aria-hidden="true">{ICON["pdf_sheet"]}</span>{L("Завантажити PDF", "Download PDF")} <span class="mono">56 {L("с.", "pp.")}</span></a>
      <a class="btn" href="../files/coursework.pdf" target="_blank" rel="noopener">{L("Відкрити в браузері", "Open in the browser")}{ICON["out"]}</a>
    </div>
    <p class="mono fine" data-l="en" lang="en">in Ukrainian only, no English translation</p>
  </header>
  <div class="two">
    <section aria-labelledby="toc-h"><h2 id="toc-h">{L("Зміст", "Contents")}</h2><ol class="toc">{lis}</ol></section>
    <section aria-labelledby="cite-h"><h2 id="cite-h">{L("Як цитувати", "How to cite")}</h2>
      <div class="card cite"><div class="cite-tabs" role="tablist" aria-label="Формат" data-aria-uk="Формат" data-aria-en="Format">{tabbtns}</div>{panels}
      <div class="cite-foot"><button class="copy-btn" type="button">{L("скопіювати", "copy")}</button></div></div>
    </section>
  </div>
  <div class="card limits">
    <h2 class="h3">{L("Обмеження", "Limitations")}</h2>
    <ul class="muted">
      <li>{L("Зручна вибірка, не репрезентативна.", "A convenience sample, not representative.")}</li>
      <li>{L("Кодував один дослідник; другий незалежно переоцінив усі 15 одиниць, і 87,2 % оцінок збіглися.", "One researcher did the coding; a second rescored all 15 items independently, and 87.2% of the scores matched.")}</li>
      <li>{L("Походження частини відео встановлено за непрямими ознаками.", "Some video origins rest on indirect markers.")}</li>
      <li>{L("Оцінювали дорослі, не діти.", "Adults rated, not children.")}</li>
    </ul>
  </div>
</div>
</main>
"""
    write("paper/index.html", head(rel, "Текст роботи · курсова 2026", "The paper · coursework 2026",
                                   "Повний текст курсової про вплив ШІ-контенту на дошкільників: PDF на 56 сторінок, зміст і цитування за ДСТУ, APA та BibTeX.", "paper/",
                                   ld_script(dict(LD_ARTICLE, url=BASE + "paper/", mainEntityOfPage=BASE + "paper/"),
                                             LD_PERSON, LD_COLLEGE, ld_crumbs(("Головна", ""), ("Текст роботи", "paper/")))) + topbar(rel, "paper") + body + footer(rel))


# ---------------------------------------------------------------- джерела
def page_literature():
    rel = "../"
    import re

    CAT_META = {
        "book": ("підручники", "textbooks"),
        "study": ("дослідження", "studies"),
        "policy": ("регламенти", "policy"),
        "media": ("медіа", "media"),
    }

    def classify(idx, text):  # номери як у списку літератури роботи (с. 41–42)
        if idx in (1, 2, 3):
            return "book"
        if idx in (8, 11, 12, 13, 14):
            return "policy"
        if idx == 15:
            return "media"
        return "study"

    # REFS[0] — «Розкриття використання ШІ» з висновків роботи (с. 39–40), окремою карткою над списком
    ai_note = e(REFS[0])

    rows_html = []
    counts = {"all": len(REFS) - 1, "book": 0, "study": 0, "policy": 0, "media": 0}
    with_link = 0
    years = []

    for idx, raw in enumerate(REFS[1:], start=1):
        cat = classify(idx, raw)
        counts[cat] += 1
        yr_m = re.search(r"\b(20\d{2})\b", raw)
        yr = yr_m.group(1) if yr_m else ""
        if yr:
            years.append(int(yr))

        href, link_lbl = "", ""
        doi_m = re.search(r"doi:(10\.[^\s]+?)\.(?=\s|$)", raw)
        url_m = re.search(r"URL:\s*(https?://[^\s]+)", raw)
        clean = raw
        if doi_m:
            href = "https://doi.org/" + doi_m.group(1)
            link_lbl = "DOI"
            clean = re.sub(r"\s*doi:10\.[^\s]+?\.(?=\s|$)", "", clean).strip()
        elif url_m:
            href = url_m.group(1).rstrip(".)")
            link_lbl = "URL"
            clean = re.sub(r"\s*URL:\s*https?://[^\s]+(\s*\(дата звернення:[^)]+\)\.?|\.?)", "", clean).strip()
            if not clean.endswith("."):
                clean += "."

        if href:
            with_link += 1
        cat_uk, cat_en = CAT_META[cat]
        link_html = f'<a class="ref-link mono" href="{e(href)}" target="_blank" rel="noopener">{link_lbl}{ICON["out"]}</a>' if href else ""
        rows_html.append(
            f'<li class="ref-row" data-cat="{cat}">'
            f'<span class="ref-num mono">{idx:02d}</span>'
            f'<div class="ref-body"><p>{e(clean)}</p></div>'
            f'<div class="ref-side">'
            f'<span class="ref-yr mono">{yr}</span>'
            f'<span class="ref-cat mono">{L(cat_uk, cat_en)}</span>'
            f'{link_html}'
            f'</div></li>'
        )

    yr_span = f"{min(years)}–{max(years)}" if years else "2011–2026"
    filters = "".join(
        f'<button type="button" class="ref-chip{" on" if k == "all" else ""}" data-ref-filter="{k}">'
        f'{L(uk, en)} <span class="mono">{counts[k]}</span></button>'
        for k, uk, en in [
            ("all", "Усі", "All"),
            ("study", "Дослідження", "Studies"),
            ("policy", "Регламенти", "Policy"),
            ("book", "Підручники", "Textbooks"),
            ("media", "Медіа", "Media"),
        ]
    )

    body = f"""
<main id="main" tabindex="-1">
<div class="wrap">
  <nav class="crumb mono"><a href="{rel}./">{ICON["back"]}{L("На головну", "Home")}</a></nav>
  <header class="page-head">
    <h1>{L("Джерела", "Sources")}</h1>
    <p class="lede">{L("У тому порядку, що й у роботі, с. 41–42.", "In the paper's order, pp. 41–42.")}</p>
  </header>

  <aside class="ref-ai" aria-label="Примітка про ШІ" data-aria-uk="Примітка про ШІ" data-aria-en="AI disclosure">
    <span class="ref-num mono">{L("с. 39", "p. 39")}</span>
    <div>
      <span class="mono ref-ai-tag">{L("розкриття використання ШІ", "AI use disclosure")}</span>
      <p>{ai_note}</p>
    </div>
  </aside>

  <section class="section" aria-label="Список літератури" data-aria-uk="Список літератури" data-aria-en="Reference list">
    <div class="ref-filters" role="group" aria-label="Фільтр джерел" data-aria-uk="Фільтр джерел" data-aria-en="Filter sources">{filters}</div>
    <ol class="ref-list">{''.join(rows_html)}</ol>
  </section>
</div>
</main>
"""
    write("literature/index.html", head(rel, "Джерела · курсова 2026", "Sources · coursework 2026",
                                        "Список використаних джерел курсової про вплив ШІ-контенту на дошкільників: 16 праць із психології, педагогіки та медіа.", "literature/",
                                        ld_script(ld_crumbs(("Головна", ""), ("Джерела", "literature/")))) + topbar(rel, "literature") + body + footer(rel))


# ---------------------------------------------------------------- дані
def page_data():
    rel = "../"
    ds_info = []
    for key, uk, en, du, de in [
        ("educators", "Вихователі ЗДО", "Kindergarten educators",
         "Профіль, практика використання медіа, ставлення до ШІ та сліпі оцінки пари зразків.",
         "Profile, media practice, attitude to AI and blind ratings of one sample pair."),
        ("parents", "Батьки дошкільників", "Parents of preschoolers",
         "Медіазвички родини, ставлення до ШІ та сліпі оцінки пари зразків.",
         "Family media habits, attitude to AI and blind ratings of one sample pair."),
    ]:
        path = os.path.join(WEB, "data", f"responses_{key}_all.csv")
        with open(path, encoding="utf-8") as f:
            r = list(csv.reader(f))
        hdr, rows = r[0], r[1:]
        paper = sum(1 for x in rows if len(x) > 6 and x[6] == "paper")
        online = len(rows) - paper
        kb = round(os.path.getsize(path) / 1024)
        ds_info.append(dict(key=key, uk=uk, en=en, du=du, de=de, hdr=hdr, rows=rows, paper=paper, online=online, kb=kb))

    total_n = sum(len(d["rows"]) for d in ds_info)
    total_online = sum(d["online"] for d in ds_info)
    total_paper = sum(d["paper"] for d in ds_info)

    sets = []
    for i, d in enumerate(ds_info):
        n = len(d["rows"])
        on_pct = round(d["online"] / n * 100, 1) if n else 0
        pa_pct = round(100 - on_pct, 1)
        cols = "".join(f"<li>{e(c)}</li>" for c in d["hdr"])
        prefix = "В" if i == 0 else "Б"
        sets.append(f"""<article class="card ds-card">
  <div class="ds-meta mono">
    <span class="ds-tag">{prefix}</span>
    <span>responses_{d['key']}_all.csv</span>
  </div>
  <div class="ds-head">
    <h2 class="h3">{L(d["uk"], d["en"])}</h2>
    <div class="ds-stat"><span class="ds-n num">{n}</span><span class="mono">{L("анкет", "rows")}</span></div>
  </div>
  <p class="ds-desc muted">{L(d["du"], d["de"])}</p>
  <div class="ds-split">
    <div class="ds-bar" aria-hidden="true">
      <span class="ds-on" style="width:{on_pct}%"></span>
      <span class="ds-pa" style="width:{pa_pct}%"></span>
    </div>
    <div class="ds-legend mono">
      <span><i class="sw-e"></i>{d["online"]} {L("онлайн", "online")}</span>
      <span><i class="sw-p"></i>{d["paper"]} {L("паперових", "paper")}</span>
    </div>
  </div>
  <div class="ds-foot">
    <a class="btn btn-pdf" href="responses_{d['key']}_all.csv" download><span class="pdf-thumb" aria-hidden="true">{ICON["csv_sheet"]}</span>{L("Завантажити CSV", "Download CSV")} <span class="mono">{d['kb']} KB</span></a>
    <details class="ds-details"><summary class="mono">{L("Стовпці", "Columns")} ({len(d["hdr"])})</summary><ul class="cols-list">{cols}</ul></details>
  </div>
</article>""")

    body = f"""
<main id="main" tabindex="-1">
<div class="wrap">
  <nav class="crumb mono"><a href="{rel}./">{ICON["back"]}{L("На головну", "Home")}</a></nav>
  <header class="page-head">
    <h1>{L("Дані анкетування", "Survey data")}</h1>
    <p class="lede">{L("Онлайн- і паперові анкети (останні внесено вручну) у двох CSV. Персональних даних немає, лише анонімний код анкети.", "Online and paper questionnaires (the latter entered by hand) in two CSV files. No personal data, only an anonymous questionnaire code.")}</p>
  </header>

  <section class="data-kpis" aria-label="Зведення вибірки" data-aria-uk="Зведення вибірки" data-aria-en="Sample summary">
    <div class="dkpi"><span class="dkpi-n num">{total_n}</span><span class="mono">{L("анкет загалом", "total responses")}</span></div>
    <div class="dkpi"><span class="dkpi-n num">{total_online}</span><span class="mono">{L("онлайн (Google Forms)", "online (Google Forms)")}</span></div>
    <div class="dkpi"><span class="dkpi-n num">{total_paper}</span><span class="mono">{L("паперових", "paper")}</span></div>
  </section>

  <section class="section" aria-label="Файли даних" data-aria-uk="Файли даних" data-aria-en="Dataset files">
    <div class="datasets">{''.join(sets)}</div>
  </section>

  <section class="section" aria-labelledby="code-anatomy-h">
    <h2 id="code-anatomy-h" class="h3">{L("Як читати код анкети", "How to read a questionnaire code")}</h2>
    <div class="anatomy">
      <div class="ana-part"><span class="ana-seg">В</span><span class="mono">{L("група", "group")}</span><small>{L("В: вихователь<br>Б: батьки", "В: educator<br>Б: parent")}</small></div>
      <span class="ana-dash" aria-hidden="true">–</span>
      <div class="ana-part"><span class="ana-seg">22</span><span class="mono">{L("заклад", "school")}</span><small>{L("код ЗДО", "institution id")}</small></div>
      <span class="ana-dash" aria-hidden="true">–</span>
      <div class="ana-part"><span class="ana-seg">05</span><span class="mono">{L("анкета", "sheet")}</span><small>{L("порядковий №", "serial no.")}</small></div>
      <span class="ana-dash" aria-hidden="true">–</span>
      <div class="ana-part"><span class="ana-seg ai">T3</span><span class="mono">{L("текст", "tale")}</span><small>{L("зразок із корпусу", "corpus tale")}</small></div>
      <div class="ana-part"><span class="ana-seg ai">V2</span><span class="mono">{L("відео", "video")}</span><small>{L("зразок із корпусу", "corpus video")}</small></div>
    </div>
    <p class="muted anatomy-note">{L("Частину паперових анкет повернули недозаповненими, тож на деякі питання відповідей менше.", "Some paper questionnaires came back half-filled, so a few questions have fewer answers.")}</p>
  </section>
</div>
</main>
"""
    write("data/index.html", head(rel, "Дані анкетування · курсова 2026", "Survey data · coursework 2026",
                                  "Анонімізовані відповіді 62 вихователів і 82 батьків, які наосліп оцінювали казки й мультфільми: відкриті CSV для перевірки.", "data/",
                                  ld_script({"@type": "Dataset", "@id": BASE + "data/#dataset", "url": BASE + "data/",
                                             "name": "Анкетування вихователів ЗДО і батьків дошкільників: сліпе оцінювання ШІ- і традиційного контенту",
                                             "description": "Анонімізовані відповіді 144 респондентів (62 вихователі ЗДО, 82 батьки): онлайн-анкети Google Forms і паперові анкети, внесені вручну. Профіль, медіапрактики, ставлення до ШІ та сліпі оцінки пар зразків із корпусу.",
                                             "inLanguage": "uk", "creator": {"@id": BASE + "#author"},
                                             "isBasedOn": {"@id": LD_ARTICLE_ID}, "isAccessibleForFree": True,
                                             "temporalCoverage": "2026-03/2026-04", "spatialCoverage": "Україна",
                                             "distribution": [
                                                 {"@type": "DataDownload", "name": "Вихователі ЗДО (62)", "encodingFormat": "text/csv",
                                                  "contentUrl": BASE + "data/responses_educators_all.csv"},
                                                 {"@type": "DataDownload", "name": "Батьки дошкільників (82)", "encodingFormat": "text/csv",
                                                  "contentUrl": BASE + "data/responses_parents_all.csv"}]},
                                            LD_PERSON, ld_crumbs(("Головна", ""), ("Дані анкетування", "data/")))) + topbar(rel, "data") + body + footer(rel))


# ---------------------------------------------------------------- переадресації і 404
def redirect(path, target, rel):
    write(path, f"""<!doctype html>
<html lang="uk"><head><meta charset="utf-8"><title>Курсова 2026</title>
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{BASE}{target.replace(rel, '')}">
</head><body><p><a href="{target}">Курсова 2026 →</a></p></body></html>
""")


def page_404():
    rel = "/"
    body = f"""
<main id="main" tabindex="-1">
<div class="wrap">
  <header class="page-head lost">
    <p class="mono">404</p>
    <h1>{L("Цієї сторінки в зошиті немає", "This page isn't in the notebook")}</h1>
    <p class="lede">{L("Можливо, це було опитування: збір відповідей завершено, анкети прибрано.", "It may have been a survey: data collection is over and the surveys are gone.")}</p>
    <div class="actions"><a class="btn primary" href="{rel}">{L("На головну", "To the home page")}{ICON["arrow"]}</a><a class="btn" href="{rel}m/">{L("Корпус", "Corpus")}</a></div>
  </header>
</div>
</main>
"""
    page = head(rel, "Сторінку не знайдено · курсова 2026", "Page not found · coursework 2026", "Сторінку не знайдено.", "404.html")
    page = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex">', page)
    page = re.sub(r'<link rel="canonical"[^>]*>\n', '', page)
    write("404.html", page
          + topbar(rel, "") + body + footer(rel))


def page_legal(slug, t_uk, t_en, d_uk, lede, sections):
    """Сторінки «Приватність» і «Умови використання». sections: [(h_uk, h_en, [(p_uk, p_en), ...]), ...]"""
    rel = "../"
    secs = "".join(
        f'<section class="legal-sec"><h2 class="h3">{L(hu, he)}</h2>'
        + "".join(f"<p>{L(pu, pe)}</p>" for pu, pe in ps) + "</section>"
        for hu, he, ps in sections)
    body = f"""
<main id="main" tabindex="-1">
<div class="wrap">
  <nav class="crumb mono"><a href="{rel}./">{ICON["back"]}{L("На головну", "Home")}</a></nav>
  <header class="page-head">
    <h1>{L(t_uk, t_en)}</h1>
    <p class="lede">{L(*lede)}</p>
    <p class="mono fine">{L("редакція від 4 грудня 2026", "version of 4 December 2026")}</p>
  </header>
  <div class="legal prose">{secs}</div>
</div>
</main>
"""
    write(f"{slug}/index.html", head(rel, f"{t_uk} · курсова 2026", f"{t_en} · coursework 2026", d_uk, f"{slug}/",
                                     ld_script(ld_crumbs(("Головна", ""), (t_uk, f"{slug}/"))))
          + topbar(rel, slug) + body + footer(rel))


def page_privacy():
    a = lambda href, txt: f'<a href="{href}" target="_blank" rel="noopener">{txt}</a>'
    page_legal("privacy", "Приватність", "Privacy",
               "Які дані збирає сайт-архів курсової: жодних cookies, аналітики чи форм, лише технічні запити до сервера.",
               ("Сайт нічого про вас не збирає: ні cookies, ні аналітики, ні лічильників, ні форм.",
                "This site collects nothing about you: no cookies, no analytics, no counters, no forms."),
               [("Що зберігається у вашому браузері", "What stays in your browser", [
                   ("Вибір мови й теми (світла чи темна) зберігається в localStorage вашого браузера, щоб наступного разу сторінка відкрилася так само. На сервер ці налаштування не надсилаються, видалити їх можна, очистивши дані сайту.",
                    "Your language and theme choice is kept in your browser's localStorage so the page opens the same way next time. It is never sent anywhere; clear the site data to remove it."),
                ]),
                ("Хостинг", "Hosting", [
                   ("Сайт працює на власному сервері автора (Nginx, дата-центр у Швеції). Журнали відвідувань для цього сайту вимкнено: IP-адреси й адреси сторінок не записуються.",
                    "The site runs on the author's own server (Nginx, a data centre in Sweden). Access logging is off for this site: IP addresses and visited pages are not recorded."),
                   ("Шрифти, стилі й скрипти лежать на тому ж сайті: сторонніх CDN немає.",
                    "Fonts, styles and scripts are served from this site; there are no third-party CDNs."),
                ]),
                ("Відео з YouTube", "YouTube videos", [
                   ("Поки ви не натиснули «відтворити», замість плеєра показано звичайне посилання, і до Google не йде жодного запиту. Після натискання плеєр завантажується з youtube-nocookie.com, і далі діє " + a("https://policies.google.com/privacy", "політика приватності Google") + ".",
                    "Until you press play, the player is a plain link and nothing is requested from Google. After that it loads from youtube-nocookie.com, and " + a("https://policies.google.com/privacy", "Google's privacy policy") + " applies."),
                   ("Посилання на YouTube-канали, Google Drive і статті за DOI ведуть на інші сайти зі своїми правилами.",
                    "Links to YouTube channels, Google Drive and DOI articles lead to other sites with their own rules."),
                ]),
                ("Дані анкетування", "Survey data", [
                   ("Анкети були анонімні. У відкритих CSV немає імен, контактів чи інших персональних даних, лише код анкети.",
                    "The questionnaires were anonymous. The published CSV files hold no names, contacts or other personal data, only a questionnaire code."),
                ]),
                ("Зв'язок", "Contact", [
                   ("Питання щодо приватності можна поставити в " + a("https://github.com/dmitthedazed/BPEDK_coursework/issues", "issues на GitHub") + ".",
                    "Privacy questions go to " + a("https://github.com/dmitthedazed/BPEDK_coursework/issues", "GitHub issues") + "."),
                ])])


def page_terms():
    a = lambda href, txt: f'<a href="{href}" target="_blank" rel="noopener">{txt}</a>'
    page_legal("terms", "Умови використання", "Terms of use",
               "Хто володіє матеріалами архіву курсової, як цитувати роботу й на яких умовах можна використовувати тексти та дані.",
               ("Це архів завершеної курсової. Ось кому що належить і як цим користуватися.",
                "This is the archive of a finished coursework. Here is who owns what and how you can use it."),
               [("Текст роботи й дані", "The paper and the data", [
                   ("Текст курсової, результати й анонімізовані CSV належать автору, Дмитрію Савіну. Цитуйте їх із посиланням на роботу: готові формати є на сторінці «Текст роботи».",
                    "The paper, its results and the anonymised CSV files belong to the author, Dmytrii Savin. Quote them with a reference to the paper; ready-made formats are on the paper page."),
                ]),
                ("Матеріали корпусу", "Corpus materials", [
                   ("Відео належать їхнім правовласникам: сайт не зберігає їх, а вбудовує з YouTube і дає посилання на канали. Їх використано лише для дослідження.",
                    "The videos belong to their rights holders. The site does not host them; it embeds them from YouTube and links to the channels. They were used for research only."),
                   ("Казки В. О. Сухомлинського наведено за виданням «Вибрані твори», т. 3, 1977, як матеріал дослідження. ШІ-казки згенеровано моделями, зазначеними на сторінці кожної казки.",
                    "V. O. Sukhomlynsky's tales are quoted from Selected Works, vol. 3, 1977, as study material. The AI tales were generated by the models named on each tale's page."),
                ]),
                ("Код і шрифти", "Code and fonts", [
                   ("Код сайту й генератора відкритий під " + a("https://github.com/dmitthedazed/BPEDK_coursework/blob/main/LICENSE", "ліцензією MIT") + ". Шрифти Allo і JetBrains Mono розповсюджуються за ліцензією SIL Open Font License.",
                    "The site and generator code are open under the " + a("https://github.com/dmitthedazed/BPEDK_coursework/blob/main/LICENSE", "MIT licence") + ". The Allo and JetBrains Mono fonts are distributed under the SIL Open Font License."),
                ]),
                ("Без гарантій", "No warranty", [
                   ("Архів подано як є. Це навчальна робота на зручній вибірці, а не клінічна чи педагогічна настанова.",
                    "The archive is provided as is. It is a student paper on a convenience sample, not clinical or teaching guidance."),
                ])])


def llms_txt():
    """llms.txt (llmstxt.org): стислий markdown-опис архіву для ШІ-пошуку й асистентів."""
    vids = "\n".join(f"- [{m['n']} · {m['uk']}]({BASE}m/{m['slug']}/): {m['what_uk']}, {m['len_uk']}; {m['src_uk']}; https://youtu.be/{m['yt']}"
                     for m in M if m["kind"] == "video")
    tales = "\n".join(f"- [{m['n']} · {m['uk']}]({BASE}m/{m['slug']}/): {m['src_uk']}"
                      for m in M if m["kind"] == "text")
    return f"""# Вплив контенту, створеного нейромережами, на психіку та світогляд дітей дошкільного віку

> Відкритий архів завершеної курсової роботи з дитячої психології (Дмитрій Савін, Бердичівський педагогічний фаховий коледж, 2026; керівник Б. О. Павленко). Корпус із 15 матеріалів (традиційні, гібридні й згенеровані ШІ відео та казки) наосліп оцінили 144 дорослих (62 вихователі ЗДО і 82 батьки), а ще його проаналізували за кодбуком. Дані зібрано в березні–квітні 2026 року.

English: an open archive of a finished child-psychology coursework (Ukraine, 2026) on how AI-generated videos and tales affect preschoolers. 15 items, blind-rated by 144 adults.

## Головні результати

- Дорослі не змогли надійно відрізнити ШІ-казки від традиційних: ШІ-тексти правильно впізнавали у 29,4 % (мінімальний промпт) і 44,1 % (структурований) випадків при рівні випадковості 33,3 %, тоді як казки Сухомлинського у 83,3 % (табл. 3.7, с. 35).
- Добрий (структурований) промпт робить ШІ-казку майже рівною класиці за кодбуком: 97,2 % проти 80,6 % для мінімального промпту (класика: 100 %).
- ШІ-відео впізнають легко (84,1 %), а справжню анімацію часто плутають із ШІ: традиційне відео розпізнано лише у 17,9 % випадків, серед вихователів 0 %.
- Батьки найвище оцінили ШІ-казки за мінімальним промптом (4,64 з 5), які за кодбуком найслабші серед текстів; вихователі найвище оцінили казки за структурованим промптом (4,16). Розбіжність підтверджено статистично (U-критерій Манна-Уітні).
- Якість за кодбуком: казки Сухомлинського 100 %, ШІ-казки зі структурованим промптом 97,2 %, традиційна анімація 94,4 %, ШІ-казки з мінімальним промптом 80,6 %, ШІ/гібридне відео 72,2 %.
- Рекомендації: переглядати відео до показу дитині; оцінювати зміст, а не мітку «ШІ»; дивитися разом і обговорювати; для ШІ-казок писати детальний промпт і перечитувати результат.

## Сторінки

- [Головна]({BASE}): питання, метод, результати, рекомендації
- [Корпус матеріалів]({BASE}m/): 15 матеріалів із відкритим походженням і промпти
- [Текст роботи]({BASE}paper/): зміст і формати цитування (ДСТУ 8302:2015, APA 7, BibTeX)
- [Дані анкетування]({BASE}data/): анонімізовані CSV
- [Джерела]({BASE}literature/): 16 джерел

## Відео корпусу

{vids}

## Казки корпусу

{tales}

## Файли

- [Повний текст, PDF, 56 с.]({BASE}files/coursework.pdf)
- [Відповіді вихователів, CSV]({BASE}data/responses_educators_all.csv)
- [Відповіді батьків, CSV]({BASE}data/responses_parents_all.csv)

## Як цитувати

Савін Д. С. Вплив контенту, створеного нейромережами, на психіку та світогляд дітей дошкільного віку : курсова робота з дитячої психології / керівник Б. О. Павленко. Бердичів : Бердичівський педагогічний фаховий коледж, 2026. 56 с. URL: {BASE}
"""


def misc():
    write("favicon.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="9" fill="#f4f6f8"/><path d="M8 0v32M16 0v32M24 0v32M0 8h32M0 16h32M0 24h32" stroke="#6e8abe" stroke-opacity=".35"/><path d="M11 0v32" stroke="#d8434a" stroke-width="2"/><circle cx="20" cy="16" r="6.5" fill="none" stroke="#1d2b8f" stroke-width="2.2" stroke-dasharray="3.2 2.4"/></svg>
""")
    write("robots.txt", f"# пошукові системи й ШІ-асистенти (GPTBot, ClaudeBot, PerplexityBot, Google-Extended…): ласкаво просимо\n"
                        f"User-agent: *\nAllow: /\nDisallow: /survey/\n\nSitemap: {BASE}sitemap.xml\n# стислий опис для мовних моделей: {BASE}llms.txt\n")
    write("llms.txt", llms_txt())
    write("site.webmanifest", json.dumps({
        "name": "Вплив ШІ-контенту на дошкільників · курсова 2026",
        "short_name": "Курсова 2026",
        "description": "Архів курсової: 15 казок і мультфільмів, людських і згенерованих ШІ, наосліп оцінили 144 дорослих.",
        "lang": "uk", "dir": "ltr",
        "start_url": "./", "scope": "./", "display": "minimal-ui",
        "background_color": "#f4f6f8", "theme_color": "#f4f6f8",
        "icons": [
            {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            {"src": "favicon.svg", "sizes": "any", "type": "image/svg+xml"},
        ],
    }, ensure_ascii=False, indent=2) + "\n")
    write(".well-known/security.txt",
          "Contact: https://github.com/dmitthedazed/BPEDK_coursework/security/advisories/new\n"
          "Contact: https://github.com/dmitthedazed/BPEDK_coursework/issues\n"
          f"Expires: {int(BUILD_DATE[:4]) + 1}{BUILD_DATE[4:]}T00:00:00.000Z\n"
          "Preferred-Languages: uk, en\n"
          f"Canonical: {BASE}.well-known/security.txt\n")
    write("humans.txt",
          "/* TEAM */\n"
          "Автор: Дмитрій Савін (Dmytrii Savin)\n"
          "Сайт: https://occaecat.tech\n"
          "GitHub: https://github.com/dmitthedazed\n"
          "Науковий керівник: Б. О. Павленко\n"
          f"Заклад: Бердичівський педагогічний фаховий коледж, {COLLEGE_URL}\n\n"
          "/* SITE */\n"
          f"Оновлено: {BUILD_DATE}\n"
          "Мови: українська, English\n"
          "Шрифти: Allo, JetBrains Mono\n"
          "Збірка: статичний HTML, Python-генератор, без фреймворків і аналітики\n")
    urls = ["", "m/", "paper/", "data/", "literature/", "privacy/", "terms/"] + [f"m/{m['slug']}/" for m in M]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{BUILD_DATE}</lastmod></url>\n" for u in urls) + "</urlset>\n")


def main():
    page_index()
    page_hub()
    for i, m in enumerate(M):
        page_material(i, m)
    page_paper()
    page_literature()
    page_data()
    page_404()
    page_privacy()
    page_terms()
    # старі адреси: анкети і звітність
    redirect("survey/index.html", "../", "../")
    redirect("survey/educators/index.html", "../../", "../../")
    redirect("survey/parents/index.html", "../../", "../../")
    redirect("reports/index.html", "../data/", "../")
    misc()
    print("ok:", WEB)


if __name__ == "__main__":
    main()
