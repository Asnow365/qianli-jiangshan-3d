"""Cameras [target E, elevation, S, distance, yaw, depression in degrees, focal scale]."""
from scipy.interpolate import PchipInterpolator
import numpy as np
route=np.array([
[0,-500,18,23000,15800,40,19],
[.16,-6600,130,9500,13700,54,11],
[.30,-14040,1080,990,9100,62,12],
[.45,-10800,1020,-4100,6480,78,14],
[.58,-7940,870,-8110,7540,115,13],
[.72,2180,74,-8840,13800,144,15],
[.86,7940,37,-21600,13200,186,23],
[1,-2100,35,-24200,18400,236,23]])
interp=PchipInterpolator(route[:,0],route[:,1:])
def cruise(t):return interp(t).tolist()+[1.55]
