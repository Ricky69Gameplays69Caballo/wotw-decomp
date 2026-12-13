// PAL refresh-rate choice screen (0x8000F520, func_8000F520). Shows the question (text 0x10A) with the two answers
// (0x2E / 0x2F); left / right (pad buttons 5 / 6 on any of the four pads) toggle the highlighted answer, whose
// brightness pulses between 0x40 and 0x80, and A (button 1) confirms it; 500 frames without a toggle also end the
// screen. The whole screen fades in. The choice selects the video mode (func_800B648C) and the tick rate
// TICKS_PER_SEC (W(0x800FC960) = 60 or 50), then a confirmation (text 0x10C / 0x10B) is shown for three seconds,
// fading out over its last 16 frames.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FONTS W(MGR + 0x514)
#define TICKS_PER_SEC W(0x800FC960u)

struct PSR_FORMATTED_TEXT_DATA;

extern "C" {
void func_800B88DC(uint32_t *view, uint32_t camera, uint32_t lights);   // set up the 3D view
void func_800B8B14(void);                                             // render the scene
void func_80006450(uint32_t pads);                                    // read the pads
int func_8000650C(uint32_t pads, int button, int pad);                // button pressed this frame
const char *func_8000FFD4(int id);                                    // localised text
void func_8000AF6C(uint32_t fonts, int align);
void func_8000AF74(uint32_t fonts, float size);
void func_8000AF7C(uint32_t fonts, uint32_t *color);
void func_8000B91C(PSR_FORMATTED_TEXT_DATA *d, float x, float y, const char *fmt, ...);   // TJ_RenderFormattedString
void func_800B9D1C(void);
void func_80008BA0(uint32_t card);
void func_80009234(uint32_t sound);
void func_800B648C(int sixty);
}

static inline PSR_FORMATTED_TEXT_DATA *text_data(void) {
    return (PSR_FORMATTED_TEXT_DATA *)(FONTS + 0x91C);
}

static inline uint32_t fade(uint32_t level, float f) {
    return (uint8_t)(int)((float)level * f);
}

static inline void draw_scene(uint32_t *view) {
    func_800B88DC(view, W(MGR + 0x2D878) + 0x2AC, 0);
    func_800B8B14();
}

static inline int any_pad(int button) {
    for (int pad = 0; pad < 4; pad++)
        if (func_8000650C(W(MGR + 0x4FC), button, pad) != 0)
            return 1;
    return 0;
}

extern "C" void func_8000F520(void) {
    uint32_t view[7];
    uint32_t color[4];
    for (int k = 0; k < 7; k++)
        view[k] = W(0x800F0FB4u + k * 4);
    uint32_t color0 = W(0x800F0FD0u);
    int running = 1, sixty = 1, idle = 0, highlight = 1;
    uint32_t pulse = 0x64;
    int step = 4;
    float glow = F(0x800F1020u);
    float alpha = F(0x800F0FE0u);
    do {
        draw_scene(view);
        func_80006450(W(MGR + 0x4FC));
        if (any_pad(1)) {
            running = 0;
            sixty = highlight;
        }
        if (any_pad(5) || any_pad(6)) {
            highlight = highlight == 1 ? 0 : 1;
            idle = 0;
        }
        uint32_t lit60, lit50;
        if (highlight != 0) {
            lit60 = (uint8_t)pulse;
            lit50 = 0x40;
        } else {
            lit50 = (uint8_t)pulse;
            lit60 = 0x40;
        }
        if (pulse - 0x40 > 0x3F)
            step = -step;
        idle++;
        const char *question = func_8000FFD4(0x10A);
        pulse += step;
        const char *answer60 = func_8000FFD4(0x2E);
        const char *answer50 = func_8000FFD4(0x2F);
        color[1] = W(0x800F0FD4u);
        color[2] = W(0x800F0FD8u);
        color[3] = W(0x800F0FDCu);
        color[0] = color0;
        func_8000AF6C(FONTS, 1);
        func_8000AF74(FONTS, F(0x800F0FE4u));
        color[3] = fade(color[3], alpha);
        func_8000AF7C(FONTS, color);
        func_8000B91C(text_data(), F(0x800F0FF0u), F(0x800F0FF4u), question);
        func_8000AF74(FONTS, F(0x800F0FF8u));
        color[3] = fade(lit60, alpha);
        func_8000AF7C(FONTS, color);
        func_8000B91C(text_data(), F(0x800F0FF0u), F(0x800F0FFCu), answer60);
        color[3] = fade(lit50, alpha);
        func_8000AF7C(FONTS, color);
        func_8000B91C(text_data(), F(0x800F0FF0u), F(0x800F1000u), answer50);
        func_8000AF74(FONTS, F(0x800F1004u));
        func_8000AF6C(FONTS, 4);
        color[3] = (uint8_t)(int)(alpha * glow);
        func_8000AF7C(FONTS, color);
        PSR_FORMATTED_TEXT_DATA *d = text_data();
        func_8000B91C(d, F(0x800F1008u), F(0x800F100Cu), func_8000FFD4(0x4B));
        func_800B9D1C();
        if (idle > 0x1F3)
            running = 0;
        float full = F(0x800F1010u);
        if (alpha >= full)
            alpha = full;
        else
            alpha = alpha + F(0x800F1014u);
        func_80008BA0(W(0x800FC1F0u));
        func_80009234(W(0x800FC218u));
    } while (running != 0);

    func_800B648C(sixty);
    TICKS_PER_SEC = sixty != 0 ? 60 : 50;
    draw_scene(view);
    func_800B9D1C();
    int frames = TICKS_PER_SEC * 3;
    color0 = W(0x800F0FD0u);
    for (int n = 0; n < frames;) {
        draw_scene(view);
        int left = frames - n;
        color[0] = color0;
        color[1] = W(0x800F0FD4u);
        color[2] = W(0x800F0FD8u);
        color[3] = W(0x800F0FDCu);
        if (left <= 0x10) {
            int a = 0x80 - ((0x10 - left) << 7) / 14;
            if (a < 0)
                a = 0;
            color[3] = a;
        }
        const char *msg60 = func_8000FFD4(0x10C);
        const char *msg50 = func_8000FFD4(0x10B);
        func_8000AF6C(FONTS, 1);
        func_8000AF74(FONTS, F(0x800F1018u));
        func_8000AF7C(FONTS, color);
        n++;
        func_8000B91C(text_data(), F(0x800F0FF0u), F(0x800F101Cu), sixty != 0 ? msg60 : msg50);
        func_800B9D1C();
        func_80008BA0(W(0x800FC1F0u));
        func_80009234(W(0x800FC218u));
    }
    draw_scene(view);
    func_800B9D1C();
}
