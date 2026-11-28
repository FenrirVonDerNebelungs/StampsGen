#include "StampPyWrapper.h"
StampPyWrapper::StampPyWrapper() :m_stamp_img(NULL), m_stampGen(NULL)
{
	;
}
StampPyWrapper::~StampPyWrapper() {
	;
}
unsigned char StampPyWrapper::run(long& datLen, char data[]) {
	if (datLen < STAMPPYWRAPPER_min_dat_len) {
		datLen = -1;
		return ECODE_ABORT;
	}
	float imgDim = HiLo_to_float(data[0], data[1]);
	std::cout << "Img dim: " << imgDim;
	float radius = ch4ToFloat(2, data);
	float angle = ch4ToFloat(6, data);
	float rot_angle = ch4ToFloat(10, data);
	float x_offset = ch4ToFloat(14, data);
	float y_offset = ch4ToFloat(18, data);
	unsigned char errc = ECODE_FAIL;
	errc = init(imgDim, datLen);
	datLen = -1;
	if (Err(errc)) {
		std::cout << "Init of StampPyWrapper failed";
		release();
		return errc;
	}

	errc = m_stampGen->run(m_stamp_img, radius, angle, rot_angle, x_offset, y_offset);
	if (Err(errc)) {
		std::cout << " stampGen failed run \n";
		release();
		return errc;
	}
	unsigned char* img_data = m_stamp_img->getImg();
	char* img_data_c = reinterpret_cast<char*>(img_data);
	long size_of_img = m_stamp_img->getMaxIndex();
	std::memcpy(data, img_data_c, size_of_img);
	datLen = size_of_img; //sizeof(img_data_c); should also work as should probably be the same thing

	release();
	return ECODE_OK;
}
unsigned char StampPyWrapper::init(float imgDim, long maxDatLen) {
	long imgDim_l = static_cast<long>(ceilf(imgDim));
	long WH = imgDim_l;
	m_stamp_img = new Img;
	m_stamp_img->init(WH, WH, 3L);
	std::cout << "Stamp image WH: " << WH << "\n";
	long size_img = m_stamp_img->getMaxIndex();/*this is num_pixels * color_mode(3L) */
	if (size_img > maxDatLen) {
		release();
		return ECODE_ABORT;
	}
	m_stamp_img->clearToChar(0x00);
	m_stampGen = new Stamp;
	float imgHalfDim = imgDim / 2.f;
	if (Err(m_stampGen->init(imgHalfDim))) {
		release();
		return ECODE_FAIL;
	}
	return ECODE_OK;
}
void StampPyWrapper::release() {
	if (m_stampGen != NULL) {
		m_stampGen->release();
		delete m_stampGen;
	}
	m_stampGen = NULL;
	if (m_stamp_img != NULL) {
		m_stamp_img->release();
		delete m_stamp_img;
	}
	m_stamp_img = NULL;
}

float StampPyWrapper::HiLo_to_float(char hiChar, char loChar) {
	int num = static_cast<int>(loChar);
	num = num & 0x000000ff;
	int hi_l = static_cast<int>(hiChar);
	hi_l = hi_l & 0x000000ff;
	int hi = hiChar << 8;
	num = num | hi;
	return static_cast<float>(num);
}
float StampPyWrapper::ch4ToFloat(int array_start_i, char data[]) {
	char ch[4];
	for (int i_ch = 0; i_ch < 4; i_ch++)
		ch[i_ch] = data[array_start_i + i_ch];
	return n_PyTrans::FloatFromChar4(ch);
}