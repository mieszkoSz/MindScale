# UST_1M leading corporate cash balances

A fixed SEC panel of 17 large U.S. companies is used to construct aggregate 
cash plus short-term investments for 19 quarter-end observations. 

The dependent variable is the percentage change in the fixed-company aggregate 
cash balance; the independent variable is the quarter-average or quarter-end 
UST_1M yield.

The results are inconclusive for UST_1M leading aggregate corporate cash changes at the tested horizons. 

No horizon from 0 through 4 quarters is statistically significant at the 5% 
level, and the largest reported R-squared is only 0.04796.

The relationship is therefore associational rather than causal and should be 
validated out of sample before investment interpretation.

| Horizon | Yield measure | N | Beta | p-value | 95% CI | R-squared |
|---:|---|---:|---:|---:|---:|---:|
| 0 | ust1m_quarter_average | 18 | -1.0310 | 0.4826 | [-3.9089, 1.8469] | 0.0233 |
| 0 | ust1m_quarter_end | 18 | -1.7004 | 0.3637 | [-5.3694, 1.9686] | 0.0480 |
| 1 | ust1m_quarter_average | 18 | -0.2436 | 0.8035 | [-2.1625, 1.6753] | 0.0021 |
| 1 | ust1m_quarter_end | 18 | -0.4548 | 0.6825 | [-2.6341, 1.7244] | 0.0062 |
| 2 | ust1m_quarter_average | 17 | -0.3342 | 0.8681 | [-4.2777, 3.6092] | 0.0018 |
| 2 | ust1m_quarter_end | 17 | -0.8128 | 0.7313 | [-5.4522, 3.8267] | 0.0090 |
| 3 | ust1m_quarter_average | 16 | -0.1258 | 0.9588 | [-4.9037, 4.6521] | 0.0002 |
| 3 | ust1m_quarter_end | 16 | -0.7602 | 0.7970 | [-6.5519, 5.0314] | 0.0049 |
| 4 | ust1m_quarter_average | 15 | -0.2679 | 0.9150 | [-5.1895, 4.6538] | 0.0005 |
| 4 | ust1m_quarter_end | 15 | -1.0199 | 0.7435 | [-7.1274, 5.0877] | 0.0059 |