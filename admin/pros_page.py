# -*- coding: utf-8 -*-
"""Скины про-игроков CS2 (RU + EN): хаб с карточками игроков + отдельная страница на каждого.
Данные: data/pro-loadouts.json, цены и картинки: data/catalog.json. Запуск: python3 admin/pros_page.py
"""
import json, os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0, os.path.join(ROOT, "admin"))
from price_pages import RC, imgurl, WEARS, WEARN, e, money, wiki_url, HOME, SITE, quote, csmoney  # noqa
from group_pages import build  # noqa

RATE = {"ru": 90, "en": 1}
URL = {"ru": "/skiny-pro-igrokov/", "en": "/en/cs2-pro-player-skins/"}
ROLE = {"ru": {"awp": "Снайпер (AWP)", "rifler": "Райфлер"}, "en": {"awp": "AWPer", "rifler": "Rifler"}}
CN = {"ru": {"RU": "Россия", "FR": "Франция", "BA": "Босния и Герцеговина", "UA": "Украина", "EE": "Эстония", "LT": "Литва", "DK": "Дания", "CA": "Канада", "TR": "Турция", "LV": "Латвия"},
      "en": {"RU": "Russia", "FR": "France", "BA": "Bosnia and Herzegovina", "UA": "Ukraine", "EE": "Estonia", "LT": "Lithuania", "DK": "Denmark", "CA": "Canada", "TR": "Turkey", "LV": "Latvia"}}
flag = lambda c: "".join(chr(0x1F1E6 + ord(ch) - 65) for ch in c)
slug = lambda n: n.lower()

CSS = """.pros{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px;margin:18px 0 30px}
.prc{position:relative;display:flex;flex-direction:column;overflow:hidden;border:1px solid rgba(255,255,255,.12);border-radius:10px;background:#121318;color:#f2efe8;text-decoration:none;transition:transform .15s,border-color .15s}
.prc:hover{transform:translateY(-3px);border-color:rgba(255,255,255,.3)}
.prc .ph{position:relative;height:150px;display:grid;place-items:center;background:radial-gradient(120% 90% at 50% 100%,var(--g1),transparent 70%),linear-gradient(160deg,#1b1c22,#0f1013);overflow:hidden}
.prc .ph b{position:absolute;left:14px;top:8px;font:800 3.2rem/1 var(--hud);letter-spacing:.02em;color:rgba(255,255,255,.06);text-transform:uppercase;white-space:nowrap}
.prc .ph img{position:relative;width:78%;max-height:120px;object-fit:contain;filter:drop-shadow(0 12px 16px rgba(0,0,0,.6))}
.prc .ph .gl{position:absolute;right:8px;bottom:6px;width:74px;height:56px;object-fit:contain;filter:drop-shadow(0 6px 8px rgba(0,0,0,.6))}
.prc .bd{display:flex;flex-direction:column;gap:6px;padding:14px 16px 16px;flex:1}
.prc .nm{display:flex;align-items:baseline;gap:8px}.prc .nm h3{margin:0;font:700 1.45rem/1 var(--hud)}.prc .nm span{font-size:1.05rem}
.prc .rn{color:#8e8a80;font-size:.84rem}
.prc .tg{display:flex;flex-wrap:wrap;gap:6px;margin-top:2px}.prc .tg i{font-style:normal;padding:4px 8px;border-radius:5px;background:rgba(255,255,255,.07);font-size:.76rem;color:#d9d5cc}
.prc .ft{display:flex;flex-direction:column;gap:10px;margin-top:auto;padding-top:12px}
.prc .ft small{display:block;color:#8e8a80;font-size:.68rem;letter-spacing:.08em;text-transform:uppercase}.prc .ft em{font:700 1.05rem var(--hud);font-style:normal;color:#ffd36a}
.prc .go{display:block;text-align:center;padding:11px 12px;border-radius:6px;background:#e8402a;color:#fff;font:700 .74rem/1 var(--hud);letter-spacing:.06em;text-transform:uppercase;white-space:nowrap}
.pro-top{display:flex;flex-wrap:wrap;gap:12px 22px;align-items:center;margin:4px 0 18px}.pro-top .tg{display:flex;flex-wrap:wrap;gap:6px}.pro-top .tg i{font-style:normal;padding:6px 10px;border-radius:6px;background:rgba(255,255,255,.07);font-size:.86rem}
.pro-top .sum small{display:block;color:#8e8a80;font-size:.7rem;letter-spacing:.08em;text-transform:uppercase}.pro-top .sum b{font:700 1.4rem var(--hud);color:#ffd36a}
.pro-go{display:inline-flex;align-items:center;padding:13px 22px;background:linear-gradient(90deg,#e8402a,#ff6a3d);color:#fff;font:700 .86rem/1 var(--hud);letter-spacing:.08em;text-transform:uppercase;text-decoration:none;margin:16px 0 6px}
.pp-c .wr{color:var(--soft);font-size:.75rem}
.pros.mini{grid-template-columns:repeat(auto-fill,minmax(200px,1fr))}.pros.mini .ph{height:110px}.pros.mini .ph img{max-height:86px}.pros.mini .nm h3{font-size:1.15rem}
@media(max-width:600px){.pros{grid-template-columns:1fr 1fr;gap:10px}.prc .ph{height:110px}.prc .ph b{font-size:2rem}.prc .ph .gl{width:48px;height:36px}.prc .bd{padding:10px 10px 12px}.prc .nm h3{font-size:1.1rem}.prc .rn{font-size:.74rem}.prc .tg i{font-size:.68rem;padding:3px 6px}.prc .ft{flex-direction:column;align-items:stretch}.prc .go{text-align:center}.pro-go{width:100%;justify-content:center}}"""


def item(lang, x, w):
    n = x["n"]; v = x["p"][WEARS.index(w)] or min([p for p in x["p"] if p] or [0])
    wu = wiki_url(lang, n)
    inner = (f'<div class="im"><img src="{e(imgurl(x["i"]))}" alt="{e(n)}" loading="lazy" width="160" height="96"></div>'
             f'<span class="w">{e(x["w"])}</span><b>{e(x["s"])}</b>'
             f'<div class="pr"><span class="wr" title="{e(WEARN[lang].get(w, ""))}">{w}</span><em>{e(money(lang, v * RATE[lang])) if v else "—"}</em></div>')
    lk = f'<a class="pp-l" href="{wu}">{inner}</a>' if wu else f'<div class="pp-l">{inner}</div>'
    btn = f'<div class="pp-btn"><a class="b-csm" href="{e(csmoney.url(n, w))}" {csmoney.REL}>{e(csmoney.LABEL[lang])}</a></div>'
    return f'<div class="pp-c" style="--rc:{RC[min(x.get("r", 0), 7)]}">{lk}{btn}</div>', v


def resolve(p, N):
    out = []
    for name, w in p["i"]:
        x = N.get(name.replace("|", " | "))
        if x: out.append((x, w))
    return out


def total(items):
    return sum((x["p"][WEARS.index(w)] or 0) for x, w in items)


def purl(lang, p): return URL[lang] + slug(p["n"]) + "/"


def setlink(lang, items):
    q, seen = [], set()
    for x, _ in items:
        k = x["c"] if x["c"] in ("knife", "gloves") else x["w"]
        if k in seen: continue
        seen.add(k); q.append(("★ " if x["c"] in ("knife", "gloves") else "") + x["w"] + "|" + x["s"])
    return HOME[lang] + "?set=" + quote(";".join(q), safe="|;")


def card(lang, p, items):
    kn = next((x for x, _ in items if x["c"] == "knife"), None)
    gl = next((x for x, _ in items if x["c"] == "gloves"), None)
    g1 = (kn or {}).get("h", ["#444"])[0]
    img = f'<img src="{e(imgurl(kn["i"]))}" alt="{e(kn["n"])}" loading="lazy" width="200" height="120">' if kn else ""
    gimg = f'<img class="gl" src="{e(imgurl(gl["i"]))}" alt="{e(gl["n"])}" loading="lazy" width="74" height="56">' if gl else ""
    rn = p["rn"] if lang == "ru" else p["en"]
    go = "Смотреть инвентарь" if lang == "ru" else "View inventory"
    lab = "Сет" if lang == "ru" else "Loadout"
    return (f'<a class="prc" href="{purl(lang, p)}" style="--g1:{g1}66"><div class="ph"><b>{e(p["n"])}</b>{img}{gimg}</div>'
            f'<div class="bd"><div class="nm"><h3>{e(p["n"])}</h3><span title="{e(CN[lang][p["c"]])}">{flag(p["c"])}</span></div><div class="rn">{e(rn)}</div>'
            f'<div class="tg"><i>{e(p["t"])}</i><i>{e(ROLE[lang][p["r"]])}</i></div>'
            f'<div class="ft"><span><small>{lab}</small><em>{e(money(lang, total(items) * RATE[lang]))}</em></span><span class="go">{go} →</span></div></div></a>')


def write_css(url):
    f = os.path.join(ROOT, url.strip("/"), "index.html")
    h = open(f, encoding="utf-8").read().replace("</head>", f"<style>{CSS}</style></head>", 1)
    open(f, "w", encoding="utf-8").write(h)


def player_page(lang, p, items, others):
    n = p["n"]; m = lambda v: money(lang, v * RATE[lang]); tot = total(items)
    d = datetime.date.fromisoformat(p["u"]); ds = d.strftime("%d.%m.%Y") if lang == "ru" else d.strftime("%b %d, %Y")
    kn = [x for x, _ in items if x["c"] == "knife"]; gl = [x for x, _ in items if x["c"] == "gloves"]
    gn = lambda c: next((f'{x["w"]} | {x["s"]}' for x, _ in items if x["w"] == c), None)
    role = ROLE[lang][p["r"]]; rn = p["rn"] if lang == "ru" else p["en"]
    grid = "".join(item(lang, x, w)[0] for x, w in items)
    tags = f'<div class="tg"><i>{flag(p["c"])} {e(CN[lang][p["c"]])}</i><i>{e(p["t"])}</i><i>{e(role)}</i></div>'
    others_html = '<div class="pros mini">' + "".join(card(lang, q, qi) for q, qi in others) + "</div>"
    if lang == "ru":
        title = f"Скины {n} в CS2: нож, перчатки, AK-47, AWP — инвентарь {n} ({p['t']}) — Skinset"
        desc = f"Какими скинами играет {n} ({rn}, {p['t']}): {', '.join(x['w'] + ' ' + x['s'] for x in (kn + gl))}" + (f", {gn('AK-47')}" if gn("AK-47") else "") + f". Цена всего сета ≈ {m(tot)}."
        h1 = f"Скины {n} в CS2"
        lead = (f"{n} ({rn}) — {role.lower()} {p['t']}. Его нож — {', '.join(x['w'] + ' ' + x['s'] for x in kn)}, перчатки — {', '.join(x['w'] + ' ' + x['s'] for x in gl)}"
                + (f", на AK-47 — {gn('AK-47').split(' | ')[1]}" if gn("AK-47") else "") + (f", на AWP — {gn('AWP').split(' | ')[1]}" if gn("AWP") else "")
                + f". Весь сет по текущим ценам стоит примерно {m(tot)}. Инвентарь актуален на {ds}.")
        body = (f'<div class="pro-top">{tags}<div class="sum"><small>Весь сет примерно</small><b>{e(m(tot))}</b></div></div>'
                f'<div class="pp-grid">{grid}</div><a class="pro-go" href="{setlink(lang, items)}">Собрать сет как у {e(n)} →</a>'
                f'<p>Нажми кнопку — сет {e(n)} откроется в конструкторе. Там можно заменить дорогие скины на похожие по цвету, но дешевле, и задать свой бюджет.</p>'
                f'<h2>Скины других про-игроков</h2>{others_html}<p><a href="{URL[lang]}">← Все про-игроки</a></p>')
        faq = [(f"Какой нож у {n}?", f"{', '.join(x['w'] + ' ' + x['s'] for x in kn)}."),
               (f"Какие перчатки у {n}?", f"{', '.join(x['w'] + ' ' + x['s'] for x in gl)}."),
               (f"Сколько стоит инвентарь {n}?", f"Сет из ножа, перчаток и основного оружия стоит примерно {m(tot)} по текущим ценам."),
               (f"Можно собрать сет как у {n} дешевле?", "Да: открой сет в конструкторе Skinset, оставь любимые скины и задай бюджет — остальное подберётся под цвета.")]
        crumbs = [("Главная", "/"), ("Скины про-игроков", URL[lang]), (n, purl(lang, p))]
    else:
        title = f"{n} CS2 skins: knife, gloves, AK-47, AWP — {n}'s inventory ({p['t']}) — Skinset"
        desc = f"The skins {n} ({rn}, {p['t']}) uses: {', '.join(x['w'] + ' ' + x['s'] for x in (kn + gl))}" + (f", {gn('AK-47')}" if gn("AK-47") else "") + f". Whole loadout ≈ {m(tot)}."
        h1 = f"{n}'s CS2 skins"
        lead = (f"{n} ({rn}) plays as {role} for {p['t']}. Knife: {', '.join(x['w'] + ' ' + x['s'] for x in kn)}; gloves: {', '.join(x['w'] + ' ' + x['s'] for x in gl)}"
                + (f"; AK-47: {gn('AK-47').split(' | ')[1]}" if gn("AK-47") else "") + (f"; AWP: {gn('AWP').split(' | ')[1]}" if gn("AWP") else "")
                + f". The whole loadout costs about {m(tot)} at current prices. Inventory as of {ds}.")
        body = (f'<div class="pro-top">{tags}<div class="sum"><small>Whole loadout approx.</small><b>{e(m(tot))}</b></div></div>'
                f'<div class="pp-grid">{grid}</div><a class="pro-go" href="{setlink(lang, items)}">Build {e(n)}\'s loadout →</a>'
                f'<p>Opens {e(n)}\'s set in the builder, where you can swap pricey skins for cheaper ones in the same colors and set your own budget.</p>'
                f'<h2>Other pro player skins</h2>{others_html}<p><a href="{URL[lang]}">← All pro players</a></p>')
        faq = [(f"What knife does {n} use?", f"{', '.join(x['w'] + ' ' + x['s'] for x in kn)}."),
               (f"What gloves does {n} use?", f"{', '.join(x['w'] + ' ' + x['s'] for x in gl)}."),
               (f"How much is {n}'s inventory worth?", f"The knife, gloves and main weapons cost about {m(tot)} at current prices."),
               (f"Can I build {n}'s loadout cheaper?", "Yes: open it in the Skinset builder, keep your favourite skins and set a budget — the rest is matched by color.")]
        crumbs = [("Home", "/en/"), ("Pro player skins", URL[lang]), (n, purl(lang, p))]
    url = build(lang, purl(lang, p), title, desc, h1, crumbs, lead, body, faq, [x["n"] for x, _ in items])
    write_css(url); return url


def main():
    cat = json.load(open(os.path.join(ROOT, "data/catalog.json")))
    N = {x["n"]: x for x in cat}
    P = json.load(open(os.path.join(ROOT, "data/pro-loadouts.json")))["players"]
    R = [(p, resolve(p, N)) for p in P]
    made = []
    for lang in ("ru", "en"):
        m = lambda v: money(lang, v * RATE[lang])
        for i, (p, items) in enumerate(R):
            others = [R[(i + k) % len(R)] for k in range(1, 5)]
            made.append(player_page(lang, p, items, others))
        names = [p["n"] for p, _ in R]
        top = max(R, key=lambda z: total(z[1]))
        grid = '<div class="pros">' + "".join(card(lang, p, it) for p, it in R) + "</div>"
        if lang == "ru":
            title = "Скины про-игроков CS2: какие скины у donk, ZywOo, m0NESY, s1mple, NiKo — Skinset"
            desc = f"Какими скинами играют про-игроки CS2: {', '.join(names[:7])} и другие. Нож, перчатки, AK-47, M4, AWP, цена каждого сета и кнопка «собрать такой же»."
            lead = (f"Инвентари {len(R)} топовых игроков CS2: нож, перчатки, AK-47, M4A4 и M4A1-S, AWP, Desert Eagle, USP-S и Glock-18. "
                    f"Самый дорогой сет сейчас у {top[0]['n']} — около {m(total(top[1]))}. Выбери игрока, чтобы посмотреть его скины и собрать такой же сет в конструкторе.")
            body = grid + ('<h2>Как собрать сет как у про-игрока дешевле</h2><p>Открой инвентарь игрока и нажми «Собрать сет». В конструкторе закрепи скины, которые нравятся больше всего, и задай бюджет — Skinset подберёт остальное в той же цветовой гамме.</p>'
                           '<p><a class="cta" href="/">Собрать свой сет →</a></p>')
            faq = [("Какие скины у про-игроков CS2?", "Чаще всего — ножи Doppler (Ruby, Sapphire, Black Pearl) и Gamma Doppler, перчатки Crimson Kimono и Hedge Maze, на AK-47 — Case Hardened, Bloodsport и Wild Lotus."),
                   ("У кого самый дорогой инвентарь?", f"Среди игроков на странице — у {top[0]['n']}: около {m(total(top[1]))} только за основной сет."),
                   ("Можно ли собрать такой же сет дешевле?", "Да: открой сет игрока в конструкторе Skinset, оставь любимые скины и задай бюджет.")]
            crumbs = [("Главная", "/"), ("Скины про-игроков", URL[lang])]
            h1 = "Скины про-игроков CS2"
        else:
            title = "CS2 pro player skins: donk, ZywOo, m0NESY, s1mple, NiKo inventories — Skinset"
            desc = f"What skins CS2 pros use: {', '.join(names[:7])} and more. Knife, gloves, AK-47, M4, AWP, loadout prices and one-click 'build the same set'."
            lead = (f"Inventories of {len(R)} top CS2 players: knife, gloves, AK-47, M4A4 and M4A1-S, AWP, Desert Eagle, USP-S and Glock-18. "
                    f"The most expensive loadout right now belongs to {top[0]['n']}, about {m(total(top[1]))}. Pick a player to see their skins and build the same set.")
            body = grid + ('<h2>How to get a pro loadout for less</h2><p>Open a player\'s inventory and hit “Build”. In the builder, lock the skins you like most and set a budget — Skinset fills the rest in the same palette.</p>'
                           '<p><a class="cta" href="/en/">Build your own loadout →</a></p>')
            faq = [("What skins do CS2 pros use?", "Mostly Doppler knives (Ruby, Sapphire, Black Pearl) and Gamma Doppler, Crimson Kimono and Hedge Maze gloves, and AK-47 Case Hardened, Bloodsport and Wild Lotus."),
                   ("Who has the most expensive inventory?", f"Among the players here, {top[0]['n']}: about {m(total(top[1]))} for the main loadout alone."),
                   ("Can I build the same loadout cheaper?", "Yes: open the player's set in the Skinset builder, keep your favourite skins and set a budget.")]
            crumbs = [("Home", "/en/"), ("Pro player skins", URL[lang])]
            h1 = "CS2 pro player skins"
        url = build(lang, URL[lang], title, desc, h1, crumbs, lead, body, faq, names)
        write_css(url); made.append(url)
    sm = os.path.join(ROOT, "sitemap.xml"); x = open(sm, encoding="utf-8").read(); d = datetime.date.today().isoformat()
    add = "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{d}</lastmod></url>\n" for p in made if f"<loc>{SITE}{p}</loc>" not in x)
    open(sm, "w", encoding="utf-8").write(x.replace("</urlset>", add + "</urlset>"))
    print(len(made), "pages")


if __name__ == "__main__":
    main()
