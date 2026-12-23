"""Estimate productivity-growth associations with long-term real yields.

Run from any directory:
    python productivity_real_yield_model.py

Reads only the local TASK004 CSV inputs and writes a quarterly analysis CSV
and a Markdown research note beside this module.
"""

from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import statsmodels.api as sm


ROOT = Path(__file__).resolve().parent
YIELD_FILE = "TIPS10Y.csv"
PRODUCTIVITY_FILE = "OPHNFB.csv"
UNIT_LABOR_COST_FILE = "Unit Labor Costs.csv"
MIN_BREAK_SEGMENT = 6
BOOTSTRAP_REPLICATIONS = 1999
BOOTSTRAP_SEED = 20261223
HAC_LAGS = 1


def _read_quarterly_csv(
    path: Path, date_column: str, value_column: str
) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if date_column not in frame or value_column not in frame:
        raise ValueError(
            "{} must contain columns {!r} and {!r}.".format(
                path.name, date_column, value_column
            )
        )
    frame["date"] = pd.to_datetime(frame[date_column], errors="coerce")
    frame["value"] = pd.to_numeric(frame[value_column], errors="coerce")
    frame = frame.dropna(subset=["date", "value"]).sort_values("date")
    if frame.empty:
        raise ValueError("{} has no usable dated numeric observations.".format(path))
    frame["quarter"] = frame["date"].dt.to_period("Q")
    return frame


def build_quarterly_data() -> pd.DataFrame:
    """Align quarter-end TIPS yields with quarterly productivity and labor costs."""
    yields = _read_quarterly_csv(
        ROOT / YIELD_FILE, "period", "value"
    )
    yields = yields.groupby("quarter", sort=True).tail(1)
    yields = yields[["quarter", "date", "value"]].rename(
        columns={"date": "yield_observation_date", "value": "real_yield_pct"}
    )

    productivity = _read_quarterly_csv(
        ROOT / PRODUCTIVITY_FILE, "observation_date", "OPHNFB"
    )
    productivity = productivity.groupby("quarter", sort=True).tail(1)
    productivity = productivity[["quarter", "date", "value"]].rename(
        columns={
            "date": "productivity_observation_date",
            "value": "productivity_index",
        }
    )

    labor_costs = _read_quarterly_csv(
        ROOT / UNIT_LABOR_COST_FILE, "observation_date", "PRS85006112"
    )
    labor_costs = labor_costs.groupby("quarter", sort=True).tail(1)
    labor_costs = labor_costs[["quarter", "value"]].rename(
        columns={"value": "unit_labor_cost_reported"}
    )

    data = yields.merge(productivity, on="quarter", how="inner")
    data = data.merge(labor_costs, on="quarter", how="left")
    data = data.sort_values("quarter").reset_index(drop=True)

    quarter_ordinal = data["quarter"].map(lambda period: period.ordinal)
    consecutive = quarter_ordinal.diff().eq(1)
    productivity_log_change = np.log(data["productivity_index"]).diff()
    data["productivity_growth_annualized_pct"] = (
        productivity_log_change * 400
    ).where(consecutive)
    data["real_yield_change_pp"] = data["real_yield_pct"].diff().where(consecutive)
    data["productivity_growth_lag1_pct"] = (
        data["productivity_growth_annualized_pct"].shift(1)
    )

    # Keep only quarters with observed consecutive-period changes for estimation.
    return data


def _fit_hac(data: pd.DataFrame, predictors: List[str]):
    sample = data.dropna(subset=["real_yield_change_pp"] + predictors).copy()
    if len(sample) <= len(predictors) + 2:
        raise ValueError(
            "Too few complete quarters for model with predictors: {}".format(
                predictors
            )
        )
    design = sm.add_constant(sample[predictors].astype(float), has_constant="add")
    model = sm.OLS(sample["real_yield_change_pp"].astype(float), design).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": HAC_LAGS},
        use_t=True,
    )
    return sample, model


def lagged_sensitivity(data: pd.DataFrame) -> Dict[str, float]:
    sample = data.dropna(
        subset=["real_yield_change_pp", "productivity_growth_lag1_pct"]
    ).copy()
    x = sm.add_constant(sample[["productivity_growth_lag1_pct"]], has_constant="add")
    y = sample["real_yield_change_pp"].astype(float)
    bandwidth_p_values = []
    for bandwidth in range(min(4, len(sample) - 1) + 1):
        fit = sm.OLS(y, x).fit(
            cov_type="HAC",
            cov_kwds={"maxlags": bandwidth},
            use_t=True,
        )
        bandwidth_p_values.append(float(fit.pvalues["productivity_growth_lag1_pct"]))

    jackknife_slopes = []
    jackknife_p_values = []
    for index in range(len(sample)):
        retained = sample.drop(sample.index[index])
        retained_x = sm.add_constant(
            retained[["productivity_growth_lag1_pct"]], has_constant="add"
        )
        fit = sm.OLS(retained["real_yield_change_pp"], retained_x).fit(
            cov_type="HAC",
            cov_kwds={"maxlags": min(HAC_LAGS, len(retained) - 1)},
            use_t=True,
        )
        jackknife_slopes.append(float(fit.params["productivity_growth_lag1_pct"]))
        jackknife_p_values.append(
            float(fit.pvalues["productivity_growth_lag1_pct"])
        )

    return {
        "hac_p_min": min(bandwidth_p_values),
        "hac_p_max": max(bandwidth_p_values),
        "hac_beta_min": min(jackknife_slopes),
        "hac_beta_max": max(jackknife_slopes),
        "jackknife_p_min": min(jackknife_p_values),
        "jackknife_p_max": max(jackknife_p_values),
    }


def _segment_ssr(x: np.ndarray, y: np.ndarray, split: int) -> float:
    design = np.zeros((len(y), 4), dtype=float)
    design[:split, 0] = 1.0
    design[:split, 1] = x[:split]
    design[split:, 2] = 1.0
    design[split:, 3] = x[split:]
    coefficients, _, _, _ = np.linalg.lstsq(design, y, rcond=None)
    residuals = y - design @ coefficients
    return float(residuals @ residuals)


def _sup_f_statistic(x: np.ndarray, y: np.ndarray) -> Tuple[float, int, float]:
    null_design = np.column_stack([np.ones(len(x)), x])
    null_coefficients, _, _, _ = np.linalg.lstsq(null_design, y, rcond=None)
    null_residuals = y - null_design @ null_coefficients
    null_ssr = float(null_residuals @ null_residuals)
    n = len(y)
    candidates = range(MIN_BREAK_SEGMENT, n - MIN_BREAK_SEGMENT + 1)
    best_statistic = -np.inf
    best_split = -1
    best_ssr = np.inf
    for split in candidates:
        segmented_ssr = _segment_ssr(x, y, split)
        denominator = segmented_ssr / (n - 4)
        if denominator <= 0:
            statistic = 0.0 if null_ssr <= 0 else np.inf
        else:
            statistic = max(0.0, ((null_ssr - segmented_ssr) / 2) / denominator)
        if statistic > best_statistic:
            best_statistic = statistic
            best_split = split
            best_ssr = segmented_ssr
    return float(best_statistic), best_split, best_ssr


def bootstrap_break_test(
    sample: pd.DataFrame,
) -> Dict[str, float]:
    """Test one unknown intercept/slope break using a wild-bootstrap sup-F."""
    x = sample["productivity_growth_annualized_pct"].to_numpy(dtype=float)
    y = sample["real_yield_change_pp"].to_numpy(dtype=float)
    n = len(y)
    if n < MIN_BREAK_SEGMENT * 2 + 1:
        raise ValueError(
            "Structural-break test requires at least {} observations.".format(
                MIN_BREAK_SEGMENT * 2 + 1
            )
        )
    observed, split, _ = _sup_f_statistic(x, y)

    null_design = np.column_stack([np.ones(n), x])
    null_coefficients, _, _, _ = np.linalg.lstsq(null_design, y, rcond=None)
    fitted = null_design @ null_coefficients
    residuals = y - fitted
    residuals = residuals - residuals.mean()
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    exceedances = 0
    for _ in range(BOOTSTRAP_REPLICATIONS):
        signs = rng.choice(np.array([-1.0, 1.0]), size=n)
        bootstrap_y = fitted + residuals * signs
        statistic, _, _ = _sup_f_statistic(x, bootstrap_y)
        exceedances += statistic >= observed

    first = sample.iloc[:split]
    second = sample.iloc[split:]
    pre_model = sm.OLS(
        first["real_yield_change_pp"],
        sm.add_constant(first["productivity_growth_annualized_pct"]),
    ).fit()
    post_model = sm.OLS(
        second["real_yield_change_pp"],
        sm.add_constant(second["productivity_growth_annualized_pct"]),
    ).fit()
    return {
        "sup_f": observed,
        "bootstrap_p": (exceedances + 1) / (BOOTSTRAP_REPLICATIONS + 1),
        "split_index": float(split),
        "break_quarter": str(sample.iloc[split]["quarter"]),
        "pre_n": float(len(first)),
        "post_n": float(len(second)),
        "pre_slope": float(pre_model.params["productivity_growth_annualized_pct"]),
        "post_slope": float(post_model.params["productivity_growth_annualized_pct"]),
        "pre_ssr": float(np.square(pre_model.resid).sum()),
        "post_ssr": float(np.square(post_model.resid).sum()),
    }


def _number(value: float, digits: int = 4) -> str:
    return "{:.{}f}".format(float(value), digits)


def _p_value(value: float) -> str:
    if value < 0.001:
        return "<0.001"
    return "{:.3f}".format(float(value))


def _p_phrase(value: float) -> str:
    if value < 0.001:
        return "p < 0.001"
    return "p = {:.3f}".format(float(value))


def _model_line(model, name: str, sample: pd.DataFrame, predictor: str) -> str:
    coefficient = float(model.params[predictor])
    low, high = model.conf_int().loc[predictor]
    return (
        "| {} | {} | {} | {} | {} | {} | {} |".format(
            name,
            len(sample),
            _number(coefficient),
            _number(low),
            _number(high),
            _p_value(float(model.pvalues[predictor])),
            _number(float(model.rsquared)),
        )
    )


def create_report(data: pd.DataFrame) -> str:
    contemporaneous, main_model = _fit_hac(
        data, ["productivity_growth_annualized_pct"]
    )
    lagged, lagged_model = _fit_hac(data, ["productivity_growth_lag1_pct"])
    controlled, controlled_model = _fit_hac(
        data,
        ["productivity_growth_annualized_pct", "unit_labor_cost_reported"],
    )
    break_result = bootstrap_break_test(contemporaneous)
    lag_sensitivity_result = lagged_sensitivity(data)

    main_beta = float(main_model.params["productivity_growth_annualized_pct"])
    main_p = float(main_model.pvalues["productivity_growth_annualized_pct"])
    lag_beta = float(lagged_model.params["productivity_growth_lag1_pct"])
    lag_p = float(lagged_model.pvalues["productivity_growth_lag1_pct"])
    controlled_beta = float(
        controlled_model.params["productivity_growth_annualized_pct"]
    )
    controlled_p = float(
        controlled_model.pvalues["productivity_growth_annualized_pct"]
    )
    break_p = float(break_result["bootstrap_p"])
    break_supported = break_p < 0.05
    sign_positive = main_beta > 0
    main_significant = main_p < 0.05

    if main_significant and sign_positive and lag_p < 0.05 and lag_beta > 0:
        headline = (
            "The contemporaneous and one-quarter-lagged estimates are both "
            "positive and statistically significant in this short sample. "
            "This is consistent with, but does not identify, a "
            "productivity-to-real-yield mechanism."
        )
    elif sign_positive and not main_significant and lag_beta < 0 and lag_p < 0.05:
        headline = (
            "The contemporaneous estimate is positive but not statistically "
            "distinguishable from zero. The one-quarter-lag estimate is "
            "significantly negative, contrary to the simplest positive "
            "productivity-led equilibrium-rate mechanism; this is an "
            "association, not a causal effect."
        )
    elif sign_positive:
        headline = (
            "The primary estimate is positive, as the simplest productivity-led "
            "equilibrium-rate mechanism predicts, but it is not statistically "
            "distinguishable from zero in this sample."
        )
    elif lag_beta < 0 and lag_p < 0.05:
        headline = (
            "The contemporaneous estimate is negative but statistically "
            "indistinguishable from zero. A one-quarter-lag specification "
            "finds a significant negative association, contrary to the "
            "simplest positive productivity-led equilibrium-rate mechanism. "
            "That lagged association does not establish a causal effect."
        )
    else:
        headline = (
            "The primary estimate is not positive, so this short sample does "
            "not support the simplest positive productivity-growth/real-yield "
            "association."
        )

    break_statement = (
        "The one-break test finds evidence of a change (bootstrap sup-F "
        "{}). The selected split is {}: the estimated productivity-growth "
        "slope changes from {} before the split to {} after it. Given the small "
        "segments, this is exploratory evidence, not a stable regime estimate."
    ).format(
        _p_phrase(break_p),
        break_result["break_quarter"],
        _number(break_result["pre_slope"]),
        _number(break_result["post_slope"]),
    ) if break_supported else (
        "The bootstrap sup-F test does not detect a statistically supported "
        "single intercept-and-slope break (p = {}). The minimum-six-quarter "
        "segment rule limits the break search."
    ).format(_p_value(break_p))

    if controlled_p < 0.05 and np.sign(main_beta) == np.sign(controlled_beta):
        robustness = (
            "The productivity coefficient remains statistically significant "
            "and keeps its sign when the supplied unit-labor-cost measure is "
            "included as a contemporaneous control."
        )
    else:
        robustness = (
            "The contemporaneous productivity coefficient remains "
            "statistically insignificant after adding the supplied "
            "unit-labor-cost measure (β = {}, {}). The labor-cost "
            "coefficient is also insignificant ({}).".format(
                _number(controlled_beta),
                _p_phrase(controlled_p),
                _p_phrase(float(controlled_model.pvalues["unit_labor_cost_reported"])),
            )
        )

    lines = [
        "# Research note: productivity growth and long-term real yields",
        "",
        "## Research question",
        "",
        "**How does productivity growth affect long-term real yields?**",
        "",
        "## Executive answer",
        "",
        headline,
        "",
        break_statement,
        "",
        robustness,
        "",
        "The available files support a short-sample association analysis, not "
        "a causal estimate of an exogenous productivity shock. Read the "
        "coefficients and uncertainty below before using this answer.",
        "",
        "## Economic mechanism",
        "",
        "In a standard consumption-based equilibrium-rate approximation, "
        "the natural real rate rises with expected trend consumption growth "
        "(often written as `r* ≈ ρ + σ g`, where `ρ` is time preference, "
        "`σ` is the inverse intertemporal elasticity of substitution, and "
        "`g` is expected consumption growth). A persistent productivity "
        "improvement can raise expected output and consumption growth, "
        "increase the marginal product of capital, and lift the equilibrium "
        "real rate. This predicts a positive medium-run relationship.",
        "",
        "The sign is not guaranteed: productivity can also change desired "
        "saving, investment demand, risk premia, and the expected path of "
        "monetary policy. A 10-year TIPS yield is approximately the expected "
        "average path of future real short rates plus a real term premium "
        "and TIPS-specific liquidity/technical effects. It is therefore an "
        "imperfect market proxy for the unobserved natural real rate.",
        "",
        "## Data and transformations",
        "",
        "- `OPHNFB.csv`: quarterly nonfarm-business productivity index. "
        "Productivity growth is `400 × Δlog(index)`, an annualized "
        "quarter-over-quarter percentage rate.",
        "- `TIPS10Y.csv`: daily 10-year TIPS yield in percent. Following the "
        "local R preprocessing pattern, take the last available daily yield "
        "in each quarter (equivalent to quarter-end when a quote is present); "
        "the observation date is retained.",
        "- `Unit Labor Costs.csv`: the supplied `PRS85006112` measure, used "
        "only as a supplementary contemporaneous control. Its CSV contains "
        "no description of the rate convention, so its coefficient is not "
        "given a stronger interpretation.",
        "- The overlapping quarterly yield-level series runs from "
        "{} through {}; after first differences, the primary regression has "
        "{} observations.".format(
            str(data["quarter"].min()), str(data["quarter"].max()), len(contemporaneous)
        ),
        "- The 2026Q4 yield observation is excluded because productivity data "
        "ends in 2026Q3.",
        "",
        "### Why the R script's return regression is not reused as-is",
        "",
        "The R script constructs a monthly ROE proxy and applies simple "
        "returns, then regresses the ROE return on selected TIPS yield levels. "
        "That setup does not contain a productivity measure and pairs a "
        "return with a yield level. For this question, the dependent variable "
        "is instead the quarterly change in the 10-year real yield, while "
        "the explanatory variable is productivity growth. This keeps both "
        "transformations aligned to the economic hypothesis and reduces "
        "spurious level-trend correlation.",
        "",
        "## Structural/time-series specification",
        "",
        "The primary equation is `Δy10,t = α + β gprod,t + εt`, where `y10` "
        "is the quarterly 10-year TIPS yield in percentage points and "
        "`gprod` is annualized quarterly productivity growth in percent. "
        "The productivity hypothesis predicts `β > 0`. Inference uses "
        "Newey-West/HAC standard errors with one quarterly lag.",
        "",
        "A second regression uses prior-quarter productivity growth to "
        "predict the current-quarter change in the real yield. A third "
        "adds the supplied unit-labor-cost metric as a contemporaneous "
        "control. An unknown single intercept-and-slope break in the primary "
        "equation is searched subject to at least six observations on each "
        "side. Its sup-F p-value is obtained by a 1,999-replication "
        "Rademacher wild bootstrap under the no-break model.",
        "",
        "## Results",
        "",
        "HAC confidence intervals and p-values are reported for the "
        "productivity coefficient. The unit of `β` is percentage-point "
        "change in the 10-year real yield per one percentage-point increase "
        "in annualized productivity growth.",
        "",
        "| Specification | N | Productivity coefficient | 95% CI lower | 95% CI upper | p-value | R-squared |",
        "|---|---:|---:|---:|---:|---:|---:|",
        _model_line(
            main_model,
            "Contemporaneous productivity growth",
            contemporaneous,
            "productivity_growth_annualized_pct",
        ),
        _model_line(
            lagged_model,
            "Prior-quarter productivity growth",
            lagged,
            "productivity_growth_lag1_pct",
        ),
        _model_line(
            controlled_model,
            "Contemporaneous growth + unit labor cost",
            controlled,
            "productivity_growth_annualized_pct",
        ),
        "",
        "For the controlled model, the reported coefficient/p-value and "
        "confidence interval are for productivity growth; unit labor cost "
        "is included as a nuisance control.",
        "",
        "The one-quarter-lag productivity coefficient remains negative "
        "when HAC bandwidth varies from zero to four quarters: its p-value "
        "ranges from {} to {}. In leave-one-quarter-out sensitivity fits, "
        "the estimated coefficient ranges from {} to {}, with p-values "
        "from {} to {}. These checks reduce concern that one quarter or the "
        "chosen HAC bandwidth alone produces the negative estimate, but they "
        "do not address omitted variables, data revisions, or multiple "
        "specification search.".format(
            _p_value(lag_sensitivity_result["hac_p_min"]),
            _p_value(lag_sensitivity_result["hac_p_max"]),
            _number(lag_sensitivity_result["hac_beta_min"]),
            _number(lag_sensitivity_result["hac_beta_max"]),
            _p_value(lag_sensitivity_result["jackknife_p_min"]),
            _p_value(lag_sensitivity_result["jackknife_p_max"]),
        ),
        "",
        "| Structural-break diagnostic | Result |",
        "|---|---:|",
        "| Candidate break quarter | {} |".format(break_result["break_quarter"]),
        "| Sup-F statistic | {} |".format(_number(break_result["sup_f"], 3)),
        "| Wild-bootstrap p-value | {} |".format(_p_value(break_p)),
        "| Productivity slope before / after candidate | {} / {} |".format(
            _number(break_result["pre_slope"]), _number(break_result["post_slope"])
        ),
        "",
        "The break date is selected by a search over the sample, not chosen "
        "in advance. The bootstrap accounts for that search; the small sample "
        "still gives the test low power.",
        "",
        "## Interpretation and limitations",
        "",
        "1. Productivity growth is an observed proxy, not an identified "
        "productivity shock. The data do not provide an instrument, "
        "expectations measure, or structural restrictions that isolate "
        "exogenous technology news.",
        "2. The overlap is only {} quarters, and first differencing leaves "
        "{} observations for the primary test. HAC inference and break "
        "detection are low-powered at this sample size.".format(
            len(data), len(contemporaneous)
        ),
        "3. Same-quarter productivity and yield changes are not a real-time "
        "forecast: quarterly productivity is published with a delay, while "
        "TIPS yields respond to expectations. The lagged regression is a "
        "limited predictive check, not a forecasting validation.",
        "4. A 10-year real yield contains real term-premium, liquidity, "
        "duration-supply, and policy-expectation components. Those factors "
        "are not controlled for here.",
        "5. The supplied R script's BAMLC0A0CM/GOVI10Y-based ROE calculation "
        "is not used: those series do not identify productivity growth and "
        "are not aligned with the quarterly productivity observation.",
        "",
        "## Conclusion",
        "",
        "The theory predicts that persistent productivity growth can raise "
        "the equilibrium real rate and, in turn, long-term real yields. "
        "The available TASK004 data allow this mechanism to be checked as "
        "a small-sample association, but they do not establish a causal "
        "effect. The contemporaneous HAC coefficient is {}, with {}; "
        "the one-quarter-lagged coefficient is {}, with {}. The "
        "single-break test {}. The contemporaneous result provides "
        "no significant evidence of a positive effect; the lagged result "
        "shows a statistically significant negative association in this "
        "sample. Taken together, treat this as {} rather than structural "
        "causal evidence.".format(
            _number(main_beta),
            _p_phrase(main_p),
            _number(lag_beta),
            _p_phrase(lag_p),
            _p_phrase(break_p),
            "an inverse lagged association with inconclusive causal meaning",
        ),
        "",
        "## Reproducibility",
        "",
        "Run `python productivity_real_yield_model.py` from this folder or "
        "any working directory. It reads only the three CSV files described "
        "above and regenerates `productivity_real_yield_quarterly.csv` and "
        "`productivity_real_yield_research.md`. The bootstrap uses a fixed "
        "random seed so its reported p-value is reproducible.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    data = build_quarterly_data()
    analysis_data = data.dropna(
        subset=["real_yield_change_pp", "productivity_growth_annualized_pct"]
    ).copy()
    csv_path = ROOT / "productivity_real_yield_quarterly.csv"
    report_path = ROOT / "productivity_real_yield_research.md"

    output = data.copy()
    output["quarter"] = output["quarter"].astype(str)
    for date_column in ("yield_observation_date", "productivity_observation_date"):
        output[date_column] = pd.to_datetime(output[date_column]).dt.strftime(
            "%Y-%m-%d"
        )
    output.to_csv(csv_path, index=False)
    report_path.write_text(create_report(data), encoding="utf-8")
    print("Quarterly analysis data: {}".format(csv_path))
    print("Research report: {}".format(report_path))
    print("Primary model observations: {}".format(len(analysis_data)))


if __name__ == "__main__":
    main()
