// CPlayer::PickupPowerup (0x80043434): pickup sound, then (unless the player is stunned) arm the powerup timer and
// kind (+0xB364 / +0xB36C / +0xB368). Kind 1 (berserk) and kind 2 (shield, which also builds its glow effect from the
// two default vectors at 0x800F4724 / 0x800F4730) each announce themselves and start their looping sound.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_8007B844(uint8_t *snd, uint32_t audio, int id);
void func_8007C2F0(uint8_t *snd);
void func_8007C274(uint32_t sound, uint8_t *snd);
void func_8004DFCC(uint32_t obj, int id, int a, int team, int b, int c, int d, float f);
void func_8003E8E0(uint32_t fx, uint32_t *v, int n);
void func_8003E86C(uint32_t fx, uint32_t *a, uint32_t *b);

void func_80043434(uint8_t *self, float t, int kind) {
    uint32_t p = (uint32_t)self;
    uint8_t snd[8];
    func_8007B844(snd, W(MGR + 0x2D894), 0xD);
    func_8007C2F0(snd);
    if (W(p + 0x87D8) != 0)
        return;
    F(p + 0xB364) = t;
    B(p + 0xB36C) = kind;
    F(p + 0xB368) = kind == 2 ? F(0x800F473Cu) : F(0x800F4740u);
    if (kind == 1) {
        func_8004DFCC(W(MGR + 0x2D888), 0x11, 0, B(p + 0xB382), 0, 0, 0, F(0x800F4740u));
        func_8007B844(snd, W(MGR + 0x2D894), 2);
        func_8007C274(p + 0xB35C, snd);
        func_8007C2F0(snd);
    } else if (kind == 2) {
        func_8004DFCC(W(MGR + 0x2D888), 0x12, 0, B(p + 0xB382), 0, 0, 0, F(0x800F4740u));
        uint32_t a[3], b[3];
        for (int i = 0; i < 3; i++) {
            a[i] = W(0x800F4724u + 4 * i);
            b[i] = W(0x800F4730u + 4 * i);
        }
        func_8003E8E0(p + 0x8800, a, 2);
        func_8003E86C(p + 0x8800, a, b);
        func_8007B844(snd, W(MGR + 0x2D894), 1);
        func_8007C274(p + 0xB35C, snd);
        func_8007C2F0(snd);
    }
}
}
