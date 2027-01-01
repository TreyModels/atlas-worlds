# v8b ABC report (sweep `v13toy`, synthetic)

Valid simulations: 17850; failed: 0. Acceptance rate 0.010. Statistics: xi_ratio, phd_ratio, months_median, neigh_ratio, seq_rr, rank_gradient, senior_growth, senior_surge.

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
p_h_former            -0.62      -0.01           0.57        -0.01    0.02           0.03          -0.06         -0.01
p_lookback             0.20      -0.01           0.49         0.04   -0.03           0.09           0.11          0.07
p_c0                  -0.25       0.01           0.07         0.23    0.00          -0.49          -0.03          0.02
p_alpha                0.03       0.01           0.02         0.04   -0.00           0.02           0.03          0.03
p_g_rank               0.10      -0.03          -0.09         0.12   -0.01           0.47          -0.04         -0.01
p_kappa               -0.11      -0.01           0.04         0.07    0.03          -0.16           0.01         -0.01
p_h_routine            0.20      -0.02          -0.25        -0.11    0.04          -0.02          -0.11         -0.04
p_pol_rate            -0.12       0.01           0.03         0.17    0.01          -0.12          -0.02         -0.01
p_core_recruit         0.01      -0.01          -0.01         0.00   -0.03           0.01           0.04          0.03
p_obs_deliv_noise     -0.02       0.02           0.00         0.03    0.04           0.01          -0.02         -0.00
p_a_succ               0.09       0.04          -0.07        -0.02   -0.02           0.10           0.02          0.03
p_a_shield            -0.26      -0.01           0.19         0.03   -0.03          -0.08           0.02          0.03
p_know                 0.19       0.01          -0.28        -0.12    0.00          -0.08          -0.05         -0.03
p_k_max                0.05      -0.01          -0.11         0.04   -0.01          -0.12           0.05         -0.01
p_k_surge             -0.02      -0.04           0.01         0.03    0.01           0.01           0.07          0.03
p_prior_div           -0.11      -0.01           0.26        -0.35   -0.01           0.27          -0.08         -0.07
p_div_share           -0.06       0.03          -0.09         0.38    0.02          -0.28           0.02         -0.02
p_lr                   0.01       0.01          -0.03         0.04   -0.04          -0.01          -0.02         -0.01
p_astound             -0.03      -0.02           0.00        -0.01    0.00          -0.03           0.01          0.01
p_q_reveal            -0.08      -0.03          -0.02         0.25   -0.04          -0.11          -0.00          0.00
p_a_fail              -0.00      -0.00          -0.02         0.30   -0.01          -0.10          -0.03         -0.03
p_a_chain             -0.02      -0.01           0.02         0.04    0.00          -0.04          -0.02         -0.02
p_a_gen               -0.03       0.03          -0.01         0.04    0.04          -0.05           0.00          0.01
```
Inert: alpha, core_recruit, obs_deliv_noise, a_succ, k_surge, lr, astound, a_chain, a_gen

## 2. ABC self-test (pseudo-observed data from the sweep)

Rows = true rule, columns = ABC choice.
```
              null  bus_threat  bus_shield  mao  bus_delivery  paranoid  stalin  capacity  bus_trust
null            13           1           3    3             4         4       9         3          0
bus_threat       1          18           5    4             1         5       3         1          0
bus_shield       4           8          14    2             3         8       1         1          0
mao              1           6           0   14            10         8       5         2          0
bus_delivery     2           3           0    0            21         5       5         9          0
paranoid         0           3           1    0             2        37       3         1          0
stalin           5           0           0    4             7         5      26         6          1
capacity         1           0           1    1             2         3       0        35          0
bus_trust        8           2           0    1             3         0       3         4         25
```
Accuracy 0.51

## 3. Real targets (calibration, all known in advance)

Targets: {"xi_ratio": 0.806, "phd_ratio": 1.981, "months_median": 69.0, "neigh_ratio": 2.049, "seq_rr": 1.075, "rank_gradient": 0.336, "senior_growth": 4.022, "senior_surge": 1.82}

Posterior rule weights (equal prior draws):
```
null            0.017
bus_threat      0.045
bus_shield      0.067
mao             0.213
bus_delivery    0.107
paranoid        0.000
stalin          0.022
capacity        0.337
bus_trust       0.191
```

**ABC self-test accuracy is below 0.6: these weights are not informative.**

Posterior-predictive medians (accepted draws):
```
              xi_ratio  phd_ratio  months_median  neigh_ratio  seq_rr  rank_gradient  senior_growth  senior_surge  top_prevalence  political_share
rule                                                                                                                                              
bus_delivery     1.386      1.215           90.0        1.191   1.080          1.107          1.500         1.448           0.729            0.599
bus_shield       2.109      1.223           72.0        1.484   0.950          1.224          1.622         1.212           0.567            0.355
bus_threat       1.707      1.299           72.0        1.545   0.981          1.152          1.095         1.155           0.741            0.440
bus_trust        0.942      1.198          114.0        1.817   1.018          1.137          1.646         1.208           0.717            0.193
capacity         1.199      1.122          102.0        1.097   0.994          0.924          1.815         1.462           0.626            0.000
mao              1.077      1.240           81.0        1.246   1.112          1.168          1.498         1.549           0.613            0.606
null             1.444      1.083           90.0        1.237   1.144          1.147          3.125         1.548           0.503            0.000
stalin           0.865      1.291          114.0        1.236   0.850          1.078          1.750         1.389           0.627            0.407
```

### Accepted settings: capacity (n=60)
```
                   0.1    0.5     0.9
h_former         0.184  0.591   1.153
lookback         5.471  9.336  18.083
c0              -1.640 -1.245  -0.742
alpha            0.615  0.957   1.378
g_rank           0.601  0.949   1.940
kappa            0.219  0.326   0.451
h_routine        0.009  0.015   0.023
pol_rate         0.006  0.016   0.023
core_recruit     0.325  0.410   0.554
obs_deliv_noise  0.025  0.064   0.091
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
b_nsc            0.092  0.434   0.707
b_data           0.346  0.954   1.315
b_reg            0.119  0.574   0.852
b_senior         0.089  0.231   0.659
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

### Accepted settings: bus_trust (n=34)
```
                   0.1     0.5     0.9
h_former         0.163   0.427   1.297
lookback         6.493  11.759  17.780
c0              -1.499  -1.023  -0.695
alpha            0.758   1.087   1.479
g_rank           0.581   0.903   2.055
kappa            0.151   0.268   0.441
h_routine        0.011   0.017   0.023
pol_rate         0.006   0.013   0.023
core_recruit     0.324   0.442   0.547
obs_deliv_noise  0.025   0.061   0.087
a_c                NaN     NaN     NaN
tol                NaN     NaN     NaN
a_d                NaN     NaN     NaN
a_pf               NaN     NaN     NaN
a_succ           0.143   1.310   2.678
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
a_shield         0.409   1.732   2.662
know             0.115   0.431   0.719
k_max            0.017   0.035   0.056
k_surge          0.310   0.832   1.568
prior_div        0.037   0.082   0.142
div_share        0.143   0.276   0.339
lr               0.082   0.467   0.728
astound          1.208   2.132   2.849
q_reveal         0.070   0.463   0.746
a_fail           1.254   2.616   4.651
a_chain          0.272   0.943   1.699
a_gen            0.203   0.803   1.871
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

### Accepted settings: stalin (n=4)
```
                   0.1    0.5     0.9
h_former         0.316  0.675   1.060
lookback         6.638  9.578  13.987
c0              -1.509 -1.131  -0.750
alpha            0.916  1.052   1.251
g_rank           0.652  0.728   0.950
kappa            0.205  0.411   0.474
h_routine        0.009  0.009   0.010
pol_rate         0.006  0.010   0.019
core_recruit     0.406  0.454   0.480
obs_deliv_noise  0.060  0.067   0.075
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
a_f              1.599  2.413   2.895
a_core           0.652  0.832   1.085
a_n              0.333  0.669   0.854
f_min            0.308  0.325   0.345
k_cons           2.002  2.330   2.541
```

### Accepted settings: bus_shield (n=12)
```
                   0.1     0.5     0.9
h_former         0.596   0.973   1.212
lookback         5.887  14.731  17.453
c0              -1.618  -1.239  -0.844
alpha            0.598   0.916   1.143
g_rank           0.571   1.044   1.823
kappa            0.172   0.245   0.404
h_routine        0.010   0.018   0.024
pol_rate         0.006   0.013   0.020
core_recruit     0.343   0.473   0.577
obs_deliv_noise  0.025   0.062   0.083
a_c                NaN     NaN     NaN
tol                NaN     NaN     NaN
a_d                NaN     NaN     NaN
a_pf               NaN     NaN     NaN
a_succ           1.559   2.751   3.807
succ_mix         0.225   0.618   0.871
s_succ           0.454   0.674   1.131
a_clq            0.591   1.807   3.383
w_size           0.319   0.552   0.938
w_cohesion       0.234   0.440   0.808
w_resource       0.215   0.830   0.986
takedown         0.369   0.581   0.748
w_deliv          0.268   0.557   0.764
talk_feedback    0.073   0.317   0.587
b_f              0.216   1.765   2.213
b_age            0.141   1.355   1.902
a_shield         0.941   1.858   2.551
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

### Accepted settings: mao (n=38)
```
                   0.1    0.5     0.9
h_former         0.469  0.732   1.429
lookback         5.532  9.260  16.763
c0              -1.640 -1.269  -0.768
alpha            0.613  0.998   1.427
g_rank           0.624  1.035   2.664
kappa            0.122  0.285   0.441
h_routine        0.009  0.013   0.021
pol_rate         0.007  0.017   0.022
core_recruit     0.347  0.479   0.579
obs_deliv_noise  0.027  0.050   0.090
a_c                NaN    NaN     NaN
tol                NaN    NaN     NaN
a_d                NaN    NaN     NaN
a_pf               NaN    NaN     NaN
a_succ             NaN    NaN     NaN
succ_mix         0.361  0.703   0.947
s_succ           0.220  0.868   1.085
a_clq              NaN    NaN     NaN
w_size             NaN    NaN     NaN
w_cohesion         NaN    NaN     NaN
w_resource         NaN    NaN     NaN
takedown           NaN    NaN     NaN
w_deliv            NaN    NaN     NaN
talk_feedback      NaN    NaN     NaN
b_f              0.826  1.583   2.506
b_age            0.164  1.221   1.812
a_shield         0.257  1.804   2.690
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
a_crit           0.418  1.325   1.937
a_heir           0.481  1.520   2.431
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
