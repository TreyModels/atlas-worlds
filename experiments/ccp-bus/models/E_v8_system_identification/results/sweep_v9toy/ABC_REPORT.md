# v8b ABC report (sweep `v9toy`, synthetic)

Valid simulations: 6942; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, phd_ratio, months_median, neigh_ratio, seq_rr, rank_gradient, growth_25_19, surge.

## 1. Sensitivity (PRCC); inert = |PRCC| < 0.1 on every statistic

Not used by rule null (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule bus_threat (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule bus_shield (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule mao (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule bus_delivery (all NaN, excluded from PRCC): a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule paranoid (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule stalin (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak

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

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_shield  mao  bus_delivery  paranoid  stalin
null            19           7           0    2             8         1      16
bus_threat       1          36           4    2             4         4       2
bus_shield       1          16          21    6             4         2       2
mao              4           7           5   24             6         7       6
bus_delivery     1           2           3    3            38         4       5
paranoid         2           0           0    1             4        50       2
stalin           6           3           1    1             9         2      46
```
Accuracy 0.58

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "growth_25_19": 1.635, "surge": 1.546}

Posterior rule weights (equal prior draws):
```
null            0.145
bus_threat      0.101
bus_shield      0.072
mao             0.145
bus_delivery    0.275
paranoid        0.029
stalin          0.232
```

**ABC self-test accuracy is below 0.6: these weights are not informative.**

Posterior-predictive medians (accepted draws):
```
              xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge  top_prevalence  political_share
rule                                                                                                                                      
bus_delivery     1.093      1.156           66.0        1.181   1.182          0.876         1.633  1.354           0.556            0.561
bus_shield       0.848      1.279           54.0        1.872   1.427          1.128         1.344  1.606           0.691            0.540
bus_threat       1.100      1.277           60.0        1.430   0.936          1.089         1.353  1.338           0.821            0.270
mao              1.079      1.290           66.0        1.321   1.007          0.967         1.331  1.343           0.770            0.600
null             0.887      1.278           78.0        1.227   1.165          0.880         1.361  1.173           0.683            0.000
paranoid         0.896      1.237           66.0        1.154   0.815          0.916         1.204  1.003           0.319            0.620
stalin           0.740      1.251           78.0        1.345   1.212          0.837         0.955  1.155           0.812            0.385
```

### Accepted settings: stalin (n=16)
```
                   0.1    0.5    0.9
c0              -1.666 -1.243 -0.671
alpha            0.623  0.956  1.470
g_rank           0.709  1.593  2.294
kappa            0.192  0.304  0.458
h_routine        0.008  0.009  0.016
pol_rate         0.006  0.011  0.021
core_recruit     0.321  0.394  0.474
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
a_crit             NaN    NaN    NaN
a_heir             NaN    NaN    NaN
g_trend            NaN    NaN    NaN
a_rank             NaN    NaN    NaN
a_sig              NaN    NaN    NaN
a_c_weak           NaN    NaN    NaN
a_f              1.369  1.962  2.917
a_core           0.727  1.208  1.809
a_n              0.488  0.733  0.907
f_min            0.148  0.285  0.350
k_cons           1.209  1.951  2.792
```

### Accepted settings: bus_threat (n=7)
```
                   0.1    0.5    0.9
c0              -1.166 -0.864 -0.664
alpha            0.905  1.143  1.400
g_rank           0.910  1.520  1.932
kappa            0.225  0.323  0.438
h_routine        0.014  0.016  0.020
pol_rate         0.008  0.010  0.014
core_recruit     0.388  0.455  0.514
obs_deliv_noise  0.029  0.072  0.080
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           2.051  2.719  3.652
succ_mix         0.742  0.858  0.967
s_succ           0.562  0.934  1.189
a_clq            0.572  2.183  3.366
w_size           0.300  0.500  0.818
w_cohesion       0.388  0.748  0.877
w_resource       0.101  0.613  0.946
takedown         0.235  0.372  0.653
w_deliv          0.321  0.541  0.809
talk_feedback    0.151  0.272  0.442
b_f                NaN    NaN    NaN
b_age              NaN    NaN    NaN
a_shield           NaN    NaN    NaN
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

### Accepted settings: bus_shield (n=5)
```
                   0.1    0.5    0.9
c0              -1.509 -0.897 -0.774
alpha            0.780  0.844  1.124
g_rank           0.743  1.054  1.301
kappa            0.186  0.231  0.330
h_routine        0.009  0.011  0.016
pol_rate         0.008  0.018  0.022
core_recruit     0.313  0.322  0.432
obs_deliv_noise  0.041  0.076  0.081
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           2.484  3.621  3.781
succ_mix         0.462  0.713  0.908
s_succ           0.089  0.569  0.981
a_clq            1.787  1.945  3.411
w_size           0.324  0.457  0.754
w_cohesion       0.201  0.284  0.705
w_resource       0.525  0.689  0.857
takedown         0.321  0.453  0.664
w_deliv          0.253  0.369  0.769
talk_feedback    0.023  0.326  0.401
b_f              0.994  1.509  1.757
b_age            0.384  0.978  1.549
a_shield         0.495  2.688  2.860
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

### Accepted settings: bus_delivery (n=19)
```
                   0.1    0.5    0.9
c0              -1.600 -1.040 -0.839
alpha            0.567  0.935  1.360
g_rank           0.675  0.942  1.770
kappa            0.190  0.255  0.435
h_routine        0.009  0.014  0.017
pol_rate         0.005  0.014  0.023
core_recruit     0.346  0.430  0.529
obs_deliv_noise  0.027  0.054  0.088
a_c              0.596  0.844  1.316
tol              0.030  0.165  0.277
a_d              2.371  4.068  5.674
a_pf             0.400  1.020  1.284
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

### Accepted settings: mao (n=10)
```
                   0.1    0.5    0.9
c0              -1.560 -1.039 -0.736
alpha            0.546  1.016  1.473
g_rank           0.595  1.665  2.774
kappa            0.238  0.323  0.484
h_routine        0.009  0.012  0.022
pol_rate         0.006  0.012  0.019
core_recruit     0.434  0.489  0.556
obs_deliv_noise  0.030  0.059  0.079
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix         0.371  0.751  0.895
s_succ           0.081  0.459  0.946
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
b_f              0.559  1.210  2.266
b_age            0.373  1.296  1.696
a_shield         0.763  1.110  2.833
a_crit           0.641  1.337  1.995
a_heir           0.320  1.015  1.474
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
