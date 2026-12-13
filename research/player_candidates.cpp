#include "types.h"
#include "classes.h"
#include "research/collision_layout.h"
#include "research/player_layout.h"

extern "C" {

// Globals and data tables in baserom.dol
extern ResearchGameGlob *g_pGameGlob;
extern u32 u8FramesPerSecond;
extern f32 lbl_801A5C20;
extern f32 lbl_801A5C38;
extern u8 lbl_8017D468[];
extern char lbl_8017D51C[];
extern u16 lbl_8017D03C[];
extern u8 lbl_80174D20[];

extern f32 lbl_800F3E94;
extern f32 lbl_800F3E98;
extern f32 lbl_800F3E9C;
extern f32 lbl_800F3EA0;
extern f32 lbl_800F3EA4;
extern double lbl_800F3F18;
extern f32 lbl_800F3F20;
extern f32 lbl_800F3F24;
extern f32 lbl_800F3F28;
extern f32 lbl_800F3F2C;
extern f32 lbl_800F3F30;
extern f32 lbl_800F3F34;
extern f32 lbl_800F3F38;
extern f32 lbl_800F4038;
extern f32 lbl_800F403C;
extern f32 lbl_800F4064;
extern char lbl_800F410C[];
extern char lbl_800F4114[];
extern double lbl_800F4120;
extern f32 lbl_800F4128;
extern f32 lbl_800F412C;
extern f32 lbl_800F4130;
extern f32 lbl_800F41C4;
extern f32 lbl_800F41C8;
extern f32 lbl_800F41E8;
extern f32 lbl_800F41EC;
extern f32 lbl_800F3F54;
extern u16 lbl_800EECCA[];
extern f32 lbl_800F4094;
extern f32 lbl_800F4098;
extern f32 lbl_800F409C;
extern u8 lbl_8017EF83[];
extern u8 lbl_8017EFB4[];
extern f32 lbl_800F4148;
extern f32 lbl_800F414C;
extern f32 lbl_800F4150;
extern f32 lbl_800F4154;
extern f32 lbl_800F4158;
extern void *lbl_801A5C8C;
extern f32 lbl_801A5C90;
extern f32 lbl_800F47DC;
extern f32 lbl_800F47EC;
extern double lbl_800F47F0;
extern f32 lbl_800F47F8;
extern f32 lbl_800F47FC;
extern f32 lbl_800F4900;
extern f32 lbl_800F4904;
extern f32 lbl_800F4908;
extern double lbl_800F4910;
extern f32 lbl_800F4918;
extern double lbl_800F4920;
extern f32 lbl_800F4928;
extern f32 lbl_800F492C;
extern f32 lbl_800F4930;
extern f32 lbl_800F4934;
extern double lbl_800F4938;
extern f32 lbl_800F4940;
extern f32 lbl_800F4944;
extern f32 lbl_800F49E4;
extern u32 lbl_801A5BF8;
extern u8 lbl_8017F370[];
extern u32 lbl_8017F108;
extern f32 lbl_800F48FC;
extern double lbl_800F4960;
extern f32 lbl_800F4968;
extern f32 lbl_800F496C;
extern f32 lbl_800F4970;
extern f32 lbl_800F4974;
extern f32 lbl_800F4978;
extern double lbl_800F49B8;
extern f32 lbl_800F49C0;
extern f32 lbl_800F49F4;
extern u8 lbl_8017FA68[];
extern u8 lbl_80182001[];
extern u8 lbl_80182032[];
extern f32 lbl_800F4A34;
extern f32 lbl_800F4A5C;
extern f32 lbl_800F4A60;
extern double lbl_800F4A68;
extern f32 lbl_800F4A70;
extern f32 lbl_800F49C4;
extern double lbl_800F49C8;
extern f32 lbl_800F49D0;
extern f32 lbl_800F49D4;
extern f32 lbl_800F49D8;
extern f32 lbl_800F49DC;
extern f32 lbl_800F49E0;
extern u8 lbl_800F489C[];
extern f32 lbl_800F48A8;
extern f32 lbl_800F48AC;
extern f32 lbl_800F48B0;
extern f32 lbl_800F48D4;

/* Batch 8 Data Symbols */
extern f32 lbl_800F40EC;
extern u32 lbl_8017EFA4[];
extern f32 lbl_8017EFF0[];
extern u8 lbl_801AB980[];
extern f32 lbl_800F4174;
extern f32 lbl_800F4178;
extern f32 lbl_800F417C;
extern f32 lbl_800F4180;
extern f32 lbl_800F41A4;
extern f32 lbl_800F41A8;
extern f32 lbl_800F41AC;
extern f32 lbl_800F41B0;
extern u8 lbl_801A5C3C[];
extern f32 lbl_800F4024;
extern f32 lbl_800F4028;
extern f32 lbl_800F402C;
extern f32 lbl_800F4030;
extern f32 lbl_800F4034;
extern u8 lbl_8017E3E0[];
extern f32 lbl_800F4800;
extern f32 lbl_800F4804;
extern double lbl_800F4808;
extern f32 lbl_800F4810;
extern f32 lbl_800F4814;
extern u8 lbl_8017E4E8[];
extern double lbl_800F4A38;
extern f32 lbl_800F4A40;
extern f32 lbl_800F4A44;
extern f32 lbl_800F4A48;
extern f32 lbl_800F4A4C;
extern double lbl_800F4A50;
extern f32 lbl_800F4A58;
extern f32 lbl_800F4A74;
extern f32 lbl_800F4A78;
extern f32 lbl_8017E684[];
extern f32 lbl_8017E694[];
extern f32 lbl_800F4A7C;
extern f32 lbl_800F4A80;
extern f32 lbl_800F4948;
extern f32 lbl_800F494C;
extern f32 lbl_800F4950;
extern f32 lbl_800F4954;
extern f32 lbl_800F4958;
extern u8 lbl_801824E8[];

void Reset__12CCharacterAI(void *self);
void func_8007c2f0(void *handle);
f32 DUN_frand__Fv(void);

void func_8002AB00(void *pEnv, u32 halfFps, u32 unk, f32 f1);

// External functions
void *PSR_ReturnIndependentShaderFromID(void *self, const char *name);
void CHR_OverrideSkinnedCharacterShader(void *charInfo, const char *name, void *gds, void *shader, void *dst);
void CHR_UndoOverrideSkinnedCharacterShader(void *charInfo, void *src);
u16 CHR_ReturnNumberOfFrames(void *charInfo, u32 animIdx);
void *CHR_ReturnFrameConstructor(void *self, void *charInfo, u32 unk, void *buf58);
void CHR_FrameInterpolate(void *buf30, void *constructor);
void CHR_CalculateCharacterJoints(void *dst, void *charInfo, void *buf30, u16 unk);
void Reset__7CPlayer(CPlayer *self);
void func_80048318(void *self);
char *strcpy(char *dest, const char *src);
char *strcat(char *dest, const char *src);
void func_800427DC(void *p);
void Process__7CPlayer(void *self);

f32 MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0(Vec3F *a, Vec3F *b);
f32 sqrtf(f32 x);
f32 func_800065fc(void *pPad, u32 axis, u32 playerIdx);
u32 func_80006838(void *pPad, u32 btn, u32 playerIdx);
u32 func_8000685c(void *pPad, u32 btn, u32 playerIdx);
u32 func_80006894(void *pPad, u32 btn, u32 playerIdx);
u32 func_8000687c(void *pPad, u32 btn, u32 playerIdx);
void func_8007b7f4(void *handle, void *pAudio, u32 soundId);
void func_8006af90(void *pCamera, u8 playerIdx);
s32 func_8003c0ac(void *self, u32 unk);
void DamagePlayer__12CPlayerStatsfb(void *self, f32 damage, u32 b);
void ThrowOtherPlayer__13CPlayerObjectP5Vec3Ffb(void *self, Vec3F *pos, f32 f, u32 b);
void func_80072570(void *pCamera, void *player);
void func_80030e64(void *pEnv, u8 carriedType, u32 a, u32 b);
void func_80031e44(void *pEnv, u8 carriedType, void *pos);
void func_80040bd8(void *p);
void func_800488a4(void *self);
void func_800496f8(void *self);
s32 func_8004aa84(void *self, void *posA, void *posB, f32 f);
s32 func_8004a928(void *self, void *posA, void *posB, u32 unk);

void SwapToCharredTextures__8CTexSwap(ResearchTexSwap *self);
void SwapToAltTextures__8CTexSwap(ResearchTexSwap *self);
void SwapToAltPancakeTextures__8CTexSwap(ResearchTexSwap *self);
s32 UndoCharredTextures__8CTexSwap(ResearchTexSwap *self);
void UndoAltTextures__8CTexSwap(ResearchTexSwap *self);
void func_8004909C(ResearchTexSwap *self);
void SetupPancakeTextures__8CTexSwapP24CHARACTERSET_INFORMATION(ResearchTexSwap *self, CHARACTERSET_INFORMATION *pancakeInfo);

f32 MATHS_VectorMagnitude__FP5Vec3F(Vec3F *v);
void MATHS_VectorNormalise__FP5Vec3F(Vec3F *v);
f32 MATHS_GetXZAngleOfVec__FP5Vec3F(Vec3F *v);
void MATHS_XZAngleToNormalisedVec__FP5Vec3Ff(Vec3F *v, f32 angle);
s32 DUN_RandomNumber__Fii(s32 min, s32 max);
s32 IsThisPlayerFacingOtherPlayer__7CPlayer(CPlayer *self);
void CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
    void *self, u32 effectId, Vec3F *pos, f32 unk, u8 playerIdx, PSR_MATRIX *mtx, u8 unk2, void *unk3);
s32 IsPlayerInRangeForGrab__11CPlayerAnim(ResearchPlayerAnim *self);
s32 IsEventActive__6CAudioPv(void *self, void *event);
void StopEvent__6CAudioPv(void *self, void *event);
u8 GetBankForCharacter__6CAudioUc(void *self, u8 charId);
void *StartSoundFromBank__6CAudioiUc(void *handle, void *self, s32 soundId, u8 bank);
void musunk_FUN_8007c274(void *dst, void *src);
void musunk_FUN_8007c2f0(void *handle);
f32 cosf(f32 rad);
int strcmp(const char *s1, const char *s2);
void APP_LoadGDS__FP7PSR_GDSPc(void *self, char *filename);
u32 PSR_ReturnGeometryFromID(void *self, const char *name);
void PSR_SetObjectAlpha(void *geom, ...);
void CHR_SetNumberOfLights(u32 num);
void func_800B0B48(f32 r, f32 g, f32 b, f32 a);
void CHR_SetDirectionalLight(u32 idx, f32 dx, f32 dy, f32 dz, f32 r, f32 g, f32 b);
void StopEventOrFree__6CAudioPv(void *self, void *event);
void func_80055F90(void *self, u8 playerIdx, u32 soundId, u32 unk);
void MISC_CalculateSimpleShadow__FP5Vec3FP13SIMPLE_SHADOW(
    Vec3F *origin, ResearchSimpleShadow *shadow);
u8 ENV_GetCurrentSurfaceType__FUc(u8 playerIdx);
void PSR_SetMeshColor__FPvUcUcUc(void *mesh, u8 r, u8 g, u8 b);
s32 ENV_DoLandscapeCollisions__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3(
    void *self, ResearchColSphere *sphere, Vec3F *vel, u32 b1, u32 b2, u8 uc, u32 *pUi, u8 *pUc, u32 b3, u32 b4);

void *memcpy(void *dest, const void *src, u32 n);
void func_800AF188(CHARACTERSET_INFORMATION *info, void *callback);
void *func_8000C36C(const char *filename, u32 mode);
void func_8000F4B4();
void func_80044B7C(ResearchPlayerObject *self, u32 b);
void func_80031690(void *pEnv, u8 playerIdx, u8 headswapIdx);
u8 func_8002B2E8(void *pEnv, void *unk1, void *unk2, u32 b1, u32 b2);
void func_800066EC(void *pShock, u32 a, u32 b);
void func_8000672C(void *pShock, u32 a, u32 b);
void func_8000676C(void *pShock, u32 a);
void func_800433A4(ResearchPlayer *player);
void func_8007B844(void *handle, void *pAudio, u32 soundId);
void func_80047E10(void *self);
void func_800449D8(s32 r3, u32 r4);
void func_8003EA80(void *dst, u32 size);
void LoadCharacterFromMemory__FP24CHARACTERSET_INFORMATIONPv(CHARACTERSET_INFORMATION *info, void *mem);
void *memset(void *s, int c, u32 n);
void func_8003E448(void *self);
void func_800B0BDC(void *a, void *b, void *c);
void func_80043FB0(ResearchPlayer *p);
void func_80035480(void *anim, u32 unk);
void func_80046984(ResearchPlayerShock *self);
void StopShocks__12CPlayerShock(ResearchPlayerShock *self);

// Forward declarations of candidate functions
void StartRotationToFacePosition__11CPlayerAnimP5Vec3Ff(ResearchPlayerAnim *self, Vec3F *targetPos, f32 angleOffset);
void StartRotationToFaceAngle__11CPlayerAnimf(ResearchPlayerAnim *self, f32 angle);
void StartRotationToFaceOtherPlayer__11CPlayerAnimf(ResearchPlayerAnim *self, f32 angleOffset);
void func_8003C364(s32 r3, u32 r4);
void func_8003E1B0(s32 r3, u32 r4);
void SetBlendFactorsForDesiredExpression__11CFacialAnim(ResearchFacialAnim *self);

// 0x80035298 (232 bytes)
void AnticipateHit__11CPlayerAnimf(ResearchPlayerAnim *self, f32 extraDistance) {
    if (self->ppOtherPlayer == 0 || *self->ppOtherPlayer == 0) {
        return;
    }
    ResearchPlayer *thisPlayer = self->pPlayer;
    if (IsThisPlayerFacingOtherPlayer__7CPlayer((CPlayer *)thisPlayer) == 0) {
        return;
    }
    ResearchPlayer *otherPlayer = *self->ppOtherPlayer;
    Vec3F delta;
    delta.x = otherPlayer->pos.x - self->pPosition->x;
    delta.y = otherPlayer->pos.y - self->pPosition->y;
    delta.z = otherPlayer->pos.z - self->pPosition->z;

    f32 sumRadius = thisPlayer->bodyRadius + otherPlayer->bodyRadius + extraDistance;
    f32 dist = MATHS_VectorMagnitude__FP5Vec3F(&delta);
    if (dist <= sumRadius) {
        StartRotationToFaceOtherPlayer__11CPlayerAnimf(self, lbl_800F3E94);
    }
}

// 0x80035380 (256 bytes)
void DecharOnCorrectFrame__11CPlayerAnim(ResearchPlayerAnim *self) {
    if (self->currentAnim != 0x3C) {
        return;
    }
    PLYR_BASIC_INFO *basicInfo = self->pBasicInfo;
    u8 charId = *(u8 *)((u8 *)basicInfo + 3);
    const u8 *charData = &lbl_8017D468[(u32)charId * 0xD8];
    u8 weightType = charData[0xD2];

    f32 thresholdFrame = lbl_800F3E98; // 15.0f
    switch (weightType) {
        case 0:
        case 3:
            thresholdFrame = lbl_800F3E9C; // 46.0f
            break;
        case 2:
            thresholdFrame = lbl_800F3EA0; // 18.0f
            break;
        case 1:
        default:
            thresholdFrame = lbl_800F3E98; // 15.0f
            break;
    }

    if (self->animFrame >= thresholdFrame) {
        ResearchPlayer *player = self->pPlayer;
        if (UndoCharredTextures__8CTexSwap(&player->texSwap) != 0) {
            void *pSfx = g_pGameGlob->pSfx;
            u8 playerIdx = *(u8 *)((u8 *)basicInfo + 2);
            CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
                pSfx, 0x36, &player->pos, lbl_800F3EA4, playerIdx, 0, 0, 0);
        }
    }
}

// 0x80036964 (160 bytes)
s32 IsThrowAnimReadyToReleaseObject__11CPlayerAnim(ResearchPlayerAnim *self) {
    if (self->currentAnim != 0x12) {
        return 0;
    }
    if ((self->animFlags & 0x80) != 0) {
        return 0;
    }
    ResearchPlayer *player = self->pPlayer;
    u8 throwType = player->throwType;
    u32 thresholdFrame = 0;
    if (throwType == 2) {
        u8 charId = *(u8 *)((u8 *)self->pBasicInfo + 3);
        thresholdFrame = lbl_8017D468[(u32)charId * 0xD8 + 0xD4];
    } else if (throwType == 1) {
        u8 charId = *(u8 *)((u8 *)self->pBasicInfo + 3);
        thresholdFrame = lbl_8017D468[(u32)charId * 0xD8 + 0xD3];
    }

    if ((u32)self->currentAnimFrameU16 < thresholdFrame) {
        return 0;
    }
    self->animFlags |= 0x80;
    return 1;
}

// 0x80036A04 (32 bytes)
s32 IsCurrentAttackKicking__11CPlayerAnim(ResearchPlayerAnim *self) {
    if (self->currentAnim > 5) {
        return 0;
    }
    return (self->currentAnim >= 3) ? 1 : 0;
}

// 0x80036A24 (292 bytes)
void SetCurrentAttackType__11CPlayerAnim(ResearchPlayerAnim *self) {
    u8 anim = self->currentAnim;
    if (anim == 3 || anim == 0) {
        self->currentAttackType = 0;
        return;
    }
    if (anim == 4 || anim == 1) {
        self->currentAttackType = 1;
        return;
    }
    if (anim == 5 || anim == 2) {
        self->currentAttackType = 2;
        return;
    }
    ResearchPlayer *player = self->pPlayer;
    u8 mode = player->attackSubMode;
    if (mode == 1) {
        self->currentAttackType = 3;
        return;
    }
    if (mode == 2) {
        self->currentAttackType = 4;
        return;
    }
    if (mode == 0) {
        switch (anim) {
            case 0x1E:
            case 0x21:
            case 0x24:
            case 0x27:
                self->currentAttackType = 0;
                return;
            case 0x1F:
            case 0x22:
            case 0x25:
                self->currentAttackType = 1;
                return;
            case 0x1C:
            case 0x20:
            case 0x23:
            case 0x26:
                self->currentAttackType = 2;
                return;
            case 0x1D:
                self->currentAttackType = 3;
                return;
            default:
                self->currentAttackType = 0x6F;
                return;
        }
    }
}

// 0x80037BF4 (236 bytes)
void UpdateRotateToFaceOtherPlayer__11CPlayerAnim(ResearchPlayerAnim *self) {
    if (self->ppOtherPlayer == 0 || *self->ppOtherPlayer == 0) {
        return;
    }
    f32 currentAngle = MATHS_GetXZAngleOfVec__FP5Vec3F(self->pFacingVector);
    f32 targetAngle = self->targetAngle;
    f32 diff = targetAngle - currentAngle;
    f32 absDiff = (diff < 0.0f) ? -diff : diff;
    f32 stepDir;
    if (absDiff <= 180.0) {
        if (targetAngle > currentAngle) {
            stepDir = 1.0f;
        } else {
            diff = currentAngle - targetAngle;
            stepDir = -1.0f;
        }
    } else {
        if (targetAngle <= currentAngle) {
            targetAngle += 360.0f;
            self->targetAngle = targetAngle;
            diff = targetAngle - currentAngle;
            stepDir = 1.0f;
        } else {
            currentAngle += 360.0f;
            diff = currentAngle - targetAngle;
            stepDir = -1.0f;
        }
    }
    if (diff < 22.0f) {
        currentAngle = self->targetAngle;
    } else {
        currentAngle += stepDir * 22.0f;
    }
    MATHS_XZAngleToNormalisedVec__FP5Vec3Ff(self->pFacingVector, currentAngle);
}

// 0x80037CE0 (96 bytes)
void SpinByAngle__11CPlayerAnimf(ResearchPlayerAnim *self, f32 angleDelta) {
    f32 angle = MATHS_GetXZAngleOfVec__FP5Vec3F(self->pFacingVector);
    angle += angleDelta;
    if (angle >= lbl_800F3F30) {
        angle -= lbl_800F3F30;
    }
    MATHS_XZAngleToNormalisedVec__FP5Vec3Ff(self->pFacingVector, angle);
}

// 0x80037D40 (56 bytes)
void StartRotationToFaceOtherPlayer__11CPlayerAnimf(ResearchPlayerAnim *self, f32 angleOffset) {
    if (self->ppOtherPlayer != 0 && *self->ppOtherPlayer != 0) {
        ResearchPlayer *other = *self->ppOtherPlayer;
        StartRotationToFacePosition__11CPlayerAnimP5Vec3Ff(self, &other->pos, angleOffset);
    }
}

// 0x80037D78 (148 bytes)
void StartRotationToFacePosition__11CPlayerAnimP5Vec3Ff(
    ResearchPlayerAnim *self, Vec3F *targetPos, f32 angleOffset) {
    Vec3F delta;
    delta.y = lbl_800F3F34;
    delta.x = targetPos->x - self->pPosition->x;
    delta.z = targetPos->z - self->pPosition->z;
    if (delta.x == lbl_800F3F34 && delta.z == lbl_800F3F34) {
        delta.x = lbl_800F3F38;
    }
    f32 angle = MATHS_GetXZAngleOfVec__FP5Vec3F(&delta);
    StartRotationToFaceAngle__11CPlayerAnimf(self, angle + angleOffset);
}

// 0x80037E0C (16 bytes)
void StartRotationToFaceAngle__11CPlayerAnimf(ResearchPlayerAnim *self, f32 angle) {
    self->targetAngle = angle;
    self->rotationState = 8;
}

// 0x8003B7FC (108 bytes)
s32 IsOtherPlayerGrabable__11CPlayerAnim(ResearchPlayerAnim *self) {
    if (self->ppOtherPlayer == 0 || *self->ppOtherPlayer == 0) {
        return 0;
    }
    ResearchPlayer *other = *self->ppOtherPlayer;
    if (other->unkB36C == 1) {
        return 0;
    }
    if (IsThisPlayerFacingOtherPlayer__7CPlayer((CPlayer *)self->pPlayer) != 1) {
        return 0;
    }
    if (IsPlayerInRangeForGrab__11CPlayerAnim(self) != 1) {
        return 0;
    }
    if ((other->playerFlags & 0x800) != 0) {
        return 0;
    }
    switch (other->playerState) {
        case 0x3B:
        case 0x16:
        case 0x10:
        case 0x11:
        case 0x09:
        case 0x32:
        case 0x3A:
            return 1;
        default:
            return 0;
    }
}

// 0x8003C0AC (188 bytes)
s32 IsPlayerInvulnerable__11CPlayerAnimb(ResearchPlayerAnim *self, bool checkFlag) {
    PLYR_BASIC_INFO *info = self->pBasicInfo;
    u8 charId = *(u8 *)((u8 *)info + 3);
    if (charId == 9) {
        ResearchPlayer *player = self->pPlayer;
        if (player->superShieldActive != 0) {
            return 1;
        }
    }
    u8 anim = self->currentAnim;
    if (anim == 0x28 || anim == 0x36 || anim == 0x42 || anim == 0x43) {
        return 1;
    }
    if (charId == 9) {
        if (anim == 0x12 || anim == 0x40 || anim == 0x3E) {
            return 1;
        }
    }
    if (checkFlag) {
        return 0;
    }
    const u16 *animTable = (const u16 *)lbl_8017D03C;
    u16 flags = *(const u16 *)((const u8 *)animTable + (u32)anim * 14);
    if ((flags & 0x400) != 0) {
        return 1;
    }
    if (self->unk7DE8 > lbl_800F4038) {
        return 1;
    }
    return 0;
}

// 0x8003C168 (64 bytes)
void TurnOnOffSkeletonGeometry__11CPlayerAnimb(ResearchPlayerAnim *self, bool enable) {
    PLYR_BASIC_INFO *info = self->pBasicInfo;
    if (*(u8 *)((u8 *)info + 3) == 9) {
        return;
    }
    if (enable) {
        self->unk1C52 = -1;
        self->animFlags |= 0x20000;
    } else {
        self->animFlags &= ~0x20000;
    }
}

// 0x8003C1A8 (68 bytes)
void StopAudioDueToAnimation__11CPlayerAnim(ResearchPlayerAnim *self) {
    if (self->audioDueToAnimFlag != 0) {
        void *pAudio = g_pGameGlob->pAudio;
        void *soundEvent = (void *)self->audioEventHandle;
        if (IsEventActive__6CAudioPv(pAudio, soundEvent) != 0) {
            StopEvent__6CAudioPv(pAudio, soundEvent);
        }
    }
}

// 0x8003C210 (140 bytes)
void StartRobotcatIdleSound__11CPlayerAnim(ResearchPlayerAnim *self) {
    PLYR_BASIC_INFO *info = self->pBasicInfo;
    if (*(u8 *)((u8 *)info + 3) == 9) {
        void *pAudio = g_pGameGlob->pAudio;
        u8 bank = GetBankForCharacter__6CAudioUc(pAudio, 9);
        u32 soundHandle[2];
        StartSoundFromBank__6CAudioiUc(soundHandle, pAudio, 0x0D, bank);
        musunk_FUN_8007c274(self->robotCatAudioHandle, soundHandle);
        musunk_FUN_8007c2f0(soundHandle);
        self->robotCatAudioActive = 1;
    }
}

// 0x8003C29C (88 bytes)
void StopRobotcatIdleSound__11CPlayerAnim(ResearchPlayerAnim *self) {
    PLYR_BASIC_INFO *info = self->pBasicInfo;
    if (*(u8 *)((u8 *)info + 3) == 9) {
        if (self->robotCatAudioActive != 0) {
            self->robotCatAudioActive = 0;
            void *pAudio = g_pGameGlob->pAudio;
            StopEvent__6CAudioPv(pAudio, self->robotCatAudioHandle);
        }
    }
}

// 0x8003C2F4 (112 bytes)
void func_8003C2F4(ResearchPlayerAnim *self) {
    u8 anim = self->currentAnim;
    u32 flag = 1;
    if (anim > 0x39) {
        if (anim == 0x3E || (anim >= 0x48 && anim <= 0x4B)) {
            flag = 0;
        }
    } else {
        if (anim == 0x38 || anim == 0x39 || anim == 0x1D || anim == 0x28 || (anim >= 6 && anim <= 0x0F)) {
            flag = 0;
        }
    }
    ResearchPlayer *player = self->pPlayer;
    player->unkB3A4 = flag;
}

// 0x8003C364 (80 bytes)
void func_8003C364(s32 r3, u32 r4) {
    if (r4 == 0xFFFF && r3 != 0) {
        lbl_801A5C38 = cosf(lbl_800F403C);
    }
}

// 0x8003C3B4 (44 bytes)
void func_8003C3B4() {
    func_8003C364(1, 0xFFFF);
}

// 0x8003C3E0 (128 bytes)
void Initialise__14CPlyrCollisionP15PLYR_BASIC_INFO(
    ResearchPlyrCollision *self, PLYR_BASIC_INFO *info) {
    self->pBasicInfo = info;
    u8 playerIdx = *(u8 *)((u8 *)info + 2);
    ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)playerIdx * 0xB400);
    self->pPlayer = player;
    u8 charId = *(u8 *)((u8 *)info + 3);
    const u8 *charTable = (const u8 *)lbl_8017D468;
    self->unk18 = *(const f32 *)(charTable + 0x10 + (u32)charId * 0xD8);
    self->colCenter = player->pos;
    self->unk15 = 0;
    self->charId = charId;
    self->playerIndexPlus1 = playerIdx + 1;
}

// 0x8003C460 (48 bytes)
void func_8003C460(ResearchPlyrCollision *self) {
    self->unk15 = 0;
    f32 zero = lbl_800F4064;
    self->unk08.x = zero;
    self->unk08.y = zero;
    self->unk08.z = zero;
    self->colOffset.x = zero;
    self->colOffset.y = zero;
    self->colOffset.z = zero;
    self->unk34.x = zero;
    self->flags40 = 0;
}

// 0x8003D2C4 (240 bytes)
void Initialise__10CPlayerHatUcUc(
    ResearchPlayerHat *self, u8 playerIndex, u8 costumeIndex) {
    ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)playerIndex * 0xB400);
    self->pPlayer = player;
    if (costumeIndex == 0) {
        self->hatId = 0x65;
        return;
    }
    u8 hatIndex = costumeIndex - 1;
    u8 charId = player->charId;
    const char *hatTable = (const char *)lbl_8017D51C;
    const char *hatModel = hatTable + (u32)charId * 0xD8 + (u32)hatIndex * 5;
    if (strcmp(hatModel, lbl_800F410C) == 0) {
        self->hatId = 0x65;
        return;
    }
    self->hatId = hatIndex;
    const char *hatFile = (const char *)lbl_8017D51C - 0x94 + (u32)charId * 0xD8;
    if (strcmp(hatModel, lbl_800F4114) == 0) {
        self->hatId = 0x65;
        return;
    }
    APP_LoadGDS__FP7PSR_GDSPc(self, (char *)hatFile);
    self->geomId = (u8)PSR_ReturnGeometryFromID(self, hatModel);
}

// 0x8003D3B4 (92 bytes)
void Reset__10CPlayerHat(ResearchPlayerHat *self) {
    self->state = 1;
    self->timer = -1;
    self->alpha = 0x7F;
    if (self->hatId != 0x65) {
        u8 *geoms = *(u8 **)((u8 *)self + 8);
        void *geom = (void *)(geoms + (u32)self->geomId * 0x9C);
        PSR_SetObjectAlpha(geom, 0x7F);
    }
}

// 0x8003D410 (252 bytes)
void KnockOff__10CPlayerHat(ResearchPlayerHat *self) {
    if (self->hatId == 0x65 || self->state == 0) {
        return;
    }
    self->state = 0;
    s32 rx = DUN_RandomNumber__Fii(0, 0x190);
    f32 fx = (f32)rx;
    self->velocity.x = (fx / lbl_800F4128) - lbl_800F412C;
    self->velocity.y = lbl_800F4130;
    s32 rz = DUN_RandomNumber__Fii(0, 0x190);
    self->timer = (s16)(u8FramesPerSecond * 3);
    f32 fz = (f32)rz;
    self->velocity.z = (fz / lbl_800F4128) - lbl_800F412C;
}

// 0x8003E364 (228 bytes)
void Reset__12CPlayerLightUc(ResearchPlayerLight *self, u8 playerIndex) {
    self->playerIndex = playerIndex;
    ResearchMatchState *match = g_pGameGlob->pMatchState;
    u8 arenaId = match->arenaId;
    CHR_SetNumberOfLights(2);

    const u8 *lightTable = (const u8 *)lbl_80174D20;
    const u8 *arenaLight = lightTable + (u32)arenaId * 0x24;

    const Vec3F *amb = (const Vec3F *)arenaLight;
    self->ambientColor = *amb;
    func_800B0B48(self->ambientColor.x, self->ambientColor.y, self->ambientColor.z, lbl_800F41C4);

    const Vec3F *dir0 = (const Vec3F *)(arenaLight + 0x0C);
    const Vec3F *col0 = (const Vec3F *)(arenaLight + 0x18);
    CHR_SetDirectionalLight(0, dir0->x, dir0->y, dir0->z, col0->x, col0->y, col0->z);

    CHR_SetDirectionalLight(1, lbl_800F41C8, lbl_800F41C8, lbl_800F41C8, lbl_800F41C8, lbl_800F41C8, lbl_800F41C4);
    self->effectLightActive = 0;
}

// 0x8003E86C (104 bytes)
void StartDirectionalEffectLight__12CPlayerLightP5Vec3FT1(
    ResearchPlayerLight *self, Vec3F *color, Vec3F *dir) {
    self->effectLightActive = 1;
    self->effectLightColor = *color;
    self->effectLightDir = *dir;
    MATHS_VectorNormalise__FP5Vec3F(&self->effectLightDir);
}

// 0x8003E8D4 (12 bytes)
void StopDirectionalEffectLight__12CPlayerLight(ResearchPlayerLight *self) {
    self->effectLightActive = 0;
}

// 0x8003E8E0 (316 bytes)
void ModifyAmbientLight__12CPlayerLightP5Vec3FUc(
    ResearchPlayerLight *self, Vec3F *delta, u8 mode) {
    ResearchMatchState *match = g_pGameGlob->pMatchState;
    u8 arenaId = match->arenaId;
    const u8 *lightTable = (const u8 *)lbl_80174D20;
    const Vec3F *baseAmb = (const Vec3F *)(lightTable + (u32)arenaId * 0x24);
    self->ambientColor = *baseAmb;

    switch (mode) {
        case 0:
            self->ambientColor.x += delta->x;
            self->ambientColor.y += delta->y;
            self->ambientColor.z += delta->z;
            break;
        case 1:
            self->ambientColor.x -= delta->x;
            self->ambientColor.y -= delta->y;
            self->ambientColor.z -= delta->z;
            break;
        case 2:
            self->ambientColor.x *= delta->x;
            self->ambientColor.y *= delta->y;
            self->ambientColor.z *= delta->z;
            break;
        case 3:
            self->ambientColor = *delta;
            break;
        default:
            break;
    }

    if (self->ambientColor.x > lbl_800F41E8) {
        self->ambientColor.x = lbl_800F41E8;
    } else if (self->ambientColor.x < lbl_800F41EC) {
        self->ambientColor.x = lbl_800F41EC;
    }

    if (self->ambientColor.y > lbl_800F41E8) {
        self->ambientColor.y = lbl_800F41E8;
    } else if (self->ambientColor.y < lbl_800F41EC) {
        self->ambientColor.y = lbl_800F41EC;
    }

    if (self->ambientColor.z > lbl_800F41E8) {
        self->ambientColor.z = lbl_800F41E8;
    } else if (self->ambientColor.z < lbl_800F41EC) {
        self->ambientColor.z = lbl_800F41EC;
    }
}

// 0x80038DF0 (204 bytes)
s32 IsPlayerInRangeForGrab__11CPlayerAnim(ResearchPlayerAnim *self) {
    if (self->ppOtherPlayer == 0 || *self->ppOtherPlayer == 0) {
        return 0;
    }
    ResearchPlayer *thisPlayer = self->pPlayer;
    ResearchPlayer *otherPlayer = *self->ppOtherPlayer;
    Vec3F delta;
    delta.x = thisPlayer->pos.x - otherPlayer->pos.x;
    delta.y = thisPlayer->pos.y - otherPlayer->pos.y;
    delta.z = thisPlayer->pos.z - otherPlayer->pos.z;
    f32 dist = MATHS_VectorMagnitude__FP5Vec3F(&delta);
    f32 threshold = thisPlayer->bodyRadius + otherPlayer->bodyRadius + lbl_800F3F54;
    return (dist < threshold) ? 1 : 0;
}

// 0x800368C0 (164 bytes)
void func_800368C0(ResearchPlayerAnim *self) {
    void *pAudio = g_pGameGlob->pAudio;
    StopEventOrFree__6CAudioPv(pAudio, (void *)((u8 *)self + 0x948));
    StopEventOrFree__6CAudioPv(pAudio, (void *)((u8 *)self + 0x950));
    StopEventOrFree__6CAudioPv(pAudio, (void *)((u8 *)self + 0x958));
    StopEventOrFree__6CAudioPv(pAudio, (void *)((u8 *)self + 0x7E0C));
    StopEventOrFree__6CAudioPv(pAudio, (void *)((u8 *)self + 0x7E14));
    StopEventOrFree__6CAudioPv(pAudio, (void *)((u8 *)self + 0x7E1C));
}

// 0x8003BD9C (296 bytes)
void CheckFootfalls__11CPlayerAnim(ResearchPlayerAnim *self) {
    PLYR_BASIC_INFO *basicInfo = self->pBasicInfo;
    u8 anim = self->currentAnim;
    u8 charId = *(u8 *)((u8 *)basicInfo + 3);
    const u8 *charData = &lbl_8017D468[(u32)charId * 0xD8];

    u32 frameLeft = 0;
    u32 frameRight = 0;
    u32 valid = 0;

    if (anim == 8) {
        frameLeft = charData[7];
        frameRight = charData[8];
        valid = 1;
    } else if (anim < 8) {
        if (anim == 7) {
            frameLeft = charData[9];
            frameRight = charData[10];
            valid = 1;
        }
    } else {
        if (anim == 0x2F) {
            frameLeft = charData[11];
            frameRight = charData[12];
            valid = 1;
        }
    }

    if (valid == 0) {
        return;
    }

    u32 animFlags = self->animFlags;
    u16 currentFrame = self->currentAnimFrameU16;
    if ((animFlags & 0x1000) == 0 && (u32)currentFrame == frameLeft) {
        self->animFlags |= 0x1000;
        void *pCombat = g_pGameGlob->unk2D888;
        u8 playerIdx = *(u8 *)((u8 *)basicInfo + 2);
        func_80055F90(pCombat, playerIdx, 3, 0);
    } else if ((animFlags & 0x2000) == 0 && (u32)currentFrame == frameRight) {
        self->animFlags |= 0x2000;
        void *pCombat = g_pGameGlob->unk2D888;
        u8 playerIdx = *(u8 *)((u8 *)basicInfo + 2);
        func_80055F90(pCombat, playerIdx, 4, 0);
    }
}

// 0x8003C958 (108 bytes)
void Reset__11CFacialAnimP23CHARACTER_FUNCTION_DATAPUcUc(
    ResearchFacialAnim *self, void *pFuncData, u8 *pData, u8 charId) {
    self->pFuncData = pFuncData;
    self->unk04 = pData;
    self->charId = charId;
    const u8 *charData = &lbl_8017D468[(u32)charId * 0xD8];
    self->weightType = charData[0xD2];
    for (u32 i = 0; i <= 4; i++) {
        self->currentBlend[i] = lbl_800F4094;
        self->targetBlend[i] = lbl_800F4094;
    }
    *(s16 *)((u8 *)pFuncData + 0x2E) = -1;
    self->currentExpression = 6;
}

// 0x8003C9C4 (76 bytes)
void SetBlendFactorsForDesiredExpression__11CFacialAnim(ResearchFacialAnim *self) {
    for (u32 i = 0; i <= 4; i++) {
        self->targetBlend[i] = lbl_800F4098;
    }
    if (self->currentExpression != 0xFF) {
        self->targetBlend[(u32)self->currentExpression] = lbl_800F409C;
    }
}

// 0x8003CA10 (84 bytes)
void NewExpression__11CFacialAnimUc(ResearchFacialAnim *self, u8 expr) {
    u32 idx = (u32)self->weightType * 7 + (u32)expr;
    u8 mapped = lbl_8017EF83[idx];
    if (mapped != self->currentExpression) {
        self->currentExpression = mapped;
        self->blendTimer = 0;
        SetBlendFactorsForDesiredExpression__11CFacialAnim(self);
    }
}

// 0x8003CF44 (180 bytes)
void func_8003CF44(void *geometry) {
    u8 numPlayers = g_pGameGlob->numPlayers;
    for (u32 i = 0; i < (u32)numPlayers; i++) {
        ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + i * 0xB400);
        u8 charId = *(u8 *)((u8 *)player + 0xB385);
        u8 costume = *(u8 *)((u8 *)player + 0xB386);
        void *targetMesh = (void *)((u8 *)geometry + (u32)charId * 0x9C);
        const u8 *colorTable = (const u8 *)lbl_8017EFB4;
        u8 r = colorTable[(u32)costume * 3 + 0];
        u8 g = colorTable[(u32)costume * 3 + 1];
        u8 b = colorTable[(u32)costume * 3 + 2];
        PSR_SetMeshColor__FPvUcUcUc(targetMesh, r, g, b);
    }
}

// 0x8003D50C (492 bytes)
void Process__10CPlayerHat(ResearchPlayerHat *self) {
    if (self->hatId == 0x65) {
        return;
    }
    if (self->state != 0) {
        return;
    }
    if (self->timer <= 0) {
        return;
    }
    self->timer--;
    u32 totalFrames = (u32)u8FramesPerSecond * 3;
    f32 ratio = (f32)self->timer / (f32)totalFrames;
    f32 alphaF = ratio * lbl_800F4148;
    u8 alpha = (u8)(u32)alphaF;
    self->alpha = alpha;

    void *pMesh = (void *)((u8 *)*(void **)&self->gds[8] + (u32)self->geomId * 0x9C);
    PSR_SetObjectAlpha(pMesh, alpha);

    f32 gravityStep = lbl_801A5C20 / lbl_800F4150;
    self->velocity.y += gravityStep;
    self->velocity.x *= lbl_800F414C;
    self->velocity.z *= lbl_800F414C;
    if (self->velocity.y < lbl_800F4154) {
        self->velocity.y = lbl_800F4154;
    }

    ResearchColSphere sphere;
    sphere.unk0 = 0x0B;
    sphere.radius = lbl_800F4158;
    sphere.center.x = self->pos.x;
    sphere.center.y = self->pos.y + lbl_800F4158;
    sphere.center.z = self->pos.z;

    ENV_DoLandscapeCollisions__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3(
        g_pGameGlob->pEnvironment, &sphere, &self->velocity, 0, 0, 0, 0, 0, 0, 0);

    self->pos.x += self->velocity.x;
    self->pos.y += self->velocity.y;
    self->pos.z += self->velocity.z;
}

// 0x8003DBBC (56 bytes)
u64 PLYR_AddInCollisionInputs__FUlUi(u64 inputs, u32 flag) {
    u32 hi = (u32)(inputs >> 32);
    u32 lo = (u32)inputs;
    if ((flag & 2) != 0) {
        lo |= 0x02000000;
    } else if (flag == 0) {
        lo |= 0x01000000;
    }
    return ((u64)hi << 32) | (u64)lo;
}

// 0x8003E1B0 (392 bytes)
void func_8003E1B0(s32 r3, u32 r4) {
    if (r4 != 0xFFFF || r3 == 0) {
        return;
    }
    u16 b0400 = *(const u16 *)((const u8 *)lbl_800EECCA - 4);
    u16 b0100 = *(const u16 *)((const u8 *)lbl_800EECCA - 2);
    u16 b0800 = *(const u16 *)((const u8 *)lbl_800EECCA - 6);
    u16 b0200 = *(const u16 *)((const u8 *)lbl_800EECCA);
    u16 b0020 = *(const u16 *)((const u8 *)lbl_800EECCA - 8);
    u16 b0010 = *(const u16 *)((const u8 *)lbl_800EECCA - 12);
    u16 b0040 = *(const u16 *)((const u8 *)lbl_800EECCA - 10);

    u16 b0a00 = b0200 | b0800;

    u32 *table = (u32 *)0x801A5C3C;
    table[0]  = ((u32)b0400 << 16) | (1 << 8);
    table[1]  = ((u32)b0400 << 16) | (1 << 8);
    table[2]  = ((u32)b0100 << 16) | (1 << 8);
    table[3]  = ((u32)b0800 << 16) | (1 << 8);
    table[4]  = ((u32)b0200 << 16) | (1 << 8);
    table[5]  = ((u32)b0a00 << 16) | (3 << 8) | 1;
    table[6]  = ((u32)b0a00 << 16) | (3 << 8) | 1;
    table[7]  = ((u32)b0a00 << 16) | (3 << 8) | 1;
    table[8]  = ((u32)b0800 << 16) | (3 << 8);
    table[9]  = ((u32)b0200 << 16) | (3 << 8);
    table[10] = ((u32)b0020 << 16) | (1 << 8);
    table[11] = ((u32)b0020 << 16) | (2 << 8);
    table[12] = ((u32)b0020 << 16) | (3 << 8);
    table[13] = ((u32)b0100 << 16) | (1 << 8);
    table[14] = ((u32)b0a00 << 16) | (4 << 8) | 1;
    table[15] = ((u32)b0010 << 16) | (4 << 8) | 2;
    table[16] = ((u32)b0010 << 16) | (4 << 8) | 2;
    table[17] = ((u32)b0040 << 16) | (1 << 8);
    table[18] = ((u32)b0400 << 16) | (1 << 8);
    table[19] = ((u32)b0400 << 16) | (1 << 8);
}

// 0x8003E338 (44 bytes)
void func_8003E338() {
    func_8003E1B0(1, 0xFFFF);
}

// 0x8003EA80 (68 bytes)
void func_8003EA80(void *dst, u32 size) {
    memcpy(dst, lbl_801A5C8C, size);
    lbl_801A5C8C = (void *)((u8 *)lbl_801A5C8C + size);
}

// 0x8003EAC4 (56 bytes)
void LoadCharacterFromMemory__FP24CHARACTERSET_INFORMATIONPv(
    CHARACTERSET_INFORMATION *info, void *mem) {
    if (mem != 0) {
        lbl_801A5C8C = mem;
        func_800AF188(info, (void *)func_8003EA80);
    }
}

// 0x8003EAFC (64 bytes)
void PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION(
    char *filename, CHARACTERSET_INFORMATION *info) {
    void *mem = func_8000C36C(filename, 1);
    LoadCharacterFromMemory__FP24CHARACTERSET_INFORMATIONPv(info, mem);
    func_8000F4B4();
}

// 0x800449D8 (80 bytes)
void func_800449D8(s32 r3, u32 r4) {
    if (r4 == 0xFFFF && r3 != 0) {
        lbl_801A5C90 = cosf(lbl_800F47DC);
    }
}

// 0x80044A28 (44 bytes)
void func_80044A28() {
    func_800449D8(1, 0xFFFF);
}

// 0x80044A54 (296 bytes)
void Initialise__13CPlayerObjectUc(ResearchPlayerObject *self, u8 playerIdx) {
    self->carriedType = 0x63;
    self->unk3D = 0;
    self->playerIdx = playerIdx;
    self->unk34 = lbl_800F47EC;
    ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)playerIdx * 0xB400);
    self->pCarriedPlayer = 0;
    self->unk38 = 0;
    self->pPlayer = player;

    u8 unkB3EC = *(u8 *)((u8 *)player + 0xB3EC);
    u32 frames;
    if (unkB3EC != 0) {
        frames = u8FramesPerSecond * 10;
    } else {
        frames = u8FramesPerSecond * 3;
    }
    self->unk30 = (f32)frames;

    f32 *pOffsets = *(f32 **)((u8 *)g_pGameGlob + 0x4F8);
    self->unk14.x = pOffsets[0] - lbl_800F47F8;
    self->unk14.y = pOffsets[1] + lbl_800F47FC;
    self->unk14.z = pOffsets[2];
    self->unk20.x = pOffsets[3];
    self->unk20.y = pOffsets[4] + lbl_800F47FC;
    self->unk20.z = pOffsets[5] - lbl_800F47F8;
    self->unk2D = 0xC7;
    self->unk2C = 0xC7;
}

// 0x80044F28 (148 bytes)
void PickupHeadswap__13CPlayerObjectUc(ResearchPlayerObject *self, u8 headswapIdx) {
    func_80044B7C(self, 0);
    u8 *pEnv = *(u8 **)((u8 *)g_pGameGlob + 0x2D87C);
    func_80031690(pEnv, self->playerIdx, headswapIdx);
    self->carriedType = headswapIdx;
    u8 *headswapObj = *(u8 **)(pEnv + 0x3E40 + (u32)headswapIdx * 0x1BB0);
    self->unk3D = 0;
    self->unk3F = headswapObj[0x7B];
    self->unk38 = 1;
    func_80047E10((u8 *)self->pPlayer + 0x87BC);
}

// 0x80045164 (28 bytes)
void SetCarriedTranslation__13CPlayerObjectP5Vec3F(ResearchPlayerObject *self, Vec3F *trans) {
    self->carriedTranslation = *trans;
}

// 0x8004577C (40 bytes)
s32 func_8004577C(ResearchPlayerObject *self) {
    if (self->carriedType != 0x63 && self->unk3F <= 1) {
        return 1;
    }
    return 0;
}

// 0x800457A4 (44 bytes)
s32 IsCarriedObjWeapon__13CPlayerObject(ResearchPlayerObject *self) {
    if (self->carriedType != 0x63 && (u8)(self->unk3F - 2) <= 2) {
        return 1;
    }
    return 0;
}

// 0x800457D0 (60 bytes)
s32 IsCarriedObjOtherPlayer__13CPlayerObject(ResearchPlayerObject *self, u8 *pPlayerIdx) {
    if (*(u16 *)&self->carriedType == 0xC763) {
        if (pPlayerIdx != 0) {
            *pPlayerIdx = self->pCarriedPlayer->playerIdxB382;
        }
        return 1;
    }
    return 0;
}

// 0x8004580C (276 bytes)
void PickupOtherPlayer__13CPlayerObject(ResearchPlayerObject *self, ResearchPlayer *otherPlayer) {
    func_80044B7C(self, 0);
    self->carriedType = 0xC7;
    self->unk3D = 2;
    self->unk3F = 0x63;
    self->pCarriedPlayer = otherPlayer;
    void *pEnv2 = *(void **)((u8 *)g_pGameGlob + 0x2D878);
    self->unk2C = func_8002B2E8(pEnv2, &self->unk14, &self->unk14, 1, 0);
    self->unk2D = func_8002B2E8(pEnv2, &self->unk20, &self->unk20, 1, 0);
    func_80047E10((u8 *)self->pPlayer + 0x87BC);
    otherPlayer->playerFlags |= 4;
    *(ResearchPlayer **)((u8 *)otherPlayer + 0xB3A0) = self->pPlayer;
    u8 b = (u8FramesPerSecond > 30) ? 6 : 3;
    *(u8 *)((u8 *)otherPlayer + 0xB3ED) = b;
    *(u16 *)((u8 *)self->pPlayer + 0x87E4) = (u16)(u8FramesPerSecond * 3);
}

// 0x800466EC (124 bytes)
void StopShocks__12CPlayerShock(ResearchPlayerShock *self) {
    u8 shockId = self->shockId;
    if (shockId != 0x63) {
        void *pShock = *(void **)((u8 *)g_pGameGlob + 0x4FC);
        func_800066EC(pShock, 0, shockId);
        func_8000672C(pShock, 0, shockId);
        self->unk0C = 0;
        self->activeShockType = 0xFF;
        self->shockTimer = 0;
        self->unk08 = 0;
    }
}

// 0x800466A0 (76 bytes)
void func_800466A0(ResearchPlayerShock *self, u8 shockId, u8 unk02, u8 unk06) {
    self->shockId = shockId;
    self->unk02 = unk02;
    self->activeShockType = 0xFF;
    self->shockTimer = 0;
    self->unk06 = unk06;
    self->unk0C = 0;
    self->unk08 = 0;
    StopShocks__12CPlayerShock(self);
}

// 0x80046768 (68 bytes)
void Start__12CPlayerShockUc(ResearchPlayerShock *self, u8 shockType) {
    if (self->shockId == 0x63 || shockType == 0xFF || self->activeShockType != 0xFF) {
        return;
    }
    if (shockType > 6 || self->unk06 != 0) {
        return;
    }
    self->shockTimer = 0;
    self->activeShockType = shockType;
    self->unk07 = 0;
}

// 0x80046B44 (48 bytes)
void SHK_DisableAll__Fv() {
    void *pShock = *(void **)((u8 *)g_pGameGlob + 0x4FC);
    func_8000676C(pShock, 0);
}

// 0x80046FC4 (212 bytes)
void ScoreBerserkPoints__12CPlayerStatsf(ResearchPlayerStats *self, f32 points) {
    ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)self->playerIndex * 0xB400);
    u8 unkB3EC = *(u8 *)((u8 *)player + 0xB3EC);
    if (unkB3EC != 0) {
        u32 unk938 = *(u32 *)((u8 *)player + 0x938);
        if (unk938 != 0) {
            if (player->charId == 1) {
                points += points;
            } else {
                points = lbl_800F4918;
            }
        }
    }
    u8 statVal = *(u8 *)((u8 *)player + 0xB2D9);
    f32 fStatVal = (f32)statVal;
    f32 scaled = (points * fStatVal) / lbl_800F4928 - (points * lbl_800F492C);
    points += scaled;
    if (self->isBerserkActive == 0) {
        f32 newPts = self->berserkPoints + points;
        if (newPts > lbl_800F4928) {
            newPts = lbl_800F4928;
        }
        self->berserkPoints = newPts;
    }
}

// 0x80047E10 (28 bytes)
void func_80047E10(void *self) {
    ResearchPlayerStats *stats = (ResearchPlayerStats *)self;
    stats->unk14 = 0;
    stats->unk10 = lbl_800F49E4;
    stats->unk0C = lbl_800F49E4;
}

// 0x80047098 (196 bytes)
void func_80047098(ResearchPlayerStats *self, u8 playerIndex) {
    self->playerIndex = playerIndex;
    self->unk30 = 0;
    self->charId = *(u8 *)((u8 *)g_pGameGlob + (u32)playerIndex * 0xB400 + 0xB8A0);
    self->unk28 = 0;
    self->isBerserkActive = 0;
    self->unk2C = lbl_800F4930;
    self->health = lbl_800F4930;
    u32 unk2D8D8 = *(u32 *)((u8 *)g_pGameGlob + 0x2D8D8);
    if (unk2D8D8 != 0) {
        self->berserkPoints = lbl_800F4930;
    } else {
        self->berserkPoints = lbl_800F4934;
    }
    self->unk22 = 0;
    self->berserkTimer = 0;
    void *pAudio = *(void **)((u8 *)g_pGameGlob + 0x2D894);
    StopEventOrFree__6CAudioPv(pAudio, (void *)self->audioHandle);
    func_80047E10(self);
}

// 0x8004715C (52 bytes)
void func_8004715C(ResearchPlayerStats *self) {
    void *pAudio = *(void **)((u8 *)g_pGameGlob + 0x2D894);
    StopEventOrFree__6CAudioPv(pAudio, (void *)self->audioHandle);
}

// 0x80047190 (104 bytes)
void TagRechargeHealth__12CPlayerStats(ResearchPlayerStats *self) {
    f32 fps = (f32)u8FramesPerSecond;
    f32 inc = lbl_800F4940 / fps;
    f32 newHealth = self->health + inc;
    if (newHealth > lbl_800F4944) {
        newHealth = lbl_800F4944;
    }
    self->health = newHealth;
    self->unk2C = self->health;
}

// 0x8004664C (84 bytes)
void func_8004664C(void *self) {
    ResearchPlayer *player = *(ResearchPlayer **)((u8 *)self + 0x2768);
    if ((player->playerFlags & 0x10000) == 0) {
        func_8003E448((u8 *)player + 0x8800);
        func_800B0BDC((u8 *)self + 0x134, (u8 *)self + 0x6B4, (u8 *)self + 0x26F8);
    }
}

// 0x80046984 (272 bytes)
void func_80046984(ResearchPlayerShock *self) {
    self->unk08 = 0;
    self->unk0C = 0;
    if (self->shockId == 0x63 || self->unk06 != 0 || self->activeShockType == 0xFF) {
        return;
    }
    s8 idx = (s8)self->unk07;
    if (idx < 0) {
        return;
    }
    u32 flag28 = 0;
    u32 flag27 = 0;
    const u8 *baseTable = lbl_8017F370;
    for (s32 i = (s32)idx; i >= 0; i--) {
        const u8 *entry = baseTable + i * 4 + (u32)self->activeShockType * 0x32;
        if (flag28 == 0 && entry[2] == 0) {
            if (entry[3] != 0) {
                self->unk08 = 1;
                void *pShock = *(void **)((u8 *)g_pGameGlob + 0x4FC);
                func_800066EC(pShock, 1, self->shockId);
            }
            flag28 = 1;
        }
        if (flag27 == 0 && entry[2] == 1) {
            if (entry[3] != 0) {
                void *pShock = *(void **)((u8 *)g_pGameGlob + 0x4FC);
                func_8000672C(pShock, entry[3], self->shockId);
            }
            flag27 = 1;
        }
    }
}

// 0x80046A94 (176 bytes)
void func_80046A94(bool flag) {
    if (flag) {
        u8 num = *(u8 *)((u8 *)g_pGameGlob + 0x2D874);
        for (u32 i = 0; i < (u32)num; i++) {
            ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + i * 0xB400);
            ResearchPlayerShock *shock = (ResearchPlayerShock *)((u8 *)player + 0x87F0);
            StopShocks__12CPlayerShock(shock);
        }
    }
    if (lbl_801A5BF8 != 0) {
        void *pShock = *(void **)((u8 *)g_pGameGlob + 0x4FC);
        func_8000676C(pShock, 1);
    }
}

// 0x80046B74 (184 bytes)
void SHK_Pause__Fv() {
    void *pShock = *(void **)((u8 *)g_pGameGlob + 0x4FC);
    func_8000676C(pShock, 0);
    u8 num = *(u8 *)((u8 *)g_pGameGlob + 0x2D875);
    for (u32 j = 0; j < (u32)num; j++) {
        u8 *r10 = (u8 *)g_pGameGlob + 0x2D520 + j * 0x38;
        u8 subNum = r10[3];
        for (u32 k = 0; k < (u32)subNum; k++) {
            u8 *p = *(u8 **)(r10 + 0x14 + k * 4);
            *(u32 *)(p + 0x87FC) = 1;
        }
    }
}

// 0x80046C2C (208 bytes)
void SHK_Unpause__Fv() {
    if (lbl_801A5BF8 != 0) {
        void *pShock = *(void **)((u8 *)g_pGameGlob + 0x4FC);
        func_8000676C(pShock, 1);
    }
    u8 num = *(u8 *)((u8 *)g_pGameGlob + 0x2D875);
    for (u32 j = 0; j < (u32)num; j++) {
        u8 *r10 = (u8 *)g_pGameGlob + 0x2D520 + j * 0x38;
        u8 subNum = r10[3];
        for (u32 k = 0; k < (u32)subNum; k++) {
            u8 *p = *(u8 **)(r10 + 0x14 + k * 4);
            func_80046984((ResearchPlayerShock *)(p + 0x87F0));
        }
    }
}

// 0x80046CFC (60 bytes)
void func_80046CFC(ResearchPlayerStats *self) {
    self->playerIndex = 0xFF;
    self->charId = 0xFF;
    self->audioHandle[0] = 0;
    self->audioHandle[1] = 0;
    self->health = lbl_800F48FC;
    self->unk28 = 0;
    self->unk2C = lbl_800F48FC;
    self->unk30 = 0;
}

// 0x80046D38 (312 bytes)
void EndBerserk__12CPlayerStats(ResearchPlayerStats *self) {
    if (self->isBerserkActive == 0) {
        return;
    }
    u8 *pCombat = *(u8 **)((u8 *)g_pGameGlob + 0x2D888);
    pCombat[0x78 + (u32)self->playerIndex] = 0;
    ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)self->playerIndex * 0xB400);
    UndoCharredTextures__8CTexSwap(&player->texSwap);
    self->berserkTimer = 0;
    self->unk22 = 0;
    self->isBerserkActive = 0;
    self->berserkPoints = lbl_800F4900;
    ResearchPlayerLight *pLight = (ResearchPlayerLight *)((u8 *)player + 0x8800);
    ModifyAmbientLight__12CPlayerLightP5Vec3FUc(pLight, 0, 4);
    StopDirectionalEffectLight__12CPlayerLight(pLight);

    u8 charId = player->charId;
    ResearchMatchState *match = g_pGameGlob->pMatchState;
    if (match->unk5BF == 2 && charId == 8) {
        lbl_8017F108 = 1;
    }
    if (charId == 9) {
        void *pAudio = *(void **)((u8 *)g_pGameGlob + 0x2D894);
        StopEvent__6CAudioPv(pAudio, (void *)self->audioHandle);
        ResearchPlayerObject *pObj = (ResearchPlayerObject *)((u8 *)player + 0x8770);
        func_80044B7C(pObj, 0);
    }
    u32 unk2D8D8 = *(u32 *)((u8 *)g_pGameGlob + 0x2D8D8);
    if (unk2D8D8 != 0) {
        self->berserkPoints = lbl_800F4904;
    }
}

// 0x80046E70 (340 bytes)
void StartBerserk__12CPlayerStats(ResearchPlayerStats *self) {
    self->isBerserkActive = 1;
    ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)self->playerIndex * 0xB400);
    func_800433A4((ResearchPlayer *)player);
    u32 fps = u8FramesPerSecond;
    self->berserkTimer = (s16)(fps * 15);
    UndoCharredTextures__8CTexSwap(&player->texSwap);
    void *pSfx = *(void **)((u8 *)g_pGameGlob + 0x2D888);
    CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(pSfx, 0x0C, 0, lbl_800F4908, self->playerIndex, 0, 0, 0);

    u32 handle[2];
    void *pAudio = *(void **)((u8 *)g_pGameGlob + 0x2D894);
    func_8007B844(handle, pAudio, 0);
    musunk_FUN_8007c2f0(handle);

    if (player->charId == 9) {
        f32 fVal = (f32)(fps * 2);
        *(f32 *)((u8 *)player + 0x87A0) = fVal;
        u8 bank = GetBankForCharacter__6CAudioUc(pAudio, 9);
        StartSoundFromBank__6CAudioiUc(handle, pAudio, 3, bank);
        musunk_FUN_8007c274(self->audioHandle, handle);
        musunk_FUN_8007c2f0(handle);
    }
}

// 0x8004746C (144 bytes)
f32 ModifyDamageAmountByCharacterStrength__12CPlayerStatsUs(ResearchPlayerStats *self, u16 damage) {
    ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)self->playerIndex * 0xB400);
    u8 strength = *(u8 *)((u8 *)player + 0xB2D7);
    f32 fDamage = (f32)damage;
    f32 fStrength = (f32)strength;
    f32 scaled = (fDamage * fStrength) / lbl_800F4968 - (fDamage * lbl_800F496C);
    return fDamage + scaled;
}

// 0x800474FC (148 bytes)
void func_800474FC(ResearchPlayerStats *self) {
    ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)self->playerIndex * 0xB400);
    u32 unkB38C = *(u32 *)((u8 *)player + 0xB38C);
    if (unkB38C == 0) {
        return;
    }
    u32 unk2D8D4 = *(u32 *)((u8 *)g_pGameGlob + 0x2D8D4);
    if (unk2D8D4 != 0) {
        return;
    }
    u32 unk2D8D0 = *(u32 *)((u8 *)g_pGameGlob + 0x2D8D0);
    if (unk2D8D0 != 0) {
        return;
    }
    self->health *= lbl_800F4970;
    if (self->health < lbl_800F4974) {
        self->health = lbl_800F4974;
    }
    self->unk2C = self->unk2C + (self->health - self->unk2C) * lbl_800F4978;
}

// 0x80047C9C (76 bytes)
void func_80047C9C(ResearchPlayerStats *self, u32 healAmount) {
    self->health += (f32)healAmount;
    if (self->health > lbl_800F49C0) {
        self->health = lbl_800F49C0;
    }
}

// 0x80047E2C (124 bytes)
void func_80047E2C(void *self) {
    u8 *p = (u8 *)self;
    p[0] = 0xFF;
    p[1] = 0;
    p[3] = 0;
    memset(p + 8, 0, 12);
    memset(p + 0x14, 0, 12);
    p[0x24] = 0xFF;
    p[0x25] = 0;
    *(u32 *)(p + 0x28) = 0;
    *(u32 *)(p + 0x2C) = 0;
    *(u32 *)(p + 0x30) = 0;
    *(u32 *)(p + 0x34) = 0;
}

// 0x80048218 (144 bytes)
void func_80048218(void *self) {
    u8 *base = (u8 *)self;
    base[3] = 0;
    ResearchPlayer **slots = (ResearchPlayer **)(base + 0x14);
    for (u32 i = 0; i <= 2; i++) {
        slots[i] = 0;
    }
    u8 num = base[1];
    ResearchPlayer **inputs = (ResearchPlayer **)(base + 8);
    for (u32 j = 0; j < (u32)num; j++) {
        ResearchPlayer *item = inputs[j];
        if (*(u32 *)((u8 *)item + 0xB388) != 0) {
            u8 count = base[3];
            base[3] = count + 1;
            slots[count] = item;
        }
    }
}

// 0x800482A8 (112 bytes)
s32 func_800482A8(void *self) {
    u32 w0 = *(u32 *)self & 0x00FFFFFF;
    if (w0 != 0x00020101) {
        return 0;
    }
    u8 num = ((u8 *)self)[1];
    if (num <= 1) {
        return 0;
    }
    u8 idx = ((u8 *)self)[0x24];
    ResearchPlayer **players = (ResearchPlayer **)((u8 *)self + 8);
    ResearchPlayer *other = players[1 - (u32)idx];
    if ((other->playerFlags & 0x1000) != 0) {
        return 0;
    }
    f32 val = *(f32 *)((u8 *)other + 0x87E0);
    if (val > lbl_800F49F4) {
        return 1;
    }
    return 0;
}

// 0x80048D3C (108 bytes)
void func_80048D3C(void *self) {
    u8 count = ((u8 *)self)[3];
    ResearchPlayer **players = (ResearchPlayer **)((u8 *)self + 0x14);
    for (u32 i = 0; i < (u32)count; i++) {
        ResearchPlayer *p = players[i];
        func_80043FB0(p);
        *(u32 *)((u8 *)p + 0xB3A0) = *(u32 *)((u8 *)p + 0xB394);
    }
}

// 0x80048DA8 (132 bytes)
void func_80048DA8(void *self) {
    u8 count = ((u8 *)self)[1];
    ResearchPlayer **players = (ResearchPlayer **)((u8 *)self + 8);
    for (u32 i = 0; i < (u32)count; i++) {
        ResearchPlayer *p = players[i];
        u32 flags8738 = *(u32 *)((u8 *)p + 0x8738);
        if ((flags8738 & 0x10) != 0) {
            func_80035480((u8 *)p + 0x93C, 9);
        }
        *(u16 *)((u8 *)p + 0xB3E6) = 0;
    }
}

// 0x80048E2C (396 bytes)
void Initialise__8CTexSwapP24CHARACTERSET_INFORMATIONUcUc(ResearchTexSwap *self, CHARACTERSET_INFORMATION *info, u8 costumeId, u8 charId) {
    self->pCharInfo = info;
    self->unk90 = costumeId;
    self->unk91 = charId;
    if (self->hasAltCostume != 0) {
        char *pName = (char *)(lbl_8017FA68 + (u32)charId * 0xAF + (u32)costumeId * 0x36B);
        self->pAltTexNames = pName;
        self->unk92 = *(u8 *)pName;
        APP_LoadGDS__FP7PSR_GDSPc(self, pName + 0x61);
        for (u32 i = 0; i < (u32)self->unk92; i++) {
            self->pIndependentShaders[i] = PSR_ReturnIndependentShaderFromID(self, pName + 0x91 + i * 5);
        }
        APP_LoadGDS__FP7PSR_GDSPc(&self->gdsAlt, pName + 0x31);
        for (u32 j = 0; j < (u32)self->unk92; j++) {
            self->pAltIndependentShaders[j] = PSR_ReturnIndependentShaderFromID(&self->gdsAlt, pName + 0x91 + j * 5);
        }
    } else {
        char *pName = (char *)(lbl_8017FA68 + (u32)charId * 0xAF + (u32)costumeId * 0x36B);
        self->pAltTexNames = pName;
        self->unk92 = *(u8 *)pName;
        APP_LoadGDS__FP7PSR_GDSPc(self, pName + 1);
        for (u32 i = 0; i < (u32)self->unk92; i++) {
            self->pIndependentShaders[i] = PSR_ReturnIndependentShaderFromID(self, pName + 0x91 + i * 5);
        }
    }
    self->isCharred = 0;
    self->isAltActive = 0;
}

// 0x80048FB8 (228 bytes)
void SetupPancakeTextures__8CTexSwapP24CHARACTERSET_INFORMATION(ResearchTexSwap *self, CHARACTERSET_INFORMATION *pancakeInfo) {
    u32 w = *(u32 *)&self->unk90;
    u16 hi = (u16)(w >> 16);
    u8 val = (hi == 0x0202) ? 0x0B : self->unk90;
    self->unk93 = val;
    self->pPancakeCharInfo = pancakeInfo;
    if (self->hasAltCostume != 0) {
        char *base = (char *)(lbl_80182001 + (u32)self->unk93 * 0x68);
        self->unk94 = *(u8 *)base;
        APP_LoadGDS__FP7PSR_GDSPc(&self->gdsAltPancake, base + 1);
        for (u32 i = 0; i < (u32)self->unk94; i++) {
            self->pAltPancakeShaders[i] = PSR_ReturnIndependentShaderFromID(&self->gdsAltPancake, base + 0x31 + i * 5);
        }
        self->isAltPancakeActive = 0;
        SwapToAltPancakeTextures__8CTexSwap(self);
    }
}

// 0x8004909C (76 bytes)
void func_8004909C(ResearchTexSwap *self) {
    if (self->hasAltCostume != 0 && self->isAltActive == 0) {
        SwapToAltTextures__8CTexSwap(self);
    }
    UndoCharredTextures__8CTexSwap(self);
}

// 0x800490E8 (160 bytes)
void SwapToCharredTextures__8CTexSwap(ResearchTexSwap *self) {
    if (self->isCharred != 0) {
        return;
    }
    self->isCharred = 1;
    if (self->hasAltCostume != 0) {
        UndoAltTextures__8CTexSwap(self);
    }
    u8 count = self->unk92;
    if (count > 0) {
        u8 *dst = self->charredShaderIndices;
        void **shaders = self->pIndependentShaders;
        const char *nameBase = self->pAltTexNames + 0x91;
        for (u32 i = 0; i < (u32)count; i++) {
            CHR_OverrideSkinnedCharacterShader(
                self->pCharInfo,
                nameBase + i * 5,
                self,
                shaders[i],
                dst + i * 0x10
            );
        }
    }
}

// 0x80049188 (144 bytes)
void SwapToAltTextures__8CTexSwap(ResearchTexSwap *self) {
    if (self->isAltActive != 0) {
        return;
    }
    self->isAltActive = 1;
    u8 count = self->unk92;
    if (count > 0) {
        u8 *dst = self->altShaderIndices;
        void **shaders = self->pAltIndependentShaders;
        const char *nameBase = self->pAltTexNames + 0x91;
        for (u32 i = 0; i < (u32)count; i++) {
            CHR_OverrideSkinnedCharacterShader(
                self->pCharInfo,
                nameBase + i * 5,
                &self->gdsAlt,
                shaders[i],
                dst + i * 0x10
            );
        }
    }
}

// 0x80049218 (160 bytes)
void SwapToAltPancakeTextures__8CTexSwap(ResearchTexSwap *self) {
    if (self->isAltPancakeActive != 0) {
        return;
    }
    self->isAltPancakeActive = 1;
    u8 count = self->unk94;
    if (count > 0) {
        u8 *dst = self->altPancakeShaderIndices;
        void **shaders = self->pAltPancakeShaders;
        const char *nameBase = (const char *)(lbl_80182032 + (u32)self->unk93 * 0x68);
        for (u32 i = 0; i < (u32)count; i++) {
            CHR_OverrideSkinnedCharacterShader(
                self->pPancakeCharInfo,
                nameBase + i * 5,
                &self->gdsAltPancake,
                shaders[i],
                dst + i * 0x10
            );
        }
    }
}

// 0x800492B8 (144 bytes)
s32 UndoCharredTextures__8CTexSwap(ResearchTexSwap *self) {
    if (self->isCharred == 0) {
        return 0;
    }
    self->isCharred = 0;
    u8 count = self->unk92;
    if (count > 0) {
        u8 *src = self->charredShaderIndices;
        for (u32 i = 0; i < (u32)count; i++) {
            CHR_UndoOverrideSkinnedCharacterShader(self->pCharInfo, src + i * 0x10);
        }
    }
    if (self->hasAltCostume != 0) {
        SwapToAltTextures__8CTexSwap(self);
    }
    return 1;
}

// 0x80049348 (112 bytes)
void UndoAltTextures__8CTexSwap(ResearchTexSwap *self) {
    if (self->isAltActive == 0) {
        return;
    }
    self->isAltActive = 0;
    u8 count = self->unk92;
    if (count > 0) {
        u8 *src = self->altShaderIndices;
        for (u32 i = 0; i < (u32)count; i++) {
            CHR_UndoOverrideSkinnedCharacterShader(self->pCharInfo, src + i * 0x10);
        }
    }
}

// 0x800493B8 (112 bytes)
void Inititalise__12CCharacterAIP15PLYR_BASIC_INFOUcUc(void *self, PLYR_BASIC_INFO *info, u8 unk1, u8 unk2) {
    u8 *p = (u8 *)self;
    p[0x98] = unk1;
    p[0x99] = unk2;
    *(PLYR_BASIC_INFO **)(p + 0x60) = info;
    *(f32 *)(p + 0x8C) = lbl_800F4A34;
    *(f32 *)(p + 0x90) = lbl_800F4A34;
    u8 playerIndex = *(u8 *)((u8 *)info + 2);
    ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)playerIndex * 0xB400);
    *(ResearchPlayer **)(p + 0x64) = player;
    *(u8 **)(p + 0x68) = (u8 *)player + 0xB3A0;
    Reset__12CCharacterAI(self);
}

// 0x80049E34 (212 bytes)
void func_80049E34(void *self) {
    u8 *p = (u8 *)self;
    f32 f5C = lbl_800F4A5C;
    f32 f60 = lbl_800F4A60;
    *(f32 *)(p + 0x28) = f5C;
    *(u32 *)(p + 0x30) = 0;
    *(f32 *)(p + 0x44) = f60;
    *(s16 *)(p + 0x48) = -1;
    *(f32 *)(p + 0x0C) = f5C;
    *(f32 *)(p + 0x14) = f60;
    *(f32 *)(p + 0x10) = f5C;
    *(s16 *)(p + 0x18) = -1;
    *(f32 *)(p + 0x1C) = f5C;
    *(f32 *)(p + 0x20) = f5C;
    *(f32 *)(p + 0x24) = f5C;
    *(u32 *)(p + 0x2C) = 0;
    *(f32 *)(p + 0x34) = f60;
    *(s16 *)(p + 0x4A) = -1;
    s32 rnd = DUN_RandomNumber__Fii(0x32, 0x64);
    f32 val = (f32)(u8FramesPerSecond * rnd) / lbl_800F4A70;
    *(s16 *)(p + 0x58) = (s16)val;
}

// 0x80047CE8 (296 bytes)
void PowerupInput__12CPlayerStats(ResearchPlayerStats *self) {
    ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)self->playerIndex * 0xB400);
    if (player->charId == 9) {
        return;
    }
    u32 unk2D8B4 = *(u32 *)((u8 *)g_pGameGlob + 0x2D8B4);
    if (unk2D8B4 == 0) {
        return;
    }
    if (self->unk14 == 0) {
        self->unk14 = 1;
        self->unk0C = lbl_800F49C4;
    } else if (self->unk14 == 1) {
        u8 statVal = *(u8 *)((u8 *)player + 0xB2DA);
        f32 fFps = (f32)u8FramesPerSecond;
        f32 fStat = (f32)statVal;
        f32 scaled = (fStat + lbl_800F49D0) / lbl_800F49D4;
        f32 rate = (lbl_800F49D8 / fFps) * lbl_800F49DC * scaled;
        if (self->isBerserkActive != 0) {
            rate *= lbl_800F49E0;
        }
        self->unk0C += rate;
        if (self->unk0C > lbl_800F49D4) {
            self->unk0C = lbl_800F49D4;
        }
    }
}

// 0x80047EA8 (440 bytes)
void func_80047EA8(void *self, u8 b0, u8 b1, u8 b2, ResearchPlayer **pArray) {
    u8 *p = (u8 *)self;
    p[0] = b0;
    p[1] = b1;
    p[2] = b2;
    p[3] = b2;
    ResearchPlayer **slots8 = (ResearchPlayer **)(p + 8);
    for (u32 i = 0; i <= 2; i++) {
        if (i < (u32)p[1]) {
            slots8[i] = pArray[i];
        } else {
            slots8[i] = 0;
        }
    }
    ResearchPlayer **slots14 = (ResearchPlayer **)(p + 0x14);
    for (u32 j = 0; j <= 2; j++) {
        if (j < (u32)p[2]) {
            ResearchPlayer *player = slots8[j];
            slots14[j] = player;
            *(u32 *)((u8 *)player + 0xB388) = 1;
        } else {
            slots14[j] = 0;
            ResearchPlayer *player = slots8[j];
            if (player != 0) {
                *(u32 *)((u8 *)player + 0xB388) = 0;
                *(ResearchPlayer **)(p + 0x20) = slots8[j];
            }
        }
    }
    u32 w0 = *(u32 *)p & 0x00FFFF00;
    p[0x24] = (w0 == 0x00020100) ? 0 : 0xFF;

    ResearchMatchState *match = g_pGameGlob->pMatchState;
    if (match->unk5BF == 0) {
        *(u32 *)(p + 0x28) = 0;
        u8 count3 = p[3];
        for (u32 k = 0; k < (u32)count3; k++) {
            ResearchPlayer *player = slots14[k];
            *(u16 *)((u8 *)player + 0xB356) = 0;
        }
    } else if (match->unk5BF == 2) {
        ResearchPlayer *player = slots8[0];
        u32 fps = u8FramesPerSecond;
        *(u16 *)((u8 *)player + 0xB356) = (u16)(fps * 4);
        if (b0 == 1) {
            ResearchPlayer *p1 = slots8[1];
            *(u16 *)((u8 *)p1 + 0xB356) = (u16)(fps * 7);
        }
        *(u32 *)(p + 0x28) = 1;
    } else {
        ResearchPlayer *player = slots14[0];
        u32 fps = u8FramesPerSecond;
        *(u16 *)((u8 *)player + 0xB356) = (u16)(fps * 3);
        *(u32 *)(p + 0x28) = 1;
    }
    *(u32 *)(p + 0x2C) = 0;
}

// 0x80048060 (440 bytes)
void func_80048060(void *self) {
    u8 *p = (u8 *)self;
    p[0x24] = 0;
    *(u32 *)(p + 4) = 1;
    p[3] = p[2];
    *(u32 *)(p + 0x34) = 0;
    *(u32 *)(p + 0x30) = 0;
    ResearchPlayer **slots8 = (ResearchPlayer **)(p + 8);
    ResearchPlayer **slots14 = (ResearchPlayer **)(p + 0x14);
    for (u32 i = 0; i <= 2; i++) {
        if (i < (u32)p[2]) {
            ResearchPlayer *player = slots8[i];
            slots14[i] = player;
            *(u32 *)((u8 *)player + 0xB388) = 1;
        } else {
            slots14[i] = 0;
            if (i < (u32)p[1]) {
                ResearchPlayer *player = slots8[i];
                *(u32 *)((u8 *)player + 0xB388) = 0;
            }
        }
    }
    u32 w0 = *(u32 *)p & 0x00FFFF00;
    p[0x24] = (w0 == 0x00020100) ? 0 : 0xFF;
    g_pGameGlob->pEnvironment->allowSlide = 0;
    u8 count1 = p[1];
    for (u32 j = 0; j < (u32)count1; j++) {
        Reset__7CPlayer((CPlayer *)slots8[j]);
    }
    p[0x25] = (p[0] != 0) ? 1 : 0;
    ResearchMatchState *match = g_pGameGlob->pMatchState;
    if (*(u32 *)(p + 0x28) != 0 && match->unk5BF == 2 && p[0] == 1) {
        func_80048318(self);
    }
    if (match->unk5BF == 2 && p[0] == 1) {
        ResearchPlayer *target = (*(u32 *)(p + 0x28) != 0) ? slots8[0] : slots8[1];
        target->playerState = 0x43;
    }
}

// 0x80046030 (356 bytes)
void Initialise__8CPancakeP15PLYR_BASIC_INFO(void *self, PLYR_BASIC_INFO *info) {
    u8 *p = (u8 *)self;
    *(PLYR_BASIC_INFO **)(p + 0x276C) = info;
    u8 playerIndex = *(u8 *)((u8 *)info + 2);
    u8 charId = *(u8 *)((u8 *)info + 3);
    ResearchPlayer *player = (ResearchPlayer *)((u8 *)g_pGameGlob + 0x520 + (u32)playerIndex * 0xB400);
    *(ResearchPlayer **)(p + 0x2768) = player;
    *(Vec3F **)(p + 0x2774) = (Vec3F *)((u8 *)player + 0xB2F4);
    *(Vec3F **)(p + 0x2778) = (Vec3F *)((u8 *)player + 0xB300);
    *(Vec3F **)(p + 0x277C) = (Vec3F *)((u8 *)player + 0xAFEC);
    *(Vec3F **)(p + 0x2784) = (Vec3F *)((u8 *)player + 0xAFF8);

    u8 buf[12];
    memcpy(buf, lbl_800F489C, 11);
    buf[11] = 0;

    const char *charTable = (const char *)(lbl_8017D468 + (u32)charId * 0xD8);
    const char *name = charTable + 0x6E;
    if (charId == 2) {
        u8 cost = *(u8 *)((u8 *)player + 0x8743);
        if (cost == 2) {
            name = (const char *)buf;
        }
    }
    char path[128];
    strcpy(path, charTable + 0x40);
    strcat(path, name);
    CHARACTERSET_INFORMATION *charInfo = (CHARACTERSET_INFORMATION *)(p + 0x6B4);
    PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION(path, charInfo);
    p[0x271C] = 0xFF;
    *(u16 *)(p + 0x271A) = 0;
    *(u16 *)(p + 0x271E) = 4;
    *(s16 *)(p + 0x2726) = -1;
    *(u32 *)(p + 0x26FC) = 0;
    *(u16 *)(p + 0x2788) = CHR_ReturnNumberOfFrames(charInfo, 0);
    SetupPancakeTextures__8CTexSwapP24CHARACTERSET_INFORMATION(&player->texSwap, charInfo);
}

// 0x80046194 (264 bytes)
void StartPancake__8CPancake(void *self) {
    u8 *p = (u8 *)self;
    f32 fVal = lbl_800F48A8;
    ResearchPlayer *player = *(ResearchPlayer **)(p + 0x2768);
    *(u16 *)(p + 0x2718) = 0;
    *(u16 *)(p + 0x2714) = 0;
    *(u16 *)(p + 0x2716) = 1;
    *(f32 *)(p + 0x2780) = fVal;
    *(f32 *)(p + 0x2710) = fVal;
    *(f32 *)((u8 *)player + 0xB31C) = fVal;
    u16 halfFps = (u16)(u8FramesPerSecond / 2);
    *(u32 *)((u8 *)player + 0xB3E0) |= 0x20;
    void *pEnv2 = *(void **)((u8 *)g_pGameGlob + 0x2D878);
    func_8002AB00(pEnv2, (u32)halfFps, 5, lbl_800F48AC);
    Vec3F pos = *(Vec3F *)((u8 *)player + 0xB2F4);
    pos.y += lbl_800F48B0;
    void *pSfx = *(void **)((u8 *)g_pGameGlob + 0x2D888);
    CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(pSfx, 0x25, &pos, fVal, 0, 0, 0, 0);
}

// 0x800465B8 (148 bytes)
void PreRenderProcess__8CPancake(void *self) {
    u8 *p = (u8 *)self;
    u32 unk2770 = *(u32 *)(p + 0x2770);
    CHARACTERSET_INFORMATION *charInfo = (CHARACTERSET_INFORMATION *)(p + 0x6B4);
    f32 f13 = lbl_800F48D4;
    u16 unk2714 = *(u16 *)(p + 0x2714);
    u16 unk2716 = *(u16 *)(p + 0x2716);
    f32 unk2710 = *(f32 *)(p + 0x2710);
    *(u32 *)(p + 0x26F8) = unk2770;

    u8 buf58[0x20];
    *(f32 *)(buf58 + 0) = f13;
    *(u16 *)(buf58 + 4) = unk2714;
    *(u16 *)(buf58 + 6) = unk2716;
    *(f32 *)(buf58 + 8) = unk2710;

    void *constructor = CHR_ReturnFrameConstructor(p, charInfo, 0, buf58);
    u8 buf30[0x20];
    *(void **)buf30 = self;
    CHR_FrameInterpolate(buf30, constructor);
    u16 unk271A = *(u16 *)(p + 0x271A);
    CHR_CalculateCharacterJoints(p + 0x134, charInfo, buf30, unk271A);
}

// 0x8003CE3C (264 bytes)
void func_8003CE3C(void *self) {
    *(u32 *)((u8 *)self + 0x270) = 0;
    for (u32 i = 0; i < 4; i++) {
        s32 id = (s32)PSR_ReturnGeometryFromID(lbl_801AB980, (const char *)lbl_8017EFA4[i]);
        u8 *src = *(u8 **)(lbl_801AB980 + 8) + id * 0x9C;
        u8 *dst = (u8 *)self + i * 0x9C;
        memcpy(dst, src, 0x9C);
        *(u32 *)(dst + 0xC) |= 0x28000000;
        lbl_8017EFF0[i] = lbl_800F40EC;
    }
}

// 0x8003DBF4 (240 bytes)
void PLYR_CheckStickWaggle__FP7CPlayerP12STICK_WAGGLEUc(void *player, STICK_WAGGLE *waggle, u8 stick) {
    u32 axisX, axisY;
    if (stick != 0) {
        axisX = 0x16;
        axisY = 0x17;
    } else {
        axisX = 0x18;
        axisY = 0x19;
    }
    void *pPad = *(void **)((u8 *)g_pGameGlob + 0x4FC);
    Vec3F vec;
    vec.x = func_800065fc(pPad, axisX, (u32)player);
    vec.y = lbl_800F4174;
    vec.z = -func_800065fc(pPad, axisY, (u32)player);

    f32 angle = MATHS_GetXZAngleOfVec__FP5Vec3F(&vec);
    u8 dir;
    if (angle < lbl_800F4178) {
        dir = 0;
    } else if (angle < lbl_800F417C) {
        dir = 1;
    } else if (angle >= lbl_800F4180) {
        dir = 3;
    } else {
        dir = 2;
    }

    if (dir != waggle->prevDir) {
        waggle->prevDir = dir;
        waggle->count++;
    }
}

// 0x8003E028 (392 bytes)
s32 PLYR_CheckRightStickInput__FUcUcUc(u8 r3_val, u8 playerIdx, u8 r5_val) {
    void *pPad = *(void **)((u8 *)g_pGameGlob + 0x4FC);
    u8 *pState = (u8 *)g_pGameGlob + playerIdx * 0xB400 + 0xB868;

    Vec3F vec;
    vec.x = func_800065fc(pPad, 0x19, r3_val);
    vec.y = lbl_800F41A4;
    vec.z = func_800065fc(pPad, 0x18, r3_val);

    s32 result = 0;
    if (vec.x == lbl_800F41A4 && vec.z == lbl_800F41A4) {
        *(f32 *)(pState + 4) = lbl_800F41A8;
    } else {
        f32 angle = MATHS_GetXZAngleOfVec__FP5Vec3F(&vec);
        f32 prevAngle = *(f32 *)(pState + 4);
        if (prevAngle == lbl_800F41A8) {
            *(f32 *)(pState + 4) = angle;
            *(f32 *)(pState + 0) = angle;
        } else {
            f32 diff;
            if (angle < prevAngle) {
                diff = (angle + lbl_800F41AC) - prevAngle;
            } else {
                diff = angle - prevAngle;
            }
            if (diff <= lbl_800F41B0) {
                f32 p = *(f32 *)(pState + 4);
                f32 s = *(f32 *)(pState + 0);
                if (p < s) {
                    if (angle >= s) result = 1;
                } else {
                    if (angle < p) {
                        if (angle >= s) result = 1;
                    } else if (angle < s) {
                        result = 1;
                    }
                }
                *(f32 *)(pState + 4) = angle;
            } else {
                *(f32 *)(pState + 4) = lbl_800F41A8;
            }
        }
    }
    return result;
}

// 0x8003D9FC (448 bytes)
u64 PLYR_InputGetInputs__FUcUcUc(u8 playerIdx, u8 charIdx, u8 unk) {
    if (playerIdx == 0x63) return 0ULL;

    void *pPad = *(void **)((u8 *)g_pGameGlob + 0x4FC);
    u64 mask = 0ULL;

    for (u32 i = 0; i < 20; i++) {
        u8 *entry = lbl_801A5C3C + i * 4;
        u16 btn = *(u16 *)entry;
        u8 mode = entry[2];
        u8 checkType = entry[3];

        u32 res = 0;
        if (mode == 1) {
            res = func_80006838(pPad, btn, playerIdx);
        } else if (mode == 2) {
            res = func_8000685c(pPad, btn, playerIdx);
        } else if (mode == 3) {
            res = func_80006894(pPad, btn, playerIdx);
        } else if (mode == 4) {
            res = func_8000687c(pPad, btn, playerIdx);
        }

        s32 active = 0;
        if (checkType <= 1) {
            if (res != 0) active = 1;
        } else if (checkType == 2) {
            if (res == btn) active = 1;
        }

        if (active) {
            mask |= (1ULL << i);
        }
    }

    if (*(u32 *)((u8 *)g_pGameGlob + 0x2D8B4) == 0) {
        mask &= ~0x4000ULL;
        if (PLYR_CheckRightStickInput__FUcUcUc(playerIdx, charIdx, 0) != 0) {
            mask |= 0x4000ULL;
        }
    }

    return mask;
}

// 0x8003BBE0 (444 bytes)
void UnFreezePlayer__11CPlayerAnim(void *self) {
    u8 *pAnim = (u8 *)self;
    u8 *player = *(u8 **)(pAnim + 0x834);
    u32 pflags = *(u32 *)(player + 0xB3E0);
    if (!(pflags & 0x800)) return;

    *(u32 *)(player + 0xB3E0) &= ~0x800;
    *(u8 *)(player + 0xAFCD) &= ~1;

    u8 *basicInfo = *(u8 **)(pAnim + 0x84C);
    u8 playerIdx = basicInfo[2];
    void *pSfx = *(void **)((u8 *)g_pGameGlob + 0x2D888);
    *(u32 *)((u8 *)pSfx + 0x88 + playerIdx * 4) = 0;

    *(u32 *)(player + 0xB3E0) &= ~0x4000;

    if (pAnim[0x7E04] == 0x3D) {
        u8 *match = *(u8 **)((u8 *)g_pGameGlob + 0x518);
        if (match[0x5BD] == 0) {
            u8 handle[8];
            func_8007b7f4(handle, *(void **)((u8 *)g_pGameGlob + 0x2D894), 8);
            func_8007c2f0(handle);
        }
        func_80035480(self, 9);
    }

    u8 *match = *(u8 **)((u8 *)g_pGameGlob + 0x518);
    if (match[0x5BD] == 4) {
        void *pCamera = *(void **)((u8 *)g_pGameGlob + 0x2D880);
        func_8006af90(pCamera, basicInfo[0]);
        if (*(u32 *)(player + 0xB3E0) & 0x10000) {
            u8 handle[8];
            if (basicInfo[0] == 0) {
                func_8007b7f4(handle, *(void **)((u8 *)g_pGameGlob + 0x2D894), 7);
            } else {
                func_8007b7f4(handle, *(void **)((u8 *)g_pGameGlob + 0x2D894), 8);
            }
            func_8007c2f0(handle);
            func_80035480(self, 0x3C);
        } else {
            u8 handle[8];
            func_8007b7f4(handle, *(void **)((u8 *)g_pGameGlob + 0x2D894), 5);
            func_8007c2f0(handle);
        }
    }

    *(u32 *)(player + 0xB3E0) &= ~0x10000;
    *(f32 *)(pAnim + 0x7DE4) = lbl_800F4024;
}

// 0x8003BEC4 (488 bytes)
s32 KnockedOverByForce__11CPlayerAnimP5Vec3FffbN24(void *self, Vec3F *forcePos, f32 damage, f32 radius, u32 falloffType, u32 b6, u32 b7) {
    u8 *pAnim = (u8 *)self;
    Vec3F *playerPos = *(Vec3F **)(pAnim + 0x89C);
    Vec3F diff;
    diff.x = playerPos->x - forcePos->x;
    diff.y = playerPos->y - forcePos->y;
    diff.z = playerPos->z - forcePos->z;

    f32 dist = MATHS_VectorMagnitude__FP5Vec3F(&diff);
    f32 factor = lbl_800F4028;

    if (falloffType != 0) {
        if (dist > radius) return 0;
        if (radius == lbl_800F402C) return 0;
        factor = lbl_800F4028 - (dist / radius);
    } else {
        factor = lbl_800F4030;
        MATHS_VectorNormalise__FP5Vec3F(&diff);
    }

    if (func_8003c0ac(self, 0) != 0 || *(u8 *)(*(u8 **)(pAnim + 0x834) + 0xB36C) == 1) {
        if (b7 == 0) return 0;
    }

    u8 *basicInfo = *(u8 **)(pAnim + 0x84C);
    u8 *player = *(u8 **)(pAnim + 0x834);
    if (basicInfo[3] == 9) {
        EndBerserk__12CPlayerStats((ResearchPlayerStats *)(player + 0x87BC));
    }
    DamagePlayer__12CPlayerStatsfb(player + 0x87BC, damage, 0);

    u32 bitIdx = *(u32 *)(lbl_8017E3E0 + 0x34);
    Vec3F *tableVec = (Vec3F *)(lbl_8017E3E0 + 0x1C);
    if (bitIdx == 0xFF) bitIdx = 0;

    if (b6 != 0) {
        *(u32 *)(pAnim + 0x7DF4) |= 0x400000;
    } else {
        *(u32 *)(pAnim + 0x7DF4) |= (1 << bitIdx);
    }

    Vec3F *pVel = (Vec3F *)(player + 0xB2DC);
    pVel->x = (diff.x * factor * tableVec->x) / lbl_800F4034;
    pVel->y = tableVec->y;
    pVel->z = (diff.z * factor * tableVec->z) / lbl_800F4034;
    return 1;
}

// 0x80044B7C (640 bytes)
void DropCarried__13CPlayerObjectb(void *self, u32 b) {
    u8 *pObj = (u8 *)self;
    u8 carried = pObj[0x3E];
    if (carried == 0x63) return;

    if (carried == 0xC7) {
        u8 *player = *(u8 **)pObj;
        Vec3F pos;
        pos.x = *(f32 *)(player + 0xB2E8);
        pos.y = lbl_800F4800;
        pos.z = *(f32 *)(player + 0xB2F0);
        ThrowOtherPlayer__13CPlayerObjectP5Vec3Ffb(self, &pos, lbl_800F4804, 0);
    } else if ((u8)(carried + 0x3B) <= 1) {
        pObj[0x41] = 0;
        u8 *player = *(u8 **)pObj;
        u32 fps = *(u32 *)0x800FC960;
        if (*(u8 *)(player + 0xB3EC) != 0) {
            if (*(u32 *)(player + 0x87D8) != 0) {
                *(f32 *)(pObj + 0x30) = (f32)(fps * 2);
            } else {
                *(f32 *)(pObj + 0x30) = (f32)(fps * 10);
            }
        } else {
            if (*(u32 *)(player + 0x87D8) != 0) {
                *(f32 *)(pObj + 0x30) = (f32)fps * lbl_800F4810;
            } else {
                *(f32 *)(pObj + 0x30) = (f32)(fps * 3);
            }
        }
    } else {
        void *pEnv = *(void **)((u8 *)g_pGameGlob + 0x2D87C);
        if (*(u32 *)(pObj + 0x38) != 0) {
            *(u32 *)(pObj + 0x38) = 0;
            u8 *targetObj = (u8 *)pEnv + 0x22AC + carried * 0x1BB0;
            u8 *match = *(u8 **)((u8 *)g_pGameGlob + 0x518);
            if (match[0x5BD] == 0xB) {
                u8 *sub = *(u8 **)(targetObj + 0x1B94);
                if (sub[0x85] == 0) {
                    void *pCamera = *(void **)((u8 *)g_pGameGlob + 0x2D880);
                    func_80072570(pCamera, *(void **)pObj);
                }
            }
            func_80030e64(pEnv, carried, 8, 0);
        } else {
            if (b != 0) {
                func_80030e64(pEnv, carried, 8, 1);
            } else {
                func_80031e44(pEnv, carried, pObj + 8);
                u8 handle[8];
                func_8007B844(handle, *(void **)((u8 *)g_pGameGlob + 0x2D894), 0xC);
                func_8007c2f0(handle);
            }
        }
    }

    u8 *player = *(u8 **)pObj;
    pObj[0x3E] = 0x63;
    pObj[0x3D] = 0;
    *(f32 *)(pObj + 0x34) = lbl_800F4814;
    func_80047E10(player + 0x87BC);
}

// 0x80048758 (332 bytes)
void func_80048758(void *self) {
    u8 *p = (u8 *)self;
    u8 state = p[0x25];
    if (state == 0) {
        u8 *match = *(u8 **)((u8 *)g_pGameGlob + 0x518);
        if (match[0x5BF] == 2) {
            func_800427DC(*(void **)(p + 0x14));
        } else {
            u8 count = p[1];
            for (u32 i = 0; i < count; i++) {
                func_800427DC(*(void **)(p + 8 + i * 4));
            }
        }
    } else if (state == 2 || state == 6) {
        u8 count = p[1];
        for (u32 i = 0; i < count; i++) {
            func_800427DC(*(void **)(p + 8 + i * 4));
        }
    } else if (state == 4 || state == 5 || state == 9) {
        u8 count = p[3];
        for (u32 i = 0; i < count; i++) {
            func_800427DC(*(void **)(p + 0x14 + i * 4));
        }
    }
}

// 0x80048BF0 (332 bytes)
void func_80048BF0(void *self) {
    u8 *p = (u8 *)self;
    u8 state = p[0x25];
    if (state == 0) {
        func_800488a4(self);
        u8 *match = *(u8 **)((u8 *)g_pGameGlob + 0x518);
        if (match[0x5BF] == 2) {
            func_80040bd8(*(void **)(p + 0x14));
        } else {
            u8 count = p[1];
            for (u32 i = 0; i < count; i++) {
                func_80040bd8(*(void **)(p + 8 + i * 4));
            }
        }
    } else if (state == 2 || state == 6) {
        u8 count = p[1];
        for (u32 i = 0; i < count; i++) {
            func_80040bd8(*(void **)(p + 8 + i * 4));
        }
    } else if (state == 4 || state == 9) {
        u8 count = p[3];
        for (u32 i = 0; i < count; i++) {
            func_80040bd8(*(void **)(p + 0x14 + i * 4));
        }
    } else if (state == 3 || state == 5) {
        u8 *match = *(u8 **)((u8 *)g_pGameGlob + 0x518);
        if (match[0x5BF] == 2) {
            func_80040bd8(*(void **)(p + 0x14));
        } else {
            u8 count = p[1];
            for (u32 i = 0; i < count; i++) {
                func_80040bd8(*(void **)(p + 8 + i * 4));
            }
        }
    }
}

// 0x8004A0F4 (192 bytes)
s32 func_8004A0F4(void *self, void *pBox, Vec3F *posA, Vec3F *posB, u8 *pTimer) {
    if (posB->y < posA->y) return 0;

    f32 maxY = *(f32 *)((u8 *)pBox + 0x10);
    if (posB->y - lbl_800F4A7C >= maxY) return 0;

    if (*pTimer != 0) return 1;

    f32 dx = posA->x - posB->x;
    f32 dz = posA->z - posB->z;
    f32 dist = sqrtf(dx * dx + dz * dz);
    if (dist > lbl_800F4A80) return 0;

    u32 fps = *(u32 *)0x800FC960;
    *pTimer = (u8)(fps * 3);
    return 1;
}

// 0x8004A414 (272 bytes)
s32 func_8004A414(void *self, Vec3F *pos1, Vec3F *pos2) {
    u8 *nav = *(u8 **)((u8 *)g_pGameGlob + 0x4B8);
    u8 count = nav[0x7CC];

    for (u32 i = 0; i < count; i++) {
        u8 *box = nav + i * 0x7C;
        if (!(box[0x79] & 1)) continue;

        f32 minX = *(f32 *)(box + 0x00);
        f32 maxX = *(f32 *)(box + 0x0C);
        f32 minY = *(f32 *)(box + 0x04);
        f32 maxY = *(f32 *)(box + 0x10);
        f32 minZ = *(f32 *)(box + 0x08);
        f32 maxZ = *(f32 *)(box + 0x14);

        if (pos1->x > minX && pos1->x < maxX &&
            pos1->y > minY && pos1->y < maxY &&
            pos1->z > minZ && pos1->z < maxZ) {
            if (pos2->x > minX && pos2->x < maxX &&
                pos2->y > minY && pos2->y < maxY &&
                pos2->z > minZ && pos2->z < maxZ) {
                return 1;
            } else {
                pos2->x = *(f32 *)(box + 0x18);
                pos2->y = *(f32 *)(box + 0x1C);
                pos2->z = *(f32 *)(box + 0x20);
                return 1;
            }
        }
    }
    return 0;
}

// 0x80049428 (720 bytes)
void Reset__12CCharacterAI(void *self) {
    u8 *p = (u8 *)self;
    u8 *basicInfo = *(u8 **)(p + 0x60);
    u8 charId = basicInfo[3];
    u8 *src = lbl_801824E8 + charId * 0x13;
    u8 *dst = p + 0x2E0;

    *(u32 *)(dst + 0x0) = *(u32 *)(src + 0x0);
    *(u32 *)(dst + 0x4) = *(u32 *)(src + 0x4);
    *(u32 *)(dst + 0x8) = *(u32 *)(src + 0x8);
    *(u32 *)(dst + 0xC) = *(u32 *)(src + 0xC);
    *(u16 *)(dst + 0x10) = *(u16 *)(src + 0x10);
    *(u8 *)(dst + 0x12) = *(u8 *)(src + 0x12);

    func_800496f8(self);
    func_80049E34(self);

    *(u32 *)(p + 0x88) = 0;
    p[0x6C] = 0x42;

    for (u32 i = 0; i < 4; i++) {
        *(u16 *)(p + 0x6E + i * 2) = 0;
        *(u32 *)(p + 0x78 + i * 4) = 0;
    }

    p[0x41] = 0;
    p[0x40] = 0;
    p[0x5A] = 0;
    *(u32 *)(p + 0x9C) = 0;
    *(u16 *)(p + 0x5C) = 0;

    *(u32 *)(p + 0x300) = (charId == 9);
    *(u32 *)(p + 0x308) = (charId == 8);

    u8 *match = *(u8 **)((u8 *)g_pGameGlob + 0x518);
    *(u32 *)(p + 0x304) = (match[0x5BF] == 1);
    *(u32 *)(p + 0x30C) = (match[0x5BF] == 2);

    p[0xA2] = 0x63;
    p[0xA1] = 0x63;
    p[0xA0] = 0x63;
    *(u32 *)(p + 0xA4) = 0;

    u8 *nav = *(u8 **)((u8 *)g_pGameGlob + 0x4B8);
    u8 boxCount = nav[0x7CC];
    for (u32 b = 0; b < boxCount; b++) {
        u8 ptCount = nav[b * 0x7C + 0x78];
        for (u32 pt = 0; pt < ptCount; pt++) {
            p[0xB0 + b * 8 + pt] = 0;
        }
    }

    p[0x2C2] = (u8)-1;
    s32 randNum = DUN_RandomNumber__Fii(0, 100);
    *(f32 *)(p + 0x2C4) = ((f32)randNum / lbl_800F4A40) + lbl_800F4A44;
    *(f32 *)(p + 0x2C8) = lbl_800F4A48;

    f32 randF = DUN_frand__Fv();
    u32 fps = *(u32 *)0x800FC960;
    f32 fpsF = (f32)fps * lbl_800F4A58;
    *(f32 *)(p + 0x2CC) = (randF + lbl_800F4A4C) * fpsF;

    *(u16 *)(p + 0x2F4) = (u16)(fps * 20);
    *(f32 *)(p + 0x154) = lbl_800F4A48;
    p[0x131] = 0;
    p[0x138] = (u8)-1;
    *(f32 *)(p + 0x2D8) = lbl_800F4A40;
    *(u32 *)(p + 0x148) = 0;
    *(u16 *)(p + 0x132) = 0;
    p[0x130] = 0;
    *(f32 *)(p + 0x2F8) = lbl_800F4A48;
    *(f32 *)(p + 0x2FC) = lbl_800F4A48;
    *(u32 *)(p + 0x134) = 0;
    *(u32 *)(p + 0x2DC) = 0;
    *(u32 *)(p + 0x13C) = 0;
    *(u16 *)(p + 0x13A) = 0;
    *(u32 *)(p + 0x140) = 0;
    *(f32 *)(p + 0x144) = lbl_800F4A48;
    *(f32 *)(p + 0x14C) = lbl_800F4A48;
    *(f32 *)(p + 0x150) = lbl_800F4A48;
}

// 0x80049F08 (492 bytes)
void func_80049F08(void *self, Vec3F *targetPos, Vec3F *curPos, Vec3F *outPos) {
    u8 *p = (u8 *)self;
    *outPos = *curPos;

    s32 idx = func_8004aa84(self, curPos, outPos, lbl_800F4A74);
    if (idx < 0) {
        p[0xA2] = 0x63;
        p[0xA0] = 0x63;
        p[0xA1] = 0x63;
        return;
    }

    u8 *entry = p + 0x158 + idx * 0x14;
    u8 owner = entry[0x10];
    if (owner != p[0xA2]) {
        p[0xA1] = 0x63;
        p[0xA0] = 0x63;
        p[0xA2] = owner;
    }

    f32 distCur = MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0(targetPos, curPos);
    u8 bestDir = 0x63;
    f32 bestDist = lbl_800F4A78;
    u32 allCloser = 1;

    for (u32 i = 0; i < 4; i++) {
        Vec3F cand;
        f32 radius = *(f32 *)(entry + 0xC);
        cand.x = *(f32 *)(entry + 0x0) + radius * lbl_8017E684[i];
        cand.y = *(f32 *)(entry + 0x4);
        cand.z = *(f32 *)(entry + 0x8) + radius * lbl_8017E694[i];

        f32 dCur = MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0(curPos, &cand);
        if (dCur < distCur) {
            f32 dTgt = MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0(targetPos, &cand);
            allCloser = 0;
            if (dTgt < bestDist) {
                bestDist = dTgt;
                bestDir = (u8)i;
            }
        }
    }

    if (bestDir != 0x63 && p[0xA1] != bestDir && p[0xA0] != bestDir) {
        p[0xA1] = p[0xA0];
        p[0xA0] = bestDir;
    }

    if (allCloser == 0 && p[0xA0] != 0x63) {
        u8 dir = p[0xA0];
        f32 radius = *(f32 *)(entry + 0xC);
        outPos->x = *(f32 *)(entry + 0x0) + radius * lbl_8017E684[dir];
        outPos->y = *(f32 *)(entry + 0x4);
        outPos->z = *(f32 *)(entry + 0x8) + radius * lbl_8017E694[dir];
    }
}

// 0x8004A1B4 (608 bytes)
void func_8004A1B4(void *self, Vec3F *targetPos, Vec3F *curPos, Vec3F *outPos) {
    u8 *p = (u8 *)self;
    u8 *nav = *(u8 **)((u8 *)g_pGameGlob + 0x4B8);
    *outPos = *curPos;

    if (nav[0x7CC] == 0) {
        func_80049F08(self, targetPos, outPos, outPos);
        return;
    }

    if (func_8004A414(self, targetPos, outPos) == 1) {
        func_80049F08(self, targetPos, outPos, outPos);
        return;
    }

    u8 count = nav[0x7CC];
    for (u32 i = 0; i < count; i++) {
        u8 *box = nav + i * 0x7C;
        u8 flags = box[0x79];
        if ((flags & 1) != 0 || (flags & 2) != 0) continue;

        f32 minX = *(f32 *)(box + 0x00);
        f32 maxX = *(f32 *)(box + 0x0C);
        f32 minY = *(f32 *)(box + 0x04);
        f32 maxY = *(f32 *)(box + 0x10);
        f32 minZ = *(f32 *)(box + 0x08);
        f32 maxZ = *(f32 *)(box + 0x14);

        if (curPos->x <= minX || curPos->x >= maxX ||
            curPos->y <= minY || curPos->y >= maxY ||
            curPos->z <= minZ || curPos->z >= maxZ) {
            continue;
        }

        if (*(u32 *)(p + 0xA8) == 0 || *(u32 *)(p + 0x134) != 0) {
            if (targetPos->x > minX && targetPos->x < maxX &&
                targetPos->y > minY && targetPos->y < maxY &&
                targetPos->z > minZ && targetPos->z < maxZ) {
                func_80049F08(self, targetPos, outPos, outPos);
                return;
            }
        }

        s32 wpIdx = func_8004a928(self, targetPos, box, 1);
        if (wpIdx == -1) continue;

        Vec3F *wpPos = (Vec3F *)(box + 0x18 + wpIdx * 0xC);
        u8 *pTimer = p + 0xB0 + i * 8 + wpIdx;
        if (func_8004A0F4(self, box, wpPos, targetPos, pTimer) != 0) {
            s32 wp2 = func_8004a928(self, targetPos, box, 0);
            Vec3F *wp2Pos = (Vec3F *)(box + 0x18 + wp2 * 0xC);
            *outPos = *wp2Pos;
            func_80049F08(self, targetPos, outPos, outPos);
            return;
        } else {
            *(u16 *)(p + 0x2D0) += 1;
            func_8004A1B4(self, targetPos, wpPos, outPos);
            func_80049F08(self, targetPos, outPos, outPos);
            return;
        }
    }

    func_80049F08(self, targetPos, outPos, outPos);
}

// 0x800467AC (472 bytes)
void Update__12CPlayerShock(void *self) {
    u8 *p = (u8 *)self;
    u8 playerIdx = p[1];
    if (playerIdx == 0x63 || *(u32 *)(p + 0xC) != 0 || p[6] != 0 || p[3] == 0xFF) {
        return;
    }

    u8 shockId = p[3];
    u8 stepIdx = p[7];
    u8 *table = (u8 *)lbl_8017F370;
    u8 *entry = table + shockId * 0x32;
    u8 numSteps = entry[0x30];

    u32 stop = (shockId >= 7 || stepIdx >= numSteps);
    u16 lastStepTime = *(u16 *)(entry + (numSteps - 1) * 4);
    u16 timer = *(u16 *)(p + 4);
    if (timer > lastStepTime) stop = 1;

    if (stop) {
        StopShocks__12CPlayerShock((ResearchPlayerShock *)self);
        return;
    }

    u32 fps = *(u32 *)0x800FC960;
    u16 inc = (fps > 30) ? 1 : 2;

    u8 *step = entry + stepIdx * 4;
    u16 stepTime = *(u16 *)step;
    if (timer >= stepTime) {
        u8 action = step[2];
        u8 val = step[3];
        void *pPad = *(void **)((u8 *)g_pGameGlob + 0x4FC);
        if (action == 0) {
            if (val == 0xFF && *(u32 *)(p + 8) == 0) {
                *(u32 *)(p + 8) = 1;
                func_800066EC(pPad, 1, playerIdx);
            } else if (val == 0 && *(u32 *)(p + 8) != 0) {
                *(u32 *)(p + 8) = 0;
                func_800066EC(pPad, 0, playerIdx);
            }
        } else {
            func_8000672C(pPad, val, playerIdx);
        }

        stepIdx++;
        p[7] = stepIdx;
        if (stepIdx == numSteps) {
            p[7] = 0;
            *(u16 *)(p + 4) = 0;
            p[3] = 0xFF;
        }
    }

    *(u16 *)(p + 4) += inc;
}

// 0x800471F8 (628 bytes)
u64 Update__12CPlayerStatsUl(void *self, u32 dummy, u32 inHi, u32 inLo) {
    u8 *p = (u8 *)self;
    u8 playerIdx = p[0];
    u8 *player = (u8 *)g_pGameGlob + playerIdx * 0xB400;

    if (*(u32 *)(player + 0xB8A8) == 0) {
        return ((u64)inHi << 32) | inLo;
    }

    u8 *match = *(u8 **)((u8 *)g_pGameGlob + 0x518);
    if (*(u32 *)(match + 0x5CC) != 0) {
        u8 charIdx = p[1];
        u8 *matchInfo = *(u8 **)((u8 *)g_pGameGlob + 0x2D540);
        u8 *targetPlayer = *(u8 **)(matchInfo + charIdx * 0x38);
        TagRechargeHealth__12CPlayerStats((ResearchPlayerStats *)(targetPlayer + 0x87BC));
    }

    f32 displayHealth = *(f32 *)(p + 0x2C);
    f32 actualHealth = *(f32 *)(p + 0x24);
    if (displayHealth > actualHealth) {
        displayHealth -= lbl_800F4948;
        *(f32 *)(p + 0x2C) = displayHealth;
    } else if (displayHealth < actualHealth) {
        displayHealth += lbl_800F4948;
        *(f32 *)(p + 0x2C) = displayHealth;
    }

    if (*(u32 *)(p + 0x1C) != 0) {
        u16 timer = *(u16 *)(p + 0x20);
        if (timer == 0) {
            inLo |= 0x80000000;
            EndBerserk__12CPlayerStats((ResearchPlayerStats *)self);
        } else {
            *(u16 *)(p + 0x20) = timer - 1;
        }
    }

    u32 bitA = ((inHi << 18) | (inLo >> 14)) & 1;
    if (bitA != 0) {
        PowerupInput__12CPlayerStats((ResearchPlayerStats *)self);
    } else {
        u32 b1 = ((inHi << 27) | (inLo >> 5)) & 1;
        u32 b2 = ((inHi << 26) | (inLo >> 6)) & 1;
        u32 b3 = ((inHi << 25) | (inLo >> 7)) & 1;
        u32 b4 = ((inHi << 12) | (inLo >> 20)) & 1;
        if (b1 != 0 || b2 != 0 || b3 != 0 || b4 != 0) {
            p[0x14] = 0;
            *(f32 *)(p + 0x10) = *(f32 *)(p + 0xC);
        } else {
            p[0x14] = 0;
        }
    }

    f32 powerupVal = *(f32 *)(p + 0x10);
    if (powerupVal >= lbl_800F494C) {
        p[0x30] = 2;
    } else if (powerupVal >= lbl_800F4950) {
        p[0x30] = 1;
    } else {
        p[0x30] = 0;
    }

    u16 unk28 = *(u16 *)(p + 0x28);
    if (unk28 != 0) {
        unk28--;
        *(u16 *)(p + 0x28) = unk28;
        if (unk28 == 0) {
            u8 *pPlayer2 = (u8 *)g_pGameGlob + playerIdx * 0xB400 + 0x520;
            if (pPlayer2[0x8740] != 0x12) {
                Vec3F pos;
                pos.x = *(f32 *)(pPlayer2 + 0xB2E8);
                pos.y = lbl_800F4954;
                pos.z = *(f32 *)(pPlayer2 + 0xB2F0);
                ThrowOtherPlayer__13CPlayerObjectP5Vec3Ffb(pPlayer2 + 0x8770, &pos, lbl_800F4958, 0);
                *(u32 *)(pPlayer2 + 0x8730) |= 0x8000;
            }
        }
    }

    return ((u64)inHi << 32) | inLo;
}


// =========================================================================
// BATCH 9: Environment, Hazards, Generators, Navigation (16 functions, 1316 B)
// =========================================================================

extern f32 lbl_800F29AC;
extern u32 lbl_800FC960;
u32 func_80004bbc(void);
void func_8002EB60(void *self, u8 flamerIdx);
void func_8002EBCC(void *self, u8 flamerIdx);
void func_8002F3EC(u32 r3, u32 r4);

// 1. 0x8002F64C (12 bytes)
void ActivateAllObjects__12CEnvironment(void *self) {
    *(u32 *)((u8 *)self + 0x1FF0) = 1;
}

// 2. 0x8002F334 (4 bytes)
__attribute__((naked)) void RenderHazards__8CHazards(void *self) { __asm__ volatile ("blr"); }

// 3. 0x8002EB00 (32 bytes)
void SwitchDeadFlamerOn__8CHazardsUc(void *self, u8 flamerIdx) {
    u8 *flamer = (u8 *)self + flamerIdx * 0x1A0;
    if (flamer[0x19C] == 5) {
        flamer[0x19C] = 0;
    }
}

// 4. 0x8002EBCC (40 bytes)
void func_8002EBCC(void *self, u8 flamerIdx) {
    u8 *flamer = (u8 *)self + flamerIdx * 0x1A0;
    u8 state = flamer[0x19C];
    if (state != 0 && state != 5) {
        flamer[0x19C] = 4;
    }
}

// 5. 0x8002EB20 (32 bytes)
void DeactivateFlamer__8CHazardsUc(void *self, u8 flamerIdx) {
    func_8002EBCC(self, flamerIdx);
}

// 6. 0x8002EB60 (108 bytes)
void func_8002EB60(void *self, u8 flamerIdx) {
    u8 *flamer = (u8 *)self + flamerIdx * 0x1A0;
    if (flamer[0x19C] != 3) {
        flamer[0x19C] = 2;
        u8 *glob = *(u8 **)0x801A5B44;
        u8 *sfx = *(u8 **)(glob + 0x2D888);
        CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(sfx, 9, 0, lbl_800F29AC, 0x18, 0, 0, flamer);
    }
}

// 7. 0x8002EB40 (32 bytes)
void ActivateFlamer__8CHazardsUc(void *self, u8 flamerIdx) {
    func_8002EB60(self, flamerIdx);
}

// 8. 0x8002E96C (108 bytes)
void KillAllLevelFlamers__8CHazards(void *self) {
    u8 *p = (u8 *)self;
    u8 count = p[0x16C0];
    if (count == 0) return;
    for (u32 i = 0; i < count; i++) {
        u8 *flamer = p + i * 0x1A0;
        u8 state = flamer[0x19C];
        if (state == 2) {
            flamer[0x19C] = 4;
        } else if (state != 3) {
            flamer[0x19C] = 0;
        }
        *(u32 *)(p + 0x194 + i * 0x1A0) = 0;
    }
}

// 9. 0x8002E490 (40 bytes)
void func_8002E490(void) {
    u32 fps = lbl_800FC960;
    *(u16 *)(0x801A5C18 + 2) = (u16)(fps * 5);
    *(u16 *)(0x801A5C18) = (u16)(fps * 10);
}

// 10. 0x8002F3EC (72 bytes)
void func_8002F3EC(u32 r3, u32 r4) {
    if (r4 != 0xFFFF || r3 == 0) return;
    u32 fps = lbl_800FC960;
    *(u16 *)(0x801A5C18) = (u16)(fps * 10);
    *(u16 *)(0x801A5C18 + 2) = (u16)(fps * 5);
    *(u16 *)(0x801A5C18 + 4) = 0x2706;
}

// 11. 0x8002F434 (44 bytes)
void func_8002F434(void) {
    func_8002F3EC(1, 0xFFFF);
}

// 12. 0x8002D64C (160 bytes)
void InformGeneratorsOfObjDestruction__12CEnvironmentUc(void *self, u8 objIdx) {
    u8 *p = (u8 *)self;
    u8 *obj = p + objIdx * 0x1BB0;
    u8 objType = obj[0x3E53];
    u8 count = 0;
    u8 *genList = 0;
    if (objType == 0) {
        genList = p + 0x1B3C;
        count = p[0x2000];
    } else if (objType <= 2) {
        genList = p + 0x1C54;
        count = p[0x2001];
    }
    if (count == 0 || genList == 0) return;
    for (u32 i = 0; i < count; i++, genList += 0x1C) {
        s8 trackedObj = (s8)genList[0x1B];
        if (trackedObj == (s8)objIdx) {
            genList[0x1A] = 0;
            genList[0x1B] = (u8)-1;
            return;
        }
    }
}

// 13. 0x8002D1F4 (184 bytes)
void func_8002D1F4(void *self) {
    u8 *p = (u8 *)self;
    u8 count = p[0x2001];
    p[0x2014] = 0;
    for (u32 i = 0; i < count; i++) {
        p[0x2004 + i] = (u8)i;
    }
    if (count > 1) {
        for (u32 i = 0; i < count; i++) {
            u32 rnd = (u32)func_80004bbc();
            u32 r = (u8)(rnd % (count - 1));
            u8 tmp = p[0x2004 + i];
            p[0x2004 + i] = p[0x2004 + r];
            p[0x2004 + r] = tmp;
        }
    }
}

// 14. 0x8002D2AC (176 bytes)
void func_8002D2AC(void *self) {
    u8 *p = (u8 *)self;
    u8 count = p[0x2016];
    p[0x2013] = 0;
    for (u32 i = 0; i < count; i++) {
        p[0x2009 + i] = (u8)i;
    }
    for (u32 i = 0; i < count; i++) {
        u32 rnd = (u32)func_80004bbc();
        u32 r = (u8)(rnd % (count - 1));
        u8 tmp = p[0x2009 + i];
        p[0x2009 + i] = p[0x2009 + r];
        p[0x2009 + r] = tmp;
    }
}

// 15. 0x8004A524 (160 bytes)
u32 func_8004A524(void *self, Vec3F *pos) {
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *nav = *(u8 **)(glob + 0x4B8);
    u8 count = nav[0x7CC];
    for (u32 i = 0; i < count; i++, nav += 0x7C) {
        if (nav[0x79] & 4) {
            f32 px = pos->x, py = pos->y, pz = pos->z;
            f32 minX = *(f32 *)(nav + 0);
            f32 maxX = *(f32 *)(nav + 0xC);
            f32 minY = *(f32 *)(nav + 4);
            f32 maxY = *(f32 *)(nav + 0x10);
            f32 minZ = *(f32 *)(nav + 8);
            f32 maxZ = *(f32 *)(nav + 0x14);
            if (px > minX && px < maxX && py > minY && py < maxY && pz > minZ && pz < maxZ) {
                return 1;
            }
        }
    }
    return 0;
}

// 16. 0x8004A5C4 (160 bytes)
u32 func_8004A5C4(void *self, Vec3F *pos) {
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *nav = *(u8 **)(glob + 0x4B8);
    u8 count = nav[0x7CC];
    for (u32 i = 0; i < count; i++, nav += 0x7C) {
        if (nav[0x79] & 2) {
            f32 px = pos->x, py = pos->y, pz = pos->z;
            f32 minX = *(f32 *)(nav + 0);
            f32 maxX = *(f32 *)(nav + 0xC);
            f32 minY = *(f32 *)(nav + 4);
            f32 maxY = *(f32 *)(nav + 0x10);
            f32 minZ = *(f32 *)(nav + 8);
            f32 maxZ = *(f32 *)(nav + 0x14);
            if (px > minX && px < maxX && py > minY && py < maxY && pz > minZ && pz < maxZ) {
                return 1;
            }
        }
    }
    return 0;
}


// =========================================================================
// BATCH 10: Player Anim, Props, SFX, Navigation AI (16 functions, 2960 B)
// =========================================================================

extern f32 lbl_800F4A88;
extern f32 lbl_800F4A98;
extern f32 lbl_800F4A9C;
extern f32 lbl_800F4AC8;
extern f32 lbl_800F4ACC;
extern f32 lbl_800F4818;
extern f32 lbl_800F4828;
extern f32 lbl_800F4FA4;

u32 func_80031560(void *env, u8 a, u8 b);
u32 func_80031948(void *env, u8 charId, Vec3F *pos, u32 unk);
u32 func_80031b60(void *env, Vec3F *a, Vec3F *b, f32 val);
u32 func_80031c28(void *env, u8 a, u8 b, u8 c, Vec3F *d, Vec3F *e, u8 f);
void *func_8004dbc4(void *self);
void func_8007b844(u32 *handle, void *audio, u32 soundId);
u32 func_8004A5C4(void *self, Vec3F *pos);
void SetPlayerLighting__12CPlayerLight(ResearchPlayerLight *self);
void func_800B0BDC(void *a, void *b, void *c);

// 1. 0x8004A664 (176 bytes)
u32 func_8004A664(void *self, Vec3F *pos) {
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *match = *(u8 **)(glob + 0x518);
    u8 arenaId = match[0x5BD];
    if ((u32)(arenaId - 6) <= 1) {
        return func_8004A5C4(self, pos);
    }
    s8 idx = *(s8 *)((u8 *)self + 0x2C2);
    u8 *nav = *(u8 **)(glob + 0x4B8);
    u8 *box = nav + idx * 0x7C;
    f32 px = pos->x, py = pos->y, pz = pos->z;
    if (px > *(f32 *)(box + 0) && px < *(f32 *)(box + 0xC) &&
        py > *(f32 *)(box + 4) && py < *(f32 *)(box + 0x10) &&
        pz > *(f32 *)(box + 8) && pz < *(f32 *)(box + 0x14)) {
        return 1;
    }
    return 0;
}

// 2. 0x8004A714 (172 bytes)
s32 func_8004A714(void *self, Vec3F *pos) {
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *nav = *(u8 **)(glob + 0x4B8);
    u8 count = nav[0x7CC];
    f32 bestDist = 100000.0f;
    s32 bestIdx = -1;
    for (s32 i = 0; i < (s32)count; i++) {
        u8 *box = *(u8 **)(glob + 0x4B8) + i * 0x7C;
        if (box[0x79] & 2) {
            f32 dist = MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0((Vec3F *)(box + 0x18), pos);
            if (dist < bestDist) {
                bestDist = dist;
                bestIdx = i;
            }
        }
    }
    return bestIdx;
}

// 3. 0x8004AA84 (148 bytes)
s32 func_8004AA84(void *self, Vec3F *pos, f32 margin) {
    u8 *p = (u8 *)self;
    u8 count = p[0x2C0];
    for (u32 i = 0; i < count; i++) {
        Vec3F *entryPos = (Vec3F *)(p + 0x158 + i * 0x14);
        f32 radius = *(f32 *)(p + 0x164 + i * 0x14);
        f32 dist = MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0(entryPos, pos);
        if (dist <= radius + margin) {
            return (s32)i;
        }
    }
    return -1;
}

// 4. 0x8004DB2C (28 bytes)
void func_8004DB2C(void *self) {
    s16 val = *(s16 *)((u8 *)self + 0x132);
    if (val > 0) {
        *(s16 *)((u8 *)self + 0x132) = val - 1;
    }
}

// 5. 0x8004DF58 (44 bytes)
void func_8004DF58(void *self, void *player) {
    u8 playerIdx = *((u8 *)player + 0xB382);
    *((u8 *)self + 0x6C) = playerIdx;
    *(u16 *)((u8 *)self + 0x6E + playerIdx * 2) += 1;
    *(u32 *)((u8 *)self + 0x88) = 0;
}

// 6. 0x8004DF84 (44 bytes)
void func_8004DF84(void *self, void *player) {
    u8 playerIdx = *((u8 *)player + 0xB382);
    *((u8 *)self + 0x6C) = playerIdx;
    *(u16 *)((u8 *)self + 0x6E + playerIdx * 2) += 1;
    *(u32 *)((u8 *)self + 0x88) = 0;
}

// 7. 0x8004DFB0 (28 bytes)
void func_8004DFB0(void *self, void *player) {
    u8 playerIdx = *((u8 *)player + 0xB382);
    *(u32 *)((u8 *)self + 0x78 + playerIdx * 4) = 0;
}

// 8. 0x80055644 (168 bytes)
void SetInternalVariables__4Csfx(void *self) {
    u8 *p = (u8 *)self;
    *(u32 *)(p + 0x84) = 0;
    *(u32 *)(p + 0x80) = 0;
    for (int i = 0; i < 4; i++) {
        p[0xC0 + i] = 0x63;
        *(u32 *)(p + 0xD8 + i * 4) = 0;
        *(u32 *)(p + 0x88 + i * 4) = 0;
        p[0x78 + i] = 0;
        *(u32 *)(p + 8 + i * 4) = 0;
        p[i] = 0;
        p[4 + i] = 0;
    }
    *(u16 *)(p + 0x1C) = 0;
    *(f32 *)(p + 0x60) = lbl_800F4FA4;
    *(f32 *)(p + 0x5C) = lbl_800F4FA4;
    for (int i = 0; i < 6; i++) {
        p[0x6C + i] = 0;
        p[0x72 + i] = 1;
    }
    *(u32 *)(p + 0x64) = 0;
    *(u32 *)(p + 0x68) = 0;
}

// 9. 0x80055614 (48 bytes)
void *func_80055614(void *self) {
    SetInternalVariables__4Csfx(self);
    return self;
}

// 10. 0x8003B720 (220 bytes)
void Render__11CPlayerAnim(void *self) {
    u8 *p = (u8 *)self;
    if (*(u32 *)(p + 0x930) != 0) {
        u8 *player = *(u8 **)(p + 0x834);
        u32 flags = *(u32 *)(player + 0xB3E0);
        if ((flags & 0x00030000) == 0) {
            SetPlayerLighting__12CPlayerLight((ResearchPlayerLight *)(player + 0x8800));
            u32 animFlags = *(u32 *)(p + 0x7DFC);
            if ((animFlags & 0x00020000) != 0) {
                func_800B0BDC(p + 0x964, p + 0x5D1C, p + 0x1C24);
            } else if (p[0x7E07] == 0) {
                func_800B0BDC(p + 0x964, p + 0x1C94, p + 0x1C24);
            } else {
                func_800B0BDC(p + 0x964, p + 0x3CD8, p + 0x1C24);
            }
        }
        *(u32 *)(player + 0xB3E0) &= ~0x00020000;
    }
    u8 *player = *(u8 **)(p + 0x834);
    u32 flags = *(u32 *)(player + 0xB3E0);
    if ((flags & 0x20) != 0) {
        flags &= ~0x20;
        flags |= 0x40;
        *(u32 *)(player + 0xB3E0) = flags;
    }
}

// 11. 0x8004DB48 (124 bytes)
void *func_8004DB48(void *self) {
    u8 *p = (u8 *)self;
    u8 *info = *(u8 **)(p + 0x64);
    u8 count = info[0xB392];
    if (count > 1) {
        return (void *)func_8004dbc4(self);
    }
    for (u32 i = 0; i < count; i++) {
        u8 *target = *(u8 **)(info + 0xB394 + i * 4);
        if (target[0xB380] != info[0xB380]) {
            return (void *)target;
        }
    }
    return 0;
}

// 12. 0x8004AE64 (328 bytes)
u32 func_8004AE64(void *self, Vec3F *outPos) {
    u8 *p = (u8 *)self;
    if (*(f32 *)(p + 0x154) > lbl_800F4AC8) {
        return 0;
    }
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *env = *(u8 **)(glob + 0x2D87C);
    for (u32 i = 0; i <= 0x31; i++) {
        u8 *obj = env + 0x22AC + i * 0x1BB0;
        u8 state = obj[0x1BA4];
        if (state == 3 || state == 7) {
            u8 *propInfo = *(u8 **)(obj + 0x1B94);
            u8 type = propInfo[0x7B];
            if (type == 5) {
                u8 *player = *(u8 **)(p + 0x64);
                if (*(f32 *)(player + 0x87E0) < lbl_800F4ACC) {
                    goto check_nav;
                }
            } else if (type == 6) {
                u32 timer = *(u32 *)(obj + 0x1BA0);
                u32 limit = lbl_800FC960 * 2;
                if (timer > limit) {
                    u8 *player = *(u8 **)(p + 0x64);
                    if (*(u32 *)(player + 0x87D8) == 0) {
                        goto check_nav;
                    }
                }
            }
        }
        continue;
check_nav:
        s8 boxIdx = (s8)p[0x2C2];
        if (boxIdx == -1 || func_8004A664(self, (Vec3F *)(obj + 0x1B6C)) != 0 || (s8)p[0x2C2] == -1) {
            outPos->x = *(f32 *)(obj + 0x1B6C);
            outPos->y = *(f32 *)(obj + 0x1B70);
            outPos->z = *(f32 *)(obj + 0x1B74);
            return 1;
        }
    }
    return 0;
}

// 13. 0x8004A928 (348 bytes)
s32 func_8004A928(void *self, Vec3F *pos, void *region, u32 mode) {
    u8 *reg = (u8 *)region;
    u8 count = reg[0x78];
    f32 bestDist = lbl_800F4A9C;
    s32 bestIdx = -1;
    for (s32 i = 0; i < (s32)count; i++) {
        Vec3F *pt = (Vec3F *)(reg + 0x18 + i * 0xC);
        u32 inside = 0;
        if (pt->x > *(f32 *)(reg + 0) && pt->x < *(f32 *)(reg + 0xC) &&
            pt->y > *(f32 *)(reg + 4) && pt->y < *(f32 *)(reg + 0x10) &&
            pt->z > *(f32 *)(reg + 8) && pt->z < *(f32 *)(reg + 0x14)) {
            inside = 1;
        }
        if (mode == 2 || (mode == 0 && inside == 1) || (mode == 1 && inside == 0)) {
            Vec3F diff;
            diff.x = pos->x - pt->x;
            diff.y = pos->y - pt->y;
            diff.z = pos->z - pt->z;
            f32 dist = MATHS_VectorMagnitude__FP5Vec3F(&diff);
            if (bestDist == lbl_800F4A9C || dist < bestDist) {
                bestDist = dist;
                bestIdx = i;
            }
        }
    }
    return bestIdx;
}

// 14. 0x8004A7C0 (360 bytes)
s32 func_8004A7C0(void *self, f32 *outDist, f32 margin) {
    u8 *p = (u8 *)self;
    u8 *player = *(u8 **)(p + 0x64);
    f32 f30 = *(f32 *)(player + 0xAFD0);
    Vec3F *playerPos = (Vec3F *)(player + 0xB300);
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *env = *(u8 **)(glob + 0x2D87C);
    for (u32 i = 0; i <= 0x31; i++) {
        u8 *obj = env + 0x22AC + i * 0x1BB0;
        if (obj[0x1BA4] == 6) {
            if (*(f32 *)(player + 0x87A4) == lbl_800F4A88 || player[0x87B0] != (u8)i) {
                Vec3F diff;
                diff.x = *(f32 *)(obj + 0x1B6C) - playerPos->x;
                diff.y = *(f32 *)(obj + 0x1B70) - playerPos->y;
                diff.z = *(f32 *)(obj + 0x1B74) - playerPos->z;
                f32 mag = MATHS_VectorMagnitude__FP5Vec3F(&diff);
                *outDist = mag;
                u8 *propInfo = *(u8 **)(obj + 0x1B94);
                f32 limit = margin + (f32)propInfo[0x7C] + f30;
                if (mag < limit) {
                    f32 dist2 = MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0((Vec3F *)(obj + 0x1B84), playerPos);
                    if (dist2 > lbl_800F4A98) {
                        return (s32)i;
                    }
                }
            }
        }
    }
    return 0x63;
}

// 15. 0x80044DFC (300 bytes)
void PickupNearest__13CPlayerObject(void *self) {
    u8 *p = (u8 *)self;
    u8 nearest = p[0x3C];
    if (nearest != 0x63) {
        u8 *glob = *(u8 **)0x801A5B44;
        u8 *env = *(u8 **)(glob + 0x2D87C);
        u8 *obj = env + 0x22AC + nearest * 0x1BB0;
        if (obj[0x1BA4] == 6) {
            u8 *player = *(u8 **)p;
            Vec3F *playerPos = (Vec3F *)(player + 0xB300);
            Vec3F *objPos = (Vec3F *)(obj + 0x1B84);
            f32 dist = MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0(objPos, playerPos);
            if (dist < lbl_800F4818) {
                return;
            }
        }
        u32 ok = func_80031560(env, p[4], p[0x3C]);
        if (ok == 1) {
            DropCarried__13CPlayerObjectb(self, 0);
            p[0x3E] = p[0x3C];
            u8 *propInfo = *(u8 **)(env + 0x3E40 + nearest * 0x1BB0);
            u8 carryType = propInfo[0x7B];
            p[0x3F] = carryType;
            if (carryType == 1) {
                p[0x3D] = 2;
            } else {
                p[0x3D] = 1;
            }
            u32 soundHandle;
            u8 *audio = *(u8 **)(glob + 0x2D894);
            func_8007b844(&soundHandle, audio, 0xD);
            func_8007c2f0(&soundHandle);
            u8 *player = *(u8 **)p;
            func_80047E10(player + 0x87BC);
        }
    }
}

// 16. 0x80044FBC (424 bytes)
void ThrowCarried__13CPlayerObjectP5Vec3Ff(void *self, Vec3F *dir, f32 force) {
    u8 *p = (u8 *)self;
    u8 carried = p[0x3E];
    if (carried == 0x63) return;
    p[0x40] = carried;
    *(f32 *)(p + 0x34) = (f32)lbl_800FC960 * lbl_800F4828;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *env = *(u8 **)(glob + 0x2D87C);
    u8 *player = *(u8 **)p;
    if ((u8)(carried + 0x3B) <= 1) {
        func_80031948(env, player[0xB380], (Vec3F *)(p + 8), 0);
        p[0x41]--;
        if (p[0x41] == 0) {
            DropCarried__13CPlayerObjectb(self, 0);
        }
    } else if (p[0x3F] == 7) {
        f32 val = *(f32 *)((u8 *)0x8017D478 + player[0xB383] * 0xD8);
        u32 ok = func_80031b60(env, (Vec3F *)(p + 8), (Vec3F *)(player + 0xB2E8), val);
        if (ok == 1) {
            p[0x3E] = 0x63;
            p[0x3D] = 0;
            func_80047E10(player + 0x87BC);
        }
    } else {
        u32 ok = func_80031c28(env, player[0xB3EC], player[0xB383], carried, dir, (Vec3F *)(p + 8), player[0x87EC]);
        if (ok == 1) {
            p[0x3E] = 0x63;
            p[0x3D] = 0;
            func_80047E10(player + 0x87BC);
        }
    }
}

// =========================================================================
// BATCH 11: Environment, Hazard, Audio, SFX, and Object Spawning (16 functions, 1132 B)
// =========================================================================

extern f32 lbl_800F3884;
extern f32 lbl_800F2984;
extern f32 lbl_800F2988;
extern f32 lbl_800F298C;
extern f32 lbl_800F2990;
extern f32 lbl_800F2994;

s32 func_80030768(void *self, u32 type, u32 unk1, Vec3F *pos, Vec3F *rot, u32 unk2, u32 unk3);
void func_8002d35c(void *self);
void func_80030e00(void *self, u8 objIdx);
void func_800302d4(u32 r3, u32 r4);
void func_8007b9f8(void *audio, void *ptr);
void UpdateEffects__4Csfx(void *self);
void func_8002E8EC(void *self);
void func_80030530(void *self);

// 0x800340A8 (4 bytes)
__attribute__((naked)) void RenderObjectsDebugShit__12CEnvironment(void *self) { __asm__ volatile ("blr"); }

// 0x80031790 (8 bytes)
u32 UseHeldWeapon__12CEnvironmentUc(void *self, u8 param) {
    return 0;
}

// 0x80031690 (28 bytes)
void HeadswapObject__12CEnvironmentUcUc(void *self, u8 charId, u8 objIdx) {
    u8 *obj = (u8 *)self + 0x22AC + (u32)objIdx * 0x1BB0;
    obj[0x1BA4] = 5;
    obj[0x1BA5] = charId;
}

// 0x8005EFF0 (28 bytes)
f32 func_8005EFF0(u32 r3, u32 r4) {
    return *(f32 *)((u8 *)0x80182D64 + r3 * 8 + r4 * 4);
}

// 0x80056550 (32 bytes)
void CreateElectrocutedEffect__4CsfxUc(void *self, u8 playerIdx) {
    u8 *p = (u8 *)self;
    *(u32 *)(p + 8 + (u32)playerIdx * 4) = 1;
    p[0x18 + playerIdx] = 0;
}

// 0x8002FC54 (32 bytes)
void func_8002FC54(void *self) {
    func_8002E8EC(self);
}

// 0x80030354 (44 bytes)
void func_80030354(void) {
    func_800302d4(1, 0xFFFF);
}

// 0x8005FA00 (52 bytes)
void func_8005FA00(void *self) {
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *audio = *(u8 **)(glob + 0x2D894);
    func_8007b9f8(audio, (u8 *)self + 0x770);
}

// 0x8002F658 (60 bytes)
__attribute__((noinline)) __attribute__((noinline)) void DectivateAllObjects__12CEnvironment(void *self) {
    u8 *p = (u8 *)self;
    *(u32 *)(p + 0x1FF0) = 0;
    func_80030530(self);
    func_8002d35c(self);
}

// 0x800340AC (68 bytes)
void ENV_ResetSurfaces__Fv(void) {
    f32 zero = lbl_800F3884;
    *(f32 *)0x801A5C2C = zero;
    *(f32 *)0x801A5C30 = zero;
    *(f32 *)0x801A5C34 = zero;
    for (u32 i = 0; i < 4; i++) {
        ((u8 *)0x801A5C28)[i] = 0;
    }
}

// 0x80030530 (72 bytes)
void func_80030530(void *self) {
    for (u8 i = 0; i < 0x32; i++) {
        func_80030e00(self, i);
    }
}

// 0x80055F30 (96 bytes)
void Reset__4Csfx(void *self) {
    u8 *p = (u8 *)self;
    if (*(u32 *)(p + 0x64) != 0 || *(u32 *)(p + 0x68) != 0) {
        *(u32 *)(p + 0x80) = 1;
        UpdateEffects__4Csfx(self);
        *(u32 *)(p + 0x80) = 0;
        SetInternalVariables__4Csfx(self);
    }
}

// 0x8002E8EC (128 bytes)
void func_8002E8EC(void *self) {
    u8 *p = (u8 *)self;
    u8 count = p[0x16C0];
    for (u8 i = 0; i < count; i++) {
        u8 *flamer = p + (u32)i * 0x1A0;
        u8 *glob = *(u8 **)0x801A5B44;
        u8 *audio = *(u8 **)(glob + 0x2D894);
        func_8007b9f8(audio, flamer + 0x180);
        flamer[0x19C] = 0;
        *(u32 *)(flamer + 0x194) = 0;
    }
}

// 0x8002E2B4 (132 bytes)
s32 CreateMystery__12CEnvironmentP5Vec3F(void *self, Vec3F *pos) {
    s32 objIdx = func_80030768(self, 1, 2, pos, 0, 0, 3);
    if (objIdx != -1) {
        u8 *obj = (u8 *)self + 0x22AC + (u32)objIdx * 0x1BB0;
        obj[0x1BA4] = 7;
        obj[0x1BAD] = 0;
        *(f32 *)(obj + 0x1B60) = lbl_800F2984;
        *(f32 *)(obj + 0x1B64) = lbl_800F2988;
        *(f32 *)(obj + 0x1B68) = lbl_800F2984;
    }
    return objIdx;
}

// 0x8002E338 (160 bytes)
void CreateLaidMine__12CEnvironmentP5Vec3FN21(void *self, Vec3F *pos, Vec3F *dir, Vec3F *vel) {
    f32 angle = MATHS_GetXZAngleOfVec__FP5Vec3F(dir);
    Vec3F rot;
    rot.x = lbl_800F298C;
    rot.y = angle;
    rot.z = lbl_800F298C;
    s32 objIdx = func_80030768(self, 3, 2, pos, &rot, 0, 3);
    if (objIdx != -1) {
        u8 *obj = (u8 *)self + 0x22AC + (u32)objIdx * 0x1BB0;
        obj[0x1BA4] = 7;
        *(f32 *)(obj + 0x1B60) = vel->x;
        *(f32 *)(obj + 0x1B64) = vel->y;
        *(f32 *)(obj + 0x1B68) = vel->z;
    }
}

// 0x8002E3D8 (184 bytes)
void CreateCostumeToken__12CEnvironmentP5Vec3FT1(void *self, Vec3F *pos, Vec3F *vel) {
    u8 *p = (u8 *)self;
    if (p[0x2017] <= 1) {
        return;
    }
    s32 objIdx = func_80030768(self, 2, 2, pos, 0, 0, 3);
    if (objIdx == -1) {
        return;
    }
    u8 *obj = (u8 *)self + 0x22AC + (u32)objIdx * 0x1BB0;
    obj[0x1BAD] = 0;
    obj[0x1BA4] = 7;
    f32 r = DUN_frand__Fv();
    f32 speed = r * lbl_800F2990 + lbl_800F2994;
    *(f32 *)(obj + 0x1B60) = vel->x * speed;
    *(f32 *)(obj + 0x1B64) = vel->y * (speed * lbl_800F2994);
    *(f32 *)(obj + 0x1B68) = vel->z * speed;
}

// =========================================================================
// BATCH 12: Audio Presentation & Stream Subsystem (16 functions, 672 B)
// =========================================================================

extern f32 lbl_800F6B14;
extern f32 lbl_800F6B18;

void func_8007cbb0(void);
s32 func_8007c34c(void *event);
void func_8007c314(void *event);
void func_8007bbb8(void *p, u32 a, u32 b);
void func_8007bce4(f32 val);
void func_8007cacc(u32 val);
void func_800bfacc(u32 val);

void func_8007BC78(void *self);
void func_8007B9F8(void *self, void *eventPtr);

// 0x8007BC70 (8 bytes)
void func_8007BC70(u32 *ptr, u32 val) {
    *ptr = val;
}

// 0x80079E40 (12 bytes)
void func_80079E40(void *self) {
    *(u32 *)((u8 *)self + 0xB38) = 0;
}

// 0x8007BCC4 (32 bytes)
void func_8007BCC4(void) {
    func_8007cbb0();
}

// 0x8007B080 (36 bytes)
void StopMusic__6CAudio(void *self) {
    func_8007BC78((u8 *)self + 0x30);
}

// 0x8007B98C (36 bytes)
s32 IsEventActive__6CAudioPv(void *self, void *event) {
    return func_8007c34c(event);
}

// 0x8007B9B0 (36 bytes)
s32 func_8007B9B0(void *self, void *event) {
    return func_8007c34c(event);
}

// 0x8007B9D4 (36 bytes)
void StopEvent__6CAudioPv(void *self, void *event) {
    func_8007c314(event);
}

// 0x8007B054 (44 bytes)
void StartMusic__6CAudio(void *self) {
    func_8007bbb8((u8 *)self + 0x30, 1, 0);
}

// 0x8007ABA0 (48 bytes)
void StopFeLevelSound__6CAudio(void *self) {
    if (*(u32 *)((u8 *)self + 0x14) != 0) {
        func_8007B9F8(self, (u8 *)self + 0x60);
    }
}

// 0x8007B844 (52 bytes)
void *StartGenericSound__6CAudioi(void *handle, void *self, s32 soundId);
#ifndef WOTW_FRONTEND_MODULE
void *StartGenericSound__6CAudioi(void *handle, void *self, s32 soundId) {
    u8 bank = ((u8 *)self)[0x1D];
    StartSoundFromBank__6CAudioiUc((u32 *)handle, self, soundId, bank);
    return handle;
}
#endif

// 0x8007B878 (52 bytes)
void *StartCommentarySound__6CAudioi(void *handle, void *self, s32 soundId);
#ifndef WOTW_FRONTEND_MODULE
void *StartCommentarySound__6CAudioi(void *handle, void *self, s32 soundId) {
    u8 bank = ((u8 *)self)[0x1E];
    StartSoundFromBank__6CAudioiUc((u32 *)handle, self, soundId, bank);
    return handle;
}
#endif

// 0x8007B9F8 (56 bytes)
void func_8007B9F8(void *self, void *eventPtr) {
    func_8007c314(eventPtr);
    func_8007c2f0(eventPtr);
}

// 0x8007ABD0 (64 bytes)
void Pause__6CAudio(void *self) {
    func_8007bce4(lbl_800F6B14);
    func_8007cacc(1);
    func_8007bce4(lbl_800F6B14);
}

// 0x8007AC10 (64 bytes)
void Unpause__6CAudio(void *self) {
    func_8007bce4(lbl_800F6B18);
    func_8007cacc(0);
    func_8007bce4(lbl_800F6B18);
}

// 0x8007BB74 (68 bytes)
s32 func_8007BB74(void *self) {
    u8 *p = (u8 *)self;
    for (s32 i = 0; i < 4; i++) {
        if (*(u32 *)(p + 4 + i * 8) == 0) {
            return i;
        }
    }
    return -1;
}

// 0x8007BC78 (76 bytes)
void func_8007BC78(void *self) {
    u8 *p = (u8 *)self;
    for (s32 i = 0; i < 4; i++) {
        u32 val = *(u32 *)(p + 4);
        if (val != 0) {
            func_800bfacc(val);
        }
    }
}

// =========================================================================
// BATCH 13: Combat OSD, Shadows, Audio Streaming & Objects (16 functions, 1184 B)
// =========================================================================

extern char lbl_800F69B4[];
extern f32 lbl_800F6BA8;
extern f32 lbl_800F3780;
extern f32 lbl_800F6B10;
extern f32 lbl_800F6BDC;

void func_800bfa78(f32 val);
void func_800bf40c(f32 val);
void func_8007be70(void);
s32 func_8008ca8c(void);
void func_8007ccf8(s32 val);
void func_8007bf28(void *handle, void *eventData, s32 id);
void func_800bfb0c(u32 val, void *ptr);
void func_8002b37c(void *unk, u8 val);

void *AUD_GenerateEventFromList(void *handle, void *self, s32 id, u32 bank, void *pos);
void *StartSoundFromBank__6CAudioiUc(void *handle, void *self, s32 soundId, u8 bank);

// 0x80060864 (24 bytes)
void func_80060864(void *self) {
    s32 val = *(s32 *)((u8 *)self + 0x778);
    if (val > 0) {
        *(s32 *)((u8 *)self + 0x778) = val - 1;
    }
}

// 0x80060324 (32 bytes)
void func_80060324(void *self, u32 idx, u8 val) {
    *(u32 *)((u8 *)self + 0x92C + idx * 4) = 1;
    *((u8 *)self + 0x940 + idx * 0x14) = val;
}

// 0x80079644 (48 bytes)
void func_80079644(void) {
    APP_LoadGDS__FP7PSR_GDSPc((void *)0x801AB980, (char *)0x800F69B4);
}

// 0x8005FC78 (68 bytes)
void StopBouncingText__4COSDb(void *self, u32 clearAll) {
    u8 *p = (u8 *)self;
    if (clearAll != 0) {
        *(u32 *)(p + 0x7EC) = 0;
    } else {
        u8 idx = p[0x7F0];
        p[0x7F1] = (idx + 1) % 6;
        *(u32 *)(p + 0x7F4 + (u32)idx * 0x34) = clearAll;
    }
}

// 0x8007AE9C (68 bytes)
void func_8007AE9C(void *self) {
    func_8007bce4(lbl_800F6BA8);
    func_800bfa78(*(f32 *)self);
    func_800bf40c(*(f32 *)((u8 *)self + 4));
}

// 0x80031ECC (76 bytes)
u8 HowManyAvailableObjects__12CEnvironmentUc(void *self, u8 param) {
    u8 count = 0;
    u8 *p = (u8 *)self;
    for (u8 i = 0; i < 0x32; i++) {
        u8 *obj = p + 0x22AC + (u32)i * 0x1BB0;
        if (obj[0x1BA7] == param && obj[0x1BA4] != 0) {
            count++;
        }
    }
    return count;
}

// 0x8007AA0C (76 bytes)
u8 GetBankForCharacter__6CAudioUc(void *self, u8 charId) {
    u8 *p = (u8 *)self;
    u8 count = p[0x20];
    for (u8 i = 0; i < count; i++) {
        if (p[0x18 + i] == charId) {
            return (u8)(p[0x21] + i);
        }
    }
    return 0xC7;
}

// 0x8007ADA8 (80 bytes)
void StartSting__6CAudioUc(void *self, u8 stingId) {
    if (stingId == 1) {
        func_8007bbb8((u8 *)self + 0x30, 1, 1);
    } else if (stingId == 2) {
        func_8007bbb8((u8 *)self + 0x30, 1, 2);
    }
}

// 0x8007B7F4 (80 bytes)
void *StartLevelSound__6CAudioi(void *handle, void *self, s32 soundId) {
    if (soundId == 0x3E6) {
        *(u32 *)handle = 0;
        *(u32 *)((u8 *)handle + 4) = 0;
    } else {
        u8 bank = ((u8 *)self)[0x1F];
        StartSoundFromBank__6CAudioiUc(handle, self, soundId, bank);
    }
    return handle;
}

// 0x8007AA58 (84 bytes)
void func_8007AA58(void *self) {
    u8 *p = (u8 *)self;
    *(u32 *)(p + 8) = 0;
    p[0x22] = 3;
    *(u32 *)(p + 0x28) = 0;
    *(u16 *)(p + 0x24) = 0;
    func_8007B9F8(self, p + 0x68);
    func_8007B9F8(self, p + 0x70);
}

// 0x800316AC (92 bytes)
void PushObject__12CEnvironmentUcUcP5Vec3F(void *self, u8 playerIdx, u8 objIdx, Vec3F *vel) {
    u8 *obj = (u8 *)self + 0x22AC + (u32)objIdx * 0x1BB0;
    if (obj[0x1BA7] != 0) {
        return;
    }
    obj[0x1BA5] = playerIdx;
    obj[0x1BA4] = 7;
    obj[0x1BA9] = 3;
    f32 scale = lbl_800F3780;
    *(f32 *)(obj + 0x1B60) = vel->x * scale;
    *(f32 *)(obj + 0x1B64) = vel->y * scale;
    *(f32 *)(obj + 0x1B68) = vel->z * scale;
}

// 0x8007A9B0 (92 bytes)
void func_8007A9B0(void) {
    func_8007be70();
    func_8007BCC4();
    func_8007bce4(lbl_800F6B10);
    s32 res = func_8008ca8c();
    func_8007ccf8(res == 1 ? 1 : 0);
    func_8007bce4(lbl_800F6B10);
}

// 0x8007B794 (96 bytes)
void *AUD_GenerateEventFromList(void *handle, void *self, s32 id, u32 bank, void *pos) {
    if (id > 0x31) {
        *(u32 *)handle = 0;
        *(u32 *)((u8 *)handle + 4) = 0;
    } else {
        u32 eventData[2];
        eventData[0] = (u32)id;
        eventData[1] = bank;
        func_8007bf28(handle, eventData, id);
    }
    return handle;
}

// 0x8007B8AC (96 bytes)
void *StartSoundFromBank__6CAudioiUc(void *handle, void *self, s32 soundId, u8 bank) {
    if (bank == 0xC7) {
        *(u32 *)handle = 0;
        *(u32 *)((u8 *)handle + 4) = 0;
    } else {
        Vec3F dummy;
        dummy.x = lbl_800F6BDC;
        dummy.y = lbl_800F6BDC;
        dummy.z = lbl_800F6BDC;
        AUD_GenerateEventFromList(handle, self, soundId, (u32)bank, &dummy);
    }
    return handle;
}

// 0x8007BB14 (96 bytes)
void func_8007BB14(void *self) {
    u8 *p = (u8 *)self;
    for (s32 i = 0; i < 4; i++) {
        u8 *slot = p + 4 + i * 8;
        u32 val = *(u32 *)slot;
        *(u32 *)(slot + 4) = 0;
        if (val != 0) {
            func_800bfb0c(val, (void *)0x8000F504);
        }
        *(u32 *)slot = 0;
    }
}

// 0x80030E00 (100 bytes)
void DeactivateObject__12CEnvironmentUc(void *self, u8 objIdx) {
    u8 *p = (u8 *)self;
    u8 *obj = p + (u32)objIdx * 0x1BB0;
    obj[0x3E50] = 0;
    InformGeneratorsOfObjDestruction__12CEnvironmentUc(self, objIdx);
    u8 val = obj[0x3E5A];
    if (val != 0xC7) {
        u8 *glob = *(u8 **)0x801A5B44;
        void *unk = *(void **)(glob + 0x2D878);
        func_8002b37c(unk, val);
        obj[0x3E5A] = 0xC7;
    }
}

// =========================================================================
// BATCH 14: Audio Events, Environment Transforms & Combat Inputs (16 functions, 2052 B)
// =========================================================================

extern f32 lbl_800F6AB8;
extern f32 lbl_800F37BC;
extern f32 lbl_800F2F70;
extern f32 lbl_800F2F74;
extern f32 lbl_800F2F78;
extern f32 lbl_801A5C20;
extern f32 lbl_801A5C24;
extern u32 lbl_80183434[];
extern s32 lbl_80183628[];
extern void *lbl_801AB9B4;

s32 func_800bf854(u32 val, u32 flag);
u32 func_800bf520(u32 arg1, u32 arg2, void *c534, void *c498, void *f4c8);
void func_800b1b00(void *r3, void *ctx, u32 r5);
s32 func_800b1ec4(void *ctx);
void func_8007cb48(void);
void func_8007c7e0(void *obj, f32 val);
void *func_800ad818(void *cur);
void func_800b5bcc(void *lightObj, u32 val);
void func_800b5b6c(void *lightObj, f32 r, f32 g, f32 b);
void func_800b5c08(void *lightObj, u32 r4, f32 x, f32 y, f32 z, f32 vx, f32 vy, f32 vz);
void func_8007c274(void *dst, void *src);
u32 func_8000650c(void *pPad, u32 btn, u32 port);

// 0x8005F33C (100 bytes)
void *func_8005F33C(void *self) {
    u8 *p = (u8 *)self;
    p[0xA18] = 0;
    *(u32 *)(p + 0xA0C) = 1;
    *(u32 *)(p + 0x770) = 0;
    *(u32 *)(p + 0x774) = 0;
    for (u32 i = 0; i < 4; i++) {
        *(u32 *)(p + 0x9D8 + i * 4) = 0;
    }
    *(u16 *)(p + 0x1C) = 3;
    *(u32 *)(p + 0x28) = 0;
    *(u32 *)(p + 0x10) = 0;
    *(u32 *)(p + 0x18) = 0;
    p[0x2C] = 0;
    return self;
}

// 0x8007AAAC (104 bytes)
void StartFeSound__6CAudioi(void *self, s32 soundId);
#ifndef WOTW_FRONTEND_MODULE
void StartFeSound__6CAudioi(void *self, s32 soundId) {
    u8 vec[16];
    memset(vec, 0, 0x10);
    u8 handle[8];
    AUD_GenerateEventFromList(handle, self, soundId, 0, vec);
    func_8007c2f0(handle);
}
#endif

// 0x800607F4 (112 bytes)
void CheckAndStopBerserkCommentary__4COSD(void *self) {
    u8 *p = (u8 *)self;
    if (*(s32 *)(p + 0x778) > 0) {
        *(u32 *)(p + 0x778) = 0;
        void *pAudio = *(void **)((u8 *)g_pGameGlob + 0x2D894);
        void *eventPtr = p + 0x770;
        if (IsEventActive__6CAudioPv(pAudio, eventPtr)) {
            StopEvent__6CAudioPv(pAudio, eventPtr);
        }
    }
}

// 0x8007BAA4 (112 bytes)
void func_8007BAA4(void *self) {
    u8 *p = (u8 *)self;
    for (s32 i = 0; i < 4; i++) {
        u8 *slot = p + 4 + i * 8;
        u32 val = *(u32 *)slot;
        if (val != 0) {
            u32 flag = (i == 0) ? 1 : 0;
            *(u32 *)(slot + 4) = func_800bf854(val, flag);
        }
    }
}

// 0x8007BA30 (116 bytes)
void func_8007BA30(void *self, u32 arg1, u32 arg2) {
    s32 idx = func_8007BB74(self);
    u32 res = func_800bf520(arg1, arg2, (void *)0x8000C534, (void *)0x8000C498, (void *)0x8000F4C8);
    *(u32 *)((u8 *)self + 4 + idx * 8) = res;
    ((u8 *)self)[0x2C]++;
}

// 0x800302D4 (128 bytes)
void func_800302D4(u32 r3_val, u32 r4_val) {
    if (r4_val == 0xFFFF && r3_val != 0) {
        u32 fps = *(u32 *)0x800FC960;
        f32 factor = lbl_800F2F70 / (f32)fps;
        lbl_801A5C24 = factor * lbl_800F2F78;
        lbl_801A5C20 = factor * lbl_800F2F74;
    }
}

// 0x8007A82C (128 bytes)
void func_8007A82C(void *r3_val, u32 val) {
    u8 ctx[0x40];
    func_800b1b00(r3_val, ctx, 4);
    while (func_800b1ec4(ctx) != 0) {
        u32 count = *(u32 *)(ctx + 0x34);
        u8 *ptr = *(u8 **)(ctx + 0x38);
        u16 delta = (u16)(val >> 1);
        for (u32 i = 0; i < count; i++) {
            *(u16 *)(ptr + i * 4 + 2) -= delta;
        }
    }
}

// 0x8007A8AC (128 bytes)
void func_8007A8AC(void *r3_val, u32 val) {
    u8 ctx[0x40];
    func_800b1b00(r3_val, ctx, 4);
    while (func_800b1ec4(ctx) != 0) {
        u32 count = *(u32 *)(ctx + 0x34);
        u8 *ptr = *(u8 **)(ctx + 0x38);
        u16 delta = (u16)(val >> 1);
        for (u32 i = 0; i < count; i++) {
            *(u16 *)(ptr + i * 4 + 2) += delta;
        }
    }
}

// 0x8007B90C (128 bytes)
void *StartGeneralCharacterSound__6CAudioiUc(void *handle, void *self, s32 soundIdx, u8 charId) {
    s32 soundId = *(s32 *)((u8 *)lbl_80183434 + (u32)charId * 0x2C + (u32)soundIdx * 4);
    if (soundId == 0xC5) {
        *(u32 *)handle = 0;
        *(u32 *)((u8 *)handle + 4) = 0;
    } else {
        u8 bank = GetBankForCharacter__6CAudioUc(self, charId);
        StartSoundFromBank__6CAudioiUc(handle, self, soundId, bank);
    }
    return handle;
}

// 0x8007BCE4 (128 bytes)
void func_8007BCE4(f32 val) {
    func_8007cb48();
    void *head = lbl_801AB9B4;
    void *cur = *(void **)((u8 *)head + 8);
    while (cur != head) {
        func_8007c7e0(*(void **)((u8 *)cur + 0x14), val);
        cur = func_800ad818(cur);
    }
}

// 0x8007A92C (132 bytes)
void *func_8007A92C(void *self) {
    u8 *p = (u8 *)self;
    for (u32 i = 0; i < 4; i++) {
        *(u32 *)(p + 0x34 + i * 8) = 0;
        *(u32 *)(p + 0x38 + i * 8) = 0;
    }
    *(u32 *)(p + 0x60) = 0;
    *(u32 *)(p + 0x64) = 0;
    *(u32 *)(p + 0x68) = 0;
    *(u32 *)(p + 0x6C) = 0;
    *(u32 *)(p + 0x70) = 0;
    *(u32 *)(p + 0x74) = 0;
    *(f32 *)(p + 4) = lbl_800F6AB8;
    p[0x21] = 0;
    *(f32 *)(p + 0) = lbl_800F6AB8;
    *(u32 *)(p + 0xC) = 0;
    *(u32 *)(p + 0x10) = 0;
    *(u32 *)(p + 0x8) = 0;
    p[0x1C] = 0;
    p[0x1D] = 0;
    p[0x1E] = 0;
    p[0x1F] = 0;
    p[0x20] = 0;
    return self;
}

// 0x80031708 (136 bytes)
void SetHeldObjectMatrix__12CEnvironmentUcP10PSR_MATRIX(void *self, u8 objIdx, PSR_MATRIX *mtx) {
    u8 *obj = (u8 *)self + 0x22AC + (u32)objIdx * 0x1BB0;
    f32 *src = (f32 *)mtx;
    *(f32 *)(obj + 0xFD8) = src[0];
    *(f32 *)(obj + 0xFDC) = src[1];
    *(f32 *)(obj + 0xFE0) = src[2];
    *(f32 *)(obj + 0xFE8) = src[4];
    *(f32 *)(obj + 0xFEC) = src[5];
    *(f32 *)(obj + 0xFF0) = src[6];
    *(f32 *)(obj + 0xFF8) = src[8];
    *(f32 *)(obj + 0xFFC) = src[9];
    *(f32 *)(obj + 0x1000) = src[10];
    *(f32 *)(obj + 0x1008) = src[12];
    *(f32 *)(obj + 0x100C) = src[13];
    *(f32 *)(obj + 0x1010) = src[14];
    *(f32 *)(obj + 0x1B6C) = src[12];
    *(f32 *)(obj + 0x1B70) = src[13];
    *(f32 *)(obj + 0x1B74) = src[14];
}

// 0x80031E44 (136 bytes)
void DropObject__12CEnvironmentUcP5Vec3F(void *self, u8 objIdx, Vec3F *pos) {
    u8 *obj = (u8 *)self + 0x22AC + (u32)objIdx * 0x1BB0;
    if (obj[0x1BA4] == 5) {
        obj[0x1BA4] = 10;
        *(f32 *)(obj + 0x1B6C) = pos->x;
        *(f32 *)(obj + 0x1B70) = pos->y;
        *(u32 *)(obj + 0x1BA0) = 0;
        *(f32 *)(obj + 0x1B74) = pos->z;
        f32 r1 = DUN_frand__Fv();
        *(f32 *)(obj + 0x1B60) = r1 + r1;
        *(f32 *)(obj + 0x1B64) = lbl_800F37BC;
        f32 r2 = DUN_frand__Fv();
        *(f32 *)(obj + 0x1B68) = r2 + r2;
    }
}

// 0x8002F460 (140 bytes)
void InitLightingEnvironment__12CEnvironmentUc(void *self, u8 lightIdx) {
    u8 *lightObj = (u8 *)self + 0x212C;
    u8 *entry = (u8 *)0x80174D20 + (u32)lightIdx * 0x24;
    func_800b5bcc(lightObj, 1);
    func_800b5b6c(lightObj, *(f32 *)(entry + 0), *(f32 *)(entry + 4), *(f32 *)(entry + 8));
    func_800b5c08(lightObj, 0, *(f32 *)(entry + 0x0C), *(f32 *)(entry + 0x10), *(f32 *)(entry + 0x14),
                  *(f32 *)(entry + 0x18), *(f32 *)(entry + 0x1C), *(f32 *)(entry + 0x20));
}

// 0x8007AB14 (140 bytes)
void func_8007AB14(void *self, s32 idx) {
    u8 vec[16];
    memset(vec, 0, 0x10);
    s32 id = lbl_80183628[idx];
    *(u32 *)((u8 *)self + 0x14) = 1;
    u8 handle[8];
    AUD_GenerateEventFromList(handle, self, id, 0, vec);
    func_8007c274((u8 *)self + 0x60, handle);
    func_8007c2f0(handle);
}

// 0x80063548 (148 bytes)
s32 func_80063548(void *self, u32 btn) {
    u8 *p = (u8 *)self;
    void *pPad = *(void **)((u8 *)g_pGameGlob + 0x4FC);
    if (p[0xA1B] == 0) {
        return func_8000650c(pPad, btn, p[0xA1A]);
    } else {
        if (func_8000650c(pPad, btn, 0) != 0) {
            return 1;
        }
        if (func_8000650c(pPad, btn, 1) != 0) {
            return 1;
        }
        return 0;
    }
}

// =========================================================================
// BATCH 15: Combat Hazards, Mines, Cat Fireballs & OSD Heads (16 functions, 3280 B)
// =========================================================================

extern f32 lbl_800F6B20;
extern f32 lbl_800F6B24;
extern u8 lbl_800F6B28[];
extern f32 lbl_800F5038;
extern double lbl_800F5010;
extern f32 lbl_800F5018;
extern f32 lbl_800F501C;
extern f32 lbl_800F5020;
extern f32 lbl_800F5024;
extern f32 lbl_800F5028;
extern f32 lbl_800F502C;
extern f32 lbl_800F5030;
extern f32 lbl_800F5034;
extern f32 lbl_800F29BC;
extern void *lbl_801A5C10;
extern f32 lbl_800F5924;
extern f32 lbl_800F5928;
extern f32 lbl_800F592C;
extern f32 lbl_800F6B1C;
extern f32 lbl_800F37B8;
extern f32 lbl_800F55C8;
extern double lbl_800F55D0;
extern f32 lbl_800F55D8;
extern f32 lbl_800F55DC;
extern f32 lbl_800F37AC;
extern u8 lbl_80182D40[];
extern u8 lbl_80182D64[];
extern char lbl_800F5500[];
extern f32 lbl_800F5084;
extern f32 lbl_800F5048;
extern f32 lbl_800F504C;
extern f32 lbl_800F5050;
extern f32 lbl_800F5054;
extern f32 lbl_800F5058;
extern f32 lbl_800F505C;
extern f32 lbl_800F5060;
extern f32 lbl_800F5064;
extern f32 lbl_800F5068;
extern f32 lbl_800F506C;
extern f32 lbl_800F5070;
extern f32 lbl_800F5074;
extern f32 lbl_800F5078;
extern f32 lbl_800F507C;
extern f32 lbl_800F5080;

void func_8007bd64(void *buf, void *buf2, u8 val);
void func_8004dfcc(void *self, u32 r4, u32 r5, u32 r6, u32 r7, u32 r8, u32 r9, f32 f);
void func_80029ffc(void *mtx, void *view);
void func_8000b91c(void *self, void *mtx, f32 f1, f32 f2);
void func_800bf8cc(void *ptr, u32 arg);
void func_800bf97c(void *ptr, u32 arg);
void func_800bfc30(void);
void func_8006093c(void);
void func_800612e4(void *self, u32 playerIdx);
void func_80060c4c(void *self, u32 playerIdx);
void func_8006160c(void *self, u32 playerIdx);
void func_80061acc(void *self, u32 playerIdx);
void func_80061da4(void *self, u32 playerIdx);
void func_800621a4(void *self, u32 playerIdx);
void func_800037f8(void *vec);
void func_80031798(void *buf, void *self, void *pos, u8 type);
void func_800825f8(char *buf, const char *fmt, ...);
u32 func_800b6c24(void *gds, const char *name);
void func_8007cacc(u32 val);

// 0x8007AD0C (156 bytes)
void SetMasterVolumes__6CAudioff(void *self, f32 musicVol, f32 sfxVol) {
    if (sfxVol >= lbl_800F6B20 && sfxVol <= lbl_800F6B24) {
        *(f32 *)self = sfxVol;
        func_800bfa78(sfxVol);
    }
    if (musicVol >= lbl_800F6B20 && musicVol <= lbl_800F6B24) {
        *(f32 *)((u8 *)self + 4) = musicVol;
        func_800bf40c(musicVol);
    }
}

// 0x80031F18 (164 bytes)
s32 IsObjectABomb__12CEnvironmentP6OBJECT(void *self, void *obj) {
    s32 result = 0;
    u8 *match = *(u8 **)((u8 *)g_pGameGlob + 0x518);
    u8 arenaId = match[0x5BD];
    u8 *sub = *(u8 **)((u8 *)obj + 0x1B94);
    u8 subId = sub[0x85];
    if (arenaId == 3) {
        result = (subId == 0);
    }
    if (arenaId == 9 && subId == 3) {
        result = 1;
    }
    if (arenaId == 7 && subId == 6) {
        result = 1;
    }
    if (arenaId == 0xC && subId == 2) {
        result = 1;
    }
    return result;
}

// 0x8007ADF8 (164 bytes)
void FeLoad__6CAudio(void *self) {
    u8 buf[0x80];
    memcpy(buf, lbl_800F6B28, 0x80);
    func_8007bd64(buf, buf + 0x40, ((u8 *)self)[0x1C]);
    *(u32 *)((u8 *)self + 0x14) = 0;
    *(u32 *)((u8 *)self + 0x10) = 1;
}

// 0x80056300 (176 bytes)
void func_80056300(void *self, u8 arg1) {
    for (u8 i = 0; i < 5; i++) {
        f32 f = DUN_frand__Fv() + lbl_800F5038;
        u8 a = (u8)DUN_RandomNumber__Fii(1, 2);
        u8 b = (u8)DUN_RandomNumber__Fii(0, 1);
        u8 c = (u8)DUN_RandomNumber__Fii(1, 2);
        func_8004dfcc(self, c, arg1, a, 0, b, 0, f);
    }
}

// 0x8002F338 (180 bytes)
u8 func_8002F338(void *self, void *outArray) {
    u8 *match = *(u8 **)((u8 *)g_pGameGlob + 0x518);
    u8 arena = match[0x5BD];
    if (arena == 5 || arena == 2) return 0;
    u8 numHazards = ((u8 *)self)[0x16C0];
    if (2 > numHazards) return 0;
    u8 outCount = 0;
    for (u8 i = 2; i <= numHazards; i++) {
        u8 *h = (u8 *)self + (u32)i * 0x1A0;
        if (h[0x19C] != 0 && h[0x19C] != 5) {
            u8 *dst = (u8 *)outArray + (u32)outCount * 0x14;
            *(u32 *)dst = *(u32 *)(h + 0x168);
            *(u32 *)(dst + 4) = *(u32 *)(h + 0x16C);
            *(u32 *)(dst + 8) = *(u32 *)(h + 0x170);
            *(f32 *)(dst + 0xC) = lbl_800F29BC;
            dst[0x10] = (u8)(i + 0x3C);
            outCount++;
        }
    }
    return outCount;
}

// 0x80065898 (184 bytes)
void RenderGenericOSD__4COSD(void *self) {
    u8 buf38[0x10];
    u8 buf28[0x10];
    memset(buf38, 0, 0x10);
    u32 alpha = *(u32 *)((u8 *)self + 0x994);
    *(u32 *)(buf38 + 0) = 0x7F;
    *(u32 *)(buf38 + 4) = 0x7F;
    *(u32 *)(buf38 + 8) = 0x7F;
    *(u32 *)(buf38 + 0xC) = alpha;
    *(u32 *)(buf28 + 0) = 0x7F;
    *(u32 *)(buf28 + 4) = *(u32 *)(buf38 + 4);
    *(u32 *)(buf28 + 8) = *(u32 *)(buf38 + 8);
    *(u32 *)(buf28 + 0xC) = *(u32 *)(buf38 + 0xC);
    u8 mtx[0x40];
    func_80029ffc(mtx, lbl_801A5C10);
    *(void **)((u8 *)self + 0x18) = buf28;
    *(f32 *)((u8 *)self + 0x14) = lbl_800F5924;
    func_8000b91c((u8 *)self + 0x10, mtx, lbl_800F5928, lbl_800F592C);
}

// 0x8007BBB8 (184 bytes)
void func_8007BBB8(void *self, u32 arg1, u32 arg2) {
    u8 *p = (u8 *)self;
    u32 mode = *(u32 *)p;
    *(u32 *)(p + 0x28) = *(u32 *)(p + 0x24);
    if (mode == 1) {
        s32 rnd;
        do {
            rnd = DUN_RandomNumber__Fii(0, (s32)p[0x2C]);
        } while (rnd == *(s32 *)(p + 0x28));
        func_800bf8cc(*(void **)(p + 8 + rnd * 8), arg1);
        *(u32 *)(p + 0x24) = (u32)rnd;
    } else if (mode == 2) {
        func_800bf97c(*(void **)(p + 8 + arg2 * 8), arg1);
    } else {
        func_800bf8cc(*(void **)(p + 8 + arg2 * 8), arg1);
        *(u32 *)(p + 0x24) = 0;
    }
}

// 0x8007AC50 (188 bytes)
void func_8007AC50(void *self) {
    StopMusic__6CAudio(self);
    *(u32 *)((u8 *)self + 0x10) = 0;
    *(u32 *)((u8 *)self + 0xC) = 0;
    func_8007BB14((u8 *)self + 0x30);
    func_800bfc30();
    func_8007B9F8(self, (u8 *)self + 0x60);
    func_8007cacc(1);
    func_8007BCE4(lbl_800F6B1C);
    func_8007be70();
    func_8007BCE4(lbl_800F6B1C);
    func_8007BCC4();
    func_8007BCE4(lbl_800F6B1C);
    func_8007cacc(0);
    func_800bfa78(*(f32 *)self);
    func_800bf40c(*(f32 *)((u8 *)self + 4));
    func_8007BCE4(lbl_800F6B1C);
    for (u32 i = 0; i < 4; i++) {
        ((u8 *)self)[0x18 + i] = 0xC7;
    }
}

// 0x8006087C (192 bytes)
void func_8006087C(void *self, u8 playerIdx, u32 flag) {
    u8 *pPlayer = (u8 *)g_pGameGlob + (u32)playerIdx * 0xB400;
    if (*(u32 *)(pPlayer + 0xB8A8) != 0) {
        if (flag == 0) {
            *(void **)((u8 *)self + 0x9EC + (u32)playerIdx * 4) = pPlayer + 0x520;
            func_8006093c();
            func_800612e4(self, playerIdx);
            func_80060c4c(self, playerIdx);
            func_8006160c(self, playerIdx);
        } else {
            func_80061acc(self, playerIdx);
            func_80061da4(self, playerIdx);
            func_800621a4(self, playerIdx);
        }
    }
}

// 0x80031B60 (200 bytes)
s32 LayMine__12CEnvironmentUcP5Vec3FT2f(void *self, u8 playerIdx, Vec3F *pos, Vec3F *dir, f32 unk) {
    s32 result = 0;
    u8 *obj = (u8 *)self + 0x22AC + (u32)playerIdx * 0x1BB0;
    if (*(u32 *)((u8 *)g_pGameGlob + 0x2D8DC) == 0) {
        obj[0x1BA6]++;
    }
    u8 *sub = *(u8 **)(obj + 0x1B94);
    if (obj[0x1BA6] >= sub[0x7F]) {
        result = 1;
        func_80030e64(self, playerIdx, 0xC, 0);
    }
    Vec3F vel;
    vel.x = -dir->x;
    vel.y = lbl_800F37B8;
    vel.z = -dir->z;
    CreateLaidMine__12CEnvironmentP5Vec3FN21(self, pos, dir, &vel);
    return result;
}

// 0x8007A30C (204 bytes)
void func_8007A30C(void *self, s32 idx, f32 *outF, Vec3F *outVec1, Vec3F *outVec2) {
    u8 *p = (u8 *)self;
    if (*(u32 *)(p + 0xB38) != 0 && idx >= 0) {
        u8 *sub = *(u8 **)p;
        if (idx < (s32)sub[0x2D0] - 1) {
            *outF = (f32)idx;
            u8 *slot = p + idx * 12;
            *outVec1 = *(Vec3F *)(slot + 0x10);
            *outVec2 = *(Vec3F *)(slot + 0x2E0);
            func_800037f8(outVec2);
        }
    }
}

// 0x80060710 (228 bytes)
s32 GetFadeLevel__4COSDP5Vec3FN21(void *self, Vec3F *maxPos, Vec3F *minPos, Vec3F *curPos) {
    f32 dist = lbl_800F55C8;
    if (curPos->x > minPos->x) dist += (curPos->x - minPos->x);
    if (curPos->x < maxPos->x) dist += (maxPos->x - curPos->x);
    if (curPos->y > minPos->y) dist += (curPos->y - minPos->y);
    if (curPos->y < maxPos->y) dist += (maxPos->y - curPos->y);

    if (dist >= (f32)lbl_800F55D0) return 0x7F;
    f32 val = dist * lbl_800F55D8 * lbl_800F55DC;
    s32 intVal = (s32)val;
    return intVal + 0x3F;
}

// 0x80031948 (268 bytes)
void CreateRobotCatFireball__12CEnvironmentUcP5Vec3FT2Uc(void *self, u8 playerIdx, Vec3F *pos, Vec3F *dir, u8 type) {
    u32 objIdx = (u32)func_80030768(self, 0, 4, dir, (Vec3F *)0, 0, 3);
    u8 *obj = (u8 *)self + 0x22AC + objIdx * 0x1BB0;
    Vec3F buf;
    func_80031798(&buf, self, pos, type);
    if (type == 0 || type == 1 || type == 2) {
        obj[0x1BA9] = type;
    }
    obj[0x1BA4] = 6;
    *(f32 *)(obj + 0x1B6C) = dir->x;
    *(f32 *)(obj + 0x1B70) = dir->y;
    *(f32 *)(obj + 0x1B74) = dir->z;
    *(Vec3F *)(obj + 0x1B60) = buf;
    obj[0x1BA5] = playerIdx;
    void *pSfx = *(void **)((u8 *)g_pGameGlob + 0x2D888);
    func_8004dfcc(pSfx, 0x2E, 0, 0, 0, 0, (u32)obj, lbl_800F37AC);
}

// 0x80031A54 (268 bytes)
void DestroyClosestMines__12CEnvironmentUcP5Vec3Ff(void *self, u8 ignoreObjIdx, Vec3F *centerPos, f32 radius) {
    u8 *p = (u8 *)self;
    for (u8 i = 0; i < 50; i++) {
        if (i == ignoreObjIdx) continue;
        u8 *obj = p + 0x22AC + (u32)i * 0x1BB0;
        if (obj[0x1BA7] != 2) continue;
        u8 *sub = *(u8 **)(obj + 0x1B94);
        if (sub[0x7B] != 8) continue;
        f32 subR = (f32)sub[0x7C];
        Vec3F diff;
        diff.x = centerPos->x - *(f32 *)(obj + 0x1B6C);
        diff.y = centerPos->y - *(f32 *)(obj + 0x1B70);
        diff.z = centerPos->z - *(f32 *)(obj + 0x1B74);
        f32 totalR = (radius + subR) * 2.0f;
        f32 dist = MATHS_VectorMagnitude__FP5Vec3F(&diff);
        if (dist < totalR) {
            func_80030e64(self, i, 8, 0);
        }
    }
}

// 0x8005FA34 (272 bytes)
void SetUpHeadImages__4COSDUcUcUc(void *self, u8 playerIdx, u8 charId, u8 unk) {
    char *str = (char *)(lbl_80182D40 + (u32)charId * 3);
    u8 *player = (u8 *)g_pGameGlob + (u32)playerIdx * 0xB400;
    u32 costume = (*(u32 *)(player + 0xB7F0) != 0) ? 2 : 1;
    char buf[32];
    func_800825f8(buf, lbl_800F5500, str, costume);
    void *gds = *(void **)((u8 *)g_pGameGlob + 0x210);
    u32 id1 = func_800b6c24(gds, buf);
    *(u32 *)((u8 *)self + 0x720 + (u32)playerIdx * 12) = id1;
    buf[3] = 'B';
    u32 id2 = func_800b6c24(gds, buf);
    *(u32 *)((u8 *)self + 0x724 + (u32)playerIdx * 12) = id2;
    buf[3] = 'P';
    u32 id3 = func_800b6c24(gds, buf);
    *(u32 *)((u8 *)self + 0x728 + (u32)playerIdx * 12) = id3;
    *(f32 *)((u8 *)self + 0x750 + (u32)playerIdx * 8) = *(f32 *)(lbl_80182D64 + (u32)charId * 8);
    *(f32 *)((u8 *)self + 0x754 + (u32)playerIdx * 8) = *(f32 *)(lbl_80182D64 + (u32)charId * 8 + 4);
}

// 0x80056570 (280 bytes)
void func_80056570(void *self) {
    u8 *match = *(u8 **)((u8 *)g_pGameGlob + 0x518);
    u8 arena = match[0x5BD];
    u8 *p = (u8 *)self;
    if (arena == 7) {
        *(f32 *)(p + 0x20) = lbl_800F5048;
        *(f32 *)(p + 0x24) = lbl_800F504C;
        *(f32 *)(p + 0x28) = lbl_800F5050;
        *(f32 *)(p + 0x2C) = lbl_800F5054;
        *(f32 *)(p + 0x40) = lbl_800F505C;
        *(f32 *)(p + 0x48) = lbl_800F5060;
        *(f32 *)(p + 0x4C) = lbl_800F5058;
        *(f32 *)(p + 0x30) = lbl_800F5058;
        *(f32 *)(p + 0x34) = lbl_800F5058;
        *(f32 *)(p + 0x38) = lbl_800F5058;
    } else if (arena == 0) {
        *(f32 *)(p + 0x20) = lbl_800F5064;
        *(f32 *)(p + 0x24) = lbl_800F5068;
        *(f32 *)(p + 0x28) = lbl_800F506C;
        *(f32 *)(p + 0x2C) = lbl_800F5070;
        *(f32 *)(p + 0x34) = lbl_800F5074;
        *(f32 *)(p + 0x38) = lbl_800F5078;
        *(f32 *)(p + 0x40) = lbl_800F507C;
        *(f32 *)(p + 0x48) = lbl_800F5080;
        *(f32 *)(p + 0x4C) = lbl_800F5058;
        *(f32 *)(p + 0x30) = lbl_800F5058;
    } else {
        return;
    }
    *(f32 *)(p + 0x3C) = lbl_800F5058;
    *(f32 *)(p + 0x44) = lbl_800F5058;
    *(u16 *)(p + 0x1C) = 0x78;
    *(f32 *)(p + 0x60) = lbl_800F5084;
}

// =========================================================================
// BATCH 16: Environment Combat, Spawns, Mystery Generation & OSD (16 functions, 5768 B)
// =========================================================================

extern f32 lbl_800F2954;
extern u32 lbl_800FC960;
extern f32 lbl_800F5510;
extern f32 lbl_800F5514;
extern f32 lbl_800F5518;
extern f32 lbl_800F551C;
extern f32 lbl_800F53F0;
extern f32 lbl_800F53F4;
extern f32 lbl_800F53F8;
extern f32 lbl_800F53FC;
extern f32 lbl_800F5400;
extern f32 lbl_800F5724;
extern f32 lbl_800F5728;
extern f32 lbl_800F572C;
extern f32 lbl_800F5730;
extern f32 lbl_800F5734;
extern f32 lbl_800F5738;
extern f32 lbl_800F573C;
extern f32 lbl_800F5740;
extern f32 lbl_800F5918;
extern f32 lbl_800F591C;
extern f32 lbl_800F5920;
extern f32 lbl_800F53D0;
extern f32 lbl_800F53D4;
extern f32 lbl_800F503C;
extern f32 lbl_800F5040;
extern f32 lbl_800F5044;
extern f32 lbl_800F5708;
extern f32 lbl_800F570C;
extern f32 lbl_800F5710;
extern f32 lbl_800F2958;
extern u8 lbl_80183618[];
extern u8 lbl_8018374B[];
extern u8 lbl_800F6BAC[];
extern u8 lbl_800F6BB0[];
extern u8 lbl_800F6BB4[];
extern u8 lbl_800F6BBC[];
extern u32 lbl_80192F64;
extern u32 lbl_80192F68;
extern f32 lbl_80192F6C;
extern f32 lbl_80192F70;
extern f32 lbl_80192F74;
extern u8 lbl_801A5C9C;
extern u8 lbl_80192F78[];

void func_80030e64(void *self, u8 a, u32 b, u32 c);
void func_8002b37c(void *self, u8 a);
f32 sinf(f32 f);
f32 cosf(f32 f);
void func_80006650(void *self, u32 a);
void func_800036e8(void *self, u32 a, u32 b, u32 c, u32 d);
void func_80003604(void *self, u32 a, u32 b, u32 c);
void func_80062a44(void *self);
void func_800627fc(void *self);
void func_800b44ec(void *a, void *b, void *c, f32 d, f32 e, f32 f, f32 g);
u32 func_80029ff0(void);
void func_80043174(void *self);
void func_800347e0(void *self, u8 a, u8 b, u8 c);
char *strcat(char *dest, const char *src);
u32 func_800297c4(u32 a);
void *func_8000ffd4(u32 a);
void func_80060024(void *self, u8 a);
void func_800642bc(void *self, u8 a);
void func_80063784(void *self, u8 a);
void func_80063d4c(void *self, u8 a);
void func_80064c18(void *self, u8 a);
void func_80064840(void *self, u8 a);
void func_80064f5c(void *self, u8 a);
void func_8006512c(void *self, u8 a);
void func_80065528(void *self, u8 a);

// 1. 0x8002E9D8 (296 bytes)
void UpdateFlamerPosition__8CHazardsUcP5Vec3FT2(void *self, u8 flamerIdx, Vec3F *pos, Vec3F *dir) {
    u8 *flamer = (u8 *)self + (u32)flamerIdx * 0x1A0;
    if (pos != 0) {
        *(Vec3F *)(flamer + 0x168) = *pos;
    }
    if (dir != 0) {
        *(Vec3F *)(flamer + 0x174) = *dir;
    }
    Vec3F cur = *(Vec3F *)(flamer + 0x168);
    u8 *sub = *(u8 **)(flamer + 0x188);
    u8 count = sub[0x78];
    for (u8 i = 0; i < count; i++) {
        f32 f9 = ((f32 *)sub)[i];
        if (i != 0) {
            f32 prev = ((f32 *)sub)[i - 1];
            f32 sum = f9 + prev;
            cur.x += ((f32 *)(flamer + 0x174))[0] * sum;
            cur.y += ((f32 *)(flamer + 0x174))[1] * sum;
            cur.z += ((f32 *)(flamer + 0x174))[2] * sum;
        }
        *(Vec3F *)(flamer + 8 + (u32)i * 0x14) = cur;
        *(f32 *)(flamer + 4 + (u32)i * 0x14) = f9;
    }
}

// 2. 0x8002D520 (300 bytes)
u8 IsRespawnPointFree__12CEnvironmentP5Vec3F(void *self, Vec3F *pos) {
    u8 *glob = (u8 *)g_pGameGlob;
    u8 *match = *(u8 **)(glob + 0x518);
    u8 arena = match[0x5BD];
    if (arena == 6) {
        u8 *sub = *(u8 **)(glob + 0x2D880);
        if (sub[0x4668] != 0) return 0;
    }
    if (arena == 3) {
        u8 *sub = *(u8 **)(glob + 0x2D880);
        if (sub[0x93AC] != 0) return 0;
    }
    u8 numPlayers = glob[0x2D874];
    for (u8 i = 0; i < numPlayers; i++) {
        u8 *player = glob + 0x520 + (u32)i * 0xB400;
        if (*(u32 *)(player + 0xB388) != 0) {
            f32 px = *(f32 *)(player + 0xAFCC + 8);
            f32 pz = *(f32 *)(player + 0xAFCC + 0x10);
            f32 pradius = *(f32 *)(player + 0xAFCC + 4);
            f32 dx = pos->x - px;
            f32 dz = pos->z - pz;
            f32 r = lbl_800F2954 + pradius;
            if (dx * dx + dz * dz < r * r) {
                return 0;
            }
        }
    }
    return 1;
}

// 3. 0x80031560 (304 bytes)
u32 PickupObject__12CEnvironmentUcUc(void *self, u8 playerIdx, u8 objIdx) {
    u8 *obj = (u8 *)self + 0x22AC + (u32)objIdx * 0x1BB0;
    u32 result = 1;
    if (obj[0x1BA4] == 6) {
        u8 *sub = *(u8 **)(obj + 0x1B94);
        if (*(u32 *)(sub + 0x68) == 0) {
            result = 0;
        }
    }
    if (result == 0) return 0;
    if (obj[0x1BA4] != 6 && IsObjectABomb__12CEnvironmentP6OBJECT(self, obj) != 0) {
        *(u32 *)(obj + 0x1BA0) = *(u32 *)0x800FC960 * 11;
    }
    obj[0x1BA5] = playerIdx;
    if (obj[0x1BA4] == 6) {
        u8 *sub = *(u8 **)(obj + 0x1B94);
        obj[0x1BA6] = sub[0x7F] - 1;
    } else {
        u8 *sub = *(u8 **)(obj + 0x1B94);
        if (sub[0x81] != 0) {
            u32 r3 = (u32)func_80030768(self, obj[0x1BA8], obj[0x1BA7], (Vec3F *)(obj + 0x1B6C), (Vec3F *)(obj + 0x1B78), 0, 3);
            func_80030e64(self, (u8)r3, 0xD, 0);
        }
    }
    obj[0x1BA4] = 5;
    if (obj[0x1BAE] != 0xC7) {
        u8 *glob = (u8 *)g_pGameGlob;
        void *p = *(void **)(glob + 0x2D878);
        func_8002b37c(p, obj[0x1BAE]);
        obj[0x1BAE] = 0xC7;
    }
    return result;
}

// 4. 0x8005FB44 (308 bytes)
void StartBouncingText__4COSDPcT1ffbT5(void *self, char *str1, char *str2, f32 f1, f32 f2, u32 arg3, u32 isReset) {
    u8 *p = (u8 *)self;
    u8 slot;
    if (isReset != 0) {
        slot = p[0x7F0];
        p[0x7F1] = slot;
    } else {
        slot = p[0x7F1];
    }
    p[0x7F1] = (p[0x7F1] + 1) % 6;
    *(char **)(p + 0x800 + (u32)slot * 0x34) = str2;
    *(char **)(p + 0x804 + (u32)slot * 0x34) = str1;
    *(f32 *)(p + 0x824 + (u32)slot * 0x34) = f1;
    *(f32 *)(p + 0x820 + (u32)slot * 0x34) = f2;
    *(u32 *)(p + 0x7F4 + (u32)slot * 0x34) = arg3;
    *(u32 *)(p + 0x7F8 + (u32)slot * 0x34) = 0;
    *(u32 *)(p + 0x7EC) = 1;
    p[0x7FC + (u32)slot * 0x34] = 0;
    for (u8 i = 0; i < 2; i++) {
        f32 v = ((lbl_800F5510 - (f32)i) * f1) * lbl_800F5514 + lbl_800F5518;
        *(f32 *)(p + 0x808 + (u32)slot * 0x34 + (u32)i * 4) = v;
        *(f32 *)(p + 0x818 + (u32)slot * 0x34 + (u32)i * 4) = lbl_800F551C;
        *(f32 *)(p + 0x810 + (u32)slot * 0x34 + (u32)i * 4) = lbl_800F551C;
    }
}

// 5. 0x8005F3A0 (312 bytes)
void func_8005F3A0(void *self) {
    u32 fps = *(u32 *)0x800FC960;
    u32 limit = fps * 3;
    for (u32 i = 0; i < limit; i++) {
        f32 angle = (((f32)i * lbl_800F53F0) / ((f32)fps * lbl_800F53F4) + lbl_800F53F8) * lbl_800F53FC * lbl_800F5400;
        *(f32 *)((u8 *)self + 0x5C + i * 8) = sinf(angle);
        *(f32 *)((u8 *)self + 0x60 + i * 8) = cosf(angle);
    }
}

// 6. 0x8006255C (336 bytes)
void func_8006255C(void *self) {
    u8 *p = (u8 *)self;
    if (*(u32 *)(p + 0x28) != 0) {
        u8 *glob = (u8 *)g_pGameGlob;
        *(u32 *)(glob + 0x2D8B0) = 0;
        if (func_80063548(self, 0xF) != 0) {
            func_80006650(*(void **)(glob + 0x4FC), 0);
            p[0xA18] = p[0xA19];
            func_800036e8(*(void **)(glob + 0x2D884), 0x108, 0, 0, 1);
            *(u32 *)(p + 0x28) = 0;
        } else if (func_8000650c(*(void **)(glob + 0x4FC), 0x27, p[0xA1A]) != 0) {
            *(u32 *)(glob + 0x2D8B0) = 1;
        }
    } else {
        if (p[0xA18] != 4) {
            if (p[0xA18] == 5) {
                u8 *glob = (u8 *)g_pGameGlob;
                func_80006650(*(void **)(glob + 0x4FC), 1);
                for (s32 i = 0; i <= 3; i++) {
                    if (func_8000650c(*(void **)(glob + 0x4FC), 0, i) != 0) {
                        func_80003604(*(void **)(glob + 0x2D884), 0x102, 0, 0);
                    }
                }
            } else {
                func_80062a44(self);
                func_800627fc(self);
            }
        }
    }
}

// 7. 0x800626AC (336 bytes)
void RenderPauseMenu__4COSD(void *self) {
    u8 buf[0x10];
    memset(buf, 0, 0x10);
    u8 *p = (u8 *)self;
    func_800b44ec(0, 0, buf, lbl_800F5724, lbl_800F5724, lbl_800F5728, lbl_800F5728);
    u8 *glob = (u8 *)g_pGameGlob;
    func_800b44ec(*(void **)(glob + 0x210), *(void **)(p + 0x6C4), 0, lbl_800F572C, lbl_800F5730, lbl_800F5734, lbl_800F5738);
    u8 sel = p[0x77E];
    f32 f1 = *(f32 *)(p + 0x7CC);
    f32 f2 = *(f32 *)(p + 0x7D0);
    f32 f0 = *(f32 *)(p + 0x7D4 + (u32)sel * 4);
    func_800b44ec(*(void **)(glob + 0x210), *(void **)(p + 0x6C8), 0, lbl_800F573C - f1, f0 - f2, lbl_800F573C + f1, f0 + f2);
    *(void **)(p + 0x18) = 0;
    *(f32 *)(p + 0x14) = lbl_800F5740;
    u8 count = p[0x77D];
    for (u8 i = 0; i < count; i++) {
        f32 y = *(f32 *)(p + 0x7D4 + (u32)i * 4);
        func_8000b91c(p + 0x10, p + 0x77F + (u32)i * 0x19, lbl_800F573C, y);
    }
}

// 8. 0x8006573C (348 bytes)
void func_8006573C(void *self) {
    u8 *p = (u8 *)self;
    u32 v3c = *(u32 *)(p + 0x3C) + *(u32 *)(p + 0x50);
    *(u32 *)(p + 0x3C) = v3c;
    if (v3c - 1 > 0xF5) {
        *(s32 *)(p + 0x50) = -*(s32 *)(p + 0x50);
    }
    u32 v4c = *(u32 *)(p + 0x4C) + *(u32 *)(p + 0x54);
    *(u32 *)(p + 0x4C) = v4c;
    if (v4c - 1 > 0x7E) {
        *(u32 *)(p + 0x54) = 0;
    }
    u32 t = func_80029ff0();
    if (t == *(u32 *)(p + 0x58)) {
        if (*(u32 *)(p + 0x4C) == 0x80) {
            *(s32 *)(p + 0x54) = -4;
            *(u32 *)(p + 0x58) = func_80029ff0() + *(u32 *)0x800FC960 * 10;
        } else if (*(u32 *)(p + 0x4C) == 0) {
            *(s32 *)(p + 0x54) = 4;
            *(u32 *)(p + 0x58) = func_80029ff0() + *(u32 *)0x800FC960 * 6;
        }
    }
    u8 idx = *(u8 *)0x801A5C9C;
    u8 *glob = (u8 *)g_pGameGlob;
    u8 *arr = (u8 *)0x80192F78;
    f32 f1 = *(f32 *)(arr + 0xC0 + (u32)idx * 0xD8);
    f32 f2 = *(f32 *)(arr + 0xC8 + (u32)idx * 0xD8);
    f32 f3 = *(f32 *)(arr + 0xC4 + (u32)idx * 0xD8);
    f32 f4 = *(f32 *)(arr + 0xCC + (u32)idx * 0xD8);
    func_800b44ec(*(void **)(glob + 0x210), *(void **)(p + 0x6CC), p + 0x40, f1, f2, f3, f4);
    *(void **)(p + 0x18) = p + 0x30;
    *(f32 *)(p + 0x14) = lbl_800F5918;
    void *geom = func_8000ffd4(0x107);
    func_8000b91c(p + 0x10, geom, lbl_800F591C, lbl_800F5920);
}

// 9. 0x8002F4EC (352 bytes)
void ENV_HandleEvents__FUiUiUi(u32 eventId, u32 arg1, u32 arg2) {
    if (eventId == 0x105) {
        u8 *glob = (u8 *)g_pGameGlob;
        void *env = *(void **)(glob + 0x2D87C);
        DectivateAllObjects__12CEnvironment(env);
    } else if (eventId == 0x103) {
        u8 *glob = (u8 *)g_pGameGlob;
        void *env = *(void **)(glob + 0x2D87C);
        ActivateAllObjects__12CEnvironment(env);
    } else if (eventId == 0x200) {
        u8 r31 = (u8)arg2;
        u32 r3 = 0;
        u8 r6 = 0;
        if (r31 <= 8) {
            if (r31 >= 1 && r31 < 5) {
                u8 *glob = (u8 *)g_pGameGlob;
                u8 *player = glob + (u32)r31 * 0xB400 - 0x10000 + 0x5120;
                func_80043174(player);
                r6 = (u8)(arg2 >> 16);
            } else if (r31 >= 5 && r31 <= 8) {
                u8 *glob = (u8 *)g_pGameGlob;
                u8 *p = glob + (u32)(r31 - 5) * 0xB400;
                r6 = (u8)(arg2 >> 16);
                r3 = 1;
                if (*(u8 *)(p + 0x10000 - 0x46F4) != 0) {
                    r6 = 0x63;
                }
            }
        } else if (r31 == 9) {
            r6 = (u8)(arg2 >> 16);
            r3 = 1;
        } else if (r31 == 0xA) {
            r3 = 1;
            r6 = 0x63;
        }
        if (r3 != 0) {
            u8 *glob = (u8 *)g_pGameGlob;
            void *sub = *(void **)(glob + 0x2D87C);
            func_800347e0((u8 *)sub + 0x16C4, (u8)arg1, r31, r6);
        }
    }
}

// 10. 0x8007AEE0 (372 bytes)
void LoadAndInitMusic__6CAudiob(void *self, u8 arg1) {
    u32 trackIdx;
    if (arg1 != 0) {
        trackIdx = 0;
    } else {
        u8 *glob = (u8 *)g_pGameGlob;
        u8 *match = *(u8 **)(glob + 0x518);
        u8 arena = match[0x5BD];
        trackIdx = ((u8 *)lbl_80183618)[arena];
    }
    char *name = (char *)((u8 *)lbl_8018374B + trackIdx * 0x28);
    char buf[0x100];
    char path[0x100];
    strcpy(buf, name);
    strcat(buf, (char *)lbl_800F6BAC);
    *(u32 *)(buf + 1) = *(u32 *)lbl_800F6BB0;
    strcpy(path, name);
    void *audio_music = (u8 *)self + 0x30;
    func_8007BA30(audio_music, (u32)path, (u32)buf);
    if (arg1 == 0) {
        strcpy(path, name);
        char *pExt = strcat(path, (char *)lbl_800F6BAC);
        *(u32 *)pExt = *(u32 *)lbl_800F6BB4;
        *(u32 *)(pExt + 4) = *(u32 *)((u8 *)lbl_800F6BB4 + 4);
        func_8007BA30(audio_music, (u32)path, (u32)buf);
        strcpy(path, name);
        pExt = strcat(path, (char *)lbl_800F6BAC);
        *(u32 *)pExt = *(u32 *)lbl_800F6BBC;
        *(u32 *)(pExt + 4) = *(u32 *)((u8 *)lbl_800F6BBC + 4);
        *(u16 *)(pExt + 8) = *(u16 *)((u8 *)lbl_800F6BBC + 8);
        pExt[10] = ((u8 *)lbl_800F6BBC)[10];
        func_8007BA30(audio_music, (u32)path, (u32)buf);
    }
    func_8007BC70((u32 *)audio_music, 2);
    func_8007BAA4(audio_music);
    *(u32 *)((u8 *)self + 0xC) = 1;
}

// 11. 0x8005EE68 (392 bytes)
void func_8005EE68(void *self) {
    u8 *p = (u8 *)self;
    if (*(u32 *)(p + 0x9C4) == 0) return;
    if (*(u32 *)(p + 0x9C8) != 0) {
        u8 *glob = (u8 *)g_pGameGlob;
        u8 *match = *(u8 **)(glob + 0x518);
        u32 val = func_800297c4(match[0x56B]);
        void *geom = func_8000ffd4((u16)(val + 0x84));
        StartBouncingText__4COSDPcT1ffbT5(self, 0, (char *)geom, lbl_800F53D0, lbl_800F53D4, 0, 1);
        *(u32 *)(p + 0x9C8) = 0;
    }
    u8 *glob = (u8 *)g_pGameGlob;
    u8 numPlayers = glob[0x2D874];
    for (u8 i = 0; i < numPlayers; i++) {
        u8 *player = glob + 0x520 + (u32)i * 0xB400;
        if (*(u8 *)(player + 0x10000 - 0x4C14) == 0) {
            if (func_8000650c(*(void **)(glob + 0x4FC), 0x12, *(u8 *)(player + 0x10000 - 0x4C7C)) != 0) {
                if (*(u32 *)(p + 0x9D0) == 0) {
                    func_80003604(*(void **)(glob + 0x2D884), 0x402, 0, 0);
                    *(u32 *)(p + 0x9D0) = 1;
                }
                return;
            }
        }
    }
    s16 counter = *(s16 *)(p + 0x9D4) - 1;
    *(s16 *)(p + 0x9D4) = counter;
    if (counter == 0 && *(u32 *)(p + 0x9D0) == 0) {
        func_80003604(*(void **)(glob + 0x2D884), 0x402, 0, 0);
        *(u32 *)(p + 0x9D0) = 1;
    }
}

// 12. 0x800563B0 (416 bytes)
void func_800563B0(void *self, u32 arg1, u32 arg2, u32 arg3) {
    f32 f = lbl_800F503C;
    u32 r28 = 0;
    if (arg2 == 2 || arg2 == 4) {
        r28 = 1;
        f = lbl_800F5044;
    } else if (arg2 == 1 || arg2 == 3) {
        r28 = 0;
        f = lbl_800F5040;
    }
    u8 *glob = (u8 *)g_pGameGlob;
    u8 *match = *(u8 **)(glob + 0x518);
    u8 arena = match[0x5BD];
    u32 r31 = 1;
    if (arena <= 7) {
        if (arena >= 6 || arena == 0 || arena == 3) {
            r31 = 2;
        }
    } else if (arena == 9 || arena == 0xB) {
        r31 = 2;
    }
    void *target = *(void **)(glob + 0x2D888);
    func_8004dfcc(target, 0, arg1, r31, 0, r28, 0, f);
    func_8004dfcc(target, 1, arg1, r31, 0, r28, 0, f);
    func_8004dfcc(target, 2, arg1, r31, 0, r28, 0, f);
    if (arg3 != 0) {
        func_8004dfcc(target, 3, arg1, r31, 0, r28, 0, f);
    }
}

// 13. 0x800623BC (416 bytes)
void func_800623BC(void *self) {
    u8 buf[0x10];
    u8 buf2[0x10];
    memset(buf, 0, 0x10);
    u8 *p = (u8 *)self;
    *(u32 *)buf = 0x7F;
    *(u32 *)(buf + 4) = 0x7F;
    *(u32 *)(buf + 8) = 0x7F;
    *(u32 *)(buf + 0xC) = *(u32 *)(p + 0x994);
    *(u32 *)buf2 = 0x7F;
    *(u32 *)(buf2 + 4) = *(u32 *)(buf + 4);
    *(u32 *)(buf2 + 8) = *(u32 *)(buf + 8);
    *(u32 *)(buf2 + 0xC) = *(u32 *)(buf + 0xC);
    u8 mtx[0x40];
    func_80029ffc(mtx, lbl_801A5C10);
    *(void **)(p + 0x18) = buf2;
    *(f32 *)(p + 0x14) = lbl_800F5708;
    func_8000b91c(p + 0x10, mtx, lbl_800F570C, lbl_800F5710);
    u8 *glob = (u8 *)g_pGameGlob;
    if (*(u32 *)(glob + 0x2D8A4) != 0 && *(u32 *)(glob + 0x2D8D0) == 0) {
        if (*(u32 *)(p + 0x7EC) != 0) {
            *(u32 *)(p + 0x9A8) = lbl_80192F68;
        } else {
            s32 v = *(s32 *)(p + 0x9A8) + *(s32 *)(p + 0x9AC);
            *(s32 *)(p + 0x9A8) = v;
            if (v < (s32)lbl_80192F68) {
                *(s32 *)(p + 0x9A8) = lbl_80192F68;
                *(s32 *)(p + 0x9AC) = 2;
            }
            if (*(s32 *)(p + 0x9A8) > (s32)lbl_80192F64) {
                *(s32 *)(p + 0x9A8) = lbl_80192F64;
                *(s32 *)(p + 0x9AC) = -2;
            }
            *(void **)(p + 0x18) = buf2;
            *(f32 *)(p + 0x14) = lbl_80192F6C;
            void *geom = func_8000ffd4(0x111);
            func_8000b91c(p + 0x10, geom, lbl_80192F74, lbl_80192F70);
        }
    }
}

// 14. 0x8002DD08 (424 bytes)
void ProcessMysteryGeneration__12CEnvironment(void *self) {
    u8 *glob = (u8 *)g_pGameGlob;
    u8 numPlayers = glob[0x2D874];
    u32 hasMystery = 0;
    for (u8 i = 0; i < numPlayers; i++) {
        u8 *player = glob + 0x520 + (u32)i * 0xB400;
        if (*(u32 *)(player + 0xB388) != 0) {
            if (*(u8 *)(player + 0xB36C) != 0x63) {
                hasMystery = 1;
                break;
            }
        }
    }
    if (hasMystery != 0) return;
    u8 *p = (u8 *)self;
    if (*(u32 *)(p + 0x1FF0) == 0) return;
    if (p[0x2017] == 0) return;
    if (*(u16 *)(p + 0x2002) != 0) {
        *(u16 *)(p + 0x2002) -= 1;
        return;
    }
    u8 maxSlots = p[0x2001];
    s32 startIdx = DUN_RandomNumber__Fii(0, (s32)maxSlots - 1);
    u8 total = p[0x2001];
    for (u8 i = 0; i < total; i++) {
        u32 idx = ((u32)startIdx + (u32)i) % (u32)total;
        u8 *slot = p + idx * 0x1C;
        if (slot[0x1C6E] == 0) {
            Vec3F pos = *(Vec3F *)(slot + 0x1C54);
            pos.y += lbl_800F2958;
            s32 res = CreateMystery__12CEnvironmentP5Vec3F(self, &pos);
            slot[0x1C6F] = (u8)res;
            slot[0x1C6E] = 3;
            u32 fps = *(u32 *)0x800FC960;
            s32 delay = DUN_RandomNumber__Fii((s32)(fps * 0x1E), (s32)(fps * 0x3C));
            *(u16 *)(p + 0x2002) = (u16)delay;
            return;
        }
    }
    u32 fps = *(u32 *)0x800FC960;
    s32 delay = DUN_RandomNumber__Fii((s32)(fps * 0x1E), (s32)(fps * 0x3C));
    *(u16 *)(p + 0x2002) = (u16)delay;
}

// 15. 0x800635DC (424 bytes)
void RenderTeamOSD__4COSDUcUc(void *self, u8 teamIdx, u8 mode) {
    u8 *p = (u8 *)self;
    if (mode == 0) {
        if (*(u32 *)(p + 0x9D8 + (u32)teamIdx * 4) == 0) {
            u8 *glob = (u8 *)g_pGameGlob;
            *(u32 *)(p + 0x9EC + (u32)teamIdx * 4) = *(u32 *)(glob + 0x2D534 + (u32)teamIdx * 0x38);
            *(u32 *)(p + 0x9FC + (u32)teamIdx * 4) = *(u32 *)(glob + 0x2D540 + (u32)teamIdx * 0x38);
            func_80060024(self, teamIdx);
            func_800642bc(self, teamIdx);
            func_80063784(self, teamIdx);
            func_80063d4c(self, teamIdx);
            func_80064c18(self, teamIdx);
            func_80064840(self, teamIdx);
        } else {
            func_80060024(self, teamIdx);
            u8 sub = p[0x9E8 + (u32)teamIdx];
            if (sub <= 2) {
                func_800642bc(self, teamIdx);
                func_80063784(self, teamIdx);
                func_80063d4c(self, teamIdx);
            } else if (sub > 0x15 && sub <= 0x24) {
                func_80063d4c(self, teamIdx);
                func_80064840(self, teamIdx);
                func_80063784(self, teamIdx);
                func_800642bc(self, teamIdx);
            } else {
                func_80063d4c(self, teamIdx);
                func_80063784(self, teamIdx);
                func_800642bc(self, teamIdx);
            }
            func_80064840(self, teamIdx);
            func_80064c18(self, teamIdx);
        }
    } else {
        func_80064f5c(self, teamIdx);
        func_8006512c(self, teamIdx);
        func_80065528(self, teamIdx);
    }
}

// 16. 0x80030380 (432 bytes)
void LoadObjectRenderInfo__12CEnvironmentUcPUcUc(void *self, u8 count, u8 *idList, u8 renderType) {
    u8 *p = (u8 *)self;
    u8 *dst;
    switch (renderType) {
        case 0:
            p[0x2015] = count;
            dst = p + 0x58B10;
            break;
        case 1:
            p[0x2016] = count;
            dst = p + 0x58F48;
            break;
        case 2:
            p[0x2017] = count;
            dst = p + 0x59380;
            break;
        case 3:
            p[0x2018] = count;
            dst = p + 0x5959C;
            break;
        case 4:
            p[0x2019] = count;
            dst = p + 0x597B8;
            break;
        default:
            return;
    }
    u8 *table = *(u8 **)(p + 0x58B0C);
    void *ctx = p + 0x20E8;
    for (u8 i = 0; i < count; i++) {
        u8 id = idList[i];
        u8 *entry = table + (u32)id * 0x88;
        dst[0x68] = id;
        *(void **)dst = (void *)PSR_ReturnGeometryFromID(ctx, (const char *)(u32)*(u32 *)entry);
        if (*(u32 *)(entry + 4) != 0) {
            *(void **)(dst + 4) = (void *)PSR_ReturnGeometryFromID(ctx, (const char *)(u32)*(u32 *)(entry + 4));
        } else {
            *(s32 *)(dst + 4) = -1;
        }
        u8 c0 = entry[0x80];
        for (u8 j = 0; j < c0; j++) {
            *(void **)(dst + 8 + (u32)j * 4) = (void *)PSR_ReturnGeometryFromID(ctx, (const char *)(u32)*(u32 *)(entry + 8 + (u32)j * 4));
        }
        u8 c1 = entry[0x81];
        for (u8 j = 0; j < c1; j++) {
            *(void **)(dst + 0x38 + (u32)j * 4) = (void *)PSR_ReturnGeometryFromID(ctx, (const char *)(u32)*(u32 *)(entry + 0x38 + (u32)j * 4));
        }
        dst += 0x6C;
    }
}

// ============================================================================
// Batch 17 Functions (16 functions)
// ============================================================================

extern u32 lbl_801740E0;
extern u8 lbl_80174030[];
extern u32 lbl_800FCCA8;
extern "C" void func_80029E1C(u32, u32);
extern "C" u32 TIME_GetElapsedGameTime__Fv(void);

// 1. 0x80029FF0 (12 bytes)
#ifndef WOTW_ENGINE_MODULE
u32 TIME_GetElapsedGameTime__Fv(void) {
    return lbl_801740E0;
}

// 2. 0x80029ED8 (16 bytes)
void ResetRoundTickCounter(void);
#ifndef WOTW_ENGINE_MODULE
void ResetRoundTickCounter(void) {
    lbl_801740E0 = 0;
}
#endif


// 3. 0x80029EE8 (32 bytes)
void TIME_ResetAll__Fv(void);
#ifndef WOTW_ENGINE_MODULE
void TIME_ResetAll__Fv(void) {
    ResetRoundTickCounter();
}
#endif

#endif

// 4. 0x80029EAC (44 bytes)
void func_80029EAC(void) {
    func_80029E1C(1, 0xFFFF);
}

// 5. 0x800297C4 (24 bytes)
u8 SAVE_GetUnlockedCharacter__FUc(u8 char_id);
#ifndef WOTW_FRONTEND_MODULE
u8 SAVE_GetUnlockedCharacter__FUc(u8 char_id) {
    return ((u8 *)lbl_80174030)[((u32)char_id << 4) + 0xF];
}
#endif

// 6. 0x8000F4B4 (20 bytes)
void APP_ResetTempMemHeap__Fv(void) {
    lbl_800FCCA8 = 0x12E5800;
}

// 7. 0x8006FA88 (8 bytes)
u32 TestIncidentalAICollision__10CKitchenSEP10COL_SPHEREP5Vec3F(void *self, void *sphere, void *vec) {
    return 0;
}

// 8. 0x80079634 (8 bytes)
u32 func_80079634(void) {
    return 0;
}

// 9. 0x8007963C (8 bytes)
u32 func_8007963C(void) {
    return 0;
}

// 10. 0x800101B8 (8 bytes)
void setGDS__9C2DSpriteP7PSR_GDS(void *self, void *gds) {
    *(void **)self = gds;
}

// 11. 0x800101C0 (8 bytes)
f32 func_800101C0(void *self) {
    return *(f32 *)((u8 *)self + 0x10);
}

// 12. 0x800101C8 (8 bytes)
f32 func_800101C8(void *self) {
    return *(f32 *)((u8 *)self + 0x14);
}

// 13. 0x8001083C (8 bytes)
void func_8001083C(void *self, u16 val) {
    *(u16 *)((u8 *)self + 0x88) = val;
}

// 14. 0x80010844 (8 bytes)
void func_80010844(void *self, u8 val) {
    *(u8 *)((u8 *)self + 0x8A) = val;
}

// 15. 0x8001084C (8 bytes)
void func_8001084C(void *self, u16 val) {
    *(u16 *)((u8 *)self + 0x7C) = val;
}

// 16. 0x80010854 (8 bytes)
void func_80010854(void *self, u32 val) {
    *(u32 *)((u8 *)self + 0x84) = val;
}

// ============================================================================
// Batch 18 Functions (16 functions)
// ============================================================================

// 1. 0x800091C8 (4 bytes)
__attribute__((naked)) void func_800091C8(void) { __asm__ volatile ("blr"); }

// 2. 0x8000D23C (4 bytes)
__attribute__((naked)) void func_8000D23C(void) { __asm__ volatile ("blr"); }

// 3. 0x8000D240 (4 bytes)
__attribute__((naked)) void func_8000D240(void) { __asm__ volatile ("blr"); }

// 4. 0x8000D244 (4 bytes)
__attribute__((naked)) void func_8000D244(void) { __asm__ volatile ("blr"); }

// 5. 0x8000F504 (4 bytes)
__attribute__((naked)) void func_8000F504(void) { __asm__ volatile ("blr"); }

// 6. 0x8000FC40 (4 bytes)
__attribute__((naked)) void func_8000FC40(void) { __asm__ volatile ("blr"); }

// 7. 0x80014540 (4 bytes)
__attribute__((naked)) void InitialiseMPEG__9CFrontEnd(void *self) { __asm__ volatile ("blr"); }

// 8. 0x80009F98 (8 bytes)
u32 func_80009F98(void) {
    return 2;
}

// 9. 0x8000A468 (8 bytes)
u8 func_8000A468(void *self) {
    return *(u8 *)((u8 *)self + 1);
}

// 10. 0x8000F518 (8 bytes)
u32 func_8000F518(void) {
    return 0;
}

// 11. 0x80012AC0 (8 bytes)
void func_80012AC0(void *self, u8 val) {
    *(u8 *)((u8 *)self + 0x8ED) = val;
}

// 12. 0x80012AC8 (8 bytes)
u8 func_80012AC8(void *self) {
    return *(u8 *)((u8 *)self + 0x8ED);
}

// 13. 0x80012B50 (8 bytes)
void func_80012B50(void *self, u8 val) {
    *(u8 *)((u8 *)self + 0x8EC) = val;
}

// 14. 0x8001598C (8 bytes)
void func_8001598C(void *self, u32 val);
#ifndef WOTW_FRONTEND_MODULE
void func_8001598C(void *self, u32 val) {
    *(u32 *)((u8 *)self + 0x258) = val;
}

// 15. 0x80015994 (8 bytes)
u32 func_80015994(void *self) {
    return *(u32 *)((u8 *)self + 0x5C);
}
#endif

// 16. 0x8002C028 (8 bytes)
void func_8002C028(void *self, u32 val) {
    *(u32 *)((u8 *)self + 0x250) = val;
}

// ============================================================================
// Batch 19 Functions (16 functions)
// ============================================================================

extern u32 lbl_800FC1E0;
extern u8 lbl_800FCCB0;
extern u32 lbl_801A5B18;
extern u8 lbl_80194BB9;

// 1. 0x800C71D8 (4 bytes)
__attribute__((naked)) void func_800C71D8(void) { __asm__ volatile ("blr"); }

// 2. 0x800C71E4 (4 bytes)
__attribute__((naked)) void func_800C71E4(void) { __asm__ volatile ("blr"); }

// 3. 0x800C7270 (4 bytes)
__attribute__((naked)) void func_800C7270(void) { __asm__ volatile ("blr"); }

// 4. 0x800C71DC (8 bytes)
u32 sceSifLoadModule(void) {
    return 0;
}

// 5. 0x800C71E8 (8 bytes)
u32 func_800C71E8(void) {
    return 0;
}

// 6. 0x800087C8 (12 bytes)
void func_800087C8(u32 val) {
    lbl_800FC1E0 = val;
}

// 7. 0x80009FA0 (12 bytes)
u32 func_80009FA0(void) {
    return 0xDEAD;
}

// 8. 0x8000FC34 (12 bytes)
void *func_8000FC34(void) {
    return &lbl_800FCCB0;
}

// 9. 0x800103C8 (12 bytes)
void func_800103C8(void *self) {
    *(u32 *)((u8 *)self + 0x28) = 0;
}

// 10. 0x800123A8 (12 bytes)
void func_800123A8(void *self) {
    *(u32 *)((u8 *)self + 0x73C) = 1;
}

// 11. 0x8002BD94 (12 bytes)
void func_8002BD94(void *self) {
    *(u8 *)((u8 *)self + 0x254) = 4;
}

// 12. 0x800091B8 (16 bytes)
void func_800091B8(void *self) {
    u8 *p = (u8 *)self;
    p[2] = 0;
    p[1] = 0;
}

// 13. 0x8000F508 (16 bytes)
void func_8000F508(void) {
    lbl_801A5B18 = 0;
}

// 14. 0x80009F80 (24 bytes)
void func_80009F80(void *self) {
    u32 *p = (u32 *)self;
    p[0] = 0;
    p[1] = 0;
    p[2] = 0;
    p[3] = 0;
}

// 15. 0x8000A470 (24 bytes)
u32 func_8000A470(void *self) {
    u8 *p = (u8 *)self;
    return p[0] >= p[1] ? 1 : 0;
}

// 16. 0x8000C6E4 (24 bytes)
u32 APP_AreWeInGameMode__Fv(void) {
    return (lbl_80194BB9 == 7);
}

// ============================================================================
// Batch 20 Functions (16 functions)
// ============================================================================

extern u16 lbl_80259CD8;
extern u32 lbl_80189DF0;
extern u32 lbl_80189DF4;
extern u32 lbl_80189DF8;
extern u8 lbl_80190848;
extern void *lbl_800FC218;
extern "C" u32 func_800B9F20(void);
extern "C" int sceClose(int file_descriptor);

// 1. 0x8009E36C (8 bytes)
u16 func_8009E36C(void) {
    return lbl_80259CD8;
}

// 2. 0x800C7274 (12 bytes)
void func_800C7274(u32 val) {
    lbl_80189DF0 = val;
}

// 3. 0x800C7280 (12 bytes)
void func_800C7280(u32 val) {
    lbl_80189DF4 = val;
}

// 4. 0x800C728C (12 bytes)
void func_800C728C(u32 val) {
    lbl_80189DF8 = val;
}

// 5. 0x800077D4 (28 bytes)
u8 func_800077D4(void *self, u32 x, u32 y) {
    u8 b = *(u8 *)((u8 *)self + 0x54 + x * 0x30 + y * 0x18);
    return b & 1;
}

// 6. 0x8000781C (28 bytes)
u8 func_8000781C(void *self, u32 x, u32 y) {
    u8 b = *(u8 *)((u8 *)self + 0x54 + x * 0x30 + y * 0x18);
    return (b >> 1) & 1;
}

// 7. 0x80007838 (28 bytes)
u8 func_80007838(void *self, u32 x, u32 y) {
    u8 b = *(u8 *)((u8 *)self + 0x54 + x * 0x30 + y * 0x18);
    return (b >> 7) & 1;
}

// 8. 0x80007854 (28 bytes)
u8 func_80007854(void *self, u32 x, u32 y) {
    u8 b = *(u8 *)((u8 *)self + 0x54 + x * 0x30 + y * 0x18);
    return (b >> 2) & 1;
}

// 9. 0x80007870 (28 bytes)
u8 func_80007870(void *self, u32 x, u32 y) {
    u8 b = *(u8 *)((u8 *)self + 0x54 + x * 0x30 + y * 0x18);
    return (b >> 3) & 1;
}

// 10. 0x8000788C (28 bytes)
u8 func_8000788C(void *self, u32 x, u32 y) {
    u8 b = *(u8 *)((u8 *)self + 0x54 + x * 0x30 + y * 0x18);
    return (b >> 5) & 1;
}

// 11. 0x800078A8 (28 bytes)
u8 func_800078A8(void *self, u32 x, u32 y) {
    u8 b = *(u8 *)((u8 *)self + 0x54 + x * 0x30 + y * 0x18);
    return (b >> 6) & 1;
}

// 12. 0x800078C4 (28 bytes)
u8 func_800078C4(void *self, u32 x, u32 y) {
    u8 b = *(u8 *)((u8 *)self + 0x54 + x * 0x30 + y * 0x18);
    return (b >> 4) & 1;
}

// 13. 0x80009664 (32 bytes)
u32 func_80009664(void) {
    return func_800B9F20();
}

// 14. 0x8000C684 (32 bytes)
int func_8000C684(int file_descriptor) {
    return sceClose(file_descriptor);
}

// 15. 0x8000916C (36 bytes)
void func_8000916C(void *self) {
    u8 *p = (u8 *)self;
    p[0] = 0;
    p[1] = 0;
    p[2] = 0;
    *(u32 *)(p + 4) = 0;
    *(u32 *)(p + 8) = 0;
}

// 16. 0x800091CC (36 bytes)
void func_800091CC(void *self) {
    *(void **)((u8 *)self + 4) = &lbl_80190848;
    *(u32 *)self = 0;
    lbl_800FC218 = self;
}

// ============================================================================
// Batch 21 Functions (16 functions)
// ============================================================================

extern u32 lbl_800FC1E8;
extern f32 lbl_800F1368;
extern u8 lbl_80190860;
extern "C" void func_800C7214(void *, u32);
extern "C" u32 func_800B9DFC(void);
extern "C" void func_80097A98(void);
extern "C" void func_800C7444(void *, u32);
extern "C" void func_800B425C(u32, u32);
extern "C" void func_800B42A4(u32, u32);
extern "C" void func_8009F708(void *, void *, void *);
extern "C" void func_800898C4(u32, void *);

// 1. 0x8000898C (20 bytes)
void func_8000898C(void *self, u32 val) {
    lbl_800FC1E8 -= val;
}

// 2. 0x80010E74 (20 bytes)
void func_80010E74(void *self, f32 val) {
    *(f32 *)((u8 *)self + 0x74) = val;
    *(f32 *)((u8 *)self + 0x78) = lbl_800F1368;
}

// 3. 0x800087B0 (24 bytes)
u32 func_800087B0(void) {
    return 0x3A40;
}

// 4. 0x80010E5C (24 bytes)
void func_80010E5C(void *self) {
    u8 *glob = (u8 *)g_pGameGlob;
    u8 *p = *(u8 **)(glob + 0x514);
    *(void **)((u8 *)self + 0x80) = p + 0x2568;
}

// 5. 0x80009D30 (36 bytes)
void func_80009D30(void *self) {
    func_800C7214(self, 6);
}

// 6. 0x8000FC44 (36 bytes)
void func_8000FC44(void) {
    func_800B9DFC();
    func_8000FC40();
}

// 7. 0x80010660 (36 bytes)
void func_80010660(void *self, const void *src) {
    const u32 *s = (const u32 *)src;
    u32 *d = (u32 *)((u8 *)self + 0x58);
    d[0] = s[0];
    d[1] = s[1];
    d[2] = s[2];
    d[3] = s[3];
}

// 8. 0x8006FA64 (36 bytes)
u32 GetSpecialAIInfo__10CKitchenSEP21AI_AVOIDANCE_INSTANCEPUc(void *self, void *avoidance, u8 *flags) {
    u8 val = *(u8 *)((u8 *)self + 8);
    if (val == 1 || val == 2) {
        *flags |= 1;
    }
    return 0;
}

// 9. 0x800C71F0 (36 bytes)
u32 sceGsSyncV(void) {
    func_80097A98();
    return 0;
}

// 10. 0x80009190 (40 bytes)
void func_80009190(void *self, u8 mask) {
    u8 *p = (u8 *)self;
    p[1] &= mask;
    p[2] &= mask;
    *(u32 *)(p + 4) = 0;
    p[0] = mask;
}

// 11. 0x8000A074 (40 bytes)
void func_8000A074(void *self) {
    u8 *p = (u8 *)self;
    *(void **)(p + 8) = &lbl_80190860;
    p[1] = 0;
    *(u32 *)(p + 4) = 0;
    p[0] = 0;
}

// 12. 0x8000C620 (40 bytes)
void func_8000C620(void *self) {
    func_800C7444(self, 1);
}

// 13. 0x80010378 (40 bytes)
void func_80010378(void *self) {
    u32 *p = (u32 *)self;
    func_800B425C(p[1], p[0]);
}

// 14. 0x800103A0 (40 bytes)
void func_800103A0(void *self) {
    u32 *p = (u32 *)self;
    func_800B42A4(p[1], p[0]);
}

// 15. 0x8009FC98 (40 bytes)
void func_8009FC98(void *arg1, void *arg2) {
    u32 local_buf[2];
    func_8009F708(arg1, local_buf, arg2);
}

// 16. 0x800C6FC8 (40 bytes)
void func_800C6FC8(void *arg) {
    func_800898C4(0, arg);
}

// ============================================================================
// Batch 22: Smallest Clean Stubs / Functions (16 functions, 64 bytes total)
// ============================================================================

// 1. 0x800AC010 (4 bytes)
__attribute__((naked)) void DBClose(void) { __asm__ volatile ("blr"); }

// 2. 0x800AC014 (4 bytes)
__attribute__((naked)) void DBOpen(void) { __asm__ volatile ("blr"); }

// 3. 0x800AE7A4 (4 bytes)
__attribute__((naked)) void func_800AE7A4(void) { __asm__ volatile ("blr"); }

// 4. 0x800AECAC (4 bytes)
__attribute__((naked)) void func_800AECAC(void) { __asm__ volatile ("blr"); }

// 5. 0x800AEE8C (4 bytes)
__attribute__((naked)) void func_800AEE8C(void) { __asm__ volatile ("blr"); }

// 6. 0x800B6AA0 (4 bytes)
__attribute__((naked)) void PSR_SetFieldBlendLevel(void) { __asm__ volatile ("blr"); }

// 7. 0x800B6AA4 (4 bytes)
__attribute__((naked)) void PSR_SetBlackAsAlpha(void) { __asm__ volatile ("blr"); }

// 8. 0x800B6D84 (4 bytes)
__attribute__((naked)) void func_800B6D84(void) { __asm__ volatile ("blr"); }

// 9. 0x800B6D88 (4 bytes)
__attribute__((naked)) void PSR_SFX_SetDebugConsole(void) { __asm__ volatile ("blr"); }

// 10. 0x800B6DB4 (4 bytes)
__attribute__((naked)) void func_800B6DB4(void) { __asm__ volatile ("blr"); }

// 11. 0x800B6DC0 (4 bytes)
__attribute__((naked)) void func_800B6DC0(void) { __asm__ volatile ("blr"); }

// 12. 0x800B6DC4 (4 bytes)
__attribute__((naked)) void func_800B6DC4(void) { __asm__ volatile ("blr"); }

// 13. 0x800B9D18 (4 bytes)
__attribute__((naked)) void PSR_FlipBuffers(void) { __asm__ volatile ("blr"); }

// 14. 0x800BBCCC (4 bytes)
__attribute__((naked)) void func_800BBCCC(void) { __asm__ volatile ("blr"); }

// 15. 0x800BBCE4 (4 bytes)
__attribute__((naked)) void func_800BBCE4(void) { __asm__ volatile ("blr"); }

// 16. 0x800BF4C0 (4 bytes)
__attribute__((naked)) void func_800BF4C0(void) { __asm__ volatile ("blr"); }

// ============================================================================
// Batch 23: Smallest Clean Stubs / Logic (16 functions, 144 bytes total)
// ============================================================================

// 1. 0x800C0368 (4 bytes)
__attribute__((naked)) void func_800C0368(void) { __asm__ volatile ("blr"); }

// 2. 0x800C10AC (4 bytes)
__attribute__((naked)) void func_800C10AC(void) { __asm__ volatile ("blr"); }

// 3. 0x800C57BC (4 bytes)
__attribute__((naked)) void func_800C57BC(void) { __asm__ volatile ("blr"); }

// 4. 0x800CB15C (4 bytes)
__attribute__((naked)) void func_800CB15C(void) { __asm__ volatile ("blr"); }

// 5. 0x800CBDB0 (4 bytes)
__attribute__((naked)) void func_800CBDB0(void) { __asm__ volatile ("blr"); }

// 6. 0x800CCA60 (4 bytes)
__attribute__((naked)) void func_800CCA60(void) { __asm__ volatile ("blr"); }

// 7. 0x800CDC58 (4 bytes)
__attribute__((naked)) void func_800CDC58(void) { __asm__ volatile ("blr"); }

// 8. 0x8008005C (8 bytes)
s32 func_8008005C(void) {
    return -1;
}

// 9. 0x800AF424 (8 bytes)
u16 func_800AF424(void *self) {
    return *(u16 *)((u8 *)self + 0x32);
}

// 10. 0x800B6A90 (8 bytes)
u32 func_800B6A90(void);
#ifndef WOTW_ENGINE_MODULE
u32 func_800B6A90(void) {
    return 0x280;
}
#endif


// 11. 0x800B6A98 (8 bytes)
u32 func_800B6A98(void);
#ifndef WOTW_ENGINE_MODULE
u32 func_800B6A98(void) {
    return 0x1C0;
}
#endif


// 12. 0x800B6DAC (8 bytes)
u32 func_800B6DAC(void) {
    return 0;
}

// 13. 0x800B6DB8 (8 bytes)
u32 func_800B6DB8(void) {
    return 0;
}

// 14. 0x800D01DC (20 bytes)
void func_800D01DC(void *self) {
    u32 *p = (u32 *)self;
    p[1] = 9;
    p[2] = 0;
}

// 0x800D0144 (112 bytes): initialize a frontend widget state record.
// The original loads 2^52 and subtracts the same DOL constant, yielding 0.0f
// for the four coordinate fields. Keep the remaining fields at their observed
// byte values so padding and adjacent halfwords are explicit.
void func_800D0144(void *self) {
    u8 *bytes = (u8 *)self;
    *(u32 *)(bytes + 0x04) = 1;
    *(u32 *)(bytes + 0x08) = 0;
    *(u32 *)(bytes + 0x0C) = 0;
    *(u32 *)(bytes + 0x10) = 0;
    *(u32 *)(bytes + 0x14) = 0;
    *(u32 *)(bytes + 0x18) = 0;
    bytes[0x1C] = 0x40;
    bytes[0x1D] = 0x7F;
    bytes[0x1E] = 1;
    *(u16 *)(bytes + 0x20) = 0;
    *(u16 *)(bytes + 0x22) = 0;
    *(u32 *)(bytes + 0x24) = 0x3F800000;
    *(u32 *)(bytes + 0x28) = 0xFC400000;
}

// 15. 0x800D01F0 (20 bytes)
void func_800D01F0(void *self) {
    u32 *p = (u32 *)self;
    p[1] = 10;
    p[2] = 0;
}

// 16. 0x800B27B0 (32 bytes)
s32 func_800B27B0(s32 val);
#ifndef WOTW_ENGINE_MODULE
s32 func_800B27B0(s32 val) {
    s32 count = -1;
    if (val != 0) {
        do {
            count++;
            val >>= 1;
        } while (val != 0);
    }
    return count;
}
#endif


// ============================================================================
// Batch 24: PPC Hardware & SPR Functions (16 functions, 128 bytes total)
// ============================================================================

// 1. 0x80088414 (8 bytes)
__attribute__((naked)) void func_80088414(u32 val) { __asm__ volatile ("mtspr 952,  3\n\tblr"); }

// 2. 0x8008841C (8 bytes)
__attribute__((naked)) void func_8008841C(u32 val) { __asm__ volatile ("mtspr 956,  3\n\tblr"); }

// 3. 0x80088424 (8 bytes)
__attribute__((naked)) void func_80088424(u32 val) { __asm__ volatile ("mtspr 953,  3\n\tblr"); }

// 4. 0x8008842C (8 bytes)
__attribute__((naked)) void func_8008842C(u32 val) { __asm__ volatile ("mtspr 954,  3\n\tblr"); }

// 5. 0x80088434 (8 bytes)
__attribute__((naked)) void func_80088434(u32 val) { __asm__ volatile ("mtspr 957,  3\n\tblr"); }

// 6. 0x8008843C (8 bytes)
__attribute__((naked)) void func_8008843C(u32 val) { __asm__ volatile ("mtspr 958,  3\n\tblr"); }

// 7. 0x800883C0 (8 bytes)
__attribute__((naked)) u32 PPCMfmsr(void) { __asm__ volatile ("mfmsr  3\n\tblr"); }

// 8. 0x800883D0 (8 bytes)
__attribute__((naked)) u32 PPCMfhid0(void) { __asm__ volatile ("mfspr  3, 1008\n\tblr"); }

// 9. 0x800883D8 (8 bytes)
__attribute__((naked)) void PPCMthid0(u32 val) { __asm__ volatile ("mtspr 1008,  3\n\tblr"); }

// 10. 0x800883E0 (8 bytes)
__attribute__((naked)) u32 PPCMfl2cr(void) { __asm__ volatile ("mfspr  3, 1017\n\tblr"); }

// 11. 0x800883F0 (8 bytes)
__attribute__((naked)) void PPCMtdec(u32 val) { __asm__ volatile ("mtspr 22,  3\n\tblr"); }

// 12. 0x8008848C (8 bytes)
__attribute__((naked)) u32 PPCMfhid2(void) { __asm__ volatile ("mfspr  3, 920\n\tblr"); }

// 13. 0x80088494 (8 bytes)
__attribute__((naked)) void PPCMthid2(u32 val) { __asm__ volatile ("mtspr 920,  3\n\tblr"); }

// 14. 0x8008849C (8 bytes)
__attribute__((naked)) void PPCMtwpar(u32 val) { __asm__ volatile ("mtspr 921,  3\n\tblr"); }

// 15. 0x800884CC (8 bytes)
__attribute__((naked)) void PPCSetFpNonIEEEMode(void) { __asm__ volatile ("mtfsb1 29\n\tblr"); }

extern "C" void func_800C7818(void);

// 16. 0x800C7868 (32 bytes)
void func_800C7868(void) {
    func_800C7818();
}

// ============================================================================
// Batch 25: Logic, Math & Fast Forwarders (16 functions, 508 bytes total)
// ============================================================================

// 1. 0x800814C8 (36 bytes)
f32 func_800814C8(f32 val) {
    u32 bits = *(u32 *)&val;
    bits &= 0x7FFFFFFF;
    return *(f32 *)&bits;
}

// 2. 0x8007C24C (40 bytes)
void func_8007C24C(void *dst, void *src) {
    u32 *d = (u32 *)dst;
    u32 *s = (u32 *)src;
    u32 ptr = s[0];
    d[0] = ptr;
    d[1] = s[1];
    if (ptr != 0) {
        *(u32 *)(ptr + 0x44) += 1;
    }
}

// 3. 0x8007C2F0 (36 bytes)
void musunk_FUN_8007c2f0(void *handle) {
    u32 ptr = *(u32 *)handle;
    if (ptr != 0) {
        *(u32 *)(ptr + 0x44) -= 1;
        *(u32 *)handle = 0;
    }
}

// 4. 0x800C5A54 (36 bytes)
void func_800C5A54(void *self, f32 f1, f32 f2, f32 f3, f32 f4) {
    if (self == 0) return;
    u8 *p = (u8 *)self;
    *(f32 *)(p + 0x30) = f1;
    *(u32 *)(p + 0x34) = 1;
    *(f32 *)(p + 0x2C) = f2;
    *(f32 *)(p + 0x24) = f4;
    *(f32 *)(p + 0x28) = f3;
}

extern "C" void func_800BB1E8(void);
// 5. 0x800BB340 (32 bytes)
void func_800BB340(void) {
    func_800BB1E8();
}

extern "C" void func_800C0300(void);
// 6. 0x800BCF9C (32 bytes)
void func_800BCF9C(void) {
    func_800C0300();
}

extern "C" void func_800BFF70(void);
// 7. 0x800BF40C (32 bytes)
void func_800BF40C(void) {
    func_800BFF70();
}

extern "C" void func_800BFF34(void);
// 8. 0x800BF42C (32 bytes)
void func_800BF42C(void) {
    func_800BFF34();
}

extern "C" void func_800BFFC4(void);
// 9. 0x800BF44C (32 bytes)
void func_800BF44C(void) {
    func_800BFFC4();
}

extern "C" void func_800C10D0(void);
// 10. 0x800C10B0 (32 bytes)
void func_800C10B0(void) {
    func_800C10D0();
}

extern "C" void func_800B5B6C(void);
// 11. 0x800B5CF8 (32 bytes)
#ifndef WOTW_ENGINE_MODULE
void func_800B5CF8(void) {
    func_800B5B6C();
}
#else
void func_800B5CF8(void);
#endif

extern "C" void func_800B5BCC(void);
// 12. 0x800B5D18 (32 bytes)
#ifndef WOTW_ENGINE_MODULE
void func_800B5D18(void) {
    func_800B5BCC();
}
#else
void func_800B5D18(void);
#endif

extern "C" void func_800B5C08(void);
// 13. 0x800B5D38 (32 bytes)
#ifndef WOTW_ENGINE_MODULE
void func_800B5D38(void) {
    func_800B5C08();
}
#else
void func_800B5D38(void);
#endif

// 14. 0x8008E860 (8 bytes)
__attribute__((naked)) u32 OSGetTick(void) { __asm__ volatile (".long 0x7c6c42e6\n\tblr"); }

extern "C" void *func_8000F31C(u32, u32, u32);
// 15. 0x8000F3B8 (36 bytes)
void *APP_Malloc__FUiUiUi(u32 size, u32 align, u32 unused) {
    return func_8000F31C(size, align, 0);
}

// 16. 0x800AE1A4 (40 bytes)
void func_800AE1A4(void *arg, u32 flags) {
    if ((flags & 1) != 0) {
        func_800C6FC8(arg);
    }
}

// ============================================================================
// Batch 26: Character Frames, DSP Queues & Hardware Time (16 functions, 308 bytes total)
// ============================================================================

// 1. 0x8007C9BC (20 bytes)
void func_8007C9BC(void *self) {
    u32 *sub = *(u32 **)((u8 *)self + 4);
    sub[1] += 1;
}

// 2. 0x8007C9D0 (20 bytes)
void func_8007C9D0(void *self) {
    u32 *sub = *(u32 **)((u8 *)self + 4);
    sub[1] -= 1;
}

// 3. 0x800C5A78 (20 bytes)
void func_800C5A78(void *self, u32 val) {
    if (self == 0) return;
    *(u32 *)((u8 *)self + 0x50) = val << 16;
}

// 4. 0x800D01B4 (20 bytes)
void func_800D01B4(void *self) {
    u32 *p = (u32 *)self;
    p[1] = 5;
    p[2] = 0;
}

// 5. 0x800D01C8 (20 bytes)
void func_800D01C8(void *self) {
    u32 *p = (u32 *)self;
    p[1] = 8;
    p[2] = 0;
}

// 6. 0x800D04EC (16 bytes)
void func_800D04EC(void *list, void *node) {
    u32 head = *(u32 *)((u8 *)list + 0x10);
    *(u32 *)node = head;
    *(u32 *)((u8 *)list + 0x10) = (u32)node;
}

// 7. 0x8008CFE8 (16 bytes)
void OSInitThreadQueue(void *queue);
#ifndef WOTW_ENGINE_MODULE
void OSInitThreadQueue(void *queue) {
    u32 *p = (u32 *)queue;
    p[0] = 0;
    p[1] = 0;
}
#endif


// 8. 0x80089E0C (16 bytes)
void ICFlashInvalidate(void) {
    u32 hid0;
    asm volatile("mfspr %0, 0x3f0" : "=r"(hid0));
    hid0 |= 0x800;
    asm volatile("mtspr 0x3f0, %0" : : "r"(hid0));
}

// 9. 0x80089CE0 (20 bytes)
void DCEnable(void) {
    u32 hid0;
    asm volatile("sync");
    asm volatile("mfspr %0, 0x3f0" : "=r"(hid0));
    hid0 |= 0x4000;
    asm volatile("mtspr 0x3f0, %0" : : "r"(hid0));
}

// 10. 0x80089E1C (20 bytes)
void ICEnable(void) {
    u32 hid0;
    asm volatile("isync");
    asm volatile("mfspr %0, 0x3f0" : "=r"(hid0));
    hid0 |= 0x8000;
    asm volatile("mtspr 0x3f0, %0" : : "r"(hid0));
}

// 11. 0x800B8518 (12 bytes)
void *func_800B8518(void);
#ifndef WOTW_ENGINE_MODULE
void *func_800B8518(void) {
    return (void *)0x801F7C10;
}
#endif


extern u32 lbl_802594E0;
// 12. 0x80089940 (16 bytes)
u32 OSSetCurrentHeap(u32 heap);
#ifndef WOTW_ENGINE_MODULE
u32 OSSetCurrentHeap(u32 heap) {
    u32 old = lbl_802594E0;
    lbl_802594E0 = heap;
    return old;
}
#endif


// 13. 0x8008E848 (24 bytes)
u64 OSGetTime(void) {
    u32 tb_hi, tb_lo, tb_hi2;
    do {
        asm volatile("mftbu %0" : "=r"(tb_hi));
        asm volatile("mftb %0" : "=r"(tb_lo));
        asm volatile("mftbu %0" : "=r"(tb_hi2));
    } while (tb_hi != tb_hi2);
    return ((u64)tb_hi << 32) | tb_lo;
}

// 14. 0x800BBCD0 (20 bytes)
void *func_800BBCD0(u32 idx) {
    return (void *)(0x801F91E0 + idx * 12);
}

// 15. 0x80088F80 (20 bytes)
u32 __OSGetDIConfig(void);
#ifndef WOTW_ENGINE_MODULE
u32 __OSGetDIConfig(void) {
    return *(volatile u32 *)0xCC006024 & 0xFF;
}
#endif


// 16. 0x800AF400 (36 bytes)
#ifndef WOTW_ENGINE_MODULE
u16 CHR_ReturnNumberOfFrames(void *charInfo, u32 animIdx) {
    u8 *pAnimTable = *(u8 **)((u8 *)charInfo + 0x38);
    if (pAnimTable == 0) return 0;
    return *(u16 *)(pAnimTable + animIdx * 16 + 4);
}
#endif

// ============================================================================
// BATCH 27 FUNCTIONS (16 functions)
// ============================================================================

// 1. 0x800883C8 (8 bytes)
__attribute__((naked)) void PPCMtmsr(u32 val) { __asm__ volatile ("mtmsr  3\n\tblr"); }

// 2. 0x80085E08 (12 bytes)
void *func_80085E08(void) {
    return (void *)0x800F6EE4;
}

// 3. 0x80089A2C (8 bytes)
void *OSGetArenaHi(void);
#ifndef WOTW_ENGINE_MODULE
void *OSGetArenaHi(void) {
    return *(void **)0x802599F8;
}
#endif


// 4. 0x80089A34 (8 bytes)
void *OSGetArenaLo(void);
#ifndef WOTW_ENGINE_MODULE
void *OSGetArenaLo(void) {
    return *(void **)0x802594E8;
}
#endif


// 5. 0x80089A3C (8 bytes)
void OSSetArenaHi(void *hi);
#ifndef WOTW_ENGINE_MODULE
void OSSetArenaHi(void *hi) {
    *(void **)0x802599F8 = hi;
}
#endif


// 6. 0x80089A44 (8 bytes)
void OSSetArenaLo(void *lo);
#ifndef WOTW_ENGINE_MODULE
void OSSetArenaLo(void *lo) {
    *(void **)0x802594E8 = lo;
}
#endif


// 7. 0x800CAA44 (8 bytes)
u32 func_800CAA44(void) {
    return *(u32 *)0x80259E08;
}

// 8. 0x800CBE48 (8 bytes)
u32 func_800CBE48(void) {
    return *(u32 *)0x80259E80;
}

// 9. 0x800CCFF0 (8 bytes)
u32 func_800CCFF0(void) {
    return *(u32 *)0x80259E78;
}

// 10. 0x800CCFF8 (8 bytes)
u32 func_800CCFF8(void) {
    return *(u32 *)0x80259E7C;
}

// 11. 0x800CDC5C (8 bytes)
void func_800CDC5C(u32 val) {
    *(u32 *)0x80259EA0 = val;
}

// 12. 0x800CDC64 (8 bytes)
u32 func_800CDC64(void) {
    return *(u32 *)0x80259EA0;
}

// 13. 0x800D0764 (8 bytes)
void func_800D0764(f32 val) {
    *(f32 *)0x80259EB0 = val;
}

// 14. 0x800D076C (8 bytes)
void func_800D076C(f32 val) {
    *(f32 *)0x80259EB4 = val;
}

// 15. 0x800D0A90 (8 bytes)
u32 func_800D0A90(void) {
    return *(u32 *)0x80259EB8;
}

// 16. 0x800CAA38 (12 bytes)
void func_800CAA38(u32 a, u32 b) {
    *(u32 *)0x80259DC8 = a;
    *(u32 *)0x80259DD0 = b;
}

// ============================================================================
// BATCH 28 FUNCTIONS (16 functions)
// ============================================================================

// 1. 0x8008A3F4 (12 bytes)
void *OSGetCurrentContext(void);
#ifndef WOTW_ENGINE_MODULE
void *OSGetCurrentContext(void) {
    return *(void **)0x800000D4;
}
#endif


// 2. 0x8008CFF8 (12 bytes)
void *OSGetCurrentThread(void);
#ifndef WOTW_ENGINE_MODULE
void *OSGetCurrentThread(void) {
    return *(void **)0x800000E4;
}
#endif


// 3. 0x800B3F1C (12 bytes)
void func_800B3F1C(f32 val);
#ifndef WOTW_ENGINE_MODULE
void func_800B3F1C(f32 val) {
    *(f32 *)0x801886B4 = val;
}
#endif


// 4. 0x800B3F28 (12 bytes)
f32 func_800B3F28(void);
#ifndef WOTW_ENGINE_MODULE
f32 func_800B3F28(void) {
    return *(f32 *)0x801886B4;
}
#endif


// 5. 0x800B3F48 (12 bytes)
u32 func_800B3F48(void);
#ifndef WOTW_ENGINE_MODULE
u32 func_800B3F48(void) {
    return *(u32 *)0x801886B0;
}
#endif


// 6. 0x800B4B5C (12 bytes)
void func_800B4B5C(u32 val);
#ifndef WOTW_ENGINE_MODULE
void func_800B4B5C(u32 val) {
    *(u32 *)0x801886C4 = val;
}
#endif


// 7. 0x800B4B68 (12 bytes)
u32 func_800B4B68(void);
#ifndef WOTW_ENGINE_MODULE
u32 func_800B4B68(void) {
    return *(u32 *)0x801886C4;
}
#endif


// 8. 0x800B5598 (12 bytes)
void PSR_SetCurrentBackgroundTexture(void *tex);
#ifndef WOTW_ENGINE_MODULE
void PSR_SetCurrentBackgroundTexture(void *tex) {
    *(void **)0x80188728 = tex;
}
#endif


// 9. 0x800B5D58 (12 bytes)
#ifndef WOTW_ENGINE_MODULE
void PSR_SetCurrentLightingEnv(void *env) {
    *(void **)0x80188730 = env;
}
#else
void PSR_SetCurrentLightingEnv(void *env);
#endif

// 10. 0x800B65EC (12 bytes)
u32 func_800B65EC(void);
#ifndef WOTW_ENGINE_MODULE
u32 func_800B65EC(void) {
    return *(u32 *)0x80188760;
}
#endif


// 11. 0x800B6E08 (12 bytes)
#ifndef WOTW_ENGINE_MODULE
u32 func_800B6E08(void) {
    return *(u32 *)0x801887C8;
}

// 12. 0x800B7F78 (12 bytes)
void func_800B7F78(u32 val);
#ifndef WOTW_ENGINE_MODULE
void func_800B7F78(u32 val) {
    *(u32 *)0x801887E0 = val;
}
#endif

#endif

// 13. 0x800B82F8 (12 bytes)
u32 func_800B82F8(void);
#ifndef WOTW_ENGINE_MODULE
u32 func_800B82F8(void) {
    return *(u32 *)0x801F7A68;
}
#endif


// 14. 0x800B9DFC (12 bytes)
#ifndef WOTW_ENGINE_MODULE
u32 func_800B9DFC(void) {
    return *(u32 *)0x80188770;
}

// 15. 0x800B9E74 (12 bytes)
void PSR_RegisterMalloc(void *fn) {
    *(void **)0x8018887C = fn;
}

// 16. 0x800B9F20 (12 bytes)
u32 func_800B9F20(void) {
    return *(u32 *)0x801F7D60;
}
#endif

// ============================================================================
// BATCH 29 FUNCTIONS (16 functions)
// ============================================================================

// 1. 0x800BA0B0 (12 bytes)
void PSR_SetShadowVolumeMode(u32 mode);
#ifndef WOTW_ENGINE_MODULE
void PSR_SetShadowVolumeMode(u32 mode) {
    *(u32 *)0x80188970 = mode;
}
#endif


// 2. 0x800CB980 (12 bytes)
void *func_800CB980(void) {
    return (void *)0x80231D40;
}

// 3. 0x800CC814 (12 bytes)
void *func_800CC814(void) {
    return (void *)0x80231D80;
}

// 4. 0x80089018 (16 bytes)
void OSCreateAlarm(void *alarm);
#ifndef WOTW_ENGINE_MODULE
void OSCreateAlarm(void *alarm) {
    ((u32 *)alarm)[0] = 0;
    ((u32 *)alarm)[1] = 0;
}
#endif


// 5. 0x800B5AF4 (16 bytes)
#ifndef WOTW_ENGINE_MODULE
void func_800B5AF4(void) {
    *(u32 *)0x80188734 = 0;
}
#else
void func_800B5AF4(void);
#endif

// 6. 0x800C78A8 (16 bytes)
u32 func_800C78A8(u32 dummy, void *ptr) {
    *(u32 *)((u8 *)ptr + 4) = 0x2000;
    return 0;
}

// 7. 0x800CA694 (16 bytes)
void func_800CA694(void) {
    *(u32 *)0x80259DC8 = 0;
    *(u32 *)0x80259DCC = 0;
}

// 8. 0x800B3F34 (20 bytes)
u32 func_800B3F34(u32 val);
#ifndef WOTW_ENGINE_MODULE
u32 func_800B3F34(u32 val) {
    u32 old = *(u32 *)0x801886B0;
    *(u32 *)0x801886B0 = val;
    return old;
}
#endif


// 9. 0x800B82E4 (20 bytes)
u32 func_800B82E4(u32 idx);
#ifndef WOTW_ENGINE_MODULE
u32 func_800B82E4(u32 idx) {
    return ((u32 *)0x80188810)[idx];
}
#endif


// 10. 0x800C4C70 (20 bytes)
u32 func_800C4C70(void) {
    u32 *p = (u32 *)0x80259794;
    u32 val = *p + 1;
    *p = val;
    return val;
}

// 11. 0x800CB160 (20 bytes)
void func_800CB160(u32 val) {
    u32 *p = (u32 *)0x80259E10;
    if (*p != val) {
        *p = val;
    }
}

// 12. 0x800CA0C0 (24 bytes)
u32 func_800CA0C0(u32 idx) {
    return ((u32 *)0x80229E90)[idx];
}

// 13. 0x800C2A4C (24 bytes)
void func_800C2A4C(void) {
    *(u32 *)0x8025977C = 0;
    *(u32 *)0x80259780 = 1;
    *(u32 *)0x80259770 = 0;
}

// 14. 0x80088E24 (20 bytes)
void *__OSGetExceptionHandler(u8 type);
#ifndef WOTW_ENGINE_MODULE
void *__OSGetExceptionHandler(u8 type) {
    void **table = *(void ***)0x802599C4;
    return table[type];
}
#endif


// 15. 0x80088E08 (28 bytes)
void *__OSSetExceptionHandler(u8 type, void *handler);
#ifndef WOTW_ENGINE_MODULE
void *__OSSetExceptionHandler(u8 type, void *handler) {
    void **table = *(void ***)0x802599C4;
    void *old = table[type];
    table[type] = handler;
    return old;
}
#endif


// 16. 0x80092890 (28 bytes)
u32 __DBIsExceptionMarked(u8 type) {
    u32 *ptr = *(u32 **)0x80259A98;
    return ptr[1] & (1U << type);
}

// ============================================================================
// BATCH 30 FUNCTIONS (16 functions)
// ============================================================================

// 1. 0x8008CA7C (16 bytes)
u32 __OSSyncSram(void) {
    return *(u32 *)0x801ED6EC;
}

// 2. 0x80091AEC (16 bytes)
void SITransferCommands(void);
#ifndef WOTW_ENGINE_MODULE
void SITransferCommands(void) {
    *(u32 *)0xCC006438 = 0x80000000;
}
#endif


// 3. 0x800CA2D4 (16 bytes)
void func_800CA2D4(void *node) {
    *(void **)((u8 *)node + 8) = *(void **)0x80259DC0;
    *(void **)0x80259DC0 = node;
}

// 4. 0x800D0980 (16 bytes)
u32 DSPCheckMailToDSP(void);
#ifndef WOTW_ENGINE_MODULE
u32 DSPCheckMailToDSP(void) {
    return (*(u16 *)0xCC005000 >> 15) & 1;
}
#endif


// 5. 0x800D0990 (16 bytes)
u32 func_800D0990(void);
#ifndef WOTW_ENGINE_MODULE
u32 func_800D0990(void) {
    return (*(u16 *)0xCC005004 >> 15) & 1;
}
#endif


// 6. 0x8007FACC (20 bytes)
u32 func_8007FACC(void) {
    u32 val = *(u32 *)0xCC006828 & 5;
    *(u32 *)0xCC006828 = val;
    return val;
}

// 7. 0x8008B0C8 (20 bytes)
void *__OSGetInterruptHandler(s16 idx);
#ifndef WOTW_ENGINE_MODULE
void *__OSGetInterruptHandler(s16 idx) {
    void **table = *(void ***)0x80259A00;
    return table[idx];
}
#endif


// 8. 0x80091AD8 (20 bytes)
void SISetCommand(s32 chan, u32 cmd);
#ifndef WOTW_ENGINE_MODULE
void SISetCommand(s32 chan, u32 cmd) {
    *(u32 *)(0xCC006400 + chan * 12) = cmd;
}
#endif


// 9. 0x800D09B8 (20 bytes)
void DSPSendMailToDSP(u32 mail);
#ifndef WOTW_ENGINE_MODULE
void DSPSendMailToDSP(u32 mail) {
    *(u16 *)0xCC005000 = (u16)(mail >> 16);
    *(u16 *)0xCC005002 = (u16)mail;
}
#endif


// 10. 0x800D09A0 (24 bytes)
u32 DSPReadMailFromDSP(void);
#ifndef WOTW_ENGINE_MODULE
u32 DSPReadMailFromDSP(void) {
    u32 hi = *(u16 *)0xCC005004;
    u32 lo = *(u16 *)0xCC005006;
    return (hi << 16) | lo;
}
#endif


// 11. 0x8008B0AC (28 bytes)
void *__OSSetInterruptHandler(s16 idx, void *handler);
#ifndef WOTW_ENGINE_MODULE
void *__OSSetInterruptHandler(s16 idx, void *handler) {
    void **table = *(void ***)0x80259A00;
    void *old = table[idx];
    table[idx] = handler;
    return old;
}
#endif


// 12. 0x800B654C (28 bytes)
void func_800B654C(u32 *a, u32 *b);
#ifndef WOTW_ENGINE_MODULE
void func_800B654C(u32 *a, u32 *b) {
    *a = *(u32 *)0x80188770;
    *b = *(u32 *)0x8018876C;
}
#endif


// 13. 0x800C7CB4 (28 bytes)
u32 func_800C7CB4(u32 id) {
    if (((u8 *)0x800F6CA1)[id] & 1) {
        return id + 0x20;
    }
    return id;
}

// 14. 0x800CA2E4 (28 bytes)
void *func_800CA2E4(void) {
    void *head = *(void **)0x80259DC0;
    if (head) {
        *(void **)0x80259DC0 = *(void **)((u8 *)head + 8);
    }
    return head;
}

// 15. 0x80090EA8 (32 bytes)
u32 func_80090EA8(void) {
    return *(s32 *)0x80185D2C != -1;
}

// 16. 0x800CA6F8 (28 bytes)
void func_800CA6F8(void **out) {
    u32 idx = *(u32 *)0x80259DEC;
    *out = (void *)(0x80229FA0 + idx * 0x780);
}

// ============================================================================
// BATCH 31 FUNCTIONS (16 functions)
// ============================================================================

// 1. 0x800CA7A8 (28 bytes)
void func_800CA7A8(void **out) {
    u32 idx = *(u32 *)0x80259DEC;
    *out = (void *)(0x8022B620 + idx * 0x780);
}

// 2. 0x800CA7C4 (28 bytes)
void func_800CA7C4(void **out) {
    u32 idx = *(u32 *)0x80259DF0;
    *out = (void *)(0x8022B620 + idx * 0x780);
}

// 3. 0x800CA7E0 (28 bytes)
void func_800CA7E0(void **out) {
    u32 idx = *(u32 *)0x80259DF4;
    *out = (void *)(0x8022B620 + idx * 0x780);
}

// 4. 0x800CEC8C (28 bytes)
u32 func_800CEC8C(void *arg) {
    u32 idx = *(u32 *)((u8 *)arg + 0x18);
    return *(u32 *)(0x80243580 + idx * 0x60 + 0x1C);
}

// 5. 0x80080D6C (32 bytes)
void func_80080D6C(s32 val) {
    if (val == -0x8000) {
        *(u32 *)0x80183D00 = (u32)val;
        *(u32 *)0x80183A3C = 0;
    }
}

// 6. 0x800C9C24 (32 bytes)
void func_800C9C24(void *node, u32 a, u32 c) {
    if (node) {
        *(u32 *)((u8 *)node + 8) = c;
        *(u32 *)node = a;
        *(u32 *)((u8 *)node + 4) = 0x80191B78;
    }
}

// 7. 0x800CA2B4 (32 bytes)
void func_800CA2B4(void *node) {
    u32 *head_ptr = (u32 *)0x80229E90;
    *(u32 *)node = *head_ptr;
    *head_ptr = (u32)node;
    *(u32 *)((u8 *)node + 0xC) = 0;
}

// 8. 0x800CA6D8 (32 bytes)
void func_800CA6D8(void **out) {
    u32 idx = *(u32 *)0x80259DE8;
    *out = (void *)(0x8022B620 + idx * 0x780 + 0x500);
}

// 9. 0x800CA714 (32 bytes)
void func_800CA714(void **out) {
    u32 idx = *(u32 *)0x80259DEC;
    *out = (void *)(0x80229FA0 + idx * 0x780 + 0x280);
}

// 10. 0x800CA734 (32 bytes)
void func_800CA734(void **out) {
    u32 idx = *(u32 *)0x80259DEC;
    *out = (void *)(0x80229FA0 + idx * 0x780 + 0x500);
}

// 11. 0x800CA754 (32 bytes)
void func_800CA754(void **out) {
    u32 idx = *(u32 *)0x80259DEC;
    *out = (void *)(0x8022B620 + idx * 0x780 + 0x500);
}

// 12. 0x800CEAE8 (32 bytes)
void func_800CEAE8(void *arg) {
    u32 idx = *(u32 *)((u8 *)arg + 0x18);
    *(u32 *)(0x80243580 + idx * 0x60) = 0;
}

// 13. 0x800827AC (36 bytes)
int rand(void) {
    u8 *ctx = *(u8 **)0x802594CC;
    u32 seed = *(u32 *)(ctx + 0x58);
    seed = seed * 0x41C64E6D + 0x3039;
    *(u32 *)(ctx + 0x58) = seed;
    return (int)(seed & 0x7FFFFFFF);
}

// 14. 0x800B9E50 (36 bytes)
void PSR_SetRendererMaximum(u32 idx, u32 val);
#ifndef WOTW_ENGINE_MODULE
void PSR_SetRendererMaximum(u32 idx, u32 val) {
    if (idx > 0x1B || val == 0) {
        return;
    }
    ((u32 *)0x80188884)[idx] = val;
}
#endif


// 15. 0x800CB138 (36 bytes)
void func_800CB138(void) {
    *(u32 *)0x80259E10 = 0;
    *(u32 *)0x80259E00 = 0;
    *(u32 *)0x80259E04 = 0x8022CCA0;
    *(u32 *)0x80259E0C = 1;
}

// 16. 0x800885FC (40 bytes)
u32 OSGetConsoleType(void);
#ifndef WOTW_ENGINE_MODULE
u32 OSGetConsoleType(void) {
    u8 *p = *(u8 **)0x802599A0;
    if (p != 0) {
        u32 ctype = *(u32 *)(p + 0x2C);
        if (ctype != 0) {
            return ctype;
        }
    }
    return 0x10000002;
}
#endif


// ============================================================================
// BATCH 32 FUNCTIONS (16 functions)
// ============================================================================

// 1. 0x8007FAB4 (24 bytes)
u32 func_8007FAB4(void) {
    u32 v = (*(u32 *)0xCC006828 & 5) | 0xD0;
    *(u32 *)0xCC006828 = v;
    return v;
}

// 2. 0x800C01AC (36 bytes)
void func_800C01AC(void *vec) {
    *(f32 *)0x80204504 = ((f32 *)vec)[0];
    *(f32 *)0x80204508 = ((f32 *)vec)[1];
    *(f32 *)0x8020450C = ((f32 *)vec)[2];
}

// 3. 0x800C0D88 (36 bytes)
u32 func_800C0D88(void) {
    volatile u32 *p = (volatile u32 *)0x80259744;
    u32 val = *p + 1;
    *p = val;
    if (val > 0x1F) {
        val = 0;
        *p = val;
    }
    return *p;
}

// 4. 0x800B9FF8 (40 bytes)
void PSR_SetShadowVolumeIntensity(u32 val);
#ifndef WOTW_ENGINE_MODULE
void PSR_SetShadowVolumeIntensity(u32 val) {
    u8 *p = (u8 *)(0x80188968 + 3);
    if (val > 0x7E) {
        *p = 0xFF;
    } else {
        *p = (u8)(val << 1);
    }
}
#endif


// 5. 0x800BF4F8 (40 bytes)
s32 func_800BF4F8(void *ptr) {
    if ((s32)(u32)ptr == -1) {
        return -1;
    }
    if (ptr == 0) {
        return 0;
    }
    return *(s32 *)ptr;
}

// 6. 0x800C0EBC (40 bytes)
f32 func_800C0EBC(void *a, void *b) {
    f32 x1 = ((f32 *)a)[0], y1 = ((f32 *)a)[1], z1 = ((f32 *)a)[2];
    f32 x2 = ((f32 *)b)[0], y2 = ((f32 *)b)[1], z2 = ((f32 *)b)[2];
    return x1 * x2 + y1 * y2 + z1 * z2;
}

// 7. 0x800C21AC (40 bytes)
void func_800C21AC(void) {
    u8 *base = (u8 *)0x80204970;
    u32 r0 = *(u32 *)(base + 0xB0);
    u32 r11 = *(u32 *)(base + 0xA8);
    *(u32 *)(base + 0xD4) = 0;
    *(u32 *)(base + 0xAC) = r0;
    *(u32 *)(base + 0xA4) = r11;
    *(u32 *)(base + 0xB0) = 0;
}

// 8. 0x800CEB08 (40 bytes)
void func_800CEB08(void *arg, u32 val) {
    u32 idx = *(u32 *)((u8 *)arg + 0x18);
    u8 *entry = (u8 *)(0x80243580 + idx * 0x60);
    *(u32 *)(entry + 8) = val;
    *(u32 *)(entry + 4) |= 0x10000000;
}

// 9. 0x800CEB30 (40 bytes)
void func_800CEB30(void *arg, u32 val) {
    u32 idx = *(u32 *)((u8 *)arg + 0x18);
    u8 *entry = (u8 *)(0x80243580 + idx * 0x60);
    *(u32 *)(entry + 0xC) = val;
    *(u32 *)(entry + 4) |= 0x40000000;
}

// 10. 0x800CEC64 (40 bytes)
void func_800CEC64(void *arg, u32 val) {
    u32 idx = *(u32 *)((u8 *)arg + 0x18);
    u8 *entry = (u8 *)(0x80243580 + idx * 0x60);
    *(u32 *)(entry + 0x1C) = val;
    *(u32 *)(entry + 4) |= 0x40000000;
}

// 11. 0x800077F0 (44 bytes)
u32 func_800077F0(void *grid, u32 row, u32 col) {
    u8 *cell = (u8 *)grid + (col * 0x18 + row * 0x30);
    return *(u32 *)(cell + 0x50) != 0;
}

// 12. 0x80008A4C (44 bytes)
void func_80008A4C(void *ptr) {
    u8 *obj = (u8 *)ptr;
    *(u32 *)(obj + 0x1324) = 0x80190830;
    *(u32 *)(obj + 0x1320) = 0;
    *(u32 *)obj = 0;
    *(u32 *)(obj + 4) = 0;
    *(void **)0x800FC1F0 = obj;
}

// 13. 0x8002C174 (44 bytes)
void UpdateGravityVector__12CEnvironmentP5Vec3F(void *env, void *vec) {
    f32 gravity = *(f32 *)0x801A5C20;
    f32 max_gravity = *(f32 *)0x800F28E4;
    f32 y = ((f32 *)vec)[1] + gravity;
    if (y < max_gravity) {
        y = max_gravity;
    }
    ((f32 *)vec)[1] = y;
}

// 14. 0x800CBD84 (44 bytes)
void func_800CBD84(void) {
    u32 *p = (u32 *)0x80259E50;
    for (int i = 0; i < 9; i++) {
        p[i] = 0;
    }
}

// 15. 0x8008A560 (36 bytes)
void OSClearContext(void *ctx);
#ifndef WOTW_ENGINE_MODULE
void OSClearContext(void *ctx) {
    *(u16 *)((u8 *)ctx + 0x1A0) = 0;
    *(u16 *)((u8 *)ctx + 0x1A2) = 0;
    if (*(void **)0x800000D8 == ctx) {
        *(void **)0x800000D8 = 0;
    }
}
#endif


// 16. 0x80092810 (40 bytes)
void DBInit(void) {
    *(u32 *)0x80259A98 = 0x80000040;
    *(u32 *)0x80000048 = 0x00092880;
    *(u32 *)0x80259A9C = 1;
}


/* ========================================================================= */
/* Batch 33: Combat, Character AI & Animation Functions                      */
/* ========================================================================= */

// Batch 33 external forward declarations
u32 func_80004BBC(void);
void MATHS_SetMatrixToFace__FP10PSR_MATRIXP5Vec3F(PSR_MATRIX *, Vec3F *);
void MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0(Vec3F *, PSR_MATRIX *, Vec3F *);
void SetRotation__10CRotMatrixG5Vec3Ff(void *, ...);
void MATHS_NormaliseMatrix__FP10PSR_MATRIX(PSR_MATRIX *);
void MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20(PSR_MATRIX *, PSR_MATRIX *, PSR_MATRIX *);
void func_800431A0(void *);
void ProcessAndResolveCollisionChecking__14CPlyrCollisionP5Vec3Fb(void *, Vec3F *, bool);
void StartNewAnim__11CPlayerAnimUc(void *, u8);
void func_800B08EC(void *, void *, void *, u16);
void func_8002BE8C(void *);
u8 CHR_ReturnAnimWithID(void *, u8);
void CHR_ReturnSkinnedJointPosition(void *, void *, u16, u8);
void func_800B8B68(void *, void *);
u32 IsSphereInCrusha__12CEnvironmentP10COL_SPHERE(void *, void *);
void DoPreThrowCollisionCheck__12CEnvironmentP5Vec3FT1f(void *, Vec3F *, f32);
void func_8002B37C(void *, u8);

// 1. 0x800627FC (584 bytes)
#ifndef WOTW_FRONTEND_MODULE
void func_800627FC(void *osd_ptr) {
    u8 *osd = (u8 *)osd_ptr;
    u32 snd_h[2];
    u8 state = osd[0x20];
    if (state == 1) {
        u8 val21 = osd[0x21];
        if (val21 == 5) {
            u8 idx = osd[0x77e];
            f32 f = *(f32 *)(osd + 0x7e0 + idx * 4);
            *(u32 *)(osd + 0x24) = (u32)state;
            *(f32 *)(osd + 0x7cc) = f;
            *(f32 *)(osd + 0x7d0) = 0.03f;
            osd[0x22] = 0;
            osd[0x20] = 0;
        } else {
            f32 f13 = (f32)val21;
            f32 f12 = 0.03f;
            f32 f11 = 5.0f;
            u8 next21 = (u8)(val21 + 1);
            f12 = (f13 * f12) / f11;
            *(f32 *)(osd + 0x7d0) = f12;
            u8 idx = osd[0x77e];
            f32 f0 = *(f32 *)(osd + 0x7e0 + idx * 4);
            osd[0x21] = next21;
            f0 = (f0 * f13) / f11;
            *(f32 *)(osd + 0x7cc) = f0;
        }
    } else if (state > 1) {
        if (state == 2) {
            u8 val21 = osd[0x21];
            if (val21 == 0) {
                osd[0x20] = 1;
                *(f32 *)(osd + 0x7d0) = 0.0f;
            } else {
                f32 f13 = (f32)val21;
                f32 f12 = 0.03f;
                f32 f11 = 5.0f;
                u8 next21 = (u8)(val21 - 1);
                f12 = (f13 * f12) / f11;
                *(f32 *)(osd + 0x7d0) = f12;
                u8 idx = osd[0x77e];
                f32 f0 = *(f32 *)(osd + 0x7e0 + idx * 4);
                osd[0x21] = next21;
                f0 = (f0 * f13) / f11;
                *(f32 *)(osd + 0x7cc) = f0;
            }
        }
    } else if (state == 0) {
        u8 idx = osd[0x77e];
        f32 f8 = *(f32 *)(osd + 0x7e0 + idx * 4);
        u32 flag24 = *(u32 *)(osd + 0x24);
        if (flag24 != 0) {
            u8 val22 = osd[0x22];
            u8 next22 = (u8)(val22 + 1);
            f32 f0 = (f32)next22;
            f32 f9 = 0.1f;
            f32 f10 = 15.0f;
            f32 f11 = 1.0f;
            f32 f13 = 0.03f;
            osd[0x22] = next22;
            f0 = (f0 * f9) / f10 + f11;
            *(f32 *)(osd + 0x7d0) = f0 * f13;
            *(f32 *)(osd + 0x7cc) = f8 * f0;
            if (next22 == 0xf) {
                *(u32 *)(osd + 0x24) = (u32)state;
                osd[0x22] = 0x1a;
            }
        } else {
            u8 val22 = osd[0x22];
            u8 next22 = (u8)(val22 - 1);
            f32 f0 = (f32)next22;
            f32 f9 = 0.1f;
            f32 f10 = 25.0f;
            f32 f11 = 1.0f;
            f32 f13 = 0.03f;
            osd[0x22] = next22;
            f0 = (f0 * f9) / f10 + f11;
            *(f32 *)(osd + 0x7d0) = f0 * f13;
            *(f32 *)(osd + 0x7cc) = f8 * f0;
            if (next22 == 0) {
                *(u32 *)(osd + 0x24) = 1;
            }
        }
    }
}

#endif
// 2. 0x800496F8 (1852 bytes)
void func_800496F8(void *ai_ptr) {
    u8 *ai = (u8 *)ai_ptr;
    s32 e5 = (s8)ai[0x2e5] / 2;
    s32 e6 = (s8)ai[0x2e6] / 2;
    s32 e0 = (s8)ai[0x2e0] / 2;
    s32 eb = (s8)ai[0x2eb] / 2;
    s32 ed = (s8)ai[0x2ed] / 2;
    s32 f0 = (s8)ai[0x2f0] / 2;
    s32 e4 = (s8)ai[0x2e4] / 2;
    s32 e7 = (s8)ai[0x2e7] / 2;
    s32 f2 = (s8)ai[0x2f2] / 2;

    ai[0x2e5] = (u8)e5;
    ai[0x2e6] = (u8)e6;
    ai[0x2e0] = (u8)e0;
    ai[0x2eb] = (u8)eb;
    ai[0x2ed] = (u8)ed;
    ai[0x2f0] = (u8)f0;
    ai[0x2e4] = (u8)e4;
    ai[0x2e7] = (u8)e7;
    ai[0x2f2] = (u8)f2;

    u8 mode = ai[0x98];
    if (mode == 0) {
        ai[0x2e5] = (u8)((s8)e5 / 2);
        ai[0x2e6] = (u8)((s8)e6 / 2);
        ai[0x2e0] = (u8)((s8)e0 / 2);
        ai[0x2eb] = (u8)((s8)eb / 2);
        ai[0x2ed] = (u8)((s8)ed / 2);
        ai[0x2f0] = (u8)((s8)f0 / 2);
        ai[0x2e4] = (u8)((s8)e4 / 2);
        ai[0x2e7] = (u8)((s8)e7 / 2);
        ai[0x2f2] = (u8)((s8)f2 / 2);
    } else if (mode == 2) {
        ai[0x2e5] = (u8)((s8)e5 * 2);
        ai[0x2e6] = (u8)((s8)e6 * 2);
        ai[0x2e0] = (u8)((s8)e0 * 2);
        ai[0x2eb] = (u8)((s8)eb * 2);
        ai[0x2ed] = (u8)((s8)ed * 2);
        ai[0x2f0] = (u8)((s8)f0 * 2);
        ai[0x2e4] = (u8)((s8)e4 * 2);
        ai[0x2e7] = (u8)((s8)e7 * 2);
        ai[0x2f2] = (u8)((s8)f2 * 2);
    }

    s8 factor = ((s8 *)0x8018267C)[ai[0x99]];
    if (factor > 0) {
        s32 v_e5 = (s8)ai[0x2e5];
        s32 v_e6 = (s8)ai[0x2e6];
        s32 v_e0 = (s8)ai[0x2e0];
        s32 v_eb = (s8)ai[0x2eb];
        s32 v_ed = (s8)ai[0x2ed];
        s32 v_f0 = (s8)ai[0x2f0];
        s32 v_e2 = (s8)ai[0x2e2];
        s32 v_e4 = (s8)ai[0x2e4];
        s32 v_e7 = (s8)ai[0x2e7];
        s32 v_f2 = (s8)ai[0x2f2];

        ai[0x2e5] = (u8)(v_e5 + ((100 - v_e5) * factor) / 10);
        ai[0x2e6] = (u8)(v_e6 + ((100 - v_e6) * factor) / 10);
        ai[0x2e0] = (u8)(v_e0 + ((100 - v_e0) * factor) / 10);
        ai[0x2eb] = (u8)(v_eb + ((100 - v_eb) * factor) / 10);
        ai[0x2ed] = (u8)(v_ed + ((100 - v_ed) * factor) / 10);
        ai[0x2f0] = (u8)(v_f0 + ((100 - v_f0) * factor) / 10);
        ai[0x2e2] = (u8)(v_e2 + ((100 - v_e2) * factor) / 10);
        ai[0x2e4] = (u8)(v_e4 + ((100 - v_e4) * factor) / 10);
        ai[0x2e7] = (u8)(v_e7 + ((100 - v_e7) * factor) / 10);
        ai[0x2f2] = (u8)(v_f2 + ((100 - v_f2) * factor) / 10);
    } else if (factor < 0) {
        s32 v_e5 = (s8)ai[0x2e5];
        s32 v_e6 = (s8)ai[0x2e6];
        s32 v_e0 = (s8)ai[0x2e0];
        s32 v_eb = (s8)ai[0x2eb];
        s32 v_ed = (s8)ai[0x2ed];
        s32 v_f0 = (s8)ai[0x2f0];
        s32 v_e2 = (s8)ai[0x2e2];
        s32 v_e4 = (s8)ai[0x2e4];
        s32 v_e7 = (s8)ai[0x2e7];
        s32 v_f2 = (s8)ai[0x2f2];

        ai[0x2e5] = (u8)(v_e5 + (v_e5 * factor) / 10);
        ai[0x2e6] = (u8)(v_e6 + (v_e6 * factor) / 10);
        ai[0x2e0] = (u8)(v_e0 + (v_e0 * factor) / 10);
        ai[0x2eb] = (u8)(v_eb + (v_eb * factor) / 10);
        ai[0x2ed] = (u8)(v_ed + (v_ed * factor) / 10);
        ai[0x2f0] = (u8)(v_f0 + (v_f0 * factor) / 10);
        ai[0x2e2] = (u8)(v_e2 + (v_e2 * factor) / 10);
        ai[0x2e4] = (u8)(v_e4 + (v_e4 * factor) / 10);
        ai[0x2e7] = (u8)(v_e7 + (v_e7 * factor) / 10);
        ai[0x2f2] = (u8)(v_f2 + (v_f2 * factor) / 10);
    }

    const u16 offsets[] = {
        0x2e5, 0x2e6, 0x2e0, 0x2eb, 0x2ec, 0x2ed, 0x2ee, 0x2f0, 0x2e2, 0x2e4, 0x2e7, 0x2f2
    };
    for (int i = 0; i < 12; i++) {
        s8 val = (s8)ai[offsets[i]];
        if (val > 100) val = 100;
        else if (val < 0) val = 0;
        ai[offsets[i]] = (u8)val;
    }
}

// 3. 0x8004D7F4 (824 bytes)
void func_8004D7F4(void *ai_ptr) {
    u8 *ai = (u8 *)ai_ptr;
    u32 fps = *(u32 *)0x800FC960;

    s32 r = rand() % 50;
    s32 val1 = r + (s8)ai[0x2e9] - 25;
    if (val1 > 100) val1 = 100;
    else if (val1 < 0) val1 = 0;
    f32 t1 = (f32)(s32)((f32)val1 / 100.0f * (f32)(fps * 3) + 2.0f);
    *(f32 *)(ai + 0x0c) = t1;

    r = rand() % 50;
    s32 val2 = r + (s8)ai[0x2ea] - 25;
    if (val2 > 100) val2 = 100;
    else if (val2 < 0) val2 = 0;
    f32 t2 = (f32)(s32)((f32)val2 / 100.0f * (f32)(fps * 3) + 2.0f);
    *(f32 *)(ai + 0x20) = t2;

    r = rand() % 50;
    s32 val3 = r + (100 - (s8)ai[0x2ed]) * 2 - 25;
    if (val3 > 100) val3 = 100;
    else if (val3 < 0) val3 = 0;
    f32 t3 = (f32)(s32)((f32)val3 / 100.0f * (f32)(fps * 2) + 2.0f);
    *(f32 *)(ai + 0x1c) = t3;

    s32 rn = DUN_RandomNumber__Fii(0, 100);
    f32 t4 = (f32)rn / 100.0f + 1.0f;
    *(f32 *)(ai + 0x2c4) = t4;
}

// 4. 0x8004DBC4 (916 bytes)
void *func_8004DBC4(void *ai_ptr) {
    u8 *ai = (u8 *)ai_ptr;
    f32 fr = DUN_frand__Fv();
    f32 mult = (f32)(*(u32 *)0x800FC960) * (fr * 2.5f + 0.5f);
    *(s32 *)(ai + 0x88) = (s32)mult;

    u8 *player = *(u8 **)(ai + 0x64);
    u8 max_score = 0;
    u8 num_players = *(u8 *)(player + 0x1b392 - 0x10000);
    
    for (int i = 0; i < (int)num_players; i++) {
        s32 score = *(s32 *)(ai + 0x78 + i * 4);
        if (score > (s32)max_score) {
            max_score = (u8)score;
        }
    }

    s32 weights[4] = {0, 0, 0, 0};
    s32 total_weight = 0;
    s32 half_max = (s32)max_score / 2;

    for (int i = 0; i < (int)num_players; i++) {
        u8 *target_p = *(u8 **)(player + 0x1b394 - 0x10000 + i * 4);
        if (*(u8 *)(target_p + 0x1b380 - 0x10000) == *(u8 *)(player + 0x1b380 - 0x10000) ||
            *(u32 *)(target_p + 0x1b38c - 0x10000) == 0 ||
            *(u32 *)(target_p + 0x1b388 - 0x10000) == 0) {
            weights[i] = 0;
            continue;
        }

        Vec3F *my_pos = (Vec3F *)(player + 0x1b300 - 0x10000);
        Vec3F *target_pos = (Vec3F *)(target_p + 0x1b300 - 0x10000);
        f32 dist = MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0(my_pos, target_pos);
        f32 w = 2000.0f / (dist + 20.0f);
        s32 int_w = (s32)w;
        if (*(u8 *)(target_p + 0x1b36c - 0x10000) == 2) {
            int_w *= 5;
        }
        int_w += 25;
        int_w += (s32)(*(f32 *)(target_p - 0x7820 + 0x10000));
        int_w += (s32)(*(u16 *)(ai + 0x6e + (*(u8 *)(target_p + 0x1b382 - 0x10000)) * 2) * 20);

        if (target_p == *(u8 **)(ai + 0x68)) {
            int_w *= 3;
        }
        if (*(u8 *)(target_p + 0x1b382 - 0x10000) == ai[0x6c]) {
            int_w *= 2;
        }
        if (*(s32 *)(ai + 0x78 + (*(u8 *)(target_p + 0x1b382 - 0x10000)) * 4) == (s32)max_score) {
            int_w += half_max;
        }

        total_weight += int_w;
        weights[i] = total_weight;
    }

    if (total_weight == 0) {
        return 0;
    }

    s32 pick = DUN_RandomNumber__Fii(0, total_weight - 1);
    for (int i = 0; i < (int)num_players; i++) {
        if (pick < weights[i]) {
            return *(void **)(player + 0x1b394 - 0x10000 + i * 4);
        }
    }
    return *(void **)(player + 0x1b394 - 0x10000);
}

// 5. 0x8004AB18 (844 bytes)
s32 func_8004AB18(void *ai_ptr, Vec3F *target_pos, Vec3F *my_pos) {
    u8 *ai = (u8 *)ai_ptr;
    f32 best_score = -1.0f;
    s32 best_idx = -1;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *env = *(u8 **)(gameGlob + 0x30000 - 0x2784);
    u8 *obj_array = env + 0x22ac;

    for (int i = 0; i <= 49; i++) {
        u8 *obj = obj_array + i * 0x1bb0;
        if (obj[0x1ba4] != 3) continue;
        if (obj[0x1ba7] == 3) continue;
        u8 *prop = *(u8 **)(obj + 0x1b94);
        if (prop[0x7b] == 8 || prop[0x7b] == 7) continue;

        Vec3F *obj_pos = (Vec3F *)(obj + 0x1b6c);
        if ((s8)ai[0x2c2] != -1) {
            if (func_8004AA84(ai, (Vec3F *)obj_pos, *(f32 *)0x800F4AA4) != -1) {
                f32 score = 1000.0f;
                if (best_score == -1.0f || score < best_score) {
                    best_score = score;
                    best_idx = i;
                }
                continue;
            }
        } else {
            if (func_8004AA84(ai, (Vec3F *)obj_pos, *(f32 *)0x800F4AA4) != -1) {
                f32 score = 1000.0f;
                if (best_score == -1.0f || score < best_score) {
                    best_score = score;
                    best_idx = i;
                }
                continue;
            }
        }

        Vec3F d1;
        d1.x = obj_pos->x - target_pos->x;
        d1.y = obj_pos->y - target_pos->y;
        d1.z = obj_pos->z - target_pos->z;
        f32 dist1 = MATHS_VectorMagnitude__FP5Vec3F(&d1);

        Vec3F d2;
        d2.x = obj_pos->x - my_pos->x;
        d2.y = obj_pos->y - my_pos->y;
        d2.z = obj_pos->z - my_pos->z;
        f32 dist2 = MATHS_VectorMagnitude__FP5Vec3F(&d2);

        u8 weapon_type = prop[0x7b];
        s32 pref = 100;
        if (weapon_type <= 1) {
            if (*(u32 *)(ai + 0xac) != 0) {
                pref = 100;
            } else {
                u8 *p = *(u8 **)(ai + 0x68);
                if (p && *(u32 *)(p + 0x10000 - 0x7828) != 0) {
                    pref = 100;
                } else {
                    pref = (s8)ai[0x2e8];
                }
            }
        } else {
            if (*(u32 *)(ai + 0xac) == 0) {
                pref = 100 - (s8)ai[0x2e8];
            } else {
                pref = 0;
            }
        }
        s32 div_val = 101 / (pref + 1);
        f32 f_div = (f32)div_val;
        f32 aggr = (f32)(100 - (s8)ai[0x2eb]) / 50.0f;
        f32 score = (dist1 + 10.0f) * f_div + (dist2 - 100.0f) * 0.01f * aggr;
        if (*(u32 *)(ai + 0x30c) != 0) {
            u8 *p60 = *(u8 **)(ai + 0x60);
            if (p60 && p60[3] == 1 && prop[0x85] == 2) {
                score *= 0.5f;
            }
        }

        if (best_score == -1.0f || score < best_score) {
            best_score = score;
            best_idx = i;
        }
    }
    return best_idx;
}

// 6. 0x8003CA64 (984 bytes)
void Update__11CFacialAnimb(void *this_ptr, bool flag) {
    u8 *this_ = (u8 *)this_ptr;
    f32 *current = (f32 *)(this_ + 8);
    f32 *target = (f32 *)(this_ + 0x1c);
    f32 step = 0.4f;

    bool all_reached = true;
    for (int i = 0; i <= 4; i++) {
        f32 cur = current[i];
        f32 tgt = target[i];
        if (cur < tgt) {
            cur += step;
            all_reached = false;
            if (cur > tgt) cur = tgt;
            current[i] = cur;
            if (this_[0x3a] == 9) {
                if (i == 3) {
                    this_[0x38] = 2;
                    SetBlendFactorsForDesiredExpression__11CFacialAnim((ResearchFacialAnim *)this_);
                } else if (i == 2) {
                    this_[0x38] = 3;
                    SetBlendFactorsForDesiredExpression__11CFacialAnim((ResearchFacialAnim *)this_);
                }
            }
        } else if (cur > tgt) {
            cur -= step;
            all_reached = false;
            if (cur < tgt) cur = tgt;
            current[i] = cur;
        }
    }

    if (*(u32 *)(this_ + 0x34) == 0 && all_reached && this_[0x38] == 0xff) {
        if (*(u32 *)(this_ + 0x30) != 0) {
            *(u32 *)(this_ + 0x30) = 0;
            for (int i = 0; i <= 4; i++) {
                target[i] = 0.0f;
            }
            if (this_[0x38] != 0xff) {
                target[this_[0x38]] = 1.0f;
            }
        } else {
            if (this_[0x39] == 0) {
                u8 *data = *(u8 **)(this_ + 4);
                if (data && data[0] == 7) {
                    if (target[0] == 0.0f) {
                        target[0] = 0.4f;
                    } else {
                        target[0] = 0.0f;
                    }
                }
            } else {
                u32 rand_val = func_80004BBC();
                u32 fps = *(u32 *)0x800FC960;
                if (rand_val < (0xf0 / fps)) {
                    *(u32 *)(this_ + 0x30) = 1;
                    for (int i = 0; i <= 4; i++) {
                        target[i] = 0.0f;
                    }
                    if (this_[0x3a] == 9) {
                        s32 r = DUN_RandomNumber__Fii(0, 100);
                        if (r <= 50) {
                            target[0] = 1.0f;
                        } else {
                            target[4] = 1.0f;
                        }
                    } else {
                        target[3] = 1.0f;
                    }
                }
            }
        }
    }

    u8 *data = *(u8 **)this_;
    if (data) {
        int out_idx = 0;
        for (int i = 0; i <= 4; i++) {
            if (current[i] > 0.0f) {
                *(s16 *)(data + 0x2e + out_idx * 2) = (s16)i;
                *(f32 *)(data + 0x44 + out_idx * 4) = current[i];
                out_idx++;
            }
        }
        *(s16 *)(data + 0x2e + out_idx * 2) = -1;
    }
}

// 7. 0x8003DCE4 (836 bytes)
u64 PLYR_AddInForcedInputs__FUlfUc(u64 in_inputs, f32 delta_time, u8 pIdx) {
    u32 hi = (u32)(in_inputs >> 32);
    u32 lo = (u32)in_inputs;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + 0x520 + pIdx * 0xb400;
    u8 *matchState = *(u8 **)(gameGlob + 0x518);

    if (delta_time < 0.01f) {
        if (*(f32 *)(player - 0x4c3c + 0x10000) >= 0.7f) {
            hi |= 8;
        } else {
            lo |= 0x00200000;
        }
    } else {
        if (delta_time <= 0.5f) {
            lo |= 0x00400000;
        } else {
            lo |= 0x00800000;
        }
    }

    s16 counter = *(s16 *)(player - 0x78cc + 0x10000);
    if (counter > 0) {
        *(s16 *)(player - 0x78cc + 0x10000) = (s16)(counter - 1);
        lo |= 0x04000000;
        lo |= 0x00800000;
        lo &= ~0x00200000;
        lo &= ~0x00100000;
    } else {
        lo |= 0x08000000;
    }

    lo |= 0x20000000;

    if (matchState && matchState[0x5bd] == 6) {
        if (*(u32 *)(player - 0x5008 + 0x10000) & 0x400) {
            lo |= 0x10000000;
            *(s16 *)(player - 0x78cc + 0x10000) = 0;
            lo &= ~0x40000000;
            lo |= 0x08000000;
            if (*(u8 *)(player - 0x4c7d + 0x10000) == 9) {
                DropCarried__13CPlayerObjectb(player - 0x7890 + 0x10000, false);
                *(s16 *)(player - 0x4c90 + 0x10000) = 0;
                DeactivateFlamer__8CHazardsUc(*(void **)(gameGlob + 0x30000 - 0x2784), *(u8 *)(player - 0x4c7e + 0x10000));
            }
        }
    }

    f32 f_timer = *(f32 *)(player - 0x78e0 + 0x10000);
    if (f_timer > 0.0f) {
        u32 fps = *(u32 *)0x800FC960;
        f_timer -= 1.0f / (f32)fps;
        *(f32 *)(player - 0x78e0 + 0x10000) = f_timer;
        if (*(u8 *)(player - 0x4c7c + 0x10000) != 0x63) {
            PLYR_CheckStickWaggle__FP7CPlayerP12STICK_WAGGLEUc(player, (STICK_WAGGLE *)(player - 0x4cb0 + 0x10000), 1);
            PLYR_CheckStickWaggle__FP7CPlayerP12STICK_WAGGLEUc(player, (STICK_WAGGLE *)(player - 0x4cae + 0x10000), 0);
            if (func_80006838(*(void **)(gameGlob + 0x4fc), *(u16 *)0x800EECC8, *(u8 *)(player - 0x4c7c + 0x10000))) {
                *(u8 *)(player - 0x4ca8 + 0x10000) += 1;
            }
        }
        if (*(f32 *)(player - 0x78e0 + 0x10000) <= 0.0f ||
            *(u8 *)(player - 0x4cb0 + 0x10000) > 15 ||
            *(u8 *)(player - 0x4cae + 0x10000) > 15 ||
            *(u8 *)(player - 0x4ca8 + 0x10000) > 11) {
            lo |= 0x40000000;
            *(f32 *)(player - 0x78e0 + 0x10000) = 0.0f;
        }
    }

    if (*(u8 *)(player - 0x4c80 + 0x10000) == 1 && *(u32 *)0x8017F108 != 0) {
        hi |= 2;
    }

    if (*(u8 *)(player - 0x78c0 + 0x10000) == 0xc &&
        *(u8 *)(player - 0x4c10 + 0x10000) > 9) {
        if (*(u32 *)(player - 0x78c8 + 0x10000) & 0x00010000) {
            hi |= 4;
            *(u32 *)(player - 0x78c8 + 0x10000) &= ~0x00010000;
        }
    }

    return ((u64)hi << 32) | lo;
}

// 8. 0x8004629C (796 bytes)
void Process__8CPancakeP5Vec3FP10PSR_MATRIX(void *this_ptr, Vec3F *out_pos, PSR_MATRIX *out_mtx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *player = *(u8 **)(this_ + 0x2768);

    out_pos->x += *(f32 *)(player + 0x10000 - 0x4d24);
    out_pos->y += *(f32 *)(player + 0x10000 - 0x4d20);
    out_pos->z += *(f32 *)(player + 0x10000 - 0x4d1c);

    Vec3F *offset = *(Vec3F **)(this_ + 0x277c);
    if (offset) {
        out_pos->x += offset->x;
        out_pos->y += offset->y;
        out_pos->z += offset->z;
    }

    f32 cur_frame = *(f32 *)(this_ + 0x2780);
    s16 total_frames = *(s16 *)(this_ + 0x2788);
    cur_frame += (f32)total_frames;
    *(f32 *)(this_ + 0x2780) = cur_frame;

    s32 int_frame = (s32)cur_frame;
    s32 div_val = int_frame / total_frames;
    cur_frame -= (f32)(div_val * total_frames);
    *(f32 *)(this_ + 0x2710) = cur_frame;

    u32 fps = *(u32 *)0x800FC960;
    f32 scale_factor = 60.0f / (f32)fps;
    *(s16 *)(this_ + 0x2714) = (s16)(int_frame - div_val * total_frames);
    *(s16 *)(this_ + 0x2716) = (s16)((int_frame + 1) % total_frames);

    out_pos->x *= scale_factor;
    out_pos->y *= scale_factor;
    out_pos->z *= scale_factor;

    func_800431A0(player);
    ProcessAndResolveCollisionChecking__14CPlyrCollisionP5Vec3Fb(player + 0x10000 - 0x5048, out_pos, false);

    *(u16 *)(player + 0x10000 - 0x78c4) = 0x100;

    if (*(f32 *)(this_ + 0x2780) >= (f32)(total_frames - 1)) {
        u8 *gameGlob = *(u8 **)0x801A5B44;
        void *audio = *(void **)(gameGlob + 0x30000 - 0x276c);
        u32 snd_h[2];
        StartGenericSound__6CAudioi(snd_h, audio, 0x14);
        musunk_FUN_8007c2f0(snd_h);
        *(u32 *)(player + 0x10000 - 0x4c20) &= ~0x40;
    }

    *(u32 *)(player + 0x10000 - 0x4c20) &= ~0x00200000;

    u8 *other = *(u8 **)(player + 0x10000 - 0x4c6c);
    bool flag = true;
    if (other) {
        u8 st = other[0x10000 - 0x78c0];
        if (st == 0xe || st == 0x4b || st == 0x17 || st == 9) {
            flag = false;
        }
    }
    if (flag) {
        *(u8 *)(player + 0x10000 - 0x5033) |= 1;
    } else {
        *(u8 *)(player + 0x10000 - 0x5033) &= ~1;
    }
}

// 9. 0x8003B8C8 (792 bytes)
void FreezePlayer__11CPlayerAnimbN31(void *this_ptr, bool b1, bool b2, bool b3, bool b4) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *player = *(u8 **)(this_ + 0x834);

    if ((*(u32 *)(player + 0x10000 - 0x4c20) & 0x800) == 0) {
        u8 *gameGlob = *(u8 **)0x801A5B44;
        u8 *matchState = *(u8 **)(gameGlob + 0x518);
        u8 arena = matchState ? matchState[0x5bd] : 0;
        void *sfx = *(void **)(gameGlob + 0x30000 - 0x2778);
        u8 *basic_info = *(u8 **)(this_ + 0x84c);

        if (arena == 0) {
            CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(sfx, 0xe, 0, 1.0f, basic_info[2], 0, 0, 0);
        } else if (arena == 4) {
            if (!b2) {
                Vec3F pos = *(Vec3F *)(player + 0x10000 - 0x4d00);
                pos.y += 15.0f;
                CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(sfx, 0xe, &pos, 1.0f, basic_info[2], 0, 1, 0);
                CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(sfx, 0x35, &pos, 0.0f, 0, 0, 0, 0);
            } else {
                *(u32 *)(player + 0x10000 - 0x4c20) &= ~0x40;
                if (basic_info[3] == 9) {
                    EndBerserk__12CPlayerStats((ResearchPlayerStats *)(player + 0x10000 - 0x7844));
                }
            }
        } else if (arena == 7) {
            CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(sfx, 0x21, 0, 1.0f, basic_info[2], 0, 0, 0);
        }
    }

    *(u32 *)(player + 0x10000 - 0x4c20) |= 0x800;
    *(s16 *)(player + 0x10000 - 0x4c90) = 0;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    DeactivateFlamer__8CHazardsUc(*(void **)(gameGlob + 0x30000 - 0x2784), *(u8 *)(player + 0x10000 - 0x4c7e));

    if (b2) {
        *(u32 *)(player + 0x10000 - 0x4c20) |= 0x00010000;
    }

    DropCarried__13CPlayerObjectb(player + 0x10000 - 0x7890, false);
    func_800433A4((ResearchPlayer *)player);

    *(s16 *)(this_ + 0x7df8) = 0;
    if (!b3 || b4) {
        if ((*(u32 *)(player + 0x10000 - 0x4c20) & 0x40) == 0) {
            StartNewAnim__11CPlayerAnimUc(this_, 0x3d);
        }
        if (b4) {
            *(u8 *)(player + 0x10000 - 0x4cb0) = 0;
            *(u8 *)(player + 0x10000 - 0x4caf) = 0;
            *(u8 *)(player + 0x10000 - 0x4cae) = 0;
            *(u8 *)(player + 0x10000 - 0x4cad) = 0;
            *(u8 *)(player + 0x10000 - 0x4ca8) = 0;
            *(f32 *)(this_ + 0x7de4) = 8.0f;
        }
    }

    if (b1) {
        *(u32 *)(player + 0x10000 - 0x4c20) |= 0x4000;
    }
}

// 10. 0x8003B4A4 (636 bytes)
void PreRenderProcess__11CPlayerAnimb(void *this_ptr, bool flag) {
    u8 *this_ = (u8 *)this_ptr;
    *(u32 *)(this_ + 0x1c24) = *(u32 *)(this_ + 0x960);
    u8 *src_frame = this_[0x929] == 0 ? this_ : (this_ + 0x41a);
    u8 *dst_frame = this_[0x929] == 0 ? (this_ + 0x41a) : this_;

    u8 fc_buf[0x10];
    u8 interp_buf[0x40];

    if (*(u32 *)(this_ + 0x7dfc) & 1) {
        u16 anim_id = *(u16 *)(this_ + 0x1c40);
        *(f32 *)(fc_buf) = (f32)anim_id;
        *(s16 *)(fc_buf + 4) = -1;
        *(s16 *)(fc_buf + 6) = 0;
        *(f32 *)(fc_buf + 8) = 0.0f;
        CHR_ReturnFrameConstructor(fc_buf, this_ + 0x1c94, this_[0x927], fc_buf);

        *(u8 **)(interp_buf) = dst_frame;
        *(u32 *)(interp_buf + 4) = *(u32 *)(fc_buf);
        *(Vec3F *)(interp_buf + 8) = *(Vec3F *)(this_ + 0x88c);
        *(Vec3F *)(interp_buf + 0x14) = *(Vec3F *)(fc_buf + 8);
        *(f32 *)(interp_buf + 0x20) = *(f32 *)(this_ + 0x8c4);
        *(u16 *)(interp_buf + 0x24) = *(u16 *)(fc_buf + 0x24);
        *(u8 **)(interp_buf + 0x28) = src_frame;
        CHR_FrameInterpolate(interp_buf, interp_buf);
    } else {
        *(f32 *)(fc_buf) = 0.0f;
        *(u16 *)(fc_buf + 4) = *(u16 *)(this_ + 0x1c40);
        *(u16 *)(fc_buf + 6) = *(u16 *)(this_ + 0x1c42);
        *(f32 *)(fc_buf + 8) = *(f32 *)(this_ + 0x1c3c);
        *(u8 **)(interp_buf + 0x28) = src_frame;
        CHR_ReturnFrameConstructor(fc_buf, this_ + 0x1c94, this_[0x927], fc_buf);
        CHR_FrameInterpolate(interp_buf, interp_buf);
    }

    if (flag) {
        func_800B08EC(this_ + 0x964, this_ + 0x1c94, interp_buf, *(u16 *)(this_ + 0x1c46));
    }

    *(Vec3F *)(this_ + 0x88c) = *(Vec3F *)(interp_buf + 8);

    PSR_MATRIX *cam_mtx = (PSR_MATRIX *)0x800FB580;
    PSR_MATRIX temp_mtx;
    temp_mtx = *cam_mtx;

    Vec3F face_dir;
    face_dir.x = *(f32 *)(this_ + 0x88c);
    face_dir.y = *(f32 *)(this_ + 0x890);
    face_dir.z = *(f32 *)(this_ + 0x894);
    MATHS_SetMatrixToFace__FP10PSR_MATRIXP5Vec3F(&temp_mtx, *(Vec3F **)(this_ + 0x8a0));
    MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0((Vec3F *)(this_ + 0x7dd8), &temp_mtx, (Vec3F *)fc_buf);
}

// 11. 0x8003665C (612 bytes)
void Reset__11CPlayerAnim(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    *(u32 *)(this_ + 0x7df4) = 0;
    this_[0x1c48] = 0xff;
    *(u32 *)(this_ + 0x938) = 0;
    *(u16 *)(this_ + 0x1c46) = 0;

    u8 *basic_info = *(u8 **)(this_ + 0x84c);
    u8 charId = basic_info[3];
    Reset__11CFacialAnimP23CHARACTER_FUNCTION_DATAPUcUc((ResearchFacialAnim *)(this_ + 0x850), this_ + 0x1c24, this_ + 0x7e04, charId);

    if (*(u32 *)(this_ + 0x7e30) != 0) {
        *(u32 *)(this_ + 0x7dfc) = 0;
        u8 *gameGlob = *(u8 **)0x801A5B44;
        void *audio = *(void **)(gameGlob + 0x30000 - 0x276c);
        if (IsEventActive__6CAudioPv(audio, this_ + 0x958)) {
            StopEvent__6CAudioPv(audio, this_ + 0x958);
        }
    }

    this_[0x7e04] = 9;
    u8 *player = *(u8 **)(this_ + 0x834);
    if (basic_info[0] == 0) {
        *(s16 *)(player + 0x10000 - 0x4c1a) = (s16)(basic_info[1] * 30 + 1);
        u8 *gameGlob = *(u8 **)0x801A5B44;
        void *cam = *(void **)(gameGlob + 0x30000 - 0x2788);
        func_8002B2E8(cam, player + 0x10000 - 0x4cd0, player + 0x10000 - 0x4cc4, 1, 1);
        player[0x10000 - 0x4c0f] = 0;
        func_8002BE8C(cam);
        this_[0x93c] = 2;
    } else {
        *(s16 *)(player + 0x10000 - 0x4c1a) = 0;
    }

    *(u32 *)(this_ + 0x7dfc) |= 0x10;
    StartNewAnim__11CPlayerAnimUc(this_, this_[0x7e04]);

    u32 flags = *(u32 *)(this_ + 0x7dfc);
    flags = (flags & ~1) | 0x10;
    *(u32 *)(this_ + 0x7dfc) = flags;

    this_[0x92b] = 0x6f;
    this_[0x7e06] = 0;
    *(f32 *)(this_ + 0x7de4) = 0.0f;
    *(f32 *)(this_ + 0x7dd8) = 0.0f;
    *(f32 *)(this_ + 0x7ddc) = 0.0f;
    *(f32 *)(this_ + 0x7de0) = 0.0f;
    this_[0x929] = 0;
    *(f32 *)(this_ + 0x7de8) = 0.0f;
    *(u32 *)(this_ + 0x930) = 0;
    *(s16 *)(this_ + 0x7df8) = 0;
    *(s16 *)(this_ + 0x7e00) = 0;
    this_[0x92d] = 0;

    Initialise__13CPlayerObjectUc((ResearchPlayerObject *)(player + 0x10000 - 0x7890), basic_info[2]);
    SetupPancakeTextures__8CTexSwapP24CHARACTERSET_INFORMATION((ResearchTexSwap *)(player + 0x10000 - 0x4fac), (CHARACTERSET_INFORMATION *)0);

    this_[0x942] = 0;
    *(s16 *)(this_ + 0x93e) = -1;
    *(s16 *)(this_ + 0x7e08) = -1;
    *(s16 *)(this_ + 0x7e02) = 0;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    void *audio = *(void **)(gameGlob + 0x30000 - 0x276c);
    func_8007B9F8(audio, this_ + 0x948);
    func_8007B9F8(audio, this_ + 0x950);
    func_8007B9F8(audio, this_ + 0x958);
    func_8007B9F8(audio, this_ + 0x7e0c);
    func_8007B9F8(audio, this_ + 0x7e14);
    func_8007B9F8(audio, this_ + 0x7e1c);
}

// 12. 0x800363E0 (636 bytes)
void Initialise__11CPlayerAnimP5Vec3FN21P15PLYR_BASIC_INFOUc(void *this_ptr, Vec3F *pos, Vec3F *rot, Vec3F *scale, void *basic_info_ptr, u8 costume) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *basic_info = (u8 *)basic_info_ptr;
    *(void **)(this_ + 0x84c) = basic_info;
    *(u32 *)(this_ + 0x7e30) = 0;

    u8 pIdx = basic_info[2];
    u8 charId = basic_info[3];
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + 0x520 + pIdx * 0xb400;
    *(void **)(this_ + 0x834) = player;

    const char *char_data_root = (const char *)0x8017D468;
    const char *char_name = char_data_root + charId * 0xd8;

    u8 num_anims = *(u8 *)(player + 0x10000 - 0x4c6e);
    this_[0x838] = num_anims;
    for (int i = 0; i < 3; i++) {
        if (i < (int)num_anims) {
            *(u32 *)(this_ + 0x83c + i * 4) = *(u32 *)(player + 0x10000 - 0x4c6c + i * 4);
        } else {
            *(u32 *)(this_ + 0x83c + i * 4) = 0;
        }
    }

    char path[256];
    *(void **)(this_ + 0x848) = player + 0x10000 - 0x4c60;
    strcpy(path, char_name + 0x40);
    strcat(path, char_name + 0x60);
    PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION((char *)path, (CHARACTERSET_INFORMATION *)(this_ + 0x1c94));

    for (int i = 0; i <= 0x5e; i++) {
        *(u8 *)(this_ + 0x8c8 + i) = CHR_ReturnAnimWithID(this_ + 0x1c94, (u8)i);
    }

    u16 *anim_table = (u16 *)0x8017D03C;
    u16 offset = 0;
    for (int i = 0; i <= 0x4b; i++) {
        u8 *entry = (u8 *)anim_table + i * 0xe;
        *(u16 *)(entry + 6) = offset;
        offset += entry[4];
    }

    *(u32 *)(this_ + 0x1c28) = 0;
    *(u16 *)(this_ + 0x1c4a) = 4;
    *(Vec3F **)(this_ + 0x898) = pos;
    *(Vec3F **)(this_ + 0x89c) = rot;
    *(Vec3F **)(this_ + 0x8a0) = scale;
    *(void **)(this_ + 0x7df0) = player + 0x10000 - 0x5008;
    this_[0x7e07] = costume;

    if (costume != 0) {
        char alt_path[256];
        strcpy(alt_path, char_name + 0x40);
        strcat(alt_path, char_name + 0x6e + costume * 0xe);
        PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION((char *)alt_path, (CHARACTERSET_INFORMATION *)(this_ + 0x3cd8));
    }

    if (charId != 9) {
        const char *skin_name = (const char *)(0x8017CB80 + char_name[0xd2] * 64);
        PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION((char *)skin_name, (CHARACTERSET_INFORMATION *)(this_ + 0x5d1c));
    }

    if (this_[0x7e07] == 0) {
        Initialise__8CTexSwapP24CHARACTERSET_INFORMATIONUcUc((ResearchTexSwap *)(player + 0x10000 - 0x4fac), (CHARACTERSET_INFORMATION *)(this_ + 0x1c94), charId, costume);
    } else {
        Initialise__8CTexSwapP24CHARACTERSET_INFORMATIONUcUc((ResearchTexSwap *)(player + 0x10000 - 0x4fac), (CHARACTERSET_INFORMATION *)(this_ + 0x3cd8), charId, costume);
    }

    this_[0x93c] = 0;
    *(u32 *)(this_ + 0x7e24) = 0;
    *(u32 *)(this_ + 0x7e28) = 0;
    *(u32 *)(this_ + 0x7e2c) = 0;
}

// 13. 0x8003D6F8 (772 bytes)
void Render__10CPlayerHatP10PSR_MATRIX(void *this_ptr, PSR_MATRIX *mtx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *hat_obj = *(u8 **)(this_ + 0x30);
    if (!hat_obj) return;

    u8 *char_info = *(u8 **)(this_ + 0x24);
    if (!char_info) return;

    u8 pIdx = *(u8 *)(this_ + 0x3e);
    PSR_SetCurrentLightingEnv((void *)(u32)pIdx);

    Vec3F joint_pos;
    u16 joint_idx = *(u16 *)(char_info + 0x2582);
    u8 charId = *(u8 *)(char_info + 0x10000 - 0x4c7d);
    const char *char_data_root = (const char *)0x8017D468;
    const char *char_entry = char_data_root + charId * 0xd8;
    u8 joint_id = *(u8 *)(char_entry + 0xc8);

    CHR_ReturnSkinnedJointPosition(&joint_pos, char_info + 0x25d0, joint_idx, joint_id);

    f32 *offsets = (f32 *)(0x8017F000 + charId * 0xc);
    Vec3F offset_pos;
    offset_pos.x = joint_pos.x + offsets[0];
    offset_pos.y = joint_pos.y + offsets[1];
    offset_pos.z = joint_pos.z + offsets[2];

    PSR_MATRIX *skin_mtx = (PSR_MATRIX *)(char_info + 0x12a0 + joint_id * 64);
    Vec3F tf1, tf2;
    MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0(&tf1, skin_mtx, &offset_pos);
    MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0(&tf2, mtx, (Vec3F *)(this_ + 0x40));

    Vec3F *hat_angles = (Vec3F *)(0x8017F084 + charId * 12);
    PSR_MATRIX rot_mtx;
    SetRotation__10CRotMatrixG5Vec3Ff(&rot_mtx, hat_angles, 1.0f);
    MATHS_NormaliseMatrix__FP10PSR_MATRIX(&rot_mtx);

    PSR_MATRIX mul1, mul2;
    MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20(&mul1, &rot_mtx, skin_mtx);
    MATHS_NormaliseMatrix__FP10PSR_MATRIX(&mul1);
    MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20(&mul2, &mul1, mtx);

    f32 hat_scale = *(f32 *)(char_info + 0x2c);
    *(f32 *)(this_ + 0x10) = mul2.m[0][0] * hat_scale;
    *(f32 *)(this_ + 0x14) = mul2.m[0][1] * hat_scale;
    *(f32 *)(this_ + 0x18) = mul2.m[0][2] * hat_scale;
    *(f32 *)(this_ + 0x20) = mul2.m[1][0] * hat_scale;
    *(f32 *)(this_ + 0x24) = mul2.m[1][1] * hat_scale;
    *(f32 *)(this_ + 0x28) = mul2.m[1][2] * hat_scale;
    *(f32 *)(this_ + 0x30) = mul2.m[2][0] * hat_scale;
    *(f32 *)(this_ + 0x34) = mul2.m[2][1] * hat_scale;
    *(f32 *)(this_ + 0x38) = mul2.m[2][2] * hat_scale;

    func_800B8B68(this_, this_ + 0x10);
    PSR_SetCurrentLightingEnv(0);
}

// 14. 0x8003CFF8 (716 bytes)
void func_8003CFF8(void *marker_mgr, void *player_anim, PSR_MATRIX *mtx) {
    if (*(u32 *)0x801A5C00 == 0) return;
    u8 *mgr = (u8 *)marker_mgr;
    u8 *anim = (u8 *)player_anim;
    u8 pIdx = *(u8 *)(anim + 0x838);
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *matchState = *(u8 **)(gameGlob + 0x518);
    if (!matchState) return;

    if (matchState[0x5be] == 0 && pIdx > 1) {
        pIdx = 1;
    }

    u8 *slot = mgr + pIdx * 0x9c;
    if ((*(u32 *)(gameGlob + 0x500) & 0x00ffff00) != 0) {
        return;
    }

    *(u32 *)(mgr + 0x270) = 1;
    u8 *basic_info = *(u8 **)(anim + 0x84c);
    u8 charId = basic_info[3];
    const char *char_data_root = (const char *)0x8017D468;
    const char *char_entry = char_data_root + charId * 0xd8;
    u8 joint_id = *(u8 *)(char_entry + 0xc8);

    Vec3F joint_pos;
    CHR_ReturnSkinnedJointPosition(&joint_pos, anim + 0x25d0, *(u16 *)(anim + 0x2582), joint_id);

    PSR_MATRIX *skin_mtx = (PSR_MATRIX *)(anim + 0x12a0 + joint_id * 64);
    Vec3F tf1, tf2;
    MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0(&tf1, skin_mtx, &joint_pos);
    MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0(&tf2, mtx, &tf1);

    f32 *offsets = (f32 *)0x8017EFC0;
    tf2.y += offsets[charId] + *(f32 *)0x8017EFA0;

    void *cam = *(void **)(gameGlob + 0x30000 - 0x2788);
    Vec3F cam_pos = *(Vec3F *)((u8 *)cam + 0x2f8);
    Vec3F to_cam;
    to_cam.x = cam_pos.x - *(f32 *)(anim + 0x10000 - 0x4d0c);
    to_cam.y = cam_pos.y - *(f32 *)(anim + 0x10000 - 0x4d08);
    to_cam.z = cam_pos.z - *(f32 *)(anim + 0x10000 - 0x4d04);

    if (to_cam.x == 0.0f && to_cam.z == 0.0f) {
        to_cam.x = 1.0f;
    }
    MATHS_VectorNormalise__FP5Vec3F(&to_cam);

    PSR_MATRIX face_mtx;
    MATHS_SetMatrixToFace__FP10PSR_MATRIXP5Vec3F(&face_mtx, &to_cam);

    f32 scale = *(f32 *)(anim + 0x2c);
    *(f32 *)(slot + 0x10) = face_mtx.m[0][0] * scale;
    *(f32 *)(slot + 0x14) = face_mtx.m[0][1] * scale;
    *(f32 *)(slot + 0x18) = face_mtx.m[0][2] * scale;
    *(f32 *)(slot + 0x20) = face_mtx.m[1][0] * scale;
    *(f32 *)(slot + 0x24) = face_mtx.m[1][1] * scale;
    *(f32 *)(slot + 0x28) = face_mtx.m[1][2] * scale;
    *(f32 *)(slot + 0x30) = face_mtx.m[2][0] * scale;
    *(f32 *)(slot + 0x34) = face_mtx.m[2][1] * scale;
    *(f32 *)(slot + 0x38) = face_mtx.m[2][2] * scale;

    if (*(u32 *)0x8017EFEC != 0) {
        f32 prev_y = ((f32 *)0x8017EFF0)[pIdx];
        if (prev_y != 0.0f) {
            tf2.y = tf2.y * 0.4f + prev_y * 0.6f;
        }
        ((f32 *)0x8017EFF0)[pIdx] = tf2.y;
    }

    *(Vec3F *)(slot + 0x40) = tf2;

    if (*(u32 *)(mgr + 0x270) != 0) {
        func_800B8B68((void *)0x801BB980, slot + 0x10);
    }
}

// 15. 0x80045920 (824 bytes)
void ThrowOtherPlayer__13CPlayerObjectP5Vec3Ffb(void *this_ptr, Vec3F *dir, f32 force, u32 flag) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *player = *(u8 **)this_;
    u8 *other = *(u8 **)(this_ + 0x48);
    if (!other) return;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    void *env = *(void **)(gameGlob + 0x30000 - 0x2784);

    *(f32 *)(other + 0x10000 - 0x502c) = *(f32 *)(player + 0x10000 - 0x502c);
    *(f32 *)(other + 0x10000 - 0x5024) = *(f32 *)(player + 0x10000 - 0x5024);

    DoPreThrowCollisionCheck__12CEnvironmentP5Vec3FT1f(env, (Vec3F *)(other + 0x10000 - 0x502c), *(f32 *)(other + 0x10000 - 0x5030));

    *(f32 *)(other + 0x10000 - 0x4d0c) = *(f32 *)(other + 0x10000 - 0x502c);
    *(f32 *)(other + 0x10000 - 0x4d08) = *(f32 *)(other + 0x10000 - 0x5028) - *(f32 *)(other + 0x10000 - 0x5030);
    *(f32 *)(other + 0x10000 - 0x4d04) = *(f32 *)(other + 0x10000 - 0x5024);

    *(f32 *)(other + 0x10000 - 0x4d00) = *(f32 *)(other + 0x10000 - 0x502c);
    *(f32 *)(other + 0x10000 - 0x4cfc) = *(f32 *)(other + 0x10000 - 0x5028);
    *(f32 *)(other + 0x10000 - 0x4cf8) = *(f32 *)(other + 0x10000 - 0x5024);

    *(f32 *)(other + 0x10000 - 0x4d24) = dir->x * force;
    *(f32 *)(other + 0x10000 - 0x4d20) = dir->y * force;
    *(f32 *)(other + 0x10000 - 0x4d1c) = dir->z * force;

    *(u8 *)(other + 0x10000 - 0x4c0c) = 0;
    *(u32 *)(other + 0x10000 - 0x4c20) &= ~0x00000003;
    *(u32 *)(other + 0x10000 - 0x4c20) &= ~0x0000000c;
    *(u32 *)(other + 0x10000 - 0x78d0) |= 0x200;
    *(void **)(other + 0x10000 - 0x4c44) = player;
    *(u32 *)(other + 0x10000 - 0x4c20) |= 0x00800000;
    *(u8 *)(other + 0x10000 - 0x4c40) = 5;

    Vec3F vel;
    vel.x = *(f32 *)(other + 0x10000 - 0x4d18);
    vel.y = *(f32 *)(other + 0x10000 - 0x4d14);
    vel.z = *(f32 *)(other + 0x10000 - 0x4d10);
    MATHS_VectorNormalise__FP5Vec3F(&vel);
    f32 angle = MATHS_GetXZAngleOfVec__FP5Vec3F(&vel);
    angle -= 90.0f;
    if (angle < 0.0f) angle += 360.0f;
    MATHS_XZAngleToNormalisedVec__FP5Vec3Ff((Vec3F *)(other + 0x10000 - 0x4d18), angle);

    void *cam = *(void **)(gameGlob + 0x30000 - 0x2788);
    if (this_[0x2c] != 0xc7) {
        func_8002B37C(cam, this_[0x2c]);
        this_[0x2c] = 0xc7;
    }
    if (this_[0x2d] != 0xc7) {
        func_8002B37C(cam, this_[0x2d]);
        this_[0x2d] = 0xc7;
    }

    *(s16 *)(player + 0x10000 - 0x781c) = 0;
    if (*(u32 *)(other + 0x10000 - 0x7828) == 0 && flag) {
        *(u32 *)(other + 0x10000 - 0x78c8) |= 0x400;
    }

    *(void **)(this_ + 0x48) = 0;
}

// 16. 0x80045C58 (984 bytes)
void func_80045C58(void *this_ptr, Vec3F *dir, f32 force, bool flag) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *player = *(u8 **)this_;
    u8 *other = *(u8 **)(this_ + 0x48);
    if (!other) return;

    u32 fps = *(u32 *)0x800FC960;
    f32 f13 = (f32)fps * (1.0f / 6.0f);

    u8 *char_info = *(u8 **)(player + 0x10000 - 0x4c60);
    Vec3F pos;
    pos.x = *(f32 *)(char_info + 0x10000 - 0x4d00) + *(f32 *)(char_info + 0x10000 - 0x4ce8) * f13;
    pos.y = *(f32 *)(char_info + 0x10000 - 0x4cfc) + 4.0f + *(f32 *)(char_info + 0x10000 - 0x4ce4) * f13;
    pos.z = *(f32 *)(char_info + 0x10000 - 0x4cf8) + *(f32 *)(char_info + 0x10000 - 0x4ce0) * f13;

    *(f32 *)(other + 0x10000 - 0x502c) = *(f32 *)(player + 0x10000 - 0x502c);
    *(f32 *)(other + 0x10000 - 0x5024) = *(f32 *)(player + 0x10000 - 0x5024);

    Vec3F diff;
    diff.x = pos.x - *(f32 *)(other + 0x10000 - 0x502c);
    diff.y = pos.y - *(f32 *)(other + 0x10000 - 0x5028);
    diff.z = pos.z - *(f32 *)(other + 0x10000 - 0x5024);

    Vec3F xz_diff = diff;
    xz_diff.y = 0.0f;
    f32 dist = MATHS_VectorMagnitude__FP5Vec3F(&xz_diff);
    f32 t = dist / force;
    f32 vel_y = (diff.y - *(f32 *)0x801A5C20 * 0.5f * t * t) / t;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    void *env = *(void **)(gameGlob + 0x30000 - 0x2784);
    DoPreThrowCollisionCheck__12CEnvironmentP5Vec3FT1f(env, (Vec3F *)(other + 0x10000 - 0x502c), *(f32 *)(other + 0x10000 - 0x5030));

    *(f32 *)(other + 0x10000 - 0x4d0c) = *(f32 *)(other + 0x10000 - 0x502c);
    *(f32 *)(other + 0x10000 - 0x4d08) = *(f32 *)(other + 0x10000 - 0x5028) - *(f32 *)(other + 0x10000 - 0x5030);
    *(f32 *)(other + 0x10000 - 0x4d04) = *(f32 *)(other + 0x10000 - 0x5024);

    *(f32 *)(other + 0x10000 - 0x4d00) = *(f32 *)(other + 0x10000 - 0x502c);
    *(f32 *)(other + 0x10000 - 0x4cfc) = *(f32 *)(other + 0x10000 - 0x5028);
    *(f32 *)(other + 0x10000 - 0x4cf8) = *(f32 *)(other + 0x10000 - 0x5024);

    *(f32 *)(other + 0x10000 - 0x4d24) = dir->x * force;
    *(f32 *)(other + 0x10000 - 0x4d20) = vel_y;
    *(f32 *)(other + 0x10000 - 0x4d1c) = dir->z * force;

    *(u8 *)(other + 0x10000 - 0x4c0c) = 0;
    *(u32 *)(other + 0x10000 - 0x4c20) &= ~0x00000003;
    *(u32 *)(other + 0x10000 - 0x4c20) &= ~0x0000000c;
    *(u32 *)(other + 0x10000 - 0x78d0) |= 0x200;
    *(void **)(other + 0x10000 - 0x4c44) = player;
    *(u32 *)(other + 0x10000 - 0x4c20) |= 0x00800000;
    *(u8 *)(other + 0x10000 - 0x4c40) = 5;

    Vec3F vel;
    vel.x = *(f32 *)(other + 0x10000 - 0x4d18);
    vel.y = *(f32 *)(other + 0x10000 - 0x4d14);
    vel.z = *(f32 *)(other + 0x10000 - 0x4d10);
    MATHS_VectorNormalise__FP5Vec3F(&vel);
    f32 angle = MATHS_GetXZAngleOfVec__FP5Vec3F(&vel);
    angle -= 90.0f;
    if (angle < 0.0f) angle += 360.0f;
    MATHS_XZAngleToNormalisedVec__FP5Vec3Ff((Vec3F *)(other + 0x10000 - 0x4d18), angle);

    void *cam = *(void **)(gameGlob + 0x30000 - 0x2788);
    if (this_[0x2c] != 0xc7) {
        func_8002B37C(cam, this_[0x2c]);
        this_[0x2c] = 0xc7;
    }

    if (this_[0x2d] != 0xc7) {
        func_8002B37C(cam, this_[0x2d]);
        this_[0x2d] = 0xc7;
    }

    *(s16 *)(player + 0x10000 - 0x781c) = 0;
    if (*(u32 *)(other + 0x10000 - 0x7828) == 0 && flag) {
        *(u32 *)(other + 0x10000 - 0x78c8) |= 0x400;
    }

    this_[0x3d] = 0;
    this_[0x3e] = 0x63;
    *(void **)(this_ + 0x48) = 0;
}


// =============================================================================
// BATCH 34 FUNCTIONS (Combat, OSD & Attack Controllers, 16 functions)
// =============================================================================

int sprintf(char *str, const char *format, ...);
void TJ_RenderFormattedString__FP24_PSR_FORMATTED_TEXT_DATAffPce(void *textData, f32 x, f32 y, const char *fmt, ...);
void func_8005E70C(void *osd);
void func_800B42EC(void *shaderData, void *color, f32 f1, f32 f2, f32 f3, f32 f4);
void SetAnalogToDigitalCopying__12CControllersb(void *ctrls, bool b);
void ResetLabLift__12CWeakTerrainff(void *lift, f32 f1, f32 f2);
u32 func_800871F4(u32 in_inputs, u8 p3, u32 idx);
void PSR_SFX_RenderInterfaceFlat(void *sfx, void *tex, void *color, f32 x, f32 w, f32 y, f32 h);
void PSR_SFX_SetInterfaceAngle(f32 a1, f32 a2, f32 a3, f32 a4);
f32 func_8000BC6C(void *textData, char *str, f32 scale);
char *TXT_GetString__FUs(u16 strId);

// 1. 0x80047E10 (28 bytes)
void ResetPowerup__12CPlayerStats(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    *(u8 *)(this_ + 0x14) = 0;
    *(f32 *)(this_ + 0x10) = 0.0f;
    *(f32 *)(this_ + 0xC) = 0.0f;
}

// 2. 0x80044A54 (296 bytes)
void func_80044A54(void *this_ptr, u32 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    *(u8 *)(this_ + 0x3E) = 0x63;
    *(u8 *)(this_ + 0x3D) = 0;
    *(u8 *)(this_ + 4) = (u8)pIdx;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + pIdx * 0xB400 + 0x520;
    *(f32 *)(this_ + 0x34) = 0.0f;
    *(u32 *)(this_ + 0x48) = 0;
    *(u32 *)(this_ + 0x38) = 0;
    *(u8 **)(this_ + 0) = player;

    u8 *pOffset = player + 0x10000;
    u32 fps = *(u32 *)0x800FC960;
    f32 fval;
    if (*(u8 *)(pOffset - 0x4C14) != 0) {
        fval = (f32)(fps * 10);
    } else {
        fval = (f32)(fps * 3);
    }
    *(f32 *)(this_ + 0x30) = fval;

    u8 *ptr4f8 = *(u8 **)(gameGlob + 0x4F8);
    *(f32 *)(this_ + 0x14) = *(f32 *)(ptr4f8 + 0) - 100.0f;
    *(f32 *)(this_ + 0x18) = *(f32 *)(ptr4f8 + 4) + 35.0f;
    *(f32 *)(this_ + 0x1C) = *(f32 *)(ptr4f8 + 8);
    *(f32 *)(this_ + 0x20) = *(f32 *)(ptr4f8 + 0xC);
    *(f32 *)(this_ + 0x24) = *(f32 *)(ptr4f8 + 0x10) + 35.0f;
    *(u8 *)(this_ + 0x2D) = 0xC7;
    *(f32 *)(this_ + 0x28) = *(f32 *)(ptr4f8 + 0x14) - 100.0f;
    *(u8 *)(this_ + 0x2C) = 0xC7;
}

// 3. 0x800621A4 (536 bytes)
void func_800621A4(void *this_ptr, u32 pIdx);
#ifndef WOTW_FRONTEND_MODULE
void func_800621A4(void *this_ptr, u32 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + pIdx * 0xB400 + 0x520;
    u32 r11 = *(u32 *)(this_ + 0x92C + pIdx * 4);
    if (r11 == 0) {
        *(u32 *)(this_ + 0x93C + pIdx * 0x14) = 0;
        return;
    }
    u32 off14 = pIdx * 0x14;
    u8 *pOffset = player + 0x10000;
    if (*(u32 *)(this_ + 0x93C + off14) == 0) {
        f32 dx = *(f32 *)(pOffset - 0x7964) - *(f32 *)(pOffset - 0x4D0C);
        f32 dy = (*(f32 *)(pOffset - 0x7964 + 4) + 8.0f) - *(f32 *)(pOffset - 0x4D0C + 4);
        f32 dz = *(f32 *)(pOffset - 0x7964 + 8) - *(f32 *)(pOffset - 0x4D0C + 8);
        *(f32 *)(this_ + 0x944 + off14) = dx;
        *(f32 *)(this_ + 0x948 + off14) = dy;
        *(f32 *)(this_ + 0x94C + off14) = dz;
        *(u32 *)(this_ + 0x93C + off14) = 1;
    }

    Vec3F pos;
    pos.x = *(f32 *)(pOffset - 0x4D0C) + *(f32 *)(this_ + 0x944 + off14);
    pos.y = *(f32 *)(pOffset - 0x4D0C + 4) + *(f32 *)(this_ + 0x948 + off14);
    pos.z = *(f32 *)(pOffset - 0x4D0C + 8) + *(f32 *)(this_ + 0x94C + off14);

    Vec3F screenPos;
    MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0(&screenPos, *(PSR_MATRIX **)(*(u8 **)0x801A5B44 + 0x270), &pos);

    f32 f31 = (screenPos.x - 1728.0f) / 640.0f - 0.05f;
    f32 f30 = (screenPos.y - 1808.0f) / 480.0f;

    char buf[16];
    u8 val = *(u8 *)(this_ + 0x940 + off14);
    sprintf(buf, "%d", val);

    *(f32 *)(this_ + 0x14) = 0.05f;
    *(u32 *)(this_ + 0x18) = 0;
    TJ_RenderFormattedString__FP24_PSR_FORMATTED_TEXT_DATAffPce((void *)(this_ + 0x10), f31, f30, buf);
    *(u32 *)(this_ + 0x92C + pIdx * 4) = 0;
}
#endif

// 4. 0x80065950 (676 bytes)
void ComputeFadeLevels__4COSDUc(void *this_ptr, u8 flag);
void ProcessBouncingText__4COSD(void *this_ptr);

void Render__4COSD(void *this_ptr);
#ifndef WOTW_FRONTEND_MODULE
void Render__4COSD(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    *(u8 *)0x801A5C9C = (*(u32 *)0x801A5BF4 != 0) ? 1 : 0;
    ComputeFadeLevels__4COSDUc(this_, *(u8 *)0x801A5C9C);

    u8 state = *(u8 *)(this_ + 0xA18);
    if (state == 2) {
        if (*(u32 *)(this_ + 0x28) == 0) {
            RenderPauseMenu__4COSD(this_);
            goto finish;
        }
    } else if (state == 0) {
        goto finish;
    } else if (state == 4) {
        func_8005E70C(this_);
        goto finish;
    } else if (state < 4) {
        func_8005EE68(this_);
        goto finish;
    } else if (state == 5) {
        func_8006573C(this_);
        goto finish;
    }

    if (*(u32 *)(this_ + 0xA0C) == 0) {
        return;
    }

    {
        u8 counter = *(u8 *)(this_ + 0x2C) + 1;
        *(u8 *)(this_ + 0x2C) = counter;
        if (counter == 0x24) {
            *(u8 *)(this_ + 0x2C) = 0;
        }

        u8 *gameGlob = *(u8 **)0x801A5B44;
        u8 *match = *(u8 **)(gameGlob + 0x518);
        if (match[0x5BE] == 4 && *(u32 *)(match + 0x5CC) == 0) {
            u8 numPlayers = *(u8 *)(gameGlob + 0x30000 - 0x278C);
            for (u8 i = 0; i < numPlayers; i++) {
                func_8006087C(this_, i, 0);
            }
            func_800623BC(this_);
            for (u8 i = 0; i < numPlayers; i++) {
                func_8006087C(this_, i, 1);
            }
        } else {
            u8 numTeams = *(u8 *)(gameGlob + 0x30000 - 0x278B);
            for (u8 i = 0; i < numTeams; i++) {
                if (*(u32 *)(this_ + 0x9D8 + i * 4) != 0) {
                    u8 val = *(u8 *)(this_ + 0x9E8 + i) + 1;
                    *(u8 *)(this_ + 0x9E8 + i) = val;
                    if (val == 0x2D) {
                        *(u32 *)(this_ + 0x9D8 + i * 4) = 0;
                    }
                }
                RenderTeamOSD__4COSDUcUc(this_, i, 0);
            }
            RenderGenericOSD__4COSD(this_);
            for (u8 i = 0; i < numTeams; i++) {
                RenderTeamOSD__4COSDUcUc(this_, i, 1);
            }
        }
    }

finish:
    if (*(u32 *)(this_ + 0xA0C) != 0 && *(u8 *)(this_ + 0xA18) != 2) {
        ProcessBouncingText__4COSD(this_);
    }
}
#endif

// 5. 0x80061ACC (728 bytes)
void func_80061ACC(void *this_ptr, u32 pIdx);
#ifndef WOTW_FRONTEND_MODULE
void func_80061ACC(void *this_ptr, u32 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 idx = *(u8 *)0x801A5C98;
    u8 *r31 = (u8 *)0x80182E80 + idx * 0xA8;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + pIdx * 0xB400 + 0x520;
    u8 *r27 = player + 0x10000 - 30788;

    u32 color[4];
    color[0] = 0x7F;
    color[1] = 0x7F;
    color[2] = 0x7F;
    color[3] = *(u32 *)(this_ + 0x994);

    u16 timerVal = *(u16 *)(r27 + 0x28);
    if (timerVal == 0) {
        *(f32 *)(this_ + 0x5FC + pIdx * 4) = 0.0f;
        return;
    }

    f32 f31 = 0.0f;
    u8 numPlayers = *(u8 *)(gameGlob + 0x30000 - 0x278C);
    for (u8 other = 0; other < numPlayers; other++) {
        if (other == (u8)pIdx) continue;
        u8 *otherP = gameGlob + other * 0xB400;
        u16 otherVal = *(u16 *)(otherP + 0x10000 - 0x72FC);
        if (otherVal != 0 && otherVal < timerVal) {
            f31 += 0.1f;
        }
    }

    if (f31 == 0.0f) {
        f32 current = *(f32 *)(this_ + 0x5FC + pIdx * 4);
        if (current > 0.0f) {
            current *= 0.8f;
            *(f32 *)(this_ + 0x5FC + pIdx * 4) = current;
            f31 = current;
        }
    } else {
        *(f32 *)(this_ + 0x5FC + pIdx * 4) = f31;
    }

    PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, *(void **)(this_ + 0x6AC), color,
                                *(f32 *)(r31 + 0) + f31, *(f32 *)(r31 + 8),
                                *(f32 *)(r31 + 4) + f31, *(f32 *)(r31 + 12));

    u32 fps = *(u32 *)0x800FC960;
    u16 step = (u16)(fps * 3);
    while (step > timerVal) {
        f32 angX = *(f32 *)(this_ + 0x5C + step * 8);
        f32 angY = *(f32 *)(this_ + 0x60 + step * 8);
        f32 needleX = (*(f32 *)(r31 + 0) + *(f32 *)(r31 + 4)) * 0.5f + f31;
        f32 needleY = (*(f32 *)(r31 + 8) + *(f32 *)(r31 + 12)) * 0.5f;
        PSR_SFX_SetInterfaceAngle(angX, angY, needleX, needleY);
        PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, *(void **)(this_ + 0x6B0), color,
                                    *(f32 *)(r31 + 0) + f31, *(f32 *)(r31 + 8),
                                    *(f32 *)(r31 + 4) + f31, *(f32 *)(r31 + 12));
        step = (u16)(step - fps / 10);
    }

    PSR_SFX_SetInterfaceAngle(0.0f, 0.0f, 0.0f, 0.0f);
    PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, *(void **)(this_ + 0x6B4), color,
                                *(f32 *)(r31 + 0) + f31, *(f32 *)(r31 + 8),
                                *(f32 *)(r31 + 4) + f31, *(f32 *)(r31 + 12));
}
#endif

// 6. 0x8006093C (784 bytes)
void func_8006093C(void *this_ptr, u32 pIdx);
#ifndef WOTW_FRONTEND_MODULE
void func_8006093C(void *this_ptr, u32 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + pIdx * 0xB400 + 0x520;
    u8 *stats = player + 0x10000 - 30788;
    u32 off14 = pIdx * 0x14;

    if (*(u32 *)(stats + 0x1C) != 0) {
        *(f32 *)(this_ + 0x664 + off14) = 0.0f;
        u8 cnt = *(u8 *)(this_ + 0x660 + off14) + 1;
        *(u8 *)(this_ + 0x660 + off14) = cnt;
        if (cnt > 11) {
            *(u8 *)(this_ + 0x660 + off14) = 0;
        }
        return;
    }

    f32 health = *(f32 *)(stats + 0x18);
    f32 ratio = health / 100.0f;

    if (ratio == 1.0f && *(u32 *)(this_ + 0x65C + off14) == 0) {
        *(u32 *)(this_ + 0x65C + off14) = 1;
        u8 *p = *(u8 **)(this_ + 0x9EC + pIdx * 4);
        if (*(u8 *)(p + 0xB3EC) == 0 &&
            *(u32 *)(gameGlob + 0x30000 - 0x2730) == 0 &&
            *(u32 *)(gameGlob + 0x30000 - 0x272C) == 0) {
            char *s1 = TXT_GetString__FUs(0x19);
            char *s2 = TXT_GetString__FUs(0x1A);
            StartBouncingText__4COSDPcT1ffbT5(this_, s1, s2, 0.1f, 0.65f, 0, 1);
            void *aud = *(void **)(gameGlob + 0x30000 - 0x276C);
            u8 audBuf[16];
            StartCommentarySound__6CAudioi(audBuf, aud, 0);
            musunk_FUN_8007c274(this_ + 0x770, audBuf);
            musunk_FUN_8007c2f0(audBuf);
            *(u32 *)(this_ + 0x778) = *(u32 *)0x800FC960 * 5;
        }
    } else if (ratio != 1.0f) {
        *(u32 *)(this_ + 0x65C + off14) = 0;
    }

    if (ratio < 0.95f) {
        *(f32 *)(this_ + 0x664 + off14) = 0.0f;
        return;
    } else if (ratio < 1.0f) {
        f32 limit = (ratio - 0.95f) * 1.75f / 0.05f;
        *(f32 *)(this_ + 0x668 + off14) = limit;
        f32 step = limit / (31.0f - ratio * 30.0f);
        if (*(u32 *)(this_ + 0x66C + off14) != 0) {
            f32 val = *(f32 *)(this_ + 0x664 + off14) + step;
            *(f32 *)(this_ + 0x664 + off14) = val;
            if (val > limit) {
                *(u32 *)(this_ + 0x66C + off14) = 0;
                *(f32 *)(this_ + 0x664 + off14) = limit;
            }
        } else {
            f32 val = *(f32 *)(this_ + 0x664 + off14) - step;
            *(f32 *)(this_ + 0x664 + off14) = val;
            if (val < -limit) {
                *(u32 *)(this_ + 0x66C + off14) = 1;
                *(f32 *)(this_ + 0x664 + off14) = -limit;
            }
        }
    } else {
        *(f32 *)(this_ + 0x668 + off14) = 1.75f;
        if (*(u32 *)(this_ + 0x66C + off14) != 0) {
            f32 val = *(f32 *)(this_ + 0x664 + off14) + 1.75f;
            *(f32 *)(this_ + 0x664 + off14) = val;
            if (val > 1.75f) {
                *(u32 *)(this_ + 0x66C + off14) = 0;
                *(f32 *)(this_ + 0x664 + off14) = 1.75f;
            }
        } else {
            f32 val = *(f32 *)(this_ + 0x664 + off14) - 1.75f;
            *(f32 *)(this_ + 0x664 + off14) = val;
            if (val < -1.75f) {
                *(u32 *)(this_ + 0x66C + off14) = 1;
                *(f32 *)(this_ + 0x664 + off14) = -1.75f;
            }
        }
    }
}
#endif

// 7. 0x800612E4 (808 bytes)
void func_800612E4(void *this_ptr, u32 pIdx);
#ifndef WOTW_FRONTEND_MODULE
void func_800612E4(void *this_ptr, u32 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + pIdx * 0xB400 + 0x520;
    u8 *stats = player + 0x10000 - 30788;
    u8 idx = *(u8 *)0x801A5C98;
    u8 *r8 = (u8 *)0x80182E08 + idx * 0xA8;

    u32 colorA[4];
    colorA[0] = 0x7F;
    colorA[1] = 0x7F;
    colorA[2] = 0x7F;
    u8 pOffsetChar = *(u8 *)(player + 0x10000 - 0x4C7B);
    colorA[3] = *(u32 *)(this_ + 0x98C + (pOffsetChar + 3) * 4);

    u32 colorB[4];
    colorB[0] = 0x7F;
    colorB[1] = colorA[1];
    colorB[2] = colorA[2];
    colorB[3] = colorA[3];

    f32 base[6];
    base[0] = *(f32 *)(r8 + 0x18) + *(f32 *)0x80182F5C + *(f32 *)0x80182F58 * (f32)pOffsetChar;
    base[1] = *(f32 *)(r8 + 0x1C) + *(f32 *)0x80182F5C + *(f32 *)0x80182F58 * (f32)pOffsetChar;
    base[2] = *(f32 *)(r8 + 0x20) + *(f32 *)0x80182F60;
    base[3] = *(f32 *)(r8 + 0x24) + *(f32 *)0x80182F60;
    base[4] = *(f32 *)(r8 + 0x28);
    base[5] = *(f32 *)(r8 + 0x2C);

    u8 charType = *(u8 *)(player + 0x10000 - 0x4C7A);
    u32 tex = *(u32 *)(this_ + 0x6AC + (charType + 0x11) * 4);
    PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, (void *)tex, colorB, base[0], base[2], base[1], base[3]);

    f32 health = *(f32 *)(stats + 0x2C);
    f32 barX = base[0] + base[4] + (health * base[5]) / 100.0f;
    u16 shaderR = (u16)(u32)PSR_ReturnIndependentShaderFromID(gameGlob + 0x240, (char *)"HELR");

    u8 shaderData[24];
    *(u8 **)&shaderData[0] = gameGlob + 0x240;
    *(u16 *)&shaderData[4] = shaderR;
    *(u16 *)&shaderData[6] = 0;
    *(u16 *)&shaderData[8] = 0;
    *(u16 *)&shaderData[10] = (u16)(93 + ((s32)health * 148) / 100);
    *(u16 *)&shaderData[12] = 0x1F;

    func_800B42EC(shaderData, colorB, base[0], base[2], barX, base[3]);

    f32 shield = *(f32 *)(stats + 0x24);
    f32 shieldBarX = base[0] + base[4] + (shield * base[5]) / 100.0f;
    u16 shaderL = (u16)(u32)PSR_ReturnIndependentShaderFromID(gameGlob + 0x240, (char *)"HELF");

    u8 shaderData2[24];
    *(u8 **)&shaderData2[0] = gameGlob + 0x240;
    *(u16 *)&shaderData2[4] = shaderL;
    *(u16 *)&shaderData2[6] = 0;
    *(u16 *)&shaderData2[8] = 0;
    *(u16 *)&shaderData2[10] = (u16)(93 + ((s32)shield * 148) / 100);
    *(u16 *)&shaderData2[12] = 0x1F;

    func_800B42EC(shaderData2, colorB, base[0], base[2], shieldBarX, base[3]);
}
#endif

// 8. 0x8005F00C (816 bytes)
void InitialisePauseMenu__4COSDUc(void *this_ptr, u8 mode);

void OSD_EventHandler__FUiUiUi(u32 event, u32 param1, u32 param2);
#ifndef WOTW_FRONTEND_MODULE
void OSD_EventHandler__FUiUiUi(u32 event, u32 param1, u32 param2) {
    if (event == 0x105) {
        u8 *gameGlob = *(u8 **)0x801A5B44;
        u8 *osd = *(u8 **)(gameGlob + 0x30000 - 0x2774);
        u32 fps = *(u32 *)0x800FC960;
        *(u32 *)(osd + 0xA10) = param1;
        *(u32 *)(osd + 0xA14) = param2;
        *(u32 *)(osd + 0x9C4) = 0;
        *(u32 *)(osd + 0x9D0) = 0;
        *(u16 *)(osd + 0x9D4) = (u16)(fps * 5);
        *(u32 *)(osd + 0x9C8) = 0;
        *(u32 *)(osd + 0x9CC) = fps * 10;

        u8 r8 = 3;
        if (*(u32 *)(gameGlob + 0x2B4) != 0) {
            *(u32 *)(osd + 0x9B8) = fps * 12;
            r8 = 4;
            u8 *match = *(u8 **)(gameGlob + 0x518);
            if (match[0x5BE] == 0 && *(u32 *)(gameGlob + 0x2BC) != 0) {
                if (gameGlob[0x2C9] == 0) {
                    *(u32 *)(osd + 0x9BC) = 0;
                    *(u32 *)(osd + 0x9C0) = 1;
                } else {
                    *(u32 *)(osd + 0x9BC) = 1;
                    *(u32 *)(osd + 0x9C0) = 0;
                }
            } else {
                *(u32 *)(osd + 0x9BC) = 0;
                *(u32 *)(osd + 0x9C0) = 0;
            }
            if (match[0x5BE] == 0 && *(u32 *)(gameGlob + 0x2BC) == 0 && *(u32 *)(match + 0x5C8) != 0) {
                r8 = 3;
                *(u32 *)(osd + 0x9C8) = 1;
            }
        } else {
            *(u32 *)(osd + 0x9B8) = fps * 12;
            r8 = 3;
        }

        if (osd[0xA18] == 2) {
            osd[0xA19] = r8;
        } else {
            osd[0xA18] = r8;
        }
    } else if (event > 0x105) {
        if (event == 0x107) {
            u8 *gameGlob = *(u8 **)0x801A5B44;
            u8 *osd = *(u8 **)(gameGlob + 0x30000 - 0x2774);
            if (osd[0xA18] != 2) {
                osd[0xA19] = osd[0xA18];
                osd[0xA18] = 2;
                InitialisePauseMenu__4COSDUc(osd, 0);
            }
            osd[0xA1B] = (u8)param1;
            osd[0xA1A] = (u8)param2;
            SetAnalogToDigitalCopying__12CControllersb(*(void **)(gameGlob + 0x4FC), true);
        } else if (event == 0x403) {
            u8 *gameGlob = *(u8 **)0x801A5B44;
            u8 *osd = *(u8 **)(gameGlob + 0x30000 - 0x2774);
            *(u32 *)(osd + 0x9D8 + param1 * 4) = 1;
            osd[0x9E8 + param1] = 0;
            u8 *entry = gameGlob + 0x30000 + param1 * 0x38;
            *(u32 *)(osd + 0x9EC + param1 * 4) = *(u32 *)(entry - 10956);
            u8 *pObj = *(u8 **)(entry - 10968);
            if (*(u32 *)(pObj + 0x10000 - 0x4C78) == 0) {
                *(u32 *)(osd + 0x9FC + param1 * 4) = (u32)pObj;
            } else {
                *(u32 *)(osd + 0x9FC + param1 * 4) = *(u32 *)(entry - 10964);
            }
        }
    } else if (event == 0x103) {
        TIME_ResetAll__Fv();
        u8 *gameGlob = *(u8 **)0x801A5B44;
        u8 *osd = *(u8 **)(gameGlob + 0x30000 - 0x2774);
        if (*(u32 *)(gameGlob + 0x30000 - 0x2758) != 0) {
            osd[0xA18] = 5;
        } else if (*(u32 *)(gameGlob + 0x30000 - 0x2754) == 0) {
            osd[0xA18] = 1;
        } else {
            osd[0xA19] = 1;
        }
    }
}
#endif

// 9. 0x80064C18 (836 bytes)
void RenderHead2__4COSDUc(void *this_ptr, u32 pIdx);
#ifndef WOTW_FRONTEND_MODULE
void RenderHead2__4COSDUc(void *this_ptr, u32 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *match = *(u8 **)(gameGlob + 0x518);
    if (*(u32 *)(match + 0x5CC) == 0) {
        return;
    }
    u8 idx = *(u8 *)0x801A5C9C;
    u8 *r11 = (u8 *)0x80182FC0 + idx * 0xD8;
    u8 *r26 = r11 + 0x18;

    f32 base[6];
    base[0] = *(f32 *)(r11 + 0);
    base[1] = *(f32 *)(r11 + 4);
    base[2] = *(f32 *)(r11 + 8);
    base[3] = *(f32 *)(r11 + 0xC);
    base[4] = *(f32 *)(r11 + 0x10);
    base[5] = *(f32 *)(r11 + 0x14);

    u32 color[4];
    color[0] = 0x7F;
    color[1] = 0x7F;
    color[2] = 0x7F;
    color[3] = *(u32 *)(this_ + 0x98C + pIdx * 4);

    u8 *player = *(u8 **)(this_ + 0x9FC + pIdx * 4);
    u8 charType = *(u8 *)(player + 0x10000 - 0x4C7E);

    f32 offset[2];
    offset[0] = *(f32 *)(this_ + 0x750 + charType * 8);
    offset[1] = *(f32 *)(this_ + 0x754 + charType * 8);

    f32 x = base[0] + offset[0];
    f32 y = base[1] + offset[0];
    f32 w = base[2] + offset[1];
    f32 h = base[3] + offset[1];

    if (*(u32 *)(this_ + 0x9D8 + pIdx * 4) == 0) {
        // default
    } else {
        u8 animTick = *(u8 *)(this_ + 0x9E8 + pIdx);
        if (animTick <= 0x15) {
            f32 t = (f32)animTick / 21.0f;
            x = (base[0] - x) * t + x;
            y = (base[1] - y) * t + y;
            w = (base[2] - w) * t + w;
            h = (base[3] - h) * t + h;
        } else if (animTick <= 0x1D) {
            f32 t = ((f32)animTick - 21.0f) * 0.125f;
            w = (*(f32 *)(r26 + 8) - base[2]) * t + base[2];
            h = (*(f32 *)(r26 + 4) - base[1]) * t + base[1];
            x = h + (*(f32 *)(r11 + 0x30) - base[1]);
            y = w + (*(f32 *)(r11 + 0x3C) - base[2]);
        } else {
            f32 t = ((f32)animTick - 29.0f) / 16.0f;
            f32 invT = 1.0f - t;
            h = t * (*(f32 *)(r26 + 0xC) - *(f32 *)(r26 + 8)) + *(f32 *)(r26 + 8);
            y = invT * (*(f32 *)(r11 + 0x3C) - *(f32 *)(r11 + 0x38)) + h;
            w = t * (*(f32 *)(r26 + 0) - *(f32 *)(r26 + 4)) + *(f32 *)(r26 + 4);
            x = invT * (*(f32 *)(r11 + 0x30) - *(f32 *)(r11 + 0x34)) + w;
        }
    }

    if (pIdx == 1) {
        x = 1.0f - x;
        y = 1.0f - y;
    }

    u32 faceIdx = 0;
    if (*(u32 *)(player + 0x10000 - 0x7828) != 0) {
        faceIdx = 1;
    } else {
        f32 diff = *(f32 *)(player + 0x10000 - 0x7820) - *(f32 *)(player + 0x10000 - 0x7818);
        if (diff < 0.0f) {
            faceIdx = 2;
        }
    }

    u32 iconTex = *(u32 *)(this_ + 0x720 + (charType * 3 + faceIdx) * 4);
    PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, (void *)iconTex, color, x, w, y, h);
}
#endif

// 10. 0x800488A4 (844 bytes)
void RemoveControlPoint__7CCameraUc(void *cam, u8 id);
u8 AddControlPoint__7CCameraP5Vec3FT1b(void *cam, Vec3F *p1, Vec3F *p2, bool b);
void func_800488A4(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    u8 r10 = *(u8 *)this_;
    if (r10 == 0) return;
    u8 *player = *(u8 **)(this_ + 0x14);
    if (!player) return;
    s16 r0 = *(s16 *)(player + 0x10000 - 0x4CAA);
    if (r0 <= 0) return;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *match = *(u8 **)(gameGlob + 0x518);
    u8 mapId = match[0x5BF];
    u8 otherIdx = (u8)(1 - r10);
    u8 *otherP = *(u8 **)(gameGlob + 0x30000 - 10956 + otherIdx * 0x38);
    if (*(u8 *)(otherP + 0x10000 - 0x78C0) == 6) return;
    if (mapId == 1) {
        if (*(u8 *)(player + 0x10000 - 0x78C0) != 6) return;

        if (*(u32 *)(this_ + 0x30) == 0) {
            *(u32 *)(this_ + 0x30) = mapId;
            f32 fps = (f32)*(u32 *)0x800FC960;
            ResetLabLift__12CWeakTerrainff(*(u8 **)(gameGlob + 0x30000 - 0x2784) + 0x16C4, -25.0f, fps * 3.0f);
            u8 aud[16];
            StartLevelSound__6CAudioi(aud, *(void **)(gameGlob + 0x30000 - 0x276C), 0xD);
            musunk_FUN_8007c2f0(aud);
        }

        f32 py = *(f32 *)(player + 0x10000 - 0x4D08);
        if (py < 36.5f) {
            f32 fps = (f32)*(u32 *)0x800FC960;
            *(f32 *)(player + 0x10000 - 0x4D08) = py + 25.0f / (fps * 3.0f);
        }

        if (*(u16 *)(player + 0x257C) != 0) {
            FreezePlayer__11CPlayerAnimbN31(player + 0x93C, true, false, false, false);
        }

        s16 liftTicks = (s16)(*(u16 *)(player + 0x10000 - 0x4CAA) - 1);
        *(s16 *)(player + 0x10000 - 0x4CAA) = liftTicks;
        if (liftTicks != 0) return;

        UnFreezePlayer__11CPlayerAnim(player + 0x93C);
        *(u32 *)(this_ + 0x28) = 0;
        *(u32 *)(gameGlob + 0x30000 - 10936 + otherIdx * 0x38) = 0;
        *(s16 *)(player + 0x873C) = 0;
        return;
    }
    if (mapId != 2) return;

    s16 timer = (s16)(*(u16 *)(player + 0x10000 - 0x4CAA) - 1);
    *(s16 *)(player + 0x10000 - 0x4CAA) = timer;
    s16 framesPerSecond = (s16)*(u32 *)0x800FC960;
    if (timer == (s16)(framesPerSecond * 5)) { *(u32 *)0x8017F108 = 1; }
    if (timer == (s16)(framesPerSecond * 2)) {
        *(u32 *)(player + 0x8730) |= 8;
        void *camera = *(void **)(gameGlob + 0x30000 - 0x2788);
        func_8002C028(*(void **)(gameGlob + 0x30000 - 0x2788), 0);
        u8 *object = *(u8 **)(this_ + 0x20);
        if (*(u8 *)(object + 0x10000 - 0x4C0F) != 0xC7) {
            RemoveControlPoint__7CCameraUc(camera, *(u8 *)(object + 0x10000 - 0x4C0F));
            *(u8 *)(object + 0x10000 - 0x4C0F) = 0xC7;
            u8 id = AddControlPoint__7CCameraP5Vec3FT1b(camera,
                (Vec3F *)(player + 0x10000 - 0x4CD0), (Vec3F *)(player + 0x10000 - 0x4CDC), true);
            *(u8 *)(object + 0x10000 - 0x4C0F) = id;
        }
    }
    if (timer != 0) return;
    *(u32 *)(this_ + 0x28) = 0;
    *(u32 *)(gameGlob + 0x30000 - 10936 + otherIdx * 0x38) = 0;
    *(s16 *)(player + 0x873C) = 0;
}

// 11. 0x8005FCBC (872 bytes)
#ifndef WOTW_FRONTEND_MODULE
void ProcessBouncingText__4COSD(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    if (*(u32 *)(this_ + 0x7EC) == 0) return;
    u8 idx = *(u8 *)(this_ + 0x7F0);
    u8 *gameGlob = *(u8 **)0x801A5B44;
    bool paused = (*(u32 *)(gameGlob + 0x500) & 0x00FF0000) != 0;
    u32 off34 = idx * 0x34;

    if (!paused) {
        if (*(u32 *)(this_ + 0x7F4 + off34) != 0) {
            u8 *pt = this_ + off34;
            if (pt[0x7FC] == 0x6E) {
                pt[0x7FC] = 0x6D;
                *(u32 *)(this_ + 0x7F8 + off34) = 1;
            }
        }
        u8 *pt = this_ + off34;
        pt[0x7FC] += 1;
        if (pt[0x7FC] == 0x82) {
            u8 nextIdx = (idx + 1) % 6;
            *(u8 *)(this_ + 0x7F0) = nextIdx;
            if (nextIdx == *(u8 *)(this_ + 0x7F1)) {
                *(u32 *)(this_ + 0x7EC) = 0;
            }
            return;
        }
    }

    if (*(u32 *)(this_ + 0x7F8 + off34) == 0) {
        char *s1 = (char *)(this_ + 0x808 + off34);
        f32 x = *(f32 *)(this_ + 0x7F4 + off34);
        f32 y = *(f32 *)(this_ + 0x7F8 + off34);
        TJ_RenderFormattedString__FP24_PSR_FORMATTED_TEXT_DATAffPce((void *)(this_ + 0x10), x, y, s1);
    }
}

// 12. 0x800394BC (908 bytes)
#endif
void ProcessInputToGetNewAnim__11CPlayerAnimUlUc(void *this_ptr, u32 in_inputs, u8 p3) {
    u8 *this_ = (u8 *)this_ptr;
    u8 curState = *(u8 *)(this_ + 0x7E04);
    u8 *tbl = (u8 *)0x8017D03C + curState * 0xE;
    u16 numTransitions = *(u16 *)(tbl + 6);
    u8 count = tbl[4];

    for (u32 i = 0; i < count; i++) {
        u32 res = func_800871F4(in_inputs, p3, i);
        if ((res & 1) == 0) continue;
        for (u32 j = 0; j < numTransitions; j++) {
            u8 *entry = (u8 *)0x8017F53E + (numTransitions + j) * 6;
            if (entry[0] == i) {
                *(u8 *)(this_ + 0x7E04) = entry[1];
                return;
            }
        }
    }
}

// 13. 0x80060344 (972 bytes)
void ComputeFadeLevels__4COSDUc(void *this_ptr, u8 flag);
#ifndef WOTW_FRONTEND_MODULE
void ComputeFadeLevels__4COSDUc(void *this_ptr, u8 flag) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 numPlayers = *(u8 *)(gameGlob + 0x30000 - 0x278C);

    for (u8 i = 0; i < numPlayers; i++) {
        u8 *player = gameGlob + i * 0xB400 + 0x520;
        if (*(u32 *)(player + 0x10000 - 0x4C78) == 0) continue;

        Vec3F pos = *(Vec3F *)(player + 0x10000 - 0x4D0C);
        Vec3F screenPos;
        MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0(&screenPos, *(PSR_MATRIX **)(gameGlob + 0x270), &pos);

        f32 sx = (screenPos.x - *(f32 *)0x800F5580) / *(f32 *)0x800F5584;
        f32 sy = (screenPos.y - *(f32 *)0x800F5588) / *(f32 *)0x800F558C;
        if (sx < 0.0f) sx = 0.0f;
        if (sy < 0.0f) sy = 0.0f;
        *(f32 *)(this_ + 0x98C + i * 4) = sx;
    }
}
#endif

// 14. 0x80063178 (976 bytes)
void InitialisePauseMenu__4COSDUc(void *this_ptr, u8 mode);
#ifndef WOTW_FRONTEND_MODULE
void InitialisePauseMenu__4COSDUc(void *this_ptr, u8 mode) {
    u8 *this_ = (u8 *)this_ptr;
    *(u8 *)(this_ + 0x77E) = 0;
    *(u8 *)(this_ + 0x77C) = mode;

    if (mode == 0) {
        *(u8 *)(this_ + 0x77D) = 3;
        char *s0 = TXT_GetString__FUs(0x9B);
        sprintf((char *)(this_ + 0x77F), "%s", s0);
        char *s1 = TXT_GetString__FUs(0x9E);
        sprintf((char *)(this_ + 0x798), "%s", s1);
        char *s2 = TXT_GetString__FUs(0x9C);
        sprintf((char *)(this_ + 0x7B1), "%s", s2);

        *(f32 *)(this_ + 0x7D4) = *(f32 *)0x800F5798;
        *(f32 *)(this_ + 0x7D8) = *(f32 *)0x800F579C;
        *(f32 *)(this_ + 0x7DC) = *(f32 *)0x800F57A0;

        for (u32 i = 0; i < *(u8 *)(this_ + 0x77D); i++) {
            f32 w = func_8000BC6C(*(void **)(this_ + 0x10), (char *)(this_ + 0x77F + i * 0x19), *(f32 *)0x800F57A4) * *(f32 *)0x800F578C;
            if (w > *(f32 *)0x800F5790) {
                w = *(f32 *)0x800F5790;
            } else if (w < *(f32 *)0x800F5794) {
                w = *(f32 *)0x800F5794;
            }
            *(f32 *)(this_ + 0x7E0 + i * 4) = w;
        }
    } else if (mode == 1) {
        *(u8 *)(this_ + 0x77D) = 3;
        u8 *gameGlob = *(u8 **)0x801A5B44;
        u8 *aud = *(u8 **)(gameGlob + 0x30000 - 0x276C);
        f32 volSnd = *(f32 *)(aud + 0) * *(f32 *)0x800F57A8;
        f32 volMus = *(f32 *)(aud + 4) * *(f32 *)0x800F57A8;

        char *s0 = TXT_GetString__FUs(0x99);
        sprintf((char *)(this_ + 0x77F), (char *)0x800F576C, volMus, s0);
        char *s1 = TXT_GetString__FUs(0x9A);
        sprintf((char *)(this_ + 0x798), (char *)0x800F576C, volSnd, s1);
        char *s2 = TXT_GetString__FUs(0x6B);
        sprintf((char *)(this_ + 0x7B1), (char *)0x800F5788, s2);

        *(f32 *)(this_ + 0x7D4) = *(f32 *)0x800F5798;
        *(f32 *)(this_ + 0x7D8) = *(f32 *)0x800F579C;
        *(f32 *)(this_ + 0x7DC) = *(f32 *)0x800F57A0;

        for (u32 i = 0; i < *(u8 *)(this_ + 0x77D); i++) {
            f32 w = func_8000BC6C(*(void **)(this_ + 0x10), (char *)(this_ + 0x77F + i * 0x19), *(f32 *)0x800F57A4) * *(f32 *)0x800F578C;
            if (w > *(f32 *)0x800F5790) {
                w = *(f32 *)0x800F5790;
            } else if (w < *(f32 *)0x800F5794) {
                w = *(f32 *)0x800F5794;
            }
            *(f32 *)(this_ + 0x7E0 + i * 4) = w;
        }
    } else if (mode == 2) {
        *(u8 *)(this_ + 0x77D) = 3;
        char *s0 = TXT_GetString__FUs(0x9F);
        strcpy((char *)(this_ + 0x77F), s0);
        char *s1 = TXT_GetString__FUs(0x2E);
        strcpy((char *)(this_ + 0x798), s1);
        char *s2 = TXT_GetString__FUs(0x2F);
        strcpy((char *)(this_ + 0x7B1), s2);

        *(f32 *)(this_ + 0x7D4) = *(f32 *)0x800F5798;
        *(f32 *)(this_ + 0x7D8) = *(f32 *)0x800F579C;
        *(f32 *)(this_ + 0x7DC) = *(f32 *)0x800F57A0;

        for (u32 i = 0; i < *(u8 *)(this_ + 0x77D); i++) {
            f32 w = func_8000BC6C(*(void **)(this_ + 0x10), (char *)(this_ + 0x77F + i * 0x19), *(f32 *)0x800F57A4) * *(f32 *)0x800F578C;
            if (w > *(f32 *)0x800F5790) {
                w = *(f32 *)0x800F5790;
            } else if (w < *(f32 *)0x800F5794) {
                w = *(f32 *)0x800F5794;
            }
            *(f32 *)(this_ + 0x7E0 + i * 4) = w;
        }
    }
}

#endif
// 15. 0x80064840 (984 bytes)
void RenderHead1__4COSDUc(void *this_ptr, u32 pIdx);
#ifndef WOTW_FRONTEND_MODULE
void RenderHead1__4COSDUc(void *this_ptr, u32 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 idx = *(u8 *)0x801A5C9C;
    u8 *r11 = (u8 *)0x80182FC0 + idx * 0xD8;
    u8 *r26 = r11 + 0x18;

    f32 base[6];
    base[0] = *(f32 *)(r11 + 0);
    base[1] = *(f32 *)(r11 + 4);
    base[2] = *(f32 *)(r11 + 8);
    base[3] = *(f32 *)(r11 + 0xC);
    base[4] = *(f32 *)(r11 + 0x10);
    base[5] = *(f32 *)(r11 + 0x14);

    u32 color[4];
    color[0] = 0x7F;
    color[1] = 0x7F;
    color[2] = 0x7F;
    color[3] = *(u32 *)(this_ + 0x98C + pIdx * 4);

    u8 *player = *(u8 **)(this_ + 0x9EC + pIdx * 4);
    u8 charType = *(u8 *)(player + 0x10000 - 0x4C7E);

    f32 offset[2];
    offset[0] = *(f32 *)(this_ + 0x750 + charType * 8);
    offset[1] = *(f32 *)(this_ + 0x754 + charType * 8);

    f32 x = base[0] + offset[0];
    f32 y = base[1] + offset[0];
    f32 w = base[2] + offset[1];
    f32 h = base[3] + offset[1];

    if (*(u32 *)(this_ + 0x9D8 + pIdx * 4) == 0) {
        // default
    } else {
        u8 animTick = *(u8 *)(this_ + 0x9E8 + pIdx);
        if (animTick <= 0x15) {
            f32 t = (f32)animTick / 21.0f;
            x = (base[0] - x) * t + x;
            y = (base[1] - y) * t + y;
            w = (base[2] - w) * t + w;
            h = (base[3] - h) * t + h;
        } else if (animTick <= 0x1D) {
            f32 t = ((f32)animTick - 21.0f) * 0.125f;
            w = (*(f32 *)(r26 + 8) - base[2]) * t + base[2];
            h = (*(f32 *)(r26 + 4) - base[1]) * t + base[1];
            x = h + (*(f32 *)(r11 + 0x30) - base[1]);
            y = w + (*(f32 *)(r11 + 0x3C) - base[2]);
        } else {
            f32 t = ((f32)animTick - 29.0f) / 16.0f;
            f32 invT = 1.0f - t;
            h = t * (*(f32 *)(r26 + 0xC) - *(f32 *)(r26 + 8)) + *(f32 *)(r26 + 8);
            y = invT * (*(f32 *)(r11 + 0x3C) - *(f32 *)(r11 + 0x38)) + h;
            w = t * (*(f32 *)(r26 + 0) - *(f32 *)(r26 + 4)) + *(f32 *)(r26 + 4);
            x = invT * (*(f32 *)(r11 + 0x30) - *(f32 *)(r11 + 0x34)) + w;
        }
    }

    if (pIdx == 1) {
        x = 1.0f - x;
        y = 1.0f - y;
    }

    u32 faceIdx = 0;
    if (*(u32 *)(player + 0x10000 - 0x7828) != 0) {
        faceIdx = 1;
    } else {
        f32 diff = *(f32 *)(player + 0x10000 - 0x7820) - *(f32 *)(player + 0x10000 - 0x7818);
        if (diff < 0.0f) {
            faceIdx = 2;
        }
    }

    u32 iconTex = *(u32 *)(this_ + 0x720 + (charType * 3 + faceIdx) * 4);
    PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, (void *)iconTex, color, x, w, y, h);
}
#endif

// 16. 0x8006512C (1020 bytes)
void RenderWeaponPowerUp__4COSDUc(void *this_ptr, u32 pIdx);
#ifndef WOTW_FRONTEND_MODULE
void RenderWeaponPowerUp__4COSDUc(void *this_ptr, u32 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *pEntry = gameGlob + 0x30000 - 10956 + pIdx * 0x38;
    u8 *player = *(u8 **)pEntry;
    u8 *stats = player + 0x10000 - 30776;

    if (*(u8 *)(stats + 8) == 0) {
        *(u32 *)(this_ + 0x60C + pIdx * 0x14) = 0;
        return;
    }

    u32 off14 = pIdx * 0x14;
    if (*(u32 *)(this_ + 0x60C + off14) == 0) {
        *(u32 *)(this_ + 0x60C + off14) = 1;
    }

    Vec3F pos = *(Vec3F *)(player + 0x10000 - 0x4D0C);
    Vec3F screenPos;
    MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0(&screenPos, *(PSR_MATRIX **)(gameGlob + 0x270), &pos);

    f32 sx = (screenPos.x - 1728.0f) / 640.0f;
    f32 sy = (screenPos.y - 1808.0f) / 480.0f;

    u32 color[4];
    color[0] = 0x7F;
    color[1] = 0x7F;
    color[2] = 0x7F;
    color[3] = *(u32 *)(this_ + 0x994);

    PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, *(void **)(this_ + 0x610), color, sx, 0.05f, sy, 0.05f);
}
#endif


// ==========================================================================
// Batch 35: Combat, Player & Animation Subsystem (16 functions)
// ==========================================================================

// --- Batch 35 External Declarations ---
u8 ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc(void *this_ptr, u8 objType, u8 category, Vec3F *pos, Vec3F *rot, void (*callback)(Vec3F *), u8 param_7);
void RemoveControlPoint__7CCameraUc(void *cam, u8 id);
u8 AddControlPoint__7CCameraP5Vec3FT1b(void *cam, Vec3F *p1, Vec3F *p2, bool b);
void func_8002C030(void *cam);
void PostEvent__13CEventManagerUiUiUi(void *mgr, u32 ev, u32 a1, u32 a2);
void func_80043E84(void *p);

// 1. 0x8002D91C (1004 bytes)
void ProcessWeaponGenerators__12CEnvironment(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    if (*(u32 *)(this_ + 0x1FF0) == 0) return;
    if (*(u8 *)(this_ + 0x2001) == 0) return;
    if (*(u8 *)(this_ + 0x2016) == 0) return;

    u32 held = HowManyAvailableObjects__12CEnvironmentUc(this_, 1);
    u8 numGens = *(u8 *)(this_ + 0x2001);
    u32 activeGens = 0;
    for (u32 i = 0; i < numGens; i++) {
        u8 st = *(u8 *)(this_ + 0x1C6E + i * 0x1C);
        if (st == 1 || st == 4 || st == 2 || st == 5) {
            activeGens++;
        }
    }

    if ((held + activeGens) == 0 || *(u32 *)(this_ + 0x1FFC) != 0) {
        u8 idx = *(u8 *)(this_ + 0x2014);
        u8 genIdx = *(u8 *)(this_ + 0x2004 + idx);
        u8 *gen = this_ + genIdx * 0x1C;
        if (*(u8 *)(gen + 0x1C6E) == 0) {
            if (*(u32 *)(this_ + 0x1FFC) == 0) {
                *(u8 *)(gen + 0x1C6E) = 1;
                u32 fps = *(u32 *)0x800FC960;
                u32 randVal = DUN_RandomNumber__Fii(0, fps * 5);
                *(u16 *)(gen + 0x1C6C) = *(u16 *)0x800FC962 + (u16)randVal;
                u8 nextIdx = *(u8 *)(this_ + 0x2014) + 1;
                *(u8 *)(this_ + 0x2014) = nextIdx;
                if (nextIdx >= *(u8 *)(this_ + 0x2001)) {
                    func_8002D1F4(this_);
                }
            } else {
                u8 attempts = 0;
                u32 success = 0;
                while (attempts <= 0x1F) {
                    if (IsRespawnPointFree__12CEnvironmentP5Vec3F(this_, (Vec3F *)(gen + 0x1C54)) != 0) {
                        *(u32 *)(this_ + 0x1FFC) = 0;
                        *(u16 *)(gen + 0x1C6C) = 0;
                        *(u8 *)(gen + 0x1C6E) = 4;
                        success = 1;
                    }
                    u8 nextIdx = *(u8 *)(this_ + 0x2014) + 1;
                    *(u8 *)(this_ + 0x2014) = nextIdx;
                    if (nextIdx >= *(u8 *)(this_ + 0x2001)) {
                        func_8002D1F4(this_);
                    }
                    attempts++;
                    genIdx = *(u8 *)(this_ + 0x2004 + *(u8 *)(this_ + 0x2014));
                    gen = this_ + genIdx * 0x1C;
                    if (success != 0) break;
                }
            }
        }
    }

    numGens = *(u8 *)(this_ + 0x2001);
    for (u32 i = 0; i < numGens; i++) {
        u8 *gen = this_ + i * 0x1C;
        u8 st = *(u8 *)(gen + 0x1C6E);
        if (st == 1 || st == 4) {
            if (IsRespawnPointFree__12CEnvironmentP5Vec3F(this_, (Vec3F *)(gen + 0x1C54)) != 0) {
                u16 timer = *(u16 *)(gen + 0x1C6C);
                if (timer != 0) {
                    *(u16 *)(gen + 0x1C6C) = timer - 1;
                } else {
                    if (st == 4) {
                        *(u8 *)(gen + 0x1C6E) = 5;
                    } else {
                        *(u8 *)(gen + 0x1C6E) = 2;
                    }
                }
            }
        } else if (st == 2 || st == 5) {
            u8 slot = *(u8 *)(this_ + 0x2013);
            u8 itemType = *(u8 *)(this_ + 0x2009 + slot);
            if (st == 5) {
                itemType = *(u8 *)(this_ + 0x2016) - 1;
            } else {
                if (*(u32 *)(this_ + 0x1FF8) == 0) {
                    u8 *gameGlob = *(u8 **)0x801A5B44;
                    u8 *itemTable = *(u8 **)(gameGlob + 0x30000 - 0x2784) + 0x68B0C;
                    u8 *item = itemTable + *(u8 *)(this_ + 0x50FB0 + itemType * 0x6C) * 0x88;
                    while (*(u32 *)(item + 0x70) != 0) {
                        slot = *(u8 *)(this_ + 0x2013) + 1;
                        *(u8 *)(this_ + 0x2013) = slot;
                        if (slot >= *(u8 *)(this_ + 0x2016)) {
                            func_8002D2AC(this_);
                        }
                        itemType = *(u8 *)(this_ + 0x2009 + *(u8 *)(this_ + 0x2013));
                        item = itemTable + *(u8 *)(this_ + 0x50FB0 + itemType * 0x6C) * 0x88;
                    }
                }
            }
            u8 nextSlot = *(u8 *)(this_ + 0x2013) + 1;
            *(u8 *)(this_ + 0x2013) = nextSlot;
            if (nextSlot >= *(u8 *)(this_ + 0x2016)) {
                func_8002D2AC(this_);
            }
            u8 ret = ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc(
                this_, itemType, 1, (Vec3F *)(gen + 0x1C54), 0, 0, 0
            );
            *(u8 *)(gen + 0x1C6E) = 3;
            *(u8 *)(gen + 0x1C6F) = ret;
        }
    }
}

// 2. 0x80061DA4 (1024 bytes)
#ifndef WOTW_FRONTEND_MODULE
void func_80061DA4(void *this_ptr, u32 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + pIdx * 0xB400 + 0x520;
    u8 *weaponStats = player + 0x10000 - 0x7838;

    if (*(u8 *)(weaponStats + 8) == 0) {
        *(u32 *)(this_ + 0x60C + pIdx * 0x14) = 0;
        return;
    }

    u32 color[4];
    u32 *srcColor = (u32 *)0x800F5698;
    color[0] = srcColor[0];
    color[1] = srcColor[1];
    color[2] = srcColor[2];
    color[3] = srcColor[3];

    u32 off = pIdx * 0x14;
    u32 active = *(u32 *)(this_ + 0x60C + off);
    if (active == 0) {
        Vec3F pos = *(Vec3F *)(player + 0x10000 - 0x4D0C);
        Vec3F offsetPos;
        offsetPos.x = *(f32 *)(player + 0x10000 - 0x7964);
        offsetPos.y = *(f32 *)(player + 0x10000 - 0x7960);
        offsetPos.z = *(f32 *)(player + 0x10000 - 0x795C);
        Vec3F screenPos;
        GetFadeLevel__4COSDP5Vec3FN21(this_, &screenPos, &pos, (Vec3F *)(u32)1);
        *(f32 *)(this_ + 0x614 + off) = screenPos.x;
        *(f32 *)(this_ + 0x618 + off) = screenPos.y;
        *(f32 *)(this_ + 0x61C + off) = screenPos.z;
        *(u32 *)(this_ + 0x60C + off) = 1;
    }

    f32 x = *(f32 *)(this_ + 0x614 + off);
    f32 y = *(f32 *)(this_ + 0x618 + off);
    f32 scale = *(f32 *)(this_ + 0x61C + off);

    u8 shaderData[24];
    u16 shader = (u16)(u32)PSR_ReturnIndependentShaderFromID(gameGlob + 0x240, (char *)"WP01");
    *(u8 **)&shaderData[0] = gameGlob + 0x240;
    *(u16 *)&shaderData[4] = shader;
    *(u16 *)&shaderData[6] = 0;
    *(u16 *)&shaderData[8] = 0;
    *(u16 *)&shaderData[10] = 0x1F;
    *(u16 *)&shaderData[12] = 0x1F;

    f32 f1 = x;
    f32 f2 = y;
    f32 f3 = x + scale;
    f32 f4 = y + scale;
    func_800B42EC(shaderData, color, f1, f2, f3, f4);
}
#endif

// 3. 0x80037E1C (1056 bytes)
void DetermineFinalSkeletonMatrices__11CPlayerAnim(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    PreRenderProcess__11CPlayerAnimb(this_, 1);

    u8 *charSet = (u8 *)0x8018D530;
    u8 *info = *(u8 **)(this_ + 0x84C);
    u8 charIdx = info[3];

    for (u32 i = 0; i < 10; i++) {
        u8 jointId = *(u8 *)(charSet + charIdx * 0xD8 + i);
        Vec3F jointPos;
        CHR_ReturnSkinnedJointPosition(&jointPos, (void *)(this_ + 0x1C94), *(u16 *)(this_ + 0x1C46), jointId);
        PSR_MATRIX *jointMtx = (PSR_MATRIX *)(this_ + 0x964 + (jointId << 6));
        Vec3F worldPos;
        MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0(&worldPos, jointMtx, &jointPos);
        PSR_MATRIX *modelMtx = *(PSR_MATRIX **)(this_ + 0x960);
        MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0((Vec3F *)(this_ + 0x7D60 + i * 12), modelMtx, &worldPos);
    }

    u8 *player = *(u8 **)(this_ + 0x834);
    if (*(u8 *)(player + 0x10000 - 0x7852) == 0x63) {
        return;
    }

    u8 isOtherPlayer = 0;
    u8 *carried = player + 0x10000 - 0x7890;
    if (IsCarriedObjOtherPlayer__13CPlayerObject((ResearchPlayerObject *)carried, &isOtherPlayer) != 0) {
        if (isOtherPlayer != 0) {
            u8 *otherP = *(u8 **)(player + 0x10000 - 0x78B8);
            if (otherP != 0) {
                u8 *otherAnim = *(u8 **)(otherP + 0x10000 - 0x787C);
                if (otherAnim != 0) {
                    PSR_MATRIX *handMtx = (PSR_MATRIX *)(this_ + 0x964 + 0x100);
                    u8 *gameGlob = *(u8 **)0x801A5B44;
                    u8 *env = *(u8 **)(gameGlob + 0x514);
                    SetHeldObjectMatrix__12CEnvironmentUcP10PSR_MATRIX(env, *(u8 *)(this_ + 0x84C), handMtx);
                }
            }
        }
    }
}

// 4. 0x8003E448 (1060 bytes)
void SetPlayerLighting__12CPlayerLight(ResearchPlayerLight *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    u8 pIdx = *(u8 *)this_;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + pIdx * 0xB400 + 0x520;
    u8 *match = *(u8 **)(gameGlob + 0x518);
    u8 mapId = match[0x5BD];

    u8 *lightTable = (u8 *)0x80174D2C + mapId * 0x24;
    Vec3F dir1 = *(Vec3F *)lightTable;
    Vec3F dir2 = *(Vec3F *)(lightTable + 12);
    CHR_SetDirectionalLight(0, dir1.x, dir1.y, dir1.z, dir2.x, dir2.y, dir2.z);

    /* The effect light takes priority; the original tests this flag before
       searching the dynamic volumes. */
    if (*(u32 *)(this_ + 0x28) != 0) {
        Vec3F effectColor = *(Vec3F *)(this_ + 0x04);
        Vec3F effectDirection = *(Vec3F *)(this_ + 0x10);
        CHR_SetDirectionalLight(1, effectColor.x, effectColor.y, effectColor.z,
                                effectDirection.x, effectDirection.y,
                                effectDirection.z);
        func_800B0B48(*(f32 *)(this_ + 0x1C), *(f32 *)(this_ + 0x20),
                      *(f32 *)(this_ + 0x24), 1.0f);
        return;
    }

    u8 *dynLight = *(u8 **)(gameGlob + 0x4F0);
    u8 numLights = dynLight[0];
    Vec3F pos = *(Vec3F *)(player + 0xB300);
    u8 *selected = 0;

    for (u32 i = 0; i < numLights; i++) {
        u8 *light = dynLight + 4 + i * 0x38;
        Vec3F min = *(Vec3F *)(light + 0x00);
        Vec3F extent = *(Vec3F *)(light + 0x18);
        if (pos.x < min.x || pos.x > min.x + extent.x ||
            pos.y < min.y || pos.y > min.y + extent.y ||
            pos.z < min.z || pos.z > min.z + extent.z)
            continue;
        selected = light;
        break;
    }

    if (selected != 0) {
        Vec3F direction;
        direction.x = pos.x - *(f32 *)(selected + 0x00);
        direction.y = pos.y - *(f32 *)(selected + 0x04);
        direction.z = pos.z - *(f32 *)(selected + 0x08);
        f32 distance = MATHS_VectorMagnitude__FP5Vec3F(&direction);
        MATHS_VectorNormalise__FP5Vec3F(&direction);

        f32 attenuation = (1.0f - distance / *(f32 *)(selected + 0x30)) * 2.0f;
        if (attenuation > 1.0f) attenuation = 1.0f;
        if (attenuation < 0.0f) attenuation = 0.0f;

        Vec3F color;
        color.x = *(f32 *)(selected + 0x0C) * attenuation;
        color.y = *(f32 *)(selected + 0x10) * attenuation;
        color.z = *(f32 *)(selected + 0x14) * attenuation;

        if (*(u32 *)(gameGlob + 0x2D8AC) == 0 && selected[0x34] == 1) {
            f32 jitter = ((f32)(rand() % 1000) / 2000.0f) - 0.25f;
            jitter *= sqrtf(attenuation);
            color.x += jitter;
            color.y += jitter;
        }

        if (color.x < 0.0f) color.x = 0.0f;
        if (color.x > 1.0f) color.x = 1.0f;
        if (color.y < 0.0f) color.y = 0.0f;
        if (color.y > 1.0f) color.y = 1.0f;
        if (color.z < 0.0f) color.z = 0.0f;
        if (color.z > 1.0f) color.z = 1.0f;

        CHR_SetDirectionalLight(1, color.x, color.y, color.z,
                                direction.x, direction.y, direction.z);
    } else {
        CHR_SetDirectionalLight(1, 0.0f, 0.0f, 0.0f,
                                0.0f, 0.0f, 1.0f);
    }

    func_800B0B48(*(f32 *)(this_ + 0x1C), *(f32 *)(this_ + 0x20),
                  *(f32 *)(this_ + 0x24), 1.0f);
}

// 5. 0x80048318 (1088 bytes)
void func_80048318(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    u8 idx = *(u8 *)(this_ + 0x24);
    if (idx >= 2) return;
    u8 otherIdx = (u8)(1 - idx);
    *(u8 *)(this_ + 0x24) = otherIdx;

    u8 *p1 = *(u8 **)(this_ + 8 + idx * 4);
    u8 *p2 = *(u8 **)(this_ + 8 + otherIdx * 4);

    StopShocks__12CPlayerShock((ResearchPlayerShock *)(p1 + 0x10000 - 0x7810));
    StopShocks__12CPlayerShock((ResearchPlayerShock *)(p2 + 0x10000 - 0x7810));

    *(Vec3F *)(p2 + 0x10000 - 0x4D0C) = *(Vec3F *)(p1 + 0x10000 - 0x4D0C);
    *(Vec3F *)(p2 + 0x10000 - 0x4D00) = *(Vec3F *)(p1 + 0x10000 - 0x4D00);
    *(Vec3F *)(p2 + 0x10000 - 0x4D18) = *(Vec3F *)(p1 + 0x10000 - 0x4D18);
    *(Vec3F *)(p2 + 0x10000 - 0x4D24) = *(Vec3F *)(p1 + 0x10000 - 0x4D24);
    *(Vec3F *)(p2 + 0x10000 - 0x4CF4) = *(Vec3F *)(p1 + 0x10000 - 0x4CF4);
    *(u32 *)(p2 + 0x10000 - 0x4C20) = *(u32 *)(p1 + 0x10000 - 0x4C20);

    musunk_FUN_8007c274(p2 + 0x10000 - 0x4CA4, p1 + 0x10000 - 0x4CA4);

    u8 *m1 = *(u8 **)(p1 + 0x10000 - 0x4C84);
    u8 *m2 = *(u8 **)(p2 + 0x10000 - 0x4C84);
    if (m1 != 0 && m2 != 0) {
        for (u32 i = 0; i < 0x40; i += 4) {
            *(u32 *)(m2 + i) = *(u32 *)(m1 + i);
        }
    }

    *(void **)(this_ + 0x14) = p2;
    *(u32 *)(p1 + 0x10000 - 0x4C78) = 0;
    *(u32 *)(p2 + 0x10000 - 0x4C78) = 1;
    *(void **)(this_ + 0x20) = p1;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 numPlayers = *(u8 *)(gameGlob + 0x30000 - 0x278C);
    for (u32 i = 0; i < numPlayers; i++) {
        u8 *p = gameGlob + i * 0xB400;
        if (*(u32 *)(p + 0x10000 - 0x4758) != 0) {
            func_80043FB0((ResearchPlayer *)(p + 0x520));
        }
    }

    if (*(u8 *)(p2 + 0x10000 - 0x4C7D) == 9) {
        EndBerserk__12CPlayerStats((ResearchPlayerStats *)(p2 + 0x10000 - 0x7844));
        StartRobotcatIdleSound__11CPlayerAnim((ResearchPlayerAnim *)(p2 + 0x93C));
    }
    if (*(u8 *)(p1 + 0x10000 - 0x4C7D) == 9) {
        StopRobotcatIdleSound__11CPlayerAnim((ResearchPlayerAnim *)(p1 + 0x93C));
    }

    u8 *match = *(u8 **)(gameGlob + 0x518);
    if (match[0x5BF] == 2) {
        if (*(u32 *)(this_ + 0x28) != 0 && *(u8 *)(p2 + 0x10000 - 0x4C7F) == 0) {
            *(u32 *)(this_ + 0x2C) = 1;
            StartNewAnim__11CPlayerAnimUc(p2 + 0x93C, 0x43);
        }
    }

    if (*(u8 *)(p2 + 0x10000 - 0x4C14) != 0) {
        *(f32 *)(p2 + 0x904) = *(f32 *)(p2 + 0x10000 - 0x7820);
    }
    *(u8 *)(p1 + 0x10000 - 0x7854) = 0x63;
}

// 6. 0x80037744 (1200 bytes)
void PlayerHasFinishedIntro__11CPlayerAnim(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *info = *(u8 **)(this_ + 0x84C);
    u8 pIdx = info[0];
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *aiSlot1 = gameGlob + 0x30000 - 0x2AE0 + pIdx * 0x38;
    u8 *aiSlot2 = gameGlob + 0x30000 - 0x2AE0 + (pIdx + 1) * 0x38;

    func_80048DA8(aiSlot1);
    if (*(u8 *)(aiSlot1 + 0x25) != 0) {
        return;
    }

    u8 maxPlayers = *(u8 *)(gameGlob + 0x30000 - 0x278B);
    if ((pIdx + 1) < maxPlayers) {
        *(u8 *)(aiSlot1 + 0x25) = 1;
        *(u8 *)(aiSlot2 + 0x25) = 0;
        u8 count = *(u8 *)(aiSlot1 + 1);
        for (u32 i = 0; i < count; i++) {
            u8 *p = *(u8 **)(aiSlot1 + 8 + i * 4);
            if (*(u8 *)(p + 0x10000 - 0x4C0F) != 0xC7) {
                RemoveControlPoint__7CCameraUc(*(void **)(gameGlob + 0x30000 - 0x2788), *(u8 *)(p + 0x10000 - 0x4C0F));
                *(u8 *)(p + 0x10000 - 0x4C0F) = 0xC7;
            }
        }
    }

    u8 *match = *(u8 **)(gameGlob + 0x518);
    if (match[0x5BF] == 2) {
        u8 *p = *(u8 **)(aiSlot2 + 0x14);
        AddControlPoint__7CCameraP5Vec3FT1b(*(void **)(gameGlob + 0x30000 - 0x2788), (Vec3F *)(p + 0x10000 - 0x4D0C), (Vec3F *)(p + 0x10000 - 0x4D00), 1);
    }

    u8 audBuf[16];
    StartCommentarySound__6CAudioi(audBuf, *(void **)(gameGlob + 0x30000 - 0x276C), 0);
    musunk_FUN_8007c2f0(audBuf);

    if (match[0x5BD] == 10) {
        StartLevelSound__6CAudioi(audBuf, *(void **)(gameGlob + 0x30000 - 0x276C), 6);
        musunk_FUN_8007c2f0(audBuf);
        func_8002C030(*(void **)(gameGlob + 0x30000 - 0x2788));
    }

    *(u32 *)(*(u8 **)(gameGlob + 0x30000 - 0x2784) + 0x1FF4) = 1;
    PostEvent__13CEventManagerUiUiUi(*(void **)(gameGlob + 0x30000 - 0x277C), 0x401, info[0], 0);
}

// 7. 0x8006160C (1216 bytes)
#ifndef WOTW_FRONTEND_MODULE
void func_8006160C(void *this_ptr, u32 pIdx, u32 arg2, u32 arg3) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + pIdx * 0xB400 + 0x520;
    u8 idx = *(u8 *)0x801A5C98;
    u8 *r30 = (u8 *)0x80182E08 + idx * 0xA8;

    u8 charType = *(u8 *)(player + 0x10000 - 0x4C7B);
    f32 fChar = (f32)charType;

    f32 f13 = *(f32 *)r30 + *(f32 *)0x80182F5C + *(f32 *)0x80182F58 * fChar;
    f32 f12 = *(f32 *)(r30 + 4) + *(f32 *)0x80182F5C + *(f32 *)0x80182F58 * fChar;
    f32 f11 = *(f32 *)(r30 + 8) + *(f32 *)0x80182F60;
    f32 f10 = *(f32 *)(r30 + 12);

    u32 color[4];
    color[0] = 0x7F;
    color[1] = 0x7F;
    color[2] = 0x7F;
    color[3] = *(u32 *)(this_ + 0x994);

    u8 shaderData[24];
    u16 shader = (u16)(u32)PSR_ReturnIndependentShaderFromID(gameGlob + 0x240, (char *)"STAT");
    *(u8 **)&shaderData[0] = gameGlob + 0x240;
    *(u16 *)&shaderData[4] = shader;
    *(u16 *)&shaderData[6] = 0;
    *(u16 *)&shaderData[8] = 0;
    *(u16 *)&shaderData[10] = 0x1F;
    *(u16 *)&shaderData[12] = 0x1F;

    func_800B42EC(shaderData, color, f13, f11, f12, f11 + f10);
}
#endif

// 8. 0x8003C490 (1224 bytes)
void ProcessAndResolveCollisionChecking__14CPlyrCollisionP5Vec3Fb(void *this_ptr, Vec3F *out_pos, bool flag) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *player = *(u8 **)(this_ + 4);
    if (player == 0) return;
    *(u32 *)(player + 0x10000 - 0x4C58) = 0;

    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *match = *(u8 **)(gameGlob + 0x518);
    if (match[0x5BD] == 6) {
        *(u32 *)(this_ + 0x40) &= ~0x400;
    }

    *(f32 *)(this_ + 0x1C) = *(f32 *)(player + 0x10000 - 0x4D0C) + *(f32 *)(this_ + 0x28);
    *(f32 *)(this_ + 0x20) = *(f32 *)(player + 0x10000 - 0x4D08) + *(f32 *)(this_ + 0x2C);
    *(f32 *)(this_ + 0x24) = *(f32 *)(player + 0x10000 - 0x4D04) + *(f32 *)(this_ + 0x30);

    u32 flags = *(u32 *)(player + 0x10000 - 0x4C20);
    if ((flags & 4) != 0) {
        u8 *otherP = *(u8 **)(player + 0x10000 - 0x4C60);
        u8 otherChar = *(u8 *)(otherP + 0x10000 - 0x4C7D);
        u8 *charInfo = (u8 *)0x8018D468 + otherChar * 0xD8;
        if (charInfo[0xD2] != 0 && (flags & 0x800) == 0) {
            *(f32 *)(this_ + 0x20) += *(f32 *)(this_ + 0x18);
        }
    }

    if (!flag) {
        *(f32 *)(this_ + 8) = *(f32 *)0x800F4068;
    }

    if (out_pos != 0) {
        out_pos->x = *(f32 *)(this_ + 0x1C);
        out_pos->y = *(f32 *)(this_ + 0x20);
        out_pos->z = *(f32 *)(this_ + 0x24);
    }
}

// 9. 0x8005F4D8 (1320 bytes)
#ifndef WOTW_FRONTEND_MODULE
void Reset__4COSD(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;

    if (*(u32 *)(gameGlob + 0x30000 - 0x2758) != 0) {
        *(u8 *)(this_ + 0xA18) = 5;
    } else {
        *(u8 *)(this_ + 0xA18) = 0;
    }

    *(u32 *)(this_ + 0x4C) = 0;
    *(u32 *)(this_ + 0x48) = 0x80;
    *(u8 **)(this_ + 0x10) = *(u8 **)(gameGlob + 0x514) + 0x10;
    *(u32 *)(this_ + 0x9A8) = 0;
    *(u32 *)(this_ + 0x3C) = 0;
    *(u32 *)(this_ + 0x30) = 0x80;
    *(u32 *)(this_ + 0x34) = 0x80;
    *(u32 *)(this_ + 0x38) = 0x80;
    *(u32 *)(this_ + 0x40) = 0x80;
    *(u32 *)(this_ + 0x44) = 0x80;
    *(u32 *)(this_ + 0x9AC) = 1;
    *(u32 *)(this_ + 0x54) = 4;
    *(u32 *)(this_ + 0x50) = 4;

    u32 time = TIME_GetElapsedGameTime__Fv();
    u32 fps = *(u32 *)0x800FC960;
    *(u32 *)(this_ + 0x58) = time + fps * 4;

    u8 maxPlayers = *(u8 *)(gameGlob + 0x30000 - 0x278B);
    for (u32 i = 0; i < maxPlayers; i++) {
        *(u32 *)(this_ + 0x9D8 + i * 4) = 0;
        *(f32 *)(this_ + 0x664 + i * 0x14) = 0.0f;
    }

    *(u32 *)(this_ + 0x7EC) = 0;
    *(u32 *)(this_ + 0x778) = 0;
    *(u32 *)(this_ + 0x770) = 0;
}
#endif

// 10. 0x80063D4C (1392 bytes)
#ifndef WOTW_FRONTEND_MODULE
void RenderHealthBar1__4COSDUc(void *this_ptr, u8 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = *(u8 **)(this_ + 0x9EC + pIdx * 4);
    if (player == 0) return;

    u8 idx = *(u8 *)0x801A5C98;
    u8 *r10 = (u8 *)0x80182E08 + idx * 0xA8;

    u32 color[4];
    color[0] = 0x7F;
    color[1] = 0x7F;
    color[2] = 0x7F;
    color[3] = *(u32 *)(this_ + 0x994);

    f32 x = *(f32 *)(r10 + 0x30);
    f32 y = *(f32 *)(r10 + 0x38);
    f32 w = *(f32 *)(r10 + 0x34);
    f32 h = *(f32 *)(r10 + 0x3C);

    PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, *(void **)(this_ + 0x6AC), color, x, w, y, h);
}

// 11. 0x800642BC (1412 bytes)
void RenderHealthBar2__4COSDUc(void *this_ptr, u8 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = *(u8 **)(this_ + 0x9EC + pIdx * 4);
    if (player == 0) return;

    u8 idx = *(u8 *)0x801A5C98;
    u8 *r10 = (u8 *)0x80182E08 + idx * 0xA8;

    u32 color[4];
    color[0] = 0x7F;
    color[1] = 0x7F;
    color[2] = 0x7F;
    color[3] = *(u32 *)(this_ + 0x994);

    f32 x = *(f32 *)(r10 + 0x48);
    f32 y = *(f32 *)(r10 + 0x50);
    f32 w = *(f32 *)(r10 + 0x4C);
    f32 h = *(f32 *)(r10 + 0x54);

    PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, *(void **)(this_ + 0x6B0), color, x, w, y, h);
}

// 12. 0x80063784 (1480 bytes)
void RenderStaticOSDParts__4COSDUc(void *this_ptr, u8 mode) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 idx = *(u8 *)0x801A5C9C;
    u8 *r10 = (u8 *)0x80182F78 + idx * 0xD8 + 0x30;

    f32 base[6];
    base[0] = *(f32 *)r10;
    base[1] = *(f32 *)(r10 + 4);
    base[2] = *(f32 *)(r10 + 8);
    base[3] = *(f32 *)(r10 + 12);
    base[4] = *(f32 *)(r10 + 16);
    base[5] = *(f32 *)(r10 + 20);

    if (mode == 1) {
        f32 maxW = *(f32 *)0x800F57CC;
        base[0] = maxW - base[0];
        base[1] = maxW - base[1];
    }

    u32 color[4];
    color[0] = 0x7F;
    color[1] = 0x7F;
    color[2] = 0x7F;
    color[3] = *(u32 *)(this_ + 0x994);

    PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, *(void **)(this_ + 0x6AC), color, base[0], base[1], base[2], base[3]);
}
#endif

// 13. 0x80045180 (1532 bytes)
void UpdateCarried__13CPlayerObjectP10PSR_MATRIX(void *this_ptr, PSR_MATRIX *mtx) {
    u8 *this_ = (u8 *)this_ptr;
    f32 zero = *(f32 *)0x800F482C;
    f32 step = *(f32 *)0x800F4830;

    f32 t34 = *(f32 *)(this_ + 0x34);
    if (t34 > zero) {
        *(f32 *)(this_ + 0x34) = t34 - step;
    }

    if (*(u8 *)(this_ + 0x3E) == 0x63) {
        u8 *player = *(u8 **)this_;
        if (*(u8 *)(player + 0x10000 - 0x4C7D) != 9) {
            return;
        }

        f32 t30 = *(f32 *)(this_ + 0x30);
        if (t30 <= zero) {
            return;
        }
        f32 newT30 = t30 - step;
        *(f32 *)(this_ + 0x30) = newT30;
        if (newT30 > zero) {
            return;
        }

        if (*(u32 *)(player + 0x10000 - 0x7828) != 0) {
            *(u8 *)(this_ + 0x3F) = 1;
            *(u8 *)(this_ + 0x3E) = 0xC5;
            *(u8 *)(this_ + 0x3D) = 2;
            ResetPowerup__12CPlayerStats(player + 0x10000 - 0x7844);
            *(u8 *)(this_ + 0x41) = 1;
        } else {
            *(u8 *)(this_ + 0x3E) = 0xC6;
            *(u8 *)(this_ + 0x3D) = 1;
            *(u8 *)(this_ + 0x3F) = 0;
            ResetPowerup__12CPlayerStats(player + 0x10000 - 0x7844);
            *(u8 *)(this_ + 0x41) = 3;
        }
        return;
    }

    if (mtx != 0) {
        SetCarriedTranslation__13CPlayerObjectP5Vec3F((ResearchPlayerObject *)this_, (Vec3F *)mtx);
    }
}

// 14. 0x80038EBC (1536 bytes)
void ProcessExternalInteractions__11CPlayerAnimUc(void *this_ptr, u8 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u32 flags = *(u32 *)(this_ + 0x7DF4);
    if (flags == 0) return;

    f32 fVal = *(f32 *)0x800F3F58;
    if ((flags & 0x40000000) != 0) {
        flags &= ~0x40000000;
        fVal = *(f32 *)0x800F3F5C;
    } else if ((flags & 0x20000000) != 0) {
        flags &= ~0x20000000;
        fVal = *(f32 *)0x800F3F60;
    }
    *(u32 *)(this_ + 0x7DF4) = flags;

    if ((s32)flags < 0) {
        flags &= 0x7FFFFFFF;
        fVal = *(f32 *)0x800F3F64;
        *(u32 *)(this_ + 0x7DF4) = flags;
    }

    for (u32 i = 0; i < 32; i++) {
        if ((flags & (1 << i)) != 0) {
            flags &= ~(1 << i);
            *(u32 *)(this_ + 0x7DF4) = flags;
            break;
        }
    }
}

// 15. 0x80060C4C (1688 bytes)
void func_80060C4C(void *this_ptr, u32 pIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + pIdx * 0xB400 + 0x520;
    u8 idx = *(u8 *)0x801A5C98;
    u8 *r9 = (u8 *)0x80182E08 + idx * 0xA8 + 0x48;

    u8 pOffsetChar = *(u8 *)(player + 0x10000 - 0x4C7B);
    f32 fChar = (f32)pOffsetChar;

    /* The first pass draws the player's animated HUD marker. The layout row
       stores x, y, width, and height; the game offsets the first two by the
       character slot before passing the quad to the SFX interface renderer. */
    f32 markerX = *(f32 *)(r9 + 0x00) + *(f32 *)0x80182F5C +
                  *(f32 *)0x80182F58 * fChar;
    f32 markerY = *(f32 *)(r9 + 0x04) + *(f32 *)0x80182F5C +
                  *(f32 *)0x80182F58 * fChar;
    f32 markerW = *(f32 *)(r9 + 0x08) + *(f32 *)0x80182F60;
    f32 markerH = *(f32 *)(r9 + 0x0C) + *(f32 *)0x80182F60;

    f32 angle = *(f32 *)(this_ + 0x664 + pIdx * 0x14);
    angle = (angle / *(f32 *)0x800F5630) * *(f32 *)0x800F5634;
    f32 angleSin = sinf(angle);
    f32 angleCos = cosf(angle);
    f32 angleX = (markerX + markerY * 2.0f) / 3.0f;
    f32 angleY = (markerW + markerH) * 0.5f;
    PSR_SFX_SetInterfaceAngle(angleSin, angleCos, angleX, angleY);

    u32 markerColor[4] = {
        0x7F, 0x7F, 0x7F,
        *(u32 *)(this_ + 0x98C + (pOffsetChar + 3) * 4)
    };
    u8 markerVariant = *(u8 *)(player + 0x10000 - 0x4C7A);
    void *markerTexture = *(void **)(this_ + 0x6AC + (markerVariant + 0x15) * 4);
    PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, markerTexture, markerColor,
                                markerX, markerW, markerY, markerH);

    u8 *alarmTimer = player + 0x87BC;
    u32 alarmActive = *(u32 *)(alarmTimer + 0x1C);
    f32 alarmValue = *(f32 *)(alarmTimer + 0x18);
    u8 alarmMode = *(u8 *)(this_ + 0x2C);
    if (alarmActive != 0 || alarmValue != 100.0f || alarmMode > 0x11) {
        f32 progress;
        if (alarmActive != 0) {
            s16 remainingFrames = *(s16 *)(alarmTimer + 0x20);
            f32 framesPerAlarm = (f32)*(u32 *)0x8010C960 * 15.0f;
            progress = (f32)remainingFrames / framesPerAlarm;
        } else {
            progress = alarmValue / 100.0f;
        }

        f32 alarmY = markerX + *(f32 *)(r9 + 0x10) +
                     *(f32 *)(r9 + 0x14) * progress;
        u8 shaderData[24] = {0};
        u16 shader = (u16)(u32)PSR_ReturnIndependentShaderFromID(
            gameGlob + 0x240, (char *)"BERF");
        *(u8 **)&shaderData[0] = gameGlob + 0x240;
        *(u16 *)&shaderData[4] = shader;
        *(u16 *)&shaderData[6] = 0;
        *(u16 *)&shaderData[8] = 0;
        *(u16 *)&shaderData[10] = (u16)(progress * 141.0f) + 100;
        *(u16 *)&shaderData[12] = 0x1F;
        PSR_SFX_SetInterfaceAngle(angleSin, angleCos, angleX, angleY);
        func_800B42EC(shaderData, 0, markerX, markerW, alarmY, markerH);
    }
    PSR_SFX_SetInterfaceAngle(0.0f, 0.0f, 0.0f, 0.0f);

    /* The remaining HUD pass draws the short repeated status-marker row. */
    u8 playerSlot = *(u8 *)(player + 0xB380);
    u8 markerCount = *(u8 *)(gameGlob + 0x2C0 + playerSlot);
    f32 rowX = *(f32 *)(r9 + 0x18) + *(f32 *)0x80182F5C +
               *(f32 *)0x80182F58 * fChar;
    f32 rowY = *(f32 *)(r9 + 0x1C) + *(f32 *)0x80182F5C +
               *(f32 *)0x80182F58 * fChar;
    f32 rowW = *(f32 *)(r9 + 0x20) + *(f32 *)0x80182F60;
    f32 rowH = *(f32 *)(r9 + 0x24) + *(f32 *)0x80182F60;
    f32 rowStep = *(f32 *)(r9 + 0x28);
    f32 rowHeightStep = *(f32 *)(r9 + 0x2C);
    rowH -= rowHeightStep * (f32)markerCount;

    for (u32 i = 0; i < markerCount; i++) {
        u32 frame = (((u32)(*(u8 *)(this_ + 0x2C) / 6) + 2 * i) % 6) + 1;
        u32 shade = 95 / (markerCount - i) + 32;
        u32 iconColor[4] = {shade, shade, shade, markerColor[3]};
        void *texture;
        switch (frame) {
        case 1: texture = *(void **)(this_ + 0x6D0); break;
        case 2: texture = *(void **)(this_ + 0x6D4); break;
        case 3: case 5: texture = *(void **)(this_ + 0x6D8); break;
        default: texture = *(void **)(this_ + 0x6DC); break;
        }
        if (frame == 6)
            texture = *(void **)(this_ + 0x6D4);

        if (frame <= 4) {
            PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, texture, iconColor,
                                        rowX, rowW, rowY, rowH);
        } else {
            PSR_SFX_RenderInterfaceFlat(gameGlob + 0x210, texture, iconColor,
                                        rowY, rowW, rowX, rowH);
        }
        rowX += rowStep;
        rowY += rowStep;
        rowH += rowHeightStep;
    }
}

// 16. 0x80047590 (1804 bytes)
void DamagePlayer__12CPlayerStatsfb(void *this_ptr, f32 damage, u32 flag) {
    u8 *this_ = (u8 *)this_ptr;
    u8 pIdx = *(u8 *)this_;
    u8 *gameGlob = *(u8 **)0x801A5B44;
    u8 *player = gameGlob + pIdx * 0xB400 + 0x520;

    if (*(u32 *)(gameGlob + 0x30000 - 0x2730) != 0) return;
    if (*(u32 *)(gameGlob + 0x30000 - 0x272C) != 0) return;
    if (*(u32 *)(player + 0x10000 - 0x4C74) == 0) return;

    if (*(u32 *)(gameGlob + 0x30000 - 0x273C) != 0 && *(u8 *)(player + 0x10000 - 0x4C14) != 0) {
        damage = *(f32 *)0x800F4990;
    }

    if (!flag) {
        func_80043E84(player);
    }

    // These two checks index the per-player block at gameGlob + pIdx*0xB400,
    // rather than the player object at that base + 0x520.
    if (*(s16 *)(player + 0xB3EA) != -1) return;
    if (*(u8 *)(player + 0xAE6C) == 1) return;

    f32 shield = *(f32 *)(this_ + 0x24);
    if (shield > 0.0f) {
        if (shield >= damage) {
            *(f32 *)(this_ + 0x24) = shield - damage;
            damage = 0.0f;
        } else {
            damage -= shield;
            *(f32 *)(this_ + 0x24) = 0.0f;
        }
    }

    if (damage > 0.0f) {
        f32 health = *(f32 *)(this_ + 0x18) - damage;
        if (health < 0.0f) health = 0.0f;
        *(f32 *)(this_ + 0x18) = health;
        if (health == 0.0f) {
            *(u32 *)(this_ + 0x1C) = 1;
        }
    }
}


void MakeFootFallEffect__4CsfxUcUcb(void *self, u8 playerIdx, u8 footIndex,
                                   u32 useShadow) {
    u8 *glob = reinterpret_cast<u8 *>(g_pGameGlob);
    u8 *playerData = glob + 0x520 + static_cast<u32>(playerIdx) * 0xB400;
    ResearchSimpleShadow shadow;
    Vec3F *position;

    if (useShadow) {
        Vec3F *origin = reinterpret_cast<Vec3F *>(playerData + 0xAFD4);
        MISC_CalculateSimpleShadow__FP5Vec3FP13SIMPLE_SHADOW(origin, &shadow);
        shadow.groundPoint.y = static_cast<f32>(
            static_cast<double>(shadow.groundPoint.y) + lbl_800F5010);
        position = &shadow.groundPoint;
        f32 maxHeight = *reinterpret_cast<f32 *>(playerData + 0xB824)
                      - position->y;
        f32 allowedHeight = *reinterpret_cast<f32 *>(playerData + 0xB4F0)
                          * lbl_800F5018;
        if (maxHeight > allowedHeight) return;
    } else {
        position = reinterpret_cast<Vec3F *>(playerData + 0x869C
                                             + static_cast<u32>(footIndex) * 12);
    }

    u32 arena = *reinterpret_cast<u8 *>(
        *reinterpret_cast<u32 *>(glob + 0x518) + 0x5BD);
    if (arena == 0) {
        f32 *ground = reinterpret_cast<f32 *>(playerData + 0xAFCC);
        if (*reinterpret_cast<u32 *>(static_cast<u8 *>(self) + 0x84) == 0
            && ground[1] + lbl_800F501C >= ground[3]) {
            u8 soundHandle[0x20] = {};
            CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
                self, 6, position, lbl_800F5020, playerIdx, 0, 0, 0);
            u8 *audio = *reinterpret_cast<u8 **>(glob + 0x2D894);
            StartLevelSound__6CAudioi(soundHandle, audio, 0x14);
            musunk_FUN_8007c2f0(soundHandle);
            return;
        }
        if (!useShadow) return;
        u8 *audio = *reinterpret_cast<u8 **>(glob + 0x2D888);
        CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
            audio, 0x33, position, lbl_800F5020, 0, 0, 0, 0);
        return;
    }

    if (arena == 0x0B) {
        u8 *foot = playerData + 0xAFCC;
        f32 dx = *reinterpret_cast<f32 *>(foot + 0x10) - lbl_800F5028;
        f32 dz = *reinterpret_cast<f32 *>(foot + 8) - lbl_800F5024;
        f32 distanceSq = dx * dx + dz * dz;
        if (distanceSq > lbl_800F502C && distanceSq < lbl_800F5030) {
            CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
                self, 6, position, lbl_800F5020, playerIdx, 0, 0, 0);
            return;
        }
        if (!useShadow) return;
        position->y += lbl_800F501C;
        u8 *audio = *reinterpret_cast<u8 **>(glob + 0x2D888);
        CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
            audio, 0x33, position, lbl_800F5020, 0, 0, 0, 0);
        return;
    }

    if (arena == 4) {
        if (*reinterpret_cast<u8 *>(playerData + 0xB383) == 9
            || ENV_GetCurrentSurfaceType__FUc(playerIdx) != 4) return;
        position->y += lbl_800F5034;
        CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
            self, 0x1A, position, lbl_800F5020, playerIdx, 0, 0, 0);
        return;
    }

    if (useShadow) {
        position->y += lbl_800F501C;
        u8 *audio = *reinterpret_cast<u8 **>(glob + 0x2D888);
        CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
            audio, 0x33, position, lbl_800F5020, playerIdx, 0, 0, 0);
    }
}

} // extern "C"

