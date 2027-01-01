# v8b ABC report (sweep `main`, synthetic)

Valid simulations: 19832; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, phd_ratio, months_median, neigh_ratio, seq_rr, rank_gradient, growth_25_19, surge.

## 1. Sensitivity (PRCC); inert = |PRCC| < 0.1 on every statistic

Not used by rule null (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### null
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.19       0.02           0.31        -0.02   -0.01          -0.21         -0.01  -0.00
p_alpha                0.01      -0.02           0.03         0.03    0.06           0.08         -0.01  -0.00
p_g_rank               0.22      -0.03          -0.04        -0.01   -0.02           0.55          0.00  -0.02
p_kappa               -0.05      -0.00           0.11         0.00    0.01          -0.03         -0.03  -0.02
p_h_routine            0.07      -0.01          -0.27         0.07    0.03          -0.09          0.03   0.01
p_pol_rate            -0.03      -0.01           0.01         0.01   -0.01          -0.01         -0.01   0.01
p_core_recruit         0.02      -0.01          -0.02        -0.04    0.02          -0.00          0.00  -0.01
p_obs_deliv_noise      0.00       0.01          -0.00         0.01   -0.01           0.01         -0.01   0.00
```
Inert: alpha, pol_rate, core_recruit, obs_deliv_noise

Not used by rule bus_threat (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_threat
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.16       0.01           0.21        -0.02   -0.03          -0.09         -0.00   0.02
p_alpha               -0.01      -0.01           0.02         0.03    0.00           0.04         -0.01  -0.04
p_g_rank               0.15       0.00           0.04        -0.01   -0.00           0.39          0.00  -0.00
p_kappa               -0.07      -0.00           0.08         0.00   -0.01          -0.02         -0.01   0.03
p_h_routine           -0.25      -0.11           0.16        -0.32   -0.04          -0.29          0.04   0.02
p_pol_rate             0.24       0.01          -0.46        -0.03    0.04           0.03          0.02   0.06
p_core_recruit         0.04       0.02          -0.03         0.09    0.01           0.02         -0.04  -0.04
p_obs_deliv_noise     -0.01      -0.04           0.00         0.00    0.00           0.00          0.01  -0.01
p_a_succ              -0.09       0.12           0.17        -0.04    0.03           0.33          0.01   0.40
p_succ_mix            -0.25       0.29           0.14         0.02    0.07          -0.05          0.02   0.17
p_s_succ              -0.04       0.10           0.17         0.10   -0.01           0.13          0.02  -0.05
p_a_clq                0.13      -0.07          -0.13         0.08    0.06          -0.03          0.01   0.06
p_w_size               0.08      -0.03          -0.15         0.01   -0.01          -0.04         -0.02   0.04
p_w_cohesion           0.06      -0.01          -0.06         0.03    0.02          -0.03          0.03   0.07
p_w_resource           0.08      -0.03          -0.11         0.04    0.05           0.01          0.00   0.07
p_takedown             0.34      -0.06          -0.60         0.52    0.02          -0.38         -0.01  -0.02
p_w_deliv              0.03      -0.02          -0.01         0.00    0.04          -0.03          0.01  -0.01
p_talk_feedback        0.00      -0.01           0.02        -0.02   -0.00           0.02         -0.03  -0.01
```
Inert: alpha, kappa, core_recruit, obs_deliv_noise, w_cohesion, w_deliv, talk_feedback

Not used by rule bus_delivery (all NaN, excluded from PRCC): a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_delivery
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.13       0.01           0.32         0.02    0.03           0.01          0.07   0.01
p_alpha                0.01       0.00          -0.05         0.07    0.04           0.06          0.12   0.03
p_g_rank               0.29       0.01          -0.13         0.02    0.05           0.62          0.15   0.06
p_kappa               -0.02       0.02           0.12        -0.01    0.03           0.01          0.00  -0.04
p_h_routine            0.09       0.02          -0.26        -0.16   -0.08          -0.03         -0.15  -0.11
p_pol_rate             0.05      -0.00          -0.36         0.18    0.08          -0.24          0.10   0.11
p_core_recruit         0.01      -0.01          -0.01        -0.01   -0.03          -0.02         -0.02  -0.00
p_obs_deliv_noise      0.01       0.00           0.03         0.01    0.01           0.02          0.01   0.02
p_a_c                  0.28       0.02           0.21         0.19    0.02           0.55         -0.05  -0.02
p_tol                 -0.01       0.02          -0.02        -0.02   -0.04           0.02          0.00   0.00
p_a_d                  0.03       0.02          -0.04         0.12    0.06           0.01         -0.00  -0.00
p_a_pf                 0.05       0.03          -0.07         0.01    0.04          -0.03          0.02   0.01
```
Inert: core_recruit, obs_deliv_noise, tol, a_pf

Not used by rule paranoid (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, a_f, a_core, a_n, f_min, k_cons

### paranoid
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.10      -0.02           0.20         0.01   -0.02          -0.06          0.01  -0.01
p_alpha               -0.00       0.02           0.02        -0.01    0.02           0.02          0.02  -0.01
p_g_rank               0.15       0.00           0.02        -0.02   -0.01           0.37         -0.01   0.01
p_kappa               -0.07       0.01           0.10         0.01   -0.00          -0.01          0.01   0.03
p_h_routine            0.00       0.01          -0.10        -0.02    0.00          -0.06         -0.20   0.03
p_pol_rate             0.04       0.01          -0.67         0.08    0.03          -0.29          0.22  -0.02
p_core_recruit        -0.01      -0.00          -0.04        -0.00   -0.02           0.04          0.01   0.01
p_obs_deliv_noise     -0.02       0.02           0.00         0.01    0.01           0.01         -0.00   0.01
p_s_succ               0.13       0.02          -0.27         0.10    0.00           0.25          0.00  -0.41
p_g_trend             -0.05       0.01          -0.44        -0.08    0.04          -0.15          0.53   0.30
p_a_rank               0.18       0.00          -0.28        -0.05    0.02           0.59         -0.02   0.09
p_a_sig                0.01      -0.02           0.02        -0.00   -0.02          -0.09          0.00   0.06
p_a_c_weak             0.07       0.01           0.06        -0.01   -0.02           0.21         -0.03   0.01
```
Inert: alpha, core_recruit, obs_deliv_noise, a_sig

Not used by rule stalin (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, g_trend, a_rank, a_sig, a_c_weak

### stalin
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge
p_c0                  -0.15       0.00           0.25        -0.01   -0.02          -0.15         -0.01   0.00
p_alpha               -0.00       0.02           0.02         0.02    0.02           0.07          0.00  -0.04
p_g_rank               0.17       0.03          -0.01        -0.03   -0.00           0.50          0.02   0.00
p_kappa               -0.04       0.01           0.11        -0.01   -0.00          -0.03         -0.01   0.01
p_h_routine            0.18       0.02          -0.25         0.01   -0.05           0.10          0.13   0.08
p_pol_rate            -0.18      -0.02          -0.06        -0.00    0.09          -0.22         -0.14  -0.06
p_core_recruit        -0.08       0.01           0.07        -0.01   -0.04           0.02          0.03   0.03
p_obs_deliv_noise     -0.02       0.00          -0.00         0.01    0.00           0.02         -0.01  -0.00
p_a_f                 -0.04      -0.01           0.02         0.00    0.01           0.00          0.02  -0.02
p_a_core              -0.10      -0.01           0.11         0.02    0.00          -0.01         -0.00  -0.01
p_a_n                 -0.01      -0.01           0.02        -0.02    0.12           0.00          0.02   0.02
p_f_min               -0.08      -0.01          -0.03         0.03    0.04          -0.08          0.06   0.02
p_k_cons               0.07      -0.01           0.01        -0.00   -0.04           0.12          0.01   0.01
```
Inert: alpha, core_recruit, obs_deliv_noise, a_f, f_min

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_delivery  paranoid  stalin
null            21           4            13         4      28
bus_threat       3          36             4         6       4
bus_delivery     2           2            34         6      11
paranoid         0           0             3        42       2
stalin           6           0             9         2      58
```
Accuracy 0.64

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "growth_25_19": 1.635, "surge": 1.546}

Posterior rule weights (equal prior draws):
```
null            0.222
bus_threat      0.111
bus_delivery    0.455
paranoid        0.025
stalin          0.187
```

Posterior-predictive medians (accepted draws):
```
              xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  growth_25_19  surge  top_prevalence  political_share
rule                                                                                                                                      
bus_delivery     0.997      1.184           66.0        1.260   0.998          0.917         1.380  1.273           0.638            0.498
bus_threat       1.269      1.281           66.0        1.628   1.085          1.070         1.383  1.223           0.615            0.409
null             0.763      1.320           84.0        1.226   1.045          0.867         1.144  1.148           0.623            0.000
paranoid         0.879      1.214           66.0        1.147   0.947          0.887         1.238  1.070           0.535            0.477
stalin           0.729      1.267           90.0        1.279   1.030          0.748         1.038  1.066           0.682            0.400
```

### Accepted settings: stalin (n=37)
```
                   0.1    0.5    0.9
c0              -1.561 -1.073 -0.714
alpha            0.571  0.925  1.295
g_rank           0.669  1.262  2.238
kappa            0.167  0.327  0.459
h_routine        0.009  0.012  0.020
pol_rate         0.008  0.013  0.022
core_recruit     0.347  0.490  0.586
obs_deliv_noise  0.030  0.066  0.094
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
g_trend            NaN    NaN    NaN
a_rank             NaN    NaN    NaN
a_sig              NaN    NaN    NaN
a_c_weak           NaN    NaN    NaN
a_f              1.373  2.024  2.617
a_core           0.750  1.420  1.787
a_n              0.414  0.714  0.922
f_min            0.155  0.270  0.349
k_cons           1.150  1.875  2.581
```

### Accepted settings: bus_delivery (n=90)
```
                   0.1    0.5    0.9
c0              -1.661 -1.225 -0.753
alpha            0.589  0.998  1.375
g_rank           0.596  1.092  1.962
kappa            0.142  0.277  0.473
h_routine        0.010  0.015  0.023
pol_rate         0.007  0.015  0.022
core_recruit     0.322  0.469  0.584
obs_deliv_noise  0.027  0.052  0.090
a_c              0.571  0.849  1.288
tol              0.046  0.178  0.332
a_d              2.375  3.914  5.614
a_pf             0.568  0.955  1.384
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

### Accepted settings: null (n=44)
```
                   0.1    0.5    0.9
c0              -1.660 -1.117 -0.684
alpha            0.546  0.906  1.318
g_rank           0.592  1.053  2.035
kappa            0.147  0.270  0.451
h_routine        0.010  0.015  0.021
pol_rate         0.008  0.017  0.023
core_recruit     0.378  0.492  0.572
obs_deliv_noise  0.035  0.066  0.092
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

### Accepted settings: bus_threat (n=22)
```
                   0.1    0.5    0.9
c0              -1.436 -0.968 -0.732
alpha            0.562  0.943  1.412
g_rank           0.513  0.736  1.895
kappa            0.127  0.334  0.476
h_routine        0.009  0.013  0.020
pol_rate         0.005  0.010  0.015
core_recruit     0.329  0.402  0.498
obs_deliv_noise  0.036  0.061  0.080
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           0.846  2.246  3.896
succ_mix         0.330  0.656  0.904
s_succ           0.127  0.677  1.028
a_clq            0.410  2.420  3.523
w_size           0.088  0.567  0.835
w_cohesion       0.108  0.580  0.946
w_resource       0.173  0.543  0.816
takedown         0.157  0.354  0.583
w_deliv          0.094  0.449  0.862
talk_feedback    0.089  0.209  0.372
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

### Accepted settings: paranoid (n=5)
```
                   0.1    0.5    0.9
c0              -1.747 -1.424 -1.067
alpha            1.055  1.079  1.249
g_rank           0.554  0.583  1.258
kappa            0.140  0.357  0.390
h_routine        0.010  0.019  0.021
pol_rate         0.006  0.006  0.008
core_recruit     0.360  0.446  0.480
obs_deliv_noise  0.029  0.040  0.071
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ             NaN    NaN    NaN
succ_mix           NaN    NaN    NaN
s_succ           0.386  0.444  0.735
a_clq              NaN    NaN    NaN
w_size             NaN    NaN    NaN
w_cohesion         NaN    NaN    NaN
w_resource         NaN    NaN    NaN
takedown           NaN    NaN    NaN
w_deliv            NaN    NaN    NaN
talk_feedback      NaN    NaN    NaN
g_trend          0.054  0.060  0.106
a_rank           0.523  1.097  1.355
a_sig            0.729  1.271  1.407
a_c_weak         0.145  0.192  0.251
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```
