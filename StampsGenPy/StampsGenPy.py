#import numpy
#import struct
#from StampsGenC import StampNoRot, floatCode

import WriteStamps
#import io

if __name__ == "__main__":
    scale_r=7.0
    stampsGenerator = WriteStamps.WriteStamps(scale_r)
    stampsGenerator.run()
    