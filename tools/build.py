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
NAMES = dict(capy="Capy", takeone="Take One", cidinha="Cidinha")
APPS = list(NAMES)
esc = lambda s: html.escape(s, quote=True)

# ---------- endereços
SLUG = dict(
    pt=dict(home="", about="sobre", contact="contato", support="suporte", privacy="privacidade", terms="termos", delete="excluir-conta", wipe="apagar-dados"),
    en=dict(home="", about="about", contact="contact", support="support", privacy="privacy", terms="terms", delete="delete-account", wipe="delete-data"),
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

# ---------- visual de cada projeto
# painel: imagem, fundo, texto, posição, encaixe, fundo da imagem
LOOK = dict(
    capy=dict(t="jogo", panel=("capy-sol", "#0D3B36", "#FFF7E8", "89% 50%", "cover", "#FFB93F"), tile=("capy-banner", "50% 40%", "cover", "#101010"),
              ground="#14A092", fg="#0C2B27", name="#FFF7E8", btn=("#0C2B27", "#FFF7E8"), hero=("capy-banner", "3 / 2"), accent="#FFC64A", acfg="#101010",
              shots=["capy-1", "capy-2", "capy-4", "capy-5", "capy-3"], ar="9 / 16", next="takeone", play="com.jhflabs.capy"),
    takeone=dict(t="jogo", panel=("takeone-art", "#000", "#E7C574", "50% 40%", "cover", "#000"), tile=("takeone-art", "50% 38%", "cover", "#101010"),
              ground="#000", fg="#F5E6C8", name="#D9B45E", btn=("#D9B45E", "#000"), hero=("takeone-art", "1.15"), accent="#D9B45E", acfg="#000",
              shots=["takeone-1", "takeone-2", "takeone-3", "takeone-4"], ar="1 / 2", next="cidinha", play="com.jhflabs.takeone"),
    cidinha=dict(t="app", panel=("cidinha-art", "#26367F", "#fff", "50% 50%", "contain", "#CEE8FE"), tile=("cidinha-art", "50% 50%", "contain", "#CEE8FE"),
              ground="#BAD1F1", fg="#16225C", name="#26367F", btn=("#26367F", "#fff"), hero=("cidinha-art", "1.2"), accent="#26367F", acfg="#fff",
              shots=["cidinha-1", "cidinha-2", "cidinha-3", "cidinha-4"], ar="620 / 1102", next="capy", play="com.cidinha.br"),
)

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

    def of(self, kind, k):
        return self.UI[kind + "_of"].format(de=self.T.APPS[k]["de"])

    def img(self, n, alt="", style="", cls="", eager=False):
        w, h = SIZES[n]
        at = (f' class="{cls}"' if cls else "") + (f' style="{style}"' if style else "") + ("" if eager else ' loading="lazy"')
        return f'<img src="{self.up}assets/img/{n}.webp" width="{w}" height="{h}" alt="{esc(alt)}"{at}>'

    def btn(self, href, text, bg="", fg=""):
        st = f' style="--b:{bg};--c:{fg}"' if bg else ""
        return f'<a class="btn" href="{href}"{st}>{text}</a>'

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
        return f'''<header class="top"><a class="logo" href="{self.a('home')}">JHF LABS</a>
<nav class="nav" aria-label="JHF Labs">{nav}<a href="{alt}" hreflang="{HTML_LANG[other]}" lang="{HTML_LANG[other]}" aria-label="{U['other_label']}">{U['other']}</a></nav></header>'''

    def footer(self):
        U = self.UI
        li = lambda items: "<ul>" + "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in items) + "</ul>"
        return f'''<footer class="foot"><div class="wrap">
<div><b>JHF LABS</b>Just Have Fun.<br>{U['place']}</div>
<div><h2>{U['foot_apps']}</h2>{li([(self.a(k), NAMES[k]) for k in APPS])}</div>
<div><h2>JHF Labs</h2>{li([(self.a('about'), self.T.ABOUT['h1']), (self.a('contact'), self.T.CONTACT['h1']), (C.INSTAGRAM, '@jhf.labs')])}</div>
<div><h2>{U['foot_help']}</h2>{li([(self.a('support'), self.T.SUPPORT['h1']), (self.a('support') + '#' + SLUG[self.lang]['delete'], U['foot_del']), (self.a('privacy'), U['foot_priv'])])}</div>
</div></footer>'''

    def write(self, title, desc, body):
        full = title if self.key == "home" else f"{title} | JHF Labs"
        url = lambda l: f"{C.BASE_URL}/{path(l, self.key)}"
        alts = "\n".join(f'<link rel="alternate" hreflang="{h}" href="{url(l)}">' for h, l in [("pt-BR", "pt"), ("en", "en"), ("x-default", "en")])
        doc = f'''<!doctype html>
<html lang="{HTML_LANG[self.lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&amp;family=IBM+Plex+Mono:wght@400;500;600&amp;display=swap">
<link rel="stylesheet" href="{self.up}assets/site.css">
<script src="{self.up}assets/site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">{self.UI['skip']}</a>
{body}
{self.footer()}
</body>
</html>
'''
        f = ROOT / self.path / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(doc, encoding="utf-8")

    # ---------- partes repetidas
    def head(self, cls, h1, small=False):
        return f'<div class="{cls}">{self.header()}\n<h1 class="h1{" small" if small else ""}">{h1}</h1></div>'

    def picks(self, sub, current=None):
        out = ""
        for k in APPS:
            here = ' aria-current="page"' if k == current else ""
            out += f'<a class="pick" href="{self.a(k + "." + sub)}"{here}>{self.img(k + "-icon", eager=True)}{NAMES[k]}</a>'
        return f'<nav class="picks" aria-label="{self.UI["pick"]}">{out}</nav>'

# ---------- páginas
def home(p):
    H = p.T.HOME
    panels = tiles = ""
    for k in APPS:
        a, (im, bg, fg, pos, fit, ig) = p.T.APPS[k], LOOK[k]["panel"]
        panels += f'<a class="pn" href="{p.a(k)}" style="--b:{bg};--c:{fg};--i:{ig}"><span class="pi">{p.img(im, style=f"object-fit:{fit};object-position:{pos}", eager=True)}</span><span class="pt"><span><b>{NAMES[k]}</b><small>{a["short"]}</small></span><span class="go">{p.UI["know"]}</span></span></a>\n'
        im, pos, fit, ig = LOOK[k]["tile"]
        tiles += f'''<a class="tile{' wide' if k == 'capy' else ''}" data-t="{LOOK[k]['t']}" href="{p.a(k)}"><span class="im" style="--i:{ig}">{p.img(im, style=f"object-fit:{fit};object-position:{pos}")}</span>
<span class="hd"><h3>{NAMES[k]}</h3><span>{a['kind']}</span></span><span>{a['pitch']}</span><span class="pl">{a['plat']}</span></a>\n'''
    chips = "".join(f'<button type="button" class="chip" data-f="{f}" aria-pressed="{"false" if f else "true"}">{t}</button>' for f, t in H["filters"])
    block = lambda c, h, t, b: f'<section class="{c}"><div class="wrap sec two end"><h2 class="big">{h}</h2><div class="stack"><p class="lead">{t}</p>{b}</div></div></section>'
    p.write(H["title"], H["desc"], f'''<div class="dark">{p.header()}
<h1 class="h1 home">{H['h1']}</h1>
<div class="ps">
{panels}</div></div>
<main id="main">
<section class="wrap sec"><div class="bar"><h2 class="big">{H['catalog']}</h2><div class="btns filters" role="group" aria-label="{H['filter_label']}" hidden>{chips}</div></div>
<div class="cat">
{tiles}</div></section>
{block('olive', H['who'], H['who_p'], p.btn(p.a('about'), H['who_b'], '#F7F5EF', '#101010'))}
{block('red', H['talk'], H['talk_p'], p.btn(p.a('contact'), H['talk_b'], '#fff', '#A00407'))}
</main>''')

def app(p, k):
    a, L, U = p.T.APPS[k], LOOK[k], p.UI
    stores = p.btn(C.PLAY + L["play"], "Google Play", *L["btn"])
    ios = dict(capy=C.CAPY_IOS, takeone=C.TAKEONE_IOS).get(k)
    if ios:
        stores += p.btn(ios, "App Store", *L["btn"])
    elif k == "capy":
        stores += f'<span class="btn line">{U["soon"]}</span>'
    art, ar = L["hero"]
    nx = L["next"]
    shots = "".join(p.img(n, alt, f"aspect-ratio:{L['ar']}" + (";object-position:50% 100%" if n == "takeone-1" else "")) for n, alt in zip(L["shots"], a["shots"]))
    facts = "".join(f"<div><dt>{x}</dt><dd>{y}</dd></div>" for x, y in a["facts"])
    cards = "".join(f"<div><h3>{x}</h3><p>{y}</p></div>" for x, y in a["cards"])
    links = "".join(f'<a href="{p.a(k + "." + s)}">{p.of(s, k)}</a>' for s in ("support", "privacy", "terms"))
    p.write(f"{NAMES[k]}: {a['kind'][0].lower() + a['kind'][1:]}", a["pitch"], f'''<div style="background:{L['ground']};color:{L['fg']}">{p.header()}
<div class="hero"><div class="stack"><h1 style="color:{L['name']}">{NAMES[k]}</h1><p class="kind">{a['kind']}</p><p class="line">{a['line']}</p><div class="btns">{stores}</div></div>
{p.img(art, a['art'], f"aspect-ratio:{ar}", "art", True)}</div></div>
<main id="main">
<dl class="wrap facts">{facts}</dl>
<div class="wrap shots">{shots}</div>
<section style="background:{L['accent']};color:{L['acfg']}"><div class="wrap sec"><h2 class="big">{a['more']}</h2><div class="three">{cards}</div></div></section>
<section class="wrap sec two"><p class="lead" style="font-weight:400">{a['about']}</p>
<div class="rows">{links}</div></section>
<a class="next red" href="{p.a(nx)}"><span class="wrap">{p.img(nx + '-icon')}<span>{U['see']}<b>{NAMES[nx]}</b></span></span></a>
</main>''')

def about(p):
    A = p.T.ABOUT
    links = p.btn(p.a("contact"), A["talk"], "#C70609", "#fff") + p.btn(C.GITHUB, "GitHub") + (p.btn(C.LINKEDIN, "LinkedIn") if C.LINKEDIN else "")
    text = "".join(f'<p style="font-size:20px">{x}</p>' for x in A["ps"])
    if C.FOTO:
        intro = f'<img src="{p.up}{C.FOTO}" alt="{A["photo"]}" style="width:100%;aspect-ratio:4/5;max-height:600px;object-fit:cover"><div class="stack"><h2 class="mid">{A["hi"]}</h2>{text}<div class="btns">{links}</div></div>'
    else:
        intro = f'<h2 class="big" style="text-transform:none">{A["hi"]}</h2><div class="stack">{text}<div class="btns">{links}</div></div>'
    rows = "".join(f'<a href="{p.a(k)}">{p.img(k + "-icon")}<span><b>{NAMES[k]}</b><small>{p.T.APPS[k]["kind"]}</small></span></a>' for k in APPS)
    p.write(A["title"], A["desc"], f'''{p.head('olive', A['h1'])}
<main id="main"><section class="wrap sec two">{intro}</section>
<section class="wrap two" style="padding-bottom:var(--sec)"><h2 class="big">{A['made']}</h2><div class="rows">{rows}</div></section>
<section class="red"><div class="wrap sec two"><h2 class="mid">{A['how']}</h2><p class="lead">{A['how_p']}</p></div></section></main>''')

def contact(p):
    K = p.T.CONTACT
    tabs = panels = ""
    for i, s in enumerate(K["subs"]):
        tabs += f'<button type="button" role="tab" id="t{i}" aria-controls="p{i}">{s[0]}</button>'
        if len(s) > 2:
            b = p.btn(p.a("support"), s[2], "#C70609", "#fff")
        else:
            b = p.btn(p.mail(s[0]), K["write"], "#C70609", "#fff") + f'<span class="any">{C.EMAIL}</span>'
        panels += f'<div class="panel" role="tabpanel" id="p{i}" aria-labelledby="t{i}"><div class="stack"><h3>{s[0]}</h3><p>{s[1]}</p>{b}<a href="{C.INSTAGRAM}">{K["insta"]}</a></div></div>\n'
    p.write(K["title"], K["desc"], f'''{p.head('red', K['h1'])}
<main id="main" class="wrap sec two"><div class="stack"><h2 class="mid">{K['q']}</h2><div class="subj" role="tablist" aria-orientation="vertical" aria-label="{K['q']}" hidden>{tabs}</div></div>
<div>{panels}</div></main>''')

def support(p):
    S = p.T.SUPPORT
    rows = "".join(f'<a href="{p.a(k + ".delete")}">{p.T.APPS[k]["delete"]["h1"]}</a>' for k in APPS)
    p.write(S["title"], S["desc"], f'''{p.head('dark', S['h1'])}
<main id="main"><div class="wrap sec gap"><p class="lead">{S['intro']}</p>{p.picks('support')}</div>
<section class="olive" id="{SLUG[p.lang]['delete']}"><div class="wrap sec two"><h2 class="big">{p.UI['foot_del']}</h2><div class="rows">{rows}</div></div></section></main>''')

def app_support(p, k):
    S, a = p.T.SUPPORT, p.T.APPS[k]
    D, t = a["delete"], p.of("support", k)
    faq = "".join(f"<div><h2>{q}</h2><p>{r}</p></div>" for q, r in a["faq"])
    p.write(t, f"{NAMES[k]}: " + "; ".join(q.rstrip("?") for q, _ in a["faq"][:3]) + ".", f'''{p.head('dark', t, True)}
<main id="main"><div class="wrap sec gap">{p.picks('support', k)}
<div class="faq">{faq}</div>
<p class="lead">{S['app_intro']}</p>
<div class="btns" style="align-items:center">{p.btn(p.mail(S['subject'].format(n=NAMES[k])), p.UI['write'], '#C70609', '#fff')}<span class="any">{C.EMAIL}</span></div></div>
<section class="olive"><div class="wrap sec two end"><h2 class="mid">{D['h1']}</h2><div class="stack"><p class="lead">{D['intro']}</p>{p.btn(p.a(k + '.delete'), D['nav'], '#F7F5EF', '#101010')}</div></div></section></main>''')

def app_delete(p, k):
    D = p.T.APPS[k]["delete"]
    steps = "".join(f"<div><h2>{a}</h2><p>{b}</p></div>" for a, b in D["steps"])
    p.write(D["h1"], D["intro"], f'''{p.head('olive', D['h1'], True)}
<main id="main" class="wrap sec two"><div class="stack"><p class="lead">{D['intro']}</p>{p.btn(p.mail(D['subject']), D['btn'], '#C70609', '#fff')}<span class="any">{C.EMAIL}</span>
<p><a href="{p.a(k + '.privacy')}">{p.of('privacy', k)}</a></p></div><div class="steps">{steps}</div></main>''')

def privacy(p):
    P = p.T.PRIVACY
    rows = "".join(f'<a href="{p.a(k + ".terms")}">{p.of("terms", k)}</a>' for k in APPS)
    site = "".join(f"<p>{x}</p>" for x in P["site_p"])
    p.write(P["title"], P["desc"], f'''{p.head('dark', P['h1'])}
<main id="main"><div class="wrap sec gap"><p class="lead">{P['intro']}</p>{p.picks('privacy')}</div>
<section class="olive"><div class="wrap sec two"><h2 class="big">{p.T.TITLES['terms']}</h2><div class="rows">{rows}</div></div></section>
<section class="wrap sec two"><h2 class="mid">{P['site']}</h2><div class="stack">{site}</div></section></main>''')

def legal(p, k, kind):
    a, U = p.T.APPS[k], p.UI
    body = markdown((ROOT / f"content/{p.lang}/{k}-{kind}.md").read_text(encoding="utf-8"), p.a)
    t = p.of(kind, k)
    if kind == "privacy":
        col = lambda h, rows: f"<section><h2>{h}</h2><dl>" + "".join(f"<dt>{x}</dt><dd>{y}</dd>" for x, y in rows) + "</dl></section>"
        lead = f'<div class="sum"><p>{a["sum"]}<small>{U["updated"]}</small></p><div>{col(U["used"], a["data"])}{col(U["who"], a["who"])}{col(U["you"], a["you"])}</div></div>'
        body = f'<p class="full">{U["full"]}</p>\n{body}'
    else:
        lead = f'<p class="lead">{U["updated_m"]}</p>'
    p.write(t, f"{p.T.TITLES[kind]}: {NAMES[k]}.", f'''{p.head('dark', t, True)}
<main id="main" class="wrap sec gap">{p.picks(kind, k)}
{lead}
<article class="doc">{body}</article>
<div class="btns">{p.btn(p.a(k + '.delete'), a['delete']['nav'])}{p.btn(p.a(k + '.support'), p.of('support', k))}</div></main>''')

def not_found():
    """404 aparece em qualquer endereço, então usa caminhos absolutos."""
    p = Page("pt", "home")
    p.up = urlparse(C.BASE_URL).path.rstrip("/") + "/"
    (t, d, b), (te, de, be) = textos_pt.UI["e404"], textos_en.UI["e404"]
    p.write(t, d, f'''{p.head('dark', t, True)}
<main id="main" class="wrap sec two"><div class="stack"><p class="lead">{d}</p>{p.btn(p.a('home'), b)}</div><div class="stack" lang="en"><p class="lead">{te}. {de}</p>{p.btn(p.up + 'en/', be)}</div></main>''')
    f = ROOT / "index.html"
    s = re.sub(r'<link rel="(?:canonical|alternate)".*\n|<meta property="og:url".*\n', "", f.read_text(encoding="utf-8"))
    (ROOT / "404.html").write_text(s.replace("<title>", '<meta name="robots" content="noindex">\n<title>', 1), encoding="utf-8")

def build():
    # apaga só as pastas que este script gera
    for d in [*APPS, "en", *(SLUG["pt"][k] for k in ("about", "contact", "support", "privacy"))]:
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
                fn(Page(lang, f"{k}.{s}"), k); keys.append((lang, f"{k}.{s}"))
    urls = "\n".join(f"<url><loc>{C.BASE_URL}/{path(l, k)}</loc></url>" for l, k in keys)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {C.BASE_URL}/sitemap.xml\n")
    print(f"{len(keys)} páginas e a 404")
    if C.EMAIL.endswith("@exemplo.com"):
        print("ATENÇÃO: falta o e-mail de contato em tools/config.py. Não publique assim.")

if __name__ == "__main__":
    build()
