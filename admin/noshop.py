# -*- coding: utf-8 -*-
"""Убирает кнопки покупки DMarket (не работает из России) и ставит заглушку «Здесь может быть ваша площадка».
python3 admin/noshop.py   — идемпотентно, по всем страницам и шаблонам блога.
Чтобы вернуть площадку: поменять SHOP_JS ниже (url/label) и перезапустить.
"""
import glob, os, re, sys, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import csmoney

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGOF = {"ru": "ru", "en": "en", "de": "de", "pt-BR": "pt", "pt": "pt", "tr": "tr", "pl": "pl"}
ABOUT = {"ru": "/o-proekte/", "en": "/en/about/", "de": "/de/ueber-uns/", "pt": "/pt/sobre/", "tr": "/tr/hakkimizda/", "pl": "/pl/o-projekcie/"}
AD = {  # (маленькая подпись, крупно, коротко для карточки, описание для «Площадок»)
    "ru": ("Купить", "Ваша площадка", "Купить · ваша площадка", "Маркетплейсам и брендам: кнопка покупки в каждой карточке скина. Напишите нам."),
    "en": ("Buy", "Your marketplace", "Buy · your marketplace", "For marketplaces and brands: a buy button on every skin card. Get in touch."),
    "de": ("Kaufen", "Ihr Marktplatz", "Kaufen · Ihr Marktplatz", "Für Marktplätze und Marken: ein Kauf-Button auf jeder Skin-Karte. Schreiben Sie uns."),
    "pt": ("Comprar", "Sua loja", "Comprar · sua loja", "Para marketplaces e marcas: botão de compra em cada card de skin. Fale conosco."),
    "tr": ("Satın al", "Pazar yeriniz", "Satın al · pazar yeriniz", "Pazar yerleri ve markalar için: her skin kartında satın alma düğmesi. Bize yazın."),
    "pl": ("Kup", "Twój marketplace", "Kup · Twój marketplace", "Dla marketplace'ów i marek: przycisk zakupu na każdej karcie skina. Napisz do nas."),
}
STEP4 = {"ru": "Сохраняй сет или делись им", "en": "Save the set or share it", "de": "Set speichern oder teilen", "pt": "Salve o set ou compartilhe",
         "tr": "Seti kaydet ya da paylaş", "pl": "Zapisz zestaw lub udostępnij"}
STEP4_OLD = ["Покупай по кнопке DMarket", "Buy via the DMarket button", "Über den DMarket-Button kaufen", "DMarket düğmesinden al"]
WHERE = {  # абзац «где купить» и ответ FAQ
    "ru": "Skinset показывает ориентир по цене для каждого предмета и всего сета — цены обновляются каждые 4 часа. Сам сайт ничего не продаёт и не связан с сайтами кейсов: собери сет здесь, а купить скины можно на любой удобной площадке.",
    "en": "Skinset shows a price guide for every item and the whole set, updated every 4 hours. The site doesn't sell anything and has nothing to do with case sites: build the set here and buy the skins on any marketplace you like.",
    "de": "Skinset zeigt Richtpreise für jedes Item und das ganze Set, alle 4 Stunden aktualisiert. Die Seite verkauft nichts und hat nichts mit Case-Seiten zu tun: Set hier bauen, Skins auf einem Marktplatz deiner Wahl kaufen.",
    "pt": "O Skinset mostra uma referência de preço para cada item e para o set, atualizada a cada 4 horas. O site não vende nada e não tem ligação com sites de caixas: monte o set aqui e compre as skins na loja que preferir.",
    "tr": "Skinset her eşya ve tüm set için 4 saatte bir güncellenen fiyat rehberi gösterir. Site bir şey satmaz, kasa siteleriyle ilgisi yoktur: seti burada kur, skinleri istediğin pazar yerinden al.",
    "pl": "Skinset pokazuje orientacyjne ceny każdego przedmiotu i całego zestawu, aktualizowane co 4 godziny. Strona nic nie sprzedaje i nie ma nic wspólnego ze skrzynkami: złóż zestaw tutaj, a skiny kup na dowolnym rynku.",
}
AD_CSS = """<style id="noshop-css">
@media(min-width:1360px){html body .cbar{flex-wrap:nowrap!important}html body .cbar>.cb-d{flex:0 1 auto!important;min-width:0}html body .cbar .cb-i{padding:0 10px!important;gap:6px!important;letter-spacing:.04em!important;max-width:100%}.cbar .cb-i span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}.cbar .cb-i em,.cbar .cb-i .chev{flex:none}}
@media(min-width:1360px) and (max-width:1700px){html body .cbar .cb-i>svg{display:none!important}}
.grp.wearsel{display:none!important}
@media(max-width:700px){#colors .sw{flex:1 1 0!important;width:auto!important;height:auto!important;aspect-ratio:1/1!important;max-width:none!important;min-width:0}
.hero-art{height:230px!important}.hero-art .ring{width:auto!important;height:92%!important}.hero-art .big{width:min(70%,330px)!important}
.bquick{display:none!important}.budget-row{display:grid!important;grid-template-columns:auto 1fr!important;align-items:center!important;gap:8px!important;padding-bottom:8px!important}.budget-row>*{margin:0!important}.budget-row>:not(#curSel):not(.binput){grid-column:1/-1}.budget-row #curSel{height:40px}.budget-row .binput{height:40px;box-sizing:border-box}
.lo-head .btns{display:grid!important;grid-template-columns:1fr 1fr!important;gap:8px!important}.lo-head .btns>*{width:auto!important;margin:0!important;min-width:0;font-size:.68rem!important;letter-spacing:.05em!important;padding:0 6px!important;white-space:nowrap}
.setsum{padding:8px 12px!important}.setsum b{font-size:1.25rem!important}
.stage .info{padding:12px 14px!important}.info .slotname{font-size:.68rem!important}.info .h1{font-size:1.3rem!important;line-height:1.1!important;margin:4px 0 2px!important}.info .wp{font-size:.8rem!important}.info .bar{display:none!important}
.info .kv{margin-top:8px!important;gap:6px!important}.info .kv>div{padding:6px 10px!important}.info .kv small{font-size:.62rem!important}.info .kv b{font-size:.95rem!important}
.info .wears{margin-top:10px!important}.info .wears>small{font-size:.62rem!important}.wears>div{grid-template-columns:repeat(6,1fr)!important;gap:3px!important}.wears button{padding:5px 1px!important;gap:2px!important;min-width:0}.wears button b{font-size:.68rem!important}.wears button small{font-size:.54rem!important;white-space:nowrap}
.info .buy{margin-top:10px!important}.info .buy a.csm{min-height:40px!important;height:40px!important;padding-top:0!important;padding-bottom:0!important}
.info .acts{flex-wrap:nowrap!important;gap:6px!important;margin-top:8px!important}.info .acts button{height:34px!important;font-size:.64rem!important;letter-spacing:.04em!important;padding:0 4px!important;gap:5px!important;min-width:0}}
.cb a.ad,.cb a.csm{grid-column:1/-1;width:100%;background:linear-gradient(90deg,rgba(255,21,154,.22),#16161d 70%)!important;color:#fff!important;border:1px solid #ff159a!important;font-size:.62rem!important;letter-spacing:.06em;box-shadow:0 4px 14px rgba(255,21,154,.15)}
.buy a.ad,.buy a.csm{background:linear-gradient(90deg,rgba(255,21,154,.28),rgba(255,21,154,.08) 55%,#16161d)!important;color:#fff!important;border:2px solid #ff159a!important;box-shadow:0 0 0 1px rgba(255,21,154,.25),0 8px 26px rgba(255,21,154,.38)!important}
.buy a.ad .tx small,.buy a.csm .tx small{color:rgba(255,255,255,.85)!important;opacity:1}.buy a.ad .tx b,.buy a.csm .tx b{color:#fff!important;font-size:.98rem}
.buy a.ad .ico,.buy a.ad .lg,.buy a.csm .ico,.buy a.csm .lg{background:transparent!important;color:#fff!important;border-color:rgba(255,255,255,.35)!important}
.buy a.ad .arr,.buy a.csm .arr{color:#fff!important;opacity:1}
.cb a.ad:hover,.cb a.csm:hover{background:#24121d!important}.buy a.ad:hover,.buy a.csm:hover{background:linear-gradient(90deg,rgba(255,21,154,.42),rgba(255,21,154,.16) 60%,#1d1420)!important;box-shadow:0 0 0 1px rgba(255,21,154,.4),0 10px 32px rgba(255,21,154,.5)!important}
.sp-price{background:rgba(255,255,255,.05)!important;color:var(--ink,#fff)!important;box-shadow:none!important;border:1px solid rgba(255,255,255,.14);cursor:default}
.sp-ad{display:flex;justify-content:space-between;align-items:center;margin-top:8px;padding:12px 14px;background:#16161d;border:1px solid #ff159a;color:#fff;font:700 .82rem/1 var(--hud,sans-serif);letter-spacing:.08em;text-transform:uppercase;text-decoration:none;box-shadow:0 8px 22px rgba(255,21,154,.3)}
.sp-ad img{width:20px;height:20px;border-radius:4px;margin-right:8px;vertical-align:-5px}
.sp-ad small{font:500 .7rem/1 var(--hud,sans-serif);opacity:.85;margin-right:6px}
.sp-ad:hover{filter:brightness(1.12)}
.hero-art .refl{display:none!important}
.post-skin{position:relative}.post-skin .pf-csm{display:block;align-self:stretch;width:100%;box-sizing:border-box;margin-top:6px;padding:7px 8px;text-align:center;font:700 .74rem/1 var(--hud,sans-serif);letter-spacing:.08em;color:#fff!important;text-decoration:none;background:linear-gradient(90deg,rgba(255,21,154,.25),#16161d);border:1px solid #ff159a}
.post-skin .pf-csm:hover{background:rgba(255,21,154,.4)}
.seo-gal{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:12px 0 18px}.seo-gal .sg{display:flex;flex-direction:column;gap:3px;padding:10px;border:1px solid var(--line,#2a2a33);background:rgba(255,255,255,.03);color:inherit;text-decoration:none}.seo-gal .sg:hover{border-color:#ff159a}.seo-gal img{width:100%;height:auto;aspect-ratio:4/3;object-fit:contain}.seo-gal b{font-size:.86rem}.seo-gal small{opacity:.7;font-size:.74rem}@media(max-width:700px){.seo-gal{grid-template-columns:repeat(2,minmax(0,1fr))}}
body[data-route="feed"] .fs{display:flex!important;flex-direction:column;justify-content:flex-start;align-items:stretch}
body[data-route]:not([data-route="home"]) footer{padding-bottom:28px!important}
body[data-route="shops"] h2{margin-top:28px!important}
@media(max-width:700px){html body .cbar>.cb-d.open>.cb-m{display:none!important}}
#cbBack{position:fixed;inset:0;z-index:1999;background:transparent}#cbBack[hidden]{display:none}#cbSheet .cbs-h{position:sticky;top:-6px;display:flex;align-items:center;justify-content:space-between;margin:-6px -6px 4px;padding:10px 12px;background:#1b1b24;border-bottom:1px solid rgba(255,255,255,.1);z-index:1}#cbSheet .cbs-h b{font:700 .95rem/1 var(--head,inherit);letter-spacing:.06em;text-transform:uppercase;color:#fff}#cbSheet .cbs-h .cbs-x{width:auto;min-height:36px;padding:8px 16px;background:#c8102e;color:#fff;font-weight:700;text-transform:uppercase;letter-spacing:.06em}#cbSheet{position:fixed;z-index:2000;overflow-y:auto;padding:6px;background:#14141b;border:1px solid rgba(255,255,255,.14);box-shadow:0 -12px 40px rgba(0,0,0,.75)}#cbSheet[hidden]{display:none}#cbSheet button{display:flex;align-items:center;gap:12px;width:100%;min-height:46px;padding:10px 12px;background:transparent;border:0;color:var(--soft,#bbb);font:500 1rem/1 var(--body,inherit);text-align:left}#cbSheet button[aria-pressed="true"]{color:#fff}#cbSheet .ck{width:18px;height:18px;border:1.5px solid rgba(255,255,255,.3);flex:none;position:relative}#cbSheet button[aria-pressed="true"] .ck{background:var(--pick,#c4161c);border-color:var(--pick,#c4161c)}#cbSheet button[aria-pressed="true"] .ck::after{content:"";position:absolute;left:5px;top:1px;width:5px;height:10px;border-right:2px solid #fff;border-bottom:2px solid #fff;transform:rotate(45deg)}
.ctrl .grp:has(> #c2),.ctrl .grp:has(> #use2),#c2,#use2{display:none!important}
.lp-a{color:inherit!important;text-decoration:underline dotted #ff159a!important;text-underline-offset:3px;white-space:nowrap}.lp-a:hover{color:#ff5cb8!important}
.post-buy{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}.post-buy a{display:flex;align-items:center;gap:10px;padding:10px 14px;background:linear-gradient(90deg,rgba(255,21,154,.24),#16161d 70%);border:1px solid #ff159a;color:#fff!important;text-decoration:none;box-shadow:0 6px 18px rgba(255,21,154,.22);font:500 .82rem/1.1 var(--hud,sans-serif)}
.post-buy a span{opacity:.8;text-transform:uppercase;letter-spacing:.06em;font-size:.7rem}.post-buy a b{font-weight:700}.post-buy a:hover{background:rgba(255,21,154,.38)}
#feedCount{display:none!important}
</style>"""


CSM = {  # (кнопка, маленькая подпись, описание для «Площадок»)
    "ru": ("Купить на CS.MONEY", "Купить на", "Маркетплейс скинов CS2: покупка, обмен и моментальная продажа скинов."),
    "en": ("Buy on CS.MONEY", "Buy on", "CS2 skin marketplace: buy, trade and instantly sell skins."),
    "de": ("Bei CS.MONEY kaufen", "Kaufen bei", "CS2-Skin-Marktplatz: Skins kaufen, tauschen und sofort verkaufen."),
    "pt": ("Comprar na CS.MONEY", "Comprar na", "Marketplace de skins de CS2: compre, troque e venda skins na hora."),
    "tr": ("CS.MONEY'de satın al", "Satın al", "CS2 skin pazarı: skin al, takas et ve anında sat."),
    "pl": ("Kup na CS.MONEY", "Kup na", "Marketplace skinów CS2: kupuj, wymieniaj i sprzedawaj skiny od ręki."),
}
CSM_SEARCH = "https://cs.money/market/buy/?search="


def shops_js(lang):
    lb, k, ab = CSM[lang]
    return ('const SHOPS = [ { id:"csm", label:' + repr(lb) + ', kick:' + repr(k) + ', long:"CS.MONEY", mark:"CS", about:' + repr(ab)
            + ', url:(q,s) => { const n=s?(s.weapon.replace("★ ","")+" | "+s.skin.replace(/\\s*\\(.*\\)/,"")+(s.wearShown?" ("+WEAR_FULL[s.wearShown]+")":"")):""; '
            + 'return n?"' + CSM_SEARCH + '"+encodeURIComponent(n)+"&' + csmoney.UTM + '":"' + csmoney.MARKET + '"; } } ];')


FONT_RE = re.compile(r'(?<!<noscript>)<link href="(https://fonts\.googleapis\.com/css2\?[^"]+)" rel="stylesheet">')
STEAM_IMG = "https://community.akamai.steamstatic.com/economy/image/"


def perf(s):
    """Скорость: шрифты не блокируют отрисовку, картинки скинов в нужном размере, локальная база картинок."""
    s = FONT_RE.sub(lambda m: f'<link rel="preload" as="style" href="{m.group(1)}" onload="this.onload=null;this.rel=\'stylesheet\'"><noscript><link href="{m.group(1)}" rel="stylesheet"></noscript>', s)
    # превью скинов (ленивые картинки) — 360px вместо 512px
    s = re.sub(r'(<img\b[^>]*?src="' + re.escape(STEAM_IMG) + r'[A-Za-z0-9_-]+)("[^>]*\bloading="lazy")', r'\1/360fx270f\2', s)
    # конструктор: своя компактная база картинок вместо 4,7 МБ с GitHub
    s = s.replace('const IMG_SRC="https://raw.githubusercontent.com/ByMykel/CSGO-API/main/public/api/en/skins.json";', 'const IMG_SRC="/data/skin-img.json";')
    s = s.replace('try{const r=await fetch(IMG_SRC);if(!r.ok)throw 0;const list=await r.json();',
                  'try{const r=await fetch(IMG_SRC);if(!r.ok)throw 0;const list=(await r.json()).map(a=>Array.isArray(a)?{name:a[0],image:"' + STEAM_IMG + '"+a[1]+"/360fx270f",phase:a[2]}:a);')
    s = s.replace('fetch("/data/skins-extra.json",{cache:"no-store"})', 'fetch("/data/skins-extra.json")')
    # картинки скинов идут со Steam CDN — соединение заранее
    s = s.replace('<link rel="preconnect" href="https://community.akamai.steamstatic.com" crossorigin>', '<link rel="preconnect" href="https://community.akamai.steamstatic.com">')
    if "steamstatic.com/economy/image" in s and 'rel="preconnect" href="https://community.akamai.steamstatic.com"' not in s and "</head>" in s:
        s = s.replace("</head>", '<link rel="preconnect" href="https://community.akamai.steamstatic.com"><link rel="dns-prefetch" href="https://community.akamai.steamstatic.com">\n</head>', 1)
    return s


HOMES = {"https://skin-set.com/": "ru", "https://skin-set.com/en/": "en", "https://skin-set.com/de/": "de", "https://skin-set.com/pt/": "pt", "https://skin-set.com/tr/": "tr", "https://skin-set.com/pl/": "pl"}
HOME_TITLE = {"ru": ("Skinset — подбор скинов CS2 по цвету:", "Skinset CS2 — подбор скинов по цвету:"),
              "en": ("Skinset — CS2 skins by color:", "Skinset CS2 — skins by color:"),
              "de": ("Skinset — CS2-Skins nach Farbe:", "Skinset CS2 — Skins nach Farbe:"),
              "pt": ("Skinset — skins de CS2 por cor:", "Skinset CS2 — skins por cor:"),
              "tr": ("Skinset — renge göre CS2 skinleri:", "Skinset CS2 — renge göre skinler:"),
              "pl": ("Skinset — skiny CS2 według koloru:", "Skinset CS2 — skiny według koloru:")}


def brand(s):
    """Бренд для Google: «Skinset CS2» (по слову «skinset» в выдаче — косметологическая клиника)."""
    m = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    lang = HOMES.get(m.group(1)) if m else None
    if not lang: return s
    a, b = HOME_TITLE[lang]
    s = s.replace("<title>" + a, "<title>" + b).replace('content="' + a, 'content="' + b)
    s = s.replace('og:site_name" content="Skinset"', 'og:site_name" content="Skinset CS2"')
    if 'id="ld-site"' not in s:
        url = m.group(1)
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebSite", "@id": "https://skin-set.com/#website", "url": url, "name": "Skinset CS2",
             "alternateName": ["Skinset", "Skin Set CS2", "skin-set.com"], "inLanguage": lang,
             "publisher": {"@id": "https://skin-set.com/#org"}},
            {"@type": "Organization", "@id": "https://skin-set.com/#org", "name": "Skinset CS2", "alternateName": "skin-set.com",
             "url": "https://skin-set.com/", "logo": "https://skin-set.com/img/apple-touch-icon.png"}]}
        import json as _j
        s = s.replace("</head>", '<script type="application/ld+json" id="ld-site">' + _j.dumps(ld, ensure_ascii=False) + "</script></head>", 1)
    return s



GATE_TXT = {
    "ru": ("Нравится? Продолжим со Steam", "Вход бесплатный и занимает пару секунд. Бонус — соберём сет из твоих скинов.", "Позже"),
    "en": ("Enjoying it? Continue with Steam", "It's free and takes a couple of seconds. Bonus — we'll build a set from your skins.", "Maybe later"),
    "de": ("Gefällt's dir? Weiter mit Steam", "Kostenlos und in ein paar Sekunden erledigt. Bonus — ein Set aus deinen Skins.", "Später"),
    "pt": ("Curtindo? Continue com a Steam", "É grátis e leva poucos segundos. Bônus — um set com as suas skins.", "Depois"),
    "tr": ("Beğendin mi? Steam ile devam et", "Ücretsiz ve birkaç saniye sürer. Bonus — skinlerinle set kurarız.", "Sonra"),
    "pl": ("Podoba się? Kontynuuj ze Steam", "Za darmo i zajmuje kilka sekund. Bonus — zestaw z twoich skinów.", "Później"),
}
GATE_CSS = """<style id="stm-gate2">
.stm-gate{background:rgba(5,6,10,.72)!important;backdrop-filter:blur(6px)}
.stm-gbox{width:min(380px,100%)!important;border:1px solid rgba(232,64,42,.35)!important;border-top:1px solid rgba(232,64,42,.35)!important;border-radius:18px!important;padding:30px 26px 18px!important;
 background:radial-gradient(420px 200px at 50% -40px,rgba(232,64,42,.22),transparent 70%),#111318!important;box-shadow:0 30px 80px rgba(0,0,0,.6)!important;animation:stmIn .28s ease}
.stm-gi{width:68px;height:68px;margin:0 auto;border-radius:50%;display:grid;place-items:center;background:rgba(232,64,42,.12);box-shadow:0 0 0 8px rgba(232,64,42,.05)}
.stm-gi svg{width:38px!important;height:38px!important;color:#ff6a3d!important}
.stm-gbox h3{margin:16px 0 8px!important;font-size:1.3rem!important;text-transform:none!important;letter-spacing:.01em!important}
.stm-gbox p{margin:0 0 20px!important;font-size:.92rem!important;line-height:1.5!important}
.stm-gin{height:50px!important;border-radius:12px!important;font-size:.9rem!important;background:linear-gradient(180deg,#ff6a3d,#e8402a)!important;box-shadow:0 8px 24px rgba(232,64,42,.35)!important}
.stm-glater{margin-top:8px!important;font-size:.78rem!important}
.stm-gx{top:10px!important;right:12px!important}
@keyframes stmIn{from{opacity:0;transform:translateY(12px) scale(.97)}to{opacity:1;transform:none}}
</style>"""


GATE_LIMIT = "Infinity"  # вернуть обязательный вход: поставить, например, "5"


def gate(s):
    """окно входа в конструкторе: после 5 смен цвета/скинов, короче и дружелюбнее"""
    if not re.search(r"const LIM=(?:\d+|Infinity);let GC=", s): return s
    # GATE_LIMIT: сколько смен цвета/скинов без входа; "Infinity" — вход не требуется (сейчас выключено)
    s = re.sub(r"/\* без входа: [^*]*\*/", "/* без входа: лимит смен цвета и скинов = GATE_LIMIT, дальше предложение войти */", s, count=1)
    s = re.sub(r"const LIM=(?:\d+|Infinity);let GC=", "const LIM=" + GATE_LIMIT + ";let GC=", s, count=1)
    for lg, (t, p, l) in GATE_TXT.items():
        s = re.sub(lg + r':\{gateT:"[^"]*",gateP:"[^"]*",later:"[^"]*"', lambda m: lg + ':{gateT:' + json.dumps(t, ensure_ascii=False) + ',gateP:' + json.dumps(p, ensure_ascii=False) + ',later:' + json.dumps(l, ensure_ascii=False), s, count=1)
    if 'id="stm-gate2"' in s: s = re.sub(r'<style id="stm-gate2">.*?</style>', lambda m: GATE_CSS, s, count=1, flags=re.S)
    elif "</head>" in s: s = s.replace("</head>", GATE_CSS + "</head>", 1)
    return s

HW_ON = True  # хэллоуин: само выключается после HW_END; убрать совсем — поставить False
HW_END = "2026-11-08T00:00:00+02:00"
HW = ('<div id="hw-root" aria-hidden="true"></div><style id="hw-css">'
      'html.hw .hud{box-shadow:inset 0 -2px 0 #ff7a18,0 6px 30px rgba(255,122,24,.18)}'
      'html.hw .logo .hw-pk{width:22px;height:22px;margin-left:2px;filter:drop-shadow(0 0 8px rgba(255,120,20,.7));animation:hwB 3s ease-in-out infinite}'
      '#hw-root{position:fixed;inset:0;pointer-events:none;z-index:60;overflow:hidden}'
      '#hw-root .bat{position:absolute;left:-90px;width:64px;height:32px;opacity:.9;animation:hwF linear infinite}'
      '#hw-root .bat svg{width:100%;height:100%;overflow:visible;animation:hwBo .9s ease-in-out infinite alternate}#hw-root .bat .wl,#hw-root .bat .wr{transform-box:view-box;animation:hwL .22s ease-in-out infinite alternate}#hw-root .bat .wl{transform-origin:60px 28px}#hw-root .bat .wr{transform-origin:60px 28px;animation-name:hwR}'
      ''
      '@keyframes hwF{0%{transform:translate(0,0)}25%{transform:translate(28vw,-30px)}50%{transform:translate(55vw,20px)}75%{transform:translate(80vw,-25px)}100%{transform:translate(calc(100vw + 160px),10px)}}'
      '@keyframes hwL{from{transform:rotate(-8deg)}to{transform:rotate(28deg) scaleX(.85)}}@keyframes hwR{from{transform:rotate(8deg)}to{transform:rotate(-28deg) scaleX(.85)}}@keyframes hwBo{to{transform:translateY(6px)}}@keyframes hwB{0%,100%{transform:none}50%{transform:translateY(-2px) rotate(-6deg)}}'
      '@media(max-width:700px){#hw-root .bat{width:46px;height:23px}}'
      '@media(prefers-reduced-motion:reduce){#hw-root .bat{display:none}html.hw .logo .hw-pk{animation:none}}'
      '</style><script>(function(){try{if(Date.now()>Date.parse("' + "{END}" + '"))return;'
      'document.documentElement.classList.add("hw");var r=document.getElementById("hw-root");'
      'var bat=\'<svg viewBox="0 0 120 60"><g fill="#0d0608" stroke="rgba(255,140,40,.55)" stroke-width="1"><path class="wl" d="M60 26C50 14 34 8 16 6 8 6 2 10 0 16c6 0 10 4 10 10 6-4 14-2 16 6 6-6 16-4 18 4 4-6 10-6 16-2z"/><path class="wr" d="M60 26C70 14 86 8 104 6c8 0 14 4 16 10-6 0-10 4-10 10-6-4-14-2-16 6-6-6-16-4-18 4-4-6-10-6-16-2z"/><ellipse cx="60" cy="30" rx="6" ry="10"/><circle cx="60" cy="19" r="5"/><path d="M56 17l-1.5-8 4.5 6zM64 17l1.5-8-4.5 6z"/></g><circle cx="58" cy="19" r=".9" fill="#ffb347"/><circle cx="62" cy="19" r=".9" fill="#ffb347"/></svg>\';'
      'var h="";[[12,26,0],[22,34,9],[8,30,17],[30,40,24]].forEach(function(b){h+=\'<div class="bat" style="top:\'+b[0]+\'vh;animation-duration:\'+b[1]+\'s;animation-delay:\'+b[2]+\'s">\'+bat+"</div>"});'
      ''
      'r.innerHTML=h;var l=document.querySelector(".hud .logo");if(l&&!l.querySelector(".hw-pk"))l.insertAdjacentHTML("beforeend",\'<svg class="hw-pk" viewBox="0 0 64 60"><path d="M30 8c0-4 3-7 6-7l1 3c-2 1-3 3-3 5z" fill="#3c6b1f"/><ellipse cx="20" cy="36" rx="16" ry="21" fill="#e8650f"/><ellipse cx="44" cy="36" rx="16" ry="21" fill="#e8650f"/><ellipse cx="32" cy="36" rx="15" ry="23" fill="#ff7f1a"/><path d="M20 30l6 5h-8zM44 30l-6 5h8zM18 44c6 6 22 6 28 0l-4 1-2 3-3-3-3 3-3-3-3 3-3-3-3 3-2-3z" fill="#ffd36a"/></svg>\')'
      '}catch(e){}})()</script>').replace("{END}", HW_END)


def halloween(s):
    s = re.sub(r'<div id="hw-root".*?</script>', "", s, flags=re.S)
    if HW_ON and 'class="hud"' in s and "</body>" in s:
        i = s.rfind("</body>"); s = s[:i] + HW + s[i:]
    return s


SHOPS_LEAD = {"на две площадки": "на CS.MONEY", "lead to two marketplaces": "lead to CS.MONEY",
              "führen zu zwei Marktplätzen": "führen zu CS.MONEY", "levam a duas lojas": "levam à CS.MONEY",
              "iki pazar yerine götürür": "CS.MONEY'ye götürür", "prowadzą na dwa rynki": "prowadzą na CS.MONEY"}


BQ_OLD = 'q.addEventListener("click",()=>{clearTimeout(bT);applyBudget(q.dataset.v===""?null:+q.dataset.v,true)})'
BQ_NEW = 'q.addEventListener("click",()=>{clearTimeout(bT);if(q.getAttribute("aria-pressed")==="true"&&typeof reroll==="function"){reroll();return}applyBudget(q.dataset.v===""?null:+q.dataset.v,true)})'


def shopsfix(s):
    s = s.replace(BQ_OLD, BQ_NEW)  # повторный клик по выбранному бюджету — перемешать сет
    """страница «Где покупать»: убрать устаревшую таблицу DMarket / Lis-Skins"""
    s = re.sub(r'<div class="tablewrap"><table class="cmp">.*?</table></div>\s*', "", s, flags=re.S)
    for a, b in SHOPS_LEAD.items(): s = s.replace(a, b)
    return s


CLK_JS = ('<script id="clk-js">(function(){var W="https://auth.skin-set.com";'
  'document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href]");if(!a||!/cs\\.money/.test(a.href)||/3d\\.cs\\.money/.test(a.href))return;'
  'var p=location.pathname,s=a.closest(".buy")?"builder":a.closest(".cb")?"card":a.closest(".sp-ad")?"blog-popup":a.closest(".post-body,.post-cta")?"blog":'
  '/\\/(skiny|skins|skinler|skiny)\\//.test(p)?"wiki":/igra-chto-dorozhe|higher-or-lower/.test(p)?"game":/rynok|market|mercado|pazar|rynek/.test(p)?"market":'
  '/\\/blog\\//.test(p)?"blog":/(nozh|perchatki|inventar|knife|gloves|loadout)/.test(p)?"budget":p==="/"||/^\\/(en|de|pt|tr|pl)\\/$/.test(p)?"builder":"pages";'
  'var n="";try{n=(new URL(a.href).searchParams.get("search")||"").slice(0,80)}catch(x){}'
  'var u=W+"/c?s="+encodeURIComponent(s)+"&n="+encodeURIComponent(n);try{if(!(navigator.sendBeacon&&navigator.sendBeacon(u)))fetch(u,{mode:"no-cors",keepalive:true})}catch(x){}},true)})()</script>')


T3D_JS = ('<style id="t3d-css">.t3d{display:inline-flex;align-items:center;justify-content:center;gap:7px;text-decoration:none!important;font:600 .74rem/1 var(--hud,sans-serif);letter-spacing:.08em;text-transform:uppercase;color:#fff!important;'
  'background:#16161d;border:1px solid #4f7bff;box-shadow:0 10px 26px rgba(79,123,255,.15);clip-path:polygon(10px 0,100% 0,100% calc(100% - 10px),calc(100% - 10px) 100%,0 100%,0 10px);cursor:pointer}'
  '.t3d:hover{background:#1b1f33}.t3d svg{width:18px;height:18px;flex:none;color:#7d9bff}'
  '#t3dBtn.t3d{background:rgba(80,110,255,.08)!important;border:1px solid #6d8bff!important;color:#fff!important;box-shadow:inset 0 0 0 1px rgba(122,60,255,.35),0 0 14px rgba(90,110,255,.18)}#t3dBtn.t3d svg{color:#8fa6ff}#t3dBtn.t3d:hover{background:rgba(80,110,255,.2)!important;filter:none}#t3dBtn[hidden]{display:none!important}.btns .t3d{font:600 16px/16px Oswald,"Arial Narrow",Impact,sans-serif;letter-spacing:1.6px;padding:0 26px;height:52px;gap:10px}'
  '.pp-btn .t3d{min-height:32px}.post-skin .t3d{display:flex;align-self:stretch;justify-self:stretch;width:100%;box-sizing:border-box;margin-top:0;padding:7px 8px;min-height:0;font-size:.74rem;box-shadow:none}</style>'
  '<script id="t3d-js">(function(){var M=null,P=null,L=(document.documentElement.lang||"ru").slice(0,2),'
  'TX={ru:"Смотреть в 3D",en:"View in 3D",de:"In 3D ansehen",pt:"Ver em 3D",tr:"3D görüntüle",pl:"Zobacz w 3D"}[L]||"View in 3D",'
  'IC=\'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2l9 5v10l-9 5-9-5V7z"/><path d="M12 22V12M21 7l-9 5-9-5"/></svg>\';'
  'function load(){return P||(P=fetch("/data/3d-ids.json").then(function(r){return r.json()}).then(function(j){M=j;return j}).catch(function(){M={}}))}'
  'function idFor(n){if(!M||!n)return null;n=n.replace(/^★\\s*/,"").replace(/\\s*\\((Factory New|Minimal Wear|Field-Tested|Well-Worn|Battle-Scarred)\\)$/,"");if(M[n])return M[n];'
  'for(var k in M){if(k.indexOf(n+" (")===0)return M[k]}return null}'
  'function nameOf(a){if(a.closest(".buy")&&typeof current==="function"&&typeof state!=="undefined"){try{var c=current(state.sel);if(c)return c.s.weapon+" | "+c.s.skin}catch(e){}}var im=a.closest(".pp-c,.post-skin");im=im&&im.querySelector("img[alt]");if(im&&/ \\| /.test(im.alt))return im.alt;if(a.closest(".btns")){var h=document.querySelector(".wk h1,main h1");if(h&&/ \\| /.test(h.textContent))return h.textContent.trim()}'
  'try{return new URL(a.href).searchParams.get("search")||""}catch(e){return""}}'
  'function open3d(e){var u=this.href;var w=Math.min(1280,screen.availWidth-40),h=Math.min(820,screen.availHeight-60);'
  'var x=window.open(u,"skinset3d","width="+w+",height="+h+",left="+Math.max(0,(screen.availWidth-w)/2)+",top="+Math.max(0,(screen.availHeight-h)/2));if(x){e.preventDefault();try{x.focus()}catch(z){}}'
  '}'
  'function sync(){if(!M)return;document.querySelectorAll(".btns > a.btn.csm, .pp-btn > a.b-csm, .post-skin > a.pf-csm").forEach(function(a){'
  'var id=idFor(nameOf(a)),b=a.parentNode.querySelector(":scope > a.t3d");if(!id){if(b)b.remove();return}var u="https://3d.cs.money/i/"+id+"/";'
  'if(!b){b=document.createElement("a");b.className="t3d";b.target="_blank";b.rel="noopener";b.innerHTML=IC+"<span>"+TX+"</span>";b.addEventListener("click",open3d);a.insertAdjacentElement("afterend",b)}'
  'if(b.href!==u)b.href=u});'
  'var sb=document.getElementById("shotBtn");if(sb&&typeof current==="function"&&typeof state!=="undefined"){var c=null;try{c=current(state.sel)}catch(e){}'
  'var id=c?idFor(c.s.weapon+" | "+c.s.skin):null,bb=document.getElementById("t3dBtn");'
  'if(!bb){bb=document.createElement("a");bb.id="t3dBtn";bb.className="hudbtn t3d";bb.target="_blank";bb.rel="noopener";bb.style.marginRight="8px";bb.innerHTML=IC+"<span>"+TX+"</span>";bb.addEventListener("click",open3d);var cs=getComputedStyle(sb);["font","letterSpacing","textTransform","padding","height","gap"].forEach(function(p){bb.style[p]=cs[p]});sb.parentNode.insertBefore(bb,sb)}'
  'if(id){var u2="https://3d.cs.money/i/"+id+"/";if(bb.href!==u2)bb.href=u2;bb.hidden=false;bb.title=c.s.weapon+" | "+c.s.skin}else bb.hidden=true}}'
  'function go(){if(!document.querySelector("#shotBtn, .btns > a.btn.csm, .pp-btn > a.b-csm, .post-skin > a.pf-csm"))return;load().then(function(){sync();'
  'var t=0;new MutationObserver(function(){clearTimeout(t);t=setTimeout(sync,120)}).observe(document.body,{childList:true,subtree:true})})}'
  'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go()})()</script>')


def threed(s):
    s = re.sub(r'<style id="t3d-css">.*?</style>\s*<script id="t3d-js">.*?</script>', "", s, flags=re.S)
    if "</body>" in s and ("cs.money" in s):
        i = s.rfind("</body>"); s = s[:i] + T3D_JS + s[i:]
    return s


MAPBG = ('<style id="mapbg-css">#scene .mapbg{position:absolute;inset:-12px;background:#0b0d14 center/cover no-repeat;filter:blur(3px) brightness(.5) saturate(1.05);transform:scale(1.03);opacity:0;transition:opacity .5s}'
  '#scene .mapbg.on{opacity:1}#scene.has-map .pan,#scene.has-map .dust,html.has-map .hero-art .glow{display:none}#mapBtn b{color:#ffd36a;font-weight:600;margin-left:4px}</style>'
  '<script id="mapbg-js">(function(){var s=document.getElementById("scene");if(!s)return;'
  'var M=["ancient"],N={dust2:"Dust 2",mirage:"Mirage",mirage2:"Mirage 2",ancient:"Ancient",cache:"Cache",cache2:"Cache 2",train:"Train",vertigo:"Vertigo"},'
  'L=(document.documentElement.lang||"ru").slice(0,2),TL={ru:"Карта",en:"Map",de:"Karte",pt:"Mapa",tr:"Harita",pl:"Mapa"}[L]||"Map",k,d=document.createElement("div");d.className="mapbg";s.insertBefore(d,s.firstChild);'
  'function get(st,key){try{return st.getItem(key)}catch(e){return null}}function put(st,key,v){try{st.setItem(key,v)}catch(e){}}'
  'k=get(localStorage,"ss_map_fix")||get(sessionStorage,"ss_map");if(M.indexOf(k)<0){k=M[Math.floor(Math.random()*M.length)];put(sessionStorage,"ss_map",k)}'
  'function show(key){var u="/img/bg/"+key+(Math.max(innerWidth,innerHeight)<1100?"-m":"")+".jpg",i=new Image();d.classList.remove("on");'
  'i.onload=function(){d.style.backgroundImage="url("+u+")";s.classList.add("has-map");document.documentElement.classList.add("has-map");d.classList.add("on")};i.src=u;var b=document.getElementById("mapBtn");if(b)b.querySelector("b").textContent=N[key]}'
  'show(k);function btn(){var sb=document.getElementById("shotBtn");if(M.length<2||!sb||document.getElementById("mapBtn"))return;var b=document.createElement("button");b.type="button";b.id="mapBtn";b.className="hudbtn ghost";b.style.marginRight="8px";'
  'b.title=TL;b.innerHTML=\'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/></svg>\'+TL+":<b>"+N[k]+"</b>";'
  'b.addEventListener("click",function(){k=M[(M.indexOf(k)+1)%M.length];put(localStorage,"ss_map_fix",k);put(sessionStorage,"ss_map",k);show(k)});sb.parentNode.insertBefore(b,sb)}'
  'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",btn);else btn();setTimeout(btn,1500)})()</script>')

def mapbg(s):
    s = re.sub(r'<style id="mapbg-css">.*?</style>\s*<script id="mapbg-js">.*?</script>', "", s, flags=re.S)
    if 'id="scene"' in s and "</body>" in s:
        i = s.rfind("</body>"); s = s[:i] + MAPBG + s[i:]
    return s


CBS_JS = ('<script id="cbs-js">(function(){var g=document.getElementById("pkGroups");if(!g)return;var mq=matchMedia("(max-width:700px)"),bk=document.createElement("div"),sh=document.createElement("div");bk.id="cbBack";bk.hidden=true;sh.id="cbSheet";sh.hidden=true;document.body.appendChild(bk);document.body.appendChild(sh);'
  'function close(){var o=g.querySelector(".cb-d.open [data-cat]");if(o)o.click()}'
  'function place(){var c=g.querySelector(".cb-d.open .cb-i");if(!c||sh.hidden)return;var r=c.getBoundingClientRect(),W=innerWidth,H=innerHeight,w=Math.min(Math.max(r.width,230),W-16),l=Math.min(Math.max(r.left,8),W-w-8),dk=document.querySelector(".dock,.hud-dock,#dock"),db=dk?dk.getBoundingClientRect().top:H-90,dn=db-r.bottom-10,up=r.top-70,st=sh.style;st.left=l+"px";st.width=w+"px";'
  'if(dn>=200||dn>=up){st.top=(r.bottom+4)+"px";st.bottom="auto";st.maxHeight=Math.max(dn,120)+"px"}else{st.top="auto";st.bottom=(H-r.top+4)+"px";st.maxHeight=Math.max(up,120)+"px"}}'
  'function sync(){var d=g.querySelector(".cb-d.open"),m=d&&d.querySelector(".cb-m");if(!mq.matches||!m){sh.hidden=true;bk.hidden=true;return}sh.innerHTML=m.innerHTML;sh.hidden=false;bk.hidden=false;place()}'
  'bk.addEventListener("click",function(e){e.stopPropagation();close()});'
  'sh.addEventListener("click",function(e){e.stopPropagation();var b=e.target.closest("[data-add]");if(!b)return;var o=g.querySelector(\'.cb-d.open [data-add="\'+b.getAttribute("data-add")+\'"]\');if(o)o.click();setTimeout(sync,0)});'
  'new MutationObserver(function(){sync()}).observe(g,{childList:true,subtree:true,attributes:true,attributeFilter:["class"]});addEventListener("resize",sync);addEventListener("scroll",place,true);sync()})()</script>')



# ---- безопасность ленты: чистим данные из Firestore перед выводом (XSS через цвета/ID) и прячем мат в никах ----
FEED_OLD = 'return (j.documents||[]).map(d=>({...fr({mapValue:{fields:d.fields}}),_id:d.name.split("/").pop()}))}'
FEED_NEW = ('return (j.documents||[]).map(d=>({...fr({mapValue:{fields:d.fields}}),_id:d.name.split("/").pop()})).map(safeDoc).filter(Boolean)}'
            'function badNick(n){return /(ху[йияеёю]|hu[iy]|пизд|pizd|п[иі]д[оа]?р|pid[oa]?r|[её]б[аеиоуы]|eb[ae]t|бля|bly[aа]|сук[аи]|suk[ai]|залуп|zalup|муд[аи]|гандон|шлюх|fuck|cunt|nigg|faggot|whore)/i.test(String(n||"").replace(/[\\s._\\-*0-9]+/g,""))}'
            'function safeDoc(d){if(!d||!/^[A-Za-z0-9_-]{1,64}$/.test(d._id||""))return null;const hx=c=>/^#[0-9a-fA-F]{3,8}$/.test(String(c));'
            'd.colors=(Array.isArray(d.colors)?d.colors:[]).filter(hx).slice(0,2);if(!d.colors.length)d.colors=["#888888"];'
            'd.items=(Array.isArray(d.items)?d.items:[]).filter(it=>it&&typeof it.slot==="string"&&/^[a-z0-9]{1,12}$/.test(it.slot)).map(it=>({slot:it.slot,i:+it.i||0,n:typeof it.n==="string"?it.n.slice(0,80):undefined})).slice(0,24);'
            'd.name=String(d.name||"").replace(/[<>"\'&`]/g,"").trim().slice(0,24);if(badNick(d.name))d.name="";d.preset=String(d.preset||"").slice(0,40);d.createdAt=+d.createdAt||0;d.likes=Math.max(0,+d.likes||0);return d}')
PUB_OLD = 'const name=cleanName($("#nickIn").value)||"Игрок";'
PUB_NEW = 'const name=(typeof badNick==="function"&&badNick($("#nickIn").value)?"":cleanName($("#nickIn").value))||"Игрок";'


def feedsafe(s):
    if FEED_OLD in s:
        s = s.replace(FEED_OLD, FEED_NEW)
    return s.replace(PUB_OLD, PUB_NEW)


# ---- ссылка на опубликованный сет: skin-set.com/?s=ID открывает сет; после публикации и в режиме просмотра — «Поделиться» ----
SHARE_JS = ('<style id="share-css">#shareDlg{position:fixed;inset:0;z-index:3000;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.6)}#shareDlg[hidden]{display:none}'
 '#shareDlg .box{width:min(460px,calc(100vw - 32px));background:#14141b;border:1px solid rgba(255,255,255,.14);padding:20px}#shareDlg h3{margin:0 0 6px;font:700 1.1rem/1.2 var(--hud,inherit);text-transform:uppercase;letter-spacing:.06em}'
 '#shareDlg p{margin:0 0 12px;color:var(--soft,#aaa);font-size:.9rem}#shareDlg .row{display:flex;gap:8px}#shareDlg input{flex:1;min-width:0;height:42px;padding:0 10px;background:#0d0d12;border:1px solid rgba(255,255,255,.18);color:#fff;font:500 .9rem/1 var(--body,inherit)}'
 '#shareDlg .x{margin-top:12px;background:none;border:0;color:var(--soft,#aaa);cursor:pointer;padding:0}#shareSet[hidden]{display:none}#setPv{position:fixed;inset:0;z-index:3000;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.65);padding:16px}#setPv[hidden]{display:none}#setPv .box{width:min(560px,100%);max-height:90vh;overflow:auto;background:#14141b;border:1px solid rgba(255,255,255,.14);border-top:3px solid var(--pick,#c4161c);padding:20px}#setPv h3{display:flex;align-items:center;gap:10px;margin:0 0 6px;font:700 1.1rem/1.2 var(--hud,inherit);text-transform:uppercase;letter-spacing:.06em}#setPv h3 img{width:28px;height:28px;border-radius:4px}#setPv p{margin:0 0 14px;color:var(--soft,#aaa);font-size:.9rem}#setPv .its{display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:8px;margin-bottom:16px}#setPv .it{background:#1b1c23;border:1px solid rgba(255,255,255,.08);border-bottom:3px solid var(--c0);padding:6px;text-align:center}#setPv .it img,#setPv .it svg{width:100%;height:58px;object-fit:contain;display:block}#setPv .it small{display:block;margin-top:4px;font-size:.72rem;color:var(--soft,#bbb);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}#setPv .row{display:flex;gap:8px;flex-wrap:wrap}#setPv .row .hudbtn{flex:1;min-width:140px;justify-content:center}#setPv .row .hudbtn[hidden]{display:none}#setPv .row .hudbtn.okc{background:#1fbf5a!important;border-color:#1fbf5a!important;color:#fff!important;transition:background .15s}#setPv .box{position:relative}#setPv .pvx{position:absolute;top:8px;right:10px;width:34px;height:34px;background:none;border:0;color:#9aa0ad;font-size:24px;line-height:1;cursor:pointer}#setPv .pvx:hover{color:#fff}#setPv h3{padding-right:36px}#viewbar,.viewbar{display:none!important}#viewNote{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:0;padding:12px 20px;background:linear-gradient(90deg,rgba(255,211,107,.16),rgba(255,211,107,.04));border-top:1px solid rgba(255,211,107,.45);border-bottom:1px solid rgba(255,211,107,.45);position:relative;z-index:3}#viewNote[hidden]{display:none!important}#viewNote .vt{display:flex;align-items:center;gap:10px;min-width:0}#viewNote .vt i{width:10px;height:10px;border-radius:50%;background:#ffd36b;box-shadow:0 0 10px #ffd36b;flex:none}#viewNote b{color:#ffd36b;font:700 .82rem/1.2 var(--hud,inherit);letter-spacing:.1em;text-transform:uppercase}#viewNote small{color:#fff;font:700 .95rem/1.2 var(--hud,inherit);letter-spacing:.04em}#viewNote .vb{display:flex;gap:8px;flex-wrap:wrap}#viewNote [data-back]{background:#ffd36b!important;border-color:#ffd36b!important;color:#14100a!important}body.viewing .stage{box-shadow:inset 0 0 0 2px rgba(255,211,107,.55)}body.viewing .stage::before{content:"";position:absolute;inset:0;background:rgba(5,6,10,.28);pointer-events:none;z-index:0}body.viewing #slots .card:not(.gwc){border-color:rgba(255,211,107,.35)!important}@media(max-width:700px){#viewNote{padding:10px 12px}#viewNote .vb{width:100%}#viewNote .vb .hudbtn{flex:1;justify-content:center}}</style>'
 '<script id="share-js">(function(){var vb=document.getElementById("viewbar");if(!vb||typeof fbAdd!=="function")return;var RU=(document.documentElement.lang||"ru").slice(0,2)==="ru";'
 'var T=RU?{t:"Ссылка на сет",p:"Отправь её другу, по ней откроется именно этот сет.",c:"Копировать",ok:"Скопировано",x:"Закрыть",sh:"Поделиться",nf:"Сет не найден, возможно, его удалили",ld:"Сет загружен",pt:"Сет игрока",pp:"Возьми его себе (заменит твой текущий сет) или просто посмотри, твой сет останется.",use:"Взять этот сет себе",vw:"Посмотреть",kept:"Твой сет остался, этот сет первый в ленте",vn:"Ты смотришь чужой сет",back:"← Вернуться к своему сету"}:{t:"Set link",p:"Send it to a friend: it opens exactly this set.",c:"Copy",ok:"Copied",x:"Close",sh:"Share",nf:"Set not found, it may have been removed",ld:"Set loaded",pt:"Set by",pp:"Take it (replaces your current set) or just have a look, your set stays.",use:"Take this set",vw:"View",kept:"Your set is kept, this one is first in the feed",vn:"Viewing a set by another player",back:"← Back to my set"};'
 'function link(id){return location.origin+"/?s="+id}'
 'var d=document.createElement("div");d.id="shareDlg";d.hidden=true;d.innerHTML=\'<div class="box"><h3></h3><p></p><div class="row"><input readonly><button class="hudbtn" type="button"></button></div><button class="x" type="button"></button></div>\';document.body.appendChild(d);'
 'd.querySelector("h3").textContent=T.t;d.querySelector("p").textContent=T.p;var inp=d.querySelector("input"),cb=d.querySelector(".row button");cb.textContent=T.c;d.querySelector(".x").textContent=T.x;'
 'd.addEventListener("click",function(e){if(e.target===d||e.target.classList.contains("x"))d.hidden=true});'
 'cb.addEventListener("click",function(){inp.select();var done=function(){cb.textContent=T.ok;setTimeout(function(){cb.textContent=T.c},1500)};try{navigator.clipboard.writeText(inp.value).then(done,function(){document.execCommand("copy");done()})}catch(e){document.execCommand("copy");done()}});'
 'window.showShare=function(id){inp.value=link(id);d.hidden=false;setTimeout(function(){inp.select()},30)};'
 '/* после публикации */'
 'var orig=fbAdd;fbAdd=async function(doc){var r=await orig(doc);try{var id=(r.name||"").split("/").pop();if(id)setTimeout(function(){showShare(id)},300)}catch(e){}return r};'
 '/* кнопка в панели просмотра чужого сета */'
 'var bb=vb.querySelector(".vb-btns")||vb,sb=document.createElement("button");sb.id="shareSet";sb.type="button";sb.className="hudbtn ghost";sb.textContent=T.sh;bb.insertBefore(sb,bb.firstChild);'
 'sb.addEventListener("click",function(){if(typeof VIEWING!=="undefined"&&VIEWING&&VIEWING._id)showShare(VIEWING._id)});'
 'var upd=function(){sb.hidden=!(typeof VIEWING!=="undefined"&&VIEWING&&VIEWING._id&&!VIEWING._demo)};new MutationObserver(upd).observe(vb,{attributes:true,attributeFilter:["hidden"]});upd();'
 '/* окно чужого сета: из ленты, со страницы сетов и по ссылке */'
 'var pv=document.createElement("div");pv.id="setPv";pv.hidden=true;pv.innerHTML=\'<div class="box"><button class="pvx" type="button" aria-label="x">×</button><h3></h3><p></p><div class="its"></div><div class="row"><button class="hudbtn" type="button" data-use></button><button class="hudbtn ghost" type="button" data-view></button><button class="hudbtn ghost" type="button" data-share></button></div></div>\';document.body.appendChild(pv);'
 'pv.querySelector("p").textContent=T.pp;pv.querySelector("[data-use]").textContent=T.use;pv.querySelector("[data-view]").textContent=T.vw;pv.querySelector("[data-share]").textContent=T.sh;pv.querySelector(".pvx").setAttribute("aria-label",T.x);'
 'function eh(x){return String(x||"").replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;"}[c]})}'
 'var BYPASS=false,isFeedPage=function(){return document.body.dataset.route==="feed"};'
 'function load(el,take){BYPASS=true;try{el.click()}finally{BYPASS=false}if(take)setTimeout(function(){var t=document.getElementById("takeSet");if(t)t.click()},60)}'
 'function askSet(f,el){var its=(f.items||[]).map(function(it){var sk=SKINS[it.i];if(it.n){var h=SKINS.find(function(x){return (x.weapon.replace("★ ","")+" | "+x.skin)===it.n});if(h)sk=h}return{slot:SLOTS.find(function(z){return z.id===it.slot}),s:sk}}).filter(function(x){return x.slot&&x.s});'
 'pv.querySelector("h3").innerHTML=(f._ava?\'<img src="\'+eh(f._ava)+\'" alt="">\':"")+eh(T.pt+" "+(f.name||""));'
 'pv.querySelector(".its").innerHTML=its.map(function(x){return \'<div class="it" style="--c0:\'+eh(x.s.colors[0])+\'">\'+pic(x.slot,x.s,"pv"+(fc++))+\'<small>\'+eh(x.s.skin)+\'</small></div>\'}).join("");pv.hidden=false;'
 'var sh=pv.querySelector("[data-share]");sh.hidden=!(f._id&&!f._demo);sh.textContent=T.sh;sh.onclick=function(){if(!f._id)return;var u=link(f._id);var ok=function(){sh.textContent=T.ok;sh.classList.add("okc");if(typeof toast==="function")toast(T.ok);setTimeout(function(){sh.textContent=T.sh;sh.classList.remove("okc")},1800)};var bad=function(){pv.hidden=true;showShare(f._id)};try{if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(u).then(ok,bad)}else{var ta=document.createElement("textarea");ta.value=u;document.body.appendChild(ta);ta.select();var r=document.execCommand("copy");ta.remove();r?ok():bad()}}catch(e){bad()}};'
 'var home=(document.querySelector(".logo")||{}).getAttribute?document.querySelector(".logo").getAttribute("href")||"/":"/";'
 'pv.querySelector("[data-use]").onclick=function(){pv.hidden=true;if(isFeedPage()&&f._id){location.href=home+"?s="+f._id+"&a=take";return}load(el,true)};'
 'pv.querySelector("[data-view]").onclick=function(){pv.hidden=true;if(isFeedPage()&&f._id){location.href=home+"?s="+f._id+"&a=view";return}load(el,false)}}'
 'function closePv(){pv.hidden=true}pv.querySelector(".pvx").onclick=closePv;pv.addEventListener("click",function(e){if(e.target===pv)closePv()});document.addEventListener("keydown",function(e){if(e.key==="Escape"&&!pv.hidden)closePv()});'
 '/* режим просмотра чужого сета: плашка с возвратом */'
 'var vnb=document.createElement("div");vnb.id="viewNote";vnb.innerHTML=\'<span class="vt"><i></i><b></b><small></small></span><span class="vb"><button class="hudbtn" type="button" data-back></button><button class="hudbtn ghost" type="button" data-take></button></span>\';'
 'var anchor=document.getElementById("picker")||document.querySelector(".stage");if(anchor){anchor.parentNode.insertBefore(vnb,anchor.nextSibling)}'
 'vnb.querySelector("b").textContent=T.vn;vnb.querySelector("[data-back]").textContent=T.back;vnb.querySelector("[data-take]").textContent=T.use;'
 'vnb.querySelector("[data-back]").onclick=function(){var b=document.getElementById("backMine");if(b)b.click()};vnb.querySelector("[data-take]").onclick=function(){var t=document.getElementById("takeSet");if(t)t.click()};'
 'var vupd=function(){var on=document.body.classList.contains("viewing")&&typeof VIEWING!=="undefined"&&VIEWING;vnb.hidden=!on;if(on)vnb.querySelector("small").textContent=VIEWING._demo?(VIEWING._name||""):(VIEWING.name||"")};new MutationObserver(vupd).observe(document.body,{attributes:true,attributeFilter:["class"]});vupd();'
 '/* клик по сету в ленте: сначала окно */'
 'if(typeof feedEl!=="undefined"&&feedEl)feedEl.addEventListener("click",function(e){if(BYPASS)return;if(e.target.closest("[data-like]"))return;var b=e.target.closest("[data-idx]");if(!b)return;var f=FEED[+b.dataset.idx];if(!f)return;e.stopPropagation();e.preventDefault();askSet(f,b)},true);'
 '/* открыть сет по ?s=ID (&a=take|view) */'
 'var q,act;try{var U=new URLSearchParams(location.search);q=U.get("s");act=U.get("a")}catch(e){}if(!q||!/^[A-Za-z0-9]{10,40}$/.test(q))return;'
 'fetch(FB_URL+"/"+q+"?key="+FB_KEY).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){var f=typeof safeDoc==="function"?safeDoc(Object.assign(fr({mapValue:{fields:j.fields}}),{_id:q})):Object.assign(fr({mapValue:{fields:j.fields}}),{_id:q});if(!f)throw 0;'
 'var t0=Date.now();(function go(){var ready=typeof SKINS!=="undefined"&&SKINS.length&&typeof feedEl!=="undefined"&&feedEl&&feedEl.children.length;if(!ready&&Date.now()-t0<10000)return setTimeout(go,200);'
 'REAL=[f].concat(REAL.filter(function(x){return x._id!==q}));applyFeed();var i=FEED.findIndex(function(x){return x._id===q});var el=i>=0&&feedEl.querySelector(\'[data-idx="\'+i+\'"]\');if(el){el.scrollIntoView({block:"nearest"});if(act==="take")load(el,true);else if(act==="view")load(el,false);else askSet(FEED[i],el)}'
 'try{history.replaceState(null,"",location.pathname+location.hash)}catch(e){}})()}).catch(function(){if(typeof toast==="function")toast(T.nf)})})()</script>')


INVPX = "https://skin-set-vercel-inv.vercel.app"


def _div_end(s, a):
    """индекс сразу после </div>, закрывающего <div ...>, который начинается в a"""
    depth = 0
    for m in re.finditer(r'<(/?)div\b', s[a:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return s.find('>', a + m.start()) + 1
    return -1


TOOLS = {"ru": ("Калькулятор float", "/float-kalkulyator-cs2/", "Сколько стоит инвентарь", "/ocenka-inventarya/", "Проверить float и цены"),
         "en": ("Float calculator", "/en/cs2-float-calculator/", "Inventory value", "/en/inventory-value/", "Check float and prices"),
         "de": ("Float-Rechner", "/en/cs2-float-calculator/", "Inventarwert", "/en/inventory-value/", "Float und Preise je Zustand prüfen"),
         "pt": ("Calculadora de float", "/en/cs2-float-calculator/", "Valor do inventário", "/en/inventory-value/", "Ver float e preços por desgaste"),
         "tr": ("Float hesaplayıcı", "/en/cs2-float-calculator/", "Envanter değeri", "/en/inventory-value/", "Float ve aşınmaya göre fiyatlar"),
         "pl": ("Kalkulator float", "/en/cs2-float-calculator/", "Wartość ekwipunku", "/en/inventory-value/", "Sprawdź float i ceny według zużycia")}


def toollinks(s):
    """Внутренние ссылки на калькулятор float и оценку инвентаря: строка в подвале каждой страницы
    и кнопка «Проверить float» на каждой вики-странице скина (с выбранным скином)."""
    lm = re.search(r'<html lang="([a-z]{2})', s)
    lang = lm.group(1) if lm and lm.group(1) in TOOLS else "ru"
    t = TOOLS[lang]
    if 'class="tools-ln"' not in s and '</footer>' in s:
        s = s.replace('</footer>', f'<p class="tools-ln"><a href="{t[1]}">{t[0]}</a> · <a href="{t[3]}">{t[2]}</a></p></footer>', 1)
    if 'id="tools-css"' not in s and '</head>' in s:
        s = s.replace('</head>', '<style id="tools-css">.btns .btn.fl{background:#16161d;border:1px solid var(--line2,#3a3a46);color:#fff;clip-path:polygon(10px 0,100% 0,calc(100% - 10px) 100%,0 100%)}.btns .btn.fl:hover{border-color:#fff}.tools-ln{margin-top:8px}</style></head>', 1)
    if 'id="btns-m-css"' not in s and '<div class="btns"' in s and '</head>' in s:
        s = s.replace('</head>', '<style id="btns-m-css">@media(max-width:700px){.btns{display:flex!important;flex-direction:column;align-items:stretch;gap:10px}.btns>a,.btns>button{width:100%!important;max-width:none!important;box-sizing:border-box;margin:0!important;justify-content:center;text-align:center;display:flex;align-items:center}}</style></head>', 1)
    if 'class="btn fl"' not in s:
        m = re.search(r'(<div class="btns" style="margin-top:16px"><a class="btn p" href="[^"]*\?set=([^"&]+)">[^<]*</a>)', s)
        h1 = re.search(r'<h1>([^<]+)</h1>', s)
        if m and h1:
            import urllib.parse as _u
            name = h1.group(1).replace("&amp;", "&").replace("&#x27;", "'")
            href = t[1] + "?skin=" + _u.quote(name)
            s = s.replace(m.group(1), m.group(1) + f'<a class="btn fl" href="{href}">{t[4]}</a>', 1)
    else:
        s = re.sub(r'(<a class="btn fl" href="[^"]+">)[^<]*(</a>)', lambda mm: mm.group(1) + t[4] + mm.group(2), s, count=1)
    return s




TGB = {"ru": ("Розыгрыши скинов", "и авторские сеты в Telegram"),
       "en": ("Skin giveaways", "and curated sets on Telegram"),
       "de": ("Skin-Gewinnspiele", "und eigene Sets auf Telegram"),
       "pt": ("Sorteios de skins", "e sets autorais no Telegram"),
       "tr": ("Skin çekilişleri", "ve özel setler Telegram'da"),
       "pl": ("Rozdania skinów", "i autorskie zestawy na Telegramie")}


def tgbanner(s):
    """Круглая кнопка Telegram-канала в правом нижнем углу с подписью про розыгрыши; старая версия вырезается при каждой сборке."""
    s = re.sub(r'<style id="tgb-css">.*?</style><a id="tgb".*?</a>(?:<script>\(\(\)=>\{const b=document\.getElementById\("tgb"\).*?</script>)?', '', s, flags=re.S)
    s = s.replace("querySelectorAll('a[href*=\"t.me\"]')", "querySelectorAll('a[href*=\"t.me\"]:not(#tgb):not([data-keep])')")
    s = s.replace("querySelectorAll('a[href*=\"t.me\"]:not(#tgb)')", "querySelectorAll('a[href*=\"t.me\"]:not(#tgb):not([data-keep])')")
    if '</body>' not in s:
        return s
    ico = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M9.8 15.6 9.6 19c.4 0 .6-.2.8-.4l1.9-1.8 4 2.9c.7.4 1.3.2 1.5-.7l2.7-12.6c.3-1.1-.4-1.6-1.1-1.3L3.6 10.8c-1.1.4-1 1-.2 1.3l4.1 1.3 9.5-6c.4-.3.9-.1.5.2z"/></svg>'
    lm = re.search(r'<html lang="([a-z]{2})', s)
    t = TGB.get(lm.group(1) if lm else "ru", TGB["en"])
    html = ('<style id="tgb-css">#tgb{position:fixed;right:20px;bottom:20px;z-index:40;display:flex;align-items:center;gap:10px;'
            'padding:6px 16px 6px 6px;border-radius:30px;background:#16181f;border:1px solid rgba(42,171,238,.55);color:#fff;text-decoration:none;'
            'box-shadow:0 10px 28px rgba(0,0,0,.5);transition:transform .15s,border-color .15s}'
            '#tgb:hover{transform:translateY(-2px);border-color:#2aabee}#tgb.sm{padding:0;border:0;gap:0;background:none}#tgb.sm .tgb-t{display:none!important}#tgb.sm .ti{width:50px;height:50px}'
            '#tgb .ti{width:42px;height:42px;flex:none;border-radius:50%;background:#2aabee;display:grid;place-items:center}#tgb svg{width:24px;height:24px;margin-left:-2px}'
            '#tgb .tgb-t{display:flex!important;flex-direction:column!important;align-items:flex-start;text-align:left;float:none;margin:0;padding:0;border:0;background:none}#tgb .tgb-t b,#tgb .tgb-t small{display:block!important;float:none!important;order:0!important;position:static!important;text-transform:none;letter-spacing:normal;font-family:inherit}'
            '#tgb b{display:block;font-size:.88rem;line-height:1.15;white-space:nowrap}#tgb small{display:block;font-size:.74rem;color:#9aa3b2;line-height:1.2;margin-top:2px;white-space:nowrap}'
            '@media(max-width:700px){#tgb{right:10px;bottom:calc(10px + var(--dockH,0px) + env(safe-area-inset-bottom,0px));padding:4px 12px 4px 4px;gap:8px}#tgb .ti{width:34px;height:34px}#tgb svg{width:19px;height:19px}#tgb small{display:none}#tgb b{font-size:.8rem}}'
            '</style>'
            f'<a id="tgb" href="https://t.me/sayskinset" target="_blank" rel="noopener" aria-label="Telegram"><span class="ti">{ico}</span>'
            f'<span class="tgb-t"><b>{t[0]}</b><small>{t[1]}</small></span></a>'
            '<script>(()=>{const b=document.getElementById("tgb");if(!b)return;const hit=()=>{b.classList.remove("sm");if(innerWidth<=700)return;const r=b.getBoundingClientRect();'
            'for(const e of document.querySelectorAll(".side,.dock-in,.actions,.acts")){const q=e.getBoundingClientRect();'
            'if(q.width&&q.height&&r.left<q.right&&r.right>q.left&&r.top<q.bottom&&r.bottom>q.top){b.classList.add("sm");return}}};'
            'let f=0;const go=()=>{if(!f)f=requestAnimationFrame(()=>{f=0;hit()})};addEventListener("scroll",go,{passive:true});addEventListener("resize",go);addEventListener("load",go);setTimeout(go,300);go()})();</script>')
    i = s.rfind('</body>')
    return s[:i] + html + s[i:]


STEAMPUB = {"ru": "Войди через Steam, чтобы опубликовать сет", "en": "Sign in with Steam to publish a set",
            "de": "Melde dich mit Steam an, um ein Set zu veröffentlichen", "pt": "Entre com a Steam para publicar um set",
            "tr": "Set yayınlamak için Steam ile giriş yap", "pl": "Zaloguj się przez Steam, aby opublikować zestaw"}


def steamfeed(s):
    """Лента «Сеты игроков»: публикуют только вошедшие через Steam, ник и аватарка берутся из Steam.
    Сет регистрируется в воркере (/pub), лента показывает только сеты из /pubs. Если воркер старый и /pubs нет, лента как раньше."""
    s = s.replace('demo:!!f._demo,ava:f._ava}))).join', 'demo:!!f._demo,ava:f._ava})).join')
    if 'function publishSet(){' not in s or 'function loadPubs(' in s:
        return s
    lm = re.search(r'<html lang="([a-z]{2})', s)
    msg = STEAMPUB.get(lm.group(1) if lm else "ru", STEAMPUB["en"])
    login = ('toast("' + msg + '");setTimeout(()=>{location.href=PUBW+"/login?r="+encodeURIComponent(location.origin+location.pathname+location.search)},1100)')
    helpers = ('const PUBW="https://auth.skin-set.com";let PUBS=null;'
               'function STK(){try{return localStorage.getItem("skinset_steam")}catch(e){return null}}'
               'async function loadPubs(){try{const c=JSON.parse(sessionStorage.getItem("pubs_c")||"null");if(c&&Date.now()-c.t<60000){PUBS=c.m;return}}catch(e){}'
               'try{const r=await fetch(PUBW+"/pubs");if(r.ok){const m=await r.json();if(m&&typeof m==="object"){PUBS=m;try{sessionStorage.setItem("pubs_c",JSON.stringify({t:Date.now(),m}))}catch(e){}}}}catch(e){}}'
               'async function steamMe(){const t=STK();if(!t)return null;try{const r=await fetch(PUBW+"/me?t="+encodeURIComponent(t));if(r.ok)return await r.json();if(r.status===401){try{localStorage.removeItem("skinset_steam")}catch(e){}}}catch(e){}return null}\n')
    s = s.replace('function publishSet(){', helpers + 'function publishSet(){', 1)
    s, n1 = re.subn(r'let nick="";try\{nick=localStorage\.getItem\("skinset_nick"\)\|\|""\}catch\(e\)\{\}\s*\$\("#nickIn"\)\.value=nick;\$\("#nickDlg"\)\.hidden=false;setTimeout\(\(\)=>\$\("#nickIn"\)\.focus\(\),50\);',
                    lambda m: 'if(!STK()){' + login + ';return}doPublish();', s, count=1)
    s, n2 = re.subn(r'const name=[^;\n]*\|\|"([^"]+)";try\{localStorage\.setItem\("skinset_nick",name\)\}catch\(e\)\{\}',
                    lambda m: 'const ME_=await steamMe();if(!ME_){' + login + ';return}const name=cleanName(ME_.n)||"' + m.group(1) + '";', s, count=1)
    s, n3 = re.subn(r'(const id=\(r\.name\|\|""\)\.split\("/"\)\.pop\(\);MY_IDS\.add\(id\);)',
                    lambda m: m.group(1) + 'try{const pr=await fetch(PUBW+"/pub",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id,t:STK()})});if(pr.ok&&PUBS){PUBS[id]={n:name,a:ME_.a||""};try{sessionStorage.removeItem("pubs_c")}catch(e){}}}catch(e){}', s, count=1)
    s, n4 = re.subn(r'function applyFeed\(\)\{', 'function applyFeed(){if(PUBS)REAL=REAL.filter(x=>PUBS[x._id]).map(x=>Object.assign(x,{name:PUBS[x._id].n,_ava:PUBS[x._id].a}));', s, count=1)
    s, n5 = re.subn(r'async function initFeed\(\)\{\s*demoFeed\(\);', 'async function initFeed(){\n  demoFeed();await loadPubs();', s, count=1)
    s = s.replace('if(document.hidden)return;try{sessionStorage.removeItem("fbc_createdAt")}catch(e){}try{const d=await fbList();',
                  'if(document.hidden)return;try{sessionStorage.removeItem("fbc_createdAt")}catch(e){}try{await loadPubs();const d=await fbList();', 1)
    s, n6 = re.subn(r'demo:!!f\._demo\}\)\)\.join', 'demo:!!f._demo,ava:f._ava})).join', s, count=1)
    if not n6:
        s, n6 = re.subn(r'demo:!!f\._demo\}\)', 'demo:!!f._demo,ava:f._ava})', s, count=1)
    s, n7 = re.subn(r'function setCard\(doc,\{mine=false,name="([^"]*)",demo=false,idx=0\}=\{\}\)\{',
                    lambda m: 'function setCard(doc,{mine=false,name="' + m.group(1) + '",demo=false,idx=0,ava=""}={}){', s, count=1)
    s, n8 = re.subn(r'<span class="who">\$\{name\}</span>',
                    '<span class="who">${ava?`<img class="who-a" src="${String(ava).replace(/["<>]/g,"")}" alt="" loading="lazy" referrerpolicy="no-referrer">`:""}${name}</span>', s, count=1)
    if 'id="pubs-css"' not in s and '</head>' in s:
        s = s.replace('</head>', '<style id="pubs-css">.fs .who{display:inline-flex;align-items:center;gap:6px;min-width:0}.fs .who-a{width:18px;height:18px;border-radius:3px;flex:none;object-fit:cover}</style></head>', 1)
    return s


FEEDNOTE = {'ru': ('Нажми на сет, чтобы загрузить его в конструктор.', 'Пока никто не публиковал. Войди через Steam и опубликуй первый сет.'), 'en': ('Click a set to load it into the builder.', 'Nobody has published yet. Sign in with Steam and publish the first set.'), 'de': ('Klicke auf ein Set, um es in den Builder zu laden.', 'Noch niemand hat veröffentlicht. Melde dich mit Steam an und veröffentliche das erste Set.'), 'pt': ('Clique em um set para carregá-lo no construtor.', 'Ninguém publicou ainda. Entre com a Steam e publique o primeiro set.'), 'tr': ('Bir sete tıkla, oluşturucuya yüklensin.', 'Henüz kimse paylaşmadı. Steam ile giriş yap ve ilk seti paylaş.'), 'pl': ('Kliknij zestaw, aby wczytać go do kreatora.', 'Nikt jeszcze nie opublikował. Zaloguj się przez Steam i opublikuj pierwszy zestaw.')}
FEED_CUTOFF = 1796169600000


def nodemo(s):
    """Без демо-сетов в ленте; старые сеты (до FEED_CUTOFF) видны без Steam, новые только со Steam."""
    if 'function applyFeed(){' not in s:
        return s
    lm = re.search(r'<html lang="([a-z]{2})', s)
    a, b = FEEDNOTE.get(lm.group(1) if lm else "ru", FEEDNOTE["en"])
    s = s.replace('function applyFeed(){if(PUBS)REAL=REAL.filter(x=>PUBS[x._id]).map(x=>Object.assign(x,{name:PUBS[x._id].n,_ava:PUBS[x._id].a}));',
                  'function applyFeed(){if(PUBS)REAL=REAL.filter(x=>PUBS[x._id]||(x.createdAt||0)<1796169600000).map(x=>PUBS[x._id]?Object.assign(x,{name:PUBS[x._id].n,_ava:PUBS[x._id].a}):x);')
    s = s.replace('const demo=Array.from({length:Math.max(0,8-REAL.length)},', 'const demo=Array.from({length:0},')
    s = s.replace('function demoFeed(){FEED=Array.from({length:10},', 'function demoFeed(){FEED=Array.from({length:0},')
    s = re.sub(r'\$\("#feedNote"\)\.textContent=REAL\.length\?"[^"]*":"[^"]*";drawFeed\(\);',
               lambda m: '$("#feedNote").textContent=REAL.length?"' + a + '":"' + b + '";drawFeed();', s, count=1)
    return s



def anywear(s):
    """«Любое» качество: если предпочтительного качества у скина нет (Doppler только FN/MW, а авто-выбор FT),
    берём самое дешёвое из доступных, а не ближайшее по износу (раньше выходил MW в разы дороже FN)."""
    return s.replace('const p=priceFor(s,aw||effWear(s.slot));if(p&&aw)p.fb=false;',
                     'let p=priceFor(s,aw||effWear(s.slot));if(p&&aw&&p.fb)p=priceFor(s,"any");if(p&&aw)p.fb=false;')


try:
    CAT_I = {x["n"]: x["i"] for x in json.load(open(os.path.join(ROOT, "data/catalog.json")))}
except Exception:
    CAT_I = {}
GW_END = "2026-12-31T17:00:00Z"   # итоги розыгрыша: 31 декабря 20:00 МСК, после этого баннер сам скрывается
NY_END = "2027-01-14T00:00:00Z"   # новогоднее оформление само выключается
GW_IMG = "https://community.akamai.steamstatic.com/economy/image/{}/256fx192f"
GW_T = {"ru": dict(tag="Новогодний розыгрыш", t="★ Paracord Knife | Stained", s="Собери сет, опубликуй его и скинь ссылку в комментарии в Telegram", more="Участвовать", end="Итоги 31 декабря",
                   h="Розыгрыш ножа ★ Paracord Knife | Stained", steps=["Подпишись на наш Telegram-канал", "Собери сет на сайте: выбери цвет, бюджет и закрепи скины", "Войди через Steam и нажми «Опубликовать мой сет», сайт даст ссылку", "Скинь ссылку в комментарии под постом о розыгрыше"],
                   note="Итоги 31 декабря в 20:00 по Москве. Нож отправим трейдом в Steam.", tg="Открыть пост в Telegram", build="Собрать сет", x="Закрыть", card="🎁 Розыгрыш", free="Бесплатно · итоги 31.12", take="Забрать нож"),
        "en": dict(tag="New Year giveaway", t="★ Paracord Knife | Stained", s="Build a set, publish it and drop the link in the Telegram comments", more="Join", end="Ends December 31",
                   h="Knife giveaway: ★ Paracord Knife | Stained", steps=["Subscribe to our Telegram channel", "Build a set on the site: pick a color, budget and lock the skins", "Sign in with Steam and press Publish, the site gives you a link", "Post the link in the comments under the giveaway post"],
                   note="Winner on December 31 at 17:00 UTC. The knife is sent by Steam trade.", tg="Open the Telegram post", build="Build a set", x="Close", card="🎁 Giveaway", free="Free · ends Dec 31", take="Get the knife")}


def newyear(s):
    """Новогоднее оформление (снег, гирлянда, шапка на логотипе) и баннер розыгрыша под шапкой. Всё выключается по датам."""
    s = re.sub(r'<div id="gwb".*?<!--/gwb-->', '', s, flags=re.S)
    s = re.sub(r'<div id="ny-root".*?<!--/ny-->', '', s, flags=re.S)
    if '<header class="hud">' not in s or '</header>' not in s or '</body>' not in s:
        return s
    lm = re.search(r'<html lang="([a-z]{2})', s)
    lang = lm.group(1) if lm else "ru"
    t = GW_T.get(lang, GW_T["en"])
    img = GW_IMG.format(CAT_I.get("Paracord Knife | Stained", ""))
    home = "/" if lang == "ru" else f"/{lang}/"
    steps = "".join(f"<li>{x}</li>" for x in t["steps"])
    gw = (f'<div id="gwb" hidden><a class="gwb-in" href="https://t.me/sayskinset" target="_blank" rel="noopener" data-keep><img src="{img}" alt="" width="64" height="48"><span class="gwb-tx"><em>🎁 {t["tag"]}</em><b>{t["t"]}</b><small>{t["s"]}</small></span>'
          f'<span class="gwb-go">{t["more"]}</span><span class="gwb-end">{t["end"]}</span></a><button class="gwb-x" type="button" aria-label="{t["x"]}">×</button></div>'
          '<style>@media(min-width:701px){body[data-route="home"] #gwb{display:none!important}}.hud{z-index:60!important}#gwb{position:sticky;top:var(--gwbTop,60px);z-index:30;display:flex;align-items:stretch;background:linear-gradient(90deg,#3a0d12,#16202e 55%,#0e2a1f);border-bottom:1px solid rgba(255,255,255,.12)}#gwb[hidden],#gwm[hidden]{display:none!important}'
          '.gwb-in{flex:1;display:flex;align-items:center;justify-content:center;gap:18px;padding:22px 56px 10px 20px;color:#fff;text-decoration:none;min-width:0;max-width:1180px;margin:0 auto}.gwb-in img{width:88px;height:56px;object-fit:contain;filter:drop-shadow(0 4px 10px rgba(0,0,0,.6))}'
          '.gwb-tx{display:flex;flex-direction:column;min-width:0}.gwb-tx em{font:700 .68rem/1.2 var(--hud,inherit);letter-spacing:.14em;text-transform:uppercase;color:#ffd36b;font-style:normal}.gwb-tx b{font:700 1rem/1.25 var(--hud,inherit);letter-spacing:.04em}.gwb-tx small{color:#c9cdd8;font-size:.8rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
          '.gwb-go{margin-left:12px;flex:none;padding:9px 16px;background:#c4161c;font:700 .78rem/1 var(--hud,inherit);letter-spacing:.1em;text-transform:uppercase}.gwb-in:hover .gwb-go{background:#e8402a}.gwb-end{flex:none;color:#ffd36b;font:600 .74rem/1 var(--hud,inherit);letter-spacing:.08em;text-transform:uppercase}'
          '.gwb-x{position:absolute;right:6px;top:50%;transform:translateY(-50%);height:40px;flex:none;width:40px;background:none;border:0;color:#8a90a0;font-size:20px;cursor:pointer}.gwb-x:hover{color:#fff}'
          '#gwm{position:fixed;inset:0;z-index:3100;display:flex;align-items:center;justify-content:center;padding:16px;background:rgba(0,0,0,.7)}#gwm .box{width:min(560px,100%);max-height:92vh;overflow:auto;background:#14141b;border:1px solid rgba(255,255,255,.14);border-top:3px solid #c4161c}'
          '#gwm .shot{display:block;width:100%;height:auto}#gwm h3{margin:16px 20px 8px;font:700 1.1rem/1.25 var(--hud,inherit);text-transform:uppercase;letter-spacing:.05em;color:#fff}#gwm ol{margin:0 20px 10px;padding-left:20px;color:#d5d8e0;line-height:1.55}#gwm p{margin:0 20px 14px;color:#ffd36b;font-size:.9rem}'
          '#gwm .row{display:flex;gap:8px;flex-wrap:wrap;padding:0 20px 20px}#gwm .row .hudbtn{flex:1;min-width:170px;justify-content:center;text-align:center}'
          '@media(max-width:700px){.gwb-in{padding:20px 44px 8px 12px;gap:10px;justify-content:flex-start}.gwb-go{margin-left:auto}.gwb-in img{width:48px;height:36px}.gwb-tx small,.gwb-end{display:none}.gwb-tx b{font-size:.86rem}.gwb-tx em,.gwb-tx b{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.gwb-tx em{font-size:.6rem}.gwb-go{padding:8px 10px;font-size:.68rem}}</style>'
          '<style>#slots .gwc{position:relative;border:2px solid #ffd36b!important;background:radial-gradient(circle at 50% 30%,rgba(255,211,107,.18),transparent 60%),#16171e!important;box-shadow:0 0 0 1px rgba(255,211,107,.25),0 0 22px rgba(255,190,60,.25);animation:gwcG 2.4s ease-in-out infinite;cursor:default}'
          '#slots .gwc .sl{color:#ffd36b!important}#slots .gwc .pic img{display:block}#slots .gwc .cap em{color:#ffd36b;font-style:normal}'
          '#slots .gwc .gwc-go{display:flex;align-items:center;justify-content:center;gap:6px;background:linear-gradient(90deg,#c4161c,#e8402a)!important;border-color:#ffd36b!important;color:#fff!important;font-weight:800}'
          '#slots .gwc .gwc-go:hover{filter:brightness(1.12)}#slots .gwc .rib{position:absolute;top:8px;right:-6px;background:#ffd36b;color:#1a1206;font:800 .62rem/1 var(--hud,inherit);letter-spacing:.1em;text-transform:uppercase;padding:4px 8px;z-index:2}'
          '@keyframes gwcG{50%{box-shadow:0 0 0 1px rgba(255,211,107,.45),0 0 34px rgba(255,190,60,.45)}}@media(prefers-reduced-motion:reduce){#slots .gwc{animation:none}}</style>'
          '<script>(function(){function init(){if(Date.now()>Date.parse("' + GW_END + '"))return;var sl=document.getElementById("slots");if(!sl)return;'
          'var h=\'<div class="card gwc"><span class="sl">' + t["card"] + '</span><div class="pic"><img src="' + img.replace("/256fx192f", "/360fx270f") + '" alt="Paracord Knife | Stained" loading="lazy"></div><div class="rb"></div>'
          '<div class="cap"><b>Stained</b><span>★ Paracord Knife</span><em class="pr">' + t["free"] + '</em></div><div class="cb"><a class="csm gwc-go" href="https://t.me/sayskinset" target="_blank" rel="noopener" data-keep>' + t["take"] + '</a></div></div>\';'
          'function put(){var g=sl.querySelector(".gwc");var k=sl.querySelector(".card:not(.gwc)");if(g&&g.previousElementSibling===k)return;if(!g){var t=document.createElement("div");t.innerHTML=h;g=t.firstChild}if(k)k.after(g);else sl.appendChild(g)}put();new MutationObserver(put).observe(sl,{childList:true});'
          'sl.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest(".gwc-go");if(a){try{navigator.sendBeacon("https://auth.skin-set.com/c?s=gw&n=paracord")}catch(x){}return}if(e.target.closest&&e.target.closest(".gwc")){e.stopPropagation()}},true)}document.readyState==="loading"?document.addEventListener("DOMContentLoaded",init):init()})()</script>'
          '<script>(function(){var b=document.getElementById("gwb");if(!b)return;if(Date.now()>Date.parse("' + GW_END + '")){b.remove();return}'
          'var k="gwb_x1";try{if(sessionStorage.getItem(k))return}catch(e){}b.hidden=false;var hd=document.querySelector(".hud");function top(){if(hd)b.style.setProperty("--gwbTop",Math.round(hd.getBoundingClientRect().height)+"px")}top();addEventListener("resize",top);addEventListener("load",top);'
          'b.querySelector(".gwb-x").onclick=function(){b.hidden=true;try{sessionStorage.setItem(k,"1")}catch(e){}};'
          '})()</script><!--/gwb-->')
    ny = ('<div id="ny-root" aria-hidden="true"></div><style id="ny-css">'
          'html.ny .hud{box-shadow:0 1px 0 rgba(255,255,255,.06)}html.ny .hud::after{content:"";position:absolute;left:0;right:0;bottom:-20px;height:26px;pointer-events:none;z-index:5;background:url(/img/garland.svg) repeat-x 0 0/240px 26px;filter:drop-shadow(0 3px 4px rgba(0,0,0,.45))}'
          '@keyframes nyG{50%{filter:brightness(.55) saturate(.7)}}'
          'html.ny .logo{position:relative}html.ny .ny-m{position:relative;display:inline-flex;flex:none}html.ny .ny-m .ny-hat{position:absolute;left:27%;top:-27%;width:73%;height:63%;transform:rotate(-10deg);pointer-events:none;z-index:1}'
          '#ny-root{position:fixed;inset:0;pointer-events:none;z-index:14}#ny-root canvas{width:100%;height:100%;display:block}'
          '@media(prefers-reduced-motion:reduce){#ny-root{display:none}}</style>'
          '<script>(function(){try{if(Date.now()>Date.parse("' + NY_END + '"))return;document.documentElement.classList.add("ny");'
          'var l=document.querySelector(".hud .logo"),mk=l&&l.querySelector("svg:not(.ny-hat),img");if(mk&&!l.querySelector(".ny-hat")){var w=document.createElement("span");w.className="ny-m";mk.parentNode.insertBefore(w,mk);w.appendChild(mk);w.insertAdjacentHTML("beforeend",\'<svg class="ny-hat" viewBox="0 0 40 34"><path d="M4 26C8 12 18 3 30 4c4 0 6 3 5 7-6-3-12 1-14 15z" fill="#d91f2a"/><circle cx="35" cy="11" r="4" fill="#fff"/><rect x="1" y="24" width="24" height="8" rx="4" fill="#fff"/></svg>\')}'
          'if(matchMedia("(prefers-reduced-motion: reduce)").matches)return;var r=document.getElementById("ny-root"),c=document.createElement("canvas");r.appendChild(c);var x=c.getContext("2d"),W,H,D=Math.min(devicePixelRatio||1,2),F=[];'
          'function rs(){W=innerWidth;H=innerHeight;c.width=W*D;c.height=H*D;x.setTransform(D,0,0,D,0,0)}rs();addEventListener("resize",rs);'
          'var N=innerWidth<700?35:70;for(var i=0;i<N;i++)F.push({x:Math.random()*W,y:Math.random()*H,r:1+Math.random()*2.4,s:.3+Math.random()*.9,w:Math.random()*6.28,o:.35+Math.random()*.5});'
          'var last=0;function tick(t){requestAnimationFrame(tick);if(document.hidden||t-last<33)return;last=t;x.clearRect(0,0,W,H);for(var i=0;i<F.length;i++){var f=F[i];f.y+=f.s;f.w+=.015;f.x+=Math.sin(f.w)*.4;if(f.y>H+5){f.y=-5;f.x=Math.random()*W}'
          'x.globalAlpha=f.o;x.fillStyle="#fff";x.beginPath();x.arc(f.x,f.y,f.r,0,6.283);x.fill()}}requestAnimationFrame(tick)}catch(e){}})()</script><!--/ny-->')
    s = s.replace('</header>', '</header>' + gw, 1)
    i = s.rfind('</body>')
    return s[:i] + ny + s[i:]


# ---------- украинская версия ----------
UK_TIERS = {"1": "до 150 ₴", "2": "150–1 500 ₴", "3": "1 500–15 000 ₴", "4": "15 000–70 000 ₴", "5": "від 70 000 ₴"}
UK_Q = [("5000", "2000", "2 000"), ("20000", "10000", "10 000"), ("50000", "25000", "25 000"), ("150000", "70000", "70 000"), ("500000", "250000", "250 000"), ("1500000", "700000", "700 000")]


def uklinks(s):
    """Пункт «UK» в переключателе языков на всех страницах; hreflang uk только на главных."""
    if '/uk/' in s and 'hreflang="uk"' in s:
        return s
    s = s.replace('hreflang="pl">PL</a></div>', 'hreflang="pl">PL</a><a href="/uk/" class="" hreflang="uk">UK</a></div>', 1)
    s = re.sub(r'(<small>PL</small></a>)(</div>)', r'\1<a href="/uk/" hreflang="uk"><span>Українська</span><small>UK</small></a>\2', s, count=1)
    s = s.replace('PL:"Polski"};', 'PL:"Polski",UK:"Українська"};')
    m = re.search(r'<link rel="canonical" href="https://skin-set\.com(/[a-z]{0,2}/?)"', s)
    if m and m.group(1) in ("/", "/en/", "/de/", "/pt/", "/tr/", "/pl/", "/uk/") and 'hreflang="uk" href=' not in s:
        s = s.replace('<link rel="alternate" hreflang="x-default"', '<link rel="alternate" hreflang="uk" href="https://skin-set.com/uk/">\n<link rel="alternate" hreflang="x-default"', 1)
    return s


def ukify(s):
    """Из русской главной делает украинскую: перевод целых текстовых сегментов, гривна, ссылки."""
    import uk_tr
    T = uk_tr.T
    parts = re.split(r'([<>"`\n{}\'\\])', s)
    out = []
    for x in parts:
        t = x.strip()
        if t and t in T:
            x = x.replace(t, T[t])
        elif re.search('[А-Яа-яЁё]', x):
            x = re.sub(r'^(\s*)Инвентарь за ', r'\1Інвентар за ', x)
            x = re.sub(r'^(\s*)Нож до ', r'\1Ніж до ', x)
            x = re.sub(r'^(\s*)Перчатки до ', r'\1Рукавиці до ', x)
        out.append(x)
    s = "".join(out)
    s = s.replace('<html lang="ru">', '<html lang="uk">', 1)
    s = s.replace('<link rel="canonical" href="https://skin-set.com/">', '<link rel="canonical" href="https://skin-set.com/uk/">', 1)
    s = s.replace('content="ru_RU"', 'content="uk_UA"').replace('<meta property="og:url" content="https://skin-set.com/">', '<meta property="og:url" content="https://skin-set.com/uk/">')
    s = s.replace('(document.documentElement.lang||"ru").slice(0,2)', '"ru"')
    s = s.replace('href="/" class="on" hreflang="ru">RU</a>', 'href="/" class="" hreflang="ru">RU</a>', 1)
    s = s.replace('<a href="/uk/" class="" hreflang="uk">UK</a>', '<a href="/uk/" class="on" hreflang="uk">UK</a>', 1)
    s = s.replace('data-cur="local" aria-pressed="true">₽<', 'data-cur="local" aria-pressed="true">₴<')
    s = s.replace('<span class="cur" id="curSym">₽</span>', '<span class="cur" id="curSym">₴</span>')
    for a, b, c in UK_Q:
        s = re.sub(r'<button class="bq" data-v="' + a + r'">[^<]*</button>', '<button class="bq" data-v="' + b + '">' + c + '</button>', s, count=1)
    s = s.replace('n.toLocaleString("de-DE",o)+" "+CUR.sym', 'n.toLocaleString(CUR.sym==="₴"?"uk-UA":"de-DE",o)+" "+CUR.sym')
    cur = '<script>window.CUR={"sym":"₴","rate":2.2};window.TIERS=' + json.dumps(UK_TIERS, ensure_ascii=False) + ';window.LIS_PATH="en";</script>'
    i = s.find('<script')
    if 'window.CUR=' not in s and i > 0:
        s = s[:i] + cur + s[i:]
    return s


MAIL = "viv1stop@proton.me"


def admail(s):
    """Рекламная почта рядом с Telegram в подвале и на странице о проекте."""
    if MAIL in s:
        return s
    ml = f' · <a href="mailto:{MAIL}">{MAIL}</a>'
    s = re.sub(r'(<p class="contact">.*?Telegram @Vivistop</a>)(</p>)', lambda m: m.group(1) + ml + m.group(2), s, count=1, flags=re.S)
    s = s.replace('<p><a href="https://t.me/Vivistop" target="_blank" rel="noopener">Telegram @Vivistop</a></p>',
                  '<p><a href="https://t.me/Vivistop" target="_blank" rel="noopener">Telegram @Vivistop</a>' + ml + '</p>', 1)
    m = re.search(r'<a class="btn tg" href="https://t\.me/Vivistop"[^>]*>.*?</a>', s, flags=re.S)
    if m:
        s = s[:m.end()] + f'<a class="btn" href="mailto:{MAIL}" style="margin-left:8px">✉ {MAIL}</a>' + s[m.end():]
    return s


CBAR_T = {"ru": ("Цвет", "Бюджет", "Без лимита", "до"), "en": ("Color", "Budget", "No limit", "up to"), "de": ("Farbe", "Budget", "Ohne Limit", "bis"),
          "pt": ("Cor", "Orçamento", "Sem limite", "até"), "tr": ("Renk", "Bütçe", "Limitsiz", "en fazla"), "pl": ("Kolor", "Budżet", "Bez limitu", "do")}


def ctrlbar(s):
    """Цвет и бюджет в одну панель: компактные цвета, ползунок бюджета (крайнее правое положение = без лимита) и 4 быстрые суммы."""
    s = re.sub(r'<style id="cbar2-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="cbar2-js">.*?</script>', '', s, flags=re.S)
    if 'id="budgetRub"' not in s:
        return s
    lm = re.search(r'<html lang="([a-z]{2})', s)
    t = CBAR_T.get(lm.group(1) if lm else "ru", CBAR_T["en"])
    css = ('<style id="cbar2-css">#cbar2{display:flex;align-items:center;gap:0;padding:12px 20px;border-bottom:1px solid var(--line);background:linear-gradient(180deg,rgba(10,11,13,.55),rgba(10,11,13,.25))}'
           '#cbar2 .cb-sec{display:flex;align-items:center;gap:12px;min-width:0}#cbar2 .cb-col{flex:0 1 auto;padding-right:22px}#cbar2 .cb-bud{flex:0 1 auto;padding-left:22px;border-left:1px solid var(--line)}'
           '#cbar2 .cb-l{font:600 .95rem/1 var(--hud,inherit);letter-spacing:.12em;text-transform:uppercase;color:var(--ink,#fff);white-space:nowrap}'
           '#cbar2 #colors{display:flex!important;flex-wrap:nowrap!important;align-items:center}#cbar2 #colors .sw{flex:none!important}'
           '#cbar2 #curSel{flex:none}'
           '#cbar2 .cb-sl{flex:0 1 280px;min-width:160px;max-width:290px;display:flex;flex-direction:column;gap:4px}#cbar2 .cb-v{text-align:center;font:500 .78rem/1 var(--hud,inherit);letter-spacing:.08em;text-transform:uppercase;color:var(--ink,#fff)}'
           '#cbar2 input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:4px;background:linear-gradient(90deg,var(--pick,#c4161c) var(--p,50%),var(--line2,rgba(255,255,255,.18)) var(--p,50%));outline:0;margin:6px 0}'
           '#cbar2 input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:16px;height:16px;background:var(--ink,#fff);border:0;cursor:pointer;clip-path:polygon(3px 0,100% 0,100% calc(100% - 3px),calc(100% - 3px) 100%,0 100%,0 3px)}'
           '#cbar2 input[type=range]::-moz-range-thumb{width:16px;height:16px;background:var(--ink,#fff);border:0;border-radius:0;cursor:pointer}'
           '#cbar2 .cb-q{display:flex;gap:6px;flex:none;margin-left:8px}#cbar2 .cb-q button{height:34px;padding:0 12px;border:1px solid var(--line2);background:rgba(255,255,255,.04);color:var(--soft);font:500 .82rem/1 var(--hud,inherit);letter-spacing:.06em;text-transform:uppercase;cursor:pointer;white-space:nowrap}'
           '#cbar2 .cb-q button:hover{color:var(--ink);border-color:#fff}#cbar2 .cb-q button[aria-pressed="true"]{background:var(--ink);color:#0d0e10;border-color:transparent}'
           '@media(min-width:701px){.ctrl.cb-moved,#budget.cb-moved{display:none!important}}'
           '@media(max-width:1100px){#cbar2{flex-wrap:wrap;row-gap:12px}#cbar2 .cb-col{flex:1 1 100%;padding-right:0}#cbar2 .cb-bud{flex:1 1 100%;padding-left:0;border-left:0;flex-wrap:wrap;row-gap:10px}#cbar2 .cb-q{margin-left:0}}'
           '@media(max-width:700px){#cbar2{padding:10px 12px}#cbar2 .cb-col>.cb-l{display:none}#cbar2 .cb-col #colors{flex:1 1 auto;min-width:0;gap:6px!important}#cbar2 #colors .sw{flex:1 1 0!important;width:auto!important;height:30px!important;max-width:40px;min-width:0}#cbar2 .cb-sl{flex:1 1 100%;max-width:none;order:3}#cbar2 .cb-q{flex:1 1 100%;order:4}#cbar2 .cb-q button{flex:1;padding:0 4px}}</style>')
    js = ('<script id="cbar2-js">(function(){function init(){var ctrl=document.querySelector(".ctrl"),bud=document.getElementById("budget"),col=document.getElementById("colors"),inp=document.getElementById("budgetRub"),cs=document.getElementById("curSel");'
          'if(!ctrl||!bud||!col||!inp||document.getElementById("cbar2")||innerWidth<=700)return;'
          'var bar=document.createElement("div");bar.id="cbar2";bar.innerHTML=\'<div class="cb-sec cb-col"><span class="cb-l">' + t[0] + '</span></div><div class="cb-sec cb-bud"><span class="cb-l">' + t[1] + '</span><div class="cb-sl"><div class="cb-v"></div><input type="range" min="0" max="1000" step="1" aria-label="' + t[1] + '"></div><div class="cb-q"></div></div>\';'
          'ctrl.parentNode.insertBefore(bar,ctrl);bar.querySelector(".cb-col").appendChild(col);if(cs)bar.querySelector(".cb-l+.cb-sl")&&bar.querySelector(".cb-bud").insertBefore(cs,bar.querySelector(".cb-sl"));ctrl.classList.add("cb-moved");bud.classList.add("cb-moved");'
          'var r=bar.querySelector("input[type=range]"),val=bar.querySelector(".cb-v"),qw=bar.querySelector(".cb-q"),drag=false;'
          'function Q(){return [].slice.call(document.querySelectorAll("#budget .bq")).filter(function(b){return b.dataset.v!==""}).map(function(b){return +b.dataset.v})}'
          'function sym(){var e=document.getElementById("curSym");return e?e.textContent.trim():""}'
          'function fmt(v){var s=sym();var n=Math.round(v).toLocaleString("ru-RU").replace(/,/g," ");return s==="$"?"$"+n:n+" "+s}'
          'function bounds(){var q=Q();return [Math.max(1,(q[0]||50)/5),q[q.length-1]||15000]}'
          'function nice(v){var p=Math.pow(10,Math.floor(Math.log10(v))-1);return Math.round(v/p)*p}'
          'function toVal(pos){if(pos>=1000)return null;var b=bounds();return nice(Math.exp(Math.log(b[0])+(Math.log(b[1])-Math.log(b[0]))*pos/990))}'
          'function toPos(v){if(v==null||v==="")return 1000;var b=bounds();v=Math.min(Math.max(+v,b[0]),b[1]);return Math.round((Math.log(v)-Math.log(b[0]))/(Math.log(b[1])-Math.log(b[0]))*990)}'
          'function paint(pos){r.style.setProperty("--p",(pos/10)+"%");var v=toVal(pos);val.textContent=v==null?"' + t[2] + '":"' + t[3] + ' "+fmt(v)}'
          'function chips(){var q=Q().slice(0,4),cur=inp.value;var h=q.map(function(v){return \'<button type="button" data-v="\'+v+\'" aria-pressed="\'+(String(v)===String(cur))+\'">\'+fmt(v)+\'</button>\'}).join("")+\'<button type="button" data-v="" title="' + t[2] + '" aria-pressed="\'+(cur==="")+\'">∞</button>\';if(qw.innerHTML!==h)qw.innerHTML=h}'
          'function sync(){if(drag)return;var p=toPos(inp.value);if(+r.value!==p)r.value=p;paint(+r.value);chips()}'
          'function setVal(v,fin){inp.value=v==null?"":v;inp.dispatchEvent(new Event(fin?"change":"input",{bubbles:true}))}'
          'r.addEventListener("input",function(){drag=true;paint(+r.value);setVal(toVal(+r.value),false)});'
          'r.addEventListener("change",function(){drag=false;setVal(toVal(+r.value),true);sync()});'
          'qw.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;var o=[].slice.call(document.querySelectorAll("#budget .bq")).find(function(x){return x.dataset.v===b.dataset.v});if(o)o.click();else setVal(b.dataset.v===""?null:+b.dataset.v,true);setTimeout(sync,30)});'
          'sync();setInterval(sync,300)}'
          'document.readyState==="loading"?document.addEventListener("DOMContentLoaded",init):init()})()</script>')
    s = s.replace('</head>', css + '</head>', 1)
    i = s.rfind('</body>')
    return s[:i] + js + s[i:]


MOBBTN_CSS='<style id="mobbtn-css">@media(max-width:700px){.wears>small{font-size:11px!important;margin-bottom:6px!important}.wears>div{display:flex!important;flex-wrap:nowrap!important;overflow-x:auto!important;gap:6px!important;scroll-snap-type:x proximity;-webkit-overflow-scrolling:touch;scrollbar-width:none;-webkit-mask-image:linear-gradient(90deg,#000 88%,transparent);mask-image:linear-gradient(90deg,#000 88%,transparent)}.wears>div::-webkit-scrollbar{display:none}.wears>div>button{flex:0 0 auto!important;min-width:68px!important;height:46px!important;padding:4px 10px!important;scroll-snap-align:start;display:flex!important;flex-direction:column;justify-content:center;align-items:center;gap:2px}.wears>div>button>b{font-size:15px!important;line-height:1.1}.wears>div>button>small{font-size:11.5px!important}.wears>div>button:last-child{margin-right:20px}.info .buy a.csm,.buy a.csm.csm{height:50px!important;min-height:50px!important;box-sizing:border-box}.acts{display:grid!important;grid-template-columns:repeat(3,1fr)!important;gap:6px!important}.acts>button{width:auto!important;min-width:0!important;flex:none!important;height:42px!important;min-height:42px!important;font-size:11.5px!important;padding:0 4px!important;display:flex!important;align-items:center;justify-content:center;gap:5px;white-space:nowrap}.acts>button svg{width:16px!important;height:16px!important;flex:none}}</style>'
MOBBTN_JS='<script id="mobbtn-js">(function(){if(innerWidth>700)return;let t=0;new MutationObserver(()=>{clearTimeout(t);t=setTimeout(()=>{document.querySelectorAll(".wears>div").forEach(r=>{const b=r.querySelector("[aria-pressed=\\"true\\"]");if(b&&!r.dataset.sv){r.dataset.sv=1;r.scrollLeft=Math.max(0,b.offsetLeft-r.offsetLeft-8)}})},60)}).observe(document.body,{childList:true,subtree:true})})()</script>'
MM_CSS = """<style id="mm-css">@media(min-width:901px){
#tmenu.mm{min-width:330px;padding:8px;background:#15161b;border:1px solid rgba(255,255,255,.12);border-radius:10px;box-shadow:0 22px 50px rgba(0,0,0,.6)}
#tmenu.mm .xg{padding:10px 10px 4px;color:#7d7a72;font:600 .66rem/1 var(--hud,sans-serif);letter-spacing:.14em;text-transform:uppercase}
#tmenu.mm .xg:first-child{padding-top:4px}
#tmenu.mm a{display:flex!important;height:auto!important;min-height:0!important;position:static!important;text-align:left!important;justify-content:flex-start!important;align-items:center;gap:12px;padding:8px 10px;border-radius:7px;text-transform:none;letter-spacing:0;white-space:normal}
#tmenu.mm a .xi{position:static!important;margin:0!important;flex:none;display:grid;place-items:center;width:34px;height:34px;border-radius:8px;background:rgba(255,255,255,.06);color:#cfcac0}
#tmenu.mm a .xi svg{width:18px;height:18px}
#tmenu.mm a .xt{display:flex!important;position:static!important;padding:0!important;margin:0!important;flex-direction:column;gap:3px;min-width:0}
#tmenu.mm a .xt b{font:600 .92rem/1.15 var(--hud,sans-serif);color:#f2efe8;letter-spacing:.01em}
#tmenu.mm a .xt small{font:400 .76rem/1.25 system-ui,sans-serif;color:#8e8a80}
#tmenu.mm a .xn{margin-left:auto;padding:3px 6px;border-radius:4px;background:#ff3b4a;color:#fff;font:700 .6rem/1 var(--hud,sans-serif);letter-spacing:.08em}
#tmenu.mm a:hover,#tmenu.mm a.on{background:rgba(255,255,255,.06)}
#tmenu.mm a:hover .xi,#tmenu.mm a.on .xi{background:rgba(255,255,255,.11);color:#fff}
#tmenu.mm hr{border:0;border-top:1px solid rgba(255,255,255,.07);margin:6px 4px}
}#srcNote{display:none!important}</style>"""
MM_JS = r"""<script id="mm-js">(()=>{if(innerWidth<901)return;const m=document.getElementById("tmenu");if(!m||m.classList.contains("mm"))return;
const I={pro:'<path d="M12 2l2.9 6.1 6.6.8-4.9 4.6 1.3 6.5L12 16.8 6.1 20l1.3-6.5L2.5 8.9l6.6-.8z"/>',inv:'<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12h18"/>',mat:'<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>',mkt:'<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',flt:'<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M9 6h6M9 11h.01M12 11h.01M15 11h.01M9 15h.01M12 15h.01M15 15h.01M9 18h6"/>',how:'<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14M12 17.5h.01"/>',shop:'<path d="M3 9l1.5-5h15L21 9"/><path d="M3 9h18v2a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0zM5 13v8h14v-8"/>'};
const ru=document.documentElement.lang.startsWith("ru")||/[а-я]/i.test(m.textContent);
const D=ru?{pro:"Сеты donk, ZywOo, s1mple и других",inv:"Сколько стоит твой инвентарь Steam",mat:"Расписание и результаты",mkt:"Цены и динамика рынка",flt:"Float и паттерн скина",how:"Как подбирается сет",shop:"Где выгоднее купить",g1:"Скины",g2:"Инструменты",g3:"О сайте"}:{pro:"donk, ZywOo, s1mple and more",inv:"What your Steam inventory is worth",mat:"Schedule and results",mkt:"Prices and market trends",flt:"Check a skin's float",how:"How sets are built",shop:"Where to buy for less",g1:"Skins",g2:"Tools",g3:"About"};
const K=h=>/pro-(igrokov|player)/.test(h)?"pro":/inventar|inventory|inventarwert|envanter|inwentarz/.test(h)?"inv":/match|matchi|mecz|maclar|partidas|spiele/.test(h)?"mat":/rynok|market|markt|rynek|pazar|mercado/.test(h)?"mkt":/float/.test(h)?"flt":/kak-rabotaet|how-it|so-funk|como-func|nasil|jak-to/.test(h)?"how":/gde-kupit|where-to|wo-kaufen|onde|nereden|gdzie/.test(h)?"shop":null;
const G={pro:1,inv:2,mat:2,mkt:2,flt:2,how:3,shop:3};const as=[...m.querySelectorAll("a")].map((a,i)=>[a,i]).sort((x,y)=>((G[K(x[0].getAttribute("href")||"")]||3)-(G[K(y[0].getAttribute("href")||"")]||3))||x[1]-y[1]).map(z=>z[0]);let last=0;const frag=document.createDocumentFragment();
as.forEach(a=>{const k=K(a.getAttribute("href")||"");const g=k?G[k]:3;if(g!==last){if(last)frag.appendChild(document.createElement("hr"));const h=document.createElement("div");h.className="xg";h.textContent=D["g"+g];frag.appendChild(h);last=g}
const t=a.textContent.trim();a.innerHTML='<span class="xi"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'+(I[k]||I.how)+'</svg></span><span class="xt"><b></b>'+(k?'<small></small>':'')+'</span>'+(k==="pro"?'<span class="xn">NEW</span>':'');a.querySelector("b").textContent=t;if(k)a.querySelector("small").textContent=D[k];frag.appendChild(a)});
m.innerHTML="";m.appendChild(frag);m.classList.add("mm")})();</script>"""


MYSETS_CSS = r"""<style id="ms-css">
.ms-hb{position:relative;display:inline-flex;align-items:center;gap:8px;height:38px;padding:0 12px;margin:0 8px 0 auto!important;order:0;background:rgba(255,255,255,.04);border:1px solid var(--line2,rgba(255,255,255,.18));color:var(--ink,#fff);font:500 .82rem/1 var(--hud,sans-serif);letter-spacing:.1em;text-transform:uppercase;cursor:pointer;flex:none}
.ms-hb+.langs{margin-left:0!important}.ms-hb:hover{border-color:rgba(255,255,255,.4)}.ms-hb svg{width:16px;height:16px}
.ms-hb .ms-n{position:absolute;top:-7px;right:-7px;min-width:18px;height:18px;padding:0 5px;border-radius:9px;background:#e6b85c;color:#111;font:800 .66rem/18px var(--hud,sans-serif);letter-spacing:0;text-align:center}
.ms-hb .ms-n:empty{display:none}
@media(max-width:900px){.ms-hb .ms-t{display:none}.ms-hb{width:38px;padding:0;justify-content:center}}@media(max-width:700px){.ms-hb{display:none!important}}
.ms-row{display:flex;gap:6px;margin:6px 0 8px}.ms-row .ms-sv{margin:0;flex:1}.ms-row .ms-op{display:none;position:relative}.ms-op .ms-n{position:absolute;top:-7px;right:-7px;min-width:18px;height:18px;padding:0 5px;border-radius:9px;background:#e6b85c;color:#111;font:800 .66rem/18px var(--hud,sans-serif);letter-spacing:0}.ms-op .ms-n:empty{display:none}@media(max-width:700px){.ms-row .ms-op{display:flex}}
.ms-sv{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;height:34px;margin:6px 0 8px;background:rgba(255,255,255,.04);border:1px dashed var(--line2,rgba(255,255,255,.2));color:var(--soft,#b9b4a7);font:500 .78rem/1 var(--hud,sans-serif);letter-spacing:.12em;text-transform:uppercase;cursor:pointer;transition:color .15s,border-color .15s}
.ms-sv:hover{color:var(--ink,#fff);border-color:rgba(255,255,255,.45)}.ms-sv svg{width:15px;height:15px}
.ms-sv.ok{color:#86efac;border-color:#22c55e;border-style:solid}
.ms-sh{position:fixed;inset:0;z-index:400;background:rgba(5,6,8,.72);backdrop-filter:blur(4px);display:flex;align-items:center;justify-content:center;padding:16px}
.ms-sh[hidden]{display:none}
.ms-p{width:min(680px,100%);max-height:min(82vh,760px);display:flex;flex-direction:column;background:#111216;border:1px solid var(--line2,rgba(255,255,255,.18));box-shadow:0 30px 80px rgba(0,0,0,.7);clip-path:polygon(14px 0,100% 0,100% calc(100% - 14px),calc(100% - 14px) 100%,0 100%,0 14px)}
.ms-h{position:relative;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:20px 22px 16px;border-bottom:1px solid var(--line,rgba(255,255,255,.1));background:radial-gradient(360px 120px at 0 0,color-mix(in srgb,var(--pick,#c4161c) 26%,transparent),transparent 70%)}
.ms-h b{display:flex;align-items:center;gap:12px;font:600 1.5rem/1 var(--hud,sans-serif);letter-spacing:.04em;text-transform:uppercase;color:var(--ink,#f3f1ea)}
.ms-h b::before{content:"";width:22px;height:3px;background:var(--pick,#c4161c)}
.ms-h small{display:block;margin-top:8px;font:500 .72rem/1.3 var(--hud,sans-serif);letter-spacing:.14em;text-transform:uppercase;color:var(--soft,#b9b4a7)}
.ms-x{width:38px;height:38px;border:1px solid var(--line2,rgba(255,255,255,.18));background:rgba(255,255,255,.04);color:var(--ink,#fff);font-size:1.3rem;line-height:1;cursor:pointer}
.ms-x:hover{border-color:rgba(255,255,255,.45)}
.ms-l{overflow:auto;padding:14px;display:flex;flex-direction:column;gap:10px}
.ms-e{padding:38px 20px;text-align:center;color:var(--soft,#b9b4a7);line-height:1.55;border:1px dashed var(--line2,rgba(255,255,255,.18))}
.ms-i{position:relative;display:flex;align-items:center;gap:14px;padding:10px 12px 10px 10px;background:var(--panel2,rgba(22,24,27,.78));border:1px solid var(--line,rgba(255,255,255,.1));border-left:3px solid var(--c0,#c4161c);transition:border-color .15s,background .15s}
.ms-i:hover{background:color-mix(in srgb,var(--c0,#c4161c) 7%,var(--panel2,#16181b));border-color:var(--line2,rgba(255,255,255,.18));border-left-color:var(--c0,#c4161c)}
.ms-th{flex:none;display:grid;grid-template-columns:repeat(3,40px);grid-auto-rows:30px;gap:2px;padding:5px;background:radial-gradient(60% 60% at 50% 55%,color-mix(in srgb,var(--c0,#c4161c) 28%,transparent),transparent 75%),radial-gradient(rgba(255,255,255,.07) 1px,transparent 1.5px) 0 0/8px 8px;border:1px solid var(--line,rgba(255,255,255,.1))}
.ms-th img{width:40px;height:30px;object-fit:contain;filter:drop-shadow(0 3px 4px rgba(0,0,0,.6))}
.ms-m{flex:1;min-width:0;display:flex;flex-direction:column;gap:6px}
.ms-m input{width:100%;background:none;border:1px solid transparent;padding:3px 6px;margin-left:-6px;color:var(--ink,#f3f1ea);font:600 1.1rem/1.15 var(--hud,sans-serif);letter-spacing:.03em;text-transform:uppercase}
.ms-m input:hover{border-color:var(--line,rgba(255,255,255,.12))}.ms-m input:focus{outline:none;border-color:var(--pick,#c4161c);background:rgba(0,0,0,.3);text-transform:none}
.ms-m small{font:500 .72rem/1.3 var(--hud,sans-serif);letter-spacing:.1em;text-transform:uppercase;color:var(--dim,#7d786d)}.ms-m small em{font-style:normal;color:#ffd36a;letter-spacing:.04em;font-size:.86rem}
.ms-a{display:flex;gap:6px;flex:none}
.ms-a button{height:38px;padding:0 16px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.05);color:var(--ink,#fff);font:600 .8rem/1 var(--hud,sans-serif);letter-spacing:.1em;text-transform:uppercase;cursor:pointer;clip-path:polygon(7px 0,100% 0,100% calc(100% - 7px),calc(100% - 7px) 100%,0 100%,0 7px)}
.ms-a .op{background:var(--pick,#c4161c);color:#fff}.ms-a .op:hover{filter:brightness(1.15)}
.ms-a .dl{width:38px;padding:0;color:var(--soft,#b9b4a7);clip-path:none}.ms-a .dl:hover{color:#ff6b6b;border-color:#ff6b6b}
@media(max-width:560px){.ms-i{flex-wrap:wrap}.ms-a{width:100%}.ms-a .op{flex:1}.ms-h b{font-size:1.25rem}}
</style>"""

MYSETS_JS = r"""<script id="ms-js">(()=>{
const L=(document.documentElement.lang||"ru").slice(0,2);
const T={ru:{saveSet:"Сохранить сет",savedShort:"Сохранено ✓",save:"Сохранить",my:"Мои сеты",title:"Мои сеты",sub:"Видны только тебе",subSync:"Синхронизируются через Steam на всех устройствах",subLocal:"Хранятся в этом браузере. Войди через Steam — и они будут на всех устройствах",empty:"Пока пусто. Собери сет и нажми «Сохранить» в нижней панели — он появится здесь.",open:"Открыть",del:"Удалить",saved:"Сет сохранён в «Мои сеты»",opened:"Сет открыт",name:"Сет",items:"предм.",confirm:"Удалить этот сет?"},
uk:{saveSet:"Зберегти сет",savedShort:"Збережено ✓",save:"Зберегти",my:"Мої сети",title:"Мої сети",sub:"Бачиш лише ти",subSync:"Синхронізуються через Steam на всіх пристроях",subLocal:"Зберігаються в цьому браузері. Увійди через Steam — і вони будуть на всіх пристроях",empty:"Поки порожньо. Збери сет і натисни «Зберегти» внизу — він з'явиться тут.",open:"Відкрити",del:"Видалити",saved:"Сет збережено в «Мої сети»",opened:"Сет відкрито",name:"Сет",items:"предм.",confirm:"Видалити цей сет?"},
en:{saveSet:"Save set",savedShort:"Saved ✓",save:"Save",my:"My sets",title:"My sets",sub:"Only you can see them",subSync:"Synced via Steam across your devices",subLocal:"Stored in this browser. Sign in with Steam to see them on all devices",empty:"Nothing here yet. Build a set and hit “Save” in the bottom bar — it will show up here.",open:"Open",del:"Delete",saved:"Saved to My sets",opened:"Set opened",name:"Set",items:"items",confirm:"Delete this set?"}};
const t=T[L]||T.en;const K="skinset_saved";
const W="https://auth.skin-set.com";const tok=()=>{try{return localStorage.getItem("skinset_steam")||""}catch(e){return""}};
const raw=()=>{try{const a=JSON.parse(localStorage.getItem(K)||"[]");return Array.isArray(a)?a.filter(x=>x&&typeof x==="object"&&x.id):[]}catch(e){return[]}};
const wraw=a=>{try{localStorage.setItem(K,JSON.stringify(a.sort((x,y)=>(y.ts||0)-(x.ts||0)).slice(0,80)))}catch(e){}};
const load=()=>raw().filter(x=>!x.del&&Array.isArray(x.items));
let pt=0;const push=()=>{const k=tok();if(!k)return;clearTimeout(pt);pt=setTimeout(()=>{fetch(W+"/saved",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({t:k,sets:raw().slice(0,50)})}).catch(()=>{})},600)};
const store=a=>{const ids=new Set(a.map(x=>x.id));const now=Date.now();const old=raw();const out=a.map(x=>{const o=old.find(y=>y.id===x.id);if(!o||JSON.stringify(o)!==JSON.stringify(x))x.u=now;return x});for(const o of old)if(!ids.has(o.id))out.push(o.del?o:{id:o.id,del:1,u:now,ts:o.ts||0});wraw(out);push()};
const merge=r=>{const m=new Map();for(const x of [...raw(),...(Array.isArray(r)?r:[])]){if(!x||!x.id)continue;const o=m.get(x.id);if(!o||(x.u||x.ts||0)>(o.u||o.ts||0))m.set(x.id,x)}wraw([...m.values()])};
function sync(){const k=tok();if(!k)return;fetch(W+"/saved?t="+encodeURIComponent(k)).then(r=>r.ok?r.json():null).then(r=>{if(!r)return;const before=JSON.stringify(raw());merge(r);badge();if(sh&&!sh.hidden)draw();if(JSON.stringify(raw())!==JSON.stringify(r))push()}).catch(()=>{})}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const say=m=>{try{toast(m)}catch(e){}};
function snap(){const it=[];let rub=0;for(const s of active()){const c=current(s.id);if(!c||!c.s)continue;it.push({slot:s.id,n:c.s.weapon+"|"+c.s.skin,img:c.s.img||""});rub+=c.s.priceRub||0}
return{id:Date.now().toString(36),ts:Date.now(),name:"",colors:[...state.colors],preset:state.preset,wearBy:JSON.parse(JSON.stringify(state.wearBy||{})),items:it,rub}}
function openSet(x){const fz={},ex=[];for(const it of x.items){const [w,sk]=it.n.split("|");const s=SKINS.find(q=>q.weapon===w&&q.skin===sk&&q.slot===it.slot)||SKINS.find(q=>q.weapon===w&&q.skin===sk);if(!s)continue;fz[it.slot]=s.i;if(EXTRA_SLOTS.some(e=>e.id===it.slot))ex.push(it.slot)}
const slots=x.items.map(i=>i.slot);state.colors=[...x.colors];state.preset=x.preset;state.wearBy=x.wearBy||{};state.locked={};state.offset={};state.hist={};state.frozen=fz;state.extra=ex;state.hidden=BASE_SLOTS.filter(b=>!slots.includes(b.id)).map(b=>b.id);
try{render()}catch(e){}try{save()}catch(e){}close();say(t.opened);scrollTo({top:0,behavior:"smooth"})}
let sh=null;
function draw(){const a=load();const l=sh.querySelector(".ms-l");sh.querySelector(".ms-h small").textContent=(tok()?t.subSync:t.subLocal)+" · "+a.length;
if(!a.length){l.innerHTML='<div class="ms-e">'+esc(t.empty)+'</div>';return}
l.innerHTML=a.map((x,i)=>{const d=new Date(x.ts).toLocaleDateString(L==="en"?"en-GB":L);const imgs=x.items.slice(0,6).map(it=>it.img?'<img src="'+esc(it.img)+'" alt="" loading="lazy">':'<i></i>').join("");
let pr="";try{pr=x.rub?fmtMoney(x.rub):""}catch(e){}
return'<div class="ms-i" data-i="'+i+'" style="--c0:'+esc((x.colors&&x.colors[0])||"#c4161c")+'"><div class="ms-th">'+imgs+'</div><div class="ms-m"><input value="'+esc(x.name||(t.name+" "+(a.length-i)))+'" maxlength="40" aria-label="name"><small>'+x.items.length+" "+t.items+(pr?' · <em>'+esc(pr)+'</em>':"")+" · "+d+'</small></div><div class="ms-a"><button class="op" type="button">'+esc(t.open)+'</button><button class="dl" type="button" title="'+esc(t.del)+'" aria-label="'+esc(t.del)+'">✕</button></div></div>'}).join("")}
function ensure(){if(sh)return;sh=document.createElement("div");sh.className="ms-sh";sh.hidden=true;
sh.innerHTML='<div class="ms-p" role="dialog" aria-modal="true"><div class="ms-h"><div><b>'+esc(t.title)+'</b><small></small></div><button class="ms-x" type="button" aria-label="×">×</button></div><div class="ms-l"></div></div>';document.body.appendChild(sh);
sh.addEventListener("click",e=>{if(e.target===sh||e.target.closest(".ms-x"))return close();const row=e.target.closest(".ms-i");if(!row)return;const i=+row.dataset.i;const a=load();
if(e.target.closest(".op"))return openSet(a[i]);if(e.target.closest(".dl")){if(confirm(t.confirm)){a.splice(i,1);store(a);draw();badge()}}});
sh.addEventListener("change",e=>{const inp=e.target.closest("input");if(!inp)return;const i=+inp.closest(".ms-i").dataset.i;const a=load();if(a[i]){a[i].name=inp.value.trim().slice(0,40);store(a)}});
sh.addEventListener("keydown",e=>{if(e.key==="Enter"&&e.target.tagName==="INPUT")e.target.blur()});
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&!sh.hidden)close()})}
function show(){ensure();draw();sh.hidden=false;sync()}
function close(){if(sh)sh.hidden=true}
function badge(){const c=load().length;document.querySelectorAll("#msHead .ms-n,.ms-op .ms-n").forEach(n=>n.textContent=c?String(c):"")}
const IC={save:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>',
my:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>'};
function mount(){const sum=document.getElementById("setSum"),langs=document.querySelector(".hud .langs");if(!sum||!langs||typeof state==="undefined"||typeof SKINS==="undefined")return false;if(document.getElementById("msHead"))return true;
const hb=document.createElement("button");hb.type="button";hb.id="msHead";hb.className="ms-hb";hb.setAttribute("aria-label",t.my);hb.innerHTML=IC.save+'<span class="ms-t">'+esc(t.my)+'</span><span class="ms-n"></span>';langs.parentNode.insertBefore(hb,langs);
const sv=document.createElement("button");sv.type="button";sv.id="msSave";sv.className="ms-sv";sv.innerHTML=IC.save+'<span>'+esc(t.saveSet)+'</span>';const row=document.createElement("div");row.className="ms-row";row.appendChild(sv);const op=document.createElement("button");op.type="button";op.className="ms-sv ms-op";op.innerHTML=IC.my+'<span>'+esc(t.my)+'</span><span class="ms-n"></span>';op.addEventListener("click",()=>show());row.appendChild(op);sum.insertAdjacentElement("afterend",row);
sv.addEventListener("click",()=>{const x=snap();if(!x.items.length)return;const a=load();a.unshift(x);store(a.slice(0,50));badge();sv.classList.add("ok");sv.querySelector("span").textContent=t.savedShort;setTimeout(()=>{sv.classList.remove("ok");sv.querySelector("span").textContent=t.saveSet},1400);say(t.saved)});
hb.addEventListener("click",e=>{e.preventDefault();e.stopPropagation();show()});badge();
try{if(/[?&]my=1/.test(location.search))show()}catch(e){}sync();return true}
let n=0;(function go(){if(mount()||++n>60)return;setTimeout(go,150)})();
})()</script>"""


GRID14 = """<style id="grid14-css">
body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,main.wkm,.page.doc),
body:not([data-route="home"])>main:not([class]),body:not([data-route="home"])>main[class=""],
body[data-route="feed"] aside.feed{max-width:1048px!important;width:100%!important;margin-left:auto!important;margin-right:auto!important;padding-left:24px!important;padding-right:24px!important;box-sizing:border-box!important}
body:not([data-route="home"]) main article.wk{max-width:none!important}
body[data-route="feed"] .feed-list{gap:16px!important}
body[data-route="feed"] .fs{display:flex!important;flex-direction:column;padding:0!important;overflow:hidden}
body[data-route="feed"] .fs .row{padding:12px 14px 0!important;margin-bottom:10px!important}
body[data-route="feed"] .fs .thumbs{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:6px!important;padding:0 14px!important}
body[data-route="feed"] .fs .thumbs>div{width:auto!important;min-width:0!important;max-width:none!important;aspect-ratio:auto!important;margin:0!important;height:70px!important;display:grid!important;place-items:center;background:radial-gradient(60% 60% at 50% 60%,color-mix(in srgb,var(--c0) 26%,transparent),transparent 72%),radial-gradient(rgba(255,255,255,.07) 1px,transparent 1.5px) 0 0/8px 8px!important;border:1px solid var(--line)!important;border-bottom:3px solid var(--c0)!important}
body[data-route="feed"] .fs .thumbs>div img{width:86%!important;height:58px!important;object-fit:contain!important;filter:drop-shadow(0 6px 8px rgba(0,0,0,.55))}
body[data-route="feed"] .fs .thumbs>div:first-child{grid-column:1/-1;height:170px!important}
body[data-route="feed"] .fs .thumbs>div:first-child img{width:78%!important;height:150px!important;filter:drop-shadow(0 14px 16px rgba(0,0,0,.65))}
body[data-route="feed"] .fs .nm{padding:10px 14px 14px!important;margin-top:auto}
body[data-route="feed"] .fs .who{font:600 1.05rem/1 var(--hud)!important;letter-spacing:.04em}
body[data-route="blog"] .post-cols{grid-template-columns:minmax(0,1fr) 280px!important;gap:36px!important}
body[data-route="blog"] .post-cols .post-body{max-width:none!important}
body[data-route="blog"] .page.doc>.post-cover,body[data-route="blog"] .page.doc>.lead{max-width:calc(100% - 316px)!important;width:100%!important}
body[data-route="blog"] .post-cover img{max-height:440px;width:auto}
@media(max-width:980px){body[data-route="blog"] .post-cols{grid-template-columns:1fr!important}body[data-route="blog"] .page.doc>.post-cover,body[data-route="blog"] .page.doc>.lead{max-width:none!important}}

/* --- визуал страниц (не конструктор) --- */
body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,aside.feed),body:not([data-route="home"])>main:not([class]){position:relative;isolation:isolate}
:is(body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,body[data-route="feed"] aside.feed),body:not([data-route="home"])>main:not([class])) h2:not(.h1){display:flex;align-items:center;gap:14px}
:is(body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,body[data-route="feed"] aside.feed),body:not([data-route="home"])>main:not([class])) h2:not(.h1)::after{content:"";flex:1;height:1px;min-width:30px;background:var(--line,rgba(255,255,255,.1))}
:is(body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,body[data-route="feed"] aside.feed),body:not([data-route="home"])>main:not([class])) table{border-collapse:collapse;background:rgba(255,255,255,.02);border:1px solid var(--line)}
:is(body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,body[data-route="feed"] aside.feed),body:not([data-route="home"])>main:not([class])) th{background:rgba(255,255,255,.05);font:500 .74rem/1.2 var(--hud)!important;letter-spacing:.12em;text-transform:uppercase;color:var(--soft)}
:is(body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,body[data-route="feed"] aside.feed),body:not([data-route="home"])>main:not([class])) tbody tr{transition:background .15s}:is(body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,body[data-route="feed"] aside.feed),body:not([data-route="home"])>main:not([class])) tbody tr:hover{background:color-mix(in srgb,var(--pick,#c4161c) 9%,transparent)}
:is(body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,body[data-route="feed"] aside.feed),body:not([data-route="home"])>main:not([class])) details{background:rgba(255,255,255,.03);border:1px solid var(--line);border-left:3px solid transparent;transition:border-color .15s,background .15s}
:is(body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,body[data-route="feed"] aside.feed),body:not([data-route="home"])>main:not([class])) details:hover{border-color:var(--line2)}:is(body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,body[data-route="feed"] aside.feed),body:not([data-route="home"])>main:not([class])) details[open]{border-left-color:var(--pick,#c4161c);background:rgba(255,255,255,.05)}
:is(body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,body[data-route="feed"] aside.feed),body:not([data-route="home"])>main:not([class])) :is(.post-card,.fs,.step,.mk,.pp-c,.pc,.li,.iv-card,.mt-card,.card2){box-shadow:0 10px 30px rgba(0,0,0,.25)}
:is(body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,body[data-route="feed"] aside.feed),body:not([data-route="home"])>main:not([class])) :is(.post-card,.step,.mk,.pp-c):hover{box-shadow:0 14px 36px rgba(0,0,0,.4),0 0 0 1px color-mix(in srgb,var(--pick,#c4161c) 40%,transparent)}

html{scrollbar-width:thin;scrollbar-color:#3a3d44 transparent}
*{scrollbar-width:thin;scrollbar-color:#3a3d44 transparent}
::-webkit-scrollbar{width:8px;height:8px}::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:#3a3d44;border:2px solid transparent;background-clip:padding-box}
::-webkit-scrollbar-thumb:hover{background:var(--pick,#c4161c);background-clip:padding-box}
::-webkit-scrollbar-corner{background:transparent}
@media(max-width:600px){body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc),body:not([data-route="home"])>main:not([class]),body[data-route="feed"] aside.feed{padding-left:14px!important;padding-right:14px!important}}
</style>"""


HUD_CSS = r"""<style id="hud-css">
/* CS2 HUD — контентные страницы (сеты, блог, инструменты) */
:root{--hp:rgba(11,12,15,.88);--hl:rgba(255,255,255,.08);--hl2:rgba(255,255,255,.16);--ha:var(--pick,#c4161c);--mono:ui-monospace,"SFMono-Regular","JetBrains Mono",Consolas,monospace}
.hz :is(.eyebrow,.pg-eb){display:inline-flex!important;align-items:center;gap:10px!important;padding:6px 10px 6px 8px!important;margin-bottom:16px!important;border:1px solid var(--hl2)!important;background:rgba(255,255,255,.03)!important;font:600 .7rem/1 var(--mono)!important;letter-spacing:.14em!important;text-transform:uppercase;color:var(--soft)!important}
.hz :is(.eyebrow,.pg-eb)::before{content:""!important;width:8px!important;height:8px!important;margin:0!important;background:var(--ha)!important;box-shadow:0 0 0 3px color-mix(in srgb,var(--ha) 25%,transparent);animation:hzb 1.6s steps(2) infinite}
@keyframes hzb{50%{opacity:.25}}
.hz :is(.eyebrow,.pg-eb) a{color:inherit}
.hz h1{letter-spacing:.03em!important}
.hz{counter-reset:hs}
.hz h2:not(.h1){counter-increment:hs}
.hz h2:not(.h1)::before{content:counter(hs,decimal-leading-zero);flex:none;display:inline-grid;place-items:center;min-width:34px;height:24px;padding:0 6px;border:1px solid color-mix(in srgb,var(--ha) 60%,transparent);color:#ff6b6b;font:700 .72rem/1 var(--mono);letter-spacing:.06em;background:color-mix(in srgb,var(--ha) 10%,transparent)}
.hz :is(details,.step,.kpi,.lst,.fc-card,.iv-tool,.iv-pv,.mk,.lvb,.mx-feat,.mt-msg,.pubwrap,.feed-note){position:relative;background:var(--hp)!important;border:1px solid var(--hl)!important;border-radius:0!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.04)!important}
.hz :is(details,.step,.kpi,.lst,.fc-card,.iv-tool,.iv-pv,.mk,.lvb,.mx-feat,.pubwrap)::after{content:"";position:absolute;inset:-1px;pointer-events:none;border:0;
 background:linear-gradient(var(--ha),var(--ha)) 0 0/12px 2px no-repeat,linear-gradient(var(--ha),var(--ha)) 0 0/2px 12px no-repeat,linear-gradient(var(--hl2),var(--hl2)) 100% 100%/12px 2px no-repeat,linear-gradient(var(--hl2),var(--hl2)) 100% 100%/2px 12px no-repeat}
.hz :is(.step,.kpi,.fc-card,.mk,.post-card,.fs){transition:transform .15s,border-color .15s}
.hz :is(.step,.kpi,.fc-card,.mk):hover{border-color:var(--hl2)!important;transform:translateY(-2px)}
.hz :is(.post-card,.fs){border-radius:0!important}
.hz :is(.post-card,.fs):hover{border-color:color-mix(in srgb,var(--ha) 55%,transparent)!important}
.hz details{margin:0 0 8px!important;padding:0!important}
.hz details>summary{list-style:none;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:15px 18px!important;cursor:pointer;font:600 .92rem/1.3 var(--hud)!important;letter-spacing:.06em;text-transform:uppercase;color:var(--ink)}
.hz details>summary::-webkit-details-marker{display:none}
.hz details>summary::after{content:"+"!important;flex:none;display:grid;place-items:center;width:24px;height:24px;border:1px solid var(--hl2);font:600 1rem/1 var(--mono);color:var(--soft);transform:none!important;background:none!important;position:static!important}
.hz details[open]>summary::after{content:"−"!important;border-color:var(--ha);color:#fff;background:var(--ha)!important}
.hz details[open]{border-color:var(--hl2)!important}
.hz details>:not(summary){padding-left:18px!important;padding-right:18px!important}
.hz details>:last-child:not(summary){padding-bottom:16px!important}
.hz table{border-collapse:collapse!important;background:var(--hp)!important;border:1px solid var(--hl)!important;font-variant-numeric:tabular-nums}
.hz th{background:rgba(255,255,255,.05)!important;color:var(--soft)!important;font:600 .7rem/1.2 var(--mono)!important;letter-spacing:.12em!important;text-transform:uppercase;border-bottom:1px solid var(--hl2)!important}
.hz td{border-bottom:1px solid rgba(255,255,255,.05)!important}
.hz tbody tr:nth-child(even){background:rgba(255,255,255,.018)}
.hz tbody tr:hover{background:rgba(255,255,255,.045)!important;box-shadow:inset 3px 0 0 var(--ha)}
.hz :is(.kpi b,.kpi strong,.lvb b,.mn b,.fc-card output,.pr em,.lst b,.iv-pv b,td){font-variant-numeric:tabular-nums}
.hz :is(.kpi,.lvb .mn,.mn)>:first-child{font-family:var(--mono)}
.hz :is(input[type=text],input[type=search],input[type=number],input:not([type]),select,textarea){background:rgba(0,0,0,.45)!important;border:1px solid var(--hl2)!important;border-radius:0!important;color:var(--ink)!important;font-family:var(--body)!important}
.hz :is(input,select,textarea):focus{outline:none!important;border-color:var(--ha)!important;box-shadow:0 0 0 3px color-mix(in srgb,var(--ha) 22%,transparent)!important}
.hz .lead,.hz .pg-l{border-left:2px solid var(--hl2);padding-left:14px!important}
@media(prefers-reduced-motion:reduce){.hz :is(.eyebrow,.pg-eb)::before{animation:none}}
</style>"""
HUD_JS = """<script id="hud-js">(()=>{const r=document.body.dataset.route;if(r==="home")return;const sel=["main.pg",".page.doc",r==="feed"?"aside.feed":null].filter(Boolean).join(",");const f=()=>document.querySelectorAll(sel).forEach(e=>e.classList.add("hz"));f();document.addEventListener("DOMContentLoaded",f)})()</script>"""


SETMAP_CSS = r"""<style id="sm-css">
.sm{position:relative;margin:4px 0 26px}
.sm-wrap{position:relative;display:grid;grid-template-columns:minmax(0,1fr);gap:10px}
.sm.open .sm-wrap{grid-template-columns:minmax(0,1fr) 380px}
.sm-map{position:relative;height:620px;overflow:hidden;background:#0f1216 url(/img/maps/dust2.jpg) center/cover;border:1px solid #2a2f37}
.sm-map::before{content:"";position:absolute;inset:0;background:rgba(10,12,15,.87);z-index:0}
.sm-map::after{content:"";position:absolute;inset:0;pointer-events:none;z-index:0;background:linear-gradient(rgba(255,255,255,.045) 1px,transparent 1px) 0 0/40px 40px,linear-gradient(90deg,rgba(255,255,255,.045) 1px,transparent 1px) 0 0/40px 40px}
.sm-in{position:absolute;inset:0;z-index:1;transform-origin:50% 50%;transition:transform .25s}
.sm-z{position:absolute;border:1px dashed color-mix(in srgb,var(--c) 70%,transparent);background:color-mix(in srgb,var(--c) 8%,transparent);transition:opacity .2s,background .2s}
.sm-z b{position:absolute;left:8px;top:6px;font:600 .7rem/1 ui-monospace,Consolas,monospace;letter-spacing:.14em;color:var(--c)}
.sm-z span i{font-style:normal}.sm-z span{white-space:nowrap;position:absolute;right:6px;top:5px;font:600 .68rem/1 var(--hud);letter-spacing:.06em;padding:3px 6px;background:var(--c);color:#fff}
.sm-p{position:absolute;z-index:2;transform:translate(-50%,-50%);border-radius:50%;background:var(--c);box-shadow:0 0 0 3px color-mix(in srgb,var(--c) 28%,transparent);border:0;padding:0;cursor:pointer;transition:transform .15s,opacity .2s}
.sm-p:hover{transform:translate(-50%,-50%) scale(1.35);z-index:4}
.sm-p.top{border:2px solid #fff}
.sm-p.on{transform:translate(-50%,-50%) scale(1.5);border:2px solid #fff;box-shadow:0 0 0 7px color-mix(in srgb,var(--c) 35%,transparent),0 0 0 16px color-mix(in srgb,var(--c) 12%,transparent);z-index:5}
.sm-l{position:absolute;z-index:3;transform:translate(14px,-50%);white-space:nowrap;pointer-events:none;font:600 .76rem/1 var(--hud);letter-spacing:.05em;background:rgba(0,0,0,.78);padding:4px 7px;border-left:2px solid var(--c);color:#fff;transition:opacity .2s}
.sm-l.lft{transform:translate(calc(-100% - 14px),-50%);border-left:0;border-right:2px solid var(--c)}
.sm-l em{font-style:normal;color:#ff6b6b;margin-left:5px}
.sm-tip{position:absolute;z-index:6;pointer-events:none;transform:translate(-50%,calc(-100% - 14px));padding:5px 8px;background:#000;border:1px solid var(--c);font:600 .76rem/1.2 var(--hud);white-space:nowrap}
.sm-tip small{display:block;color:#ffd36a;font-size:.7rem}
.sm.sel .sm-z:not(.on),.sm.sel .sm-p:not(.zon),.sm.sel .sm-l:not(.zon){opacity:.18}
.sm.sel .sm-z.on{background:color-mix(in srgb,var(--c) 15%,transparent);border-style:solid}
.sm-hd{position:absolute;left:18px;top:14px;z-index:3;pointer-events:none}
.sm-hd small{font:500 .7rem/1 ui-monospace,Consolas,monospace;letter-spacing:.2em;color:#e6b85c}
.sm-hd p{margin:6px 0 0;color:#9aa1ad;font-size:.84rem;max-width:380px}
.sm-hd .sm-h1{margin:6px 0 0;font:700 2.4rem/1 var(--hud);text-transform:uppercase;letter-spacing:.02em;color:#fff}
body[data-route="feed"] .feed-head{display:none!important}body[data-route="feed"] aside.feed{padding-top:24px!important;margin-top:0!important;min-width:0!important}body[data-route="feed"] .layout{grid-template-columns:minmax(0,1fr)!important}.sm,.sm-wrap,.sm-map{min-width:0}
.sm-sh #feedSort{display:flex;gap:0}.sm-sh .tgl{padding:8px 14px;background:rgba(255,255,255,.04);border:1px solid #2a2f37;color:#9aa1ad;font:600 .72rem/1 var(--hud);letter-spacing:.1em;text-transform:uppercase;cursor:pointer}.sm-sh .tgl.on{background:#c4161c;border-color:#c4161c;color:#fff}
body:not([data-route="home"]) .scene,body:not([data-route="home"]) .scene *{display:none!important}html:has(body:not([data-route="home"])),body:not([data-route="home"]){background:#0b0c0f!important;background-image:none!important}body:not([data-route="home"])::before,body:not([data-route="home"])::after{background:none!important;background-image:none!important}
.sm-ctl{position:absolute;right:12px;top:12px;z-index:3;display:flex;flex-direction:column;gap:4px}
.sm-ctl button{width:34px;height:34px;display:grid;place-items:center;background:rgba(0,0,0,.72);border:1px solid #2a2f37;color:#fff;font:600 1.05rem/1 var(--hud);cursor:pointer}
.sm-ctl button:hover{border-color:#e6b85c}
.sm-flt{position:absolute;left:14px;bottom:14px;z-index:3;display:flex;flex-wrap:wrap;gap:6px}
.sm-flt button{padding:8px 12px;background:rgba(0,0,0,.72);border:1px solid #2a2f37;color:#fff;font:600 .72rem/1 var(--hud);letter-spacing:.1em;text-transform:uppercase;cursor:pointer}
.sm-flt button.on{border-color:#e6b85c;color:#e6b85c}
.sm-hint{position:absolute;right:12px;bottom:14px;z-index:3;font:500 .7rem/1 ui-monospace,Consolas,monospace;color:#9aa1ad;background:rgba(0,0,0,.72);padding:8px 10px;border:1px solid #2a2f37}
.sm-pn{display:none;flex-direction:column;height:620px;background:#111318;border:1px solid var(--c,#c4161c);box-shadow:0 20px 50px rgba(0,0,0,.5)}
.sm.open .sm-pn{display:flex}
.sm-ph{position:relative;padding:14px 16px 12px;border-bottom:1px solid #2a2f37}
.sm-ph small{font:500 .64rem/1 ui-monospace,Consolas,monospace;letter-spacing:.14em;color:var(--c);filter:brightness(1.3)}
.sm-x{position:absolute;right:10px;top:10px;width:30px;height:30px;display:grid;place-items:center;background:none;border:1px solid #2a2f37;color:#fff;font-size:1.1rem;cursor:pointer}
.sm-nm{display:flex;align-items:center;gap:10px;margin-top:10px}
.sm-av{flex:none;width:38px;height:38px;display:grid;place-items:center;background:var(--c);color:#fff;font:700 1.1rem/1 var(--hud);overflow:hidden}.sm-av img{width:100%;height:100%;object-fit:cover}
.sm-nm b{display:block;font:700 1.45rem/1.05 var(--hud);letter-spacing:.03em;word-break:break-all}.sm-nm em{font-style:normal;font-size:.8rem;color:#9aa1ad}
.sm-pal{position:absolute;right:16px;bottom:14px;display:flex;gap:4px}.sm-pal i{width:16px;height:16px;border:1px solid rgba(255,255,255,.25)}
.sm-art{position:relative;flex:none;height:118px;overflow:hidden;background:radial-gradient(55% 70% at 45% 55%,color-mix(in srgb,var(--c) 45%,transparent),transparent 70%)}
.sm-art .k{position:absolute;left:6%;top:4%;width:50%;height:92%;object-fit:contain;transform:rotate(-10deg);filter:drop-shadow(0 14px 14px rgba(0,0,0,.6))}
.sm-art .g{position:absolute;right:8%;top:10%;width:32%;height:80%;object-fit:contain;filter:drop-shadow(0 10px 12px rgba(0,0,0,.6))}
.sm-its{flex:1;min-height:0;overflow:auto;padding:6px 10px}
.sm-it{display:grid;grid-template-columns:54px minmax(0,1fr) auto;gap:10px;align-items:center;padding:3px 8px;margin-bottom:3px;background:rgba(255,255,255,.025);border-left:2px solid var(--r);color:inherit;text-decoration:none}
.sm-it:hover{background:rgba(255,255,255,.06)}
.sm-it img{width:54px;height:34px;object-fit:contain}
.sm-it small{display:block;font:500 .58rem/1.2 ui-monospace,Consolas,monospace;color:#6c7380;letter-spacing:.1em;text-transform:uppercase}
.sm-it b{display:block;font:600 .9rem/1.15 var(--hud);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sm-it em{font:600 .86rem/1 var(--hud);color:#ffd36a;font-style:normal;white-space:nowrap}
.sm-ft{display:grid;grid-template-columns:auto 1fr 38px 38px;gap:6px;align-items:center;padding:10px 12px;border-top:1px solid #2a2f37}
.sm-ft small{display:block;font-size:.58rem;color:#9aa1ad;letter-spacing:.12em;text-transform:uppercase}.sm-ft b{display:block;font:700 1.2rem/1 var(--hud);color:#ffd36a;white-space:nowrap}
.sm-ft a,.sm-ft button{height:38px;display:grid;place-items:center;border:1px solid #2a2f37;background:none;color:#fff;font:600 .74rem/1 var(--hud);letter-spacing:.08em;text-transform:uppercase;text-decoration:none;cursor:pointer}
.sm-ft a.o{background:#c4161c;border-color:#c4161c}.sm-ft .lk{color:#ff6b6b}.sm-ft .lk.on{background:#ff6b6b;color:#111}.sm-ft .ok{border-color:#22c55e;color:#86efac}
.sm-nx{display:flex;justify-content:space-between;align-items:center;padding:6px 8px;border-top:1px solid #2a2f37;font:500 .7rem/1 ui-monospace,Consolas,monospace;color:#9aa1ad}
.sm-nx button{background:none;border:0;color:#cfcac0;font:inherit;padding:6px;cursor:pointer;max-width:42%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.sm-nx button:disabled{opacity:.3}
.sm-lt{margin:26px 0 12px;font:600 1.3rem/1 var(--hud);text-transform:uppercase;letter-spacing:.03em}
.sm-map:fullscreen{height:100vh}
.sm-pn{border:1px solid #2a2f37!important;border-top:1px solid #2a2f37!important}.sm-pn .sm-art{display:none!important}.sm-pn .sm-it{border-bottom:0!important;border-left:0!important}
.sm-r .n{grid-area:n;padding-top:4px}.sm-r b{font-size:1.15rem!important}.sm-r em{font-size:1.2rem!important;padding-top:2px}.sm-r .nm{grid-area:b}.sm-r em{grid-area:e}.sm-r .it{grid-area:i;display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px}.sm-r .it span{width:auto!important;height:54px!important}.sm-r .it img{width:92%!important;height:46px!important}.sm-r .nm{display:flex;flex-direction:column;gap:5px;min-width:0}.sm-r .nm small{display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;font:500 .86rem/1.2 var(--body,system-ui);color:#b9bec8}.sm-r .nm small span{white-space:nowrap}.sm-r .nm small .lk{color:#ff6b6b}.sm-r .pl{display:inline-flex;gap:3px}.sm-r .pl i{width:15px;height:15px;border:1px solid rgba(255,255,255,.25)}

body.sm-open #ny-root{display:none!important}.sm-map{display:none!important}.sm.open .sm-wrap{grid-template-columns:minmax(0,1fr)!important}
.sm-mh{display:block;margin:4px 0 6px}.sm-mh small{font:500 .7rem/1 ui-monospace,Consolas,monospace;letter-spacing:.2em;color:#e6b85c}.sm-mh h1{margin:6px 0 4px;font:700 2.6rem/1 var(--hud);text-transform:uppercase}.sm-mh p{margin:0;color:#9aa1ad;font-size:.92rem}.sm-lh .sm-lt{display:none!important}.sm-lh{margin:16px 0 12px!important;justify-content:flex-end!important}
@media(min-width:901px){.sm-pn{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:2000;width:min(620px,94vw);height:auto;max-height:90vh;box-shadow:0 0 0 100vmax rgba(0,0,0,.7),0 30px 80px rgba(0,0,0,.6)!important}.sm-art{height:120px}.sm-its{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;padding:8px 12px 10px}.sm-it{display:flex;flex-direction:column;gap:2px;padding:8px;margin:0;border-left:0;border-bottom:2px solid var(--r);min-width:0;overflow:hidden}.sm-it>div{min-width:0}.sm-it img{width:100%;height:54px}.sm-it small,.sm-it b{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
@media(max-width:700px){.sm-map{display:none!important}.sm-mh{display:block;margin:4px 0 6px}.sm-mh small{font:500 .7rem/1 ui-monospace,Consolas,monospace;letter-spacing:.2em;color:#e6b85c}.sm-mh h1{margin:6px 0 4px;font:700 2.2rem/1 var(--hud);text-transform:uppercase}.sm-mh p{margin:0;color:#9aa1ad;font-size:.88rem}.sm-lh .sm-lt{display:none}.sm-lh{margin:14px 0 10px!important}}
.sm-nx{display:grid!important;grid-template-columns:1fr auto 1fr;gap:8px;align-items:center;padding:8px 12px!important;border-top:1px solid #2a2f37}
.sm-nx button{display:flex;align-items:center;gap:8px;min-width:0;max-width:none!important;height:44px;padding:0 12px!important;background:rgba(255,255,255,.04)!important;border:1px solid #2a2f37!important;color:#fff!important;cursor:pointer;text-align:left}
.sm-nx button:last-child{justify-content:flex-end;text-align:right}
.sm-nx button:not(:disabled):hover{border-color:var(--c)!important}
.sm-nx button span{display:flex;flex-direction:column;gap:2px;min-width:0}.sm-nx button small{font:500 .58rem/1 ui-monospace,Consolas,monospace;letter-spacing:.12em;text-transform:uppercase;color:#6c7380}
.sm-nx button span{font:600 .86rem/1.1 var(--hud);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sm-nx button svg{flex:none;color:var(--c)}.sm-nx button:disabled{opacity:.3!important}
.sm-nx em{font:500 .7rem/1 ui-monospace,Consolas,monospace;color:#9aa1ad;font-style:normal}
.sm-ft .lk,.sm-ft .sh{display:grid;place-items:center}.sm-ft .lk{color:#9aa1ad;background:transparent!important;border:1px dashed #4a515e!important}.sm-ft .lk:hover{color:#ff6b6b;border-color:#ff6b6b!important}.sm-ft .lk.on{background:#e0242e!important;border:1px solid #e0242e!important;color:#fff;box-shadow:0 0 18px rgba(224,36,46,.55)}.sm-ft .lk.pop svg{animation:smPop .35s ease-out}@keyframes smPop{0%{transform:scale(.6)}60%{transform:scale(1.35)}100%{transform:scale(1)}}.sm-ft .sh{color:#cfcac0}

body[data-route="feed"] #feed{display:none!important}
.sm-lt::before{display:none!important}.sm-lh{display:flex;justify-content:space-between;align-items:center;margin:26px 0 12px}.sm-lh .sm-lt{margin:0}.sm-lh span{font:500 .74rem/1 ui-monospace,Consolas,monospace;color:#9aa1ad}
.sm-rows{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.sm-r{display:grid;grid-template-columns:28px minmax(0,1fr) auto;grid-template-areas:"n b e" "i i i";row-gap:14px!important;padding:16px 18px!important;align-items:start!important;gap:12px;align-items:center;padding:10px 14px;background:transparent;border:1px solid #2a2f37;border-left:3px solid var(--c);color:inherit;text-align:left;cursor:pointer;font:inherit;transition:background .15s,border-color .15s}
.sm-r:hover{background:transparent;border-color:#3a404b;border-left-color:var(--c)}
.sm-r .n{font:600 .8rem/1 ui-monospace,Consolas,monospace;color:#6c7380}
.sm-r b{font:600 .98rem/1.1 var(--hud);letter-spacing:.03em;text-transform:uppercase;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sm-r .it{display:flex;gap:3px;min-width:0;overflow:hidden}.sm-r .it span{flex:none;width:52px;height:40px;display:grid;place-items:center;background:rgba(255,255,255,.035)}.sm-r .it img{width:48px;height:34px;object-fit:contain}
.sm-r em{font:600 1rem/1 var(--hud);color:#ffd36a;font-style:normal;white-space:nowrap}
.sm-more{grid-column:1/-1;padding:12px;background:none;border:1px dashed #3a404b;color:#9aa1ad;font:600 .8rem/1 var(--hud);letter-spacing:.14em;text-transform:uppercase;cursor:pointer}
@media(max-width:700px){.sm-r{padding:12px 12px!important;row-gap:10px!important}.sm-r .nm small{font-size:.76rem!important;gap:4px 10px!important}.sm-r .pl i{width:12px!important;height:12px!important}.sm-rows{grid-template-columns:minmax(0,1fr);gap:6px}.sm-r{grid-template-columns:22px minmax(0,1fr) auto;grid-template-areas:"n b e" "i i i";gap:6px 8px;padding:8px 10px}.sm-r .n{grid-area:n;font-size:.68rem}.sm-r .nm{grid-area:b}.sm-r b{font-size:.92rem}.sm-r em{grid-area:e;font-size:.92rem}.sm-r .it{grid-area:i;display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px}.sm-r .it span{width:auto;height:44px}.sm-r .it img{width:96%;height:38px}}
body.sm-open #tgb,body.sm-open .tgb{display:none!important}
.sm-lead{margin:-6px 0 12px;color:var(--soft);font-size:.9rem}
@media(max-width:700px){.sm-lh{flex-wrap:wrap;gap:10px}.sm-lh .sm-lt{font-size:1.2rem}.sm-z .sm-zt{display:none!important}.sm-l{display:none}.sm-z b{font-size:.5rem}}
@media(max-width:900px){.sm.open .sm-wrap{grid-template-columns:minmax(0,1fr)}.sm-map{height:560px}.sm-in{top:74px;bottom:52px;height:auto}.sm-hd{left:12px;top:10px}.sm-p{width:12px!important;height:12px!important}.sm-l{font-size:.62rem;padding:3px 5px}.sm-flt{left:8px;right:8px;bottom:8px;flex-wrap:nowrap;overflow-x:auto}.sm-flt button{flex:none;padding:8px 10px;font-size:.66rem}.sm-ctl{right:8px;top:8px;flex-direction:row}.sm-ctl button{width:30px;height:30px}.sm-ctl [data-fs]{display:none}.sm-hd .sm-h1{font-size:1.6rem}.sm-z span{font-size:.56rem;padding:2px 4px}.sm-z b{font-size:.56rem}
.sm-pn{position:fixed;left:0;right:0;bottom:0;top:auto;z-index:2000;height:auto;max-height:88vh;border:0;border-top:3px solid var(--c);padding-bottom:env(safe-area-inset-bottom,0px);animation:smUp .22s ease-out;box-shadow:0 0 0 100vmax rgba(0,0,0,.65)!important}
@keyframes smUp{from{transform:translateY(100%)}to{transform:none}}
body.sm-open aside.feed{isolation:auto!important}
.sm-ph{padding:16px 14px 10px;border:0}.sm-ph::before{content:"";position:absolute;left:50%;top:6px;width:40px;height:4px;margin-left:-20px;background:#3a404b}
.sm-nm{margin-top:6px}.sm-nm b{font-size:1.2rem}.sm-av{width:32px;height:32px;font-size:.95rem}.sm-pal{bottom:12px}.sm-x{top:12px}
.sm-art{display:none}
.sm-its{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;padding:4px 12px 10px;align-content:start}
.sm-it{display:flex;flex-direction:column;gap:2px;padding:6px;margin:0;background:rgba(255,255,255,.035);border-left:0;border-bottom:2px solid var(--r)}
.sm-it{min-width:0;overflow:hidden;align-items:stretch;text-align:left}.sm-it>div{min-width:0;width:100%}.sm-it small,.sm-it b{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.sm-it img{width:100%;height:46px}.sm-it small{font-size:.5rem}.sm-it b{font-size:.74rem}.sm-it em{font-size:.74rem}
.sm-ft{grid-template-columns:auto 1fr 40px 40px;padding:8px 12px}.sm-ft b{font-size:1.05rem}.sm-nx{padding:4px 8px}body.sm-open #gwb,body.sm-open .tgb,body.sm-open #tgb,body.sm-open .hud,body.sm-open #ny-root{display:none!important}.sm-pn{z-index:99999!important}
.sm-hd p{display:none}.sm-hint{display:none}.sm-l{font-size:.66rem}}
</style>"""

SETMAP_JS = r"""<script id="sm-js">(()=>{if(document.body.dataset.route!=="feed")return;
const ZN=[{k:"red",n:"A SITE",t:"Красные",c:"#d0202a",x:73,y:37},{k:"blue",n:"B SITE",t:"Синие",c:"#2f5fe0",x:5,y:28},{k:"purple",n:"MID",t:"Фиолетовые",c:"#7a3ad0",x:31,y:36},{k:"gold",n:"LONG",t:"Золото и оранж",c:"#d9a520",x:66,y:64},{k:"green",n:"T SPAWN",t:"Зелёные",c:"#1f9d5b",x:40,y:66},{k:"pink",n:"CT",t:"Розовые",c:"#e0479a",x:10,y:60},{k:"teal",n:"SHORT",t:"Бирюза",c:"#0fb5b9",x:64,y:8},{k:"mono",n:"TUNNELS",t:"Ч/Б и серые",c:"#9aa0aa",x:38,y:4}].map(z=>Object.assign(z,{w:19,h:23}));
const hsl=h=>{const n=parseInt((h||"#888").slice(1),16);let r=(n>>16&255)/255,g=(n>>8&255)/255,b=(n&255)/255;const mx=Math.max(r,g,b),mn=Math.min(r,g,b),l=(mx+mn)/2;let H=0,S=0;if(mx!==mn){const d=mx-mn;S=l>.5?d/(2-mx-mn):d/(mx+mn);H=mx===r?(g-b)/d+(g<b?6:0):mx===g?(b-r)/d+2:(r-g)/d+4;H*=60}return[H,S,l]};
const zoneOf=f=>{const cs=(f.colors||[]).filter(Boolean);let pick=cs[0]||"#888";for(const c of cs){const[,s,l]=hsl(c);if(s>.25&&l>.12&&l<.9){pick=c;break}}const[h,s,l]=hsl(pick);if(s<.25||l<.12||l>.9)return"mono";if(h<15||h>=345)return"red";if(h<65)return"gold";if(h<165)return"green";if(h<200)return"teal";if(h<255)return"blue";if(h<295)return"purple";return"pink"};
const hash=s=>{let h=2166136261;for(const ch of String(s))h=Math.imul(h^ch.charCodeAt(0),16777619);return(h>>>0)/4294967295};
const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const skin=it=>{if(typeof SKINS==="undefined")return null;if(it.n){const k=SKINS.find(x=>(x.weapon.replace("★ ","")+" | "+x.skin)===it.n);if(k)return k}return SKINS[it.i]||null};
const LBL={knife:"Нож",gloves:"Перчатки",ak:"AK-47",m4:"M4A4",m4s:"M4A1-S",awp:"AWP",deagle:"Desert Eagle",usp:"USP-S",glock:"Glock-18"};
const RC=t=>["#b0c3d9","#5e98d9","#4b69ff","#8847ff","#d32ce6","#eb4b4b","#e4ae39"][Math.max(0,Math.min(6,(t||3)+1))];
const money=r=>{try{return fmtMoney(r)}catch(e){return Math.round(r).toLocaleString("ru-RU")+" ₽"}};
const sum=f=>(f.items||[]).reduce((a,it)=>{const s=skin(it);return a+((s&&s.priceRub)||0)},0);
const feedEl=document.getElementById("feed");if(!feedEl)return;
const root=document.createElement("section");root.className="sm";
root.innerHTML='<div class="sm-wrap"><div class="sm-map"><div class="sm-in"></div><div class="sm-hd"><small></small><h1 class="sm-h1">Сеты игроков</h1><p>Сеты разложены по зонам карты по цвету. Нажми на точку, чтобы посмотреть сет.</p></div><div class="sm-ctl"><button data-z="1" aria-label="Приблизить">+</button><button data-z="-1" aria-label="Отдалить">−</button><button data-fs aria-label="Во весь экран">⤢</button></div><div class="sm-flt"><button class="on" data-f="all">Все</button><button data-f="top">Топ-10</button><button data-f="new">Новые</button><button data-f="cheap">До 50 000 ₽</button></div><div class="sm-hint">наведи на точку — увидишь ник</div></div><aside class="sm-pn" aria-live="polite"></aside></div><div class="sm-mh"><small></small><h1>Сеты игроков</h1><p>Сеты, которые собрали игроки. Нажми на сет, чтобы посмотреть все предметы.</p></div><div class="sm-lh"><h2 class="sm-lt">Все сеты списком</h2><span class="sm-sh"><b class="sm-so" hidden></b></span></div><div class="sm-rows"></div>';
feedEl.parentNode.insertBefore(root,feedEl);{const so=document.getElementById("feedSort"),sh=root.querySelector(".sm-sh");if(so&&sh)sh.appendChild(so)}
const map=root.querySelector(".sm-map"),inn=root.querySelector(".sm-in"),pn=root.querySelector(".sm-pn");
let LIST=[],FLT="all",ZOOM=1,SEL=null,sig="";
const visible=()=>{let a=LIST.slice();if(FLT==="top")a=a.slice().sort((x,y)=>(y.likes||0)-(x.likes||0)).slice(0,10);if(FLT==="new")a=a.filter(f=>Date.now()-(f.createdAt||0)<7*864e5);if(FLT==="cheap")a=a.filter(f=>sum(f)<=50000);return a};
function draw(){const all=typeof FEED!=="undefined"?FEED.filter(f=>f&&!f._demo&&f.items&&f.items.length):[];LIST=all;const vis=visible();const byZ={};ZN.forEach(z=>byZ[z.k]=[]);all.forEach(f=>{f._z=zoneOf(f);(byZ[f._z]||byZ.mono).push(f)});
root.querySelector(".sm-mh small").textContent=root.querySelector(".sm-hd small").textContent="DUST II · "+all.length+" "+(all.length%10===1&&all.length%100!==11?"СЕТ":(all.length%10>=2&&all.length%10<=4&&(all.length%100<10||all.length%100>=20))?"СЕТА":"СЕТОВ");
let h="";for(const z of ZN){const n=byZ[z.k].length;h+='<div class="sm-z" data-z="'+z.k+'" style="--c:'+z.c+';left:'+z.x+'%;top:'+z.y+'%;width:'+z.w+'%;height:'+z.h+'%"><b>'+z.n+'</b><span><i class="sm-zt">'+z.t+' · </i>'+n+'</span></div>'}
for(const z of ZN){const fs=byZ[z.k].filter(f=>vis.includes(f));const top=fs.slice().sort((a,b)=>(b.likes||0)-(a.likes||0))[0];
const cols=Math.max(1,Math.ceil(Math.sqrt(fs.length*1.2))),rws=Math.max(1,Math.ceil(fs.length/cols));fs.forEach((f,i)=>{const id=f._id||String(i);const cx=i%cols,cy=Math.floor(i/cols);const cw=(z.w-4)/cols,ch=(z.h-12)/rws;const px=z.x+2+cw*(cx+.2+hash(id+"x")*.6),py=z.y+9+ch*(cy+.2+hash(id+"y")*.6);const sz=14;
h+='<button class="sm-p'+(f===top?" top":"")+(SEL===f?" on":"")+(SEL&&SEL._z===z.k?" zon":"")+'" data-id="'+esc(id)+'" style="--c:'+z.c+';left:'+px+'%;top:'+py+'%;width:'+sz+'px;height:'+sz+'px" aria-label="'+esc(f.name||"Игрок")+'"></button>';
if(f===top)h+='<span class="sm-l'+(SEL&&SEL._z===z.k?" zon":"")+(px>78?" lft":"")+'" style="--c:'+z.c+';left:'+px+'%;top:'+py+'%">'+esc((f.name||"Игрок").slice(0,16))+'<em>♥'+(f.likes||0)+'</em></span>'})}
inn.innerHTML=h;root.classList.toggle("sel",!!SEL);rows(vis);if(SEL)inn.querySelectorAll('.sm-z[data-z="'+SEL._z+'"]').forEach(e=>e.classList.add("on"));inn.style.transform="scale("+ZOOM+")"}
const AGO=f=>{const d=Date.now()-(f.createdAt||0),h=Math.floor(d/36e5);return h<1?"только что":h<24?h+" ч назад":Math.floor(h/24)+" д назад"};let SHOW=24,ORD=[];function rows(vis){const el=root.querySelector(".sm-rows");if(!el)return;const so=(typeof FEED_SORT!=="undefined"&&FEED_SORT==="new")?"new":"top";root.querySelector(".sm-so").textContent=so==="new"?"новые":"лайки";
const a=vis.slice();if(so==="new")a.sort((x,y)=>(y.createdAt||0)-(x.createdAt||0));else a.sort((x,y)=>((y.likes||0)-(x.likes||0))||((y.createdAt||0)-(x.createdAt||0)));
ORD=a;el.innerHTML=a.slice(0,SHOW).map((f,i)=>{const z=ZN.find(q=>q.k===f._z)||ZN[0];const th=(f.items||[]).slice(0,5).map(it=>{const k=skin(it);return'<span>'+(k&&k.img?'<img src="'+esc(k.img)+'" alt="" loading="lazy">':"")+'</span>'}).join("");
return'<button class="sm-r" data-id="'+esc(f._id||"")+'" style="--c:'+z.c+'"><span class="n">'+String(i+1).padStart(2,"0")+'</span><span class="nm"><b>'+esc(f.name||"Игрок")+'</b><small><i class="pl">'+(f.colors||[]).slice(0,2).map(c=>'<i style="background:'+esc(c)+'"></i>').join("")+'</i><span>'+z.t+'</span><span class="lk">♥ '+(f.likes||0)+'</span><span>'+AGO(f)+'</span></small></span><span class="it">'+th+'</span><em>'+money(sum(f))+'</em></button>'}).join("")+(a.length>SHOW?'<button class="sm-more">Показать ещё '+(a.length-SHOW)+'</button>':"")}
root.addEventListener("click",e=>{const r=e.target.closest(".sm-r");if(r){const f=LIST.find(x=>(x._id||"")===r.dataset.id);if(f){openSet(f);root.scrollIntoView({behavior:"smooth",block:"start"})}return}if(e.target.closest(".sm-more")){SHOW+=24;draw()}});
document.addEventListener("click",e=>{if(e.target.closest("#feedSort"))setTimeout(draw,50)});
function zoneList(f){return ORD.length&&ORD.includes(f)?ORD:LIST}
const HF='<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor"><path d="M12 21s-7.5-4.6-9.6-9.4C.9 8.2 3 4.5 6.6 4.5c2.1 0 3.7 1.2 4.4 2.6h2c.7-1.4 2.3-2.6 4.4-2.6 3.6 0 5.7 3.7 4.2 7.1C19.5 16.4 12 21 12 21z"/></svg>',HO='<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"><path d="M12 20s-7-4.3-9-8.8C1.6 8 3.6 5 6.8 5c2 0 3.5 1.1 4.2 2.4h2C13.7 6.1 15.2 5 17.2 5c3.2 0 5.2 3 3.8 6.2-2 4.5-9 8.8-9 8.8z"/></svg>';
function openSet(f){SEL=f;const z=ZN.find(q=>q.k===f._z)||ZN[0];const zl=zoneList(f),pos=zl.indexOf(f);
const its=(f.items||[]).map(it=>({it,s:skin(it)})).filter(x=>x.s);const kn=its.find(x=>x.it.slot==="knife"),gl=its.find(x=>x.it.slot==="gloves");
const idx=FEED.indexOf(f);const ago=(()=>{const d=Date.now()-(f.createdAt||0);const hh=Math.floor(d/36e5);return hh<1?"только что":hh<24?hh+" ч назад":Math.floor(hh/24)+" д назад"})();
const liked=(()=>{try{return JSON.parse(localStorage.getItem("skinset_liked")||"[]").includes(f._id)}catch(e){return false}})();
pn.style.setProperty("--c",z.c);
pn.innerHTML='<div class="sm-ph"><button class="sm-x" aria-label="Закрыть">×</button><small>Сет '+(pos+1)+' из '+zl.length+'</small><div class="sm-nm"><span class="sm-av">'+(f._ava?'<img src="'+esc(f._ava)+'" alt="">':esc((f.name||"И")[0].toUpperCase()))+'</span><div><b>'+esc(f.name||"Игрок")+'</b><em>♥ '+(f.likes||0)+' · '+ago+'</em></div></div><div class="sm-pal">'+(f.colors||[]).slice(0,2).map(c=>'<i style="background:'+esc(c)+'"></i>').join("")+'</div></div>'
+'<div class="sm-art">'+(kn&&kn.s.img?'<img class="k" src="'+esc(kn.s.img)+'" alt="">':"")+(gl&&gl.s.img?'<img class="g" src="'+esc(gl.s.img)+'" alt="">':"")+'</div>'
+'<div class="sm-its">'+its.map(({it,s})=>'<div class="sm-it" style="--r:'+RC(s.tier)+'">'+(s.img?'<img src="'+esc(s.img)+'" alt="" loading="lazy">':'<i></i>')+'<div><small>'+esc(LBL[it.slot]||s.weapon.replace("★ ",""))+'</small><b title="'+esc(s.skin)+'">'+esc(s.skin)+'</b></div><em>'+(s.priceRub?money(s.priceRub):"—")+'</em></div>').join("")+'</div>'
+'<div class="sm-ft"><div><small>Весь сет</small><b>≈ '+money(sum(f))+'</b></div><a class="o" href="/?s='+encodeURIComponent(f._id||"")+'&a=view">Открыть</a><button class="lk'+(liked?" on":"")+'" aria-label="Лайк">'+(liked?HF:HO)+'</button><button class="sh" aria-label="Скопировать ссылку"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.1 0l3-3a5 5 0 0 0-7.1-7.1l-1.2 1.2"/><path d="M14 11a5 5 0 0 0-7.1 0l-3 3a5 5 0 0 0 7.1 7.1l1.2-1.2"/></svg></button></div>'
+'<div class="sm-nx"><button data-nx="-1" '+(pos<=0?"disabled":"")+'><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg><span><small>Назад</small>'+esc(pos>0?(zl[pos-1].name||"Игрок"):"—")+'</span></button><em>'+(pos+1)+' / '+zl.length+'</em><button data-nx="1" '+(pos>=zl.length-1?"disabled":"")+'><span><small>Вперёд</small>'+esc(pos<zl.length-1?(zl[pos+1].name||"Игрок"):"—")+'</span><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg></button></div>';
root.classList.add("open");document.body.classList.add("sm-open");draw();
pn.querySelector(".sm-x").onclick=close;
pn.querySelectorAll("[data-nx]").forEach(b=>b.onclick=()=>{const n=zl[pos+(+b.dataset.nx)];if(n)openSet(n)});
pn.querySelector(".lk").onclick=async e=>{e.preventDefault();e.stopPropagation();const lb=e.currentTarget;const id=f._id;if(!id)return;let L_;try{L_=LIKED}catch(x){L_=new Set(JSON.parse(localStorage.getItem("skinset_liked")||"[]"))}const un=L_.has(id);if(un)L_.delete(id);else L_.add(id);try{localStorage.setItem("skinset_liked",JSON.stringify([...L_].slice(-500)))}catch(x){}f.likes=Math.max(0,(f.likes||0)+(un?-1:1));lb.classList.toggle("on",!un);lb.innerHTML=un?HO:HF;lb.classList.remove("pop");void lb.offsetWidth;if(!un)lb.classList.add("pop");pn.querySelector(".sm-nm em").textContent="♥ "+(f.likes||0)+" · "+ago;const cd=feedEl.querySelector('[data-like="'+id+'"]');if(cd){cd.classList.toggle("on",!un);if(cd.lastChild)cd.lastChild.textContent=f.likes}draw();try{await fbLike(id,un?-1:1)}catch(x){console.warn(x)}};
pn.querySelector(".sh").onclick=e=>{const u=location.origin+"/?s="+encodeURIComponent(f._id||"");const done=()=>{const bt=e.currentTarget||e.target.closest("button");bt.classList.add("ok");bt.innerHTML='<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';setTimeout(()=>{bt.classList.remove("ok");bt.innerHTML='<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.1 0l3-3a5 5 0 0 0-7.1-7.1l-1.2 1.2"/><path d="M14 11a5 5 0 0 0-7.1 0l-3 3a5 5 0 0 0 7.1 7.1l1.2-1.2"/></svg>'},1400)};try{navigator.clipboard.writeText(u).then(done,done)}catch(x){done()}};
if(innerWidth<=900)document.body.style.overflow="hidden"}
function close(){SEL=null;root.classList.remove("open");document.body.classList.remove("sm-open");document.body.style.overflow="";draw()}
inn.addEventListener("click",e=>{const p=e.target.closest(".sm-p");if(p){const f=LIST.find(x=>(x._id||"")===p.dataset.id);if(f)openSet(f);return}if(SEL)close()});
let tip=null;inn.addEventListener("mouseover",e=>{const p=e.target.closest(".sm-p");if(!p)return;const f=LIST.find(x=>(x._id||"")===p.dataset.id);if(!f)return;tip=tip||document.createElement("div");tip.className="sm-tip";tip.style.setProperty("--c",p.style.getPropertyValue("--c"));tip.style.left=p.style.left;tip.style.top=p.style.top;tip.innerHTML=esc(f.name||"Игрок")+' <span style="color:#ff6b6b">♥'+(f.likes||0)+'</span><small>≈ '+money(sum(f))+'</small>';inn.appendChild(tip)});
inn.addEventListener("mouseout",e=>{if(tip&&e.target.closest(".sm-p"))tip.remove()});
root.querySelector(".sm-ctl").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;if(b.dataset.fs!=null){try{document.fullscreenElement?document.exitFullscreen():map.requestFullscreen()}catch(x){}return}ZOOM=Math.max(1,Math.min(2.5,ZOOM+(+b.dataset.z)*.5));inn.style.transform="scale("+ZOOM+")"});
let drag=null;map.addEventListener("pointerdown",e=>{if(ZOOM<=1||e.target.closest("button"))return;drag={x:e.clientX,y:e.clientY,o:(inn.style.transformOrigin||"50% 50%").split(" ").map(parseFloat)}});
addEventListener("pointermove",e=>{if(!drag)return;const r=map.getBoundingClientRect();const ox=drag.o[0]-(e.clientX-drag.x)/r.width*100/ZOOM,oy=drag.o[1]-(e.clientY-drag.y)/r.height*100/ZOOM;inn.style.transformOrigin=Math.max(0,Math.min(100,ox))+"% "+Math.max(0,Math.min(100,oy))+"%"});addEventListener("pointerup",()=>drag=null);
root.querySelector(".sm-flt").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;FLT=b.dataset.f;root.querySelectorAll(".sm-flt button").forEach(x=>x.classList.toggle("on",x===b));draw()});
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&SEL)close()});document.addEventListener("click",e=>{if(SEL&&!e.target.closest(".sm-pn")&&!e.target.closest(".sm-p")&&!e.target.closest(".sm-r"))close()},true);
setInterval(()=>{if(typeof FEED==="undefined")return;const s=FEED.length+":"+(window.PRICES?1:0)+":"+(typeof SKINS!=="undefined"?SKINS.filter(x=>x.priceRub).length:0)+":"+(typeof CUR!=="undefined"&&CUR?CUR.sym:"")+":"+FEED.map(f=>(f._id||"")+(f.likes||0)).join(",");if(s!==sig){sig=s;draw()}},700);
})()</script>"""


BT_T = {
 "ru": ("Выпуск", "Всё о скинах CS2", "материалов", "Главная тема", "Читать статью", "Ещё в номере", "Все статьи", "мин чтения", "Рынок", "цены обновляются каждые 4 часа", ["янв","фев","мар","апр","мая","июн","июл","авг","сен","окт","ноя","дек"]),
 "en": ("Issue", "All about CS2 skins", "articles", "Top story", "Read article", "More in this issue", "All articles", "min read", "Market", "prices update every 4 hours", ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]),
 "de": ("Ausgabe", "Alles über CS2-Skins", "Artikel", "Top-Thema", "Artikel lesen", "Mehr in dieser Ausgabe", "Alle Artikel", "Min. Lesezeit", "Markt", "Preise alle 4 Stunden aktualisiert", ["Jan","Feb","Mär","Apr","Mai","Jun","Jul","Aug","Sep","Okt","Nov","Dez"]),
 "pt": ("Edição", "Tudo sobre skins de CS2", "artigos", "Destaque", "Ler artigo", "Mais nesta edição", "Todos os artigos", "min de leitura", "Mercado", "preços atualizados a cada 4 horas", ["jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"]),
 "tr": ("Sayı", "CS2 skinleri hakkında her şey", "makale", "Manşet", "Makaleyi oku", "Bu sayıda ayrıca", "Tüm makaleler", "dk okuma", "Piyasa", "fiyatlar 4 saatte bir güncellenir", ["Oca","Şub","Mar","Nis","May","Haz","Tem","Ağu","Eyl","Eki","Kas","Ara"]),
 "pl": ("Wydanie", "Wszystko o skinach CS2", "artykułów", "Temat numeru", "Czytaj artykuł", "Więcej w tym numerze", "Wszystkie artykuły", "min czytania", "Rynek", "ceny aktualizowane co 4 godziny", ["sty","lut","mar","kwi","maj","cze","lip","sie","wrz","paź","lis","gru"]),
}
BT_CSS = """<style id="bt-css">
body[data-route="blog"] .page.doc.bt>.eyebrow,body[data-route="blog"] .page.doc.bt>h1:not(.bt-h),body[data-route="blog"] .page.doc.bt>.lead{display:none!important}
.bt-mast{text-align:center;padding:10px 0 0}.bt-mast small{font:600 .72rem/1 ui-monospace,Consolas,monospace;letter-spacing:.22em;color:#e6b85c;text-transform:uppercase}
.bt-h{margin:8px 0 0!important;font:700 clamp(2.6rem,8vw,5.2rem)/.95 var(--hud)!important;text-transform:uppercase;letter-spacing:.04em!important;text-shadow:none!important}.bt-h::after{display:none!important}.bt-h span{color:#c4161c}
.bt-rule{display:flex;justify-content:space-between;gap:12px;margin-top:10px;padding:8px 0;border-top:1px solid #f3f1ea;border-bottom:1px solid #3a3d44;font:500 .7rem/1.3 ui-monospace,Consolas,monospace;color:#9aa1ad;letter-spacing:.08em;text-transform:uppercase}
.bt-rule b{color:#f3f1ea;font-weight:500}.bt-rule i{font-style:normal;color:#6fe3a3}
.bt-sec{display:flex;overflow-x:auto;border-bottom:0;margin-top:14px;border-top:1px solid #3a3d44;scrollbar-width:none}.bt-sec::-webkit-scrollbar{display:none}
.bt-sec button{flex:none;padding:11px 16px;background:none;border:0;border-right:1px solid #23252b;color:#9aa1ad;font:600 .78rem/1 var(--hud);letter-spacing:.12em;text-transform:uppercase;cursor:pointer}.bt-sec button:hover{color:#fff}.bt-sec button.on{color:#fff;box-shadow:inset 0 -3px 0 #c4161c}
.bt-tick{display:flex;gap:26px;margin-top:16px;padding:10px 14px;background:#121317;border:1px solid #23252b;font:500 .78rem/1 ui-monospace,Consolas,monospace;color:#9aa1ad;overflow:hidden;white-space:nowrap;text-decoration:none}
.bt-tick[hidden]{display:none}.bt-tick span:first-child{color:#c4161c;font-weight:700}.bt-tick b{color:#f3f1ea;font-weight:500}.bt-tick .u{color:#6fe3a3;font-style:normal}.bt-tick .d{color:#ff6b6b;font-style:normal}
.bt-pg{display:grid;grid-template-columns:2fr 1fr 1fr;margin-top:18px}.bt-col{padding:0 18px;border-right:1px solid #23252b;min-width:0}.bt-col:first-child{padding-left:0}.bt-col:last-child{border:0;padding-right:0}
.bt a{color:inherit;text-decoration:none}
.bt-ar{position:relative;display:grid;place-items:center;background:radial-gradient(55% 65% at 50% 55%,color-mix(in srgb,var(--c0) 40%,transparent),transparent 72%),radial-gradient(rgba(255,255,255,.07) 1px,transparent 1.5px) 0 0/8px 8px,#121317;border:1px solid #23252b;border-bottom:3px solid var(--c0);overflow:hidden}
.bt-ar img{position:absolute;left:13%;top:8%;width:74%;height:84%;max-width:none;max-height:none;object-fit:contain;filter:drop-shadow(0 18px 18px rgba(0,0,0,.6));transition:transform .25s}
.bt a:hover .bt-ar img{transform:scale(1.05) rotate(-2deg)}
.bt-k{font:600 .66rem/1 ui-monospace,Consolas,monospace;letter-spacing:.16em;text-transform:uppercase;color:color-mix(in srgb,var(--c0) 70%,#fff)}
.bt-lead .bt-ar{height:300px}.bt-lead .bt-k{display:block;margin-top:14px}.bt-lead h2{margin:12px 0 8px!important;padding:0!important;font:700 clamp(1.6rem,3vw,2.3rem)/1.04 var(--hud)!important;text-transform:uppercase}.bt-lead h2::before,.bt-lead h2::after{display:none!important}
.bt-lead p{margin:0;color:#b9b4a7;font-size:1rem;line-height:1.6}.bt-lead p::first-letter{float:left;font:700 3.2rem/.85 var(--hud);color:#c4161c;margin:4px 8px 0 0}
.bt-meta{margin-top:12px;font:500 .72rem/1 ui-monospace,Consolas,monospace;color:#6c7380;letter-spacing:.08em}
.bt-cta{display:inline-flex;margin-top:14px;height:40px;align-items:center;padding:0 16px;background:#c4161c;color:#fff;font:600 .8rem/1 var(--hud);letter-spacing:.1em;text-transform:uppercase;clip-path:polygon(8px 0,100% 0,100% calc(100% - 8px),calc(100% - 8px) 100%,0 100%,0 8px)}
.bt-it{display:block;padding:0 0 14px;margin-bottom:14px;border-bottom:1px solid #23252b}.bt-col .bt-it:last-child{border:0;margin-bottom:0}
.bt-it b{display:block;margin:6px 0;font:600 1.1rem/1.18 var(--hud);transition:color .15s}.bt-it:hover b,.bt-lead:hover h2{color:#ff6b6b}.bt-it p{margin:0;font-size:.84rem;line-height:1.5;color:#9aa1ad}.bt-it .bt-ar{height:110px;margin-bottom:10px}
.bt-hl{margin-top:22px;padding-top:14px;border-top:1px solid #3a3d44}.bt-hl h3{margin:0 0 14px!important;font:700 1.1rem/1 var(--hud)!important;letter-spacing:.14em;text-transform:uppercase;color:#e6b85c}.bt-hl h3::before,.bt-hl h3::after{display:none!important}
.bt-row{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:22px 0}.bt-row .bt-it{padding:0 16px;margin:0;border:0;border-right:1px solid #23252b}.bt-row .bt-it:nth-child(4n+1){padding-left:0}.bt-row .bt-it:nth-child(4n){border:0;padding-right:0}
.bt [hidden]{display:none!important}
@media(max-width:900px){.bt-pg{grid-template-columns:1fr 1fr}.bt-pg .bt-col:first-child{grid-column:1/-1;padding:0 0 18px;border:0;border-bottom:1px solid #23252b;margin-bottom:18px}.bt-pg .bt-col:nth-child(2){padding-left:0}.bt-row{grid-template-columns:repeat(2,minmax(0,1fr))}.bt-row .bt-it:nth-child(2n+1){padding-left:0}.bt-row .bt-it:nth-child(2n){border:0;padding-right:0;padding-left:16px}}
@media(max-width:600px){.bt-rule{flex-direction:column;align-items:center;gap:4px;text-align:center}.bt-pg{grid-template-columns:1fr}.bt-pg .bt-col{padding:0!important;border:0!important}.bt-pg .bt-col:nth-child(2){border-bottom:1px solid #23252b!important;margin-bottom:14px}.bt-lead .bt-ar{height:210px}.bt-tick{font-size:.7rem;gap:18px}.bt-row .bt-it{padding:0 8px!important}.bt-row .bt-it:nth-child(2n+1){padding-left:0!important}.bt-row .bt-it:nth-child(2n){padding-right:0!important}.bt-row .bt-it .bt-ar{height:90px}.bt-row b{font-size:.95rem}}
@media(max-width:600px){.bt-pg .bt-col>a:nth-child(n),.bt-row .bt-it:nth-child(n){display:block;background:#111318;border:1px solid #2a2f37!important;padding:12px!important;margin:0 0 10px!important}.bt-pg .bt-col:nth-child(2){border-bottom:0!important;margin-bottom:0!important}.bt-pg .bt-col>a:nth-child(n) .bt-ar,.bt-row .bt-it:nth-child(n) .bt-ar{margin:-12px -12px 12px!important;border-left:0;border-right:0;border-top:0}.bt-row{grid-template-columns:1fr!important;gap:0!important}.bt-row .bt-it .bt-ar{height:150px!important}.bt-pg .bt-col .bt-it .bt-ar{height:150px}.bt-hl h3{margin-top:24px}}

.bt-ar.mx img{left:24%;top:14%;width:52%;height:70%;z-index:2}.bt-ar.mx img.x1{left:3%;top:6%;width:38%;height:56%;transform:rotate(-14deg);z-index:1}.bt-ar.mx img.x2{left:auto;right:3%;top:auto;bottom:6%;width:38%;height:56%;transform:rotate(10deg);z-index:3}
.bt a:hover .bt-ar.mx img{transform:none}.bt a:hover .bt-ar.mx img.x1{transform:rotate(-18deg) translateX(-4px)}.bt a:hover .bt-ar.mx img.x2{transform:rotate(14deg) translateX(4px)}
</style>"""
BT_JS = """<script id="bt-js">(()=>{const r=document.querySelector(".bt");if(!r)return;
const sec=r.querySelector(".bt-sec");sec&&sec.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;sec.querySelectorAll("button").forEach(x=>x.classList.toggle("on",x===b));const f=b.dataset.f;r.querySelectorAll("[data-tag]").forEach(a=>a.hidden=!!f&&a.dataset.tag!==f)});
const t=r.querySelector(".bt-tick");if(!t)return;const ru=document.documentElement.lang.startsWith("ru");const fm=v=>ru?Math.round(v*90).toLocaleString("ru-RU")+" ₽":"$"+(v<100?v.toFixed(2):Math.round(v).toLocaleString("en-US"));
fetch("/data/market.json",{cache:"no-store"}).then(x=>x.ok?x.json():null).then(m=>{if(!m)return;const a=[...(m.up||[]).slice(0,3).map(x=>[x,1]),...(m.down||[]).slice(0,3).map(x=>[x,0])].sort(()=>Math.random()-.5);
t.innerHTML='<span>'+t.dataset.l+'</span>'+a.map(([x,u])=>'<span>'+x[0].replace(/</g,"")+' ('+x[1]+') <b>'+fm(x[3])+'</b> <i class="'+(u?"u":"d")+'">'+(u?"▲ ":"▼ ")+Math.abs(x[2]).toFixed(1)+'%</i></span>').join("");t.hidden=false}).catch(()=>{})})()</script>"""


UC_CSS = """<style id="uc-css">
body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,aside.feed,body>main:not([class])){padding-top:22px!important}
body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,aside.feed,body>main:not([class])) .crumbs{display:block!important;margin:0 0 14px!important;padding:0!important;font:400 .86rem/1.3 var(--body,sans-serif)!important;color:var(--dim,#7d786d)!important;letter-spacing:0!important;text-transform:none!important}
body:not([data-route="home"]) .crumbs a{color:var(--soft,#b9b4a7)!important;text-decoration:none}body:not([data-route="home"]) .crumbs a:hover{color:#fff!important}
body:not([data-route="home"]) :is(.pg-eb,.page.doc.on>.eyebrow,.fh-eyebrow,.sm-mh small,.bt-mast small,.pg>.crumbs+.pg-eb){display:none!important}
body:not([data-route="home"]) :is(main.cat,main.pg,main.pz,main.pp,.page.doc.on,aside.feed,body>main:not([class])) h1{margin-top:0!important}
body:not([data-route="home"]) .bt-mast{padding-top:0!important;text-align:left!important}body:not([data-route="home"]) .bt-h{margin-top:0!important}
body:not([data-route="home"]) .sm-mh{margin-top:0!important}body[data-route="feed"] aside.feed{padding-top:22px!important}
body[data-route="feed"] aside.feed{top:0!important}body[data-route="feed"] .sm-mh{margin-top:-4px!important}body:not([data-route="home"]) .iv-hero{padding-top:0!important;margin-top:0!important}body:not([data-route="home"]) article.wk{padding-top:0!important}article.wk>h1+.sub{display:block;margin:6px 0 0}
body.sm-open #gwb{visibility:hidden!important}.sm-pn .sm-nx{display:none!important}@media(min-width:901px){.sm-pn{height:min(580px,88vh)!important;max-height:none!important;z-index:99999!important}.sm-pn .sm-its{flex:1 1 auto;min-height:0;overflow:auto;align-content:start;grid-auto-rows:max-content}.sm-pn .sm-it{min-height:max-content}}

.post-cover.mx{position:relative;height:340px;overflow:hidden;display:block!important}.post-cover.mx img{position:absolute;object-fit:contain;max-height:none!important;filter:drop-shadow(0 20px 24px rgba(0,0,0,.6))}
.post-cover.mx img:first-child{left:22%;top:14%;width:56%!important;height:72%}.post-cover.mx img.x1{left:2%;top:5%;width:38%!important;height:54%;transform:rotate(-14deg)}.post-cover.mx img.x2{left:auto;right:2%;bottom:5%;width:38%!important;height:54%;transform:rotate(10deg);z-index:3}
@media(max-width:640px){.post-cover.mx{height:220px}}

.hud #msHead,.hud .langs .lbtn,.hud .stm>button,.hud .stm>a{height:36px!important;min-height:36px!important;box-sizing:border-box!important}
</style>"""
UC_JS = """<script id="uc-js">(()=>{const r=document.body.dataset.route;if(r==="home")return;
const run=()=>{const c=[...document.querySelectorAll("main.cat,main.pg,main.pz,main.pp,.page.doc.on,aside.feed,body>main:not([class])")].find(e=>e.offsetParent!==null||e.getBoundingClientRect().height>0);if(!c)return;
let cr=c.querySelector(".crumbs");const h=[...c.querySelectorAll("h1")].find(e=>e.getBoundingClientRect().height>0);if(!h)return;
const sb=h.previousElementSibling;if(sb&&sb.classList.contains("sub")&&h.parentElement.matches("article.wk"))h.after(sb);if(cr&&cr.parentElement!==c){c.insertBefore(cr,c.firstChild)}if(cr&&cr.getBoundingClientRect().height>0)return;if(cr)cr.remove();
const L=(document.documentElement.lang||"ru").slice(0,2);const home={ru:"Главная",uk:"Головна",en:"Home",de:"Start",pt:"Início",tr:"Ana sayfa",pl:"Strona główna"}[L]||"Home";
const logo=document.querySelector(".hud .logo");const hh=logo?logo.getAttribute("href")||"/":"/";
const bl=document.querySelector('.hud .tabs a[data-route="blog"]');const parts=[[home,hh]];
const p=location.pathname;if(bl&&p!==bl.getAttribute("href")&&p.startsWith(bl.getAttribute("href")))parts.push([bl.textContent.trim(),bl.getAttribute("href")]);
let t=(h.textContent||"").replace(/\\s+/g," ").trim();if(bl&&p===bl.getAttribute("href"))t=bl.textContent.trim();if(r==="feed"){const fl=document.querySelector('.hud .tabs a[data-route="feed"]');if(fl)t=fl.textContent.trim()}const n=document.createElement("nav");n.className="crumbs uc";n.innerHTML=parts.map(([a,u])=>'<a href="'+u+'">'+a+'</a>').join(" › ")+" › ";const sp=document.createElement("span");sp.textContent=t.length>60?t.slice(0,58)+"…":t;n.appendChild(sp);c.insertBefore(n,c.firstChild)};
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",run);else run();setTimeout(run,600)})()</script>"""


GONE_RE = re.compile(r'<a\b[^>]*href="(?:https://skin-set\.com)?/(?:matchi-cs2|rynok-cs2|en/cs2-matches|en/cs2-market)/[^"]*"[^>]*>.*?</a>', re.S)
def nogone(s):
    """Страницы «Матчи» и «Рынок» удалены — убираем все ссылки на них."""
    if 'http-equiv="refresh"' in s: return s
    return GONE_RE.sub('', s)

def unicrumbs(s):
    """Одинаковые хлебные крошки и позиция заголовка на всех страницах, кроме конструктора."""
    s = re.sub(r'<style id="uc-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="uc-js">.*?</script>', '', s, flags=re.S)
    if '</head>' not in s or '</body>' not in s: return s
    return s.replace('</head>', UC_CSS + '</head>', 1).replace('</body>', UC_JS + '</body>', 1)

def blogtimes(s):
    """Главная блога — «газета» в стиле Skinset (все языки)."""
    if 'data-page="blog"' not in s or 'class="post-card big' not in s: return s
    s = re.sub(r'<style id="bt-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="bt-js">.*?</script>', '', s, flags=re.S)
    m = re.search(r'<html[^>]*lang="([a-zA-Z]+)', s); lang = (m.group(1).lower() if m else "ru")[:2]
    T = BT_T.get(lang, BT_T["en"])
    a = s.find('<a class="post-card big'); g = s.find('<div class="post-grid">', a)
    if g < 0: return s
    e = s.find('</a></div>', g) + len('</a></div>')
    block = s[a:e]
    cards = re.findall(r'<a class="post-card[^"]*" href="([^"]+)" data-tag="([^"]*)" style="--c0:([^"]+)"><div class="pc-art">(?:<img src="([^"]*)"(?: data-more="([^"]*)")?[^>]*>)?(?:<span class="pc-tag">([^<]*)</span>)?</div><div class="pc-body">(?:<span class="pc-feat">[^<]*</span>)?<b>(.*?)</b><p>(.*?)</p><div class="pc-meta"><span>([^<]*)</span><span>([^<]*)</span>', block, flags=re.S)
    if len(cards) < 4: return s
    chips = re.findall(r'<button(?: class="on")? data-f="([^"]*)">([^<]*)</button>', block[:block.find('<div class="post-grid">')])
    def sd(d):
        mm = re.match(r'(\d+)\s+(\S+)', d); return d if not mm else d.rsplit(' ', 1)[0] if lang != "en" else d.split(',')[0]
    def it(c, img=False, desc=True, cls="bt-it"):
        href, tag, c0, im, mo, tl, t, dsc, d, mn = c
        return (f'<a class="{cls}" href="{href}" data-tag="{tag}" style="--c0:{c0}">' + (f'<div class="bt-ar{" mx" if mo else ""}"><img src="{im}" alt="" loading="lazy">' + "".join(f'<img class="x{i+1}" src="{u}" alt="" loading="lazy">' for i, u in enumerate(mo.split("|") if mo else [])) + '</div>' if img and im else "")
                + f'<span class="bt-k">{tl} · {sd(d)}</span><b>{t}</b>' + (f'<p>{dsc[:120].rsplit(" ",1)[0]}…</p>' if desc and dsc else "") + '</a>')
    L = cards[0]; href, tag, c0, im, mo, tl, t, dsc, d, mn = L
    import datetime
    today = datetime.date.today(); issue = len(cards)
    lead = (f'<a class="bt-lead" href="{href}" data-tag="{tag}" style="--c0:{c0}"><div class="bt-ar{" mx" if mo else ""}">' + (f'<img src="{im}" alt="">' if im else "") + "".join(f'<img class="x{i+1}" src="{u}" alt="">' for i, u in enumerate(mo.split("|") if mo else [])) + f'</div>'
            f'<span class="bt-k">{tl} · {T[3]}</span><h2>{t}</h2><p>{dsc}</p><div class="bt-meta">{d} · {mn}</div><span class="bt-cta">{T[4]} →</span></a>')
    col2 = "".join(it(c) for c in cards[1:4]); col3 = "".join(it(c, img=(i < 2), desc=False) for i, c in enumerate(cards[4:7]))
    rest = "".join(it(c, img=True, desc=False) for c in cards[7:])
    sec = '<div class="bt-sec"><button class="on" data-f="">' + T[6] + '</button>' + "".join(f'<button data-f="{f}">{n}</button>' for f, n in chips if f) + '</div>'
    html = (f'<div class="bt-mast"><small>{T[0]} № {issue} · {T[10][today.month-1]} {today.year} · CS2</small><h1 class="bt-h">Skinset <span>Times</span></h1></div>'
            f'{sec}'
            
            f'<div class="bt-pg"><div class="bt-col">{lead}</div><div class="bt-col">{col2}</div><div class="bt-col">{col3}</div></div>'
            + (f'<div class="bt-hl"><h3>{T[5]}</h3><div class="bt-row">{rest}</div></div>' if rest else ""))
    s = s[:a] + html + s[e:]
    s = s.replace('<div class="page doc" data-page="blog">', '<div class="page doc bt" data-page="blog">', 1)
    return s.replace('</head>', BT_CSS + '</head>', 1).replace('</body>', BT_JS + '</body>', 1)

def setmap(s):
    """Страница «Сеты»: тактическая карта Dust II с сетами по цветовым зонам + панель сета."""
    s = re.sub(r'<style id="sm-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="sm-js">.*?</script>', '', s, flags=re.S)
    if 'id="feed"' not in s or 'data-route' not in s or '</body>' not in s: return s
    return s.replace('</head>', SETMAP_CSS + '</head>', 1).replace('</body>', SETMAP_JS + '</body>', 1)

def hudlook(s):
    """CS2-HUD оформление контентных страниц (сеты, блог, инструменты)."""
    s = re.sub(r'<style id="hud-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="hud-js">.*?</script>', '', s, flags=re.S)
    if '</head>' not in s or '</body>' not in s: return s
    return s.replace('</head>', HUD_CSS + '</head>', 1).replace('</body>', HUD_JS + '</body>', 1)

def grid14(s):
    """Единая сетка 1400px на всех страницах, кроме конструктора."""
    s = re.sub(r'<style id="grid14-css">.*?</style>', '', s, flags=re.S)
    return s.replace('</head>', GRID14 + '</head>', 1) if '</head>' in s else s

FILL_JS = r'''function FILL_(){try{if(state.budgetRub==null||!window.PRICES||!CAPRUB)return;const R=state.budgetRub,ids=active().map(s=>s.id),fz={},P={},D={};for(const id of ids){const c=current(id);if(!c)continue;P[id]=effP(c.s,0)||0;D[id]=c.d;if(state.locked[id]==null)fz[id]=c.s.i}let L=R-ids.reduce((a,id)=>a+(P[id]||0),0);const lv=id=>id==="knife"?0:id==="gloves"?1:["ak","m4","m4s","awp"].includes(id)?2:3;const order=ids.filter(id=>state.locked[id]==null&&fz[id]!=null&&(id!=="knife"||(P.knife||0)<R*0.4)).sort((a,b)=>lv(a)-lv(b));const nW=Math.max(1,order.filter(x=>lv(x)>=2).length);for(let pass=0;pass<3&&L>R*0.01;pass++)for(const id of order){if(L<=R*0.01)break;let lim=P[id]+L;if(id==="knife")lim=Math.min(lim,R*0.6);else if(id==="gloves")lim=Math.min(lim,R*0.72-(P.knife||0));else if(pass===0)lim=Math.min(lim,P[id]+2*L/nW);if(lim<=P[id]*1.05)continue;const old=CAPRUB[id];CAPRUB[id]=lim;let L2=[];try{L2=candidates(id)}finally{CAPRUB[id]=old}if(!L2.length)continue;const dmin=Math.min(...L2.slice(0,5).map(c=>c.d)),dl=Math.max(D[id]+8,dmin+14,46);const cs_=SKINS[fz[id]],opts=[];let best=null;for(const c of L2){const p=effP(c.s,0)||0;if(p<=P[id]||p>lim||c.d>dl)continue;if(id==="knife"&&(KT_(c.s.weapon)>KT_(cs_.weapon)||(c.s.weapon!==cs_.weapon&&c.s.skin!==cs_.skin)))continue;opts.push({c,p});if(!best||p>best.p)best={c,p}}if((id==="knife"||id==="gloves")&&opts.length>1){const ws=opts.map(o=>Math.pow(o.p/lim,3)),S=ws.reduce((a,b)=>a+b,0);let r=Math.random()*S;for(let j=0;j<opts.length;j++){r-=ws[j];if(r<=0){best=opts[j];break}}}if(best){L-=best.p-P[id];P[id]=best.p;D[id]=best.c.d;fz[id]=best.c.s.i}}state.frozen=fz}catch(e){console.warn(e)}}'''

def variety(s):
    """Разнообразие в подборе, но с уважением к бюджету: нож/перчатки из коридора 35–100% своей доли, «Перемешать» — только из хороших по цвету И по цене вариантов."""
    # коридор цены для ножа/перчаток
    s = s.replace('if(slot==="knife"||slot==="gloves")FL=Math.min(FL,0.25);', 'if(slot==="knife"||slot==="gloves")FL=Math.min(FL,0.35);', 1)
    a = 'if(SKINS.filter(s=>s.slot===slot&&effP(s,0)<=RC&&effP(s,0)>=RC*f).length>=8)break}'
    if a in s and 'if(slot==="knife"||slot==="gloves")FL=Math.min(FL,' not in s:
        s = s.replace(a, a + 'if(slot==="knife"||slot==="gloves")FL=Math.min(FL,0.35);', 1)
    # штраф за дешёвые: умеренный
    for old in ('fit:d+(ownU(s)?-25:12*Math.max(0,Math.log2(RC/p)-0.6))', 'fit:d+(ownU(s)?-25:7*Math.max(0,Math.log2(RC/p)-0.9))'):
        s = s.replace(old, 'fit:d+(ownU(s)?-25:10*Math.max(0,Math.log2(RC/p)-0.7))', 1)
    s = s.replace('const key=c.s.skin.replace(/\\s*\\(.*\\)/,"")', 'const key=c.s.weapon+"|"+c.s.skin.replace(/\\s*\\(.*\\)/,"")', 1)
    b = 'const n=candidates(s.id).length;if(n>1){let o=prev;while(o===prev)o=Math.floor(Math.random()*Math.min(5,n));state.offset[s.id]=o}'
    NEW = ('const L_=candidates(s.id),n=L_.length;if(n>1){const d0=Math.min(...L_.slice(0,3).map(c=>c.d));'
           'const RS_=typeof CAPRUB!=="undefined"&&CAPRUB&&CAPRUB[s.id]!=null&&isFinite(CAPRUB[s.id])?CAPRUB[s.id]:null;'
           'const PF_=RS_!=null&&(s.id==="knife"||s.id==="gloves")?0.35:RS_!=null?0.3:0;'
           'const okP_=c=>!PF_||ownU(c.s)||(effP(c.s,0)||0)>=RS_*PF_;'
           'let G_=[];L_.forEach((c,i)=>{if(i<60&&c.d<=Math.max(d0+14,46)&&okP_(c))G_.push(i)});'
           'if(G_.length<3){G_=[];L_.forEach((c,i)=>{if(i<60&&c.d<=Math.max(d0+14,46))G_.push(i)})}'
           'if(G_.length<3)for(let i=0;i<Math.min(3,n);i++)if(!G_.includes(i))G_.push(i);G_.splice(40);if(s.id==="knife"){const dk_=Math.max(d0+24,52);G_=[];L_.forEach((c,i)=>{if(c.d<=dk_&&G_.length<80)G_.push(i)});if(G_.length<3)G_=L_.map((c,i)=>i).slice(0,10)}'
           'const W_=G_.map(i=>(RS_!=null?Math.pow(Math.max(0.05,Math.min(1.2,(effP(L_[i].s,0)||1)/RS_)),s.id==="knife"?0.8:1.6):1)*(s.id==="knife"?[7,2,0.7,0.25,0.1][KT_(L_[i].s.weapon)]*Math.exp(-Math.max(0,L_[i].d-d0)/30):1)),WS_=W_.reduce((a,b)=>a+b,0);'
           'const pick_=()=>{let r=Math.random()*WS_;for(let j=0;j<G_.length;j++){r-=W_[j];if(r<=0)return G_[j]}return G_[G_.length-1]};'
           'let o=prev,k=0;while(o===prev&&k++<20)o=pick_();state.offset[s.id]=o}')
    if b in s:
        s = s.replace(b, NEW, 1)
    else:
        s = re.sub(r'const L_=candidates\(s\.id\),n=L_\.length;if\(n>1\)\{.*?state\.offset\[s\.id\]=o\}', lambda m: NEW, s, count=1, flags=re.S)
    # доля ножа меняется при перемешивании: иногда «дорогой нож + попроще остальное», чтобы топовые ножи тоже выпадали
    s = s.replace('const W=s=>s.premium?(s.id==="knife"?42:30)', 'const W=s=>s.premium?(s.id==="knife"?42*(state.kw||1):30)', 1)
    if 'state.kw=Math.random()' not in s:
        s = s.replace('const reroll=()=>{active().forEach(s=>pushHist(s.id));', 'const reroll=()=>{state.kw=state.locked&&state.locked.knife!=null?1:(1+Math.random()*2.3);try{allocateRub()}catch(e){}active().forEach(s=>pushHist(s.id));', 1)
    # выбор предмета: сначала то, что влезает в бюджет сета, остальное ниже и приглушено
    a1 = 'let list=SKINS.filter(s=>s.slot===SP_SLOT).map(s=>({s,d:score(s,T)})).sort((a,b)=>a.d-b.d);'
    if a1 in s:
        s = s.replace(a1, 'const MAXP_=(()=>{if(state.budgetRub==null||!window.PRICES)return Infinity;let o=0;for(const sl of active()){if(sl.id===SP_SLOT)continue;let m=Infinity;const li=state.locked[sl.id];if(li!=null&&SKINS[li]){o+=effP(SKINS[li],0)||0;continue}for(const x of SKINS)if(x.slot===sl.id){const v=effP(x,0);if(v>0&&v<m)m=v}if(isFinite(m))o+=m}return Math.max(0,state.budgetRub-o)})();'
                       'let list=SKINS.filter(s=>s.slot===SP_SLOT).map(s=>{const p_=effP(s,0)||0;return{s,d:score(s,T),ob:p_>MAXP_}}).sort((a,b)=>(a.ob-b.ob)||(a.d-b.d));', 1)
    a2 = '$("#spList").innerHTML=list.length?list.map(c=>{const s=c.s;return `<button data-pick="${s.i}" aria-pressed="${cur===s.i}" style="--c0:${s.colors[0]}">'
    if a2 in s:
        s = s.replace(a2, '$("#spList").innerHTML=list.length?list.map((c,ix)=>{const s=c.s;return `${c.ob&&(ix===0||!list[ix-1].ob)?`<div class="sp-ob">${({ru:"Дороже бюджета сета",en:"Over the set budget"})[(document.documentElement.lang||"ru").slice(0,2)]||"Over the set budget"}</div>`:""}<button class="${c.ob?"ob":""}" data-pick="${s.i}" aria-pressed="${cur===s.i}" style="--c0:${s.colors[0]}">', 1)
    if 'id="spob-css"' not in s and 'class="sp-list"' in s:
        s = s.replace('</head>', '<style id="spob-css">#spList .sp-ob{grid-column:1/-1;margin:14px 0 4px;padding-top:12px;border-top:1px solid rgba(255,255,255,.12);font:600 .78rem/1 var(--hud,inherit);letter-spacing:.12em;text-transform:uppercase;color:#8a8f99}#spList button.ob{opacity:.45}#spList button.ob:hover{opacity:.8}</style></head>', 1)
    # любимые ножи игроков: M9, Butterfly, Karambit, Stiletto, Talon — бонус в подборе и чаще в «Перемешать»
    FAV = '/^★ (M9 Bayonet|Butterfly Knife|Karambit|Stiletto Knife|Talon Knife|Skeleton Knife|Flip Knife)$/'
    s = s.replace('fit:d+(ownU(s)?-25:10*Math.max(0,Math.log2(RC/p)-0.7))}', 'fit:d+(ownU(s)?-25:10*Math.max(0,Math.log2(RC/p)-0.7))-(slot==="knife"?[14,9,4,0,-6][KT_(s.weapon)]:0)}', 1)
    if 'KT_(c.s.weapon)]});' not in s:
      s = s.replace('const TOP=/^★ (Karambit|Butterfly Knife|M9 Bayonet|Talon Knife|Skeleton Knife)$/;pool0.forEach(c=>{if(TOP.test(c.s.weapon))c.d-=4})}',
                  'const TOP=/^★ (Karambit|Butterfly Knife|M9 Bayonet|Talon Knife|Skeleton Knife)$/;pool0.forEach(c=>{if(TOP.test(c.s.weapon))c.d-=4})}if(slot==="knife")pool0.forEach(c=>{c.d-=[10,6,3,0,-4][KT_(c.s.weapon)]});', 1)
    # если бюджет позволяет — без Bowie, Shadow Daggers, Navaja, Kukri, Gut
    a3 = 'const seen=new Set(),first=[],rest=[];for(const c of list)'
    if a3 in s:
        s = s.replace(a3, 'let LST_=list;if(slot==="knife"&&list.length){const LOWK_={test:w=>KT_(w)===4||/^★ (Gut Knife|Kukri Knife)$/.test(w)};const d0_=Math.min(...list.map(c=>c.d));const good_=list.filter(c=>!LOWK_.test(c.s.weapon)&&c.d<=Math.max(d0_+14,46));if(good_.length>=3)LST_=list.filter(c=>!LOWK_.test(c.s.weapon)||ownU(c.s))}const seen=new Set(),first=[],rest=[];for(const c of LST_)', 1)
    # чёрно-белая палитра: без предметов с ярким основным цветом, если есть нейтральные
    a4 = 'const seen=new Set(),first=[],rest=[];for(const c of LST_)'
    if a4 in s and 'NEU_' not in s:
        s = s.replace(a4, '{const TL_=state.colors.map(hexToLab);if(TL_.length&&TL_.every(t=>Math.hypot(t[1],t[2])<14)){const ch_=c=>{const l=hexToLab(c.s.colors[0]);return Math.hypot(l[1],l[2])};const NEU_=LST_.filter(c=>ch_(c)<28||ownU(c.s));if(NEU_.length>=3)LST_=NEU_}}' + a4, 1)
    # нож и перчатки: основной цвет палитры весит втрое больше второго (чёрный — дополнение, а не тема)
    a5 = 'function candidates(slot){const T=state.colors.map(hexToLab);'
    if a5 in s:
        s = s.replace(a5, 'function candidates(slot){const T0_=state.colors.map(hexToLab);const T=(slot==="knife"||slot==="gloves")&&T0_.length>1&&Math.hypot(T0_[0][1],T0_[0][2])>14?[T0_[0],T0_[0],T0_[0],...T0_.slice(1)]:T0_;', 1)
    # тир-лист ножей (S: Butterfly, Karambit, Talon · A: Skeleton, Stiletto, M9, Flip · B: Bayonet, Classic · C: Falchion, Nomad, Survival, Gut, Kukri · D: остальные)
    if 'const KT_=' not in s:
        s = s.replace('function candidates(slot){', 'const KT_=w=>/^★ (Butterfly Knife|Karambit|Talon Knife)$/.test(w)?0:/^★ (Skeleton Knife|Stiletto Knife|M9 Bayonet|Flip Knife)$/.test(w)?1:/^★ (Bayonet|Classic Knife)$/.test(w)?2:/^★ (Falchion Knife|Nomad Knife|Survival Knife|Gut Knife|Kukri Knife)$/.test(w)?3:4;function candidates(slot){', 1)
    # «дорогой нож»: после распределения бюджета поднимаем долю ножа до 50–78%, остальные слоты ужимаем
    if 'allocateRub._kw' not in s and 'const KT_=' in s:
        s = s.replace('const KT_=', 'if(typeof allocateRub==="function"&&!allocateRub._kw){const A0_=allocateRub;allocateRub=function(){A0_();try{if(!CAPRUB||state.budgetRub==null||state.locked&&state.locked.knife!=null||!isFinite(CAPRUB.knife))return;const R=state.budgetRub;const sh=Math.min(0.78,0.55+0.1*((state.kw||1)-1));const nk=R*sh;if(nk<=CAPRUB.knife)return;let other=0;for(const k in CAPRUB)if(k!=="knife"&&isFinite(CAPRUB[k]))other+=CAPRUB[k];const f=other>0?Math.max(0.15,(R-nk)/other):1;if(f<1)for(const k in CAPRUB)if(k!=="knife"&&isFinite(CAPRUB[k]))CAPRUB[k]*=f;CAPRUB.knife=nk}catch(e){}};allocateRub._kw=1}const KT_=', 1)
    # 100% бюджета: после перемешивания добиваем остаток более дорогими вариантами в тот же цвет (нож до 60%, нож+перчатки до ~72%)
    if 'function FILL_' not in s and 'const KT_=' in s:
        s = s.replace('const KT_=', FILL_JS + 'const KT_=', 1)
    s = s.replace('state.offset[s.id]=o}}render();flashCards()};', 'state.offset[s.id]=o}}FILL_();render();flashCards()};', 1)
    return s

def mysets(s):
    """Кнопки «Сохранить» и «Мои сеты» в нижней панели конструктора (localStorage, только для себя)."""
    if 'class="dock-in"' not in s or 'id="reroll' not in s: return s
    s = re.sub(r'<style id="ms-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="ms-js">.*?</script>', '', s, flags=re.S)
    return s.replace('</head>', MYSETS_CSS + '</head>', 1).replace('</body>', MYSETS_JS + '</body>', 1)

def fitcolor(s):
    """Совпадение: цвет по уровню (В точку / Отлично / В тон / Ближайший)."""
    a='<b class="${c.d<32?"good":""}">${fitText(c.d)}</b>'
    if a in s:
        s=s.replace(a,'<b class="fitc f${c.d<18?1:c.d<32?2:c.d<50?3:4}">${fitText(c.d)}</b>')
    if 'id="fitc-css"' not in s and 'class="fitc' in s:
        s=s.replace('</head>','<style id="fitc-css">.kv b.fitc.f1{color:#4ade80}.kv b.fitc.f2{color:#a3e635}.kv b.fitc.f3{color:#facc15}.kv b.fitc.f4{color:#fb923c}</style></head>',1)
    return s

def moremenu(s):
    """Desktop «Ещё»: grouped dropdown with icons and one-line descriptions."""
    if 'id="tmenu"' not in s: return s
    s = re.sub(r'<style id="mm-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="mm-js">.*?</script>', '', s, flags=re.S)
    return s.replace('</head>', MM_CSS + '</head>', 1).replace('</body>', MM_JS + '</body>', 1)

def prolinks(s):
    """«Скины про-игроков» в меню «Ещё»."""
    if '/skiny-pro-igrokov/"' in s.split('id="tmenu"')[-1][:400] or '/en/cs2-pro-player-skins/"' in s.split('id="tmenu"')[-1][:400]: return s
    i = s.find('<div class="tmenu" id="tmenu" role="menu" hidden>')
    if i < 0: return s
    j = i + len('<div class="tmenu" id="tmenu" role="menu" hidden>')
    ru = 'href="/ocenka-inventarya/"' in s[j:j+300] or 'lang="ru"' in s[:300]
    a = '<a href="/skiny-pro-igrokov/">Скины про-игроков</a>' if ru else '<a href="/en/cs2-pro-player-skins/">Pro player skins</a>'
    return s[:j] + a + s[j:]

def mobbtns(s):
    """Phone: bigger quality chips in a horizontal scroll row, bigger buy/other/lock buttons."""
    if 'undoBtn' not in s: return s
    s=re.sub(r'<style id="mobbtn-css">.*?</style>','',s,flags=re.S)
    s=re.sub(r'<script id="mobbtn-js">.*?</script>','',s,flags=re.S)
    return s.replace('</head>',MOBBTN_CSS+'</head>',1).replace('</body>',MOBBTN_JS+'</body>',1)

def keeppick(s):
    """Remember the skin chosen via «Другой» across reloads (stored by name, restored into state.frozen)."""
    a='state.offset={};state.frozen=null;state.hist={}}}catch(e){}'
    if 'sv.pick' not in s and 'Object.assign(state,sv);'+a in s:
        s=s.replace('Object.assign(state,sv);'+a,
          'const pk=sv.pick,of=sv.offset;delete sv.pick;Object.assign(state,sv);state.offset={};state.frozen=null;state.hist={};'
          'try{if(pk){const fz={};for(const k in pk){const s=SKINS.find(x=>x.weapon+" | "+x.skin===pk[k]);if(s)fz[k]=s.i}'
          'if(Object.keys(fz).length)state.frozen=fz;if(of&&typeof of==="object")state.offset=of}}catch(e){}}}catch(e){}',1)
    b='wear:state.wear,wearBy:state.wearBy}))}catch(e){}}'
    if 'pick:(()=>' not in s and b in s:
        s=s.replace(b,'wear:state.wear,wearBy:state.wearBy,offset:state.offset,'
          'pick:(()=>{const o={};try{const ks=new Set([...Object.keys(state.offset||{}).filter(k=>state.offset[k]),...Object.keys(state.frozen||{})]);'
          'for(const k of ks){if(state.locked&&state.locked[k]!=null)continue;const c=current(k);if(c&&c.s)o[k]=c.s.weapon+" | "+c.s.skin}}catch(e){}return o})()}))}catch(e){}}',1)
    m='INV&&(INV.match=n);rr()}'
    if m in s: s=s.replace(m,'INV&&(INV.match=n);try{render()}catch(e){}}',1)
    return s

def dockbtns(s):
    """Кнопки «Смотреть в 3D», «Опубликовать», «Перемешать» переезжают в нижнюю плашку; «Копировать» и «Картинка сета» убраны."""
    s = re.sub(r'<style id="dockbtns-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="dockbtns-js">.*?</script>', '', s, flags=re.S)
    if '<div class="dock-in">' not in s:
        return s
    css = ('<style id="dockbtns-css">#shotBtn,#copy,#reroll2{display:none!important}.dock-in .dk-3d,.dock-in #pubBtn2,.dock-in #reroll{margin:0!important}'
           '.dock-in{gap:8px}.dock-in .dk-3d{min-height:0}'
           '.dock-in{background:linear-gradient(180deg,#26262e,#17171c)!important;border:1px solid rgba(255,255,255,.16)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.12),0 -10px 34px rgba(0,0,0,.85),0 0 0 6px rgba(0,0,0,.35)!important;backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}'
           '.dock-in #reroll{background:#d71a24!important;border-color:#ff4b55!important;color:#fff!important;box-shadow:0 4px 16px rgba(215,26,36,.45)}.dock-in #reroll:hover{background:#ef2630!important}.dock-in #reroll svg{color:#fff!important;stroke:#fff}'
           '@media(max-width:700px){.dock-in #pubBtn2 .dk-t,.dock-in #pubBtn2 span,.dock-in .dk-3d .dk-t{display:none}.dock-in #pubBtn2,.dock-in .dk-3d{flex:none!important;width:48px;padding:0!important;justify-content:center;font-size:0!important;gap:0!important}.dock-in #pubBtn2 svg,.dock-in .dk-3d svg{width:20px!important;height:20px!important;margin:0!important}.dock-in #reroll{flex:1}}</style>')
    js = ('<script id="dockbtns-js">(function(){function go(){var d=document.querySelector(".dock-in");if(!d)return;var lh=document.querySelector(".lo-head .btns");'
          'var t3=lh&&lh.querySelector(".t3d");var pb=document.getElementById("pubBtn2"),rr=document.getElementById("reroll");'
          'function wrapTxt(b){if(!b||b.querySelector(".dk-t"))return;[].slice.call(b.childNodes).forEach(function(n){if(n.nodeType===3&&n.textContent.trim()){var sp=document.createElement("span");sp.className="dk-t";sp.textContent=n.textContent;b.replaceChild(sp,n)}})}'
          't3=t3||document.getElementById("t3dBtn");var sm=d.querySelector(".sum");if(t3){t3.classList.add("dk-3d");wrapTxt(t3);if(sm&&sm.nextElementSibling!==t3)sm.after(t3);else if(!sm&&!d.contains(t3))d.appendChild(t3)}if(pb&&!d.contains(pb)){wrapTxt(pb);d.appendChild(pb)}if(rr&&!d.contains(rr)){d.appendChild(rr)}}'
          'function init(){go();var n=0,iv=setInterval(function(){go();if(++n>20)clearInterval(iv)},250)}document.readyState==="loading"?document.addEventListener("DOMContentLoaded",init):init()})()</script>')
    s = s.replace('</head>', css + '</head>', 1)
    i = s.rfind('</body>')
    return s[:i] + js + s[i:]

def spadocs(s):
    """Скрытые страницы SPA «Как это работает» и «Где покупать» (~500 слов) повторялись в HTML каждой из ~5000 страниц.
    Оставляем их только на своих адресах; на остальных пустые обёртки (с теми же id для скриптов), а ссылки ведут на настоящие страницы."""
    m = re.search(r'<link rel="canonical" href="https://skin-set\.com(/[^"]*)"', s)
    if not m:
        return s
    me = m.group(1)
    for route in ("how", "shops"):
        hm = re.search(r'<a href="([^"]+)" data-route="' + route + '"', s)
        if hm and hm.group(1) == me:
            continue
        a = s.find('<div class="page doc" data-page="' + route + '">')
        if a >= 0:
            e = _div_end(s, a)
            if e > a:
                ids = "".join(f'<div id="{i}" hidden></div>' for i in re.findall(r'id="([^"]+)"', s[a:e]))
                s = s[:a] + '<div class="page doc" data-page="' + route + '">' + ids + '</div>' + s[e:]
        s = re.sub(r'(<a href="[^"]+") data-route="' + route + '"', r'\1', s)
    return s


def notwitch(s):
    """Упоминания Twitch автора убраны с сайта: кнопка в меню, карточка «Стрим автора», ссылка в подвале, sameAs в разметке"""
    s = re.sub(r'<a class="twitch" href="https://www\.twitch\.tv/viv1stop"[^>]*>.*?</a>', '', s, flags=re.S)
    s = re.sub(r'<div class="twitch-card"[^>]*>.*?</a></div>', '', s, flags=re.S)
    s = re.sub(r'\s*·\s*<a class="tw" href="https://www\.twitch\.tv/viv1stop"[^>]*>[^<]*</a>', '', s)
    s = re.sub(r',\s*"sameAs":\s*\["https://www\.twitch\.tv/viv1stop"\]', '', s)
    s = s.replace('"author":{"@type":"Person","name":"viv1stop","url":"https://www.twitch.tv/viv1stop"}', '"author":{"@type":"Organization","name":"Skinset","url":"https://skin-set.com/"}')
    s = s.replace('"author": {"@type": "Person", "name": "viv1stop", "url": "https://www.twitch.tv/viv1stop"}', '"author": {"@type": "Organization", "name": "Skinset", "url": "https://skin-set.com/"}')
    return s


def nolimft(s):
    """«Без лимита»: по умолчанию Field-Tested, а не Factory New (если FT нет — ближайшее качество)"""
    return s.replace('if(B==null)return "FN";', 'if(B==null)return "FT";')


def feedcache(s):
    """Лента сетов: Firestore (бесплатно 50k чтений/день) кончался из-за опроса каждые 90 с на каждой открытой вкладке.
    Теперь: кэш в sessionStorage на 5 мин -> Firestore -> снимок с ветки prices (если Firestore недоступен);
    фоновое обновление раз в 10 мин и только когда вкладка видна."""
    orig = 'const r=await fetch(FB_URL+"?pageSize=40&orderBy="+encodeURIComponent((order||"createdAt")+" desc")+"&key="+FB_KEY);if(!r.ok)throw new Error("fb "+r.status);const j=await r.json();'
    v1 = ('let j=null;try{const q=await fetch("https://raw.githubusercontent.com/viv1spr/skin-set/prices/feed-"+(order||"createdAt")+".json?t="+Math.floor(Date.now()/120000));if(q.ok){const x=await q.json();if(x&&x.documents)j=x}}catch(e){}'
          'if(!j){const r=await fetch(FB_URL+"?pageSize=40&orderBy="+encodeURIComponent((order||"createdAt")+" desc")+"&key="+FB_KEY);if(!r.ok)throw new Error("fb "+r.status);j=await r.json();}')
    v2 = ('const ck="fbc_"+(order||"createdAt");let j=null;try{const c=JSON.parse(sessionStorage.getItem(ck)||"null");if(c&&Date.now()-c.t<300000)j=c.j}catch(e){}'
          'if(!j){try{const r=await fetch(FB_URL+"?pageSize=40&orderBy="+encodeURIComponent((order||"createdAt")+" desc")+"&key="+FB_KEY);if(!r.ok)throw new Error("fb "+r.status);j=await r.json();try{sessionStorage.setItem(ck,JSON.stringify({t:Date.now(),j:j}))}catch(e){}}'
          'catch(err){try{const q=await fetch("https://raw.githubusercontent.com/viv1spr/skin-set/prices/feed-"+(order||"createdAt")+".json?t="+Math.floor(Date.now()/600000));if(q.ok){const x=await q.json();if(x&&x.documents)j=x}}catch(e){}if(!j)throw err}}')
    if orig in s:
        s = s.replace(orig, v2)
    elif v1 in s:
        s = s.replace(v1, v2)
    s = s.replace('setInterval(async()=>{try{const d=await fbList();', 'setInterval(async()=>{if(document.hidden)return;try{sessionStorage.removeItem("fbc_createdAt")}catch(e){}try{const d=await fbList();')
    s = s.replace('applyFeed()}catch(e){}},90000);', 'applyFeed()}catch(e){}},600000);')
    return s


def blogseo(s):
    """Статьи блога: убираем скрытый SEO-текст главной (≈2 тыс. знаков, одинаковый на всех статьях и стоящий в HTML до H1).
    Оставляем пустую заглушку с теми же id, чтобы скрипт конструктора не падал."""
    m = re.search(r'<link rel="canonical" href="https://skin-set\.com(/[^"]*)"', s)
    if not m or "/blog/" not in m.group(1):
        return s
    a = s.find('<section class="seo collapsed" id="seo"')
    if a < 0:
        return s
    b = s.find('</section>', a)
    if b < 0:
        return s
    stub = ('<section class="seo collapsed" id="seo" hidden><button class="seo-tg" id="seoTg" type="button" aria-expanded="false" data-o="" data-c=""><span></span><i></i></button>'
            '<div class="seo-in"><div id="seoH2"></div><div id="seoColor" class="seo-dyn"></div><ul id="seoLinks"></ul></div></section>')
    return s[:a] + stub + s[b + len('</section>'):]


def invproxy(s):
    """Инвентарь после входа через Steam: воркер на Cloudflare получает от Steam 429 — тогда берём через прокси на Vercel"""
    old = 'INV=await r.json()}catch(e){INV={error:"net"}}'
    if old not in s or "/api/inv?sid=" in s:
        return s
    new = ('INV=await r.json();if(INV&&!INV.private&&(INV.error||!(INV.names||[]).length)&&ME&&ME.sid){try{const x=await (await fetch("' + INVPX +
           '/api/inv?sid="+ME.sid)).json();if(x&&(x.items||x.private)){INV={items:x.items||[],names:(x.items||[]).map(z=>z[0]),private:!!x.private,error:x.error||null,t:Date.now()}}}catch(e){}}}catch(e){INV={error:"net"}}')
    return s.replace(old, new)


def sharelinks(s):
    s = re.sub(r'<style id="share-css">.*?</style>\s*<script id="share-js">.*?</script>', "", s, flags=re.S)
    if 'id="viewbar"' in s and "</body>" in s:
        i = s.rfind("</body>"); s = s[:i] + SHARE_JS + s[i:]
    return s

def cbsheet(s):
    s = re.sub(r'<script id="cbs-js">.*?</script>', "", s, flags=re.S)
    s = re.sub(r'<script id="wany-js">.*?</script>', "", s, flags=re.S)
    if 'id="wearSel"' in s and "</body>" in s:  # общий выбор качества скрыт — всегда «Любое», качество меняется у каждого предмета
        i = s.rfind("</body>"); s = s[:i] + '<script id="wany-js">try{if(typeof state!=="undefined"&&state.wear!=="any"){state.wear="any";render();save()}}catch(e){}</script>' + s[i:]
    if 'id="pkGroups"' in s and "</body>" in s:
        i = s.rfind("</body>"); s = s[:i] + CBS_JS + s[i:]
    return s


def clicks(s):
    s = re.sub(r'<script id="clk-js">.*?</script>', "", s, flags=re.S)
    s = s.replace('/dmarket\\.com|lis-skins\\.com/.test(a.href)', '/cs\\.money|dmarket\\.com|lis-skins\\.com/.test(a.href)')
    if "</body>" in s:
        i = s.rfind("</body>"); s = s[:i] + CLK_JS + s[i:]
    return s


BB_T = {"ru": ("Подборки под бюджет", "Инвентарь за {B}", "Нож до {B}", "Перчатки до {B}"),
        "en": ("Picks by budget", "Loadout under {B}", "Knife under {B}", "Gloves under {B}")}
BB_CSS = ('<style id="bb-css">.post-bud{margin:34px 0 0;padding:20px 22px;border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.03)}'
          '.post-bud h3{margin:0 0 12px;font:700 1.05rem/1 var(--hud,sans-serif);letter-spacing:.12em;text-transform:uppercase}'
          '.post-bud div{display:flex;flex-wrap:wrap;gap:8px}.post-bud a{padding:8px 12px;border:1px solid rgba(255,255,255,.16);color:var(--ink,#fff);text-decoration:none;font:500 .86rem/1 var(--hud,sans-serif)}'
          '.post-bud a:hover{border-color:#e8402a;color:#fff;background:rgba(232,64,42,.12)}</style>')
_BB = {}


def _bbline(lang):
    if lang not in _BB:
        import budget_pages as bp, price_pages as pp
        h, inv, kn, gl = BB_T[lang]
        items = [(bp.path(lang, m), inv.format(B=bp.money(lang, m))) for m in bp.BUD[lang][1] if m >= (3000 if lang == "ru" else 25)]
        items += [(pp.slug(lang, "knife", m), kn.format(B=bp.money(lang, m))) for m in pp.LIST[(lang, "knife")]]
        items += [(pp.slug(lang, "gloves", m), gl.format(B=bp.money(lang, m))) for m in pp.LIST[(lang, "gloves")]]
        if lang == "ru":
            cols = [(f"/{sl}-skiny-cs2/", f"{nm} сет КС 2") for sl, nm in [("krasnye", "Красный"), ("sinie", "Синий"), ("rozovye", "Розовый"), ("fioletovye", "Фиолетовый"), ("zelenye", "Зелёный"), ("zolotye", "Золотой"), ("oranzhevye", "Оранжевый"), ("biryuzovye", "Бирюзовый"), ("cherno-belye", "Чёрно-белый")]]
            ch = "Сеты по цвету"
        else:
            cols = [(f"/en/{sl}-cs2-skins/", f"{nm} CS2 loadout") for sl, nm in [("red-black", "Red & black"), ("blue", "Blue"), ("pink", "Pink"), ("purple", "Purple"), ("green", "Green"), ("gold", "Gold"), ("orange", "Orange"), ("teal", "Teal"), ("black-white", "Black & white")]]
            ch = "Loadouts by color"
        _BB[lang] = (f'<section class="post-bud"><h3>{h}</h3><div>' + "".join(f'<a href="{u}">{html.escape(l)}</a>' for u, l in items) + "</div>"
                     f'<h3 style="margin-top:18px">{ch}</h3><div>' + "".join(f'<a href="{u}">{html.escape(l)}</a>' for u, l in cols) + "</div></section>")
    return _BB[lang]


def blogbud(s, lang):
    """блок ссылок на бюджетные страницы в каждой статье блога (RU/EN)"""
    s = re.sub(r'<section class="post-bud">.*?</section>', "", s, flags=re.S)
    if lang not in BB_T or '<div class="post-more"' not in s: return s
    s = s.replace('<div class="post-more"', _bbline(lang) + '<div class="post-more"', 1)
    if 'id="bb-css"' not in s: s = s.replace("</head>", BB_CSS + "</head>", 1)
    return s


def fix(s):
    m = re.search(r'<html lang="([^"]+)"', s); lang = LANGOF.get(m.group(1) if m else "ru", "ru")
    o = s
    # конструктор
    s = re.sub(r'const SHOPS = \[.*?\}\s*\];', lambda _: shops_js(lang), s, count=1, flags=re.S)
    s = re.sub(r'data-buy title="[^"]*\$\{sh\.label\}"', 'data-buy title="${sh.long||sh.label}"', s)
    s = re.sub(r'<span class="tx"><small>[^<]*</small><b>\$\{sh\.label\}</b></span>', '<span class="tx"><small>${sh.kick||""}</small><b>${sh.long||sh.label}</b></span>', s)
    s = s.replace('${mark(sh.id,sh.label.slice(0,2).toUpperCase())}', '${mark(sh.id,sh.id==="ad"?"+":sh.label.slice(0,2).toUpperCase())}')
    s = s.replace('target="_blank" rel="noopener sponsored" href="${sh.url("")}">', 'href="${sh.url("")}">')
    if lang != "ru":
        s = s.replace("</svg>Картинка сета</button>", "</svg>" + {"en": "Set image", "de": "Set-Bild", "pt": "Imagem do set", "tr": "Set görseli", "pl": "Obraz zestawu"}[lang] + "</button>")
    s = s.replace('${mark(sh.id,sh.id==="ad"?"+":sh.label.slice(0,2).toUpperCase())}', '${mark(sh.id,sh.mark||sh.label.slice(0,2).toUpperCase())}')
    s = s.replace('${mark(sh.id,sh.label.slice(0,2).toUpperCase(),"ico")}', '${mark(sh.id,sh.mark||sh.label.slice(0,2).toUpperCase(),"ico")}')
    s = re.sub(r'target="_blank" rel="noopener(?: sponsored)?" href="\$\{sh\.url\(queryW\(s\)(?:,s)?\)\}"', lambda m: 'target="_blank" rel="noopener sponsored" href="${sh.url(queryW(s),s)}"', s)
    if "const LOGOS = {" in s and 'csm:["/img/csmoney.png"]' not in s:
        s = s.replace("const LOGOS = {", 'const LOGOS = {\n  csm:["/img/csmoney.png"],', 1)
    for x in STEP4_OLD: s = s.replace(f"<span>{x}</span>", f"<span>{STEP4[lang]}</span>")
    s = re.sub(r'<li><b>4</b><span>[^<]*DMarket[^<]*</span>', f'<li><b>4</b><span>{STEP4[lang]}</span>', s)
    # тексты «где купить»
    s = re.sub(r'<p>[^<]*(?:Купить на DMarket|Buy on DMarket|Kaufen bei DMarket|Comprar na DMarket|DMarket\'ten al|Kup na DMarket)[^<]*</p>', f'<p>{WHERE[lang]}</p>', s)
    s = re.sub(r'"text":"[^"]*(?:кнопка перехода на DMarket|has a DMarket button|Button zu DMarket|botão para a DMarket|DMarket düğmesi var|przycisk do DMarket)[^"]*"', '"text":"' + WHERE[lang] + '"', s)
    # всплывашка скина в блоге: вместо кнопки покупки — цена и заглушка
    s = s.replace('`<a class="sp-buy" href="${dm(name,cur)}" target="_blank" rel="noopener sponsored"><span>${T.buy}</span><b>${price}</b></a>',
                  '`<div class="sp-buy sp-price"><span>${T.mk||""}</span><b>${price}</b></div><a class="sp-ad" href="' + ABOUT[lang] + '#partners">' + AD[lang][1] + ' →</a>')
    s = re.sub(r'buy:"",(?:mk:"[^"]*",)+', 'buy:"",', s)
    s = re.sub(r'(\{q:"[^"]*",)buy:"[^"]*"', lambda m: m.group(1) + 'buy:"",mk:"' + {"ru": "Цена на рынке", "en": "Market price", "de": "Marktpreis", "pt": "Preço de mercado", "tr": "Piyasa fiyatı", "pl": "Cena rynkowa"}[lang] + '"', s)
    # таблицы цен в статьях блога: убрать ссылки DMarket
    s = re.sub(r'<td class="pb"><a href="https://dmarket\.com[^"]*"[^>]*>DMarket</a></td>', '<td class="pb"></td>', s)
    # списки скинов на цветовых страницах и прочие прямые ссылки на DMarket/Lis-Skins
    s = re.sub(r'<a href="https://(?:dmarket\.com|lis-skins\.com)[^"]*"[^>]*>(?:DMarket|Lis-Skins)</a>', "", s)
    s = re.sub(r'<a href="https://dmarket\.com[^"]*"[^>]*>(.*?)</a>', r"\1", s)
    s = re.sub(r'<a class="sp-ad"[^>]*>.*?</a>', lambda m: '<a class="sp-ad" ' + csmoney.REL + ' href="' + CSM_SEARCH + '${encodeURIComponent(name.replace(/★\\s*/,"").replace(/\\s*\\((Phase \\d|Ruby|Sapphire|Emerald|Black Pearl)\\)$/,"")+(cur?" ("+WF[cur]+")":""))}&' + csmoney.UTM + '"><span><img src="/img/csmoney.png" alt=""><small>' + CSM[lang][1] + '</small>CS.MONEY</span><span>→</span></a>', s)
    s = re.sub(r'<style id="noshop-css">.*?</style>', lambda _: AD_CSS, s, flags=re.S)
    if s != o and 'id="noshop-css"' not in s:
        s = s.replace("</head>", AD_CSS + "</head>", 1)
    import navmore
    s = navmore.nogw(navmore.gametab(navmore.setsmain(navmore.hideabout(navmore.updlink(navmore.gwfirst(s))))))
    s = nogone(unicrumbs(blogtimes(setmap(hudlook(grid14(variety(mysets(fitcolor(moremenu(prolinks(mobbtns(keeppick(dockbtns(ctrlbar(admail(uklinks(newyear(anywear(nodemo(steamfeed(tgbanner(toollinks(spadocs(notwitch(nolimft(feedcache(blogseo(invproxy(sharelinks(feedsafe(cbsheet(mapbg(threed(clicks(blogbud(halloween(shopsfix(gate(perf(brand(s))))), lang))))))))))))))))))))))))))))))))))))
    return s


def main():
    n = 0
    for f in glob.glob(os.path.join(ROOT, "**/*.html"), recursive=True):
        if "/admin/" in f or "/uk/" in f: continue
        t = open(f, encoding="utf-8").read()
        if 'http-equiv="refresh"' in t[:600]: continue
        if 'data-raw-page' in t[:800]: continue
        o = fix(t)
        if o != t: open(f, "w", encoding="utf-8").write(o); n += 1
    os.makedirs(os.path.join(ROOT, "uk"), exist_ok=True)
    open(os.path.join(ROOT, "uk/index.html"), "w", encoding="utf-8").write(ukify(open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()))
    sm = os.path.join(ROOT, "sitemap.xml")
    try:
        x = open(sm, encoding="utf-8").read()
        if "<loc>https://skin-set.com/uk/</loc>" not in x:
            open(sm, "w", encoding="utf-8").write(x.replace("</urlset>", "  <url><loc>https://skin-set.com/uk/</loc><changefreq>daily</changefreq><priority>0.9</priority></url>\n</urlset>", 1))
    except Exception:
        pass
    print(n, "files")


if __name__ == "__main__":
    main()
