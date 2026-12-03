# -*- coding: utf-8 -*-
"""Страница «Скины про-игроков CS2» (RU + EN).
Данные: data/pro-loadouts.json (источник — открытые профили prosettings.net, дата у каждого игрока),
цены и картинки: data/catalog.json. Запуск: python3 admin/pros_page.py (идемпотентно).
"""
import json, os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0, os.path.join(ROOT, "admin"))
from price_pages import RC, imgurl, WEARS, WEARN, e, money, wiki_url, HOME, SITE, quote, csmoney  # noqa
from group_pages import build  # noqa

RATE = {"ru": 90, "en": 1}
URL = {"ru": "/skiny-pro-igrokov/", "en": "/en/cs2-pro-player-skins/"}
KN = ("Knife", "Bayonet", "Karambit", "Daggers")
CSS = """.pro-nav{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 22px}.pro-nav a{padding:8px 13px;border:1px solid var(--line2,rgba(255,255,255,.18));color:var(--ink,#fff);text-decoration:none;font:600 .82rem/1 var(--hud)}.pro-nav a:hover{border-color:#ff159a;color:#ff5cb8}
.pro{margin:0 0 34px;padding:18px 18px 20px;border:1px solid var(--line2,rgba(255,255,255,.14));background:linear-gradient(170deg,rgba(255,255,255,.045),rgba(255,255,255,.01));scroll-margin-top:90px}
.pro-h{display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px;margin-bottom:14px}.pro-h h2{margin:0;font:700 1.7rem/1 var(--hud);letter-spacing:.02em}
.pro-h .tm{color:var(--soft);font-size:.92rem}.pro-h .sum{margin-left:auto;text-align:right}.pro-h .sum small{display:block;color:var(--dim,#8a8578);font-size:.72rem;letter-spacing:.08em;text-transform:uppercase}.pro-h .sum b{font:700 1.3rem var(--hud);color:#ffd36a}
.pro-f{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;margin-top:14px}.pro-f .src{color:var(--dim,#8a8578);font-size:.8rem}.pro-f .src a{color:#66c0f4}
.pro-go{display:inline-flex;align-items:center;padding:12px 20px;background:linear-gradient(90deg,#e8402a,#ff6a3d);color:#fff;font:700 .85rem/1 var(--hud);letter-spacing:.08em;text-transform:uppercase;text-decoration:none}
.pp-c .wr{color:var(--soft);font-size:.75rem}
@media(max-width:600px){.pro{padding:14px 12px}.pro-h h2{font-size:1.4rem}.pro-h .sum{margin-left:0;text-align:left;width:100%}.pro-go{width:100%;justify-content:center}}"""


def item(lang, x, w):
    n = x["n"]; wi = WEARS.index(w); v = x["p"][wi] or min([p for p in x["p"] if p] or [0])
    wu = wiki_url(lang, n)
    inner = (f'<div class="im"><img src="{e(imgurl(x["i"]))}" alt="{e(n)}" loading="lazy" width="160" height="96"></div>'
             f'<span class="w">{e(x["w"])}</span><b>{e(x["s"])}</b>'
             f'<div class="pr"><span class="wr" title="{e(WEARN[lang].get(w, ""))}">{w}</span><em>{e(money(lang, v * RATE[lang])) if v else "—"}</em></div>')
    lk = f'<a class="pp-l" href="{wu}">{inner}</a>' if wu else f'<div class="pp-l">{inner}</div>'
    btn = f'<div class="pp-btn"><a class="b-csm" href="{e(csmoney.url(n, w if x["c"] != "gloves" or True else None))}" {csmoney.REL}>{e(csmoney.LABEL[lang])}</a></div>'
    return f'<div class="pp-c" style="--rc:{RC[min(x.get("r", 0), 7)]}">{lk}{btn}</div>', v


def player(lang, p, N):
    cards, total, setq, seen = [], 0, [], set()
    for name, w in p["i"]:
        x = N.get(name.replace("|", " | "))
        if not x: continue
        h, v = item(lang, x, w); cards.append(h); total += v or 0
        slot = x["c"] if x["c"] in ("knife", "gloves") else x["w"]
        if slot not in seen:
            seen.add(slot); setq.append(("★ " if x["c"] in ("knife", "gloves") else "") + x["w"] + "|" + x["s"])
    d = datetime.date.fromisoformat(p["u"])
    ds = d.strftime("%d.%m.%Y") if lang == "ru" else d.strftime("%b %d, %Y")
    href = HOME[lang] + "?set=" + quote(";".join(setq), safe="|;★ ").replace(" ", "%20")
    tot = money(lang, total * RATE[lang])
    if lang == "ru":
        head = f'<div class="pro-h"><h2>{e(p["n"])}</h2><span class="tm">{e(p["t"])}</span><div class="sum"><small>Весь сет примерно</small><b>{e(tot)}</b></div></div>'
        foot = f'<div class="pro-f"><a class="pro-go" href="{href}">Собрать сет как у {e(p["n"])} →</a><span class="src">Данные на {ds} · <a href="{e(p["src"])}" target="_blank" rel="noopener nofollow">источник</a></span></div>'
    else:
        head = f'<div class="pro-h"><h2>{e(p["n"])}</h2><span class="tm">{e(p["t"])}</span><div class="sum"><small>Whole loadout approx.</small><b>{e(tot)}</b></div></div>'
        foot = f'<div class="pro-f"><a class="pro-go" href="{href}">Build {e(p["n"])}\'s loadout →</a><span class="src">As of {ds} · <a href="{e(p["src"])}" target="_blank" rel="noopener nofollow">source</a></span></div>'
    return f'<section class="pro" id="{e(p["n"].lower())}">{head}<div class="pp-grid">{"".join(cards)}</div>{foot}</section>', total


def main():
    cat = json.load(open(os.path.join(ROOT, "data/catalog.json")))
    N = {x["n"]: x for x in cat}
    P = json.load(open(os.path.join(ROOT, "data/pro-loadouts.json")))["players"]
    made = []
    for lang in ("ru", "en"):
        secs = [player(lang, p, N) for p in P]
        names = [p["n"] for p in P]
        tops = sorted(zip(names, [t for _, t in secs]), key=lambda z: -z[1])
        m = lambda v: money(lang, v * RATE[lang])
        # самые частые предметы
        cnt = {}
        for p in P:
            for n, _ in p["i"]: cnt[n] = cnt.get(n, 0) + 1
        pop = [n.replace("|", " | ") for n, c in sorted(cnt.items(), key=lambda z: -z[1]) if c >= 3][:5]
        nav = '<div class="pro-nav">' + "".join(f'<a href="#{e(n.lower())}">{e(n)}</a>' for n in names) + "</div>"
        body = nav + "".join(s for s, _ in secs)
        if lang == "ru":
            title = "Скины про-игроков CS2: какие скины у donk, ZywOo, m0NESY, s1mple, NiKo — Skinset"
            desc = f"Какими скинами играют про-игроки CS2: нож, перчатки, AK-47, M4, AWP и пистолеты у {', '.join(names[:6])} и других. Цены сетов и кнопка «собрать такой же»."
            h1 = "Скины про-игроков CS2"
            lead = (f"С какими скинами играют {len(P)} известных игроков CS2: нож, перчатки, AK-47, M4A4 и M4A1-S, AWP, Desert Eagle, USP-S и Glock-18. "
                    f"У каждого показана цена всего сета по текущему рынку и дата, на которую актуален инвентарь. Самый дорогой сет сейчас у {tops[0][0]} — около {m(tops[0][1])}. "
                    "Нажми «Собрать сет», чтобы открыть такой же сет в конструкторе и заменить дорогие скины на похожие по цвету, но дешевле.")
            body += (f'<h2>Какие скины чаще всего у про-игроков</h2><p>Чаще всего повторяются: {e(", ".join(pop))}. Ножи почти у всех — Doppler (Ruby, Sapphire, Black Pearl) или Gamma Doppler (Emerald), перчатки — Crimson Kimono и Hedge Maze.</p>'
                     '<h2>Как собрать похожий сет дешевле</h2><p>Открой сет игрока в конструкторе, закрепи один-два скина, которые нравятся больше всего, и задай бюджет. Skinset подберёт остальные слоты в той же цветовой гамме. Например, вместо Dragon Lore за тысячи долларов можно взять AWP в похожих цветах в десятки раз дешевле.</p>'
                     '<p><a class="cta" href="/">Собрать свой сет →</a></p>')
            faq = [("Какие скины у donk?", "Karambit Doppler (Black Pearl), перчатки Hedge Maze и Crimson Kimono, AK-47 Case Hardened, M4A4 Eye of Horus, AWP Gungnir, Glock-18 Fully Tuned. Полный список с ценами — выше."),
                   ("Какие скины у s1mple?", "Butterfly Doppler (Ruby), Specialist Gloves Fade, AK-47 Redline, M4A4 Howl, AWP Dragon Lore, USP-S The Traitor."),
                   ("Откуда эти данные?", "Из открытых профилей игроков (prosettings.net), дата обновления указана у каждого. Про-игроки часто меняют скины, поэтому мы периодически обновляем страницу."),
                   ("Можно ли собрать такой же сет дешевле?", "Да: открой сет в конструкторе Skinset, оставь любимые скины и задай бюджет — остальное подберётся под цвета.")]
            crumbs = [("Главная", "/"), ("Скины про-игроков", URL[lang])]
        else:
            title = "CS2 pro player skins: donk, ZywOo, m0NESY, s1mple, NiKo loadouts with prices — Skinset"
            desc = f"What skins CS2 pros use: knife, gloves, AK-47, M4, AWP and pistols of {', '.join(names[:6])} and more. Loadout prices and a one-click 'build the same set'."
            h1 = "CS2 pro player skins"
            lead = (f"The skins {len(P)} well-known CS2 players use: knife, gloves, AK-47, M4A4 and M4A1-S, AWP, Desert Eagle, USP-S and Glock-18. "
                    f"Each loadout shows its current market price and the date the inventory was checked. The most expensive right now belongs to {tops[0][0]}, about {m(tops[0][1])}. "
                    "Hit “Build” to open the same set in the builder and swap pricey items for cheaper ones in the same colors.")
            body += (f'<h2>Most common pro skins</h2><p>Repeated most often: {e(", ".join(pop))}. Nearly every pro runs a Doppler knife (Ruby, Sapphire, Black Pearl) or Gamma Doppler Emerald; Crimson Kimono and Hedge Maze lead the gloves.</p>'
                     '<h2>How to get a similar loadout for less</h2><p>Open a pro\'s loadout in the builder, lock the one or two skins you like most and set a budget. Skinset fills the other slots in the same palette — an AWP in Dragon Lore colors can cost a fraction of the real thing.</p>'
                     '<p><a class="cta" href="/en/">Build your own loadout →</a></p>')
            faq = [("What skins does donk use?", "Karambit Doppler (Black Pearl), Hedge Maze and Crimson Kimono gloves, AK-47 Case Hardened, M4A4 Eye of Horus, AWP Gungnir, Glock-18 Fully Tuned. Full list with prices above."),
                   ("What skins does s1mple use?", "Butterfly Doppler (Ruby), Specialist Gloves Fade, AK-47 Redline, M4A4 Howl, AWP Dragon Lore, USP-S The Traitor."),
                   ("Where does this data come from?", "From the players' public profiles (prosettings.net); each loadout shows its date. Pros change skins often, so we refresh the page periodically."),
                   ("Can I build a similar set cheaper?", "Yes: open the loadout in the Skinset builder, keep your favourite skins and set a budget — the rest is matched by color.")]
            crumbs = [("Home", "/en/"), ("Pro player skins", URL[lang])]
        page_url = build(lang, URL[lang], title, desc, h1, crumbs, lead, body, faq, names)
        f = os.path.join(ROOT, page_url.strip("/"), "index.html")
        h = open(f, encoding="utf-8").read().replace("</head>", f"<style>{CSS}</style></head>", 1)
        open(f, "w", encoding="utf-8").write(h)
        made.append(page_url)
    sm = os.path.join(ROOT, "sitemap.xml"); x = open(sm, encoding="utf-8").read(); d = datetime.date.today().isoformat()
    add = "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{d}</lastmod></url>\n" for p in made if f"<loc>{SITE}{p}</loc>" not in x)
    open(sm, "w", encoding="utf-8").write(x.replace("</urlset>", add + "</urlset>"))
    print(made)


if __name__ == "__main__":
    main()
