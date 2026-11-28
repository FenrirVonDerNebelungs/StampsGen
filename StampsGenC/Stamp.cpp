#include "Stamp.h"
Stamp::Stamp() :m_imgDim(0.f), m_inversion_flag(false), m_circle_radius(0.f) {
	utilStruct::zero2pt(m_stampImgCenter);

	utilStruct::zero2pt(m_stamp_offset);

	utilStruct::zero2pt(m_UBasis0);
	utilStruct::zero2pt(m_UBasis1);
	utilStruct::zero2pt(m_UrevBasis0);
	utilStruct::zero2pt(m_UrevBasis1);

	utilStruct::zero2pt(m_UcenterIn);

	utilStruct::zero2pt(m_circle_center);
	utilStruct::zero2pt(m_circle_slice_pt);

	utilStruct::zero2pt(m_Uline_perp1);
	utilStruct::zero2pt(m_Uline_perp2);
	utilStruct::zero2pt(m_line_intersect);
}
Stamp::~Stamp() {
	;
}
unsigned char Stamp::init(float imgDim) {
	if (imgDim < 1.f)
		return ECODE_ABORT;
	m_imgDim = imgDim;
	m_stampImgCenter.x0 = m_imgDim;
	m_stampImgCenter.x1 = m_imgDim;
	setDefaults_Scratch();
	return ECODE_OK;
}
void Stamp::release() {
	m_imgDim = 0.f;
	utilStruct::zero2pt(m_stampImgCenter);
}
unsigned char Stamp::run(Img* stamp_img, float circle_radius, float opening_ang, float ang, float x_offset, float y_offset) {
	long min_img_WH = static_cast<long>(roundf(2.f*m_imgDim));
	if (stamp_img->getWidth() < min_img_WH || stamp_img->getHeight() < min_img_WH) {
		std::cout << " Img under min size\n";
		return ECODE_ABORT;
	}
	if (circle_radius <= 0.f)
		m_inversion_flag = true;
	s_2pt center = { x_offset, y_offset };
	if (ang > 2.f * PI) {
		std::cout << " ang under 2pi \n";
		return ECODE_ABORT;
	}
	if (fabs(x_offset) > m_imgDim || fabs(y_offset) > m_imgDim) {
		std::cout << " offset too large\n";
		return ECODE_ABORT;
	}
	if (Err(setRoundedCorner(center, ang, circle_radius, opening_ang))) {
		std::cout << " setup for corner failed\n";
		return ECODE_FAIL;
	}
	return renderStampToImg(stamp_img);
}

void Stamp::setDefaults_Scratch() {
	m_UcenterIn.x0 = -1.f;
	m_UcenterIn.x1 = 0.f;
}
unsigned char Stamp::setBasisFromAng(float ang) {
	vecMath::setBasis(ang, m_UBasis0, m_UBasis1);
	vecMath::revBasis(m_UBasis0, m_UBasis1, m_UrevBasis0, m_UrevBasis1);
	return ECODE_OK;
}
unsigned char Stamp::setRoundedCorner(const s_2pt& center, float rot_ang, float radius, float ang_rad) {
	setBasisFromAng(rot_ang);
	m_stamp_offset = vecMath::mul(-1.f, center);
	m_circle_radius = (radius>=0.0) ? radius : -radius;
	m_circle_center = vecMath::mul(m_circle_radius, m_UcenterIn);
	float halfAng = ang_rad / 2.f;
	/*find the enclosing lines*/
	s_2pt l1 = { cosf(halfAng), sinf(halfAng) };
	if (l1.x0 < 0.f)
		return ECODE_FAIL;
	s_2pt l2 = { l1.x0,-l1.x1 };

	
	s_2pt circle_dist_slice_pt = { m_circle_radius * l1.x0, 0.f };/*l1.x0=l2.x0 this is the point on the center line between the enclosing line intercepts 
	                                                        calculated from center of circle */
	m_circle_slice_pt = vecMath::add(circle_dist_slice_pt, m_circle_center);  /* the coordinate system is centered at the circle edge,
	                                                                           so add the coordinates of the circle center to get the 
																			   circle slice point in the right coordinates*/

	/*these are the lines per to the enclosing lines*/
	m_Uline_perp1.x0 = -l1.x0;
	m_Uline_perp1.x1 = -l1.x1;
	if (ang_rad == 0.0)
		m_Uline_perp1.x1 = 0.0;
	m_Uline_perp2.x0 = -l2.x0;
	m_Uline_perp2.x1 = -l2.x1;

	float Ltanvec = m_circle_radius * l1.x1 / l1.x0; /*positive distance between the slice and the boarder lines intercept point*/
	
	m_line_intersect.x1 = 0.f;
	m_line_intersect.x0 = (m_circle_radius * l1.x0 - m_circle_radius /*negative value equal in mag to the distance between arc and the slice*/) + Ltanvec * l1.x1;

	return ECODE_OK;
}

bool Stamp::isUnderLine(const s_2pt& pt, const s_2pt& Uline_perp) {
	s_2pt VtoPt = vecMath::v12(m_line_intersect, pt);
	return vecMath::dot(VtoPt, Uline_perp) >= 0;
}
bool Stamp::isInsideCurveHalf(const s_2pt& pt) {
	s_2pt VtoPt = vecMath::v12(m_circle_slice_pt, pt);
	return vecMath::dot(VtoPt, m_UcenterIn) >= 0;
}

float Stamp::distFromRoundedCorner(const s_2pt& pt) {
	float dist = 0.f;
	if (isInsideCurveHalf(pt)) {
		dist = distFromClosestLine(pt);
	}
	else
		dist = distFromCircle(pt);
	return dist;
}
float Stamp::distFromClosestLine(const s_2pt& pt) {
	float dist1 = distFromLine(pt, m_Uline_perp1);
	float dist2 = distFromLine(pt, m_Uline_perp2);
	return (dist1 >= dist2) ? dist2 : dist1;
}
bool Stamp::isInRoundedCorner(const s_2pt& pt) {
	bool isInLines = (isUnderLine(pt, m_Uline_perp1) && isUnderLine(pt, m_Uline_perp2));
	if (!isInLines)
		return false;
	if (isInsideCurveHalf(pt))
		return true;
	return isInCircle(pt);
}
bool Stamp::isInHalf(const s_2pt& pt) {
	return (pt.x0 <= 0.f);
}
float Stamp::stampIntensity(const s_2pt& pt) {
	s_2pt convPt = vecMath::convBasis(m_UrevBasis0, m_UrevBasis1, pt);
	convPt = vecMath::add(convPt, m_stamp_offset);
	bool is_in_stamp = false;
	if (m_Uline_perp1.x1 == 0.0) {
		is_in_stamp = isInHalf(convPt);
	}else
		is_in_stamp = isInRoundedCorner(convPt);
	bool full_intensity = is_in_stamp ^ m_inversion_flag; /* logical XOR */
	float intensity = full_intensity ? 1.0f : 0.f;
	return intensity;
}


bool Stamp::stampCoordToImgCoord(Img* img, const s_2pt& pt, s_2pt_i& img_pt) {
	img_pt.x0 = (long)floorf(pt.x0+m_stampImgCenter.x0);
	img_pt.x1 = (long)floorf(pt.x1+m_stampImgCenter.x1);
	if (img_pt.x0 < 0 || img_pt.x1 < 0)
		return false;
	if (img_pt.x1 >= img->getHeight() || img_pt.x0 >= img->getWidth())
		return false;
	return true;
}

unsigned char Stamp::renderStampToImg(Img* img) {
	s_rgb img_set_col = { 0xFF, 0xFF, 0xFF };
	const s_2pt startPt = { - m_imgDim, - m_imgDim };
	long WH = img->getWH();//(long)ceilf(2.f * m_imgDim);
	s_2pt pt = { 0.f, 0.f };
	for (long j = 0; j < WH; j++) {
		for (long i = 0; i < WH; i++) {
			pt.x0 = startPt.x0 + (float)i;
			pt.x1 = startPt.x1 + (float)j;
			float intensity = stampIntensity(pt);
			s_rgb curCol = imgMath::mulIntensity(img_set_col, intensity);
			s_2pt_i img_pt = { 0, 0 };
			if (stampCoordToImgCoord(img, pt, img_pt))
				img->SetRGB(img_pt.x0, img_pt.x1, curCol);
		}
	}
	return ECODE_OK;
}

