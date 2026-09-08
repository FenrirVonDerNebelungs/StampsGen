import os
from re import M
import shutil
import math
import ParseIO
import HexEyeOp
import StampsPy
import g_stamp

#master key has format
# 0 total number of img files in directory
# 1 start number for img files in directory
# 2 end number for img files in directory (inclusive)
# 3 number of files per nnet

class WriteStamps:

    def __init__(self,
                 scale_r,
                 radius_mul=2.0,
                 numAngDiv=36.0,#this is for background
                 numCircleRadii=7,
                 minCircleRadius_inUnitDim=2.0,
                 openingAngle=math.pi/6.0,
                 maxFinalOpeningAng=3.1,
                 numFinalAngSeries=6,
                 smudge_offset_inUnitDim=0.5,
                 numBakSmudges=3,
                 baseDir="Dat/L0"
                 ):
        self.scale_r=scale_r
        self.radius_mul=radius_mul
        self.numAngDiv=numAngDiv
        self.numCircleRadii=numCircleRadii
        self.minCircleRadius_inUnitDim = minCircleRadius_inUnitDim
        self.openingAngle=openingAngle
        self.maxFinalOpeningAng=maxFinalOpeningAng
        self.numFinalAngSeries = numFinalAngSeries
        self.smudge_offset_inUnitDim = smudge_offset_inUnitDim
        self.numBakSmudges=numBakSmudges
        self.baseDir=baseDir
        self.imgDim = self.getStampDim(scale_r)
        self.running_stampN=0
        
        self.N_Ang = math.floor(self.numAngDiv)
        self.N_sig_stamps=0 #this will be updated later

 
    def getStampDim(self, scale_r):
        #NNet that runs on the stamp will be fixed to a hex eye centered in the middle of the stamp
        #since luna extends beyond the level 3 the hex eye is actually 4 levels
        eye_size = HexEyeOp.sizeOfHexEye(scale_r,4)
        #pad by 1 r for good measure
        eye_size+=scale_r
        return eye_size
    
    def clearDirs(self):
        bakDirPath = self.baseDir + "/"+g_stamp.BakDir
        if os.path.exists(bakDirPath):
            shutil.rmtree(bakDirPath)
            print("removing: ", bakDirPath)
        sigDirPath = self.baseDir + "/" + g_stamp.SigDir
        if os.path.exists(sigDirPath):
            shutil.rmtree(sigDirPath)
            print("removing: ", sigDirPath)
        masterDirPath =self.baseDir+"/"+g_stamp.masterFile+g_stamp.keySuffix
        if(os.path.isfile(masterDirPath)):
            os.remove(masterDirPath)

    def writeStamps(self, outDir, numAngDiv, fullStampAngRot, smudge_angle_frac, numSmudges):
        Keys=[]
        stampGenerator = StampsPy.StampsGen(self.running_stampN,
                                            self.imgDim,
                                            self.scale_r, 
                                            numSmudges,
                                            self.radius_mul,
                                            numAngDiv,
                                            fullStampAngRot,
                                            self.numCircleRadii,
                                            self.minCircleRadius_inUnitDim, 
                                            self.openingAngle, 
                                            self.maxFinalOpeningAng, 
                                            self.numFinalAngSeries,
                                            self.smudge_offset_inUnitDim,
                                            smudge_angle_frac)
        imgArr = stampGenerator.genStampImages(Keys)
        #imgArr = stampGenerator.stampRoundedCornerImgs(Keys)
        
        num_stamps = len(imgArr);
        print("<",end="")
        for i_f in range(num_stamps):
            s_Key = Keys[i_f]
            key_id = s_Key[0]
            outFilePath = outDir+"/"+g_stamp.imgFile + ParseIO.numberToString(key_id) + g_stamp.imgFileSuffix
            imgArr[i_f].save(outFilePath)
            if i_f%10==0:
                print("*",end="")
        print(">",end="")
        keysOutPath=outDir+"/"+g_stamp.keyFile+g_stamp.keySuffix
        ParseIO.writeLineS(keysOutPath,Keys)
        self.running_stampN += num_stamps
        return num_stamps

    def writeSigStamps(self, outDir, numAngDiv, fullStampAngRot, smudge_angle_frac, numSmudges):
        stampGenerator = StampsPy.StampsGen(self.running_stampN,
                                            self.imgDim,
                                            self.scale_r, 
                                            numSmudges,
                                            self.radius_mul,
                                            numAngDiv,
                                            fullStampAngRot,
                                            self.numCircleRadii,
                                            self.minCircleRadius_inUnitDim, 
                                            self.openingAngle, 
                                            self.maxFinalOpeningAng, 
                                            self.numFinalAngSeries,
                                            self.smudge_offset_inUnitDim,
                                            smudge_angle_frac)
        preKeys=[]
        pre_Num = stampGenerator.stampRoundedCornerKeys(preKeys)
        self.N_sig_stamps=pre_Num
        sigOutDir=outDir+"/"+g_stamp.StampDirPrefix
        start_stampN=self.running_stampN
        for stamp_block_i in range(pre_Num):
            masterKey=[0.0]*g_stamp.s_master_key_len
            Keys=[]
            base_key=preKeys[stamp_block_i]
            imgArr=stampGenerator.stampSmudgedImgsForKey(base_key,Keys,stamp_block_i)
            num_stamps=len(imgArr)
            stampOutDir=sigOutDir+ParseIO.numberToString(stamp_block_i)
            os.mkdir(stampOutDir)
            stampOutDir+="/"
            for i_f in range(num_stamps):
                s_Key=Keys[i_f]
                key_id=s_Key[0]
                outFilePath=stampOutDir + g_stamp.imgFile + ParseIO.numberToString(key_id)+g_stamp.imgFileSuffix
                imgArr[i_f].save(outFilePath)
                if i_f%10==0:
                    print("*",end="")
            print( "|", end="")
            keysOutPath=stampOutDir + g_stamp.keyFile + g_stamp.keySuffix
            ParseIO.writeLineS(keysOutPath,Keys)
            masterKey[1]=self.running_stampN
            self.running_stampN+=num_stamps
            masterKey[0]=num_stamps
            masterKey[2]=self.running_stampN-1
            masterKey[3]=numSmudges
            masterOutPath=stampOutDir+g_stamp.masterFile + g_stamp.keySuffix
            ParseIO.writeLine(masterOutPath,masterKey)
        return self.running_stampN-start_stampN

        num_stamps = len(imgArr);
        print("<",end="")
        for i_f in range(num_stamps):
            s_Key = Keys[i_f]
            key_id = s_Key[0]
            outFilePath = outDir+"/"+g_stamp.imgFile + ParseIO.numberToString(key_id) + g_stamp.imgFileSuffix
            imgArr[i_f].save(outFilePath)
            if i_f%10==0:
                print("*",end="")
        print(">",end="")
        keysOutPath=outDir+"/"+g_stamp.keyFile+g_stamp.keySuffix
        ParseIO.writeLineS(keysOutPath,Keys)
        self.running_stampN += num_stamps
        return num_stamps

    def test(self):
        stampGenerator = StampsPy.StampsGen(self.running_stampN,
                                            self.imgDim,
                                            self.scale_r, 
                                            1,
                                            self.radius_mul,
                                            10,
                                            math.pi,
                                            self.numCircleRadii,
                                            self.minCircleRadius_inUnitDim, 
                                            self.openingAngle, 
                                            self.maxFinalOpeningAng, 
                                            self.numFinalAngSeries)
        stampGenerator.test()
        return 1


    def writeBak(self):
        masterKey=[0.0]*g_stamp.s_master_key_len
        outDir=self.baseDir+"/"+g_stamp.BakDir
        os.mkdir(outDir)
        smudge_angle_frac=1.0/72.0
        self.writeStamps(outDir, self.numAngDiv, 2.0*math.pi,smudge_angle_frac, self.numBakSmudges)
        masterKey[0]=self.running_stampN
        masterKey[1]=0
        masterKey[2]=self.running_stampN-1
        masterOutPath=outDir+"/"+g_stamp.masterFile + g_stamp.keySuffix
        ParseIO.writeLine(masterOutPath,masterKey)
    
    #run writeSig after running writeBak
    def writeSig(self):
        masterKey=[0.0]*g_stamp.s_master_key_len
        outDir=self.baseDir+"/"+g_stamp.SigDir
        os.mkdir(outDir)
        numBak = self.running_stampN
        #numBak will be equal to num smudges
        sig_smudge_ang = 1.0/360.0 #half degree smudge
        numAngDiv=1
        masterKey[1]=self.running_stampN
        num_stamps = self.writeSigStamps(outDir,numAngDiv,sig_smudge_ang, sig_smudge_ang, numBak)#since numAngDiv is set to 1 the openingAngle shouldn't matter
        masterKey[0]=num_stamps
        masterKey[2]=self.running_stampN-1
        masterKey[3]=numBak
        masterOutPath=outDir+"/"+g_stamp.masterFile + g_stamp.keySuffix
        ParseIO.writeLine(masterOutPath,masterKey)
        
    def run(self):
        #self.test()
        self.clearDirs()
        self.writeBak()#this must be run first
        self.writeSig()
        outDir=self.baseDir+"/"+g_stamp.masterFile+g_stamp.keySuffix
        masterKey=[0.0]*g_stamp.s_master_key_len
        masterKey[0]=self.scale_r
        masterKey[1]=round(self.imgDim)
        masterKey[2]=2*masterKey[1]
        masterKey[3]=self.N_sig_stamps
        masterKey[4]=3.0 #color mode
        ParseIO.writeLine(outDir,masterKey)
        