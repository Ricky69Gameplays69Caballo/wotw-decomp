// Dolphin PAD: PADClamp (0x80098F2C). For each of the four pads without an error, clamps both sticks onto their
// circles (ClampCircle 0x80098D84) and both analog triggers into [min, max] shifted down by min, using the clamp
// region table at 0x800F7240 (minTrigger, maxTrigger, minStick, ., ., minSubstick, ., ., maxStick, maxSubstick).
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define REGION 0x800F7240u

extern "C" void func_80098D84(int8_t *px, int8_t *py, int8_t radius, int8_t min);   // ClampCircle

static inline void clamp_trigger(uint8_t *t) {
    uint8_t max = B(REGION + 1);
    if (*(volatile uint8_t *)t <= B(REGION + 0)) {
        *(volatile uint8_t *)t = 0;
    } else {
        if (max < *(volatile uint8_t *)t)
            *(volatile uint8_t *)t = max;
        *(volatile uint8_t *)t = *(volatile uint8_t *)t - B(REGION + 0);
    }
}

extern "C" void func_80098F2C(uint8_t *status) {
    for (int i = 0; i < 4; i++, status += 0xC) {
        if ((int8_t)status[0xA] != 0)
            continue;
        func_80098D84((int8_t *)status + 2, (int8_t *)status + 3, (int8_t)B(REGION + 8), (int8_t)B(REGION + 2));
        func_80098D84((int8_t *)status + 4, (int8_t *)status + 5, (int8_t)B(REGION + 9), (int8_t)B(REGION + 5));
        clamp_trigger(status + 6);
        clamp_trigger(status + 7);
    }
}
