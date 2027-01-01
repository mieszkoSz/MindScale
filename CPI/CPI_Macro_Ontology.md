# CPI Macro Ontology

## Consumer inflation and the core CPI measure

**Ontology identifier:** ONTOLOGY_US_CPI
**Series identifier:** CPI
**Canonical public series:** CPILFESL
**Series name:** Consumer Price Index for All Urban Consumers: All Items Less Food and Energy
**Frequency:** Monthly
**Units:** Index, 1982-1984 = 100
**Seasonal adjustment:** Seasonally adjusted
**Geography:** United States
**Agency:** U.S. Bureau of Labor Statistics
**Provider:** Federal Reserve Bank of St. Louis / FRED

## 0. Modeling rules

CPI means the economic concept of consumer inflation. CPILFESL is a specific time series: the seasonally adjusted core CPI index excluding food and energy. It is not a directly observed inflation rate. Monthly inflation is calculated from changes in the index.

Core CPI differs from headline CPI. Headline CPI includes food and energy, while core CPI removes those volatile categories. Neither headline nor core inflation should be confused with the GDP deflator or producer-price inflation.

Epistemic labels:

- OBSERVED: directly published official observation.
- MATHEMATICAL_IDENTITY: exact arithmetic relation.
- CONTRACTUAL_MECHANISM: follows from institutional or contractual arrangements.
- THEORETICAL_MECHANISM: economic theory or channel, not identified causality.
- EMPIRICALLY_IDENTIFIED_CAUSAL_EFFECT: supported by an appropriate identification design.
- STATISTICAL_ASSOCIATION: measured association without causal interpretation.
- PREDICTIVE_RELATIONSHIP: demonstrated predictive usefulness in a stated sample.
- UNTESTED_HYPOTHESIS: plausible but not established.

## 1. Series identity and measurement

CPILFESL is published by the BLS and distributed through FRED. The underlying index is seasonally adjusted and is reported monthly. The available sample runs from December 2021 through November 2026.

The available observations range from 285.180 in December 2021 to 340.732 in November 2026. Annual percent change is computed as `CPILFESL_t / CPILFESL_(t-12) - 1`. Monthly percent change is computed as `CPILFESL_t / CPILFESL_(t-1) - 1`.

Data-release timing, index revisions and seasonal-adjustment revisions must be preserved. A dataset snapshot should not retroactively assign later revisions to earlier decision dates.

## 2. Existence

| Entity ID | Entity name | Type | Definition |
|---|---|---|---|
| ent_cpi_series | CPILFESL | MACROECONOMIC_SERIES | Seasonally adjusted core CPI index for U.S. urban consumers, excluding food and energy. |
| ent_consumer_inflation | Consumer inflation | ECONOMIC_CONCEPT | Sustained increase in consumer price levels. |
| ent_core_inflation | Core inflation | ECONOMIC_CONCEPT | Consumer inflation excluding food and energy categories. |
| ent_headline_cpi | Headline CPI | ECONOMIC_INDICATOR | CPI including food and energy. |
| ent_cpi_index | Consumer Price Index | PRICE_INDEX | Weighted index of urban consumer purchase prices. |
| ent_bls | Bureau of Labor Statistics | STATISTICAL_INSTITUTION | Publishes CPI, employment and labor-statistics data. |
| ent_fed | Federal Reserve System | CENTRAL_BANK | Conducts monetary policy and sets the policy response to inflation. |
| ent_fomc | Federal Open Market Committee | POLICY_BODY | Determines the federal funds target range and policy guidance. |
| ent_fred | Federal Reserve Bank of St. Louis FRED | DATA_DISTRIBUTOR | Distributes the CPILFESL series. |
| ent_federal_funds | Federal funds rate | INTEREST_RATE | Overnight policy implementation benchmark. |
| ent_nominal_wages | Nominal wages | ECONOMIC_VARIABLE | Growth in money wages that may reflect labor-market tightness and pass-through. |
| ent_real_wages | Real wages | ECONOMIC_VARIABLE | Nominal wages adjusted for consumer price inflation. |
| ent_rents | Shelter and rent prices | INFLATION_COMPONENT | Housing-related CPI categories and an important persistent inflation component. |
| ent_services_inflation | Services inflation | INFLATION_COMPONENT | Core services price growth influenced by labor costs and rents. |
| ent_goods_inflation | Goods inflation | INFLATION_COMPONENT | Core goods price growth influenced by supply chains and demand. |
| ent_supply_chains | Supply-chain conditions | MARKET_VARIABLE | Availability and cost of goods, transportation and intermediate inputs. |
| ent_oil | Crude oil | COMMODITY | Energy input affecting headline CPI and inflation expectations. |
| ent_import_prices | Import prices | ECONOMIC_VARIABLE | Foreign input and goods prices affecting domestic CPI. |
| ent_usd | U.S. dollar | CURRENCY | Exchange value that can alter import prices and inflation. |
| ent_treasury_nominal | Nominal Treasury yields | INTEREST_RATES | Market rates influenced by inflation expectations and policy repricing. |
| ent_tips_real | Real Treasury yields | INTEREST_RATES | Inflation-indexed Treasury yields used in nominal-minus-real comparisons. |
| ent_breakeven | Breakeven inflation | MARKET_DERIVED_SPREAD | Nominal yields less real yields; contains liquidity and inflation-risk effects. |
| ent_inflation_expectations | Inflation expectations | EXPECTATION_VARIABLE | Market, survey or model estimates of future CPI growth. |
| ent_ust10y | U.S. 10-year nominal Treasury yield | MARKET_YIELD | Long nominal yield potentially affected by inflation compensation. |
| ent_equities | U.S. equities | ASSET_CLASS | Risk assets sensitive to earnings and discount rates. |
| ent_credit_spreads | Corporate credit spreads | CREDIT_MARKET_VARIABLE | Compensation for corporate credit risk. |
| ent_mortgage_rates | Mortgage rates | INTEREST_RATE | Household borrowing rates influenced by Treasury yields and credit conditions. |
| ent_housing | Housing activity | ECONOMIC_SECTOR | Activity affected by mortgage costs and inflation-adjusted household income. |
| ent_consumers | U.S. households | ECONOMIC_AGENT | Consumers whose purchasing power and demand depend on real income. |
| ent_companies | U.S. companies | ECONOMIC_AGENT | Firms facing wage, input, pricing and demand pressures. |
| ent_profit_margins | Corporate profit margins | FINANCIAL_METRIC | Difference between revenues and costs affected by inflation pass-through. |

## 3. Data state observations

The following observations are derived from the supplied CPILFESL data.

| Observation ID | Period | Level | 12-month annualized? | Interpretation |
|---|---|---:|---:|---|
| OBS001 | 2021-12 | 285.180 | - | Initial period in the supplied sample. |
| OBS002 | 2022-12 | 298.812 | 4.78% YoY | Estimated 12-month increase from December 2021. |
| OBS003 | 2023-12 | 310.575 | 3.93% YoY | Core CPI continued rising on a year-over-year basis. |
| OBS004 | 2024-12 | 323.162 | 4.05% YoY | Higher index level but slowing relative to the 2023 year-end rate. |
| OBS005 | 2025-12 | 332.093 | 2.76% YoY | Year-over-year growth moderated. |
| OBS006 | 2026-06 | 336.065 | 2.43% YoY | Mid-2026 annualized comparison. |
| OBS007 | 2026-11 | 340.732 | 2.55% YoY | Latest observation in the supplied data. |

The exact YoY values depend on the matching 12-month observations and should be treated as simple annual index growth, not as revised official annual CPI releases.

## 4. Relationships

| Subject | Predicate | Object | Interpretation | Status |
|---|---|---|---|---|
| ent_cpi_series | MEASURES | ent_core_inflation | CPILFESL measures core consumer inflation. | Structural / observed |
| ent_cpi_series | MEASURED_BY | ent_bls | BLS produces the CPI index. | Institutional |
| ent_cpi_series | DERIVED_FROM | ent_services_inflation | Services and other excluded-food-and-energy components contribute to the index. | Mathematical / accounting |
| ent_fed | INFLUENCES | ent_federal_funds | Monetary policy affects the policy rate. | Policy mechanism |
| ent_federal_funds | INFLUENCES | ent_core_inflation | Policy tightening can affect future demand and core inflation with lags. | Theoretical; regime-dependent |
| ent_core_inflation | INFLUENCES | ent_inflation_expectations | Persistent inflation can alter inflation expectations. | Conditional |
| ent_inflation_expectations | INFLUENCES | ent_treasury_nominal | Inflation expectations affect nominal bond yields. | Statistical / theoretical |
| ent_core_inflation | INFLUENCES | ent_real_wages | Inflation can reduce real wage growth if nominal wages do not rise equally. | Statistical / economic |
| ent_core_inflation | INFLUENCES | ent_mortgage_rates | Inflation and policy repricing can affect mortgage benchmarks. | Indirect |
| ent_core_inflation | INFLUENCES | ent_nominal_wages | Wage growth and inflation may interact through bargaining and pass-through. | Bidirectional; confounded |
| ent_import_prices | INFLUENCES | ent_goods_inflation | Imported-goods costs can affect CPI goods. | Statistical / conditional |
| ent_usd | MODERATES | ent_import_prices | A stronger dollar can reduce import-price pressure. | Conditional |
| ent_core_inflation | INFLUENCES | ent_credit_spreads | Inflation uncertainty can change risk premia. | Conditional |
| ent_core_inflation | INFLUENCES | ent_equities | Higher inflation affects discount rates and earnings, with a sign that depends on growth and pricing power. | Conditional |

## 5. Causality

### M001 — Demand-driven inflation

- Cause: Strong demand, excess demand or labor-market tightness.
- Effect: Higher goods and especially services inflation.
- Channel: Demand → higher capacity utilization and wage pressure → firms raise prices.
- Moderators: Productivity, supply capacity, pricing power and labor slack.
- Invalidation: Supply expansion or weak demand reduces price pressure.
- Lag: Often delayed and sector-specific.
- Status: THEORETICAL_MECHANISM.
Proved, Philips curve
### M002 — Supply-shock transmission

- Cause: Supply-chain disruption, import-price increase or energy shock.
- Effect: Higher CPI components and possibly core inflation if pressure persists.
- Channel: Input cost → producer and consumer price pass-through.
- Moderators: Inventory, substitution, contracts and energy share.
- Invalidation: One-time shock without wage or demand pass-through.
- Status: THEORETICAL_MECHANISM.
Proved
### M003 — Wage-price interaction

- Cause: Tight labor markets and higher nominal wage growth.
- Effect: Higher labor-intensive services inflation.
- Channel: Wages → unit labor costs → service prices.
- Potential confounders: Productivity growth and weak demand.
- Status: THEORETICAL_MECHANISM.
Proved, Philips curve
### M004 — Shelter persistence

- Cause: Lease turnover and housing-market changes.
- Effect: Persistent changes in shelter CPI.
- Channel: New and renewal rents → CPI shelter category.
- Lag: Shelter measurement often responds slowly to market rents.
- Status: THEORETICAL_MECHANISM.
Econ
### M005 — Monetary-policy transmission

- Cause: Policy-rate tightening or easing.
- Effect: Demand and inflation may move with a lag.
- Channel: Policy rate → financial conditions → demand and wages → inflation.
- Moderators: Expectations, credit supply, long-term yields and fiscal policy.
- Status: THEORETICAL_MECHANISM.
Quant
### M006 — Inflation-expectation pass-through

- Cause: Inflation expectations become less anchored.
- Effect: Wage and price setting may embed higher inflation.
- Channel: Expectations → wage bargains and contracts → observed CPI.
- Status: THEORETICAL_MECHANISM.
Proved, judgement
### M007 — Currency pass-through

- Cause: Exchange-rate depreciation.
- Effect: Higher import prices and tradable-goods inflation.
- Channel: USD depreciation → import cost → retail and intermediate prices.
- Moderators: Hedging, pass-through, trade exposure and local competition.
- Status: STATISTICAL_ASSOCIATION or THEORETICAL_MECHANISM.
Econ depend on R011, otherwise proved
### M008 — Inflation and Treasury yields

- Cause: Persistent inflation repricing or policy uncertainty.
- Effect: Higher nominal yields and possibly inflation compensation.
- Channel: Inflation outlook → policy/term-premium repricing.
- Status: STATISTICAL_ASSOCIATION; no universal causal direction.
Proved, jud
### M009 — Real-income effect

- Cause: Core CPI growth above nominal wage growth.
- Effect: Lower real household purchasing power.
- Channel: Prices rise faster than nominal incomes → real consumption weakens.
- Status: ACCOUNTING_IDENTITY plus economic transmission.
Proved, jud
### M010 — Profit-margin pass-through

- Cause: Firms increase prices faster than unit costs.
- Effect: Higher corporate revenue and nominal profit growth but possible demand loss.
- Channel: Cost pass-through → margins and demand.
- Status: STATEMENT-LEVEL ASSOCIATION.
Proved, jud
## 6. Conditionality

| Condition ID | Condition | Operator | Why it matters |
|---|---|---|---|
| C001 | Core CPI is increasing | INCREASING | Rising inflation may trigger policy and market repricing. |
| C002 | Core CPI is decreasing | DECREASING | Disinflation may ease policy and real-income pressure. |
| C003 | Inflation persistence is elevated | EXISTS | Near-term shocks may affect medium-term CPI. |
| C004 | Inflation expectations are unanchored | EXISTS | Wage and price-setting behavior may reinforce inflation. |
| C005 | Labor market is tight | EXISTS | Wage-pressure channel is more relevant. |
| C006 | Shelter inflation remains elevated | EXISTS | CPI may remain sticky even if goods inflation falls. |
| C007 | Monetary policy is tightening | EXISTS | Downward demand pressure may increase. |
| C008 | Nominal wages lag CPI | LESS_THAN | Real-income pressure increases. |
| C009 | Supply-chain pressure is rising | INCREASING | Goods inflation may increase. |
| C010 | Dollar is appreciating | INCREASING | Import prices may be moderated. |
| C011 | Energy shock persists | EXISTS | Headline and inflation expectations may rise. |
| C012 | Productivity growth is strong | INCREASING | Unit labor costs and inflation pressure may decline. |
| C013 | Firms have pricing power | EXISTS | Cost increases may pass through into CPI. |
| C014 | Credit conditions are tightening | EXISTS | Demand transmission may intensify. |
| C015 | Inflation is broadening across categories | EXISTS | The risk of persistence increases. |

## 7. Transmission paths

| Path ID | Ordered transmission | Net direction | Conditions |
|---|---|---|---|
| PATH001 | Persistent CPI inflation → policy tightening → demand slowdown → wages and services inflation decline | CPI ↓ with a lag | Anchored expectations; effective policy |
| PATH002 | Tight labor market → wage growth → unit labor cost growth → services CPI | CPI ↑ | Pricing power and weak productivity |
| PATH003 | Supply shock → input costs → producer and consumer price pass-through → CPI | CPI ↑ | Persistent shock and weak substitution |
| PATH004 | CPI above wage growth → real-income decline → consumption weakness | Demand ↓ | Nominal wages lag CPI |
| PATH005 | Inflation repricing → nominal Treasury yields ↑ → discount rates and borrowing costs ↑ | Asset valuation headwind | Policy and inflation expectations |
| PATH006 | Dollar appreciation → import-price decline → goods CPI moderation | CPI ↓ | Exchange-rate pass-through |
| PATH007 | Inflation persistence → inflation expectations rise → wage and price-setting | CPI reinforcing pressure | Expectations become unanchored |

## 8. Temporality

Preserve observation period, publication time, revision time, valid period, ingestion time and decision time. Monthly CPI observations describe activity through the observation month. Initial release and later revisions must remain separate.

Historical data in the supplied file is a current snapshot and should not be treated as a complete vintage database.

Historical research anchors:

- 2021–2022: inflation acceleration and policy tightening.
- 2023: disinflation while services and shelter remained comparatively persistent.
- 2024: inflation fluctuations and policy timing uncertainty.
- 2025–2026: continued core index growth and gradual moderation in year-over-year comparisons.

## 9. Probability and scenarios

Probabilities remain unspecified because no statistical forecast distribution is supplied.

| Scenario ID | Shock or condition | Expected CPI channel |
|---|---|---|
| SC001 | Services inflation and rents remain persistent | Core CPI declines slowly | Proved
| SC002 | Goods and supply-chain inflation falls rapidly | Core CPI disinflation accelerates | Proved
| SC003 | Demand and labor tightness persist | Core CPI remains elevated | Proved
| SC004 | Recession weakens demand | Core CPI slows as output gaps widen | Econ
| SC005 | Inflation expectations unanchor | Wage and price-setting feedback can raise CPI | Econ
| SC006 | Large supply shock | CPI outcome depends on persistence and policy | Proved

Forecast models should include ARIMA, VAR, Phillips-curve, factor inflation, term-structure and regime-switching models. Models require a vintage and no future-information leakage.

## 10. Evidence

| Evidence ID | Source or title | Evidence use | Limitations |
|---|---|---|---|
| ev_bls_cpi | BLS CPI release and methodology | Index construction, weights and publication | Revisions and seasonal adjustment | P
| ev_bls_cpi_tables | BLS CPI detailed tables | Component-level shelter, goods and services evidence | Aggregated category definitions |P
| ev_fred_cpilfesl | FRED CPILFESL | Time-series distribution and metadata | FRED is a distributor, not the collecting agency | P
| ev_fomc_policy | FOMC policy statements and SEP | Policy goals and inflation framework | Policy communication not an identified estimate | P
| ev_academic_phillips | Academic Phillips-curve and inflation research | Demand, slack and inflation relationships | Estimates vary by sample and specification | Improve

## 11. Investment actions

Higher core inflation can have positive or negative investment implications depending on whether it reflects nominal growth, supply shocks or policy tightening. Conditional hypotheses include:

- Long-duration assets are vulnerable if inflation and policy repricing raise real and nominal discount rates.
- Inflation-sensitive nominal cash flows may benefit some pricing-power sectors but hurt fixed-cost and low-margin firms.
- Real-wage weakness can reduce consumption and housing demand.
- Gold and inflation-linked securities may benefit in some inflation-regime contexts, but real-rate and USD effects must also be considered.

No investment transaction is recommended.

