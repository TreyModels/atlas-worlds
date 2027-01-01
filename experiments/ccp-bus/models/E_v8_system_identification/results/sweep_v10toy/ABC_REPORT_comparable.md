# v8b ABC report (sweep `v10toy`, synthetic)

Valid simulations: 7930; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, months_median, seq_rr, growth_25_19, surge.

## 1. Sensitivity (PRCC); inert = |PRCC| < 0.1 on every statistic

Not used by rule null (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### null
```
                   xi_ratio  months_median  seq_rr  growth_25_19  surge
p_c0                  -0.21           0.25    0.02         -0.02  -0.07
p_alpha                0.05           0.03    0.07         -0.00  -0.05
p_g_rank               0.20           0.02   -0.01          0.03   0.05
p_kappa               -0.08           0.11    0.06          0.02   0.03
p_h_routine            0.12          -0.25   -0.00          0.06   0.06
p_pol_rate            -0.01           0.02   -0.01         -0.03  -0.04
p_core_recruit        -0.00          -0.01   -0.01         -0.05  -0.04
p_obs_deliv_noise     -0.02           0.03    0.01          0.05   0.02
```
Inert: alpha, pol_rate, core_recruit, obs_deliv_noise

Not used by rule bus_threat (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_f, b_age, a_shield, b_nsc, b_data, b_reg, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_threat
```
                   xi_ratio  months_median  seq_rr  growth_25_19  surge
p_c0                  -0.15           0.19    0.01          0.06   0.00
p_alpha               -0.03          -0.01    0.06          0.03   0.01
p_g_rank               0.22          -0.04   -0.03          0.04   0.05
p_kappa               -0.07           0.08    0.04          0.02   0.02
p_h_routine           -0.18           0.14   -0.02          0.02   0.04
p_pol_rate             0.29          -0.46    0.05          0.04   0.05
p_core_recruit         0.01           0.06    0.02         -0.04   0.02
p_obs_deliv_noise     -0.00           0.01    0.09          0.01  -0.03
p_a_succ              -0.08           0.17   -0.03          0.05   0.39
p_succ_mix            -0.30           0.10    0.11         -0.01   0.19
p_s_succ              -0.07           0.19   -0.06          0.04  -0.02
p_a_clq                0.18          -0.15    0.11          0.01   0.13
p_w_size               0.06          -0.10   -0.01         -0.00   0.07
p_w_cohesion           0.11          -0.04   -0.01          0.03   0.01
p_w_resource           0.01          -0.05    0.03          0.02   0.03
p_takedown             0.36          -0.65    0.05          0.05   0.02
p_w_deliv              0.03           0.01   -0.05         -0.01  -0.00
p_talk_feedback       -0.05           0.01    0.04          0.02  -0.06
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, w_resource, w_deliv, talk_feedback

Not used by rule bus_shield (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_nsc, b_data, b_reg, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_shield
```
                   xi_ratio  months_median  seq_rr  growth_25_19  surge
p_c0                  -0.15           0.21    0.04         -0.01  -0.05
p_alpha                0.04           0.02   -0.01         -0.00   0.04
p_g_rank               0.15           0.00   -0.02          0.03  -0.02
p_kappa               -0.04           0.02    0.04          0.04   0.01
p_h_routine           -0.24           0.21   -0.05         -0.05  -0.06
p_pol_rate             0.09          -0.33    0.07          0.00   0.11
p_core_recruit        -0.03          -0.00    0.02         -0.05  -0.02
p_obs_deliv_noise     -0.05           0.03    0.05         -0.03   0.02
p_a_succ              -0.14           0.45   -0.08         -0.27   0.11
p_succ_mix            -0.25           0.15    0.11         -0.04   0.09
p_s_succ              -0.00           0.25   -0.06         -0.01   0.02
p_a_clq                0.06           0.03   -0.05         -0.08  -0.02
p_w_size               0.06          -0.08    0.03          0.01   0.01
p_w_cohesion          -0.02          -0.00    0.09         -0.05   0.01
p_w_resource           0.05          -0.07    0.06         -0.02   0.04
p_takedown             0.28          -0.58    0.07          0.11   0.06
p_w_deliv              0.03           0.00    0.00          0.00   0.09
p_talk_feedback        0.05           0.04   -0.05         -0.06  -0.05
p_b_f                  0.12          -0.27    0.06          0.21   0.13
p_b_age               -0.10           0.26    0.01         -0.21  -0.06
p_a_shield            -0.17           0.10   -0.03         -0.07  -0.08
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, a_clq, w_size, w_cohesion, w_resource, w_deliv, talk_feedback

Not used by rule mao (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_nsc, b_data, b_reg, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### mao
```
                   xi_ratio  months_median  seq_rr  growth_25_19  surge
p_c0                  -0.11           0.18    0.00         -0.00  -0.02
p_alpha                0.01           0.04    0.03         -0.03  -0.01
p_g_rank               0.16           0.01    0.00          0.00  -0.01
p_kappa                0.05           0.03    0.04         -0.04  -0.01
p_h_routine           -0.05           0.04   -0.05         -0.02  -0.12
p_pol_rate             0.08          -0.46    0.05         -0.27   0.01
p_core_recruit        -0.01           0.03    0.04         -0.00  -0.00
p_obs_deliv_noise     -0.01           0.01   -0.01         -0.00  -0.02
p_succ_mix            -0.16          -0.04    0.00         -0.04   0.15
p_s_succ              -0.02           0.10   -0.07          0.06   0.14
p_b_f                  0.01          -0.16   -0.04          0.07   0.20
p_b_age                0.05          -0.13   -0.03         -0.10  -0.04
p_a_shield            -0.22           0.16    0.00         -0.08  -0.01
p_a_crit               0.16           0.29   -0.07         -0.56  -0.22
p_a_heir               0.26           0.23    0.05         -0.24   0.18
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise

Not used by rule bus_delivery (all NaN, excluded from PRCC): a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_delivery
```
                   xi_ratio  months_median  seq_rr  growth_25_19  surge
p_c0                  -0.13           0.31    0.07          0.07   0.00
p_alpha               -0.02          -0.06    0.01          0.11   0.08
p_g_rank               0.31          -0.16    0.06          0.21   0.04
p_kappa               -0.03           0.12    0.02          0.02   0.03
p_h_routine            0.06          -0.24   -0.04         -0.21  -0.17
p_pol_rate             0.04          -0.31    0.07          0.12   0.08
p_core_recruit        -0.02          -0.00    0.03          0.06   0.01
p_obs_deliv_noise      0.00           0.02    0.00         -0.01  -0.02
p_a_c                  0.27           0.14   -0.01         -0.05  -0.07
p_tol                  0.03           0.00   -0.05          0.02  -0.02
p_a_d                  0.05          -0.02    0.05          0.01  -0.04
p_a_pf                 0.06          -0.08    0.00          0.03  -0.04
```
Inert: core_recruit, obs_deliv_noise, tol, a_d, a_pf

Not used by rule paranoid (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, a_crit, a_heir, a_f, a_core, a_n, f_min, k_cons

### paranoid
```
                   xi_ratio  months_median  seq_rr  growth_25_19  surge
p_c0                  -0.12           0.21    0.01          0.03  -0.02
p_alpha                0.01           0.06    0.00          0.00   0.05
p_g_rank               0.12          -0.01    0.01         -0.01  -0.00
p_kappa               -0.04           0.06   -0.04         -0.02  -0.01
p_h_routine           -0.04          -0.06   -0.02         -0.22   0.06
p_pol_rate             0.00          -0.67    0.03          0.25  -0.07
p_core_recruit         0.00           0.01   -0.02          0.04  -0.02
p_obs_deliv_noise     -0.02          -0.02   -0.01          0.03  -0.01
p_s_succ               0.10          -0.22    0.01         -0.04  -0.37
p_g_trend             -0.06          -0.40    0.03          0.54   0.28
p_a_rank               0.22          -0.32   -0.01         -0.01   0.07
p_a_sig                0.05           0.06    0.05          0.04   0.03
p_a_c_weak             0.05           0.07   -0.04         -0.06   0.01
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, a_sig, a_c_weak

Not used by rule stalin (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak

### stalin
```
                   xi_ratio  months_median  seq_rr  growth_25_19  surge
p_c0                  -0.17           0.29   -0.01         -0.02  -0.02
p_alpha               -0.02          -0.02    0.03          0.07   0.01
p_g_rank               0.15          -0.00   -0.04          0.01  -0.02
p_kappa               -0.05           0.08    0.05         -0.06  -0.03
p_h_routine            0.19          -0.25   -0.09          0.18   0.02
p_pol_rate            -0.23           0.00    0.16         -0.14  -0.03
p_core_recruit        -0.09           0.11   -0.01         -0.00   0.03
p_obs_deliv_noise     -0.04          -0.02   -0.01         -0.01   0.01
p_a_f                 -0.11          -0.02    0.07          0.03   0.02
p_a_core              -0.05           0.10    0.04         -0.02  -0.02
p_a_n                 -0.01          -0.06    0.13          0.04   0.04
p_f_min               -0.14          -0.04    0.02          0.03  -0.02
p_k_cons               0.12           0.04   -0.07         -0.01   0.04
```
Inert: alpha, kappa, obs_deliv_noise, a_core

Not used by rule capacity (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### capacity
```
                   xi_ratio  months_median  seq_rr  growth_25_19  surge
p_c0                  -0.22           0.43   -0.04         -0.04  -0.03
p_alpha               -0.03           0.03    0.04          0.01  -0.01
p_g_rank               0.28           0.01   -0.07          0.01   0.03
p_kappa               -0.07           0.16    0.07          0.00   0.06
p_h_routine            0.17          -0.57    0.03         -0.03  -0.05
p_pol_rate             0.01          -0.01   -0.08         -0.03  -0.00
p_core_recruit         0.05          -0.01    0.02         -0.00  -0.01
p_obs_deliv_noise     -0.03          -0.02   -0.08         -0.01   0.01
p_b_nsc                0.08          -0.30    0.01         -0.34  -0.37
p_b_data              -0.06          -0.13   -0.01          0.54   0.42
p_b_reg               -0.01          -0.07    0.00          0.48   0.63
```
Inert: alpha, pol_rate, core_recruit, obs_deliv_noise

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_shield  mao  bus_delivery  paranoid  stalin  capacity
null            17           4           0    0             9         0      15         2
bus_threat       1          19           3    7             4         7       2         0
bus_shield       4           5          16    9             5         7       2         1
mao              1           8           7   14            11         7       4         2
bus_delivery     6           2           0    3            22         6       6         5
paranoid         0           2           0    1             5        38       0         0
stalin           8           1           0    0             7         1      46         0
capacity         0           0           2    0             4         0       0        42
```
Accuracy 0.54

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "growth_25_19": 1.635, "surge": 1.546}

Posterior rule weights (equal prior draws):
```
null            0.000
bus_threat      0.013
bus_shield      0.013
mao             0.089
bus_delivery    0.152
paranoid        0.000
stalin          0.000
capacity        0.734
```

**ABC self-test accuracy is below 0.6: these weights are not informative.**

Posterior-predictive medians (accepted draws):
```
              xi_ratio  months_median  seq_rr  growth_25_19  surge  top_prevalence  political_share
rule                                                                                               
bus_delivery     0.962           66.0   1.055         1.530  1.370           0.885            0.593
bus_shield       1.043           60.0   1.113         1.583  1.367           0.783            0.353
bus_threat       0.876           66.0   1.363         1.342  1.527           0.910            0.182
capacity         1.001           78.0   1.020         1.693  1.498           0.779            0.000
mao              0.970           66.0   1.238         1.641  1.520           0.886            0.473
```

### Accepted settings: bus_delivery (n=12)
```
                   0.1    0.5    0.9
c0              -1.437 -1.150 -0.699
alpha            0.696  1.096  1.295
g_rank           1.350  2.073  2.944
kappa            0.146  0.211  0.398
h_routine        0.009  0.011  0.019
pol_rate         0.011  0.015  0.023
core_recruit     0.368  0.450  0.498
obs_deliv_noise  0.029  0.066  0.091
a_c              0.601  0.683  1.271
tol              0.077  0.159  0.334
a_d              2.320  4.146  5.211
a_pf             0.382  0.762  1.089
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

### Accepted settings: capacity (n=58)
```
                   0.1    0.5    0.9
c0              -1.667 -1.164 -0.684
alpha            0.662  1.025  1.361
g_rank           0.639  1.484  2.695
kappa            0.190  0.314  0.462
h_routine        0.011  0.018  0.023
pol_rate         0.007  0.015  0.023
core_recruit     0.337  0.417  0.563
obs_deliv_noise  0.031  0.071  0.094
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
b_nsc            0.224  0.513  0.740
b_data           0.137  0.691  1.199
b_reg            0.088  0.428  0.857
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

### Accepted settings: mao (n=7)
```
                   0.1    0.5    0.9
c0              -1.418 -1.164 -0.927
alpha            0.659  1.018  1.318
g_rank           1.184  2.101  2.867
kappa            0.187  0.231  0.305
h_routine        0.013  0.017  0.021
pol_rate         0.006  0.008  0.012
core_recruit     0.321  0.391  0.555
obs_deliv_noise  0.043  0.086  0.089
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix         0.141  0.666  0.851
s_succ           0.065  0.272  0.860
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
b_f              1.488  2.119  2.633
b_age            0.071  0.626  1.397
a_shield         1.107  1.551  2.582
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
a_crit           0.770  1.349  1.761
a_heir           0.256  1.090  2.329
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

### Accepted settings: bus_threat (n=1)
```
                   0.1    0.5    0.9
c0              -0.669 -0.669 -0.669
alpha            0.887  0.887  0.887
g_rank           1.964  1.964  1.964
kappa            0.323  0.323  0.323
h_routine        0.020  0.020  0.020
pol_rate         0.010  0.010  0.010
core_recruit     0.520  0.520  0.520
obs_deliv_noise  0.072  0.072  0.072
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           3.610  3.610  3.610
succ_mix         0.858  0.858  0.858
s_succ           1.200  1.200  1.200
a_clq            3.358  3.358  3.358
w_size           0.257  0.257  0.257
w_cohesion       0.782  0.782  0.782
w_resource       0.938  0.938  0.938
takedown         0.771  0.771  0.771
w_deliv          0.446  0.446  0.446
talk_feedback    0.254  0.254  0.254
b_f                NaN    NaN    NaN
b_age              NaN    NaN    NaN
a_shield           NaN    NaN    NaN
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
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

### Accepted settings: bus_shield (n=1)
```
                   0.1    0.5    0.9
c0              -0.648 -0.648 -0.648
alpha            1.450  1.450  1.450
g_rank           1.058  1.058  1.058
kappa            0.340  0.340  0.340
h_routine        0.015  0.015  0.015
pol_rate         0.010  0.010  0.010
core_recruit     0.378  0.378  0.378
obs_deliv_noise  0.022  0.022  0.022
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           2.987  2.987  2.987
succ_mix         0.806  0.806  0.806
s_succ           0.372  0.372  0.372
a_clq            0.827  0.827  0.827
w_size           0.541  0.541  0.541
w_cohesion       0.480  0.480  0.480
w_resource       0.651  0.651  0.651
takedown         0.561  0.561  0.561
w_deliv          0.330  0.330  0.330
talk_feedback    0.200  0.200  0.200
b_f              2.253  2.253  2.253
b_age            1.851  1.851  1.851
a_shield         1.266  1.266  1.266
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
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
