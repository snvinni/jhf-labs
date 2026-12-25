#!/usr/bin/env python3
"""Gera o site da JHF Labs. Uso: python3 tools/build.py

Textos: tools/textos_pt.py, tools/textos_en.py e content/<idioma>/*.md
Links, contato e domínio: tools/config.py
As páginas geradas ficam na raiz do repositório, que é o que o GitHub Pages publica.
"""
import html, re, shutil, struct
from pathlib import Path
from urllib.parse import quote, urlparse

import config as C
import textos_en, textos_pt

ROOT = Path(__file__).resolve().parent.parent
LANGS = dict(pt=textos_pt, en=textos_en)
HTML_LANG = dict(pt="pt-BR", en="en")
NAMES = dict(capy="Capy", salsicha="Sai, Salsicha!", takeone="Take One", cidinha="Cidinha")
APPS = list(NAMES)
# ainda não lançados: só têm suporte e privacidade, que as lojas pedem antes, e não aparecem no catálogo, nas listas nem no sitemap.
# No lançamento, passe para NAMES e LOOK e complete os textos.
SOON = []
esc = lambda s: html.escape(s, quote=True)

# ---------- endereços
SLUG = dict(
    pt=dict(home="", about="sobre", contact="contato", support="suporte", privacy="privacidade", terms="termos", delete="excluir-conta", wipe="apagar-dados", get="baixar"),
    en=dict(home="", about="about", contact="contact", support="support", privacy="privacy", terms="terms", delete="delete-account", wipe="delete-data", get="download"),
)

def path(lang, key):
    """'about' -> 'sobre/'; 'capy.privacy' -> 'capy/privacidade/'"""
    app, _, sub = key.rpartition(".")
    if key in APPS:
        p = key + "/"
    elif app:
        p = f"{app}/{SLUG[lang]['wipe' if (app, sub) == ('capy', 'delete') else sub]}/"
    else:
        p = SLUG[lang][key] + "/" if SLUG[lang][key] else ""
    return ("en/" if lang == "en" else "") + p

# ---------- imagens de cada projeto (as cores ficam no começo de assets/site.css)
LOOK = dict(
    capy=dict(art="capy-sol", shots=["capy-1", "capy-2", "capy-4", "capy-5", "capy-3"], ar="9 / 16", next="salsicha", play="com.jhflabs.capy"),
    salsicha=dict(art="salsicha-art", shots=[f"salsicha-{{l}}-{i}" for i in range(1, 7)], ar="9 / 16", next="takeone", play="com.jhflabs.salsicha"),
    takeone=dict(art="takeone-art", shots=[f"takeone-{{l}}-{i}" for i in range(1, 9)], ar="9 / 16", next="cidinha", play="com.jhflabs.takeone"),
    cidinha=dict(art="cidinha-art", shots=["cidinha-1", "cidinha-2", "cidinha-3", "cidinha-4"], ar="620 / 1102", next="capy", play="com.cidinha.br"),
)
ARROW = '<span class="go" aria-hidden="true"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 15 15 5M7 5h8v8"/></svg></span>'

def has(sub, k):
    """O Salsicha não tem cadastro nem coleta nada: fica sem página de exclusão e sem termos."""
    return "delete" in textos_pt.APPS[k] if sub == "delete" else sub != "terms" or (ROOT / f"content/pt/{k}-terms.md").exists()

def webp_size(f):
    b = f.read_bytes()
    i = b.index(b"VP8 ") + 8
    w, h = struct.unpack("<HH", b[i + 6:i + 10])
    return w & 0x3FFF, h & 0x3FFF

SIZES = {f.stem: webp_size(f) for f in (ROOT / "assets/img").glob("*.webp")}

# ---------- mini markdown: ##, -, parágrafos, **negrito**, [texto](link), [texto](@pagina)
def inline(s, link):
    s = esc(s).replace("{EMAIL}", f'<a href="mailto:{C.EMAIL}">{C.EMAIL}</a>')
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\[(.+?)\]\((.+?)\)", lambda m: f'<a href="{link(m[2][1:]) if m[2][0] == "@" else m[2]}">{m[1]}</a>', s)

def markdown(text, link):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.split("\n")
        if block.startswith("## "):
            out.append(f"<h2>{inline(block[3:], link)}</h2>")
        elif all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{inline(l[2:], link)}</li>" for l in lines) + "</ul>")
        else:
            out.append(f"<p>{inline(' '.join(lines), link)}</p>")
    return "\n".join(out)

class Page:
    def __init__(self, lang, key):
        self.lang, self.key, self.T = lang, key, LANGS[lang]
        self.UI, self.path = self.T.UI, path(lang, key)
        self.up = "../" * self.path.count("/")

    def a(self, key):
        return (self.up + path(self.lang, key)) or "./"

    def name(self, k):
        return self.T.APPS[k].get("name") or NAMES[k]

    def of(self, kind, k):
        return self.UI[kind + "_of"].format(de=self.T.APPS[k]["de"])

    def img(self, n, alt="", style="", cls="", eager=False):
        w, h = SIZES[n]
        at = (f' class="{cls}"' if cls else "") + (f' style="{style}"' if style else "") + ("" if eager else ' loading="lazy"')
        return f'<img src="{self.up}assets/img/{n}.webp" width="{w}" height="{h}" alt="{esc(alt)}"{at}>'

    def btn(self, href, text, cls=""):
        return f'<a class="btn{" " + cls if cls else ""}" href="{href}">{text}</a>'

    def stores(self, k):
        """Botões das lojas. O da App Store só aparece quando há link em config.py."""
        ios = dict(capy=C.CAPY_IOS, takeone=C.TAKEONE_IOS).get(k)
        return self.btn(C.PLAY + LOOK[k]["play"], "Google Play") + (self.btn(ios, "App Store") if ios else "")

    def mail(self, subject):
        return f"mailto:{C.EMAIL}?subject={quote(subject)}"

    def header(self):
        U, other = self.UI, "en" if self.lang == "pt" else "pt"
        root = self.key.split(".")[-1]
        cur = "support" if root == "delete" else root
        nav = ""
        for k, t in U["nav"]:
            here = ' aria-current="page"' if k == self.key else ' aria-current="true"' if k == cur else ""
            nav += f'<a href="{self.a(k)}"{here}>{t}</a>'
        alt = self.up + path(other, self.key) or "./"
        nav += f'<a href="{alt}" hreflang="{HTML_LANG[other]}" lang="{HTML_LANG[other]}" aria-label="{U["other_label"]}">{U["other"]}</a>'
        nav = f'<nav class="nav" aria-label="JHF Labs">{nav}</nav>'
        # no celular, a mesma lista fica dentro do menu; o CSS mostra uma de cada vez
        return f'''<header class="top"><a class="logo" href="{self.a('home')}"><img src="{self.up}assets/logo.svg" width="213" height="40" alt="JHF Labs, Just Have Fun"></a>
{nav}
<details class="menu"><summary>{U['menu']}</summary>{nav.replace(f'>{U["other"]}</a>', f'>{U["other_label"]}</a>')}</details></header>'''

    def footer(self):
        U = self.UI
        li = lambda items: "<ul>" + "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in items) + "</ul>"
        return f'''<footer class="wrap foot">
<div><b>JHF Labs</b>Just Have Fun.<br>{U['place']}</div>
<div><h2>{U['foot_apps']}</h2>{li([(self.a(k), self.name(k)) for k in APPS])}</div>
<div><h2>JHF Labs</h2>{li([(self.a('about'), self.T.ABOUT['h1']), (self.a('contact'), self.T.CONTACT['h1']), (C.INSTAGRAM, '@jhf.labs')])}</div>
<div><h2>{U['foot_help']}</h2>{li([(self.a('support'), self.T.SUPPORT['h1']), (self.a('support') + '#' + SLUG[self.lang]['delete'], U['foot_del']), (self.a('privacy'), U['foot_priv'])])}</div>
</footer>'''

    def write(self, title, desc, body, foot=None, index=True):
        full = title if self.key == "home" else f"{title} | JHF Labs"
        url = lambda l: f"{C.BASE_URL}/{path(l, self.key)}"
        alts = "\n".join(f'<link rel="alternate" hreflang="{h}" href="{url(l)}">' for h, l in [("pt-BR", "pt"), ("en", "en"), ("x-default", "en")])
        doc = f'''<!doctype html>
<html lang="{HTML_LANG[self.lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{"" if index else '<meta name="robots" content="noindex">' + chr(10)}<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url(self.lang)}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="JHF Labs">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url(self.lang)}">
<meta property="og:image" content="{C.BASE_URL}/assets/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{self.up}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{self.up}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lexend:wght@400;600;700&amp;display=swap">
<link rel="stylesheet" href="{self.up}assets/site.css">
<script src="{self.up}assets/site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">{self.UI['skip']}</a>
{body}
{self.footer() if foot is None else foot}
</body>
</html>
'''
        f = ROOT / self.path / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(doc, encoding="utf-8")

    # ---------- partes repetidas
    def head(self, h1):
        return f'{self.header()}\n<div class="title"><h1 class="h1">{h1}</h1></div>'

    def band(self, k, h1):
        """Título das páginas de um projeto, na cor dele."""
        return f'{self.header()}\n<div class="card w band {k}">{self.img(k + "-icon", eager=True)}<h1 class="h1">{h1}</h1></div>'

    def picks(self, sub, current=None, tall=False):
        out = ""
        for k in filter(lambda k: has(sub, k), APPS):
            here = ' aria-current="page"' if k == current else ""
            out += f'<a class="pick {k}" href="{self.a(k + "." + sub)}"{here}>{self.img(k + "-icon", eager=True)}{self.name(k)}</a>'
        return f'<nav class="picks{" tall" if tall else ""}" aria-label="{self.UI["pick"]}">{out}</nav>'

# ---------- páginas
def home(p):
    H, worlds = p.T.HOME, ""
    for k in APPS:
        worlds += f'''<article class="world {k}">{p.img(LOOK[k]["art"], eager=k in ("capy", "salsicha"))}<div class="tx"><h2><a href="{p.a(k)}">{p.name(k)}</a></h2><p>{p.T.APPS[k]["pitch"]}</p><div class="btns">{p.stores(k)}</div></div>{ARROW}</article>\n'''
    p.write(H["title"], H["desc"], f'''{p.header()}
<main id="main"><h1 class="home">{H['h1']}</h1>
<div class="worlds">
{worlds}</div>
<section class="card meet two mc"><h2 class="mid">{H['hi']}</h2><div class="stack"><p>{H['hi_p']}</p><div class="btns">{p.btn(p.a('about'), H['who_b'])}{p.btn(p.a('contact'), H['talk_b'], 'alt')}</div></div></section>
</main>''')

def app(p, k):
    a, L, U = p.T.APPS[k], LOOK[k], p.UI
    stores = p.stores(k)
    if k == "capy" and not C.CAPY_IOS:
        stores += f'<span class="btn soon">{U["soon"]}</span>'
    nx = L["next"]
    shots = "".join(p.img(n.format(l=p.lang), alt, f"aspect-ratio:{L['ar']}") for n, alt in zip(L["shots"], a["shots"]))
    facts = "".join(f"<div><dt>{x}</dt><dd>{y}</dd></div>" for x, y in a["facts"])
    cards = "".join(f"<div><h3>{x}</h3><p>{y}</p></div>" for x, y in a["cards"])
    links = "".join(f'<a href="{p.a(k + "." + s)}">{p.of(s, k)}</a>' for s in ("support", "privacy", "terms") if has(s, k))
    if has("delete", k):
        links += f'<a href="{p.a(k + ".delete")}">{a["delete"]["h1"]}</a>'
    p.write(f"{p.name(k)}: {a['kind'][0].lower() + a['kind'][1:]}", a["pitch"], f'''{p.header()}
<main id="main">
<div class="card w hero {k}"><div class="tx"><h1>{p.name(k)}</h1><p class="kind">{a['kind']}</p><p class="line">{a['line']}</p><div class="btns">{stores}</div></div>
{p.img(L['art'], a['art'], "", "art", True)}</div>
<dl class="wrap facts">{facts}</dl>
<div class="shots" role="region" aria-label="{p.of('screens', k)}" tabindex="0">{shots}</div>
<section class="card s {k}"><h2 class="big">{a['more']}</h2><div class="three">{cards}</div></section>
<section class="wrap sec two mc"><p class="lead">{a['about']}</p>
<div class="rows">{links}</div></section>
<a class="card w next {nx}" href="{p.a(nx)}">{p.img(nx + '-icon')}<span>{U['see']}<b>{p.name(nx)}</b></span></a>
</main>''')

def get(p, k):
    """Página curta para links de anúncio e da bio: só as duas lojas. No celular, assets/site.js abre direto a loja do aparelho
    e passa adiante, para o Google Play, a origem que veio no endereço (utm_source, utm_medium e utm_campaign)."""
    a, L = p.T.APPS[k], LOOK[k]
    G = a["get"]
    play = C.PLAY + L["play"] + "&amp;referrer=" + quote(f"utm_source=jhflabs&utm_medium=site&utm_campaign={k}-baixar", safe="")
    store = lambda s, href: f'<a class="store" data-store="{s}" href="{href}"><b>{G[s][0]}</b><small>{G[s][1]}</small></a>'
    shots = "".join(p.img(n.format(l=p.lang), alt, f"aspect-ratio:{L['ar']}") for n, alt in zip(L["shots"], a["shots"]))
    p.write(G["title"], G["line"], f'''<main id="main" class="get {k}">
<div class="card w">{p.img(L["art"], a["art"], "", "art", True)}<div class="tx"><h1>{NAMES[k]}</h1><p class="line">{G["line"]}</p>
<div class="stores">{store("ios", C.CAPY_IOS)}{store("play", play)}</div><p class="small">{G["small"]}</p></div></div>
<div class="shots" role="region" aria-label="{p.of('screens', k)}" tabindex="0">{shots}</div>
</main>''', f'''<footer class="wrap getfoot"><a href="{p.a(k)}">{G["more"]}</a><a href="{p.a(k + ".privacy")}">{p.of("privacy", k)}</a><a href="{p.a(k + ".support")}">{p.of("support", k)}</a><a href="{p.a("home")}">JHF Labs</a></footer>''', index=False)

def about(p):
    A = p.T.ABOUT
    links = p.btn(p.a("contact"), A["talk"]) + p.btn(C.GITHUB, "GitHub", "on") + (p.btn(C.LINKEDIN, "LinkedIn", "on") if C.LINKEDIN else "")
    text = "".join(f'<p class="lead">{x}</p>' for x in A["ps"])
    if C.FOTO:
        intro = f'<img class="photo" src="{p.up}{C.FOTO}" alt="{A["photo"]}"><div class="stack"><h2 class="big">{A["hi"]}</h2>{text}<div class="btns">{links}</div></div>'
    else:
        intro = f'<h2 class="big">{A["hi"]}</h2><div class="stack">{text}<div class="btns">{links}</div></div>'
    rows = "".join(f'<a href="{p.a(k)}">{p.img(k + "-icon")}<span><b>{p.name(k)}</b><small>{p.T.APPS[k]["kind"]}</small></span></a>' for k in APPS)
    p.write(A["title"], A["desc"], f'''{p.head(A['h1'])}
<main id="main"><section class="wrap sec two">{intro}</section>
<section class="card two"><h2 class="big">{A['made']}</h2><div class="rows">{rows}</div></section>
<section class="card dark two"><h2 class="big">{A['how']}</h2><p class="lead">{A['how_p']}</p></section></main>''')

def contact(p):
    K = p.T.CONTACT
    tabs = panels = ""
    for i, s in enumerate(K["subs"]):
        tabs += f'<button type="button" role="tab" id="t{i}" aria-controls="p{i}">{s[0]}</button>'
        if len(s) > 2:
            b = p.btn(p.a("support"), s[2])
        else:
            b = p.btn(p.mail(s[0]), K["write"]) + f'<span class="any">{C.EMAIL}</span>'
        panels += f'<div class="panel" role="tabpanel" id="p{i}" aria-labelledby="t{i}"><div class="stack"><h3>{s[0]}</h3><p>{s[1]}</p>{b}<a href="{C.INSTAGRAM}">{K["insta"]}</a></div></div>\n'
    p.write(K["title"], K["desc"], f'''{p.head(K['h1'])}
<main id="main" class="wrap sec two"><div class="stack"><h2 class="mid">{K['q']}</h2><div class="subj" role="tablist" aria-orientation="vertical" aria-label="{K['q']}" hidden>{tabs}</div></div>
<div>{panels}</div></main>''')

def support(p):
    S = p.T.SUPPORT
    rows = "".join(f'<a href="{p.a(k + ".delete")}">{p.T.APPS[k]["delete"]["h1"]}</a>' for k in APPS if has("delete", k))
    p.write(S["title"], S["desc"], f'''{p.head(S['h1'])}
<main id="main"><div class="wrap sec gap"><p class="lead">{S['intro']}</p>{p.picks('support', tall=True)}</div>
<section class="card two" id="{SLUG[p.lang]['delete']}"><h2 class="big">{p.UI['foot_del']}</h2><div class="rows">{rows}</div></section></main>''')

def app_support(p, k):
    S, a = p.T.SUPPORT, p.T.APPS[k]
    D, t = a.get("delete"), p.of("support", k)
    if D:
        extra = f'''<section class="card s two mc {k}"><h2 class="big">{D['h1']}</h2><div class="stack"><p class="lead">{D['intro']}</p>{p.btn(p.a(k + '.delete'), D['nav'])}</div></section>'''
    else:
        extra = f'''<section class="card s two mc {k}"><h2 class="big">{p.T.TITLES['privacy']}</h2><div class="stack"><p class="lead">{a['sum']}</p>{p.btn(p.a(k + '.privacy'), p.of('privacy', k))}</div></section>'''
    faq = "".join(f"<div><h2>{q}</h2><p>{r}</p></div>" for q, r in a["faq"])
    p.write(t, f"{p.name(k)}: " + "; ".join(q.rstrip("?") for q, _ in a["faq"][:3]) + ".", f'''{p.band(k, t)}
<main id="main"><div class="wrap sec gap">
<div class="faq">{faq}</div>
<p class="lead">{S['app_intro']}</p>
<div class="btns">{p.btn(p.mail(S['subject'].format(n=p.name(k))), p.UI['write'])}<span class="any">{C.EMAIL}</span></div></div>
{extra}
<div class="wrap" style="padding-top:var(--sec)">{p.picks('support', k)}</div></main>''')

def app_delete(p, k):
    D = p.T.APPS[k]["delete"]
    steps = "".join(f"<div><h2>{a}</h2><p>{b}</p></div>" for a, b in D["steps"])
    p.write(D["h1"], D["intro"], f'''{p.band(k, D['h1'])}
<main id="main" class="wrap sec two"><div class="stack"><p class="lead">{D['intro']}</p>{p.btn(p.mail(D['subject']), D['btn'])}<span class="any">{C.EMAIL}</span>
<p><a href="{p.a(k + '.privacy')}">{p.of('privacy', k)}</a></p></div><div class="steps">{steps}</div></main>''')

def privacy(p):
    P = p.T.PRIVACY
    rows = "".join(f'<a href="{p.a(k + ".terms")}">{p.of("terms", k)}</a>' for k in APPS if has("terms", k))
    site = "".join(f"<p>{x}</p>" for x in P["site_p"])
    p.write(P["title"], P["desc"], f'''{p.head(P['h1'])}
<main id="main"><div class="wrap sec gap"><p class="lead">{P['intro']}</p>{p.picks('privacy', tall=True)}</div>
<section class="card two"><h2 class="big">{p.T.TITLES['terms']}</h2><div class="rows">{rows}</div></section>
<section class="wrap two" style="padding-top:var(--sec)"><h2 class="big">{P['site']}</h2><div class="stack">{site}</div></section></main>''')

def legal(p, k, kind):
    a, U = p.T.APPS[k], p.UI
    body = markdown((ROOT / f"content/{p.lang}/{k}-{kind}.md").read_text(encoding="utf-8"), p.a)
    t = p.of(kind, k)
    if kind == "privacy":
        col = lambda h, rows: f"<section><h2>{h}</h2><dl>" + "".join(f"<dt>{x}</dt><dd>{y}</dd>" for x, y in rows) + "</dl></section>"
        lead = f'<div class="sum {k}"><p>{a["sum"]}<small>{a.get("updated") or U["updated"]}</small></p><div>{col(U["used"], a["data"])}{col(U["who"], a["who"])}{col(U["you"], a["you"])}</div></div>'
        body = f'<p class="full">{U["full"]}</p>\n{body}'
    else:
        lead = f'<p>{U["updated_m"]}</p>'
    es = ROOT / f"content/es/{k}-{kind}.md"
    if es.exists():
        body += f'</article>\n<article class="doc" id="es" lang="es">{markdown(es.read_text(encoding="utf-8"), p.a)}'
    delete = p.btn(p.a(k + ".delete"), a["delete"]["nav"]) if "delete" in a else ""
    p.write(t, f"{p.T.TITLES[kind]}: {p.name(k)}.", f'''{p.band(k, t)}
<main id="main" class="wrap sec gap">{lead}
<article class="doc">{body}</article>
<div class="btns">{delete}{p.btn(p.a(k + '.support'), p.of('support', k), 'on')}</div>
{p.picks(kind, k)}</main>''')

def not_found():
    """404 aparece em qualquer endereço, então usa caminhos absolutos."""
    p = Page("pt", "home")
    p.up = urlparse(C.BASE_URL).path.rstrip("/") + "/"
    (t, d, b), (te, de, be) = textos_pt.UI["e404"], textos_en.UI["e404"]
    p.write(t, d, f'''{p.head(t)}
<main id="main" class="wrap sec two"><div class="stack"><p class="lead">{d}</p>{p.btn(p.a('home'), b)}</div><div class="stack" lang="en"><p class="lead">{te}. {de}</p>{p.btn(p.up + 'en/', be)}</div></main>''')
    f = ROOT / "index.html"
    s = re.sub(r'<link rel="(?:canonical|alternate)".*\n|<meta property="og:url".*\n', "", f.read_text(encoding="utf-8"))
    (ROOT / "404.html").write_text(s.replace("<title>", '<meta name="robots" content="noindex">\n<title>', 1), encoding="utf-8")

def build():
    # apaga só as pastas que este script gera
    for d in [*APPS, *SOON, "en", *(SLUG["pt"][k] for k in ("about", "contact", "support", "privacy"))]:
        shutil.rmtree(ROOT / d, ignore_errors=True)
    not_found()  # passa por index.html, por isso vem antes da home
    subs = dict(support=app_support, delete=app_delete, privacy=lambda p, k: legal(p, k, "privacy"), terms=lambda p, k: legal(p, k, "terms"))
    tops = dict(home=home, about=about, contact=contact, support=support, privacy=privacy)
    keys = []
    for lang in LANGS:
        for key, fn in tops.items():
            fn(Page(lang, key)); keys.append((lang, key))
        for k in APPS:
            app(Page(lang, k), k); keys.append((lang, k))
            for s, fn in subs.items():
                if not has(s, k): continue
                fn(Page(lang, f"{k}.{s}"), k); keys.append((lang, f"{k}.{s}"))
        get(Page(lang, "capy.get"), "capy")  # fora do sitemap: é a chegada dos anúncios
        for k in SOON:
            for s in ("support", "privacy"):
                subs[s](Page(lang, f"{k}.{s}"), k)
    urls = "\n".join(f"<url><loc>{C.BASE_URL}/{path(l, k)}</loc></url>" for l, k in keys)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {C.BASE_URL}/sitemap.xml\n")
    print(f"{len(keys)} páginas, {len(SOON) * 4} de jogos por lançar e a 404")
    if C.EMAIL.endswith("@exemplo.com"):
        print("ATENÇÃO: falta o e-mail de contato em tools/config.py. Não publique assim.")

if __name__ == "__main__":
    build()
