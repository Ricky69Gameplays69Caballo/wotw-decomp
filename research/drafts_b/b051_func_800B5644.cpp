// UNVERIFIED draft. func_800B5644 (0x800B5644, 1100 B): draws one full-screen textured quad with a default sprite record built on the stack
// (same vertex emission body as func_800B51BC in b050; the begin/end wrapper is 0x800B4BB0 / 0x800BA3AC ... 0x800B4D64 / 0x800B8AEC).
#include "H_common.h"
extern "C" {

struct SpriteRec;   // see b050_sprite_draw.cpp

void func_800B5644(void) {
    const uint32_t texture_set = U32(0x802613A0u - 0x768Cu - 0x0u);                     // global screen/backdrop texture set (r13-0x768C... via lis -0x7fe7)
    if (texture_set == 0) return;
    const float zero = *reinterpret_cast<volatile float *>(0x80097E0Cu);              // 0.0
    const float one  = *reinterpret_cast<volatile float *>(0x80097E10u);              // 1.0
    // default sprite record on the stack:
    //   texture_set, index 0, blend 0, colour bytes (R,G,B,A) = 0xFF each, rectangle (0,0)-(1,1) in the normalised viewport,
    //   texture window (0,0)-(1,1), rotation (sin 0, cos 1), pivot (0,0)
    uint32_t rec[0x13] = {};
    rec[0] = texture_set; rec[1] = 0; rec[2] = 0;
    uint8_t *rb = reinterpret_cast<uint8_t *>(rec);
    rb[0x0F] = 0xFF; rb[0x13] = 0xFF; rb[0x17] = 0xFF; rb[0x1B] = 0xFF;
    float *f = reinterpret_cast<float *>(rec);
    f[0x1C / 4] = zero; f[0x20 / 4] = zero; f[0x24 / 4] = one; f[0x28 / 4] = one;      // x0,y0,x1,y1
    f[0x2C / 4] = zero; f[0x30 / 4] = zero; f[0x34 / 4] = one; f[0x38 / 4] = one;      // u/v window
    f[0x3C / 4] = zero; f[0x40 / 4] = one;  f[0x44 / 4] = zero; f[0x48 / 4] = zero;    // rotation, pivot
    reinterpret_cast<void (*)(void)>(0x800B4BB0u)();                                   // begin sprite pass
    reinterpret_cast<void (*)(void)>(0x800BA3ACu)();                                   // set up GX TEV/alpha state (func_800BA3AC, already recovered)
    func_800B51BC_body(reinterpret_cast<const SpriteRec *>(rec));                        // bind texture + emit 4 vertices (identical to 0x800B5720..0x800B5A48)
    reinterpret_cast<void (*)(void)>(0x800B4D64u)();                                   // end quad
    reinterpret_cast<void (*)(void)>(0x800B8AECu)();                                   // restore GX state
}
}
