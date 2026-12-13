// UNVERIFIED drafts (series B). Shared helpers: raw memory access with absolute DOL addresses, no build or verification performed.
#pragma once
#include <stdint.h>

#define U8(a)   (*reinterpret_cast<volatile uint8_t  *>(static_cast<uintptr_t>(a)))
#define S8(a)   (*reinterpret_cast<volatile int8_t   *>(static_cast<uintptr_t>(a)))
#define U16(a)  (*reinterpret_cast<volatile uint16_t *>(static_cast<uintptr_t>(a)))
#define S16(a)  (*reinterpret_cast<volatile int16_t  *>(static_cast<uintptr_t>(a)))
#define U32(a)  (*reinterpret_cast<volatile uint32_t *>(static_cast<uintptr_t>(a)))
#define S32(a)  (*reinterpret_cast<volatile int32_t  *>(static_cast<uintptr_t>(a)))
#define F32(a)  (*reinterpret_cast<volatile float    *>(static_cast<uintptr_t>(a)))

// g_pGameGlob lives at 0x801A5B44 (lis -0x7fe6 / 0x5b44).  Objects reached through it:
//   glob + 0x30000 - 0x2784 : CEnvironment*     glob + 0x30000 - 0x2788 : CSfx*
//   glob + 0x30000 - 0x2780 : special-event object   glob + 0x30000 - 0x276C : CAudio*
//   glob + 0x30000 - 0x278C : u8 player count   glob + 0x518 : match settings
#define GAME_GLOB       U32(0x801A5B44u)
#define GLOB_ENV        U32(GAME_GLOB + 0x30000u - 0x2784u)
#define GLOB_SFX        U32(GAME_GLOB + 0x30000u - 0x2788u)
#define GLOB_SE         U32(GAME_GLOB + 0x30000u - 0x2780u)
#define GLOB_AUDIO      U32(GAME_GLOB + 0x30000u - 0x276Cu)
#define GLOB_PLAYERS    U8(GAME_GLOB + 0x30000u - 0x278Cu)
#define PLAYER_STRIDE   0xB400u
#define PLAYER_BASE(i)  (GAME_GLOB + 0x520u + (i) * PLAYER_STRIDE)

// Calls into the DOL are written as typed function-pointer casts of an absolute address:
//   reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x80074E1Cu)(a, b);
