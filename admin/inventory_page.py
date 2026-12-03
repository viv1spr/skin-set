# -*- coding: utf-8 -*-
"""Оценка инвентаря CS2 по ссылке на профиль Steam.
Запуск: python3 admin/inventory_page.py  → /ocenka-inventarya/ и /en/inventory-value/
Инвентарь — воркер auth.skin-set.com/invp (публичный инвентарь, кэш 15 мин).
Цены — prices-all.json (все предметы по market_hash_name, ветка prices) + prices.json (скины по качествам) как запасной вариант.
"""
import json, os, sys, html, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "admin"))
from skins_wiki import head, header, FOOT, HOME, SITE, HREFLANG, WIKI  # noqa
from about import LANG_JS  # noqa
import navmore  # noqa
from pagegrid import GRID_CSS  # noqa
import pros_page as PP  # noqa

e = lambda s: html.escape(str(s), quote=True)
URL = {"ru": "/ocenka-inventarya/", "en": "/en/inventory-value/"}
BUILDER = {"ru": "/", "en": "/en/"}
PROXY = "https://skin-set-vercel-inv.vercel.app"  # адрес прокси инвентаря на Vercel, например https://skin-set-inv.vercel.app
FLOAT = {"ru": "/float-kalkulyator-cs2/", "en": "/en/cs2-float-calculator/"}

T = {
 "ru": dict(
   title="Сколько стоит инвентарь КС 2 — проверить стоимость инвентаря CS2 по ссылке Steam",
   desc="Вставь ссылку на профиль Steam и узнай стоимость инвентаря CS2 в рублях по ценам Lis-Skins и Skinport. Самые дорогие скины, ножи и перчатки, сколько стоят скины про-игроков. Бесплатно, без входа.",
   lead_s="Сколько стоит твой инвентарь в КС 2 — по ссылке на Steam, в рублях, по живым ценам площадок. Без входа и пароля.",
   h1="Оценка инвентаря CS2", kick="Оценка инвентаря · бесплатно · без входа", home="Главная",
   lead="Вставь ссылку на профиль Steam, SteamID или ссылку на обмен — посчитаем стоимость инвентаря CS2 в рублях по живым ценам торговых площадок и покажем самые дорогие предметы. Входить в Steam не нужно: мы читаем только открытый инвентарь.",
   L=dict(ph="Ссылка на профиль Steam или SteamID", go="Оценить", wait="Считаем инвентарь…", total="Стоимость инвентаря", items="предметов", valued="оценено",
          unv="Без цены: {n} — обычно это медали, значки и предметы, которые нельзя продать", top="Самые дорогие предметы", all="Весь инвентарь", show="Показать все {n}",
          cats={"knife": "Ножи", "gloves": "Перчатки", "skin": "Скины оружия", "case": "Кейсы и капсулы", "sticker": "Наклейки", "agent": "Агенты", "other": "Другое"},
          priv="Инвентарь закрыт. В Steam: профиль → Редактировать профиль → Приватность → «Инвентарь: открытый», затем попробуй снова через пару минут.",
          nf="Профиль не найден. Проверь ссылку: подойдёт steamcommunity.com/id/ник, steamcommunity.com/profiles/7656… или ссылка на обмен.",
          empty="В инвентаре нет предметов CS2, которые можно оценить.", many="Слишком много проверок подряд. Подожди 10 минут и попробуй снова.",
          err="Steam сейчас не отвечает. Попробуй ещё раз через минуту.", bad="Вставь ссылку на профиль Steam или SteamID64",
          src="Цены — минимальные на торговых площадках (Lis-Skins, Skinport), обновляются каждые 5 минут. В Steam цены обычно на 15–30% выше из-за комиссии.",
          cta="Собрать сет в цвет твоего ножа", cta2="Подберём оружие, перчатки и агента под цвет — в пределах бюджета", buy="Купить", share="Ссылка на оценку скопирована",
          copy="Скопировать ссылку", qty="шт.", est="≈", steam="Войти через Steam", steam2="и сразу оценить свой инвентарь", mine="Оценить мой инвентарь", or_="или по ссылке на профиль", other="Проверить другой профиль", trust=["Бесплатно", "Без пароля и API-ключа", "Цены каждые 5 минут"], ex="Пример оценки", exi="нож, перчатки и AK-47", exn="Инвентарь игрока", steps_h="Как это работает", steps=[("Войди или вставь ссылку", "Steam-вход или ссылка на любой открытый профиль"), ("Считаем по живым ценам", "Каждый предмет — по минимальной цене на площадках"), ("Смотри и собирай сет", "Топ дорогих скинов и сет в цвет твоего ножа")], more_h="Подробнее об оценке инвентаря", kn="Нож", gl="Перчатки", exl="Пример · скины {n}", cta_ex="Собрать такой же сет", cta_me="Собрать сет из инвентаря", pros_h="Сколько стоят скины про-игроков", pros_all="Все игроки", pros_note="Цена ножа, перчаток и основного оружия игрока по текущим ценам"),
   sec=[
    ("Как узнать, сколько стоит инвентарь в КС 2", "1. Открой свой профиль в Steam и скопируй адрес страницы, например steamcommunity.com/id/nickname или steamcommunity.com/profiles/76561198… 2. Вставь ссылку в поле выше и нажми «Оценить». 3. Через пару секунд увидишь стоимость инвентаря CS2 в рублях, сколько предметов посчитано и какие скины самые дорогие. Подходит и ссылка на обмен, и ник из адреса профиля, и SteamID64."),
    ("По каким ценам считаем", "Каждый предмет оцениваем по минимальной цене продажи на Lis-Skins и Skinport с учётом качества (от Factory New до Battle-Scarred), StatTrak и сувенирных версий. Цены обновляются каждые 5 минут. Считаются ножи, перчатки, скины оружия, кейсы, капсулы, наклейки, агенты, нашивки и граффити, в том числе предметы в трейд-бане."),
    ("Почему цена не совпадает со Steam", "Торговая площадка Steam берёт 15% комиссии, а вывести с неё деньги нельзя, поэтому там всё дороже на 15–30%. Сервисы моментального выкупа, наоборот, платят на 10–40% меньше рынка. Мы показываем рыночную цену: сколько стоит такой же предмет у самого дешёвого продавца прямо сейчас."),
    ("Как проверить чужой инвентарь", "Вставь ссылку на профиль друга или любого игрока: если инвентарь открыт, оценка сработает так же, как для твоего. Справа — сколько стоят скины про-игроков: donk, s1mple, ZywOo, m0NESY, NiKo и других. Открой игрока, чтобы посмотреть его нож, перчатки и оружие с ценами."),
    ("Как открыть инвентарь, если он скрыт", "Если видишь «Инвентарь закрыт», зайди в Steam: профиль → «Редактировать профиль» → «Настройки приватности» и поставь «Инвентарь: открытый». Профиль тоже должен быть открытым. Steam применяет настройку через пару минут. Открытый инвентарь безопасен: предметы видны, но забрать их без подтверждения в Steam Guard нельзя."),
    ("Что не входит в оценку", "Не учитываются вклеенные наклейки, точный float и редкие паттерны: Blue Gem у Case Hardened или фазы Doppler (Ruby, Sapphire, Emerald стоят в разы дороже). Такие предметы оцениваются как обычная версия, поэтому реальная стоимость может быть выше. Качество по float подскажет [калькулятор float](" + FLOAT["ru"] + "). Узнал стоимость — собери из своего ножа и перчаток цельный сет в [конструкторе Skinset](/)."),
   ],
   faq=[("Это бесплатно и безопасно?", "Да. Оценка бесплатная, вход через Steam не нужен: мы читаем только открытый инвентарь по ссылке, как любой посетитель твоего профиля. Пароль, Steam Guard и API-ключ никогда не нужны — если сайт их просит, это мошенники."),
        ("Почему пишет, что инвентарь закрыт?", "В настройках приватности Steam инвентарь скрыт. Поставь «Инвентарь: открытый» в разделе «Настройки приватности» профиля и подожди пару минут."),
        ("Можно ли узнать стоимость чужого инвентаря?", "Да, если у человека открыт профиль и инвентарь: вставь ссылку на его профиль Steam."),
        ("Как часто обновляются цены?", "Цены на площадках обновляются каждые 5 минут, сам инвентарь кэшируется на 15 минут — новые предметы появятся в оценке примерно через четверть часа."),
        ("Учитываются ли наклейки и float?", "Наклейки на оружии и точный float — нет: предмет оценивается по минимальной цене его качества. Отдельные наклейки в инвентаре учитываются."),
        ("Сколько стоит средний инвентарь CS2?", "У большинства игроков инвентарь стоит от нескольких сотен до нескольких тысяч рублей — основную стоимость обычно дают нож и перчатки. Один нож почти всегда дороже всех остальных скинов вместе."),
        ("Почему у меня оценено не всё?", "Медали, значки за операции, монеты и подарочные предметы нельзя продать, поэтому у них нет цены. Также могут не оцениться очень редкие предметы, которых сейчас никто не продаёт.")],
   faq_h="Вопросы и ответы", note="Skinset не связан с Valve и Steam. Цены — ориентир по торговым площадкам, не предложение о покупке."),
 "en": dict(
   title="CS2 Inventory Value Checker — How Much Is My CS2 Inventory Worth?",
   desc="Free CS2 inventory value checker: paste your Steam profile link to see what your CS2 inventory is worth at live market prices, plus your most expensive skins, knives, gloves and cases. No login needed.",
   lead_s="See what your CS2 inventory is worth at live marketplace prices, plus your most valuable skins. Free, no password.",
   h1="CS2 inventory value", kick="Inventory value · free · no login", home="Home",
   lead="Paste a Steam profile link, SteamID or trade link to see what your CS2 inventory is worth at live marketplace prices and which items are the most valuable. No Steam login: we only read the public inventory.",
   L=dict(ph="Steam profile link or SteamID", go="Check value", wait="Checking inventory…", total="Inventory value", items="items", valued="priced",
          unv="No price: {n}, usually medals, coins and items that can't be sold", top="Most valuable items", all="Full inventory", show="Show all {n}",
          cats={"knife": "Knives", "gloves": "Gloves", "skin": "Weapon skins", "case": "Cases & capsules", "sticker": "Stickers", "agent": "Agents", "other": "Other"},
          priv="This inventory is private. In Steam: Profile → Edit Profile → Privacy Settings → Inventory: Public, then try again in a couple of minutes.",
          nf="Profile not found. Use steamcommunity.com/id/name, steamcommunity.com/profiles/7656… or a trade link.",
          empty="No CS2 items that can be priced.", many="Too many checks in a row. Wait 10 minutes and try again.",
          err="Steam isn't responding right now. Try again in a minute.", bad="Paste a Steam profile link or SteamID64",
          src="Prices are the lowest marketplace listings (Lis-Skins, Skinport), refreshed every 5 minutes. Steam Market prices are usually 15–30% higher because of fees.",
          cta="Build a set to match your knife", cta2="We'll match weapons, gloves and an agent to its color, within budget", buy="Buy", share="Link copied",
          copy="Copy link", qty="pcs", est="≈", steam="Sign in through Steam", steam2="and check your own inventory instantly", mine="Check my inventory", or_="or paste a profile link", other="Check another profile", trust=["Free", "No password or API key", "Prices every 5 min"], ex="Example result", exi="knife, gloves and AK-47", exn="Player inventory", steps_h="How it works", steps=[("Sign in or paste a link", "Steam sign-in or a link to any public profile"), ("We price every item", "Lowest live marketplace price per item"), ("See it and build a set", "Top items and a set to match your knife")], more_h="More about inventory value", kn="Knife", gl="Gloves", exl="Example · {n}'s skins", cta_ex="Build the same set", cta_me="Build a set from it", pros_h="What pro players' skins cost", pros_all="All players", pros_note="Knife, gloves and main weapons at current prices"),
   sec=[
    ("How to check your CS2 inventory value", "1. Open your Steam profile and copy the page address, e.g. steamcommunity.com/id/nickname or steamcommunity.com/profiles/76561198… 2. Paste it above and press “Check value”. 3. In a few seconds you'll see the total value of your CS2 inventory, how many items were priced and which skins are worth the most. Trade links and vanity names work too, and you can check anyone's inventory as long as it's public."),
    ("Where to find your Steam profile link", "In the Steam client click your name → Profile, then right-click an empty spot → Copy Page URL. In a browser it's in the address bar. A SteamID64 is 17 digits starting with 7656119. Your trade link is under Inventory → Trade Offers → Who can send me trade offers."),
    ("Check someone else's inventory", "Paste a friend's or any player's profile link: if the inventory is public, it works the same as yours. On the right you can see what pro players' skins cost: donk, s1mple, ZywOo, m0NESY, NiKo and more. Open a player to see their knife, gloves and weapons with prices."),
    ("How to make your inventory public", "If you see “inventory is private”, go to Steam: Profile → Edit Profile → Privacy Settings and set Inventory to Public (your profile must be public too). Steam takes a couple of minutes to apply it. A public inventory is safe: people can see your items but can't take them without your Steam Guard confirmation."),
    ("How the value is calculated", "Each item is priced at the lowest current listing on major marketplaces (Lis-Skins and Skinport), by exact wear (Factory New to Battle-Scarred), StatTrak and Souvenir versions. Prices refresh every 5 minutes. Knives, gloves, weapon skins, cases, capsules, stickers, agents, patches and graffiti all count, including items on trade hold."),
    ("Why it differs from Steam and other checkers", "The Steam Community Market takes a 15% fee and its balance can't be withdrawn, so prices there are usually 15–30% higher than on third-party marketplaces. Instant-sell services pay 10–40% below market. We show the market price: what the same item costs from the cheapest seller right now."),
    ("What isn't included", "Applied stickers, exact float and rare patterns (Case Hardened blue gems, Doppler phases: Ruby, Sapphire and Emerald are worth several times more) aren't priced separately; such items are valued as the regular version, so the real value can be higher. Use our [float calculator](" + FLOAT["en"] + ") to check wear by float."),
    ("What next", "Once you know your inventory's value, turn it into a matching loadout: in the [Skinset builder](/en/) pick your knife or gloves color and we'll match weapons and an agent in the same palette within your budget."),
   ],
   faq=[("Is it free and safe?", "Yes. It's free and needs no Steam login: we only read the public inventory, like any visitor to your profile. No site ever needs your password, Steam Guard code or API key to check a value; if one asks, it's a scam."),
        ("Why does it say my inventory is private?", "Your Steam privacy settings hide it. Set Inventory to Public under Privacy Settings and wait a couple of minutes."),
        ("Can I check someone else's inventory?", "Yes, if their profile and inventory are public: paste their Steam profile link."),
        ("How often are prices updated?", "Marketplace prices refresh every 5 minutes; the inventory itself is cached for 15 minutes."),
        ("Are stickers and float included?", "Applied stickers and exact float aren't; each item is valued at the lowest price for its wear. Loose stickers in the inventory are counted."),
        ("Why weren't all my items priced?", "Medals, operation coins, badges and gifts can't be sold, so they have no price. Very rare items with no current listings may also be unpriced.")],
   faq_h="FAQ", note="Skinset is not affiliated with Valve or Steam. Prices are a marketplace guide, not an offer to buy."),
}

CSS = """.iv2 h2:not(.h1)::before{content:none!important;display:none!important}
.iv2-hero{padding:34px 34px 26px;border:1px solid #2a2f37;background:#111318;text-align:center}
.iv2-hero h1{font-size:clamp(2rem,4.4vw,3.1rem)!important;margin:0!important}.iv2-hero .lead{border:0!important;padding:0!important;max-width:640px;margin:10px auto 0;color:var(--soft,#b9b4a7)}
.iv-form{display:flex;gap:8px;max-width:720px;margin:22px auto 0}.iv-form input{flex:1;min-width:0;height:52px;padding:0 16px;background:#0b0c0f;border:1px solid #2a2f37;color:#fff;font:500 1rem/1 var(--body,inherit);border-radius:0}
.iv-form input:focus{outline:none;border-color:#c4161c}.iv-form button{height:52px;padding:0 28px;background:#c4161c;border:0;color:#fff;font:600 .95rem/1 var(--hud);letter-spacing:.1em;text-transform:uppercase;cursor:pointer}.iv-form button:hover{background:#d81e25}.iv-form button:disabled{opacity:.6;cursor:wait}
.iv-msg{max-width:720px;margin:10px auto 0;font-size:.9rem;color:var(--soft,#aaa)}.iv-msg:empty{display:none}.iv-msg.bad{color:#ff8a80}
.iv2-alt{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:8px 18px;margin-top:16px;font-size:.86rem;color:#7d786d}
.iv2-alt .t::before{content:"✓";color:#2fbf71;margin-right:6px}
.iv-st{display:inline-flex;align-items:center;gap:8px;color:#9fc8ef;text-decoration:none;cursor:pointer;font:inherit}.iv-st:hover{color:#fff}.iv-st svg{width:18px;height:18px}.iv-st img{width:22px;height:22px;border:1px solid #66c0f4}.iv-st b{font-weight:600}.iv-st small{color:#7d786d;margin-left:4px}.iv-st i{font-style:normal}
.iv2-res{display:grid;grid-template-columns:minmax(0,1fr) 280px;gap:18px;margin:18px 0 34px;align-items:start;scroll-margin-top:80px}
.iv2-sum{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:18px 20px;border:1px solid #2a2f37;background:#111318}
.iv2-sum .l{display:flex;align-items:center;gap:14px;min-width:0}.iv2-sum .l img{width:52px;height:52px;border:1px solid #2a2f37;flex:none}
.iv2-sum .lb{display:block;font:500 .72rem/1.3 var(--mono,monospace);letter-spacing:.12em;text-transform:uppercase;color:#7d786d;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.iv2-sum .tot{display:block;font:700 2.6rem/1.05 var(--hud);color:#f2c14e;margin-top:4px}
.iv2-cta{flex:none;display:inline-flex;align-items:center;height:48px;padding:0 20px;border:1px solid #3a404b;color:#fff;font:600 .85rem/1 var(--hud);letter-spacing:.1em;text-transform:uppercase;text-decoration:none}.iv2-cta:hover{border-color:#c4161c;background:rgba(196,22,28,.12)}
.iv2-bar{display:flex;height:6px;gap:2px;margin-top:10px}.iv2-bar i{display:block;height:100%;min-width:3px}
.iv2-lg{display:flex;flex-wrap:wrap;gap:4px 14px;margin:8px 0 0;font-size:.8rem;color:#b9b4a7}.iv2-lg b{color:#fff;font-weight:600}.iv2-lg span::before{content:"";display:inline-block;width:8px;height:8px;margin-right:6px;background:var(--c)}
.iv2-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:8px}
.iv2-grid .c{display:flex;flex-direction:column;gap:3px;padding:12px;background:#111318;border:1px solid #2a2f37;min-width:0}
.iv2-grid .c img,.iv2-grid .c .ph{width:100%;height:84px;object-fit:contain;margin-bottom:6px;font-size:0}.iv2-grid .c .ph{background:#0d0f13}
.iv2-grid .lb{font:500 .7rem/1.3 var(--mono,monospace);letter-spacing:.1em;text-transform:uppercase;color:#7d786d;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.iv2-grid b{font-weight:500;font-size:.95rem;line-height:1.25;color:#f3f1ea;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.iv2-grid em{font:600 1.05rem/1.2 var(--hud);font-style:normal;color:#f2c14e}.iv2-grid i{font-style:normal;color:#7d786d}
.iv2-grid .pr{display:flex;align-items:baseline;justify-content:space-between;gap:8px}.iv2-grid .pr a{font-size:.76rem;color:#ff5cb0;text-decoration:none}
.iv2-grid:not(.all) .c.x{display:none}
.iv-more{display:block;width:100%;margin-top:8px;height:46px;background:none;border:1px solid #2a2f37;color:#fff;cursor:pointer;font:600 .82rem/1 var(--hud);letter-spacing:.1em;text-transform:uppercase}.iv-more:hover{border-color:#3a404b}
.iv-src{margin:10px 0 0;font-size:.78rem;color:#7d786d}
#ivPv.busy .iv2-sum,#ivPv.busy .iv2-grid{opacity:.35;transition:opacity .2s}
.iv2-pros{border:1px solid #2a2f37;background:#111318}.iv2-pros .hd{padding:14px 14px 12px;border-bottom:1px solid #2a2f37}
.iv2-pros .hd b{display:block;font:500 .72rem/1.3 var(--mono,monospace);letter-spacing:.12em;text-transform:uppercase;color:#7d786d}.iv2-pros .hd small{display:block;margin-top:4px;font-size:.78rem;color:#7d786d}
.iv2-pros a.r{display:grid;grid-template-columns:38px minmax(0,1fr) auto;gap:10px;align-items:center;padding:10px 14px;border-bottom:1px solid #2a2f37;color:#f3f1ea;text-decoration:none}.iv2-pros a.r:hover{background:#14171c}
.iv2-pros .av{width:38px;height:38px;background:#1c2027;display:grid;place-items:center;font:700 1.1rem var(--hud);color:#c4161c;overflow:hidden}.iv2-pros .av img{width:100%;height:100%;object-fit:cover}
.iv2-pros .r b{display:block;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.iv2-pros .r small{display:block;color:#7d786d;font-size:.8rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.iv2-pros .r em{font:600 1rem/1 var(--hud);font-style:normal;color:#f2c14e;white-space:nowrap}
.iv2-pros .all{display:block;padding:12px 14px;color:#b9b4a7;font-size:.9rem;text-decoration:none}.iv2-pros .all:hover{color:#fff}
.iv2-seo{display:grid;grid-template-columns:1fr 1fr;gap:22px 30px;margin:0 0 30px}.iv2-seo h2{margin:0 0 6px!important;padding:0!important;font:600 1.1rem/1.25 var(--hud)!important;letter-spacing:.02em!important;text-transform:uppercase;color:#f3f1ea}.iv2-seo h2::after{display:none!important}
.iv2-seo p,.iv2-seo ol{margin:0;color:#b9b4a7;font-size:.95rem;line-height:1.6}.iv2-seo ol{padding-left:20px}.iv2-seo a{color:#fff}
.iv-sh{font:600 1.3rem/1.1 var(--hud)!important;letter-spacing:.02em;text-transform:uppercase;margin:0 0 12px!important}
.iv-acc details .bd{padding:0 18px 14px;font-size:.92rem;line-height:1.6;color:#b9b4a7}.iv-acc details .bd p{margin:0}.iv-acc summary h3{margin:0!important;font:inherit!important;letter-spacing:inherit!important;text-transform:inherit!important;color:inherit}
@media(max-width:900px){.iv2-res{grid-template-columns:minmax(0,1fr)}.iv2-grid{grid-template-columns:repeat(3,minmax(0,1fr))}.iv2-seo{grid-template-columns:1fr}}
@media(max-width:640px){.iv2-hero{padding:22px 14px 18px}.iv-form{flex-direction:column}.iv-form input{flex:none;width:100%;height:52px;min-height:52px}.iv-form button{width:100%}.iv2-sum{flex-direction:column;align-items:stretch;padding:14px}.iv2-sum .tot{font-size:2.1rem}.iv2-cta{justify-content:center}.iv2-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}.iv2-grid .c{padding:10px}.iv2-grid .c img,.iv2-grid .c .ph{height:64px}}"""

JS = r"""(function(){var PX=window.IVPX||"",L=window.IVL,RATE=window.IVRATE,CUR=window.IVCUR,API="https://auth.skin-set.com/invp?id=";
var W={"Factory New":"FN","Minimal Wear":"MW","Field-Tested":"FT","Well-Worn":"WW","Battle-Scarred":"BS"};
function fmt(usd){var v=usd*RATE;return CUR==="₽"?Math.round(v).toLocaleString("ru-RU")+" ₽":"$"+(v<100?v.toFixed(2):Math.round(v).toLocaleString("en-US"))}
function esc(t){return String(t).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;")}
var f=document.getElementById("ivF"),inp=document.getElementById("ivI"),btn=f.querySelector("button"),msg=document.getElementById("ivM");
var ALL=null,P=null,IMG=null,t5=Math.floor(Date.now()/300000);
function j(u){return fetch(u).then(function(r){if(!r.ok)throw 0;return r.json()})}
var RAW="https://raw.githubusercontent.com/viv1spr/skin-set/prices/";
var prices=Promise.all([j(RAW+"prices-all.json?t="+t5).catch(function(){return j("/data/prices-all.json").catch(function(){return null})}),j(RAW+"prices.json?t="+t5).catch(function(){return j("/data/prices.json").catch(function(){return {}})}),j("/data/skin-img.json").catch(function(){return []})]).then(function(a){ALL=a[0]||{};P=a[1]||{};IMG={};(a[2]||[]).forEach(function(x){IMG[x[0].replace(/^★\s*/,"")]=x[1]})});
/* ссылка на обмен → SteamID64 */
function norm(s){s=String(s||"").trim();var m=s.match(/[?&]partner=(\d+)/);if(m){try{return (BigInt(m[1])+76561197960265728n).toString()}catch(e){}}s=s.replace(/[?#].*$/,"").replace(/\/(inventory|home|games)\/?.*$/i,"").replace(/\/+$/,"");return s}
function cat(n){if(/^★/.test(n))return /Gloves|Hand Wraps/.test(n)?"gloves":"knife";if(/^Sticker \|/.test(n))return "sticker";if(/ Case$| Capsule$|Package$|Case Key$| Pass$|^Sealed Graffiti|Terminal$/.test(n))return /Graffiti/.test(n)?"other":"case";if(/ \| .*\((Factory New|Minimal Wear|Field-Tested|Well-Worn|Battle-Scarred)\)$/.test(n))return "skin";if(/ \| /.test(n)&&!/^(Patch|Music Kit|Charm|Sealed Graffiti)/.test(n))return "agent";return "other"}
function price(n){var k=n.replace(/^★\s*/,"");if(ALL[k])return ALL[k];var m=k.match(/^(StatTrak™ |Souvenir )?(.+?) \((Factory New|Minimal Wear|Field-Tested|Well-Worn|Battle-Scarred)\)$/);if(!m||/^Souvenir/.test(m[1]||""))return 0;var r=P[m[2]]||P[m[2]+" (Phase 2)"];if(!r)return 0;var w=W[m[3]];return m[1]?((r.stw||{})[w]||0):((r.w||{})[w]||0)}
function base(n){return n.replace(/^★\s*/,"").replace(/^(StatTrak™ |Souvenir )/,"").replace(/ \((Factory New|Minimal Wear|Field-Tested|Well-Worn|Battle-Scarred)\)$/,"")}
function img(n){var b=base(n);return IMG&&(IMG[b]||IMG[b+" (Phase 2)"])}
function card(x,i){var im=img(x.n),parts=x.n.replace(/^★\s*/,"").replace(/^(StatTrak™ |Souvenir )/,"").split(" | "),wm=x.n.match(/\(([^)]+)\)$/),q=encodeURIComponent(x.n.replace(/^★\s*/,""));
 var nm=parts[1]?parts[1].replace(/ \([^)]*\)$/,""):parts[0];
 var lb=[(x.c==="knife"||x.c==="gloves"||x.c==="skin")&&parts[1]?parts[0]:L.cats[x.c],wm&&W[wm[1]]?W[wm[1]]:"",/StatTrak/.test(x.n)?"ST":"",x.q>1?x.q+" "+L.qty:""].filter(Boolean).join(" · ");
 var buy=x.p&&(x.c==="knife"||x.c==="gloves"||x.c==="skin");
 return '<div class="c'+(i>=12?' x':'')+'">'+(im?'<img src="https://community.akamai.steamstatic.com/economy/image/'+im+'/256fx192f" alt="'+esc(x.n)+'" loading="lazy">':'<span class="ph"></span>')+'<span class="lb">'+esc(lb)+'</span><b title="'+esc(nm)+'">'+esc(nm)+'</b><span class="pr">'+(x.p?'<em>'+fmt(x.p*x.q)+'</em>':'<i>—</i>')+(buy?'<a href="https://cs.money/market/buy/?search='+q+'&utm_source=mediabuy&utm_medium=skin-set&utm_campaign=market&utm_content=inventory" target="_blank" rel="noopener sponsored">'+L.buy+'</a>':'')+'</span></div>'}
function say(t,bad){msg.textContent=t||"";msg.className="iv-msg"+(bad?" bad":"")}
var pv=document.getElementById("ivPv"),COL={knife:"#e4ae39",skin:"#c4161c",gloves:"#4f7bff",case:"#2ecc71",sticker:"#b05cff",agent:"#ff8a3d",other:"#6b6b78"};
function run(id){id=norm(id);if(!id||id.length<2){say(L.bad,1);return}btn.disabled=true;say("");pv.classList.add("busy");say(L.wait);
 Promise.all([fetch(API+encodeURIComponent(id)).then(function(r){return r.json().catch(function(){return{}}).then(function(d){d._s=r.status;return d})}).then(function(d){
  /* воркер на Cloudflare часто получает от Steam 429 — тогда берём инвентарь через прокси на Vercel */
  if(PX&&d.sid&&!d.private&&(d.error||!(d.items||[]).length))return fetch(PX+"/api/inv?sid="+d.sid).then(function(r){return r.json()}).then(function(x){d.items=x.items||[];d.private=x.private;d.error=x.error;return d}).catch(function(){return d});return d}),prices]).then(function(a){var d=a[0];btn.disabled=false;pv.classList.remove("busy");
  function fail(t){say(t,1)}
  if(d._s===429)return fail(L.many);if(d._s===404||d.error==="profile")return fail(L.nf);if(d.private)return fail(L.priv);if(d.error)return fail(L.err);
  var it=(d.items||[]).map(function(z){var n=z[0],q=z[1]||1;return{n:n,q:q,p:price(n),c:cat(n)}});if(!it.length)return fail(L.empty);
  it.sort(function(x,y){return y.p*y.q-x.p*x.q});var tot=0,cnt=0,vc=0,un=0,C={};it.forEach(function(x){cnt+=x.q;if(x.p){tot+=x.p*x.q;vc+=x.q;C[x.c]=(C[x.c]||0)+x.p*x.q}else un+=x.q});
  var ks=Object.keys(L.cats).filter(function(k){return C[k]}).sort(function(a,b){return C[b]-C[a]});
  var bar=ks.map(function(k){return '<i style="width:'+(C[k]/tot*100).toFixed(1)+'%;background:'+COL[k]+'" title="'+L.cats[k]+'"></i>'}).join("");
  var lg=ks.map(function(k){return '<span style="--c:'+COL[k]+'">'+L.cats[k]+' <b>'+fmt(C[k])+'</b></span>'}).join("");
  var kn=it.filter(function(x){return x.c==="knife"&&x.p})[0],gl=it.filter(function(x){return x.c==="gloves"&&x.p})[0];var setq=[kn,gl].filter(Boolean).map(function(x){return base(x.n).replace(" | ","|")}).join(";");
  pv.innerHTML='<div class="iv2-sum"><div class="l">'+(d.a?'<img src="'+esc(d.a)+'" alt="">':'')+'<div style="min-width:0"><span class="lb">'+esc(d.n||d.sid||"")+' · '+cnt+' '+L.items+(un?' · '+vc+' '+L.valued:'')+'</span><b class="tot">'+fmt(tot)+'</b><div class="iv2-bar">'+bar+'</div></div></div><a class="iv2-cta" href="'+window.IVB+(setq?'?set='+encodeURIComponent(setq):'')+'">'+L.cta_me+'</a></div>'
   +'<div class="iv2-lg">'+lg+'</div><div class="iv2-grid">'+it.map(card).join("")+'</div>'+(it.length>12?'<button class="iv-more" type="button">'+L.show.replace("{n}",it.length)+'</button>':'')+'<p class="iv-src">'+L.src+'</p>';
  var mb=pv.querySelector(".iv-more");if(mb)mb.onclick=function(){pv.querySelector(".iv2-grid").classList.add("all");mb.remove()};
  pv.classList.add("has");say("");if(innerWidth<900){try{pv.scrollIntoView({behavior:"smooth",block:"start"})}catch(e){}}
  try{if(!ME||ME.sid!==d.sid)history.replaceState(null,"","?id="+encodeURIComponent(d.sid||id))}catch(e){}
 }).catch(function(){btn.disabled=false;pv.classList.remove("busy");say(L.err,1)})}
f.addEventListener("submit",function(ev){ev.preventDefault();run(inp.value)});
/* вход через Steam: токен кладёт общий скрипт шапки в localStorage skinset_steam */
var stb=document.getElementById("ivSt"),ME=null,tok=null;try{tok=localStorage.getItem("skinset_steam")}catch(e){}
stb.href="https://auth.skin-set.com/login?r="+encodeURIComponent(location.origin+location.pathname);
function meBtn(){stb.innerHTML=(ME.a?'<img src="'+esc(ME.a)+'" alt="">':'')+'<span><b>'+L.mine+'</b><small>'+esc(ME.n||"")+'</small></span>';stb.removeAttribute("href");stb.setAttribute("role","button");stb.onclick=function(ev){ev.preventDefault();inp.value="";run(ME.sid)}}
var q=new URLSearchParams(location.search).get("id");
if(tok){fetch("https://auth.skin-set.com/me?t="+encodeURIComponent(tok)).then(function(r){return r.ok?r.json():null}).then(function(d){if(d&&d.sid){ME=d;meBtn();if(!q)run(d.sid)}}).catch(function(){})}
if(q){inp.value=q;run(q)}})()"""


def mdlinks(s):
    s = e(s)
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)


IMGS = {x[0].replace("★ ", ""): x[1] for x in json.load(open(os.path.join(ROOT, "data/skin-img.json")))}


def build(lang):
    t = T[lang]; L = t["L"]; url = URL[lang]
    rate, cur = (90, "₽") if lang == "ru" else (1, "$")
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": t["h1"], "url": SITE + url, "description": t["desc"], "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any",
           "inLanguage": lang, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}},
          {"@context": "https://schema.org", "@type": "HowTo", "name": t["sec"][0][0], "step": [{"@type": "HowToStep", "text": x.strip()} for x in re.split(r"\d\. ", t["sec"][0][1]) if x.strip()]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": t["home"], "item": SITE + HOME[lang]}, {"@type": "ListItem", "position": 2, "name": t["h1"], "item": SITE + url}]}]
    alts = "".join(f'<link rel="alternate" hreflang="{HREFLANG[l]}" href="{SITE}{URL[l]}">' for l in URL) + f'<link rel="alternate" hreflang="x-default" href="{SITE}{URL["en"]}">'

    def para(h, p):
        if re.match(r"1\. ", p):
            steps = [x.strip() for x in re.split(r"\d\. ", p) if x.strip()]
            m = re.match(r"(.+?\.)\s+(.+)$", steps[-1]); tail = ""
            if m: steps[-1], tail = m.group(1), m.group(2)
            inner = "<ol>" + "".join(f"<li>{mdlinks(x)}</li>" for x in steps) + "</ol>" + (f"<p>{mdlinks(tail)}</p>" if tail else "")
        else:
            inner = f"<p>{mdlinks(p)}</p>"
        return f'<details><summary><h2>{e(h)}</h2></summary><div class="bd">{inner}</div></details>'
    def para2(h, p):
        if re.match(r"1\. ", p):
            steps = [x.strip() for x in re.split(r"\d\. ", p) if x.strip()]
            m = re.match(r"(.+?\.)\s+(.+)$", steps[-1]); tail = ""
            if m: steps[-1], tail = m.group(1), m.group(2)
            inner = "<ol>" + "".join(f"<li>{mdlinks(x)}</li>" for x in steps) + "</ol>" + (f"<p>{mdlinks(tail)}</p>" if tail else "")
        else:
            inner = f"<p>{mdlinks(p)}</p>"
        return f"<div><h2>{e(h)}</h2>{inner}</div>"
    secs = "".join(para2(h, p) for h, p in t["sec"])
    faqs = "".join(f'<details><summary><h3>{e(q)}</h3></summary><div class="bd"><p>{e(a)}</p></div></details>' for q, a in t["faq"])
    def money(v):
        v = v * rate
        return f"{round(v):,}".replace(",", " ") + " ₽" if cur == "₽" else f"${round(v):,}"
    # пример — реальный сет про-игрока (donk) + список про-игроков с ценами их сетов
    cat = json.load(open(os.path.join(ROOT, "data/catalog.json"))); N = {x["n"]: x for x in cat}
    P = json.load(open(os.path.join(ROOT, "data/pro-loadouts.json")))["players"]
    R = sorted([(p, PP.resolve(p, N)) for p in P], key=lambda z: -PP.total(z[1]))
    ex = next((z for z in R if z[0]["n"] == "donk"), R[0]); exi = sorted(ex[1], key=lambda z: -PP.price(*z))
    COL = {"knife": "#e4ae39", "gloves": "#4f7bff", "skin": "#c4161c"}
    def cardx(x, w):
        c = x["c"] if x["c"] in ("knife", "gloves") else "skin"
        lb = x["w"] + " · " + w
        return (f'<div class="c"><img src="{e(PP.imgurl(x["i"]).replace("360fx360f", "256fx192f"))}" alt="{e(x["n"])}" loading="lazy"><span class="lb">{e(lb)}</span>'
                f'<b title="{e(x["n"])}">{e(x["s"])}</b><span class="pr"><em>{money(PP.price(x, w))}</em></span></div>')
    C = {}
    for x, w in exi:
        k = x["c"] if x["c"] in ("knife", "gloves") else "skin"; C[k] = C.get(k, 0) + PP.price(x, w)
    tot = sum(C.values())
    bar = "".join(f'<i style="width:{v/tot*100:.1f}%;background:{COL[k]}"></i>' for k, v in sorted(C.items(), key=lambda z: -z[1]))
    lg = "".join(f'<span style="--c:{COL[k]}">{e(L["cats"][k])} <b>{money(v)}</b></span>' for k, v in sorted(C.items(), key=lambda z: -z[1]))
    pv = (f'<div class="iv2-sum"><div class="l"><div style="min-width:0"><span class="lb">{e(L["exl"].format(n=ex[0]["n"]))} · {len(exi)} {e(L["items"])}</span><b class="tot">{money(tot)}</b><div class="iv2-bar">{bar}</div></div></div>'
          f'<a class="iv2-cta" href="{e(PP.setlink(lang, ex[1]))}">{e(L["cta_ex"])}</a></div><div class="iv2-lg">{lg}</div>'
          f'<div class="iv2-grid">{"".join(cardx(x, w) for x, w in exi)}</div><p class="iv-src">{e(L["src"])}</p>')
    def av(p):
        ph = PP.photo(p)
        return f'<img src="{ph}" alt="" loading="lazy">' if ph else e(p["n"][0].upper())
    pros = (f'<aside class="iv2-pros"><div class="hd"><b>{e(L["pros_h"])}</b><small>{e(L["pros_note"])}</small></div>'
            + "".join(f'<a class="r" href="{PP.purl(lang, p)}"><span class="av">{av(p)}</span><span style="min-width:0"><b>{e(p["n"])}</b><small>{e(p["t"])}</small></span><em>{money(PP.total(it))}</em></a>' for p, it in R[:8])
            + f'<a class="all" href="{PP.URL[lang]}">{e(L["pros_all"])} →</a></aside>')
    SV = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-9.96 9.17l5.35 2.21a2.8 2.8 0 0 1 1.6-.5h.16l2.38-3.45v-.05a3.77 3.77 0 1 1 3.77 3.77h-.09l-3.4 2.42v.13a2.83 2.83 0 0 1-5.62.47L2.4 14.7A10 10 0 1 0 12 2Zm-4.72 15.2-1.23-.51a2.13 2.13 0 1 0 1.17-2.92l1.27.53a1.57 1.57 0 1 1-1.2 2.9Zm9.5-7.3a2.51 2.51 0 1 0-2.5 2.52 2.52 2.52 0 0 0 2.5-2.52Zm-4.39 0a1.89 1.89 0 1 1 1.89 1.89 1.89 1.89 0 0 1-1.89-1.89Z"/></svg>'
    body = (f'<nav class="crumbs"><a href="{HOME[lang]}">{e(t["home"])}</a> › {e(t["h1"])}</nav>'
            f'<section class="iv2-hero"><h1>{e(t["h1"])}</h1><p class="lead">{e(t["lead_s"])}</p>'
            f'<form class="iv-form" id="ivF" autocomplete="off"><input id="ivI" name="id" type="text" inputmode="url" spellcheck="false" placeholder="{e(L["ph"])}" aria-label="{e(L["ph"])}"><button type="submit">{e(L["go"])}</button></form>'
            f'<div class="iv-msg" id="ivM" role="status"></div>'
            f'<div class="iv2-alt"><a class="iv-st" id="ivSt" href="https://auth.skin-set.com/login">{SV}<span><b>{e(L["steam"])}</b><small>{e(L["steam2"])}</small></span></a>{"".join(f"<span class=t>{e(x)}</span>" for x in L["trust"])}</div></section>'
            f'<div class="iv2-res"><div id="ivPv" aria-live="polite">{pv}</div>{pros}</div>'
            f'<div class="iv2-seo">{secs}</div>'
            f'<h2 class="iv-sh">{e(t["faq_h"])}</h2><div class="iv-acc">{faqs}</div><p class="note">{e(t["note"])}</p>'
            f'<script>window.IVL={json.dumps(L, ensure_ascii=False)};window.IVRATE={rate};window.IVCUR={json.dumps(cur)};window.IVB={json.dumps(BUILDER[lang])};window.IVPX={json.dumps(PROXY)};</script><script>{JS}</script>')
    h = head(lang, t["title"], t["desc"], SITE + url, alts, ld).replace("</head>", f"<style>{CSS}{GRID_CSS}</style></head>")
    p = h + f'\n<body>\n{header(lang, {l: URL.get(l, URL["en"]) for l in HOME})}\n<main class="iv iv2 pg">\n{body}\n</main>\n<footer><p>{e(FOOT[lang])}</p></footer>\n</body>\n</html>\n'
    p = p.replace(f'<a href="{WIKI[lang]}" class=on>', f'<a href="{WIKI[lang]}">', 1)
    return navmore.fix(p.replace("</body>", LANG_JS + "</body>", 1))


def main():
    for lang in URL:
        f = os.path.join(ROOT, URL[lang].strip("/"), "index.html"); os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, "w", encoding="utf-8").write(build(lang))
    sm = os.path.join(ROOT, "sitemap.xml"); xml = open(sm, encoding="utf-8").read()
    for u in URL.values():
        if f"<loc>{SITE}{u}</loc>" not in xml:
            xml = xml.replace("</urlset>", f"  <url><loc>{SITE}{u}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n</urlset>")
    open(sm, "w", encoding="utf-8").write(xml)
    print("ok")


if __name__ == "__main__":
    main()
