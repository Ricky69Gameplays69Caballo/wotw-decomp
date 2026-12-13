// Front-end arena select screen: input (0x80018234) and a screen constructor (0x800184DC).
// The input handler lets every human member (or only team B(MGR+0x2CB) when +0x3F0 is set) scroll the arena
// preview (+0xAC) left / right, go back (button 2, only in modes with a choice) or confirm (button 1); in the single
// arena mode it auto-confirms after four seconds. Returns the next screen id (0x10 = stay, 0x16 = confirmed, or the
// previous screen W(FE+0x5E0)).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FE W(MGR + 0x518)
#define TICKS_PER_SEC W(0x800FC960u)

extern "C" {
void func_8001598C(uint32_t fe, int v);
void func_80014408(uint8_t *self);
int func_80015994(uint32_t fe);
int func_800065AC(uint32_t pads, int button, int pad);                 // button held
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_80013974(uint8_t *preview, float x, float y, float z);
void func_80013C78(uint8_t *preview, float x, float y, float z);
void func_8007AAAC(uint32_t bank, int sound);
void func_80009190(uint32_t p, int v);
uint8_t func_8002957C(int character, int arena);
void func_8001814C(uint8_t *self);
void func_80013F80(uint8_t *self);                                     // base screen constructor
void func_80010784(uint8_t *label);                                    // FE_CLabel::FE_CLabel
void func_80010E88(uint8_t *control);
}

extern "C" int func_80018234(uint8_t *self) {
    uint32_t pads = W(MGR + 0x4FC);
    int timeout = 0;
    func_8001598C(FE, 0);
    func_80014408(self);
    if (func_80015994(FE) != 0)
        return 0x10;
    for (int t = 0; t < B(FE + 0x5BC); t++) {
        if (W(self + 0x3F0) != 0 && t != B(MGR + 0x2CB))
            continue;
        for (int j = 0; j < B(FE + 0x563 + t * 0x17); j++) {
            uint32_t idx = j + t * 0x17;
            uint32_t fe = FE;
            if (B(fe + 0x560 + idx) != 0)
                continue;
            uint8_t *preview = self + 0xAC;
            if (B(preview + 0x1B1) != 0)
                continue;
            int pad = B(fe + 0x56E + idx);
            if (B(fe + 0x5BE) != 0 || W(MGR + 0x2D8C8) != 0) {
                if (func_800065AC(pads, 3, pad) != 0) {
                    float v = F(0x800F20E4u);
                    func_80013974(preview, v, v, v);
                }
                if (func_800065AC(pads, 4, pad) != 0) {
                    float v = F(0x800F20E4u);
                    func_80013C78(preview, v, v, v);
                }
            } else {
                uint32_t n = W(self + 0x3EC) + 1;
                W(self + 0x3EC) = n;
                if (n > TICKS_PER_SEC * 4)
                    timeout = 1;
            }
            if (B(FE + 0x5BE) != 0 && func_8000650C(pads, 2, pad) != 0) {
                func_8007AAAC(W(MGR + 0x2D894), 1);
                func_80009190(MGR + 0x500, 0);
                return W(FE + 0x5E0);
            }
            if (timeout != 0 || func_8000650C(pads, 1, pad) != 0) {
                func_8007AAAC(W(MGR + 0x2D894), 0x13);
                if (B(FE + 0x5BE) == 0)
                    B(FE + 0x582) = func_8002957C(B(FE + 0x56B), B(FE + 0x5BD));
                func_8001814C(self);
                return 0x16;
            }
        }
    }
    return 0x10;
}

extern "C" uint8_t *func_800184DC(uint8_t *self) {
    func_80013F80(self);
    W(self + 0x1C) = 0x80190E80u;      // vtable
    func_80010784(self + 0x34);
    func_80010784(self + 0xC0);
    func_80010784(self + 0x14C);
    for (int k = 0; k < 6; k++)
        func_80010E88(self + 0x1D8 + k * 0x90);
    W(self + 0x20) = W(MGR + 0x510);
    W(self + 0x24) = W(MGR + 0x4FC);
    return self;
}
