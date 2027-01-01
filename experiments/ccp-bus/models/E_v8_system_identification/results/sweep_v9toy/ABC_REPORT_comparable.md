# v8b ABC report (sweep `v9toy`, synthetic)

Valid simulations: 6942; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, months_median, seq_rr, growth_25_19, surge.

## 1. Sensitivity (PRCC); inert = |PRCC| < 0.1 on every statistic

Not used by rule null (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule bus_threat (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule bus_shield (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule mao (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule bus_delivery (all NaN, excluded from PRCC): a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule paranoid (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule stalin (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak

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

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_shield  mao  bus_delivery  paranoid  stalin
null            13           3           1    2             7         1      26
bus_threat       3          28           8    2             4         7       1
bus_shield       2          11          18    4             7         8       2
mao              3          11           3   15             9        12       6
bus_delivery     6           2           2    5            31         5       5
paranoid         1           2           0    0             6        47       3
stalin          12           0           0    1             9         2      44
```
Accuracy 0.49

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "growth_25_19": 1.635, "surge": 1.546}

Posterior rule weights (equal prior draws):
```
null            0.043
bus_threat      0.043
bus_shield      0.029
mao             0.246
bus_delivery    0.594
paranoid        0.029
stalin          0.014
```

**ABC self-test accuracy is below 0.6: these weights are not informative.**

Posterior-predictive medians (accepted draws):
```
              xi_ratio  months_median  seq_rr  growth_25_19  surge  top_prevalence  political_share
rule                                                                                               
bus_delivery     0.970           72.0   1.116         1.562  1.385           0.800            0.573
bus_shield       1.122           63.0   1.191         1.508  1.467           0.743            0.287
bus_threat       0.876           66.0   1.058         1.500  1.527           0.772            0.222
mao              0.983           66.0   1.087         1.545  1.520           0.846            0.481
null             0.889           78.0   1.102         1.700  1.688           0.922            0.000
paranoid         0.889           72.0   1.209         1.746  1.375           0.840            0.473
stalin           0.695           66.0   0.906         1.353  1.786           0.804            0.325
```

### Accepted settings: bus_delivery (n=41)
```
                   0.1    0.5    0.9
c0              -1.591 -1.057 -0.750
alpha            0.596  1.062  1.330
g_rank           0.986  1.793  2.710
kappa            0.123  0.219  0.408
h_routine        0.010  0.013  0.021
pol_rate         0.007  0.016  0.023
core_recruit     0.325  0.443  0.564
obs_deliv_noise  0.034  0.064  0.093
a_c              0.582  0.842  1.317
tol              0.034  0.241  0.350
a_d              2.804  4.118  5.652
a_pf             0.340  0.785  1.410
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

### Accepted settings: mao (n=17)
```
                   0.1    0.5    0.9
c0              -1.586 -1.164 -0.785
alpha            0.541  0.872  1.325
g_rank           0.690  1.887  2.851
kappa            0.159  0.252  0.395
h_routine        0.011  0.015  0.022
pol_rate         0.006  0.009  0.016
core_recruit     0.320  0.440  0.564
obs_deliv_noise  0.031  0.075  0.089
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix         0.198  0.774  0.886
s_succ           0.038  0.562  1.054
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
b_f              0.818  1.636  2.415
b_age            0.152  0.724  1.593
a_shield         0.282  1.536  2.671
a_crit           0.770  1.349  1.960
a_heir           0.285  1.090  2.398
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
c0              -1.298 -1.054 -0.810
alpha            0.982  1.097  1.211
g_rank           1.556  1.943  2.330
kappa            0.430  0.459  0.488
h_routine        0.011  0.013  0.014
pol_rate         0.005  0.005  0.006
core_recruit     0.311  0.354  0.396
obs_deliv_noise  0.028  0.053  0.078
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix           NaN    NaN    NaN
s_succ           0.418  0.635  0.853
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
g_trend          0.044  0.065  0.085
a_rank           0.487  0.562  0.638
a_sig            1.189  1.325  1.461
a_c_weak         0.127  0.218  0.310
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```

### Accepted settings: bus_shield (n=2)
```
                   0.1    0.5    0.9
c0              -1.047 -0.870 -0.693
alpha            0.850  1.116  1.383
g_rank           1.071  1.123  1.175
kappa            0.346  0.370  0.393
h_routine        0.016  0.018  0.020
pol_rate         0.010  0.013  0.015
core_recruit     0.335  0.354  0.373
obs_deliv_noise  0.024  0.033  0.041
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           3.077  3.438  3.799
succ_mix         0.817  0.858  0.899
s_succ           0.413  0.575  0.738
a_clq            1.066  2.026  2.985
w_size           0.561  0.640  0.719
w_cohesion       0.335  0.399  0.464
w_resource       0.676  0.780  0.883
takedown         0.392  0.467  0.542
w_deliv          0.395  0.652  0.910
talk_feedback    0.215  0.275  0.336
b_f              1.137  1.633  2.129
b_age            0.379  1.033  1.687
a_shield         1.275  1.313  1.351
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

### Accepted settings: bus_threat (n=3)
```
                   0.1    0.5    0.9
c0              -0.989 -0.974 -0.730
alpha            0.943  1.170  1.291
g_rank           1.017  1.230  1.817
kappa            0.343  0.422  0.473
h_routine        0.011  0.020  0.021
pol_rate         0.006  0.010  0.018
core_recruit     0.400  0.478  0.511
obs_deliv_noise  0.048  0.058  0.069
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           1.189  3.098  3.507
succ_mix         0.135  0.369  0.761
s_succ           0.422  0.858  1.131
a_clq            2.214  2.285  3.144
w_size           0.352  0.733  0.850
w_cohesion       0.246  0.250  0.676
w_resource       0.634  0.769  0.904
takedown         0.126  0.202  0.657
w_deliv          0.408  0.446  0.536
talk_feedback    0.109  0.254  0.396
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

### Accepted settings: null (n=3)
```
                   0.1    0.5    0.9
c0              -1.285 -0.701 -0.676
alpha            0.801  0.865  1.063
g_rank           1.944  2.371  2.430
kappa            0.244  0.255  0.380
h_routine        0.010  0.018  0.022
pol_rate         0.013  0.022  0.023
core_recruit     0.380  0.428  0.511
obs_deliv_noise  0.040  0.058  0.066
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

### Accepted settings: stalin (n=1)
```
                   0.1    0.5    0.9
c0              -1.708 -1.708 -1.708
alpha            1.343  1.343  1.343
g_rank           2.234  2.234  2.234
kappa            0.101  0.101  0.101
h_routine        0.010  0.010  0.010
pol_rate         0.007  0.007  0.007
core_recruit     0.513  0.513  0.513
obs_deliv_noise  0.055  0.055  0.055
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
a_f              2.555  2.555  2.555
a_core           0.576  0.576  0.576
a_n              0.932  0.932  0.932
f_min            0.331  0.331  0.331
k_cons           1.262  1.262  1.262
```
