#include "types.h"

extern "C" void func_800BAAF8(void);
extern "C" void func_800AEC20(void);
extern "C" void func_800B9BD0(void);
extern "C" void PSR_VSync(void);
extern "C" void PSR_FlipBuffers(void);
extern "C" void func_800B9D48(void);
extern "C" void func_800B5AF4(void);
extern "C" void func_800BB914(void);
extern "C" void VISetBlack(void);
extern "C" void VIFlush(void);

// Consume a pending black-frame request. The VI calls are external hardware
// services; the state transition itself is ordinary game-side logic.
extern "C" s32 func_800B9B84(void) {
    volatile u32 *pendingBlackFrame = (volatile u32 *)0x801887B4;
    if (*pendingBlackFrame == 0) {
        return 0;
    }
    VISetBlack();
    *pendingBlackFrame = 0;
    VIFlush();
    return 1;
}

// Save a provided 0x1c-byte viewport descriptor, then install the requested
// viewport and begin its render list. Literal relative calls preserve the
// original linked body while the callees are recovered separately.
extern "C" __attribute__((naked)) void PSR_StartViewport(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "or. 3, 3, 3\n\t"
        "beq 1f\n\t"
        "lwz 7, 0(3)\n\t"
        "lis 11, 0x801F\n\t"
        "lwz 0, 8(3)\n\t"
        "addi 9, 11, 0x7A70\n\t"
        "lwz 10, 12(3)\n\t"
        "lwz 8, 4(3)\n\t"
        "stw 7, 0x7A70(11)\n\t"
        "stw 8, 4(9)\n\t"
        "stw 0, 8(9)\n\t"
        "stw 10, 12(9)\n\t"
        "lwz 0, 24(3)\n\t"
        "lwz 11, 16(3)\n\t"
        "lwz 10, 20(3)\n\t"
        "stw 0, 24(9)\n\t"
        "stw 11, 16(9)\n\t"
        "stw 10, 20(9)\n\t"
        "1:\n\t"
        "mr 3, 4\n\t"
        "mr 4, 5\n\t"
        ".long 0x48000019\n\t"
        ".long 0x480033ED\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// Frame synchronization: run the renderer and VI hooks, rotate the framebuffer
// selection, flush it when needed, and optionally wait for retrace.
extern "C" __attribute__((naked)) void PSR_VSync(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        ".long 0x48001CE9\n\t"
        ".long 0x4BFD43A9\n\t"
        ".long 0x3D208019\n\t"
        ".long 0x3D608019\n\t"
        ".long 0x816B8764\n\t"
        ".long 0x39498770\n\t"
        ".long 0x80098770\n\t"
        ".long 0x7C005800\n\t"
        ".long 0x4182000C\n\t"
        ".long 0x7D605B78\n\t"
        ".long 0x4800000C\n\t"
        ".long 0x3D208019\n\t"
        ".long 0x80098768\n\t"
        ".long 0x900A0000\n\t"
        ".long 0x3D208019\n\t"
        ".long 0x80698770\n\t"
        ".long 0x4BFDEBD9\n\t"
        ".long 0x4BFFFEA1\n\t"
        ".long 0x2C030000\n\t"
        ".long 0x40820008\n\t"
        ".long 0x4BFDEA99\n\t"
        ".long 0x3D208019\n\t"
        ".long 0x8009880C\n\t"
        ".long 0x2C000000\n\t"
        ".long 0x41820008\n\t"
        ".long 0x4BFDDD95\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// Clear the six render-list counters and the shared object count, then begin
// the renderer's per-frame list setup.
extern "C" __attribute__((naked)) void PSR_BeginRenderList(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "li 11, 6\n\t"
        "lis 9, 0x8019\n\t"
        "mtctr 11\n\t"
        "li 0, 0\n\t"
        "addi 9, 9, -0x77F0\n\t"
        "1:\n\t"
        "stw 0, 0(9)\n\t"
        "addi 9, 9, 4\n\t"
        "bdnz 1b\n\t"
        "li 0, 0\n\t"
        ".long 0x3D208019\n\t"
        ".long 0x900986BC\n\t"
        "bl func_800B5AF4\n\t"
        "bl func_800B10A4\n\t"
        "bl func_800BB914\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// Renderer initialization reset: clear its shared state and invoke both
// renderer setup stages before returning.
extern "C" __attribute__((naked)) void func_800AEC20(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "lis 9, 0x8019\n\t"
        "li 0, 0\n\t"
        "stw 0, -0x79d0(9)\n\t"
        ".long 0x480036D9\n\t"
        ".long 0x480039A9\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// Renderer frame boundary: flush pending commands, synchronize and swap, then
// run the post-swap renderer work.
extern "C" __attribute__((naked)) void func_800B9D1C(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "bl func_800B9BD0\n\t"
        "bl PSR_VSync\n\t"
        "bl PSR_FlipBuffers\n\t"
        "bl func_800B9D48\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// Preserve the incoming ABI state while delegating to the shared scene helper.
extern "C" __attribute__((naked)) void func_800BAE58(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "bl func_800BAAF8\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// Forward through the renderer's cache-flush helper, then clear its one-shot
// callback flag. Keep the original argument registers untouched for the call.
extern "C" __attribute__((naked)) void func_800B10A4(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "bl func_800AEC20\n\t"
        "lis 9, 0x8019\n\t"
        "li 0, 0\n\t"
        "stw 0, -0x79c8(9)\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}
