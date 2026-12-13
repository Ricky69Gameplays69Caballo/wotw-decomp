#pragma once
#include "types.h"

f32 MATHS_VectorMagnitude(Vec3F *v);
void MATHS_VectorNormalise(Vec3F *v);
dontmangle f32 func_80003858(Vec3F *v);
void MATHS_VectorCrossProduct(Vec3F *out, Vec3F *a, Vec3F *b);
void MATHS_VectorTransform(Vec3F *out, PSR_MATRIX *mtx, Vec3F *v);
void MATHS_SetMatrixToFace(PSR_MATRIX *mtx, Vec3F *dir);
void MATHS_SetMatrixToFace2(PSR_MATRIX *mtx, Vec3F *dir);
void MATHS_SetMatrixToFace2FromX(PSR_MATRIX *mtx, Vec3F *dir);
void MATHS_SetMatrixToFace2FromY(PSR_MATRIX *mtx, Vec3F *dir);
void MATHS_SetPSRMtxFromCRotMtx(PSR_MATRIX *dst, CRotMatrix *src);
void MATHS_PS2_SFX_MulMatrix(PSR_MATRIX *out, PSR_MATRIX *a, PSR_MATRIX *b);
void MATHS_NormaliseMatrix(PSR_MATRIX *mtx);
f32 MATHS_GetXZAngleOfVec(Vec3F *v);
void MATHS_XZAngleToNormalisedVec(Vec3F *out, f32 angleDeg);
f32 MATHS_DistanceBetweenTwoPoints(Vec3F *a, Vec3F *b);
dontmangle f32 func_8000445C(Vec3F *a, Vec3F *b);