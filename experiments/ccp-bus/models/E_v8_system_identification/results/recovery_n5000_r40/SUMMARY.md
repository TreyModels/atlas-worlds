# Recovery n5000_r40 (synthetic)

Train 2013-2022, test 2023-2026. Mean test events per run: 1029. Runtime 157.9 s.

## WHO test: rows = true rule, columns = winning model

```
who_call  null  bus  paranoid  stalin
true                                 
null         4    1        34       1
bus          0   38         1       1
paranoid     0    1        39       0
stalin       0    0         0      40
```

Accuracy 0.76

## WHEN test

```
when_call  null  bus  paranoid  stalin
true                                  
null         33    4         1       2
bus           8   24         4       4
paranoid      0    0        40       0
stalin       32    4         1       3
```

Accuracy 0.62

## Mean scores by true rule

```
true             bus   null  paranoid  stalin
who_margin     0.141  0.003     0.001   3.398
who_margin_se  0.024  0.005     0.001   0.041
who_tor       -0.001  0.002     0.065   0.006
who_null      -0.130 -0.003     0.064   1.357
who_bus        0.152  0.001     0.064   1.145
who_stalin     0.011 -0.000     0.064   5.025
auc_tor        0.505  0.514     0.542   0.516
auc_null       0.461  0.506     0.542   0.823
auc_bus        0.633  0.520     0.542   0.762
auc_stalin     0.549  0.520     0.542   0.981
auc_full       0.622  0.518     0.544   0.981
when_tor      -0.122 -0.049     0.119  -0.054
when_null     -0.003  0.001    -0.024   0.005
when_bus       0.026 -0.039    -0.235  -0.499
when_stalin   -0.082 -0.032     0.044  -0.045
```
