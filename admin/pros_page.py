# -*- coding: utf-8 -*-
"""Скины про-игроков CS2 (RU + EN): хаб с карточками игроков + отдельная страница на каждого.
Данные: data/pro-loadouts.json, цены и картинки: data/catalog.json. Фото (необязательно): img/pros/<nick>.jpg
Запуск: python3 admin/pros_page.py (идемпотентно).
"""
import json, os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0, os.path.join(ROOT, "admin"))
from price_pages import RC, imgurl, WEARS, e, money, wiki_url, HOME, SITE, quote, csmoney, head, header, FOOT, LANG_JS, navmore  # noqa
from group_pages import RAR  # noqa

RATE = {"ru": 90, "en": 1}
URL = {"ru": "/skiny-pro-igrokov/", "en": "/en/cs2-pro-player-skins/"}
ROLE = {"ru": {"awp": "Снайпер", "rifler": "Райфлер"}, "en": {"awp": "AWPer", "rifler": "Rifler"}}
WEARF = {"ru": {"FN": "Прямо с завода", "MW": "Немного поношенное", "FT": "После полевых", "WW": "Поношенное", "BS": "Закалённое в боях"},
         "en": {"FN": "Factory New", "MW": "Minimal Wear", "FT": "Field-Tested", "WW": "Well-Worn", "BS": "Battle-Scarred"}}
CAT = {"ru": {"knife": "Нож", "gloves": "Перчатки"}, "en": {"knife": "Knife", "gloves": "Gloves"}}
TEAMC = {"Team Spirit": "#e9e9e9", "Team Vitality": "#f5d90a", "Falcons": "#22c55e", "BC.Game": "#f6a31b", "FaZe Clan": "#ef3b2d",
         "Aurora": "#a874ff", "100 Thieves": "#ff3048", "Free Agent": "#8b8b95"}
slug = lambda n: n.lower()

CSS = """
.pz{max-width:1220px;margin:0 auto;padding:22px 24px 70px;color:var(--ink)}
.pz .crumbs{font-size:.86rem;color:var(--dim);margin-bottom:14px}.pz .crumbs a{color:var(--soft)}
.pz h1{font:600 clamp(2rem,4.4vw,3rem)/1.05 var(--hud);margin:0 0 12px;letter-spacing:.02em;text-transform:uppercase}
.pz .lead{max-width:860px;color:var(--soft);font-size:1.02rem;line-height:1.6;margin:0 0 22px}
.pz h2{position:relative;font:600 1.6rem/1.1 var(--hud);letter-spacing:.03em;text-transform:uppercase;margin:46px 0 18px;padding-top:14px}
.pz h2::before{content:"";position:absolute;left:0;top:0;width:44px;height:3px;background:var(--pick)}
.pz p{color:var(--soft);line-height:1.65;max-width:900px}
.pz .faq h3{font:600 1.05rem var(--hud);text-transform:uppercase;letter-spacing:.03em;margin:20px 0 6px;color:var(--ink)}.pz .faq p{margin:0}
.pz-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 20px}
.pz-chips button{padding:9px 14px;border:1px solid var(--line2);background:rgba(255,255,255,.03);color:var(--soft);font:500 .82rem/1 var(--hud);letter-spacing:.1em;text-transform:uppercase;cursor:pointer;clip-path:polygon(6px 0,100% 0,100% calc(100% - 6px),calc(100% - 6px) 100%,0 100%,0 6px)}
.pz-chips button:hover{color:var(--ink);border-color:rgba(255,255,255,.4)}
.pz-chips button.on{color:#fff;border-color:var(--pick);background:color-mix(in srgb,var(--pick) 22%,transparent)}
.pz-grid,.pz-more{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.pc{position:relative;display:flex;flex-direction:column;background:var(--panel2);border:1px solid var(--line);color:var(--ink);text-decoration:none;overflow:hidden;transition:transform .2s,border-color .2s;clip-path:polygon(12px 0,100% 0,100% calc(100% - 12px),calc(100% - 12px) 100%,0 100%,0 12px)}
.pc:hover{transform:translateY(-3px);border-color:var(--line2)}
.pc[hidden]{display:none}
.ph{position:relative;aspect-ratio:4/5;overflow:hidden;background:radial-gradient(60% 50% at 50% 42%,color-mix(in srgb,var(--tc) 26%,transparent),transparent 72%),radial-gradient(rgba(255,255,255,.07) 1px,transparent 1.5px) 0 0/8px 8px}
.ph>img.pf{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.ph .mono{position:absolute;left:0;right:0;top:0;height:62%;display:grid;place-items:center;font:700 8rem/1 var(--hud);color:color-mix(in srgb,var(--tc) 85%,#fff);text-transform:uppercase;text-shadow:0 0 50px color-mix(in srgb,var(--tc) 40%,transparent)}
.ph .tm{position:absolute;left:12px;top:10px;font:500 .72rem/1 var(--hud);letter-spacing:.14em;text-transform:uppercase;color:var(--soft)}
.ph .kn{position:absolute;left:10%;bottom:6%;width:80%;height:32%;object-fit:contain;filter:drop-shadow(0 14px 16px rgba(0,0,0,.7))}
.pc .rb,.li .rb{height:4px;background:linear-gradient(90deg,var(--tc,var(--rc)),color-mix(in srgb,var(--tc,var(--rc)) 35%,transparent))}
.pc .bd{display:flex;flex-direction:column;gap:6px;padding:12px 14px 14px}
.pc .nm{display:flex;align-items:baseline;justify-content:space-between;gap:8px}
.pc .nm b{font:600 1.35rem/1.05 var(--hud);letter-spacing:.02em;text-transform:uppercase}
.pc .nm small{font:500 .72rem/1 var(--hud);letter-spacing:.14em;color:var(--dim)}
.pc .mt{font:500 .72rem/1.3 var(--hud);letter-spacing:.12em;text-transform:uppercase;color:var(--soft)}
.pc .pr{display:flex;align-items:baseline;justify-content:space-between;margin-top:4px;color:var(--soft);font-size:.8rem}
.pc .pr em{font:700 1.08rem var(--hud);font-style:normal;color:#ffd36a}
.pc .go{margin-top:8px;display:flex;align-items:center;justify-content:center;gap:8px;height:38px;background:var(--pick);color:#fff;font:600 .8rem/1 var(--hud);letter-spacing:.1em;text-transform:uppercase;clip-path:polygon(8px 0,100% 0,100% calc(100% - 8px),calc(100% - 8px) 100%,0 100%,0 8px)}
.pz-hero{display:grid;grid-template-columns:minmax(0,400px) 1fr;gap:34px;align-items:stretch;margin:6px 0 8px}
.pz-hero .ph{aspect-ratio:auto;min-height:420px;border:1px solid var(--line);clip-path:polygon(14px 0,100% 0,100% calc(100% - 14px),calc(100% - 14px) 100%,0 100%,0 14px)}
.pz-hero .ph .mono{font-size:13rem}
.pz-hero .inf{background:var(--panel);border:1px solid var(--line);padding:26px 28px;clip-path:polygon(14px 0,100% 0,100% calc(100% - 14px),calc(100% - 14px) 100%,0 100%,0 14px)}
.pz-hero .meta{font:500 .78rem/1 var(--hud);letter-spacing:.16em;text-transform:uppercase;color:var(--soft)}
.pz-hero .meta b{color:var(--tc);font-weight:500}
.pz-hero h1{font-size:clamp(2.8rem,6vw,4.4rem);margin:10px 0 4px}
.pz-hero .rb{width:70px;height:4px;background:var(--tc);margin:6px 0 18px}
.pz-hero .sm{color:var(--ink);line-height:1.55;margin:0 0 10px;max-width:none}
.pz-hero .ds{max-width:none;margin:0 0 16px}
.pz-kv{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:0 0 18px}
.pz-kv div{background:rgba(255,255,255,.04);border:1px solid var(--line);padding:10px 12px}
.pz-kv small{display:block;font:500 .7rem/1 var(--hud);letter-spacing:.14em;text-transform:uppercase;color:var(--soft);margin-bottom:6px}
.pz-kv b{font:600 1.15rem/1.1 var(--hud)}.pz-kv b.y{color:#ffd36a}
.pz-btns{display:flex;flex-wrap:wrap;gap:8px}
.pz-btns a{display:inline-flex;align-items:center;gap:10px;height:44px;padding:0 20px;background:var(--pick);color:#fff;border:1px solid rgba(255,255,255,.18);font:600 .9rem/1 var(--hud);letter-spacing:.1em;text-transform:uppercase;text-decoration:none;clip-path:polygon(8px 0,100% 0,100% calc(100% - 8px),calc(100% - 8px) 100%,0 100%,0 8px)}
.pz-btns a.gh{background:rgba(255,255,255,.06);color:var(--ink)}
.pz-upd{margin-top:14px;font:500 .72rem/1 var(--hud);letter-spacing:.12em;text-transform:uppercase;color:var(--dim)}.pz-upd i{display:inline-block;width:7px;height:7px;border-radius:50%;background:#6fe3a3;margin-right:7px;vertical-align:1px}
.lo{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.li{position:relative;display:flex;flex-direction:column;background:var(--panel2);border:1px solid var(--line);overflow:hidden;transition:border-color .2s}
.li:hover{border-color:var(--line2)}
.li .sl{position:absolute;top:9px;left:12px;z-index:1;font:500 .72rem/1 var(--hud);letter-spacing:.14em;text-transform:uppercase;color:var(--soft)}
.li .pc2{position:absolute;top:8px;right:10px;z-index:1;font:600 .95rem/1 var(--hud);color:#ffd36a}
.li .pic{aspect-ratio:5/4;display:grid;place-items:center;background:radial-gradient(60% 50% at 50% 60%,color-mix(in srgb,var(--rc) 30%,transparent),transparent 72%),radial-gradient(rgba(255,255,255,.07) 1px,transparent 1.5px) 0 0/8px 8px}
.li .pic img{width:78%;max-height:72%;object-fit:contain;filter:drop-shadow(0 12px 14px rgba(0,0,0,.6));transition:transform .2s}
.li:hover .pic img{transform:scale(1.05)}
.li .cap{display:flex;flex-direction:column;gap:4px;padding:12px 14px 10px;flex:1}
.li .cap small{font-size:.8rem;color:var(--soft)}
.li .cap a,.li .cap span.n{font:600 1.15rem/1.1 var(--hud);letter-spacing:.02em;text-transform:uppercase;color:var(--ink);text-decoration:none;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.li .cap a:hover{color:#fff}
.li .meta{display:flex;justify-content:space-between;gap:8px;font-size:.78rem;color:var(--dim)}.li .meta b{font-weight:500;color:color-mix(in srgb,var(--rc) 75%,#fff)}
.li .buy{margin:0 14px 14px;display:flex;align-items:center;gap:10px;height:44px;padding:0 12px;color:#fff;text-decoration:none;background:linear-gradient(90deg,rgba(255,21,154,.28),rgba(255,21,154,.08) 55%,#16161d);border:2px solid #ff159a;box-shadow:0 6px 20px rgba(255,21,154,.25);clip-path:polygon(0 0,100% 0,100% calc(100% - 10px),calc(100% - 10px) 100%,0 100%)}
.li .buy img{width:26px;height:26px;border-radius:6px;flex:none}
.li .buy span{display:flex;flex-direction:column;line-height:1}.li .buy small{font:500 .62rem/1 var(--hud);letter-spacing:.14em;text-transform:uppercase;opacity:.85}.li .buy b{font:600 .95rem/1.1 var(--hud);letter-spacing:.04em}
.li .buy em{margin-left:auto;font-style:normal;font:600 .9rem/1 var(--hud);white-space:nowrap}
.pz-cta{display:inline-flex;align-items:center;margin-top:16px;height:46px;padding:0 22px;background:var(--pick);color:#fff;font:600 .9rem/1 var(--hud);letter-spacing:.1em;text-transform:uppercase;text-decoration:none;clip-path:polygon(8px 0,100% 0,100% calc(100% - 8px),calc(100% - 8px) 100%,0 100%,0 8px)}
@media(max-width:1000px){.pz-grid,.lo,.pz-more{grid-template-columns:repeat(3,minmax(0,1fr))}.pz-hero{grid-template-columns:1fr;gap:12px}.pz-hero .ph{min-height:0;aspect-ratio:16/10}}
@media(max-width:700px){.pz{padding:14px 14px 50px}.pz-grid,.lo,.pz-more{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.ph .mono{font-size:5rem}.pc .bd{padding:10px 10px 10px}.pc .nm b{font-size:1.1rem}.pc .mt{font-size:.62rem}.pc .go{font-size:.68rem;height:34px}
.pz-hero .ph .mono{font-size:8rem}.pz-hero .inf{padding:18px 16px}.pz-hero h1{font-size:2.6rem}.pz-kv{grid-template-columns:1fr 1fr}.pz-btns a{width:100%;justify-content:center}
.li .pc2{font-size:.8rem}.li .cap{padding:10px 10px 8px}.li .cap a,.li .cap span.n{font-size:.95rem;white-space:normal}.li .meta{flex-direction:column;gap:2px}.li .buy{margin:0 10px 10px;height:40px;padding:0 8px;gap:6px}.li .buy img{width:20px;height:20px}.li .buy b{font-size:.8rem}.li .buy em{display:none}}
"""

JS = """<script>(()=>{const c=document.querySelector(".pz-chips");if(!c)return;c.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;
c.querySelectorAll("button").forEach(x=>x.classList.toggle("on",x===b));const f=b.dataset.f;document.querySelectorAll(".pz-grid .pc").forEach(p=>p.hidden=!!f&&p.dataset.r!==f)})})()</script>"""


def photo(p):
    for ext in ("jpg", "webp", "png"):
        if os.path.exists(os.path.join(ROOT, "img/pros", f"{slug(p['n'])}.{ext}")):
            return f"/img/pros/{slug(p['n'])}.{ext}"
    return None


def resolve(p, N):
    return [(N[n.replace("|", " | ")], w) for n, w in p["i"] if n.replace("|", " | ") in N]


def price(x, w): return x["p"][WEARS.index(w)] or min([v for v in x["p"] if v] or [0])
def total(items): return sum(price(x, w) for x, w in items)
def purl(lang, p): return URL[lang] + slug(p["n"]) + "/"
def tc(p): return TEAMC.get(p["t"], "#9aa0aa")


def setlink(lang, items):
    q, seen = [], set()
    for x, _ in items:
        k = x["c"] if x["c"] in ("knife", "gloves") else x["w"]
        if k in seen: continue
        seen.add(k); q.append(("★ " if x["c"] in ("knife", "gloves") else "") + x["w"] + "|" + x["s"])
    return HOME[lang] + "?set=" + quote(";".join(q), safe="|;")


def tile(p, items, big=False):
    ph = photo(p); kn = next((x for x, _ in items if x["c"] == "knife"), None)
    if ph:
        inner = f'<img class="pf" src="{ph}" alt="{e(p["n"])}" loading="lazy">'
    else:
        inner = (f'<span class="mono">{e(p["n"][0])}</span><span class="tm">{e(p["t"])}</span>'
                 + (f'<img class="kn" src="{e(imgurl(kn["i"]))}" alt="{e(kn["n"])}" loading="lazy">' if kn else ""))
    return f'<div class="ph">{inner}</div>'


def card(lang, p, items):
    rn = ROLE[lang][p["r"]]; go = "Смотреть инвентарь" if lang == "ru" else "View inventory"; lab = "Сет" if lang == "ru" else "Loadout"
    return (f'<a class="pc" href="{purl(lang, p)}" data-r="{p["r"]}" style="--tc:{tc(p)}">{tile(p, items)}<div class="rb"></div>'
            f'<div class="bd"><div class="nm"><b>{e(p["n"])}</b><small>{p["c"]}</small></div>'
            f'<div class="mt">{e(p["t"])} · {e(rn)}</div>'
            f'<div class="pr"><span>{lab}</span><em>{e(money(lang, total(items) * RATE[lang]))}</em></div><span class="go">{go} →</span></div></a>')


def litem(lang, x, w):
    n = x["n"]; v = price(x, w); r = min(x.get("r", 0), 7)
    cat = CAT[lang].get(x["c"], x["w"])
    star = "★ " if x["c"] in ("knife", "gloves") else ""
    wu = wiki_url(lang, n)
    nm = f'<a href="{wu}" title="{e(x["s"])}">{e(x["s"])}</a>' if wu else f'<span class="n">{e(x["s"])}</span>'
    kick = "Купить на" if lang == "ru" else "Buy on"
    pv = e(money(lang, v * RATE[lang]))
    return (f'<div class="li" style="--rc:{RC[r]}"><span class="sl">{e(cat)}</span><span class="pc2">{pv}</span>'
            f'<div class="pic"><img src="{e(imgurl(x["i"]))}" alt="{e(n)}" loading="lazy"></div><div class="rb"></div>'
            f'<div class="cap"><small>{e(star + x["w"])}</small>{nm}<div class="meta"><b>{e(RAR[lang][r])}</b><span>{e(WEARF[lang][w])}</span></div></div>'
            f'<a class="buy" href="{e(csmoney.url(n, w))}" {csmoney.REL}><img src="/img/csmoney.png" alt=""><span><small>{kick}</small><b>CS.MONEY</b></span><em>{pv} ↗</em></a></div>')


def write(lang, url, title, desc, crumbs, main, faq, names):
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]},
          {"@context": "https://schema.org", "@type": "ItemList", "name": title, "numberOfItems": len(names), "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n} for i, n in enumerate(names[:30])]}]
    alt = URL["en" if lang == "ru" else "ru"] + url[len(URL[lang]):]
    hl = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{u}">' for l, u in (("ru", url if lang == "ru" else alt), ("en", url if lang == "en" else alt)))
    h = head(lang, title, desc, SITE + url, hl, ld).replace("</head>", f"<style>{CSS}</style></head>")
    nav = " › ".join(f'<a href="{u}">{e(n)}</a>' for n, u in crumbs[:-1]) + f" › {e(crumbs[-1][0])}"
    fq = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in faq)
    page = h + f"""
<body>
{header(lang, {l: (url if l == lang else HOME[l]) for l in HOME})}
<main class="pz">
<nav class="crumbs">{nav}</nav>
{main}
<h2>{"Вопросы и ответы" if lang == "ru" else "FAQ"}</h2>
<div class="faq">{fq}</div>
</main>
<footer><p>{e(FOOT[lang])}</p></footer>
{JS}
</body>
</html>
"""
    page = page.replace("</body>", LANG_JS + "</body>", 1)
    out = os.path.join(ROOT, url.strip("/"), "index.html"); os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(navmore.fix(page))
    return url


def player_page(lang, p, items, others):
    n = p["n"]; m = lambda v: money(lang, v * RATE[lang]); tot = total(items)
    d = datetime.date.fromisoformat(p["u"]); ds = d.strftime("%d.%m.%Y") if lang == "ru" else d.isoformat()
    kn = [x for x, _ in items if x["c"] == "knife"]; gl = [x for x, _ in items if x["c"] == "gloves"]
    gn = lambda c: next((x["s"] for x, _ in items if x["w"] == c), None)
    rn = p["rn"] if lang == "ru" else p["en"]; role = ROLE[lang][p["r"]]
    main_items = [f'{x["w"]} | {x["s"]}' for x in kn + gl] + [f'{w} | {gn(w)}' for w in ("AWP", "AK-47", "M4A1-S", "M4A4") if gn(w)]
    lo = '<div class="lo">' + "".join(litem(lang, x, w) for x, w in items) + "</div>"
    more = '<div class="pz-more">' + "".join(card(lang, q, qi) for q, qi in others) + "</div>"
    if lang == "ru":
        sm = f'<b>Сет {e(n)} в CS2:</b> {e(", ".join(main_items))}. Весь сет по текущим ценам — примерно {e(m(tot))}.'
        ds_ = f'{e(n)} ({e(rn)}) — {e(role.lower())} {e(p["t"])}. Ниже все его скины с ценами в том качестве, в котором он играет. Нажми «Собрать сет», чтобы открыть такой же сет в конструкторе и заменить дорогие скины на похожие, но дешевле.'
        btns = (f'<div class="pz-btns"><a href="{setlink(lang, items)}">Собрать сет как у {e(n)}</a>'
                f'<a class="gh" href="{URL[lang]}">Все про-игроки</a></div>')
        pill = f'<div class="pz-upd"><i></i>Инвентарь проверен {ds}</div>'
        kv = ("Команда", "Роль", "Весь сет")
        title = f"Скины {n} в CS2: нож, перчатки, AK-47, AWP — инвентарь {n} ({p['t']}) — Skinset"
        desc = f"Какими скинами играет {n} ({rn}, {p['t']}): {', '.join(main_items[:4])}. Цена всего сета ≈ {m(tot)}."
        h_lo, h_more = "Инвентарь", "Другие про-игроки"
        faq = [(f"Какой нож у {n}?", ", ".join(f'{x["w"]} {x["s"]}' for x in kn) + "."),
               (f"Какие перчатки у {n}?", ", ".join(f'{x["w"]} {x["s"]}' for x in gl) + "."),
               (f"Сколько стоит инвентарь {n}?", f"Нож, перчатки и основное оружие — примерно {m(tot)} по текущим ценам."),
               (f"Можно собрать сет как у {n} дешевле?", "Да: открой сет в конструкторе Skinset, оставь любимые скины и задай бюджет — остальное подберётся под цвета.")]
        crumbs = [("Главная", "/"), ("Скины про-игроков", URL[lang]), (n, purl(lang, p))]
    else:
        sm = f'<b>{e(n)}\'s CS2 loadout:</b> {e(", ".join(main_items))}. Whole set at current prices — about {e(m(tot))}.'
        ds_ = f'{e(n)} ({e(rn)}) plays as {e(role)} for {e(p["t"])}. Below are all of his skins, priced in the wear he uses. Hit “Build” to open the same set in the builder and swap pricey skins for cheaper look-alikes.'
        btns = (f'<div class="pz-btns"><a href="{setlink(lang, items)}">Build {e(n)}\'s set</a>'
                f'<a class="gh" href="{URL[lang]}">All pro players</a></div>')
        pill = f'<div class="pz-upd"><i></i>Inventory verified {ds}</div>'
        kv = ("Team", "Role", "Loadout")
        title = f"{n} CS2 skins: knife, gloves, AK-47, AWP — {n}'s inventory ({p['t']}) — Skinset"
        desc = f"The skins {n} ({rn}, {p['t']}) uses: {', '.join(main_items[:4])}. Whole loadout ≈ {m(tot)}."
        h_lo, h_more = "Loadout", "More pro players"
        faq = [(f"What knife does {n} use?", ", ".join(f'{x["w"]} {x["s"]}' for x in kn) + "."),
               (f"What gloves does {n} use?", ", ".join(f'{x["w"]} {x["s"]}' for x in gl) + "."),
               (f"How much is {n}'s inventory worth?", f"The knife, gloves and main weapons cost about {m(tot)} at current prices."),
               (f"Can I build {n}'s loadout cheaper?", "Yes: open it in the Skinset builder, keep your favourite skins and set a budget — the rest is matched by color.")]
        crumbs = [("Home", "/en/"), ("Pro player skins", URL[lang]), (n, purl(lang, p))]
    meta = f'<b>{e(p["t"])}</b> · {e(role)} · {p["c"]}'
    kvh = (f'<div class="pz-kv"><div><small>{kv[0]}</small><b>{e(p["t"])}</b></div><div><small>{kv[1]}</small><b>{e(role)}</b></div>'
           f'<div><small>{kv[2]}</small><b class="y">{e(m(tot))}</b></div></div>')
    main = (f'<section class="pz-hero" style="--tc:{tc(p)}">{tile(p, items, True)}<div class="inf"><div class="meta">{meta}</div><h1>{e(n)}</h1><div class="rb"></div>'
            f'<p class="sm">{sm}</p><p class="ds">{ds_}</p>{kvh}{btns}{pill}</div></section>'
            f'<h2>{h_lo}</h2>{lo}<h2>{h_more}</h2>{more}')
    return write(lang, purl(lang, p), title, desc, crumbs, main, faq, [x["n"] for x, _ in items])


def main():
    cat = json.load(open(os.path.join(ROOT, "data/catalog.json")))
    N = {x["n"]: x for x in cat}
    P = json.load(open(os.path.join(ROOT, "data/pro-loadouts.json")))["players"]
    R = [(p, resolve(p, N)) for p in P]
    made = []
    for lang in ("ru", "en"):
        m = lambda v: money(lang, v * RATE[lang])
        for i, (p, items) in enumerate(R):
            made.append(player_page(lang, p, items, [R[(i + k) % len(R)] for k in range(1, 5)]))
        names = [p["n"] for p, _ in R]; top = max(R, key=lambda z: total(z[1]))
        grid = '<div class="pz-grid">' + "".join(card(lang, p, it) for p, it in R) + "</div>"
        if lang == "ru":
            chips = '<div class="pz-chips"><button class="on" data-f="">Все</button><button data-f="awp">Снайперы</button><button data-f="rifler">Райфлеры</button></div>'
            h1 = "Скины про-игроков CS2"
            lead = f"Инвентари {len(R)} топовых игроков CS2: нож, перчатки, AK-47, M4, AWP и пистолеты с ценами. Самый дорогой сет сейчас у {top[0]['n']} — около {m(total(top[1]))}. Выбери игрока, чтобы посмотреть его скины и собрать такой же сет."
            extra = ('<h2>Как собрать сет как у про-игрока дешевле</h2><p>Открой инвентарь игрока и нажми «Собрать сет». В конструкторе закрепи скины, которые нравятся больше всего, и задай бюджет — Skinset подберёт остальное в той же цветовой гамме.</p>'
                     '<a class="pz-cta" href="/">Собрать свой сет →</a>')
            title = "Скины про-игроков CS2: какие скины у donk, ZywOo, m0NESY, s1mple, NiKo — Skinset"
            desc = f"Какими скинами играют про-игроки CS2: {', '.join(names[:7])} и другие. Нож, перчатки, AK-47, M4, AWP, цена каждого сета и кнопка «собрать такой же»."
            faq = [("Какие скины у про-игроков CS2?", "Чаще всего — ножи Doppler (Ruby, Sapphire, Black Pearl) и Gamma Doppler, перчатки Crimson Kimono и Hedge Maze, на AK-47 — Case Hardened, Bloodsport и Wild Lotus."),
                   ("У кого самый дорогой инвентарь?", f"Среди игроков на странице — у {top[0]['n']}: около {m(total(top[1]))} только за основной сет."),
                   ("Можно ли собрать такой же сет дешевле?", "Да: открой сет игрока в конструкторе Skinset, оставь любимые скины и задай бюджет.")]
            crumbs = [("Главная", "/"), ("Скины про-игроков", URL[lang])]
        else:
            chips = '<div class="pz-chips"><button class="on" data-f="">All</button><button data-f="awp">AWPers</button><button data-f="rifler">Riflers</button></div>'
            h1 = "CS2 pro player skins"
            lead = f"Inventories of {len(R)} top CS2 players: knife, gloves, AK-47, M4, AWP and pistols with prices. The most expensive loadout right now belongs to {top[0]['n']}, about {m(total(top[1]))}. Pick a player to see their skins and build the same set."
            extra = ('<h2>How to get a pro loadout for less</h2><p>Open a player\'s inventory and hit “Build”. In the builder, lock the skins you like most and set a budget — Skinset fills the rest in the same palette.</p>'
                     '<a class="pz-cta" href="/en/">Build your own loadout →</a>')
            title = "CS2 pro player skins: donk, ZywOo, m0NESY, s1mple, NiKo inventories — Skinset"
            desc = f"What skins CS2 pros use: {', '.join(names[:7])} and more. Knife, gloves, AK-47, M4, AWP, loadout prices and one-click 'build the same set'."
            faq = [("What skins do CS2 pros use?", "Mostly Doppler knives (Ruby, Sapphire, Black Pearl) and Gamma Doppler, Crimson Kimono and Hedge Maze gloves, and AK-47 Case Hardened, Bloodsport and Wild Lotus."),
                   ("Who has the most expensive inventory?", f"Among the players here, {top[0]['n']}: about {m(total(top[1]))} for the main loadout alone."),
                   ("Can I build the same loadout cheaper?", "Yes: open the player's set in the Skinset builder, keep your favourite skins and set a budget.")]
            crumbs = [("Home", "/en/"), ("Pro player skins", URL[lang])]
        main = f'<h1>{e(h1)}</h1><p class="lead">{e(lead)}</p>{chips}{grid}{extra}'
        made.append(write(lang, URL[lang], title, desc, crumbs, main, faq, names))
    sm = os.path.join(ROOT, "sitemap.xml"); x = open(sm, encoding="utf-8").read(); d = datetime.date.today().isoformat()
    add = "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{d}</lastmod></url>\n" for p in made if f"<loc>{SITE}{p}</loc>" not in x)
    open(sm, "w", encoding="utf-8").write(x.replace("</urlset>", add + "</urlset>"))
    print(len(made), "pages")


if __name__ == "__main__":
    main()
