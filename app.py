"""MVP: прогноз окупаемости коммерческого помещения в карточке объявления.

Запуск локально:  streamlit run app.py
"""
import pandas as pd
import streamlit as st
import model as M

st.set_page_config(page_title="Аренда помещения — прогноз окупаемости", page_icon="🏢", layout="wide")

# ---------- оформление: спокойный стиль площадки объявлений ----------
st.markdown("""
<style>
html, body, [class*="css"], .stMarkdown, button, input { font-family: -apple-system, "Segoe UI", Roboto, Arial, sans-serif; }
.stApp { background: #FFFFFF; }
header[data-testid="stHeader"] { background: #FFFFFF; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 1rem; max-width: 1200px; }
a { color: #0A66D8; text-decoration: none; }
.top { display:flex; align-items:center; gap:16px; padding:10px 0 14px; border-bottom:1px solid #EAEAEA; margin-bottom:14px; flex-wrap:wrap; }
.logo { font-size:22px; font-weight:800; color:#1A1A1A; display:flex; align-items:center; gap:8px; }
.logo i { width:22px; height:22px; border-radius:5px; background:#0A66D8; display:inline-block; }
.search { flex:1 1 300px; display:flex; height:40px; border:2px solid #0A66D8; border-radius:8px; overflow:hidden; }
.search div { flex:1; padding:0 12px; display:flex; align-items:center; color:#8A8A8A; font-size:15px; }
.search span { background:#0A66D8; color:#fff; padding:0 22px; display:flex; align-items:center; font-weight:600; font-size:15px; }
.btn-out { border:1px solid #D0D0D0; border-radius:8px; padding:9px 14px; font-size:14px; color:#1A1A1A; font-weight:600; }
.crumbs { font-size:13px; color:#8A8A8A; margin-bottom:6px; }
.h1 { font-size:28px; font-weight:700; color:#1A1A1A; line-height:1.25; margin:0 0 6px; }
.addr { font-size:15px; color:#555; margin-bottom:14px; }
.gal-main { width:100%; height:420px; object-fit:cover; border-radius:12px; display:block; }
.gal-row { display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:8px; }
.gal-row img { width:100%; height:150px; object-fit:cover; border-radius:10px; display:block; }
.sec { font-size:21px; font-weight:700; color:#1A1A1A; margin:26px 0 12px; }
.kv { display:grid; grid-template-columns:1fr 1fr; gap:10px 32px; font-size:15px; }
.kv div { display:flex; gap:8px; }
.kv .k { color:#8A8A8A; min-width:150px; }
.kv .v { color:#1A1A1A; }
.txt { font-size:15px; color:#333; line-height:1.55; }
.price { font-size:30px; font-weight:700; color:#1A1A1A; }
.sub { font-size:14px; color:#777; }
.btn-blue { display:block; text-align:center; background:#0A66D8; color:#fff; border-radius:8px; padding:12px; font-weight:600; font-size:15px; margin-top:14px; }
.btn-light { display:block; text-align:center; background:#EEF4FD; color:#0A66D8; border-radius:8px; padding:12px; font-weight:600; font-size:15px; margin-top:8px; }
.owner { display:flex; gap:12px; align-items:center; margin-top:16px; padding-top:14px; border-top:1px solid #EFEFEF; font-size:14px; color:#555; }
.owner b { color:#1A1A1A; font-size:15px; }
.av { width:42px; height:42px; border-radius:21px; background:#E7EDF5; display:flex; align-items:center; justify-content:center; font-weight:700; color:#0A66D8; }
.w-title { font-size:18px; font-weight:700; color:#1A1A1A; }
.beta { font-size:11px; font-weight:600; color:#0A66D8; background:#EEF4FD; padding:2px 6px; border-radius:4px; margin-left:6px; vertical-align:middle; }
.verdict { border-radius:10px; padding:12px 14px; margin:8px 0 10px; }
.verdict b { font-size:19px; }
.pr { display:flex; align-items:center; gap:8px; font-size:14px; color:#333; margin:5px 0; }
.pr .n { width:96px; }
.pr .t { flex:1; height:6px; background:#EEEEEE; border-radius:3px; overflow:hidden; }
.pr .p { width:38px; text-align:right; font-weight:600; }
.small { font-size:13px; color:#8A8A8A; }
.why { font-size:14px; color:#333; margin:4px 0; }
.card-s { display:flex; gap:16px; border:1px solid #EAEAEA; border-radius:12px; overflow:hidden; }
.card-s img { width:240px; height:170px; object-fit:cover; flex:none; }
.card-s .c { padding:12px 14px 12px 0; }
.tag-g { display:inline-block; font-size:12px; font-weight:600; color:#1B6B2F; background:#E6F4EA; padding:3px 8px; border-radius:4px; margin:0 6px 6px 0; }
.tag-b { display:inline-block; font-size:12px; font-weight:600; color:#0A66D8; background:#EEF4FD; padding:3px 8px; border-radius:4px; margin:0 6px 6px 0; }
.chk { font-size:15px; margin:6px 0; color:#1A1A1A; }
.chk span { display:inline-block; width:22px; font-weight:700; }
.step { display:flex; gap:14px; margin:10px 0; font-size:15px; color:#333; }
.step b.n { flex:none; width:28px; height:28px; border-radius:14px; background:#EEF4FD; color:#0A66D8; display:flex; align-items:center; justify-content:center; }
div[data-testid="stProgress"] > div > div > div > div { background-color: #0A66D8; }
</style>
""", unsafe_allow_html=True)

COL = {"прибыльное": "#1B7A3A", "среднее": "#9A6B00", "убыточное": "#C62828"}
BG = {"прибыльное": "#E6F4EA", "среднее": "#FFF6DB", "убыточное": "#FDECEC"}
NAME = {"прибыльное": "Окупится быстро", "среднее": "Окупаемость 1–3 года", "убыточное": "Высокий риск"}
TEXT = {"прибыльное": "Аренда, по оценке, окупится в течение 12 месяцев.",
        "среднее": "Окупаемость от 1 до 3 лет — стоит сделать точный расчёт.",
        "убыточное": "Окупаемость дольше 3 лет или убыток."}
FEW = 15   # меньше стольких похожих объектов в данных — прогноз ориентировочный


def html(s: str):
    """Вывод HTML без отступов (иначе Markdown превратит их в блок кода)."""
    st.markdown("\n".join(line.strip() for line in s.splitlines()), unsafe_allow_html=True)


def num(x):
    return f"{x:,.0f}".replace(",", " ")


def img(pid, w=1400):
    return f"https://images.unsplash.com/photo-{pid}?w={w}&q=70&auto=format&fit=crop"


def prow(name, p, color):
    return (f'<div class="pr"><div class="n">{name}</div><div class="t"><div style="width:{p * 100:.0f}%;height:6px;'
            f'background:{color}"></div></div><div class="p">{p:.0%}</div></div>')


def fit_color(p):
    return "#1B7A3A" if p >= .5 else "#C99A1E" if p >= .3 else "#C62828"


# ---------- модель и демо-объявления ----------
@st.cache_resource(show_spinner="Загрузка…")
def load():
    return M.train()


B = load()

# Фото: Unsplash (свободная лицензия). Координаты и адреса — модельные, для демонстрации.
LISTINGS = {
    "ул. Ленина, 75 — центр, 75 м²": dict(
        title="Помещение свободного назначения, 75 м²", short="Свободного назначения, 75 м²",
        address="Красноярск, Центральный район, ул. Ленина, 75", lat=56.0130, lon=92.8790,
        floor="1 из 5, вход с улицы", ceiling="3,2 м", desc=(
            "Помещение на первой линии в центре города. Отдельный вход с улицы, большие витрины, "
            "рядом остановки общественного транспорта и офисы. Подойдёт под кофейню, пекарню или магазин."),
        photos=["1529676468696-f3a47aba7d5d", "1652840710521-30adf8ebef51", "1681112035110-105b148f0a9a"],
        obj=dict(район="Центральный", тип_локации="центр", площадь=75, ставка=2300, витрины_м2=8, ремонт=3, мощность=25,
                 пешеходы=1100, авто=700, остановки=28, тц=9, супермаркеты=30, конкуренты=12, население=9000,
                 безопасность=6.5, освещение=4)),
    "ТЦ, Советский район — 60 м²": dict(
        title="Торговое помещение в ТЦ, 60 м²", short="Торговое помещение в ТЦ, 60 м²",
        address="Красноярск, Советский район, торговый центр (адрес модельный)", lat=56.0440, lon=92.9100,
        floor="2 из 3, галерея", ceiling="3,5 м", desc=(
            "Помещение в галерее второго этажа торгового центра, у эскалатора. Готовый ремонт, "
            "общая охрана и парковка ТЦ. Арендные каникулы обсуждаются."),
        photos=["1644668613343-e01841d0afcf", "1644850246072-ef4c1e029f1d", "1550389941-bc1b1f91a962"],
        obj=dict(район="Советский", тип_локации="ТЦ", площадь=60, ставка=2900, витрины_м2=10, ремонт=5, мощность=20,
                 пешеходы=900, авто=900, остановки=22, тц=7, супермаркеты=28, конкуренты=9, население=10000,
                 безопасность=7, освещение=5)),
    "пр. Свободный — магистраль, 140 м²": dict(
        title="Помещение на первой линии, 140 м²", short="Помещение на первой линии, 140 м²",
        address="Красноярск, Октябрьский район, проспект Свободный (адрес модельный)", lat=56.0230, lon=92.8180,
        floor="1 из 9, отдельный вход", ceiling="3 м", desc=(
            "Помещение на оживлённой магистрали, хорошо видно с дороги. Удобный подъезд и парковка "
            "у входа. Выделенная мощность 40 кВт."),
        photos=["1656646424985-ce935941560f", "1768548273807-275b0e16fff3", "1768321902290-54497eeb9cf6"],
        obj=dict(район="Октябрьский", тип_локации="магистраль", площадь=140, ставка=800, витрины_м2=12, ремонт=3, мощность=40,
                 пешеходы=480, авто=1300, остановки=24, тц=5, супермаркеты=27, конкуренты=3, население=11000,
                 безопасность=5.8, освещение=3)),
    "ул. Взлётная — спальный район, 80 м²": dict(
        title="Помещение в жилом доме, 80 м²", short="Помещение в жилом доме, 80 м²",
        address="Красноярск, Советский район, ул. Взлётная (адрес модельный)", lat=56.0500, lon=92.9150,
        floor="1 из 17, вход со двора и с улицы", ceiling="3 м", desc=(
            "Помещение на первом этаже новостройки в большом жилом квартале. Много жителей рядом, "
            "доступная ставка. Чистовая отделка."),
        photos=["1691406874341-2d3f60d5accf", "1768608082926-68f1811cfd1a", "1550389941-bc1b1f91a962"],
        obj=dict(район="Советский", тип_локации="спальный район", площадь=80, ставка=650, витрины_м2=6, ремонт=3, мощность=22,
                 пешеходы=330, авто=400, остановки=17, тц=3, супермаркеты=24, конкуренты=4, население=17000,
                 безопасность=5.5, освещение=3)),
}
CREDITS = ("Фото: Unsplash — Toa Heftiba, Visual Karsa, Hasin Hayder, Neddi Macintosh, Muhamad Guntur, Emily Karakis, "
           "Point3D Commercial Imaging, Interial Co., Olek Buzunov, Sam Melchor, Haberdoedas.")

# ---------- шапка площадки ----------
html("""
<div class="top">
<div class="logo"><i></i>Площадь</div>
<div class="search"><div>Коммерческая недвижимость в Красноярске</div><span>Найти</span></div>
<div class="btn-out">Разместить объявление</div>
</div>
""")

tab1, tab2, tab3 = st.tabs(["Объявление", "Подать объявление", "Как это работает"])

# ---------- арендатор: карточка объявления ----------
with tab1:
    key = st.radio("Демо-объявления", list(LISTINGS), horizontal=True, label_visibility="collapsed")
    L, obj = LISTINGS[key], LISTINGS[key]["obj"]
    html(f"""
<div class="crumbs">Красноярск › Коммерческая недвижимость › Аренда › {obj['район']} район</div>
<div class="h1">{L['title']}</div>
<div class="addr">{L['address']} · <a href="#map">на карте</a></div>
""")
    left, right = st.columns([1.75, 1], gap="large")
    with left:
        p = L["photos"]
        html(f"""
<img class="gal-main" src="{img(p[0])}" alt="Фото помещения">
<div class="gal-row"><img src="{img(p[1], 700)}" alt="Фото помещения"><img src="{img(p[2], 700)}" alt="Фото помещения"></div>
<div class="sec">О помещении</div>
<div class="kv">
<div><span class="k">Общая площадь</span><span class="v">{obj['площадь']} м²</span></div>
<div><span class="k">Этаж</span><span class="v">{L['floor']}</span></div>
<div><span class="k">Витрины</span><span class="v">{obj['витрины_м2']} м²</span></div>
<div><span class="k">Высота потолков</span><span class="v">{L['ceiling']}</span></div>
<div><span class="k">Мощность</span><span class="v">{obj['мощность']} кВт</span></div>
<div><span class="k">Состояние</span><span class="v">{['без отделки', 'под чистовую', 'требует косметики', 'хорошее', 'отличное'][obj['ремонт'] - 1]}</span></div>
</div>
<div class="sec">Описание</div>
<div class="txt">{L['desc']}</div>
<div class="sec" id="map">Расположение</div>
""")
        st.map(pd.DataFrame({"lat": [L["lat"]], "lon": [L["lon"]]}), zoom=14, height=260, size=60, color="#0A66D8")
        html(f"""
<div class="kv" style="margin-top:12px">
<div><span class="k">Прохожих в час</span><span class="v">≈ {num(obj['пешеходы'])}</span></div>
<div><span class="k">Жителей в 500 м</span><span class="v">≈ {num(obj['население'])}</span></div>
<div><span class="k">Остановок в 2 км</span><span class="v">{obj['остановки']}</span></div>
<div><span class="k">ТЦ в 5 км</span><span class="v">{obj['тц']}</span></div>
</div>
<div class="small" style="margin-top:8px">Данные о районе собраны по адресу автоматически</div>
""")

    with right:
        with st.container(border=True):
            html(f"""
<div class="price">{num(obj['ставка'] * obj['площадь'])} ₽ в месяц</div>
<div class="sub">{num(obj['ставка'])} ₽ за м² в месяц · без коммунальных платежей</div>
<span class="btn-blue">Показать телефон</span>
<span class="btn-light">Написать сообщение</span>
<div class="owner"><div class="av">С</div><div><b>Собственник</b><br>отвечает обычно в течение часа</div></div>
""")
        with st.container(border=True):
            html('<div class="w-title">Окупаемость для вашего бизнеса <span class="beta">бета</span></div>'
                 '<div class="small" style="margin:2px 0 8px">По данным о помещении и районе</div>')
            biz = st.selectbox("Какой бизнес планируете?", M.BUSINESSES, index=0)
            o = {**obj, "вид_бизнеса": biz}
            pr = M.predict(B, o)
            k = pr.idxmax()
            html(f"""
<div class="verdict" style="background:{BG[k]}">
<b style="color:{COL[k]}">{NAME[k]}</b> <span class="small">· вероятность {pr[k]:.0%}</span>
<div style="font-size:14px;color:#333;margin-top:2px">{TEXT[k]}</div></div>
""" + "".join(prow(c, pr[c], COL[c]) for c in M.CLASSES))
            sup = int(B["support"].get((biz, obj["тип_локации"]), 0))
            if sup < FEW:
                st.caption(f"Похожих помещений в данных мало ({sup}), поэтому оценка ориентировочная.")
            fs = M.factors(B, o)
            if fs:
                html('<div style="font-weight:600;font-size:14px;margin:12px 0 2px">Почему такая оценка</div>' + "".join(
                    f'<div class="why"><span style="color:{"#1B7A3A" if s == "+" else "#C62828"};font-weight:700">{"+" if s == "+" else "−"}</span> {t}</div>'
                    for s, t in fs))
            allp = M.predict_all(B, obj).drop(index=biz)
            html('<div style="font-weight:600;font-size:14px;margin:12px 0 2px">Другие виды бизнеса здесь</div>' + "".join(
                prow(b, r["прибыльное"], "#BDBDBD" if r["похожих_в_данных"] < FEW else fit_color(r["прибыльное"]))
                for b, r in allp.iterrows()) + '<div class="small" style="margin-top:4px">шанс окупиться за 12 месяцев</div>')
    st.caption(CREDITS + " Адреса и характеристики модельные.")

# ---------- арендодатель: подача объявления ----------
with tab2:
    key2 = st.selectbox("Объявление", list(LISTINGS), key="key2")
    L2, obj2 = LISTINGS[key2], LISTINGS[key2]["obj"]
    form, side = st.columns([1.6, 1], gap="large")
    with form:
        html(f"""
<div class="sec" style="margin-top:4px">Основное</div>
<div class="kv">
<div><span class="k">Адрес</span><span class="v">{L2['address'].replace('Красноярск, ', '')}</span></div>
<div><span class="k">Площадь</span><span class="v">{obj2['площадь']} м²</span></div>
<div><span class="k">Ставка</span><span class="v">{num(obj2['ставка'])} ₽ за м²</span></div>
<div><span class="k">Этаж</span><span class="v">{L2['floor']}</span></div>
</div>
<div class="sec">Дополнительно <span class="small" style="font-weight:400">— повышает качество объявления</span></div>
""")
        c1, c2, c3 = st.columns(3)
        vitr = c1.number_input("Площадь витрин, м²", min_value=0.0, max_value=60.0, value=None, step=1.0, placeholder="например, 8")
        power = c2.number_input("Мощность, кВт", min_value=1.0, max_value=150.0, value=None, step=1.0, placeholder="например, 25")
        rem = c3.selectbox("Состояние", ["не указано", "без отделки", "под чистовую", "требует косметики", "хорошее", "отличное"])
        rem = None if rem == "не указано" else ["без отделки", "под чистовую", "требует косметики", "хорошее", "отличное"].index(rem) + 1
        html("""
<div class="sec">Данные о районе</div>
<div class="txt">Остановки, торговые центры, супермаркеты, конкуренты и население рядом мы найдём по адресу сами —
вводить их не нужно.</div>
""")

    given = {"витрины_м2": vitr, "мощность": power, "ремонт": rem}
    filled = sum(v is not None for v in given.values())
    pct = round(50 + filled * 50 / 3)
    done = filled == 3
    o2 = {**obj2, **{f: (v if v is not None else float(B["owner_defaults"][f])) for f, v in given.items()}}
    allp2 = M.predict_all(B, o2)
    ok = allp2[allp2["похожих_в_данных"] >= FEW]
    good = list(ok[ok["прибыльное"] >= .5].index[:2]) or list(ok.index[:1])

    with side:
        with st.container(border=True):
            html(f'<div class="w-title">Качество объявления — {pct}%</div>')
            st.progress(pct / 100)
            items = [(True, "Адрес, площадь, ставка"), (vitr is not None, "Площадь витрин"),
                     (power is not None, "Выделенная мощность"), (rem is not None, "Состояние помещения")]
            html("".join(f'<div class="chk"><span style="color:{"#1B7A3A" if d else "#BDBDBD"}">{"✓" if d else "○"}</span>{t}</div>'
                         for d, t in items))
            msg = ("Объявление заполнено полностью: арендаторы увидят точный прогноз окупаемости, "
                   "а в поиске появятся метки «Подходит для…»." if done else
                   f"Заполните ещё {3 - filled} {'поле' if 3 - filled == 1 else 'поля'} — и в поиске у объявления "
                   "появятся метки «Подходит для…», а прогноз для арендаторов станет точнее.")
            html(f'<div class="txt" style="margin-top:10px;font-size:14px">{msg}</div>')
        with st.container(border=True):
            html('<div class="w-title">Кому подходит помещение</div>'
                 f'<div class="small" style="margin:2px 0 6px">{"по вашим данным" if done else "предварительно, по средним значениям"}'
                 ' · шанс окупиться за 12 месяцев</div>' + "".join(
                     prow(b, r["прибыльное"], "#BDBDBD" if r["похожих_в_данных"] < FEW else fit_color(r["прибыльное"]))
                     for b, r in allp2.iterrows()))

    tags = ("".join(f'<span class="tag-g">Подходит для: {b}</span>' for b in good) +
            '<span class="tag-b">Есть прогноз окупаемости</span>') if done else \
        '<span class="small">Метки появятся, когда объявление будет заполнено полностью</span>'
    html(f"""
<div class="sec">Так объявление будет выглядеть в поиске</div>
<div class="card-s"><img src="{img(L2['photos'][0], 600)}" alt="Фото помещения">
<div class="c"><div style="font-size:17px;font-weight:600;color:#0A66D8">{L2['short']}</div>
<div style="font-size:19px;font-weight:700;margin:4px 0">{num(obj2['ставка'] * obj2['площадь'])} ₽ в месяц</div>
<div class="small" style="margin-bottom:8px">{L2['address'].replace('Красноярск, ', '')}</div>{tags}</div></div>
""")

# ---------- как это работает ----------
with tab3:
    html("""
<div class="sec" style="margin-top:4px">Как это работает</div>
<div class="step"><b class="n">1</b><div><b>Из объявления</b> берём адрес, район, площадь, ставку и этаж — они есть в любом объявлении.</div></div>
<div class="step"><b class="n">2</b><div><b>От арендодателя</b> — три поля, которые знает только он: витрины, мощность, состояние ремонта.</div></div>
<div class="step"><b class="n">3</b><div><b>По адресу автоматически</b> — остановки, ТЦ, супермаркеты, конкуренты, население (2ГИС, OpenStreetMap, Росстат).
Пешеходный трафик и безопасность на старте берём средними по типу локации.</div></div>
<div class="step"><b class="n">4</b><div><b>Оценка</b> — система определяет, за какой срок окупится аренда, и показывает вероятность каждого исхода.</div></div>
<div class="step"><b class="n">5</b><div><b>Арендатор</b> выбирает только вид бизнеса и сразу видит оценку окупаемости.</div></div>
<div class="sec">Классы окупаемости</div>
<div class="kv">
<div><span class="k">Окупится быстро</span><span class="v">до 12 месяцев</span></div>
<div><span class="k">Окупаемость 1–3 года</span><span class="v">12–36 месяцев</span></div>
<div><span class="k">Высокий риск</span><span class="v">дольше 36 месяцев или убыток</span></div>
</div>
""")
