#pragma once
#ifndef STAMP_H
#define STAMP_H

#ifndef IMG_H
#include "Img.h"
#endif

class Stamp : public Base{
public:
	Stamp();
	~Stamp();

	unsigned char init(
		float imgDim/*distance from center of image to edge*/
	);
	void release();

	unsigned char run(Img* stamp_img, float circle_radius, float opening_ang, float ang=0.f, float x_offset=0.f, float y_offset=0.f);/*stamp_img here has already been initalized with size 2*imgDim */
private:
	float m_imgDim;
	bool  m_inversion_flag;
	s_2pt m_stampImgCenter;

	/*working scratch*/
	s_2pt m_stamp_offset;/*used to move stamp around center of image*/

	/*basis used to rotate stamp */
	s_2pt m_UBasis0;
	s_2pt m_UBasis1;
	s_2pt m_UrevBasis0;
	s_2pt m_UrevBasis1;

	s_2pt m_UcenterIn;/*points inward from center where lines would intersect*/

	s_2pt m_circle_center;
	float m_circle_radius;
	s_2pt m_circle_slice_pt;

	s_2pt m_Uline_perp1;
	s_2pt m_Uline_perp2;
	s_2pt m_line_intersect;


	/*init functions*/
	void setDefaults_Scratch();
	unsigned char setBasisFromAng(float ang);

	/*run start functions*/
	unsigned char setRoundedCorner(const s_2pt& center/*center of rounded middle, in middle of edge*/, 
		float rot_ang/*overall angle that rotates entire stamp*/, 
		float radius, 
		float ang_rad);

	/*** math functions ***/
	bool isInCircle(const s_2pt& pt) { return vecMath::inCircle(m_circle_radius, m_circle_center, pt); }
	bool isUnderLine(const s_2pt& pt, const s_2pt& Uline_perp);
	bool isInsideCurveHalf(const s_2pt& pt);/*is inside vs the center of the circle*/

	float distFromRoundedCorner(const s_2pt& pt);
	/*helpers to distFromRoundedCorner*/
	inline float distFromLine(const s_2pt& pt, const s_2pt& Uline_perp) { return vecMath::distLineGivenPerp(m_line_intersect, Uline_perp, pt); }
	float distFromClosestLine(const s_2pt& pt);
	inline float distFromCircle(const s_2pt& pt) { return -vecMath::distCircleArc(m_circle_radius, m_circle_center, pt); }

	bool isInRoundedCorner(const s_2pt& pt);
	bool isInHalf(const s_2pt& pt);/*special case flat half*/

	float stampIntensity(const s_2pt& pt);
	/***                              ***/
	

	/***render functions***/
	bool stampCoordToImgCoord(Img* img, const s_2pt& pt, s_2pt_i& img_pt);
	unsigned char renderStampToImg(Img* img);

};

#endif
