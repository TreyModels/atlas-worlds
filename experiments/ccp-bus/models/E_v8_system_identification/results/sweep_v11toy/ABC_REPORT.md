# v8b ABC report (sweep `v11toy`, synthetic)

Valid simulations: 15860; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, phd_ratio, months_median, neigh_ratio, seq_rr, rank_gradient, senior_growth, senior_surge.

## 1. Sensitivity (PRCC); inert = |PRCC| < 0.1 on every statistic

Not used by rule null (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### null
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_c0                  -0.19       0.02           0.31        -0.01   -0.00          -0.23          -0.03         -0.03
p_alpha                0.02      -0.02           0.04         0.06    0.05           0.06          -0.04         -0.01
p_g_rank               0.20      -0.02          -0.02         0.03   -0.02           0.58          -0.02          0.00
p_kappa               -0.07      -0.01           0.14         0.02    0.04          -0.05          -0.01         -0.02
p_h_routine            0.07      -0.02          -0.27         0.07   -0.01          -0.05           0.00          0.04
p_pol_rate            -0.02       0.01           0.04         0.03    0.03           0.01          -0.05          0.01
p_core_recruit        -0.01       0.01          -0.01         0.01    0.02           0.00           0.02         -0.01
p_obs_deliv_noise      0.03      -0.01          -0.01         0.01   -0.02           0.04          -0.03          0.00
```
Inert: alpha, pol_rate, core_recruit, obs_deliv_noise

Not used by rule bus_threat (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_threat
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_c0                  -0.17       0.04           0.22         0.00    0.01          -0.09          -0.00          0.04
p_alpha               -0.00      -0.04           0.00         0.00    0.02           0.09           0.03          0.00
p_g_rank               0.13      -0.02           0.02        -0.04    0.03           0.39           0.04          0.01
p_kappa               -0.05      -0.03           0.06         0.00   -0.01          -0.01          -0.01         -0.02
p_h_routine           -0.22      -0.09           0.14        -0.34   -0.03          -0.28           0.02          0.06
p_pol_rate             0.26       0.00          -0.48        -0.03    0.08           0.04           0.03          0.02
p_core_recruit         0.03       0.04          -0.03         0.05    0.03           0.01          -0.02         -0.03
p_obs_deliv_noise      0.01       0.01          -0.01        -0.04   -0.00          -0.00           0.03         -0.02
p_a_succ              -0.06       0.13           0.18        -0.05    0.03           0.32           0.00          0.42
p_succ_mix            -0.23       0.27           0.10         0.05    0.07          -0.01           0.00          0.10
p_s_succ              -0.06       0.07           0.18         0.08    0.01           0.13           0.03         -0.15
p_a_clq                0.14      -0.08          -0.13         0.10    0.05          -0.05           0.01          0.05
p_w_size               0.06      -0.06          -0.16        -0.02   -0.01           0.00           0.01          0.06
p_w_cohesion           0.06       0.00          -0.04         0.06    0.02          -0.02          -0.01          0.03
p_w_resource           0.11      -0.06          -0.09         0.04    0.07          -0.02           0.04          0.09
p_takedown             0.32      -0.01          -0.59         0.54    0.04          -0.38          -0.00         -0.01
p_w_deliv             -0.01      -0.03           0.02        -0.02   -0.00           0.00           0.00         -0.02
p_talk_feedback       -0.01       0.01           0.03        -0.03    0.03           0.01          -0.02          0.02
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, w_cohesion, w_deliv, talk_feedback

Not used by rule bus_shield (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_shield
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_c0                  -0.14      -0.01           0.19        -0.01   -0.05          -0.13           0.00         -0.03
p_alpha               -0.00      -0.03           0.03         0.02    0.01          -0.01          -0.01         -0.02
p_g_rank               0.17       0.00           0.03        -0.00   -0.05           0.42          -0.06          0.03
p_kappa               -0.07       0.00           0.07         0.01   -0.03          -0.05           0.01         -0.00
p_h_routine           -0.21      -0.12           0.19        -0.31   -0.07          -0.33          -0.06          0.03
p_pol_rate             0.14       0.00          -0.32         0.01    0.04           0.01           0.01          0.03
p_core_recruit         0.00      -0.01          -0.06         0.03    0.01          -0.01          -0.00         -0.03
p_obs_deliv_noise      0.03       0.01          -0.01         0.03    0.02           0.04           0.02          0.00
p_a_succ              -0.10       0.06           0.48         0.06   -0.07           0.08          -0.32          0.34
p_succ_mix            -0.26       0.31           0.21         0.03    0.10          -0.05          -0.09          0.16
p_s_succ              -0.10       0.03           0.26         0.06   -0.03           0.03           0.02          0.17
p_a_clq                0.12      -0.04           0.01         0.06   -0.01          -0.07          -0.06          0.07
p_w_size              -0.04      -0.04          -0.08         0.02   -0.01          -0.02          -0.03          0.00
p_w_cohesion           0.06      -0.04          -0.05         0.02   -0.03          -0.00           0.01          0.05
p_w_resource           0.01      -0.02          -0.05        -0.02    0.05           0.00          -0.02          0.05
p_takedown             0.26      -0.11          -0.57         0.47    0.06          -0.39          -0.00          0.01
p_w_deliv             -0.02      -0.01          -0.01         0.02   -0.02          -0.02          -0.01          0.03
p_talk_feedback       -0.01       0.02           0.02        -0.02    0.00          -0.02           0.00          0.03
p_b_f                  0.07      -0.02          -0.28         0.01    0.07          -0.01           0.28         -0.05
p_b_age               -0.08      -0.00           0.28        -0.02   -0.04           0.05          -0.22          0.08
p_a_shield            -0.13       0.07           0.10        -0.05    0.02           0.03          -0.06          0.01
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, w_size, w_cohesion, w_resource, w_deliv, talk_feedback

Not used by rule mao (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_nsc, b_data, b_reg, b_senior, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### mao
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_c0                  -0.11      -0.04           0.24        -0.00    0.05          -0.08          -0.07         -0.04
p_alpha                0.00       0.02           0.03         0.01    0.01           0.06           0.00          0.00
p_g_rank               0.16      -0.01           0.05        -0.04    0.00           0.35          -0.04         -0.07
p_kappa               -0.06       0.01           0.10         0.01   -0.02          -0.02           0.00         -0.07
p_h_routine           -0.07      -0.11           0.11        -0.05   -0.04          -0.24          -0.01         -0.08
p_pol_rate             0.10       0.04          -0.44         0.09    0.07          -0.14          -0.26          0.16
p_core_recruit        -0.04       0.03           0.02         0.01    0.01           0.04           0.01          0.01
p_obs_deliv_noise      0.01       0.06          -0.06         0.00    0.01           0.02           0.01          0.01
p_succ_mix            -0.16       0.16          -0.06         0.13    0.06          -0.34          -0.08         -0.02
p_s_succ               0.00       0.06           0.11         0.11    0.00           0.17           0.01          0.05
p_b_f                 -0.01       0.01          -0.15         0.04    0.01          -0.11           0.11          0.17
p_b_age                0.05      -0.01          -0.16         0.01    0.05          -0.06          -0.10          0.19
p_a_shield            -0.22       0.09           0.18         0.06    0.06           0.06          -0.05         -0.05
p_a_crit               0.19      -0.13           0.26        -0.11   -0.07          -0.16          -0.58          0.19
p_a_heir               0.20       0.10           0.25         0.08    0.00           0.59          -0.21          0.09
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise

Not used by rule bus_delivery (all NaN, excluded from PRCC): a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_delivery
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_c0                  -0.11       0.04           0.32         0.01    0.05           0.03           0.08          0.05
p_alpha                0.04       0.01          -0.02         0.02    0.02           0.05           0.07          0.05
p_g_rank               0.30      -0.01          -0.13         0.01    0.05           0.62           0.11          0.08
p_kappa               -0.06      -0.01           0.15        -0.01    0.05          -0.01           0.00          0.03
p_h_routine            0.10       0.02          -0.26        -0.18   -0.04          -0.06          -0.14         -0.08
p_pol_rate             0.06       0.00          -0.40         0.17    0.07          -0.25           0.09          0.11
p_core_recruit        -0.01      -0.00           0.01        -0.01   -0.01          -0.04           0.05          0.07
p_obs_deliv_noise     -0.01       0.01           0.04        -0.01   -0.03           0.00          -0.03         -0.03
p_a_c                  0.26       0.06           0.17         0.20    0.02           0.55           0.02          0.00
p_tol                  0.01       0.01           0.01        -0.08    0.01           0.02          -0.00         -0.01
p_a_d                  0.00      -0.01           0.03         0.09    0.04           0.04          -0.03         -0.02
p_a_pf                 0.01      -0.03          -0.03        -0.01    0.02           0.01          -0.03         -0.01
```
Inert: alpha, core_recruit, obs_deliv_noise, tol, a_d, a_pf

Not used by rule paranoid (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, a_f, a_core, a_n, f_min, k_cons

### paranoid
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_c0                  -0.09      -0.02           0.24         0.01   -0.01          -0.06           0.02          0.00
p_alpha                0.03      -0.01           0.05         0.00   -0.02           0.10           0.02          0.01
p_g_rank               0.17      -0.01           0.00        -0.05    0.00           0.37          -0.01          0.05
p_kappa               -0.06      -0.01           0.07         0.00   -0.01          -0.02          -0.00         -0.00
p_h_routine            0.01       0.01          -0.06         0.01    0.01          -0.03          -0.08          0.07
p_pol_rate             0.05       0.04          -0.67         0.13    0.03          -0.35           0.13         -0.02
p_core_recruit        -0.04      -0.01           0.01         0.01   -0.02           0.00           0.05          0.01
p_obs_deliv_noise     -0.01       0.03           0.03        -0.00   -0.00           0.02          -0.01         -0.01
p_s_succ               0.13      -0.04          -0.25         0.11   -0.00           0.29           0.01         -0.40
p_g_trend             -0.06      -0.01          -0.40        -0.07    0.01          -0.16           0.34          0.20
p_a_rank               0.20      -0.05          -0.23        -0.09    0.03           0.55           0.02         -0.08
p_a_sig                0.02       0.01          -0.04        -0.06    0.05          -0.11           0.01          0.11
p_a_c_weak             0.09       0.03           0.02         0.02    0.01           0.23           0.03          0.01
```
Inert: alpha, kappa, h_routine, core_recruit, obs_deliv_noise

Not used by rule stalin (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak

### stalin
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_c0                  -0.12      -0.01           0.23         0.02   -0.02          -0.14           0.01          0.00
p_alpha                0.03      -0.03           0.05         0.02    0.04           0.07           0.02         -0.02
p_g_rank               0.18       0.07           0.04        -0.01   -0.03           0.51           0.02          0.02
p_kappa               -0.06      -0.00           0.11         0.01    0.02          -0.04          -0.01         -0.02
p_h_routine            0.21       0.01          -0.27         0.08   -0.05           0.10           0.05          0.05
p_pol_rate            -0.18      -0.01           0.01        -0.00    0.10          -0.22          -0.07         -0.03
p_core_recruit        -0.07      -0.00           0.06        -0.02   -0.02           0.03          -0.01         -0.01
p_obs_deliv_noise      0.01       0.01           0.03        -0.03   -0.02          -0.03          -0.01          0.02
p_a_f                 -0.06      -0.01           0.06         0.02    0.01          -0.00          -0.02         -0.00
p_a_core              -0.10      -0.02           0.04         0.02    0.01          -0.03          -0.01         -0.02
p_a_n                  0.00      -0.02          -0.00        -0.01    0.09           0.01           0.02          0.02
p_f_min               -0.11       0.03           0.05        -0.01    0.09          -0.08           0.07          0.02
p_k_cons               0.07      -0.06           0.02        -0.05   -0.05           0.08          -0.06          0.01
```
Inert: alpha, core_recruit, obs_deliv_noise, a_f, a_n, k_cons

Not used by rule capacity (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### capacity
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_c0                  -0.23       0.03           0.37         0.03   -0.03          -0.16           0.03         -0.00
p_alpha                0.02       0.01           0.05         0.07    0.07           0.02          -0.03          0.02
p_g_rank               0.24      -0.00           0.04        -0.01   -0.03           0.63          -0.02         -0.01
p_kappa               -0.06       0.00           0.20         0.02   -0.02           0.00           0.03          0.05
p_h_routine            0.15       0.01          -0.51         0.08   -0.02          -0.02          -0.03          0.01
p_pol_rate             0.01      -0.01           0.01        -0.01    0.03          -0.00          -0.01         -0.00
p_core_recruit         0.01       0.04          -0.01         0.03    0.03          -0.01          -0.03          0.01
p_obs_deliv_noise     -0.00      -0.00           0.03         0.01    0.02           0.02          -0.00         -0.01
p_b_nsc                0.03       0.01          -0.19         0.01    0.01          -0.04          -0.08         -0.10
p_b_data              -0.04      -0.02          -0.11         0.01    0.01          -0.21           0.24          0.18
p_b_reg               -0.05       0.01          -0.07         0.03   -0.03          -0.18           0.21          0.32
p_b_senior             0.26       0.01          -0.22         0.02    0.01           0.60           0.37          0.43
```
Inert: alpha, pol_rate, core_recruit, obs_deliv_noise

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_shield  mao  bus_delivery  paranoid  stalin  capacity
null            14           1           2    3             9         3      11         8
bus_threat       1          21           4    3             1         6       2         0
bus_shield       0          19          15    3             6         4       2         1
mao              3           5           0   28             3        11       5         2
bus_delivery     2           0           0    3            17         8       8        12
paranoid         0           1           0    0             2        39       2         2
stalin           3           2           0    1            12         4      31         8
capacity         0           0           0    2             5         5       4        31
```
Accuracy 0.49

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "senior_growth": 4.022, "senior_surge": 1.82}

Posterior rule weights (equal prior draws):
```
null            0.075
bus_threat      0.025
bus_shield      0.075
mao             0.088
bus_delivery    0.126
paranoid        0.013
stalin          0.088
capacity        0.509
```

**ABC self-test accuracy is below 0.6: these weights are not informative.**

Posterior-predictive medians (accepted draws):
```
              xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge  top_prevalence  political_share
rule                                                                                                                                              
bus_delivery     0.919      1.170           75.0        1.193   1.157          0.968          1.731         1.269           0.602            0.527
bus_shield       1.355      1.301           66.0        1.640   1.265          1.160          1.650         1.441           0.676            0.257
bus_threat       1.237      1.365           57.0        1.661   0.976          1.037          2.500         1.218           0.711            0.445
capacity         0.859      1.161           78.0        1.132   1.014          0.837          2.000         1.556           0.657            0.000
mao              0.951      1.255           66.0        1.297   1.123          1.042          1.534         1.391           0.675            0.568
null             0.868      1.259           87.0        1.307   1.037          0.923          1.367         1.036           0.621            0.000
paranoid         1.494      1.266           60.0        1.128   0.887          1.032          2.030         1.256           0.607            0.600
stalin           0.678      1.335           84.0        1.282   1.160          0.855          1.505         1.168           0.626            0.355
```

### Accepted settings: bus_threat (n=4)
```
                   0.1    0.5    0.9
c0              -0.969 -0.728 -0.623
alpha            0.688  0.858  1.027
g_rank           0.658  0.905  1.320
kappa            0.251  0.404  0.474
h_routine        0.008  0.011  0.017
pol_rate         0.008  0.015  0.022
core_recruit     0.370  0.419  0.427
obs_deliv_noise  0.050  0.074  0.088
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           1.827  2.941  3.729
succ_mix         0.534  0.648  0.754
s_succ           0.702  0.949  1.089
a_clq            0.540  1.206  3.077
w_size           0.298  0.633  0.891
w_cohesion       0.134  0.422  0.826
w_resource       0.619  0.686  0.822
takedown         0.245  0.444  0.655
w_deliv          0.451  0.593  0.739
talk_feedback    0.315  0.425  0.540
b_f                NaN    NaN    NaN
b_age              NaN    NaN    NaN
a_shield           NaN    NaN    NaN
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
b_senior           NaN    NaN    NaN
a_crit             NaN    NaN    NaN
a_heir             NaN    NaN    NaN
g_trend            NaN    NaN    NaN
a_rank             NaN    NaN    NaN
a_sig              NaN    NaN    NaN
a_c_weak           NaN    NaN    NaN
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```

### Accepted settings: capacity (n=81)
```
                   0.1    0.5    0.9
c0              -1.733 -1.218 -0.725
alpha            0.602  1.019  1.351
g_rank           0.593  1.048  2.176
kappa            0.137  0.273  0.420
h_routine        0.009  0.014  0.021
pol_rate         0.006  0.014  0.022
core_recruit     0.328  0.454  0.561
obs_deliv_noise  0.031  0.064  0.094
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix           NaN    NaN    NaN
s_succ             NaN    NaN    NaN
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
b_f                NaN    NaN    NaN
b_age              NaN    NaN    NaN
a_shield           NaN    NaN    NaN
b_nsc            0.092  0.388  0.725
b_data           0.331  0.964  1.321
b_reg            0.154  0.592  0.952
b_senior         0.105  0.392  0.833
a_crit             NaN    NaN    NaN
a_heir             NaN    NaN    NaN
g_trend            NaN    NaN    NaN
a_rank             NaN    NaN    NaN
a_sig              NaN    NaN    NaN
a_c_weak           NaN    NaN    NaN
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```

### Accepted settings: stalin (n=14)
```
                   0.1    0.5    0.9
c0              -1.599 -0.969 -0.716
alpha            0.547  0.837  1.259
g_rank           0.719  1.011  1.820
kappa            0.143  0.311  0.427
h_routine        0.010  0.012  0.022
pol_rate         0.007  0.014  0.023
core_recruit     0.351  0.437  0.477
obs_deliv_noise  0.030  0.070  0.092
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix           NaN    NaN    NaN
s_succ             NaN    NaN    NaN
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
b_f                NaN    NaN    NaN
b_age              NaN    NaN    NaN
a_shield           NaN    NaN    NaN
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
b_senior           NaN    NaN    NaN
a_crit             NaN    NaN    NaN
a_heir             NaN    NaN    NaN
g_trend            NaN    NaN    NaN
a_rank             NaN    NaN    NaN
a_sig              NaN    NaN    NaN
a_c_weak           NaN    NaN    NaN
a_f              1.051  1.499  2.457
a_core           0.650  1.145  1.823
a_n              0.281  0.656  0.861
f_min            0.149  0.305  0.356
k_cons           1.122  1.560  2.299
```

### Accepted settings: bus_shield (n=12)
```
                   0.1    0.5    0.9
c0              -1.486 -1.062 -0.782
alpha            0.597  1.138  1.466
g_rank           0.671  0.994  1.366
kappa            0.109  0.245  0.466
h_routine        0.012  0.018  0.022
pol_rate         0.012  0.017  0.023
core_recruit     0.416  0.448  0.547
obs_deliv_noise  0.044  0.067  0.085
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           2.738  3.313  3.754
succ_mix         0.435  0.779  0.918
s_succ           0.523  0.795  1.173
a_clq            0.224  2.378  3.575
w_size           0.027  0.337  0.902
w_cohesion       0.253  0.517  0.795
w_resource       0.121  0.505  0.925
takedown         0.098  0.393  0.758
w_deliv          0.378  0.537  0.886
talk_feedback    0.073  0.221  0.378
b_f              0.158  1.615  2.478
b_age            0.167  1.097  1.667
a_shield         0.074  1.216  2.927
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
b_senior           NaN    NaN    NaN
a_crit             NaN    NaN    NaN
a_heir             NaN    NaN    NaN
g_trend            NaN    NaN    NaN
a_rank             NaN    NaN    NaN
a_sig              NaN    NaN    NaN
a_c_weak           NaN    NaN    NaN
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```

### Accepted settings: mao (n=14)
```
                   0.1    0.5    0.9
c0              -1.399 -1.063 -0.659
alpha            0.570  0.928  1.421
g_rank           0.608  1.197  1.812
kappa            0.146  0.337  0.474
h_routine        0.009  0.016  0.021
pol_rate         0.007  0.013  0.020
core_recruit     0.336  0.468  0.552
obs_deliv_noise  0.030  0.072  0.095
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix         0.171  0.827  0.987
s_succ           0.150  0.678  1.109
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
b_f              0.201  1.291  2.752
b_age            0.433  0.952  1.775
a_shield         1.310  1.844  2.404
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
b_senior           NaN    NaN    NaN
a_crit           0.592  1.145  2.205
a_heir           0.435  1.386  1.964
g_trend            NaN    NaN    NaN
a_rank             NaN    NaN    NaN
a_sig              NaN    NaN    NaN
a_c_weak           NaN    NaN    NaN
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```

### Accepted settings: bus_delivery (n=20)
```
                   0.1    0.5    0.9
c0              -1.775 -1.157 -0.636
alpha            0.627  0.900  1.335
g_rank           0.604  0.987  1.410
kappa            0.133  0.277  0.445
h_routine        0.010  0.015  0.023
pol_rate         0.012  0.018  0.024
core_recruit     0.336  0.493  0.572
obs_deliv_noise  0.027  0.055  0.083
a_c              0.562  0.828  1.328
tol              0.057  0.229  0.306
a_d              2.357  3.532  5.420
a_pf             0.368  0.919  1.313
a_succ             NaN    NaN    NaN
succ_mix           NaN    NaN    NaN
s_succ             NaN    NaN    NaN
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
b_f                NaN    NaN    NaN
b_age              NaN    NaN    NaN
a_shield           NaN    NaN    NaN
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
b_senior           NaN    NaN    NaN
a_crit             NaN    NaN    NaN
a_heir             NaN    NaN    NaN
g_trend            NaN    NaN    NaN
a_rank             NaN    NaN    NaN
a_sig              NaN    NaN    NaN
a_c_weak           NaN    NaN    NaN
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```

### Accepted settings: null (n=12)
```
                   0.1    0.5    0.9
c0              -1.329 -1.067 -0.686
alpha            0.662  0.983  1.461
g_rank           0.545  0.880  1.673
kappa            0.134  0.233  0.435
h_routine        0.010  0.013  0.018
pol_rate         0.007  0.014  0.021
core_recruit     0.322  0.441  0.575
obs_deliv_noise  0.047  0.071  0.084
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix           NaN    NaN    NaN
s_succ             NaN    NaN    NaN
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
b_f                NaN    NaN    NaN
b_age              NaN    NaN    NaN
a_shield           NaN    NaN    NaN
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
b_senior           NaN    NaN    NaN
a_crit             NaN    NaN    NaN
a_heir             NaN    NaN    NaN
g_trend            NaN    NaN    NaN
a_rank             NaN    NaN    NaN
a_sig              NaN    NaN    NaN
a_c_weak           NaN    NaN    NaN
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```

### Accepted settings: paranoid (n=2)
```
                   0.1    0.5    0.9
c0              -1.571 -1.519 -1.467
alpha            0.877  0.902  0.927
g_rank           1.278  1.511  1.744
kappa            0.136  0.158  0.181
h_routine        0.012  0.013  0.014
pol_rate         0.006  0.012  0.018
core_recruit     0.508  0.514  0.520
obs_deliv_noise  0.052  0.073  0.093
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix           NaN    NaN    NaN
s_succ           0.369  0.534  0.698
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
b_f                NaN    NaN    NaN
b_age              NaN    NaN    NaN
a_shield           NaN    NaN    NaN
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
b_senior           NaN    NaN    NaN
a_crit             NaN    NaN    NaN
a_heir             NaN    NaN    NaN
g_trend          0.067  0.076  0.085
a_rank           0.339  0.396  0.453
a_sig            0.931  1.017  1.102
a_c_weak         0.161  0.222  0.284
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```
