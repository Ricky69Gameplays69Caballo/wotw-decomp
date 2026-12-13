#ifndef RESEARCH_PLAYER_LAYOUT_H
#define RESEARCH_PLAYER_LAYOUT_H

#include "types.h"
#include "classes.h"
#include "research/collision_layout.h"

#ifdef __cplusplus
extern "C" {
#endif

STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, playerState) == 0x8740, player_state_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, unk87AC) == 0x87AC, player_unk87ac_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, throwType) == 0x87AD, player_throw_type_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, superShieldActive) == 0x87D8, player_shield_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, attackSubMode) == 0x87EC, player_attack_submode_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, bodyRadius) == 0xAFD0, player_body_radius_offset_chk);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, texSwap) == 0xB054, player_texswap_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, posB2F4) == 0xB2F4, player_posb2f4_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, pos) == 0xB300, player_world_pos_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, unkB36C) == 0xB36C, player_unkb36c_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, playerIdxB382) == 0xB382, player_index_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, charId) == 0xB383, player_charid_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, unkB3A4) == 0xB3A4, player_unkb3a4_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, playerFlags) == 0xB3E0, player_flags_offset);
STATIC_ASSERT(sizeof(ResearchPlayer) == 0xB400, player_size);

// CPlayerAnim structure layout
struct ResearchPlayerAnim {
    u8 pad0[0x834];
    ResearchPlayer *pPlayer;             // 0x0834
    u8 pad838[0x848 - 0x838];
    ResearchPlayer **ppOtherPlayer;      // 0x0848: pointer to opponent player pointer
    PLYR_BASIC_INFO *pBasicInfo;         // 0x084C
    u8 pad850[0x88C - 0x850];
    Vec3F unk88C;                        // 0x088C
    u8 pad898[0x89C - 0x898];
    Vec3F *pPosition;                    // 0x089C: pointer to player position
    Vec3F *pFacingVector;                // 0x08A0: pointer to facing direction
    u8 pad8A4[0x8C0 - 0x8A4];
    f32 targetAngle;                     // 0x08C0: rotation angle
    u8 pad8C4[0x928 - 0x8C4];
    u8 unk928;                           // 0x0928
    u8 pad929[2];
    u8 unk92B;                           // 0x092B
    u8 currentAttackType;                // 0x092C
    u8 pad92D[3];
    u32 unk930;                          // 0x0930
    u8 pad934[0x93E - 0x934];
    u16 unk93E;                          // 0x093E
    u8 unk940;                           // 0x0940
    u8 unk941;                           // 0x0941
    u8 pad942[0x958 - 0x942];
    u32 audioEventHandle[2];             // 0x0958
    u8 pad960[0x1C40 - 0x960];
    u16 currentAnimFrameU16;             // 0x1C40
    u8 pad1C42[0x1C52 - 0x1C42];
    s16 unk1C52;                         // 0x1C52
    u8 pad1C54[0x7DE4 - 0x1C54];
    f32 unk7DE4;                         // 0x7DE4
    f32 unk7DE8;                         // 0x7DE8
    f32 animFrame;                       // 0x7DEC
    u32 *pUnk7DF0;                       // 0x7DF0
    u8 pad7DF4[0x7DFC - 0x7DF4];
    u32 animFlags;                       // 0x7DFC: bit 0x80 throw released, bit 0x20000 skeleton geom
    u8 pad7E00[4];
    u8 currentAnim;                      // 0x7E04
    u8 unk7E05;                          // 0x7E05
    u8 rotationState;                    // 0x7E06
    u8 pad7E07[5];
    u32 robotCatAudioHandle[2];          // 0x7E0C..0x7E14
    u32 audioHandle2[2];                 // 0x7E14..0x7E1C
    u32 audioHandle3[2];                 // 0x7E1C..0x7E24
    u32 robotCatAudioActive;             // 0x7E24
    u8 pad7E28[8];
    u32 audioDueToAnimFlag;              // 0x7E30
};

STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, pPlayer) == 0x834, anim_player_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, ppOtherPlayer) == 0x848, anim_ppother_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, pBasicInfo) == 0x84C, anim_basicinfo_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, unk88C) == 0x88C, anim_unk88c_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, pPosition) == 0x89C, anim_pos_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, pFacingVector) == 0x8A0, anim_facing_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, targetAngle) == 0x8C0, anim_targetangle_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, unk928) == 0x928, anim_unk928_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, unk92B) == 0x92B, anim_unk92b_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, currentAttackType) == 0x92C, anim_attacktype_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, unk930) == 0x930, anim_unk930_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, unk93E) == 0x93E, anim_unk93e_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, unk940) == 0x940, anim_unk940_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, unk941) == 0x941, anim_unk941_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, audioEventHandle) == 0x958, anim_audioevent_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, currentAnimFrameU16) == 0x1C40, anim_frameu16_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, unk1C52) == 0x1C52, anim_unk1c52_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, unk7DE4) == 0x7DE4, anim_unk7de4_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, unk7DE8) == 0x7DE8, anim_unk7de8_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, animFrame) == 0x7DEC, anim_frame_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, pUnk7DF0) == 0x7DF0, anim_punk7df0_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, animFlags) == 0x7DFC, anim_flags_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, currentAnim) == 0x7E04, anim_curranim_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, unk7E05) == 0x7E05, anim_unk7e05_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, rotationState) == 0x7E06, anim_rotstate_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, robotCatAudioHandle) == 0x7E0C, anim_rcaudio_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, robotCatAudioActive) == 0x7E24, anim_rcactive_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerAnim, audioDueToAnimFlag) == 0x7E30, anim_audiodue_offset);

// CPlyrCollision structure layout
struct ResearchPlyrCollision {
    PLYR_BASIC_INFO *pBasicInfo; // 0x00
    ResearchPlayer *pPlayer;     // 0x04
    Vec3F unk08;                 // 0x08..0x14
    u8 playerIndexPlus1;         // 0x14
    u8 unk15;                    // 0x15
    u8 charId;                   // 0x16
    u8 pad17;                    // 0x17
    f32 unk18;                   // 0x18
    Vec3F colCenter;             // 0x1C..0x28
    Vec3F colOffset;             // 0x28..0x34
    Vec3F unk34;                 // 0x34..0x40
    u32 flags40;                 // 0x40
};

STATIC_ASSERT(__builtin_offsetof(ResearchPlyrCollision, pBasicInfo) == 0x00, plyr_col_basicinfo_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlyrCollision, pPlayer) == 0x04, plyr_col_player_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlyrCollision, unk08) == 0x08, plyr_col_unk08_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlyrCollision, playerIndexPlus1) == 0x14, plyr_col_idxplus1_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlyrCollision, unk15) == 0x15, plyr_col_unk15_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlyrCollision, charId) == 0x16, plyr_col_charid_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlyrCollision, unk18) == 0x18, plyr_col_unk18_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlyrCollision, colCenter) == 0x1C, plyr_col_colcenter_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlyrCollision, colOffset) == 0x28, plyr_col_coloffset_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlyrCollision, unk34) == 0x34, plyr_col_unk34_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlyrCollision, flags40) == 0x40, plyr_col_flags40_offset);

// CPlayerHat structure layout
struct ResearchPlayerHat {
    u8 gds[0x30];                // 0x00..0x30: GDS embedded
    ResearchPlayer *pPlayer;     // 0x30
    Vec3F velocity;              // 0x34..0x40 (x=0x34, y=0x38, z=0x3C)
    Vec3F pos;                   // 0x40..0x4C
    u32 state;                   // 0x4C: 1 = attached, 0 = flying/falling
    s16 timer;                   // 0x50: lifetime timer
    u8 alpha;                    // 0x52: alpha transparency
    u8 geomId;                   // 0x53: geometry index in GDS
    u8 hatId;                    // 0x54: hat/costume index (0x65 = none)
    u8 pad55[3];
};

STATIC_ASSERT(__builtin_offsetof(ResearchPlayerHat, pPlayer) == 0x30, hat_player_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerHat, velocity) == 0x34, hat_velocity_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerHat, pos) == 0x40, hat_pos_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerHat, state) == 0x4C, hat_state_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerHat, timer) == 0x50, hat_timer_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerHat, alpha) == 0x52, hat_alpha_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerHat, geomId) == 0x53, hat_geomid_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerHat, hatId) == 0x54, hat_hatid_offset);

// CPlayerLight structure layout
struct ResearchPlayerLight {
    u8 playerIndex;              // 0x00
    u8 pad01[3];
    Vec3F effectLightColor;      // 0x04..0x10
    Vec3F effectLightDir;        // 0x10..0x1C
    Vec3F ambientColor;          // 0x1C..0x28
    u32 effectLightActive;       // 0x28
};

STATIC_ASSERT(__builtin_offsetof(ResearchPlayerLight, playerIndex) == 0x00, light_player_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerLight, effectLightColor) == 0x04, light_color_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerLight, effectLightDir) == 0x10, light_dir_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerLight, ambientColor) == 0x1C, light_ambient_offset);
// CFacialAnim structure layout
struct ResearchFacialAnim {
    void *pFuncData;             // 0x00
    u8 *unk04;                   // 0x04
    f32 currentBlend[5];         // 0x08..0x1C
    f32 targetBlend[5];          // 0x1C..0x30
    u32 blendTimer;              // 0x30
    u8 pad34[4];                 // 0x34..0x38
    u8 currentExpression;        // 0x38
    u8 weightType;               // 0x39
    u8 charId;                   // 0x3A
    u8 pad3B[5];                 // 0x3B..0x40
};

STATIC_ASSERT(sizeof(ResearchFacialAnim) == 0x40, facial_anim_size);
STATIC_ASSERT(__builtin_offsetof(ResearchFacialAnim, pFuncData) == 0x00, facial_pfunc_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchFacialAnim, currentBlend) == 0x08, facial_curblend_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchFacialAnim, targetBlend) == 0x1C, facial_tgtblend_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchFacialAnim, blendTimer) == 0x30, facial_timer_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchFacialAnim, currentExpression) == 0x38, facial_currexpr_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchFacialAnim, weightType) == 0x39, facial_weight_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchFacialAnim, charId) == 0x3A, facial_charid_offset);

// CPlayerObject layout
struct ResearchPlayerObject {
    ResearchPlayer *pPlayer;             // 0x00
    u8 playerIdx;                        // 0x04
    u8 pad05[3];
    Vec3F carriedTranslation;            // 0x08..0x14
    Vec3F unk14;                         // 0x14..0x20
    Vec3F unk20;                         // 0x20..0x2C
    u8 unk2C;                            // 0x2C
    u8 unk2D;                            // 0x2D
    u8 pad2E[2];
    f32 unk30;                           // 0x30
    f32 unk34;                           // 0x34
    u32 unk38;                           // 0x38
    u8 pad3C;
    u8 unk3D;                            // 0x3D
    u8 carriedType;                      // 0x3E
    u8 unk3F;                            // 0x3F
    u8 pad40[8];
    ResearchPlayer *pCarriedPlayer;      // 0x48
};

STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, pPlayer) == 0x00, plyrobj_player_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, playerIdx) == 0x04, plyrobj_idx_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, carriedTranslation) == 0x08, plyrobj_trans_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, unk14) == 0x14, plyrobj_unk14_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, unk20) == 0x20, plyrobj_unk20_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, unk2C) == 0x2C, plyrobj_unk2c_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, unk2D) == 0x2D, plyrobj_unk2d_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, unk30) == 0x30, plyrobj_unk30_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, unk34) == 0x34, plyrobj_unk34_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, unk38) == 0x38, plyrobj_unk38_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, unk3D) == 0x3D, plyrobj_unk3d_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, carriedType) == 0x3E, plyrobj_type_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, unk3F) == 0x3F, plyrobj_unk3f_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerObject, pCarriedPlayer) == 0x48, plyrobj_otherplayer_offset);

// CPlayerShock layout
struct ResearchPlayerShock {
    u8 unk00;                            // 0x00
    u8 shockId;                          // 0x01
    u8 unk02;                            // 0x02
    u8 activeShockType;                  // 0x03
    u16 shockTimer;                      // 0x04
    u8 unk06;                            // 0x06
    u8 unk07;                            // 0x07
    u32 unk08;                           // 0x08
    u32 unk0C;                           // 0x0C
};

STATIC_ASSERT(sizeof(ResearchPlayerShock) == 0x10, plyrshock_size);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerShock, shockId) == 0x01, plyrshock_id_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerShock, unk02) == 0x02, plyrshock_unk02_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerShock, activeShockType) == 0x03, plyrshock_type_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerShock, shockTimer) == 0x04, plyrshock_timer_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerShock, unk06) == 0x06, plyrshock_unk06_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerShock, unk08) == 0x08, plyrshock_unk08_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerShock, unk0C) == 0x0C, plyrshock_unk0c_offset);

// CPlayerStats layout
struct ResearchPlayerStats {
    u8 playerIndex;                      // 0x00
    u8 charId;                           // 0x01
    u8 pad02[2];
    u32 audioHandle[2];                  // 0x04..0x0C
    f32 unk0C;                           // 0x0C
    f32 unk10;                           // 0x10
    u8 unk14;                            // 0x14
    u8 pad15[3];
    f32 berserkPoints;                   // 0x18
    u32 isBerserkActive;                 // 0x1C
    s16 berserkTimer;                    // 0x20
    u8 unk22;                            // 0x22
    u8 pad23;
    f32 health;                          // 0x24
    u16 unk28;                           // 0x28
    u8 pad2A[2];
    f32 unk2C;                           // 0x2C
    u8 unk30;                            // 0x30
    u8 pad31[3];
};

STATIC_ASSERT(sizeof(ResearchPlayerStats) == 0x34, plyrstats_size);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, playerIndex) == 0x00, plyrstats_idx_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, charId) == 0x01, plyrstats_charid_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, audioHandle) == 0x04, plyrstats_audio_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, unk0C) == 0x0C, plyrstats_unk0c_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, unk10) == 0x10, plyrstats_unk10_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, unk14) == 0x14, plyrstats_unk14_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, berserkPoints) == 0x18, plyrstats_berserkpts_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, isBerserkActive) == 0x1C, plyrstats_berserkactive_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, berserkTimer) == 0x20, plyrstats_berserktimer_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, unk22) == 0x22, plyrstats_unk22_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, health) == 0x24, plyrstats_health_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, unk28) == 0x28, plyrstats_unk28_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, unk2C) == 0x2C, plyrstats_unk2c_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayerStats, unk30) == 0x30, plyrstats_unk30_offset);

// Forward declaration of CHARACTERSET_INFORMATION is in types.h

#ifdef __cplusplus
}
#endif

#endif // RESEARCH_PLAYER_LAYOUT_H
