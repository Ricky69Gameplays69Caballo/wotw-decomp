// GTJE5L revision 0 behavioral reconstruction of DUN_VectorMath, COL_*, MISC_*,
// and CEnvironment collision primitives. Verified under Unicorn against baserom.dol.
// See research/COLLISION_RECOVERY.md for addresses, constants, and layout details.

#include "collision_layout.h"

extern "C" {
f32 sqrt(f32 x);
f32 sinf(f32 x);
f32 cosf(f32 x);
s32 DUN_RandomNumber__Fii(s32 min, s32 max);
f32 func_800811DC(f32 x);
void *memset(void *dst, int val, u32 size);
void PostEvent__13CEventManagerUiUiUi(void *self, u32 event, u32 arg1, u32 arg2);
extern COL_MallocFunc gs_pCOL_MallocFUNC;
extern u32 lbl_800FC1A8[3][2];
extern ResearchGameGlob *g_pGameGlob;
extern u32 g_frameRate;
u8 ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc(
    ResearchEnvironment *self, u8 objectId, u8 type, Vec3F *pos, Vec3F *target, void (*cb)(Vec3F *), u8 mode);
s32 GetPlayerWeaponAttack__7CPlayerP5Vec3FPf(ResearchPlayer *self, Vec3F *outCenter, f32 *outRadius);
extern const u8 lbl_8017B7A8[];
extern const u8 lbl_8017B340[];
extern const u8 lbl_8017B9DC[];
extern const u8 lbl_8017B574[];
extern const u8 lbl_8017BC10[];
extern const u8 lbl_8017C2AC[];
extern const u8 lbl_8017BE44[];
extern const u8 lbl_8017C714[];
extern const u8 lbl_8017C948[];
extern const u8 lbl_8017C078[];
extern const u8 lbl_8017C4E0[];
extern const char lbl_800F3E3C[];
extern const u8 lbl_8017DDC2;
u32 PSR_ReturnGeometryFromID(void *psrGds, const char *name);
void StartLevelSound__6CAudioi(void *handle, void *pAudio, s32 soundId);
void SwitchDeadFlamerOn__8CHazardsUc(void *pHazards, u8 flamerIdx);
void DamagePlayer__12CPlayerStatsfb(void *pStats, f32 damage, u32 unk);
u32 SAVE_UnlockCostume__FUcUc(u8 costumeId, u8 arenaId);
char *TXT_GetString__FUs(u16 strId);
void CreateCostumeToken__12CEnvironmentP5Vec3FT1(ResearchEnvironment *pEnv, Vec3F *pos, Vec3F *norm);
void StartBouncingText__4COSDPcT1ffbT5(void *pOSD, const char *msg, const char *name, f32 f1, f32 f2, u8 b1, u8 b2);
u32 PSR_ClipAndAddObjectToRenderList(void *gds, void *geom);
void PSR_ClipAndAddObjectToRenderListAsProjectedShadowReceiver(void *gds, void *geom, Vec3F *pos, u8 unk);
void StartGenericSound__6CAudioi(void *handle, void *pAudio, s32 soundId);
void musunk_FUN_8007c2f0(void *p);
u32 CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
    void *self, u32 effectId, Vec3F *pos, f32 f1, u8 b1, PSR_MATRIX *mtx, u8 b2, void *pv);
}

#pragma STDC FP_CONTRACT ON
static inline f32 ppc_fmadds(f32 a, f32 b, f32 c) {
    return a * b + c;
}

static inline f32 ppc_fmsubs(f32 a, f32 b, f32 c) {
    return a * b - c;
}

static inline f32 ppc_fnmadds(f32 a, f32 b, f32 c) {
    return -(a * b + c);
}
#pragma STDC FP_CONTRACT DEFAULT

static inline f32 vec3_len_sq_yxz(const Vec3F *v) {
    f32 yy = v->y * v->y;
    f32 xxyy = ppc_fmadds(v->x, v->x, yy);
    return ppc_fmadds(v->z, v->z, xxyy);
}

static inline f32 vec3_dot_yxz(f32 ax, f32 ay, f32 az, f32 bx, f32 by, f32 bz) {
    f32 yy = ay * by;
    f32 xxyy = ppc_fmadds(ax, bx, yy);
    return ppc_fmadds(az, bz, xxyy);
}

static inline void copy_vec3(Vec3F *dst, const Vec3F *src) {
    f32 x = src->x;
    f32 y = src->y;
    f32 z = src->z;
    dst->x = x;
    dst->y = y;
    dst->z = z;
}

// ============================================================================
// DUN_VectorMath.cpp (0x800037C0..0x80003918, 0x80004404..0x800044A4)
// ============================================================================

// 0x800037C0
extern "C" f32 MATHS_VectorMagnitude__FP5Vec3F(Vec3F *v) {
    return sqrt(vec3_len_sq_yxz(v));
}

// 0x800037F8
extern "C" void MATHS_VectorNormalise__FP5Vec3F(Vec3F *v) {
    f32 m = MATHS_VectorMagnitude__FP5Vec3F(v);
    if (m != 0.0f) {
        f32 x = v->x;
        f32 y = v->y;
        f32 z = v->z;
        v->x = x / m;
        v->z = z / m;
        v->y = y / m;
    }
}

// 0x80003858
extern "C" f32 func_80003858(Vec3F *v) {
    f32 m = MATHS_VectorMagnitude__FP5Vec3F(v);
    if (m != 0.0f) {
        f32 x = v->x;
        f32 y = v->y;
        f32 z = v->z;
        v->x = x / m;
        v->y = y / m;
        v->z = z / m;
        return m;
    }
    return 0.0f;
}

// 0x800038C0
extern "C" void MATHS_VectorCrossProduct__FP5Vec3FN20(Vec3F *out, Vec3F *a, Vec3F *b) {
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
extern "C" void MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0(Vec3F *out, PSR_MATRIX *mtx, Vec3F *in) {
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

    if (w != 0.0f) {
        f32 inv_w = 1.0f / w;
        out->x = ox * inv_w;
        out->y = oy * inv_w;
        out->z = oz * inv_w;
    }
}

// 0x80003A4C
extern "C" void MATHS_SetMatrixToFace__FP10PSR_MATRIXP5Vec3F(PSR_MATRIX *mtx, Vec3F *v) {
    Vec3F tempV = *v;
    MATHS_VectorNormalise__FP5Vec3F(&tempV);

    mtx->m[2][0] = tempV.x;
    mtx->m[2][1] = tempV.y;
    mtx->m[2][2] = tempV.z;

    Vec3F tempV2;
    tempV2.x = v->z;
    tempV2.y = 0.0f;
    tempV2.z = -v->x;
    MATHS_VectorNormalise__FP5Vec3F(&tempV2);

    mtx->m[0][0] = tempV2.x;
    mtx->m[0][1] = 0.0f;
    mtx->m[0][2] = tempV2.z;

    Vec3F tempV3;
    MATHS_VectorCrossProduct__FP5Vec3FN20(&tempV3, &tempV2, &tempV);

    mtx->m[1][0] = -tempV3.x;
    mtx->m[1][1] = -tempV3.y;
    mtx->m[1][2] = -tempV3.z;
}

// 0x80003B20
extern "C" void MATHS_SetMatrixToFace2__FP10PSR_MATRIXP5Vec3F(PSR_MATRIX *mtx, Vec3F *v) {
    Vec3F tempV = *v;
    MATHS_VectorNormalise__FP5Vec3F(&tempV);

    mtx->m[2][0] = tempV.x;
    mtx->m[2][1] = tempV.y;
    mtx->m[2][2] = tempV.z;

    Vec3F axis;
    if (tempV.x < 0.6f) {
        axis.x = 1.0f;
        axis.y = 0.0f;
        axis.z = 0.0f;
    } else if (tempV.y < 0.6f) {
        axis.x = 0.0f;
        axis.y = 1.0f;
        axis.z = 0.0f;
    } else {
        axis.x = 0.0f;
        axis.y = 0.0f;
        axis.z = 1.0f;
    }

    Vec3F cross1;
    MATHS_VectorCrossProduct__FP5Vec3FN20(&cross1, &axis, &tempV);

    mtx->m[0][0] = cross1.x;
    mtx->m[0][1] = cross1.y;
    mtx->m[0][2] = cross1.z;

    Vec3F cross2;
    MATHS_VectorCrossProduct__FP5Vec3FN20(&cross2, &cross1, &tempV);

    mtx->m[1][0] = -cross2.x;
    mtx->m[1][1] = -cross2.y;
    mtx->m[1][2] = -cross2.z;
}

// 0x80003C78
extern "C" void MATHS_SetMatrixToFace2FromX__FP10PSR_MATRIXP5Vec3F(PSR_MATRIX *mtx, Vec3F *v) {
    Vec3F tempV = *v;
    MATHS_VectorNormalise__FP5Vec3F(&tempV);

    mtx->m[0][0] = tempV.x;
    mtx->m[0][1] = tempV.y;
    mtx->m[0][2] = tempV.z;

    Vec3F axis;
    if (tempV.x < 0.6f) {
        axis.x = 1.0f;
        axis.y = 0.0f;
        axis.z = 0.0f;
    } else if (tempV.y < 0.6f) {
        axis.x = 0.0f;
        axis.y = 1.0f;
        axis.z = 0.0f;
    } else {
        axis.x = 0.0f;
        axis.y = 0.0f;
        axis.z = 1.0f;
    }

    Vec3F cross1;
    MATHS_VectorCrossProduct__FP5Vec3FN20(&cross1, &axis, &tempV);

    mtx->m[2][0] = cross1.x;
    mtx->m[2][1] = cross1.y;
    mtx->m[2][2] = cross1.z;

    Vec3F cross2;
    MATHS_VectorCrossProduct__FP5Vec3FN20(&cross2, &cross1, &tempV);

    mtx->m[1][0] = -cross2.x;
    mtx->m[1][1] = -cross2.y;
    mtx->m[1][2] = -cross2.z;
}

// 0x80003D94
extern "C" void MATHS_SetMatrixToFace2FromY__FP10PSR_MATRIXP5Vec3F(PSR_MATRIX *mtx, Vec3F *v) {
    Vec3F tempV = *v;
    MATHS_VectorNormalise__FP5Vec3F(&tempV);

    mtx->m[1][0] = tempV.x;
    mtx->m[1][1] = tempV.y;
    mtx->m[1][2] = tempV.z;

    Vec3F axis;
    if (tempV.x < 0.6f) {
        axis.x = 1.0f;
        axis.y = 0.0f;
        axis.z = 0.0f;
    } else if (tempV.y < 0.6f) {
        axis.x = 0.0f;
        axis.y = 1.0f;
        axis.z = 0.0f;
    } else {
        axis.x = 0.0f;
        axis.y = 0.0f;
        axis.z = 1.0f;
    }

    Vec3F cross1;
    MATHS_VectorCrossProduct__FP5Vec3FN20(&cross1, &axis, &tempV);

    mtx->m[2][0] = cross1.x;
    mtx->m[2][1] = cross1.y;
    mtx->m[2][2] = cross1.z;

    Vec3F cross2;
    MATHS_VectorCrossProduct__FP5Vec3FN20(&cross2, &cross1, &tempV);

    mtx->m[0][0] = -cross2.x;
    mtx->m[0][1] = -cross2.y;
    mtx->m[0][2] = -cross2.z;
}

// 0x80003EB0
extern "C" void MATHS_SetPSRMtxFromCRotMtx__FP10PSR_MATRIXP10CRotMatrix(PSR_MATRIX *dst, CRotMatrix *src) {
    dst->m[0][0] = src->m[0][0];
    dst->m[0][1] = src->m[0][1];
    dst->m[0][2] = src->m[0][2];
    dst->m[0][3] = 0.0f;

    dst->m[1][0] = src->m[1][0];
    dst->m[1][1] = src->m[1][1];
    dst->m[1][2] = src->m[1][2];
    dst->m[1][3] = 0.0f;

    dst->m[2][0] = src->m[2][0];
    dst->m[2][1] = src->m[2][1];
    dst->m[2][2] = src->m[2][2];
    dst->m[2][3] = 0.0f;

    dst->m[3][0] = 0.0f;
    dst->m[3][1] = 0.0f;
    dst->m[3][2] = 0.0f;
    dst->m[3][3] = 1.0f;
}

static inline f32 mul_row_col(const PSR_MATRIX *a, const PSR_MATRIX *b, int i, int j) {
    f32 t1 = a->m[i][1] * b->m[1][j];
    f32 t0 = ppc_fmadds(a->m[i][0], b->m[0][j], t1);
    f32 t2 = ppc_fmadds(a->m[i][2], b->m[2][j], t0);
    return ppc_fmadds(a->m[i][3], b->m[3][j], t2);
}

// 0x80003F00
extern "C" void MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20(PSR_MATRIX *out, PSR_MATRIX *a, PSR_MATRIX *b) {
    PSR_MATRIX temp;
    for (int i = 0; i < 4; i++) {
        for (int j = 0; j < 4; j++) {
            temp.m[i][j] = mul_row_col(a, b, i, j);
        }
    }
    *out = temp;
}

// 0x8000424C
extern "C" void MATHS_NormaliseMatrix__FP10PSR_MATRIX(PSR_MATRIX *mtx) {
    Vec3F v;

    v.x = mtx->m[0][0];
    v.y = mtx->m[0][1];
    v.z = mtx->m[0][2];
    MATHS_VectorNormalise__FP5Vec3F(&v);
    mtx->m[0][0] = v.x;
    mtx->m[0][1] = v.y;
    mtx->m[0][2] = v.z;

    v.x = mtx->m[1][0];
    v.y = mtx->m[1][1];
    v.z = mtx->m[1][2];
    MATHS_VectorNormalise__FP5Vec3F(&v);
    mtx->m[1][0] = v.x;
    mtx->m[1][1] = v.y;
    mtx->m[1][2] = v.z;

    v.x = mtx->m[2][0];
    v.y = mtx->m[2][1];
    v.z = mtx->m[2][2];
    MATHS_VectorNormalise__FP5Vec3F(&v);
    mtx->m[2][0] = v.x;
    mtx->m[2][1] = v.y;
    mtx->m[2][2] = v.z;
}

// 0x800042C0
extern "C" f32 MATHS_GetXZAngleOfVec__FP5Vec3F(Vec3F *v) {
    Vec3F tempV;
    tempV.x = v->x;
    tempV.y = 0.0f;
    tempV.z = v->z;
    MATHS_VectorNormalise__FP5Vec3F(&tempV);

    if (tempV.x == 0.0f) {
        if (tempV.z > 0.0f) {
            return 90.0f;
        } else {
            return 270.0f;
        }
    }

    if (tempV.z == 0.0f) {
        if (tempV.x <= 0.0f) {
            return 180.0f;
        } else {
            return 0.0f;
        }
    }

    f32 ratio = __builtin_fabsf(tempV.z / tempV.x);
    f32 angleRad = func_800811DC(ratio);
    f32 angleDeg = (angleRad / 3.1415927f) * 180.0f;

    if (tempV.x > 0.0f) {
        if (tempV.z >= 0.0f) {
            return angleDeg;
        } else {
            return 360.0f - angleDeg;
        }
    } else {
        if (tempV.z >= 0.0f) {
            return 180.0f - angleDeg;
        } else {
            return angleDeg + 180.0f;
        }
    }
}

// 0x80004398
extern "C" void MATHS_XZAngleToNormalisedVec__FP5Vec3Ff(Vec3F *out, f32 angleDeg) {
    f32 angleRad = (angleDeg / 180.0f) * 3.1415927f;
    out->x = cosf(angleRad);
    out->y = 0.0f;
    out->z = sinf(angleRad);
}

// 0x80004404
extern "C" f32 MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0(Vec3F *a, Vec3F *b) {
    Vec3F diff;
    diff.z = a->z - b->z;
    diff.y = a->y - b->y;
    diff.x = a->x - b->x;
    return MATHS_VectorMagnitude__FP5Vec3F(&diff);
}

// 0x8000445C
extern "C" f32 func_8000445C(Vec3F *a, Vec3F *b) {
    f32 dy = a->y - b->y;
    f32 dx = a->x - b->x;
    f32 dz = a->z - b->z;
    f32 yy = dy * dy;
    f32 xxyy = ppc_fmadds(dx, dx, yy);
    return ppc_fmadds(dz, dz, xxyy);
}

// 0x800044A4
extern "C" void __ml__10CRotMatrixT0(CRotMatrix *out, const CRotMatrix *a, const CRotMatrix *b) {
    CRotMatrix temp;
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            f32 sum = 0.0f;
            for (int k = 0; k < 3; k++) {
                sum = ppc_fmadds(a->m[k][j], b->m[i][k], sum);
            }
            temp.m[i][j] = sum;
        }
    }
    *out = temp;
}

// 0x8000458C
extern "C" void Load__10CRotMatrixfffffffff(CRotMatrix *self, f32 m00, f32 m10, f32 m20, f32 m01, f32 m11, f32 m21, f32 m02, f32 m12, f32 m22) {
    self->m[0][0] = m00;
    self->m[1][0] = m10;
    self->m[2][0] = m20;
    self->m[0][1] = m01;
    self->m[1][1] = m11;
    self->m[2][1] = m21;
    self->m[0][2] = m02;
    self->m[1][2] = m12;
    self->m[2][2] = m22;
}

// 0x800045B8
extern "C" void SetRotation__10CRotMatrixG5Vec3Ff(CRotMatrix *self, const Vec3F *rot, f32 scale) {
    f32 radX = (rot->x / 180.0f) * 3.1415927f;
    f32 sX = sinf(radX);
    f32 cX = cosf(radX);

    f32 radY = (rot->y / 180.0f) * 3.1415927f;
    f32 sY = sinf(radY);
    f32 cY = cosf(radY);

    f32 radZ = (rot->z / 180.0f) * 3.1415927f;
    f32 sZ = sinf(radZ);
    f32 cZ = cosf(radZ);

    CRotMatrix mX, mY, mZ;
    Load__10CRotMatrixfffffffff(&mX, 1.0f, 0.0f, 0.0f,  0.0f, cX, -sX,  0.0f, sX, cX);
    Load__10CRotMatrixfffffffff(&mY, cY, 0.0f, sY,  0.0f, 1.0f, 0.0f,  -sY, 0.0f, cY);
    Load__10CRotMatrixfffffffff(&mZ, cZ, -sZ, 0.0f,  sZ, cZ, 0.0f,  0.0f, 0.0f, 1.0f);

    CRotMatrix temp1, temp2;
    __ml__10CRotMatrixT0(&temp1, &mX, &mY);
    __ml__10CRotMatrixT0(&temp2, &temp1, &mZ);

    if (scale != 1.0f) {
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

    *self = temp2;
}

// ============================================================================
// COL_Main.cpp (0x80004D18..0x80004D24)
// ============================================================================

// 0x80004D18
extern "C" void COL_RegisterMallocFunc__FPFUiUi_Pv(COL_MallocFunc fn) {
    gs_pCOL_MallocFUNC = fn;
}

// ============================================================================
// COL_Triangle.cpp (0x80004D24..0x800051EC)
// ============================================================================

// 0x80004D24
extern "C" f32 COL_GetClosestPointOnLine__FP5Vec3FN30(
    Vec3F *a, Vec3F *b, Vec3F *p, Vec3F *outClosest) {
    f32 ay = a->y;
    f32 ax = a->x;
    f32 az = a->z;
    f32 dy = b->y - ay;
    f32 dx = b->x - ax;
    f32 dz = b->z - az;

    f32 lenSq = ppc_fmadds(dz, dz, ppc_fmadds(dx, dx, dy * dy));
    f32 t;
    if (lenSq == 0.0f) {
        t = 0.0f;
    } else {
        f32 py = p->y - ay;
        f32 px = p->x - ax;
        f32 pz = p->z - az;
        f32 dot = ppc_fmadds(pz, dz, ppc_fmadds(px, dx, py * dy));
        t = dot / lenSq;
    }

    if (t <= 0.0f) {
        outClosest->x = a->x;
        outClosest->y = a->y;
        outClosest->z = a->z;
    } else if (t >= 1.0f) {
        outClosest->x = b->x;
        outClosest->y = b->y;
        outClosest->z = b->z;
    } else {
        outClosest->x = ppc_fmadds(t, dx, a->x);
        outClosest->y = ppc_fmadds(t, dy, a->y);
        outClosest->z = ppc_fmadds(t, dz, a->z);
    }

    f32 cy = p->y - outClosest->y;
    f32 cx = p->x - outClosest->x;
    f32 cz = p->z - outClosest->z;
    return ppc_fmadds(cz, cz, ppc_fmadds(cx, cx, cy * cy));
}

// 0x80004E78
extern "C" s32 COL_ClosestPointOnTriangle__FP7COL_TRIP5Vec3FT1(
    ResearchColTri *tri, Vec3F *p, Vec3F *outClosest) {
    f32 dists[3];
    Vec3F pts[3];

    dists[0] = COL_GetClosestPointOnLine__FP5Vec3FN30(&tri->v0, &tri->v1, p, &pts[0]);
    dists[1] = COL_GetClosestPointOnLine__FP5Vec3FN30(&tri->v1, &tri->v2, p, &pts[1]);
    dists[2] = COL_GetClosestPointOnLine__FP5Vec3FN30(&tri->v2, &tri->v0, p, &pts[2]);

    f32 bestDist = -1.0f;
    u32 first = 1;
    s32 bestIdx = 0;
    for (s32 i = 0; i < 3; ++i) {
        if (first != 0 || dists[i] < bestDist) {
            bestDist = dists[i];
            first = 0;
            bestIdx = i;
        }
    }

    copy_vec3(outClosest, &pts[bestIdx]);
    return bestIdx;
}

// 0x80004F70
extern "C" u32 COL_PointIn2DTriangle__FP5Vec2FT0(Vec2F *p, Vec2F *tri2D) {
    u32 inside = 0;
    f32 py = p->y;

    for (u8 i = 0; i < 3; ++i) {
        u32 idx0 = lbl_800FC1A8[i][0];
        u32 idx1 = lbl_800FC1A8[i][1];
        Vec2F v0 = tri2D[idx0];
        Vec2F v1 = tri2D[idx1];

        s32 s0 = (v0.y >= py) ? 1 : -1;
        if (v1.y >= py) {
            if (s0 == 1) {
                continue;
            }
        } else {
            if (s0 == -1) {
                continue;
            }
        }

        f32 px = p->x;
        if (v0.x >= px && v1.x >= px) {
            inside ^= 1;
        } else {
            f32 dx = v0.x - v1.x;
            f32 num = (v1.y - p->y) * dx;
            f32 den = v0.y - v1.y;
            f32 xInt = v1.x - (num / den);
            if (xInt >= px) {
                inside ^= 1;
            }
        }
    }

    return inside;
}

// 0x80005094
extern "C" u32 COL_PointInTriangle__FP7COL_TRIP5Vec3F(ResearchColTri *tri, Vec3F *p) {
    f32 nx = tri->normal.x;
    if (nx < 0.0f) {
        nx = -nx;
    }
    f32 ny = tri->normal.y;
    if (ny < 0.0f) {
        ny = -ny;
    }
    f32 nz = tri->normal.z;
    if (nz < 0.0f) {
        nz = -nz;
    }

    s32 axis;
    if (nx > ny) {
        axis = (nx > nz) ? 0 : 2;
    } else {
        axis = (ny > nz) ? 1 : 2;
    }

    Vec2F tri2D[3];
    Vec2F p2D;
    if (axis == 0) {
        tri2D[0].x = tri->v0.y;
        tri2D[0].y = tri->v0.z;
        tri2D[1].x = tri->v1.y;
        tri2D[1].y = tri->v1.z;
        tri2D[2].x = tri->v2.y;
        tri2D[2].y = tri->v2.z;
        p2D.x = p->y;
        p2D.y = p->z;
    } else if (axis == 1) {
        tri2D[0].x = tri->v0.x;
        tri2D[0].y = tri->v0.z;
        tri2D[1].x = tri->v1.x;
        tri2D[1].y = tri->v1.z;
        tri2D[2].x = tri->v2.x;
        tri2D[2].y = tri->v2.z;
        p2D.x = p->x;
        p2D.y = p->z;
    } else {
        tri2D[0].x = tri->v0.x;
        tri2D[0].y = tri->v0.y;
        tri2D[1].x = tri->v1.x;
        tri2D[1].y = tri->v1.y;
        tri2D[2].x = tri->v2.x;
        tri2D[2].y = tri->v2.y;
        p2D.x = p->x;
        p2D.y = p->y;
    }

    return COL_PointIn2DTriangle__FP5Vec2FT0(&p2D, tri2D);
}

// ============================================================================
// COL_Sphere.cpp (0x800051EC..0x80006238)
// ============================================================================

// 0x800051EC
extern "C" u32 COL_GetRaySphereIntersection__FP10COL_SPHEREP5Vec3FN21Pf(
    ResearchColSphere *sphere, Vec3F *rayOrigin, Vec3F *rayDir, Vec3F *outHitPoint, f32 *outDist) {
    f32 dy = sphere->center.y - rayOrigin->y;
    f32 dx = sphere->center.x - rayOrigin->x;
    f32 dz = sphere->center.z - rayOrigin->z;
    f32 dist = sqrt(ppc_fmadds(dz, dz, ppc_fmadds(dx, dx, dy * dy)));

    u32 inside = ((sphere->radius - dist) > 0.001f) ? 1 : 0;
    f32 proj = vec3_dot_yxz(dx, dy, dz, rayDir->x, rayDir->y, rayDir->z);
    if (proj < 0.001f && inside == 0) {
        return 0;
    }

    f32 r = sphere->radius;
    f32 disc = ppc_fmadds(proj, proj, ppc_fmsubs(r, r, dist * dist));
    if (disc < 0.001f) {
        return 0;
    }

    f32 root = sqrt(disc);
    f32 t = proj - root;
    outHitPoint->x = ppc_fmadds(t, rayDir->x, rayOrigin->x);
    outHitPoint->y = ppc_fmadds(t, rayDir->y, rayOrigin->y);
    outHitPoint->z = ppc_fmadds(t, rayDir->z, rayOrigin->z);
    *outDist = t;
    return 1;
}

// 0x80005328 (includes internal branch target func_80005390)
extern "C" u32 COL_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21(
    ResearchPlaneEqn *plane, Vec3F *rayOrigin, Vec3F *rayDir, Vec3F *outHitPoint) {
    f32 denom = vec3_dot_yxz(plane->a, plane->b, plane->c, rayDir->x, rayDir->y, rayDir->z);
    if (denom < 0.0f) {
        if (-denom < 0.001f) {
            return 0;
        }
    } else {
        if (denom < 0.001f) {
            return 0;
        }
    }

    f32 num = vec3_dot_yxz(plane->a, plane->b, plane->c, rayOrigin->x, rayOrigin->y, rayOrigin->z) + plane->d;
    f32 t = (-num) / denom;
    outHitPoint->x = ppc_fmadds(t, rayDir->x, rayOrigin->x);
    outHitPoint->y = ppc_fmadds(t, rayDir->y, rayOrigin->y);
    outHitPoint->z = ppc_fmadds(t, rayDir->z, rayOrigin->z);
    return 1;
}

// 0x800053F8
extern "C" u32 COL_DoSphereSphereSweepTest__FP10COL_SPHEREP5Vec3FT0T1(
    ResearchColSphere *sphereA, Vec3F *velA, ResearchColSphere *sphereB, Vec3F *velB) {
    Vec3F va;
    if (velA != 0) {
        va = *velA;
        if (vec3_len_sq_yxz(&va) <= 0.001f) {
            va.x = 0.0f;
            va.z = 0.0f;
            va.y = 0.0f;
        }
    } else {
        va.x = 0.0f;
        va.z = 0.0f;
        va.y = 0.0f;
    }

    Vec3F vb;
    if (velB != 0) {
        vb = *velB;
        if (vec3_len_sq_yxz(&vb) <= 0.001f) {
            vb.x = 0.0f;
            vb.z = 0.0f;
            vb.y = 0.0f;
        }
    } else {
        vb.x = 0.0f;
        vb.z = 0.0f;
        vb.y = 0.0f;
    }

    f32 aby = sphereB->center.y - sphereA->center.y;
    f32 vy = vb.y - va.y;
    f32 abx = sphereB->center.x - sphereA->center.x;
    f32 vx = vb.x - va.x;
    f32 abz = sphereB->center.z - sphereA->center.z;
    f32 vz = vb.z - va.z;

    f32 dot = vec3_dot_yxz(vx, vy, vz, abx, aby, abz);
    f32 b = dot + dot;
    f32 rSum = sphereA->radius + sphereB->radius;
    if (b >= 0.0f) {
        return 0;
    }

    f32 abLenSq = ppc_fmadds(abz, abz, ppc_fmadds(abx, abx, aby * aby));
    f32 c = abLenSq - (rSum * rSum);
    if (c < 0.0f) {
        Vec3F zeroVec;
        memset(&zeroVec, 0, sizeof(Vec3F));
        if (velA != 0) {
            *velA = zeroVec;
        }
        if (velB != 0) {
            *velB = zeroVec;
        }
        return 1;
    }

    f32 a = ppc_fmadds(vz, vz, ppc_fmadds(vx, vx, vy * vy));
    u32 hit = 0;
    f32 t = 0.0f;
    f32 disc = ppc_fmsubs(b, b, (a * 4.0f) * c);
    if (disc >= 0.0f) {
        f32 root = sqrt(disc);
        f32 inv2a = 1.0f / (a + a);
        f32 negB = -b;
        f32 r1 = (negB + root) * inv2a;
        f32 r2 = (negB - root) * inv2a;
        t = r1;
        if (r2 < r1) {
            t = r2;
        }
        if (t >= 0.0f && t <= 1.0f) {
            hit = 1;
        }
    }

    if (hit == 0) {
        return 0;
    }

    if (velA != 0) {
        velA->x = t * va.x;
        velA->y = t * va.y;
        velA->z = t * va.z;
    }
    if (velB != 0) {
        velB->x = t * vb.x;
        velB->y = t * vb.y;
        velB->z = t * vb.z;
    }
    return 1;
}

// Forward declaration for MISC_GetShadowGroundPoint used by COL_DoSpherePlaneCollision
extern "C" u32 MISC_GetShadowGroundPoint__FP16COLTRIANGLE_LISTP5Vec3FN21Pf(
    ResearchColTriangleList *list, Vec3F *origin, Vec3F *outHitPoint, Vec3F *outNormal, f32 *outDist);

// 0x80005704
extern "C" s32 COL_DoSpherePlaneCollision__FP10COL_SPHEREP5Vec3FP16COLTRIANGLE_LISTT1PUcbT5Pb(
    ResearchColSphere *sphere,
    Vec3F *vel,
    ResearchColTriangleList *list,
    Vec3F *outSlideVel,
    u8 *outListIdx,
    u32 checkGround,
    u32 applySlide,
    u32 *outGroundFlag) {
    *outGroundFlag = 0;

    f32 velLenSq = vec3_len_sq_yxz(vel);
    if (velLenSq <= 1.0000001e-6f) {
        vel->x = 0.0f;
        vel->z = 0.0f;
        vel->y = 0.0f;
        return -1;
    }

    Vec3F bestDisp = *vel;
    u32 bestListIdx = 0;
    u32 firstHit = 1;
    f32 bestDist = -1.0f;
    s32 bestTriIdx = -1;

    f32 velMag = sqrt(velLenSq);
    f32 maxPlaneDist = velMag + sphere->radius;

    u32 bestInTri = 0;
    ResearchPlaneEqn bestPlane = {0.0f, 0.0f, 0.0f, 0.0f};
    Vec3F bestNormal = {0.0f, 0.0f, 0.0f};
    Vec3F bestContactPt = {0.0f, 0.0f, 0.0f};
    Vec3F planeHitPt = {0.0f, 0.0f, 0.0f};

    for (u8 listIdx = 0; listIdx != list->numLists; ++listIdx) {
        u32 triCount = list->entries[listIdx].count;
        for (u32 triIdx = 0; triIdx != triCount; ++triIdx) {
            ResearchColTri *tri = &list->entries[listIdx].triangles[triIdx];
            ResearchPlaneEqn plane = tri->plane;

            f32 distStart = vec3_dot_yxz(
                                plane.a, plane.b, plane.c,
                                sphere->center.x, sphere->center.y, sphere->center.z) +
                            plane.d;
            if (distStart < 0.0f || distStart > maxPlaneDist) {
                continue;
            }

            f32 velDotN = vec3_dot_yxz(vel->x, vel->y, vel->z, plane.a, plane.b, plane.c);
            if (velDotN >= 0.0f) {
                continue;
            }

            f32 endY = sphere->center.y + vel->y;
            f32 endX = sphere->center.x + vel->x;
            f32 endZ = sphere->center.z + vel->z;
            f32 distEnd = vec3_dot_yxz(plane.a, plane.b, plane.c, endX, endY, endZ) + plane.d;

            f32 endPen = (distEnd < 0.0f) ? (sphere->radius + distEnd) : (sphere->radius - distEnd);
            if (!(endPen > 0.001f)) {
                s32 sStart = (distStart >= 0.0f) ? 1 : -1;
                if (distEnd < 0.0f) {
                    if (sStart == -1) {
                        continue;
                    }
                } else {
                    if (sStart == 1) {
                        continue;
                    }
                }
            }

            f32 startPen = (distStart < 0.0f) ? (sphere->radius + distStart) : (sphere->radius - distStart);
            u32 gotPlaneHit;
            if (startPen > 0.001f) {
                gotPlaneHit = 1;
                f32 absDist = (distStart < 0.0f) ? -distStart : distStart;
                planeHitPt.x = sphere->center.x - (plane.a * absDist);
                planeHitPt.y = sphere->center.y - (plane.b * absDist);
                planeHitPt.z = sphere->center.z - (plane.c * absDist);
            } else {
                Vec3F rayDir;
                rayDir.x = vel->x / velMag;
                rayDir.y = vel->y / velMag;
                rayDir.z = vel->z / velMag;
                Vec3F rayOrigin;
                rayOrigin.x = sphere->center.x - (plane.a * sphere->radius);
                rayOrigin.y = sphere->center.y - (plane.b * sphere->radius);
                rayOrigin.z = sphere->center.z - (plane.c * sphere->radius);
                gotPlaneHit = COL_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21(
                    &plane, &rayOrigin, &rayDir, &planeHitPt);
            }

            if (gotPlaneHit == 0) {
                continue;
            }

            u32 isCollision = 0;
            u32 inTri = COL_PointInTriangle__FP7COL_TRIP5Vec3F(tri, &planeHitPt);
            Vec3F contactPt;
            Vec3F candDisp;

            if (inTri != 0) {
                isCollision = 1;
                f32 r = sphere->radius;
                f32 newX = ppc_fmadds(plane.a, r, planeHitPt.x);
                f32 newY = ppc_fmadds(plane.b, r, planeHitPt.y);
                f32 newZ = ppc_fmadds(plane.c, r, planeHitPt.z);
                contactPt = planeHitPt;
                candDisp.x = newX - sphere->center.x;
                candDisp.y = newY - sphere->center.y;
                candDisp.z = newZ - sphere->center.z;
            } else {
                Vec3F edgePt;
                COL_ClosestPointOnTriangle__FP7COL_TRIP5Vec3FT1(tri, &planeHitPt, &edgePt);
                Vec3F revRayDir;
                revRayDir.x = (-vel->x) / velMag;
                revRayDir.y = (-vel->y) / velMag;
                revRayDir.z = (-vel->z) / velMag;
                Vec3F sphereHitPt;
                f32 sphereHitDist;
                if (COL_GetRaySphereIntersection__FP10COL_SPHEREP5Vec3FN21Pf(
                        sphere, &edgePt, &revRayDir, &sphereHitPt, &sphereHitDist) != 0) {
                    f32 absHitDist = (sphereHitDist < 0.0f) ? -sphereHitDist : sphereHitDist;
                    if (absHitDist <= velMag) {
                        isCollision = 1;
                        contactPt = edgePt;
                        candDisp.x = edgePt.x - sphereHitPt.x;
                        candDisp.y = edgePt.y - sphereHitPt.y;
                        candDisp.z = edgePt.z - sphereHitPt.z;
                    }
                }
            }

            if (isCollision == 0) {
                continue;
            }

            if (tri->surfaceType == 1) {
                if (velMag >= 1.0f) {
                    u32 payload = ((u32)sphere->unk2 << 16) | (u32)sphere->unk0;
                    PostEvent__13CEventManagerUiUiUi(
                        g_pGameGlob->pEventManager, 0x200, tri->eventId, payload);
                }
                continue;
            }

            f32 candDist = sqrt(vec3_len_sq_yxz(&candDisp));
            if (firstHit != 0 || candDist < bestDist) {
                tri->hitFlag = 2;
                bestListIdx = listIdx;
                bestDist = candDist;
                bestTriIdx = (s32)triIdx;
                firstHit = 0;
                bestDisp = candDisp;
                if (outSlideVel != 0) {
                    bestInTri = inTri;
                    bestPlane = plane;
                    bestNormal.x = plane.a;
                    bestNormal.y = plane.b;
                    bestNormal.z = plane.c;
                    bestContactPt = contactPt;
                }
            }
        }
    }

    u32 doSlideCalc = 0;
    u32 groundSteepBlock = 0;
    if (bestTriIdx != -1 && outSlideVel != 0) {
        if (applySlide != 0) {
            doSlideCalc = 1;
        } else {
            outSlideVel->z = 0.0f;
            outSlideVel->x = 0.0f;
            outSlideVel->y = 0.0f;
        }
    }

    if (doSlideCalc != 0) {
        Vec3F remVel;
        remVel.y = vel->y - bestDisp.y;
        remVel.x = vel->x - bestDisp.x;
        remVel.z = vel->z - bestDisp.z;
        f32 remLenSq = vec3_len_sq_yxz(&remVel);
        if (remLenSq <= 1.0000001e-6f) {
            outSlideVel->z = 0.0f;
            outSlideVel->x = 0.0f;
            outSlideVel->y = 0.0f;
        } else {
            if (bestInTri == 0) {
                Vec3F diff;
                diff.y = (sphere->center.y + bestDisp.y) - bestContactPt.y;
                diff.x = (sphere->center.x + bestDisp.x) - bestContactPt.x;
                diff.z = (sphere->center.z + bestDisp.z) - bestContactPt.z;
                f32 diffLen = sqrt(vec3_len_sq_yxz(&diff));
                diff.y /= diffLen;
                diff.x /= diffLen;
                diff.z /= diffLen;

                bestPlane.a = diff.x;
                bestPlane.b = diff.y;
                bestPlane.c = diff.z;
                f32 dxy = ppc_fmadds(diff.x, bestContactPt.x, diff.y * bestContactPt.y);
                bestPlane.d = ppc_fnmadds(diff.z, bestContactPt.z, dxy);
                bestNormal = diff;

                if (checkGround != 0) {
                    Vec3F movedCenter;
                    movedCenter.x = sphere->center.x + bestDisp.x;
                    movedCenter.y = sphere->center.y + bestDisp.y;
                    movedCenter.z = sphere->center.z + bestDisp.z;
                    Vec3F shadowTmp;
                    f32 shadowDist;
                    u32 gotShadow = MISC_GetShadowGroundPoint__FP16COLTRIANGLE_LISTP5Vec3FN21Pf(
                        list, &movedCenter, &shadowTmp, &shadowTmp, &shadowDist);
                    if (gotShadow != 0) {
                        f32 absShadow = (shadowDist < 0.0f) ? -shadowDist : shadowDist;
                        if (absShadow > sphere->radius) {
                            groundSteepBlock = 1;
                        }
                        f32 twoRadius = sphere->radius + sphere->radius;
                        if (absShadow > twoRadius) {
                            *outGroundFlag = 1;
                        }
                    }
                }
            }

            Vec3F slideTarget;
            slideTarget.x = bestContactPt.x + remVel.x;
            slideTarget.y = bestContactPt.y + remVel.y;
            slideTarget.z = bestContactPt.z + remVel.z;
            Vec3F slidePlanePt = planeHitPt;
            COL_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21(
                &bestPlane, &slideTarget, &bestNormal, &slidePlanePt);
            outSlideVel->x = slidePlanePt.x - bestContactPt.x;
            outSlideVel->y = slidePlanePt.y - bestContactPt.y;
            outSlideVel->z = slidePlanePt.z - bestContactPt.z;

            if (checkGround != 0) {
                ResearchColTri *winTri = &list->entries[bestListIdx].triangles[bestTriIdx];
                if (groundSteepBlock == 0) {
                    if (winTri->normal.y >= 0.85f) {
                        outSlideVel->z = 0.0f;
                        outSlideVel->x = 0.0f;
                        outSlideVel->y = 0.0f;
                    }
                }
                if (bestInTri != 0) {
                    if (winTri->normal.y < 0.85f) {
                        *outGroundFlag = 1;
                    }
                }
            }
        }
    }

    copy_vec3(vel, &bestDisp);
    if (outListIdx != 0) {
        *outListIdx = (u8)bestListIdx;
    }
    return bestTriIdx;
}

// 0x80006124
extern "C" u32 COL_DoesSphereIntersectPlane__FP10COL_SPHEREP7COL_TRI(
    ResearchColSphere *sphere, ResearchColTri *tri) {
    ResearchPlaneEqn plane = tri->plane;
    f32 planeDist = vec3_dot_yxz(
                        plane.a, plane.b, plane.c,
                        sphere->center.x, sphere->center.y, sphere->center.z) +
                    plane.d;
    f32 absDist = (planeDist < 0.0f) ? -planeDist : planeDist;
    if (!(absDist <= sphere->radius)) {
        return 0;
    }

    Vec3F closestPt;
    COL_ClosestPointOnTriangle__FP7COL_TRIP5Vec3FT1(tri, &sphere->center, &closestPt);
    f32 dy = closestPt.y - sphere->center.y;
    f32 dx = closestPt.x - sphere->center.x;
    f32 dz = closestPt.z - sphere->center.z;
    f32 distSq = ppc_fmadds(dz, dz, ppc_fmadds(dx, dx, dy * dy));
    f32 rSq = sphere->radius * sphere->radius;
    return (distSq < rSq) ? 1 : 0;
}

// ============================================================================
// MISC Ray/Shadow Collision Helpers (0x80079828..0x80079B08)
// ============================================================================

// 0x80079828
extern "C" u32 MISC_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21Pf(
    ResearchPlaneEqn *plane, Vec3F *rayOrigin, Vec3F *rayDir, Vec3F *outHitPoint, f32 *outT) {
    f32 denom = vec3_dot_yxz(plane->a, plane->b, plane->c, rayDir->x, rayDir->y, rayDir->z);
    if (denom < 0.0f) {
        if (-denom < 0.001f) {
            return 0;
        }
    } else {
        if (denom < 0.001f) {
            return 0;
        }
    }

    f32 num = vec3_dot_yxz(plane->a, plane->b, plane->c, rayOrigin->x, rayOrigin->y, rayOrigin->z) + plane->d;
    f32 t = (-num) / denom;
    *outT = t;
    outHitPoint->x = ppc_fmadds(t, rayDir->x, rayOrigin->x);
    outHitPoint->y = ppc_fmadds(t, rayDir->y, rayOrigin->y);
    outHitPoint->z = ppc_fmadds(t, rayDir->z, rayOrigin->z);
    return 1;
}

// 0x80079900
extern "C" u32 MISC_GetShadowGroundPoint__FP16COLTRIANGLE_LISTP5Vec3FN21Pf(
    ResearchColTriangleList *list, Vec3F *origin, Vec3F *outHitPoint, Vec3F *outNormal, f32 *outDist) {
    f32 bestDist = -1.0f;
    Vec3F bestHitPt;
    memset(&bestHitPt, 0, sizeof(Vec3F));
    u32 found = 0;
    Vec3F bestNormal = {0.0f, 1.0f, 0.0f};
    Vec3F rayDir = {0.0f, -1.0f, 0.0f};
    u32 firstHit = 1;

    for (u8 listIdx = 0; listIdx != list->numLists; ++listIdx) {
        u32 triCount = list->entries[listIdx].count;
        for (u32 triIdx = 0; triIdx != triCount; ++triIdx) {
            ResearchColTri *tri = &list->entries[listIdx].triangles[triIdx];
            Vec3F hitPt;
            f32 t;
            if (MISC_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21Pf(
                    &tri->plane, origin, &rayDir, &hitPt, &t) != 0) {
                if (t > 0.0f) {
                    if (COL_PointInTriangle__FP7COL_TRIP5Vec3F(tri, &hitPt) != 0) {
                        if (firstHit != 0 || t < bestDist) {
                            bestDist = t;
                            firstHit = 0;
                            found = 1;
                            bestHitPt = hitPt;
                            bestNormal = tri->normal;
                        }
                    }
                }
            }
        }
    }

    *outDist = bestDist;
    copy_vec3(outHitPoint, &bestHitPt);
    copy_vec3(outNormal, &bestNormal);
    return found;
}

// ============================================================================
// CEnvironment Collision Helpers (0x8002C1A0..0x8002C698, 0x80030578..0x80030768)
// ============================================================================

// 0x8002C1A0
#ifndef WOTW_ENVIRONMENT_MODULE
extern "C" void func_8002C1A0(ResearchEnvironment *self) {
    ResearchColTriangleListEntry *staticEntry = self->staticTriEntry;
    self->colTriList.numLists = 1;
    self->colTriList.entries[0].count = staticEntry->count;
    self->colTriList.entries[0].triangles = staticEntry->triangles;

    for (u8 i = 0; i < 50; ++i) {
        ResearchObject *obj = &self->objects[i];
        if (obj->state == 3) {
            if (obj->pInfo->colGroupIndex != -1) {
                u8 slot = self->colTriList.numLists;
                self->colTriList.entries[slot].count = obj->numColTris;
                self->colTriList.entries[slot].triangles = obj->colTris;
                self->colTriList.numLists = (u8)(slot + 1);
            }
        }
    }
}
#endif

// 0x8002C234
extern "C" u32 IsSphereInCrusha__12CEnvironmentP10COL_SPHERE(
    ResearchEnvironment *self, ResearchColSphere *sphere) {
    (void)self;
    if (g_pGameGlob->pMatchState->arenaId != 2) {
        return 0;
    }
    f32 r = sphere->radius;
    if ((sphere->center.y - r) > 23.0f) {
        return 0;
    }
    if ((sphere->center.z + r) > 145.0f) {
        return 0;
    }
    if ((sphere->center.z - r) < 80.0f) {
        return 0;
    }
    if ((sphere->center.x + r) > 45.0f) {
        return 0;
    }
    if ((sphere->center.x - r) < 0.0f) {
        return 0;
    }
    return 1;
}

// 0x8002C2D0
extern "C" u32 DoPreThrowCollisionCheck__12CEnvironmentP5Vec3FT1f(
    ResearchEnvironment *self, Vec3F *origin, Vec3F *dir, f32 maxDist) {
    u32 hit = 0;
    f32 bestDist = 10000.0f;
    u32 count = self->colTriList.entries[0].count;

    for (u32 i = 0; i != count; ++i) {
        ResearchColTri *tri = &self->colTriList.entries[0].triangles[i];
        Vec3F hitPt;
        f32 t;
        if (MISC_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21Pf(
                &tri->plane, origin, dir, &hitPt, &t) != 0) {
            if (t > 0.0f && t < maxDist) {
                if (COL_PointInTriangle__FP7COL_TRIP5Vec3F(tri, &hitPt) != 0) {
                    if (t < bestDist) {
                        bestDist = t;
                        hit = 1;
                    }
                }
            }
        }
    }

    if (hit != 0) {
        f32 pullBack = (maxDist - bestDist) + 0.5f;
        origin->x = ppc_fmadds(-dir->x, pullBack, origin->x);
        origin->y = ppc_fmadds(-dir->y, pullBack, origin->y);
        origin->z = ppc_fmadds(-dir->z, pullBack, origin->z);
    }
    return hit;
}

// 0x8002C414
extern "C" u32 ENV_DoLandscapeCollisions__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3(
    ResearchEnvironment *self,
    ResearchColSphere *sphere,
    Vec3F *vel,
    u32 doSlide,
    u32 allowRecurse,
    u8 depth,
    u32 *outFlags,
    u8 *outSurfaceType,
    Vec3F *outNormal,
    u32 checkGround) {
    Vec3F slideVel;
    Vec3F *slidePtr = (doSlide != 0) ? &slideVel : 0;
    u8 hitListIdx;
    u32 groundFlag = 0;

    s32 hitTriIdx = COL_DoSpherePlaneCollision__FP10COL_SPHEREP5Vec3FP16COLTRIANGLE_LISTT1PUcbT5Pb(
        sphere, vel, &self->colTriList, slidePtr, &hitListIdx, checkGround, self->allowSlide, &groundFlag);
    if (groundFlag != 0) {
        *outFlags |= 0x1000;
    }

    sphere->center.x += vel->x;
    sphere->center.y += vel->y;
    sphere->center.z += vel->z;

    if (hitTriIdx != -1) {
        if (slidePtr != 0) {
            if (allowRecurse != 0 && depth <= 4) {
                ENV_DoLandscapeCollisions__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3(
                    self, sphere, slidePtr, doSlide, allowRecurse, (u8)(depth + 1),
                    outFlags, 0, 0, checkGround);
            } else {
                COL_DoSpherePlaneCollision__FP10COL_SPHEREP5Vec3FP16COLTRIANGLE_LISTT1PUcbT5Pb(
                    sphere, slidePtr, &self->colTriList, 0, 0, checkGround, self->allowSlide, &groundFlag);
                if (groundFlag != 0) {
                    *outFlags |= 0x1000;
                }
                sphere->center.x += slidePtr->x;
                sphere->center.y += slidePtr->y;
                sphere->center.z += slidePtr->z;
            }
        }

        ResearchColTri *tri = &self->colTriList.entries[hitListIdx].triangles[hitTriIdx];
        if (outNormal != 0) {
            copy_vec3(outNormal, &tri->normal);
        }
        if (outSurfaceType != 0) {
            *outSurfaceType = tri->surfaceType;
        }
        if (tri->surfaceType == 3) {
            if (outFlags != 0) {
                *outFlags |= 0x10;
            }
        } else {
            f32 ny = tri->normal.y;
            f32 absNy = (ny < 0.0f) ? -ny : ny;
            if (absNy <= 0.3f) {
                if (outFlags != 0) {
                    *outFlags |= 0x8;
                }
            }
        }
    }

    return (hitTriIdx != -1) ? 1 : 0;
}

// 0x80030578
extern "C" void ConstructObjectColTri__12CEnvironmentP6OBJECTP5Vec3FT2(
    ResearchEnvironment *self, ResearchObject *obj, Vec3F *pos, Vec3F *rot) {
    (void)self;
    (void)rot;
    Vec3F localPos = *pos;
    s8 groupIdx = obj->pInfo->colGroupIndex;
    if (groupIdx == -1) {
        obj->numColTris = 0;
        return;
    }

    ResearchGameGlob *glob = g_pGameGlob;
    u32 count = glob->groupTris[groupIdx].count;
    obj->numColTris = count;
    localPos.x += glob->groupOffsetA[groupIdx].x;
    localPos.y += glob->groupOffsetA[groupIdx].y;
    localPos.z += glob->groupOffsetA[groupIdx].z;

    for (u8 i = 0; i != glob->groupTris[groupIdx].count; ++i) {
        ResearchColTri *src = &glob->groupTris[groupIdx].triangles[i];
        ResearchColTri *dst = &obj->colTris[i];
        const u32 *srcWords = (const u32 *)src;
        u32 *dstWords = (u32 *)dst;
        for (u32 w = 0; w < sizeof(ResearchColTri) / sizeof(u32); ++w) {
            dstWords[w] = srcWords[w];
        }

        Vec3F *verts = &dst->v0;
        for (u8 v = 0; v < 3; ++v) {
            verts[v].x += localPos.x;
            verts[v].y += localPos.y;
            verts[v].z += localPos.z;
        }

        f32 ny = dst->normal.y;
        f32 vy = dst->v0.y;
        f32 nx = dst->normal.x;
        f32 vx = dst->v0.x;
        f32 nz = dst->normal.z;
        f32 vz = dst->v0.z;
        f32 xy = ppc_fmadds(nx, vx, ny * vy);
        dst->plane.a = nx;
        dst->plane.b = ny;
        dst->plane.d = ppc_fnmadds(nz, vz, xy);
        dst->plane.c = nz;
    }
}

// ============================================================================
// Player / Hazard / Projectile / Shadow Collision Primitives
// ============================================================================

extern "C" u8 lbl_801A5C28[4];
extern "C" Vec3F lbl_801A5C2C;

// 0x8002C69C
extern "C" u32 DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc(
    ResearchColSphere *sphereA, Vec3F *velA, ResearchColSphere *otherPlayerSphere, u8 extraTargetId) {
    ResearchColSphere extraSphere;
    ResearchColSphere *targets[2];
    targets[0] = otherPlayerSphere;
    u32 numTargets = 1;

    if (extraTargetId == 0x63) {
        // numTargets remains 1
    } else if (extraTargetId == 0xC7) {
        u8 idx = (u8)(otherPlayerSphere->unk0 - 1);
        ResearchPlayer *otherPlyr = *(ResearchPlayer **)((u8 *)g_pGameGlob + (u32)idx * 0xB400 + 0x8CD8);
        extraSphere.unk1 = 0;
        extraSphere.unk0 = (u8)(otherPlyr->playerIdxB382 + 1);
        extraSphere.radius = otherPlyr->bodyRadius;
        extraSphere.center = otherPlyr->posB2F4;
        targets[1] = &extraSphere;
        numTargets = 2;
    } else {
        ResearchObject *obj = &g_pGameGlob->pEnvironment->objects[extraTargetId];
        if (obj->pInfo->playerCollide == 1) {
            extraSphere.unk1 = 0;
            extraSphere.unk0 = 9;
            extraSphere.radius = (f32)obj->pInfo->playerColRadius;
            extraSphere.center = obj->position;
            targets[1] = &extraSphere;
            numTargets = 2;
        }
    }

    Vec3F zeroVel;
    memset(&zeroVel, 0, sizeof(Vec3F));
    u32 hitAny = 0;
    for (u32 i = 0; i < numTargets; ++i) {
        if (COL_DoSphereSphereSweepTest__FP10COL_SPHEREP5Vec3FT0T1(sphereA, velA, targets[i], &zeroVel) != 0) {
            hitAny = 1;
        }
    }
    return hitAny;
}

// 0x8002C854
extern "C" s32 ENV_DoLandscapeCollisionsWithPlayerPlayerTest__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3T1UcT3(
    ResearchEnvironment *self,
    ResearchColSphere *sphere,
    Vec3F *vel,
    u32 doSlide,
    u32 allowRecurse,
    u8 depth,
    u32 *outFlags,
    u8 *outSurfaceType,
    Vec3F *outNormal,
    u32 checkGround,
    ResearchColSphere *otherPlayerSphere,
    u8 extraTargetId,
    u32 skipPlayerTest) {
    Vec3F slideVel;
    Vec3F *slidePtr = (doSlide != 0) ? &slideVel : 0;
    u8 hitListIdx;
    u32 groundFlag = 0;

    s32 hitTriIdx = COL_DoSpherePlaneCollision__FP10COL_SPHEREP5Vec3FP16COLTRIANGLE_LISTT1PUcbT5Pb(
        sphere, vel, &self->colTriList, slidePtr, &hitListIdx, checkGround, self->allowSlide, &groundFlag);
    if (groundFlag != 0) {
        *outFlags |= 0x1000;
    }

    sphere->center.x += vel->x;
    sphere->center.y += vel->y;
    sphere->center.z += vel->z;

    if (hitTriIdx != -1) {
        if (slidePtr != 0) {
            if (allowRecurse != 0 && depth <= 4) {
                if (skipPlayerTest == 0) {
                    DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc(
                        sphere, slidePtr, otherPlayerSphere, 0x63);
                }
                ENV_DoLandscapeCollisionsWithPlayerPlayerTest__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3T1UcT3(
                    self, sphere, slidePtr, doSlide, allowRecurse, (u8)(depth + 1),
                    outFlags, 0, 0, checkGround, otherPlayerSphere, extraTargetId, skipPlayerTest);
            } else {
                if (skipPlayerTest == 0) {
                    DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc(
                        sphere, slidePtr, otherPlayerSphere, 0x63);
                }
                COL_DoSpherePlaneCollision__FP10COL_SPHEREP5Vec3FP16COLTRIANGLE_LISTT1PUcbT5Pb(
                    sphere, slidePtr, &self->colTriList, 0, 0, checkGround, self->allowSlide, &groundFlag);
                if (groundFlag != 0) {
                    *outFlags |= 0x1000;
                }
                sphere->center.x += slidePtr->x;
                sphere->center.y += slidePtr->y;
                sphere->center.z += slidePtr->z;
            }
        }

        ResearchColTri *tri = &self->colTriList.entries[hitListIdx].triangles[hitTriIdx];
        if (outNormal != 0) {
            copy_vec3(outNormal, &tri->normal);
        }
        if (outSurfaceType != 0) {
            *outSurfaceType = tri->surfaceType;
        }
        if (tri->surfaceType == 3) {
            if (outFlags != 0) {
                *outFlags |= 0x10;
            }
        } else {
            f32 ny = tri->normal.y;
            f32 absNy = (ny < 0.0f) ? -ny : ny;
            if (absNy <= 0.3f) {
                if (outFlags != 0) {
                    *outFlags |= 0x8;
                }
            }
        }
    }

    return (hitTriIdx != -1) ? 1 : 0;
}

// 0x8002EBF4
extern "C" u32 DoPlayerFlamerCollision__8CHazardsP10COL_SPHEREP5Vec3F(
    ResearchEnvironment *self, ResearchColSphere *sphere, Vec3F *vel) {
    (void)vel;
    u8 numHazards = self->numHazards;
    u32 result = 0;

    for (u8 i = 0; i < numHazards; ++i) {
        ResearchHazard *hazard = &self->hazards[i];
        if (hazard->active == 0) {
            continue;
        }
        if (i == 0 && sphere->unk0 == 1) continue;
        if (i == 1 && sphere->unk0 == 2) continue;
        if (i == 2 && sphere->unk0 == 3) continue;
        if (i == 3 && sphere->unk0 == 4) continue;

        ResearchHazardInfo *info = hazard->pInfo;
        if (info->numSubSpheres == 0) {
            continue;
        }
        if (hazard->subSphereActive[0] == 0) {
            continue;
        }

        for (u8 j = 0; j < info->numSubSpheres; ++j) {
            ResearchColSphere *sub = &hazard->subSpheres[j];
            f32 dy = sub->center.y - sphere->center.y;
            f32 dx = sub->center.x - sphere->center.x;
            f32 dz = sub->center.z - sphere->center.z;
            f32 distSq = ppc_fmadds(dz, dz, ppc_fmadds(dx, dx, dy * dy));
            f32 rSum = sub->radius + sphere->radius;
            if (distSq <= rSum * rSum) {
                if (hazard->type == 1) {
                    result = 0x100;
                } else if (hazard->type == 4) {
                    result = 0x200;
                } else {
                    result = 0x40;
                }
            }

            u8 nextJ = (u8)(j + 1);
            if (nextJ == info->numSubSpheres) {
                break;
            }
            if (hazard->subSphereActive[nextJ] == 0) {
                break;
            }
        }

        if (result != 0) {
            break;
        }
    }
    return result;
}

// 0x80031410
extern "C" u32 ProjectileObjectHitsOtherObject__12CEnvironmentUc(
    ResearchEnvironment *self, u8 projObjIdx) {
    ResearchObject *projObj = &self->objects[projObjIdx];
    ResearchColSphere projSphere;
    projSphere.unk0 = 9;
    projSphere.radius = (f32)projObj->pInfo->playerColRadius;
    projSphere.center = projObj->position;

    u32 hitObjIdx = 0x63;

    for (u8 i = 0; i < 50; ++i) {
        if (i == projObjIdx) {
            continue;
        }
        ResearchObject *other = &self->objects[i];
        if (other->state != 3) {
            continue;
        }
        u8 b = other->unk1BA7;
        if ((u32)b - 2 <= 1) {
            continue;
        }

        ResearchColSphere targetSphere;
        targetSphere.unk0 = 9;
        targetSphere.radius = (f32)other->pInfo->playerColRadius;
        targetSphere.center = other->position;

        if (COL_DoSphereSphereSweepTest__FP10COL_SPHEREP5Vec3FT0T1(
                &projSphere, &projObj->velocity, &targetSphere, 0) != 0) {
            hitObjIdx = i;
        }
    }

    return hitObjIdx;
}

// 0x800340F0
extern "C" void ENV_SetPlayersCurrentSurfaceType__FUcUc(u8 playerIdx, u8 surfaceType) {
    lbl_801A5C28[playerIdx] = surfaceType;
}

// 0x80034100
extern "C" u8 ENV_GetCurrentSurfaceType__FUc(u8 playerIdx) {
    return lbl_801A5C28[playerIdx];
}

// 0x80034110
extern "C" void ENV_GetCurrentSurfaceForce__FP5Vec3FUc(Vec3F *outForce, u8 playerIdx) {
    (void)playerIdx;
    Vec3F zero;
    memset(&zero, 0, sizeof(Vec3F));
    outForce->x = zero.x + lbl_801A5C2C.x;
    outForce->y = zero.y + lbl_801A5C2C.y;
    outForce->z = zero.z + lbl_801A5C2C.z;
}

// 0x80079B08
extern "C" void MISC_CalculateSimpleShadow__FP5Vec3FP13SIMPLE_SHADOW(
    Vec3F *origin, ResearchSimpleShadow *shadow) {
    u32 found = MISC_GetShadowGroundPoint__FP16COLTRIANGLE_LISTP5Vec3FN21Pf(
        &g_pGameGlob->pEnvironment->colTriList,
        origin,
        &shadow->groundPoint,
        &shadow->groundNormal,
        &shadow->groundDist);
    shadow->hasGround = found;
}

extern "C" void MISC_InitialiseShadow__FP13SIMPLE_SHADOWUcfff(
    ResearchSimpleShadow *shadow, u8 type, f32 size, f32 scaleA, f32 scaleB) {
    shadow->hasGround = 0;
    shadow->shadowType = type;
    if (type > 5) return;

    static const u32 names[6] = {
        0x800F69CCu, 0x800F69D4u, 0x800F69DCu,
        0x800F69E4u, 0x800F69ECu, 0x800F69F4u,
    };
    u32 index = PSR_ReturnGeometryFromID((void *)0x801AB980u,
                                         (const char *)names[type]);
    u32 source = *(volatile u32 *)0x801AB988u + index * 0x9Cu;
    u8 *dst = (u8 *)shadow;
    for (u32 i = 0; i < 0x9C; ++i) dst[i] = ((const u8 *)source)[i];

    shadow->unkB8 = scaleA;
    shadow->unkB4 = scaleB;
    f32 normalizedSize = size / *(const volatile f32 *)0x800F69FCu;
    f32 modelScale = *(const volatile f32 *)(*(const volatile u32 *)shadow + 0x2Cu);
    shadow->unkC4 = modelScale * normalizedSize;
}

extern "C" void MISC_RenderShadow__FP13SIMPLE_SHADOW(
    ResearchSimpleShadow *shadow, s32 alphaStep, f32 opacity) {
    if (shadow->hasGround == 0) return;
    if (!(opacity >= 0.0f)) opacity = 0.0f;
    if (opacity > 1.0f) opacity = 1.0f;

    f32 distance = shadow->groundDist;
    f32 radius = shadow->unkB8;
    f32 scale = shadow->unkC4;
    s32 frame = 75;
    if ((distance >= 0.0f && distance > radius) ||
        (distance < 0.0f && -distance > radius)) {
        f32 numerator = distance < 0.0f ? shadow->unkB4 + distance
                                        : shadow->unkB4 - distance;
        f32 denominator = shadow->unkB4 - radius;
        f32 ratio = numerator / denominator;
        if (!(ratio >= 0.0f)) ratio = 0.0f;
        if (ratio > 1.0f) ratio = 1.0f;
        frame = static_cast<s32>(ratio * 75.0f);
        f32 distanceScale = (distance - radius) / radius;
        scale = shadow->unkC4 * (distanceScale * 0.1f + 1.0f);
    }

    u8 desiredAlpha = static_cast<u8>(static_cast<s32>(static_cast<f32>(frame) * opacity));
    u8 currentAlpha = *(u8 *)((u8 *)shadow + 0xCD);
    if (desiredAlpha > currentAlpha &&
        static_cast<s32>(desiredAlpha - currentAlpha) > alphaStep)
        desiredAlpha = static_cast<u8>(currentAlpha + alphaStep);

    reinterpret_cast<void (*)(void *, void *, u32)>(0x800B1F58u)(
        (void *)0x801AB980u, shadow, desiredAlpha);
    *(u8 *)((u8 *)shadow + 0xCD) = desiredAlpha;

    PSR_MATRIX basis;
    MATHS_SetMatrixToFace2__FP10PSR_MATRIXP5Vec3F(&basis, &shadow->groundNormal);
    for (u32 row = 0; row < 3; ++row)
        for (u32 col = 0; col < 3; ++col)
            basis.m[row][col] *= scale;
    f32 *output = (f32 *)((u8 *)shadow + 0x10);
    for (u32 row = 0; row < 3; ++row)
        for (u32 col = 0; col < 3; ++col)
            output[row * 4 + col] = basis.m[row][col];
    output[12] = ppc_fmadds(shadow->groundNormal.x, 0.5f, shadow->groundPoint.x);
    output[13] = ppc_fmadds(shadow->groundNormal.y, 0.5f, shadow->groundPoint.y);
    output[14] = ppc_fmadds(shadow->groundNormal.z, 0.5f, shadow->groundPoint.z);
    PSR_ClipAndAddObjectToRenderList((void *)0x801AB980u, shadow);
}

extern "C" void func_8007A04C(void *spline) {
    u8 *data = (u8 *)spline;
    const u8 *path = (const u8 *)*(const u32 *)data;
    u32 count = path[0x2D0];
    f32 rhs[256][3];
    f32 upper[256];
    const f32 three = 3.0f;
    const f32 six = 6.0f;
    const f32 quarter = 0.25f;
    const f32 four = 4.0f;
    const f32 one = 1.0f;

    const f32 *points = (const f32 *)(data + 0x10);
    f32 *solution = (f32 *)(data + 0x5A4);
    for (u32 axis = 0; axis < 3; ++axis) solution[axis] = 0.0f;
    for (u32 i = 1; i + 1 < count; ++i) {
        for (u32 axis = 0; axis < 3; ++axis) {
            u32 k = i * 3 + axis;
            f32 currentTimesSix = points[k] * six;
            f32 secondDifference = ppc_fmsubs(points[k + 3], three, currentTimesSix);
            rhs[i][axis] = ppc_fmadds(points[k - 3], three, secondDifference);
        }
    }

    u32 last = count - 1;
    for (u32 axis = 0; axis < 3; ++axis) {
        solution[last * 3 + axis] = 0.0f;
        if (last > 1) rhs[1][axis] *= quarter;
    }
    if (last > 1) upper[1] = quarter;
    for (u32 i = 2; i < last; ++i) {
        f32 denominator = four - upper[i - 1];
        upper[i] = one / denominator;
        for (u32 axis = 0; axis < 3; ++axis)
            rhs[i][axis] = (rhs[i][axis] - rhs[i - 1][axis]) / denominator;
    }
    if (last > 2) {
        for (u32 i = last - 2; i != 0; --i) {
            for (u32 axis = 0; axis < 3; ++axis)
                rhs[i][axis] = rhs[i][axis] - upper[i] * rhs[i + 1][axis];
        }
    }
    for (u32 i = 1; i < last; ++i)
        for (u32 axis = 0; axis < 3; ++axis)
            solution[i * 3 + axis] = rhs[i][axis];
}

extern "C" void func_80079E4C(void *spline, const void *path) {
    u8 *out = (u8 *)spline;
    const u8 *src = (const u8 *)path;
    *(const void **)out = path;
    u32 count = src[0x2D0];
    for (u32 i = 0; i < count; ++i) {
        const u8 *point = src + i * 12;
        u8 *copy = out + 0x10 + i * 12;
        for (u32 j = 0; j < 12; ++j) copy[j] = point[j];
    }
    func_8007A04C(spline);

    const f32 divisor = *(const volatile f32 *)0x800F6A54u;
    const f32 *points = (const f32 *)(out + 0x5A4);
    f32 *tangents = (f32 *)(out + 0x874);
    f32 *controls = (f32 *)(out + 0x2E0);
    const f32 *base = (const f32 *)(out + 0x10);
    for (u32 i = 0; i + 1 < count; ++i) {
        for (u32 axis = 0; axis < 3; ++axis) {
            u32 k = i * 3 + axis;
            tangents[k] = (points[k + 3] - points[k]) / divisor;
            f32 twoCurrentPlusNext = (points[k] + points[k]) + points[k + 3];
            f32 average = twoCurrentPlusNext / divisor;
            controls[k] = (base[k + 3] - base[k]) - average;
        }
    }
    *(u32 *)(out + 0xB38) = 1;
}

static f32 spline_speed_at(const u8 *spline, s32 segment, f32 t) {
    const f32 *coefficient = (const f32 *)(spline + 0x5A4 + segment * 12);
    const f32 *derivative = (const f32 *)(spline + 0x874 + segment * 12);
    const f32 *control = (const f32 *)(spline + 0x2E0 + segment * 12);
    f32 scaledT = t * *(const volatile f32 *)0x800F6A90u;
    Vec3F tangent;
    f32 *out = (f32 *)&tangent;
    for (u32 axis = 0; axis < 3; ++axis) {
        f32 twiceCoefficient = coefficient[axis] + coefficient[axis];
        f32 curvature = ppc_fmadds(scaledT, derivative[axis], twiceCoefficient);
        out[axis] = ppc_fmadds(t, curvature, control[axis]);
    }
    return MATHS_VectorMagnitude__FP5Vec3F(&tangent);
}

extern "C" f32 func_8007A5A8(void *spline, f32 startParameter,
                               f32 distance) {
    const u8 *data = (const u8 *)spline;
    const u8 *path = (const u8 *)*(const u32 *)data;
    u32 count = path[0x2D0];
    f32 parameter = startParameter;
    s32 segment = (s32)parameter;
    f32 local = parameter - (f32)segment;
    f32 previousSpeed = spline_speed_at(data, segment, local);
    f32 step = distance * *(const volatile f32 *)0x800F6A94u;
    step /= previousSpeed;
    f32 maxStep = *(const volatile f32 *)0x800F6A98u;
    if (step > maxStep) step = maxStep;
    f32 length = *(const volatile f32 *)0x800F6A84u;
    if (length < distance) {
        const f32 half = *(const volatile f32 *)0x800F6A9Cu;
        for (;;) {
            parameter += step;
            segment = (s32)parameter;
            if ((u32)segment >= count - 1) {
                segment = (s32)count - 1;
                parameter = (f32)segment;
                break;
            }
            local = parameter - (f32)segment;
            f32 speed = spline_speed_at(data, segment, local);
            f32 interval = step * half;
            length = ppc_fmadds(interval, previousSpeed + speed, length);
            previousSpeed = speed;
            if (!(length < distance)) break;
        }
    }
    return parameter;
}

extern "C" void func_8007A3D8(void *spline, f32 distance, f32 *parameter,
                                Vec3F *outPosition, Vec3F *outTangent) {
    u8 *data = (u8 *)spline;
    if (*(u32 *)(data + 0xB38) == 0) return;
    const u8 *path = (const u8 *)*(const u32 *)data;
    s32 segment = (s32)*parameter;
    if (segment < 0 || segment >= (s32)path[0x2D0] - 1) return;

    f32 adjusted = func_8007A5A8(spline, *parameter, distance);
    *parameter = adjusted;
    segment = (s32)adjusted;
    f32 t = adjusted - (f32)segment;
    if (segment < 0 || segment >= (s32)path[0x2D0] - 1) return;

    u32 offset = (u32)segment * 12;
    const f32 *curve = (const f32 *)(data + 0x10 + offset);
    const f32 *control = (const f32 *)(data + 0x2E0 + offset);
    const f32 *coefficient = (const f32 *)(data + 0x5A4 + offset);
    const f32 *derivative = (const f32 *)(data + 0x874 + offset);
    f32 derivativeScale = t * *(const volatile f32 *)0x800F6A80u;
    f32 *position = (f32 *)outPosition;
    f32 *tangent = (f32 *)outTangent;
    for (u32 axis = 0; axis < 3; ++axis) {
        f32 value = ppc_fmadds(t, derivative[axis], coefficient[axis]);
        value = ppc_fmadds(t, value, control[axis]);
        position[axis] = ppc_fmadds(t, value, curve[axis]);
        f32 slope = coefficient[axis] + coefficient[axis];
        slope = ppc_fmadds(derivativeScale, derivative[axis], slope);
        tangent[axis] = ppc_fmadds(t, slope, control[axis]);
    }
    MATHS_VectorNormalise__FP5Vec3F(outTangent);
}

// This weak research copy lets the isolated collision verifier exercise the
// already-present whole-game implementation in player_candidates.cpp.
extern "C" __attribute__((weak)) void func_8007A30C(
    void *self, s32 idx, f32 *outF, Vec3F *outVec1, Vec3F *outVec2) {
    u8 *p = (u8 *)self;
    if (*(u32 *)(p + 0xB38) != 0 && idx >= 0) {
        u8 *sub = *(u8 **)p;
        if (idx < (s32)sub[0x2D0] - 1) {
            *outF = (f32)idx;
            u8 *slot = p + idx * 12;
            *outVec1 = *(Vec3F *)(slot + 0x10);
            *outVec2 = *(Vec3F *)(slot + 0x2E0);
            MATHS_VectorNormalise__FP5Vec3F(outVec2);
        }
    }
}

// 0x8002CB30
extern "C" u32 ENV_DoPlayerCollisionTest__12CEnvironmentP10COL_SPHEREP5Vec3FT1T2T2UcT2b(
    ResearchEnvironment *self,
    ResearchColSphere *pSphere,
    Vec3F *pMove,
    ResearchColSphere *otherSphere,
    Vec3F *param5,
    Vec3F *param6,
    u8 extraTargetId,
    Vec3F *param8,
    bool skipPlayerPlayer) {
    param5->x *= 0.75f;
    param5->y *= 0.75f;
    param5->z *= 0.75f;
    f32 lenSq = ppc_fmadds(param5->z, param5->z, ppc_fmadds(param5->x, param5->x, param5->y * param5->y));
    if (lenSq < 0.001f) {
        param5->x = 0.0f;
        param5->y = 0.0f;
        param5->z = 0.0f;
    }

    u8 playerIdx = (u8)(pSphere->unk0 - 1);
    ENV_SetPlayersCurrentSurfaceType__FUcUc(playerIdx, 1);

    Vec3F startPos = pSphere->center;
    Vec3F moveCandidate = *pMove;
    u32 flags = 0;
    f32 distAccum = 0.0f;

    if (!skipPlayerPlayer) {
        if (DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc(pSphere, pMove, otherSphere, extraTargetId)) {
            flags |= 4;
            f32 diffX = moveCandidate.x - pMove->x;
            f32 diffY = moveCandidate.y - pMove->y;
            f32 diffZ = moveCandidate.z - pMove->z;
            f32 diffLenSq = ppc_fmadds(diffZ, diffZ, ppc_fmadds(diffX, diffX, diffY * diffY));
            distAccum = sqrt(diffLenSq);
        }
    }

    int vcallRes = 0;
    if (g_pGameGlob != 0 && g_pGameGlob->unk2D880 != 0) {
        void *obj = g_pGameGlob->unk2D880;
        void **vtable = *(void ***)obj;
        s16 delta1 = *(s16 *)((u8 *)vtable + 0x30);
        typedef int (*VFunc1)(void *, ResearchColSphere *, Vec3F *);
        VFunc1 f1 = *(VFunc1 *)((u8 *)vtable + 0x34);
        vcallRes = f1((u8 *)obj + delta1, pSphere, pMove);
        if (vcallRes != 0) {
            flags |= 0x400;
        }
        s16 delta2 = *(s16 *)((u8 *)vtable + 0x38);
        VFunc1 f2 = *(VFunc1 *)((u8 *)vtable + 0x3C);
        if (f2((u8 *)obj + delta2, pSphere, pMove) != 0) {
            flags |= 0x800;
        }
    }

    if (ENV_DoLandscapeCollisionsWithPlayerPlayerTest__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3T1UcT3(
            self, pSphere, pMove, 1, 1, 0, &flags, 0, 0, 0, otherSphere, extraTargetId, skipPlayerPlayer)) {
        flags |= 1;
    }

    int check5bd = 0;
    if (vcallRes != 0) {
        if (g_pGameGlob != 0 && g_pGameGlob->pMatchState != 0) {
            check5bd = (g_pGameGlob->pMatchState->arenaId != 0);
        }
    }

    if (param8 != 0 && check5bd == 0) {
        Vec3F moveCandidate2 = *param8;
        if (!skipPlayerPlayer) {
            if (DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc(pSphere, param8, otherSphere, extraTargetId)) {
                flags |= 4;
                f32 diffX = moveCandidate2.x - param8->x;
                f32 diffY = moveCandidate2.y - param8->y;
                f32 diffZ = moveCandidate2.z - param8->z;
                f32 diffLenSq = ppc_fmadds(diffZ, diffZ, ppc_fmadds(diffX, diffX, diffY * diffY));
                distAccum += sqrt(diffLenSq);
            }
        }

        u32 tempFlags = 0;
        u8 surfaceType = 0;
        if (ENV_DoLandscapeCollisionsWithPlayerPlayerTest__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3T1UcT3(
                self, pSphere, param8, 1, 1, 0, &tempFlags, &surfaceType, 0, 1, otherSphere, extraTargetId, skipPlayerPlayer)) {
            if (tempFlags & 0x1000) {
                flags |= 0x1000;
            }
            flags |= 2;
            if (surfaceType == 5) {
                ENV_SetPlayersCurrentSurfaceType__FUcUc(playerIdx, 2);
                bool flag5bd = (g_pGameGlob != 0 && g_pGameGlob->pMatchState != 0 && g_pGameGlob->pMatchState->arenaId != 0);
                if (!flag5bd) {
                    bool flag2d888 = (g_pGameGlob != 0 && g_pGameGlob->unk2D888 != 0 && g_pGameGlob->unk2D888->unk84 != 0);
                    if (!flag2d888) {
                        ENV_SetPlayersCurrentSurfaceType__FUcUc(playerIdx, 1);
                    }
                }
            } else if (surfaceType == 6) {
                ENV_SetPlayersCurrentSurfaceType__FUcUc(playerIdx, 3);
            } else if (surfaceType == 8) {
                ENV_SetPlayersCurrentSurfaceType__FUcUc(playerIdx, 4);
            } else {
                ENV_SetPlayersCurrentSurfaceType__FUcUc(playerIdx, 1);
            }
        }
        if (tempFlags & 0x10) {
            flags |= 0x30;
        }
    } else if (param8 != 0) {
        flags |= 2;
        param8->x = 0.0f;
        param8->y = 0.0f;
        param8->z = 0.0f;
        ENV_SetPlayersCurrentSurfaceType__FUcUc(playerIdx, 2);
    }

    flags |= DoPlayerFlamerCollision__8CHazardsP10COL_SPHEREP5Vec3F(self, pSphere, pMove);

    if (flags & 4) {
        if (distAccum > 0.001f) {
            if (distAccum > 1.0f) {
                distAccum = 1.0f;
            }
            Vec3F dir;
            dir.x = pSphere->center.x - otherSphere->center.x;
            dir.y = 0.0f;
            dir.z = pSphere->center.z - otherSphere->center.z;
            MATHS_VectorNormalise__FP5Vec3F(&dir);
            if (dir.x == 0.0f && dir.z == 0.0f) {
                s32 deg = DUN_RandomNumber__Fii(0, 360);
                f32 rad = ((f32)deg / 180.0f) * 3.1415927f;
                dir.x = sinf(rad);
                dir.y = 0.0f;
                dir.z = cosf(rad);
            }
            f32 scale = 0.25f;
            if (pSphere->unk1 != 1) {
                param5->x += dir.x * scale;
                param5->z += dir.z * scale;
            }
            if (otherSphere->unk1 != 1) {
                param6->x -= dir.x * scale;
                param6->z -= dir.z * scale;
            }
        }
    }

    pMove->x = pSphere->center.x - startPos.x;
    pMove->y = pSphere->center.y - startPos.y;
    pMove->z = pSphere->center.z - startPos.z;

    return flags;
}

// ============================================================================
// CWeakTerrain Functions (0x80034184..0x80034F18)
// ============================================================================

// 0x80034184
extern "C" void ResetLabLift__12CWeakTerrainff(CWeakTerrain *self, f32 deltaY, f32 speed) {
    if (g_pGameGlob->pMatchState->arenaId != 8) {
        return;
    }
    self->liftParam2 = speed;
    self->liftParam1 = 0.0f;
    self->liftDiv = -deltaY / speed;
    self->liftTargetY = self->liftBaseY + deltaY;
}

// 0x800341C8
extern "C" void CalculateWeakTerrainCentre__12CWeakTerrainUcP5Vec3FT2(
    CWeakTerrain *self, u8 terrainId, Vec3F *outCentre, Vec3F *outNormal) {
    (void)self;
    Vec3F sum = { 0.0f, 0.0f, 0.0f };
    u8 matchCount = 0;
    u32 numStaticTris = g_pGameGlob->staticTris.count;
    ResearchColTri *staticTris = (ResearchColTri *)g_pGameGlob->staticTris.triangles;

    for (u32 i = 0; i < numStaticTris; i++) {
        ResearchColTri *tri = &staticTris[i];
        if (tri->surfaceType == 1 && tri->eventId == terrainId) {
            matchCount++;
            f32 cx = (tri->v0.x + tri->v1.x + tri->v2.x) / 3.0f;
            f32 cy = (tri->v0.y + tri->v1.y + tri->v2.y) / 3.0f;
            f32 cz = (tri->v0.z + tri->v1.z + tri->v2.z) / 3.0f;
            sum.x += cx;
            sum.y += cy;
            sum.z += cz;
            outNormal->x = tri->normal.x;
            outNormal->y = tri->normal.y;
            outNormal->z = tri->normal.z;
        }
    }

    if (matchCount == 0) {
        *outCentre = sum;
    } else {
        f32 countF = (f32)matchCount;
        outCentre->x = sum.x / countF;
        outCentre->y = sum.y / countF;
        outCentre->z = sum.z / countF;
    }
}

// 0x80034344
extern "C" s32 GetCostumeCharacter__12CWeakTerrainUcUc(CWeakTerrain *self, u8 charId, u8 costumeId) {
    (void)self;
    const u8 *table = 0;
    switch (charId) {
        case 0: table = lbl_8017B7A8; break;
        case 1: table = lbl_8017B340; break;
        case 2: table = lbl_8017B9DC; break;
        case 3: table = lbl_8017B574; break;
        case 4: table = lbl_8017BC10; break;
        case 5: table = lbl_8017C2AC; break;
        case 6: table = lbl_8017BE44; break;
        case 7: table = lbl_8017C714; break;
        case 8: table = lbl_8017C948; break;
        case 9: table = lbl_8017C078; break;
        case 11: table = lbl_8017C4E0; break;
        default: return -1;
    }
    if (table == 0) {
        return -1;
    }
    return (s32)(s8)table[(u32)costumeId * 0x1C + 0x1C];
}

// 0x800346EC
extern "C" void CreateWeakTerrainFallingObject__12CWeakTerrainUc(CWeakTerrain *self, u8 index) {
    CWeakTerrainEntry *entry = &self->entries[index];
    entry->state = 1;
    entry->timer = 0;
    u8 activeId = ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc(
        g_pGameGlob->pEnvironment,
        entry->unk32,
        3,
        (Vec3F *)entry,
        0,
        0,
        3
    );
    entry->activeObjectId = activeId;
}

// 0x80034758
extern "C" void ResetWeakTerrain__12CWeakTerrain(CWeakTerrain *self) {
    self->liftTargetY = self->liftBaseY;
    self->unk476 = 0;
    for (u8 i = 0; i < self->numWeakObjects; i++) {
        self->entries[i].unk34 = 0;
        if ((s8)self->entries[i].unk32 != -1) {
            CreateWeakTerrainFallingObject__12CWeakTerrainUc(self, i);
        }
    }
}

// 0x80034D3C
extern "C" void ProcessWeakTerrain__12CWeakTerrain(CWeakTerrain *self) {
    for (u8 i = 0; i < self->numWeakObjects; i++) {
        CWeakTerrainEntry *entry = &self->entries[i];
        if (entry->state == 2) {
            entry->timer++;
            if ((u32)entry->timer > g_frameRate * 10) {
                CreateWeakTerrainFallingObject__12CWeakTerrainUc(self, i);
            }
        }
    }

    u8 numPlayers = g_pGameGlob->numPlayers;
    ResearchEnvironment *pEnv = g_pGameGlob->pEnvironment;
    ResearchColTriangleListEntry *staticEntry = pEnv->staticTriEntry;
    u32 numTriangles = staticEntry->count;
    ResearchColTri *triangles = (ResearchColTri *)staticEntry->triangles;

    for (u8 playerIdx = 0; playerIdx < numPlayers; playerIdx++) {
        ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)playerIdx * 0xB400);
        if (player->unkB388 == 0) {
            continue;
        }

        ResearchColSphere sphere;
        if (GetPlayerWeaponAttack__7CPlayerP5Vec3FPf(player, &sphere.center, &sphere.radius) == 0) {
            continue;
        }

        for (u32 triIdx = 0; triIdx < numTriangles; triIdx++) {
            ResearchColTri *tri = &triangles[triIdx];
            if (tri->surfaceType == 1) {
                if (COL_DoesSphereIntersectPlane__FP10COL_SPHEREP7COL_TRI(&sphere, tri) != 0) {
                    u32 subType;
                    if (playerIdx == 0) {
                        subType = 5;
                    } else if (playerIdx == 1) {
                        subType = 6;
                    } else if (playerIdx == 2) {
                        subType = 7;
                    } else if (playerIdx == 3) {
                        subType = 8;
                    } else {
                        continue;
                    }

                    u32 eventData = ((u32)player->unkB383 << 16) | subType;
                    PostEvent__13CEventManagerUiUiUi(g_pGameGlob->pEventManager, 0x200, (u32)tri->eventId, eventData);
                }
            }
        }
    }
}

// 0x8003445C
extern "C" void LoadWeakTerrainGFX__12CWeakTerrainUc(CWeakTerrain *self, u8 arenaId) {
    const u8 *table = 0;
    switch (arenaId) {
    case 1:
        table = lbl_8017B340;
        break;
    case 3:
        table = lbl_8017B574;
        break;
    case 0:
        table = lbl_8017B7A8;
        break;
    case 2:
        table = lbl_8017B9DC;
        break;
    case 4:
        table = lbl_8017BC10;
        break;
    case 6:
        table = lbl_8017BE44;
        break;
    case 9:
        table = lbl_8017C078;
        break;
    case 7:
        table = lbl_8017C714;
        break;
    case 5:
        table = lbl_8017C2AC;
        break;
    case 8:
        table = lbl_8017C948;
        break;
    case 11:
        table = lbl_8017C4E0;
        break;
    default:
        break;
    }

    if (table == 0) {
        self->numWeakObjects = 0;
        return;
    }

    ResearchEnvironment *pEnv = g_pGameGlob->pEnvironment;
    void *unk2060 = (void *)((u8 *)pEnv + 0x2060);
    void *unk20A4 = (void *)((u8 *)pEnv + 0x20A4);

    if (g_pGameGlob->pMatchState->arenaId == 8) {
        u32 geomId = PSR_ReturnGeometryFromID(unk2060, lbl_800F3E3C);
        u8 geomIdx = (u8)geomId;
        u8 *geoms = *(u8 **)((u8 *)unk2060 + 8);
        f32 baseY = *(f32 *)(geoms + (u32)geomIdx * 0x9C + 0x44);
        self->liftBaseY = baseY;
    }

    self->numWeakObjects = table[0];
    for (u8 i = 0; i < self->numWeakObjects; ++i) {
        CWeakTerrainEntry *entry = &self->entries[i];
        CalculateWeakTerrainCentre__12CWeakTerrainUcP5Vec3FT2(self, i, &entry->pos, &entry->normal);

        const u8 *sub = &table[4 + (u32)i * 0x1C];
        const char *geomName1 = *(const char **)sub;
        if (geomName1 != 0) {
            entry->geomId1 = (s32)PSR_ReturnGeometryFromID(unk2060, geomName1);
        } else {
            entry->geomId1 = -1;
        }

        if (arenaId == 8 && i == 11) {
            self->entries[11].geomId2 = 0;
        } else {
            const char *geomName2 = *(const char **)(table + 8 + (u32)i * 0x1C);
            if (geomName2 != 0) {
                entry->geomId2 = (s32)PSR_ReturnGeometryFromID(unk20A4, geomName2);
            } else {
                entry->geomId2 = -1;
            }
        }

        const u8 *block = &table[(u32)i * 0x1C];
        entry->unk33 = block[0x19];
        entry->unk32 = block[0x18];
        entry->state = 0;
        entry->activeObjectId = 0x63;
        entry->offset0 = *(const Vec3F *)&block[0x0C];
        entry->unk30 = *(const u16 *)&block[0x1A];
    }
}

// 0x800347E0
extern "C" void WeakenTerrainPiece__12CWeakTerrainUcUcUc(
    CWeakTerrain *self, u8 pieceIndex, u8 hitType, u8 attackerChar) {
    u32 r11 = 0;
    if (hitType == 9) {
        if (attackerChar != 0x63) {
            r11 = 1;
        }
    }

    u32 soundHandle[2];
    memset(soundHandle, 0, sizeof(soundHandle));

    CWeakTerrainEntry *entry = &self->entries[pieceIndex];
    if (entry->unk34 != 0 || r11 != 0) {
        entry->unk34 = 1;
        if ((s8)entry->unk32 != -1) {
            if (entry->state == 1) {
                entry->state = 2;
                ResearchEnvironment *pEnv = g_pGameGlob->pEnvironment;
                ResearchObject *obj = &pEnv->objects[entry->activeObjectId];
                obj->state = 7;
                obj->unk1BA9 = 2;
                obj->velocity.y = -0.5f;
                obj->velocity.z = 0.0f;
                obj->velocity.x = 0.0f;
                StartLevelSound__6CAudioi(soundHandle, g_pGameGlob->pAudio, *(s16 *)((u8 *)obj->pInfo + 0x76));
                musunk_FUN_8007c2f0(soundHandle);
            }
        }
        return;
    }

    StartLevelSound__6CAudioi(soundHandle, g_pGameGlob->pAudio, (s32)entry->unk30);
    musunk_FUN_8007c2f0(soundHandle);

    PSR_MATRIX mtx;
    memset(&mtx, 0, sizeof(mtx));
    mtx.m[0][0] = 1.0f;
    mtx.m[1][1] = 1.0f;
    mtx.m[2][2] = 1.0f;
    mtx.m[3][3] = 1.0f;

    CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
        g_pGameGlob->pSfx, 0x0B, &entry->normal, 1.0f, 0, &mtx, 0, 0);

    CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
        g_pGameGlob->pSfx, 0x26, &entry->pos, 0.0f, 0, (PSR_MATRIX *)&entry->normal, 0, 0);

    ResearchEnvironment *pEnv = g_pGameGlob->pEnvironment;
    if ((s8)entry->unk33 != -1) {
        SwitchDeadFlamerOn__8CHazardsUc(pEnv, entry->unk33);
    }

    if ((u32)(hitType - 1) <= 3) {
        u32 pIdx = hitType - 1;
        ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + pIdx * 0xB400);
        f32 damage = (f32)lbl_8017DDC2 * 1.5f;
        DamagePlayer__12CPlayerStatsfb(&player->stats, damage, 0);
    }

    ResearchMatchState *match = g_pGameGlob->pMatchState;
    if ((u32)(match->gameMode - 1) <= 3) {
        s32 charIdx = GetCostumeCharacter__12CWeakTerrainUcUc(self, match->arenaId, pieceIndex);
        if (charIdx >= 0 && charIdx == (s32)(s8)attackerChar) {
            if (SAVE_UnlockCostume__FUcUc(attackerChar, match->arenaId) != 0) {
                u16 strId;
                switch (attackerChar) {
                case 1: strId = 8; break;
                case 3: strId = 0xA; break;
                case 4: strId = 0xB; break;
                case 2: strId = 9; break;
                case 5: strId = 0xC; break;
                default: strId = 7; break;
                }
                char *charName = TXT_GetString__FUs(strId);
                CreateCostumeToken__12CEnvironmentP5Vec3FT1(pEnv, &entry->pos, &entry->normal);
                char *msg = TXT_GetString__FUs(0x81);
                StartBouncingText__4COSDPcT1ffbT5(g_pGameGlob->pOSD, msg, charName, 0.066f, 0.75f, 0, 1);
                g_pGameGlob->unk2D8E4 = 1;
            }
        }
    }

    u8 shouldTrigger = 0;
    if (match->arenaId == 6 && pieceIndex == 9) {
        // do not trigger collapse
    } else {
        self->unk476++;
        u8 target = self->numWeakObjects;
        if (match->arenaId == 8 || match->arenaId == 6) {
            target--;
        }
        if (self->unk476 == target) {
            shouldTrigger = 1;
        }
    }

    if (shouldTrigger != 0) {
        char *title = TXT_GetString__FUs(0x7E);
        char *subtitle = TXT_GetString__FUs(0x7F);
        StartBouncingText__4COSDPcT1ffbT5(g_pGameGlob->pOSD, title, subtitle, 0.1f, 0.75f, 0, 1);
        pEnv->unk1FFC = 1;
        pEnv->unk1FF8 = 1;
        StartGenericSound__6CAudioi(soundHandle, g_pGameGlob->pAudio, 0x0A);
        musunk_FUN_8007c2f0(soundHandle);
    }

    entry->unk34 = 1;
    if ((s8)entry->unk32 != -1) {
        if (entry->state == 1) {
            entry->state = 2;
            ResearchObject *obj = &pEnv->objects[entry->activeObjectId];
            obj->state = 7;
            obj->unk1BA9 = 2;
            obj->velocity.y = -0.5f;
            obj->velocity.z = 0.0f;
            obj->velocity.x = 0.0f;
            StartLevelSound__6CAudioi(soundHandle, g_pGameGlob->pAudio, *(s16 *)((u8 *)obj->pInfo + 0x76));
            musunk_FUN_8007c2f0(soundHandle);
        }
    }
}

// 0x80034F1C
extern "C" void RenderWeakTerrain__12CWeakTerrain(CWeakTerrain *self) {
    u8 count = 0;
    u8 numPlayers = g_pGameGlob->numPlayers;
    Vec3F *playerPos[4];
    Vec3F playerMin[4];
    Vec3F playerMax[4];

    for (u8 pIdx = 0; pIdx < numPlayers; ++pIdx) {
        ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)pIdx * 0xB400);
        if (player->unk610 != 0) {
            playerPos[count] = &player->pos4F0;
            playerMin[count] = player->min614;
            playerMax[count] = player->max620;
            count++;
        }
    }

    ResearchEnvironment *pEnv = g_pGameGlob->pEnvironment;
    void *unk2060 = (void *)((u8 *)pEnv + 0x2060);
    void *unk20A4 = (void *)((u8 *)pEnv + 0x20A4);

    for (u8 i = 0; i < self->numWeakObjects; ++i) {
        CWeakTerrainEntry *entry = &self->entries[i];
        s32 geomId;
        void *gds;
        if (entry->unk34 == 0) {
            geomId = entry->geomId1;
            gds = unk2060;
        } else if (entry->unk34 == 1) {
            geomId = entry->geomId2;
            gds = unk20A4;
        } else {
            geomId = -1;
            gds = 0;
        }

        if (geomId == -1) {
            continue;
        }

        u8 *geom = *(u8 **)((u8 *)gds + 8) + (u32)geomId * 0x9C;
        if (g_pGameGlob->pMatchState->arenaId == 8 && i == 11) {
            if (pEnv->unk1FF8 == 0) {
                if (self->liftParam1 < self->liftParam2) {
                    self->liftParam1 += 1.0f;
                    self->liftTargetY += self->liftDiv;
                }
            }
            *(f32 *)(geom + 0x44) = self->liftTargetY;
        }

        if (PSR_ClipAndAddObjectToRenderList(gds, geom) == 0) {
            continue;
        }

        f32 *pScale = *(f32 **)geom;
        f32 scale = pScale[0x2C / 4];
        Vec3F min, max;
        f32 posX = *(f32 *)(geom + 0x40);
        f32 posY = *(f32 *)(geom + 0x44);
        f32 posZ = *(f32 *)(geom + 0x48);

        min.x = pScale[0] * scale + posX;
        min.y = pScale[1] * scale + posY;
        min.z = pScale[2] * scale + posZ;
        max.x = pScale[4] * scale + posX;
        max.y = pScale[5] * scale + posY;
        max.z = pScale[6] * scale + posZ;

        if (g_pGameGlob->unk2D8CC != 0) {
            for (u8 b = 0; b < count; ++b) {
                if (playerMin[b].x <= max.x &&
                    playerMin[b].y <= max.y &&
                    playerMin[b].z <= max.z &&
                    playerMax[b].x >= min.x &&
                    playerMax[b].y >= min.y &&
                    playerMax[b].z >= min.z) {
                    PSR_ClipAndAddObjectToRenderListAsProjectedShadowReceiver(gds, geom, playerPos[b], 1);
                }
            }
        }
    }
}
