import numpy as np
from scipy.stats import chi2

O = np.array([
    [40,60,68],
    [70,90,88],
    [57,63,64]
])

E = np.array([
    [40.76,59.64,61.6],
    [69.03,88.04,90.93],
    [51.21,65.32,67.47]
])

chi_square = np.sum((O - E)**2 / E)
p_value = chi2.sf(chi_square, df=4)

print("Chi-square =", chi_square)
print("p-value =", p_value)
