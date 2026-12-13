// UNVERIFIED OUTLINE draft generated from the disassembly (scratch/gen_create.py). CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv (0x8004DFCC, ~0x7644 B).
// Csfx::CreateEffect(this = r14, effect = r4, Vec3 *pos = r5 (r24), float scale = f1 (f29), u8 arg6 = r6 (r20), PSR_MATRIX *mtx = r7 (r23), u8 flip = r8 (r19), void *extra = r9 (r18)).
// Frame 0xD08 bytes: +0x7C0 = 0x3F0 byte particle array (memset 0), +0x1C = per-particle control records (0x34 stride), +8 = spawn result record.
// Every case: resolve model/texture resources by name (func_800B6C24 -> handle in r23; func_800B42A4 / func_800B425C -> width/height low halves), build the particle array
// (0x1C bytes per particle: pos xyz, scale, colour via func_800BA620, rand via func_80004B70 / func_80004C18), then join the common tail 0x800555CC:
//     added = func_800BAAA4(effect, handle, game+0xC0, mode, params, &rec, w, h);  this->+0x64 += added;
// The per-case facts below (resource names, float constants, spawn mode, helper calls, instruction count) were read from the code; the arithmetic between them is the
// particle-array fill, see the listing for the exact order.
#include "H_common.h"
extern "C" {
struct Vec3 { float x, y, z; };
struct PSR_MATRIX;
typedef uint32_t (*SpawnFn)(uint32_t, uint32_t, uint32_t, uint32_t, void *, void *, uint32_t, uint32_t);

int CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(void *self, uint32_t effect, Vec3 *pos, float scale, uint8_t arg6, PSR_MATRIX *mtx, uint8_t flip, void *extra) {
    uint8_t particles[0x3F0] = {0};                         // memset(&frame[0x7C0], 0, 0x3F0)
    uint32_t handle = 0, w = 0, h = 0, mode = 0;
    switch (effect) {
    case 0:   // 0x8004E2A4, 57 instructions
        // resources: 0x800F4BBC "HIMP"; 0x800F4BC4 "HIMB"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: 3250
        // calls: 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x800ba620 x1
        // spawn mode: 1
        break;
    case 1:   // 0x8004E388, 89 instructions
        // resources: 0x800F4BCC "STR1"; 0x800F4BD4 "STB1"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: 4, 1000, 1, 0.8
        // calls: 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x800ba620 x1, 0x80004b70 x3
        // spawn mode: 4
        break;
    case 2:   // 0x8004E4EC, 169 instructions
        // resources: 0x800F4BDC "STR2"; 0x800F4BE4 "STB2"; 0x800F00C0 "GFX/FE/REDWAR.GMF"; 0x800F4BEC "STR3"
        // constants: 4, 1000, 1, 0.8, 3000
        // calls: 0x800b6c24 x2, 0x800b42a4 x2, 0x800b425c x2, 0x800ba620 x2, 0x80004b70 x6
        // spawn mode: 4
        break;
    case 4:   // 0x8004E790, 239 instructions
        // resources: 0x800F4BF4 "ind1"; 0x800F4BFC "ind2"; 0x800F4C04 "FIRE"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: 0, 1, 75, 4000, 7.5
        // calls: 0x800b6cc8 x1, 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x800ba620 x1, 0x80004b70 x1, 0x800baaa4 x1
        // spawn mode: 0
        break;
    case 6:   // 0x8004EB4C, 99 instructions
        // resources: 0x800F4C0C "SPL%x"
        // constants: 0, 0.1, 1
        // calls: 0x800825f8 x1, 0x800b6cc8 x1, 0x800b1f58 x1, 0x800bae58 x1
        // spawn mode: n/a
        break;
    case 7:   // 0x8004ECD8, 119 instructions
        // resources: 0x800F4C20 "RIP%d"
        // constants: 1.1, 0.75, 0.45
        // calls: 0x800825f8 x2, 0x80082874 x2, 0x800b6cc8 x1
        // spawn mode: n/a
        break;
    case 8:   // 0x8004EEB4, 36 instructions
        // calls: 0x800b6cc8 x1
        // spawn mode: n/a
        break;
    case 9:   // 0x8004EF44, 649 instructions
        // resources: 0x800F4C28 "STM1"; 0x800F4C04 "FIRE"; 0x800F00C0 "GFX/FE/REDWAR.GMF"; 0x800F4C30 "WFL1"
        // constants: 0x801a02f8, 0x801a02fc, 0x801a0300, 1, -30, 500, 0.5, 0.2, 0.9, 0.3, 0.8, 0.6, 0, 3, 2.5, 0.01, 0.005, 0.00025
        // calls: 0x800038c0 x1, 0x800037f8 x1, 0x800b6c24 x6, 0x800b42a4 x6, 0x800b425c x6, 0x800ba620 x6, 0x80004b70 x14, 0x80004c18 x4, 0x800baaa4 x1
        // spawn mode: 0
        break;
    case 11:   // 0x8004F968, 332 instructions
        // resources: 0x800F4C50 "%s%X"; 0x800F4C58 "MUSH"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: 0.6, 0, 1, 3, 0.5, 2, 4, -20
        // calls: 0x800038c0 x2, 0x800825f8 x1, 0x800b6cc8 x1, 0x80004c18 x3, 0x80004b70 x6, 0x800bae58 x1, 0x8004dfcc x1, 0x800037f8 x1, 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x800ba620 x1
        // spawn mode: 0
        break;
    case 41:   // 0x8004FE98, 121 instructions
        // resources: 0x800F4C60 "mush"
        // constants: 1, 30, 0.1, 1.2, 0
        // calls: 0x800b6cc8 x1, 0x80004294 x1, 0x800bae58 x1
        // spawn mode: n/a
        break;
    case 42:   // 0x8005007C, 98 instructions
        // resources: 0x800F4C68 "GLOW"
        // constants: 0, 1, 0.95, 5.27749e+36, 1.07375e+09, -2.34181e-38, 2.82491e+36, 0.2
        // calls: 0x800b6cc8 x1, 0x80003aec x1
        // spawn mode: n/a
        break;
    case 13:   // 0x80050204, 141 instructions
        // resources: 0x800F4C7C "ICES"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: 0, -10, 38, 72, 20, 1, 35, 24, 33
        // calls: 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x800ba620 x2, 0x800baaa4 x1, 0x80004b70 x4
        // spawn mode: 0
        break;
    case 14:   // 0x80050438, 305 instructions
        // resources: 0x800F4C84 "cu%d%d"; 0x800F0018 "XSWAPS/TY_PANC.GMF"; 0x800F4C8C "CEM%d"
        // constants: 10, 0, 4.06251, 1, 1.5
        // calls: 0x800825f8 x2, 0x800b6cc8 x2
        // spawn mode: n/a
        break;
    case 15:   // 0x800508FC, 111 instructions
        // resources: 0x800F4C94 "SHD%d"
        // constants: 0.5, 1, 0, 0.30902, 0.95106
        // calls: 0x80082874 x1, 0x80004b70 x3, 0x800825f8 x1, 0x800b6cc8 x1, 0x800bae58 x1
        // spawn mode: n/a
        break;
    case 16:   // 0x80050AB8, 148 instructions
        // resources: 0x800F4C9C "SHCK"; 0x800F4CA4 "SHD1"; 0x800F4CAC "SHD2"
        // constants: 0, 1, 1.5, 2.82491e+36
        // calls: 0x800b6cc8 x3, 0x80082874 x1, 0x800bae58 x1
        // spawn mode: n/a
        break;
    case 18:   // 0x80050D08, 194 instructions
        // resources: 0x800F4CB4 "FLY1"; 0x800F00C0 "GFX/FE/REDWAR.GMF"; 0x800F4CBC "POIS"
        // constants: 500, -10, -100, 3000, 2.22, 0, 1
        // calls: 0x800b6c24 x2, 0x800b42a4 x2, 0x800b425c x2, 0x800ba620 x2, 0x800baaa4 x1, 0x800b6cc8 x1
        // spawn mode: 0
        break;
    case 35:   // 0x80051010, 66 instructions
        // constants: 180, 0, 1, 3.14159
        // calls: 0x800b6cc8 x1, 0x80082874 x1, 0x800813ec x1, 0x800814ec x1
        // spawn mode: n/a
        break;
    case 20:   // 0x80051118, 107 instructions
        // resources: 0x800F4CD0 "DUST"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: 5, 7, 25, 10
        // calls: 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x80004b70 x1, 0x80004c18 x2, 0x800ba620 x1
        // spawn mode: 0
        break;
    case 21:   // 0x800512C4, 217 instructions
        // resources: 0x800F4CD8 "tumb"
        // constants: 10, 1, 15, 0.1, 100, 0, 200
        // calls: 0x800b6cc8 x2, 0x80004c18 x2, 0x80004b70 x7, 0x800037f8 x2, 0x800bae58 x2, 0x80082874 x1
        // spawn mode: n/a
        break;
    case 22:   // 0x80051628, 267 instructions
        // resources: 0x800F4BCC "STR1"; 0x800F00C0 "GFX/FE/REDWAR.GMF"; 0x800F4BDC "STR2"; 0x800F4D20 "RNG1"; 0x800F4D28 "RNG2"
        // constants: 0.1, 0.5, 0.25, -20, 1000, 0, 1
        // calls: 0x800b6c24 x2, 0x800b42a4 x2, 0x800b425c x2, 0x80004b70 x6, 0x800037f8 x4, 0x800038c0 x2, 0x800ba620 x2, 0x800baaa4 x2, 0x800b6cc8 x2, 0x800bae58 x1
        // spawn mode: 3
        break;
    case 23:   // 0x80051A54, 139 instructions
        // resources: 0x800F4D30 "SNOW"; 0x800F00C0 "GFX/FE/REDWAR.GMF"; 0x800F4CD0 "DUST"
        // constants: 10, 200, 5, 5000, 0, -30
        // calls: 0x800b6c24 x2, 0x800b42a4 x2, 0x800b425c x2, 0x80004b70 x2, 0x80004be0 x1, 0x800ba620 x2, 0x80004c18 x3
        // spawn mode: 1
        break;
    case 25:   // 0x80051C80, 238 instructions
        // resources: 0x801A5E00; 0x800F4D38 "fp%.2d"
        // constants: 18000, 0, 0.25, 4, 1
        // calls: 0x800ba620 x2, 0x800b6dac x1, 0x800825f8 x1, 0x800b6cc8 x1, 0x800b1f58 x1, 0x80079900 x1, 0x800038c0 x2, 0x800037f8 x2
        // spawn mode: 0
        break;
    case 27:   // 0x80052038, 97 instructions
        // resources: 0x800F4D40 "SNOF"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: 350, 100, 0.1, 0.3, 200, 0.05, 0.6
        // calls: 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x80004b70 x6, 0x800ba620 x1, 0x800baaa4 x1
        // spawn mode: 0
        break;
    case 28:   // 0x800521BC, 72 instructions
        // resources: 0x800F4C0C "SPL%x"
        // constants: 0, 0.4, 0.05, 0.1, 1
        // calls: 0x800825f8 x1, 0x800b6cc8 x1
        // spawn mode: n/a
        break;
    case 29:   // 0x800522DC, 344 instructions
        // resources: 0x800F4C0C "SPL%x"
        // constants: -2, 0.4, 0.05, 0.1, 0.2, 0.8, 0, 1, 0.5, 0.08, 0.16, 0.02, 0.04
        // calls: 0x800825f8 x2, 0x800b6cc8 x2, 0x800bae58 x3
        // spawn mode: n/a
        break;
    case 30:   // 0x8005283C, 323 instructions
        // resources: 0x800F4D48 "WASP"; 0x800F00C0 "GFX/FE/REDWAR.GMF"; 0x800F4D50 "BDB1"; 0x800F4D58 "BDB2"; 0x800F4D60 "BDB3"; 0x800F4D68 "SDB1"; 0x800F4D70 "SDB2"; 0x800F4D78 "SDB3"
        // constants: -20, 800, 1200, 0, 1
        // calls: 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x80004b70 x19, 0x80004c18 x2, 0x800ba620 x1, 0x800baaa4 x1, 0x800b6cc8 x6, 0x800bae58 x4
        // spawn mode: 0
        break;
    case 32:   // 0x80052D48, 54 instructions
        // resources: 0x800F4D80 "blad"
        // constants: 0, 1, 20, 1.07375e+09, -4.43735e-29, -9.18803e-41
        // calls: 0x800b6cc8 x1
        // spawn mode: n/a
        break;
    case 34:   // 0x80052E20, 109 instructions
        // resources: 0x800F4C04 "FIRE"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: -40, 1, 8, 4, 90, 45, 2, 0.25
        // calls: 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x800ba620 x1, 0x80004b70 x6
        // spawn mode: 0
        break;
    case 36:   // 0x80052FD4, 123 instructions
        // resources: 0x800F4D88 "%s%d"
        // constants: 0.1, 0, 1, 10
        // calls: 0x800825f8 x1, 0x800b6cc8 x1, 0x80003aec x1
        // spawn mode: n/a
        break;
    case 37:   // 0x800531C0, 209 instructions
        // resources: 0x800F4CD0 "DUST"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: 500, 0.5, 0.25, 0, 5, 0.4, 1.5, 1
        // calls: 0x800b6c24 x2, 0x800b42a4 x2, 0x800b425c x2, 0x800ba620 x2, 0x80004b70 x12, 0x800037f8 x1, 0x80004c18 x1
        // spawn mode: 6
        break;
    case 39:   // 0x80053504, 641 instructions
        // resources: 0x800F4D90 "spk%d"; 0x800F4D98 "bsk%d"; 0x800F4DA0 "SHK2"; 0x800F4DA8 "BLST"; 0x800F4C68 "GLOW"; 0x800F4DB0 "P-UP"; 0x800F4C04 "FIRE"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: 1, 10, 5, 0.75, 0.5, 0, 15, 4, 8, 12, 12000, 2000, 4000, 30
        // calls: 0x800037f8 x3, 0x800038c0 x2, 0x800825f8 x2, 0x800b6cc8 x5, 0x80004c18 x1, 0x80004b70 x8, 0x80003c20 x1, 0x800bae58 x4, 0x80003d54 x1, 0x80003a0c x1, 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x800ba620 x1, 0x800baaa4 x1
        // spawn mode: 7
        break;
    case 43:   // 0x80053F08, 136 instructions
        // resources: 0x800F4DB8 "STK%d"
        // constants: 0.5, 0, 1, 4.5316e-11, 50776.2, 22
        // calls: 0x800825f8 x1, 0x800b6cc8 x1, 0x800038c0 x1, 0x800037f8 x1, 0x800037c0 x1
        // spawn mode: n/a
        break;
    case 44:   // 0x80054128, 261 instructions
        // resources: 0x800F4DC0 "BLT1"; 0x800F4DC8 "BLT2"; 0x800F4DD0 "BLT3"; 0x800F4C68 "GLOW"
        // constants: 0.5, 0, 1, 10, 0.3, 0x8019b4f0, 0.25, -0.25
        // calls: 0x800b6cc8 x2, 0x800037c0 x1, 0x80003a0c x1, 0x800037f8 x1
        // spawn mode: n/a
        break;
    case 46:   // 0x8005453C, 180 instructions
        // resources: 0x800F4C04 "FIRE"; 0x800F00C0 "GFX/FE/REDWAR.GMF"; 0x800F4DD8 "FOUN"
        // constants: 4000, 0, 7.5, 40, -40
        // calls: 0x800b6c24 x2, 0x800b42a4 x2, 0x800b425c x2, 0x800ba620 x2, 0x80004b70 x1, 0x800baaa4 x2, 0x80004c18 x1
        // spawn mode: 0
        break;
    case 48:   // 0x8005480C, 158 instructions
        // resources: 0x800F4CBC "POIS"; 0x800F00C0 "GFX/FE/REDWAR.GMF"; 0x800F4DE0 "SMOK"
        // constants: -100, 3000, 2.22
        // calls: 0x800b6c24 x2, 0x800b42a4 x2, 0x800b425c x2, 0x800ba620 x2, 0x80004c18 x1, 0x800baaa4 x1
        // spawn mode: 0
        break;
    case 50:   // 0x80054A84, 195 instructions
        // resources: 0x800F4DE8 "tsla"; 0x800F4CD0 "DUST"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: 3, 8, -4, 500, 0.5, 0
        // calls: 0x800b6cc8 x1, 0x800bae58 x2, 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x800ba620 x1, 0x80004b70 x2, 0x800037f8 x1
        // spawn mode: 6
        break;
    case 52:   // 0x80054D90, 175 instructions
        // resources: 0x800F4C04 "FIRE"; 0x800F00C0 "GFX/FE/REDWAR.GMF"; 0x800F4E30 "SPRY"
        // constants: 0, -30, 5000, 0.4, 0.5, 4, 0.8
        // calls: 0x800b6c24 x2, 0x800b42a4 x2, 0x800b425c x2, 0x800ba620 x2, 0x80004c18 x1, 0x800baaa4 x1, 0x80004b70 x7
        // spawn mode: 8
        break;
    case 54:   // 0x8005504C, 102 instructions
        // resources: 0x800F4DE0 "SMOK"; 0x800F00C0 "GFX/FE/REDWAR.GMF"
        // constants: 5000, 0.4, 0.5, 4, 0.8
        // calls: 0x800b6c24 x1, 0x800b42a4 x1, 0x800b425c x1, 0x80004b70 x7, 0x800ba620 x1
        // spawn mode: 8
        break;
    case 55:   // 0x800551E4, 268 instructions
        // resources: 0x800F4C28 "STM1"; 0x800F00C0 "GFX/FE/REDWAR.GMF"; 0x800F4E30 "SPRY"
        // constants: 8.51883e+11, 2.34104e+08, 1.44534e+13, 0.2, 0.5, -30, 500, 0.3, 2.69, 3, 0.4
        // calls: 0x800037f8 x2, 0x800038c0 x1, 0x800b6c24 x2, 0x800b42a4 x2, 0x800b425c x2, 0x800ba620 x2, 0x80004b70 x5, 0x80004c18 x1, 0x800baaa4 x2
        // spawn mode: 2
        break;
    default: return 0;
    }
    uint32_t added = reinterpret_cast<SpawnFn>(0x800BAAA4u)(effect, handle, U32(GAME_GLOB) + 0xC0, mode, particles, nullptr, w, h);
    U32(reinterpret_cast<uint32_t>(self) + 0x64) += added;
    return added;
}
}
