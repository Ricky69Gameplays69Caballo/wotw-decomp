// APP_Render (0x8000D2B4, APP_Render__Fv): per-frame rendering by application mode (B(0x80194BB9)).
// 0 counts a splash timer to 0xB3, then draws the scene and the logo text; 1, 4, 5 render through func_8000D248;
// 2 renders the scene only once func_8000A488 reports the loading screen ready; 3 is the front end; 7 is the game:
// the model "drawn" flags of every player's characters are cleared and their shadows drawn (the in-play or the
// out-of-play set depending on the player's state), the scene is drawn (with a blue clear colour in arena states 7
// and 0xB), then the players, the environment, the camera object (virtual call), the effects and the HUD.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define MODE B(0x80194BB9u)
#define PLAYERS B(MGR + 0x2D875)
#define PLAYER(i) (MGR + 0x2D520 + (i) * 0x38)

extern "C" {
void func_800B88DC(uint32_t *view, uint32_t camera, uint32_t lights);   // set up the 3D view
void func_800B8B14(void);                                             // render the scene
void func_800B4664(uint32_t font, const char *text, int a, float x, float y, float size);
void func_80014F04(uint32_t frontend);
void func_800091C8(uint32_t p);
void func_8000D23C(void);
void func_8000D244(void);
void func_8000D240(void);
int func_8000A488(uint32_t loader);
void func_8000D248(uint32_t *view);
void func_80042ADC(uint32_t model);                                   // character shadow
void func_8000C6A4(uint32_t wide);                                    // APP_WidescreenMode
void func_8006C5A8(void);
void func_80048758(uint32_t player);
void func_8000D204(void);                                             // APP_RenderGameEnvironment
void func_80065950(uint32_t effects);
void func_80009D98(uint32_t hud);
void func_800B9D1C(void);
void func_8000FC44(void);
}

typedef void (*VFn)(uint32_t self);

extern "C" void APP_Render__Fv(void) {
    uint32_t view[7];
    for (int k = 0; k < 7; k++)
        view[k] = W(0x800F0E74u + k * 4);
    view[5] = 1;
    switch (MODE) {
    case 0: {
        uint8_t t = B(0x800FCC8Cu);
        B(0x800FCC8Cu) = t + 1;
        if ((uint8_t)(t + 1) <= 0xB3)
            break;
        B(0x800FCC8Cu) = t;
        func_800B88DC(view, W(MGR + 0x2D878) + 0x2AC, 0);
        func_800B8B14();
        float xy = F(0x800F0ED4u);
        func_800B4664(W(MGR + 0x514) + 0x10, (const char *)0x800F0EBCu, 0, xy, xy, F(0x800F0ED8u));
        func_8000D23C();
        func_8000D244();
        func_8000D240();
        break;
    }
    case 3:
        func_800B88DC(view, W(MGR + 0x518) + 0x520, MGR + 0x270);
        func_800B8B14();
        func_80014F04(W(MGR + 0x518));
        func_800091C8(MGR + 0x500);
        func_8000D23C();
        func_8000D244();
        func_8000D240();
        break;
    case 2:
        if (func_8000A488(W(MGR + 0x2D898)) != 0) {
            func_800B88DC(view, W(MGR + 0x2D878) + 0x2AC, 0);
            func_800B8B14();
            break;
        }
        func_8000D248(view);
        break;
    case 1:
    case 4:
    case 5:
        func_8000D248(view);
        break;
    case 7: {
        if (W(MGR + 0x2D8CC) != 0) {
            for (uint8_t i = 0; i < PLAYERS; i++) {
                uint32_t pl = PLAYER(i);
                for (uint8_t j = 0; j < B(pl + 1); j++)
                    W(W(pl + 8 + j * 4) + 0x610) = 0;
                int out_set;
                if (W(W(MGR + 0x518) + 0x5CC) != 0) {
                    uint8_t state = B(MGR + i * 0x38 + 0x2D545);
                    out_set = state == 4 || state == 9;
                } else {
                    out_set = 1;
                }
                if (out_set) {
                    for (uint8_t j = 0; j < B(pl + 3); j++)
                        func_80042ADC(W(pl + 0x14 + j * 4));
                } else {
                    for (uint8_t j = 0; j < B(pl + 1); j++)
                        func_80042ADC(W(pl + 8 + j * 4));
                }
            }
            func_8000C6A4(W(0x801A5BF4u));
        }
        uint8_t arena = B(W(MGR + 0x518) + 0x5BD);
        if (arena == 7 || arena == 0xB) {
            uint8_t *clear = (uint8_t *)&view[6];
            clear[0] = 0x28;
            clear[1] = 0xEF;
            clear[2] = 0xFD;
        }
        func_800B88DC(view, W(MGR + 0x2D878) + 0x2AC, MGR + 0x270);
        func_800B8B14();
        if (B(W(MGR + 0x518) + 0x5BD) == 1)
            func_8006C5A8();
        for (uint8_t i = 0; i < PLAYERS; i++)
            func_80048758(PLAYER(i));
        func_8000D204();
        uint32_t cam = W(MGR + 0x2D880);
        if (cam != 0) {
            uint32_t vt = W(cam);
            ((VFn)W(vt + 0x44))(cam + SH(vt + 0x40));
        }
        func_80065950(W(MGR + 0x2D88C));
        func_800091C8(MGR + 0x500);
        func_8000D23C();
        func_8000D244();
        func_8000D240();
        break;
    }
    default:
        func_800B88DC(view, W(MGR + 0x2D878) + 0x2AC, 0);
        func_800B8B14();
        break;
    }
    if (MODE != 0)
        func_80009D98(W(MGR + 0x2D890));
    func_800B9D1C();
    func_8000FC44();
}
