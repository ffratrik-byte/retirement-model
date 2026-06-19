"""
Fratrik Retirement Model — Interactive Streamlit App
Frank & Sara Fratrik — joint retirement Oct 2034
All monetary values in real 2026 dollars.
"""

from __future__ import annotations

import dataclasses

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from model import (
    Assumptions,
    END_YEAR,
    FERS_START_YEAR,
    FRANK_SS_YEAR,
    SARA_SS_YEAR,
    START_YEAR,
    TSP_ACCESS_YEAR,
    annual_spending,
    guaranteed_income,
    income_breakdown,
    run_monte_carlo,
    surplus_year,
)

st.set_page_config(
    page_title="Fratrik Retirement",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("Assumptions")
    st.caption("All values in real 2026 dollars")

    st.subheader("Retirement")
    ret_year     = st.slider("Retirement year", 2032, 2037, 2034)
    spend_k      = st.slider("Annual spending ($K/yr)", 100, 200, 138)
    annual_spend = spend_k * 1_000

    st.subheader("Market")
    nom_ret  = st.slider("Nominal return (%/yr)", 4, 12, 7) / 100
    infl     = st.slider("Inflation (%/yr)", 1, 6, 3) / 100
    vol      = st.slider("Return volatility (%)", 6, 20, 12) / 100

    st.subheader("Guaranteed Income")
    sara_pen   = st.slider("Sara MSRPS pension ($K/yr)", 50, 80, 64) * 1_000
    pen_cola   = st.slider("Pension COLA (%/yr)", 0, 4, 3) / 100
    frank_fers = st.slider("Frank FERS pension ($K/yr)", 0, 25, 14) * 1_000
    sara_ss    = st.slider("Sara SS at 67 ($K/yr)", 20, 55, 36) * 1_000
    frank_ss   = st.slider("Frank SS at 70 ($K/yr)", 30, 75, 54) * 1_000

    st.subheader("Tax & Costs")
    tax_rate    = st.slider("Effective tax rate on withdrawals (%)", 10, 30, 18) / 100
    extra_hc    = st.slider("Extra healthcare cost ($K/yr)", 0, 50, 0) * 1_000

    with st.expander("Current balances (Jun 2026)"):
        tsp_bal     = st.number_input("TSP — Frank ($)", value=1_228_117, step=10_000)
        lincoln_bal = st.number_input("Lincoln 403(b) — Sara ($)", value=379_547, step=10_000)
        bridge_bal  = st.number_input("Bridge fund VTSAX ($)", value=140_753, step=10_000)
        kodiak_bal  = st.number_input("Kodiak 401(k) ($)", value=25_915, step=1_000)

    real_ret_pct = ((1 + nom_ret) / (1 + infl) - 1) * 100
    st.caption(f"Real return: **{real_ret_pct:.1f}%/yr**")
    st.caption("1,000 Monte Carlo simulations")


# ── Build assumptions & run ───────────────────────────────────────────────────
ass = Assumptions(
    retirement_year   = ret_year,
    annual_spend      = annual_spend,
    tsp_balance       = float(tsp_bal),
    lincoln_balance   = float(lincoln_bal),
    bridge_balance    = float(bridge_bal),
    kodiak_401k       = float(kodiak_bal),
    nominal_return    = nom_ret,
    inflation         = infl,
    return_volatility = vol,
    sara_pension      = float(sara_pen),
    sara_pension_cola = pen_cola,
    frank_fers        = float(frank_fers),
    sara_ss           = float(sara_ss),
    frank_ss          = float(frank_ss),
    effective_tax_rate = tax_rate,
    extra_healthcare  = float(extra_hc),
)


@st.cache_data(max_entries=30)
def _run(ass_tuple: tuple) -> dict:
    return run_monte_carlo(Assumptions(*ass_tuple))


results = _run(dataclasses.astuple(ass))
years   = results["years"]
ret_ix  = int(np.searchsorted(years, ret_year))

# ── Header ────────────────────────────────────────────────────────────────────
st.title("Fratrik Retirement Model")
st.caption(
    f"Frank (b. Jan 1981) & Sara (b. Aug 1981)  •  "
    f"Target retirement **{ret_year}** (age {ret_year - 1981})  •  "
    f"Real return {real_ret_pct:.1f}%/yr  •  1,000 simulations"
)

# ── Key metric cards ──────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)

port_med = results["port_at_ret_p50"]
c1.metric(
    "Portfolio at retirement",
    f"${port_med / 1e6:.2f}M",
    delta=f"P10 ${results['port_at_ret_p10']/1e6:.2f}M  /  P90 ${results['port_at_ret_p90']/1e6:.2f}M",
    delta_color="off",
)

bridge_med = results["bridge_at_ret_p50"]
bridge_target = 737_000
bridge_delta = bridge_med - bridge_target
c2.metric(
    "Bridge fund at retirement",
    f"${bridge_med / 1e3:.0f}K",
    delta=f"{'▲' if bridge_delta >= 0 else '▼'} ${abs(bridge_delta)/1e3:.0f}K vs $737K target",
    delta_color="normal" if bridge_delta >= 0 else "inverse",
)

c3.metric(
    "Plan success rate",
    f"{results['success_rate'] * 100:.0f}%",
    delta=f"Bridge intact at TSP open: {results['bridge_intact'] * 100:.0f}%",
    delta_color="off",
)

sy = surplus_year(ass)
c4.metric(
    "Income ≥ spend year",
    str(sy) if sy else "Never",
    delta=f"Age {sy - 1981} (Frank)" if sy else "Increase SS or reduce spend",
    delta_color="normal" if (sy and sy <= 2055) else "inverse",
)

st.divider()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_port, tab_income, tab_bridge = st.tabs(
    ["Portfolio Projection", "Income Timeline", "Bridge Fund"]
)

# ═══════════════════════════════════════════════════════════════════════
# TAB 1 — PORTFOLIO MONTE CARLO FAN CHART
# ═══════════════════════════════════════════════════════════════════════
with tab_port:
    BLUE = "#1f77b4"

    fig = go.Figure()

    # P10–P90 outer band
    fig.add_trace(go.Scatter(
        x=years, y=results["total_p90"] / 1e6,
        mode="lines", line=dict(color="rgba(0,0,0,0)"),
        showlegend=False, hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=years, y=results["total_p10"] / 1e6,
        mode="lines", line=dict(color="rgba(0,0,0,0)"),
        fill="tonexty", fillcolor="rgba(31,119,180,0.10)",
        name="P10–P90 range", hoverinfo="skip",
    ))

    # P25–P75 inner band
    fig.add_trace(go.Scatter(
        x=years, y=results["total_p75"] / 1e6,
        mode="lines", line=dict(color="rgba(0,0,0,0)"),
        showlegend=False, hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=years, y=results["total_p25"] / 1e6,
        mode="lines", line=dict(color="rgba(0,0,0,0)"),
        fill="tonexty", fillcolor="rgba(31,119,180,0.22)",
        name="P25–P75 range", hoverinfo="skip",
    ))

    # Median line
    fig.add_trace(go.Scatter(
        x=years, y=results["total_p50"] / 1e6,
        mode="lines", name="Median",
        line=dict(color=BLUE, width=2.5),
        hovertemplate="%{x}: $%{y:.2f}M<extra>Median</extra>",
    ))

    # Milestone verticals
    milestones = [
        (ret_year,          f"Retire {ret_year}"),
        (TSP_ACCESS_YEAR,   "TSP opens"),
        (FERS_START_YEAR,   "FERS starts"),
        (SARA_SS_YEAR,      "Sara SS"),
        (FRANK_SS_YEAR,     "Frank SS"),
    ]
    for yr, label in milestones:
        fig.add_vline(x=yr, line_dash="dot", line_color="rgba(0,0,0,0.18)", line_width=1)
        fig.add_annotation(
            x=yr, y=1.01, yref="paper",
            text=label, showarrow=False,
            font=dict(size=9, color="#555"),
            textangle=-40, xanchor="left",
        )

    fig.update_layout(
        title="Total Portfolio — 1,000 Scenarios (Real 2026 Dollars)",
        xaxis=dict(title="Year", range=[START_YEAR - 1, 2075]),
        yaxis=dict(title="Portfolio ($M)", tickprefix="$", ticksuffix="M"),
        height=460,
        margin=dict(l=10, r=10, t=65, b=10),
        hovermode="x unified",
        legend=dict(orientation="h", y=1.10, x=0),
    )
    st.plotly_chart(fig, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════
# TAB 2 — INCOME TIMELINE (stacked bar + spending line)
# ═══════════════════════════════════════════════════════════════════════
with tab_income:
    # Retirement years only, through 2070
    mask    = (years >= ret_year) & (years <= 2070)
    yr_sl   = years[mask]

    sources   = income_breakdown(yr_sl, ass)
    spend_arr = np.array([annual_spending(y, ass) for y in yr_sl])
    total_inc = sum(sources.values())
    port_draw = np.maximum(0.0, spend_arr - total_inc)

    COLORS = {
        "Sara MSRPS Pension":    "#1565C0",
        "Frank FERS Pension":    "#EF6C00",
        "Sara Social Security":  "#2E7D32",
        "Frank Social Security": "#558B2F",
    }

    fig2 = go.Figure()

    for name, vals in sources.items():
        fig2.add_trace(go.Bar(
            x=yr_sl, y=vals / 1_000,
            name=name, marker_color=COLORS[name],
            hovertemplate=f"{name}: $%{{y:.0f}}K<extra></extra>",
        ))

    fig2.add_trace(go.Bar(
        x=yr_sl, y=port_draw / 1_000,
        name="Portfolio Draw",
        marker_color="rgba(198, 40, 40, 0.55)",
        hovertemplate="Portfolio draw: $%{y:.0f}K<extra></extra>",
    ))

    fig2.add_trace(go.Scatter(
        x=yr_sl, y=spend_arr / 1_000,
        mode="lines", name="Spending target",
        line=dict(color="red", width=2, dash="dash"),
        hovertemplate="Spending: $%{y:.0f}K<extra></extra>",
    ))

    # Milestone verticals
    for yr, label in milestones:
        if ret_year <= yr <= 2070:
            fig2.add_vline(x=yr, line_dash="dot", line_color="rgba(0,0,0,0.18)", line_width=1)

    fig2.update_layout(
        barmode="stack",
        title="Annual Income Sources vs. Spending (Median Scenario, Real 2026 Dollars)",
        xaxis=dict(title="Year"),
        yaxis=dict(title="$K / year", tickprefix="$", ticksuffix="K"),
        height=460,
        margin=dict(l=10, r=10, t=45, b=90),
        hovermode="x unified",
        legend=dict(orientation="h", y=-0.18, x=0, yanchor="top"),
    )
    st.plotly_chart(fig2, use_container_width=True)

    # Milestone summary table
    milestone_yrs = [ret_year, TSP_ACCESS_YEAR, FERS_START_YEAR, SARA_SS_YEAR, FRANK_SS_YEAR]
    rows = []
    for y in milestone_yrs:
        if y in yr_sl:
            inc = float(sum(v[yr_sl == y][0] for v in sources.values()))
            spd = annual_spending(y, ass)
            gap = inc - spd
            rows.append({
                "Year":                y,
                "Frank's age":         y - 1981,
                "Guaranteed income":   f"${inc:,.0f}",
                "Spending target":     f"${spd:,.0f}",
                "Gap / Surplus":       f"+${gap:,.0f}" if gap >= 0 else f"-${abs(gap):,.0f}",
            })

    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════
# TAB 3 — BRIDGE FUND (2034 → 2042, zoomed)
# ═══════════════════════════════════════════════════════════════════════
with tab_bridge:
    bridge_mask = (years >= ret_year) & (years <= 2042)
    br_yrs = years[bridge_mask]

    ORANGE = "#E65100"

    fig3 = go.Figure()

    # P10–P90 band
    fig3.add_trace(go.Scatter(
        x=br_yrs, y=results["bridge_p90"][bridge_mask] / 1_000,
        mode="lines", line=dict(color="rgba(0,0,0,0)"),
        showlegend=False, hoverinfo="skip",
    ))
    fig3.add_trace(go.Scatter(
        x=br_yrs, y=results["bridge_p10"][bridge_mask] / 1_000,
        mode="lines", line=dict(color="rgba(0,0,0,0)"),
        fill="tonexty", fillcolor="rgba(230, 81, 0, 0.12)",
        name="P10–P90 range", hoverinfo="skip",
    ))

    # Median line
    fig3.add_trace(go.Scatter(
        x=br_yrs, y=results["bridge_p50"][bridge_mask] / 1_000,
        mode="lines", name="Median bridge fund",
        line=dict(color=ORANGE, width=2.5),
        hovertemplate="%{x}: $%{y:.0f}K<extra>Median</extra>",
    ))

    # Annual draw line (deterministic)
    annual_draw = max(0.0, annual_spend - float(sara_pen))
    fig3.add_hline(
        y=annual_draw / 1_000,
        line_dash="dot", line_color="rgba(100,100,100,0.5)",
        annotation_text=f"Annual draw ≈ ${annual_draw/1e3:.0f}K",
        annotation_position="bottom right",
    )

    # Zero line
    fig3.add_hline(y=0, line_color="red", line_width=1.5)

    # TSP access
    fig3.add_vline(
        x=TSP_ACCESS_YEAR, line_dash="dash", line_color="green", line_width=1.5,
        annotation_text="TSP opens (Jul 2040)", annotation_position="top right",
    )

    intact_pct = results["bridge_intact"] * 100
    fig3.update_layout(
        title=(
            f"Bridge Fund 2034–2042  •  "
            f"{intact_pct:.0f}% of simulations have bridge > $0 when TSP opens"
        ),
        xaxis=dict(title="Year", dtick=1),
        yaxis=dict(title="Bridge fund ($K)", tickprefix="$", ticksuffix="K"),
        height=400,
        margin=dict(l=10, r=10, t=50, b=10),
        hovermode="x unified",
    )
    st.plotly_chart(fig3, use_container_width=True)

    bridge_at_ret = results["bridge_at_ret_p50"]
    annual_draw_net = max(0.0, annual_spend + float(extra_hc) - float(sara_pen))
    months_covered = (bridge_at_ret / annual_draw_net * 12) if annual_draw_net > 0 else float("inf")

    col_b1, col_b2, col_b3 = st.columns(3)
    col_b1.metric("Bridge at retirement (median)", f"${bridge_at_ret/1e3:.0f}K",
                  delta=f"Target $737K", delta_color="off")
    col_b2.metric("Annual bridge draw", f"${annual_draw_net/1e3:.0f}K/yr",
                  delta="Spending minus pension", delta_color="off")
    col_b3.metric("Coverage (no growth)", f"{months_covered:.0f} months",
                  delta=f"{months_covered/12:.1f} years", delta_color="off")

    st.caption(
        "Bridge fund is VTSAX (taxable). Drawn first to let tax-deferred accounts grow until TSP penalty-free access "
        f"in {TSP_ACCESS_YEAR}. Sara's 403(b) accessible {TSP_ACCESS_YEAR + 1}."
    )
