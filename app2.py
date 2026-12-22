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
ss.setdefault("notes", {})
ss.setdefault("thr_review", 50)
ss.setdefault("thr_block", 80)
ss.setdefault("focus", None)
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
.tl {border-left:3px solid var(--line); margin-left:8px;}
.tl div {position:relative; padding:2px 0 12px 16px; font-size:.9rem;}
.tl div::before {content:""; position:absolute; left:-8px; top:6px; width:13px; height:13px; border-radius:50%; background:var(--c,#8A90B8);}
.tl small {color: var(--mute);}
"""
st.markdown("<style>:root{" + ";".join(f"--{k}:{v}" for k, v in P.items()) + "}" + CSS + "</style>",
            unsafe_allow_html=True)


# ------------------------------------------------------------------ data
FLAGGED = {"ACC-9001", "ACC-9002"}  # beneficiary accounts tied to previously confirmed fraud


def score(amount, new_device, intl, night, velocity, linked=0):
    """One risk formula shared by the data, the simulator, the explanations and the AI report."""
    return np.clip(10 + 25 * new_device + 20 * intl + 12 * night + np.minimum(amount / 600, 25) + velocity * 3
                   + 15 * linked, 0, 100)


def contributions(r):
    """Risk points each signal adds. Same formula as score(), so the explanation is the real scoring logic."""
    return {"Starting level": 10, "New device": 25 * r.new_device, "Overseas payment": 20 * r.intl,
            "Late-night activity": 12 * r.night, "Large amount": min(r.amount / 600, 25),
            "Payment speed": 3 * r.velocity, "Beneficiary linked to past fraud": 15 * r.linked}


@st.cache_data
def load_transactions() -> pd.DataFrame:
    """REPLACE with your real loader (CSV / database / model output).
    Needed columns: time, customer, amount, country, lat, lon, device, device_id, ip, beneficiary,
    new_device, velocity. (intl, night, linked and risk are derived below.)"""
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
        "device_id": [f"DEV-{x}" for x in rng.integers(100, 400, n)],
        "ip": [f"10.{rng.integers(0, 6)}.{rng.integers(0, 20)}.{rng.integers(1, 30)}" for _ in range(n)],
        "beneficiary": [f"ACC-{x}" for x in rng.integers(2000, 2060, n)],
        "new_device": rng.random(n) < .25, "velocity": rng.integers(1, 10, n)})
    ring = rng.choice(n, 7, replace=False)  # a small fraud ring sharing one IP, one device and flagged payees
    d.loc[ring, "ip"] = "10.9.9.9"
    d.loc[ring, "device_id"] = "DEV-777"
    d.loc[ring, "beneficiary"] = rng.choice(sorted(FLAGGED), 7)
    # Demo scenario: a calm domestic customer suddenly sends overseas transfers from a new device
    t0 = pd.Timestamp("2026-12-17 07:00")
    calm = pd.DataFrame({"time": [t0 + pd.Timedelta(hours=i) for i in range(12)], "customer": "CUST-10999",
                         "amount": np.round(rng.uniform(30, 140, 12), 2), "country": "India", "lat": 17.4, "lon": 78.5,
                         "device": "iPhone", "device_id": "DEV-101", "ip": "10.1.4.7",
                         "beneficiary": [f"ACC-{x}" for x in rng.integers(2000, 2004, 12)],
                         "new_device": False, "velocity": rng.integers(1, 3, 12)})
    hot = pd.DataFrame({"time": pd.to_datetime(["2026-12-18 19:40", "2026-12-18 19:52", "2026-12-18 20:05", "2026-12-18 20:18"]),
                        "customer": "CUST-10999", "amount": [6200.0, 8900.0, 7400.0, 9800.0],
                        "country": ["UK", "Nigeria", "UK", "Russia"], "lat": [54.0, 9.0, 54.0, 61.0],
                        "lon": [-2.0, 8.0, -2.0, 90.0], "device": "Unknown", "device_id": "DEV-777", "ip": "10.9.9.9",
                        "beneficiary": ["ACC-9001", "ACC-9001", "ACC-9002", "ACC-9001"], "new_device": True,
                        "velocity": [6, 7, 8, 9]})
    d = pd.concat([d, calm, hot]).sort_values("time").reset_index(drop=True)
    d["intl"] = d.country != "India"
    d["night"] = d.time.dt.hour < 5
    d["linked"] = d.beneficiary.isin(FLAGGED)
    d["risk"] = score(d.amount, d.new_device, d.intl, d.night, d.velocity, d.linked).round(0)
    return d


def prepare(d):
    d = d.copy()
    rv, bl = ss.thr_review, ss.thr_block
    d["txn"] = [f"TXN-{20000 + i}" for i in d.index]
    d["status"] = np.where(d.risk >= bl, "Blocked", np.where(d.risk >= rv, "Needs review", "Approved"))
    d["band"] = np.where(d.risk >= bl, "High Risk", np.where(d.risk >= rv, "Suspicious", "Normal"))
    d["shared_ip"] = d.groupby("ip").customer.transform("nunique")
    # alert priority: risk first, then money at stake, flagged payee and shared infrastructure
    d["priority"] = np.clip(d.risk * .7 + np.minimum(d.amount / 300, 15) + 6 * d.linked
                            + np.minimum(d.shared_ip - 1, 5) * 2, 0, 100).round(0)

    def why(r):
        w = [t for t, f in [("New device", r.new_device), ("Overseas payment", r.intl), ("Late-night activity", r.night),
                            ("Large amount", r.amount > 3000), ("Many payments in a short time", r.velocity >= 7),
                            ("Pays an account tied to past fraud", r.linked),
                            ("IP shared with many customers", r.shared_ip >= 3)] if f]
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
    return (("High risk", "high") if s >= ss.thr_block else ("Medium risk", "med") if s >= ss.thr_review
            else ("Low risk", "low"))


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


PILL = {"Blocked": "high", "Needs review": "med", "Escalated": "med", "Approved": "low", "Open": "mute",
        "Fraud confirmed": "high", "Legitimate": "low", "Needs investigation": "med"}
ALERT_COLS = [("txn", "Txn ID"), ("customer", "Customer"), ("amount", "Amount"), ("reason", "Why flagged"),
              ("risk", "Risk"), ("priority", "Priority"), ("status", "Result")]


def mini(col, t, v, c):
    col.markdown(f'<div class="kpi" style="background:linear-gradient({c}22,{c}22),var(--card)">'
                 f'<div class="kt">{t}</div><div class="kv">{v}</div></div>', unsafe_allow_html=True)


def html_table(d, cols, n=10, h=380):
    head = "".join(f"<th>{lbl}</th>" for _, lbl in cols)
    body = ""
    for _, r in d.head(n).iterrows():
        tds = ""
        for k, _ in cols:
            v = r[k]
            if k == "time": s = f"{v:%d %b, %H:%M}"
            elif k in ("amount", "total"): s = f"${v:,.0f}"
            elif k in ("risk", "avg_risk", "max_risk", "priority"): s = f'<span class="rk {band(v)[1]}">{v:.0f}</span>'
            elif k in ("status", "decision"): s = f'<span class="pill {PILL.get(v, "mute")}">{v}</span>'
            elif isinstance(v, (float, np.floating)): s = f"{v:,.1f}"
            else: s = _html.escape(str(v))
            tds += f"<td>{s}</td>"
        body += f"<tr>{tds}</tr>"
    st.markdown(f'<div class="tw" style="max-height:{h}px"><table class="tbl"><tr>{head}</tr>{body}</table></div>',
                unsafe_allow_html=True)


TXN_COLS = [("txn", "Txn ID"), ("time", "When"), ("customer", "Customer"), ("amount", "Amount"), ("country", "Country"),
            ("risk", "Risk (0-100)"), ("reason", "Why flagged"), ("status", "Result")]


def gauge(s, h=220):
    col = GREEN if s < ss.thr_review else AMBER if s < ss.thr_block else RED
    fig = go.Figure(go.Indicator(mode="gauge+number", value=s, title={"text": "Risk level (0 = safe, 100 = danger)"},
                                 gauge={"axis": {"range": [0, 100]}, "bar": {"color": col},
                                        "steps": [{"range": [0, ss.thr_review], "color": "rgba(23,178,106,.22)"},
                                                  {"range": [ss.thr_review, ss.thr_block], "color": "rgba(245,165,36,.25)"},
                                                  {"range": [ss.thr_block, 100], "color": "rgba(240,72,100,.25)"}]}))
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


def related(r):
    o = df[df.customer != r.customer]
    return dict(ip=sorted(o[o.ip == r.ip].customer.unique()), dev=sorted(o[o.device_id == r.device_id].customer.unique()),
                ben=sorted(o[o.beneficiary == r.beneficiary].customer.unique()))


def twin(r):
    """Behavioural digital twin: compare one payment with the customer's own earlier behaviour."""
    h = df[(df.customer == r.customer) & (df.time < r.time)]
    if len(h) < 3:
        h = df[(df.customer == r.customer) & (df.index != r.name)]
    if h.empty:
        h = df
    med, home, dev = h.amount.median(), h.country.mode()[0], h.device.mode()[0]
    known = set(h.beneficiary)
    rows = [("Payment amount", f"about ${med:,.0f}", f"${r.amount:,.0f}", min(30, 10 * np.log2(max(r.amount / max(med, 1), 1)))),
            ("Location", home, r.country, 20 * (r.country != home)),
            ("Device", f"{dev} (known)", r.device + (" (new)" if r.new_device else ""), 20 * bool(r.new_device or r.device != dev)),
            ("Payment speed", f"{h.velocity.median():.0f} per hour", f"{r.velocity} per hour",
             min(15, max(0, r.velocity - h.velocity.median()) * 3)),
            ("Beneficiary", "known payees", "known payee" if r.beneficiary in known else "new payee",
             15 * (r.beneficiary not in known))]
    t = pd.DataFrame(rows, columns=["Behaviour", "Normal pattern", "This payment", "Deviation"]).round(0)
    return t, float(t.Deviation.sum()), len(h)


def twin_view(r):
    tw, dev, n = twin(r)
    c = st.columns([1, 2.4])
    mini(c[0], "Behaviour deviation", f"{dev:.0f} / 100", RED if dev >= 50 else AMBER if dev >= 25 else GREEN)
    c[0].caption(f"Compared with {n} earlier payments by {r.customer}.")
    with c[1]:
        html_table(tw, [(k, k) for k in tw.columns], 6, 260)
    st.plotly_chart(style(px.bar(tw, x="Deviation", y="Behaviour", orientation="h", color_discrete_sequence=[RED],
                                 labels={"Deviation": "Deviation points", "Behaviour": ""}), 220), width="stretch")


def timeline_html(r):
    out = ""
    for _, x in df[(df.customer == r.customer) & (df.time <= r.time)].tail(7).iterrows():
        evs = []
        if x.new_device:
            evs.append((f"Signed in from a new device ({x.device})", RED))
        if x.linked:
            evs.append((f"Payee {x.beneficiary} is tied to past fraud", RED))
        evs.append((f"Paid ${x.amount:,.0f} to {x.beneficiary} from {x.country}",
                    RED if x.risk >= ss.thr_block else AMBER if x.risk >= ss.thr_review else GREEN))
        for t, c in evs:
            out += f'<div style="--c:{c}"><b>{x.time:%d %b %H:%M}</b> · {_html.escape(t)} <small>(risk {x.risk:.0f})</small></div>'
    if r.risk >= ss.thr_review:
        out += f'<div style="--c:{PURPLE}"><b>AI</b> · Case {r.txn} opened for investigation</div>'
    return f'<div class="tl">{out}</div>'


def report(r):
    c = {k: v for k, v in contributions(r).items() if v > 0 and k != "Starting level"}
    rel, (_, dev, n) = related(r), twin(r)
    ind = [f"- {k} (+{v:.0f} risk points)" for k, v in sorted(c.items(), key=lambda kv: -kv[1])]
    if rel["ip"]:
        ind.append(f"- IP address {r.ip} is also used by {len(rel['ip'])} other customers")
    if rel["dev"]:
        ind.append(f"- Device {r.device_id} is shared with {len(rel['dev'])} other customers")
    act = "Hold the payment and call the customer to confirm." if r.risk >= ss.thr_review else "No action needed."
    return (f"**AI investigation report · {r.txn} · {band(r.risk)[0]} ({r.risk:.0f}/100)**\n\n**Suspicious indicators**\n"
            + ("\n".join(ind) or "- None found") + f"\n\n**Behaviour:** this payment deviates {dev:.0f}/100 from the "
            f"customer's own history ({n} earlier payments compared).\n\n**Recommended next action:** {act}")


def next_steps(r):
    rel, s = related(r), []
    if r.new_device:
        s.append("Confirm the new device with the customer on their registered phone number.")
    if r.linked:
        s.append(f"Review every payment to {r.beneficiary}, which is tied to past fraud.")
    if rel["ip"] or rel["dev"]:
        s.append("Open Connections and review the accounts sharing this IP address or device.")
    s.append("Record your decision so the Learning Engine can improve detection.")
    return s


GCOL = {"IP": "ip", "Device": "device_id", "Beneficiary": "beneficiary"}


def build_graph(cust, kinds, h=440):
    """Interactive network: the customer, the IPs / devices / payees they use, and other customers sharing them."""
    d = df[df.customer == cust]
    ents = [(k, v) for k in kinds for v in sorted(d[GCOL[k]].unique())]
    risk = df.groupby("customer").risk.mean()
    others = {}
    for k, v in ents:
        for c in df[df[GCOL[k]] == v].customer.unique():
            if c != cust:
                others.setdefault(c, []).append((k, v))
    others = dict(sorted(others.items(), key=lambda kv: -risk[kv[0]])[:14])
    ang = {e: 2 * np.pi * i / max(len(ents), 1) for i, e in enumerate(ents)}
    pos = {("Customer", cust): (0.0, 0.0)}
    pos.update({e: (np.cos(a), np.sin(a)) for e, a in ang.items()})
    for j, (c, es) in enumerate(others.items()):
        a, rr = np.mean([ang[e] for e in es]) + (j % 3 - 1) * .13, 1.9 + .3 * (j % 3)
        pos[("Customer", c)] = (rr * np.cos(a), rr * np.sin(a))
    ex, ey = [], []
    for e in ents:
        for c in [cust] + [c for c, es in others.items() if e in es]:
            (x0, y0), (x1, y1) = pos[("Customer", c)], pos[e]
            ex += [x0, x1, None]
            ey += [y0, y1, None]
    fig = go.Figure(go.Scatter(x=ex, y=ey, mode="lines", hoverinfo="skip", showlegend=False,
                               line=dict(color="#5560B0" if DARK else "#C9CEF5", width=1.5)))
    bc = lambda v: RED if v >= ss.thr_block else AMBER if v >= ss.thr_review else GREEN
    nodes = []
    for c in [cust] + list(others):
        n = int((df.customer == c).sum())
        nodes.append(("This customer" if c == cust else "Other customers", c, c, bc(risk[c]), 28 if c == cust else 15,
                      "circle", f"{c}<br>Average risk {risk[c]:.0f}<br>{n} payments"))
    for k, v in ents:
        s, fl = df[df[GCOL[k]] == v], k == "Beneficiary" and v in FLAGGED
        g = "Flagged account" if fl else k
        nodes.append((g, f"{k} {v}", f"{k} {v}", {"IP": PURPLE, "Device": BLUE, "Beneficiary": GREEN, "Flagged account": RED}[g],
                      18, "diamond" if fl else "square", f"{k} {v}<br>{s.customer.nunique()} customers · average risk "
                      f"{s.risk.mean():.0f}" + ("<br>Tied to previously confirmed fraud" if fl else "")))
    info = {}
    for g in dict.fromkeys(x[0] for x in nodes):
        G = [x for x in nodes if x[0] == g]
        fig.add_trace(go.Scatter(x=[pos[("Customer", x[1])][0] if "Customer" in g or g == "This customer" else
                                    pos[tuple(x[1].split(" ", 1))][0] for x in G],
                                 y=[pos[("Customer", x[1])][1] if "Customer" in g or g == "This customer" else
                                    pos[tuple(x[1].split(" ", 1))][1] for x in G],
                                 mode="markers+text", name=g, hovertext=[x[6] for x in G], hoverinfo="text",
                                 text=[x[2] if g != "Other customers" else "" for x in G], textposition="top center",
                                 marker=dict(size=[x[4] for x in G], color=[x[3] for x in G], symbol=G[0][5])))
        info.update({x[2]: x[6].replace("<br>", " · ") for x in G})
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.update_layout(legend=dict(orientation="h", y=-0.05, title=""))
    return style(fig, h), info


def answer(q, r):
    q = q.lower()
    rel = related(r)
    if "last 10" in q or "history" in q:
        d = df[df.customer == r.customer].sort_values("time", ascending=False).head(10)
        return f"Last {len(d)} payments by {r.customer}:\n\n" + "\n".join(
            f"- {x.time:%d %b %H:%M} · ${x.amount:,.0f} · {x.country} · risk {x.risk:.0f}" for x in d.itertuples())
    if any(w in q for w in ("connected", "related", "linked")):
        names = sorted(set(rel["ben"]) | set(rel["ip"]) | set(rel["dev"]))[:8]
        lines = [f"- {len(rel['ben'])} other customers also paid {r.beneficiary}",
                 f"- {len(rel['ip'])} other customers use IP {r.ip}", f"- {len(rel['dev'])} share device {r.device_id}"]
        if r.linked:
            lines.append(f"- ⚠️ {r.beneficiary} is tied to previously confirmed fraud")
        return "\n".join(lines) + (f"\n\nExamples: {', '.join(names)}. See Connections for the map." if names else "")
    if "compare" in q or "behaviour" in q:
        t, dev, n = twin(r)
        return f"Deviation from normal: {dev:.0f}/100 ({n} earlier payments).\n\n" + "\n".join(
            f"- {x.Behaviour}: normally {x._2}, now {x._3}" for x in t[t.Deviation > 0].itertuples()) \
            if (t.Deviation > 0).any() else "This payment matches the customer's usual behaviour."
    if "summar" in q or "evidence" in q:
        return report(r)
    if any(w in q for w in ("next", "what should", "what actions", "what can i do")):
        return "Suggested next steps:\n\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(next_steps(r), 1))
    c = {k: v for k, v in contributions(r).items() if v > 0 and k != "Starting level"}
    top = ", ".join(f"{k} (+{v:.0f})" for k, v in sorted(c.items(), key=lambda kv: -kv[1])[:3])
    return (f"{r.txn} for {r.customer} scored {r.risk:.0f}/100. Biggest reasons: {top or 'none'}. "
            f"The payment was ${r.amount:,.0f} to {r.beneficiary} from {r.country}.")


CHIPS = ["Why is this transaction suspicious?", "Show the customer's last 10 transactions",
         "Find accounts connected to this beneficiary", "Compare current and historical behaviour",
         "Summarize all evidence", "What should I investigate next?"]


def assistant(key, r):
    k = f"chat_{key}"
    ss.setdefault(k, [("assistant", f"Hi! 👋 I'm looking at {r.txn} ({r.customer}). Tap a question or type your own.")])
    cols = st.columns(2)
    for i, ch in enumerate(CHIPS):
        if cols[i % 2].button(ch, key=f"{key}c{i}", width="stretch"):
            ss[k] += [("user", ch), ("assistant", answer(ch, r))]
    with st.container(height=260, border=False):
        for role, msg in ss[k][-6:]:
            st.chat_message(role).write(msg)
    q = st.chat_input("Type your question...", key=f"{key}_in")
    if q:
        ss[k] += [("user", q), ("assistant", answer(q, r))]
        st.rerun()


DECISIONS = [("🚨 Confirm fraud", "Fraud confirmed"), ("✅ Mark legitimate", "Legitimate"),
             ("⬆️ Escalate", "Escalated"), ("🔍 Need more info", "Needs investigation")]


def decide(r, key):
    i = int(r.name)
    ss.notes[i] = st.text_area("Evidence notes (kept in the evidence vault)", ss.notes.get(i, f"{r.reason}. Verify with customer."),
                               key=f"{key}_n{i}", height=90)
    if ss.decisions.get(i):
        callout(f"Your decision is saved: <b>{ss.decisions[i]}</b>. The Learning Engine uses it.", "ok")
    cols = st.columns(2)
    for j, (lbl, val) in enumerate(DECISIONS):
        if cols[j % 2].button(lbl, key=f"{key}_{val}_{i}", width="stretch"):
            ss.decisions[i] = val
            st.toast(f"{val}. The system will learn from this.", icon="✅")
            st.rerun()


def pick_case(key, n=10, default=None):
    ids = list(df[df.risk >= ss.thr_review].sort_values("priority", ascending=False).head(n).index)
    if default is not None and default not in ids:
        ids = [default] + ids
    if not ids:
        st.info("No suspicious payments right now.")
        st.stop()
    labels = [f"{df.txn[i]} · {df.customer[i]} · ${df.amount[i]:,.0f} · risk {df.risk[i]:.0f}" for i in ids]
    ix = ids.index(default) if default in ids else 0
    ss.focus = None
    return df.loc[ids[labels.index(st.selectbox("Choose a case", labels, index=ix, key=f"{key}_sel"))]]


def studio(key):
    r = pick_case(key)
    txt, cls = band(r.risk)
    st.markdown(f'**{r.txn}** · ${r.amount:,.0f} to {r.beneficiary} ({r.country}) &nbsp;<span class="pill {cls}">{txt}</span>',
                unsafe_allow_html=True)
    st.caption(f"Why it was flagged: {r.reason}")
    if st.button("🔎 Open full investigation", key=f"{key}_open"):
        ss.focus = int(r.name)
        st.switch_page(PG["investigate"])
    decide(r, key)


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
        st.markdown(f"""
**Risk level** is a number from 0 (safe) to 100 (very likely fraud).
- 🟢 **0 – {ss.thr_review - 1} Low:** approved automatically
- 🟠 **{ss.thr_review} – {ss.thr_block - 1} Medium:** a person should review it
- 🔴 **{ss.thr_block} – 100 High:** blocked automatically

Use the menu on the left to move between sections. Tap **Dark mode** at the bottom of the menu to change the look.""")

    g = [x for _, x in df.set_index("time").resample("3h")][:-1]
    k = st.columns(4)
    with k[0]: kpi("Transactions checked", "💳", f"{len(df):,}", "all payments reviewed", [len(x) for x in g], BLUE)
    with k[1]: kpi("Suspicious alerts", "⚠️", f"{(df.risk >= ss.thr_review).sum():,}", "need attention or were blocked",
                   [(x.risk >= ss.thr_review).sum() for x in g], RED, good_when_up=False)
    with k[2]: kpi("Money protected", "🛡️", f"${df[df.status == 'Blocked'].amount.sum():,.0f}", "stopped before it left",
                   [x[x.risk >= ss.thr_block].amount.sum() for x in g], GREEN)
    with k[3]: kpi("Detection accuracy", "🎯", "97.8%", "how often the system is right",
                   [96.9, 97.2, 97.1, 97.5, 97.4, 97.8, 97.8, 97.9], PURPLE, delta=0.4)

    k2 = st.columns(3)
    sus = df[df.risk >= ss.thr_review]
    mini(k2[0], "👥 Accounts under investigation", sus.customer.nunique(), PURPLE)
    mini(k2[1], "💰 Potential fraud amount", f"${sus.amount.sum():,.0f}", RED)
    mini(k2[2], "🚩 Payments to flagged accounts", int(df.linked.sum()), AMBER)
    hi = df[df.risk >= ss.thr_block]
    ov, ipn, lk = hi[hi.intl], df.groupby("ip").customer.nunique(), df[df.linked]
    ipn = ipn[ipn >= 3]
    x, y = st.columns([1.5, 1])
    with x, card("🎯 What needs attention now?", "AI priority"):
        for icon, title, text, idx in [
                ("🌍", "Unusual overseas transfers", f"{len(ov)} high-risk overseas payments worth ${ov.amount.sum():,.0f}. "
                 "Each differs from that customer's own history.", ov.priority.idxmax() if len(ov) else None),
                ("🕸️", "Shared devices and IPs", f"{len(ipn)} IP addresses are used by 3 or more customers, a typical fraud-ring signal.",
                 df[df.ip.isin(ipn.index)].priority.idxmax() if len(ipn) else None),
                ("🚩", "Payments to flagged accounts", f"{len(lk)} payments (${lk.amount.sum():,.0f}) went to accounts tied to past fraud.",
                 lk.priority.idxmax() if len(lk) else None)]:
            c1, c2 = st.columns([4, 1.3])
            c1.markdown(f"**{icon} {title}**  \n{text}")
            if idx is not None and c2.button("Investigate", key=f"att_{title}", width="stretch"):
                ss.focus = int(idx)
                st.switch_page(PG["investigate"])
        if st.button("▶ Open the demo scenario (CUST-10999)", key="demo_open", type="primary"):
            ss.focus = int(df[df.customer == "CUST-10999"].priority.idxmax())
            st.switch_page(PG["investigate"])
    with y, card("📡 Live activity"):
        html_table(df.sort_values("time", ascending=False),
                   [("time", "When"), ("txn", "Txn"), ("amount", "Amount"), ("risk", "Risk")], 6, 300)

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
        assistant("home", top_customer()[1])

    with st.expander("🔁 How FraudShield keeps learning"):
        loop_html(f"<center><small>Decisions you gave this session: <b>{len(ss.decisions)}</b></small></center>")


def page_alerts():
    header("Live Alerts", "Payments that need attention right now", "Move the slider to see only the riskiest payments.")
    thr = st.slider("Show payments with a risk level of at least", 0, 100, 70)
    with card("Alerts"):
        html_table(df[df.risk >= thr].sort_values("priority", ascending=False), ALERT_COLS, 30, 520)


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
    with card("🧬 Behavioural digital twin", "Normal vs this payment"):
        twin_view(df.loc[d.risk.idxmax()])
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
        assistant("page", top_customer()[1])


def page_cases():
    header("Case Management", "Review suspicious payments and record your decision",
           "Choose a case, read why it was flagged, then Approve, Block or Escalate. The system learns from your choice.")
    a, b = st.columns([1, 1.4])
    with a, card("🕵️ Review a case", "In progress"):
        studio("cases")
    with b, card("📋 All open cases"):
        c = df[df.risk >= 75].sort_values("risk", ascending=False).head(15).copy()
        c["decision"] = [ss.decisions.get(i, "Open") for i in c.index]
        html_table(c, [("txn", "Txn ID"), ("customer", "Customer"), ("amount", "Amount"), ("reason", "Why flagged"), ("risk", "Risk"),
                       ("decision", "Decision")], 15, 520)


def page_graph():
    header("Connections", "See which accounts, devices, IPs and payees are linked",
           "Pick a customer. The map shows what they share with other customers. Red diamonds are payees tied to past fraud.")
    top = list(df.groupby("customer").risk.mean().sort_values(ascending=False).index[:30])
    c = st.columns([1.2, 1.6])
    cust = c[0].selectbox("Start from customer", top)
    kinds = c[1].multiselect("Show", list(GCOL), default=list(GCOL))
    fig, info = build_graph(cust, kinds or list(GCOL), 520)
    with card("Fraud network"):
        st.plotly_chart(fig, width="stretch")
        sel = st.selectbox("Node details", list(info))
        st.write(info[sel])
    rings = pd.concat([df.groupby(k).agg(customers=("customer", "nunique"), payments=("risk", "size"), avg_risk=("risk", "mean"))
                       .reset_index().rename(columns={k: "entity"}).assign(kind=lab)
                       for k, lab in [("ip", "IP address"), ("device_id", "Device")]])
    with card("Suspected fraud rings", "3+ customers on one IP or device"):
        html_table(rings[rings.customers >= 3].sort_values("avg_risk", ascending=False),
                   [("kind", "Type"), ("entity", "Entity"), ("customers", "Customers"), ("payments", "Payments"),
                    ("avg_risk", "Average risk")], 8, 260)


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
        w = contributions(t)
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
        lk = st.checkbox("Beneficiary linked to past fraud")
        vel = st.slider("Payments made in the last hour", 0, 20, 3)
    with b, card("Result"):
        s = float(score(amt, nd, intl, ng, vel, lk))
        st.plotly_chart(gauge(s, 260), width="stretch")
        st.markdown(f"### {'🚫 Block it' if s >= ss.thr_block else '🔎 Send for review' if s >= ss.thr_review else '✅ Approve'}")
        bd = pd.Series(contributions(pd.Series(dict(amount=amt, new_device=nd, intl=intl, night=ng, velocity=vel, linked=lk))))
        st.plotly_chart(style(px.bar(bd[bd > 0].sort_values(), orientation="h", color_discrete_sequence=[PURPLE],
                                     labels={"value": "Risk points", "index": ""}), 220), width="stretch")


def page_reports():
    header("Reports & Export", "Download data for audits and sharing")
    with card("Summary"):
        st.write(f"**{len(df):,}** payments · **{(df.risk >= ss.thr_review).sum()}** suspicious · **{(df.status == 'Blocked').sum()}** "
                 f"blocked · **${df[df.status == 'Blocked'].amount.sum():,.0f}** protected")
        st.download_button("⬇️ Download full report with decisions and notes (CSV)", df.assign(decision=df.index.map(lambda i: ss.decisions.get(i, "Open")), notes=df.index.map(lambda i: ss.notes.get(i, ""))).to_csv(index=False), "fraud_report.csv", "text/csv")
        html_table(df.sort_values("time", ascending=False), TXN_COLS, 100, 480)


def page_investigate():
    header("Case Investigation", "One suspicious payment, investigated from start to finish",
           "Work through the tabs: report, behaviour, connections, timeline, then your decision. The copilot on the right knows this case.")
    r = pick_case("inv", 25, ss.focus)
    txt, cls = band(r.risk)
    t = st.columns([1.1, 1.8, 1.3])
    with t[0]:
        st.plotly_chart(gauge(r.risk, 190), width="stretch")
    with t[1]:
        st.markdown(f"### {r.txn} <span class='pill {cls}'>{txt}</span>", unsafe_allow_html=True)
        st.markdown(f"**{r.customer}** paid **${r.amount:,.0f}** to **{r.beneficiary}** ({r.country}, {r.device})")
        st.caption(f"Why flagged: {r.reason} · Alert priority {r.priority:.0f}/100")
    with t[2]:
        act = ("Block the payment and call the customer" if cls == "high" else "Hold for a call-back before releasing"
               if cls == "med" else "Allow. No action needed")
        callout(f"<b>Recommended:</b> {act}", {"high": "bad", "med": "warn", "low": "ok"}[cls])
    left, right = st.columns([2.2, 1.3])
    with left:
        t1, t2, t3, t4, t5 = st.tabs(["🧾 AI report", "🧬 Behaviour twin", "🕸️ Connections", "⏱️ Timeline", "✅ Decision"])
        with t1:
            st.markdown(report(r))
            c = pd.Series(contributions(r))
            c = c[c > 0]
            st.plotly_chart(style(px.bar(c.sort_values(), orientation="h", color_discrete_sequence=[PURPLE],
                                         labels={"value": "Risk points", "index": ""}), 260), width="stretch")
            st.caption(f"Points add up to {c.sum():.0f}. The score is capped at 100. These come from the real scoring formula.")
        with t2:
            twin_view(r)
        with t3:
            fig, _ = build_graph(r.customer, list(GCOL), 400)
            st.plotly_chart(fig, width="stretch")
            rel = related(r)
            st.caption(f"{len(rel['ip'])} customers share this IP · {len(rel['dev'])} share this device · "
                       f"{len(rel['ben'])} others paid {r.beneficiary}.")
        with t4:
            st.markdown(timeline_html(r), unsafe_allow_html=True)
        with t5:
            decide(r, "inv")
    with right, card("🤖 Investigation copilot", "Knows this case"):
        assistant(f"inv{r.name}", r)


def page_learning():
    header("Learning Engine", "How investigator decisions improve detection",
           "Confirm fraud or mark legitimate on the case pages. This page turns those decisions into better settings.")
    if st.button("🎲 Add 15 simulated decisions (demo only)"):
        pool = df[df.risk >= ss.thr_review]
        for i in pool.sample(min(15, len(pool)), random_state=len(ss.decisions)).index:
            x = df.loc[i]
            ss.decisions[i] = "Fraud confirmed" if (x.linked or (x.new_device and x.intl)) else "Legitimate"
        st.rerun()
    lab = pd.Series({i: v == "Fraud confirmed" for i, v in ss.decisions.items() if v in ("Fraud confirmed", "Legitimate")},
                    dtype=bool)
    k = st.columns(4)
    mini(k[0], "Decisions recorded", len(ss.decisions), PURPLE)
    mini(k[1], "Confirmed fraud", int(lab.sum()), RED)
    mini(k[2], "False positives", int((~lab).sum()), AMBER)
    mini(k[3], "False-positive rate", f"{(~lab).mean() * 100:.0f}%" if len(lab) else "-", BLUE)
    if lab.nunique() < 2:
        callout("Record at least one <b>Confirm fraud</b> and one <b>Mark legitimate</b> decision to unlock calibration.", "tip")
        loop_html()
        return
    sig = {"New device": df.new_device, "Overseas payment": df.intl, "Late-night activity": df.night,
           "Linked to past fraud": df.linked, "Fast payments": df.velocity >= 7, "Large amount": df.amount > 3000}
    rows = []
    for name, m in sig.items():
        hit = lab[m.loc[lab.index].values]
        rate = hit.mean() * 100 if len(hit) else 0.0
        rows.append({"signal": name, "cases": len(hit), "rate": rate, "action": "Raise weight" if len(hit) >= 2 and rate >= 70
                     else "Lower weight" if len(hit) >= 2 and rate <= 30 else "Keep"})
    rk = df.risk.loc[lab.index]

    def f1(t):
        p = rk >= t
        tp, fp, fn = (p & lab).sum(), (p & ~lab).sum(), (~p & lab).sum()
        return 2 * tp / max(2 * tp + fp + fn, 1)
    best = max(range(40, 96, 5), key=lambda t: (f1(t), -t))
    a, b = st.columns(2)
    with a, card("Which signals predict real fraud?"):
        html_table(pd.DataFrame(rows), [("signal", "Signal"), ("cases", "Reviewed cases"), ("rate", "Confirmed fraud (%)"),
                                        ("action", "Suggested change")], 6, 300)
    with b, card("Threshold calibration"):
        st.markdown(f"Review threshold now **{ss.thr_review}**, suggested **{best}**")
        st.caption(f"Agreement with your decisions (F1): now {f1(ss.thr_review):.2f}, suggested {f1(best):.2f}. "
                   "Based on your decisions this session.")
        c1, c2 = st.columns(2)
        if c1.button("Apply suggestion", type="primary", width="stretch"):
            ss.thr_review, ss.thr_block = best, max(ss.thr_block, best + 10)
            st.rerun()
        if c2.button("Reset to 50 / 80", width="stretch"):
            ss.thr_review, ss.thr_block = 50, 80
            st.rerun()
    with st.expander("🔁 How FraudShield keeps learning"):
        loop_html()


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
    "sim": (page_simulator, "What-If Simulator", "🧪"),
    "learning": (page_learning, "Learning Engine", "🔁"), "investigate": (page_investigate, "Case Investigation", "🔎"), "reports": (page_reports, "Reports & Export", "📄"),
}.items()}

nav = st.navigation({
    "Home": [PG["home"]],
    "Monitor": [PG["alerts"], PG["transactions"], PG["map"]],
    "Customers": [PG["ranking"], PG["behaviour"]],
    "Investigate": [PG["investigate"], PG["assistant"], PG["cases"], PG["graph"], PG["device"]],
    "AI & Analytics": [PG["ml"], PG["learning"], PG["trends"], PG["sim"]],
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
    st.caption("Synthetic demo data. Model-performance figures are demo values.")

nav.run()
