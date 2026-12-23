"""全ページに検索・SNS共有用のタグを入れ、sitemap.xml と robots.txt を作る。
ページを追加・修正したら、リポジトリ直下で python3 scripts/seo.py を実行してからpushする。"""
import glob, html, json, os, re, datetime

SITE = "https://www.linkandp.com/"
NAME = "株式会社リンクアンドプラクシス"
OGIMG = SITE + "img/ogp.png"
ORG = {
    "@type": "ProfessionalService", "@id": SITE + "#org", "name": NAME,
    "alternateName": "Link & Praxis", "url": SITE, "logo": SITE + "apple-touch-icon.png",
    "image": OGIMG, "telephone": "050-5574-0765", "email": "info@linkandp.com",
    "address": {"@type": "PostalAddress", "addressCountry": "JP", "addressRegion": "新潟県",
                "addressLocality": "魚沼市", "streetAddress": "十日町304番地1"},
    "areaServed": "JP",
    "description": "病院・クリニック、訪問看護・訪問介護の理事長・院長向けに、業務の整理、役割分担、手順書、人事評価までを伴走する仕組み経営の支援を行っています。",
    "founder": {"@type": "Person", "name": "荒井紀洋", "jobTitle": "代表取締役"},
    "sameAs": ["https://note.com/major_bee4387"],
}
START, END = "<!-- seo:start -->", "<!-- seo:end -->"

def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

pages = sorted(p for p in glob.glob("**/*.html", recursive=True)
               if not p.startswith(("home/", "scripts/")) and p != "404.html")
urls = []
for p in pages:
    s = open(p, encoding="utf-8").read()
    s = re.sub(re.escape(START) + ".*?" + re.escape(END) + "\n?", "", s, flags=re.S)
    url = SITE + ("" if p == "index.html" else p)
    title = text(re.search(r"<title>(.*?)</title>", s, re.S).group(1))
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    desc = html.unescape(m.group(1)) if m else ORG["description"]
    graph = [ORG]
    if p.startswith("blog/"):
        h1 = text(re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S).group(1))
        graph.append({"@type": "BlogPosting", "headline": h1, "description": desc, "url": url,
                      "mainEntityOfPage": url, "image": OGIMG, "inLanguage": "ja",
                      "author": {"@type": "Person", "name": "荒井紀洋", "url": SITE + "shien.html"},
                      "publisher": {"@id": SITE + "#org"}})
    faq = re.search(r'<dl class="faq">(.*?)</dl>', s, re.S)
    if faq:
        qa = re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", faq.group(1), re.S)
        if qa:
            graph.append({"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": text(q),
                 "acceptedAnswer": {"@type": "Answer", "text": text(a)}} for q, a in qa]})
    e = lambda v: html.escape(v, quote=True)
    tags = [START,
            f'<link rel="canonical" href="{url}">',
            f'<meta property="og:type" content="{"article" if p.startswith("blog/") else "website"}">',
            f'<meta property="og:site_name" content="{NAME}">',
            f'<meta property="og:title" content="{e(title)}">',
            f'<meta property="og:description" content="{e(desc)}">',
            f'<meta property="og:url" content="{url}">',
            f'<meta property="og:image" content="{OGIMG}">',
            '<meta property="og:locale" content="ja_JP">',
            '<meta name="twitter:card" content="summary_large_image">',
            '<script type="application/ld+json">' +
            json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/") +
            "</script>", END]
    s = s.replace("</head>", "\n".join(tags) + "\n</head>", 1)
    open(p, "w", encoding="utf-8").write(s)
    urls.append(url)

today = datetime.date.today().isoformat()
with open("sitemap.xml", "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n")
    f.write("</urlset>\n")
with open("robots.txt", "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
print(len(urls), "pages")
