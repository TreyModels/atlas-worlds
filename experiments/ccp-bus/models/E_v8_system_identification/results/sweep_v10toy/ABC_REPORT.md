# v8b ABC report (sweep `v10toy`, synthetic)

Valid simulations: 7930; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, phd_ratio, months_median, neigh_ratio, seq_rr, rank_gradient, growth_25_19, surge.

## 1. Sensitivity (PRCC); inert = |PRCC| < 0.1 on every statistic

Not used by rule null (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### null
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.21       0.04           0.25        -0.01    0.02          -0.19         -0.02  -0.07
p_alpha                0.05       0.01           0.03         0.03    0.07           0.09         -0.00  -0.05
p_g_rank               0.20       0.02           0.02        -0.03   -0.01           0.54          0.03   0.05
p_kappa               -0.08       0.01           0.11         0.08    0.06          -0.03          0.02   0.03
p_h_routine            0.12      -0.06          -0.25         0.11   -0.00          -0.09          0.06   0.06
p_pol_rate            -0.01      -0.01           0.02         0.06   -0.01           0.01         -0.03  -0.04
p_core_recruit        -0.00       0.03          -0.01         0.01   -0.01          -0.01         -0.05  -0.04
p_obs_deliv_noise     -0.02       0.01           0.03         0.01    0.01          -0.01          0.05   0.02
```
Inert: alpha, pol_rate, core_recruit, obs_deliv_noise

Not used by rule bus_threat (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_f, b_age, a_shield, b_nsc, b_data, b_reg, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_threat
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.15      -0.04           0.19         0.03    0.01          -0.10          0.06   0.00
p_alpha               -0.03       0.00          -0.01         0.04    0.06           0.04          0.03   0.01
p_g_rank               0.22       0.00          -0.04        -0.05   -0.03           0.35          0.04   0.05
p_kappa               -0.07       0.03           0.08        -0.06    0.04          -0.00          0.02   0.02
p_h_routine           -0.18      -0.07           0.14        -0.35   -0.02          -0.27          0.02   0.04
p_pol_rate             0.29      -0.03          -0.46        -0.05    0.05           0.03          0.04   0.05
p_core_recruit         0.01      -0.01           0.06         0.01    0.02           0.03         -0.04   0.02
p_obs_deliv_noise     -0.00       0.04           0.01        -0.02    0.09          -0.02          0.01  -0.03
p_a_succ              -0.08       0.13           0.17        -0.06   -0.03           0.32          0.05   0.39
p_succ_mix            -0.30       0.28           0.10         0.01    0.11          -0.08         -0.01   0.19
p_s_succ              -0.07       0.08           0.19         0.06   -0.06           0.06          0.04  -0.02
p_a_clq                0.18      -0.04          -0.15         0.07    0.11          -0.04          0.01   0.13
p_w_size               0.06      -0.01          -0.10         0.01   -0.01          -0.04         -0.00   0.07
p_w_cohesion           0.11       0.04          -0.04         0.04   -0.01          -0.01          0.03   0.01
p_w_resource           0.01      -0.05          -0.05         0.06    0.03          -0.00          0.02   0.03
p_takedown             0.36      -0.07          -0.65         0.55    0.05          -0.38          0.05   0.02
p_w_deliv              0.03       0.00           0.01        -0.01   -0.05          -0.02         -0.01  -0.00
p_talk_feedback       -0.05       0.01           0.01         0.02    0.04          -0.05          0.02  -0.06
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, w_resource, w_deliv, talk_feedback

Not used by rule bus_shield (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_nsc, b_data, b_reg, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_shield
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.15       0.02           0.21        -0.03    0.04          -0.09         -0.01  -0.05
p_alpha                0.04       0.01           0.02         0.04   -0.01           0.02         -0.00   0.04
p_g_rank               0.15      -0.05           0.00        -0.05   -0.02           0.41          0.03  -0.02
p_kappa               -0.04      -0.03           0.02        -0.02    0.04          -0.01          0.04   0.01
p_h_routine           -0.24      -0.15           0.21        -0.27   -0.05          -0.36         -0.05  -0.06
p_pol_rate             0.09      -0.04          -0.33        -0.04    0.07           0.02          0.00   0.11
p_core_recruit        -0.03       0.03          -0.00         0.05    0.02           0.01         -0.05  -0.02
p_obs_deliv_noise     -0.05      -0.03           0.03        -0.02    0.05          -0.02         -0.03   0.02
p_a_succ              -0.14       0.10           0.45        -0.04   -0.08           0.11         -0.27   0.11
p_succ_mix            -0.25       0.30           0.15         0.12    0.11           0.02         -0.04   0.09
p_s_succ              -0.00       0.03           0.25        -0.02   -0.06           0.02         -0.01   0.02
p_a_clq                0.06      -0.03           0.03        -0.01   -0.05          -0.03         -0.08  -0.02
p_w_size               0.06      -0.03          -0.08         0.01    0.03           0.01          0.01   0.01
p_w_cohesion          -0.02       0.02          -0.00         0.01    0.09          -0.02         -0.05   0.01
p_w_resource           0.05      -0.03          -0.07         0.05    0.06           0.01         -0.02   0.04
p_takedown             0.28      -0.10          -0.58         0.48    0.07          -0.38          0.11   0.06
p_w_deliv              0.03       0.01           0.00        -0.04    0.00           0.05          0.00   0.09
p_talk_feedback        0.05      -0.02           0.04        -0.01   -0.05           0.05         -0.06  -0.05
p_b_f                  0.12      -0.01          -0.27         0.02    0.06           0.01          0.21   0.13
p_b_age               -0.10       0.02           0.26         0.04    0.01          -0.01         -0.21  -0.06
p_a_shield            -0.17       0.09           0.10         0.06   -0.03          -0.02         -0.07  -0.08
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, a_clq, w_size, w_cohesion, w_resource, w_deliv, talk_feedback

Not used by rule mao (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_nsc, b_data, b_reg, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### mao
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.11       0.03           0.18         0.04    0.00          -0.13         -0.00  -0.02
p_alpha                0.01      -0.05           0.04        -0.01    0.03           0.05         -0.03  -0.01
p_g_rank               0.16      -0.03           0.01         0.01    0.00           0.33          0.00  -0.01
p_kappa                0.05       0.04           0.03         0.03    0.04          -0.05         -0.04  -0.01
p_h_routine           -0.05      -0.09           0.04        -0.05   -0.05          -0.20         -0.02  -0.12
p_pol_rate             0.08       0.01          -0.46         0.16    0.05          -0.05         -0.27   0.01
p_core_recruit        -0.01       0.02           0.03         0.08    0.04           0.01         -0.00  -0.00
p_obs_deliv_noise     -0.01      -0.03           0.01         0.01   -0.01           0.02         -0.00  -0.02
p_succ_mix            -0.16       0.18          -0.04         0.18    0.00          -0.26         -0.04   0.15
p_s_succ              -0.02       0.05           0.10         0.14   -0.07           0.10          0.06   0.14
p_b_f                  0.01      -0.01          -0.16         0.07   -0.04          -0.09          0.07   0.20
p_b_age                0.05      -0.00          -0.13         0.05   -0.03          -0.02         -0.10  -0.04
p_a_shield            -0.22       0.13           0.16        -0.04    0.00          -0.04         -0.08  -0.01
p_a_crit               0.16      -0.13           0.29        -0.13   -0.07          -0.16         -0.56  -0.22
p_a_heir               0.26       0.05           0.23         0.03    0.05           0.60         -0.24   0.18
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise

Not used by rule bus_delivery (all NaN, excluded from PRCC): a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_delivery
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.13       0.01           0.31         0.00    0.07          -0.04          0.07   0.00
p_alpha               -0.02       0.01          -0.06         0.05    0.01          -0.00          0.11   0.08
p_g_rank               0.31       0.02          -0.16         0.06    0.06           0.63          0.21   0.04
p_kappa               -0.03      -0.02           0.12         0.02    0.02           0.01          0.02   0.03
p_h_routine            0.06      -0.02          -0.24        -0.13   -0.04          -0.07         -0.21  -0.17
p_pol_rate             0.04      -0.00          -0.31         0.09    0.07          -0.23          0.12   0.08
p_core_recruit        -0.02      -0.01          -0.00        -0.01    0.03           0.00          0.06   0.01
p_obs_deliv_noise      0.00      -0.02           0.02        -0.02    0.00          -0.01         -0.01  -0.02
p_a_c                  0.27      -0.00           0.14         0.15   -0.01           0.55         -0.05  -0.07
p_tol                  0.03       0.02           0.00        -0.07   -0.05           0.03          0.02  -0.02
p_a_d                  0.05       0.02          -0.02         0.10    0.05           0.06          0.01  -0.04
p_a_pf                 0.06      -0.05          -0.08        -0.11    0.00          -0.06          0.03  -0.04
```
Inert: core_recruit, obs_deliv_noise, tol

Not used by rule paranoid (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, a_crit, a_heir, a_f, a_core, a_n, f_min, k_cons

### paranoid
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.12      -0.01           0.21        -0.04    0.01          -0.04          0.03  -0.02
p_alpha                0.01      -0.02           0.06         0.04    0.00           0.03          0.00   0.05
p_g_rank               0.12      -0.02          -0.01        -0.00    0.01           0.37         -0.01  -0.00
p_kappa               -0.04      -0.04           0.06         0.00   -0.04           0.05         -0.02  -0.01
p_h_routine           -0.04       0.01          -0.06         0.03   -0.02          -0.06         -0.22   0.06
p_pol_rate             0.00       0.02          -0.67         0.08    0.03          -0.26          0.25  -0.07
p_core_recruit         0.00      -0.04           0.01        -0.02   -0.02          -0.00          0.04  -0.02
p_obs_deliv_noise     -0.02      -0.00          -0.02        -0.04   -0.01           0.02          0.03  -0.01
p_s_succ               0.10       0.01          -0.22         0.10    0.01           0.26         -0.04  -0.37
p_g_trend             -0.06       0.05          -0.40        -0.04    0.03          -0.15          0.54   0.28
p_a_rank               0.22      -0.03          -0.32        -0.06   -0.01           0.58         -0.01   0.07
p_a_sig                0.05       0.02           0.06         0.04    0.05          -0.06          0.04   0.03
p_a_c_weak             0.05       0.02           0.07         0.02   -0.04           0.23         -0.06   0.01
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, a_sig

Not used by rule stalin (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak

### stalin
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.17       0.01           0.29         0.05   -0.01          -0.18         -0.02  -0.02
p_alpha               -0.02      -0.07          -0.02         0.03    0.03           0.07          0.07   0.01
p_g_rank               0.15      -0.04          -0.00        -0.07   -0.04           0.50          0.01  -0.02
p_kappa               -0.05      -0.02           0.08        -0.01    0.05          -0.09         -0.06  -0.03
p_h_routine            0.19      -0.02          -0.25         0.01   -0.09           0.15          0.18   0.02
p_pol_rate            -0.23       0.03           0.00         0.02    0.16          -0.25         -0.14  -0.03
p_core_recruit        -0.09      -0.08           0.11        -0.05   -0.01           0.03         -0.00   0.03
p_obs_deliv_noise     -0.04       0.07          -0.02         0.05   -0.01           0.01         -0.01   0.01
p_a_f                 -0.11       0.03          -0.02        -0.02    0.07          -0.01          0.03   0.02
p_a_core              -0.05       0.01           0.10         0.04    0.04          -0.00         -0.02  -0.02
p_a_n                 -0.01       0.02          -0.06         0.01    0.13          -0.01          0.04   0.04
p_f_min               -0.14      -0.01          -0.04         0.05    0.02          -0.09          0.03  -0.02
p_k_cons               0.12      -0.09           0.04         0.01   -0.07           0.11         -0.01   0.04
```
Inert: alpha, kappa, obs_deliv_noise, a_core

Not used by rule capacity (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### capacity
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.22      -0.02           0.43         0.02   -0.04          -0.16         -0.04  -0.03
p_alpha               -0.03      -0.05           0.03         0.10    0.04           0.13          0.01  -0.01
p_g_rank               0.28       0.01           0.01        -0.01   -0.07           0.65          0.01   0.03
p_kappa               -0.07       0.03           0.16         0.02    0.07          -0.00          0.00   0.06
p_h_routine            0.17      -0.00          -0.57         0.03    0.03          -0.24         -0.03  -0.05
p_pol_rate             0.01      -0.02          -0.01         0.00   -0.08           0.07         -0.03  -0.00
p_core_recruit         0.05      -0.04          -0.01         0.02    0.02          -0.02         -0.00  -0.01
p_obs_deliv_noise     -0.03      -0.00          -0.02         0.03   -0.08           0.01         -0.01   0.01
p_b_nsc                0.08      -0.00          -0.30         0.01    0.01          -0.12         -0.34  -0.37
p_b_data              -0.06       0.01          -0.13         0.03   -0.01          -0.11          0.54   0.42
p_b_reg               -0.01      -0.04          -0.07        -0.00    0.00          -0.08          0.48   0.63
```
Inert: pol_rate, core_recruit, obs_deliv_noise

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_shield  mao  bus_delivery  paranoid  stalin  capacity
null            13           2           0    2             8         5      15         2
bus_threat       1          22           5    4             4         6       1         0
bus_shield       2          11          17   10             2         4       2         1
mao              3           7           2   24             5         7       3         3
bus_delivery     4           2           0    2            21         8       6         7
paranoid         0           0           1    1             4        40       0         0
stalin           8           0           0    2            10         2      41         0
capacity         0           0           0    3             4         0       0        41
```
Accuracy 0.55

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "growth_25_19": 1.635, "surge": 1.546}

Posterior rule weights (equal prior draws):
```
null            0.127
bus_threat      0.101
bus_shield      0.089
mao             0.114
bus_delivery    0.190
paranoid        0.025
stalin          0.203
capacity        0.152
```

**ABC self-test accuracy is below 0.6: these weights are not informative.**

Posterior-predictive medians (accepted draws):
```
              xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge  top_prevalence  political_share
rule                                                                                                                                      
bus_delivery     0.874      1.127           66.0        1.249   1.072          0.869         1.542  1.306           0.538            0.561
bus_shield       1.026      1.335           54.0        1.876   1.379          1.130         1.250  1.362           0.639            0.446
bus_threat       1.081      1.336           63.0        1.494   0.859          1.098         1.348  1.272           0.790            0.293
capacity         0.897      1.166           78.0        1.147   0.851          0.853         1.626  1.508           0.488            0.000
mao              1.042      1.299           66.0        1.275   0.982          0.967         1.229  1.323           0.829            0.535
null             0.887      1.278           78.0        1.227   1.165          0.880         1.361  1.173           0.683            0.000
paranoid         0.896      1.237           66.0        1.154   0.815          0.916         1.204  1.003           0.319            0.620
stalin           0.862      1.292           78.0        1.345   1.299          0.811         0.882  1.136           0.812            0.379
```

### Accepted settings: mao (n=9)
```
                   0.1    0.5    0.9
c0              -1.566 -1.003 -0.727
alpha            0.550  1.117  1.475
g_rank           0.588  1.326  2.785
kappa            0.230  0.343  0.485
h_routine        0.009  0.011  0.023
pol_rate         0.006  0.009  0.019
core_recruit     0.457  0.492  0.559
obs_deliv_noise  0.029  0.058  0.081
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix         0.370  0.755  0.898
s_succ           0.077  0.425  0.953
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
b_f              0.527  1.116  2.267
b_age            0.359  1.399  1.727
a_shield         0.776  1.182  2.835
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
a_crit           0.631  1.791  2.045
a_heir           0.317  0.872  1.530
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

### Accepted settings: null (n=10)
```
                   0.1    0.5    0.9
c0              -1.680 -0.895 -0.691
alpha            0.764  0.918  1.341
g_rank           0.592  0.884  2.264
kappa            0.186  0.327  0.458
h_routine        0.008  0.018  0.021
pol_rate         0.007  0.010  0.020
core_recruit     0.315  0.407  0.512
obs_deliv_noise  0.037  0.061  0.088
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

### Accepted settings: stalin (n=16)
```
                   0.1    0.5    0.9
c0              -1.666 -1.205 -0.671
alpha            0.611  0.930  1.470
g_rank           0.709  1.593  2.294
kappa            0.159  0.276  0.458
h_routine        0.008  0.009  0.014
pol_rate         0.006  0.010  0.021
core_recruit     0.321  0.394  0.475
obs_deliv_noise  0.030  0.067  0.085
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
a_crit             NaN    NaN    NaN
a_heir             NaN    NaN    NaN
g_trend            NaN    NaN    NaN
a_rank             NaN    NaN    NaN
a_sig              NaN    NaN    NaN
a_c_weak           NaN    NaN    NaN
a_f              1.474  1.987  2.917
a_core           0.727  1.228  1.809
a_n              0.488  0.733  0.907
f_min            0.148  0.285  0.350
k_cons           1.209  1.934  2.626
```

### Accepted settings: bus_threat (n=8)
```
                   0.1    0.5    0.9
c0              -1.579 -0.878 -0.666
alpha            0.830  1.119  1.397
g_rank           0.641  1.413  1.927
kappa            0.231  0.349  0.432
h_routine        0.012  0.016  0.019
pol_rate         0.007  0.010  0.014
core_recruit     0.395  0.450  0.512
obs_deliv_noise  0.029  0.066  0.078
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           2.186  2.895  3.642
succ_mix         0.746  0.863  0.966
s_succ           0.461  0.791  1.187
a_clq            0.520  1.981  3.364
w_size           0.307  0.469  0.812
w_cohesion       0.248  0.661  0.871
w_resource       0.101  0.424  0.944
takedown         0.254  0.392  0.634
w_deliv          0.352  0.559  0.780
talk_feedback    0.112  0.263  0.428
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

### Accepted settings: bus_delivery (n=15)
```
                   0.1    0.5    0.9
c0              -1.549 -1.037 -0.810
alpha            0.552  0.809  1.326
g_rank           0.657  0.737  1.441
kappa            0.167  0.250  0.441
h_routine        0.009  0.014  0.017
pol_rate         0.006  0.014  0.024
core_recruit     0.345  0.430  0.511
obs_deliv_noise  0.026  0.054  0.089
a_c              0.601  0.844  1.092
tol              0.028  0.165  0.277
a_d              2.465  4.134  5.774
a_pf             0.392  0.858  1.319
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

### Accepted settings: bus_shield (n=7)
```
                   0.1    0.5    0.9
c0              -1.449 -0.897 -0.697
alpha            0.733  0.844  1.082
g_rank           0.650  1.054  1.305
kappa            0.188  0.280  0.378
h_routine        0.010  0.016  0.018
pol_rate         0.008  0.018  0.021
core_recruit     0.314  0.399  0.542
obs_deliv_noise  0.048  0.080  0.090
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           1.976  2.871  3.751
succ_mix         0.501  0.758  0.933
s_succ           0.095  0.400  0.929
a_clq            1.469  1.945  3.860
w_size           0.128  0.454  0.714
w_cohesion       0.208  0.442  0.866
w_resource       0.374  0.689  0.940
takedown         0.326  0.453  0.679
w_deliv          0.266  0.369  0.889
talk_feedback    0.014  0.326  0.468
b_f              0.348  1.209  1.721
b_age            0.262  0.978  1.541
a_shield         0.666  2.225  2.828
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

### Accepted settings: capacity (n=12)
```
                   0.1    0.5    0.9
c0              -1.589 -1.389 -0.956
alpha            0.679  1.003  1.387
g_rank           0.556  0.889  1.599
kappa            0.170  0.297  0.437
h_routine        0.009  0.012  0.023
pol_rate         0.004  0.010  0.018
core_recruit     0.330  0.435  0.559
obs_deliv_noise  0.039  0.059  0.082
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
b_nsc            0.196  0.351  0.681
b_data           0.197  0.714  1.159
b_reg            0.079  0.342  0.654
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
c0              -1.427 -1.405 -1.383
alpha            0.634  0.720  0.806
g_rank           0.539  0.552  0.566
kappa            0.148  0.276  0.404
h_routine        0.018  0.020  0.021
pol_rate         0.014  0.018  0.021
core_recruit     0.551  0.555  0.559
obs_deliv_noise  0.063  0.067  0.071
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix           NaN    NaN    NaN
s_succ           0.371  0.711  1.050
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
g_trend          0.044  0.054  0.064
a_rank           0.564  0.584  0.605
a_sig            0.651  0.832  1.012
a_c_weak         0.022  0.041  0.059
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```
