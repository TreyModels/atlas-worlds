# Recovery n1200_r40 (synthetic)

Train 2013-2022, test 2023-2026. Mean test events per run: 240. Runtime 35.3 s.

## WHO test: rows = true rule, columns = winning model

```
who_call  null  bus  paranoid  stalin
true                                 
null         3    1        36       0
bus          0    9        23       8
paranoid     0    0        40       0
stalin       0    0         6      34
```

Accuracy 0.54

## WHEN test

```
when_call  null  bus  paranoid  stalin
true                                  
null         24    9         2       5
bus          13   20         4       3
paranoid      1    2        31       6
stalin       13    4         4      19
```

Accuracy 0.59

## Mean scores by true rule

```
true             bus   null  paranoid  stalin
who_margin     0.058  0.014     0.004   1.814
who_margin_se  0.041  0.019     0.006   0.173
who_tor       -0.007 -0.003     0.062   0.011
who_null      -0.147 -0.002     0.057   0.489
who_bus       -0.202 -0.323    -0.122  -0.012
who_stalin     0.007 -0.015     0.056   2.663
auc_tor        0.498  0.514     0.543   0.524
auc_null       0.463  0.526     0.544   0.662
auc_bus        0.580  0.506     0.538   0.673
auc_stalin     0.546  0.513     0.542   0.853
auc_full       0.608  0.519     0.536   0.835
when_tor      -0.118 -0.059     0.115  -0.038
when_null     -0.003  0.002    -0.025   0.025
when_bus      -0.034 -0.059    -0.214  -0.525
when_stalin   -0.079 -0.025     0.025   0.037
```
