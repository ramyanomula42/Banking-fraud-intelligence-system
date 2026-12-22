BANK_NAME = "FraudNexa"


def inr(v, paise=False):
    """Indian digit grouping: 145000 -> ₹1,45,000."""
    whole, dec = f"{v:.2f}".split(".")
    head, tail = whole[:-3], whole[-3:]
    head = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head)
    return "₹" + (head + "," if head else "") + tail + ("." + dec if paise else "")


DESK_CSS = """
.stApp {background:#F7F8FC;} .block-container {padding-top:.8rem; max-width:1600px;}
[class*="st-key-card_"] {background:#fff; border:1px solid #E5E8F0; border-radius:10px; padding:14px;}
.st-key-queue {background:#fff; border-right:1px solid #E5E8F0; padding:8px;}
[class*="st-key-q_"] button {width:100%; justify-content:flex-start; text-align:left; border-radius:8px;}
[class*="st-key-q_"] button div {justify-content:flex-start; text-align:left;}
[class*="st-key-q_"] button[kind="primary"] {background:#EFF4FF !important; border:1px solid #2563EB !important;
  border-left:4px solid #2563EB !important;}
[class*="st-key-q_"] button[kind="primary"] p {color:#111827 !important;}
[class*="st-key-block_"] button {background:#C62828 !important;} [class*="st-key-block_"] p {color:#fff !important;}
[class*="st-key-esc_"] button {background:#2563EB !important;} [class*="st-key-esc_"] p {color:#fff !important;}
.verdict {background:#F3F1FF; border:1px solid #8B5CF6; border-radius:10px; padding:14px; margin:8px 0;}
.chip {display:inline-block; background:#fff; border:1px solid #DDE1EA; border-radius:6px; padding:2px 9px;
  margin:6px 6px 0 0; font-size:.75rem;}
.gauge {width:130px; height:65px; border-radius:130px 130px 0 0; position:relative; margin:auto;}
.gauge div {position:absolute; left:12px; top:12px; width:106px; height:53px; border-radius:106px 106px 0 0;
  background:#fff; text-align:center; padding-top:14px; font-size:1.6rem; font-weight:800; color:#C62828;}
.bar {height:7px; border-radius:9px; background:#EEF0F5; margin:2px 0 9px;}
.bar i {display:block; height:7px; border-radius:9px;}
"""


def employee_desk():
    light = ":root{" + ";".join(f"--{k}:{v}" for k, v in LIGHT_P.items()) + "}"
    hide = "" if ss.get("show_menu") else "[data-testid='stSidebar'], [data-testid='collapsedControl'] {display:none;}"
    st.markdown(f"<style>{light}{DESK_CSS}{hide}</style>", unsafe_allow_html=True)

    done = {t for t, in db("SELECT txn FROM fb")}
    alerts = df[(df.risk >= THR) & ~df.txn.isin(done)]
    left, main = st.columns([1, 3.6])

    with main:
        a, b, c, d = st.columns([3, 2, .8, .9], vertical_alignment="center")
        search = a.text_input("Search", placeholder="🔍 Search alerts, transaction, customer ID...",
                              label_visibility="collapsed")
        b.markdown(f"🟢 **{escape(PEOPLE.get(ss.user, ss.user))}** · L1 Fraud Investigator")
        c.toggle("☰ Menu", key="show_menu")
        if d.button("↪ Logout", width="stretch"):
            ss.clear()
            st.rerun()
        t_queue, t_stats, t_logs, t_health = st.tabs(
            [f"🔔 Alert Queue ({len(alerts)})", "📈 Analytics", "📋 Audit Logs", "〰️ System Health"])

    if search:
        alerts = alerts[alerts[["txn", "customer"]].apply(
            lambda s: s.str.contains(search, case=False, regex=False)).any(axis=1)]

    with left, st.container(key="queue"):
        st.markdown(f"<div style='display:flex;gap:8px;align-items:center'><img src='{LOGO}' width='36'>"
                    f"<div><b>{BANK_NAME}</b><br><small>Detect · Connect · Protect</small></div></div>",
                    unsafe_allow_html=True)
        st.markdown(f"**Alert Queue ({len(alerts)})**")
        order = st.selectbox("Sort", ["Highest Risk", "Newest", "Largest Amount"],
                             format_func=lambda o: f"Sorted by: {o}", label_visibility="collapsed")
        by = {"Highest Risk": ["risk", "time"], "Newest": ["time"], "Largest Amount": ["amount"]}[order]
        q = alerts.sort_values(by, ascending=False).head(8)
        if q.empty:
            st.success("Alert queue is clear.")
        elif ss.get("pick") not in set(q.txn):
            ss.pick = q.txn.iloc[0]
        for x in q.itertuples():
            mode = x.merchant
            tone = "red" if x.risk >= 80 else "orange"
            label = (f"#FRD-{x.txn.split('-')[-1]}\n\n**{PEOPLE.get(x.customer, x.customer)}**\n\n"
                     f"{inr(x.amount)} • {mode} • {x.time:%H:%M}\n\n"
                     f":{tone}-background[**{x.risk:.0f} {level(x.risk).upper()}**]")
            if st.button(label, key=f"q_{x.txn}", width="stretch",
                         type="primary" if x.txn == ss.pick else "secondary"):
                ss.pick = x.txn
                st.rerun()

    with t_stats:
        st.plotly_chart(style(px.histogram(df, x="risk", nbins=25)), width="stretch")
    with t_logs:
        st.dataframe(pd.DataFrame(db("SELECT at, action, detail FROM audit WHERE user=? ORDER BY rowid DESC LIMIT 100",
                                     (ss.user,)), columns=["When (UTC)", "Action", "Detail"]),
                     hide_index=True, width="stretch")
    with t_health:
        st.metric("Records loaded", len(df))
        st.metric("Latest record", f"{df.time.max():%d %b %Y %H:%M}")
        st.caption(f"Detection version: {MODEL}")

    with t_queue:
        if not q.empty:
            desk_case(q[q.txn == ss.pick].iloc[0])


def desk_case(r):
    ss.focus = r.customer
    pts = sorted(points(r, W).items(), key=lambda p: -p[1])
    name = PEOPLE.get(r.customer, r.customer)
    initials = "".join(w[0] for w in name.split())[:2].upper()
    mode = r.merchant

    with st.container(key="card_head"):
        a, b = st.columns([4, 1])
        a.markdown(f"<span class='chip' style='font-size:1rem'>{escape(initials)}</span> <b style='font-size:1.15rem'>"
                   f"{escape(name)}</b><br><small>Acct ····{r.customer[-4:]} · {case_id(r.customer)}</small><br>"
                   f"<b style='font-size:1.4rem'>{inr(r.amount, True)}</b> &nbsp;<small>{escape(str(mode))} to "
                   f"{escape(str(r.beneficiary))} · {r.time:%I:%M:%S %p}</small>", unsafe_allow_html=True)
        b.markdown(f"<div class='gauge' style='background:conic-gradient(from 270deg at 50% 100%,#D32F2F "
                   f"{r.risk * 1.8:.0f}deg,#EEF0F5 0)'><div>{r.risk:.0f}<small>/100</small></div></div>"
                   f"<div style='text-align:center;color:#C62828;font-size:.75rem'><b>{level(r.risk).upper()} RISK</b>"
                   f"<br>Pending L1 Review</div>", unsafe_allow_html=True)

    takeover = r.new_device and (r.new_payee or r.s_linked)
    verdict = "Suspected Account Takeover (ATO)" if takeover else "Unusual Payment Pattern"
    reasons = ", ".join(k.lower() for k, _ in pts[:4])
    st.markdown(f"<div class='verdict'><b>🤖 Autonomous Agent Verdict: {verdict}</b><br>"
                f"<small>{r.amount / r.usual:.1f}x the usual amount. Signals: {reasons}. "
                f"Recommended action: escalate to manager.</small><br>"
                f"<span class='chip'>Context Agent: {escape(str(r.country))}</span>"
                f"<span class='chip'>Risk Agent: {level(r.risk)} score</span>"
                f"<span class='chip'>Routing Agent: L1 review</span></div>", unsafe_allow_html=True)

    a, b = st.columns([1.15, 1])
    with a, st.container(key="card_wave", height=300):
        st.markdown("**Behavioural Waveform**")
        h = df[(df.customer == r.customer) & (df.time <= r.time)].sort_values("time").tail(30).reset_index(drop=True)
        fig = go.Figure([
            go.Scatter(y=h.usual, name="Normal baseline", line=dict(color="#9CA3AF", dash="dot")),
            go.Scatter(y=h.amount, name="Actual amount", line=dict(color="#D32F2F", shape="spline", smoothing=.6))])
        fig.add_annotation(x=len(h) - 1, y=r.amount, text=f"Anomaly: {inr(r.amount)}", ax=-70, ay=-20)
        fig.update_layout(height=220, margin=dict(l=0, r=0, t=20, b=0), legend=dict(orientation="h"),
                          paper_bgcolor="#fff", plot_bgcolor="#fff", font=dict(color="#111827"))
        fig.update_xaxes(visible=False)
        st.plotly_chart(fig, width="stretch", theme=None)
    with b, st.container(key="card_drivers", height=300):
        st.markdown("**Top AI Risk Drivers**")
        top = pts[:4]
        biggest = max((v for _, v in top), default=1)
        for (k, v), col in zip(top, ["#C62828", "#EF6C00", "#F59E0B", "#FBBF24"]):
            st.markdown(f"<small><b style='color:{col}'>+{v:.0f}</b> {k}</small><div class='bar'>"
                        f"<i style='width:{v / biggest * 100:.0f}%;background:{col}'></i></div>",
                        unsafe_allow_html=True)

    with st.container(key="card_notes"):
        a, b, c = st.columns([3, 1, 1])
        a.markdown("**Investigation Findings & Notes**")
        safe = b.button("Approve (Safe)", key=f"safe_{r.txn}", width="stretch")
        block = c.button("⚠️ Block Account", key=f"block_{r.txn}", width="stretch")
        note = st.text_area("Notes", key=f"note_{r.txn}", label_visibility="collapsed",
                            placeholder="Record what you observed...")
        a, b = st.columns([4, 1.3])
        a.markdown("".join(f"<span class='chip'>{k}</span>" for k, _ in pts[:4]), unsafe_allow_html=True)
        esc = b.button("⬆️ Escalate to Manager", key=f"esc_{r.txn}", width="stretch")

    choice = LEGIT if safe else FRAUD if block else "Escalated" if esc else None
    if choice:
        if not note.strip():
            st.error("Add your notes first.")
        elif can("manager"):
            st.info("Use the Manager Dashboard to decide.")
        else:
            save_decision(r.txn, choice, note, ",".join(k for k in WEIGHTS if r[f"s_{k}"] > 0))
            st.rerun()
    pending = db("SELECT decision, by FROM proposals WHERE txn=?", (r.txn,))
    if pending:
        st.info(f"Waiting for manager: {pending[0][0]} (from {pending[0][1]})")
