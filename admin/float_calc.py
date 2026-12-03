# -*- coding: utf-8 -*-
"""Калькулятор float CS2: float → качество, цены скина по всем качествам (обычный и StatTrak), где переплата.
Запуск: python3 admin/float_calc.py  → /float-kalkulyator-cs2/ и /en/cs2-float-calculator/
Список скинов — из data/catalog.json, цены — живые (ветка prices, запасной вариант /data/prices.json).
"""
import json, os, sys, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "admin"))
from skins_wiki import head, header, FOOT, HOME, SITE, HREFLANG, WIKI  # noqa
from about import LANG_JS  # noqa
import navmore  # noqa
from pagegrid import GRID_CSS  # noqa

e = lambda s: html.escape(str(s), quote=True)
URL = {"ru": "/float-kalkulyator-cs2/", "en": "/en/cs2-float-calculator/"}
T = {
 "ru": dict(title="Флоат в КС 2: калькулятор float, таблица качеств и цены скинов",
   desc="Что такое float в CS2 и как он влияет на качество и цену скина. Введи float — узнаешь качество (FN, MW, FT, WW, BS), диапазон float у скина и живые цены по всем качествам и StatTrak.",
   h1="Калькулятор float CS2", kick="Float · качество · цена", home="Главная",
   lead="Выбери скин и введи float — покажем качество, сколько до соседнего и цены по всем качествам. Как окно осмотра в игре, только с ценами площадок.",
   L=dict(fl="Float скина", flph="например 0,1534", wear="Качество", next_up="До лучшего качества", next_dn="До худшего качества", none="—",
          sk="Скин", skph="Начни вводить: карамбит допплер, AK Redline",range="У этого скина float только от {a} до {b} — такого экземпляра не бывает",rgl="Float у скина:",nf="Ничего не нашли — попробуй по-английски",frm="от", reg="Обычный", st="StatTrak", na="нет", cheap="дешевле всего", step="Шаг вверх", buy="Купить",
          src="Цены живые, обновляются несколько раз в день. Минимальная цена на площадках, без наклеек.", open="Страница скина →", empty="Выбери скин, чтобы увидеть цены",
          names={"FN": "Factory New · Прямо с завода", "MW": "Minimal Wear · Немного поношенное", "FT": "Field-Tested · После полевых испытаний", "WW": "Well-Worn · Поношенное", "BS": "Battle-Scarred · Закалённое в боях"},
          bad="Float — число от 0 до 1", insp="Осмотр", price_in="Цена {w}", to="До {w}", rng="Float у скина", cheapest="Дешевле всего", tbl="Цены {n} по всем качествам", hint="Введи float, чтобы узнать качество",
          n_best="Float {f} — один из лучших {w}: выглядит почти как {u}, а стоит на {d} меньше.", n_worst="Float {f} у нижней границы {w} — внешне ближе к {dn}. Если важен вид, ищи экземпляр с float поменьше.", n_mid="{w}: float от {a} до {b}. Переход в {u} стоит {d}.", n_top="{w} — лучшее качество, которое бывает у этого скина.", n_cheap="{u} сейчас стоит {p} — не дороже, чем {w}. Бери {u}: выглядит лучше за те же деньги.", tbl_h="Таблица float по качествам CS2", col=["Качество", "Сокращение", "Float", "Как выглядит"], look=["Рисунок без потёртостей", "Едва заметные потёртости", "Заметный износ по краям", "Сильный износ, рисунок местами стёрт", "Рисунок сильно стёрт"]),
   sec=[("Что такое float в КС 2", "Float (флоат, износ) — число от 0 до 1, которое скин получает при выпадении и больше никогда не меняет. Чем меньше float, тем чище рисунок. По float определяется качество: до 0,07 — Factory New, выше 0,45 — Battle-Scarred. Два скина одного качества тоже выглядят по-разному: FT с float 0,16 почти не отличить от MW, а FT с 0,37 уже похож на Well-Worn."),
        ("Как пользоваться калькулятором", "Выбери скин в поиске (можно по-русски: «калаш редлайн», «карамбит допплер») и вставь float из окна осмотра в игре или из карточки на площадке. Калькулятор покажет качество, сколько осталось до соседнего, диапазон float у этого скина и минимальные цены по каждому качеству и StatTrak. Отметку на шкале можно двигать мышкой или пальцем."),
        ("Почему у скина нет Factory New", "У многих скинов диапазон float уже, чем от 0 до 1. AWP | Asiimov выпадает с float от 0,18, поэтому бывает только в FT, WW и BS. Doppler, Fade и Marble Fade, наоборот, заканчиваются на 0,08 и бывают лишь FN и MW. Калькулятор затеняет на шкале ту часть, которой у выбранного скина не бывает."),
        ("Где выгодно экономить", "Factory New в среднем стоит почти в 4 раза дороже Field-Tested. Если шаг вверх по качеству стоит в разы дороже, а скин тёмный или матовый, бери качество пониже: в игре разницу почти никто не заметит. Лучшая покупка — экземпляр у верхней границы качества, например FT с float 0,15–0,18. Подробнее — в статьях «[Качество скинов CS2](/blog/kachestvo-skinov-cs2-fn-mw-ft-ww-bs/)» и «[Float и паттерн](/blog/float-i-pattern-skinov-cs2/)».")],
   faq=[("Какое качество у float 0,15?", "Ровно 0,15 — это уже Field-Tested: Minimal Wear заканчивается на 0,15, граница относится к следующему качеству."),
        ("Можно ли изменить float скина?", "Нет. Float задаётся при выпадении и не меняется, сколько бы ты ни играл."),
        ("Почему у скина нет Factory New?", "У скина ограничен диапазон float. Например, AWP | Asiimov выпадает только с float от 0,18, поэтому бывает лишь в FT, WW и BS."),
        ("Где взять float своего скина?", "Осмотри скин в инвентаре CS2 — float показан в окне осмотра. На торговых площадках он указан в карточке предмета."),
        ("Что такое флоат в КС 2?", "Флоат (float, износ) — число от 0 до 1, которое показывает, насколько потёрт рисунок скина. Чем меньше float, тем лучше качество: до 0,07 — Factory New, выше 0,45 — Battle-Scarred."),
        ("Какой float считается хорошим?", "Для каждого качества хорошим считается float у нижней границы: например, FT с float 0,15–0,16 выглядит почти как MW, и за такие экземпляры часто доплачивают.")],
   faq_h="Вопросы и ответы", note="Skinset не связан с Valve. Цены — ориентир по торговым площадкам."),
 "en": dict(title="CS2 Float Calculator and Float Table: Wear by Float and Skin Prices",
   desc="CS2 float calculator: enter a float to get the wear (FN, MW, FT, WW, BS). Pick a skin to see live prices for every wear, StatTrak, and where you overpay.",
   h1="CS2 float calculator", kick="Float · wear · price", home="Home",
   lead="Pick a skin and enter a float to see its wear, how far it is from the next one and live prices for every wear. Like the in-game inspect window, with marketplace prices.",
   L=dict(fl="Skin float", flph="e.g. 0.1534", wear="Wear", next_up="To better wear", next_dn="To worse wear", none="—",
          sk="Skin", skph="Start typing: Karambit Doppler, AK Redline",range="This skin's float only goes from {a} to {b}, so no such copy exists",rgl="Float range:",nf="Nothing found",frm="from", reg="Regular", st="StatTrak", na="none", cheap="cheapest", step="Step up", buy="Buy",
          src="Live prices, refreshed several times a day. Lowest marketplace price, no stickers.", open="Skin page →", empty="Pick a skin to see prices",
          names={"FN": "Factory New", "MW": "Minimal Wear", "FT": "Field-Tested", "WW": "Well-Worn", "BS": "Battle-Scarred"},
          bad="Float is a number from 0 to 1", insp="Inspect", price_in="{w} price", to="To {w}", rng="Float range", cheapest="Cheapest", tbl="{n} prices for every wear", hint="Enter a float to get the wear",
          n_best="Float {f} is one of the best {w} copies: it looks almost like {u} and costs {d} less.", n_worst="Float {f} sits at the bottom of {w} and looks closer to {dn}. If looks matter, find a lower float.", n_mid="{w}: float from {a} to {b}. Moving up to {u} costs {d}.", n_top="{w} is the best wear this skin comes in.", n_cheap="{u} costs {p} right now, no more than {w}. Get {u}: it looks better for the same money.", tbl_h="CS2 float table by wear", col=["Wear", "Code", "Float", "What it looks like"], look=["No visible wear", "Barely visible scratches", "Noticeable wear on edges", "Heavy wear, pattern partly gone", "Pattern heavily worn"]),
   sec=[("What float is in CS2", "Float (wear value) is a number from 0 to 1 a skin gets when it drops; it never changes. The lower the float, the cleaner the pattern. Float sets the wear: up to 0.07 is Factory New, above 0.45 is Battle-Scarred. Two skins of the same wear can still look different: FT at 0.16 is hard to tell from MW, while FT at 0.37 looks almost Well-Worn."),
        ("How to use the calculator", "Search for a skin and paste the float from the in-game inspect window or a marketplace listing. You'll see the wear, how far it is from the next one, the skin's float range and the lowest price for every wear and StatTrak. You can drag the marker on the bar with a mouse or finger."),
        ("Why a skin has no Factory New", "Many skins have a narrower float range than 0–1. AWP | Asiimov drops from 0.18, so it only comes in FT, WW and BS. Doppler, Fade and Marble Fade end at 0.08 and only come in FN and MW. The calculator shades the part of the bar the selected skin can't have."),
        ("Where to save", "Factory New costs almost 4× Field-Tested on average. If a step up costs several times more and the skin is dark or matte, go lower: almost nobody will notice in game. The best buy is a copy near the top of its wear, like FT at 0.15–0.18. More in our guides to [CS2 wear](/en/blog/kachestvo-skinov-cs2-fn-mw-ft-ww-bs/) and [float and pattern](/en/blog/float-i-pattern-skinov-cs2/).")],
   faq=[("What wear is float 0.15?", "Exactly 0.15 is already Field-Tested: Minimal Wear ends at 0.15 and the boundary belongs to the next wear."),
        ("Can a skin's float change?", "No. Float is set on drop and stays the same however much you play."),
        ("Why does a skin have no Factory New?", "Its float range is capped. AWP | Asiimov only drops with float 0.18 and above, so it comes in FT, WW and BS only."),
        ("Where do I find my skin's float?", "Inspect the skin in your CS2 inventory; the float is shown in the inspect window. Marketplaces list it on the item card.")],
   faq_h="FAQ", note="Skinset is not affiliated with Valve. Prices are a marketplace guide."),
}

CSS = """.fx2 .lead{border:0!important;padding:0!important}.fc h2:not(.h1)::before{content:none!important;display:none!important}
.fx{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);margin:22px 0 8px;border:1px solid #2a2f37}
.fx-st{position:relative;display:grid;place-items:center;min-height:400px;background:#0e1014;overflow:hidden}
.fx-st img{width:84%;max-height:330px;object-fit:contain;transform:rotate(-8deg);filter:drop-shadow(0 26px 24px rgba(0,0,0,.7));transition:filter .3s}
.fx-st .tg{position:absolute;left:16px;top:14px;padding:3px 8px;font:500 .7rem/1.2 var(--mono,monospace);letter-spacing:.1em;text-transform:uppercase;border:1px solid #2a2f37;color:#b9b4a7}
.fx-st .wl{position:absolute;right:16px;bottom:14px;font:500 .74rem/1.2 var(--mono,monospace);color:#7d786d}
.fx-pn{padding:22px;background:#111318;border-left:1px solid #2a2f37;min-width:0}
.fx-pn label{display:block;font:500 .7rem/1 var(--mono,monospace);letter-spacing:.12em;text-transform:uppercase;color:#7d786d;margin:0 0 8px}
.fx-pn input{width:100%;box-sizing:border-box;height:50px;padding:0 14px;background:#0b0c0f;border:1px solid #2a2f37;color:#fff;font:500 1rem/1 var(--body,inherit);border-radius:0}.fx-pn input:focus{outline:none;border-color:#c4161c}
#fcF{font:500 1.15rem/1 var(--mono,monospace)}
.fx-srch{position:relative;margin-bottom:16px}
.fx-nm{margin:0 0 16px}.fx-nm small{display:block;font:500 .72rem/1.2 var(--mono,monospace);letter-spacing:.12em;text-transform:uppercase;color:#7d786d}.fx-nm b{display:block;font:700 1.8rem/1.1 var(--hud);text-transform:uppercase;letter-spacing:.02em;margin-top:4px}.fx-nm a{font-size:.85rem;color:#b9b4a7}
.fc-bar{position:relative;display:flex;height:32px;margin:40px 0 6px;cursor:ew-resize;touch-action:none;user-select:none}
.fc-bar span{display:flex;align-items:center;padding-left:6px;font:600 .78rem/1 var(--hud);color:#0b0c0f;border-right:2px solid #111318;pointer-events:none;opacity:.55;overflow:hidden;box-sizing:border-box}.fc-bar span.on{opacity:1}
.fc-bar i{position:absolute;top:-10px;bottom:-6px;width:2px;margin-left:-1px;background:#fff;pointer-events:none}
.fc-bar i b{position:absolute;top:-2px;left:50%;transform:translate(-50%,-100%);padding:3px 8px;background:#fff;color:#111;font:500 .8rem/1.2 var(--mono,monospace);white-space:nowrap}
.fc-bar .off{position:absolute;top:0;bottom:0;background:repeating-linear-gradient(135deg,rgba(11,12,15,.9) 0 6px,rgba(11,12,15,.72) 6px 12px);pointer-events:none}.fc-bar .off-l{left:0}.fc-bar .off-r{right:0}
.fx-ax{position:relative;height:16px;font:500 .72rem/1 var(--mono,monospace);color:#7d786d}.fx-ax span{position:absolute;transform:translateX(-50%)}.fx-ax span:first-child{transform:none}.fx-ax span:last-child{transform:translateX(-100%)}
.fx-kv{display:grid;grid-template-columns:1fr 1fr;gap:1px;background:#2a2f37;border:1px solid #2a2f37;margin-top:16px}.fx-kv div{padding:10px 12px;background:#111318;min-width:0}
.fx-kv span{display:block;font:500 .68rem/1.2 var(--mono,monospace);letter-spacing:.1em;text-transform:uppercase;color:#7d786d}.fx-kv b{display:block;margin-top:5px;font:600 1.15rem/1.15 var(--hud);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.fx-kv b.pr{color:#f2c14e}
.fx-note{margin:14px 0 0;min-height:4.5em;font-size:.92rem;line-height:1.5;color:#b9b4a7}.fx-note .warn{color:#ff8a80}
.fx-tb{border:1px solid #2a2f37;margin:0 0 34px}.fx-tb h2{margin:0!important;padding:14px 16px!important;border-bottom:1px solid #2a2f37;font:600 1rem/1.2 var(--hud)!important;letter-spacing:.04em!important;text-transform:uppercase}.fx-tb h2::after{display:none!important}
.fc-t{width:100%;border-collapse:collapse}.fc-t th,.fc-t td{padding:11px 16px;border-bottom:1px solid #2a2f37;text-align:left;font-size:.93rem;white-space:nowrap}.fc-t tr:last-child td{border-bottom:0}
.fc-t th{font:500 .68rem/1 var(--mono,monospace);letter-spacing:.1em;text-transform:uppercase;color:#7d786d;background:#14171c}.fc-t td b{font:600 1rem var(--hud)}.fc-t .pr{color:#f2c14e;font:600 1rem var(--hud)}
.fc-t tr.cur td{background:#14171c}.fc-t tr.cur td:first-child{box-shadow:inset 3px 0 0 var(--c,#c4161c)}.fc-t em{font-style:normal;font-size:.72rem;color:#2fbf71;margin-left:6px}.fc-t .up{color:#b9b4a7;font-size:.85rem}.fc-t a{color:#ff5cb0;text-decoration:none}.fc-t .na{color:#5c5850}
.fc-ac{position:absolute;left:0;right:0;top:100%;z-index:30;max-height:420px;overflow-y:auto;background:#14171c;border:1px solid #3a404b;box-shadow:0 18px 40px rgba(0,0,0,.6)}.fc-ac[hidden]{display:none}
.fc-ac button{display:flex;align-items:center;gap:12px;width:100%;padding:7px 12px;background:none;border:0;border-bottom:1px solid rgba(255,255,255,.05);color:#fff;text-align:left;cursor:pointer;font:inherit}.fc-ac button.on,.fc-ac button:hover{background:rgba(255,255,255,.07)}
.fc-ac img,.fc-ac .ph{width:64px;height:48px;object-fit:contain;flex:none}.fc-ac .nm{flex:1;min-width:0}.fc-ac .nm b{display:block;font-size:.95rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.fc-ac .nm small{color:#7d786d;font-size:.78rem}
.fc-ac em{font-style:normal;font-size:.82rem;color:#f2c14e;white-space:nowrap}.fc-ac-none{padding:12px;color:#7d786d;font-size:.88rem}
.fc-src{margin:8px 16px 12px;font-size:.78rem;color:#7d786d}
.fx-seo{display:grid;grid-template-columns:1fr 1fr;gap:22px 30px;margin:0 0 30px}.fx-seo h2{margin:0 0 6px!important;padding:0!important;font:600 1.1rem/1.25 var(--hud)!important;letter-spacing:.02em!important;text-transform:uppercase}.fx-seo h2::after{display:none!important}.fx-seo p{margin:0;color:#b9b4a7;font-size:.95rem;line-height:1.6}.fx-seo a{color:#fff}
.fx-sh{font:600 1.3rem/1.1 var(--hud)!important;letter-spacing:.02em;text-transform:uppercase;margin:0 0 12px!important}
.fx-acc details .bd{padding:0 18px 14px;font-size:.92rem;line-height:1.6;color:#b9b4a7}.fx-acc details .bd p{margin:0}.fx-acc summary h3{margin:0!important;font:inherit!important;letter-spacing:inherit!important;text-transform:inherit!important;color:inherit}
.fx-wrap{overflow-x:auto}
@media(max-width:860px){.fx{grid-template-columns:minmax(0,1fr)}.fx-st{min-height:220px}.fx-st img{max-height:200px}.fx-pn{border-left:0;border-top:1px solid #2a2f37;padding:16px}.fx-seo{grid-template-columns:1fr}.fc-t th,.fc-t td{padding:9px 10px;font-size:.84rem}.fx-nm b{font-size:1.5rem}}"""

JS = r"""(function(){var L=window.FCL,CAT=window.FCCAT,W=["FN","MW","FT","WW","BS"],B=[0,.07,.15,.38,.45,1],COL=["#2fbf71","#9bd14b","#f2c14e","#f08a3c","#c4161c"],FULL={FN:"Factory New",MW:"Minimal Wear",FT:"Field-Tested",WW:"Well-Worn",BS:"Battle-Scarred"};
var RATE=window.FCRATE,CUR=window.FCCUR,P=null,IMG=null;function fmt(usd){var v=usd*RATE;return CUR==="₽"?Math.round(v).toLocaleString("ru-RU")+" ₽":"$"+(v<10?v.toFixed(2):Math.round(v).toLocaleString("en-US"))}
var dec=CUR==="₽"?",":".";function fF(v,n){return v.toFixed(n==null?4:n).replace(".",dec)}
var fi=document.getElementById("fcF"),bar=document.getElementById("fcBar"),si=document.getElementById("fcS"),kv=document.getElementById("fcKV"),note=document.getElementById("fcNote"),out=document.getElementById("fcOut"),stg=document.getElementById("fcImg"),nmE=document.getElementById("fcNm"),wl=document.getElementById("fcWl");
var mk=bar.querySelector("i");
function wearOf(f){for(var i=0;i<5;i++)if(f<B[i+1]||i===4)return i}
var RG=[0,1],SK=null;
function rgBar(){var o=bar.querySelector(".off-l"),q=bar.querySelector(".off-r");if(!o){o=document.createElement("b");o.className="off off-l";q=document.createElement("b");q.className="off off-r";bar.appendChild(o);bar.appendChild(q)}o.style.width=(RG[0]*100)+"%";q.style.width=((1-RG[1])*100)+"%"}
function getF(){var s=fi.value.replace(",",".").trim();if(!s)return null;var f=parseFloat(s);return isNaN(f)||f<0||f>1?NaN:f}
function pr(k){var r=SK&&P&&P[SK[0]];return r&&r.w&&r.w[k]||0}
function exists(i){return RG[0]<B[i+1]-1e-9&&RG[1]>B[i]+1e-9}
function render(){var f=getF(),sp=bar.querySelectorAll("span");sp.forEach(function(x){x.classList.remove("on")});
 var i=(f===null||isNaN(f))?-1:wearOf(f);
 if(i<0){mk.style.display="none"}else{mk.style.display="";mk.style.left=(f*100)+"%";mk.querySelector("b").textContent=fF(f);sp[i].classList.add("on")}
 if(stg){stg.style.filter=i<0?"":"drop-shadow(0 26px 24px rgba(0,0,0,.7)) saturate("+(1-i*.12)+") brightness("+(1-i*.05)+")"}
 wl.textContent=i<0?"":FULL[W[i]]+" · "+fF(f);
 var cells=[];
 if(i<0){var best=null;W.forEach(function(k,j){if(pr(k)&&(best===null||pr(k)<pr(W[best])))best=j});
  cells=[[L.wear,'<b>—</b>'],[L.rng,'<b>'+fF(RG[0],2)+' – '+fF(RG[1],2)+'</b>'],[L.cheapest+(best!==null?' · '+W[best]:''),best!==null?'<b class="pr">'+fmt(pr(W[best]))+'</b>':'<b>—</b>'],[L.price_in.replace("{w}","FN"),pr("FN")?'<b class="pr">'+fmt(pr("FN"))+'</b>':'<b>—</b>']];
  note.innerHTML=isNaN(f)?'<span class="warn">'+L.bad+'</span>':L.hint}
 else{var w=W[i],u=-1,dn=-1;for(var j=i-1;j>=0;j--)if(exists(j)){u=j;break}for(j=i+1;j<5;j++)if(exists(j)){dn=j;break}
  cells=[[L.wear,'<b style="color:'+COL[i]+'">'+FULL[w]+'</b>'],[L.price_in.replace("{w}",w),pr(w)?'<b class="pr">'+fmt(pr(w))+'</b>':'<b>—</b>']];
  if(u>=0){cells.push([L.to.replace("{w}",W[u]),'<b>'+fF(f-B[i])+'</b>']);cells.push([L.price_in.replace("{w}",W[u]),pr(W[u])?'<b class="pr">'+fmt(pr(W[u]))+'</b>':'<b>—</b>'])}
  else{cells.push([L.rng,'<b>'+fF(RG[0],2)+' – '+fF(RG[1],2)+'</b>']);cells.push([L.st,(SK&&P&&P[SK[0]]&&(P[SK[0]].stw||{})[w])?'<b class="pr">'+fmt(P[SK[0]].stw[w])+'</b>':'<b>—</b>'])}
  var lo=Math.max(B[i],RG[0]),hi=Math.min(B[i+1],RG[1]),pos=(f-lo)/Math.max(1e-6,hi-lo),t;
  if(f<RG[0]-1e-9||f>RG[1]+1e-9)t='<span class="warn">'+L.range.replace("{a}",fF(RG[0],2)).replace("{b}",fF(RG[1],2))+'</span>';
  else if(u<0)t=L.n_top.replace("{w}",FULL[w]);
  else if(pr(w)&&pr(W[u])&&pr(W[u])<=pr(w))t=L.n_cheap.split("{u}").join(W[u]).replace("{w}",w).replace("{p}",fmt(pr(W[u])));
  else if(pos<.15&&pr(w)&&pr(W[u]))t=L.n_best.replace("{f}",fF(f)).replace("{w}",w).replace("{u}",W[u]).replace("{d}",fmt(pr(W[u])-pr(w)));
  else if(pos>.85&&dn>=0)t=L.n_worst.replace("{f}",fF(f)).replace("{w}",w).replace("{dn}",W[dn]);
  else t=L.n_mid.replace("{w}",FULL[w]).replace("{a}",fF(lo,2)).replace("{b}",fF(hi,2)).replace("{u}",W[u]).replace("{d}",pr(w)&&pr(W[u])?"+"+fmt(pr(W[u])-pr(w))+" (×"+(pr(W[u])/pr(w)).toFixed(1).replace(".",dec)+")":"—");
  note.innerHTML=t}
 kv.innerHTML=cells.map(function(c){return '<div><span>'+c[0]+'</span>'+c[1]+'</div>'}).join("");
 out.querySelectorAll("tr[data-w]").forEach(function(r){r.classList.toggle("cur",i>=0&&r.dataset.w===W[i])})}
function onF(){render();try{var q=new URLSearchParams(location.search);if(SK)q.set("skin",SK[0]);var f=getF();if(f!==null&&!isNaN(f))q.set("float",fi.value);else q.delete("float");history.replaceState(null,"","?"+q.toString())}catch(e){}}
fi.addEventListener("input",onF);fi.addEventListener("focus",function(){fi.select()});
var drag=false;function setX(ev){var r=bar.getBoundingClientRect(),f=Math.min(RG[1],Math.max(RG[0],(ev.clientX-r.left)/r.width));fi.value=fF(f).replace(dec,dec);onF()}
bar.addEventListener("pointerdown",function(ev){drag=true;try{bar.setPointerCapture(ev.pointerId)}catch(x){}setX(ev);ev.preventDefault()});
bar.addEventListener("pointermove",function(ev){if(drag)setX(ev)});["pointerup","pointercancel"].forEach(function(t){bar.addEventListener(t,function(){drag=false})});
bar.addEventListener("keydown",function(ev){var f=getF()||0,d=ev.shiftKey?.05:.005;if(ev.key==="ArrowRight"){fi.value=fF(Math.min(RG[1],f+d));onF();ev.preventDefault()}if(ev.key==="ArrowLeft"){fi.value=fF(Math.max(RG[0],f-d));onF();ev.preventDefault()}});
function show(){var n=si.value.trim();var c=CAT.find(function(x){return x[0].toLowerCase()===n.toLowerCase()});if(c)SK=c;c=SK;if(!c)return;
 RG=c[2]||[0,1];rgBar();var parts=c[0].split(" | ");nmE.innerHTML='<small>'+esc(parts[1]?parts[0]:"")+'</small><b>'+esc(parts[1]||parts[0])+'</b>'+(c[1]?'<a href="'+c[1]+'">'+L.open+'</a>':'');
 var im=IMG&&IMG[c[0]];if(im){stg.src="https://community.akamai.steamstatic.com/economy/image/"+im+"/512fx384f";stg.alt=c[0]}
 if(!P){render();return}
 var r=P[c[0]]||{},w=r.w||{},sw=r.stw||{},best=null;W.forEach(function(k){if(w[k]&&(best===null||w[k]<w[best]))best=k});
 var rows=W.map(function(k,i){var v=w[k],s=sw[k],up="";if(v&&i>0){for(var j=i-1;j>=0;j--)if(w[W[j]]){up='<span class="up">'+W[j]+' ×'+(w[W[j]]/v).toFixed(1).replace(".",dec)+'</span>';break}}
  var q=encodeURIComponent(c[0].replace(/\s*\((Phase \d|Ruby|Sapphire|Emerald|Black Pearl)\)$/,"")+" ("+FULL[k]+")");
  return '<tr data-w="'+k+'" style="--c:'+COL[i]+'"><td><b style="color:'+COL[i]+'">'+k+'</b> '+FULL[k]+'</td><td class="mono">'+fF(B[i],2)+'–'+fF(B[i+1],2)+'</td><td>'+(v?'<span class="pr">'+fmt(v)+'</span>'+(k===best?'<em>'+L.cheap+'</em>':''):'<span class="na">'+L.na+'</span>')+'</td><td>'+(s?fmt(s):'<span class="na">—</span>')+'</td><td>'+up+'</td><td>'+(v?'<a href="https://cs.money/market/buy/?search='+q+'&utm_source=mediabuy&utm_medium=skin-set&utm_campaign=market&utm_content=link" target="_blank" rel="noopener sponsored">'+L.buy+'</a>':'')+'</td></tr>'}).join("");
 out.innerHTML='<h2>'+esc(L.tbl.replace("{n}",c[0]))+'</h2><div class="fx-wrap"><table class="fc-t"><thead><tr><th>'+L.wear+'</th><th>Float</th><th>'+L.reg+'</th><th>'+L.st+'</th><th>'+L.step+'</th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div><p class="fc-src">'+L.src+'</p>';
 render()}
/* поиск скина: свой выпадающий список с картинками и ценами, понимает русские названия */
var AL={"калаш":"ak-47","ак47":"ak-47","ак":"ak-47","авп":"awp","эвп":"awp","м4а4":"m4a4","м4а1":"m4a1-s","м4":"m4","дигл":"desert eagle","дигл":"desert eagle","юсп":"usp-s","усп":"usp-s","глок":"glock-18","карамбит":"karambit","керамбит":"karambit","бабочка":"butterfly","баттерфляй":"butterfly","байонет":"bayonet","штык":"bayonet","м9":"m9 bayonet","талон":"talon","флип":"flip","фальшион":"falchion","кукри":"kukri","скелет":"skeleton","нож":"knife","перчатки":"gloves","перчи":"gloves","спорт":"sport","драйвер":"driver","спец":"specialist","мото":"moto","гидра":"hydra",
 "допплер":"doppler","доплер":"doppler","гамма":"gamma","фейд":"fade","азимов":"asiimov","редлайн":"redline","вулкан":"vulcan","лор":"lore","драгон":"dragon","сапфир":"sapphire","рубин":"ruby","изумруд":"emerald","жемчуг":"black pearl","паутина":"crimson web","кейс":"case hardened","тигр":"tiger tooth","мрамор":"marble fade","гунгнир":"gungnir","хоул":"howl","вой":"howl","нео":"neon","принтстрим":"printstream","слотер":"slaughter","хайпер":"hyper beast","огненный":"fire serpent","пандора":"pandora","вайс":"vice","кримсон":"crimson","кимоно":"kimono","хедж":"hedge maze","неон":"neon","эмеральд":"emerald","сапфировый":"sapphire","рубиновый":"ruby","фаза":"phase","атомик":"atomic","бокс":"box"};
var ALK=Object.keys(AL);var norm=function(t){t=String(t).toLowerCase().replace(/ё/g,"е").replace(/[★|()]/g," ");t=t.replace(/[а-я][а-я0-9]*/g,function(w){if(AL[w])return AL[w];if(w.length>=2){for(var i=0;i<ALK.length;i++)if(ALK[i].indexOf(w)===0)return AL[ALK[i]]}return w});return t.replace(/-/g," ").replace(/\s+/g," ").trim()};
var IDX=CAT.map(function(c,i){return{c:c,i:i,t:norm(c[0]),w:norm(c[0].split(" | ")[0])}});
var box=document.createElement("div");box.className="fc-ac";box.hidden=true;si.insertAdjacentElement("afterend",box);var res=[],hi=0;
function minP(n){var r=P&&P[n];if(!r||!r.w)return null;var v=null;W.forEach(function(k){if(r.w[k]&&(v===null||r.w[k]<v))v=r.w[k]});return v}
function search(q){var qn=norm(q);if(!qn)return[];var tk=qn.split(" ");var out=[];IDX.forEach(function(x){var ok=true,sc=0;for(var j=0;j<tk.length;j++){var k=tk[j],p=x.t.indexOf(k);if(p<0){ok=false;break}sc+=p===0?0:(x.t.charAt(p-1)===" "?1:3)}if(!ok)return;if(x.w.indexOf(qn)===0)sc-=2;if(x.t===qn)sc-=10;out.push([sc,x.i,x.c])});out.sort(function(a,b){return a[0]-b[0]||a[1]-b[1]});return out.slice(0,12).map(function(z){return z[2]})}
function esc(t){return String(t).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;")}
function draw(){if(!res.length){box.innerHTML='<div class="fc-ac-none">'+L.nf+'</div>';box.hidden=!si.value.trim();return}
 box.innerHTML=res.map(function(c,i){var im=IMG&&IMG[c[0]],pp=minP(c[0]),parts=c[0].split(" | ");return '<button type="button" data-i="'+i+'"'+(i===hi?' class="on"':'')+'>'+(im?'<img src="https://community.akamai.steamstatic.com/economy/image/'+im+'/96fx72f" alt="" loading="lazy">':'<span class="ph"></span>')+'<span class="nm"><b>'+esc(parts[1]||parts[0])+'</b><small>'+esc(parts[1]?parts[0]:"")+'</small></span>'+(pp?'<em>'+L.frm+' '+fmt(pp)+'</em>':'')+'</button>'}).join("");box.hidden=false}
function pick(c){si.value=c[0];box.hidden=true;show();onF();si.blur()}
si.addEventListener("input",function(){res=search(si.value);hi=0;draw()});
si.addEventListener("blur",function(){setTimeout(function(){if(SK&&si.value.trim()!==SK[0]&&box.hidden)si.value=SK[0]},150)});si.addEventListener("focus",function(){si.select();if(si.value.trim()){res=search(si.value);hi=0;draw()}});
si.addEventListener("keydown",function(e){if(box.hidden||!res.length)return;if(e.key==="ArrowDown"){hi=(hi+1)%res.length;draw();e.preventDefault()}else if(e.key==="ArrowUp"){hi=(hi-1+res.length)%res.length;draw();e.preventDefault()}else if(e.key==="Enter"){pick(res[hi]);e.preventDefault()}else if(e.key==="Escape"){box.hidden=true}});
box.addEventListener("mousedown",function(e){var b=e.target.closest("[data-i]");if(b){e.preventDefault();pick(res[+b.dataset.i])}});
document.addEventListener("click",function(e){if(e.target!==si&&!box.contains(e.target))box.hidden=true});
fetch("/data/skin-img.json").then(function(r){return r.json()}).then(function(a){IMG={};a.forEach(function(x){IMG[x[0].replace(/^★\s*/,"")]=x[1]});if(P)show()}).catch(function(){});
function load(){var t=Math.floor(Date.now()/60000);return fetch("https://raw.githubusercontent.com/viv1spr/skin-set/prices/prices.json?t="+t).then(function(r){if(!r.ok)throw 0;return r.json()}).catch(function(){return fetch("/data/prices.json").then(function(r){return r.json()})})}
var Q=new URLSearchParams(location.search),q0=Q.get("skin"),qf=Q.get("float");si.value=q0||window.FCDEF[0];fi.value=qf||(q0?"":window.FCDEF[1]);show();render();
load().then(function(p){P=p;show()})})()"""


def catalog(lang):
    d = json.load(open(os.path.join(ROOT, "data/catalog.json")))
    base = WIKI[lang]
    try:
        FR = json.load(open(os.path.join(ROOT, "data/float-ranges.json")))
    except Exception:
        FR = {}
    return [[x["n"], (base + x["u"] + "/") if x.get("u") else ""] + ([FR[x["n"]]] if x["n"] in FR else []) for x in d]


def build(lang):
    t = T[lang]; L = t["L"]; url = URL[lang]
    cat = catalog(lang)
    rate, cur = (90, "₽") if lang == "ru" else (1, "$")
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": t["h1"], "url": SITE + url, "description": t["desc"], "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}]
    alts = "".join(f'<link rel="alternate" hreflang="{HREFLANG[l]}" href="{SITE}{URL[l]}">' for l in URL) + f'<link rel="alternate" hreflang="x-default" href="{SITE}{URL["en"]}">'
    bar = "".join(f'<span style="width:{w}%;background:{c}">{k}</span>' for k, w, c in (("FN", 7, "#2fbf71"), ("MW", 8, "#9bd14b"), ("FT", 23, "#f2c14e"), ("WW", 7, "#f08a3c"), ("BS", 55, "#c4161c"))) + '<i style="display:none"><b></b></i>'

    def mdlinks(s):
        import re
        s = e(s)
        return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
    secs = "".join(f"<div><h2>{e(h)}</h2><p>{mdlinks(p)}</p></div>" for h, p in t["sec"])
    COLS = ["#2fbf71", "#9bd14b", "#f2c14e", "#f08a3c", "#c4161c"]; BB = [0, .07, .15, .38, .45, 1]; WW = ["FN", "MW", "FT", "WW", "BS"]
    FULL = ["Factory New", "Minimal Wear", "Field-Tested", "Well-Worn", "Battle-Scarred"]
    ff = (lambda v: f"{v:.2f}".replace(".", ",")) if lang == "ru" else (lambda v: f"{v:.2f}")
    ftab = (f'<div class="fx-tb"><h2>{e(L["tbl_h"])}</h2><div class="fx-wrap"><table class="fc-t"><thead><tr>{"".join(f"<th>{e(c)}</th>" for c in L["col"])}</tr></thead><tbody>'
            + "".join(f'<tr><td>{FULL[i]}</td><td><b style="color:{COLS[i]}">{WW[i]}</b></td><td class="mono">{ff(BB[i])} – {ff(BB[i+1])}</td><td>{e(L["look"][i])}</td></tr>' for i in range(5))
            + '</tbody></table></div></div>')
    defs = ["AK-47 | Bloodsport", "0,0712" if lang == "ru" else "0.0712"]
    if not any(c[0] == defs[0] for c in cat): defs[0] = "AK-47 | Redline"
    axis = "".join(f'<span style="left:{v*100:g}%">{ff(v) if v else "0"}</span>' for v in (0, .15, .45, 1))
    body = (f'<nav class="crumbs"><a href="{HOME[lang]}">{e(t["home"])}</a> › {e(t["h1"])}</nav><h1 class="pg-h">{e(t["h1"])}</h1><p class="lead pg-l">{e(t["lead"])}</p>'
            f'<div class="fx"><div class="fx-st"><span class="tg">{e(L["insp"])}</span><img id="fcImg" alt="" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" width="512" height="384"><span class="wl" id="fcWl"></span></div>'
            f'<div class="fx-pn"><label for="fcS">{e(L["sk"])}</label><div class="fx-srch"><input id="fcS" autocomplete="off" spellcheck="false" placeholder="{e(L["skph"])}"></div>'
            f'<div class="fx-nm" id="fcNm"></div>'
            f'<label for="fcF">{e(L["fl"])}</label><input id="fcF" inputmode="decimal" autocomplete="off" placeholder="{e(L["flph"])}">'
            f'<div class="fc-bar" id="fcBar" tabindex="0" role="slider" aria-label="Float" aria-valuemin="0" aria-valuemax="1">{bar}</div><div class="fx-ax">{axis}</div>'
            f'<div class="fx-kv" id="fcKV"></div><p class="fx-note" id="fcNote"></p></div></div>'
            f'<div class="fx-tb" id="fcOut"></div>'
            f'<div class="fx-seo">{secs}</div>{ftab}'
            f'<h2 class="fx-sh">{e(t["faq_h"])}</h2><div class="fx-acc">{"".join(f"<details><summary><h3>{e(q)}</h3></summary><div class=bd><p>{e(a)}</p></div></details>" for q, a in t["faq"])}</div><p class="note">{e(t["note"])}</p>'
            f'<script>window.FCL={json.dumps(L, ensure_ascii=False)};window.FCCAT={json.dumps(cat, ensure_ascii=False, separators=(",", ":"))};window.FCRATE={rate};window.FCCUR={json.dumps(cur)};window.FCDEF={json.dumps(defs, ensure_ascii=False)};</script><script>{JS}</script>')
    h = head(lang, t["title"], t["desc"], SITE + url, alts, ld).replace("</head>", f"<style>{CSS}{GRID_CSS}</style></head>")
    p = h + f'\n<body>\n{header(lang, {l: URL.get(l, URL["en"]) for l in HOME})}\n<main class="fc fx2 pg">\n{body}\n</main>\n<footer><p>{e(FOOT[lang])}</p></footer>\n</body>\n</html>\n'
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
