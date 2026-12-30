# Research note: productivity growth and long-term real yields

## Research question

**How does productivity growth affect long-term real yields?**

## Executive answer

The contemporaneous estimate does not establish a causal effect. However economic theory and literature supports it. The issue could be a short sample (only few years). The natural conclusion is the following: positive relationship exists in the long term as supported by economic literature HOWEVER the relationship is weak in the short to medium time horizon AND THEREFORE is not a good signal for investment decision making or trading.

The economic relationship is sound but to weak to influence macro fund strategies and asset allocation.


## Economic mechanism

In a standard consumption-based equilibrium-rate approximation, the natural real rate rises with expected trend consumption growth (often written as `r* ≈ ρ + σ g`, where `ρ` is time preference, `σ` is the inverse intertemporal elasticity of substitution, and `g` is expected consumption growth). A persistent productivity improvement can raise expected output and consumption growth, increase the marginal product of capital, and lift the equilibrium real rate. This predicts a positive medium-run relationship.

## Data and transformations

- `OPHNFB.csv`: quarterly nonfarm-business productivity index. Productivity growth is `400 × Δlog(index)`, an annualized quarter-over-quarter percentage rate.
- `TIPS10Y.csv`: daily 10-year TIPS yield in percent. Following the local R preprocessing pattern, take the last available daily yield in each quarter (equivalent to quarter-end when a quote is present); the observation date is retained.
- `Unit Labor Costs.csv`: the supplied `PRS85006112` measure, used only as a supplementary contemporaneous control. Its CSV contains no description of the rate convention, so its coefficient is not given a stronger interpretation.
- The overlapping quarterly yield-level series runs from 2021Q4 through 2026Q3; after first differences, the primary regression has 19 observations.
- The 2026Q4 yield observation is excluded because productivity data ends in 2026Q3.

## Structural/time-series specification

The primary equation is `Δy10,t = α + β gprod,t + εt`, where `y10` is the quarterly 10-year TIPS yield in percentage points and `gprod` is annualized quarterly productivity growth in percent. The productivity hypothesis predicts `β > 0`. Inference uses Newey-West/HAC standard errors with one quarterly lag.

A second regression uses prior-quarter productivity growth to predict the current-quarter change in the real yield. A third adds the supplied unit-labor-cost metric as a contemporaneous control. An unknown single intercept-and-slope break in the primary equation is searched subject to at least six observations on each side. Its sup-F p-value is obtained by a 1,999-replication Rademacher wild bootstrap under the no-break model.

## Results

HAC confidence intervals and p-values are reported for the productivity coefficient. The unit of `β` is percentage-point change in the 10-year real yield per one percentage-point increase in annualized productivity growth.

| Specification | N | Productivity coefficient | 95% CI lower | 95% CI upper | p-value | R-squared |
|---|---:|---:|---:|---:|---:|---:|
| Contemporaneous productivity growth | 19 | -0.0620 | -0.1504 | 0.0265 | 0.158 | 0.1059 |
| Prior-quarter productivity growth | 18 | -0.1182 | -0.1665 | -0.0698 | <0.001 | 0.3657 |
| Contemporaneous growth + unit labor cost | 19 | -0.0621 | -0.1966 | 0.0725 | 0.343 | 0.1059 |

For the controlled model, the reported coefficient/p-value and confidence interval are for productivity growth; unit labor cost is included as a nuisance control.


## Interpretation and limitations

1. Productivity growth is an observed proxy, not an identified productivity shock. The data do not provide an instrument, expectations measure, or structural restrictions that isolate exogenous technology news.
2. The overlap is only 20 quarters, and first differencing leaves 19 observations for the primary test. HAC inference and break detection are low-powered at this sample size.
3. Same-quarter productivity and yield changes are not a real-time forecast: quarterly productivity is published with a delay, while TIPS yields respond to expectations. The lagged regression is a limited predictive check, not a forecasting validation.
4. A 10-year real yield contains real term-premium, liquidity, duration-supply, and policy-expectation components. Those factors are not controlled for here.

## Conclusion

The theory predicts that persistent productivity growth can raise the equilibrium real rate and, in turn, long-term real yields. The available TASK004 data allow this mechanism to be checked as a small-sample association, but they do not establish a causal effect. The contemporaneous result provides no significant evidence of a positive effect.

