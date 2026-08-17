#include "PyTransBase.h"
#include <bit>

using namespace std;

void n_PyTrans::charTochar4(int char_loc, const char chs[], char ch4[]) {
	int chs_i = char_loc;
	for (int i = 0; i < 4; i++) {
		ch4[i] = chs[chs_i];
		chs_i++;
	}
}
void n_PyTrans::char4Tochar(const char ch4[], int char_loc, char chs[]) {
	int chs_i = char_loc;
	for (int i = 0; i < 4; i++) {
		chs[chs_i] = ch4[i];
		chs_i++;
	}
}
int32_t n_PyTrans::Fti(float F) {
	if (sizeof(F) != 4)
		return -1;
	int32_t convval = bit_cast<int32_t, float>(F);
	return convval;
}
float n_PyTrans::Itf(int32_t I) {
	float convval = bit_cast<float, int32_t>(I);
	if (sizeof(convval) != 4)
		return -1.f;
	return convval;
}
bool n_PyTrans::Itc(const int32_t I, char ch[]) {
	/* 00 00 00 00 */
	int32_t iext = I >> 24;
	ch[0] = static_cast<char8_t>(iext);
	iext = I >> 16;
	int32_t mI = iext & 0xFF;
	ch[1] = static_cast<char8_t>(mI);
	iext = I >> 8;
	mI = iext & 0xFF;
	ch[2] = static_cast<char8_t>(mI);
	mI = I & 0xFF;
	ch[3] = static_cast<char8_t>(mI);
	return true;
}
bool n_PyTrans::Cti(const char ch[], int32_t& I) {
	int32_t iext = static_cast<int32_t>(ch[0]);
	iext = iext & 0x000000ff;
	I = iext << 24;
	iext = static_cast<int32_t>(ch[1]);
	iext = iext & 0x000000ff;
	int32_t ish = iext << 16;
	I = I | ish;
	iext = static_cast<int32_t>(ch[2]);
	iext = iext & 0x000000ff;
	ish = iext << 8;
	I = I | ish;
	iext = static_cast<int32_t>(ch[3]);
	iext = iext & 0x000000ff;
	I = I | iext;
	return true;
}
int n_PyTrans::sizeIFromChar(int len_char) {
	return 4 * len_char;
}
int n_PyTrans::sizeCharFromI(int len_I) {
	return len_I / 4;
}
float n_PyTrans::FloatFromChar4(const char ch[]) {
	float conv_val = 0.f;
	int32_t I_raw = 0;
	if (!Cti(ch, I_raw))
		return conv_val;
	conv_val = Itf(I_raw);
	return conv_val;
}
bool n_PyTrans::streamItoC(int len, const int32_t Is[], char chs[], int char_offset) {
	char ch4[4];
	int chs_i = char_offset;
	for (int i = 0; i < len; i++) {
		Itc(Is[i], ch4);
		char4Tochar(ch4, chs_i, chs);
		chs_i += 4;
	}
	return true;
}
bool n_PyTrans::streamCtoI(int len, const char chs[], int32_t Is[], int char_offset) {
	char ch4[4];
	int Is_i = 0;
	int32_t Int_to_pack = 0;
	for (int chs_i = char_offset; chs_i < len; chs_i += 4) {
		charTochar4(chs_i, chs, ch4);
		Cti(ch4, Int_to_pack);
		Is[Is_i] = Int_to_pack;
		Is_i++;
	}
	return true;
}