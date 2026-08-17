#pragma once
#ifndef PYTRANSBASE_H
#define PYTRANSBASE_H

#ifndef MATH_H
#include "Math.h"
#endif

namespace n_PyTrans {
	/*These are the IDs for each object type used to identify the object transmitted, the int32_t is sent at the start of the char string
	to read this these codes will have to be replicated in the python code*/
	const int32_t hex_code = 0x01;
	const int32_t hexplate_code = 0x02;
	const int32_t hexeye_code = 0x03;
	const int obj_header_len = 8;

	/* conversion functions used so that int and float data can be packed into a char array which is then either sent or
	   recieved by python, it is assumed that 'float' is a 32 bit float that follows the IEEE 754 standard, this is supposed to be the default standard for windows*/
	void charTochar4(int char_loc, const char chs[], char ch4[]);/*starts at char_loc and takes 4 values from chs and puts them in ch4 which should have a length of 4*/
	void char4Tochar(const char ch4[], int char_loc, char chs[]);/*takes the 4 values from ch4 and inserts them at char_loc into chs*/
	int32_t Fti(float F);/*direct bit cast to an int32_t, used for transmission, the code at the other end should directly reverse the cast to put it back into a 32bit IEEE 754 float*/
	float Itf(int32_t I);/*direct bit cast from int32_t to a float*/
	bool Itc(const int32_t I, char ch[]);/*puts the int32_t into the char array chars by default should be 8 bits, or 1 byte apiece, array must be 4 chars long */
	bool Cti(const char ch[], int32_t& I);/*puts the char array into the int32, array must be 4 chars long*/
	int sizeIFromChar(int len_char);
	int sizeCharFromI(int len_I);
	float FloatFromChar4(const char ch[]);/*takes 4 chars and returns a 32 bit float (windows default)*/
	bool streamItoC(int len, const int32_t Is[], char chs[], int char_offset=0);/*the ch array must have 4 times the length of the int array*/
	bool streamCtoI(int len, const char chs[], int32_t Is[], int char_offset=0);/* the len is the len of the ch array INCLUDING the offset */
}
#endif