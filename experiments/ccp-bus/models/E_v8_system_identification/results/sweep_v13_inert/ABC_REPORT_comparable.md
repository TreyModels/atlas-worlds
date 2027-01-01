# v8b ABC report (sweep `v13toy`, synthetic)

Valid simulations: 17850; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, months_median, seq_rr, senior_growth, senior_surge.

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
p_h_former            -0.62           0.57    0.02          -0.06         -0.01
p_lookback             0.20           0.49   -0.03           0.11          0.07
p_c0                  -0.25           0.07    0.00          -0.03          0.02
p_alpha                0.03           0.02   -0.00           0.03          0.03
p_g_rank               0.10          -0.09   -0.01          -0.04         -0.01
p_kappa               -0.11           0.04    0.03           0.01         -0.01
p_h_routine            0.20          -0.25    0.04          -0.11         -0.04
p_pol_rate            -0.12           0.03    0.01          -0.02         -0.01
p_core_recruit         0.01          -0.01   -0.03           0.04          0.03
p_obs_deliv_noise     -0.02           0.00    0.04          -0.02         -0.00
p_a_succ               0.09          -0.07   -0.02           0.02          0.03
p_a_shield            -0.26           0.19   -0.03           0.02          0.03
p_know                 0.19          -0.28    0.00          -0.05         -0.03
p_k_max                0.05          -0.11   -0.01           0.05         -0.01
p_k_surge             -0.02           0.01    0.01           0.07          0.03
p_prior_div           -0.11           0.26   -0.01          -0.08         -0.07
p_div_share           -0.06          -0.09    0.02           0.02         -0.02
p_lr                   0.01          -0.03   -0.04          -0.02         -0.01
p_astound             -0.03           0.00    0.00           0.01          0.01
p_q_reveal            -0.08          -0.02   -0.04          -0.00          0.00
p_a_fail              -0.00          -0.02   -0.01          -0.03         -0.03
p_a_chain             -0.02           0.02    0.00          -0.02         -0.02
p_a_gen               -0.03          -0.01    0.04           0.00          0.01
```
Inert: alpha, core_recruit, obs_deliv_noise, a_succ, k_surge, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_shield  mao  bus_delivery  paranoid  stalin  capacity  bus_trust
null             3           2           1    2             5         9      10         5          3
bus_threat       5          16           1    4             3         4       4         1          0
bus_shield       2           9          12    1             7         8       1         1          0
mao              1           7           1   12             8         6       4         5          2
bus_delivery     2           1           0    1            25         5       4         6          1
paranoid         2           7           5    2             0        26       4         1          0
stalin           5           2           0    1             6         6      28         4          2
capacity         1           0           0    2             5         2       1        32          0
bus_trust        6           3           1    1             3         1      13         6         12
```
Accuracy 0.41

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "senior_growth": 4.022, "senior_surge": 1.82}

Posterior rule weights (equal prior draws):
```
null            0.051
bus_threat      0.006
bus_shield      0.006
mao             0.062
bus_delivery    0.124
paranoid        0.000
stalin          0.011
capacity        0.719
bus_trust       0.022
```

**ABC self-test accuracy is below 0.6: these weights are not informative.**

Posterior-predictive medians (accepted draws):
```
              xi_ratio  months_median  seq_rr  senior_growth  senior_surge  top_prevalence  political_share
rule                                                                                                       
bus_delivery     1.312           90.0   1.007          2.550         1.612           0.717            0.557
bus_shield       1.131           90.0   1.257          2.235         2.000           0.772            0.274
bus_threat       1.511           90.0   0.749          3.200         1.636           0.932            0.325
bus_trust        0.998          102.0   1.014          2.607         1.554           0.776            0.412
capacity         1.153          102.0   1.025          2.762         1.775           0.729            0.000
mao              0.899           90.0   1.246          2.500         1.357           0.732            0.624
null             1.339           90.0   1.182          3.500         1.556           0.547            0.000
stalin           1.025           96.0   0.861          2.125         1.556           0.612            0.291
```

### Accepted settings: capacity (n=128)
```
                   0.1    0.5     0.9
h_former         0.299  0.817   1.305
lookback         6.098  9.815  15.608
c0              -1.685 -1.176  -0.783
alpha            0.602  1.040   1.418
g_rank           0.712  1.440   2.755
kappa            0.137  0.278   0.446
h_routine        0.010  0.016   0.023
pol_rate         0.006  0.015   0.023
core_recruit     0.328  0.464   0.572
obs_deliv_noise  0.027  0.053   0.089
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
b_nsc            0.077  0.326   0.670
b_data           0.402  1.056   1.450
b_reg            0.232  0.653   0.935
b_senior         0.398  0.761   0.947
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

### Accepted settings: mao (n=11)
```
                   0.1     0.5     0.9
h_former         0.628   1.219   1.386
lookback         5.292  10.413  19.022
c0              -1.679  -1.179  -0.753
alpha            0.839   1.273   1.426
g_rank           0.937   1.149   2.056
kappa            0.117   0.183   0.429
h_routine        0.010   0.013   0.022
pol_rate         0.006   0.010   0.014
core_recruit     0.325   0.388   0.541
obs_deliv_noise  0.029   0.053   0.074
a_c                NaN     NaN     NaN
tol                NaN     NaN     NaN
a_d                NaN     NaN     NaN
a_pf               NaN     NaN     NaN
a_succ             NaN     NaN     NaN
succ_mix         0.054   0.352   0.719
s_succ           0.138   0.727   1.122
a_clq              NaN     NaN     NaN
w_size             NaN     NaN     NaN
w_cohesion         NaN     NaN     NaN
w_resource         NaN     NaN     NaN
takedown           NaN     NaN     NaN
w_deliv            NaN     NaN     NaN
talk_feedback      NaN     NaN     NaN
b_f              0.638   1.565   2.205
b_age            0.516   1.015   1.770
a_shield         0.423   1.163   2.581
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
a_crit           0.550   1.096   1.502
a_heir           0.243   0.730   1.972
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

### Accepted settings: bus_delivery (n=22)
```
                   0.1    0.5     0.9
h_former         0.228  0.939   1.203
lookback         5.949  9.407  13.131
c0              -1.777 -1.374  -0.788
alpha            0.686  1.054   1.473
g_rank           0.878  1.640   2.655
kappa            0.162  0.267   0.406
h_routine        0.009  0.013   0.019
pol_rate         0.006  0.014   0.022
core_recruit     0.341  0.443   0.552
obs_deliv_noise  0.025  0.063   0.093
a_c              0.536  1.133   1.322
tol              0.032  0.175   0.360
a_d              2.751  4.127   5.111
a_pf             0.498  0.982   1.461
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

### Accepted settings: bus_trust (n=4)
```
                   0.1    0.5    0.9
h_former         0.330  0.437  0.498
lookback         5.050  5.424  9.588
c0              -1.660 -1.376 -0.990
alpha            0.865  1.283  1.406
g_rank           0.931  2.059  2.219
kappa            0.183  0.295  0.344
h_routine        0.009  0.011  0.017
pol_rate         0.005  0.010  0.014
core_recruit     0.313  0.376  0.480
obs_deliv_noise  0.059  0.090  0.091
a_c                NaN    NaN    NaN
tol                NaN    NaN    NaN
a_d                NaN    NaN    NaN
a_pf               NaN    NaN    NaN
a_succ           0.308  1.082  1.645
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
a_shield         0.103  0.625  1.559
know             0.254  0.517  0.757
k_max            0.013  0.021  0.044
k_surge          1.007  1.232  1.511
prior_div        0.033  0.041  0.057
div_share        0.126  0.245  0.309
lr               0.349  0.476  0.607
astound          1.081  1.279  1.722
q_reveal         0.038  0.333  0.684
a_fail           1.528  2.251  3.673
a_chain          0.233  0.796  1.521
a_gen            1.190  1.500  1.819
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

### Accepted settings: stalin (n=2)
```
                   0.1    0.5    0.9
h_former         0.720  0.794  0.867
lookback         5.844  5.882  5.920
c0              -1.662 -1.385 -1.107
alpha            0.700  0.931  1.163
g_rank           0.839  1.236  1.634
kappa            0.128  0.154  0.179
h_routine        0.009  0.010  0.011
pol_rate         0.007  0.008  0.009
core_recruit     0.470  0.470  0.471
obs_deliv_noise  0.075  0.078  0.080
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
a_f              1.686  2.192  2.699
a_core           0.725  1.263  1.802
a_n              0.292  0.305  0.318
f_min            0.265  0.273  0.281
k_cons           1.732  2.038  2.344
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
