import streamlit as st, plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from analysis import *

TEMPLATE = "plotly_dark"
ACCENT, ACCENT2, WARN = "#F5A623", "#2DD4BF", "#F97066"

st.set_page_config(page_title="GBP/INR macro-finance dashboard", page_icon="💷", layout="wide")
df = load()

st.markdown("## 💷 Sterling–Rupee Monitor: GBP/INR through a macro-finance lens")
st.markdown("**Built by Devarsh Desai** · Christ University · CIA 1A: AI Assisted Financial Modelling")
st.caption("Monthly data from FRED (Federal Reserve Bank of St. Louis). Spot = INR for 1 GBP, constructed as INR per USD (EXINUS) times USD per GBP (EXUSUK). The foreign economy is the United Kingdom.")

with st.sidebar:
    st.header("⚙️ Dashboard settings")
    start = st.select_slider("Window starts in", options=list(range(1999, 2021)), value=1999)
    base_year = st.select_slider("PPP anchor year (S0 = fair value)", options=list(range(1999, 2021)), value=2015)
    tol = st.slider("Fair-value band (+/- %)", 1, 20, 7)
    rate = st.radio("Rate pair for Panels 2 & 3", ["short", "long"], index=0,
                    format_func=lambda x: {"short": "Policy rates: India call money vs Bank of England rate, 1999-2026",
                                           "long": "10-year government bond yields, 2003-2026 (both OECD series)"}[x])
    st.markdown("**Coverage notes:** spot, UK CPI and all rates run to Oct 2026. India CPI (OECD via FRED) stops in Mar 2025, which caps the PPP and Fisher panels there.")

p1, p2, p3 = st.tabs(["① Purchasing power parity", "② Carry trade & interest parity", "③ International Fisher effect"])

with p1:
    d, badge, last, (S0, Pin0, Puk0) = ppp(df, base_year, tol)
    d = d[d.index.year >= max(start, base_year)] if start > base_year else d[d.index.year >= start]
    st.subheader("Is the rupee mispriced against the pound?")
    c1, c2, c3 = st.columns(3)
    c1.metric("Market spot (latest CPI-valid month)", f"₹{d.spot_inr_per_gbp.iloc[-1]:.2f}", help=str(d.index[-1].date()))
    c2.metric("PPP fair value", f"₹{d.ppp_spot.iloc[-1]:.2f}")
    c3.metric("Gap vs fair value", f"{d.misalign_pct.iloc[-1]:+.1f}%")
    (st.error if "CHEAP" in badge else st.success if "EXPENSIVE" in badge else st.info)(f"Signal: **{badge}** — as of {d.index[-1]:%b %Y}, S/S* − 1 = {d.misalign_pct.iloc[-1]:+.1f}% against a ±{tol}% band.")
    fig = go.Figure()
    fig.add_scatter(x=d.index, y=d.spot_inr_per_gbp, name="Market spot (INR/GBP)", line=dict(color=ACCENT))
    fig.add_scatter(x=d.index, y=d.ppp_spot, name="PPP fair value", line=dict(dash="dash", color=ACCENT2))
    fig.update_layout(template=TEMPLATE, title=f"Market spot vs relative-PPP fair value (anchor {base_year}: S0 = ₹{S0:.2f})", yaxis_title="INR per GBP", hovermode="x unified")
    st.plotly_chart(fig, width="stretch")
    f2 = px.area(d, y="misalign_pct", title="Valuation gap: (spot / PPP fair value − 1), %", template=TEMPLATE, color_discrete_sequence=[ACCENT2])
    f2.add_hline(y=tol, line_dash="dot", line_color=WARN); f2.add_hline(y=-tol, line_dash="dot", line_color=WARN)
    st.plotly_chart(f2, width="stretch")
    st.caption("A positive gap means the market charges more rupees per pound than relative PPP justifies — the rupee trades cheap (sterling rich). The fair-value line shifts with the anchor year.")

with p2:
    c = carry(df, rate); c = c[c.index.year >= start]
    c = c.assign(carry_index=100 * (1 + c.carry_ret_m.fillna(0)).cumprod())
    s = carry_stats(c)
    st.subheader("Does the interest differential pay for the depreciation?")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Rate gap, India − UK (latest)", f"{c.yield_diff.iloc[-1]:.2f} pp")
    k2.metric("12m rupee move vs GBP", f"{c.spot_dep_yoy.dropna().iloc[-1]:+.2f}%")
    k3.metric("12m carry edge (pp)", f"{s['latest_pi']:+.2f}", help="rate gap minus 12m depreciation, as of " + str(s['latest_date'].date()))
    k4.metric("Carry Sharpe, full sample", f"{s['sharpe']:.2f}")
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_bar(x=c.index, y=c.spot_dep_yoy, name="YoY spot change (+ = INR weaker), %", opacity=.45, marker_color=ACCENT2, secondary_y=False)
    fig.add_scatter(x=c.index, y=c.yield_diff, name="Rate gap IN − GB (pp)", line=dict(color=ACCENT), secondary_y=False)
    fig.update_layout(template=TEMPLATE, title="Rate gap vs realised rupee depreciation", hovermode="x unified")
    st.plotly_chart(fig, width="stretch")
    f2 = px.line(c, y="carry_index", title="Unhedged carry strategy equity curve (borrow GBP → lend INR, monthly rebalance; base = 100)", template=TEMPLATE, color_discrete_sequence=[ACCENT])
    st.plotly_chart(f2, width="stretch")
    f3 = px.area(c.dropna(subset=["carry_pi_12m"]), y="carry_pi_12m", title="Rolling 12m carry edge (rate gap − rupee depreciation, pp)", template=TEMPLATE, color_discrete_sequence=[WARN])
    st.plotly_chart(f3, width="stretch")
    verdict = "uncovered parity roughly holds — the carry edge averages near zero" if abs(s['ann_return']) < s['ann_vol'] / 2 else ("the carry trade earned a risk premium — UIP fails in this sample" if s['ann_return'] > 0 else "the carry trade lost money — INR fell more than UIP implies")
    st.info(f"Carry annualised {s['ann_return']:.2f}% on {s['ann_vol']:.2f}% vol; profitable in {s['hit_rate']:.0f}% of rolling 12m windows. Takeaway: **{verdict}**.")
    st.caption("Covered parity is untestable here — FRED publishes no INR forward quotes — so parity is assessed ex post through realised spot moves (uncovered interest parity).")

with p3:
    f, r = fisher(df[df.index.year >= max(start, 1999)], rate)
    st.subheader("Do rate differentials track inflation differentials one-for-one?")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Slope β (rates on inflation)", f"{r['beta']:.2f}", help="International Fisher predicts 1.0")
    k2.metric("Newey–West std. error", f"{r['se_beta']:.2f}")
    k3.metric("R²", f"{r['r2']:.2f}")
    k4.metric("Monthly obs.", f"{r['n']}")
    (st.success if r['holds'] else st.warning)(f"Verdict: **{'Fisher effect survives' if r['holds'] else 'Fisher effect rejected'}** — H0: β = 1 gives t = {r['t_vs_one']:.1f} vs a 5% critical value of 1.96. Sample {r['start']:%b %Y}–{r['end']:%b %Y}.")
    fig = px.scatter(f, x="infl_diff", y="rate_diff", color=f.index.year, template=TEMPLATE, color_continuous_scale="Tealgrn",
                     labels={"infl_diff": "Inflation gap IN − GB (pp)", "rate_diff": "Nominal rate gap IN − GB (pp)", "color": "Year"},
                     title="International Fisher effect: rate gap against inflation gap")
    xs = [f.infl_diff.min(), f.infl_diff.max()]
    fig.add_scatter(x=xs, y=[r["alpha"] + r["beta"] * v for v in xs], mode="lines", name=f"OLS fit (β = {r['beta']:.2f})", line=dict(color=ACCENT))
    fig.add_scatter(x=xs, y=xs, mode="lines", name="Fisher benchmark (45°, β = 1)", line=dict(dash="dash", color=WARN))
    st.plotly_chart(fig, width="stretch")
    f2 = make_subplots(specs=[[{"secondary_y": True}]])
    f2.add_scatter(x=f.index, y=f.rate_diff, name="Rate gap (pp)", line=dict(color=ACCENT), secondary_y=False)
    f2.add_scatter(x=f.index, y=f.infl_diff, name="Inflation gap (pp)", line=dict(color=ACCENT2), secondary_y=True)
    f2.update_layout(template=TEMPLATE, title="Both gaps through time (dual axis)", hovermode="x unified")
    st.plotly_chart(f2, width="stretch")
    st.caption("Expected inflation is proxied by realised YoY CPI. A positive intercept signals a standing real-rate premium on rupee assets.")

with st.expander("🔎 Peek at the data / take it with you"):
    st.dataframe(df.tail(60))
    st.download_button("Download the full dataset (CSV)", df.to_csv().encode(), "gbp_inr_dataset.csv")

st.markdown("---")
st.caption("Devarsh Desai · GBP/INR macro-finance dashboard · Data: FRED · Built with Streamlit + Plotly")
