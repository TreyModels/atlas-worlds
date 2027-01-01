# Recovery weakdata_n1200 (synthetic)

Train 2013-2022, test 2023-2026. Mean test events per run: 244. Runtime 41.5 s.

## WHO test: rows = true rule, columns = winning model

```
who_call  null  bus  paranoid  stalin
true                                 
null         1    0        39       0
bus          0    5        30       5
paranoid     0    1        39       0
stalin       0    1         9      30
```

Accuracy 0.47

## WHEN test

```
when_call  null  bus  paranoid  stalin
true                                  
null         25    5         5       5
bus          14   20         3       3
paranoid      2    0        34       4
stalin       13    2         6      19
```

Accuracy 0.61

## Mean scores by true rule

```
true             bus   null  paranoid  stalin
who_margin     0.026  0.006     0.003   1.993
who_margin_se  0.025  0.011     0.005   0.101
who_tor       -0.005 -0.002     0.065   0.008
who_null      -0.120 -0.006     0.061   0.590
who_bus        0.010 -0.014     0.056   0.085
who_stalin     0.004 -0.012     0.059   2.607
auc_tor        0.502  0.512     0.541   0.529
auc_null       0.465  0.508     0.544   0.680
auc_bus        0.544  0.512     0.541   0.554
auc_stalin     0.542  0.513     0.542   0.833
auc_full       0.521  0.511     0.542   0.832
when_tor      -0.119 -0.048     0.113   0.027
when_null     -0.001  0.001    -0.024   0.033
when_bus      -0.055 -0.058    -0.075  -0.414
when_stalin   -0.085 -0.034    -0.001   0.089
```
