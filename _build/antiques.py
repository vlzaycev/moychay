"""Antiques from the tea house collection (/antiques/, /ru/antiques/).

A catalogue, not a shop: prices in THB or USD, no online payment. Guests buy at the tea house or ask for delivery:
EN buttons go to WhatsApp (with the item named in the message), RU buttons go to Telegram.

Data: _content/antiques/items.json (one entry per item, texts EN/RU, price, media).
Media: img/antiques/<slug>-<n>-600.webp / -1200.webp (4:5); "shots" says what each photo shows, for its alt text.
"show": false keeps an item off the site (e.g. until the owner confirms it is for sale).
"""
import json
import os
from html import escape, unescape
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "_content", "antiques", "items.json")
WA = "https://wa.me/66817959110"
TG = "https://t.me/moychay_phuket"

ITEMS = [i for i in json.load(open(DATA, encoding="utf-8"))["items"] if i.get("show", True)]

GROUPS = [
    ("art", dict(en="Scrolls and art", ru="Свитки и искусство")),
    ("jade", dict(en="Jade, stones and amulets", ru="Нефрит, камни и обереги")),
    ("ware", dict(en="Teaware and ceramics", ru="Чайная посуда и керамика")),
    ("decor", dict(en="Furniture and decor", ru="Мебель и декор")),
]

ARROW = '<svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg>'


def price(item, lang):
    """'100000฿' / '$2300' – house style, no space before ฿ (as commerce.thb)."""
    n = str(item["price"])   # no thousands separators: 2000฿, $2300
    return f"${n}" if item["currency"] == "USD" else f"{n}฿"


SOLD = {"en": "Sold", "ru": "Продано"}


def price_html(item, lang, cls=""):
    """Price line, or the «Sold» label for items that found their owner ("sold": true in items.json)."""
    c = f' class="{cls}"' if cls else ""
    if item.get("sold"):
        return f'<p{c}><span class="aq-sold">{SOLD[lang]}</span></p>'
    return f'<p{c}>{price(item, lang)}</p>'


def plain(s):
    return unescape(s).replace("\u00a0", " ").replace("«", '"').replace("»", '"')


def msg_url(item, lang):
    if lang == "ru":
        return TG
    T = item["en"]
    return f"{WA}?text={quote('Hi! I am interested in the antique item: ' + plain(T['name']) + ' (' + price(item, 'en') + ')')}"


SHOTS = {
    "overall": dict(en="general view", ru="общий вид"),
    "medium": dict(en="closer view", ru="крупнее"),
    "details": dict(en="detail", ru="деталь"),
    "scale": dict(en="in hands, for scale", ru="в руках, для масштаба"),
    "interior": dict(en="in the interior", ru="в интерьере"),
}


def photo_alts(item, lang, alt):
    """One alt per photo: the item's alt plus what this shot shows, unique within the item."""
    shots = item.get("shots") or []
    out, seen = [], {}
    for k in range(item.get("photos", 0)):
        sh = shots[k] if k < len(shots) else None
        if not sh:
            out.append(alt if k == 0 else f"{alt} – {k + 1}")
            continue
        label = SHOTS[sh][lang]
        seen[label] = seen.get(label, 0) + 1
        out.append(f"{alt} – {label}" + (f" {seen[label]}" if seen[label] > 1 else ""))
    return out


PHOTO_V = "?v=2"   # bump when photos are replaced or reordered under the same names: Cloudflare caches images for a month


def media(item, lang, alt):
    slug = item["slug"]
    figs = []
    for k, a in enumerate(photo_alts(item, lang, alt), 1):
        load = 'loading="lazy" ' if k > 1 or not item.get("_first") else ""
        figs.append(f'<li><img src="{{{{root}}}}img/antiques/{slug}-{k}-600.webp{PHOTO_V}" '
                    f'srcset="{{{{root}}}}img/antiques/{slug}-{k}-600.webp{PHOTO_V} 600w, {{{{root}}}}img/antiques/{slug}-{k}-1200.webp{PHOTO_V} 1200w" '
                    f'sizes="(min-width:1000px) 30vw, (min-width:640px) 46vw, 92vw" {load}decoding="async" '
                    f'width="1200" height="1500" alt="{escape(a)}"></li>')
    if not figs:
        return f'<div class="aq-none"><span>{"Фото скоро" if lang == "ru" else "Photos coming soon"}</span></div>'
    return f'<ul class="aq-media" tabindex="0" aria-label="{escape(alt)}">{"".join(figs)}</ul>'


_STORIES = None


def story(slug, lang):
    """Published antiques-category article about this item (with [[antique: slug]] in its text), or None."""
    global _STORIES
    if _STORIES is None:
        import re
        import blog
        _STORIES = {}
        # Only an item's own story (category antiques) counts; guides that embed the card don't.
        for p in (p for p in blog.load() if p["published"] and p.get("category") == "antiques"):
            for s in re.findall(r"^\[\[antique:\s*(.+?)\s*\]\]", p["body"], re.M):
                _STORIES.setdefault((p["language"], s), p["slug"])
    return _STORIES.get((lang, slug))


def card(item, L, P):
    lang = L["lang"]
    T = item[lang]
    alt = T.get("alt") or plain(T["name"])
    note = f'<p class="aq-note">{T["note"]}</p>' if T.get("note") else ""
    size = f'<p class="aq-size">{T["size"]}</p>' if T.get("size") else ""
    sold = item.get("sold")
    label = P["ask_sold"] if sold else P["ask"]
    st = story(item["slug"], lang)
    st = f'<p class="aq-story"><a href="{L["lp"]}blog/{st}/">{P["story"]}</a></p>' if st else ""
    many = item.get("photos", 0) > 1
    hint = f'<p class="aq-count" aria-hidden="true">{P["swipe"] if many else ""}</p>'
    # fixed row structure (media, hint, title, price, body) – rows line up across a grid row via subgrid
    return f'''      <li class="aq-card{" is-sold" if sold else ""}" id="{item["slug"]}">
        {media(item, lang, alt)}
        {hint}
        <h3>{T["name"]}</h3>
        <div class="aq-price">{price_html(item, lang)}{"" if sold else note}</div>
        <div class="aq-body">
          <p>{T["desc"]}</p>{size}{st}
          <a class="tlink" href="{msg_url(item, lang)}" target="_blank" rel="noopener" data-track="{L["msg_event"]}" data-place="antiques_{item["slug"]}"><svg class="bi" aria-hidden="true"><use href="#{L["msg_icon"]}"/></svg>{label}</a>
        </div>
      </li>'''


def jsonld(lang, page_url):
    """ItemList of Products with Offers: price and currency only (no online checkout).
    Only items with photos: Google requires an image for product results, and a stand-in photo would be misleading."""
    els = []
    for pos, it in enumerate([i for i in ITEMS if i.get("photos")], 1):
        T = it[lang]
        prod = {"@type": "Product", "name": plain(T["name"]), "description": plain(T["desc"]),
                "url": f"{page_url}#{it['slug']}",
                "offers": {"@type": "Offer", "price": str(it["price"]), "priceCurrency": it["currency"],
                           "availability": "https://schema.org/" + ("SoldOut" if it.get("sold") else "InStock"),
                           "url": f"{page_url}#{it['slug']}",
                           "seller": {"@type": "Organization", "name": "Moychay Phuket"}}}
        prod["image"] = [f"https://teaphuket.com/img/antiques/{it['slug']}-{k}-1200.webp{PHOTO_V}" for k in range(1, min(it["photos"], 3) + 1)]
        els.append({"@type": "ListItem", "position": pos, "item": prod})
    return {"@type": "ItemList", "name": PAGE[lang]["h1"], "numberOfItems": len(els), "itemListElement": els}


def builder(L, P, cfg):
    lang = L["lang"]
    crumbs = (f'<ol class="crumbs"><li><a href="{L["lp"]}">Moychay Phuket</a></li>'
              f'<li aria-current="page">{P["crumb"]}</li></ol>')
    msg = (f'<a class="btn" href="{L["msg_order_url"] if lang == "ru" else WA + "?text=" + quote(P["wa_text"])}" target="_blank" rel="noopener" '
           f'data-track="{L["msg_event"]}" data-place="antiques_hero"><svg class="bi" aria-hidden="true"><use href="#{L["msg_icon"]}"/></svg>{P["cta"]}</a>')
    toc = "".join(f'<a href="#{g}">{n[lang]}</a>' for g, n in GROUPS if any(i["group"] == g for i in ITEMS))
    sections = []
    first = True
    for g, names in GROUPS:
        items = [i for i in ITEMS if i["group"] == g]
        if not items:
            continue
        if first:
            items[0] = {**items[0], "_first": True}
            first = False
        cards = "\n".join(card(i, L, P) for i in items)
        sections.append(f'''<section class="sec aq-sec" id="{g}" aria-labelledby="{g}-h">
  <div class="wrap">
    <h2 id="{g}-h">{names[lang]}</h2>
    <ul class="aq-grid">
{cards}
    </ul>
  </div>
</section>''')
    how = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in P["how"])
    return f'''<section class="phero phero-text" id="home">
  <div class="wrap">
    <div>
      <nav aria-label="{L["crumbs_label"]}">{crumbs}</nav>
      <h1 class="long">{P["h1"]}</h1>
      <p class="lead">{P["lead"]}</p>
      <div class="actions">
        {msg}
      </div>
      <nav class="aq-toc" aria-label="{P["toc_label"]}">{toc}</nav>
    </div>
  </div>
</section>

{chr(10).join(sections)}

<section class="sec aq-how" id="how-to-buy">
  <div class="wrap split">
    <h2 class="rv">{P["how_h2"]}</h2>
    <div class="copy">
      <dl class="info">{how}</dl>
      <div class="actions more">
        {msg}
      </div>
    </div>
  </div>
</section>'''


PAGE = dict(
    en=dict(
        title="Antiques for Sale in Phuket – Tea House Collection | Moychay Phuket",
        desc="Antiques from the Moychay Phuket tea house in Bang Tao: calligraphy scrolls, jade bracelets, Chinese and Japanese ceramics. Buy in person or with delivery.",
        crumb="Antiques", h1="Antiques from our tea house",
        lead="Scrolls, jade, old teaware and things that live in our tea house on Boat Avenue. Each piece is one of a kind. Come and see it in person or message us to reserve it and arrange delivery.",
        cta="Ask on WhatsApp", ask="Ask about this item on WhatsApp", ask_sold="Ask about similar pieces on WhatsApp", swipe="Swipe for more photos →",
        story="Read the story of this piece",
        wa_text="Hi! I'd like to ask about the antiques on teaphuket.com",
        toc_label="Sections",
        how_h2="How to buy",
        how=[
            ("See it in person", "Every item is at Moychay Phuket, 2nd floor of Boat Avenue, Bang Tao. Open daily 11:00–22:00 – ask the tea master to show you the piece."),
            ("Reserve or order delivery", "Message us on WhatsApp with the item you like. We'll answer your questions, send more photos and agree on delivery."),
            ("Prices", "Prices are in Thai baht or US dollars, as listed for each item. Every piece is one of a kind."),
            ("Payment", "There is no online payment on the site. You pay at the tea house or as agreed with us when you order."),
        ],
    ),
    ru=dict(
        title="Антиквариат на Пхукете – коллекция чайной | Moychay Phuket",
        desc="Антиквариат из чайной Moychay Phuket на Бангтао: каллиграфические свитки, нефритовые браслеты, китайская и японская керамика. Купить в чайной или с доставкой.",
        crumb="Антиквариат", h1="Антиквариат из нашей чайной",
        lead="Свитки, нефрит, старая чайная посуда и вещи, которые живут в нашей чайной на Boat Avenue. Каждый предмет – в единственном экземпляре. Приходите посмотреть вживую или напишите нам, чтобы отложить предмет и договориться о доставке.",
        cta="Написать в Telegram", ask="Спросить о предмете в Telegram", ask_sold="Спросить о похожих предметах в Telegram", swipe="Листайте, чтобы увидеть больше →",
        story="Читать историю предмета",
        wa_text="",
        toc_label="Разделы",
        how_h2="Как купить",
        how=[
            ("Посмотреть вживую", "Все предметы находятся в Moychay Phuket, на втором этаже Boat Avenue на Бангтао. Открыто каждый день с 11:00 до 22:00 – попросите чайного мастера показать предмет."),
            ("Отложить или заказать доставку", "Напишите нам в Telegram, какой предмет вам понравился. Ответим на вопросы, пришлём дополнительные фото и договоримся о доставке."),
            ("Цены", "Цены указаны в тайских батах или долларах США – так, как отмечено у каждого предмета. Все предметы в единственном экземпляре."),
            ("Оплата", "Онлайн-оплаты на сайте нет. Оплатить можно в чайной или по договорённости при заказе."),
        ],
    ),
)
