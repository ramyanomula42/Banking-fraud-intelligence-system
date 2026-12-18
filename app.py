import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="FraudShield AI", page_icon="🛡️", layout="wide")

INK, PURPLE, RED, GREEN, AMBER, BLUE = "#1F2352", "#6C4DFF", "#F04864", "#17B26A", "#F5A524", "#3B82F6"

st.markdown("""
<style>
.stApp {background: linear-gradient(160deg,#F5F7FF 0%,#FFFFFF 55%,#F3F0FF 100%); color:#1F2352;}
.block-container {padding-top:1.4rem; max-width:1550px;}
header[data-testid="stHeader"] {background:transparent;} #MainMenu, footer {visibility:hidden;}
[data-testid="stSidebar"] {background:#fff; border-right:1px solid #e6e9fb;}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {display:none;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:9px 14px; border-radius:12px; width:100%; margin-bottom:2px;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#F0EDFF;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:linear-gradient(90deg,#6C4DFF,#8B6BFF);}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {color:#fff; font-weight:600;}
[data-testid="stVerticalBlockBorderWrapper"] {background:#fff; border-radius:18px; border:1px solid #e6e9fb !important;
  box-shadow:0 6px 22px rgba(80,70,180,.07);}
.ctitle {font-weight:700; font-size:1.02rem; margin-bottom:4px;}
.tag {background:#E7F8EF; color:#17B26A; font-size:.7rem; padding:2px 8px; border-radius:99px; margin-left:6px;}
.hello {font-size:1.9rem; font-weight:800;} .sub {color:#6b7199; margin-bottom:6px;}
.live {text-align:right; color:#6b7199; font-size:.85rem; padding-top:12px;}
.dot {display:inline-block; width:9px; height:9px; background:#17B26A; border-radius:50%; margin-right:6px;}
.kpi {border-radius:18px; padding:16px 18px; border:1px solid rgba(31,35,82,.05); margin-bottom:10px;}
.kt {font-size:.88rem; color:#4b5180; font-weight:600;} .kv {font-size:2rem; font-weight:800;}
.pill {padding:2px 12px; border-radius:99px; font-size:.75rem; font-weight:700; color:#fff;}
.high {background:#F04864;} .med {background:#F5A524;} .low {background:#17B26A;}
.tile {background:#F6F7FF; border-radius:14px; padding:12px; border:1px solid #e6e9fb; height:100%;}
.tile small {color:#6b7199;} .tile b {display:block; font-size:1.05rem; margin-top:2px;}
.loop {display:flex; align-items:center; justify-content:space-between; gap:6px; margin:10px 0;}
.node {text-align:center; font-size:.8rem; font-weight:600; width:90px;}
.node div {width:58px; height:58px; border-radius:50%; margin:0 auto 6px; display:flex; align-items:center;
  justify-content:center; font-size:1.5rem; background:linear-gradient(135deg,#EDE9FF,#DCD3FF); border:2px solid #6C4DFF;}
.arrow {color:#6C4DFF; font-size:1.4rem;}
.promo {background:linear-gradient(160deg,#EDE9FF,#DDE8FF); border-radius:16px; padding:16px; text-align:center; margin-top:14px;}
</style>""", unsafe_allow_html=True)


# ------------------------------------------------------------------ data
def score(amount, new_device, intl, night, velocity):
    """Single risk formula used by the data, the simulator and the explanations."""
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
        "amount": np.round(rng.lognormal(6.2, 1.2, n), 2),
        "country": c,
        "lat": [places[x][0] + rng.normal(0, 3) for x in c],
        "lon": [places[x][1] + rng.normal(0, 3) for x in c],
        "device": rng.choice(["iPhone", "Android", "Windows PC", "Mac", "Unknown"], n),
        "ip": [f"10.{rng.integers(0, 6)}.{rng.integers(0, 20)}.{rng.integers(1, 30)}" for _ in range(n)],
        "new_device": rng.random(n) < .25, "velocity": rng.integers(1, 10, n)})
    d["intl"] = d.country != "India"
    d["night"] = d.time.dt.hour < 5
    d["risk"] = np.clip(score(d.amount, d.new_device, d.intl, d.night, d.velocity) + rng.normal(0, 4, n), 0, 100).round(0)
    return d


def prepare(d):
    d = d.copy()
    d["status"] = np.where(d.risk >= 80, "Blocked", np.where(d.risk >= 50, "Investigate", "Approved"))
    d["band"] = np.where(d.risk >= 80, "High Risk", np.where(d.risk >= 50, "Suspicious", "Normal"))

    def why(r):
        w = [t for t, f in [("New device", r.new_device), ("International transfer", r.intl),
                            ("Unusual hour", r.night), ("High amount", r.amount > 3000),
                            ("High velocity", r.velocity >= 7)] if f]
        return " + ".join(w) if w else "Normal behaviour"
    d["reason"] = d.apply(why, axis=1)
    return d


df = prepare(load_transactions())
ss = st.session_state
ss.setdefault("decisions", {})


# ------------------------------------------------------------------ helpers
def card(title, tag=None):
    box = st.container(border=True)
    t = f'<span class="tag">{tag}</span>' if tag else ""
    box.markdown(f'<div class="ctitle">{title}{t}</div>', unsafe_allow_html=True)
    return box


def hint(text):
    if ss.get("beginner", True):
        st.info(text, icon="💡")


def header(title, sub, tip=None):
    st.markdown(f'<div class="hello" style="font-size:1.6rem">{title}</div><div class="sub">{sub}</div>',
                unsafe_allow_html=True)
    if tip:
        hint(tip)


def style(fig, h=300):
    fig.update_layout(template="plotly_white", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      height=h, margin=dict(l=8, r=8, t=24, b=8), font=dict(color=INK))
    return fig


def spark(vals, color):
    v = np.array(vals, float)
    pts = " ".join(f"{i * 100 / (len(v) - 1):.1f},{28 - (x - v.min()) / (v.max() - v.min() + 1e-9) * 24:.1f}"
                   for i, x in enumerate(v))
    return (f'<svg viewBox="0 0 100 30" width="100%" height="36" preserveAspectRatio="none">'
            f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/></svg>')


def kpi(title, icon, value, vals, color, bg, good_when_up=True, delta=None):
    pct = delta if delta is not None else (vals[-1] - vals[-2]) / max(abs(vals[-2]), 1e-9) * 100
    up = pct >= 0
    ok = up == good_when_up
    st.markdown(f'<div class="kpi" style="background:{bg}"><div class="kt">{icon} {title}</div>'
                f'<div class="kv">{value}</div><div style="color:{GREEN if ok else RED};font-size:.82rem;font-weight:700">'
                f'{"▲" if up else "▼"} {abs(pct):.1f}% vs previous period</div>{spark(vals, color)}</div>',
                unsafe_allow_html=True)


def band(s):
    return ("High Risk", "high") if s >= 80 else ("Medium Risk", "med") if s >= 50 else ("Low Risk", "low")


def gauge(s, h=220):
    col = GREEN if s < 50 else AMBER if s < 80 else RED
    fig = go.Figure(go.Indicator(mode="gauge+number", value=s, title={"text": "Risk Score (0-100)"},
                                 gauge={"axis": {"range": [0, 100]}, "bar": {"color": col},
                                        "steps": [{"range": [0, 50], "color": "#DFF6EA"},
                                                  {"range": [50, 80], "color": "#FFF0D2"},
                                                  {"range": [80, 100], "color": "#FFDADF"}]}))
    return style(fig, h)


def world_map(d, h=340):
    fig = px.scatter_geo(d, lat="lat", lon="lon", color="band", size="risk", hover_name="country",
                         hover_data={"risk": True, "amount": ":,.0f", "lat": False, "lon": False, "band": False},
                         color_discrete_map={"Normal": BLUE, "Suspicious": AMBER, "High Risk": RED},
                         category_orders={"band": ["Normal", "Suspicious", "High Risk"]})
    fig.update_geos(bgcolor="rgba(0,0,0,0)", landcolor="#E4E8FF", oceancolor="#F5F7FF", showcountries=True,
                    countrycolor="#ffffff", showframe=False, projection_type="natural earth")
    fig.update_layout(legend=dict(orientation="h", y=-0.05, title=""))
    return style(fig, h)


def network(n=8, h=300):
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x, y = np.cos(ang), np.sin(ang)
    kinds = {"Related Account": BLUE, "Shared Device": PURPLE, "Common IP": GREEN, "Suspicious Entity": RED}
    fig = go.Figure()
    for xi, yi in zip(x, y):
        fig.add_trace(go.Scatter(x=[0, xi], y=[0, yi], mode="lines", line=dict(color="#C9CEF5", width=2),
                                 hoverinfo="skip", showlegend=False))
    for i, (k, c) in enumerate(kinds.items()):
        idx = list(range(i, n, 4))
        fig.add_trace(go.Scatter(x=x[idx], y=y[idx], mode="markers", name=k, marker=dict(size=18, color=c)))
    fig.add_trace(go.Scatter(x=[0], y=[0], mode="markers+text", text=["⚠"], name="Fraud hub",
                             marker=dict(size=38, color=RED)))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return style(fig, h)


def table(d, n=10):
    st.dataframe(d.head(n)[["time", "customer", "amount", "country", "risk", "reason", "status"]], hide_index=True,
                 width="stretch",
                 column_config={"risk": st.column_config.ProgressColumn("Risk", min_value=0, max_value=100, format="%d"),
                                "amount": st.column_config.NumberColumn("Amount", format="$%.0f"),
                                "time": st.column_config.DatetimeColumn("Time", format="DD MMM, HH:mm"),
                                "reason": "Why flagged"})


def top_customer():
    cid = df.groupby("customer").risk.mean().idxmax()
    d = df[df.customer == cid].sort_values("time")
    return cid, d.sort_values("risk", ascending=False).iloc[0], d


def answer(q):
    q = q.lower()
    cid, r, _ = top_customer()
    if "related" in q:
        n = df[(df.device == r.device) & (df.country == r.country)].customer.nunique()
        return f"{n} accounts share the same device type and country as {cid}. Open Graph Analysis to see the links."
    if "action" in q:
        return ("Recommended: 1) Block or hold the transfer, 2) contact the customer to verify, "
                "3) log your decision in Investigation Studio so the model learns from it.")
    return (f"{cid} was flagged (risk {r.risk:.0f}/100) because of: {r.reason}. "
            f"The amount was ${r.amount:,.0f} from {r.country}.")


def assistant(key):
    k = f"chat_{key}"
    ss.setdefault(k, [("assistant", "Hi! 👋 I'm your FraudShield assistant. Tap a question or type your own.")])
    for i, ch in enumerate(["Why is this transaction risky?", "Show me related accounts", "Explain this alert",
                            "What actions can I take?"]):
        if st.button(ch, key=f"{key}c{i}", width="stretch"):
            ss[k] += [("user", ch), ("assistant", answer(ch))]
    with st.container(height=230):
        for role, msg in ss[k][-6:]:
            st.chat_message(role).write(msg)
    q = st.chat_input("Type your question...", key=f"{key}_in")
    if q:
        ss[k] += [("user", q), ("assistant", answer(q))]
        st.rerun()


def studio(key):
    a = df[df.risk >= 50].sort_values("risk", ascending=False).head(10).reset_index()
    labels = [f"{r.customer} · ${r.amount:,.0f} · risk {r.risk:.0f}" for r in a.itertuples()]
    sel = st.selectbox("Choose a case", labels, key=f"{key}_sel")
    r = a.iloc[labels.index(sel)]
    txt, cls = band(r.risk)
    st.markdown(f'**${r.amount:,.0f}** · {r.country} <span class="pill {cls}">{txt}</span>', unsafe_allow_html=True)
    st.caption(f"Why flagged: {r.reason}")
    st.text_area("Investigation notes", f"{r.reason}. Verify with customer.", key=f"{key}_n", height=80)
    cur = ss.decisions.get(int(r["index"]))
    if cur:
        st.success(f"Decision recorded: {cur}")
    c = st.columns(3)
    for col, (lbl, val) in zip(c, [("Approve", "Approved"), ("Block", "Blocked"), ("Escalate", "Escalated")]):
        if col.button(lbl, key=f"{key}_{lbl}", width="stretch"):
            ss.decisions[int(r["index"])] = val
            st.toast(f"{val}. Feedback sent to the learning loop.", icon="✅")
            st.rerun()


def loop_html(extra=""):
    steps = [("💬", "Investigator Feedback"), ("🧠", "Pattern Learning"), ("🔄", "Model Update"),
             ("🛡️", "Improved Detection")]
    h = '<div class="loop">' + '<span class="arrow">→</span>'.join(
        f'<div class="node"><div>{i}</div>{t}</div>' for i, t in steps) + "</div>"
    st.markdown(h + extra, unsafe_allow_html=True)


# ------------------------------------------------------------------ pages
def page_overview():
    l, r = st.columns([3, 1.3])
    l.markdown('<div class="hello">Hello, Fraud Investigator! 👋</div>'
               '<div class="sub">Your AI-powered fraud intelligence command centre</div>', unsafe_allow_html=True)
    r.markdown(f'<div class="live"><span class="dot"></span><b>Live</b> · Last updated {df.time.max():%d %b %Y, %H:%M}</div>',
               unsafe_allow_html=True)
    hint("Start here. The four cards show overall health. Red = needs attention, green = protected. "
         "The map shows where risky activity is; the assistant on the right answers questions in plain English.")

    g = [x for _, x in df.set_index("time").resample("3h")][:-1]
    k = st.columns(4)
    with k[0]: kpi("Total Transactions", "💳", f"{len(df):,}", [len(x) for x in g], BLUE, "#E8F0FF")
    with k[1]: kpi("Suspicious Alerts", "⚠️", f"{(df.risk >= 50).sum():,}", [(x.risk >= 50).sum() for x in g],
                   RED, "#FFE8EC", good_when_up=False)
    with k[2]: kpi("Fraud Blocked", "🛡️", f"${df[df.status == 'Blocked'].amount.sum():,.0f}",
                   [x[x.risk >= 80].amount.sum() for x in g], GREEN, "#E3F7EC")
    with k[3]: kpi("Model Accuracy", "🎯", "97.8%", [96.9, 97.2, 97.1, 97.5, 97.4, 97.8, 97.8, 97.9], PURPLE,
                   "#EEE9FF", delta=0.4)

    c1, c2, c3 = st.columns([1.5, 1.2, 1.05])
    with c1, card("🌍 Real-Time Fraud Heatmap", "Live"):
        st.plotly_chart(world_map(df), width="stretch")
        hi = df[df.band == "High Risk"].sort_values("time").iloc[-1]
        st.warning(f"Latest high-risk activity: {hi.country} · ${hi.amount:,.0f} · {hi.time:%H:%M}", icon="🚨")
    with c2, card("🧬 Customer Behaviour Twin"):
        cid, r0, d = top_customer()
        t1, t2, t3 = st.tabs(["Overview", "Spending", "Risk timeline"])
        with t1:
            txt, cls = band(r0.risk)
            st.markdown(f"**Customer ID:** `{cid}` &nbsp;<span class='pill {cls}'>{txt}</span>", unsafe_allow_html=True)
            st.plotly_chart(gauge(r0.risk), width="stretch")
            for lab, on, ok in [("New device", r0.new_device, "Known device"), ("International transaction", r0.intl, "Domestic"),
                                ("Unusual hour", r0.night, "Normal hours"), ("High velocity", r0.velocity >= 7, "Normal speed")]:
                st.markdown(f"{'⚠️' if on else '✅'} {lab if on else ok}")
        with t2:
            st.plotly_chart(style(px.bar(d, x="time", y="amount", color_discrete_sequence=[PURPLE])), width="stretch")
        with t3:
            st.plotly_chart(style(px.area(d, x="time", y="risk", color_discrete_sequence=[RED])), width="stretch")
    with c3, card("🤖 FraudShield AI Assistant", "Beta"):
        assistant("ov")

    c4, c5, c6 = st.columns([1, 1.5, 1.1])
    with c4, card("🕸️ Fraud Network Graph"):
        st.plotly_chart(network(8, 270), width="stretch")
    with c5, card("🔔 Recent Alerts"):
        q = st.text_input("Search customer or country", placeholder="e.g. CUST-10432 or Germany", label_visibility="collapsed")
        a = df[df.risk >= 70].sort_values("time", ascending=False)
        if q:
            a = a[a.customer.str.contains(q, case=False) | a.country.str.contains(q, case=False)]
        table(a, 6)
    with c6, card("🕵️ Investigation Studio", "In progress"):
        studio("ov")

    c7, c8 = st.columns([1.2, 1.6])
    last, prev = df[df.time > df.time.max() - pd.Timedelta("12h")], df[df.time <= df.time.max() - pd.Timedelta("12h")]
    chg = (last.risk.mean() - prev.risk.mean()) / prev.risk.mean() * 100
    hi = df[df.risk >= 80]
    fac = {"International transfers": hi.intl.sum(), "New devices": hi.new_device.sum(),
           "Night-time activity": hi.night.sum(), "High velocity": (hi.velocity >= 7).sum()}
    with c7, card("💡 Fraud Detection Insights"):
        st.markdown(
            f'<div style="display:flex;gap:8px"><div class="tile"><small>Top risk factor</small><b>{max(fac, key=fac.get)}</b></div>'
            f'<div class="tile"><small>Average risk trend</small><b style="color:{RED if chg > 0 else GREEN}">'
            f'{"↑" if chg > 0 else "↓"} {abs(chg):.0f}%</b><small>last 12h</small></div>'
            f'<div class="tile"><small>Common pattern</small><b>{hi.reason.mode().iloc[0]}</b></div></div>',
            unsafe_allow_html=True)
    with c8, card("🔁 FDE Learning Loop"):
        loop_html(f"<center><small>Decisions fed back to the model this session: <b>{len(ss.decisions)}</b></small></center>")


def page_transactions():
    header("Transaction Analysis", "Search, filter and review every transaction",
           "Use the filters to narrow the list. Higher risk numbers mean more suspicious.")
    c = st.columns(3)
    cs = c[0].multiselect("Country", sorted(df.country.unique()))
    stt = c[1].multiselect("Status", ["Approved", "Investigate", "Blocked"])
    amt = c[2].slider("Minimum amount ($)", 0, int(df.amount.max()), 0)
    d = df[df.amount >= amt]
    d = d[d.country.isin(cs)] if cs else d
    d = d[d.status.isin(stt)] if stt else d
    with card(f"{len(d)} transactions match"):
        st.plotly_chart(style(px.histogram(d, x="amount", nbins=40, color_discrete_sequence=[PURPLE])), width="stretch")
        table(d.sort_values("time", ascending=False), 25)


def page_ml():
    header("Machine Learning", "How well the model performs, and why it flags transactions",
           "Precision = how many flagged items were truly fraud. Recall = how much real fraud we caught.")
    k = st.columns(4)
    for col, (t, v, bg) in zip(k, [("Accuracy", "97.8%", "#EEE9FF"), ("Precision", "94.1%", "#E8F0FF"),
                                   ("Recall", "91.6%", "#E3F7EC"), ("F1 score", "92.8%", "#FFF3DC")]):
        col.markdown(f'<div class="kpi" style="background:{bg}"><div class="kt">{t}</div><div class="kv">{v}</div></div>',
                     unsafe_allow_html=True)
    a, b = st.columns(2)
    with a, card("Why was a transaction flagged? (Explainable AI)"):
        t = df.sort_values("risk", ascending=False).iloc[0]
        w = {"New device": 25 * t.new_device, "International": 20 * t.intl, "Night time": 12 * t.night,
             "Amount": min(t.amount / 600, 25), "Velocity": t.velocity * 3, "Base risk": 10}
        s = pd.Series(w).sort_values()
        st.plotly_chart(style(px.bar(s, orientation="h", color_discrete_sequence=[PURPLE])), width="stretch")
        st.caption(f"{t.customer}: each bar shows how many risk points that factor added (total {t.risk:.0f}).")
    with b, card("Confusion matrix (demo values)"):
        st.plotly_chart(style(px.imshow([[9420, 130], [95, 355]], text_auto=True, x=["Predicted legit", "Predicted fraud"],
                                        y=["Actually legit", "Actually fraud"], color_continuous_scale="Purples")),
                        width="stretch")


def page_graph():
    header("Graph Analysis", "Accounts, devices and IPs connected to a suspicious entity",
           "Red hub = suspicious entity. Lines show shared devices, IPs or related accounts.")
    with card("Fraud network"):
        st.plotly_chart(network(12, 520), width="stretch")


def page_behaviour():
    header("Behavioural Profiling", "Is this customer acting normally?",
           "We compare a customer's recent activity with their usual pattern.")
    cust = st.selectbox("Customer", sorted(df.customer.unique()))
    d = df[df.customer == cust].sort_values("time")
    a, b = st.columns(2)
    with a, card("Risk over time"):
        st.plotly_chart(style(px.area(d, x="time", y="risk", color_discrete_sequence=[RED])), width="stretch")
    with b, card("Spending over time"):
        st.plotly_chart(style(px.bar(d, x="time", y="amount", color_discrete_sequence=[PURPLE])), width="stretch")
    table(d.sort_values("time", ascending=False), 10)


def page_simulator():
    header("Fraud Simulator", "Try a made-up transaction and see how the model reacts",
           "Change the inputs on the left. The risk score updates instantly.")
    a, b = st.columns(2)
    with a, card("Transaction details"):
        amt = st.number_input("Amount ($)", 0.0, 1e6, 5000.0, step=100.0)
        nd, intl = st.checkbox("New device", True), st.checkbox("International", True)
        ng = st.checkbox("Night time (12am-5am)")
        vel = st.slider("Transactions in the last hour", 0, 20, 3)
    with b, card("Result"):
        s = float(score(amt, nd, intl, ng, vel))
        st.plotly_chart(gauge(s, 260), width="stretch")
        st.markdown(f"### {'🚫 Block' if s >= 80 else '🔎 Investigate' if s >= 50 else '✅ Approve'}")


def page_investigation():
    header("Investigation Assistant", "Ask questions, then decide", "Tap a suggested question or type your own.")
    a, b = st.columns([1.2, 1])
    with a, card("🤖 AI Assistant"):
        assistant("inv")
    with b, card("🕵️ Investigation Studio"):
        studio("inv")


def page_risk():
    header("Advanced Risk Analytics", "When and where risk concentrates",
           "Darker squares in the heatmap mean higher average risk at that day and hour.")
    d = df.assign(hour=df.time.dt.hour, day=df.time.dt.day_name())
    a, b = st.columns(2)
    with a, card("Risk score distribution"):
        st.plotly_chart(style(px.histogram(d, x="risk", nbins=25, color_discrete_sequence=[RED])), width="stretch")
    with b, card("Average risk by day and hour"):
        st.plotly_chart(style(px.imshow(d.pivot_table(index="day", columns="hour", values="risk"),
                                        color_continuous_scale="Purples", aspect="auto")), width="stretch")


def page_alerts():
    header("Real-Time Fraud Alerts", "Transactions that need attention now", "Drag the slider to change how strict the list is.")
    thr = st.slider("Show alerts with risk of at least", 0, 100, 70)
    with card("Alerts"):
        table(df[df.risk >= thr].sort_values("risk", ascending=False), 30)


def page_device():
    header("Device & IP Intelligence", "Devices and IP addresses linked to risk",
           "An IP used by many customers can mean a fraud ring.")
    a, b = st.columns(2)
    with a, card("Average risk by device"):
        st.plotly_chart(style(px.bar(df.groupby("device").risk.mean().reset_index(), x="device", y="risk",
                                     color_discrete_sequence=[PURPLE])), width="stretch")
    with b, card("IPs shared by several customers"):
        g = df.groupby("ip").agg(customers=("customer", "nunique"), avg_risk=("risk", "mean")).round(0).reset_index()
        st.dataframe(g[g.customers > 1].sort_values("customers", ascending=False), hide_index=True, width="stretch")


def page_geo():
    header("Geographical Fraud Analysis", "Where fraud happens", "Bigger and redder dots mean higher risk.")
    with card("Global heatmap"):
        st.plotly_chart(world_map(df, 480), width="stretch")
    g = df.groupby("country").agg(transactions=("risk", "size"), avg_risk=("risk", "mean")).round(1).reset_index()
    st.dataframe(g.sort_values("avg_risk", ascending=False), hide_index=True, width="stretch")


def page_scoring():
    header("Customer Risk Scoring", "Customers ranked by average risk")
    g = df.groupby("customer").agg(transactions=("risk", "size"), avg_risk=("risk", "mean"), max_risk=("risk", "max"),
                                   total=("amount", "sum")).round(1).reset_index().sort_values("avg_risk", ascending=False)
    with card("Ranking"):
        st.dataframe(g, hide_index=True, width="stretch",
                     column_config={"avg_risk": st.column_config.ProgressColumn("Avg risk", min_value=0, max_value=100)})


def page_cases():
    header("Fraud Case Management", "Review open cases and record a decision",
           "Pick a decision in the last column. Your choices go back to the learning loop.")
    c = df[df.risk >= 75].sort_values("risk", ascending=False).head(15)[["customer", "amount", "country", "risk", "reason"]].copy()
    c["decision"] = [ss.decisions.get(i, "Open") for i in c.index]
    with card("Open cases"):
        e = st.data_editor(c, hide_index=True, width="stretch", disabled=["customer", "amount", "country", "risk", "reason"],
                           column_config={"decision": st.column_config.SelectboxColumn(
                               "Decision", options=["Open", "Approved", "Blocked", "Escalated"])})
        for i, v in zip(c.index, e.decision):
            if v != "Open":
                ss.decisions[i] = v


def page_reports():
    header("Reports & Data Export", "Download data for audits and sharing")
    with card("Summary"):
        st.write(f"**{len(df):,}** transactions · **{(df.risk >= 50).sum()}** suspicious · "
                 f"**{(df.status == 'Blocked').sum()}** blocked · **${df[df.status == 'Blocked'].amount.sum():,.0f}** protected")
        st.download_button("⬇️ Download full report (CSV)", df.to_csv(index=False), "fraud_report.csv", "text/csv")
        st.dataframe(df.drop(columns=["lat", "lon"]), hide_index=True, width="stretch")


PAGES = {
    "🏠 Command Centre": page_overview, "💳 Transaction Analysis": page_transactions,
    "🧠 Machine Learning": page_ml, "🕸️ Graph Analysis": page_graph,
    "👤 Behavioural Profiling": page_behaviour, "🧪 Fraud Simulator": page_simulator,
    "🕵️ Investigation Assistant": page_investigation, "📊 Advanced Risk Analytics": page_risk,
    "🚨 Real-Time Fraud Alerts": page_alerts, "📱 Device & IP Intelligence": page_device,
    "🌍 Geographical Fraud Analysis": page_geo, "🎯 Customer Risk Scoring": page_scoring,
    "📁 Fraud Case Management": page_cases, "📄 Reports & Data Export": page_reports,
}

with st.sidebar:
    st.markdown("### 🛡️ FraudShield AI\n<span style='color:#6b7199;font-size:.85rem'>Detect · Understand · Prevent</span>",
                unsafe_allow_html=True)
    page = st.radio("Navigation", list(PAGES), label_visibility="collapsed")
    st.toggle("Beginner-friendly tips", True, key="beginner")
    st.caption(f"Loaded transactions: {len(df)}")
    st.markdown('<div class="promo">🚀<br><b>Stay Ahead of Fraud!</b><br><small>Powered by Forward Deployed Engineering</small></div>',
                unsafe_allow_html=True)

PAGES[page]()
