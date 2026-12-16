"""INN Insight · Hotel Booking Intelligence (Final Project DMV 2026)
Dashboard analitik + prediksi pembatalan reservasi hotel. Semua angka berasal dari data/model nyata."""
import os, json, datetime as dt, joblib, numpy as np, pandas as pd, streamlit as st
import plotly.express as px, plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_curve, precision_recall_curve, roc_auc_score, average_precision_score
import theme as T
from theme import GOLD, GOLD2, TEAL, VIOLET, SKY, LILAC, MUTED, TXT, PINK, SCALE

st.set_page_config(page_title="INN Insight · Hotel Booking Intelligence", page_icon="🏨", layout="wide", initial_sidebar_state="collapsed")
st.session_state.setdefault("motion", True)
T.inject_css(st.session_state.motion)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
DOW = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
SC = {"Dibatalkan": VIOLET, "Tidak dibatalkan": TEAL}
NUM = {"lead_time": "Lead time (hari)", "avg_price_per_room": "Harga rata-rata/kamar", "total_nights": "Total malam", "total_guests": "Total tamu",
       "price_per_person": "Harga per orang", "no_of_special_requests": "Permintaan khusus", "no_of_adults": "Jumlah dewasa", "no_of_children": "Jumlah anak",
       "no_of_weekend_nights": "Malam akhir pekan", "no_of_week_nights": "Malam hari kerja", "no_of_previous_cancellations": "Pembatalan sebelumnya",
       "no_of_previous_bookings_not_canceled": "Booking sebelumnya (tidak batal)"}
CAT = {"market_segment_type": "Segmen pasar", "room_type_reserved": "Tipe kamar", "type_of_meal_plan": "Paket makan", "bulan": "Bulan kedatangan", "hari": "Hari kedatangan",
       "arrival_year": "Tahun kedatangan", "repeated_guest": "Tamu berulang", "required_car_parking_space": "Butuh parkir", "no_of_special_requests": "Permintaan khusus",
       "has_children": "Membawa anak", "lead_bin": "Kelompok lead time", "harga_bin": "Kelompok harga"}
RAW = ["no_of_adults", "no_of_children", "no_of_weekend_nights", "no_of_week_nights", "type_of_meal_plan", "required_car_parking_space", "room_type_reserved", "lead_time",
       "arrival_year", "arrival_month", "arrival_date", "market_segment_type", "repeated_guest", "no_of_previous_cancellations", "no_of_previous_bookings_not_canceled",
       "avg_price_per_room", "no_of_special_requests"]

# ---------------------------------------------------------------- data
@st.cache_data
def load():
    d = pd.read_csv("hotel_clean.csv")
    d["batal"] = (d.booking_status == "Canceled").astype(int)
    d["Status"] = d.booking_status.map({"Canceled": "Dibatalkan", "Not_Canceled": "Tidak dibatalkan"})
    d["bulan"] = pd.Categorical(d.arrival_month.map(lambda m: MONTHS[m - 1]), MONTHS, ordered=True)
    d["hari"] = pd.Categorical(d.arrival_dow.map(lambda i: DOW[i]), DOW, ordered=True)
    d["periode"] = pd.to_datetime(dict(year=d.arrival_year, month=d.arrival_month, day=1))
    d["tgl"] = pd.to_datetime(dict(year=d.arrival_year, month=d.arrival_month, day=d.arrival_date))
    d["lead_bin"] = pd.cut(d.lead_time, [-1, 7, 30, 90, 180, 1000], labels=["0-7 hr", "8-30 hr", "31-90 hr", "91-180 hr", ">180 hr"])
    d["harga_bin"] = pd.cut(d.avg_price_per_room, [-1, 0, 80, 100, 120, 150, 1000], labels=["0 (komplimen)", "1-80", "81-100", "101-120", "121-150", ">150"])
    d["nilai"] = d.avg_price_per_room * d.total_nights
    return d
@st.cache_resource
def load_model(): return joblib.load("model.joblib")
@st.cache_data
def load_json(p): return json.load(open(p))
df, art, res, dd = load(), load_model(), load_json("results.json"), load_json("dedup.json")
MAXL, MAXP = int(df.lead_time.max()), float(np.ceil(df.avg_price_per_room.max()))

def wilson(k, n, z=1.96):
    k, n = np.asarray(k, float), np.asarray(n, float); p = k / n; den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h
def rate_by(d, col, min_n=1):
    g = d.groupby(col, observed=True).agg(n=("batal", "size"), k=("batal", "sum")).reset_index()
    g["rate"] = g.k / g.n; g["lo"], g["hi"] = wilson(g.k, g.n); return g[g.n >= min_n]
def compact(x):
    return f"{x/1e6:.2f} jt" if x >= 1e6 else (f"{x/1e3:.0f} rb" if x >= 1e3 else f"{x:.0f}")
def pct(x, d=1): return f"{x*100:.{d}f}%"
def show(fig, h=360, key=None):
    st.plotly_chart(T.style_fig(fig, h), width="stretch", config={"displayModeBar": False}, key=key)

def bar_ci(g, cat, title, horiz=False, base=None, h=340, key=None):
    """Bar tingkat batal + CI 95% Wilson; label ditaruh di luar ujung CI agar tidak tertimpa."""
    g = g.copy(); g[cat] = g[cat].astype(str); lab = [f"{r:.1%} · n={n_:,}" for r, n_ in zip(g.rate, g.n)]
    err = dict(type="data", symmetric=False, array=g.hi - g.rate, arrayminus=g.rate - g.lo, color="rgba(255,255,255,.5)", thickness=1.5)
    f = go.Figure()
    if horiz:
        f.add_bar(y=g[cat], x=g.rate, orientation="h", marker=dict(color=g.rate, colorscale=SCALE), error_x=err, hovertemplate="%{y}<br>Batal: %{x:.1%}<extra></extra>")
        f.add_scatter(y=g[cat], x=g.hi, mode="text", text=lab, textposition="middle right", textfont=dict(color=TXT, size=11), showlegend=False, hoverinfo="skip", cliponaxis=False)
        f.update_xaxes(tickformat=".0%", range=[0, min(1.15, g.hi.max() * 1.7)])
    else:
        f.add_bar(x=g[cat], y=g.rate, marker=dict(color=g.rate, colorscale=SCALE), error_y=err, hovertemplate="%{x}<br>Batal: %{y:.1%}<extra></extra>")
        f.add_scatter(x=g[cat], y=g.hi, mode="text", text=lab, textposition="top center", textfont=dict(color=TXT, size=11), showlegend=False, hoverinfo="skip", cliponaxis=False)
        f.update_yaxes(tickformat=".0%", range=[0, min(1.15, g.hi.max() * 1.3)])
        if base is not None: f.add_hline(y=base, line_dash="dot", line_color=GOLD2, annotation_text=f"rata-rata {base:.1%}", annotation_position="top left", annotation_font_color=GOLD2)
    f.update_layout(title=title, showlegend=False); show(f, h, key)
def card(name): return st.container(key=f"card_{name}")

# ---------------------------------------------------------------- navigasi & filter
PAGES = ["Ringkasan Eksekutif", "Eksplorasi", "Profil Tamu", "Laboratorium Model", "Studio Prediksi", "Tentang"]
NAVLABEL = {"Ringkasan Eksekutif": "Ringkasan", "Eksplorasi": "Eksplorasi", "Profil Tamu": "Tamu", "Laboratorium Model": "Model", "Studio Prediksi": "Prediksi", "Tentang": "Catatan"}
S = st.session_state
S.setdefault("nav", PAGES[0])
if S.nav is None: S.nav = S.get("_page", PAGES[0])
with st.container(key="navbar"):
    c1, c2, c3 = st.columns([1.2, 4.6, 1.2], vertical_alignment="center")
    c1.markdown(T.brand_html(), unsafe_allow_html=True)
    with c2: st.pills("Navigasi", PAGES, key="nav", format_func=NAVLABEL.get, label_visibility="collapsed")
    with c3: st.toggle("Motion on" if S.motion else "Motion off", key="motion")
page = os.environ.get("INN_PAGE") or S.nav or PAGES[0]; S._page = page
def go_to(p): S.nav = p
DEF = {"f_year": sorted(df.arrival_year.unique().tolist()), "f_seg": sorted(df.market_segment_type.unique()), "f_room": sorted(df.room_type_reserved.unique()),
       "f_status": ["Dibatalkan", "Tidak dibatalkan"], "f_lead": (0, MAXL), "f_price": (0.0, MAXP), "f_month": MONTHS}
PRESETS = {"Semua reservasi": {}, "Risiko tinggi (lead ≥ 90 hari)": {"f_lead": (90, MAXL)}, "Kanal Online": {"f_seg": ["Online"]},
           "Hanya yang dibatalkan": {"f_status": ["Dibatalkan"]}, "Hanya yang terlaksana": {"f_status": ["Tidak dibatalkan"]}, "Segmen Corporate": {"f_seg": ["Corporate"]}}
for k, v in DEF.items(): S.setdefault(k, v)
S.setdefault("preset", "Semua reservasi")
def on_preset(): S.update({**DEF, **PRESETS[S.preset]})
def on_reset(): S.update(DEF); S.preset = "Semua reservasi"
d = df[df.arrival_year.isin(S.f_year) & df.market_segment_type.isin(S.f_seg) & df.room_type_reserved.isin(S.f_room) & df.Status.isin(S.f_status)
       & df.lead_time.between(*S.f_lead) & df.avg_price_per_room.between(*S.f_price) & df.bulan.isin(S.f_month)]
def filter_bar():
    with st.container(key="card_filters"):
        a_, b_, c_, e_ = st.columns([2.2, 1.2, .9, 2.6], vertical_alignment="center")
        a_.selectbox("Pintasan", list(PRESETS), key="preset", on_change=on_preset, label_visibility="collapsed")
        with b_.popover("Atur filter", width="stretch"):
            st.multiselect("Tahun kedatangan", DEF["f_year"], key="f_year"); st.multiselect("Bulan", MONTHS, key="f_month")
            st.multiselect("Segmen pasar", DEF["f_seg"], key="f_seg"); st.multiselect("Tipe kamar", DEF["f_room"], key="f_room")
            st.multiselect("Status", DEF["f_status"], key="f_status")
            st.slider("Lead time (hari)", 0, MAXL, key="f_lead"); st.slider("Harga/kamar", 0.0, MAXP, key="f_price")
        c_.button("Reset", on_click=on_reset, width="stretch")
        e_.markdown(f'<span class="pill">Terpilih <b>{len(d):,}</b> dari {len(df):,} reservasi</span>', unsafe_allow_html=True)
DATA_PAGES = {"Ringkasan Eksekutif", "Eksplorasi", "Profil Tamu"}
if page in DATA_PAGES and d.empty:
    T.page_head("Tidak ada *data.*", "Kombinasi filter terlalu ketat. Longgarkan filter atau tekan Reset."); filter_bar(); st.stop()

# ---------------------------------------------------------------- model helpers
def engineer(x):
    x = x.copy(); t = pd.to_datetime(dict(year=x.arrival_year, month=x.arrival_month, day=x.arrival_date), errors="coerce")
    x["arrival_dow"] = t.dt.dayofweek; x["total_nights"] = x.no_of_weekend_nights + x.no_of_week_nights
    x["total_guests"] = x.no_of_adults + x.no_of_children; x["has_children"] = (x.no_of_children > 0).astype(int)
    x["price_per_person"] = np.where(x.total_guests > 0, x.avg_price_per_room / x.total_guests.clip(lower=1), x.avg_price_per_room)
    return x, t.isna()
def proba(x): return art["model"].predict_proba(x[art["features"]])[:, 1]
def risk_tag(p):
    return ('<span class="risk low">RISIKO RENDAH</span>' if p < .3 else '<span class="risk mid">RISIKO SEDANG</span>' if p < .6 else '<span class="risk high">RISIKO TINGGI</span>')
@st.cache_data
def test_set():
    X, y = df[art["features"]], df.batal
    _, Xte, _, yte = train_test_split(X, y, test_size=.2, stratify=y, random_state=42)
    return Xte.index.values, yte.values, art["model"].predict_proba(Xte)[:, 1]

# =============================================================== 1. RINGKASAN
if page == "Ringkasan Eksekutif":
    with st.container(key="hero"):
        hl, hr = st.columns([1.02, 1], vertical_alignment="center")
        with hl:
            st.markdown(f'<div class="eyebrow">Reservasi hotel, dalam warna penuh.</div><div class="h1big">Kenali<br><em>pembatalan.</em></div>{T.UNDERLINE}'
                        '<div class="lead">Tempat di mana data reservasi menemukan bentuknya.<br>Jelajahi setiap booking. Temukan polanya.</div>', unsafe_allow_html=True)
            b1, b2, _ = st.columns([1.2, 1.3, .6])
            b1.button("Jelajahi analisis", key="cta1", on_click=go_to, args=("Eksplorasi",)); b2.button("Cek risiko reservasi", key="cta2", on_click=go_to, args=("Studio Prediksi",))
            st.markdown('<div class="tag">Dibuat untuk dibaca. Dirancang untuk dirasakan.</div>', unsafe_allow_html=True)
        hr.markdown(T.hero_art(), unsafe_allow_html=True)
    T.features([("search", "Pantau", "Reservasi, pembatalan, dan nilai pendapatan dalam satu layar."), ("chart", "Pahami", "Segmen, lead time, dan harga: siapa yang paling sering batal."),
                ("target", "Ukur", "Tiga model dibandingkan; ambang klasifikasi bisa digeser langsung."), ("spark", "Prediksi", "Skor risiko satu reservasi atau ribuan sekaligus lewat CSV.")])
    filter_bar()
    n, rate, rate0 = len(d), d.batal.mean(), df.batal.mean()
    adr, adr0 = d.avg_price_per_room.mean(), df.avg_price_per_room.mean()
    lost, real = d.loc[d.batal == 1, "nilai"].sum(), d.loc[d.batal == 0, "nilai"].sum()
    dr = (rate - rate0) * 100; da = (adr - adr0)
    T.kpi_row([
        T.kpi("Reservasi", f"{n:,}", f"{n/len(df):.0%} dari seluruh data", "calendar"),
        T.kpi("Tingkat batal", pct(rate), f"{'▲' if dr>0 else '▼'} {abs(dr):.1f} poin vs semua data", "x", "bad" if dr > 0.05 else "good" if dr < -0.05 else ""),
        T.kpi("Harga/kamar", f"{adr:.1f}", f"{'▲' if da>0 else '▼'} {abs(da):.1f} vs semua data", "tag"),
        T.kpi("Median lead time", f"{d.lead_time.median():.0f} hari", f"rata-rata {d.lead_time.mean():.0f} hari", "clock"),
        T.kpi("Nilai terealisasi", compact(real), "harga × malam, reservasi tidak batal", "coin", "good"),
        T.kpi("Nilai berisiko", compact(lost), f"{lost/(lost+real):.1%} dari total nilai", "target", "bad")])
    c1, c2 = st.columns([2.1, 1])
    with c1, card("main"):
        m = d.groupby("periode").agg(n=("batal", "size"), k=("batal", "sum")).reset_index(); m["r"] = (m.k / m.n).where(m.n >= 30)
        f = make_subplots(specs=[[{"secondary_y": True}]])
        f.add_bar(x=m.periode, y=m.n - m.k, name="Tidak dibatalkan", marker_color=TEAL); f.add_bar(x=m.periode, y=m.k, name="Dibatalkan", marker_color=VIOLET)
        f.add_scatter(x=m.periode, y=m.r, name="Tingkat batal", mode="lines+markers", line=dict(color=GOLD2, width=3), marker=dict(size=7), secondary_y=True)
        f.update_layout(barmode="stack", title="Reservasi per bulan kedatangan & tingkat batal (bulan n < 30 tanpa garis)")
        f.update_yaxes(title_text="Jumlah reservasi", secondary_y=False); f.update_yaxes(title_text="Tingkat batal", tickformat=".0%", rangemode="tozero", showgrid=False, secondary_y=True)
        show(f, 380)
    with c2, card("donut"):
        vc = d.Status.value_counts()
        f = go.Figure(go.Pie(labels=vc.index, values=vc.values, hole=.64, marker=dict(colors=[SC[i] for i in vc.index], line=dict(color="#2E1556", width=3)), textinfo="percent", sort=False))
        f.update_layout(title="Komposisi status", showlegend=True, annotations=[dict(text=f"<b>{n:,}</b><br>reservasi", x=.5, y=.5, showarrow=False, font=dict(size=15, color=TXT))])
        show(f, 380)
    c1, c2 = st.columns(2)
    with c1, card("rev"):
        v = d.groupby(["periode", "Status"])["nilai"].sum().reset_index()
        f = px.area(v, x="periode", y="nilai", color="Status", color_discrete_map=SC, title="Nilai reservasi: terealisasi vs berisiko hilang", labels={"nilai": "Nilai (harga × malam)", "periode": ""})
        show(f, 340)
    with c2, card("seg"):
        bar_ci(rate_by(d, "market_segment_type").sort_values("rate"), "market_segment_type", "Tingkat batal per segmen (garis = CI 95%)", horiz=True, h=340)
    c1, c2 = st.columns([1.25, 1])
    with c1, card("heat"):
        gh = d.groupby(["bulan", "hari"], observed=True).agg(n=("batal", "size"), r=("batal", "mean")).reset_index()
        z = gh.pivot(index="bulan", columns="hari", values="r").reindex(index=[m_ for m_ in MONTHS if m_ in set(gh.bulan.astype(str))], columns=DOW)
        nn = gh.pivot(index="bulan", columns="hari", values="n").reindex(index=z.index, columns=DOW)
        z = z.where(nn >= 20)
        f = go.Figure(go.Heatmap(z=z.values, x=DOW, y=z.index, customdata=nn.values, colorscale=SCALE, xgap=3, ygap=3, colorbar=dict(title="Batal", tickformat=".0%"),
                                 hovertemplate="%{y} · %{x}<br>Tingkat batal: %{z:.1%}<br>n = %{customdata}<extra></extra>"))
        f.update_layout(title="Peta panas risiko: bulan × hari (n < 20 disembunyikan)"); f.update_yaxes(autorange="reversed")
        show(f, 400)
    with c2, card("ins"):
        T.section("Temuan otomatis", "dihitung dari data terfilter")
        ins = []
        gs = rate_by(d, "market_segment_type", 100).sort_values("rate")
        if len(gs) >= 2: ins.append(f"Segmen <b>{gs.iloc[-1].market_segment_type}</b> paling sering batal ({pct(gs.iloc[-1].rate)}); <b>{gs.iloc[0].market_segment_type}</b> paling jarang ({pct(gs.iloc[0].rate)}).")
        gl = rate_by(d, "lead_bin", 100)
        if len(gl) >= 2: ins.append(f"Lead time <b>{gl.sort_values('rate').iloc[-1].lead_bin}</b> berisiko tertinggi ({pct(gl.sort_values('rate').iloc[-1].rate)}) vs {pct(gl.sort_values('rate').iloc[0].rate)} pada {gl.sort_values('rate').iloc[0].lead_bin}.")
        a, b = d[d.no_of_special_requests == 0], d[d.no_of_special_requests >= 1]
        if len(a) >= 100 and len(b) >= 100: ins.append(f"Tanpa permintaan khusus: <b>{pct(a.batal.mean())}</b> batal; dengan ≥1 permintaan: <b>{pct(b.batal.mean())}</b>.")
        gm = rate_by(d, "bulan", 100)
        if len(gm) >= 2: ins.append(f"Bulan puncak pembatalan: <b>{gm.sort_values('rate').iloc[-1].bulan}</b> ({pct(gm.sort_values('rate').iloc[-1].rate)}).")
        r1, r0 = d[d.repeated_guest == 1], d[d.repeated_guest == 0]
        if len(r1) >= 50 and len(r0) >= 50: ins.append(f"Tamu berulang membatalkan <b>{pct(r1.batal.mean())}</b> vs {pct(r0.batal.mean())} pada tamu baru.")
        for t_ in ins or ["Data terfilter terlalu sedikit untuk temuan otomatis."]: st.markdown(f'<div class="insight"><i></i><div>{t_}</div></div>', unsafe_allow_html=True)
        st.markdown('<div class="note">Asosiasi, bukan sebab-akibat. Efek tahun dan bulan saling tercampur karena cakupan periode tidak seimbang.</div>', unsafe_allow_html=True)
    with card("tree"):
        tg = d.groupby(["market_segment_type", "room_type_reserved"]).agg(nilai=("nilai", "sum"), r=("batal", "mean"), n=("batal", "size")).reset_index()
        tg = tg[tg.nilai > 0]
        f = px.treemap(tg, path=["market_segment_type", "room_type_reserved"], values="nilai", color="r", color_continuous_scale=SCALE, custom_data=["n", "r"],
                       title="Peta nilai reservasi: ukuran = nilai (harga × malam), warna = tingkat pembatalan")
        f.update_traces(hovertemplate="%{label}<br>Nilai: %{value:,.0f}<br>n = %{customdata[0]:,}<br>Batal: %{customdata[1]:.1%}<extra></extra>", marker=dict(line=dict(color="#2E1556", width=2)))
        f.update_layout(coloraxis_colorbar=dict(title="Batal", tickformat=".0%")); show(f, 430)

# =============================================================== 2. EKSPLORASI
elif page == "Eksplorasi":
    T.hero("Jelajahi *data.*", "Selami distribusi, hubungan antarvariabel, kalender kedatangan, dan tabel data mentah.", [f"{len(d):,} baris", f"{d.batal.mean():.1%} dibatalkan"])
    filter_bar()
    tabs = st.tabs(["Distribusi", "Hubungan", "Korelasi", "Tabulasi silang", "Kalender", "Data"])
    with tabs[0], card("dist"):
        c = st.columns([2, 1, 1]); v = c[0].selectbox("Variabel", list(NUM), format_func=NUM.get, key="dv"); kind = c[1].radio("Jenis", ["Histogram", "Box", "Violin"], horizontal=True)
        norm = c[2].checkbox("Normalisasi (proporsi)", value=True)
        if kind == "Histogram": f = px.histogram(d, x=v, color="Status", barmode="overlay", opacity=.7, nbins=50, color_discrete_map=SC, histnorm="probability density" if norm else None, labels={v: NUM[v]})
        elif kind == "Box": f = px.box(d, x="Status", y=v, color="Status", color_discrete_map=SC, labels={v: NUM[v]}, points=False)
        else: f = px.violin(d, x="Status", y=v, color="Status", color_discrete_map=SC, box=True, labels={v: NUM[v]})
        f.update_layout(title=f"Distribusi {NUM[v]} menurut status"); show(f, 420)
        q = d.groupby("Status")[v].describe().round(2); st.dataframe(q, width="stretch")
    with tabs[1], card("rel"):
        c = st.columns(4); x = c[0].selectbox("Sumbu X", list(NUM), 0, format_func=NUM.get); y = c[1].selectbox("Sumbu Y", list(NUM), 1, format_func=NUM.get)
        ns = c[2].slider("Jumlah titik", 500, 5000, 2500, 500); bins = c[3].checkbox("Garis rata-rata per kelas X", value=True)
        sm = d.sample(min(ns, len(d)), random_state=1)
        f = px.scatter(sm, x=x, y=y, color="Status", color_discrete_map=SC, opacity=.5, labels={x: NUM[x], y: NUM[y]}, title=f"{NUM[y]} vs {NUM[x]} (sampel acak {len(sm):,} titik)")
        if bins and d[x].nunique() > 8:
            q = d.assign(b=pd.qcut(d[x], 20, duplicates="drop")).groupby("b", observed=True).agg(x=(x, "mean"), y=(y, "mean")).reset_index()
            f.add_scatter(x=q.x, y=q.y, mode="lines+markers", name="Rata-rata per kelas", line=dict(color=GOLD2, width=3))
        show(f, 440)
        r = d[[x, y]].corr().iloc[0, 1]; st.caption(f"Korelasi Pearson X–Y = {r:.3f} (pada seluruh data terfilter). Korelasi tidak menunjukkan sebab-akibat.")
    with tabs[2], card("cor"):
        cols = st.multiselect("Variabel", list(NUM), default=["lead_time", "avg_price_per_room", "no_of_special_requests", "total_nights", "total_guests", "price_per_person"], format_func=NUM.get)
        if len(cols) >= 2:
            cm = d[cols + ["batal"]].rename(columns={**NUM, "batal": "Dibatalkan (1/0)"}).corr()
            f = go.Figure(go.Heatmap(z=cm.values, x=cm.columns, y=cm.columns, zmin=-1, zmax=1, colorscale=[[0, VIOLET], [.5, "#2E1556"], [1, GOLD2]], text=np.round(cm.values, 2), texttemplate="%{text}", xgap=2, ygap=2))
            f.update_layout(title="Matriks korelasi Pearson"); f.update_yaxes(autorange="reversed"); show(f, 520)
        else: st.info("Pilih minimal dua variabel.")
    with tabs[3], card("xtab"):
        c = st.columns(3); rr = c[0].selectbox("Baris", list(CAT), 0, format_func=CAT.get); cc = c[1].selectbox("Kolom", list(CAT), 3, format_func=CAT.get)
        mt = c[2].selectbox("Ukuran", ["Tingkat pembatalan", "Jumlah reservasi", "Rata-rata harga", "Rata-rata lead time"])
        if rr == cc: st.info("Pilih dua variabel yang berbeda.")
        else:
            gx = d.groupby([rr, cc], observed=True).agg(n=("batal", "size"), r=("batal", "mean"), p=("avg_price_per_room", "mean"), l=("lead_time", "mean")).reset_index()
            col = {"Tingkat pembatalan": "r", "Jumlah reservasi": "n", "Rata-rata harga": "p", "Rata-rata lead time": "l"}[mt]
            if col == "r": gx.loc[gx.n < 20, "r"] = np.nan
            z = gx.pivot(index=rr, columns=cc, values=col); nn = gx.pivot(index=rr, columns=cc, values="n").reindex(index=z.index, columns=z.columns)
            f = go.Figure(go.Heatmap(z=z.values, x=[str(i) for i in z.columns], y=[str(i) for i in z.index], customdata=nn.values, colorscale=SCALE, xgap=3, ygap=3,
                     text=z.values, texttemplate="%{text:.1%}" if col == "r" else "%{text:.0f}", hovertemplate="%{y} × %{x}<br>nilai: %{z:.3f}<br>n = %{customdata}<extra></extra>"))
            f.update_layout(title=f"{mt}: {CAT[rr]} × {CAT[cc]}" + (" (n < 20 disembunyikan)" if col == "r" else "")); f.update_yaxes(autorange="reversed"); show(f, 460)
    with tabs[4], card("cal"):
        mt = st.radio("Ukuran", ["Jumlah kedatangan", "Tingkat pembatalan"], horizontal=True)
        g = d.groupby("tgl").agg(n=("batal", "size"), k=("batal", "sum")); full = pd.date_range(g.index.min(), g.index.max()); g = g.reindex(full)
        g["n"] = g.n.fillna(0); g["r"] = (g.k / g.n).where(g.n >= 3); start = full[0] - pd.Timedelta(days=full[0].weekday())
        wk = ((full - start).days // 7).values; wd = full.weekday.values; nw = wk.max() + 1
        z = np.full((7, nw), np.nan); cd = np.full((7, nw), "", dtype=object); nmat = np.zeros((7, nw))
        for i, (w_, d_) in enumerate(zip(wk, wd)):
            z[d_, w_] = g.n.iloc[i] if mt == "Jumlah kedatangan" else g.r.iloc[i]; cd[d_, w_] = full[i].strftime("%d %b %Y"); nmat[d_, w_] = g.n.iloc[i]
        xs = [(start + pd.Timedelta(days=7 * i)).strftime("%d %b %y") for i in range(nw)]
        f = go.Figure(go.Heatmap(z=z, x=xs, y=DOW, customdata=np.dstack([cd, nmat]), colorscale=SCALE, xgap=2, ygap=2, colorbar=dict(title="Batal" if mt != "Jumlah kedatangan" else "n", tickformat=".0%" if mt != "Jumlah kedatangan" else None),
                 hovertemplate="%{customdata[0]}<br>Kedatangan: %{customdata[1]:.0f}<br>Nilai: %{z:.2f}<extra></extra>"))
        f.update_layout(title=f"Kalender kedatangan: {mt.lower()} per hari" + (" (hari dengan n < 3 disembunyikan)" if mt != "Jumlah kedatangan" else "")); f.update_yaxes(autorange="reversed"); show(f, 330)
    with tabs[5], card("tbl"):
        show_cols = st.multiselect("Kolom tampil", ["Booking_ID", "booking_status", "market_segment_type", "room_type_reserved", "type_of_meal_plan", "lead_time", "avg_price_per_room", "total_nights", "total_guests", "no_of_special_requests", "tgl"],
                                   default=["Booking_ID", "booking_status", "market_segment_type", "room_type_reserved", "lead_time", "avg_price_per_room", "total_nights", "no_of_special_requests", "tgl"])
        qy = st.text_input("Cari Booking_ID", "")
        t = d if not qy else d[d.Booking_ID.str.contains(qy, case=False, na=False)]
        st.dataframe(t[show_cols].head(2000), width="stretch", height=420); st.caption(f"Menampilkan maksimal 2.000 dari {len(t):,} baris.")
        st.download_button("Unduh data terfilter (CSV)", t.drop(columns=["tgl", "periode", "bulan", "hari", "lead_bin", "harga_bin", "Status", "batal", "nilai"]).to_csv(index=False).encode(), "hotel_terfilter.csv", "text/csv", type="primary")

# =============================================================== 3. PROFIL TAMU
elif page == "Profil Tamu":
    T.hero("Kenali *tamu.*", "Siapa yang paling sering membatalkan? Bandingkan dimensi tamu lengkap dengan interval kepercayaan, lalu telusuri segmen paling berisiko.", [f"{len(d):,} reservasi", f"{d.batal.mean():.1%} dibatalkan"])
    filter_bar()
    tabs = st.tabs(["Per dimensi", "Lead time & harga", "Segmen berisiko", "Alur reservasi"])
    with tabs[0], card("dim"):
        c = st.columns([1.4, 1]); dim = c[0].selectbox("Dimensi", list(CAT), 0, format_func=CAT.get); mn = c[1].slider("Minimal n per kelompok", 1, 500, 30)
        g = rate_by(d, dim, mn)
        if g.empty: st.info("Tidak ada kelompok yang memenuhi n minimal.")
        else:
            g[dim] = g[dim].astype(str); bar_ci(g, dim, f"Tingkat pembatalan menurut {CAT[dim].lower()} (garis = CI 95%)", base=d.batal.mean(), h=420)
            tb = g.rename(columns={dim: CAT[dim], "n": "Reservasi", "k": "Dibatalkan", "rate": "Tingkat batal", "lo": "CI bawah", "hi": "CI atas"})
            st.dataframe(tb, width="stretch", hide_index=True, column_config={"Tingkat batal": st.column_config.ProgressColumn(format="%.3f", min_value=0, max_value=1),
                         "CI bawah": st.column_config.NumberColumn(format="%.3f"), "CI atas": st.column_config.NumberColumn(format="%.3f")})
    with tabs[1]:
        c1, c2 = st.columns(2)
        with c1, card("lead"):
            g = rate_by(d, "lead_bin"); g["lead_bin"] = g.lead_bin.astype(str)
            f = go.Figure(go.Scatter(x=g.lead_bin, y=g.rate, mode="lines+markers+text", text=[f"{r:.0%}" for r in g.rate], textposition="top center", line=dict(color=GOLD2, width=3), marker=dict(size=10, color=GOLD),
                 error_y=dict(type="data", symmetric=False, array=g.hi - g.rate, arrayminus=g.rate - g.lo, color="rgba(255,255,255,.4)"), fill="tozeroy", fillcolor="rgba(240,107,170,.10)"))
            f.update_layout(title="Kurva risiko berdasarkan lead time"); f.update_yaxes(tickformat=".0%", rangemode="tozero"); show(f, 360)
        with c2, card("price"):
            g = rate_by(d, "harga_bin"); g["harga_bin"] = g.harga_bin.astype(str)
            f = go.Figure(go.Bar(x=g.harga_bin, y=g.rate, marker=dict(color=g.rate, colorscale=SCALE), text=[f"{r:.0%}<br>n={n_:,}" for r, n_ in zip(g.rate, g.n)], textposition="outside"))
            f.update_layout(title="Tingkat batal menurut kelompok harga kamar"); f.update_yaxes(tickformat=".0%", range=[0, min(1, g.rate.max() * 1.35)]); show(f, 360)
        with card("lv"):
            f = px.violin(d.sample(min(6000, len(d)), random_state=2), x="room_type_reserved", y="lead_time", color="Status", color_discrete_map=SC, box=True, labels={"room_type_reserved": "Tipe kamar", "lead_time": "Lead time (hari)"}, title="Lead time per tipe kamar menurut status")
            show(f, 380)
    with tabs[2], card("risk"):
        mn = st.slider("Minimal n per segmen", 30, 500, 100)
        g = d.groupby(["market_segment_type", "room_type_reserved", "lead_bin"], observed=True).agg(n=("batal", "size"), k=("batal", "sum"), nilai=("nilai", "sum")).reset_index()
        g = g[g.n >= mn].assign(rate=lambda x: x.k / x.n); g["lo"], g["hi"] = wilson(g.k, g.n); g["lead_bin"] = g.lead_bin.astype(str)
        g["nilai_batal"] = g.rate * g.nilai; top = g.sort_values("rate", ascending=False).head(15)
        st.markdown(f'<div class="note">Kombinasi segmen × tipe kamar × lead time dengan tingkat pembatalan tertinggi (n ≥ {mn}). CI bawah menunjukkan kepastian estimasi.</div>', unsafe_allow_html=True)
        st.dataframe(top.rename(columns={"market_segment_type": "Segmen", "room_type_reserved": "Tipe kamar", "lead_bin": "Lead time", "n": "Reservasi", "k": "Dibatalkan", "rate": "Tingkat batal", "lo": "CI bawah", "hi": "CI atas", "nilai": "Nilai total", "nilai_batal": "Perkiraan nilai berisiko"}),
                     width="stretch", hide_index=True, column_config={"Tingkat batal": st.column_config.ProgressColumn(format="%.3f", min_value=0, max_value=1), "Nilai total": st.column_config.NumberColumn(format="%.0f"),
                     "Perkiraan nilai berisiko": st.column_config.NumberColumn(format="%.0f"), "CI bawah": st.column_config.NumberColumn(format="%.3f"), "CI atas": st.column_config.NumberColumn(format="%.3f")})
    with tabs[3], card("sank"):
        a = d.assign(seg=d.market_segment_type.astype(str), lb=d.lead_bin.astype(str))
        segs, lbs, sts = sorted(a.seg.unique()), [l for l in ["0-7 hr", "8-30 hr", "31-90 hr", "91-180 hr", ">180 hr"] if l in set(a.lb)], ["Tidak dibatalkan", "Dibatalkan"]
        nodes = segs + lbs + sts; idx = {n_: i for i, n_ in enumerate(nodes)}
        ncol = [GOLD] * len(segs) + [SKY] * len(lbs) + [TEAL, VIOLET]
        s_, t_, v_, c_ = [], [], [], []
        for (x1, x2), g in a.groupby(["seg", "lb"]): s_.append(idx[x1]); t_.append(idx[x2]); v_.append(len(g)); c_.append("rgba(240,107,170,.28)")
        for (x1, x2), g in a.groupby(["lb", "Status"]): s_.append(idx[x1]); t_.append(idx[x2]); v_.append(len(g)); c_.append("rgba(240,107,170,.35)" if x2 == "Dibatalkan" else "rgba(79,209,197,.30)")
        f = go.Figure(go.Sankey(node=dict(label=nodes, color=ncol, pad=18, thickness=16, line=dict(color="#2E1556", width=1)), link=dict(source=s_, target=t_, value=v_, color=c_)))
        f.update_layout(title="Alur reservasi: segmen pasar → lead time → status"); show(f, 520)

# =============================================================== 4. LABORATORIUM MODEL
elif page == "Laboratorium Model":
    M = res["models"]; best = res["best_model"]; B = M[best]
    T.hero("Laboratorium *model.*", "Bandingkan tiga algoritma, jelajahi ambang klasifikasi secara interaktif, dan simulasikan dampak bisnisnya.", [f"Terbaik: {best}", f"Latih {res['n_train']:,} · Uji {res['n_test']:,}", "Stratified split 80/20 · random_state 42"])
    T.kpi_row([T.kpi("Accuracy", pct(B["accuracy"]), best, "target"), T.kpi("F1-score", f"{B['f1']:.3f}", "keseimbangan precision & recall", "target", "good"),
               T.kpi("ROC-AUC", f"{B['auc']:.3f}", "kemampuan membedakan kelas", "target", "good"), T.kpi("MCC", f"{B['mcc']:.3f}", "korelasi prediksi–aktual", "target")])
    c1, c2 = st.columns([1.15, 1])
    with c1, card("cmp"):
        rows = [{"Model": k, "Accuracy": v["accuracy"], "Precision": v["precision"], "Recall": v["recall"], "F1": v["f1"], "ROC-AUC": v["auc"], "MCC": v["mcc"]} for k, v in M.items()]
        T.section("Perbandingan model", "data uji 20%")
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True, column_config={c: st.column_config.ProgressColumn(format="%.3f", min_value=0, max_value=1) for c in ["Accuracy", "Precision", "Recall", "F1", "ROC-AUC", "MCC"]})
        T.section("Konfigurasi terbaik (randomized search, 3-fold CV)")
        for k, v in M.items(): st.markdown(f'<div class="note"><b style="color:{GOLD2}">{k}</b>: {", ".join(f"{a.replace("m__","")}={b}" for a,b in v["best_params"].items())} · F1 CV {v["cv_f1_tuned"]:.3f}</div>', unsafe_allow_html=True)
    with c2, card("radar"):
        cats = ["Accuracy", "Precision", "Recall", "F1", "ROC-AUC", "MCC"]; f = go.Figure()
        for (k, v), col in zip(M.items(), [MUTED, SKY, GOLD]):
            vals = [v["accuracy"], v["precision"], v["recall"], v["f1"], v["auc"], v["mcc"]]
            f.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=cats + cats[:1], name=k, line=dict(color=col, width=3 if k == best else 2), fill="toself" if k == best else None, fillcolor="rgba(240,107,170,.15)"))
        f.update_layout(title="Radar kinerja", polar=dict(bgcolor="rgba(0,0,0,0)", radialaxis=dict(range=[.4, 1], gridcolor="rgba(255,255,255,.12)"), angularaxis=dict(gridcolor="rgba(255,255,255,.12)"))); show(f, 400)
    idx, yte, p = test_set(); dte = df.loc[idx]
    with card("thr"):
        T.section("Penjelajah ambang klasifikasi", f"{best} pada data uji")
        thr = st.slider("Ambang probabilitas 'batal'", .10, .90, .50, .05)
        yp = (p >= thr).astype(int); tp = int(((yp == 1) & (yte == 1)).sum()); fp = int(((yp == 1) & (yte == 0)).sum()); fn = int(((yp == 0) & (yte == 1)).sum()); tn = int(((yp == 0) & (yte == 0)).sum())
        prec, rec = tp / max(tp + fp, 1), tp / max(tp + fn, 1); f1 = 2 * prec * rec / max(prec + rec, 1e-9)
        T.kpi_row([T.kpi("Precision", f"{prec:.3f}", f"{tp:,} benar dari {tp+fp:,} peringatan", "target"), T.kpi("Recall", f"{rec:.3f}", f"{tp:,} dari {tp+fn:,} pembatalan terdeteksi", "target"), T.kpi("F1", f"{f1:.3f}", "pada ambang ini", "target"), T.kpi("Accuracy", pct((tp + tn) / len(yte)), f"{len(yte):,} reservasi uji", "target")])
        a, b, c = st.columns(3)
        with a:
            f = go.Figure(go.Heatmap(z=[[tn, fp], [fn, tp]], x=["Prediksi tidak batal", "Prediksi batal"], y=["Aktual tidak batal", "Aktual batal"], colorscale=SCALE, text=[[tn, fp], [fn, tp]], texttemplate="%{text:,}", xgap=4, ygap=4, showscale=False))
            f.update_layout(title="Confusion matrix"); f.update_yaxes(autorange="reversed"); show(f, 330)
        fpr, tpr, _ = roc_curve(yte, p); pr, rc, _ = precision_recall_curve(yte, p)
        with b:
            f = go.Figure(); f.add_scatter(x=fpr, y=tpr, mode="lines", name="ROC", line=dict(color=GOLD, width=3), fill="tozeroy", fillcolor="rgba(240,107,170,.12)"); f.add_scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(dash="dot", color=MUTED), showlegend=False)
            f.add_scatter(x=[fp / max(fp + tn, 1)], y=[rec], mode="markers", marker=dict(size=13, color=TEAL, line=dict(color="#fff", width=2)), name="Ambang saat ini")
            f.update_layout(title=f"Kurva ROC (AUC = {roc_auc_score(yte, p):.3f})", xaxis_title="False positive rate", yaxis_title="True positive rate"); show(f, 330)
        with c:
            f = go.Figure(); f.add_scatter(x=rc, y=pr, mode="lines", line=dict(color=TEAL, width=3), name="PR", fill="tozeroy", fillcolor="rgba(79,209,197,.10)"); f.add_scatter(x=[rec], y=[prec], mode="markers", marker=dict(size=13, color=GOLD, line=dict(color="#fff", width=2)), name="Ambang saat ini")
            f.update_layout(title=f"Precision–Recall (AP = {average_precision_score(yte, p):.3f})", xaxis_title="Recall", yaxis_title="Precision"); show(f, 330)
    c1, c2 = st.columns(2)
    with c1, card("fi"):
        fi = pd.Series(res["best_importance"]).sort_values()
        f = go.Figure(go.Bar(x=fi.values, y=fi.index, orientation="h", marker=dict(color=fi.values, colorscale=SCALE))); f.update_layout(title=f"Feature importance · {best}"); show(f, 400)
    with c2, card("biz"):
        T.section("Simulasi dampak bisnis", "asumsi bisa kamu ubah")
        ret = st.slider("Peluang berhasil mempertahankan tamu yang diberi intervensi", .05, .60, .20, .05); cost = st.number_input("Biaya intervensi per reservasi berisiko (satuan harga)", 0.0, 500.0, 5.0, 1.0)
        flag = yp == 1; val = dte.nilai.values
        saved = float((val[flag & (yte == 1)]).sum() * ret); spend = float(flag.sum() * cost); lost_all = float(val[yte == 1].sum())
        T.kpi_row([T.kpi("Nilai berisiko (data uji)", compact(lost_all), "reservasi batal sebenarnya", "target"), T.kpi("Perkiraan terselamatkan", compact(saved), f"{ret:.0%} dari pembatalan terdeteksi", "coin", "good"),
                   T.kpi("Biaya intervensi", compact(spend), f"{int(flag.sum()):,} reservasi diberi intervensi", "tag"), T.kpi("Perkiraan manfaat bersih", compact(saved - spend), "terselamatkan − biaya", "coin", "good" if saved > spend else "bad")])
        st.markdown('<div class="note">Ini simulasi berbasis asumsi pengguna, bukan hasil pengukuran. Nilai = harga rata-rata × malam menginap.</div>', unsafe_allow_html=True)
    with card("sens"):
        T.section("Catatan validitas")
        st.markdown(f"Pada data tanpa baris duplikat fitur (n = {dd['dedup']['n']:,}), Random Forest menghasilkan **F1 = {dd['dedup']['f1']:.3f}** dan **AUC = {dd['dedup']['auc']:.3f}** (vs F1 = {dd['all']['f1']:.3f}, AUC = {dd['all']['auc']:.3f} pada semua data). Skor utama sebaiknya dibaca sebagai batas atas. Model juga belum divalidasi out-of-time.")

# =============================================================== 5. STUDIO PREDIKSI
elif page == "Studio Prediksi":
    T.hero("Studio *prediksi.*", "Skor risiko pembatalan satu reservasi, uji skenario what-if, atau unggah CSV untuk penilaian massal.", [f"Model: {res['best_model']}", f"AUC uji {res['models'][res['best_model']]['auc']:.3f}"])
    tabs = st.tabs(["Simulasi tunggal", "Penilaian massal (CSV)"])
    SC_ = {"Kustom": {}, "Liburan online jauh hari": dict(p_seg="Online", p_lead=180, p_price=135.0, p_sr=0, p_wk=2, p_wd=3, p_ad=2, p_ch=1, p_rep=False, p_pnc=0),
           "Tamu bisnis (Corporate)": dict(p_seg="Corporate", p_lead=10, p_price=90.0, p_sr=1, p_wk=0, p_wd=2, p_ad=1, p_ch=0, p_park=True, p_pnc=2),
           "Tamu setia": dict(p_seg="Offline", p_lead=20, p_price=95.0, p_sr=2, p_rep=True, p_pnc=6, p_wk=1, p_wd=2),
           "Last-minute online": dict(p_seg="Online", p_lead=2, p_price=100.0, p_sr=0, p_wk=1, p_wd=1)}
    DFLT = dict(p_ad=2, p_ch=0, p_wk=1, p_wd=2, p_meal=sorted(df.type_of_meal_plan.unique())[0], p_room=sorted(df.room_type_reserved.unique())[0], p_seg="Online", p_price=100.0, p_lead=60,
                p_date=dt.date(2018, 7, 15), p_park=False, p_rep=False, p_pc=0, p_pnc=0, p_sr=0)
    for k, v in DFLT.items(): S.setdefault(k, v)
    def on_sc(): S.update({**DFLT, **SC_[S.scn]})
    with tabs[0]:
        st.selectbox("Skenario cepat", list(SC_), key="scn", on_change=on_sc)
        with card("form"):
            a, b, c = st.columns(3)
            ad = a.number_input("Dewasa", 0, 4, key="p_ad"); ch = a.number_input("Anak", 0, 10, key="p_ch"); wk = a.number_input("Malam akhir pekan", 0, 7, key="p_wk"); wd = a.number_input("Malam hari kerja", 0, 17, key="p_wd")
            meal = b.selectbox("Paket makan", sorted(df.type_of_meal_plan.unique()), key="p_meal"); room = b.selectbox("Tipe kamar", sorted(df.room_type_reserved.unique()), key="p_room")
            seg = b.selectbox("Segmen pasar", sorted(df.market_segment_type.unique()), key="p_seg"); price = b.number_input("Harga rata-rata/kamar", 0.0, 600.0, step=5.0, key="p_price")
            lead = c.number_input("Lead time (hari)", 0, 450, key="p_lead"); arr = c.date_input("Tanggal kedatangan", min_value=dt.date(2017, 7, 1), max_value=dt.date(2018, 12, 31), key="p_date")
            sr = c.number_input("Permintaan khusus", 0, 5, key="p_sr"); pc_ = c.number_input("Pembatalan sebelumnya", 0, 15, key="p_pc"); pnc = c.number_input("Booking sebelumnya tidak batal", 0, 60, key="p_pnc")
            e1, e2 = st.columns(2); park = e1.checkbox("Butuh parkir", key="p_park"); rep = e2.checkbox("Tamu berulang", key="p_rep")
        base = dict(no_of_adults=ad, no_of_children=ch, no_of_weekend_nights=wk, no_of_week_nights=wd, type_of_meal_plan=meal, required_car_parking_space=int(park), room_type_reserved=room, lead_time=lead,
                    arrival_year=arr.year, arrival_month=arr.month, arrival_date=arr.day, market_segment_type=seg, repeated_guest=int(rep), no_of_previous_cancellations=pc_,
                    no_of_previous_bookings_not_canceled=pnc, avg_price_per_room=price, no_of_special_requests=sr)
        x, _ = engineer(pd.DataFrame([base])); pr_ = float(proba(x)[0]); thr = st.slider("Ambang klasifikasi 'batal'", .2, .8, .5, .05)
        g1, g2 = st.columns([1, 1.2])
        with g1, card("gauge"):
            f = go.Figure(go.Indicator(mode="gauge+number", value=pr_ * 100, number=dict(suffix="%", font=dict(size=46, color="#fff", family="Inter, sans-serif")), title=dict(text="Probabilitas dibatalkan", font=dict(color=GOLD2, size=16)),
                gauge=dict(axis=dict(range=[0, 100], tickcolor=MUTED), bar=dict(color=GOLD2, thickness=.28), bgcolor="rgba(0,0,0,0)", borderwidth=0,
                           steps=[dict(range=[0, 30], color="rgba(79,209,197,.35)"), dict(range=[30, 60], color="rgba(242,166,90,.38)"), dict(range=[60, 100], color="rgba(240,107,170,.50)")],
                           threshold=dict(line=dict(color="#fff", width=3), thickness=.8, value=thr * 100))))
            show(f, 320)
            st.markdown(f'{risk_tag(pr_)} &nbsp; <span class="note">Prediksi pada ambang {thr:.2f}: <b>{"Batal" if pr_ >= thr else "Tidak batal"}</b></span>', unsafe_allow_html=True)
        with g2, card("rec"):
            T.section("Saran operasional", "aturan sederhana, bukan keluaran model")
            tips = []
            if lead > 90: tips.append("Lead time panjang: jadwalkan konfirmasi ulang 14 hari dan 3 hari sebelum kedatangan.")
            if seg == "Online": tips.append("Kanal Online: pertimbangkan deposit atau tarif non-refundable untuk reservasi jauh hari.")
            if sr == 0: tips.append("Belum ada permintaan khusus: tawarkan personalisasi (mis. waktu check-in, tipe bantal) untuk meningkatkan keterlibatan tamu.")
            if pc_ > 0: tips.append("Ada riwayat pembatalan: prioritaskan konfirmasi manual.")
            if rep or pnc > 0: tips.append("Tamu dengan riwayat menginap: tawarkan program loyalitas untuk memperkuat komitmen.")
            if pr_ >= .6: tips.append("Risiko tinggi: siapkan strategi overbooking terukur dan daftar tunggu.")
            if not tips: tips.append("Tidak ada pemicu risiko menonjol; lanjutkan proses standar.")
            for t_ in tips: st.markdown(f'<div class="insight"><i></i><div>{t_}</div></div>', unsafe_allow_html=True)
        with card("wi"):
            T.section("Analisis what-if", "ubah satu faktor, faktor lain tetap")
            w1, w2, w3 = st.tabs(["Lead time", "Harga kamar", "Permintaan khusus"])
            def curve(field, vals):
                rows = pd.DataFrame([{**base, field: v} for v in vals]); xx, _ = engineer(rows); return proba(xx)
            with w1:
                v = np.arange(0, 421, 10); y = curve("lead_time", v); f = go.Figure(go.Scatter(x=v, y=y, mode="lines", name="Probabilitas", line=dict(color=GOLD2, width=3), fill="tozeroy", fillcolor="rgba(240,107,170,.10)"))
                f.add_scatter(x=[lead], y=[pr_], mode="markers", marker=dict(size=13, color=TEAL, line=dict(color="#fff", width=2)), name="Saat ini"); f.update_layout(title="Probabilitas batal vs lead time", xaxis_title="Lead time (hari)"); f.update_yaxes(tickformat=".0%", rangemode="tozero"); show(f, 320)
            with w2:
                v = np.arange(40, 301, 10.0); y = curve("avg_price_per_room", v); f = go.Figure(go.Scatter(x=v, y=y, mode="lines", name="Probabilitas", line=dict(color=GOLD2, width=3), fill="tozeroy", fillcolor="rgba(240,107,170,.10)"))
                f.add_scatter(x=[price], y=[pr_], mode="markers", marker=dict(size=13, color=TEAL, line=dict(color="#fff", width=2)), name="Saat ini"); f.update_layout(title="Probabilitas batal vs harga kamar", xaxis_title="Harga rata-rata/kamar"); f.update_yaxes(tickformat=".0%", rangemode="tozero"); show(f, 320)
            with w3:
                v = np.arange(0, 6); y = curve("no_of_special_requests", v); f = go.Figure(go.Bar(x=v, y=y, marker=dict(color=y, colorscale=SCALE), text=[f"{i:.0%}" for i in y], textposition="outside"))
                f.update_layout(title="Probabilitas batal vs jumlah permintaan khusus", xaxis_title="Permintaan khusus"); f.update_yaxes(tickformat=".0%", range=[0, 1]); show(f, 320)
            st.caption("Kurva menunjukkan perilaku model, bukan efek kausal. Nilai di luar rentang data latih bersifat ekstrapolasi.")
    with tabs[1], card("batch"):
        T.section("Penilaian massal", "unggah CSV berisi kolom mentah")
        tmpl = df[RAW].sample(30, random_state=3)
        st.download_button("Unduh template CSV", tmpl.to_csv(index=False).encode(), "template_reservasi.csv", "text/csv")
        up = st.file_uploader("Unggah CSV reservasi", type=["csv"])
        if up is not None:
            try: u = pd.read_csv(up)
            except Exception as e: st.error(f"Gagal membaca CSV: {e}"); st.stop()
            miss = [c for c in RAW if c not in u.columns]
            if miss: st.error("Kolom wajib belum ada: " + ", ".join(miss))
            elif len(u) > 20000: st.error("Maksimal 20.000 baris per unggahan.")
            else:
                x, bad = engineer(u); ok = ~bad
                if bad.any(): st.warning(f"{int(bad.sum())} baris dengan tanggal kedatangan tidak valid dilewati.")
                x = x[ok]; x["Probabilitas_batal"] = proba(x); x["Risiko"] = pd.cut(x.Probabilitas_batal, [-.01, .3, .6, 1.01], labels=["Rendah", "Sedang", "Tinggi"])
                vc = x.Risiko.value_counts().reindex(["Rendah", "Sedang", "Tinggi"]).fillna(0).astype(int)
                T.kpi_row([T.kpi("Reservasi dinilai", f"{len(x):,}", "baris valid", "calendar"), T.kpi("Risiko tinggi", f"{vc['Tinggi']:,}", f"{vc['Tinggi']/max(len(x),1):.1%}", "target", "bad"), T.kpi("Risiko sedang", f"{vc['Sedang']:,}", f"{vc['Sedang']/max(len(x),1):.1%}", "target"), T.kpi("Rata-rata probabilitas", pct(x.Probabilitas_batal.mean()), "perkiraan tingkat pembatalan", "x")])
                f = px.histogram(x, x="Probabilitas_batal", nbins=40, color="Risiko", color_discrete_map={"Rendah": TEAL, "Sedang": GOLD, "Tinggi": VIOLET}, title="Sebaran probabilitas pembatalan"); show(f, 320)
                outc = x.sort_values("Probabilitas_batal", ascending=False)
                st.dataframe(outc[RAW + ["Probabilitas_batal", "Risiko"]].head(1000), width="stretch", height=380, column_config={"Probabilitas_batal": st.column_config.ProgressColumn(format="%.3f", min_value=0, max_value=1)})
                st.download_button("Unduh hasil penilaian (CSV)", outc[RAW + ["Probabilitas_batal", "Risiko"]].to_csv(index=False).encode(), "hasil_penilaian.csv", "text/csv", type="primary")

# =============================================================== 6. TENTANG
else:
    T.hero("Tentang *proyek.*", "Tujuan, alur analisis, kamus data, dan keterbatasan.", ["Data Mining dan Visualisasi 2026"])
    c1, c2 = st.columns(2)
    with c1, card("a1"):
        T.section("Tujuan"); st.markdown("Memprediksi pembatalan reservasi hotel dan mengidentifikasi faktor yang paling berasosiasi dengannya, lalu menyajikannya dalam dashboard interaktif untuk pengelola hotel.")
        T.section("Alur analisis")
        for i, t_ in enumerate(["Preprocessing: validasi tanggal (37 baris dibuang), pencilan IQR dipertahankan, 5 fitur turunan", "Eksplorasi & visualisasi", "Seleksi fitur: mutual information + importance Random Forest (22 → 21 fitur)",
                                "Pemodelan: Logistic Regression, Random Forest, XGBoost (split 80/20, 3-fold CV, randomized search)", "Evaluasi: accuracy, precision, recall, F1, ROC-AUC, MCC", "Deployment: dashboard Streamlit ini"], 1):
            st.markdown(f'<div class="insight"><i></i><div><b>{i}.</b> {t_}</div></div>', unsafe_allow_html=True)
    with c2, card("a2"):
        T.section("Keterbatasan")
        for t_ in ["Data satu periode (Jul 2017 – Des 2018); belum diuji out-of-time.", f"Terdapat banyak baris dengan fitur identik; tanpa duplikat F1 turun ke {dd['dedup']['f1']:.2f}.", "Efek tahun dan bulan tercampur karena cakupan bulan berbeda.",
                   "Importance dan kurva what-if menunjukkan perilaku model, bukan sebab-akibat.", "Simulasi dampak bisnis memakai asumsi pengguna."]:
            st.markdown(f'<div class="insight"><i></i><div>{t_}</div></div>', unsafe_allow_html=True)
        T.section("Kamus data ringkas")
        st.dataframe(pd.DataFrame({"Variabel": ["lead_time", "avg_price_per_room", "no_of_special_requests", "market_segment_type", "repeated_guest", "total_nights", "nilai (turunan)"],
            "Arti": ["Hari antara pemesanan dan kedatangan", "Harga rata-rata per kamar per malam", "Jumlah permintaan khusus", "Kanal/segmen pemesanan", "Tamu pernah menginap sebelumnya (1/0)", "Malam akhir pekan + hari kerja", "harga × total malam (satuan sesuai data)"]}), width="stretch", hide_index=True)
st.markdown('<div class="note" style="text-align:center;margin-top:1.5rem">INN Insight · Final Project Data Mining dan Visualisasi 2026 · dibangun dengan Streamlit & Plotly</div>', unsafe_allow_html=True)
