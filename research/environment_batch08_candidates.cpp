// Imported from scratch/test_batch36_candidates.cpp during the 2026-10-17 reconciliation.
// Ten new definitions; existing environment implementations remain authoritative.
#include "types.h"

extern "C" {

void DectivateAllObjects__12CEnvironment(void *env);
void ResetWeakTerrain__12CWeakTerrain(void *wt);
void ResetFlamers__8CHazardsUc(void *hz, u8 arenaId);
void ENV_ResetSurfaces__Fv(void);
f32 MATHS_VectorMagnitude__FP5Vec3F(Vec3F *v);

// 1. 0x8001F0C4 (68 bytes)
void func_8001F0C4(void *src) {
    u8 *pSrc = (u8 *)src + 0x6440;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *match = *(u8 **)(gameGlob + 0x518);
    u8 *pDst = match + 0x568;
    for (u32 i = 0; i < 4; i++) {
        pDst[3] = *(pSrc - 4);
        *(pDst - 4) = *(pSrc - 1);
        pDst[0] = *pSrc;
        pSrc += 6;
        pDst += 0x17;
    }
}

// 2. 0x8002FA08 (588 bytes)
void Reset__12CEnvironment(void *this_ptr) ; // Existing implementation retained in environment_candidates.cpp.

// 3. 0x8002B3BC (664 bytes)
void func_8002B3BC(void *this_ptr) ; // Existing implementation retained in environment_candidates.cpp.


void PSR_ClipAndAddObjectToRenderList(void *list, void *obj);
void PSR_ClipAndAddObjectToRenderListAsProjectedShadowReceiver(void *list, void *obj, void *matrix, u32 flag);
void RenderWeakTerrain__12CWeakTerrain(void *wt);
void RenderHazards__8CHazards(void *hz);
void RenderObjects__12CEnvironment(void *env);
void RenderObjectsDebugShit__12CEnvironment(void *env);
void MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0(Vec3F *dst, PSR_MATRIX *m, Vec3F *src);
f32 DUN_frand__Fv(void);
f32 sinf(f32);
f32 cosf(f32);
void *memset(void *dst, int val, u32 size);

// 4. 0x8002FFF8 (732 bytes)
void Render__12CEnvironment(void *this_ptr) ; // Existing implementation retained in environment_candidates.cpp.

// 5. 0x8002A3B0 (760 bytes)
u32 func_8002A3B0(void *cam_ptr, u32 idx) ; // Existing implementation retained in environment_candidates.cpp.

// 6. 0x8002A7C8 (824 bytes)
void func_8002A7C8(void *cam_ptr) ; // Existing implementation retained in environment_candidates.cpp.

// 7. 0x8002AB78 (836 bytes)
void func_8002AB78(void *cam_ptr) ; // Existing implementation retained in environment_candidates.cpp.

void APP_LoadGDS__FP7PSR_GDSPc(void *gds, char *path);
void APP_LoadBAD__FP7PSR_BADPc(void *bad, char *path);
void PSR_SetObjectAlpha(void *gds, void *obj, u8 alpha);
void LoadObjectRenderInfo__12CEnvironmentUcPUcUc(void *env, u8 p1, u8 *p2, u8 p3);
void LoadWeakTerrainGFX__12CWeakTerrainUc(void *wt, u8 arenaId);
void InitLightingEnvironment__12CEnvironmentUc(void *env, u8 arenaId);
void PSR_SetShadowVolumeMode(u32 mode);
void PSR_SetShadowVolumeIntensity(u32 intensity);
void PSR_SetShadowVolumeColour(u32 r, u32 g, u32 b);

void func_800AE684(void *gds, void *src, u32 frame);
void func_800AE6F4(void *gds, void *src, u32 frame);
void func_8002C1A0(void *env);
void ProcessWeakTerrain__12CWeakTerrain(void *wt);
void func_8002EDA8(void *env);
void func_80031FBC(void *env);
void ProcessPropGenerators__12CEnvironment(void *env);
void ProcessWeaponGenerators__12CEnvironment(void *env);
void ProcessMysteryGeneration__12CEnvironment(void *env);

void DeactivateObject__12CEnvironmentUc(void *env, u8 objIdx);
s32 DUN_RandomNumber__Fii(s32 min, s32 max);
void StartLevelSound__6CAudioi(void *out, void *audio, s32 sfxId);
void func_8007c274(void *p1, void *p2);
#define func_8007C274 func_8007c274
void func_8007c2f0(void *p1);
#define func_8007C2F0 func_8007c2f0
u32 func_8007c34c(void *p1);
#define func_8007C34C func_8007c34c
void StopEvent__6CAudioPv(void *audio, void *event);

// 8. 0x8002F694 (884 bytes)
void LoadAndInitialise__12CEnvironmentUc(void *this_ptr, u8 arenaId) {
    u8 *this_ = (u8 *)this_ptr;
    u8 **arenaTable = *(u8 ***)(0x801752D4 + arenaId * 4);
    u8 *arena = (u8 *)arenaTable;

    APP_LoadGDS__FP7PSR_GDSPc(this_ + 0x201C, *(char **)(arena + 0x00));

    if (*(char **)(arena + 0x04) != 0) {
        APP_LoadBAD__FP7PSR_BADPc(this_ + 0x204C, *(char **)(arena + 0x04));
    } else {
        memset(this_ + 0x204C, 0, 0x14);
    }

    if (*(char **)(arena + 0x0C) != 0) {
        APP_LoadBAD__FP7PSR_BADPc(this_ + 0x2090, *(char **)(arena + 0x0C));
    } else {
        memset(this_ + 0x2090, 0, 0x14);
    }

    if (*(char **)(arena + 0x14) != 0) {
        APP_LoadBAD__FP7PSR_BADPc(this_ + 0x20D4, *(char **)(arena + 0x14));
    } else {
        memset(this_ + 0x20D4, 0, 0x14);
    }

    if (*(char **)(arena + 0x08) != 0) {
        APP_LoadGDS__FP7PSR_GDSPc(this_ + 0x2060, *(char **)(arena + 0x08));
    }

    if (*(char **)(arena + 0x10) != 0) {
        APP_LoadGDS__FP7PSR_GDSPc(this_ + 0x20A4, *(char **)(arena + 0x10));
    }

    if (*(char **)(arena + 0x18) != 0) {
        APP_LoadGDS__FP7PSR_GDSPc(this_ + 0x20E8, *(char **)(arena + 0x18));
        u32 count = *(u32 *)(this_ + 0x20E8);
        u8 *objs = *(u8 **)(this_ + 0x20F0);
        for (u32 i = 0; i < count; i++) {
            PSR_SetObjectAlpha(this_ + 0x20E8, objs + i * 0x9C, 0x7F);
        }
    }

    if (*(char **)(arena + 0x1C) != 0) {
        APP_LoadBAD__FP7PSR_BADPc(this_ + 0x2118, *(char **)(arena + 0x1C));
    } else {
        memset(this_ + 0x2118, 0, 0x14);
    }

    u8 *gameGlob = *(u8 **)0x801A5B44;
    *(u8 **)(this_ + 0x2224) = gameGlob + 0x2CC;

    u32 arenaVal = *(u32 *)(0x8018ACD8 + arenaId * 4);
    *(u32 *)(this_ + 0x58B0C) = arenaVal;

    *(u32 *)(this_ + 0x1FF0) = 0;

    for (u32 i = 0; i < 50; i++) {
        *(u8 *)(this_ + i * 0x1BB0 + 0x3E5A) = 0xC7;
    }

    LoadObjectRenderInfo__12CEnvironmentUcPUcUc(this_, *(u8 *)(arena + 0x20), arena + 0x21, 0);
    LoadObjectRenderInfo__12CEnvironmentUcPUcUc(this_, *(u8 *)(arena + 0x2B), arena + 0x2C, 1);
    LoadObjectRenderInfo__12CEnvironmentUcPUcUc(this_, *(u8 *)(arena + 0x36), arena + 0x37, 2);
    LoadObjectRenderInfo__12CEnvironmentUcPUcUc(this_, *(u8 *)(arena + 0x3C), arena + 0x3D, 3);
    LoadObjectRenderInfo__12CEnvironmentUcPUcUc(this_, *(u8 *)(arena + 0x42), arena + 0x43, 4);

    LoadWeakTerrainGFX__12CWeakTerrainUc(this_ + 0x16C4, arenaId);
    InitLightingEnvironment__12CEnvironmentUc(this_, arenaId);

    PSR_SetShadowVolumeMode(0);
    switch (arenaId) {
    case 6:
        PSR_SetShadowVolumeIntensity(0x34);
        PSR_SetShadowVolumeColour(0x24, 0, 0x2E);
        break;
    case 3:
        PSR_SetShadowVolumeIntensity(0x5A);
        PSR_SetShadowVolumeColour(0x3C, 0xC, 0xF);
        break;
    case 9:
        PSR_SetShadowVolumeIntensity(0x44);
        PSR_SetShadowVolumeColour(0x24, 0, 0x33);
        break;
    case 7:
        PSR_SetShadowVolumeIntensity(0x56);
        PSR_SetShadowVolumeColour(0x18, 0, 0x27);
        break;
    case 4:
        PSR_SetShadowVolumeIntensity(0x56);
        PSR_SetShadowVolumeColour(0x80, 0, 0);
        PSR_SetShadowVolumeMode(2);
        break;
    case 0xB:
        PSR_SetShadowVolumeIntensity(0x3C);
        PSR_SetShadowVolumeColour(0x1C, 0, 0x26);
        break;
    default:
        PSR_SetShadowVolumeIntensity(0x40);
        PSR_SetShadowVolumeColour(0, 0, 0);
        break;
    }
}

// 9. 0x8002FC74 (900 bytes)
void func_8002FC74(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;

    u32 count1 = *(u32 *)(this_ + 0x204C);
    u8 *src1 = *(u8 **)(this_ + 0x2054);
    u32 *arr1 = (u32 *)(this_ + 0x1DA8);
    for (u8 i = 0; i < (u8)count1; i++) {
        func_800AE684(this_ + 0x201C, src1, arr1[i]);
        arr1[i]++;
        if (arr1[i] == *(u32 *)(src1 + 8)) {
            arr1[i] = *(u32 *)(src1 + 4);
        }
        src1 += 0x20;
    }

    u32 count2 = *(u32 *)(this_ + 0x2090);
    u8 *src2 = *(u8 **)(this_ + 0x2098);
    u32 *arr2 = (u32 *)(this_ + 0x1EB0);
    for (u8 i = 0; i < (u8)count2; i++) {
        func_800AE684(this_ + 0x2060, src2, arr2[i]);
        arr2[i]++;
        if (arr2[i] == *(u32 *)(src2 + 8)) {
            arr2[i] = *(u32 *)(src2 + 4);
        }
        src2 += 0x20;
    }

    u32 count3 = *(u32 *)(this_ + 0x20D4);
    u8 *src3 = *(u8 **)(this_ + 0x20DC);
    u32 *arr3 = (u32 *)(this_ + 0x1F30);
    for (u8 i = 0; i < (u8)count3; i++) {
        func_800AE684(this_ + 0x20A4, src3, arr3[i]);
        arr3[i]++;
        if (arr3[i] == *(u32 *)(src3 + 8)) {
            arr3[i] = *(u32 *)(src3 + 4);
        }
        src3 += 0x20;
    }

    u32 count4 = *(u32 *)(this_ + 0x2118);
    u8 *src4 = *(u8 **)(this_ + 0x2120);
    u32 *arr4 = (u32 *)(this_ + 0x1FB0);
    for (u8 i = 0; i < (u8)count4; i++) {
        func_800AE684(this_ + 0x20E8, src4, arr4[i]);
        arr4[i]++;
        if (arr4[i] == *(u32 *)(src4 + 8)) {
            arr4[i] = *(u32 *)(src4 + 4);
        }
        src4 += 0x20;
    }

    u32 count5 = *(u32 *)(this_ + 0x2050);
    u8 *src5 = *(u8 **)(this_ + 0x205C);
    u32 *arr5 = (u32 *)(this_ + 0x1CE0);
    for (u8 i = 0; i < (u8)count5; i++) {
        func_800AE6F4(this_ + 0x201C, src5, arr5[i]);
        arr5[i]++;
        if (arr5[i] == *(u32 *)(src5 + 8)) {
            arr5[i] = *(u32 *)(src5 + 4);
        }
        src5 += 0x20;
    }

    u32 count6 = *(u32 *)(this_ + 0x2094);
    u8 *src6 = *(u8 **)(this_ + 0x20A0);
    u32 *arr6 = (u32 *)(this_ + 0x1E70);
    for (u8 i = 0; i < (u8)count6; i++) {
        func_800AE6F4(this_ + 0x2060, src6, arr6[i]);
        arr6[i]++;
        if (arr6[i] == *(u32 *)(src6 + 8)) {
            arr6[i] = *(u32 *)(src6 + 4);
        }
        src6 += 0x20;
    }

    u32 count7 = *(u32 *)(this_ + 0x20D8);
    u8 *src7 = *(u8 **)(this_ + 0x20E4);
    u32 *arr7 = (u32 *)(this_ + 0x1EF0);
    for (u8 i = 0; i < (u8)count7; i++) {
        func_800AE6F4(this_ + 0x20A4, src7, arr7[i]);
        arr7[i]++;
        if (arr7[i] == *(u32 *)(src7 + 8)) {
            arr7[i] = *(u32 *)(src7 + 4);
        }
        src7 += 0x20;
    }

    u32 count8 = *(u32 *)(this_ + 0x211C);
    u8 *src8 = *(u8 **)(this_ + 0x2128);
    u32 *arr8 = (u32 *)(this_ + 0x1F70);
    for (u8 i = 0; i < (u8)count8; i++) {
        func_800AE6F4(this_ + 0x20E8, src8, arr8[i]);
        arr8[i]++;
        if (arr8[i] == *(u32 *)(src8 + 8)) {
            arr8[i] = *(u32 *)(src8 + 4);
        }
        src8 += 0x20;
    }

    func_8002C1A0(this_);
    ProcessWeakTerrain__12CWeakTerrain(this_ + 0x16C4);
    func_8002EDA8(this_);
    func_80031FBC(this_);
    ProcessPropGenerators__12CEnvironment(this_);
    ProcessWeaponGenerators__12CEnvironment(this_);
    ProcessMysteryGeneration__12CEnvironment(this_);
}

// 10. 0x80030E64 (1020 bytes)
void DestroyObject__12CEnvironmentUcUcb(void *this_ptr, u8 objIdx, u8 destroyType, bool param_4) {
    if (objIdx > 0x31) return;

    u8 *this_ = (u8 *)this_ptr;
    u8 *obj = this_ + 0x22AC + (u32)objIdx * 0x1BB0;
    void (*callback)(void *) = *(void (**)(void *))(this_ + 0x3E44 + (u32)objIdx * 0x1BB0);
    if (callback != 0) {
        callback(obj + 0x1B6C);
    }

    if (destroyType == 8 && *(u8 *)(*(u8 **)(obj + 0x1B94) + 0x80) == 0) {
        destroyType = 0xA;
    }

    if (destroyType == 0xC) {
        DeactivateObject__12CEnvironmentUc(this_, objIdx);
        return;
    }

    if (destroyType == 0xA) {
        obj[0x1BA4] = 0xA;
        *(f32 *)(obj + 0x1B60) = DUN_frand__Fv() * 2.0f;
        *(f32 *)(obj + 0x1B64) = 2.0f;
        *(f32 *)(obj + 0x1B68) = DUN_frand__Fv() * 2.0f;

        if (obj[0x1BA7] != 1 || param_4 != 0) {
            u8 *gameGlob = *(u8 **)0x801A5B44;
            s16 sfxId = *(s16 *)(*(u8 **)(obj + 0x1B94) + 0x74);
            void *audio = *(void **)(gameGlob + 0x2D894);
            u32 dummy[4];
            StartLevelSound__6CAudioi(dummy, audio, (s32)sfxId);
            func_8007c2f0(dummy);
        }
        return;
    }

    if (destroyType == 0xB) {
        obj[0x1BA4] = 0xB;
        *(f32 *)(obj + 0x1B68) = 0.0f;
        *(f32 *)(obj + 0x1B60) = 0.0f;
        *(f32 *)(obj + 0x1B64) = 0.0f;
        return;
    }

    if (destroyType != 8 && destroyType != 0xD) {
        return;
    }

    obj[0x1BA4] = destroyType;
    *(u32 *)(obj + 0x1BA0) = 0;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *match = *(u8 **)(gameGlob + 0x518);
    u8 arenaId = match[0x5BD];
    u8 *modelInfo = *(u8 **)(obj + 0x1B94);

    bool playSfx = param_4;
    if (arenaId == 4 && modelInfo[0x85] == 0) {
        playSfx = true;
    } else if (arenaId == 0xC && modelInfo[0x85] == 2) {
        playSfx = true;
    } else if (arenaId == 7 && modelInfo[0x85] == 6) {
        playSfx = true;
    } else if (arenaId == 8 && modelInfo[0x85] == 9) {
        playSfx = true;
    }

    if (obj[0x1BA7] != 1 || playSfx) {
        s16 sfxId = *(s16 *)(modelInfo + 0x74);
        void *audio = *(void **)(gameGlob + 0x2D894);
        u32 dummy[4];
        StartLevelSound__6CAudioi(dummy, audio, (s32)sfxId);
        func_8007c2f0(dummy);
    }

    u8 debrisCount = (destroyType == 8) ? modelInfo[0x80] : modelInfo[0x81];
    for (u8 i = 0; i < debrisCount; i++) {
        *(Vec3F *)(obj + 0x19B0 + i * 12) = *(Vec3F *)(obj + 0x1B6C);
        *(f32 *)(obj + 0x1A40 + i * 12) = 0.0f;
        *(f32 *)(obj + 0x1A44 + i * 12) = 0.0f;
        *(f32 *)(obj + 0x1A48 + i * 12) = 0.0f;

        *(f32 *)(obj + 0x1AD0 + i * 12) = DUN_frand__Fv() * 7.0f;
        *(f32 *)(obj + 0x1AD4 + i * 12) = 0.0f;
        *(f32 *)(obj + 0x1AD8 + i * 12) = DUN_frand__Fv() * 7.0f;

        f32 spd = DUN_frand__Fv() * 4.0f + 2.0f;
        s32 deg1 = DUN_RandomNumber__Fii(0, 0x167);
        s32 deg2 = DUN_RandomNumber__Fii(0x23, 0x55);
        f32 rad1 = (f32)deg1 / 180.0f * 3.14159274f;
        f32 rad2 = (f32)deg2 / 180.0f * 3.14159274f;

        f32 vx = sinf(rad1);
        f32 vy = spd * sinf(rad2);
        f32 vz = cosf(rad1);

        *(f32 *)(obj + 0x1920 + i * 12) = vx;
        *(f32 *)(obj + 0x1924 + i * 12) = vy;
        *(f32 *)(obj + 0x1928 + i * 12) = vz;
    }
}

u8 AddControlPoint__7CCameraP5Vec3FT1b(void *cam, Vec3F *pt, Vec3F *pt2, bool flag);
void SetRotation__10CRotMatrixG5Vec3Ff(void *rotMtx, Vec3F rot, f32 unused);
void MATHS_SetPSRMtxFromCRotMtx__FP10PSR_MATRIXP10CRotMatrix(void *dst, void *rotMtx);
void ConstructObjectColTri__12CEnvironmentP6OBJECTP5Vec3FT2(void *env, void *obj, Vec3F *p1, Vec3F *p2);
void MISC_InitialiseShadow__FP13SIMPLE_SHADOWUcfff(void *shadow, u8 type, f32 f1, f32 f2, f32 f3);
void StartGenericSound__6CAudioi(void *out, void *audio, s32 sfxId);
void CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(void *sfx, u32 type, Vec3F *pos, f32 scale, u8 p4, PSR_MATRIX *mtx, u8 p6, void *p7);
f32 sqrtf(f32);
void MATHS_VectorNormalise__FP5Vec3F(Vec3F *v);
void func_8007B9F8(void *p1, void *p2);
void func_80056570(void *p1);
void func_800700AC(void *p1);
void StopEvent__6CAudioPv(void *p1, void *p2);
void musunk_FUN_8007c274(void *p1);
u32 AUD_EventInstanceActive(void *p1);
void func_8002B654(void *cam);
f32 func_80080EC4(f32 y, f32 x);
u32 func_8002A6A8(void *cam);
void func_8002BDA0(void *cam);
void CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21(PSR_MATRIX *mtx, Vec3F *pos, Vec3F *lookat, Vec3F *up);
void MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20(PSR_MATRIX *dst, PSR_MATRIX *m1, PSR_MATRIX *m2);
void *memcpy(void *dst, const void *src, u32 size);

// 16. 0x80030768 (1688 bytes)
s32 ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc(
    void *this_ptr, u8 objType, u8 category, Vec3F *pos, Vec3F *rot, void (*callback)(Vec3F *), u8 param_7)
{
    u8 *this_ = (u8 *)this_ptr;
    u32 offset = (u32)objType * 0x6C;

    u8 *categoryTables[5];
    categoryTables[0] = this_ + 0x58B10 + offset;
    categoryTables[1] = this_ + 0x58F48 + offset;
    categoryTables[2] = this_ + 0x59380 + offset;
    categoryTables[3] = this_ + 0x5959C + offset;
    categoryTables[4] = this_ + 0x597B8 + offset;

    s32 foundIdx = -1;
    for (u32 i = 0; i < 50; i++) {
        u8 *obj = this_ + 0x22AC + i * 0x1BB0;
        if (obj[0x1BA4] == 0) {
            foundIdx = (s32)(s8)i;
            obj[0x1BA7] = category;
            *(Vec3F *)(obj + 0x1B6C) = *pos;

            if (rot != 0) {
                *(Vec3F *)(obj + 0x1B78) = *rot;
            } else {
                *(f32 *)(obj + 0x1B78) = 0.0f;
                *(f32 *)(obj + 0x1B7C) = 0.0f;
                *(f32 *)(obj + 0x1B80) = 0.0f;
            }

            obj[0x1BAA] = 0x63;
            obj[0x1BAB] = 0;
            obj[0x1BA6] = 0;
            *(u32 *)(obj + 0x1BA0) = 0;
            obj[0x1BA8] = objType;
            *(void (**)(Vec3F *))(obj + 0x1B98) = callback;

            u8 *pInfo = categoryTables[category];
            *(u8 **)(obj + 0x1B90) = pInfo;

            u8 *modelInfo = *(u8 **)(this_ + 0x58B0C) + (u32)pInfo[0x68] * 0x88;
            *(u8 **)(obj + 0x1B94) = modelInfo;

            if (*(u32 *)(modelInfo + 0x70) != 0 || modelInfo[0x7B] != 9) {
                u8 *gameGlob = *(u8 **)0x801A5B44;
                void *cam = *(void **)(gameGlob + 0x2D878);
                obj[0x1BAE] = AddControlPoint__7CCameraP5Vec3FT1b(cam, (Vec3F *)(obj + 0x1B6C), (Vec3F *)(obj + 0x1B6C), 1);
            } else {
                obj[0x1BAE] = 0xC7;
            }

            if (param_7 == 1) {
                obj[0x1BA4] = 1;
                obj[0x1BAC] = 0;
            } else if (param_7 == 2) {
                obj[0x1BAD] = 0;
                obj[0x1BAC] = 0x7F;
                obj[0x1BA4] = 2;
                u8 *gameGlob = *(u8 **)0x801A5B44;
                void *sfx = *(void **)(gameGlob + 0x2D888);
                u32 sfxMode = (*(u32 *)(modelInfo + 0x70) != 0) ? 2 : 0;
                CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(sfx, 0x27, pos, 1.0f, 0, 0, sfxMode, 0);
            } else {
                obj[0x1BA4] = 3;
                obj[0x1BAC] = 0x7F;
            }

            if (category == 2) {
                if (modelInfo[0x7B] == 6) {
                    u8 *gameGlob = *(u8 **)0x801A5B44;
                    void *audio = *(void **)(gameGlob + 0x2D894);
                    u32 dummy[4];
                    StartGenericSound__6CAudioi(dummy, audio, 0x10);
                    func_8007c2f0(dummy);
                }
            } else if (category != 3) {
                u8 *gameGlob = *(u8 **)0x801A5B44;
                void *audio = *(void **)(gameGlob + 0x2D894);
                u32 dummy[4];
                StartGenericSound__6CAudioi(dummy, audio, 0xB);
                func_8007c2f0(dummy);
            }

            *(f32 *)(obj + 0x1B70) += (f32)(s8)modelInfo[0x7D];

            u8 *gdsObjs = *(u8 **)(this_ + 0x20F0);
            memcpy(obj + 0x750, gdsObjs + *(u32 *)pInfo * 0x9C, 0x9C);

            if (*(s32 *)(pInfo + 4) != -1) {
                memcpy(obj + 0x7EC, gdsObjs + *(s32 *)(pInfo + 4) * 0x9C, 0x9C);
            }

            u8 count0 = modelInfo[0x80];
            for (u8 d = 0; d < count0; d++) {
                u32 mIdx = *(u32 *)(pInfo + 8 + (u32)d * 4);
                memcpy(obj + (u32)d * 0x9C, gdsObjs + mIdx * 0x9C, 0x9C);
            }

            u8 count1 = modelInfo[0x81];
            for (u8 d = 0; d < count1; d++) {
                u32 mIdx = *(u32 *)(pInfo + 0x38 + (u32)d * 4);
                memcpy(obj + 0x888 + (u32)d * 0x9C, gdsObjs + mIdx * 0x9C, 0x9C);
            }

            Vec3F rotVal;
            rotVal.x = 0.0f;
            rotVal.y = 0.0f;
            rotVal.z = 0.0f;
            if (rot != 0) {
                rotVal = *rot;
            }

            u8 rotMtx[0x40];
            SetRotation__10CRotMatrixG5Vec3Ff(rotMtx, rotVal, 1.0f);
            MATHS_SetPSRMtxFromCRotMtx__FP10PSR_MATRIXP10CRotMatrix(obj + 0x1018, rotMtx);
            ConstructObjectColTri__12CEnvironmentP6OBJECTP5Vec3FT2(this_, obj, pos, &rotVal);
            MISC_InitialiseShadow__FP13SIMPLE_SHADOWUcfff(obj + 0x1058, 4, (f32)modelInfo[0x7C], 1.0f, 1.0f);
            break;
        }
    }
    return foundIdx;
}

// 11. 0x8002DEB0 (1028 bytes)
void func_8002DEB0(void *this_ptr, Vec3F *pos, u32 count) {
    u8 *this_ = (u8 *)this_ptr;
    if (this_[0x2017] == 0) return;

    u32 activeCount = 0;
    for (u32 i = 0; i < 50; i++) {
        if (this_[0x3E50 + i * 0x1BB0] != 0) {
            u8 *modelInfo = *(u8 **)(this_ + 0x3E40 + i * 0x1BB0);
            if (modelInfo[0x7B] == 5) {
                activeCount = (activeCount + 1) & 0xFF;
            }
        }
    }

    if (activeCount > 3) return;
    u32 avail = (4 - activeCount) & 0xFF;
    if (count > avail) count = avail;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *plyr = *(u8 **)(gameGlob + 0x4F8);
    f32 targetX = (*(f32 *)(plyr + 0) + *(f32 *)(plyr + 0xC)) * 0.5f;
    f32 targetZ = (*(f32 *)(plyr + 8) + *(f32 *)(plyr + 0x14)) * 0.5f;

    f32 dx = targetX - pos->x;
    f32 dz = targetZ - pos->z;
    f32 dist = sqrtf(dx * dx + dz * dz);

    if (dist < 50.0f) {
        s32 baseAngle = DUN_RandomNumber__Fii(0, 0x167);
        for (u32 i = 0; i < count; i++) {
            s32 idx = ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc(this_, 0, 2, pos, 0, 0, 3);
            if (idx != -1) {
                u8 *obj = this_ + 0x22AC + idx * 0x1BB0;
                obj[0x1BA4] = 7;
                obj[0x1BAD] = 0;
                s32 angleOffset = DUN_RandomNumber__Fii(0x2D, 0x5A);
                f32 totalAngle = (f32)(baseAngle + angleOffset);
                f32 spd = DUN_frand__Fv() * 6.0f + 2.0f;
                f32 rad = totalAngle / 180.0f * 3.14159274f;
                *(f32 *)(obj + 0x1B60) = spd * sinf(rad);
                *(f32 *)(obj + 0x1B64) = DUN_frand__Fv() * 4.0f + 2.0f;
                *(f32 *)(obj + 0x1B68) = spd * cosf(rad);
            }
        }
    } else {
        for (u32 i = 0; i < count; i++) {
            Vec3F dir;
            dir.x = targetX - pos->x;
            dir.z = targetZ - pos->z;
            s32 idx = ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc(this_, 0, 2, pos, 0, 0, 3);
            if (idx != -1) {
                u8 *obj = this_ + 0x22AC + idx * 0x1BB0;
                obj[0x1BA4] = 7;
                obj[0x1BAD] = 0;
                s32 ang = DUN_RandomNumber__Fii(-0x2D, 0x2D);
                f32 rad = (f32)ang / 180.0f * 3.14159274f;
                f32 s = sinf(rad);
                f32 c = cosf(rad);
                f32 spd = DUN_frand__Fv() * 6.0f + 2.0f;
                f32 nx = (dir.x / dist) * spd;
                f32 nz = (dir.z / dist) * spd;
                *(f32 *)(obj + 0x1B60) = nx * c + nz * s;
                *(f32 *)(obj + 0x1B64) = DUN_frand__Fv() * 4.0f + 2.0f;
                *(f32 *)(obj + 0x1B68) = nz * c - nx * s;
            }
        }
    }
}

// 12. 0x8002AEBC (1068 bytes)
void SetLookatPoint__7CCamera(void *cam_ptr) {
    u8 *cam = (u8 *)cam_ptr;
    u8 mode = cam[0x245];

    if (mode == 0) {
        *(f32 *)(cam + 0x220) = *(f32 *)(cam + 0x218);
        *(f32 *)(cam + 0x224) = 100.0f;
        *(f32 *)(cam + 0x21C) = 100.0f;
    } else if (mode == 1) {
        for (u32 i = 0; i < 12; i++) {
            u8 *pt = cam + i * 0x28;
            if ((pt[0x25] & 2) != 0) {
                u8 ptIdx = pt[0x24];
                u8 *ptData = pt + ptIdx * 12 + 8;
                *(f32 *)(cam + 0x21C) = *(f32 *)(ptData + 0);
                *(f32 *)(cam + 0x220) = *(f32 *)(ptData + 4) + *(f32 *)(cam + 0x218);
                *(f32 *)(cam + 0x224) = *(f32 *)(ptData + 8);
            }
        }
    } else {
        f32 factor = (f32)(mode - 1);
        f32 invFactor = 1.0f / factor;
        f32 minX = 500.0f;
        f32 maxX = 0.0f;

        *(f32 *)(cam + 0x220) = *(f32 *)(cam + 0x218);
        *(f32 *)(cam + 0x21C) = 0.0f;
        *(f32 *)(cam + 0x224) = 0.0f;

        for (u32 i = 0; i < 12; i++) {
            u8 *pt = cam + i * 0x28;
            if ((pt[0x25] & 2) != 0) {
                f32 weight;
                if (*(u32 *)(cam + 0x24C) == 0) {
                    weight = (*(f32 *)(cam + 0x200) - *(f32 *)(pt + 0x20)) / *(f32 *)(cam + 0x200) / factor;
                } else {
                    weight = invFactor;
                }

                u8 ptIdx = pt[0x24];
                u8 *ptData = pt + ptIdx * 12 + 8;
                f32 px = *(f32 *)(ptData + 0);
                f32 py = *(f32 *)(ptData + 4);
                f32 pz = *(f32 *)(ptData + 8);

                *(f32 *)(cam + 0x21C) += px * weight;
                *(f32 *)(cam + 0x220) += py * weight;
                *(f32 *)(cam + 0x224) += pz * weight;

                if (py < minX) minX = py;
                if (py > maxX) maxX = py;
            }
            *(f32 *)(cam + 0x220) = (f32)cam[0x245] * (minX + maxX) * 0.5f;
        }

        u8 *gameGlob = *(u8 **)0x801A5B44;
        u8 *match = *(u8 **)(gameGlob + 0x518);
        f32 divisor = (match[0x5BD] == 6) ? 200.0f : 100.0f;
        *(f32 *)(cam + 0x220) -= (minX * minX) / divisor;
    }

    if (*(s16 *)(cam + 0x20C) > 0) {
        *(s16 *)(cam + 0x20C) -= 1;
    }
    if (*(u32 *)0x801740E8 == 0) {
        *(s16 *)(cam + 0x20C) = 1;
    }

    if (*(u32 *)(cam + 0x24C) == 0 && *(s16 *)(cam + 0x20C) == 0) {
        f32 f11 = *(f32 *)(cam + 0x214);
        f32 f10 = *(f32 *)(cam + 0x210);
        f32 offY = *(f32 *)(cam + 0x2BC) * f11;
        f32 offX = *(f32 *)(cam + 0x2AC) * f11;
        f32 offZ = *(f32 *)(cam + 0x2CC) * f11;

        *(f32 *)(cam + 0x220) = offY + *(f32 *)(cam + 0x220) + f10;
        *(f32 *)(cam + 0x21C) += offX;
        *(f32 *)(cam + 0x224) += offZ;

        *(f32 *)(cam + 0x214) *= 0.75f;
        *(f32 *)(cam + 0x210) *= 0.75f;
    } else {
        *(f32 *)(cam + 0x210) = 0.0f;
        *(f32 *)(cam + 0x214) = 0.0f;
    }

    if (*(u32 *)(cam + 0x24C) != 0) {
        *(Vec3F *)(cam + 0x2EC) = *(Vec3F *)(cam + 0x21C);
        *(u32 *)(cam + 0x24C) = 0;
    } else {
        Vec3F delta;
        delta.x = *(f32 *)(cam + 0x21C) - *(f32 *)(cam + 0x2EC);
        delta.y = *(f32 *)(cam + 0x220) - *(f32 *)(cam + 0x2F0);
        delta.z = *(f32 *)(cam + 0x224) - *(f32 *)(cam + 0x2F4);
        f32 len = MATHS_VectorMagnitude__FP5Vec3F(&delta);

        f32 stepX = delta.x / 10.0f;
        f32 stepY = delta.y / 10.0f;
        f32 stepZ = delta.z / 10.0f;

        if (len > 0.2f) {
            *(f32 *)(cam + 0x2EC) += stepX;
            *(f32 *)(cam + 0x2F0) += stepY;
            *(f32 *)(cam + 0x2F4) += stepZ;
        } else {
            *(Vec3F *)(cam + 0x2EC) = *(Vec3F *)(cam + 0x21C);
        }
    }
}

// 13. 0x8002E4B8 (1076 bytes)
void ResetFlamers__8CHazardsUc(void *this_ptr, u8 arenaId) {
    u8 *this_ = (u8 *)this_ptr;
    u8 count;
    u8 *table;

    switch (arenaId) {
    case 1: count = 5; table = (u8 *)0x80174420; break;
    case 0: count = 8; table = (u8 *)0x801744D4; break;
    case 4: count = 4; table = (u8 *)0x801745F4; break;
    case 2: count = 6; table = (u8 *)0x80174684; break;
    case 3: count = 6; table = (u8 *)0x8017475C; break;
    case 8: count = 7; table = (u8 *)0x80174834; break;
    case 7: count = 5; table = (u8 *)0x80174930; break;
    case 5: count = 0xD; table = (u8 *)0x801749E4; break;
    case 0xC: count = 6; table = (u8 *)0x80174BB8; break;
    default: count = 4; table = (u8 *)0x80174C90; break;
    }

    this_[0x16C0] = count;
    for (u32 i = 0; i < count; i++) {
        *(u8 **)(this_ + 0x18C + i * 0x1A0) = table;
        u8 *flamer = this_ + 0x168 + i * 0x1A0;
        *(Vec3F *)(flamer + 0) = *(Vec3F *)(table + 0);
        *(f32 *)(this_ + 0x190 + i * 0x1A0) = 0.0f;
        *(u32 *)(this_ + 0x188 + i * 0x1A0) = *(u32 *)(table + 0x18);
        *(u16 *)(flamer + 0x30) = 0;
        u8 type = table[0x20];
        flamer[0x35] = type;

        Vec3F dir;
        if (type == 4) {
            dir.x = *(f32 *)(table + 0xC) - *(f32 *)(table + 0);
            dir.y = *(f32 *)(table + 0x10) - *(f32 *)(table + 4);
            dir.z = *(f32 *)(table + 0x14) - *(f32 *)(table + 8);
            MATHS_VectorNormalise__FP5Vec3F(&dir);
            *(Vec3F *)(flamer + 0xC) = dir;
        } else {
            *(Vec3F *)(flamer + 0xC) = *(Vec3F *)(table + 0xC);
            dir = *(Vec3F *)(flamer + 0xC);
        }

        *(u32 *)(this_ + 0x194 + i * 0x1A0) = *(u32 *)(table + 0x1C);
        flamer[0x32] = 0;
        flamer[0x33] = 0;
        flamer[0x34] = table[0x21];

        u8 *info = *(u8 **)(this_ + 0x188 + i * 0x1A0);
        u8 segCount = info[0x78];
        Vec3F curPos = *(Vec3F *)(flamer + 0);

        for (u32 s = 0; s < segCount; s++) {
            *(u32 *)(this_ + 0x12C + s * 4 + i * 0x1A0) = 0;
            f32 segDist = *(f32 *)(info + s * 4);
            if (s != 0) {
                f32 prevDist = *(f32 *)(info + (s - 1) * 4);
                f32 d = segDist + prevDist;
                curPos.x += dir.x * d;
                curPos.y += dir.y * d;
                curPos.z += dir.z * d;
            }
            *(Vec3F *)(this_ + 8 + s * 0x14 + i * 0x1A0) = curPos;
            *(f32 *)(this_ + 4 + s * 0x14 + i * 0x1A0) = segDist;
        }

        if (flamer[0x34] == 3) {
            for (u32 s = 0; s < segCount; s++) {
                *(u32 *)(this_ + 0x12C + s * 4 + i * 0x1A0) = 1;
                *(f32 *)(this_ + 0x190 + i * 0x1A0) += *(f32 *)(info + s * 4) * 2.0f;
            }
            if (flamer[0x35] != 8) {
                u8 *gameGlob = *(u8 **)0x801A5B44;
                void *sfx = *(void **)(gameGlob + 0x2D888);
                CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(sfx, 9, 0, 1.0f, 0x18, (PSR_MATRIX *)(flamer + 0), 0, 0);
            }
        }

        u8 *gameGlob = *(u8 **)0x801A5B44;
        void *audio = *(void **)(gameGlob + 0x2D894);
        func_8007B9F8(audio, this_ + 0x180 + i * 0x1A0);

        table += 0x24;
    }
}

// 14. 0x8002EDA8 (1420 bytes)
void func_8002EDA8(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    u8 count = this_[0x16C0];

    for (u32 i = 0; i < count; i++) {
        u8 *flamer = this_ + 0x168 + i * 0x1A0;
        u8 state = flamer[0x34]; // offset 0x19C

        if (state == 0) {
            u8 *delayTable = *(u8 **)(this_ + 0x194 + i * 0x1A0);
            if (delayTable != 0) {
                *(u16 *)(flamer + 0x30) += 1;
                u8 stepIdx = flamer[0x32];
                u16 delay = *(u16 *)(delayTable + stepIdx * 2);

                u8 *gameGlob = *(u8 **)0x801A5B44;
                u8 *match = *(u8 **)(gameGlob + 0x518);
                u32 canFire = 1;
                if (match[0x5BD] == 1) {
                    u8 *p11 = *(u8 **)(gameGlob + 0x2D880);
                    canFire = (p11[0xE8] == 0) ? 1 : 0;
                }

                if (delay == 0x2706) {
                    flamer[0x32] = 0;
                } else if (delay == 0x2707) {
                    flamer[0x34] = 5;
                } else if (*(u16 *)(flamer + 0x30) >= delay && canFire != 0) {
                    flamer[0x34] = 2;
                    u8 type = flamer[0x35];
                    if (type == 4) {
                        if (match[0x5BD] == 7) {
                            void *sfx = *(void **)(gameGlob + 0x2D888);
                            func_80056570(sfx);
                        } else if (match[0x5BD] == 8) {
                            u32 r31 = 1;
                            if (i == 2) {
                                void *obj = *(void **)(gameGlob + 0x2D880);
                                r31 = 0;
                                func_800700AC(obj);
                            }
                            void *sfx = *(void **)(gameGlob + 0x2D888);
                            u8 *gds = *(u8 **)(this_ + 0x18C + i * 0x1A0);
                            CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(sfx, 0x2B, (Vec3F *)(flamer + 0), 1.0f, 0, (PSR_MATRIX *)(this_ + 0x180 + i * 0x1A0), 0, (void *)r31);
                            void *audio = *(void **)(gameGlob + 0x2D894);
                            Vec3F soundPos;
                            StartLevelSound__6CAudioi(&soundPos, audio, 8);
                            func_8007C274(this_ + 0x180 + i * 0x1A0, &soundPos);
                            func_8007C2F0(&soundPos);
                        }
                    } else {
                        void *sfx = *(void **)(gameGlob + 0x2D888);
                        CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(sfx, 9, 0, 1.0f, 0x18, (PSR_MATRIX *)(flamer + 0), 0, 0);
                    }
                    *(u16 *)(flamer + 0x30) = 0;
                    flamer[0x32] += 1;
                    u8 arena = match[0x5BD];
                    s32 sfxId = -1;
                    if (arena == 1) {
                        sfxId = 5;
                    } else if (arena == 3) {
                        sfxId = 0x15;
                    } else if (arena == 0 || arena == 2 || arena == 4) {
                        sfxId = 4;
                    }
                    if (sfxId != -1) {
                        void *audio = *(void **)(gameGlob + 0x2D894);
                        Vec3F soundPos;
                        StartLevelSound__6CAudioi(&soundPos, audio, sfxId);
                        func_8007C2F0(&soundPos);
                    }
                }
            }
        } else if (state == 2) {
            *(u16 *)(flamer + 0x30) += 1;
            u8 segIdx = flamer[0x33];
            u8 *info = *(u8 **)(this_ + 0x188 + i * 0x1A0);
            u32 segCount = info[0x78];
            *(u32 *)(this_ + 0x12C + segIdx * 4 + i * 0x1A0) = 1;
            u16 dur = *(u16 *)(info + 0x3C + segIdx * 2);
            if (dur == 0) {
                *(u16 *)(flamer + 0x30) = 0;
                flamer[0x33] = segCount - 1;
                for (u32 s = segIdx; s <= segCount - 1; s++) {
                    *(u32 *)(this_ + 0x12C + s * 4 + i * 0x1A0) = 1;
                }
            } else if (*(u16 *)(flamer + 0x30) >= dur) {
                flamer[0x33] += 1;
                *(u16 *)(flamer + 0x30) = 0;
                if (flamer[0x33] >= segCount) {
                    u8 type = flamer[0x35];
                    if (type == 2 || type == 5) {
                        flamer[0x34] = 3;
                    } else {
                        flamer[0x34] = 4;
                        flamer[0x33] = segCount - 1;
                    }
                }
            }
        } else if (state == 4) {
            *(u16 *)(flamer + 0x30) += 1;
            u8 segIdx = flamer[0x33];
            u8 *info = *(u8 **)(this_ + 0x188 + i * 0x1A0);
            u16 dur = *(u16 *)(info + 0x5A + segIdx * 2);
            if (dur == 0) {
                *(u16 *)(flamer + 0x30) = 0;
                flamer[0x33] = 0;
                flamer[0x34] = 0;
                void *audioObj = this_ + 0x180 + i * 0x1A0;
                if (func_8007C34C(audioObj) != 0) {
                    u8 *gameGlob = *(u8 **)0x801A5B44;
                    void *audio = *(void **)(gameGlob + 0x2D894);
                    StopEvent__6CAudioPv(audio, audioObj);
                }
                for (u32 s = 0; s <= segIdx; s++) {
                    *(u32 *)(this_ + 0x12C + s * 4 + i * 0x1A0) = 0;
                }
            } else if (*(u16 *)(flamer + 0x30) >= dur) {
                *(u16 *)(flamer + 0x30) = 0;
                *(u32 *)(this_ + 0x12C + segIdx * 4 + i * 0x1A0) = 0;
                if (flamer[0x33] != 0) {
                    flamer[0x33] -= 1;
                } else {
                    flamer[0x34] = 0;
                    flamer[0x33] = 0;
                    void *audioObj = this_ + 0x180 + i * 0x1A0;
                    if (func_8007C34C(audioObj) != 0) {
                        u8 *gameGlob = *(u8 **)0x801A5B44;
                        void *audio = *(void **)(gameGlob + 0x2D894);
                        StopEvent__6CAudioPv(audio, audioObj);
                    }
                }
            }
        }

        if (flamer[0x34] == 2 || flamer[0x34] == 4) {
            *(f32 *)(this_ + 0x190 + i * 0x1A0) = 0.0f;
            u8 *info = *(u8 **)(this_ + 0x188 + i * 0x1A0);
            u32 segCount = info[0x78];
            for (u32 s = 0; s < segCount; s++) {
                if (*(u32 *)(this_ + 0x12C + s * 4 + i * 0x1A0) != 0) {
                    *(f32 *)(this_ + 0x190 + i * 0x1A0) += *(f32 *)(info + s * 4) * 2.0f;
                }
            }
        }
    }
}

// 15. 0x8002B768 (1580 bytes)
void func_8002B768(void *cam_ptr) {
    u8 *cam = (u8 *)cam_ptr;
    *(f32 *)(cam + 0x200) = 0.0f;
    *(f32 *)(cam + 0x208) = 0.0f;
    *(f32 *)(cam + 0x218) = 0.0f;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 arenaId = *(u8 *)(gameGlob + 0x2D545);

    f32 f28, f29, f27;
    if (arenaId == 4 || arenaId == 9) {
        f28 = 70.0f;
        f29 = 0.2f;
        f27 = 0.85f;
    } else if (*(u32 *)(cam + 0x250) != 0) {
        f28 = 15.0f;
        f29 = 0.1f;
        f27 = 0.95f;
    } else {
        f28 = 45.0f;
        f29 = 0.1f;
        f27 = 0.95f;
    }

    func_8002B654(cam);
    if (cam[0x245] == 2) {
        func_8002B3BC(cam);
    }
    SetLookatPoint__7CCamera(cam);

    f32 angle = func_80080EC4(*(f32 *)(cam + 0x2EC), *(f32 *)(cam + 0x2F4));
    f32 f31 = (angle / 3.14159274f) * 180.0f;

    f32 curAngle = *(f32 *)(cam + 0x204);
    f32 targetAngle = *(f32 *)(cam + 0x208);
    if (curAngle > targetAngle) {
        curAngle -= 1.0f;
        if (curAngle < targetAngle) curAngle = targetAngle;
        *(f32 *)(cam + 0x204) = curAngle;
    } else if (curAngle < targetAngle) {
        curAngle += 1.0f;
        if (curAngle > targetAngle) curAngle = targetAngle;
        *(f32 *)(cam + 0x204) = curAngle;
    }

    f32 totalAngle = f31 + *(f32 *)(cam + 0x204);
    if (totalAngle < 0.0f) totalAngle = 0.0f;
    else if (totalAngle > 90.0f) totalAngle = 90.0f;

    u8 *match = *(u8 **)(gameGlob + 0x518);
    f32 f31_scaled;
    if (match[0x5BD] == 9) {
        f31_scaled = (totalAngle * 5.0f / 9.0f) + 20.0f;
    } else {
        f31_scaled = (totalAngle * 7.0f / 9.0f) + 10.0f;
    }

    f32 finalAngleRad = (f31_scaled / 180.0f) * 3.14159274f;

    u8 results[12];
    u32 resultCount = 0;
    u8 *p0 = cam;
    for (u32 i = 0; i < 12; i++) {
        if ((p0[0x25] & 1) != 0) {
            results[resultCount++] = func_8002A3B0(cam, i);
        }
        p0 += 0x28;
    }

    f32 dx = *(f32 *)(cam + 0x2F8) - *(f32 *)(cam + 0x2EC);
    f32 dz = *(f32 *)(cam + 0x300) - *(f32 *)(cam + 0x2F4);
    f32 dist = sqrtf(dx * dx + dz * dz);

    u32 hasTwo = 0;
    u8 cam244 = cam[0x244];
    for (u32 i = 0; i < cam244; i++) {
        if (results[i] == 2) {
            hasTwo = 1;
            break;
        }
    }
    if (*(u32 *)(cam + 0x248) == 1) {
        hasTwo = 1;
    }

    u32 hasNoZero = 1;
    for (u32 i = 0; i < cam244; i++) {
        if (results[i] == 0) {
            hasNoZero = 0;
            break;
        }
    }

    u32 r29_flag = 1;
    f32 f12 = f28 + *(f32 *)(cam + 0x310);
    if (hasTwo != 0 || dist < f12) {
        if (func_8002A6A8(cam) == 0) {
            f32 zoomSpd = *(f32 *)(cam + 0x1F8);
            if (zoomSpd < 3.0f) {
                zoomSpd += f29 / 1.3f;
                *(f32 *)(cam + 0x1F8) = zoomSpd;
                if (zoomSpd < 0.0f) {
                    zoomSpd += f29 + f29;
                    *(f32 *)(cam + 0x1F8) = zoomSpd;
                }
            }
            r29_flag = 0;
        }
    } else {
        if (hasNoZero != 0) {
            f32 zoomSpd = *(f32 *)(cam + 0x1F8);
            if (zoomSpd > -3.0f) {
                if (dist > f12 + 5.0f) {
                    zoomSpd -= f29;
                    *(f32 *)(cam + 0x1F8) = zoomSpd;
                    if (zoomSpd > 0.0f) {
                        zoomSpd -= f29 * 4.0f;
                        *(f32 *)(cam + 0x1F8) = zoomSpd;
                    }
                }
            }
            r29_flag = 0;
        }
    }

    if (dist < f28 + 50.0f + *(f32 *)(cam + 0x310)) {
        if (*(f32 *)(cam + 0x1F8) < 0.0f) {
            f32 f1 = (dist - (f28 + *(f32 *)(cam + 0x310))) / 50.0f;
            *(f32 *)(cam + 0x1F8) *= sqrtf(f1);
        }
    } else if (r29_flag != 0) {
        *(f32 *)(cam + 0x1F8) *= f27;
    }

    if (dist < f28 + *(f32 *)(cam + 0x310)) {
        if (*(f32 *)(cam + 0x1F8) <= 0.0f) {
            *(f32 *)(cam + 0x1F8) = 0.0f;
        }
    }

    u32 fps = *(u32 *)0x800FC960;
    f32 dt = 60.0f / (f32)fps;
    *(f32 *)(cam + 0x1FC) += *(f32 *)(cam + 0x1F8) * dt;

    *(f32 *)(cam + 0x2F8) = sinf(finalAngleRad) * *(f32 *)(cam + 0x1FC);
    *(f32 *)(cam + 0x300) = cosf(finalAngleRad) * *(f32 *)(cam + 0x1FC);

    f32 f1;
    if (match[0x5BD] == 3 || match[0x5BD] == 6 || match[0x5BD] == 0xB || match[0x5BD] == 4) {
        f1 = dist / 3.0f - 20.0f;
    } else {
        f1 = dist * 0.5f - 20.0f;
    }
    if (f1 < 5.0f) f1 = 5.0f;
    *(f32 *)(cam + 0x2FC) = *(f32 *)(cam + 0x2F0) + f1;

    func_8002A7C8(cam);
    func_8002AB78(cam);

    if (match[0x5BD] == 3) {
        func_8002BDA0(cam);
    }

    Vec3F upVec;
    upVec.x = *(f32 *)(cam + 0x1E8) + *(f32 *)(cam + 0x2EC);
    upVec.y = *(f32 *)(cam + 0x1EC) + *(f32 *)(cam + 0x2F0);
    upVec.z = *(f32 *)(cam + 0x1F0) + *(f32 *)(cam + 0x2F4);

    CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21(
        (PSR_MATRIX *)(cam + 0x2AC),
        (Vec3F *)(cam + 0x2F8),
        &upVec,
        (Vec3F *)(cam + 0x304));

    if (match[0x5BD] == 3) {
        MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20(
            (PSR_MATRIX *)(cam + 0x2AC),
            (PSR_MATRIX *)(cam + 0x268),
            (PSR_MATRIX *)(cam + 0x2AC));
    }
}
}
