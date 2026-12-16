"""Tema 'Purple Pop' untuk INN Insight: ungu pekat, pink hangat, navbar pil melayang, hero berilustrasi bertema hotel."""
import re
import streamlit as st

BG0, BG1, BG2 = "#1E0C36", "#2E1556", "#46257F"
CREAM, INK = "#FDF2F6", "#2B1B5A"
PINK, PINK2 = "#E8589B", "#FF8FBF"
GOLD, GOLD2 = "#F2A65A", "#FFC9A0"        # peach/salmon (aksen garis & highlight)
TEAL, VIOLET, SKY, LILAC = "#5ED6C4", "#F06BAA", "#8EA2FF", "#C9B2F5"   # TEAL=tidak batal, VIOLET=batal (pink)
TXT, MUTED = "#F3ECFB", "#BBA9DB"
COLORWAY = [PINK, TEAL, GOLD, SKY, LILAC, PINK2]
SCALE = [[0, "#3A1C6E"], [.5, "#D6479A"], [1, "#FFC9A0"]]

ICONS = {
 "calendar": '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
 "x": '<circle cx="12" cy="12" r="9"/><path d="M15 9l-6 6M9 9l6 6"/>',
 "tag": '<path d="M3 12l9-9h9v9l-9 9z"/><circle cx="16.5" cy="7.5" r="1.2"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "moon": '<path d="M21 12.8A9 9 0 1111.2 3 7 7 0 0021 12.8z"/>',
 "coin": '<circle cx="12" cy="12" r="9"/><path d="M14.5 9a2.5 2 0 00-2.5-1.5c-1.4 0-2.5.8-2.5 2s1 1.7 2.5 2 2.5.8 2.5 2-1.1 2-2.5 2A2.5 2 0 019.5 15M12 6v1.5M12 16.5V18"/>',
 "users": '<path d="M17 21v-2a4 4 0 00-4-4H7a4 4 0 00-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="M21 21v-2a4 4 0 00-3-3.9M16 3.1a4 4 0 010 7.8"/>',
 "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
 "search": '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>',
 "spark": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>',
 "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
}

def hero_art() -> str:
    """Kolase ilustrasi hotel: key fob (piringan), key card, bel resepsionis, stiker."""
    rays = "".join(f'<line x1="0" y1="-20" x2="0" y2="-54" transform="rotate({a})"/>' for a in range(0, 360, 24))
    bars = "".join(f'<rect class="eq" style="animation-delay:{i*.13:.2f}s" x="{i*13}" y="{-h}" width="7" height="{h}" rx="3.5" fill="{c}"/>'
                   for i, (h, c) in enumerate(zip([14, 26, 38, 20, 44, 30, 18, 36, 24, 40, 16, 28], [PINK, PINK, PINK, "#9A6BD8"] * 3)))
    rings = "".join(f'<circle r="{r}" fill="none" stroke="rgba(255,255,255,.07)" stroke-width="1.4"/>' for r in range(72, 168, 9))
    return f'''<svg class="art" viewBox="0 0 680 610" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ilustrasi key card, bel resepsionis, dan piringan hotel">
<defs>
<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#10031F" flood-opacity=".55"/></filter>
<linearGradient id="pk" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F0529A"/><stop offset="1" stop-color="#B8337F"/></linearGradient>
<linearGradient id="cardg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F6EEF9"/><stop offset="1" stop-color="#C9B8D8"/></linearGradient>
<linearGradient id="bell" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E5D8FA"/><stop offset=".55" stop-color="#B89BEA"/><stop offset="1" stop-color="#7B5BC0"/></linearGradient>
<radialGradient id="shine" cx=".3" cy=".25" r=".8"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<path id="arc" d="M-46 0 A46 46 0 1 1 46 0 A46 46 0 1 1 -46 0"/>
</defs>
<circle cx="330" cy="300" r="270" fill="none" stroke="rgba(255,255,255,.07)" stroke-width="1.5"/>
<g filter="url(#sh)"><g transform="translate(430 300) rotate(7)"><rect x="-110" y="-150" width="220" height="300" rx="6" fill="url(#pk)"/><rect x="-92" y="-132" width="184" height="264" rx="4" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="2"/></g></g>
<g transform="translate(300 215)" filter="url(#sh)"><g class="spin"><circle r="172" fill="#15101D"/>{rings}<path d="M0 0 L172 0 A172 172 0 0 0 120 -123 Z" fill="url(#shine)" opacity=".5"/><circle r="64" fill="url(#pk)"/>
<g fill="#fff" font-family="Bricolage Grotesque, Inter, sans-serif" font-weight="800" font-size="10" letter-spacing="2"><text transform="rotate(-90) translate(0 -36)" text-anchor="middle">INNSIGHT</text><text transform="rotate(90) translate(0 -36)" text-anchor="middle" font-size="7.5" font-weight="600">FULL OCCUPANCY</text></g>
<circle r="15" fill="#3A1636"/><circle r="8" fill="#F2A65A"/><circle r="3" fill="#3A1636"/></g></g>
<g transform="translate(486 118) rotate(8)" filter="url(#sh)"><rect x="-108" y="-66" width="216" height="132" fill="#9DB3B5"/><rect x="-108" y="-66" width="216" height="132" fill="url(#shine)"/>
<text x="-84" y="-10" font-family="Instrument Serif, Playfair Display, Georgia, serif" font-style="italic" font-size="38" fill="#22343F">stay it</text>
<text x="-62" y="30" font-family="Instrument Serif, Playfair Display, Georgia, serif" font-style="italic" font-size="38" fill="#22343F">your way.</text>
<text x="-86" y="52" font-family="Inter, sans-serif" font-weight="700" font-size="9.5" letter-spacing="1.6" fill="#3B4A54">NO RULES. JUST RESERVATIONS.</text></g>
<g class="burst" transform="translate(604 205)" stroke="#F2A65A" stroke-width="5" stroke-linecap="round">{rays}</g>
<g transform="translate(300 408) rotate(-9)" filter="url(#sh)"><rect x="-225" y="-118" width="450" height="236" rx="20" fill="url(#cardg)"/>
<rect x="-205" y="-102" width="410" height="62" rx="9" fill="#F7F2FA"/><text x="-190" y="-58" font-family="Bricolage Grotesque, Inter, sans-serif" font-weight="800" font-size="25" fill="#2B1B5A" letter-spacing="-.5">the stay of you.</text>
<text x="170" y="-80" text-anchor="end" font-family="Inter, sans-serif" font-weight="700" font-size="9.5" letter-spacing="1.4" fill="#6B5B7B">ROOM KEY · SIDE A</text><rect x="-205" y="-50" width="410" height="6" fill="#E8589B"/>
<rect x="-188" y="-30" width="376" height="104" rx="52" fill="#2E2236"/><rect x="-188" y="-30" width="376" height="104" rx="52" fill="none" stroke="rgba(255,255,255,.1)"/>
<g transform="translate(-130 22)"><circle r="30" fill="#EDE5F1" stroke="#6B5B7B" stroke-width="3"/><circle r="12" fill="none" stroke="#6B5B7B" stroke-width="3" stroke-dasharray="5 4"/></g>
<g transform="translate(130 22)"><circle r="30" fill="#EDE5F1" stroke="#6B5B7B" stroke-width="3"/><circle r="12" fill="none" stroke="#6B5B7B" stroke-width="3" stroke-dasharray="5 4"/></g>
<g transform="translate(-77 40)">{bars}</g>
<text x="-205" y="98" font-family="Inter, sans-serif" font-weight="700" font-size="10" letter-spacing="1.6" fill="#6B5B7B" transform="translate(12 0)">INNSIGHT RESERVATION</text>
<text x="190" y="82" text-anchor="end" font-family="Inter, sans-serif" font-weight="700" font-size="9.5" letter-spacing="1.4" fill="#6B5B7B">CHECK-IN / REPEAT</text></g>
<g class="floaty" transform="translate(588 455) scale(.86)" filter="url(#sh)"><ellipse cx="0" cy="64" rx="78" ry="14" fill="#5F3FA3"/><path d="M-70 62 C-70 0 -42 -40 0 -40 C42 -40 70 0 70 62 Z" fill="url(#bell)"/><path d="M-70 62 C-70 0 -42 -40 0 -40 C42 -40 70 0 70 62 Z" fill="url(#shine)"/>
<rect x="-12" y="-58" width="24" height="16" rx="6" fill="url(#pk)"/><rect x="-84" y="58" width="168" height="16" rx="8" fill="#8B6CD0"/><path d="M-110 -10 q-12 14 0 28 M-96 -2 q-7 8 0 16 M110 -10 q12 14 0 28 M96 -2 q7 8 0 16" stroke="#FFC9A0" stroke-width="4" fill="none" stroke-linecap="round"/></g>
<g transform="translate(372 566) rotate(-8)"><rect x="-8" y="-6" width="276" height="50" fill="#2A2275"/><rect x="-14" y="-12" width="276" height="50" fill="#3F39A8"/><text x="124" y="19" text-anchor="middle" font-family="Inter, sans-serif" font-weight="800" font-size="14" letter-spacing="2" fill="#fff">A GOOD KIND OF OCCUPANCY</text></g>
<path class="twinkle" d="M54 540 L64 566 L90 576 L64 586 L54 612 L44 586 L18 576 L44 566 Z" fill="#fff" transform="translate(0 -40)"/>
<circle class="floaty" cx="70" cy="120" r="6" fill="#FFC9A0" opacity=".8"/><circle class="floaty" cx="150" cy="470" r="4" fill="#8EA2FF" opacity=".9"/>
</svg>'''

def brand_html():
    return ('<div class="brand"><svg viewBox="0 0 34 34" width="34" height="34"><rect x="2" y="9" width="7" height="22" rx="3.5" fill="#E8589B"/><rect x="13" y="2" width="7" height="29" rx="3.5" fill="#F06BAA"/>'
            '<rect x="24" y="12" width="7" height="19" rx="3.5" fill="#E8589B"/></svg><span>innsight<i>.</i></span></div>')

def inject_css(motion: bool = True):
    still = "" if motion else "*{animation:none!important;transition:none!important;scroll-behavior:auto!important;}"
    css = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700&display=swap');
:root{{--pink:{PINK};--pink2:{PINK2};--peach:{GOLD};--peach2:{GOLD2};--cream:{CREAM};--ink:{INK};--txt:{TXT};--muted:{MUTED};--mint:{TEAL};}}
html,body,[class*="css"],.stApp{{font-family:Inter,'Segoe UI',system-ui,sans-serif;color:var(--txt);}}
.stApp{{background:radial-gradient(1100px 650px at 80% 8%,rgba(155,92,235,.50),transparent 62%),radial-gradient(900px 600px at 0% 100%,rgba(232,88,155,.22),transparent 62%),linear-gradient(160deg,{BG0} 0%,{BG1} 55%,#2A1250 100%);background-attachment:fixed;}}
.stApp::before{{content:"";position:fixed;inset:0;pointer-events:none;background-image:radial-gradient(rgba(255,255,255,.055) 1px,transparent 1.2px);background-size:20px 20px;z-index:0;}}
#MainMenu,footer,[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],[data-testid="stToolbar"],.stDeployButton{{display:none!important;visibility:hidden;}}
header[data-testid="stHeader"]{{background:transparent;height:0;}}
.block-container{{padding:1.4rem 2.2rem 3rem 2.2rem;max-width:1520px;position:relative;z-index:1;}}
h1,h2,h3{{font-family:'Bricolage Grotesque',Inter,sans-serif;letter-spacing:-.02em;}}
/* ---------- navbar pil ---------- */
.st-key-navbar{{position:sticky;top:12px;z-index:1000;background:var(--cream);border-radius:999px;padding:.55rem 1.1rem .55rem 1.6rem;box-shadow:0 14px 40px rgba(10,2,30,.45);margin-bottom:1.6rem;}}
.st-key-navbar [data-testid="stHorizontalBlock"]{{align-items:center;gap:.5rem;}}
.brand{{display:flex;align-items:center;gap:.6rem;}} .brand span{{font-family:'Bricolage Grotesque',Inter,sans-serif;font-weight:800;font-size:1.7rem;letter-spacing:-.05em;color:var(--ink);}} .brand i{{color:var(--pink);font-style:normal;}}
.st-key-navbar [data-testid="stButtonGroup"]{{justify-content:center;}}
.st-key-navbar [data-testid="stButtonGroup"] button{{background:transparent;border:0;color:var(--ink);font-weight:600;font-size:.98rem;border-radius:999px;padding:.45rem 1rem;box-shadow:none;}}
.st-key-navbar [data-testid="stButtonGroup"] button:hover{{background:rgba(232,88,155,.12);color:var(--ink);}}
.st-key-navbar [data-testid="stButtonGroup"] button[aria-checked="true"],.st-key-navbar [data-testid="stButtonGroup"] button[kind$="Active"]{{background:rgba(232,88,155,.16);color:#A21F63;box-shadow:inset 0 -3px 0 var(--pink);}}
.st-key-navbar [data-testid="stButtonGroup"] button p{{color:inherit;}}
.st-key-motion{{display:flex;justify-content:flex-end;}}
.st-key-motion label{{background:#3B2F94;border-radius:999px;padding:.55rem 1.1rem;gap:.5rem;box-shadow:0 8px 20px rgba(59,47,148,.4);}}
.st-key-motion label p{{color:#fff!important;font-weight:700;margin:0;font-size:.98rem;}}
/* ---------- hero ---------- */
.eyebrow{{display:flex;align-items:center;gap:.9rem;color:#F5E9FF;font-size:.82rem;letter-spacing:.32em;font-weight:600;text-transform:uppercase;}} .eyebrow::before{{content:"";width:38px;height:1px;background:#F5E9FF;opacity:.7;}}
.h1big{{font-family:'Bricolage Grotesque',Inter,sans-serif;font-weight:800;color:#FFF3F8;letter-spacing:-.055em;line-height:.9;font-size:clamp(3.2rem,6.2vw,6.2rem);margin:.6rem 0 0 0;text-shadow:0 4px 30px rgba(0,0,0,.25);}}
.h1big.sm{{font-size:clamp(2.6rem,5vw,4.6rem);}}
.h1big em,.accent{{font-family:'Instrument Serif','Playfair Display',Georgia,serif;font-style:italic;font-weight:400;letter-spacing:-.03em;font-size:1.18em;background:linear-gradient(180deg,#F06BAA,#D63F8C);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 3px 0 rgba(20,4,40,.35));padding-right:.08em;}}
.ul{{display:block;width:min(560px,92%);height:22px;margin:-.1rem 0 1.2rem .5rem;}}
.lead{{color:#EADCF8;font-size:1.12rem;line-height:1.7;max-width:520px;margin:.6rem 0 1.3rem 0;}}
.tag{{color:var(--muted);font-size:.78rem;letter-spacing:.2em;font-weight:600;text-transform:uppercase;margin-top:.9rem;}}
.st-key-cta1 button{{background:linear-gradient(180deg,#EE5FA2,#C73984);color:#fff;border:0;border-radius:999px;padding:.85rem 2.1rem;font-weight:700;font-size:1.08rem;box-shadow:0 12px 28px rgba(200,57,132,.45),inset 0 1px 0 rgba(255,255,255,.35);transition:transform .2s;}}
.st-key-cta1 button:hover{{transform:translateY(-2px);color:#fff;}} .st-key-cta1 button p{{color:#fff;font-weight:700;}}
.st-key-cta2 button{{background:transparent;border:0;color:#fff;font-weight:500;box-shadow:none;}} .st-key-cta2 button p{{color:#fff;display:flex;align-items:center;gap:.8rem;}}
.st-key-cta2 button p::before{{content:"";width:46px;height:46px;flex:0 0 46px;border-radius:50%;border:1.5px solid rgba(255,255,255,.55);box-sizing:border-box;background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path d='M9 6.5v11l9-5.5z' fill='white'/></svg>") center/22px no-repeat;}}
.art{{width:100%;height:auto;display:block;}} .art .spin{{animation:spin 26s linear infinite;transform-box:fill-box;transform-origin:center;}} .art .burst{{animation:spin 30s linear infinite reverse;transform-box:fill-box;transform-origin:center;}}
.art .floaty{{animation:float 5s ease-in-out infinite;}} .art .twinkle{{animation:tw 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center;}}
.art .eq{{animation:eq 1.3s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom;}}
@keyframes spin{{to{{transform:rotate(360deg);}}}} @keyframes float{{50%{{transform:translateY(-10px);}}}} @keyframes tw{{50%{{transform:scale(.7) rotate(20deg);opacity:.7;}}}} @keyframes eq{{50%{{transform:scaleY(.45);}}}}
.feat{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:1rem;margin:1.2rem 0 2rem 0;}}
.feat div{{padding:1.25rem 1.3rem;border-radius:24px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);backdrop-filter:blur(8px);transition:transform .25s,background .25s;}}
.feat div:hover{{transform:translateY(-4px) rotate(-.6deg);background:rgba(255,255,255,.11);}} .feat b{{display:block;font-family:'Bricolage Grotesque',sans-serif;font-size:1.25rem;color:#fff;margin:.5rem 0 .25rem;}} .feat span{{color:#D9C8F2;font-size:.92rem;line-height:1.5;}}
.feat svg{{width:30px;height:30px;stroke:var(--peach2);fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;}}
/* ---------- KPI ---------- */
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.9rem;margin:.2rem 0 1.3rem 0;}}
.kpi{{position:relative;padding:1.05rem 1.15rem;border-radius:24px;background:var(--cream);color:var(--ink);box-shadow:0 14px 30px rgba(10,2,30,.35);transition:transform .25s;animation:rise .6s ease both;}}
.kpi:hover{{transform:translateY(-4px) rotate(-.8deg);}}
.kpi:nth-child(2){{background:linear-gradient(160deg,#F0529A,#B8337F);color:#fff;}} .kpi:nth-child(4){{background:#CDB8F5;}} .kpi:nth-child(6){{background:linear-gradient(160deg,#4B40C8,#2F2796);color:#fff;}} .kpi:nth-child(3){{background:#FFE3D0;}} .kpi:nth-child(5){{background:#D3F2EC;}}
.kpi .ic{{position:absolute;right:.8rem;top:.8rem;width:34px;height:34px;border-radius:50%;display:grid;place-items:center;background:rgba(43,27,90,.10);}}
.kpi:nth-child(2) .ic,.kpi:nth-child(6) .ic{{background:rgba(255,255,255,.22);}}
.kpi .ic svg{{width:18px;height:18px;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;}}
.kpi .lb{{font-size:.68rem;text-transform:uppercase;letter-spacing:.08em;font-weight:700;opacity:.7;padding-right:2.3rem;min-height:2.1em;}}
.kpi .vl{{font-family:'Bricolage Grotesque',Inter,sans-serif;font-size:2rem;font-weight:800;letter-spacing:-.04em;margin:.15rem 0;font-variant-numeric:tabular-nums;}}
.kpi .sb{{font-size:.78rem;opacity:.8;}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px);}}to{{opacity:1;transform:none;}}}}
/* ---------- kartu & komponen ---------- */
[class*="st-key-card"]{{background:rgba(255,255,255,.065);border:1px solid rgba(255,255,255,.15);border-radius:26px;padding:1.1rem 1.25rem;box-shadow:0 18px 40px rgba(10,2,30,.28);backdrop-filter:blur(10px);margin-bottom:1rem;}}
.sec{{display:flex;align-items:baseline;gap:.8rem;margin:.3rem 0 .6rem 0;}} .sec h3{{margin:0;font-size:1.3rem;color:#fff;}} .sec span{{color:var(--muted);font-size:.84rem;}}
.insight{{display:flex;gap:.75rem;padding:.7rem .9rem;border-radius:16px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);margin-bottom:.55rem;font-size:.93rem;}} .insight i{{flex:0 0 8px;border-radius:4px;background:linear-gradient(var(--pink),var(--peach));}}
.risk{{display:inline-block;padding:.3rem .95rem;border-radius:999px;font-weight:800;letter-spacing:.08em;font-size:.82rem;}}
.risk.low{{background:rgba(94,214,196,.16);color:#7CE8D8;border:1px solid #5ED6C4;}} .risk.mid{{background:rgba(242,166,90,.16);color:#FFC9A0;border:1px solid #F2A65A;}} .risk.high{{background:rgba(240,107,170,.2);color:#FFB3D4;border:1px solid #F06BAA;}}
.note{{font-size:.82rem;color:var(--muted);}}
.pill{{display:inline-block;padding:.32rem .85rem;border-radius:999px;background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.18);font-size:.8rem;color:#F3E6FF;margin-right:.4rem;}}
.stTabs [data-baseweb="tab-list"]{{gap:.35rem;border-bottom:1px solid rgba(255,255,255,.14);}} .stTabs [data-baseweb="tab"]{{border-radius:999px 999px 0 0;padding:.5rem 1.1rem;color:var(--muted);}} .stTabs [aria-selected="true"]{{color:#fff!important;background:rgba(232,88,155,.18);}} .stTabs [data-baseweb="tab-highlight"]{{background:var(--pink);}}
.stButton>button[kind="primary"],.stDownloadButton>button[kind="primary"]{{background:linear-gradient(180deg,#EE5FA2,#C73984);color:#fff;border:0;font-weight:700;border-radius:999px;box-shadow:0 8px 20px rgba(200,57,132,.4);}}
.stButton>button,.stDownloadButton>button{{border-radius:999px;border:1px solid rgba(255,255,255,.28);}}
[data-testid="stDataFrame"]{{border-radius:16px;overflow:hidden;border:1px solid rgba(255,255,255,.14);}}
@media (max-width:900px){{.block-container{{padding:1rem;}}.st-key-navbar{{border-radius:28px;}}.h1big{{font-size:3.2rem;}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important;}}}}
{still}
</style>"""
    st.markdown(css, unsafe_allow_html=True)

def _accent(t):
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)

UNDERLINE = '<svg class="ul" viewBox="0 0 560 22" preserveAspectRatio="none"><path d="M4 14 C140 2 360 2 556 10" fill="none" stroke="#F2805F" stroke-width="3.5" stroke-linecap="round"/></svg>'

def page_head(title, sub="", chips=(), eyebrow="INN Insight · Hotel booking intelligence"):
    ch = "".join(f'<span class="pill">{c}</span>' for c in chips)
    st.markdown(f'<div style="margin:.2rem 0 1.2rem 0"><div class="eyebrow">{eyebrow}</div><div class="h1big sm">{_accent(title)}</div>{UNDERLINE}'
                f'<div class="lead" style="margin-top:0">{sub}</div><div>{ch}</div></div>', unsafe_allow_html=True)

hero = lambda title, sub, chips=(), tall=False, eyebrow="INN Insight · Hotel booking intelligence": page_head(title, sub, chips, eyebrow)

def kpi(label, value, sub="", icon="calendar", tone=""):
    return (f'<div class="kpi"><div class="ic"><svg viewBox="0 0 24 24">{ICONS[icon]}</svg></div><div class="lb">{label}</div>'
            f'<div class="vl">{value}</div><div class="sb">{sub}</div></div>')

def kpi_row(items):
    st.markdown('<div class="kpis">' + "".join(items) + "</div>", unsafe_allow_html=True)

def features(items):
    st.markdown('<div class="feat">' + "".join(f'<div><svg viewBox="0 0 24 24">{ICONS[i]}</svg><b>{t}</b><span>{s}</span></div>' for i, t, s in items) + "</div>", unsafe_allow_html=True)

def section(title, sub=""):
    st.markdown(f'<div class="sec"><h3>{title}</h3><span>{sub}</span></div>', unsafe_allow_html=True)

def style_fig(fig, h=360):
    fig.update_layout(height=h, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color=TXT, size=12), margin=dict(l=8, r=8, t=46, b=8),
        colorway=COLORWAY, legend=dict(orientation="h", y=-0.2, bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=BG1, font_color="#fff", bordercolor=PINK),
        title=dict(font=dict(family="Bricolage Grotesque, Inter, sans-serif", size=17, color="#fff"), x=0.01))
    fig.update_xaxes(gridcolor="rgba(255,255,255,.09)", zeroline=False, linecolor="rgba(255,255,255,.2)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,.09)", zeroline=False)
    return fig
