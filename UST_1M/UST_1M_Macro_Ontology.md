# UST_1M Macro Ontology

## 1-month U.S. Treasury constant-maturity yield

**Ontology identifier:** ONTOLOGY_US_UST1M
**Series identifier:** UST_1M
**Canonical public series:** Treasury 1-month daily yield
**Frequency:** Daily
**Units:** Percent per annum
**Geography:** United States
**Agency:** U.S. Department of the Treasury
**Provider:** Treasury XML feed

## 0. Modeling rules

UST_1M is the nominal market yield at the one-month point of the U.S. Treasury par yield curve. It is a short-duration yield, not the federal funds rate, a bank deposit rate or a single Treasury bill's yield. A constant-maturity curve point is fitted from market quotations and can exist even when no security has exactly one month to maturity.

Sign conventions:

- Higher UST_1M means lower prices for existing short-duration securities, all else equal.
- UST_1M is highly sensitive to expected short-term policy rates and money-market conditions.
- It can differ from EFFR, SOFR, T-bill yields and Treasury bill auction yields.

Epistemic labels follow the foundational ontology: observed, mathematical identity, contractual mechanism, theoretical mechanism, empirical causal effect, statistical association, predictive relationship and untested hypothesis.

## 1. Series identity and measurement

The supplied data contain daily Treasury 1-month yields from December 1, 2021 through December 30, 2026. The period includes the policy-tightening and easing cycles, but this ontology does not claim that the CSV is an invariant real-time vintage.

Available sample summary:

- First observation: December 1, 2021, 0.09%.
- Minimum: 0.01% on several observations.
- Maximum: 5.32%.
- Latest observation: December 30, 2026, 4.33%.

The exact curve methodology may change. Preserve missing observations and revisions rather than filling weekends and holidays with zero or forward values.

## 2. Existence

| Entity ID | Entity name | Type | Definition |
|---|---|---|---|
| ent_ust1m_series | UST_1M | MACRO_FINANCIAL_SERIES | Daily nominal 1-month U.S. Treasury constant-maturity yield. |
| ent_ust1m_concept | 1-month nominal Treasury yield | FINANCIAL_CONCEPT | Nominal yield at the one-month point of the U.S. Treasury curve. |
| ent_ust_nominal_curve | U.S. nominal Treasury yield curve | CURVE | Relationship between maturity and nominal Treasury yields. |
| ent_ust1m_par_point | 1-month par curve point | CURVE_POINT | Interpolated short-maturity point on the Treasury par curve. |
| ent_treasury_bill | Treasury bill | FINANCIAL_INSTRUMENT_CLASS | Short-term Treasury debt security. |
| ent_treasury | U.S. Department of the Treasury | GOVERNMENT_INSTITUTION | Debt issuer and curve participant. |
| ent_fed | Federal Reserve System | CENTRAL_BANK | Conducts monetary policy and implements reserve-market policy. |
| ent_fomc | Federal Open Market Committee | POLICY_BODY | Sets the federal funds target range and communicates policy. |
| ent_effr | Effective federal funds rate | INTEREST_RATE | Overnight federal funds market benchmark. |
| ent_iorb | Interest on reserve balances | MONETARY_POLICY_TOOL | Policy implementation and reserve-market incentive. |
| ent_reverse_repo | Overnight reverse repo facility | MONETARY_POLICY_TOOL | Overnight cash investment and reserve-balance tool. |
| ent_sofr | Secured Overnight Financing Rate | INTEREST_RATE | Secured overnight money-market benchmark. |
| ent_tbill_market | Treasury bill market | MARKET | Market for short-term Treasury issuance and secondary trading. |
| ent_money_market_funds | Money market funds | INVESTOR_CLASS | Large holders and buyers of short-term Treasury instruments. |
| ent_treasury_sweep | Treasury cash management | FISCAL_TOOL | Treasury liquidity and issuance management affecting short funding markets. |
| ent_primary_dealers | Primary dealers | MARKET_INTERMEDIARY | Market intermediaries for Treasury securities and auctions. |
| ent_repo_market | Treasury repo market | FUNDING_MARKET | Secured funding market for Treasury inventory. |
| ent_inflation | Inflation | ECONOMIC_CONCEPT | General increase in prices affecting policy and real short rates. |
| ent_fed_funds_futures | Federal funds futures | DERIVATIVE_MARKET | Market-implied expected future policy rates. |
| ent_ois | Overnight index swaps | DERIVATIVE_MARKET | Instruments tracking overnight policy-rate expectations. |
| ent_cpi | Consumer price inflation | ECONOMIC_INDICATOR | Inflation indicator relevant to policy. |
| ent_unemployment | Labor-market slack | ECONOMIC_INDICATOR | Labor-market condition in the policy response. |
| ent_gdp | Real economic growth | ECONOMIC_INDICATOR | Growth influencing policy and inflation expectations. |
| ent_credit_risk | Government credit risk | RISK_VARIABLE | Generally low for U.S. Treasuries but relevant to safe-asset demand. |
| ent_liquidity | Short-term Treasury liquidity | MARKET_VARIABLE | Market depth and trading conditions. |
| ent_safe_haven | Safe-haven demand | MARKET_STATE | Demand for Treasury bills during risk-off episodes. |
| ent_usd | U.S. dollar | CURRENCY | Reserve currency and money-market benchmark. |
| ent_soma | Federal Reserve portfolio | CENTRAL_BANK_BALANCE_SHEET | Official holdings and maturity runoff. |
| ent_dollar_liquidity | Dollar funding liquidity | FUNDING_CONDITION | Availability and cost of dollar funding. |
| ent_corporate_cash | Corporate cash balances | FINANCIAL_VARIABLE | Demand for short-duration Treasury substitutes. |
| ent_term_premium | Short-term term premium | RISK_PREMIUM | Compensation for near-term Treasury uncertainty. |

## 3. Data state observations

The following observations summarize the supplied UST_1M data.

| Observation ID | Period | Yield | Daily change context | Interpretation |
|---|---|---:|---:|---|
| OBS001 | 2021-12-01 | 0.09% | Initial sample | Near-zero short-rate environment. |
| OBS002 | 2022-03-16 | 0.51% | Policy tightening begins | Early tightening repricing. |
| OBS003 | 2022-12-30 | 4.18% | Sharp year-end increase | Policy and inflation repricing. |
| OBS003A | 2023-12-29 | 5.32% | Sample maximum | Restrictive-policy environment. |
| OBS004 | 2024-12-31 | 4.40% | Decline from peak | Policy easing or market repricing. |
| OBS005 | 2025-12-31 | 3.76% | Continued easing | Lower short-rate expectations. |
| OBS006 | 2026-12-30 | 4.33% | Latest observation | Recent increase relative to the prior year-end. |

## 4. Relationships

| Subject | Predicate | Object | Interpretation | Status |
|---|---|---|---|---|
| ent_ust1m_series | MEASURES | ent_ust1m_concept | UST_1M measures the 1-month nominal Treasury yield. | Structural |
| ent_ust1m_series | PUBLISHED_BY | ent_treasury | Treasury supplies the yield curve source. | Institutional |
| ent_fomc | INFLUENCES | ent_effr | FOMC policy sets the overnight policy range. | Policy mechanism |
| ent_effr | INFLUENCES | ent_ust1m_series | Overnight policy rates influence very short Treasury yields. | Statistical / theoretical |
| ent_fed_funds_futures | PREDICTS | ent_ust1m_series | Market policy expectations help forecast near-term yields. | Predictive |
| ent_iORB | INFLUENCES | ent_ust1m_series | Reserve remuneration affects money-market incentives. | Policy mechanism |
| ent_reverse_repo | INFLUENCES | ent_ust1m_series | Facility rates and usage affect money-market demand. | Conditional |
| ent_inflation | INFLUENCES | ent_effr | Inflation pressures can alter the policy reaction. | Conditional |
| ent_gdp | INFLUENCES | ent_effr | Growth influences policy expectations. | Conditional |
| ent_unemployment | INFLUENCES | ent_effr | Labor slack influences policy easing or tightening. | Conditional |
| ent_safe_haven | INFLUENCES | ent_ust1m_series | Flight-to-quality demand can affect Treasury prices and yields. | Conditional |
| ent_liquidity | MODERATES | ent_ust1m_series | Poor liquidity can dislocate short yields. | Conditional |
| ent_treasury_sweep | INFLUENCES | ent_tbill_market | Government cash management influences bill supply and demand. | Institutional |
| ent_ust1m_series | LEADS | ent_corporate_cash | Short rates affect the yield on corporate cash allocations. | Predictive / transmission |
| ent_ust1m_series | INFLUENCES | ent_money_market_funds | Money-fund yields respond to short Treasury rates. | Economic transmission |
| ent_ust1m_series | INFLUENCES | ent_nominal_short_rate | UST_1M contributes to short-rate financial conditions. | Structural |

## 5. Causality

### M001 — Policy-rate repricing

- Cause: FOMC decision or guidance changes expected overnight policy rates.
- Effect: UST_1M rises or falls quickly.
- Channel: Policy communication → futures and OIS repricing → Treasury bill and curve yields.
- Status: EMPIRICALLY IDENTIFIED in high-frequency event studies when properly identified. Proved,j

### M002 — Inflation and policy expectations

- Cause: Inflation surprise changes expected policy reaction.
- Effect: UST_1M may rise if tighter policy is expected.
- Moderators: Credibility and labor-market strength.
- Status: STATISTICAL_ASSOCIATION or THEORETICAL_MECHANISM.
Proved,j

### M003 — Growth and labor-market surprise

- Cause: Strong or weak growth releases alter policy expectations.
- Effect: Short yields usually respond to revised policy-path expectations.
- Status: STATISTICAL_ASSOCIATION.
Proved,j

### M004 — Money-market liquidity

- Cause: Repo stress or reserve scarcity.
- Effect: Short Treasury yields and spreads can dislocate.
- Moderators: Federal Reserve facilities and dealer capacity.
- Status: THEORETICAL_MECHANISM.
Econ

### M005 — Treasury cash-management and bill supply

- Cause: Treasury changes bill issuance or cash-balance policy.
- Effect: Short-bill supply-demand balance can affect UST_1M.
- Status: CONTRACTUAL_MECHANISM plus market effect.
Econ

### M006 — Reverse repo and reserve-facility operations

- Cause: Policy implementation tools and usage change.
- Effect: Money-market demand and short yields adjust.
- Status: CONTRACTUAL_MECHANISM.
Proved,j

### M007 — Safe-haven demand

- Cause: Risk-off stress or funding uncertainty.
- Effect: Treasury bill demand can lower yields, but market dysfunction can also create dislocations.
- Status: THEORETICAL_MECHANISM.
Proved,j

### M008 — Roll-down and maturity structure

- Cause: Time to maturity shortens and the curve changes.
- Effect: Constant-maturity 1-month yields reflect a rolling short-rate point.
- Status: MATHEMATICAL_IDENTITY.
Proved,j

### M009 — Corporate cash allocation

- Cause: UST_1M changes.
- Effect: Corporate and money-fund cash benchmarks change.
- Channel: Higher short yield → higher interest income on cash.
- Status: MARKET TRANSMISSION.
Proved,j

### M010 — Currency and global funding

- Cause: Dollar funding stress or foreign demand.
- Effect: Short Treasury yields may move relative to policy benchmarks.
- Status: STATISTICAL_ASSOCIATION.

Econ

## 6. Conditionality

| Condition ID | Condition | Operator | Why it matters |
|---|---|---|---|
| C001 | UST_1M is increasing | INCREASING | Market expects tightening or near-term policy repricing. |
| C002 | UST_1M is decreasing | DECREASING | Market expects easing or lower short rates. |
| C003 | Policy surprise is hawkish | EXISTS | Short yields may rise. |
| C004 | Policy surprise is dovish | EXISTS | Short yields may fall. |
| C005 | Inflation is above target | EXISTS | Policy pressure may keep short yields elevated. |
| C006 | Growth is weakening | EXISTS | Easing expectations may increase. |
| C007 | Repo funding stress exists | EXISTS | Spreads and short yields may dislocate. |
| C008 | Treasury bill supply is rising | INCREASING | Market absorption can affect clearing yields. |
| C009 | Reverse repo usage is elevated | EXISTS | Money-market demand and policy-facility effects may matter. |
| C010 | Safe-haven demand dominates | EXISTS | Treasury bill yields may fall despite growth concerns. |
| C011 | Market expectations are already priced | EXISTS | Yield response may be muted. |
| C012 | Liquidity is deteriorating | DECREASING | Yield volatility and dislocations may rise. |
| C013 | Corporate cash demand rises | INCREASING | Short-Treasury demand may increase. |
| C014 | Dollar funding costs are elevated | EXISTS | Foreign and dealer demand may change. |
| C015 | Term premium is elevated | EXISTS | Short-end movements may include risk compensation. |

## 7. Transmission paths

| Path ID | Ordered transmission | Net direction | Conditions |
|---|---|---|---|
| PATH001 | FOMC surprise → policy and OIS repricing → UST_1M | Same direction as surprise | Shock is not already priced | P
| PATH002 | Inflation surprise → policy expectations ↑ → UST_1M ↑ | UST_1M ↑ | Inflation persistence and credibility | Econ
| PATH003 | Growth weakness → easing expectations → UST_1M ↓ | UST_1M ↓ | Weak labor and demand | Econ
| PATH004 | Repo stress → funding demand and liquidity effects → short spreads and UST_1M dislocation | Ambiguous | Dealer capacity and facility access | Econ
| PATH005 | Treasury bill supply ↑ → market absorption → short yield concessions | UST_1M potentially ↑ | P
| PATH006 | UST_1M ↑ → money-fund and corporate cash yields ↑ → interest income ↑ | Income ↑ | Cash balances and floating resets | P
| PATH007 | Safe-haven shock → Treasury demand ↑ → UST_1M ↓ | P

## 8. Temporality

Preserve the observation date, publication time, ingestion time and revision time. UST_1M observations are daily market observations; weekends and holidays may be absent. Do not forward-fill missing observations.

Historical regimes:

- 2021–2022: policy normalization and rapid tightening.
- 2023: peak restrictive short-rate conditions.
- 2024–2025: policy easing and declining short-rate expectations.
- 2026: renewed short-rate repricing.

## 9. Probability and scenarios

Probabilities remain unspecified.

| Scenario ID | Shock or condition | Expected UST_1M channel |
|---|---|---|
| SC001 | Hawkish policy surprise | UST_1M rises if not priced | P
| SC002 | Dovish easing surprise | UST_1M falls | P
| SC003 | Persistent inflation | Policy repricing can keep UST_1M elevated | P
| SC004 | Recession | Safe-haven demand and easing expectations lower UST_1M | P
| SC005 | Treasury bill supply shock | Short yield may rise under weak absorption | Econ
| SC006 | Repo or funding stress | Temporary yield dislocation | P
| SC007 | Stable policy and low volatility | UST_1M follows overnight policy expectations | P
| SC008 | Foreign demand shock | Short yields and spreads may react through global funding | Econ

## 10. Evidence

| Evidence ID | Source or title | Evidence use | Limitations |
|---|---|---|---|
| ev_treasury_curve_method | U.S. Treasury daily Treasury yield curve methodology | 1-month curve construction | Fitted curve, not a security-level transaction yield | Needs improvement
| ev_treasury_xml | U.S. Treasury XML daily interest-rate feed | Dataset provenance | Not a complete historical revision database | P
| ev_fed_policy | Federal Reserve policy statements and implementation framework | Policy-rate and reserve-market mechanisms | Communication is not a causal estimate | P
| ev_fed_ois | OIS and policy-expectation research | Short-rate repricing evidence | Market pricing and realized policy differ | P
| ev_fed_repo | Federal Reserve repo and funding research | Short-rate dislocations and liquidity | Regime-specific | P

## 11. Investment actions

Higher UST_1M generally raises interest income on cash and floating short-duration instruments. It can reduce the market value of existing short-duration securities and may tighten financial conditions. Lower UST_1M may reduce cash income and signal easier policy or recession risk.

No investment transaction is recommended.
