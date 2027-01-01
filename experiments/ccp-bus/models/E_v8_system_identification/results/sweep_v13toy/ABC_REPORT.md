# v8b ABC report (sweep `v13toy`, synthetic)

Valid simulations: 17847; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, phd_ratio, months_median, neigh_ratio, seq_rr, rank_gradient, senior_growth, senior_surge.

## 1. Sensitivity (PRCC); inert = |PRCC| < 0.1 on every statistic

Not used by rule null (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule bus_threat (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule bus_shield (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule mao (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule bus_delivery (all NaN, excluded from PRCC): a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule paranoid (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule stalin (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak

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

Not used by rule capacity (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, a_succ, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, a_shield, know, k_max, k_surge, prior_div, div_share, lr, astound, q_reveal, a_fail, a_chain, a_gen, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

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

Not used by rule bus_trust (all NaN, excluded from PRCC): a_c, tol, a_d, a_pf, succ_mix, s_succ, a_clq, w_size, w_cohesion, w_resource, takedown, w_deliv, talk_feedback, b_f, b_age, b_nsc, b_data, b_reg, b_senior, a_crit, a_heir, g_trend, a_rank, a_sig, a_c_weak, a_f, a_core, a_n, f_min, k_cons

### bus_trust
```
                   xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge
p_h_former            -0.65      -0.02           0.56        -0.02    0.01           0.02          -0.06         -0.01
p_lookback             0.25       0.00           0.49         0.03   -0.05           0.09           0.09          0.06
p_c0                  -0.13       0.03          -0.16         0.30    0.03          -0.52          -0.03          0.02
p_alpha                0.03      -0.01          -0.01         0.02    0.01           0.02           0.03          0.02
p_g_rank               0.15      -0.00          -0.20         0.15   -0.03           0.35          -0.03          0.00
p_kappa               -0.07      -0.02          -0.01         0.10    0.03          -0.18          -0.03          0.01
p_h_routine            0.16       0.01          -0.18        -0.12    0.03           0.05          -0.12         -0.02
p_pol_rate            -0.07       0.00          -0.08         0.09    0.03          -0.18          -0.02         -0.00
p_core_recruit         0.02      -0.02           0.00        -0.01   -0.02           0.01           0.02          0.04
p_obs_deliv_noise     -0.01      -0.01          -0.01         0.07    0.01          -0.02           0.02         -0.01
p_a_succ               0.14       0.03          -0.09        -0.00    0.01           0.17           0.03          0.02
p_a_shield            -0.17       0.01           0.11         0.01    0.04          -0.03          -0.01         -0.01
p_know                 0.21       0.02          -0.32        -0.20    0.05          -0.05          -0.04         -0.03
p_k_max                0.01       0.03          -0.10         0.05    0.03          -0.08           0.00         -0.01
p_k_surge              0.01       0.00          -0.09         0.04    0.01          -0.07           0.06          0.01
p_prior_div           -0.16      -0.00           0.34        -0.27   -0.05           0.26           0.04          0.01
p_div_share            0.11       0.04          -0.34         0.49    0.05          -0.40           0.01         -0.03
p_lr                   0.10      -0.00          -0.14         0.07    0.01          -0.08           0.01          0.03
p_astound             -0.00       0.01          -0.02        -0.02   -0.00          -0.03          -0.05         -0.01
p_q_reveal            -0.01      -0.06          -0.12         0.36   -0.01          -0.22          -0.03         -0.04
p_a_fail              -0.06      -0.00           0.03         0.31    0.04          -0.11          -0.01         -0.04
p_a_chain             -0.02       0.01           0.04         0.07    0.00          -0.03           0.02         -0.00
p_a_gen               -0.04       0.01           0.02         0.06   -0.02          -0.05           0.02          0.03
```
Inert: alpha, core_recruit, obs_deliv_noise, k_surge, astound, a_chain, a_gen

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_shield  mao  bus_delivery  paranoid  stalin  capacity  bus_trust
null            14           2           3    2             4         1      10         4          0
bus_threat       3          17           3    3             6         4       1         0          0
bus_shield       2          13          10    4             3         7       1         1          0
mao              3           2           3   17             8         4       7         2          0
bus_delivery     2           4           0    0            20         6       5         8          0
paranoid         0           4           2    0             4        34       2         2          0
stalin           6           0           0    3             6         4      29         6          0
capacity         1           1           0    2             6         0       5        28          0
bus_trust       10           1           0    1             2         0       6         3         23
```
Accuracy 0.48

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "senior_growth": 4.022, "senior_surge": 1.82}

Posterior rule weights (equal prior draws):
```
null            0.017
bus_threat      0.045
bus_shield      0.051
mao             0.219
bus_delivery    0.107
paranoid        0.000
stalin          0.028
capacity        0.331
bus_trust       0.202
```

**ABC self-test accuracy is below 0.6: these weights are not informative.**

Posterior-predictive medians (accepted draws):
```
              xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge  top_prevalence  political_share
rule                                                                                                                                              
bus_delivery     1.386      1.215           90.0        1.191   1.080          1.107          1.500         1.448           0.729            0.599
bus_shield       1.698      1.201           78.0        1.478   0.990          1.199          1.788         1.081           0.581            0.323
bus_threat       1.707      1.299           72.0        1.545   0.981          1.152          1.095         1.155           0.741            0.440
bus_trust        0.969      1.131          120.0        1.918   1.048          1.216          1.698         1.202           0.682            0.425
capacity         1.076      1.124          102.0        1.087   1.009          0.899          1.800         1.452           0.624            0.000
mao              1.080      1.249           84.0        1.243   1.089          1.166          1.568         1.488           0.623            0.608
null             1.444      1.083           90.0        1.237   1.144          1.147          3.125         1.548           0.503            0.000
stalin           1.008      1.365          126.0        1.120   0.892          1.065          1.421         1.304           0.652            0.436
```

### Accepted settings: capacity (n=59)
```
                   0.1    0.5     0.9
h_former         0.183  0.615   1.183
lookback         5.451  9.366  18.109
c0              -1.603 -1.252  -0.742
alpha            0.612  0.943   1.368
g_rank           0.580  0.942   1.864
kappa            0.210  0.323   0.457
h_routine        0.009  0.014   0.022
pol_rate         0.006  0.016   0.023
core_recruit     0.324  0.409   0.554
obs_deliv_noise  0.025  0.066   0.091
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
b_nsc            0.089  0.429   0.717
b_data           0.356  0.984   1.317
b_reg            0.101  0.529   0.861
b_senior         0.073  0.216   0.641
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

### Accepted settings: stalin (n=5)
```
                   0.1     0.5     0.9
h_former         0.322   0.994   1.175
lookback         6.948  10.354  15.193
c0              -1.493  -1.067  -0.767
alpha            0.929   1.100   1.309
g_rank           0.658   0.759   0.952
kappa            0.196   0.355   0.473
h_routine        0.009   0.009   0.013
pol_rate         0.006   0.011   0.021
core_recruit     0.411   0.472   0.547
obs_deliv_noise  0.061   0.071   0.077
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
a_f              1.418   2.107   2.870
a_core           0.668   0.900   1.347
a_n              0.363   0.660   0.845
f_min            0.204   0.320   0.343
k_cons           1.734   2.136   2.539
```

### Accepted settings: bus_threat (n=8)
```
                   0.1    0.5     0.9
h_former         0.262  0.843   1.317
lookback         6.988  9.591  12.810
c0              -1.217 -0.870  -0.741
alpha            0.557  0.722   1.397
g_rank           0.626  1.143   1.954
kappa            0.124  0.249   0.443
h_routine        0.009  0.013   0.024
pol_rate         0.005  0.010   0.022
core_recruit     0.343  0.444   0.549
obs_deliv_noise  0.040  0.066   0.093
a_c                NaN    NaN     NaN
tol                NaN    NaN     NaN
a_d                NaN    NaN     NaN
a_pf               NaN    NaN     NaN
a_succ           1.842  2.923   3.647
succ_mix         0.226  0.639   0.893
s_succ           0.250  0.472   0.948
a_clq            2.059  2.955   3.834
w_size           0.170  0.464   0.754
w_cohesion       0.132  0.496   0.859
w_resource       0.231  0.481   0.790
takedown         0.245  0.541   0.774
w_deliv          0.125  0.534   0.912
talk_feedback    0.154  0.302   0.576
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

### Accepted settings: mao (n=39)
```
                   0.1    0.5     0.9
h_former         0.465  0.725   1.429
lookback         5.545  9.404  16.608
c0              -1.683 -1.292  -0.770
alpha            0.617  0.996   1.427
g_rank           0.627  1.050   2.660
kappa            0.123  0.285   0.439
h_routine        0.009  0.013   0.021
pol_rate         0.007  0.017   0.022
core_recruit     0.348  0.478   0.578
obs_deliv_noise  0.028  0.048   0.090
a_c                NaN    NaN     NaN
tol                NaN    NaN     NaN
a_d                NaN    NaN     NaN
a_pf               NaN    NaN     NaN
a_succ             NaN    NaN     NaN
succ_mix         0.362  0.712   0.945
s_succ           0.221  0.818   1.082
a_clq              NaN    NaN     NaN
w_size             NaN    NaN     NaN
w_cohesion         NaN    NaN     NaN
w_resource         NaN    NaN     NaN
takedown           NaN    NaN     NaN
w_deliv            NaN    NaN     NaN
talk_feedback      NaN    NaN     NaN
b_f              0.745  1.572   2.506
b_age            0.168  1.275   1.893
a_shield         0.263  1.762   2.689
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
a_crit           0.419  1.306   1.935
a_heir           0.483  1.509   2.414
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

### Accepted settings: bus_shield (n=9)
```
                   0.1     0.5     0.9
h_former         0.654   1.073   1.254
lookback         6.777  15.080  17.656
c0              -1.568  -1.337  -0.909
alpha            0.580   0.915   1.070
g_rank           0.561   1.048   1.666
kappa            0.155   0.236   0.361
h_routine        0.012   0.019   0.024
pol_rate         0.005   0.012   0.018
core_recruit     0.391   0.479   0.544
obs_deliv_noise  0.036   0.064   0.086
a_c                NaN     NaN     NaN
tol                NaN     NaN     NaN
a_d                NaN     NaN     NaN
a_pf               NaN     NaN     NaN
a_succ           1.452   2.226   3.801
succ_mix         0.291   0.677   0.878
s_succ           0.364   0.654   0.793
a_clq            1.124   2.152   3.520
w_size           0.261   0.580   0.935
w_cohesion       0.212   0.411   0.840
w_resource       0.226   0.830   0.989
takedown         0.349   0.623   0.757
w_deliv          0.394   0.551   0.755
talk_feedback    0.055   0.236   0.582
b_f              0.503   1.978   2.292
b_age            0.691   1.399   1.882
a_shield         0.886   1.384   2.341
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

### Accepted settings: bus_delivery (n=19)
```
                   0.1    0.5     0.9
h_former         0.154  0.386   1.088
lookback         6.051  9.391  15.890
c0              -1.493 -1.135  -0.778
alpha            0.855  1.253   1.481
g_rank           0.762  1.245   2.299
kappa            0.162  0.304   0.421
h_routine        0.009  0.015   0.019
pol_rate         0.009  0.016   0.023
core_recruit     0.339  0.439   0.580
obs_deliv_noise  0.024  0.048   0.078
a_c              0.539  0.990   1.425
tol              0.089  0.170   0.338
a_d              2.252  4.314   5.643
a_pf             0.485  0.958   1.431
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

### Accepted settings: null (n=3)
```
                   0.1    0.5    0.9
h_former         0.389  0.412  0.890
lookback         8.250  8.935  9.862
c0              -1.462 -1.425 -0.804
alpha            0.643  0.998  1.250
g_rank           0.568  0.629  0.654
kappa            0.245  0.258  0.367
h_routine        0.009  0.013  0.020
pol_rate         0.009  0.009  0.020
core_recruit     0.431  0.438  0.440
obs_deliv_noise  0.042  0.061  0.078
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
a_f                NaN    NaN    NaN
a_core             NaN    NaN    NaN
a_n                NaN    NaN    NaN
f_min              NaN    NaN    NaN
k_cons             NaN    NaN    NaN
```

### Accepted settings: bus_trust (n=36)
```
                   0.1     0.5     0.9
h_former         0.234   0.858   1.343
lookback         7.443  12.749  17.810
c0              -1.549  -1.050  -0.676
alpha            0.615   0.975   1.393
g_rank           0.664   1.141   2.252
kappa            0.178   0.316   0.440
h_routine        0.010   0.018   0.023
pol_rate         0.007   0.017   0.024
core_recruit     0.323   0.441   0.556
obs_deliv_noise  0.029   0.060   0.087
a_c                NaN     NaN     NaN
tol                NaN     NaN     NaN
a_d                NaN     NaN     NaN
a_pf               NaN     NaN     NaN
a_succ           0.332   1.188   2.613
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
a_shield         0.328   1.494   2.602
know             0.266   0.556   0.791
k_max            0.018   0.039   0.056
k_surge          0.252   0.890   1.470
prior_div        0.021   0.034   0.056
div_share        0.130   0.244   0.332
lr               0.157   0.393   0.671
astound          1.266   1.977   2.896
q_reveal         0.135   0.456   0.721
a_fail           1.137   1.813   4.112
a_chain          0.235   0.804   1.682
a_gen            0.151   1.006   1.842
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
