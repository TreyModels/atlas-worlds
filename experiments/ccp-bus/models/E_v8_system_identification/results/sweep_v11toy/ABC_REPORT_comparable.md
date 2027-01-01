# v8b ABC report (sweep `v11toy`, synthetic)

Valid simulations: 15860; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, months_median, seq_rr, senior_growth, senior_surge.

## 1. Sensitivity (PRCC); inert = |PRCC| < 0.1 on every statistic

Not used by rule null (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### null
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_c0                  -0.19           0.31   -0.00          -0.03         -0.03
p_alpha                0.02           0.04    0.05          -0.04         -0.01
p_g_rank               0.20          -0.02   -0.02          -0.02          0.00
p_kappa               -0.07           0.14    0.04          -0.01         -0.02
p_h_routine            0.07          -0.27   -0.01           0.00          0.04
p_pol_rate            -0.02           0.04    0.03          -0.05          0.01
p_core_recruit        -0.01          -0.01    0.02           0.02         -0.01
p_obs_deliv_noise      0.03          -0.01   -0.02          -0.03          0.00
```
Inert: alpha, pol_rate, core_recruit, obs_deliv_noise

Not used by rule bus_threat (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_threat
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_c0                  -0.17           0.22    0.01          -0.00          0.04
p_alpha               -0.00           0.00    0.02           0.03          0.00
p_g_rank               0.13           0.02    0.03           0.04          0.01
p_kappa               -0.05           0.06   -0.01          -0.01         -0.02
p_h_routine           -0.22           0.14   -0.03           0.02          0.06
p_pol_rate             0.26          -0.48    0.08           0.03          0.02
p_core_recruit         0.03          -0.03    0.03          -0.02         -0.03
p_obs_deliv_noise      0.01          -0.01   -0.00           0.03         -0.02
p_a_succ              -0.06           0.18    0.03           0.00          0.42
p_succ_mix            -0.23           0.10    0.07           0.00          0.10
p_s_succ              -0.06           0.18    0.01           0.03         -0.15
p_a_clq                0.14          -0.13    0.05           0.01          0.05
p_w_size               0.06          -0.16   -0.01           0.01          0.06
p_w_cohesion           0.06          -0.04    0.02          -0.01          0.03
p_w_resource           0.11          -0.09    0.07           0.04          0.09
p_takedown             0.32          -0.59    0.04          -0.00         -0.01
p_w_deliv             -0.01           0.02   -0.00           0.00         -0.02
p_talk_feedback       -0.01           0.03    0.03          -0.02          0.02
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, w_cohesion, w_deliv, talk_feedback

Not used by rule bus_shield (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_shield
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_c0                  -0.14           0.19   -0.05           0.00         -0.03
p_alpha               -0.00           0.03    0.01          -0.01         -0.02
p_g_rank               0.17           0.03   -0.05          -0.06          0.03
p_kappa               -0.07           0.07   -0.03           0.01         -0.00
p_h_routine           -0.21           0.19   -0.07          -0.06          0.03
p_pol_rate             0.14          -0.32    0.04           0.01          0.03
p_core_recruit         0.00          -0.06    0.01          -0.00         -0.03
p_obs_deliv_noise      0.03          -0.01    0.02           0.02          0.00
p_a_succ              -0.10           0.48   -0.07          -0.32          0.34
p_succ_mix            -0.26           0.21    0.10          -0.09          0.16
p_s_succ              -0.10           0.26   -0.03           0.02          0.17
p_a_clq                0.12           0.01   -0.01          -0.06          0.07
p_w_size              -0.04          -0.08   -0.01          -0.03          0.00
p_w_cohesion           0.06          -0.05   -0.03           0.01          0.05
p_w_resource           0.01          -0.05    0.05          -0.02          0.05
p_takedown             0.26          -0.57    0.06          -0.00          0.01
p_w_deliv             -0.02          -0.01   -0.02          -0.01          0.03
p_talk_feedback       -0.01           0.02    0.00           0.00          0.03
p_b_f                  0.07          -0.28    0.07           0.28         -0.05
p_b_age               -0.08           0.28   -0.04          -0.22          0.08
p_a_shield            -0.13           0.10    0.02          -0.06          0.01
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, w_size, w_cohesion, w_resource, w_deliv, talk_feedback

Not used by rule mao (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_nsc, b_data, b_reg, b_senior, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### mao
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_c0                  -0.11           0.24    0.05          -0.07         -0.04
p_alpha                0.00           0.03    0.01           0.00          0.00
p_g_rank               0.16           0.05    0.00          -0.04         -0.07
p_kappa               -0.06           0.10   -0.02           0.00         -0.07
p_h_routine           -0.07           0.11   -0.04          -0.01         -0.08
p_pol_rate             0.10          -0.44    0.07          -0.26          0.16
p_core_recruit        -0.04           0.02    0.01           0.01          0.01
p_obs_deliv_noise      0.01          -0.06    0.01           0.01          0.01
p_succ_mix            -0.16          -0.06    0.06          -0.08         -0.02
p_s_succ               0.00           0.11    0.00           0.01          0.05
p_b_f                 -0.01          -0.15    0.01           0.11          0.17
p_b_age                0.05          -0.16    0.05          -0.10          0.19
p_a_shield            -0.22           0.18    0.06          -0.05         -0.05
p_a_crit               0.19           0.26   -0.07          -0.58          0.19
p_a_heir               0.20           0.25    0.00          -0.21          0.09
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise

Not used by rule bus_delivery (all NaN, excluded from PRCC): a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_delivery
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_c0                  -0.11           0.32    0.05           0.08          0.05
p_alpha                0.04          -0.02    0.02           0.07          0.05
p_g_rank               0.30          -0.13    0.05           0.11          0.08
p_kappa               -0.06           0.15    0.05           0.00          0.03
p_h_routine            0.10          -0.26   -0.04          -0.14         -0.08
p_pol_rate             0.06          -0.40    0.07           0.09          0.11
p_core_recruit        -0.01           0.01   -0.01           0.05          0.07
p_obs_deliv_noise     -0.01           0.04   -0.03          -0.03         -0.03
p_a_c                  0.26           0.17    0.02           0.02          0.00
p_tol                  0.01           0.01    0.01          -0.00         -0.01
p_a_d                  0.00           0.03    0.04          -0.03         -0.02
p_a_pf                 0.01          -0.03    0.02          -0.03         -0.01
```
Inert: alpha, core_recruit, obs_deliv_noise, tol, a_d, a_pf

Not used by rule paranoid (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, a_f, a_core, a_n, f_min, k_cons

### paranoid
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_c0                  -0.09           0.24   -0.01           0.02          0.00
p_alpha                0.03           0.05   -0.02           0.02          0.01
p_g_rank               0.17           0.00    0.00          -0.01          0.05
p_kappa               -0.06           0.07   -0.01          -0.00         -0.00
p_h_routine            0.01          -0.06    0.01          -0.08          0.07
p_pol_rate             0.05          -0.67    0.03           0.13         -0.02
p_core_recruit        -0.04           0.01   -0.02           0.05          0.01
p_obs_deliv_noise     -0.01           0.03   -0.00          -0.01         -0.01
p_s_succ               0.13          -0.25   -0.00           0.01         -0.40
p_g_trend             -0.06          -0.40    0.01           0.34          0.20
p_a_rank               0.20          -0.23    0.03           0.02         -0.08
p_a_sig                0.02          -0.04    0.05           0.01          0.11
p_a_c_weak             0.09           0.02    0.01           0.03          0.01
```
Inert: alpha, kappa, h_routine, core_recruit, obs_deliv_noise, a_c_weak

Not used by rule stalin (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak

### stalin
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_c0                  -0.12           0.23   -0.02           0.01          0.00
p_alpha                0.03           0.05    0.04           0.02         -0.02
p_g_rank               0.18           0.04   -0.03           0.02          0.02
p_kappa               -0.06           0.11    0.02          -0.01         -0.02
p_h_routine            0.21          -0.27   -0.05           0.05          0.05
p_pol_rate            -0.18           0.01    0.10          -0.07         -0.03
p_core_recruit        -0.07           0.06   -0.02          -0.01         -0.01
p_obs_deliv_noise      0.01           0.03   -0.02          -0.01          0.02
p_a_f                 -0.06           0.06    0.01          -0.02         -0.00
p_a_core              -0.10           0.04    0.01          -0.01         -0.02
p_a_n                  0.00          -0.00    0.09           0.02          0.02
p_f_min               -0.11           0.05    0.09           0.07          0.02
p_k_cons               0.07           0.02   -0.05          -0.06          0.01
```
Inert: alpha, core_recruit, obs_deliv_noise, a_f, a_n, k_cons

Not used by rule capacity (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### capacity
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_c0                  -0.23           0.37   -0.03           0.03         -0.00
p_alpha                0.02           0.05    0.07          -0.03          0.02
p_g_rank               0.24           0.04   -0.03          -0.02         -0.01
p_kappa               -0.06           0.20   -0.02           0.03          0.05
p_h_routine            0.15          -0.51   -0.02          -0.03          0.01
p_pol_rate             0.01           0.01    0.03          -0.01         -0.00
p_core_recruit         0.01          -0.01    0.03          -0.03          0.01
p_obs_deliv_noise     -0.00           0.03    0.02          -0.00         -0.01
p_b_nsc                0.03          -0.19    0.01          -0.08         -0.10
p_b_data              -0.04          -0.11    0.01           0.24          0.18
p_b_reg               -0.05          -0.07   -0.03           0.21          0.32
p_b_senior             0.26          -0.22    0.01           0.37          0.43
```
Inert: alpha, pol_rate, core_recruit, obs_deliv_noise

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_shield  mao  bus_delivery  paranoid  stalin  capacity
null            12           5           0    0            13         1      14         6
bus_threat       2          17           4    1             3         8       2         1
bus_shield       1          18           5    2             3        15       1         5
mao              0           7           1   26             5        10       5         3
bus_delivery     4           0           1    1            22         6       7         9
paranoid         1           4           1    0             5        32       2         1
stalin           9           1           0    2             7         1      32         9
capacity         2           1           0    0             9         3       5        27
```
Accuracy 0.43

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "senior_growth": 4.022, "senior_surge": 1.82}

Posterior rule weights (equal prior draws):
```
null            0.044
bus_threat      0.006
bus_shield      0.000
mao             0.019
bus_delivery    0.126
paranoid        0.013
stalin          0.013
capacity        0.780
```

**ABC self-test accuracy is below 0.6: these weights are not informative.**

Posterior-predictive medians (accepted draws):
```
              xi_ratio  months_median  seq_rr  senior_growth  senior_surge  top_prevalence  political_share
rule                                                                                                       
bus_delivery     1.010           72.0   1.101          2.687         1.547           0.714            0.623
bus_threat       0.815           84.0   0.776          3.400         1.323           0.800            0.231
capacity         0.965           78.0   1.043          2.967         1.770           0.719            0.000
mao              0.958           66.0   1.166          3.100         1.465           0.770            0.600
null             1.145           78.0   1.030          3.500         1.545           0.796            0.000
paranoid         0.997           66.0   1.057          2.650         1.358           0.885            0.474
stalin           0.928           72.0   1.088          2.333         1.750           0.468            0.360
```

### Accepted settings: capacity (n=124)
```
                   0.1    0.5    0.9
c0              -1.663 -1.283 -0.758
alpha            0.638  1.041  1.352
g_rank           0.648  1.464  2.578
kappa            0.149  0.313  0.466
h_routine        0.010  0.016  0.023
pol_rate         0.007  0.014  0.023
core_recruit     0.328  0.461  0.576
obs_deliv_noise  0.030  0.059  0.092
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
b_nsc            0.043  0.314  0.659
b_data           0.360  0.982  1.415
b_reg            0.193  0.692  0.942
b_senior         0.315  0.717  0.938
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

### Accepted settings: bus_delivery (n=20)
```
                   0.1    0.5    0.9
c0              -1.591 -1.110 -0.804
alpha            0.658  1.015  1.396
g_rank           0.755  1.291  2.647
kappa            0.148  0.288  0.464
h_routine        0.009  0.012  0.018
pol_rate         0.011  0.016  0.023
core_recruit     0.319  0.483  0.562
obs_deliv_noise  0.025  0.031  0.098
a_c              0.589  0.928  1.345
tol              0.038  0.163  0.346
a_d              2.534  3.338  5.513
a_pf             0.394  0.954  1.398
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

### Accepted settings: null (n=7)
```
                   0.1    0.5    0.9
c0              -1.618 -1.029 -0.738
alpha            0.607  0.738  0.930
g_rank           0.877  1.502  1.899
kappa            0.215  0.394  0.447
h_routine        0.012  0.018  0.022
pol_rate         0.006  0.018  0.022
core_recruit     0.338  0.449  0.554
obs_deliv_noise  0.027  0.041  0.066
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
c0              -1.065 -0.918 -0.770
alpha            0.685  0.961  1.238
g_rank           1.739  2.208  2.677
kappa            0.216  0.303  0.390
h_routine        0.013  0.017  0.020
pol_rate         0.006  0.006  0.006
core_recruit     0.371  0.388  0.405
obs_deliv_noise  0.081  0.085  0.090
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix           NaN    NaN    NaN
s_succ           0.566  0.646  0.726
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
g_trend          0.063  0.075  0.088
a_rank           0.413  0.798  1.182
a_sig            0.727  0.773  0.820
a_c_weak         0.125  0.172  0.219
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```

### Accepted settings: mao (n=3)
```
                   0.1    0.5    0.9
c0              -1.177 -0.996 -0.738
alpha            0.798  0.868  1.260
g_rank           0.734  1.164  1.455
kappa            0.206  0.335  0.388
h_routine        0.013  0.016  0.018
pol_rate         0.006  0.008  0.014
core_recruit     0.357  0.493  0.521
obs_deliv_noise  0.040  0.050  0.088
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix         0.237  0.292  0.718
s_succ           0.207  0.297  0.480
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
b_f              1.471  1.589  2.415
b_age            0.597  0.620  1.174
a_shield         1.121  1.130  1.551
b_nsc              NaN    NaN    NaN
b_data             NaN    NaN    NaN
b_reg              NaN    NaN    NaN
b_senior           NaN    NaN    NaN
a_crit           0.618  0.633  0.823
a_heir           0.569  0.770  1.741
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

### Accepted settings: stalin (n=2)
```
                   0.1    0.5    0.9
c0              -1.599 -1.555 -1.512
alpha            0.960  1.103  1.246
g_rank           0.620  0.866  1.112
kappa            0.245  0.254  0.263
h_routine        0.011  0.014  0.018
pol_rate         0.011  0.015  0.019
core_recruit     0.463  0.466  0.469
obs_deliv_noise  0.035  0.050  0.065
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
a_f              1.841  2.058  2.275
a_core           1.052  1.120  1.188
a_n              0.732  0.804  0.876
f_min            0.172  0.174  0.176
k_cons           1.662  2.037  2.412
```

### Accepted settings: bus_threat (n=1)
```
                   0.1    0.5    0.9
c0              -0.609 -0.609 -0.609
alpha            0.748  0.748  0.748
g_rank           1.338  1.338  1.338
kappa            0.268  0.268  0.268
h_routine        0.018  0.018  0.018
pol_rate         0.004  0.004  0.004
core_recruit     0.330  0.330  0.330
obs_deliv_noise  0.082  0.082  0.082
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           0.797  0.797  0.797
succ_mix         0.629  0.629  0.629
s_succ           0.360  0.360  0.360
a_clq            3.392  3.392  3.392
w_size           0.001  0.001  0.001
w_cohesion       0.000  0.000  0.000
w_resource       0.455  0.455  0.455
takedown         0.213  0.213  0.213
w_deliv          0.768  0.768  0.768
talk_feedback    0.290  0.290  0.290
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
