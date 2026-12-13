// PSR frame render (0x800B9D48). Runs one frame's passes in order: begin (0x800A52FC, 0x800B8248, 0x800AEDA0),
// the optional background pass (0x800BB360 when the render state's background flag 0x801F7A84 is set), scene setup
// (0x800B55A4, 0x800B1038, 0x800BBF20), the draw layers 0, then objects (0x800BA0BC), layers 4 and 1, the optional
// overlay (0x800BB464 on 0x801F7A8C), layer 5, the user frame hook (0x8018883C) and the end of frame (0x800B821C,
// 0x800B4D9C, 0x800AEC20).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define BACKGROUND W(0x801F7A84u)
#define FRAME_HOOK W(0x8018883Cu)

extern "C" {
void func_800A52FC(void);
void func_800B8248(void);
void func_800AEDA0(void);
void func_800BB360(void);
void func_800B55A4(void);
void func_800B1038(void);
void func_800BBF20(void);
void func_800B8F04(int layer);
void func_800BA0BC(void);
void func_800BB464(void *state);
void func_800B821C(void);
void func_800B4D9C(void);
void func_800AEC20(void);
}

extern "C" void func_800B9D48(void) {
    func_800A52FC();
    func_800B8248();
    func_800AEDA0();
    if (BACKGROUND != 0)
        func_800BB360();
    func_800B55A4();
    func_800B1038();
    func_800BBF20();
    func_800B8F04(0);
    func_800BA0BC();
    func_800B8F04(4);
    func_800B8F04(1);
    if (BACKGROUND != 0)
        func_800BB464((void *)0x801F7A8Cu);
    func_800B8F04(5);
    uint32_t hook = FRAME_HOOK;
    if (hook != 0)
        ((void (*)(void))hook)();
    func_800B821C();
    func_800B4D9C();
    func_800AEC20();
}
