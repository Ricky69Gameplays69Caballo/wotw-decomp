// Game timer and small state helpers (0x800292C8..0x8002F658): the plain front-end render forward, restoring the
// default game settings block (0x80173F60 -> 0x801A5B48, 0xD0 bytes) on the 0xFFFF reset id, the per-frame game
// counter (0x801740E0) that posts the time-up event 0x106 when it reaches the round length (minutes 0x801A5C10 times
// frames-per-minute 0x800FC960, or 30 of them in mode 5), the countdown text, and CEnvironment::DectivateAllObjects.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FRAMES W(0x801740E0u)
#define FPS W(0x800FC960u)

extern "C" {
void func_800143B4(void *self);
void func_80003604(uint32_t q, int ev, int a, int b);
int func_800825F8(char *buf, const char *fmt, ...);             // sprintf
void func_80030530(void *env);
void func_8002D35C(void *env);

void func_800292C8(void *self) {
    func_800143B4(self);
}

void func_80029E1C(int apply, int id) {
    if (id != 0xFFFF || apply == 0)
        return;
    for (int k = 0; k < 0xD0; k += 4)
        W(0x801A5B48u + k) = W(0x80173F60u + k);
}

void TIME_UpdateGameFrameCounter__Fv(void) {
    uint32_t m = MGR;
    if (W(m + 0x2D8AC) != 0 && W(m + 0x2D8B0) == 0)
        return;
    int minutes = W(0x801A5C10u);
    FRAMES = FRAMES + 1;
    int timed = 1;
    if (minutes == -1)
        timed = B(W(m + 0x518) + 0x5BE) == 5;
    if (!timed || W(m + 0x2B0) != 0)
        return;
    uint32_t target = B(W(m + 0x518) + 0x5BE) == 5 ? FPS * 0x1E : minutes * FPS;
    if (FRAMES == target)
        func_80003604(W(MGR + 0x2D884), 0x106, 0, 0);
}

int TIME_GetCountdownTimeString__FPci(char *buf, int minutes) {
    int over = 0;
    if (minutes == -1) {
        func_800825F8(buf, (const char *)0x800F26E4u, 0);
        return over;
    }
    uint32_t total = minutes * FPS, done = FRAMES, left;
    if (done > total) {
        over = 1;
        left = 0;
    } else {
        left = total - done;
    }
    func_800825F8(buf, (const char *)0x800F26D0u, left / FPS);
    return over;
}

void DectivateAllObjects__12CEnvironment(uint8_t *self) {
    W((uint32_t)self + 0x1FF0) = 0;
    func_80030530(self);
    func_8002D35C(self);
}
}
