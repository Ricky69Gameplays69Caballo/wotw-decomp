// UNVERIFIED draft. func_800B65F8 (0x800B65F8, 1176 B): one-time renderer set-up ("GFX init"): quantisation registers, GX FIFO allocation,
// the TEV stage table for the 8 material presets and the default vertex formats.
#include "H_common.h"
extern "C" {

// Arguments: r3 = video-mode class (0,2,4 -> interlaced/progressive flag 1; 1,3,5 -> 0), r4 = clear colour R, r5 = G, r6 = B.
void func_800B65F8(int mode, uint8_t clear_r, uint8_t clear_g, uint8_t clear_b) {
    // Graphics quantisation registers GQR2..GQR5 (= 4|0x40000 etc.): scale type 4,5,6,7 with loads of u8/u16/s8/s16 (for paired-single int->float loads)
    mtspr(0x392, 4u | (4u << 16)); mtspr(0x393, 5u | (5u << 16)); mtspr(0x394, 6u | (6u << 16)); mtspr(0x395, 7u | (7u << 16));
    const int progressive = (mode == 2 || mode == 0 || mode == 4) ? 1 : 0;
    reinterpret_cast<void (*)(int)>(0x800B61F0u)(progressive);                                    // select render mode
    const uint32_t fifo_size = U32(0x802613A0u - 0x7840u + 0x0u);                                  // r29 : GX FIFO byte size
    void *fifo = reinterpret_cast<void *(*)(uint32_t)>(0x800B61C4u)(fifo_size + 0x80);             // aligned allocation
    reinterpret_cast<void *(*)(void *, int, uint32_t)>(0x80082874u)(fifo, 0, fifo_size);           // clear
    reinterpret_cast<void (*)(void *, uint32_t)>(0x80089CF4u)(fifo, fifo_size);                    // DCInvalidateRange
    reinterpret_cast<void (*)(void *, uint32_t)>(0x800A9214u)(fifo, fifo_size);                    // GXInit(fifo, size)
    reinterpret_cast<void (*)(int)>(0x800A688Cu)(0);                                               // GXSetCopyClear-ish
    reinterpret_cast<void (*)(int, int)>(0x800A55C8u)(1, 8);
    reinterpret_cast<void (*)(uint32_t)>(0x800B635Cu)(U32(0x802613A0u - 0x78A0u));                // framebuffer setup
    uint8_t *clear = reinterpret_cast<uint8_t *>(0x802613A0u - 0x78A4u);                           // 3 bytes R,G,B + 0xFF mask
    clear[0] = clear_r; clear[1] = clear_g; clear[2] = clear_b;
    uint32_t colour = *reinterpret_cast<uint32_t *>(clear);
    reinterpret_cast<void (*)(uint32_t *, uint32_t)>(0x800A660Cu)(&colour, 0x00FFFFFFu);           // GXSetCopyClear(color, 0xFFFFFF)
    reinterpret_cast<void (*)(uint32_t, int)>(0x800A68A0u)(U32(0x802613A0u - 0x7894u), 1);
    reinterpret_cast<void (*)(uint32_t)>(0x800988B8u)(U32(0x802613A0u - 0x7890u));                 // VIConfigure / VISetNextFrameBuffer
    reinterpret_cast<void (*)(int)>(0x80098924u)(1);                                               // VISetBlack(1)
    U32(0x802613A0u - 0x784Cu) = 1;
    reinterpret_cast<void (*)(void)>(0x80098788u)();                                               // VIFlush
    if (U32(0x802613A0u - 0x78A8u) != 0) {                                                         // already initialised: report and bail (message at 0x80097EF0)
        reinterpret_cast<void (*)(const char *)>(0x800B6178u)(reinterpret_cast<const char *>(0x80097EF0u));
        return;
    }
    // TEV presets 0..5 and 7: four tables per preset via func_800A4A78(stage, attribute 9/0xA/0xB/0xD, enable, op, shift/bias)
    struct Entry { int stage, attr, enable, op, arg; };
    static const Entry kTev[] = {
        {0,9,1,3,0},{0,0xA,0,1,0},{0,0xB,0,1,0},{0,0xD,1,3,0xB},
        {1,9,1,3,0},{1,0xA,0,1,0},{1,0xB,0,1,0},{1,0xD,1,0,8},
        {2,9,1,3,0},{2,0xA,0,1,0},{2,0xB,0,0,0},{2,0xD,1,3,0xB},
        {3,9,1,3,0},{3,0xA,0,1,0},{3,0xB,0,0,0},{3,0xD,1,0,8},
        {4,9,1,3,0},{4,0xA,0,1,0},{4,0xB,1,5,0},{4,0xD,1,3,0xB},
        {5,9,1,3,0},{5,0xA,0,1,0},{5,0xB,1,5,0},{5,0xD,1,0,8},
        {7,9,1,4,0},{7,0xB,1,5,0},{7,0xD,1,4,0},
    };
    for (unsigned i = 0; i < sizeof(kTev) / sizeof(kTev[0]); ++i)
        reinterpret_cast<void (*)(int, int, int, int, int)>(0x800A4A78u)(kTev[i].stage, kTev[i].attr, kTev[i].enable, kTev[i].op, kTev[i].arg);
    reinterpret_cast<void (*)(int)>(0x800A6FD4u)(1);                                               // GXSetNumChans(1)
    reinterpret_cast<void (*)(int, int, int, int, int, int, int, int, int)>(0x800A7010u)(4, 0, 1, 1, 0, 0, 2, 0, 0);   // GXSetChanCtrl-style default
    reinterpret_cast<void (*)(int)>(0x800A558Cu)(1);
    reinterpret_cast<void (*)(int, int)>(0x800A86B8u)(0, 0x1C);                                    // GXSetCullMode(0, 0x1C)
    reinterpret_cast<void (*)(int, int, int, int)>(0x800AA62Cu)(1, 4, 5, 0);                       // GXSetBlendMode
    reinterpret_cast<void (*)(void)>(0x800B83E8u)();
    reinterpret_cast<void (*)(void)>(0x800BBCCCu)();
    reinterpret_cast<void (*)(void)>(0x800AECACu)();
    reinterpret_cast<void (*)(float, float, int, int)>(0x800B879Cu)(*reinterpret_cast<volatile float *>(0x80097F24u),   // viewport / projection defaults
                                                                     *reinterpret_cast<volatile float *>(0x80097F28u), 0, 0);
    U32(0x802613A0u - 0x78A8u) = 1;                                                                // initialised flag
}
}
