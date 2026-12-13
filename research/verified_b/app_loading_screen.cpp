// Loading screen loop (0x8000F15C, func_8000F15C). Runs 153 frames: each draws the scene with a clear colour whose
// third component rises by 2 a frame to 0x30, the loading sprite (alpha word 8 * frame over the first 17 frames, then
// held, and from frame 136 on 0x4C0 - 8 * frame, fading it out) and the loading text, then flushes the
// frame and services the sound and the memory card. A last frame draws the bare scene.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

struct PSR_FORMATTED_TEXT_DATA;

extern "C" {
void func_8000AF9C(uint32_t fonts);
void func_8000AFA4(uint32_t fonts, float v);
void func_800B88DC(uint32_t *view, uint32_t camera, uint32_t lights);   // set up the 3D view
void func_800B8B14(void);                                             // render the scene
void func_8000AFAC(uint32_t fonts, uint32_t *sprite);
void func_8000B91C(PSR_FORMATTED_TEXT_DATA *d, float x, float y, const char *fmt, ...);   // TJ_RenderFormattedString
void func_800B9D1C(void);
void func_80009234(uint32_t sound);
void func_80008BA0(uint32_t card);
}

extern "C" void func_8000F15C(void) {
    uint32_t view[7];
    uint32_t sprite[4];
    for (int k = 0; k < 7; k++)
        view[k] = W(0x800F0E74u + k * 4);
    for (int k = 0; k < 4; k++)
        sprite[k] = W(0x800F0F64u + k * 4);
    uint32_t frame = 0, rising = 0, falling = 0x4C0;
    func_8000AF9C(W(MGR + 0x514));
    func_8000AFA4(W(MGR + 0x514), F(0x800F0F8Cu));
    do {
        func_800B88DC(view, W(MGR + 0x2D878) + 0x2AC, 0);
        func_800B8B14();
        uint8_t *clear = (uint8_t *)&view[6];
        if (clear[2] > 0x2F)
            clear[2] = 0x30;
        else
            clear[2] = clear[2] + 2;
        if (frame <= 0x10)
            sprite[3] = rising;
        else if (frame > 0x87)
            sprite[3] = falling;
        frame++;
        falling -= 8;
        rising += 8;
        func_8000AFAC(W(MGR + 0x514), sprite);
        float xy = F(0x800F0F90u);
        func_8000B91C((PSR_FORMATTED_TEXT_DATA *)(W(MGR + 0x514) + 0x1238), xy, xy, (const char *)0x800F0F74u);
        func_800B9D1C();
        func_80009234(W(0x800FC218u));
        func_80008BA0(W(0x800FC1F0u));
    } while (frame <= 0x98);
    func_800B88DC(view, W(MGR + 0x2D878) + 0x2AC, 0);
    func_800B8B14();
    func_800B9D1C();
}
