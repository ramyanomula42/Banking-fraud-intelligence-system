import hashlib
import hmac
import html as _html
import json
import secrets
import time
import zlib
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="FraudNexa", page_icon="🛡️", layout="wide")
ss = st.session_state
ss.setdefault("dark", False)
ss.setdefault("beginner", True)
ss.setdefault("decisions", {})
ss.setdefault("coach", {})
ss.setdefault("lang", "English")
ss.setdefault("user", "admin")
DARK = ss.dark

# ------------------------------------------------------------------ language support
TAGLINE = "Detect. Connect. Protect."
LANGS = {"English": "en", "हिन्दी": "hi", "తెలుగు": "te", "தமிழ்": "ta"}
_KEYS = ["Home", "Monitor", "Protect", "Customers", "Investigate", "AI & Analytics", "Reports", "Account",
         "Command Centre", "Live Alerts", "All Transactions", "Fraud Map", "Customer Risk Ranking",
         "Customer Behaviour", "AI Assistant", "Case Management", "Connections", "Devices & IPs",
         "Model Performance", "Risk Trends", "What-If Simulator", "Reports & Export", "Fraud Forecast",
         "Scam Call Guard", "My Security", "Dark mode", "Show help tips", "Log out", "Language", "Username",
         "Password", "Sign in", "Fingerprint", "Hello, Fraud Investigator! 👋",
         "A simple view of what is happening and what needs you", "Fraud Weather Forecast",
         "Which regions and fraud types may spike tomorrow", "Coached Scam Detection",
         "Spot customers who are being guided by a scammer on a call", "Pause transfer & call back",
         "Customer may be under pressure", "Protect your account with fingerprint sign-in",
         "Tomorrow's fraud weather", "Release transfer", "Escalate"]
_TR = {
    "hi": ["होम", "निगरानी", "सुरक्षा", "ग्राहक", "जांच", "AI और विश्लेषण", "रिपोर्ट", "खाता",
           "कमांड सेंटर", "लाइव अलर्ट", "सभी लेन-देन", "फ्रॉड नक्शा", "ग्राहक जोखिम रैंकिंग", "ग्राहक व्यवहार",
           "AI सहायक", "केस प्रबंधन", "कनेक्शन", "डिवाइस और IP", "मॉडल प्रदर्शन", "जोखिम रुझान",
           "व्हाट-इफ़ सिम्युलेटर", "रिपोर्ट और एक्सपोर्ट", "फ्रॉड पूर्वानुमान", "स्कैम कॉल गार्ड", "मेरी सुरक्षा",
           "डार्क मोड", "मदद के सुझाव दिखाएँ", "लॉग आउट", "भाषा", "उपयोगकर्ता नाम", "पासवर्ड", "साइन इन",
           "फ़िंगरप्रिंट", "नमस्ते, फ्रॉड इन्वेस्टिगेटर! 👋", "क्या हो रहा है और किस पर ध्यान चाहिए — एक सरल नज़र",
           "फ्रॉड मौसम पूर्वानुमान", "कल किन क्षेत्रों और फ्रॉड प्रकारों में उछाल आ सकता है", "कोचिंग स्कैम की पहचान",
           "उन ग्राहकों को पहचानें जिन्हें कॉल पर ठग निर्देश दे रहा है", "ट्रांसफर रोकें और कॉल-बैक करें",
           "ग्राहक दबाव में हो सकता है", "फ़िंगरप्रिंट साइन-इन से अपना खाता सुरक्षित करें",
           "कल का फ्रॉड मौसम", "ट्रांसफर जारी करें", "आगे भेजें"],
    "te": ["హోమ్", "పర్యవేక్షణ", "రక్షణ", "కస్టమర్లు", "దర్యాప్తు", "AI & విశ్లేషణ", "నివేదికలు", "ఖాతా",
           "కమాండ్ సెంటర్", "లైవ్ అలర్ట్‌లు", "అన్ని లావాదేవీలు", "మోసం మ్యాప్", "కస్టమర్ రిస్క్ ర్యాంకింగ్",
           "కస్టమర్ ప్రవర్తన", "AI సహాయకుడు", "కేస్ నిర్వహణ", "కనెక్షన్లు", "పరికరాలు & IPలు", "మోడల్ పనితీరు",
           "రిస్క్ ట్రెండ్లు", "వాట్-ఇఫ్ సిమ్యులేటర్", "నివేదికలు & ఎగుమతి", "మోసం సూచన", "స్కామ్ కాల్ గార్డ్",
           "నా భద్రత", "డార్క్ మోడ్", "సహాయ చిట్కాలు చూపు", "లాగ్ అవుట్", "భాష", "వినియోగదారు పేరు",
           "పాస్‌వర్డ్", "సైన్ ఇన్", "వేలిముద్ర", "నమస్కారం, ఫ్రాడ్ ఇన్వెస్టిగేటర్! 👋",
           "ఏం జరుగుతోంది, మీ దృష్టి ఎక్కడ అవసరం — సులభంగా", "మోసం వాతావరణ సూచన",
           "రేపు ఏ ప్రాంతాల్లో, ఏ రకాల మోసాలు పెరగవచ్చు", "శిక్షణతో జరిగే స్కామ్ గుర్తింపు",
           "ఫోన్ కాల్‌లో మోసగాడు నడిపిస్తున్న కస్టమర్లను గుర్తించండి", "బదిలీ ఆపి తిరిగి కాల్ చేయండి",
           "కస్టమర్ ఒత్తిడిలో ఉండవచ్చు", "వేలిముద్ర సైన్-ఇన్‌తో మీ ఖాతాను రక్షించుకోండి",
           "రేపటి మోసం వాతావరణం", "బదిలీని విడుదల చేయండి", "పైకి పంపండి"],
    "ta": ["முகப்பு", "கண்காணிப்பு", "பாதுகாப்பு", "வாடிக்கையாளர்கள்", "விசாரணை", "AI & பகுப்பாய்வு",
           "அறிக்கைகள்", "கணக்கு", "கட்டுப்பாட்டு மையம்", "நேரலை எச்சரிக்கைகள்", "அனைத்து பரிவர்த்தனைகள்",
           "மோசடி வரைபடம்", "வாடிக்கையாளர் அபாய தரவரிசை", "வாடிக்கையாளர் நடத்தை", "AI உதவியாளர்",
           "வழக்கு மேலாண்மை", "இணைப்புகள்", "சாதனங்கள் & IPகள்", "மாடல் செயல்திறன்", "அபாய போக்குகள்",
           "வாட்-இஃப் சிமுலேட்டர்", "அறிக்கைகள் & ஏற்றுமதி", "மோசடி முன்னறிவிப்பு", "ஸ்கேம் அழைப்பு காவலர்",
           "எனது பாதுகாப்பு", "இருண்ட பயன்முறை", "உதவி குறிப்புகளைக் காட்டு", "வெளியேறு", "மொழி", "பயனர் பெயர்",
           "கடவுச்சொல்", "உள்நுழை", "கைரேகை", "வணக்கம், மோசடி விசாரணையாளரே! 👋",
           "என்ன நடக்கிறது, எதற்கு கவனம் தேவை — எளிய பார்வை", "மோசடி வானிலை முன்னறிவிப்பு",
           "நாளை எந்தப் பகுதிகளில், எந்த வகை மோசடிகள் அதிகரிக்கலாம்", "வழிநடத்தப்படும் ஸ்கேம் கண்டறிதல்",
           "அழைப்பில் மோசடிக்காரர் வழிநடத்தும் வாடிக்கையாளர்களைக் கண்டறியவும்",
           "பரிமாற்றத்தை நிறுத்தி திரும்ப அழைக்கவும்", "வாடிக்கையாளர் அழுத்தத்தில் இருக்கலாம்",
           "கைரேகை உள்நுழைவு மூலம் உங்கள் கணக்கைப் பாதுகாக்கவும்", "நாளைய மோசடி வானிலை",
           "பரிமாற்றத்தை விடுவிக்கவும்", "மேலே அனுப்பவும்"],
}
TR = {k: dict(zip(_KEYS, v)) for k, v in _TR.items()}
for _k, _v in _TR.items():
    assert len(_v) == len(_KEYS), _k


def t(text):
    """Translate a UI label into the chosen language (falls back to English)."""
    return TR.get(LANGS.get(ss.get("lang", "English"), "en"), {}).get(text, text)


PURPLE, RED, GREEN, AMBER, BLUE = "#6C4DFF", "#F04864", "#17B26A", "#F5A524", "#3B82F6"
LIGHT_P = dict(bg1="#F5F7FF", bg2="#FFFFFF", card="#FFFFFF", card2="#F3F4FF", line="#E3E6FA", ink="#1F2352",
               mute="#6B7199", side="#FFFFFF", inp="#F3F4FF")
DARK_P = dict(bg1="#0A0E2B", bg2="#0F1545", card="#151C4A", card2="#1D2662", line="#2C3586", ink="#E8EAFF",
              mute="#A3ABDD", side="#080B24", inp="#1D2662")
P = DARK_P if DARK else LIGHT_P
INK = P["ink"]

CSS = """
.stApp {background: linear-gradient(160deg,var(--bg1),var(--bg2));}
.stApp, .stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stMarkdownContainer"] {color: var(--ink);}
[data-testid="stCaptionContainer"], .stApp small {color: var(--mute) !important;}
.block-container {padding-top:1.3rem; max-width:1500px;}
header[data-testid="stHeader"] {background: transparent;} #MainMenu, footer {visibility:hidden;}
[data-testid="stSidebar"] {background: var(--side); border-right:1px solid var(--line);}
[data-testid="stSidebarNav"]::before {content:"🛡️  FraudNexa"; display:block; font-weight:800; font-size:1.3rem;
  padding:6px 16px 0; color: var(--ink);}
[data-testid="stSidebarNavItems"]::before {content:"Detect. Connect. Protect."; display:block; font-size:.78rem;
  font-weight:600; letter-spacing:.08em; color:#6C4DFF; padding:0 8px 12px;}
[data-testid="stNavSectionHeader"] {color: var(--mute) !important; font-weight:700; font-size:.7rem;
  letter-spacing:.07em; text-transform:uppercase;}
[data-testid="stSidebarNavLink"] {border-radius:12px; margin-bottom:2px;}
[data-testid="stSidebarNavLink"]:hover {background: var(--card2);}
[data-testid="stSidebarNavLink"][aria-current="page"] {background: linear-gradient(90deg,#6C4DFF,#8B6BFF);}
[data-testid="stSidebarNavLink"][aria-current="page"] * {color:#fff !important; font-weight:600;}
[data-testid="stVerticalBlockBorderWrapper"] {background: var(--card); border-radius:18px;
  border:1px solid var(--line) !important; box-shadow:0 6px 22px rgba(60,50,160,.10);}
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div, [data-baseweb="textarea"],
textarea, input {background: var(--inp) !important; color: var(--ink) !important;
  -webkit-text-fill-color: var(--ink) !important; border-color: var(--line) !important;}
[data-baseweb="popover"] *, [role="listbox"] {background-color: var(--card); color: var(--ink);}
[role="option"]:hover {background-color: var(--card2) !important;}
.stButton > button, .stFormSubmitButton > button {background: var(--card); color: var(--ink);
  border:1px solid var(--line); border-radius:12px;}
.stButton > button:hover {border-color:#6C4DFF; color:#6C4DFF;}
.stButton > button p, .stFormSubmitButton > button p {color: inherit;}
button[kind="primary"], button[kind="primaryFormSubmit"] {background:#6C4DFF !important; border:none !important;}
button[kind="primary"] p, button[kind="primaryFormSubmit"] p {color:#fff !important;}
[data-testid="stChatMessage"] {background: var(--card2); border-radius:14px;}
[data-testid="stChatInput"], [data-testid="stChatInput"] > div {background: var(--inp) !important;}
[data-baseweb="tab"] p {color: var(--ink);}
.ctitle {font-weight:700; font-size:1.02rem; margin-bottom:4px;}
.tag {background:#17B26A22; color:#17B26A; font-size:.7rem; padding:2px 8px; border-radius:99px; margin-left:8px;}
.hello {font-size:1.9rem; font-weight:800;} .sub {color: var(--mute); margin-bottom:6px;}
.live {text-align:right; color: var(--mute); font-size:.85rem; padding-top:12px;}
.dot {display:inline-block; width:9px; height:9px; background:#17B26A; border-radius:50%; margin-right:6px;}
.kpi {border-radius:18px; padding:16px 18px; border:1px solid var(--line); margin-bottom:10px;}
.kt {font-size:.9rem; color: var(--mute); font-weight:600;} .kv {font-size:2rem; font-weight:800;}
.kn {font-size:.8rem; color: var(--mute);}
.callout {border-radius:12px; padding:10px 14px; margin:6px 0 12px; border-left:4px solid; font-size:.93rem;}
.c-tip {background:#6C4DFF1C; border-color:#6C4DFF;} .c-warn {background:#F5A52424; border-color:#F5A524;}
.c-ok {background:#17B26A22; border-color:#17B26A;} .c-bad {background:#F0486422; border-color:#F04864;}
.pill, .rk {padding:2px 11px; border-radius:99px; font-size:.75rem; font-weight:700; color:#fff; white-space:nowrap;}
.high {background:#F04864;} .med {background:#F5A524;} .low {background:#17B26A;} .mute {background:#8A90B8;}
.tw {overflow:auto; border-radius:12px;}
.tbl {width:100%; border-collapse:collapse; font-size:.87rem;}
.tbl th {text-align:left; color: var(--mute); font-weight:600; padding:8px; border-bottom:1px solid var(--line);
  position:sticky; top:0; background: var(--card);}
.tbl td {padding:8px; border-bottom:1px solid var(--line); color: var(--ink);}
.tile {background: var(--card2); border-radius:14px; padding:12px; border:1px solid var(--line); flex:1;}
.tile small {color: var(--mute);} .tile b {display:block; font-size:1.05rem; margin-top:2px;}
.loop {display:flex; align-items:center; justify-content:space-between; gap:6px; margin:10px 0;}
.node {text-align:center; font-size:.8rem; font-weight:600; width:90px;}
.node div {width:58px; height:58px; border-radius:50%; margin:0 auto 6px; display:flex; align-items:center;
  justify-content:center; font-size:1.5rem; background: var(--card2); border:2px solid #6C4DFF;}
.arrow {color:#6C4DFF; font-size:1.4rem;}
.brand {text-align:center;} .brand .name {font-size:1.9rem; font-weight:800; letter-spacing:-.01em;}
.brand .tag2 {font-weight:700; letter-spacing:.14em; color:#6C4DFF; font-size:.85rem; margin-top:2px;}
.fp {width:104px; height:104px; border-radius:50%; margin:10px auto; display:flex; align-items:center; justify-content:center;
  font-size:3rem; background: var(--card2); border:3px solid #6C4DFF; animation:pulse 2s infinite;}
.fp.ok {border-color:#17B26A; animation:none;} .fp.off {border-color: var(--line); animation:none; opacity:.7;}
@keyframes pulse {0% {box-shadow:0 0 0 0 #6C4DFF66;} 70% {box-shadow:0 0 0 22px #6C4DFF00;} 100% {box-shadow:0 0 0 0 #6C4DFF00;}}
.wx {text-align:center; padding:12px 8px;} .wx .ic {font-size:2.2rem;} .wx .rg {font-weight:700;}
.wx .pc {font-size:1.5rem; font-weight:800;}
.sig {display:flex; gap:10px; align-items:flex-start; padding:7px 0; border-bottom:1px solid var(--line); font-size:.92rem;}
"""
st.markdown("<style>:root{" + ";".join(f"--{k}:{v}" for k, v in P.items()) + "}" + CSS + "</style>",
            unsafe_allow_html=True)


# ------------------------------------------------------------------ data
def score(amount, new_device, intl, night, velocity):
    """One risk formula shared by the data, the simulator and the explanations."""
    return np.clip(10 + 25 * new_device + 20 * intl + 12 * night + np.minimum(amount / 600, 25) + velocity * 3, 0, 100)


@st.cache_data
def load_transactions() -> pd.DataFrame:
    """REPLACE with your real loader (CSV / database / model output).
    Needed columns: time, customer, amount, country, lat, lon, device, ip, new_device, intl, night,
    velocity, risk (0-100)."""
    rng = np.random.default_rng(7)
    n = 300
    places = {"India": (21, 78), "Germany": (51, 10), "USA": (38, -97), "Brazil": (-10, -52), "UK": (54, -2),
              "Nigeria": (9, 8), "Australia": (-25, 134), "Russia": (61, 90)}
    c = rng.choice(list(places), n, p=[.4, .1, .12, .08, .08, .08, .07, .07])
    d = pd.DataFrame({
        "time": pd.date_range(end="2026-12-18 21:00", periods=n, freq="7min"),
        "customer": [f"CUST-{x}" for x in rng.integers(10400, 10460, n)],
        "amount": np.round(rng.lognormal(6.2, 1.2, n), 2), "country": c,
        "lat": [places[x][0] + rng.normal(0, 3) for x in c], "lon": [places[x][1] + rng.normal(0, 3) for x in c],
        "device": rng.choice(["iPhone", "Android", "Windows PC", "Mac", "Unknown"], n),
        "ip": [f"10.{rng.integers(0, 6)}.{rng.integers(0, 20)}.{rng.integers(1, 30)}" for _ in range(n)],
        "new_device": rng.random(n) < .25, "velocity": rng.integers(1, 10, n)})
    d["intl"] = d.country != "India"
    d["night"] = d.time.dt.hour < 5
    d["risk"] = np.clip(score(d.amount, d.new_device, d.intl, d.night, d.velocity) + rng.normal(0, 4, n), 0, 100).round(0)
    return d


def prepare(d):
    d = d.copy()
    d["status"] = np.where(d.risk >= 80, "Blocked", np.where(d.risk >= 50, "Needs review", "Approved"))
    d["band"] = np.where(d.risk >= 80, "High Risk", np.where(d.risk >= 50, "Suspicious", "Normal"))

    def why(r):
        w = [t for t, f in [("New device", r.new_device), ("Overseas payment", r.intl), ("Late-night activity", r.night),
                            ("Large amount", r.amount > 3000), ("Many payments in a short time", r.velocity >= 7)] if f]
        return " + ".join(w) if w else "Normal behaviour"
    d["reason"] = d.apply(why, axis=1)
    return d


df = prepare(load_transactions())


# ------------------------------------------------------------------ helpers
def card(title, tag=None):
    box = st.container(border=True)
    t = f'<span class="tag">{tag}</span>' if tag else ""
    box.markdown(f'<div class="ctitle">{title}{t}</div>', unsafe_allow_html=True)
    return box


def callout(text, kind="tip"):
    st.markdown(f'<div class="callout c-{kind}">{text}</div>', unsafe_allow_html=True)


def hint(text):
    if ss.get("beginner", True):
        callout("💡 " + text, "tip")


def header(title, sub, tip=None):
    st.markdown(f'<div class="hello" style="font-size:1.6rem">{t(title)}</div><div class="sub">{t(sub)}</div>',
                unsafe_allow_html=True)
    if tip:
        hint(tip)


def band(s):
    return ("High risk", "high") if s >= 80 else ("Medium risk", "med") if s >= 50 else ("Low risk", "low")


def style(fig, h=300):
    fig.update_layout(template="plotly_dark" if DARK else "plotly_white", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", height=h, margin=dict(l=8, r=8, t=24, b=8), font=dict(color=INK))
    return fig


def spark(vals, color):
    v = np.array(vals, float)
    pts = " ".join(f"{i * 100 / (len(v) - 1):.1f},{28 - (x - v.min()) / (v.max() - v.min() + 1e-9) * 24:.1f}"
                   for i, x in enumerate(v))
    return (f'<svg viewBox="0 0 100 30" width="100%" height="36" preserveAspectRatio="none">'
            f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/></svg>')


def kpi(title, icon, value, note, vals, color, good_when_up=True, delta=None):
    pct = delta if delta is not None else (vals[-1] - vals[-2]) / max(abs(vals[-2]), 1e-9) * 100
    ok = (pct >= 0) == good_when_up
    st.markdown(f'<div class="kpi" style="background:linear-gradient({color}22,{color}22),var(--card)">'
                f'<div class="kt">{icon} {title}</div><div class="kv">{value}</div><div class="kn">{note}</div>'
                f'<div style="color:{GREEN if ok else RED};font-size:.8rem;font-weight:700">'
                f'{"▲" if pct >= 0 else "▼"} {abs(pct):.1f}% vs earlier</div>{spark(vals, color)}</div>',
                unsafe_allow_html=True)


PILL = {"Paused": "high", "Released": "low", "Blocked": "high", "Needs review": "med", "Escalated": "med", "Approved": "low", "Open": "mute"}


def html_table(d, cols, n=10, h=380):
    head = "".join(f"<th>{lbl}</th>" for _, lbl in cols)
    body = ""
    for _, r in d.head(n).iterrows():
        tds = ""
        for k, _ in cols:
            v = r[k]
            if k == "time": s = f"{v:%d %b, %H:%M}"
            elif k in ("amount", "total"): s = f"${v:,.0f}"
            elif k in ("risk", "avg_risk", "max_risk"): s = f'<span class="rk {band(v)[1]}">{v:.0f}</span>'
            elif k in ("status", "decision"): s = f'<span class="pill {PILL.get(v, "mute")}">{v}</span>'
            elif isinstance(v, (float, np.floating)): s = f"{v:,.1f}"
            else: s = _html.escape(str(v))
            tds += f"<td>{s}</td>"
        body += f"<tr>{tds}</tr>"
    st.markdown(f'<div class="tw" style="max-height:{h}px"><table class="tbl"><tr>{head}</tr>{body}</table></div>',
                unsafe_allow_html=True)


TXN_COLS = [("time", "When"), ("customer", "Customer"), ("amount", "Amount"), ("country", "Country"),
            ("risk", "Risk (0-100)"), ("reason", "Why flagged"), ("status", "Result")]


def gauge(s, h=220, title="Risk level (0 = safe, 100 = danger)"):
    col = GREEN if s < 50 else AMBER if s < 80 else RED
    fig = go.Figure(go.Indicator(mode="gauge+number", value=s, title={"text": title},
                                 gauge={"axis": {"range": [0, 100]}, "bar": {"color": col},
                                        "steps": [{"range": [0, 50], "color": "rgba(23,178,106,.22)"},
                                                  {"range": [50, 80], "color": "rgba(245,165,36,.25)"},
                                                  {"range": [80, 100], "color": "rgba(240,72,100,.25)"}]}))
    return style(fig, h)


def world_map(d, h=340):
    fig = px.scatter_geo(d, lat="lat", lon="lon", color="band", size="risk", hover_name="country",
                         hover_data={"risk": True, "amount": ":,.0f", "lat": False, "lon": False, "band": False},
                         color_discrete_map={"Normal": BLUE, "Suspicious": AMBER, "High Risk": RED},
                         category_orders={"band": ["Normal", "Suspicious", "High Risk"]})
    fig.update_geos(bgcolor="rgba(0,0,0,0)", landcolor="#2A3380" if DARK else "#E4E8FF",
                    oceancolor="#0F1545" if DARK else "#F5F7FF", showcountries=True,
                    countrycolor="#0A0E2B" if DARK else "#ffffff", showframe=False, projection_type="natural earth")
    fig.update_layout(legend=dict(orientation="h", y=-0.05, title=""))
    return style(fig, h)


def network(n=8, h=300):
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x, y = np.cos(ang), np.sin(ang)
    kinds = {"Related account": BLUE, "Shared device": PURPLE, "Same IP address": GREEN, "Suspicious entity": RED}
    fig = go.Figure()
    for xi, yi in zip(x, y):
        fig.add_trace(go.Scatter(x=[0, xi], y=[0, yi], mode="lines", line=dict(color="#5560B0" if DARK else "#C9CEF5", width=2),
                                 hoverinfo="skip", showlegend=False))
    for i, (k, c) in enumerate(kinds.items()):
        idx = list(range(i, n, 4))
        fig.add_trace(go.Scatter(x=x[idx], y=y[idx], mode="markers", name=k, marker=dict(size=18, color=c)))
    fig.add_trace(go.Scatter(x=[0], y=[0], mode="markers", name="Fraud hub", marker=dict(size=38, color=RED)))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return style(fig, h)


def top_customer():
    cid = df.groupby("customer").risk.mean().idxmax()
    d = df[df.customer == cid].sort_values("time")
    return cid, d.sort_values("risk", ascending=False).iloc[0], d


def answer(q):
    q = q.lower()
    cid, r, _ = top_customer()
    if "related" in q:
        n = df[(df.device == r.device) & (df.country == r.country)].customer.nunique()
        return f"{n} accounts use the same kind of device from the same country as {cid}. See 'Connections' for the map of links."
    if "action" in q or "do" in q.split():
        return ("What to do: 1) hold or block the payment, 2) call the customer to confirm it was them, "
                "3) record your decision in 'Case Management' so the system learns.")
    return (f"{cid} was flagged (risk {r.risk:.0f} out of 100) because of: {r.reason}. "
            f"The payment was ${r.amount:,.0f} from {r.country}.")


def assistant(key):
    k = f"chat_{key}"
    ss.setdefault(k, [("assistant", "Hi! 👋 Tap a question below or type your own.")])
    for i, ch in enumerate(["Why is this transaction risky?", "Show me related accounts", "Explain this alert",
                            "What actions can I take?"]):
        if st.button(ch, key=f"{key}c{i}", width="stretch"):
            ss[k] += [("user", ch), ("assistant", answer(ch))]
    with st.container(height=230, border=False):
        for role, msg in ss[k][-6:]:
            st.chat_message(role).write(msg)
    q = st.chat_input("Type your question...", key=f"{key}_in")
    if q:
        ss[k] += [("user", q), ("assistant", answer(q))]
        st.rerun()


def studio(key):
    a = df[df.risk >= 50].sort_values("risk", ascending=False).head(10).reset_index()
    labels = [f"{r.customer} · ${r.amount:,.0f} · risk {r.risk:.0f}" for r in a.itertuples()]
    sel = st.selectbox("Choose a case to review", labels, key=f"{key}_sel")
    r = a.iloc[labels.index(sel)]
    txt, cls = band(r.risk)
    st.markdown(f'**${r.amount:,.0f}** to/from {r.country} &nbsp;<span class="pill {cls}">{txt}</span>', unsafe_allow_html=True)
    st.caption(f"Why it was flagged: {r.reason}")
    st.text_area("Your notes", f"{r.reason}. Verify with customer.", key=f"{key}_n", height=80)
    cur = ss.decisions.get(int(r["index"]))
    if cur:
        callout(f"Your decision is saved: <b>{cur}</b>", "ok")
    c = st.columns(3)
    for col, (lbl, val) in zip(c, [("✅ Approve", "Approved"), ("🚫 Block", "Blocked"), ("⬆️ Escalate", "Escalated")]):
        if col.button(lbl, key=f"{key}_{val}", width="stretch"):
            ss.decisions[int(r["index"])] = val
            st.toast(f"{val}. The system will learn from this.", icon="✅")
            st.rerun()


def loop_html(extra=""):
    steps = [("💬", "You give feedback"), ("🧠", "System learns the pattern"), ("🔄", "Model is updated"),
             ("🛡️", "Detection improves")]
    h = '<div class="loop">' + '<span class="arrow">→</span>'.join(f'<div class="node"><div>{i}</div>{t}</div>'
                                                                  for i, t in steps) + "</div>"
    st.markdown(h + extra, unsafe_allow_html=True)


# ------------------------------------------------------------------ pages
def page_home():
    l, r = st.columns([3, 1.3])
    l.markdown(f'<div class="hello">{t("Hello, Fraud Investigator! 👋")}</div>'
               f'<div class="sub">{t("A simple view of what is happening and what needs you")}</div>', unsafe_allow_html=True)
    r.markdown(f'<div class="live"><span class="dot"></span><b>Live</b> · Updated {df.time.max():%d %b %Y, %H:%M}</div>',
               unsafe_allow_html=True)
    d24 = df[df.time > df.time.max() - pd.Timedelta("24h")]
    blk, rev = d24[d24.status == "Blocked"], d24[d24.status == "Needs review"]
    callout(f"<b>Today at a glance:</b> in the last 24 hours FraudNexa checked <b>{len(d24):,}</b> transactions. "
            f"<b>{len(blk)}</b> looked like fraud and were blocked automatically, protecting <b>${blk.amount.sum():,.0f}</b>. "
            f"<b>{len(rev)}</b> more need a person to take a look.", "warn" if len(rev) else "ok")
    with st.expander("🆕 New here? How to read this page"):
        st.markdown("""
**Risk level** is a number from 0 (safe) to 100 (very likely fraud).
- 🟢 **0 – 49 Low:** approved automatically
- 🟠 **50 – 79 Medium:** a person should review it
- 🔴 **80 – 100 High:** blocked automatically

Use the menu on the left to move between sections. Tap **Dark mode** at the bottom of the menu to change the look.""")

    fa, fb = st.columns(2)
    with fa, card("🌦️ " + t("Tomorrow's fraud weather"), "New"):
        _ev = list(EVENTS)[0]
        _sp = forecast(_ev)[0]
        _r, _c = np.unravel_index(np.argmax(_sp.values), _sp.shape)
        _ic, _lv, _ = wx_level(_sp.values.max())
        st.markdown(f"<div style='font-size:1.05rem'>{_ic} <b>{_lv}</b> — {_sp.index[_r]} · {_sp.columns[_c]} "
                    f"<b>+{_sp.values.max():.0f}%</b></div>", unsafe_allow_html=True)
        st.caption(_ev)
        st.page_link(PG["forecast"], label=t("Fraud Forecast"), icon="➡️")
    with fb, card("📞 " + t("Scam Call Guard"), "New"):
        _cs = coach_df()
        _hot = _cs[(_cs.risk >= 70) & (~_cs.id.isin(ss.coach))]
        st.markdown(f"<div style='font-size:1.05rem'>🚨 <b>{len(_hot)}</b> transfer(s) where the customer may be "
                    f"under pressure right now</div>", unsafe_allow_html=True)
        st.caption("Long call + big transfer + hesitation + first-time payee")
        st.page_link(PG["coach"], label=t("Scam Call Guard"), icon="➡️")

    g = [x for _, x in df.set_index("time").resample("3h")][:-1]
    k = st.columns(4)
    with k[0]: kpi("Transactions checked", "💳", f"{len(df):,}", "all payments reviewed", [len(x) for x in g], BLUE)
    with k[1]: kpi("Suspicious alerts", "⚠️", f"{(df.risk >= 50).sum():,}", "need attention or were blocked",
                   [(x.risk >= 50).sum() for x in g], RED, good_when_up=False)
    with k[2]: kpi("Money protected", "🛡️", f"${df[df.status == 'Blocked'].amount.sum():,.0f}", "stopped before it left",
                   [x[x.risk >= 80].amount.sum() for x in g], GREEN)
    with k[3]: kpi("Detection accuracy", "🎯", "97.8%", "how often the system is right",
                   [96.9, 97.2, 97.1, 97.5, 97.4, 97.8, 97.8, 97.9], PURPLE, delta=0.4)

    a, b = st.columns([1.3, 1.2])
    with a, card("🌍 Where is risky activity happening?", "Live"):
        st.plotly_chart(world_map(df), width="stretch")
        hint("Each dot is a payment. Bigger, redder dots are riskier. Hover over a dot for details.")
    with b, card("🚨 Needs your attention"):
        top = df[df.status != "Approved"].sort_values("risk", ascending=False)
        html_table(top, [("customer", "Customer"), ("amount", "Amount"), ("reason", "Why flagged"), ("risk", "Risk")], 5, 330)
        st.page_link(PG["cases"], label="Review all cases", icon="➡️")

    c, d = st.columns([1.2, 1.3])
    with c, card("🧬 Customer to watch"):
        cid, r0, dd = top_customer()
        txt, cls = band(r0.risk)
        st.markdown(f"**{cid}** &nbsp;<span class='pill {cls}'>{txt}</span>", unsafe_allow_html=True)
        st.plotly_chart(gauge(r0.risk, 200), width="stretch")
        for lab, on, ok in [("Used a new device", r0.new_device, "Used a known device"),
                            ("Paid from overseas", r0.intl, "Paid from home country"),
                            ("Active at an unusual hour", r0.night, "Active at normal hours"),
                            ("Made many payments quickly", r0.velocity >= 7, "Normal payment pace")]:
            st.markdown(f"{'⚠️' if on else '✅'} {lab if on else ok}")
    with d, card("🤖 Ask the AI assistant", "Beta"):
        assistant("home")

    with st.expander("🔁 How FraudNexa keeps learning"):
        loop_html(f"<center><small>Decisions you gave this session: <b>{len(ss.decisions)}</b></small></center>")


def page_alerts():
    header("Live Alerts", "Payments that need attention right now", "Move the slider to see only the riskiest payments.")
    thr = st.slider("Show payments with a risk level of at least", 0, 100, 70)
    with card("Alerts"):
        html_table(df[df.risk >= thr].sort_values("risk", ascending=False), TXN_COLS, 30, 520)


def page_transactions():
    header("All Transactions", "Search and filter every payment", "Pick filters below. Leave them empty to see everything.")
    c = st.columns(3)
    cs = c[0].multiselect("Country", sorted(df.country.unique()))
    stt = c[1].multiselect("Result", ["Approved", "Needs review", "Blocked"])
    amt = c[2].slider("Minimum amount ($)", 0, int(df.amount.max()), 0)
    d = df[df.amount >= amt]
    d = d[d.country.isin(cs)] if cs else d
    d = d[d.status.isin(stt)] if stt else d
    with card(f"{len(d)} payments match"):
        st.plotly_chart(style(px.histogram(d, x="amount", nbins=40, color_discrete_sequence=[PURPLE],
                                           labels={"amount": "Payment amount ($)"})), width="stretch")
        html_table(d.sort_values("time", ascending=False), TXN_COLS, 25, 420)


def page_map():
    header("Fraud Map", "See which countries carry the most risk", "Bigger and redder dots mean higher risk.")
    with card("World map"):
        st.plotly_chart(world_map(df, 480), width="stretch")
    g = df.groupby("country").agg(transactions=("risk", "size"), avg_risk=("risk", "mean")).round(1).reset_index()
    with card("Risk by country"):
        html_table(g.sort_values("avg_risk", ascending=False), [("country", "Country"), ("transactions", "Payments"),
                                                                 ("avg_risk", "Average risk")], 20)


def page_ranking():
    header("Customer Risk Ranking", "Customers with the highest average risk first")
    g = df.groupby("customer").agg(transactions=("risk", "size"), avg_risk=("risk", "mean"), max_risk=("risk", "max"),
                                   total=("amount", "sum")).round(1).reset_index().sort_values("avg_risk", ascending=False)
    with card("Ranking"):
        html_table(g, [("customer", "Customer"), ("transactions", "Payments"), ("avg_risk", "Average risk"),
                       ("max_risk", "Highest risk"), ("total", "Total spent")], 25, 520)


def page_behaviour():
    header("Customer Behaviour", "Is this customer acting like they normally do?",
           "We compare recent activity with the customer's usual pattern.")
    cust = st.selectbox("Choose a customer", sorted(df.customer.unique()))
    d = df[df.customer == cust].sort_values("time")
    txt, cls = band(d.risk.mean())
    callout(f"<b>{cust}</b> made <b>{len(d)}</b> payments with an average risk of <b>{d.risk.mean():.0f}</b> ({txt}).",
            "bad" if cls == "high" else "warn" if cls == "med" else "ok")
    a, b = st.columns(2)
    with a, card("Risk over time"):
        st.plotly_chart(style(px.area(d, x="time", y="risk", color_discrete_sequence=[RED],
                                      labels={"time": "", "risk": "Risk level"})), width="stretch")
    with b, card("Spending over time"):
        st.plotly_chart(style(px.bar(d, x="time", y="amount", color_discrete_sequence=[PURPLE],
                                     labels={"time": "", "amount": "Amount ($)"})), width="stretch")
    with card("Recent payments"):
        html_table(d.sort_values("time", ascending=False), TXN_COLS, 10)


def page_assistant():
    header("AI Assistant", "Ask questions in plain English", "Tap a suggested question or type your own.")
    with card("🤖 FraudNexa AI Assistant", "Beta"):
        assistant("page")


def page_cases():
    header("Case Management", "Review suspicious payments and record your decision",
           "Choose a case, read why it was flagged, then Approve, Block or Escalate. The system learns from your choice.")
    a, b = st.columns([1, 1.4])
    with a, card("🕵️ Review a case", "In progress"):
        studio("cases")
    with b, card("📋 All open cases"):
        c = df[df.risk >= 75].sort_values("risk", ascending=False).head(15).copy()
        c["decision"] = [ss.decisions.get(i, "Open") for i in c.index]
        html_table(c, [("customer", "Customer"), ("amount", "Amount"), ("reason", "Why flagged"), ("risk", "Risk"),
                       ("decision", "Decision")], 15, 520)


def page_graph():
    header("Connections", "See which accounts, devices and IPs are linked",
           "The red centre is the suspicious entity. Lines show what it shares with other accounts.")
    with card("Fraud network"):
        st.plotly_chart(network(12, 520), width="stretch")


def page_device():
    header("Devices & IPs", "Which devices and internet addresses are linked to risk",
           "One IP address used by many customers can mean a fraud ring.")
    a, b = st.columns(2)
    with a, card("Average risk by device"):
        st.plotly_chart(style(px.bar(df.groupby("device").risk.mean().reset_index(), x="device", y="risk",
                                     color_discrete_sequence=[PURPLE], labels={"device": "", "risk": "Average risk"})),
                        width="stretch")
    with b, card("IP addresses shared by several customers"):
        g = df.groupby("ip").agg(customers=("customer", "nunique"), avg_risk=("risk", "mean")).round(0).reset_index()
        html_table(g[g.customers > 1].sort_values("customers", ascending=False),
                   [("ip", "IP address"), ("customers", "Customers"), ("avg_risk", "Average risk")], 12)


def page_ml():
    header("Model Performance", "How well the AI is doing, and why it flags payments",
           "Precision: of the payments we flagged, how many were really fraud. Recall: of all real fraud, how much we caught.")
    k = st.columns(4)
    for col, (t, v, c) in zip(k, [("Accuracy", "97.8%", PURPLE), ("Precision", "94.1%", BLUE), ("Recall", "91.6%", GREEN),
                                  ("Overall score", "92.8%", AMBER)]):
        col.markdown(f'<div class="kpi" style="background:linear-gradient({c}22,{c}22),var(--card)">'
                     f'<div class="kt">{t}</div><div class="kv">{v}</div></div>', unsafe_allow_html=True)
    a, b = st.columns(2)
    with a, card("Why was this payment flagged?"):
        t = df.sort_values("risk", ascending=False).iloc[0]
        w = {"New device": 25 * t.new_device, "Overseas payment": 20 * t.intl, "Late-night activity": 12 * t.night,
             "Amount": min(t.amount / 600, 25), "Payment speed": t.velocity * 3, "Starting level": 10}
        st.plotly_chart(style(px.bar(pd.Series(w).sort_values(), orientation="h", color_discrete_sequence=[PURPLE],
                                     labels={"value": "Risk points added", "index": ""})), width="stretch")
        st.caption(f"{t.customer}: each bar is how many risk points that reason added (total {t.risk:.0f}).")
    with b, card("Right vs wrong calls (demo values)"):
        st.plotly_chart(style(px.imshow([[9420, 130], [95, 355]], text_auto=True, x=["Said legit", "Said fraud"],
                                        y=["Really legit", "Really fraud"],
                                        color_continuous_scale="Magma" if DARK else "Purples")), width="stretch")


def page_trends():
    header("Risk Trends", "When and how risk builds up", "Darker or brighter squares mean higher average risk at that day and hour.")
    d = df.assign(hour=df.time.dt.hour, day=df.time.dt.day_name())
    a, b = st.columns(2)
    with a, card("How risk levels are spread"):
        st.plotly_chart(style(px.histogram(d, x="risk", nbins=25, color_discrete_sequence=[RED],
                                           labels={"risk": "Risk level"})), width="stretch")
    with b, card("Average risk by day and hour"):
        st.plotly_chart(style(px.imshow(d.pivot_table(index="day", columns="hour", values="risk"),
                                        color_continuous_scale="Magma" if DARK else "Purples", aspect="auto")),
                        width="stretch")


def page_simulator():
    header("What-If Simulator", "Try a made-up payment and see what the system would do",
           "Change the options on the left. The result updates instantly.")
    a, b = st.columns(2)
    with a, card("Payment details"):
        amt = st.number_input("Amount ($)", 0.0, 1e6, 5000.0, step=100.0)
        nd, intl = st.checkbox("From a new device", True), st.checkbox("Sent from overseas", True)
        ng = st.checkbox("Late at night (12am-5am)")
        vel = st.slider("Payments made in the last hour", 0, 20, 3)
    with b, card("Result"):
        s = float(score(amt, nd, intl, ng, vel))
        st.plotly_chart(gauge(s, 260), width="stretch")
        st.markdown(f"### {'🚫 Block it' if s >= 80 else '🔎 Send for review' if s >= 50 else '✅ Approve'}")


def page_reports():
    header("Reports & Export", "Download data for audits and sharing")
    with card("Summary"):
        st.write(f"**{len(df):,}** payments · **{(df.risk >= 50).sum()}** suspicious · **{(df.status == 'Blocked').sum()}** "
                 f"blocked · **${df[df.status == 'Blocked'].amount.sum():,.0f}** protected")
        st.download_button("⬇️ Download full report (CSV)", df.to_csv(index=False), "fraud_report.csv", "text/csv")
        html_table(df.sort_values("time", ascending=False), TXN_COLS, 100, 480)


# ------------------------------------------------------------------ Feature 1: Fraud weather forecast
REGIONS = ["Delhi NCR", "Mumbai", "Bengaluru", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad"]
FTYPES = ["UPI collect scam", "Card-not-present", "Account takeover", "Fake offer links", "SIM swap", "Refund scam"]
EVENTS = {
    "Year-End Mega Sale (tomorrow)": ([45, 60, 25, 55, 15, 50], [1.0, 1.15, 1.1, 0.9, 0.85, 0.7, 0.8, 0.75]),
    "Diwali": ([60, 50, 30, 70, 20, 40], [1.2, 1.1, 0.9, 0.85, 0.8, 0.9, 0.85, 1.15]),
    "Billion Days Sale": ([30, 85, 35, 60, 20, 70], [1.0, 1.1, 1.25, 1.0, 0.95, 0.7, 1.0, 0.8]),
    "Normal day": ([8, 10, 6, 9, 4, 7], [1.0] * 8),
}
ACTIONS = {
    "UPI collect scam": "Block collect requests above $500 from unknown senders and show a warning banner in the app.",
    "Card-not-present": "Ask for an extra OTP on card payments from new devices and lower online limits for 24 hours.",
    "Account takeover": "Force a re-login after password resets and hold payee changes for 2 hours.",
    "Fake offer links": "Send an SMS alert: 'We never ask for OTP or PIN. Beware of fake sale links.'",
    "SIM swap": "Delay large transfers for 24 hours after a SIM change and call the customer to confirm.",
    "Refund scam": "Pause refund requests that arrive during a phone call and confirm by call-back.",
}


@st.cache_data
def forecast(event):
    """SAMPLE DATA. Replace with your model: needs % rise vs a normal day for each region x fraud type."""
    base, rw = EVENTS[event]
    rng = np.random.default_rng(zlib.crc32(event.encode()))
    spike = np.outer(rw, base) * rng.uniform(0.85, 1.15, (len(REGIONS), len(FTYPES)))
    spike = pd.DataFrame(spike.round(0), index=REGIONS, columns=FTYPES)
    normal = pd.DataFrame(np.random.default_rng(3).integers(8, 40, spike.shape), index=REGIONS, columns=FTYPES)
    return spike, normal


def wx_level(p):
    return (("☀️", "Calm", "low") if p < 15 else ("⛅", "Watch", "low") if p < 40 else
            ("🌧️", "Warning", "med") if p < 70 else ("⛈️", "Severe", "high"))


def page_forecast():
    header("Fraud Weather Forecast", "Which regions and fraud types may spike tomorrow",
           "Think of it like a weather app. Pick an event, see where the storm is, and get your team ready before it arrives.")
    ev = st.selectbox("Event to prepare for", list(EVENTS), help="Sample events. Connect your own calendar and model.")
    spike, normal = forecast(ev)
    extra = (normal * spike / 100).round(0)
    r, c = np.unravel_index(np.argmax(spike.values), spike.shape)
    ic, lv, kind = wx_level(spike.values.max())
    callout(f"<b>{ic} {lv} fraud weather expected tomorrow.</b> Biggest spike: <b>{spike.index[r]} · {spike.columns[c]}"
            f" (+{spike.values.max():.0f}%)</b>. About <b>{int(extra.values.sum()):,}</b> extra fraud attempts are likely "
            f"across all regions.", "ok" if kind == "low" and lv != "Watch" else "warn" if kind != "high" else "bad")

    k = st.columns(4)
    reg_avg = spike.mean(axis=1)
    k[0].metric("Average rise", f"+{spike.values.mean():.0f}%")
    k[1].metric("Extra cases expected", f"{int(extra.values.sum()):,}")
    k[2].metric("Hottest region", reg_avg.idxmax())
    k[3].metric("Peak hours", "8 PM – 11 PM")

    with card("🗺️ Region by region"):
        cols = st.columns(4)
        for i, rg in enumerate(REGIONS):
            top = spike.loc[rg].idxmax()
            ic2, lv2, kd = wx_level(spike.loc[rg].max())
            with cols[i % 4]:
                st.markdown(f"<div class='tile wx'><div class='ic'>{ic2}</div><div class='rg'>{rg}</div>"
                            f"<div class='pc'>+{spike.loc[rg].max():.0f}%</div><small>{top}</small><br>"
                            f"<span class='pill {kd}'>{lv2}</span></div>", unsafe_allow_html=True)
        st.write("")

    a, b = st.columns([1.5, 1])
    with a, card("🔥 Which fraud type, where? (% rise vs a normal day)"):
        fig = px.imshow(spike, aspect="auto", color_continuous_scale=[[0, GREEN], [.35, AMBER], [1, RED]])
        fig.update_traces(texttemplate="+%{z:.0f}%")
        fig.update_layout(coloraxis_colorbar_title="% rise")
        st.plotly_chart(style(fig, 390), width="stretch")
    with b, card("🕗 When will it peak?"):
        h = np.arange(24)
        shape = np.exp(-((h - 21) / 3) ** 2) + .5 * np.exp(-((h - 11) / 2.5) ** 2) + .3
        norm = 40 + 25 * np.exp(-((h - 14) / 5) ** 2)
        fc = norm * (1 + spike.values.mean() / 100 * shape / shape.max() * 1.6)
        fig = go.Figure([go.Scatter(x=h, y=norm, name="Normal day", line=dict(color=BLUE, dash="dot")),
                         go.Scatter(x=h, y=fc, name="Forecast", line=dict(color=RED, width=3), fill="tonexty",
                                    fillcolor="rgba(240,72,100,.15)")])
        fig.update_layout(xaxis_title="Hour of day", yaxis_title="Fraud attempts", legend=dict(orientation="h", y=-.25))
        st.plotly_chart(style(fig, 390), width="stretch")

    with card("✅ Get ready — suggested actions", "Auto-generated"):
        flat = spike.stack().sort_values(ascending=False).head(4)
        for i, ((rg, ft), v) in enumerate(flat.items()):
            st.checkbox(f"**{rg} · {ft}** (+{v:.0f}%, ~{int(extra.loc[rg, ft])} extra cases): {ACTIONS[ft]}", key=f"prep_{ev}_{i}")


# ------------------------------------------------------------------ Feature 2: coached scam detection
@st.cache_data
def coach_sessions():
    """SAMPLE DATA. Replace with your call-centre / mobile-app signals. One row per transfer in progress."""
    cols = ["id", "customer", "payee", "amount", "usual", "call_min", "typing", "hesitation", "first_payee", "age"]
    rows = [
        ("TRF-7001", "CUST-10412", "Quick Trade Services", 4800, 300, 24, .40, 42, True, 67),
        ("TRF-7002", "CUST-10433", "Landlord (monthly)", 220, 180, 0, 1.0, 3, False, 34),
        ("TRF-7003", "CUST-10425", "Tax Refund Dept", 2500, 400, 18, .55, 25, True, 72),
        ("TRF-7004", "CUST-10440", "Gadget World", 1200, 900, 12, .80, 8, True, 45),
        ("TRF-7005", "CUST-10419", "Supplier Ltd", 9000, 7500, 0, .95, 5, False, 29),
        ("TRF-7006", "CUST-10451", "Insurance Help Desk", 3100, 500, 31, .50, 33, False, 58),
        ("TRF-7007", "CUST-10447", "Friend (new)", 650, 600, 6, .90, 6, True, 41),
        ("TRF-7008", "CUST-10408", "Secure Wallet Co", 7200, 1000, 15, .65, 19, True, 63),
    ]
    return pd.DataFrame(rows, columns=cols)


def coach_score(amount, usual, call_min, typing, hes, first):
    sig = [("Big transfer during a long phone call", call_min >= 10 and amount >= 1000, 30,
            f"A {call_min:.0f}-minute call is open while sending ${amount:,.0f}"),
           ("Slow, careful typing", typing <= .65, 20, f"Typing at {typing * 100:.0f}% of their normal speed"),
           ("Long hesitation before confirming", hes >= 20, 20, f"{hes:.0f} seconds of pause before confirming"),
           ("First-time payee", bool(first), 20, "This customer has never paid this person before"),
           ("Much bigger than usual", amount >= 3 * usual, 10, f"{amount / max(usual, 1):.1f}× their usual transfer")]
    return min(sum(w for _, on, w, _ in sig if on), 100), sig


def coach_df():
    d = coach_sessions().copy()
    d["risk"] = [coach_score(r.amount, r.usual, r.call_min, r.typing, r.hesitation, r.first_payee)[0] for r in d.itertuples()]
    return d


def page_coach():
    header("Coached Scam Detection", "Spot customers who are being guided by a scammer on a call",
           "Here the customer is NOT the fraudster. They are being tricked by someone on the phone telling them what to do. "
           "We look for the tell-tale signs and let you pause the transfer before the money leaves.")
    d = coach_df()
    d["decision"] = [ss.coach.get(i, "Open") for i in d.id]
    d["call"] = [f"{m:.0f} min" if m else "No call" for m in d.call_min]
    hot = d[(d.risk >= 70) & (d.decision == "Open")]
    if len(hot):
        callout(f"<b>🚨 {len(hot)} transfer(s) need action now.</b> The customer may be under pressure. "
                "Pause the transfer and call them back on their registered number.", "bad")
    else:
        callout("<b>All clear.</b> No open transfers look coached right now.", "ok")
    k = st.columns(3)
    k[0].metric("Transfers checked", len(d))
    k[1].metric("Possible coached scams", int((d.risk >= 70).sum()))
    k[2].metric("Paused by you", sum(v == "Paused" for v in ss.coach.values()))

    a, b = st.columns([1.1, 1.2])
    with a, card("📞 Transfers in progress"):
        html_table(d.sort_values("risk", ascending=False), [("customer", "Customer"), ("payee", "Paying to"),
                   ("amount", "Amount"), ("call", "On call"), ("risk", "Pressure score"), ("decision", "Decision")], 10, 430)
    with b, card("🕵️ Check one transfer", "Live"):
        o = d.sort_values("risk", ascending=False).reset_index(drop=True)
        labels = [f"{r.customer} · ${r.amount:,.0f} · score {r.risk}" for r in o.itertuples()]
        sel = st.selectbox("Choose a transfer", labels)
        r = o.iloc[labels.index(sel)]
        score_, sig = coach_score(r.amount, r.usual, r.call_min, r.typing, r.hesitation, r.first_payee)
        st.plotly_chart(gauge(score_, 190, "Pressure score (0 = calm, 100 = coached)"), width="stretch")
        if score_ >= 70:
            callout(f"⚠️ <b>{t('Customer may be under pressure')}.</b> Age {r.age}, paying <b>{_html.escape(r.payee)}</b>. "
                    "A scammer may be on the line guiding them step by step.", "bad")
        elif score_ >= 40:
            callout("<b>Worth a quick check.</b> A few signs are present, but not enough to stop the transfer.", "warn")
        else:
            callout("<b>Looks like a normal transfer.</b>", "ok")
        for name, on, w, detail in sig:
            st.markdown(f"<div class='sig'><span>{'⚠️' if on else '✅'}</span><span><b>{name}</b>"
                        f"{' (+' + str(w) + ')' if on else ''}<br><small>{detail if on else 'Not seen'}</small></span></div>",
                        unsafe_allow_html=True)
        cur = ss.coach.get(r.id)
        if cur:
            callout(f"Your decision is saved: <b>{cur}</b>", "ok")
        c = st.columns(3)
        for col, (lbl, val, kind) in zip(c, [("⏸️ " + t("Pause transfer & call back"), "Paused", "primary"),
                                             ("✅ " + t("Release transfer"), "Released", "secondary"),
                                             ("⬆️ " + t("Escalate"), "Escalated", "secondary")]):
            if col.button(lbl, key=f"co_{r.id}_{val}", type=kind, width="stretch"):
                ss.coach[r.id] = val
                st.toast("Transfer paused. Call the customer back on their registered number." if val == "Paused"
                         else f"{val}.", icon="📞")
                st.rerun()
        with st.expander("📋 What to say on the call-back"):
            st.markdown("""
1. *"We paused your transfer to keep you safe. Is anyone on the phone with you right now?"*
2. *"Has anyone told you to move money, keep it secret or ignore bank warnings?"*
3. *"Please hang up and don't share OTPs or PINs. We will never ask for them."*
4. If yes to any: keep the transfer on hold, freeze new payees and escalate to the fraud team.""")

    with st.expander("🧪 Try it yourself — see how the score reacts"):
        x = st.columns(5)
        amt = x[0].number_input("Amount ($)", 0, 50000, 3000, 100)
        cm = x[1].slider("Call length (min)", 0, 60, 15)
        ty = x[2].slider("Typing speed (% of normal)", 20, 120, 55)
        hs = x[3].slider("Hesitation (sec)", 0, 90, 25)
        fp_ = x[4].toggle("First-time payee", True)
        sc, _ = coach_score(amt, 500, cm, ty / 100, hs, fp_)
        txt, cls = band(sc)
        st.markdown(f"Pressure score: <span class='rk {cls}'>{sc:.0f}</span> — {txt.replace('risk', 'pressure')}", unsafe_allow_html=True)


# ------------------------------------------------------------------ Feature 3: fingerprint (biometric) sign-in
BIO_FILE = Path(__file__).with_name(".fraudnexa_biometric.json")


def bio_get():
    try:
        return json.loads(BIO_FILE.read_text())
    except Exception:
        return None


def bio_set(d):
    try:
        BIO_FILE.write_text(json.dumps(d)) if d else BIO_FILE.unlink(missing_ok=True)
    except Exception:
        ss["_bio_mem"] = d
    ss["_bio_mem"] = d


def bio_status():
    return bio_get() or ss.get("_bio_mem")


def scan_animation(label="Touch the fingerprint sensor…", secs=1.4):
    ph = st.empty()
    ph.markdown(f"<div class='fp'>👆</div><center><small>{label}</small></center>", unsafe_allow_html=True)
    time.sleep(secs)
    ph.empty()


def page_security():
    header("My Security", "Protect your account with fingerprint sign-in",
           "Register your fingerprint once, then sign in with a single touch instead of typing a password.")
    bio = bio_status()
    a, b = st.columns(2)
    with a, card("👤 Account"):
        st.markdown(f"**User:** {ss.user}  \n**Role:** Fraud Investigator  \n**Language:** {ss.lang}")
        pts = 1 + (1 if bio else 0)
        st.progress(pts / 2, text=f"Security strength: {pts} of 2 sign-in methods")
        st.markdown(f"✅ Password set  \n{'✅' if bio else '⬜'} Fingerprint registered")
    with b, card("👆 Fingerprint", "Enabled" if bio else "Not set up"):
        st.markdown(f"<div class='fp {'ok' if bio else 'off'}'>{'✅' if bio else '👆'}</div>", unsafe_allow_html=True)
        if bio:
            st.caption(f"Registered for **{bio['user']}** on {bio['when']}. Template ID ends in …{bio['tid'][-6:]}")
            if st.button("🗑️ Remove fingerprint", width="stretch"):
                bio_set(None)
                ss["_bio_mem"] = None
                st.toast("Fingerprint removed.", icon="🗑️")
                st.rerun()
        else:
            if st.button("➕ Register my fingerprint", type="primary", width="stretch"):
                bar = st.progress(0, text="Place your finger on the sensor")
                for i in range(1, 4):
                    time.sleep(.7)
                    bar.progress(i / 3, text=f"Scan {i} of 3 captured")
                tpl = secrets.token_hex(16)
                bio_set({"user": ss.user, "tid": hashlib.sha256((ss.user + tpl).encode()).hexdigest(),
                         "when": f"{datetime.now():%d %b %Y, %H:%M}"})
                st.toast("Fingerprint registered!", icon="✅")
                st.rerun()
    callout("ℹ️ <b>Demo mode:</b> the scan is simulated and only a hashed ID is stored. For real fingerprints on phones and "
            "laptops, connect <b>WebAuthn / passkeys</b>. The browser then handles the sensor and your app never sees the print.", "tip")


# ------------------------------------------------------------------ login + navigation
def _secret(key, default):
    try:
        return st.secrets[key]
    except Exception:
        return default


def login_page():
    st.markdown("<style>[data-testid='stSidebar'], [data-testid='collapsedControl'] {display:none;}</style>",
                unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.1, 1])
    with mid:
        st.markdown("<br><br>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(f"<div class='brand'><div style='font-size:3rem'>🛡️</div><div class='name'>FraudNexa</div>"
                        f"<div class='tag2'>{TAGLINE.upper()}</div></div><br>", unsafe_allow_html=True)
            tab_pw, tab_fp = st.tabs(["🔑 " + t("Password"), "👆 " + t("Fingerprint")])
            with tab_pw:
                with st.form("login"):
                    u = st.text_input(t("Username"))
                    p = st.text_input(t("Password"), type="password")
                    go_ = st.form_submit_button(t("Sign in"), type="primary", width="stretch")
                if go_:
                    if hmac.compare_digest(u, str(_secret("APP_USER", "admin"))) and \
                            hmac.compare_digest(p, str(_secret("APP_PASSWORD", "admin123"))):
                        ss.auth, ss.user = True, u
                        st.rerun()
                    st.error("Incorrect username or password.")
            with tab_fp:
                bio = bio_status()
                if bio:
                    st.markdown(f"<div class='fp'>👆</div><center><small>Welcome back, <b>{bio['user']}</b></small></center>",
                                unsafe_allow_html=True)
                    if st.button("👆 " + t("Sign in") + " — " + t("Fingerprint"), type="primary", width="stretch"):
                        scan_animation()
                        ss.auth, ss.user = True, bio["user"]
                        st.rerun()
                else:
                    st.markdown("<div class='fp off'>👆</div>", unsafe_allow_html=True)
                    callout("No fingerprint registered yet. Sign in with your password, then open <b>My Security</b> to add one.", "tip")
        c1, c2 = st.columns(2)
        c1.toggle("🌙 " + t("Dark mode"), key="dark")
        c2.selectbox("🌐 " + t("Language"), list(LANGS), key="lang")


if not ss.get("auth"):
    login_page()
    st.stop()

PG = {k: st.Page(fn, title=t(ttl), icon=i, url_path=k, default=(k == "home")) for k, (fn, ttl, i) in {
    "home": (page_home, "Command Centre", "🏠"),
    "alerts": (page_alerts, "Live Alerts", "🚨"), "transactions": (page_transactions, "All Transactions", "💳"),
    "map": (page_map, "Fraud Map", "🌍"),
    "ranking": (page_ranking, "Customer Risk Ranking", "🎯"), "behaviour": (page_behaviour, "Customer Behaviour", "👤"),
    "assistant": (page_assistant, "AI Assistant", "🤖"), "cases": (page_cases, "Case Management", "📁"),
    "graph": (page_graph, "Connections", "🕸️"), "device": (page_device, "Devices & IPs", "📱"),
    "ml": (page_ml, "Model Performance", "🧠"), "trends": (page_trends, "Risk Trends", "📊"),
    "sim": (page_simulator, "What-If Simulator", "🧪"), "reports": (page_reports, "Reports & Export", "📄"),
    "forecast": (page_forecast, "Fraud Forecast", "🌦️"), "coach": (page_coach, "Scam Call Guard", "📞"),
    "security": (page_security, "My Security", "👆"),
}.items()}

nav = st.navigation({
    t("Home"): [PG["home"]],
    t("Protect"): [PG["forecast"], PG["coach"]],
    t("Monitor"): [PG["alerts"], PG["transactions"], PG["map"]],
    t("Customers"): [PG["ranking"], PG["behaviour"]],
    t("Investigate"): [PG["assistant"], PG["cases"], PG["graph"], PG["device"]],
    t("AI & Analytics"): [PG["ml"], PG["trends"], PG["sim"]],
    t("Reports"): [PG["reports"]],
    t("Account"): [PG["security"]],
})

with st.sidebar:
    st.divider()
    st.selectbox("🌐 " + t("Language"), list(LANGS), key="lang")
    st.toggle("🌙 " + t("Dark mode"), key="dark")
    st.toggle("💡 " + t("Show help tips"), key="beginner")
    if st.button(t("Log out"), width="stretch"):
        ss.auth = False
        st.rerun()
    st.caption(f"Loaded transactions: {len(df)}")

nav.run()
        
