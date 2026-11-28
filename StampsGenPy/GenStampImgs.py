
#was stampsPy
import g_stamp
import math
from StampsGenC import genStamp, floatCode
from PIL import Image, ImageDraw, ImageOps

STAMPSPY_IMG_COLORMODE=3

class GenStampImgs:  #originally class StampGen in file StampsPy
    def __init__(self,
                 start_stampN,
                 imgHalfDim,
                 scale_r,
                 radius_mul=2.0,
                 numCircleRadii=7, #how many circle sizes
                 minCircleRadius_inUnitDim=2.0,
                 minOpeningAngle_largeRadius=math.pi/6.0,
                 maxOpeningAngle=3.1,
                 numAngleSeries=6
                 ):
        _imgHalfDim=round(imgHalfDim)
        self.stampN = start_stampN

        self.r = scale_r
        self.imgHalfDim = _imgHalfDim 
        self.imgDim = int(2*_imgHalfDim) + 1
        self.stampImageCenter = [_imgHalfDim, _imgHalfDim]

        if(radius_mul<=0.0):
            print("radus mul needs to be > 0")
            return
        self.radius_mul = radius_mul
        self.numCircleRadii = int(numCircleRadii)
        self.minCircleRadius = minCircleRadius_inUnitDim*scale_r
        self.inversion_flag = False
        if(self.minCircleRadius<0.0):
            self.minCircleRadius = abs(self.minCircleRadius)
            self.inversion_flag=True
        self.minOpeningAngle_largeRadius = minOpeningAngle_largeRadius
        self.maxOpeningAngle = maxOpeningAngle
        self.numAngSeries = numAngleSeries

    def getStampN(self):
        return self.stampN

    def convFloatToRawBytes(self, f32val, fdata_buffer):
        l64 = floatCode(f32val)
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
        self.fillStampHeader(self.imgDim, circle_rad, opening_ang, ang, center[0], center[1], img_data_buffer) #data_buffer will be used to send the header then overwritten
        len_buff_filled = genStamp(img_data_buffer) #draw the stamp with c++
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

    def addStampImage(self, imgArr, Keys, circleRadius, opening_ang):
        center=[0.0, 0.0]
        ang = 0.0

        len_buff_filled=-1
        img_data_buffer_size = self.imgDim*self.imgDim*STAMPSPY_IMG_COLORMODE
        img_data_buffer = bytearray(img_data_buffer_size)

        s_Key=[0.0]*g_stamp.s_key_len

        len_buff_filled = self.stampImg(img_data_buffer, s_Key, center, ang, circleRadius, opening_ang)
        if(len_buff_filled<1):
            return len_buff_filled
        stamp_img = Image.frombytes("RGB", (self.imgDim, self.imgDim), img_data_buffer);
        imgArr.append(stamp_img)
        Keys.append(s_Key)
        return len_buff_filled

    def genStampImages(self, Keys):
        center=[0.0, 0.0]
        cur_ang=0.0
        imgArr=[]
        cur_circleRadius=self.minCircleRadius
        imgRadiusSeqDim = (self.imgHalfDim/2)*0.66
        for i_rad in range(self.numCircleRadii):
            self.addStampImage(imgArr, Keys, cur_circleRadius, cur_ang)
            if cur_circleRadius<=imgRadiusSeqDim and self.numAngSeries>=1:
                dAng=(self.maxOpeningAngle - self.minOpeningAngle_largeRadius)/self.numAngSeries
                for op_i in range(self.numAngSeries):
                    i=self.numAngSeries-1-op_i
                    opening_ang=self.maxOpeningAngle - i*dAng
                    self.addStampImage(imgArr, Keys, cur_circleRadius, opening_ang)
            cur_circleRadius*=self.radius_mul
        self.addStampImage(imgArr, Keys, cur_circleRadius, 0.0)
        return imgArr