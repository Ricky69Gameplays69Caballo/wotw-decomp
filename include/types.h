#pragma once

typedef signed char s8;
typedef signed short s16;
typedef signed int s32;
typedef signed long long s64;

typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef unsigned long long u64;

typedef float f32;

struct Vec3F {
    f32 x;
    f32 y;
    f32 z;
};

struct Vec2F {
    f32 x;
    f32 y;
};

struct SIMPLE_SHADOW {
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

struct PLANE_EQN {
    f32 a;
    f32 b;
    f32 c;
    f32 d;
};

struct COL_SPHERE {
    u8 unk0;
    u8 unk1;
    u8 unk2;
    u8 unk3;
    f32 radius;
    Vec3F center;
};

struct COL_TRI {
    PLANE_EQN plane;
    Vec3F v0;
    Vec3F v1;
    Vec3F v2;
    Vec3F normal;
    u8 hitFlag;
    u8 surfaceType;
    u8 eventId;
    u8 unk43;
};

struct COLTRIANGLE_LIST_ENTRY {
    u32 count;
    COL_TRI *triangles;
};

struct COLTRIANGLE_LIST {
    u8 numLists;
    u8 pad[3];
    COLTRIANGLE_LIST_ENTRY entries[16];
};

struct PSR_GDS{};
struct PSR_BAD{};
struct _PSR_FORMATTED_TEXT_DATA{};
struct _PSR_FONT_DEFINITION{};
struct CHARACTERSET_INFORMATION{};
struct PSR_MATRIX {
    f32 m[4][4];
};
struct STICK_WAGGLE {
    u8 count;
    u8 prevDir;
};
struct BACKGROUNDS{};
struct OBJECT{};
struct PLYR_BASIC_INFO{};
struct CHARACTER_FUNCTION_DATA{};
struct AI_AVOIDANCE_INSTANCE{};

struct PSR_COLOUR {
    u32 r, g, b, a;
};


class CPlayer;
class CRotMatrix;

// typedef unsigned char bool;

#define STATIC_ASSERT(COND,MSG) static int static_assertion_##MSG[(COND)?1:-1]

#define __ASM __attribute__ ((naked))

#define dontmangle extern "C"

#define CFIELD(type, offset) (*(type*)((u8*)this + offset))
#define PFIELD(var, type, offset) ((type*)((u8*)var + offset))

// template<typename T>
// inline T* fieldptr(void* ptr, u32 offset) {
//     return (T*)((u8*)ptr + offset);
// }