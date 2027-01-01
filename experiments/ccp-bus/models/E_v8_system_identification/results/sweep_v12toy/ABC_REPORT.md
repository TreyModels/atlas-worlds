# v8b ABC report (sweep `v12toy`, synthetic)

Valid simulations: 15850; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, phd_ratio, months_median, neigh_ratio, seq_rr, rank_gradient, senior_growth, senior_surge.

## 1. Sensitivity (PRCC); inert = |PRCC| < 0.1 on every statistic

Not used by rule null (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### null
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_h_former            -0.69      -0.00           0.67         0.01    0.00          -0.01           0.06          0.03
p_lookback             0.14       0.01           0.61         0.00    0.05           0.05           0.13          0.06
p_c0                  -0.26      -0.02           0.25         0.01   -0.01          -0.18           0.02         -0.00
p_alpha                0.03      -0.00          -0.03         0.05    0.03           0.09           0.01          0.07
p_g_rank               0.10       0.05          -0.00        -0.03    0.01           0.63          -0.00          0.02
p_kappa               -0.05      -0.02           0.08        -0.03    0.01          -0.02           0.03          0.05
p_h_routine            0.18       0.00          -0.40         0.04    0.03          -0.27          -0.07         -0.04
p_pol_rate             0.01       0.02           0.00        -0.01   -0.01          -0.03          -0.03          0.02
p_core_recruit         0.02       0.02          -0.05         0.02   -0.04          -0.03          -0.00         -0.00
p_obs_deliv_noise     -0.04      -0.02           0.02         0.01    0.00          -0.00           0.01          0.02
```
Inert: alpha, kappa, pol_rate, core_recruit, obs_deliv_noise

Not used by rule bus_threat (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_threat
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_h_former            -0.74      -0.04           0.59        -0.26   -0.07          -0.16           0.01          0.07
p_lookback             0.15      -0.04           0.40        -0.12   -0.02          -0.02           0.09          0.04
p_c0                  -0.19       0.02           0.17         0.01   -0.01          -0.08          -0.01          0.00
p_alpha                0.01      -0.02           0.03        -0.02    0.04           0.07          -0.00          0.03
p_g_rank               0.05      -0.02           0.02        -0.01   -0.04           0.46           0.00          0.06
p_kappa               -0.07      -0.03           0.12        -0.02    0.02          -0.02           0.00         -0.02
p_h_routine           -0.27      -0.08           0.15        -0.28    0.02          -0.36          -0.06          0.05
p_pol_rate             0.37       0.05          -0.50         0.03    0.06          -0.09           0.02          0.02
p_core_recruit         0.02       0.01          -0.04         0.06   -0.00           0.02          -0.00          0.02
p_obs_deliv_noise     -0.01       0.01           0.02        -0.03   -0.01           0.01          -0.02         -0.00
p_a_succ              -0.16       0.13           0.25        -0.13    0.03           0.31           0.03          0.40
p_succ_mix            -0.36       0.21           0.33        -0.06    0.04           0.01          -0.01          0.16
p_s_succ              -0.14       0.06           0.18         0.06   -0.03           0.17           0.03         -0.12
p_a_clq                0.17      -0.05          -0.13         0.06   -0.01           0.02           0.02          0.08
p_w_size               0.10      -0.03          -0.17         0.03   -0.01          -0.04           0.01          0.08
p_w_cohesion           0.07      -0.01          -0.04        -0.01   -0.00          -0.02          -0.01          0.04
p_w_resource           0.09      -0.03          -0.10         0.02    0.06           0.01          -0.08         -0.00
p_takedown             0.41      -0.11          -0.60         0.54    0.03          -0.42          -0.01         -0.06
p_w_deliv              0.03       0.02          -0.05         0.04    0.00          -0.02          -0.02          0.00
p_talk_feedback        0.04       0.00          -0.01        -0.00    0.01          -0.01           0.01          0.02
```
Inert: alpha, core_recruit, obs_deliv_noise, w_cohesion, w_resource, w_deliv, talk_feedback

Not used by rule bus_shield (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_shield
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_h_former            -0.70      -0.07           0.56        -0.25   -0.04          -0.16          -0.05          0.03
p_lookback             0.09      -0.03           0.44        -0.12   -0.01          -0.09           0.10          0.08
p_c0                  -0.19       0.01           0.18         0.02   -0.05          -0.11          -0.00         -0.01
p_alpha                0.01      -0.01          -0.00         0.01   -0.02           0.03           0.03          0.09
p_g_rank               0.03      -0.02           0.03        -0.04    0.02           0.46          -0.06          0.03
p_kappa               -0.03       0.01           0.03        -0.01   -0.02           0.00           0.02          0.03
p_h_routine           -0.20      -0.14           0.12        -0.25   -0.01          -0.35          -0.09          0.06
p_pol_rate             0.15      -0.01          -0.35         0.02    0.08          -0.12          -0.06          0.01
p_core_recruit        -0.02      -0.02           0.01         0.04    0.01          -0.00          -0.02          0.00
p_obs_deliv_noise      0.02       0.02           0.02         0.03   -0.04           0.00          -0.02         -0.00
p_a_succ              -0.22      -0.01           0.48        -0.10   -0.05           0.26          -0.32          0.35
p_succ_mix            -0.38       0.25           0.38        -0.10    0.07           0.09          -0.05          0.13
p_s_succ              -0.15      -0.02           0.27         0.02   -0.01           0.06           0.05          0.20
p_a_clq                0.11      -0.08          -0.03         0.03    0.02           0.05          -0.04          0.05
p_w_size               0.04      -0.01          -0.06         0.04   -0.05          -0.02          -0.02          0.05
p_w_cohesion           0.05      -0.00          -0.02         0.04   -0.01          -0.01          -0.04         -0.00
p_w_resource           0.04      -0.04          -0.04         0.02    0.01           0.01          -0.01          0.07
p_takedown             0.37      -0.05          -0.55         0.50    0.02          -0.36          -0.01         -0.03
p_w_deliv             -0.01       0.01           0.00        -0.02    0.02          -0.00          -0.01          0.01
p_talk_feedback       -0.00       0.02          -0.02        -0.03   -0.02           0.01           0.01         -0.01
p_b_f                  0.07       0.01          -0.20         0.00    0.04          -0.10           0.24         -0.06
p_b_age               -0.18       0.00           0.28        -0.02   -0.05           0.11          -0.14          0.08
p_a_shield            -0.16       0.08           0.15        -0.00    0.03          -0.02          -0.05         -0.01
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, w_size, w_cohesion, w_resource, w_deliv, talk_feedback

Not used by rule mao (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_nsc, b_data, b_reg, b_senior, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### mao
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_h_former            -0.68      -0.08           0.59        -0.03   -0.03          -0.17          -0.05         -0.01
p_lookback             0.06      -0.05           0.60         0.03   -0.02          -0.08           0.11          0.02
p_c0                  -0.13      -0.02           0.18        -0.01    0.01          -0.04          -0.04         -0.05
p_alpha                0.03      -0.05           0.01         0.03    0.01           0.04          -0.01          0.03
p_g_rank               0.08      -0.05           0.07        -0.02    0.03           0.40          -0.07         -0.09
p_kappa               -0.07       0.03           0.09         0.04    0.02          -0.01          -0.00         -0.01
p_h_routine           -0.00      -0.10          -0.07        -0.08   -0.03          -0.18          -0.03         -0.09
p_pol_rate             0.14       0.00          -0.48         0.10    0.03          -0.16          -0.29          0.18
p_core_recruit        -0.07       0.04           0.04         0.03    0.01          -0.02          -0.00         -0.07
p_obs_deliv_noise     -0.01       0.00          -0.00         0.02    0.03           0.03           0.02         -0.01
p_succ_mix            -0.22       0.16           0.16         0.15    0.02          -0.18          -0.04          0.03
p_s_succ              -0.03       0.05           0.08         0.16   -0.01           0.05           0.03          0.12
p_b_f                 -0.02       0.03          -0.14         0.05    0.00          -0.10           0.02          0.17
p_b_age                0.07      -0.02          -0.20         0.04    0.02          -0.07          -0.15          0.17
p_a_shield            -0.31       0.04           0.26         0.02    0.06          -0.05          -0.03          0.00
p_a_crit               0.18      -0.15           0.23        -0.06   -0.08           0.08          -0.57          0.23
p_a_heir               0.29       0.08           0.07         0.06    0.01           0.55          -0.21          0.08
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise

Not used by rule bus_delivery (all NaN, excluded from PRCC): a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_delivery
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_h_former            -0.77      -0.00           0.67        -0.03    0.01          -0.09          -0.06          0.01
p_lookback             0.17       0.01           0.64        -0.02   -0.00           0.01           0.15          0.04
p_c0                  -0.13      -0.02           0.13         0.00    0.09           0.05           0.06          0.03
p_alpha                0.06       0.02          -0.06         0.07    0.05           0.01           0.11          0.11
p_g_rank               0.25       0.00          -0.17         0.03    0.09           0.60           0.09          0.05
p_kappa               -0.05      -0.02           0.08        -0.02    0.04           0.04           0.01          0.02
p_h_routine            0.12       0.01          -0.32        -0.21   -0.04          -0.15          -0.13         -0.08
p_pol_rate             0.15       0.00          -0.44         0.20    0.09          -0.38           0.09          0.11
p_core_recruit         0.01      -0.05          -0.00         0.01   -0.00           0.02           0.07          0.00
p_obs_deliv_noise      0.02      -0.00          -0.01         0.01    0.00          -0.02           0.01         -0.00
p_a_c                  0.37      -0.01          -0.08         0.21    0.03           0.56          -0.08          0.01
p_tol                 -0.02      -0.01           0.01        -0.06   -0.04           0.01          -0.02         -0.02
p_a_d                  0.00       0.02           0.00         0.11    0.07          -0.01           0.00         -0.00
p_a_pf                 0.08      -0.00          -0.05        -0.03   -0.01           0.00           0.00          0.00
```
Inert: kappa, core_recruit, obs_deliv_noise, tol, a_pf

Not used by rule paranoid (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, a_f, a_core, a_n, f_min, k_cons

### paranoid
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_h_former            -0.87       0.00           0.74        -0.04   -0.01          -0.24          -0.08         -0.01
p_lookback             0.09       0.02           0.74         0.01   -0.04          -0.02           0.15          0.08
p_c0                  -0.16      -0.01           0.16         0.01   -0.00          -0.00           0.07         -0.01
p_alpha                0.05       0.01           0.03        -0.00    0.03           0.02          -0.01          0.01
p_g_rank               0.10       0.02          -0.04         0.03   -0.01           0.33          -0.08          0.04
p_kappa               -0.01      -0.02           0.04         0.00   -0.01          -0.04           0.03         -0.01
p_h_routine            0.05      -0.02          -0.27        -0.06    0.02          -0.12          -0.15          0.08
p_pol_rate             0.10       0.01          -0.71         0.09    0.02          -0.49           0.07         -0.13
p_core_recruit        -0.04       0.00           0.01         0.03   -0.02          -0.03          -0.00          0.01
p_obs_deliv_noise     -0.04      -0.00           0.01         0.02    0.00           0.03           0.03         -0.00
p_s_succ               0.16      -0.00          -0.27         0.10    0.06           0.23           0.02         -0.50
p_g_trend             -0.00      -0.03          -0.40        -0.10    0.01          -0.28           0.40          0.20
p_a_rank               0.32       0.02          -0.29        -0.01    0.02           0.56          -0.01         -0.15
p_a_sig               -0.01       0.03           0.07        -0.02    0.03          -0.09           0.01          0.08
p_a_c_weak             0.10       0.02          -0.02        -0.01   -0.02           0.21          -0.01          0.01
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, a_sig

Not used by rule stalin (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak

### stalin
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_h_former            -0.75       0.02           0.70         0.04    0.01          -0.01           0.05          0.02
p_lookback             0.13       0.01           0.70         0.05    0.01           0.04           0.19          0.11
p_c0                  -0.22       0.03           0.26         0.01    0.00          -0.11           0.01          0.02
p_alpha                0.00       0.04           0.02         0.04    0.04           0.09           0.02          0.03
p_g_rank               0.10       0.04          -0.03        -0.02    0.00           0.54           0.01          0.01
p_kappa               -0.01      -0.04           0.06        -0.02   -0.02          -0.01          -0.03         -0.04
p_h_routine            0.33      -0.01          -0.47         0.09   -0.08          -0.01          -0.01         -0.04
p_pol_rate            -0.23      -0.04          -0.02        -0.02    0.15          -0.32          -0.09         -0.09
p_core_recruit        -0.14       0.03           0.14         0.02    0.01           0.03           0.02         -0.02
p_obs_deliv_noise     -0.00       0.01           0.00         0.04    0.01          -0.00           0.00         -0.01
p_a_f                 -0.02      -0.05           0.03         0.02   -0.02           0.01           0.05          0.03
p_a_core              -0.20      -0.02           0.15         0.02    0.01          -0.05           0.04         -0.01
p_a_n                 -0.02      -0.00           0.02        -0.04    0.13           0.01          -0.02          0.01
p_f_min               -0.12       0.05           0.03        -0.02    0.07          -0.17           0.01         -0.00
p_k_cons               0.08      -0.01           0.02         0.03   -0.04           0.12          -0.02          0.03
```
Inert: alpha, kappa, obs_deliv_noise, a_f

Not used by rule capacity (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### capacity
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_h_former            -0.79       0.01           0.71        -0.07   -0.04           0.04          -0.00         -0.02
p_lookback             0.29      -0.04           0.68         0.03    0.03           0.05           0.18          0.13
p_c0                  -0.35       0.00           0.31         0.00   -0.03          -0.12           0.02          0.02
p_alpha                0.06       0.02          -0.02         0.07    0.05           0.09           0.03          0.03
p_g_rank               0.17      -0.02           0.00        -0.02   -0.03           0.65          -0.08         -0.04
p_kappa               -0.04      -0.02           0.04        -0.02   -0.05          -0.01          -0.02          0.01
p_h_routine            0.26       0.01          -0.57         0.07    0.00          -0.29          -0.14         -0.07
p_pol_rate             0.03       0.01          -0.02        -0.02    0.01           0.07           0.03          0.05
p_core_recruit         0.04      -0.01          -0.04         0.00    0.05           0.07          -0.00         -0.03
p_obs_deliv_noise     -0.01      -0.01           0.02         0.01   -0.02          -0.01          -0.03         -0.01
p_b_nsc                0.03      -0.03          -0.22         0.00   -0.01          -0.16          -0.12         -0.13
p_b_data              -0.02      -0.03          -0.09         0.03   -0.02          -0.26           0.34          0.25
p_b_reg               -0.01      -0.01          -0.00        -0.01   -0.01          -0.17           0.23          0.35
p_b_senior             0.23       0.00          -0.19        -0.04   -0.01           0.61           0.41          0.48
```
Inert: alpha, kappa, pol_rate, core_recruit, obs_deliv_noise

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_shield  mao  bus_delivery  paranoid  stalin  capacity
null            19           4           4    3             4         5       6         6
bus_threat       2          26           5    1             2         3       1         0
bus_shield       4          15           9    2             5        10       4         1
mao              3           5           3   17            12         6       8         2
bus_delivery     0           2           3    3            16        13       7         6
paranoid         0           2           0    0             3        39       2         0
stalin           3           2           0    2             5         7      37         4
capacity         4           0           0    1             6         2       4        30
```
Accuracy 0.48

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "senior_growth": 4.022, "senior_surge": 1.82}

Posterior rule weights (equal prior draws):
```
null            0.025
bus_threat      0.070
bus_shield      0.120
mao             0.259
bus_delivery    0.127
paranoid        0.000
stalin          0.025
capacity        0.373
```

**ABC self-test accuracy is below 0.6: these weights are not informative.**

Posterior-predictive medians (accepted draws):
```
              xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge  top_prevalence  political_share
rule                                                                                                                                              
bus_delivery     1.475      1.214           90.0        1.191   1.079          1.128          1.513         1.404           0.733            0.614
bus_shield       2.048      1.250           66.0        1.478   0.909          1.225          1.550         1.216           0.661            0.382
bus_threat       1.536      1.242           78.0        1.555   0.969          1.205          1.154         1.018           0.717            0.437
capacity         1.076      1.122          102.0        1.103   0.983          0.923          1.812         1.435           0.624            0.000
mao              1.080      1.224           78.0        1.248   1.089          1.170          1.429         1.500           0.602            0.604
null             1.816      1.185          102.0        1.287   1.077          1.162          2.562         1.470           0.561            0.000
stalin           1.333      1.291          111.0        1.363   0.722          1.078          1.090         1.215           0.560            0.386
```

### Accepted settings: null (n=4)
```
                   0.1    0.5     0.9
h_former         0.236  0.397   0.830
lookback         8.336  9.514  16.649
c0              -1.510 -1.448  -0.882
alpha            0.688  1.124   1.294
g_rank           0.575  0.645   1.524
kappa            0.225  0.250   0.354
h_routine        0.008  0.011   0.019
pol_rate         0.009  0.015   0.022
core_recruit     0.382  0.434   0.440
obs_deliv_noise  0.044  0.062   0.077
a_c                NaN    NaN     NaN
tol                NaN    NaN     NaN
a_d                NaN    NaN     NaN
a_pf               NaN    NaN     NaN
a_succ             NaN    NaN     NaN
succ_mix           NaN    NaN     NaN
s_succ             NaN    NaN     NaN
a_clq              NaN    NaN     NaN
w_size             NaN    NaN     NaN
w_cohesion         NaN    NaN     NaN
w_resource         NaN    NaN     NaN
takedown           NaN    NaN     NaN
w_deliv            NaN    NaN     NaN
talk_feedback      NaN    NaN     NaN
b_f                NaN    NaN     NaN
b_age              NaN    NaN     NaN
a_shield           NaN    NaN     NaN
b_nsc              NaN    NaN     NaN
b_data             NaN    NaN     NaN
b_reg              NaN    NaN     NaN
b_senior           NaN    NaN     NaN
a_crit             NaN    NaN     NaN
a_heir             NaN    NaN     NaN
g_trend            NaN    NaN     NaN
a_rank             NaN    NaN     NaN
a_sig              NaN    NaN     NaN
a_c_weak           NaN    NaN     NaN
a_f                NaN    NaN     NaN
a_core             NaN    NaN     NaN
a_n                NaN    NaN     NaN
f_min              NaN    NaN     NaN
k_cons             NaN    NaN     NaN
```

### Accepted settings: stalin (n=4)
```
                   0.1     0.5     0.9
h_former         0.316   0.403   0.831
lookback         9.268  12.949  17.786
c0              -1.713  -1.477  -1.025
alpha            1.033   1.208   1.440
g_rank           0.652   0.864   1.282
kappa            0.150   0.317   0.474
h_routine        0.009   0.010   0.011
pol_rate         0.006   0.010   0.019
core_recruit     0.401   0.445   0.480
obs_deliv_noise  0.045   0.061   0.069
a_c                NaN     NaN     NaN
tol                NaN     NaN     NaN
a_d                NaN     NaN     NaN
a_pf               NaN     NaN     NaN
a_succ             NaN     NaN     NaN
succ_mix           NaN     NaN     NaN
s_succ             NaN     NaN     NaN
a_clq              NaN     NaN     NaN
w_size             NaN     NaN     NaN
w_cohesion         NaN     NaN     NaN
w_resource         NaN     NaN     NaN
takedown           NaN     NaN     NaN
w_deliv            NaN     NaN     NaN
talk_feedback      NaN     NaN     NaN
b_f                NaN     NaN     NaN
b_age              NaN     NaN     NaN
a_shield           NaN     NaN     NaN
b_nsc              NaN     NaN     NaN
b_data             NaN     NaN     NaN
b_reg              NaN     NaN     NaN
b_senior           NaN     NaN     NaN
a_crit             NaN     NaN     NaN
a_heir             NaN     NaN     NaN
g_trend            NaN     NaN     NaN
a_rank             NaN     NaN     NaN
a_sig              NaN     NaN     NaN
a_c_weak           NaN     NaN     NaN
a_f              1.599   2.140   2.556
a_core           0.652   0.965   1.224
a_n              0.247   0.402   0.780
f_min            0.190   0.325   0.345
k_cons           1.356   2.040   2.408
```

### Accepted settings: mao (n=41)
```
                   0.1    0.5     0.9
h_former         0.373  0.725   1.429
lookback         5.570  9.445  16.296
c0              -1.629 -1.247  -0.774
alpha            0.585  0.948   1.426
g_rank           0.635  1.021   2.652
kappa            0.124  0.285   0.435
h_routine        0.009  0.014   0.021
pol_rate         0.007  0.017   0.022
core_recruit     0.337  0.457   0.577
obs_deliv_noise  0.028  0.054   0.090
a_c                NaN    NaN     NaN
tol                NaN    NaN     NaN
a_d                NaN    NaN     NaN
a_pf               NaN    NaN     NaN
a_succ             NaN    NaN     NaN
succ_mix         0.352  0.657   0.942
s_succ           0.223  0.818   1.076
a_clq              NaN    NaN     NaN
w_size             NaN    NaN     NaN
w_cohesion         NaN    NaN     NaN
w_resource         NaN    NaN     NaN
takedown           NaN    NaN     NaN
w_deliv            NaN    NaN     NaN
talk_feedback      NaN    NaN     NaN
b_f              0.859  1.625   2.506
b_age            0.175  1.275   1.782
a_shield         0.214  1.762   2.687
b_nsc              NaN    NaN     NaN
b_data             NaN    NaN     NaN
b_reg              NaN    NaN     NaN
b_senior           NaN    NaN     NaN
a_crit           0.420  1.306   1.930
a_heir           0.487  1.530   2.544
g_trend            NaN    NaN     NaN
a_rank             NaN    NaN     NaN
a_sig              NaN    NaN     NaN
a_c_weak           NaN    NaN     NaN
a_f                NaN    NaN     NaN
a_core             NaN    NaN     NaN
a_n                NaN    NaN     NaN
f_min              NaN    NaN     NaN
k_cons             NaN    NaN     NaN
```

### Accepted settings: capacity (n=59)
```
                   0.1     0.5     0.9
h_former         0.183   0.606   1.156
lookback         5.451  10.549  18.109
c0              -1.602  -1.252  -0.739
alpha            0.612   0.943   1.368
g_rank           0.598   0.943   1.934
kappa            0.210   0.323   0.452
h_routine        0.009   0.014   0.022
pol_rate         0.006   0.016   0.023
core_recruit     0.324   0.413   0.554
obs_deliv_noise  0.025   0.062   0.091
a_c                NaN     NaN     NaN
tol                NaN     NaN     NaN
a_d                NaN     NaN     NaN
a_pf               NaN     NaN     NaN
a_succ             NaN     NaN     NaN
succ_mix           NaN     NaN     NaN
s_succ             NaN     NaN     NaN
a_clq              NaN     NaN     NaN
w_size             NaN     NaN     NaN
w_cohesion         NaN     NaN     NaN
w_resource         NaN     NaN     NaN
takedown           NaN     NaN     NaN
w_deliv            NaN     NaN     NaN
talk_feedback      NaN     NaN     NaN
b_f                NaN     NaN     NaN
b_age              NaN     NaN     NaN
a_shield           NaN     NaN     NaN
b_nsc            0.063   0.429   0.700
b_data           0.339   0.939   1.292
b_reg            0.127   0.545   0.853
b_senior         0.054   0.216   0.641
a_crit             NaN     NaN     NaN
a_heir             NaN     NaN     NaN
g_trend            NaN     NaN     NaN
a_rank             NaN     NaN     NaN
a_sig              NaN     NaN     NaN
a_c_weak           NaN     NaN     NaN
a_f                NaN     NaN     NaN
a_core             NaN     NaN     NaN
a_n                NaN     NaN     NaN
f_min              NaN     NaN     NaN
k_cons             NaN     NaN     NaN
```

### Accepted settings: bus_delivery (n=20)
```
                   0.1    0.5     0.9
h_former         0.158  0.375   1.073
lookback         6.062  9.291  15.858
c0              -1.488 -1.134  -0.780
alpha            0.669  1.241   1.479
g_rank           0.771  1.252   2.268
kappa            0.162  0.302   0.421
h_routine        0.009  0.015   0.019
pol_rate         0.009  0.017   0.023
core_recruit     0.339  0.434   0.580
obs_deliv_noise  0.025  0.048   0.077
a_c              0.540  1.052   1.425
tol              0.092  0.171   0.354
a_d              2.262  4.327   5.628
a_pf             0.390  0.856   1.424
a_succ             NaN    NaN     NaN
succ_mix           NaN    NaN     NaN
s_succ             NaN    NaN     NaN
a_clq              NaN    NaN     NaN
w_size             NaN    NaN     NaN
w_cohesion         NaN    NaN     NaN
w_resource         NaN    NaN     NaN
takedown           NaN    NaN     NaN
w_deliv            NaN    NaN     NaN
talk_feedback      NaN    NaN     NaN
b_f                NaN    NaN     NaN
b_age              NaN    NaN     NaN
a_shield           NaN    NaN     NaN
b_nsc              NaN    NaN     NaN
b_data             NaN    NaN     NaN
b_reg              NaN    NaN     NaN
b_senior           NaN    NaN     NaN
a_crit             NaN    NaN     NaN
a_heir             NaN    NaN     NaN
g_trend            NaN    NaN     NaN
a_rank             NaN    NaN     NaN
a_sig              NaN    NaN     NaN
a_c_weak           NaN    NaN     NaN
a_f                NaN    NaN     NaN
a_core             NaN    NaN     NaN
a_n                NaN    NaN     NaN
f_min              NaN    NaN     NaN
k_cons             NaN    NaN     NaN
```

### Accepted settings: bus_shield (n=19)
```
                   0.1     0.5     0.9
h_former         0.489   0.820   1.185
lookback         5.532  11.986  16.937
c0              -1.629  -1.326  -0.823
alpha            0.611   0.915   1.225
g_rank           0.583   1.083   1.947
kappa            0.156   0.248   0.434
h_routine        0.009   0.014   0.024
pol_rate         0.005   0.012   0.022
core_recruit     0.334   0.468   0.557
obs_deliv_noise  0.028   0.058   0.079
a_c                NaN     NaN     NaN
tol                NaN     NaN     NaN
a_d                NaN     NaN     NaN
a_pf               NaN     NaN     NaN
a_succ           1.164   2.543   3.801
succ_mix         0.272   0.678   0.890
s_succ           0.291   0.654   1.161
a_clq            0.397   1.928   3.497
w_size           0.366   0.671   0.941
w_cohesion       0.247   0.564   0.871
w_resource       0.185   0.830   0.977
takedown         0.355   0.596   0.747
w_deliv          0.124   0.551   0.778
talk_feedback    0.111   0.302   0.582
b_f              0.156   1.558   2.401
b_age            0.120   1.312   1.889
a_shield         0.886   1.518   2.584
b_nsc              NaN     NaN     NaN
b_data             NaN     NaN     NaN
b_reg              NaN     NaN     NaN
b_senior           NaN     NaN     NaN
a_crit             NaN     NaN     NaN
a_heir             NaN     NaN     NaN
g_trend            NaN     NaN     NaN
a_rank             NaN     NaN     NaN
a_sig              NaN     NaN     NaN
a_c_weak           NaN     NaN     NaN
a_f                NaN     NaN     NaN
a_core             NaN     NaN     NaN
a_n                NaN     NaN     NaN
f_min              NaN     NaN     NaN
k_cons             NaN     NaN     NaN
```

### Accepted settings: bus_threat (n=11)
```
                   0.1    0.5     0.9
h_former         0.295  0.986   1.388
lookback         6.738  9.543  14.649
c0              -1.354 -0.929  -0.673
alpha            0.549  0.640   1.368
g_rank           0.601  1.034   2.219
kappa            0.127  0.322   0.459
h_routine        0.009  0.013   0.023
pol_rate         0.005  0.010   0.022
core_recruit     0.343  0.445   0.547
obs_deliv_noise  0.044  0.066   0.098
a_c                NaN    NaN     NaN
tol                NaN    NaN     NaN
a_d                NaN    NaN     NaN
a_pf               NaN    NaN     NaN
a_succ           1.169  2.304   3.515
succ_mix         0.242  0.613   0.877
s_succ           0.239  0.544   1.141
a_clq            1.934  2.952   3.776
w_size           0.223  0.482   0.764
w_cohesion       0.133  0.411   0.806
w_resource       0.310  0.477   0.706
takedown         0.152  0.459   0.764
w_deliv          0.145  0.495   0.911
talk_feedback    0.067  0.299   0.572
b_f                NaN    NaN     NaN
b_age              NaN    NaN     NaN
a_shield           NaN    NaN     NaN
b_nsc              NaN    NaN     NaN
b_data             NaN    NaN     NaN
b_reg              NaN    NaN     NaN
b_senior           NaN    NaN     NaN
a_crit             NaN    NaN     NaN
a_heir             NaN    NaN     NaN
g_trend            NaN    NaN     NaN
a_rank             NaN    NaN     NaN
a_sig              NaN    NaN     NaN
a_c_weak           NaN    NaN     NaN
a_f                NaN    NaN     NaN
a_core             NaN    NaN     NaN
a_n                NaN    NaN     NaN
f_min              NaN    NaN     NaN
k_cons             NaN    NaN     NaN
```
