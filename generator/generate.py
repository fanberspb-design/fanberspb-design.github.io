#!/usr/bin/env python3
"""Генератор статического учебного магазина «Домовой» (демо, не настоящий магазин).

Разметка повторяет учебные песочницы для парсинга: article.product_pod, p.price_color,
p.instock.availability, li.next, боковое меню категорий. Запуск: python3 generate.py [OUT_DIR]
"""
from __future__ import annotations

import html
import shutil
import sys
from pathlib import Path

SHOP = "Учебный магазин «Домовой»"
PER_PAGE = 20

# (slug, название, эмодзи, [(название, цена ₽, в наличии, короткое описание)])
CATALOG = [
    ("home", "Товары для дома", "🏠", [
        ("Набор постельного белья 1,5-спальный, хлопок", 2490, True, "Комплект из пододеяльника, простыни и двух наволочек, сатин."),
        ("Подушка анатомическая с эффектом памяти", 1890, True, "Поддерживает шею во сне, съёмный чехол можно стирать."),
        ("Одеяло всесезонное 140×205 см", 3290, True, "Лёгкое стёганое одеяло с наполнителем из микроволокна."),
        ("Плед флисовый 150×200 см, серый", 990, True, "Мягкий плед для дивана и кресла, не электризуется."),
        ("Полотенце банное махровое 70×140 см", 690, True, "Плотность 450 г/м², хорошо впитывает влагу."),
        ("Набор махровых полотенец, 3 шт.", 1190, True, "Два полотенца для лица и одно банное, хлопок."),
        ("Коврик для ванной противоскользящий", 540, True, "Быстро сохнет, нижняя сторона с резиновыми присосками."),
        ("Штора для ванной водоотталкивающая 180×180", 780, True, "Полиэстер с пропиткой, в комплекте кольца."),
        ("Органайзер для хранения вещей, 3 секции", 860, True, "Складной тканевый короб для шкафа или антресоли."),
        ("Вешалка напольная для одежды", 1650, False, "Металлический каркас, регулируемая высота."),
        ("Корзина для белья складная, 55 л", 920, True, "Плотная ткань, удобные ручки, держит форму."),
        ("Сушилка для белья напольная", 1790, True, "Раскладная, 18 м длины сушильных линий."),
        ("Гладильная доска 110×34 см", 2350, True, "Регулировка высоты, подставка под утюг."),
        ("Светильник настольный светодиодный", 1390, True, "Три режима яркости, гибкая стойка."),
        ("Лампа светодиодная E27, 10 Вт, 4 шт.", 490, True, "Тёплый белый свет, срок службы около 25 000 часов."),
        ("Ночник с датчиком освещённости", 450, True, "Включается в темноте, питание от розетки."),
        ("Часы настенные бесшумные, 30 см", 830, True, "Плавный ход стрелок, питание от одной батарейки."),
        ("Рамка для фотографий 21×30 см", 360, True, "Пластиковая рамка со стеклом, подвес и подставка."),
        ("Ваза керамическая, высота 25 см", 1150, True, "Матовая глазурь, подходит для сухоцветов."),
        ("Свечи ароматические, набор 4 шт.", 640, True, "Соевый воск, аромат ванили и древесных нот."),
        ("Коврик придверный 40×60 см", 520, True, "Грязезащитный, ворс из полипропилена."),
        ("Контейнеры для хранения с крышкой, 5 шт.", 1090, False, "Набор прозрачных боксов для кладовой и антресоли."),
        ("Зеркало настенное круглое 50 см", 1990, True, "Металлическая рама, крепёж в комплекте."),
        ("Подставка для обуви двухъярусная", 1250, True, "Вмещает до шести пар, металлический каркас."),
    ]),
    ("electronics", "Электроника", "🔌", [
        ("Беспроводные наушники, чёрные", 2790, True, "Bluetooth 5.0, до 20 часов работы с кейсом."),
        ("Портативная колонка, 10 Вт", 1990, True, "Защита от брызг, до 8 часов звука."),
        ("Внешний аккумулятор 10000 мА·ч", 1490, True, "Два порта USB, быстрая зарядка."),
        ("Зарядное устройство USB, 20 Вт", 790, True, "Компактный адаптер с защитой от перегрева."),
        ("Кабель USB-C, 1 м, плетёный", 290, True, "Поддержка быстрой зарядки и передачи данных."),
        ("Кабель Lightning-совместимый, 1 м", 350, False, "Прочная оплётка, длина 1 метр."),
        ("Удлинитель сетевой 5 розеток, 3 м", 690, True, "С выключателем и защитой от перегрузки."),
        ("Сетевой фильтр 6 розеток, 1,8 м", 1090, True, "Защита от скачков напряжения, индикатор."),
        ("Умная розетка Wi-Fi", 890, True, "Управление со смартфона, таймер включения."),
        ("Электронные весы напольные", 1190, True, "Стеклянная платформа, предел 180 кг."),
        ("Метеостанция комнатная", 1450, True, "Температура, влажность, часы и будильник."),
        ("Фен для волос 1800 Вт", 1790, True, "Три температурных режима, ионизация."),
        ("Электробритва роторная", 2490, True, "Аккумулятор на 45 минут работы, влагозащита."),
        ("Триммер для бороды и усов", 1590, True, "Насадки на 1–10 мм, зарядка от USB."),
        ("Электрическая зубная щётка", 1990, True, "Два режима чистки, таймер на две минуты."),
        ("Мышь беспроводная, бесшумная", 750, True, "Радиоканал 2,4 ГГц, питание от батарейки AA."),
        ("Клавиатура мембранная USB", 890, True, "Русская и латинская раскладки, провод 1,5 м."),
        ("Веб-камера Full HD", 2150, True, "Встроенный микрофон, поворотное крепление."),
        ("Подставка для ноутбука алюминиевая", 1390, True, "Регулировка наклона, складная."),
        ("USB-хаб на 4 порта", 640, False, "Компактный разветвитель USB 3.0."),
        ("Карта памяти microSD 64 ГБ", 790, True, "Класс 10, подходит для камер и телефонов."),
        ("Флеш-накопитель 32 ГБ", 450, True, "USB 3.0, металлический корпус."),
    ]),
    ("kitchen", "Кухня", "🍳", [
        ("Сковорода с антипригарным покрытием 26 см", 1490, True, "Подходит для всех типов плит, кроме индукционных."),
        ("Кастрюля из нержавеющей стали 3 л", 1890, True, "Толстое дно, стеклянная крышка."),
        ("Набор кухонных ножей, 5 предметов", 2290, True, "Нержавеющая сталь, подставка в комплекте."),
        ("Разделочная доска бамбуковая", 650, True, "Размер 35×25 см, с желобом для сока."),
        ("Чайник электрический 1,7 л", 1790, True, "Нержавеющая сталь, автоотключение."),
        ("Блендер погружной 600 Вт", 2190, True, "Две скорости, насадка-измельчитель."),
        ("Тостер на два ломтика", 1590, True, "Семь уровней прожарки, поддон для крошек."),
        ("Кофеварка капельная 1,2 л", 2890, False, "Многоразовый фильтр, подогрев кувшина."),
        ("Мельница для кофе электрическая", 1290, True, "Нержавеющие ножи, ёмкость 70 г."),
        ("Набор посуды для запекания, 3 шт.", 1390, True, "Жаропрочное стекло, пластиковые крышки."),
        ("Форма для выпечки силиконовая", 480, True, "Гибкая, не требует смазывания."),
        ("Миска для смешивания с крышкой, 3 л", 560, True, "Нескользящее дно, мерная шкала."),
        ("Набор мерных ложек и стаканов", 340, True, "Нержавеющая сталь, 8 предметов."),
        ("Дуршлаг складной силиконовый", 520, True, "Компактный, термостойкий до 200 °C."),
        ("Тёрка четырёхсторонняя", 420, True, "Нержавеющая сталь, нескользящая подставка."),
        ("Овощечистка с керамическим лезвием", 260, True, "Эргономичная ручка, не ржавеет."),
        ("Банки для сыпучих продуктов, 6 шт.", 1190, True, "Стеклянные, с герметичными бамбуковыми крышками."),
        ("Термос стальной 1 л", 1390, True, "Держит тепло до 12 часов, ручка-крышка."),
        ("Бутылка для воды 750 мл", 590, True, "Тритан, без запаха, с поилкой."),
        ("Ланч-бокс с делениями", 640, True, "Три отсека, можно греть в микроволновой печи."),
        ("Подставка для сушки посуды", 980, False, "Двухъярусная, со съёмным поддоном."),
        ("Набор столовых приборов, 24 предмета", 2490, True, "Нержавеющая сталь, на шесть персон."),
    ]),
    ("tools", "Инструменты", "🧰", [
        ("Набор отвёрток, 12 предметов", 790, True, "Сменные биты, магнитный держатель."),
        ("Молоток слесарный 500 г", 450, True, "Ручка из стекловолокна с резиновой накладкой."),
        ("Рулетка строительная 5 м", 260, True, "Прочный корпус, фиксатор ленты."),
        ("Уровень строительный 40 см", 540, True, "Три колбы, магнитное основание."),
        ("Набор ключей рожково-накидных, 8 шт.", 1290, True, "Хромованадиевая сталь, кейс для хранения."),
        ("Плоскогубцы комбинированные 180 мм", 480, True, "Изолированные рукоятки, закалённые губки."),
        ("Дрель аккумуляторная 12 В", 3990, True, "Два аккумулятора, зарядное устройство, кейс."),
        ("Набор свёрл по металлу, 19 шт.", 890, False, "Быстрорежущая сталь, пластиковый футляр."),
        ("Шуруповёрт электрический 18 В", 4590, True, "Реверс, светодиодная подсветка, два режима скорости."),
        ("Нож строительный с запасными лезвиями", 230, True, "Выдвижное лезвие, металлический корпус."),
        ("Ножовка по дереву 450 мм", 520, True, "Закалённый зуб, удобная рукоять."),
        ("Набор бит и головок, 40 предметов", 1190, True, "Универсальный набор в удобном кейсе."),
    ]),
]


def slugify_ru(text: str) -> str:
    table = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
                     ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "i", "k", "l", "m", "n",
                      "o", "p", "r", "s", "t", "u", "f", "h", "ts", "ch", "sh", "sch", "", "y",
                      "", "e", "yu", "ya"]))
    out = []
    for ch in text.lower():
        if ch in table:
            out.append(table[ch])
        elif ch.isascii() and ch.isalnum():
            out.append(ch)
        else:
            out.append("-")
    s = "".join(out)
    while "--" in s:
        s = s.replace("--", "-")
    return s.strip("-")[:48]


def money(v: int) -> str:
    return f"{v:,}".replace(",", "\u00a0") + "\u00a0₽"


CSS = """
body{font-family:Arial,Helvetica,sans-serif;margin:0;background:#f5f6f8;color:#222}
header{background:#1f3a5f;color:#fff;padding:14px 24px}
header a{color:#fff;text-decoration:none;font-size:22px;font-weight:bold}
header small{display:block;opacity:.8;font-size:12px;margin-top:2px}
.wrap{display:flex;gap:24px;max-width:1100px;margin:20px auto;padding:0 16px}
aside{width:210px;flex:none}
aside h4{margin:0 0 8px}
aside ul{list-style:none;padding:0;margin:0}
aside li{margin:6px 0}
aside a{color:#1f55d6;text-decoration:none}
main{flex:1}
.page-header h1{margin:0 0 14px}
.grid{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px}
.product_pod{background:#fff;border:1px solid #e3e6ea;border-radius:8px;padding:12px;text-align:center}
.pic{height:110px;display:flex;align-items:center;justify-content:center;font-size:52px;background:#eef2f8;border-radius:6px}
.product_pod h3{font-size:14px;margin:10px 0 6px;min-height:54px}
.product_pod h3 a{color:#222;text-decoration:none}
.price_color{font-size:18px;font-weight:bold;margin:4px 0}
.availability{margin:4px 0;font-size:13px}
.instock{color:#1e8a4a}.outofstock{color:#b3261e}
.pager{list-style:none;display:flex;gap:12px;justify-content:center;padding:0;margin:24px 0}
.pager .current{color:#555}
.pager a{color:#1f55d6;text-decoration:none}
footer{text-align:center;color:#666;font-size:12px;padding:24px 16px 32px}
.demo-banner{background:#fff6d6;border:1px solid #ecd98a;border-radius:6px;padding:8px 12px;font-size:13px;margin-bottom:14px}
table.info{border-collapse:collapse;background:#fff}
table.info td,table.info th{border:1px solid #e3e6ea;padding:6px 10px;text-align:left;font-size:14px}
.crumbs{font-size:13px;margin-bottom:12px}.crumbs a{color:#1f55d6;text-decoration:none}
"""

BANNER = ('<div class="demo-banner">⚠️ Это учебная демонстрационная витрина для тестирования '
          'парсеров. Заказать товары здесь нельзя.</div>')
FOOTER = ('<footer>' + SHOP + ' — демо-сайт. Все товары, цены и наличие вымышленные и '
          'созданы только для демонстрации. Заказ и оплата недоступны.</footer>')


def page(title: str, body: str, depth: int, sidebar: str) -> str:
    root = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{html.escape(title)} | {html.escape(SHOP)}</title>
<style>{CSS}</style></head><body>
<header><a href="{root}index.html">🏠 {html.escape(SHOP)}</a><small>Демо-сайт для тестирования парсинга</small></header>
<div class="wrap"><aside>{sidebar.replace('{ROOT}', root)}</aside><main>{BANNER}{body}</main></div>
{FOOTER}</body></html>
"""


def main(out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    (out / "catalog").mkdir(parents=True)
    (out / "product").mkdir(parents=True)

    side = ["<h4>Категории</h4><ul>"]
    for slug, name, _e, items in CATALOG:
        side.append(f'<li><a href="{{ROOT}}catalog/{slug}/index.html">{html.escape(name)}</a> ({len(items)})</li>')
    side.append("</ul>")
    sidebar = "".join(side)

    total = 0
    pid = 100
    for slug, cname, emoji, items in CATALOG:
        cdir = out / "catalog" / slug
        cdir.mkdir()
        pages = [items[i:i + PER_PAGE] for i in range(0, len(items), PER_PAGE)]
        records = []
        for name, price, in_stock, desc in items:
            pid += 1
            total += 1
            pslug = f"{slugify_ru(name)}_{pid}"
            records.append((name, price, in_stock, desc, pslug))
            stock = "В наличии" if in_stock else "Нет в наличии"
            cls = "instock" if in_stock else "outofstock"
            ptitle = html.escape(name)
            body = f"""<div class="crumbs"><a href="../index.html">Главная</a> / <a href="../catalog/{slug}/index.html">{html.escape(cname)}</a></div>
<article class="product_main"><div class="page-header"><h1>{ptitle}</h1></div>
<div class="pic" style="width:240px;height:180px;font-size:80px">{emoji}</div>
<p class="price_color">{money(price)}</p>
<p class="{cls} availability">{stock}</p>
<p>{html.escape(desc)}</p>
<table class="info"><tr><th>Артикул</th><td>DM-{pid}</td></tr>
<tr><th>Категория</th><td>{html.escape(cname)}</td></tr>
<tr><th>Цена</th><td>{money(price)}</td></tr>
<tr><th>Наличие</th><td>{stock}</td></tr></table></article>"""
            (out / "product" / f"{pslug}.html").write_text(
                page(name, body, 1, sidebar), encoding="utf-8")
        for n, chunk_start in enumerate(range(0, len(records), PER_PAGE), 1):
            chunk = records[chunk_start:chunk_start + PER_PAGE]
            lis = []
            for name, price, in_stock, desc, pslug in chunk:
                stock = "В наличии" if in_stock else "Нет в наличии"
                cls = "instock" if in_stock else "outofstock"
                n_e = html.escape(name, quote=True)
                lis.append(f"""<li><article class="product_pod">
<div class="pic">{emoji}</div>
<h3><a href="../../product/{pslug}.html" title="{n_e}">{html.escape(name)}</a></h3>
<div class="product_price"><p class="price_color">{money(price)}</p>
<p class="{cls} availability">{stock}</p></div></article></li>""")
            pager = ""
            if len(pages) > 1:
                parts = []
                if n > 1:
                    prev = "index.html" if n == 2 else f"page-{n-1}.html"
                    parts.append(f'<li class="previous"><a href="{prev}">← назад</a></li>')
                parts.append(f'<li class="current">Страница {n} из {len(pages)}</li>')
                if n < len(pages):
                    parts.append(f'<li class="next"><a href="page-{n+1}.html">вперёд →</a></li>')
                pager = '<ul class="pager">' + "".join(parts) + "</ul>"
            body = (f'<div class="page-header"><h1>{html.escape(cname)}</h1></div>'
                    f'<p>Товаров в категории: {len(items)}</p>'
                    f'<ol class="grid">{"".join(lis)}</ol>{pager}')
            fname = "index.html" if n == 1 else f"page-{n}.html"
            (cdir / fname).write_text(page(cname, body, 2, sidebar), encoding="utf-8")

    cards = "".join(
        f'<li><article class="product_pod"><div class="pic">{e}</div>'
        f'<h3><a href="catalog/{s}/index.html" title="{html.escape(n, quote=True)}">{html.escape(n)}</a></h3>'
        f'<p>{len(it)} товаров</p></article></li>' for s, n, e, it in CATALOG)
    home = (f'<div class="page-header"><h1>Каталог</h1></div><p>Выберите категорию. '
            f'Всего товаров: {total}.</p>')
    # на главной карточки категорий намеренно не article.product_pod, чтобы не путать парсер
    cards = cards.replace('class="product_pod"', 'class="category_card"')
    home += f'<ol class="grid">{cards}</ol>'
    (out / "index.html").write_text(page("Главная", home, 0, sidebar), encoding="utf-8")
    (out / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    print(f"generated {total} products in {len(CATALOG)} categories -> {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "site"))
