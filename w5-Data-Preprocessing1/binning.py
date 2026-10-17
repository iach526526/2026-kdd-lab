#%% 2D
import numpy as np
#%% 3D
x=[3,5,7,6,8,1]
y=[6,12,14,13,15,6]
cov = np.cov(x,y)
# return Covariance Matrix 同時回傳單變數變異數，指定 [0][1] 才是共變
std_x = np.sqrt(cov[0, 0])
std_y = np.sqrt(cov[1, 1])

r = cov[0, 1] / (std_x * std_y)
print(r)
#%% 4D
origin_data = [29,12, 17, 6, 3, 21, 22, 42, 29]
origin_data.sort()
origin_data
