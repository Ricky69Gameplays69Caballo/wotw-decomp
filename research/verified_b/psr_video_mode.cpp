// PSR video setup. 0x800B61F0 chooses the render mode for the TV format (NTSC 0x80187540, PAL 0x8018793C, MPAL
// 0x80187798, EURGB60 0x80187AE0; anything else panics) or the game's own mode (0x80188774) when called with 0,
// remembers the choice (0x80188760) and the argument (0x801887B0), and allocates (0x800B61C4), clears and flushes the
// two framebuffers (16-pixel-aligned width x height x 2 bytes; current / next pairs at 0x80188764..0x80188770).
// 0x800B648C switches the 60 Hz PAL mode on or off: refused while 0x801887B0 is set; an unchanged setting only
// re-applies the display flag (0x8008CB0C), a change re-initialises video (0x800B849C) in the EURGB60 or game mode
// (0x800B635C) and waits two retraces. Returns the current setting (0x801887BC).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define RMODE W(0x80188760u)
#define FB_CUR1 W(0x80188764u)
#define FB_CUR2 W(0x80188768u)
#define FB_NEXT2 W(0x8018876Cu)
#define FB_NEXT1 W(0x80188770u)
#define LOCKED W(0x801887B0u)
#define PAL60 W(0x801887BCu)
#define GAME_MODE 0x80188774u
#define EURGB60_MODE 0x80187AE0u

extern "C" {
uint32_t func_80098AA0(void);                                   // VIGetTvFormat
void func_8008AA34(const char *file, int line, const char *msg, ...);   // OSPanic
void *func_800B61C4(uint32_t size);                             // framebuffer allocation
void *func_80082874(void *p, int c, uint32_t n);                // memset
void func_80089D50(void *addr, uint32_t len);                   // DCStoreRange
void func_8008CB0C(int on);
void func_800B849C(void);
void func_800B635C(uint32_t rmode);
void func_80097A98(void);                                       // VIWaitForRetrace
}

extern "C" void func_800B61F0(uint32_t mode) {
    switch (func_80098AA0()) {
    case 0:
        RMODE = 0x80187540u;
        break;
    case 1:
        RMODE = 0x8018793Cu;
        break;
    case 5:
        RMODE = EURGB60_MODE;
        break;
    case 2:
        RMODE = 0x80187798u;
        break;
    default:
        func_8008AA34((const char *)0x800F7E34u, 0xA3, (const char *)0x800F7E64u);
        break;
    }
    if (mode == 0)
        RMODE = GAME_MODE;
    uint32_t rm = RMODE;
    LOCKED = mode;
    uint32_t size = ((H(rm + 4) + 0xF) & 0xFFF0) * H(rm + 8);
    size += size;
    void *fb1 = func_800B61C4(size);
    void *fb2 = func_800B61C4(size);
    func_80082874(fb1, 0, size);
    func_80082874(fb2, 0, size);
    func_80089D50(fb1, size);
    func_80089D50(fb2, size);
    FB_NEXT1 = (uint32_t)fb1;
    FB_CUR1 = (uint32_t)fb1;
    FB_NEXT2 = (uint32_t)fb2;
    FB_CUR2 = (uint32_t)fb2;
}

extern "C" uint32_t func_800B648C(uint32_t on) {
    if (LOCKED != 0)
        return 0;
    if (PAL60 == on) {
        func_8008CB0C(on != 0 ? 1 : 0);
    } else {
        PAL60 = on;
        func_800B849C();
        if (PAL60 != 0) {
            func_800B635C(EURGB60_MODE);
            func_8008CB0C(1);
        } else {
            func_800B635C(GAME_MODE);
            func_8008CB0C(0);
        }
        func_80097A98();
        func_80097A98();
    }
    return PAL60;
}
