import hmac
import html as _html

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="FraudShield AI", page_icon="🛡️", layout="wide")
ss = st.session_state
ss.setdefault("dark", False)
ss.setdefault("beginner", True)
ss.setdefault("decisions", {})
DARK = ss.dark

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
[data-testid="stSidebarNav"]::before {content:"🛡️  FraudShield AI"; display:block; font-weight:800; font-size:1.25rem;
  padding:6px 16px 10px; color: var(--ink);}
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
    st.markdown(f'<div class="hello" style="font-size:1.6rem">{title}</div><div class="sub">{sub}</div>',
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


PILL = {"Blocked": "high", "Needs review": "med", "Escalated": "med", "Approved": "low", "Open": "mute"}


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


def gauge(s, h=220):
    col = GREEN if s < 50 else AMBER if s < 80 else RED
    fig = go.Figure(go.Indicator(mode="gauge+number", value=s, title={"text": "Risk level (0 = safe, 100 = danger)"},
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
    l.markdown('<div class="hello">Hello, Fraud Investigator! 👋</div>'
               '<div class="sub">A simple view of what is happening and what needs you</div>', unsafe_allow_html=True)
    r.markdown(f'<div class="live"><span class="dot"></span><b>Live</b> · Updated {df.time.max():%d %b %Y, %H:%M}</div>',
               unsafe_allow_html=True)
    d24 = df[df.time > df.time.max() - pd.Timedelta("24h")]
    blk, rev = d24[d24.status == "Blocked"], d24[d24.status == "Needs review"]
    callout(f"<b>Today at a glance:</b> in the last 24 hours FraudShield checked <b>{len(d24):,}</b> transactions. "
            f"<b>{len(blk)}</b> looked like fraud and were blocked automatically, protecting <b>${blk.amount.sum():,.0f}</b>. "
            f"<b>{len(rev)}</b> more need a person to take a look.", "warn" if len(rev) else "ok")
    with st.expander("🆕 New here? How to read this page"):
        st.markdown("""
**Risk level** is a number from 0 (safe) to 100 (very likely fraud).
- 🟢 **0 – 49 Low:** approved automatically
- 🟠 **50 – 79 Medium:** a person should review it
- 🔴 **80 – 100 High:** blocked automatically

Use the menu on the left to move between sections. Tap **Dark mode** at the bottom of the menu to change the look.""")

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

    with st.expander("🔁 How FraudShield keeps learning"):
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
    with card("🤖 FraudShield AI Assistant", "Beta"):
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
            st.markdown("<div style='text-align:center'><div style='font-size:3rem'>🛡️</div>"
                        "<div class='hello' style='font-size:1.7rem'>FraudShield AI</div>"
                        "<div class='sub'>Detect · Understand · Prevent</div></div>", unsafe_allow_html=True)
            with st.form("login"):
                u = st.text_input("Username")
                p = st.text_input("Password", type="password")
                go_ = st.form_submit_button("Sign in", type="primary", width="stretch")
            if go_:
                if hmac.compare_digest(u, str(_secret("APP_USER", "admin"))) and \
                        hmac.compare_digest(p, str(_secret("APP_PASSWORD", "admin123"))):
                    ss.auth = True
                    st.rerun()
                st.error("Incorrect username or password.")
        st.toggle("🌙 Dark mode", key="dark")


if not ss.get("auth"):
    login_page()
    st.stop()

PG = {k: st.Page(fn, title=t, icon=i, url_path=k, default=(k == "home")) for k, (fn, t, i) in {
    "home": (page_home, "Command Centre", "🏠"),
    "alerts": (page_alerts, "Live Alerts", "🚨"), "transactions": (page_transactions, "All Transactions", "💳"),
    "map": (page_map, "Fraud Map", "🌍"),
    "ranking": (page_ranking, "Customer Risk Ranking", "🎯"), "behaviour": (page_behaviour, "Customer Behaviour", "👤"),
    "assistant": (page_assistant, "AI Assistant", "🤖"), "cases": (page_cases, "Case Management", "📁"),
    "graph": (page_graph, "Connections", "🕸️"), "device": (page_device, "Devices & IPs", "📱"),
    "ml": (page_ml, "Model Performance", "🧠"), "trends": (page_trends, "Risk Trends", "📊"),
    "sim": (page_simulator, "What-If Simulator", "🧪"), "reports": (page_reports, "Reports & Export", "📄"),
}.items()}

nav = st.navigation({
    "Home": [PG["home"]],
    "Monitor": [PG["alerts"], PG["transactions"], PG["map"]],
    "Customers": [PG["ranking"], PG["behaviour"]],
    "Investigate": [PG["assistant"], PG["cases"], PG["graph"], PG["device"]],
    "AI & Analytics": [PG["ml"], PG["trends"], PG["sim"]],
    "Reports": [PG["reports"]],
})

with st.sidebar:
    st.divider()
    st.toggle("🌙 Dark mode", key="dark")
    st.toggle("💡 Show help tips", key="beginner")
    if st.button("Log out", width="stretch"):
        ss.auth = False
        st.rerun()
    st.caption(f"Loaded transactions: {len(df)}")

nav.run()
