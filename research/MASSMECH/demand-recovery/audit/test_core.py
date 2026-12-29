"""Known solutions for the paired comparison auditor. No pilot scores are used."""
import numpy as np
from pair_core import summary

v=np.tile(np.arange(64)%2,(14,1))
assert summary(v)[0]==896 and summary(v)[1]==.5
assert np.isclose(summary(v)[2],.5/np.sqrt(14*63))
assert summary(v-v)==(896,0,0)
assert np.isclose(summary(v-(1-v))[2],2*summary(v)[2])
assert summary(np.vstack([np.ones((7,64)),np.zeros((7,64))]))==(896,.5,0.)
print('Matched analytical checks for equal stratum weights and paired Monte Carlo errors.')
