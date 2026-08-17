#pragma once
#ifndef STAMPPYWRAPPER_H
#define STAMPPYWRAPPER_H

#ifndef STAMP_H
#include "Stamp.h"
#endif
#ifndef PYTRANSBASE_H
#include "PyTransBase.h"
#endif

const long STAMPPYWRAPPER_min_dat_len = 20;/* 2 for imgDim, 32 bits = 4 chars for radius, another 4 chars for angle, 4 chars for rot angle, 8 chars for offsets, 2 extra for at least some data*/
class StampPyWrapper : public Base{
public:
	StampPyWrapper();
	~StampPyWrapper();
	unsigned char run(long& datLen, char data[]);/*data initally contains the img dim in the 1st 2 chars, 
	                                              the hi char is the 1st and the low char is the 2nd
												  image can be up to 65535 in half width
												  the radius is loaded into the next 8 chars
												  and the angle into the following 8 chars
												  radius and angle are coverted directly by bit_cast direct memory override into 32 bit floats the windows standard IEE 754
												  
												  run fills the data beginning with index 0 with the RGB image char array
												  the image full width(height) should be 2*the imgDim for a square image
												  the length of the data filled is returned in datLen
												  
												  -1 is returned for an error*/
private:
	Img* m_stamp_img;
	Stamp* m_stampGen;


	unsigned char init(float imgDim, long maxDatLen);
	void release();

	float HiLo_to_float(char hiChar, char loChar);
	float ch4ToFloat(int array_start_i, char data[]);

};
#endif
