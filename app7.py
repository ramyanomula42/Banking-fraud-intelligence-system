"""Run beside your app:  python update_app.py app.py   ->   writes app_updated.py"""
import sys
from pathlib import Path

CSS = r'''CSS += """
[data-testid="stToolbarActions"], [data-testid="stToolbarActionButton"], [data-testid="stAppDeployButton"],
.stDeployButton, [data-testid="stMainMenu"] {display:none !important;}
/* keep icons and native widgets readable even if the device uses a dark theme */
header[data-testid="stHeader"] button, [data-testid="stSidebarCollapseButton"] *, [data-testid="stExpandSidebarButton"] *,
[data-testid="stIconMaterial"], [data-testid="stWidgetLabel"] *, [data-testid="stMetric"] *, [data-testid="stTooltipIcon"] *,
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary *, [data-testid="stNumberInput"] button,
[data-baseweb="input"] button, [data-baseweb="input"] svg, [data-baseweb="select"] svg, [data-baseweb="tag"] *,
[data-testid="stTable"] *, [data-testid="stSidebarNavLink"] span, [data-baseweb="calendar"] * {color:var(--ink) !important;}
.stDownloadButton button, [data-testid="stPopover"] button, [data-testid="stFileUploaderDropzone"],
[data-testid="stFileUploaderDropzone"] button, [data-testid="stNumberInput"] button, [data-testid="stExpander"] summary,
[data-testid="stPopoverBody"], [data-baseweb="calendar"] {background:var(--card) !important; color:var(--ink) !important;}
[data-testid="stFileUploaderDropzone"] * {color:var(--ink) !important;}
[data-testid="stSidebarNavLink"][aria-current="page"] span {color:#fff !important;}
/* employee workbench */
[class*="st-key-qc_"] {position:relative;}
[class*="st-key-qb_"] {position:absolute !important; inset:0; width:100% !important; height:100% !important; opacity:0;}
[class*="st-key-qb_"] * {width:100% !important; height:100% !important;}
.qc {background:var(--card); border:1px solid var(--line); border-radius:8px; padding:8px 10px; font-size:.78rem;}
.qc.on {background:#3B82F61F; border:1px solid #3B82F6; border-left:4px solid #2563EB;}
.badge {display:inline-block; border-radius:5px; padding:1px 7px; font-size:.68rem; font-weight:700; margin-right:5px;}
.b-Critical {background:#F0486428; color:#DC2626;} .b-High {background:#F0486418; color:#DC2626;}
.b-Medium, .b-Low {background:#F5A52428; color:#B45309;}
.panel {background:var(--card); border:1px solid var(--line); border-radius:10px; padding:12px 14px; margin-bottom:8px;}
"""
'''

DESK = r'''def inr(v, paise=False):
    """Indian digit grouping, for example 1,45,000."""
    whole, dec = f"{v:.2f}".split(".")
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return "₹" + ",".join(groups + [tail]) + (f".{dec}" if paise else "")


def page_desk():
    if ss.role == "employee" and not ss.get("menu"):
        st.markdown("<style>[data-testid='stSidebar'], [data-testid='stExpandSidebarButton'], "
                    "[data-testid='collapsedControl'] {display:none !important;}</style>", unsafe_allow_html=True)
    done = {t for t, in db("SELECT txn FROM fb")}
    alerts = df[(df.risk >= THR) & ~df.txn.isin(done)]
    name_of = lambda c: PEOPLE.get(c, c)
    fid = lambda t: "#FRD-" + t[-4:]

    left, main = st.columns([1, 3.6])
    with main:
        a, b, c, d, e = st.columns([4, 2.6, .7, 1.1, .6])
        find = a.text_input("Search", placeholder="🔍 Search alerts, transaction hash, customer ID...",
                            label_visibility="collapsed").strip().lower()
        b.markdown(f"<div class='panel' style='padding:7px 10px;font-size:.8rem'><span class='dot'></span>"
                   f"<b>{escape(ss.user)}</b> · L1 Fraud Investigator</div>", unsafe_allow_html=True)
        with c.popover("🔔"):
            st.write(f"{len(alerts)} alerts waiting for review")
        if d.button("↪ Logout", width="stretch"):
            ss.clear()
            st.rerun()
        if ss.role == "employee" and e.button("☰", help="Show or hide the other pages"):
            ss.menu = not ss.get("menu")
            st.rerun()

    with left:
        st.markdown(f"<div style='display:flex;gap:8px;align-items:center'><img src='{LOGO}' width='36'><div>"
                    "<b>Acme Bank FraudOps</b><br><small>AI Threat Detection &amp; Response</small></div></div><hr style='margin:8px 0'>"
                    f"<b>Alert Queue ({len(alerts)})</b>", unsafe_allow_html=True)
        x, y = st.columns([3.5, 1])
        order = x.selectbox("Sort", ["Highest Risk", "Newest", "Highest Amount"], label_visibility="collapsed",
                            format_func=lambda s: f"Sorted by: {s}")
        with y.popover("🔍"):
            only = st.text_input("Filter queue").strip().lower()
        by = {"Highest Risk": ["risk", "time"], "Newest": ["time"], "Highest Amount": ["amount"]}[order]
        q = alerts.sort_values(by, ascending=False)
        for term in filter(None, (find, only)):
            text = q.txn + " " + q.txn.map(fid) + " " + q.customer + " " + q.customer.map(name_of) + " " + q.beneficiary
            q = q[text.str.lower().str.contains(term, regex=False)]
        q = q.head(20)
        if q.empty:
            st.success("Alert queue is clear." if alerts.empty else "No alerts match.")
            return
        sel = ss.get("pick") if ss.get("pick") in set(q.txn) else q.txn.iloc[0]
        with st.container(height=620, border=False):
            for row in q.itertuples():
                with st.container(key=f"qc_{row.txn}"):
                    extra = "Behavioral Anomaly" if row.s_anomaly else ""
                    st.markdown(f"<div class='qc {'on' if row.txn == sel else ''}'><small>{fid(row.txn)}</small><br>"
                                f"<b>{escape(name_of(row.customer))}</b><br>{inr(row.amount)} · {escape(str(row.merchant))} · "
                                f"{row.time:%I:%M %p}<br><span class='badge b-{level(row.risk)}'>{row.risk:.0f} "
                                f"{level(row.risk).upper()}</span><small>{extra}</small></div>", unsafe_allow_html=True)
                    if st.button(f"Open {row.txn}", key=f"qb_{row.txn}"):
                        ss.pick = row.txn
                        st.rerun()

    r = q[q.txn == sel].iloc[0]
    ss.focus = r.customer
    own = df[(df.customer == r.customer) & (df.time <= r.time)].sort_values("time")
    pts = sorted(points(r, W).items(), key=lambda p: -p[1])
    pending = db("SELECT decision, by FROM proposals WHERE txn=?", (r.txn,))
    ato = bool(r.new_device and (r.intl or r.new_payee))
    verdict = "Suspected Account Takeover (ATO)" if ato else "Suspicious Payment"
    city = {"CUST-10417": "Bengaluru, IN", "CUST-10422": "Mumbai, IN", "CUST-10431": "Delhi, IN"}.get(r.customer, "India")
    status = "Awaiting Manager" if pending else "Auto-Held (Pending L1 Review)" if r.risk >= 80 else "Pending L1 Review"

    with main:
        t_queue, t_stats, t_log, t_health = st.tabs([f"🔔 Alert Queue ({len(alerts)})", "📊 Analytics",
                                                     "🧾 Audit Logs", "📈 System Health"])
    with t_queue:
        initials = "".join(w[0] for w in name_of(r.customer).split())[:2]
        st.markdown(
            f"<div class='panel' style='display:flex;justify-content:space-between;align-items:center;gap:10px'><div>"
            f"<span class='badge' style='background:var(--card2);font-size:.9rem;padding:8px'>{escape(initials)}</span>"
            f"<b style='font-size:1.15rem'>{escape(name_of(r.customer))}</b><br><small>Acct ····{r.customer[-4:]} · Savings · {city} · "
            f"KYC Verified (PAN &amp; Aadhaar), demo profile</small><br><b style='font-size:1.3rem'>{inr(r.amount, True)}</b> "
            f"<small>{escape(str(r.merchant))} to {escape(str(r.beneficiary))} · {r.time:%I:%M:%S %p}</small></div>"
            f"<div style='text-align:center'><svg width='130' height='72' viewBox='0 0 120 66'>"
            f"<path d='M10 60 A50 50 0 0 1 110 60' fill='none' stroke='#8884' stroke-width='9'/>"
            f"<path d='M10 60 A50 50 0 0 1 110 60' fill='none' stroke='#DC2626' stroke-width='9' stroke-dasharray='{r.risk * 1.5708:.0f} 200'/>"
            f"<text x='60' y='48' text-anchor='middle' font-size='22' font-weight='800' fill='#DC2626'>{r.risk:.0f}"
            f"<tspan font-size='10'>/100</tspan></text><text x='60' y='61' text-anchor='middle' font-size='8' fill='#DC2626'>"
            f"{level(r.risk).upper()} RISK</text></svg><br><span class='badge b-High'>{status}</span></div></div>",
            unsafe_allow_html=True)

        chips = [f"Context Agent: {len(own) - 1} Payment Baseline",
                 f"Risk Agent: {'High Anomaly Score' if r.s_anomaly else 'Rule Signals'}",
                 f"Routing Agent: {'Auto-Held' if r.risk >= 80 else 'Review'}"]
        reasons = ", ".join(k.lower() for k, _ in pts[:4])
        st.markdown(
            f"<div class='panel' style='border-color:#8B5CF6;background:#8B5CF61A'><b>🤖 Autonomous Agent Verdict: {verdict}</b><br>"
            f"<span style='font-size:.88rem'>Triage Agent Verdict: {verdict}. {r.amount / r.usual:.1f}x the usual amount, with {reasons}. "
            f"Recommended Action: Escalate to Manager.</span><br>"
            + "".join(f"<span class='badge' style='background:var(--card);border:1px solid var(--line)'>{c}</span>" for c in chips)
            + "</div>", unsafe_allow_html=True)

        wave, drivers = st.columns([1.1, 1])
        with wave, st.container(border=True):
            st.markdown("**Behavioral Biometrics Waveform** (simulated)")
            rng = np.random.default_rng(int(r.txn.split("-")[-1]))
            base, now = 45 + rng.normal(0, 3, 70), 47 + rng.normal(0, 7, 70)
            peak = 112 if r.risk >= 80 else int(45 + r.risk * .4)
            now[34] = peak
            fig = go.Figure([go.Scatter(y=base, name="Normal Baseline (45 WPM)", line=dict(color="#94A3B8", dash="dot")),
                             go.Scatter(y=now, name=f"Current Session ({peak} WPM)", line=dict(color="#E5484D"))])
            fig.add_annotation(x=34, y=peak, text=f"Anomaly: Erratic Typing Burst ({peak} WPM)" if r.risk >= 80 else f"Peak {peak} WPM")
            fig.update_xaxes(visible=False)
            fig.update_yaxes(visible=False)
            style(fig, 210).update_layout(legend=dict(orientation="h", y=-.05))
            st.plotly_chart(fig, width="stretch", key="desk_wave")
        with drivers, st.container(border=True):
            st.markdown("**Top AI Risk Drivers (Feature Attribution)**")
            total = sum(v for _, v in pts) or 1
            bars = ""
            for (k, v), col in zip(pts[:4], ["#DC2626", "#F97316", "#F59E0B", "#FBBF24"]):
                pc = v / total * 100
                bars += (f"<div style='font-size:.8rem;margin-top:9px'><b style='color:{col}'>+{pc:.0f}%</b> {k}"
                         f"<span style='float:right'>{pc:.0f}%</span><div style='height:6px;background:#8883;border-radius:4px'>"
                         f"<div style='height:6px;width:{pc:.0f}%;background:{col};border-radius:4px'></div></div></div>")
            rest = sum(v for _, v in pts[4:]) / total * 100
            st.markdown(bars + f"<small>Other signals: +{rest:.0f}%</small>", unsafe_allow_html=True)

        with st.container(border=True):
            h, ok, block = st.columns([3, 1.1, 1.1])
            h.markdown("**Investigation Findings & Notes**")
            approve = ok.button("Approve (Safe)", key=f"ok_{r.txn}", width="stretch")
            stop = block.button("⚠️ Block Account", key=f"block_{r.txn}", type="primary", width="stretch")
            st.markdown("<style>[class*='st-key-block_'] button {background:#C62828 !important;}"
                        "[class*='st-key-up_'] button {background:#2563EB !important;}</style>", unsafe_allow_html=True)
            note = st.text_input("Notes", key=f"note_{r.txn}", label_visibility="collapsed",
                                 placeholder=f"Observed {reasons} on this payment...")
            tags = [t for t, on in [("Potential ATO", ato), ("New Device", r.new_device), ("Overseas Payment", r.intl),
                                    ("High Value Transfer", r.amount >= 100000)] if on]
            t1, t2 = st.columns([3, 1.4])
            t1.markdown("".join(f"<span class='badge' style='background:var(--card2)'>{t}</span>" for t in tags),
                        unsafe_allow_html=True)
            up = t2.button("↑ Escalate to Manager", key=f"up_{r.txn}", type="primary", width="stretch")
            if pending:
                st.info(f"Waiting for manager: {pending[0][0]} (from {pending[0][1]})")
            val = LEGIT if approve else FRAUD if stop else "Escalated" if up else None
            if val:
                if not note.strip():
                    st.error("Add your notes first.")
                elif can("manager"):
                    st.info("Use the Manager Dashboard to decide.")
                else:
                    save_decision(r.txn, val, note, "")
                    st.rerun()

    with t_stats:
        st.bar_chart(alerts.risk.map(level).value_counts())
        st.metric("Amount in open alerts", inr(alerts.amount.sum()))
    with t_log:
        st.dataframe(pd.DataFrame(db("SELECT at, action, detail FROM audit WHERE user=? ORDER BY rowid DESC LIMIT 50", (ss.user,)),
                                  columns=["When (UTC)", "Action", "Detail"]), hide_index=True, width="stretch")
    with t_health:
        st.write(f"**{len(df):,}** records, latest {df.time.max():%d %b %Y %H:%M}. Detection: {MODEL}. Review threshold: {THR}.")


'''

src_path = Path(sys.argv[1] if len(sys.argv) > 1 else "app.py")
src = src_path.read_text(encoding="utf-8")
marker = 'st.markdown("<style>:root{"'
start, end = src.index("def page_desk():"), src.index("def page_mgr():")
src = src[:start] + DESK + src[end:]
src = src.replace(marker, CSS + marker, 1)
compile(src, "app_updated.py", "exec")   # stops here if something is wrong
Path("app_updated.py").write_text(src, encoding="utf-8")
print("Done: app_updated.py")
