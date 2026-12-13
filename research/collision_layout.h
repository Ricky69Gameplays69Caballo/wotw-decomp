#pragma once
#include "types.h"
#include "classes.h"

// Collision and environment layouts recovered from GTJE5L revision 0 (baserom.dol).
// Validated against instruction offsets in COL_Triangle.cpp, COL_Sphere.cpp,
// COL_Main.cpp, MISC_GetShadowGroundPoint, and CEnvironment collision routines.

typedef void *(*COL_MallocFunc)(u32 size, u32 align);

struct ResearchPlaneEqn {
    f32 a; // 0x00
    f32 b; // 0x04
    f32 c; // 0x08
    f32 d; // 0x0C
};

struct ResearchColSphere {
    u8 unk0;      // 0x00: low 16-bit payload in event 0x200 when surfaceType == 1
    u8 unk1;      // 0x01
    u8 unk2;      // 0x02: high 16-bit payload ((unk2 << 16) | unk0) in event 0x200
    u8 unk3;      // 0x03
    f32 radius;   // 0x04
    Vec3F center; // 0x08..0x14
};

struct ResearchColTri {
    ResearchPlaneEqn plane; // 0x00..0x10
    Vec3F v0;               // 0x10..0x1C
    Vec3F v1;               // 0x1C..0x28
    Vec3F v2;               // 0x28..0x34
    Vec3F normal;           // 0x34..0x40
    u8 hitFlag;             // 0x40: set to 2 by COL_DoSpherePlaneCollision on candidate hit
    u8 surfaceType;         // 0x41: 1 = event trigger (0x200), 3 = special surface (flag 0x10)
    u8 eventId;             // 0x42: passed as arg1 to CEventManager::PostEvent(0x200, ...)
    u8 unk43;               // 0x43
};

struct ResearchColTriangleListEntry {
    u32 count;                 // 0x00
    ResearchColTri *triangles; // 0x04
};

struct ResearchColTriangleList {
    u8 numLists;                             // 0x00
    u8 pad[3];                               // 0x01..0x04
    ResearchColTriangleListEntry entries[16]; // 0x04..0x84
};

struct ResearchObjectInfo {
    u8 pad0[0x7B];
    u8 playerCollide;     // 0x7B: 1 = object blocks players (DoPlayerPlayerCollisionTest)
    u8 playerColRadius;   // 0x7C: integer sphere radius used against players
    u8 unk7D;             // 0x7D
    s8 colGroupIndex; // 0x7E: -1 if no collision group
    u8 pad7F[0x85 - 0x7F];
    u8 subType;       // 0x85
};

struct ResearchHazardInfo {
    u8 pad0[0x78];
    u8 numSubSpheres; // 0x78
};

struct ResearchHazard {
    ResearchColSphere subSpheres[15]; // 0x000..0x12C
    u32 subSphereActive[15];          // 0x12C..0x168
    u8 pad168[0x188 - 0x168];
    ResearchHazardInfo *pInfo;        // 0x188
    u8 pad18C[0x19C - 0x18C];
    u8 active;                        // 0x19C: 0 = inactive
    u8 type;                          // 0x19D: 1 -> 0x100, 4 -> 0x200, else 0x40
    u8 pad19E[2];                     // 0x19E..0x1A0
};

struct ResearchObject {
    u8 pad0[0x1128];
    ResearchColTri colTris[36];  // 0x1128..0x1AB8 (transformed per-object collision triangles)
    u8 pad1AB8[0x1B60 - 0x1AB8];
    Vec3F velocity;              // 0x1B60..0x1B6C
    Vec3F position;              // 0x1B6C..0x1B78
    u8 pad1B78[0x1B94 - 0x1B78];
    ResearchObjectInfo *pInfo;   // 0x1B94
    u32 unk1B98;                 // 0x1B98
    u32 numColTris;              // 0x1B9C
    u8 pad1BA0[4];               // 0x1BA0..0x1BA4
    u8 state;                    // 0x1BA4: 3 = active collidable object
    u8 ownerPlayerIndex;         // 0x1BA5
    u8 unk1BA6;                  // 0x1BA6
    u8 unk1BA7;                  // 0x1BA7
    u8 unk1BA8;                  // 0x1BA8
    u8 unk1BA9;                  // 0x1BA9
    u8 pad1BAA[0x1BB0 - 0x1BAA];
};

struct ResearchEnvironment {
    ResearchHazard hazards[14];                  // 0x0000..0x16C0
    u8 numHazards;                               // 0x16C0
    u8 pad16C1[3];                               // 0x16C1..0x16C4
    CWeakTerrain weakTerrain;                    // 0x16C4..0x1B3C
    u8 pad1B3C[0x1FF4 - 0x1B3C];                // 0x1B3C..0x1FF4
    u32 allowSlide;                              // 0x1FF4
    u32 unk1FF8;                                 // 0x1FF8
    u32 unk1FFC;                                 // 0x1FFC
    u8 pad2000[0x2060 - 0x2000];
    void *unk2060;                               // 0x2060
    u8 pad2064[0x20A4 - 0x2064];
    void *unk20A4;                               // 0x20A4
    u8 pad20A8[0x2224 - 0x20A8];
    ResearchColTriangleListEntry *staticTriEntry; // 0x2224 (points to g_pGameGlob + 0x2CC)
    ResearchColTriangleList colTriList;          // 0x2228..0x22AC
    ResearchObject objects[50];                  // 0x22AC..0x58B0C
};

struct ResearchMatchState {
    u8 pad0[0x5BD];
    u8 arenaId;  // 0x5BD
    u8 gameMode; // 0x5BE: 1..4 = single player / story modes
    u8 unk5BF;   // 0x5BF
};

struct ResearchTexSwap {
    u8 gds[0x30];                    // 0x00..0x30
    u8 gdsAlt[0x30];                 // 0x30..0x60
    u8 gdsAltPancake[0x30];          // 0x60..0x90
    u8 unk90;                        // 0x90: costumeId
    u8 unk91;                        // 0x91: charId
    u8 unk92;                        // 0x92: count charred/alt shaders
    u8 unk93;                        // 0x93
    u8 unk94;                        // 0x94: count alt pancake shaders
    u8 pad95[3];                     // 0x95..0x98
    u32 isAltActive;                 // 0x98
    u32 isCharred;                   // 0x9C
    u32 isAltPancakeActive;          // 0xA0
    char *pAltTexNames;              // 0xA4
    void *pCharInfo;                 // 0xA8
    void *pPancakeCharInfo;          // 0xAC
    u8 charredShaderIndices[0x60];   // 0xB0..0x110
    u8 altShaderIndices[0x60];       // 0x110..0x170
    u8 altPancakeShaderIndices[0xB0];// 0x170..0x220
    void *pIndependentShaders[6];    // 0x220..0x238
    void *pAltIndependentShaders[6]; // 0x238..0x250
    void *pAltPancakeShaders[11];    // 0x250..0x27C
    u32 hasAltCostume;               // 0x27C
};
STATIC_ASSERT(sizeof(ResearchTexSwap) == 0x280, tex_swap_size);

struct ResearchPlayer {
    u8 pad0[0x4F0];
    Vec3F pos4F0;        // 0x4F0
    u8 pad4FC[0x610 - 0x4FC];
    u32 unk610;          // 0x610: active shadow flag
    Vec3F min614;        // 0x614..0x620
    Vec3F max620;        // 0x620..0x62C
    u8 pad62C[0x8740 - 0x62C];
    u8 playerState;      // 0x8740
    u8 pad8741[0x87AC - 0x8741];
    u8 unk87AC;          // 0x87AC
    u8 throwType;        // 0x87AD: 1 = normal, 2 = heavy
    u8 pad87AE[0x87BC - 0x87AE];
    union {
        u8 stats[0xAFD0 - 0x87BC]; // 0x87BC: CPlayerStats
        struct {
            u8 padStats0[0x1C];
            u32 superShieldActive; // 0x87D8
            u8 padStats20[0x10];
            u8 attackSubMode;      // 0x87EC
        };
    };
    f32 bodyRadius;      // 0xAFD0
    u8 padAFD4[0xB054 - 0xAFD4];
    ResearchTexSwap texSwap; // 0xB054..0xB2D4
    u8 padB2D4[0xB2F4 - 0xB2D4];
    Vec3F posB2F4;       // 0xB2F4
    Vec3F pos;           // 0xB300
    u8 padB30C[0xB36C - 0xB30C];
    u8 unkB36C;          // 0xB36C
    u8 padB36D[0xB382 - 0xB36D];
    u8 playerIdxB382;    // 0xB382
    union {
        u8 unkB383;      // 0xB383
        u8 charId;       // 0xB383
    };
    u8 padB384[4];       // 0xB384..0xB388
    u32 unkB388;         // 0xB388
    u8 padB38C[0xB3A4 - 0xB38C];
    u32 unkB3A4;         // 0xB3A4
    u32 unkB3A8;         // 0xB3A8
    u8 padB3AC[0xB3E0 - 0xB3AC];
    u32 playerFlags;     // 0xB3E0
    u8 padB3E4[0xB400 - 0xB3E4];
};

struct ResearchSimpleShadow {
    u8 pad0[0x9C];
    Vec3F groundPoint;   // 0x9C..0xA8
    Vec3F groundNormal;  // 0xA8..0xB4
    f32 unkB4;           // 0xB4
    f32 unkB8;           // 0xB8
    f32 groundDist;      // 0xBC
    u8 padC0[4];         // 0xC0..0xC4
    f32 unkC4;           // 0xC4
    u32 hasGround;       // 0xC8
    u8 shadowType;       // 0xCC
    u8 padCD[3];         // 0xCD..0xD0
};

struct ResearchGameGlobSub2D888 {
    u8 pad0[0x84];
    u32 unk84; // 0x84
};

struct ResearchGameGlob {
    u8 pad0[0x2CC];
    ResearchColTriangleListEntry staticTris;     // 0x2CC..0x2D4
    u32 numColGroups;                            // 0x2D4
    Vec3F groupOffsetA[15];                      // 0x2D8..0x38C
    Vec3F groupOffsetB[15];                      // 0x38C..0x440
    ResearchColTriangleListEntry groupTris[15];  // 0x440..0x4B8
    u8 pad4B8[0x518 - 0x4B8];
    ResearchMatchState *pMatchState;             // 0x518
    u8 pad51C[0x2D874 - 0x51C];
    u8 numPlayers;                               // 0x2D874
    u8 pad2D875[7];                              // 0x2D875..0x2D87C
    ResearchEnvironment *pEnvironment;           // 0x2D87C
    void *unk2D880;                              // 0x2D880
    void *pEventManager;                         // 0x2D884
    union {
        ResearchGameGlobSub2D888 *unk2D888;
        void *pSfx;
    };                                           // 0x2D888
    void *pOSD;                                  // 0x2D88C
    void *unk2D890;                              // 0x2D890
    void *pAudio;                                // 0x2D894
    u8 pad2D898[0x2D8CC - 0x2D898];              // 0x2D898..0x2D8CC
    u32 unk2D8CC;                                // 0x2D8CC
    u8 pad2D8D0[0x2D8E4 - 0x2D8D0];              // 0x2D8D0..0x2D8E4
    u32 unk2D8E4;                                // 0x2D8E4
};

STATIC_ASSERT(sizeof(ResearchPlaneEqn) == 0x10, research_plane_eqn_size);
STATIC_ASSERT(sizeof(CWeakTerrainEntry) == 0x38, weak_terrain_entry_size);
STATIC_ASSERT(sizeof(CWeakTerrain) == 0x478, weak_terrain_size);
STATIC_ASSERT(__builtin_offsetof(CWeakTerrain, liftBaseY) == 0x460, weak_terrain_lift_base_offset);
STATIC_ASSERT(__builtin_offsetof(CWeakTerrain, liftTargetY) == 0x464, weak_terrain_lift_target_offset);
STATIC_ASSERT(__builtin_offsetof(CWeakTerrain, numWeakObjects) == 0x474, weak_terrain_num_objects_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEnvironment, weakTerrain) == 0x16C4, env_weak_terrain_offset);
STATIC_ASSERT(sizeof(ResearchPlayer) == 0xB400, research_player_size);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, unkB383) == 0xB383, player_unkb383_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, unkB388) == 0xB388, player_unkb388_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, numPlayers) == 0x2D874, glob_num_players_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, unk2D880) == 0x2D880, glob_unk2d880_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, pSfx) == 0x2D888, glob_psfx_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, pOSD) == 0x2D88C, glob_posd_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, pAudio) == 0x2D894, glob_paudio_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, unk2D8CC) == 0x2D8CC, glob_unk2d8cc_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, unk2D8E4) == 0x2D8E4, glob_unk2d8e4_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEnvironment, unk1FF8) == 0x1FF8, env_unk1ff8_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEnvironment, unk1FFC) == 0x1FFC, env_unk1ffc_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEnvironment, unk2060) == 0x2060, env_unk2060_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEnvironment, unk20A4) == 0x20A4, env_unk20a4_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, pos4F0) == 0x4F0, player_pos4f0_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, unk610) == 0x610, player_unk610_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, min614) == 0x614, player_min614_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, max620) == 0x620, player_max620_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, stats) == 0x87BC, player_stats_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchMatchState, gameMode) == 0x5BE, match_gamemode_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchMatchState, unk5BF) == 0x5BF, match_unk5bf_offset);
STATIC_ASSERT(sizeof(ResearchColSphere) == 0x14, research_col_sphere_size);
STATIC_ASSERT(__builtin_offsetof(ResearchColSphere, radius) == 0x04, sphere_radius_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchColSphere, center) == 0x08, sphere_center_offset);
STATIC_ASSERT(sizeof(ResearchColTri) == 0x44, research_col_tri_size);
STATIC_ASSERT(__builtin_offsetof(ResearchColTri, v0) == 0x10, tri_v0_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchColTri, v1) == 0x1C, tri_v1_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchColTri, v2) == 0x28, tri_v2_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchColTri, normal) == 0x34, tri_normal_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchColTri, hitFlag) == 0x40, tri_hit_flag_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchColTri, surfaceType) == 0x41, tri_surface_type_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchColTri, eventId) == 0x42, tri_event_id_offset);
STATIC_ASSERT(sizeof(ResearchColTriangleListEntry) == 0x08, research_col_list_entry_size);
STATIC_ASSERT(sizeof(ResearchColTriangleList) == 0x84, research_col_list_size);
STATIC_ASSERT(__builtin_offsetof(ResearchObjectInfo, colGroupIndex) == 0x7E, obj_info_colgroup_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchObject, colTris) == 0x1128, obj_coltris_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchObject, pInfo) == 0x1B94, obj_pinfo_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchObject, numColTris) == 0x1B9C, obj_numcoltris_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchObject, state) == 0x1BA4, obj_state_offset);
STATIC_ASSERT(sizeof(ResearchObject) == 0x1BB0, research_object_size);
STATIC_ASSERT(sizeof(ResearchHazard) == 0x1A0, research_hazard_size);
STATIC_ASSERT(__builtin_offsetof(ResearchEnvironment, hazards) == 0x00, env_hazards_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEnvironment, numHazards) == 0x16C0, env_num_hazards_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEnvironment, allowSlide) == 0x1FF4, env_allow_slide_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEnvironment, staticTriEntry) == 0x2224, env_static_tri_entry_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEnvironment, colTriList) == 0x2228, env_col_tri_list_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEnvironment, objects) == 0x22AC, env_objects_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, bodyRadius) == 0xAFD0, player_body_radius_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, posB2F4) == 0xB2F4, player_pos_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchPlayer, playerIdxB382) == 0xB382, player_idx_offset);
STATIC_ASSERT(sizeof(ResearchSimpleShadow) == 0xD0, research_simple_shadow_size);
STATIC_ASSERT(__builtin_offsetof(ResearchSimpleShadow, groundPoint) == 0x9C, shadow_ground_point_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchSimpleShadow, groundNormal) == 0xA8, shadow_ground_normal_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchSimpleShadow, groundDist) == 0xBC, shadow_ground_dist_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchSimpleShadow, hasGround) == 0xC8, shadow_has_ground_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, staticTris) == 0x2CC, gameglob_static_tris_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, groupOffsetA) == 0x2D8, gameglob_group_offset_a);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, groupOffsetB) == 0x38C, gameglob_group_offset_b);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, groupTris) == 0x440, gameglob_group_tris_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, pMatchState) == 0x518, gameglob_match_state_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, pEnvironment) == 0x2D87C, gameglob_env_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchGameGlob, pEventManager) == 0x2D884, gameglob_event_mgr_offset);
STATIC_ASSERT(sizeof(ResearchPlaneEqn) == sizeof(PLANE_EQN), production_plane_eqn_size);
STATIC_ASSERT(sizeof(ResearchColSphere) == sizeof(COL_SPHERE), production_col_sphere_size);
STATIC_ASSERT(sizeof(ResearchColTri) == sizeof(COL_TRI), production_col_tri_size);
STATIC_ASSERT(sizeof(ResearchColTriangleListEntry) == sizeof(COLTRIANGLE_LIST_ENTRY), production_col_list_entry_size);
STATIC_ASSERT(sizeof(ResearchColTriangleList) == sizeof(COLTRIANGLE_LIST), production_col_list_size);
STATIC_ASSERT(sizeof(ResearchSimpleShadow) == sizeof(SIMPLE_SHADOW), production_simple_shadow_size);
STATIC_ASSERT(sizeof(PSR_MATRIX) == 0x40, psr_matrix_size);
STATIC_ASSERT(sizeof(CRotMatrix) == 0x24, crotmatrix_size);

