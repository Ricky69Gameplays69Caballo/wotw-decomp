// Audio DSP task. 0x800CB478 fills the task descriptor (0x8022D2A0 + 0x4A00: IRAM image 0x8018C500 of length
// 0x80259890, DRAM buffer +0xA00 of 8 KB, init vector 0x10 / resume 0x30, init / request / done callbacks
// 0x800CB3E8 / 0x800CB3F4 / 0x800CB44C), clears the ready / busy flags (0x80259E34 / 0x80259E38), initialises the
// wait queue (0x80259E40), starts the DSP if needed (0x800D0A90 / 0x800D09CC), adds the task (0x800D0A98) and waits
// until its init callback marks it ready. 0x800CB8E4 tears it down with interrupts off: clears the running flag
// (0x80259E30), cancels the task (0x800D0B08 on 0x80231CA0), wakes waiters (0x8008DDC0) and resets audio
// (0x8009AB30).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define BASE 0x8022D2A0u
#define READY W(0x80259E34u)
#define QUEUE 0x80259E40u

extern "C" {
void func_8008CFE8(uint32_t queue);                             // OSInitThreadQueue
int func_800D0A90(void);                                        // DSPCheckInit
void func_800D09CC(void);                                       // DSPInit
void func_800D0A98(uint32_t task);                              // DSPAddTask
int func_8008B060(void);                                        // OSDisableInterrupts
int func_8008B088(int level);                                   // OSRestoreInterrupts
void func_800D0B08(uint32_t task);
void func_8008DDC0(uint32_t queue);                             // OSWakeupThread
void func_8009AB30(void);
}

extern "C" void func_800CB478(void) {
    uint32_t t = BASE + 0x4A00;
    W(t + 0xC) = 0x8018C500u;
    W(t + 0x10) = H(0x80259890u);
    W(t + 0x14) = 0;
    W(t + 0x18) = BASE + 0xA00;
    W(t + 0x1C) = 0x2000;
    W(t + 0x20) = 0;
    H(t + 0x24) = 0x10;
    H(t + 0x26) = 0x30;
    W(t + 0x28) = 0x800CB3E8u;
    W(t + 0x2C) = 0x800CB3F4u;
    W(t + 0x30) = 0x800CB44Cu;
    W(t + 0x34) = 0;
    W(t + 4) = 0;
    READY = 0;
    W(0x80259E38u) = 0;
    func_8008CFE8(QUEUE);
    if (func_800D0A90() == 0)
        func_800D09CC();
    func_800D0A98(t);
    while (READY == 0)
        ;
}

extern "C" void func_800CB8E4(void) {
    int level = func_8008B060();
    W(0x80259E30u) = 0;
    func_800D0B08(0x80231CA0u);
    func_8008DDC0(QUEUE);
    func_8009AB30();
    func_8008B088(level);
}
