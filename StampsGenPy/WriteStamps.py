import os
import shutil
import math

import g_stamp
import GenStampImgs
import ParseIO

class WriteStamps:
    def __init__(self,
                 scale_r,
                 imgHalfDim=256, #needs to be calculated by RoachNet code
                 radius_mul=2.0,
                 numCircleRadii=8,
                 minCircleRadius_inUnitDim=2.0,
                 minOpeningAngle_largeRadius=math.pi/6.0,
                 maxOpeningAngle=3.1,
                 numAngleSeries=6,
                 baseDir="Dat/"
                 ):
        self.scale_r=scale_r
        self.imgHalfDim = int(imgHalfDim)
        self.imgDim=2*imgHalfDim+1
        self.radius_mul=radius_mul
        self.numCircleRadii=numCircleRadii
        self.minCircleRadius_inUnitDim = minCircleRadius_inUnitDim
        self.minOpeningAngle_largeRadius =minOpeningAngle_largeRadius
        self.maxOpeningAngle=maxOpeningAngle
        self.numAngleSeries = numAngleSeries
        self.baseDir=baseDir

        self.running_stampN=0


    def clearDirs(self):
        sigDirPath = self.baseDir + "/" + g_stamp.SigDir
        if os.path.exists(sigDirPath):
            shutil.rmtree(sigDirPath)
            print("removing: ", sigDirPath)
        masterDirPath =self.baseDir+"/"+g_stamp.masterFile+g_stamp.keySuffix
        if(os.path.isfile(masterDirPath)):
            os.remove(masterDirPath)

    def writeStamps(self, outDir):
        keys=[]
        stampGenerator = GenStampImgs.GenStampImgs(
            self.running_stampN,
            self.imgHalfDim,
            self.scale_r,
            self.radius_mul,
            self.numCircleRadii,
            self.minCircleRadius_inUnitDim,
            self.minOpeningAngle_largeRadius,
            self.maxOpeningAngle,
            self.numAngleSeries
            )
        imgArr = stampGenerator.genStampImages(keys)
        num_stamps = len(imgArr)
        print("<",end="")
        for i_f in range(num_stamps):
            s_key = keys[i_f]
            key_id = s_key[0]
            outFilePath = outDir+"/"+g_stamp.imgFile + ParseIO.numberToString(key_id) + g_stamp.imgFileSuffix
            imgArr[i_f].save(outFilePath)
            if i_f%10==0:
                print("*", end="")
        print(">", end="")
        keysOutPath = outDir+"/"+g_stamp.keyFile + g_stamp.keySuffix
        ParseIO.writeLineS(keysOutPath, keys)
        self.running_stampN += num_stamps
        return num_stamps

    def genDirsNWrite(self): #writeBak
        masterKey = [0.0]*g_stamp.s_master_key_len  
        outDir = self.baseDir + "/" + g_stamp.SigDir
        os.mkdir(outDir)
        num_stamps = self.writeStamps(outDir)
        masterKey[0]=self.running_stampN
        masterKey[1]=num_stamps
        masterKey[2] = self.running_stampN-1
        masterKey[3]=0.0
        masterOutPath = outDir+"/"+g_stamp.masterFile + g_stamp.keySuffix
        ParseIO.writeLine(masterOutPath, masterKey)

    def run(self):
        self.clearDirs()
        self.genDirsNWrite()
        outDir = self.baseDir + "/" + g_stamp.masterFile + g_stamp.keySuffix
        masterKey=[0.0]*g_stamp.s_master_key_len
        masterKey[0]=self.scale_r
        masterKey[1] = round(self.imgHalfDim)
        masterKey[2] = self.imgDim
        masterKey[3] = self.running_stampN
        masterKey[4] = 3.0
        ParseIO.writeLine(outDir,masterKey)

