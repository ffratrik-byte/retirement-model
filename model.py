"""
Fratrik Retirement Model
Frank (b. Jan 1981) & Sara (b. Aug 1981) — joint retirement Oct 2034.
All monetary values in real 2026 dollars unless noted.
"""

from __future__ import annotations

import numpy as np
from dataclasses import dataclass

# ── Calendar constants ────────────────────────────────────────────────────────
START_YEAR         = 2026
END_YEAR           = 2085     # both reach ~104
DEFAULT_RET_YEAR   = 2034
TSP_ACCESS_YEAR    = 2040     # Frank 59½ → penalty-free TSP
LINCOLN_ACCESS_YEAR = 2041    # Sara 59½ → penalty-free Lincoln 403(b)
FERS_START_YEAR    = 2043     # Frank FERS deferred pension at 62
SARA_SS_YEAR       = 2048     # Sara SS at 67
FRANK_SS_YEAR      = 2051     # Frank SS at 70 (delayed for max benefit)

N_SIMS = 1_000

# ── Contribution schedule (real 2026 dollars, annual) ────────────────────────
# Phase 1: now → Aug 2027   Bridge $3,000/mo, Retire $48,500 + Roth $14,004
# Phase 2: Sep 2027 → 2030  Bridge $4,364/mo, Retire $48,500 + Roth $14,004
# Phase 3: Jan 2031 → 2034  Bridge $3,000/mo, Retire $48,500 + Roth $14,004 + MBR $16,368

def _bridge_contrib_annual(year: int) -> float:
    if year < START_YEAR or year >= DEFAULT_RET_YEAR:
        return 0.0
    if year <= 2027:
        return 3_000 * 12
    if year <= 2030:
        return 4_364 * 12
    return 3_000 * 12


def _invest_contrib_annual(year: int) -> float:
    """All non-bridge retirement contributions (401k/TSP/403b/Roth combined)."""
    if year < START_YEAR or year >= DEFAULT_RET_YEAR:
        return 0.0
    if year <= 2030:
        return 48_500 + 14_004          # employer-sponsored + backdoor Roth
    return 48_500 + 14_004 + 16_368    # + mega backdoor Roth (Phase 3)


# ── Assumptions dataclass (frozen → hashable for st.cache_data) ──────────────

@dataclass(frozen=True)
class Assumptions:
    retirement_year: int   = DEFAULT_RET_YEAR
    annual_spend: float    = 137_600        # real 2026 dollars

    # Current account balances (Jun 2026)
    tsp_balance: float     = 1_228_117      # Frank TSP (traditional + Roth)
    lincoln_balance: float = 379_547        # Sara Lincoln 403(b) (traditional + Roth)
    kodiak_401k: float     = 25_915         # Frank Kodiak 401(k) at Fidelity
    bridge_balance: float  = 140_753        # VTSAX taxable (bridge fund)
    other_bal: float       = 4_664          # Vanguard Roth IRA + Schwab

    # Market
    nominal_return: float  = 0.07
    inflation: float       = 0.03
    return_volatility: float = 0.12         # annual std dev of nominal returns

    # Guaranteed income (real 2026 dollars)
    sara_pension: float    = 64_200         # MSRPS Tier 1 starts Oct 2034
    sara_pension_cola: float = 0.03         # up to 3%/yr COLA
    frank_fers: float      = 14_040         # deferred FERS at 62 (2043)
    sara_ss: float         = 36_000         # at 67 (2048)
    frank_ss: float        = 53_664         # at 70 (2051) — total SS $89,664

    # Tax & costs
    effective_tax_rate: float = 0.18        # on tax-deferred portfolio withdrawals
    extra_healthcare: float   = 0.0         # additional annual cost above pension subsidy

    def real_return_mean(self) -> float:
        return (1.0 + self.nominal_return) / (1.0 + self.inflation) - 1.0

    def total_non_bridge(self) -> float:
        return (self.tsp_balance + self.lincoln_balance +
                self.kodiak_401k + self.other_bal)

    def total_portfolio(self) -> float:
        return self.total_non_bridge() + self.bridge_balance


# ── Deterministic helper functions ────────────────────────────────────────────

def guaranteed_income(year: int, ass: Assumptions) -> float:
    """Real 2026 dollars of guaranteed income for a given calendar year."""
    if year < ass.retirement_year:
        return 0.0
    ysr = year - ass.retirement_year
    real_cola = (1.0 + ass.sara_pension_cola) / (1.0 + ass.inflation) - 1.0
    income = ass.sara_pension * (1.0 + real_cola) ** ysr
    if year >= FERS_START_YEAR:
        income += ass.frank_fers
    if year >= SARA_SS_YEAR:
        income += ass.sara_ss
    if year >= FRANK_SS_YEAR:
        income += ass.frank_ss
    return income


def annual_spending(year: int, ass: Assumptions) -> float:
    if year < ass.retirement_year:
        return 0.0
    return ass.annual_spend + ass.extra_healthcare


def income_breakdown(years: np.ndarray, ass: Assumptions) -> dict[str, np.ndarray]:
    """Per-source income arrays in real dollars (for stacked chart)."""
    pension      = np.zeros(len(years))
    fers         = np.zeros(len(years))
    sara_ss_arr  = np.zeros(len(years))
    frank_ss_arr = np.zeros(len(years))

    for i, y in enumerate(years):
        if y >= ass.retirement_year:
            ysr = y - ass.retirement_year
            real_cola = (1.0 + ass.sara_pension_cola) / (1.0 + ass.inflation) - 1.0
            pension[i] = ass.sara_pension * (1.0 + real_cola) ** ysr
        if y >= FERS_START_YEAR:
            fers[i] = ass.frank_fers
        if y >= SARA_SS_YEAR:
            sara_ss_arr[i] = ass.sara_ss
        if y >= FRANK_SS_YEAR:
            frank_ss_arr[i] = ass.frank_ss

    return {
        "Sara MSRPS Pension":    pension,
        "Frank FERS Pension":    fers,
        "Sara Social Security":  sara_ss_arr,
        "Frank Social Security": frank_ss_arr,
    }


def surplus_year(ass: Assumptions) -> int | None:
    """First calendar year guaranteed income covers full spending."""
    years = np.arange(ass.retirement_year, END_YEAR + 1)
    for y in years:
        if guaranteed_income(y, ass) >= annual_spending(y, ass):
            return int(y)
    return None


# ── Monte Carlo ───────────────────────────────────────────────────────────────

def run_monte_carlo(ass: Assumptions, seed: int = 42) -> dict:
    """
    Vectorized log-normal Monte Carlo. Returns percentile bands and key scalars.
    Real return = nominal_return − inflation (Fisher approx).
    Bridge fund drawn first during 2034–2040; tax-deferred drawn thereafter.
    """
    np.random.seed(seed)

    years = np.arange(START_YEAR, END_YEAR + 1)
    n_yrs = len(years)

    r_real = ass.real_return_mean()
    sigma  = ass.return_volatility
    lnmu   = np.log(1.0 + r_real) - 0.5 * sigma ** 2

    # (N_SIMS × n_yrs) real annual returns
    rand_r = np.exp(lnmu + sigma * np.random.randn(N_SIMS, n_yrs)) - 1.0

    # Pre-compute deterministic schedules
    bridge_c = np.array([_bridge_contrib_annual(y) for y in years])
    invest_c = np.array([_invest_contrib_annual(y) for y in years])
    incomes  = np.array([guaranteed_income(y, ass)  for y in years])
    spends   = np.array([annual_spending(y, ass)     for y in years])
    net_gap  = np.maximum(0.0, spends - incomes)

    # State: shape (N_SIMS,)
    bridge   = np.full(N_SIMS, ass.bridge_balance, dtype=float)
    invested = np.full(N_SIMS, ass.total_non_bridge(), dtype=float)

    bridge_hist = np.zeros((N_SIMS, n_yrs))
    total_hist  = np.zeros((N_SIMS, n_yrs))
    bridge_hist[:, 0] = bridge
    total_hist[:, 0]  = bridge + invested

    tax_gross  = 1.0 / (1.0 - ass.effective_tax_rate)
    # Portfolio access: max of TSP access year and actual retirement year
    access_yr  = max(TSP_ACCESS_YEAR, ass.retirement_year)

    for i in range(1, n_yrs):
        y = int(years[i])
        r = rand_r[:, i]

        if y <= ass.retirement_year:
            bridge   = bridge   * (1.0 + r) + bridge_c[i]
            invested = invested * (1.0 + r) + invest_c[i]
        else:
            bridge   = bridge   * (1.0 + r)
            invested = invested * (1.0 + r)

            gap = net_gap[i]
            if gap > 0.0:
                if y < access_yr:
                    # Draw from bridge first (no penalty); overflow from invested
                    b_draw = np.minimum(gap, np.maximum(0.0, bridge))
                    p_draw = np.maximum(0.0, gap - b_draw) * tax_gross
                else:
                    b_draw = np.zeros(N_SIMS)
                    p_draw = np.full(N_SIMS, gap * tax_gross)

                bridge   = np.maximum(0.0, bridge   - b_draw)
                invested = np.maximum(0.0, invested - p_draw)

        bridge_hist[:, i] = bridge
        total_hist[:, i]  = bridge + invested

    ret_idx    = int(np.searchsorted(years, ass.retirement_year))
    access_idx = int(np.searchsorted(years, access_yr))

    pcts = [10, 25, 50, 75, 90]
    t_pct = np.percentile(total_hist,  pcts, axis=0)
    b_pct = np.percentile(bridge_hist, pcts, axis=0)

    # Year-by-year median portfolio draw (for income chart)
    median_gap = np.maximum(0.0, spends - incomes)  # deterministic for chart

    return {
        "years": years,
        # Total portfolio bands
        "total_p10": t_pct[0],
        "total_p25": t_pct[1],
        "total_p50": t_pct[2],
        "total_p75": t_pct[3],
        "total_p90": t_pct[4],
        # Bridge fund bands
        "bridge_p10": b_pct[0],
        "bridge_p50": b_pct[2],
        "bridge_p90": b_pct[4],
        # Scalars
        "success_rate":        float(np.mean(total_hist[:, -1] > 0)),
        "bridge_intact":       float(np.mean(bridge_hist[:, access_idx] > 0)),
        "port_at_ret_p50":     float(t_pct[2, ret_idx]),
        "port_at_ret_p10":     float(t_pct[0, ret_idx]),
        "port_at_ret_p90":     float(t_pct[4, ret_idx]),
        "bridge_at_ret_p50":   float(b_pct[2, ret_idx]),
        "median_portfolio_draw": median_gap,   # for income chart overlay
    }
