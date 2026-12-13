#include "types.h"
#include "classes.h"
#include "DUN_VectorMath.h"

dontmangle float sqrt(float);
dontmangle float cosf(float);
dontmangle float sinf(float);
dontmangle float func_800811DC(float);

#pragma STDC FP_CONTRACT ON
static inline f32 ppc_fmadds(f32 a, f32 b, f32 c) {
    return a * b + c;
}

static inline f32 ppc_fmsubs(f32 a, f32 b, f32 c) {
    return a * b - c;
}
#pragma STDC FP_CONTRACT DEFAULT

extern float lbl_800EEB78;
extern float lbl_800EEB7C;
extern float lbl_800EEB80;
extern float lbl_800EEB84;
extern float lbl_800EEB88;
extern float lbl_800EEB8C;
extern float lbl_800EEB90;
extern float lbl_800EEB94;
extern float lbl_800EEB98;
extern float lbl_800EEB9C;
extern float lbl_800EEBA0;
extern float lbl_800EEBA4;
extern float lbl_800EEBA8;
extern float lbl_800EEBAC;
extern float lbl_800EEBB0;
extern float lbl_800EEBB4;
extern float lbl_800EEBB8;
extern float lbl_800EEBBC;
extern float lbl_800EEBC0;
extern float lbl_800EEBC4;
extern float lbl_800EEBC8;
extern float lbl_800EEBCC;
extern float lbl_800EEBD0;
extern float lbl_800EEBD4;
extern float lbl_800EEBD8;
extern float lbl_800EEBE0;
extern float lbl_800EEBE4;
extern float lbl_800EEBE8;
extern float lbl_800EEBEC;

// 0x800037C0
float MATHS_VectorMagnitude(Vec3F *v) {
    f32 yy = v->y * v->y;
    f32 xxyy = ppc_fmadds(v->x, v->x, yy);
    return sqrt(ppc_fmadds(v->z, v->z, xxyy));
}

// 0x800037F8
void MATHS_VectorNormalise(Vec3F *v) {
    float m = MATHS_VectorMagnitude(v);
    if (m != lbl_800EEB78) {
        v->x = v->x / m;
        v->y = v->y / m;
        v->z = v->z / m;
    }
}

// 0x80003858
dontmangle float func_80003858(Vec3F *v) {
    float m = MATHS_VectorMagnitude(v);
    if (m != lbl_800EEB7C) {
        v->x = v->x / m;
        v->y = v->y / m;
        v->z = v->z / m;
        return m;
    }
    return lbl_800EEB7C;
}

// 0x800038C0
void MATHS_VectorCrossProduct(Vec3F *out, Vec3F *a, Vec3F *b) {
    f32 by = b->y;
    f32 az = a->z;
    f32 bz = b->z;
    f32 ay = a->y;
    out->x = ppc_fmsubs(ay, bz, az * by);

    f32 bz2 = b->z;
    f32 ax = a->x;
    f32 bx = b->x;
    f32 az2 = a->z;
    out->y = ppc_fmsubs(az2, bx, ax * bz2);

    f32 ay2 = a->y;
    f32 bx2 = b->x;
    f32 ax2 = a->x;
    f32 by2 = b->y;
    out->z = ppc_fmsubs(ax2, by2, ay2 * bx2);
}

// 0x80003918
void MATHS_VectorTransform(Vec3F *out, PSR_MATRIX *mtx, Vec3F *in) {
    f32 t1_x = in->y * mtx->m[1][0];
    f32 t2_x = ppc_fmadds(in->x, mtx->m[0][0], t1_x);
    f32 t3_x = ppc_fmadds(in->z, mtx->m[2][0], t2_x);
    f32 ox   = t3_x + mtx->m[3][0];
    out->x   = ox;

    f32 t1_y = in->y * mtx->m[1][1];
    f32 t2_y = ppc_fmadds(in->x, mtx->m[0][1], t1_y);
    f32 t3_y = ppc_fmadds(in->z, mtx->m[2][1], t2_y);
    f32 oy   = t3_y + mtx->m[3][1];
    out->y   = oy;

    f32 t1_z = in->y * mtx->m[1][2];
    f32 t2_z = ppc_fmadds(in->x, mtx->m[0][2], t1_z);
    f32 t3_z = ppc_fmadds(in->z, mtx->m[2][2], t2_z);
    f32 oz   = t3_z + mtx->m[3][2];
    out->z   = oz;

    f32 t1_w = in->y * mtx->m[1][3];
    f32 t2_w = ppc_fmadds(in->x, mtx->m[0][3], t1_w);
    f32 t3_w = ppc_fmadds(in->z, mtx->m[2][3], t2_w);
    f32 w    = t3_w + mtx->m[3][3];

    if (w != lbl_800EEB80) {
        f32 inv_w = lbl_800EEB84 / w;
        out->x = ox * inv_w;
        out->y = oy * inv_w;
        out->z = oz * inv_w;
    }
}

// 0x80003A0C
void MATHS_SetMatrixToFace(PSR_MATRIX *mtx, Vec3F *v) {
    Vec3F tempV = *v;
    MATHS_VectorNormalise(&tempV);

    mtx->m[2][0] = tempV.x;
    mtx->m[2][1] = tempV.y;
    mtx->m[2][2] = tempV.z;

    Vec3F tempV2;
    tempV2.x = v->z;
    tempV2.y = lbl_800EEB88;
    tempV2.z = -v->x;
    MATHS_VectorNormalise(&tempV2);

    mtx->m[0][0] = tempV2.x;
    mtx->m[0][1] = lbl_800EEB88;
    mtx->m[0][2] = tempV2.z;

    Vec3F tempV3;
    MATHS_VectorCrossProduct(&tempV3, &tempV2, &tempV);

    mtx->m[1][0] = -tempV3.x;
    mtx->m[1][1] = -tempV3.y;
    mtx->m[1][2] = -tempV3.z;
}

// 0x80003AEC
void MATHS_SetMatrixToFace2(PSR_MATRIX *mtx, Vec3F *v) {
    Vec3F tempV = *v;
    MATHS_VectorNormalise(&tempV);

    mtx->m[2][0] = tempV.x;
    mtx->m[2][1] = tempV.y;
    mtx->m[2][2] = tempV.z;

    Vec3F axis;
    if (tempV.x < lbl_800EEB8C) {
        axis.x = lbl_800EEB90;
        axis.y = lbl_800EEB94;
        axis.z = lbl_800EEB94;
    } else if (tempV.y < lbl_800EEB8C) {
        axis.x = lbl_800EEB94;
        axis.y = lbl_800EEB90;
        axis.z = lbl_800EEB94;
    } else {
        axis.x = lbl_800EEB94;
        axis.y = lbl_800EEB94;
        axis.z = lbl_800EEB90;
    }

    Vec3F cross1;
    MATHS_VectorCrossProduct(&cross1, &axis, &tempV);

    mtx->m[0][0] = cross1.x;
    mtx->m[0][1] = cross1.y;
    mtx->m[0][2] = cross1.z;

    Vec3F cross2;
    MATHS_VectorCrossProduct(&cross2, &cross1, &tempV);

    mtx->m[1][0] = -cross2.x;
    mtx->m[1][1] = -cross2.y;
    mtx->m[1][2] = -cross2.z;
}

// 0x80003C20
void MATHS_SetMatrixToFace2FromX(PSR_MATRIX *mtx, Vec3F *v) {
    Vec3F tempV = *v;
    MATHS_VectorNormalise(&tempV);

    mtx->m[0][0] = tempV.x;
    mtx->m[0][1] = tempV.y;
    mtx->m[0][2] = tempV.z;

    Vec3F axis;
    if (tempV.x < lbl_800EEB98) {
        axis.x = lbl_800EEB9C;
        axis.y = lbl_800EEBA0;
        axis.z = lbl_800EEBA0;
    } else if (tempV.y < lbl_800EEB98) {
        axis.x = lbl_800EEBA0;
        axis.y = lbl_800EEB9C;
        axis.z = lbl_800EEBA0;
    } else {
        axis.x = lbl_800EEBA0;
        axis.y = lbl_800EEBA0;
        axis.z = lbl_800EEB9C;
    }

    Vec3F cross1;
    MATHS_VectorCrossProduct(&cross1, &axis, &tempV);

    mtx->m[2][0] = cross1.x;
    mtx->m[2][1] = cross1.y;
    mtx->m[2][2] = cross1.z;

    Vec3F cross2;
    MATHS_VectorCrossProduct(&cross2, &cross1, &tempV);

    mtx->m[1][0] = -cross2.x;
    mtx->m[1][1] = -cross2.y;
    mtx->m[1][2] = -cross2.z;
}

// 0x80003D54
void MATHS_SetMatrixToFace2FromY(PSR_MATRIX *mtx, Vec3F *v) {
    Vec3F tempV = *v;
    MATHS_VectorNormalise(&tempV);

    mtx->m[1][0] = tempV.x;
    mtx->m[1][1] = tempV.y;
    mtx->m[1][2] = tempV.z;

    Vec3F axis;
    if (tempV.x < lbl_800EEBA4) {
        axis.x = lbl_800EEBA8;
        axis.y = lbl_800EEBAC;
        axis.z = lbl_800EEBAC;
    } else if (tempV.y < lbl_800EEBA4) {
        axis.x = lbl_800EEBAC;
        axis.y = lbl_800EEBA8;
        axis.z = lbl_800EEBAC;
    } else {
        axis.x = lbl_800EEBAC;
        axis.y = lbl_800EEBAC;
        axis.z = lbl_800EEBA8;
    }

    Vec3F cross1;
    MATHS_VectorCrossProduct(&cross1, &axis, &tempV);

    mtx->m[2][0] = cross1.x;
    mtx->m[2][1] = cross1.y;
    mtx->m[2][2] = cross1.z;

    Vec3F cross2;
    MATHS_VectorCrossProduct(&cross2, &cross1, &tempV);

    mtx->m[0][0] = -cross2.x;
    mtx->m[0][1] = -cross2.y;
    mtx->m[0][2] = -cross2.z;
}

// 0x80003E88
void MATHS_SetPSRMtxFromCRotMtx(PSR_MATRIX *dst, CRotMatrix *src) {
    dst->m[0][0] = src->m[0][0];
    dst->m[0][1] = src->m[0][1];
    dst->m[0][2] = src->m[0][2];
    dst->m[0][3] = lbl_800EEBB0;

    dst->m[1][0] = src->m[1][0];
    dst->m[1][1] = src->m[1][1];
    dst->m[1][2] = src->m[1][2];
    dst->m[1][3] = lbl_800EEBB0;

    dst->m[2][0] = src->m[2][0];
    dst->m[2][1] = src->m[2][1];
    dst->m[2][2] = src->m[2][2];
    dst->m[2][3] = lbl_800EEBB0;

    dst->m[3][0] = lbl_800EEBB0;
    dst->m[3][1] = lbl_800EEBB0;
    dst->m[3][2] = lbl_800EEBB0;
    dst->m[3][3] = lbl_800EEBB4;
}

static inline f32 mul_row_col(const PSR_MATRIX *a, const PSR_MATRIX *b, int i, int j) {
    f32 t1 = a->m[i][1] * b->m[1][j];
    f32 t0 = ppc_fmadds(a->m[i][0], b->m[0][j], t1);
    f32 t2 = ppc_fmadds(a->m[i][2], b->m[2][j], t0);
    return ppc_fmadds(a->m[i][3], b->m[3][j], t2);
}

// 0x80003F00
void MATHS_PS2_SFX_MulMatrix(PSR_MATRIX *out, PSR_MATRIX *a, PSR_MATRIX *b) {
    PSR_MATRIX temp;
    for (int i = 0; i < 4; i++) {
        for (int j = 0; j < 4; j++) {
            temp.m[i][j] = mul_row_col(a, b, i, j);
        }
    }
    *out = temp;
}

// 0x800041C4
void MATHS_NormaliseMatrix(PSR_MATRIX *mtx) {
    Vec3F v;

    v.x = mtx->m[0][0];
    v.y = mtx->m[0][1];
    v.z = mtx->m[0][2];
    MATHS_VectorNormalise(&v);
    mtx->m[0][0] = v.x;
    mtx->m[0][1] = v.y;
    mtx->m[0][2] = v.z;

    v.x = mtx->m[1][0];
    v.y = mtx->m[1][1];
    v.z = mtx->m[1][2];
    MATHS_VectorNormalise(&v);
    mtx->m[1][0] = v.x;
    mtx->m[1][1] = v.y;
    mtx->m[1][2] = v.z;

    v.x = mtx->m[2][0];
    v.y = mtx->m[2][1];
    v.z = mtx->m[2][2];
    MATHS_VectorNormalise(&v);
    mtx->m[2][0] = v.x;
    mtx->m[2][1] = v.y;
    mtx->m[2][2] = v.z;
}

// 0x80004294
f32 MATHS_GetXZAngleOfVec(Vec3F *v) {
    Vec3F tempV;
    tempV.x = v->x;
    tempV.y = lbl_800EEBB8;
    tempV.z = v->z;
    MATHS_VectorNormalise(&tempV);

    if (tempV.x == lbl_800EEBB8) {
        if (tempV.z > lbl_800EEBB8) {
            return lbl_800EEBBC;
        } else {
            return lbl_800EEBC0;
        }
    }

    if (tempV.z == lbl_800EEBB8) {
        if (tempV.x <= lbl_800EEBB8) {
            return lbl_800EEBC4;
        } else {
            return lbl_800EEBB8;
        }
    }

    f32 ratio = __builtin_fabsf(tempV.z / tempV.x);
    f32 angleRad = func_800811DC(ratio);
    f32 angleDeg = (angleRad / lbl_800EEBC8) * lbl_800EEBC4;

    if (tempV.x > lbl_800EEBB8) {
        if (tempV.z >= lbl_800EEBB8) {
            return angleDeg;
        } else {
            return lbl_800EEBCC - angleDeg;
        }
    } else {
        if (tempV.z >= lbl_800EEBB8) {
            return lbl_800EEBC4 - angleDeg;
        } else {
            return angleDeg + lbl_800EEBC4;
        }
    }
}

// 0x80004398
void MATHS_XZAngleToNormalisedVec(Vec3F *out, float angleDeg) {
    float angleRad = (angleDeg / lbl_800EEBD0) * lbl_800EEBD4;
    out->x = cosf(angleRad);
    out->y = lbl_800EEBD8;
    out->z = sinf(angleRad);
}

// 0x80004404
float MATHS_DistanceBetweenTwoPoints(Vec3F *a, Vec3F *b) {
    Vec3F diff;
    diff.z = a->z - b->z;
    diff.y = a->y - b->y;
    diff.x = a->x - b->x;
    return MATHS_VectorMagnitude(&diff);
}

// 0x8000445C
dontmangle float func_8000445C(Vec3F *a, Vec3F *b) {
    f32 dy = a->y - b->y;
    f32 dx = a->x - b->x;
    f32 dz = a->z - b->z;
    f32 yy = dy * dy;
    f32 xxyy = ppc_fmadds(dx, dx, yy);
    return ppc_fmadds(dz, dz, xxyy);
}

// 0x800044A4
CRotMatrix CRotMatrix::operator*(const CRotMatrix &other) const {
    CRotMatrix temp;
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            f32 sum = 0.0f;
            for (int k = 0; k < 3; k++) {
                sum = ppc_fmadds(m[k][j], other.m[i][k], sum);
            }
            temp.m[i][j] = sum;
        }
    }
    return temp;
}

// 0x8000458C
void CRotMatrix::Load(f32 m00, f32 m10, f32 m20, f32 m01, f32 m11, f32 m21, f32 m02, f32 m12, f32 m22) {
    m[0][0] = m00;
    m[1][0] = m10;
    m[2][0] = m20;
    m[0][1] = m01;
    m[1][1] = m11;
    m[2][1] = m21;
    m[0][2] = m02;
    m[1][2] = m12;
    m[2][2] = m22;
}

// 0x800045B8
void CRotMatrix::SetRotation(Vec3F rot, float scale) {
    f32 radX = (rot.x / lbl_800EEBE0) * lbl_800EEBE4;
    f32 sX = sinf(radX);
    f32 cX = cosf(radX);

    f32 radY = (rot.y / lbl_800EEBE0) * lbl_800EEBE4;
    f32 sY = sinf(radY);
    f32 cY = cosf(radY);

    f32 radZ = (rot.z / lbl_800EEBE0) * lbl_800EEBE4;
    f32 sZ = sinf(radZ);
    f32 cZ = cosf(radZ);

    CRotMatrix mX, mY, mZ;
    mX.Load(lbl_800EEBE8, lbl_800EEBEC, lbl_800EEBEC,  lbl_800EEBEC, cX, -sX,  lbl_800EEBEC, sX, cX);
    mY.Load(cY, lbl_800EEBEC, sY,  lbl_800EEBEC, lbl_800EEBE8, lbl_800EEBEC,  -sY, lbl_800EEBEC, cY);
    mZ.Load(cZ, -sZ, lbl_800EEBEC,  sZ, cZ, lbl_800EEBEC,  lbl_800EEBEC, lbl_800EEBEC, lbl_800EEBE8);

    CRotMatrix temp1 = mX * mY;
    CRotMatrix temp2 = temp1 * mZ;

    if (scale != lbl_800EEBE8) {
        temp2.m[0][0] *= scale;
        temp2.m[0][1] *= scale;
        temp2.m[0][2] *= scale;
        temp2.m[1][0] *= scale;
        temp2.m[1][1] *= scale;
        temp2.m[1][2] *= scale;
        temp2.m[2][0] *= scale;
        temp2.m[2][1] *= scale;
        temp2.m[2][2] *= scale;
    }

    *this = temp2;
}
