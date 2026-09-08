import g_stamp
import math
import RoachMath as romath
from PIL import Image, ImageDraw, ImageOps
from StampsGenC import StampNoRot, floatCode

#effectively constants
m_stamp_max_ang_rad=3.1
STAMPSPY_IMG_COLORMODE=3

####
### stampKey
#   0 ID   stamp number which matches the number of the image file
#   1 y    target value for the stamp in the nnet
#   2 ang  angle which the stamp is perp to pointing left, positive x
#   3 offset_x  shift of stamps center, middle of arc circle, in x direction
#   4 offset_y  shift of stamps center,............         , in y direction 
#   5 R         radius of rounded corner
#   6 opening_ang  opening angle for rounded corner
#   7 inverse flag  0=normal 1=inverse

class StampsGen:
    def __init__(self,
                 start_stampN,
                 imgDim,#imgDim which is half the full size of the stamp image
                 scale_r,
                 numSmudges=3, #number of smudges generated per base stamp
                 radius_mul=2.0, #factor by which the radius increases per stamp
                 numAngDiv=36.0,
                 fullStampAngRot=math.pi*2.0,
                 numCircleRadii=7, #how many circle sizes
                 minCircleRadius_inUnitDim=2.0, #smalles circle radius stamped, in dim of scale_r
                 openingAngle=math.pi/6.0, #opening angle used for the larger arcs
                 maxFinalOpeningAng=3.1,#this is the biggest opening angle allowed, corresponds to almost straight back from circle
                 numFinalAngSeries=6,#at smallest radii angles are reduced to almost straight back, declining from original size
                 #factors used for smudge stamps, stamps that are randomly generated around the original stamp
                 smudge_offset_inUnitDim=0.5, #roughly how far off the stamps will move during the smudge in dim of scale_r, sets the 1 sigma range
                 smudge_angle_frac=1.0/72.0, #range * total 2pi that stamps will rotate, sets 1 sigma range
                 smudge_rad_diff_frac=0.5, #circle radius will be smudged up to next radius size where 1 sigma for this smudge will be at frac* delta_rad
                 gauss_width_in_sigma=3.0, #size of the part of the gaussian used to compute the smudges, smudges will not be bigger than this width
                 min_allowed_CircleRadius_inPix=2 #stops radius smudge from going too small
                 ):
        imgDim=round(imgDim)
        #count of number of stamps filled so far
        self.stampN=start_stampN

        self.r=scale_r
        self.imgDim = imgDim
        self.imgSide=int(2*imgDim)
        self.stampImgCenter=[imgDim, imgDim]
        
        if(radius_mul<=0.0):
            print("radius mul needs to be > 0")
            return
        self.radius_mul=radius_mul
        self.numAngDiv=numAngDiv
        self.fullStampAngRot=fullStampAngRot
        self.numCircleRadii=int(numCircleRadii)
        self.minCircleRadius=minCircleRadius_inUnitDim*scale_r
        self.inversion_flag=False
        if(self.minCircleRadius<0.0):
            self.minCircleRadius=abs(self.minCircleRadius)
            self.inversion_flag=True
        self.openingAngle=openingAngle
        self.maxFinalOpeningAng=maxFinalOpeningAng
        self.numFinalAngSeries=numFinalAngSeries
        
        if(self.numAngDiv<=0.0):
            return
        self.DAng=self.fullStampAngRot/self.numAngDiv
        self.N_Ang = math.floor(self.numAngDiv)
        
    
        #gaussian smudge
        self.smudge_offset_sigma = smudge_offset_inUnitDim*scale_r
        self.smudge_ang_sigma = 2*math.pi*smudge_angle_frac
        self.smudge_rad_diff_mul=smudge_rad_diff_frac
        self.gauss_width_in_sigma = gauss_width_in_sigma
        self.min_CircleRadius_inPix=min_allowed_CircleRadius_inPix
        self.numSmudges = numSmudges
        
    def getStampN(self):
        return self.stampN

    def convFloatToRawBytes(self, f32val, fdata_buffer):
        l64=floatCode(f32val)
        ival = l64 #& 0xffffffff
        bit_mask = 0xff
        for i in range(3,-1,-1):
            maskedbyte = ival & bit_mask
            fdata_buffer[i]=maskedbyte
            ival = ival >> 8
        #print("Fast bytechain: ", fdata_buffer.hex())
        return True
    
    # ** used to activate the C++ code that actually draws the stamp image
    def fillStampHeader(self, imgDim, circle_radius, opening_angle, angle, x_offset, y_offset, data_buffer):
        iDim = int(math.floor(imgDim))
        imgDim_hi = 0xFF00 & iDim
        imgDim_hi = imgDim_hi>>8
        imgDim_hi = imgDim_hi & 0xFF;
        imgDim_lo = 0x00FF & iDim
        data_buffer[0]=imgDim_hi
        data_buffer[1]=imgDim_lo
        circle_radius_bytes=bytearray(4)
        opening_angle_bytes=bytearray(4)
        angle_bytes = bytearray(4)
        x_bytes = bytearray(4)
        y_bytes = bytearray(4)
        self.convFloatToRawBytes(circle_radius,circle_radius_bytes)
        self.convFloatToRawBytes(opening_angle, opening_angle_bytes)
        self.convFloatToRawBytes(angle, angle_bytes)
        self.convFloatToRawBytes(x_offset, x_bytes)
        self.convFloatToRawBytes(y_offset, y_bytes)
        for i_byte in range(4):
            data_buffer[i_byte+2]=circle_radius_bytes[i_byte]
            data_buffer[i_byte+6]=opening_angle_bytes[i_byte]
            data_buffer[i_byte+10]=angle_bytes[i_byte]
            data_buffer[i_byte+14]=x_bytes[i_byte]
            data_buffer[i_byte+18]=y_bytes[i_byte]
        return True

    def test(self):
        center = [0.0, 0.0]
        ang=0.0
        circle_rad=14.0
        opening_ang = math.pi/1.1 # 0.53
        img_data_buffer_size = self.imgSide*self.imgSide*STAMPSPY_IMG_COLORMODE
        img_data_buffer = bytearray(img_data_buffer_size)
        self.fillStampHeader(self.imgDim, circle_rad,opening_ang,ang,center[0],center[1],img_data_buffer)
        len_buff_filled=StampNoRot(img_data_buffer)
        stamp_img = Image.frombytes("RGB", (self.imgSide,self.imgSide), img_data_buffer)
        stamp_img.show()
        return len_buff_filled

    # ** Creates the stamp image putting it in the img_data_buffer
    def stampImg(self, 
                 img_data_buffer, #buffer that will be modified to contain RGB image data
                 Key, #key object also modified
                 center,
                 ang,
                 circle_rad,
                 opening_ang,
                 y=0.0 #target value for the nnet 0 is bak, 1 is signal
                 ):
        #prepare to use the C++ to draw the stamp
        self.fillStampHeader(self.imgDim,circle_rad, opening_ang, ang, center[0], center[1], img_data_buffer) #data_buffer will be used to send the header then overwritten
        len_buff_filled = StampNoRot(img_data_buffer) #draw the stamp with c++
        Key[0]=self.stampN
        Key[1] =y
        Key[2]=ang
        Key[3]=center[0]
        Key[4]=center[1]
        Key[5]=circle_rad
        Key[6]=opening_ang
        Key[7]=0
        if(len_buff_filled>=1):
            self.stampN+=1
        return len_buff_filled
    
    def stampKey(self,
                 Keys,
                 center,
                 ang,
                 circle_rad,
                 opening_ang,
                 y=0.0
                 ):
        Key=[0.0]*g_stamp.s_key_len
        Key[0]=0
        Key[1] =y
        Key[2]=ang
        Key[3]=center[0]
        Key[4]=center[1]
        Key[5]=circle_rad
        Key[6]=opening_ang
        Key[7]=0
        Keys.append(Key)


    def stampSmudgeImages(self,
                          image_array,#images to be retuned
                          Keys,#array of keys
                          center,
                          ang,
                          circle_rad,
                          opening_ang,
                          numSmudges,
                          rand_seed_0,
                          rand_seed_1
                          ):
        len_buff_filled=-1
        img_data_buffer_size = self.imgSide*self.imgSide*STAMPSPY_IMG_COLORMODE
        img_data_buffer = bytearray(img_data_buffer_size)

        if(self.inversion_flag):
            circle_rad = -1.0 * circle_rad #negative radius tells the stamp code to generate an inverted image

        rand_seed = int(self.stampN + rand_seed_0)
        gausInt = romath.gaussianInt(self.smudge_offset_sigma, 0.0, self.gauss_width_in_sigma)
        gausInt_ang = romath.gaussianInt(self.smudge_ang_sigma, 0.0, self.gauss_width_in_sigma)
        hi_circle_rad = self.radius_mul*circle_rad
        lo_circle_rad = circle_rad/self.radius_mul
        delta_hi_rad = hi_circle_rad-circle_rad
        delta_lo_rad = circle_rad-lo_circle_rad
        delta_hi_rad*=self.smudge_rad_diff_mul
        delta_lo_rad*=self.smudge_rad_diff_mul
        gausInt_Rad = romath.A_gaussianInt(delta_hi_rad,delta_lo_rad,0.0,self.gauss_width_in_sigma)
        for i_smudge in range(numSmudges):
            rand_offset = gausInt.rand2D([0.0,0.0],rand_seed*i_smudge)
            rand_offset[0]+=center[0]
            rand_offset[1]+=center[1]
            rand_ang_offset = gausInt_ang.randPt(rand_seed*i_smudge+rand_seed_1)
            rand_ang = romath.angTo2Pi(rand_ang_offset+ang)
            rand_circle_rad_offset=gausInt_Rad.randPt(rand_seed*i_smudge+rand_seed_1)
            rand_circle_rad = circle_rad+rand_circle_rad_offset
            if rand_circle_rad<self.min_CircleRadius_inPix:
                rand_circle_rad=circle_rad
            s_Key=[0.0]*g_stamp.s_key_len
            len_buff_filled=self.stampImg(img_data_buffer,s_Key,rand_offset,rand_ang,rand_circle_rad,opening_ang)
            if(len_buff_filled<1):
                return len_buff_filled
            stamp_img = Image.frombytes("RGB", (self.imgSide,self.imgSide), img_data_buffer)
            image_array.append(stamp_img)
            Keys.append(s_Key)
        return len_buff_filled
    
    def addStampImage(self, imgArr, Keys, circleRadius, opening_ang):
        center=[0.0, 0.0]
        ang = 0.0

        len_buff_filled=-1
        img_data_buffer_size = self.imgSide*self.imgSide*STAMPSPY_IMG_COLORMODE
        img_data_buffer = bytearray(img_data_buffer_size)

        s_Key=[0.0]*g_stamp.s_key_len

        len_buff_filled = self.stampImg(img_data_buffer, s_Key, center, ang, circleRadius, opening_ang)
        if(len_buff_filled<1):
            return len_buff_filled
        stamp_img = Image.frombytes("RGB", (self.imgSide, self.imgSide), img_data_buffer);
        imgArr.append(stamp_img)
        Keys.append(s_Key)
        return len_buff_filled

    # **
    def genStampImages(self, Keys):
        center=[0.0, 0.0]
        cur_ang=0.0
        imgArr=[]
        for i_ang in range(self.N_Ang):  
            cur_circleRadius=self.minCircleRadius
            for i_rad in range(self.numCircleRadii):
                self.addStampImage(imgArr, Keys, cur_circleRadius, cur_ang)
                if cur_circleRadius<=self.stampImgCenter[0] and self.numFinalAngSeries>=1:
                   dAng=(self.maxFinalOpeningAng - self.openingAngle)/self.numFinalAngSeries
                   for op_i in range(self.numFinalAngSeries):
                       i=self.numFinalAngSeries-1-op_i
                       opening_ang=self.maxFinalOpeningAng - i*dAng
                       self.addStampImage(imgArr, Keys, cur_circleRadius, opening_ang)
                cur_circleRadius*=self.radius_mul
            self.addStampImage(imgArr, Keys, cur_circleRadius, 0.0)
            cur_ang+=self.DAng
        return imgArr

    def stampRoundedCornerImgs(self, Keys):
        center=[0.0, 0.0]
        cur_ang=0.0
        imgArr=[]
        for i_ang in range(self.N_Ang):  
            cur_circleRadius=self.minCircleRadius
            for i_rad in range(self.numCircleRadii):
                self.stampSmudgeImages(imgArr, Keys, center, cur_ang,cur_circleRadius,self.openingAngle,self.numSmudges,romath.rand_seed_0, romath.rand_seed_1)
                if cur_circleRadius<=self.stampImgCenter[0] and self.numFinalAngSeries>=1:
                   dAng=(self.maxFinalOpeningAng - self.openingAngle)/self.numFinalAngSeries
                   for op_i in range(self.numFinalAngSeries):
                       i=self.numFinalAngSeries-1-op_i
                       opening_ang=self.maxFinalOpeningAng - i*dAng
                       self.stampSmudgeImages(imgArr,Keys,center,cur_ang,cur_circleRadius,opening_ang,self.numSmudges,romath.rand_seed_0, romath.rand_seed_1)
                cur_circleRadius*=self.radius_mul
            self.stampSmudgeImages(imgArr, Keys, center, cur_ang, cur_circleRadius, 0.0,self.numSmudges, romath.rand_seed_0, romath.rand_seed_1)#0.0 opening angle is half stamp, radius no longer matters  
            cur_ang+=self.DAng
        return imgArr
    
    def stampSmudgedImgsForKey(self, baseKey, Keys, rand_seed_mult):
        cur_ang=baseKey[2]
        center=[baseKey[3], baseKey[4]]
        circleRadius=baseKey[5]
        opening_ang=baseKey[6]
        imgArr=[]
        rand_seed_0=rand_seed_mult*romath.rand_seed_2
        rand_seed_1 = rand_seed_mult*romath.rand_seed_3
        self.stampSmudgeImages(imgArr,Keys, center,cur_ang,circleRadius,opening_ang,self.numSmudges,rand_seed_0, rand_seed_1)
        return imgArr
       

    def stampRoundedCornerKeys(self, Keys):
        center=[0.0, 0.0]
        cur_ang=0.0
        for i_ang in range(self.N_Ang):  
            cur_circleRadius=self.minCircleRadius
            for i_rad in range(self.numCircleRadii):
                self.stampKey(Keys,center,cur_ang,cur_circleRadius,self.openingAngle)
                if cur_circleRadius<=self.stampImgCenter[0] and self.numFinalAngSeries>=1:
                   dAng=(self.maxFinalOpeningAng - self.openingAngle)/self.numFinalAngSeries
                   for op_i in range(self.numFinalAngSeries):
                       i=self.numFinalAngSeries-1-op_i
                       opening_ang=self.maxFinalOpeningAng - i*dAng
                       self.stampKey(Keys,center,cur_ang,cur_circleRadius,opening_ang)
                cur_circleRadius*=self.radius_mul
            self.stampKey(Keys,center,cur_ang,cur_circleRadius,0.0)
            cur_ang+=self.DAng
        return len(Keys)
