import math
import RoachMath as romath

def sizeOfHexEye(scale_r, eyeLevel):
    R=scale_r*2**eyeLevel
    side_extent = romath.powerXseries(0.5,eyeLevel)
    mini_side = 0.5**eyeLevel
    side_extent*= R * math.sqrt(3.0)/2.0
    mini_side*=R*0.5
    return math.sqrt(side_extent**2 + mini_side**2)
