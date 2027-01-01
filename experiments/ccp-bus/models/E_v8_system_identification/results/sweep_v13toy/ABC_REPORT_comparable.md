# v8b ABC report (sweep `v13toy`, synthetic)

Valid simulations: 17847; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, months_median, seq_rr, senior_growth, senior_surge.

## 1. Sensitivity (PRCC); inert = |PRCC| < 0.1 on every statistic

Not used by rule null (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### null
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_h_former            -0.69           0.67    0.00           0.06          0.03
p_lookback             0.14           0.61    0.05           0.13          0.06
p_c0                  -0.26           0.25   -0.01           0.02         -0.00
p_alpha                0.03          -0.03    0.03           0.01          0.07
p_g_rank               0.10          -0.00    0.01          -0.00          0.02
p_kappa               -0.05           0.08    0.01           0.03          0.05
p_h_routine            0.18          -0.40    0.03          -0.07         -0.04
p_pol_rate             0.01           0.00   -0.01          -0.03          0.02
p_core_recruit         0.02          -0.05   -0.04          -0.00         -0.00
p_obs_deliv_noise     -0.04           0.02    0.00           0.01          0.02
```
Inert: alpha, kappa, pol_rate, core_recruit, obs_deliv_noise

Not used by rule bus_threat (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_threat
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_h_former            -0.74           0.59   -0.07           0.01          0.07
p_lookback             0.15           0.40   -0.02           0.09          0.04
p_c0                  -0.19           0.17   -0.01          -0.01          0.00
p_alpha                0.01           0.03    0.04          -0.00          0.03
p_g_rank               0.05           0.02   -0.04           0.00          0.06
p_kappa               -0.07           0.12    0.02           0.00         -0.02
p_h_routine           -0.27           0.15    0.02          -0.06          0.05
p_pol_rate             0.37          -0.50    0.06           0.02          0.02
p_core_recruit         0.02          -0.04   -0.00          -0.00          0.02
p_obs_deliv_noise     -0.01           0.02   -0.01          -0.02         -0.00
p_a_succ              -0.16           0.25    0.03           0.03          0.40
p_succ_mix            -0.36           0.33    0.04          -0.01          0.16
p_s_succ              -0.14           0.18   -0.03           0.03         -0.12
p_a_clq                0.17          -0.13   -0.01           0.02          0.08
p_w_size               0.10          -0.17   -0.01           0.01          0.08
p_w_cohesion           0.07          -0.04   -0.00          -0.01          0.04
p_w_resource           0.09          -0.10    0.06          -0.08         -0.00
p_takedown             0.41          -0.60    0.03          -0.01         -0.06
p_w_deliv              0.03          -0.05    0.00          -0.02          0.00
p_talk_feedback        0.04          -0.01    0.01           0.01          0.02
```
Inert: alpha, g_rank, core_recruit, obs_deliv_noise, w_cohesion, w_resource, w_deliv, talk_feedback

Not used by rule bus_shield (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_shield
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_h_former            -0.70           0.56   -0.04          -0.05          0.03
p_lookback             0.09           0.44   -0.01           0.10          0.08
p_c0                  -0.19           0.18   -0.05          -0.00         -0.01
p_alpha                0.01          -0.00   -0.02           0.03          0.09
p_g_rank               0.03           0.03    0.02          -0.06          0.03
p_kappa               -0.03           0.03   -0.02           0.02          0.03
p_h_routine           -0.20           0.12   -0.01          -0.09          0.06
p_pol_rate             0.15          -0.35    0.08          -0.06          0.01
p_core_recruit        -0.02           0.01    0.01          -0.02          0.00
p_obs_deliv_noise      0.02           0.02   -0.04          -0.02         -0.00
p_a_succ              -0.22           0.48   -0.05          -0.32          0.35
p_succ_mix            -0.38           0.38    0.07          -0.05          0.13
p_s_succ              -0.15           0.27   -0.01           0.05          0.20
p_a_clq                0.11          -0.03    0.02          -0.04          0.05
p_w_size               0.04          -0.06   -0.05          -0.02          0.05
p_w_cohesion           0.05          -0.02   -0.01          -0.04         -0.00
p_w_resource           0.04          -0.04    0.01          -0.01          0.07
p_takedown             0.37          -0.55    0.02          -0.01         -0.03
p_w_deliv             -0.01           0.00    0.02          -0.01          0.01
p_talk_feedback       -0.00          -0.02   -0.02           0.01         -0.01
p_b_f                  0.07          -0.20    0.04           0.24         -0.06
p_b_age               -0.18           0.28   -0.05          -0.14          0.08
p_a_shield            -0.16           0.15    0.03          -0.05         -0.01
```
Inert: alpha, g_rank, kappa, core_recruit, obs_deliv_noise, w_size, w_cohesion, w_resource, w_deliv, talk_feedback

Not used by rule mao (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### mao
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_h_former            -0.68           0.59   -0.03          -0.05         -0.01
p_lookback             0.06           0.60   -0.02           0.11          0.02
p_c0                  -0.13           0.18    0.01          -0.04         -0.05
p_alpha                0.03           0.01    0.01          -0.01          0.03
p_g_rank               0.08           0.07    0.03          -0.07         -0.09
p_kappa               -0.07           0.09    0.02          -0.00         -0.01
p_h_routine           -0.00          -0.07   -0.03          -0.03         -0.09
p_pol_rate             0.14          -0.48    0.03          -0.29          0.18
p_core_recruit        -0.07           0.04    0.01          -0.00         -0.07
p_obs_deliv_noise     -0.01          -0.00    0.03           0.02         -0.01
p_succ_mix            -0.22           0.16    0.02          -0.04          0.03
p_s_succ              -0.03           0.08   -0.01           0.03          0.12
p_b_f                 -0.02          -0.14    0.00           0.02          0.17
p_b_age                0.07          -0.20    0.02          -0.15          0.17
p_a_shield            -0.31           0.26    0.06          -0.03          0.00
p_a_crit               0.18           0.23   -0.08          -0.57          0.23
p_a_heir               0.29           0.07    0.01          -0.21          0.08
```
Inert: alpha, g_rank, kappa, h_routine, core_recruit, obs_deliv_noise

Not used by rule bus_delivery (all NaN, excluded from PRCC): a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_delivery
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_h_former            -0.77           0.67    0.01          -0.06          0.01
p_lookback             0.17           0.64   -0.00           0.15          0.04
p_c0                  -0.13           0.13    0.09           0.06          0.03
p_alpha                0.06          -0.06    0.05           0.11          0.11
p_g_rank               0.25          -0.17    0.09           0.09          0.05
p_kappa               -0.05           0.08    0.04           0.01          0.02
p_h_routine            0.12          -0.32   -0.04          -0.13         -0.08
p_pol_rate             0.15          -0.44    0.09           0.09          0.11
p_core_recruit         0.01          -0.00   -0.00           0.07          0.00
p_obs_deliv_noise      0.02          -0.01    0.00           0.01         -0.00
p_a_c                  0.37          -0.08    0.03          -0.08          0.01
p_tol                 -0.02           0.01   -0.04          -0.02         -0.02
p_a_d                  0.00           0.00    0.07           0.00         -0.00
p_a_pf                 0.08          -0.05   -0.01           0.00          0.00
```
Inert: kappa, core_recruit, obs_deliv_noise, tol, a_d, a_pf

Not used by rule paranoid (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, a_f, a_core, a_n, f_min, k_cons

### paranoid
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_h_former            -0.87           0.74   -0.01          -0.08         -0.01
p_lookback             0.09           0.74   -0.04           0.15          0.08
p_c0                  -0.16           0.16   -0.00           0.07         -0.01
p_alpha                0.05           0.03    0.03          -0.01          0.01
p_g_rank               0.10          -0.04   -0.01          -0.08          0.04
p_kappa               -0.01           0.04   -0.01           0.03         -0.01
p_h_routine            0.05          -0.27    0.02          -0.15          0.08
p_pol_rate             0.10          -0.71    0.02           0.07         -0.13
p_core_recruit        -0.04           0.01   -0.02          -0.00          0.01
p_obs_deliv_noise     -0.04           0.01    0.00           0.03         -0.00
p_s_succ               0.16          -0.27    0.06           0.02         -0.50
p_g_trend             -0.00          -0.40    0.01           0.40          0.20
p_a_rank               0.32          -0.29    0.02          -0.01         -0.15
p_a_sig               -0.01           0.07    0.03           0.01          0.08
p_a_c_weak             0.10          -0.02   -0.02          -0.01          0.01
```
Inert: alpha, g_rank, kappa, core_recruit, obs_deliv_noise, a_sig, a_c_weak

Not used by rule stalin (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak

### stalin
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_h_former            -0.75           0.70    0.01           0.05          0.02
p_lookback             0.13           0.70    0.01           0.19          0.11
p_c0                  -0.22           0.26    0.00           0.01          0.02
p_alpha                0.00           0.02    0.04           0.02          0.03
p_g_rank               0.10          -0.03    0.00           0.01          0.01
p_kappa               -0.01           0.06   -0.02          -0.03         -0.04
p_h_routine            0.33          -0.47   -0.08          -0.01         -0.04
p_pol_rate            -0.23          -0.02    0.15          -0.09         -0.09
p_core_recruit        -0.14           0.14    0.01           0.02         -0.02
p_obs_deliv_noise     -0.00           0.00    0.01           0.00         -0.01
p_a_f                 -0.02           0.03   -0.02           0.05          0.03
p_a_core              -0.20           0.15    0.01           0.04         -0.01
p_a_n                 -0.02           0.02    0.13          -0.02          0.01
p_f_min               -0.12           0.03    0.07           0.01         -0.00
p_k_cons               0.08           0.02   -0.04          -0.02          0.03
```
Inert: alpha, kappa, obs_deliv_noise, a_f, k_cons

Not used by rule capacity (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### capacity
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_h_former            -0.79           0.71   -0.04          -0.00         -0.02
p_lookback             0.29           0.68    0.03           0.18          0.13
p_c0                  -0.35           0.31   -0.03           0.02          0.02
p_alpha                0.06          -0.02    0.05           0.03          0.03
p_g_rank               0.17           0.00   -0.03          -0.08         -0.04
p_kappa               -0.04           0.04   -0.05          -0.02          0.01
p_h_routine            0.26          -0.57    0.00          -0.14         -0.07
p_pol_rate             0.03          -0.02    0.01           0.03          0.05
p_core_recruit         0.04          -0.04    0.05          -0.00         -0.03
p_obs_deliv_noise     -0.01           0.02   -0.02          -0.03         -0.01
p_b_nsc                0.03          -0.22   -0.01          -0.12         -0.13
p_b_data              -0.02          -0.09   -0.02           0.34          0.25
p_b_reg               -0.01          -0.00   -0.01           0.23          0.35
p_b_senior             0.23          -0.19   -0.01           0.41          0.48
```
Inert: alpha, kappa, pol_rate, core_recruit, obs_deliv_noise

Not used by rule bus_trust (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_trust
```
                   xi_ratio  months_median  seq_rr  senior_growth  senior_surge
p_h_former            -0.65           0.56    0.01          -0.06         -0.01
p_lookback             0.25           0.49   -0.05           0.09          0.06
p_c0                  -0.13          -0.16    0.03          -0.03          0.02
p_alpha                0.03          -0.01    0.01           0.03          0.02
p_g_rank               0.15          -0.20   -0.03          -0.03          0.00
p_kappa               -0.07          -0.01    0.03          -0.03          0.01
p_h_routine            0.16          -0.18    0.03          -0.12         -0.02
p_pol_rate            -0.07          -0.08    0.03          -0.02         -0.00
p_core_recruit         0.02           0.00   -0.02           0.02          0.04
p_obs_deliv_noise     -0.01          -0.01    0.01           0.02         -0.01
p_a_succ               0.14          -0.09    0.01           0.03          0.02
p_a_shield            -0.17           0.11    0.04          -0.01         -0.01
p_know                 0.21          -0.32    0.05          -0.04         -0.03
p_k_max                0.01          -0.10    0.03           0.00         -0.01
p_k_surge              0.01          -0.09    0.01           0.06          0.01
p_prior_div           -0.16           0.34   -0.05           0.04          0.01
p_div_share            0.11          -0.34    0.05           0.01         -0.03
p_lr                   0.10          -0.14    0.01           0.01          0.03
p_astound             -0.00          -0.02   -0.00          -0.05         -0.01
p_q_reveal            -0.01          -0.12   -0.01          -0.03         -0.04
p_a_fail              -0.06           0.03    0.04          -0.01         -0.04
p_a_chain             -0.02           0.04    0.00           0.02         -0.00
p_a_gen               -0.04           0.02   -0.02           0.02          0.03
```
Inert: alpha, kappa, pol_rate, core_recruit, obs_deliv_noise, k_surge, astound, a_fail, a_chain, a_gen

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_shield  mao  bus_delivery  paranoid  stalin  capacity  bus_trust
null             7           4           1    3             8         3      10         3          1
bus_threat       1          18           5    4             6         2       1         0          0
bus_shield       1          12          10    1             8         7       1         1          0
mao              1           3           0   16             8         5       7         1          5
bus_delivery     2           2           0    1            24         5       4         6          1
paranoid         0           9           8    1             2        22       4         2          0
stalin           4           1           0    1             8         5      28         6          1
capacity         3           0           0    2             7         1       5        25          0
bus_trust        6           1           0    2             5         4      11         7         10
```
Accuracy 0.40

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "senior_growth": 4.022, "senior_surge": 1.82}

Posterior rule weights (equal prior draws):
```
null            0.051
bus_threat      0.006
bus_shield      0.006
mao             0.045
bus_delivery    0.090
paranoid        0.000
stalin          0.006
capacity        0.652
bus_trust       0.146
```

**ABC self-test accuracy is below 0.6: these weights are not informative.**

Posterior-predictive medians (accepted draws):
```
              xi_ratio  months_median  seq_rr  senior_growth  senior_surge  top_prevalence  political_share
rule                                                                                                       
bus_delivery     1.339           90.0   1.047          2.714         1.612           0.717            0.573
bus_shield       1.131           90.0   1.257          2.235         2.000           0.772            0.274
bus_threat       1.511           90.0   0.749          3.200         1.636           0.932            0.325
bus_trust        1.068          102.0   1.077          2.782         1.708           0.771            0.517
capacity         1.151          102.0   1.028          2.762         1.760           0.720            0.000
mao              0.945           96.0   1.277          2.560         1.503           0.666            0.616
null             1.339           90.0   1.182          3.500         1.556           0.547            0.000
stalin           1.080           90.0   0.855          2.250         1.333           0.692            0.325
```

### Accepted settings: bus_trust (n=26)
```
                   0.1    0.5     0.9
h_former         0.343  0.884   1.224
lookback         5.591  7.208  13.616
c0              -1.662 -1.155  -0.679
alpha            0.672  1.127   1.398
g_rank           0.761  1.737   2.425
kappa            0.117  0.281   0.460
h_routine        0.009  0.015   0.022
pol_rate         0.008  0.017   0.023
core_recruit     0.312  0.427   0.557
obs_deliv_noise  0.025  0.062   0.090
a_c                NaN    NaN     NaN
tol                NaN    NaN     NaN
a_d                NaN    NaN     NaN
a_pf               NaN    NaN     NaN
a_succ           0.626  1.690   2.541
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
a_shield         0.156  1.252   2.482
know             0.146  0.523   0.793
k_max            0.012  0.045   0.057
k_surge          0.268  1.416   1.921
prior_div        0.015  0.026   0.045
div_share        0.133  0.233   0.309
lr               0.123  0.378   0.703
astound          1.331  1.833   2.760
q_reveal         0.067  0.270   0.636
a_fail           1.468  2.425   3.911
a_chain          0.318  1.100   1.805
a_gen            0.135  0.918   1.523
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

### Accepted settings: capacity (n=116)
```
                   0.1    0.5     0.9
h_former         0.286  0.808   1.317
lookback         6.096  9.684  15.499
c0              -1.680 -1.171  -0.793
alpha            0.602  1.019   1.412
g_rank           0.711  1.400   2.745
kappa            0.137  0.284   0.447
h_routine        0.010  0.016   0.023
pol_rate         0.006  0.015   0.023
core_recruit     0.327  0.464   0.572
obs_deliv_noise  0.025  0.053   0.088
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
know               NaN    NaN     NaN
k_max              NaN    NaN     NaN
k_surge            NaN    NaN     NaN
prior_div          NaN    NaN     NaN
div_share          NaN    NaN     NaN
lr                 NaN    NaN     NaN
astound            NaN    NaN     NaN
q_reveal           NaN    NaN     NaN
a_fail             NaN    NaN     NaN
a_chain            NaN    NaN     NaN
a_gen              NaN    NaN     NaN
b_nsc            0.082  0.330   0.654
b_data           0.380  1.056   1.434
b_reg            0.236  0.663   0.928
b_senior         0.404  0.768   0.948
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

### Accepted settings: bus_delivery (n=16)
```
                   0.1    0.5     0.9
h_former         0.233  0.958   1.157
lookback         5.977  9.407  12.004
c0              -1.747 -1.374  -0.832
alpha            0.765  1.295   1.484
g_rank           0.839  1.640   2.380
kappa            0.173  0.267   0.427
h_routine        0.009  0.013   0.020
pol_rate         0.007  0.014   0.022
core_recruit     0.333  0.448   0.562
obs_deliv_noise  0.024  0.065   0.091
a_c              0.621  1.174   1.400
tol              0.036  0.192   0.364
a_d              2.763  4.127   5.137
a_pf             0.432  0.982   1.390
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
know               NaN    NaN     NaN
k_max              NaN    NaN     NaN
k_surge            NaN    NaN     NaN
prior_div          NaN    NaN     NaN
div_share          NaN    NaN     NaN
lr                 NaN    NaN     NaN
astound            NaN    NaN     NaN
q_reveal           NaN    NaN     NaN
a_fail             NaN    NaN     NaN
a_chain            NaN    NaN     NaN
a_gen              NaN    NaN     NaN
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

### Accepted settings: null (n=9)
```
                   0.1     0.5     0.9
h_former         0.193   0.583   1.003
lookback         5.764  10.170  13.596
c0              -1.710  -1.471  -1.114
alpha            0.617   0.777   1.033
g_rank           0.749   1.094   2.522
kappa            0.142   0.329   0.407
h_routine        0.009   0.012   0.018
pol_rate         0.008   0.012   0.018
core_recruit     0.307   0.430   0.554
obs_deliv_noise  0.031   0.067   0.086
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
know               NaN     NaN     NaN
k_max              NaN     NaN     NaN
k_surge            NaN     NaN     NaN
prior_div          NaN     NaN     NaN
div_share          NaN     NaN     NaN
lr                 NaN     NaN     NaN
astound            NaN     NaN     NaN
q_reveal           NaN     NaN     NaN
a_fail             NaN     NaN     NaN
a_chain            NaN     NaN     NaN
a_gen              NaN     NaN     NaN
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

### Accepted settings: bus_threat (n=1)
```
                    0.1     0.5     0.9
h_former          0.504   0.504   0.504
lookback         11.759  11.759  11.759
c0               -0.635  -0.635  -0.635
alpha             0.586   0.586   0.586
g_rank            2.149   2.149   2.149
kappa             0.437   0.437   0.437
h_routine         0.015   0.015   0.015
pol_rate          0.009   0.009   0.009
core_recruit      0.372   0.372   0.372
obs_deliv_noise   0.097   0.097   0.097
a_c                 NaN     NaN     NaN
tol                 NaN     NaN     NaN
a_d                 NaN     NaN     NaN
a_pf                NaN     NaN     NaN
a_succ            2.790   2.790   2.790
succ_mix          0.342   0.342   0.342
s_succ            0.840   0.840   0.840
a_clq             1.707   1.707   1.707
w_size            0.956   0.956   0.956
w_cohesion        0.634   0.634   0.634
w_resource        0.183   0.183   0.183
takedown          0.187   0.187   0.187
w_deliv           0.171   0.171   0.171
talk_feedback     0.334   0.334   0.334
b_f                 NaN     NaN     NaN
b_age               NaN     NaN     NaN
a_shield            NaN     NaN     NaN
know                NaN     NaN     NaN
k_max               NaN     NaN     NaN
k_surge             NaN     NaN     NaN
prior_div           NaN     NaN     NaN
div_share           NaN     NaN     NaN
lr                  NaN     NaN     NaN
astound             NaN     NaN     NaN
q_reveal            NaN     NaN     NaN
a_fail              NaN     NaN     NaN
a_chain             NaN     NaN     NaN
a_gen               NaN     NaN     NaN
b_nsc               NaN     NaN     NaN
b_data              NaN     NaN     NaN
b_reg               NaN     NaN     NaN
b_senior            NaN     NaN     NaN
a_crit              NaN     NaN     NaN
a_heir              NaN     NaN     NaN
g_trend             NaN     NaN     NaN
a_rank              NaN     NaN     NaN
a_sig               NaN     NaN     NaN
a_c_weak            NaN     NaN     NaN
a_f                 NaN     NaN     NaN
a_core              NaN     NaN     NaN
a_n                 NaN     NaN     NaN
f_min               NaN     NaN     NaN
k_cons              NaN     NaN     NaN
```

### Accepted settings: mao (n=8)
```
                   0.1    0.5     0.9
h_former         0.610  1.005   1.389
lookback         5.355  9.645  19.293
c0              -1.500 -1.050  -0.744
alpha            0.807  1.294   1.432
g_rank           0.912  1.101   1.714
kappa            0.115  0.179   0.313
h_routine        0.010  0.012   0.019
pol_rate         0.005  0.010   0.012
core_recruit     0.329  0.385   0.533
obs_deliv_noise  0.028  0.059   0.079
a_c                NaN    NaN     NaN
tol                NaN    NaN     NaN
a_d                NaN    NaN     NaN
a_pf               NaN    NaN     NaN
a_succ             NaN    NaN     NaN
succ_mix         0.061  0.284   0.658
s_succ           0.236  0.795   1.096
a_clq              NaN    NaN     NaN
w_size             NaN    NaN     NaN
w_cohesion         NaN    NaN     NaN
w_resource         NaN    NaN     NaN
takedown           NaN    NaN     NaN
w_deliv            NaN    NaN     NaN
talk_feedback      NaN    NaN     NaN
b_f              0.764  1.302   2.201
b_age            0.448  1.248   1.835
a_shield         0.388  0.986   2.204
know               NaN    NaN     NaN
k_max              NaN    NaN     NaN
k_surge            NaN    NaN     NaN
prior_div          NaN    NaN     NaN
div_share          NaN    NaN     NaN
lr                 NaN    NaN     NaN
astound            NaN    NaN     NaN
q_reveal           NaN    NaN     NaN
a_fail             NaN    NaN     NaN
a_chain            NaN    NaN     NaN
a_gen              NaN    NaN     NaN
b_nsc              NaN    NaN     NaN
b_data             NaN    NaN     NaN
b_reg              NaN    NaN     NaN
b_senior           NaN    NaN     NaN
a_crit           0.500  0.945   1.638
a_heir           0.230  0.743   1.822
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

### Accepted settings: bus_shield (n=1)
```
                   0.1    0.5    0.9
h_former         1.026  1.026  1.026
lookback         5.294  5.294  5.294
c0              -1.201 -1.201 -1.201
alpha            0.952  0.952  0.952
g_rank           1.694  1.694  1.694
kappa            0.313  0.313  0.313
h_routine        0.014  0.014  0.014
pol_rate         0.009  0.009  0.009
core_recruit     0.577  0.577  0.577
obs_deliv_noise  0.078  0.078  0.078
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           1.451  1.451  1.451
succ_mix         0.776  0.776  0.776
s_succ           0.486  0.486  0.486
a_clq            1.332  1.332  1.332
w_size           0.347  0.347  0.347
w_cohesion       0.935  0.935  0.935
w_resource       0.654  0.654  0.654
takedown         0.195  0.195  0.195
w_deliv          0.978  0.978  0.978
talk_feedback    0.302  0.302  0.302
b_f              2.369  2.369  2.369
b_age            1.934  1.934  1.934
a_shield         1.595  1.595  1.595
know               NaN    NaN    NaN
k_max              NaN    NaN    NaN
k_surge            NaN    NaN    NaN
prior_div          NaN    NaN    NaN
div_share          NaN    NaN    NaN
lr                 NaN    NaN    NaN
astound            NaN    NaN    NaN
q_reveal           NaN    NaN    NaN
a_fail             NaN    NaN    NaN
a_chain            NaN    NaN    NaN
a_gen              NaN    NaN    NaN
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

### Accepted settings: stalin (n=1)
```
                   0.1    0.5    0.9
h_former         0.885  0.885  0.885
lookback         5.930  5.930  5.930
c0              -1.731 -1.731 -1.731
alpha            1.221  1.221  1.221
g_rank           1.733  1.733  1.733
kappa            0.185  0.185  0.185
h_routine        0.009  0.009  0.009
pol_rate         0.009  0.009  0.009
core_recruit     0.470  0.470  0.470
obs_deliv_noise  0.075  0.075  0.075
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
know               NaN    NaN    NaN
k_max              NaN    NaN    NaN
k_surge            NaN    NaN    NaN
prior_div          NaN    NaN    NaN
div_share          NaN    NaN    NaN
lr                 NaN    NaN    NaN
astound            NaN    NaN    NaN
q_reveal           NaN    NaN    NaN
a_fail             NaN    NaN    NaN
a_chain            NaN    NaN    NaN
a_gen              NaN    NaN    NaN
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
a_f              2.826  2.826  2.826
a_core           0.591  0.591  0.591
a_n              0.289  0.289  0.289
f_min            0.263  0.263  0.263
k_cons           1.656  1.656  1.656
```
