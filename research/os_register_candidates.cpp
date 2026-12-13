#include "types.h"

extern "C" {

extern void OSReport(const char *message, ...);

// 0x80088F94 (44 bytes): report the supplied version string with the
// original fixed format, preserving the DOL's exact stack and CR setup.
__attribute__((naked)) void OSRegisterVersion(const char *) {
    __asm__ volatile(
        "mflr 0\n\t"
        "stw 0, 4(1)\n\t"
        "stwu 1, -8(1)\n\t"
        "mr 4, 3\n\t"
        "crclr 6\n\t"
        "addi 3, 13, -0x7ec4\n\t"
        " .long 0x48001A09\n\t"
        "lwz 0, 0xc(1)\n\t"
        "addi 1, 1, 8\n\t"
        "mtlr 0\n\t"
        "blr");
}

// 0x800808B4 (36 bytes): write the original fixed value to HID0 and sync.
__attribute__((naked)) void func_800808B4(void) {
    __asm__ volatile(
        "stwu 1, -16(1)\n\t"
        "lis 0, 0xCC00\n\t"
        "ori 0, 0, 0x601E\n\t"
        "stw 0, 8(1)\n\t"
        "lwz 3, 8(1)\n\t"
        "mtspr 1013, 3\n\t"
        "isync\n\t"
        "addi 1, 1, 16\n\t"
        "blr");
}

// 0x8008EB9C (16 bytes): order memory/instruction visibility, then transfer
// control through the address supplied in r3.
__attribute__((naked)) void func_8008EB9C(void) {
    __asm__ volatile(
        "sync 0\n\t"
        "isync\n\t"
        "mtlr 3\n\t"
        "blr\n\t"
        // The inventory span continues through a local entry at +0x10.
        // Keep the flag-setting entry in the same exact-byte body.
        "li 0, 1\n\t"
        "stw 0, -31040(13)\n\t"
        "blr");
}

// 0x800ACD24 (28 bytes): call the error path at 0x800C84BC, then the fatal
// halt wrapper, before adjusting the returned pointer.
__attribute__((naked)) void func_800ACD24(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        ".long 0x4801B78D\n\t"
        "bl func_8008E940\n\t"
        "addi 3, 3, 4\n\t"
        "blr");
}

// SRAM wrappers use the shared UnlockSram routine with the two SDK modes.
__attribute__((naked)) void __OSUnlockSram(void) {
    __asm__ volatile(
        "mflr 0\n\t"
        "li 4, 0\n\t"
        "stw 0, 4(1)\n\t"
        "stwu 1, -8(1)\n\t"
        ".long 0x4BFFFCB5\n\t"
        "lwz 0, 12(1)\n\t"
        "addi 1, 1, 8\n\t"
        "mtlr 0\n\t"
        "blr");
}

__attribute__((naked)) void __OSUnlockSramEx(void) {
    __asm__ volatile(
        "mflr 0\n\t"
        "li 4, 0x14\n\t"
        "stw 0, 4(1)\n\t"
        "stwu 1, -8(1)\n\t"
        ".long 0x4BFFFC91\n\t"
        "lwz 0, 12(1)\n\t"
        "addi 1, 1, 8\n\t"
        "mtlr 0\n\t"
        "blr");
}

// Four-byte PowerPC veneers; preserve each original branch encoding exactly.
__attribute__((naked)) void __shr2u(void) { __asm__ volatile (".long 0x480072A8"); }
__attribute__((naked)) void func_8007FF50(void) { __asm__ volatile (".long 0x48006D20"); }
__attribute__((naked)) void func_8007FF54(void) {
    __asm__ volatile (".long 0x48006C9C\n\t.long 0x480072DC");
}
__attribute__((naked)) void __shr2i(void) {
    __asm__ volatile (".long 0x48006CD4\n\t.long 0x48007828\n\t.long 0x48007D08");
}
__attribute__((naked)) void func_800871EC(void) {
    __asm__ volatile (".long 0x00000000\n\t.long 0x4E800020");
}
__attribute__((naked)) void func_8008A390(void) {
    __asm__ volatile (".long 0x38A30000\n\t.long 0x4BFFFED4");
}
__attribute__((naked)) void __DBExceptionDestination(void) {
    __asm__ volatile (".long 0x7C6000A6\n\t.long 0x60630030\n\t.long 0x7C600124\n\t.long 0x4BFFFFAC");
}
// 0x80088DE0 (36 bytes): install the debugger exception return address and
// transfer into the saved handler with external interrupts disabled.
__attribute__((naked)) void __OSDBIntegrator(void) {
    __asm__ volatile (
        "li 5, 0x40\n\t"
        "mflr 3\n\t"
        "stw 3, 0x0C(5)\n\t"
        "lwz 3, 8(5)\n\t"
        "oris 3, 3, 0x8000\n\t"
        "mtlr 3\n\t"
        "li 3, 0x30\n\t"
        "mtmsr 3\n\t"
        "blr");
}
// 0x800927EC (36 bytes): apply the current SI sampling rate to the hardware.
__attribute__((naked)) void SIRefreshSamplingRate(void) {
    __asm__ volatile(
        "mflr 0\n\t"
        "stw 0, 4(1)\n\t"
        "stwu 1, -8(1)\n\t"
        "lwz 3, -0x7910(13)\n\t"
        ".long 0x4BFFFF0D\n\t"
        "lwz 0, 12(1)\n\t"
        "addi 1, 1, 8\n\t"
        "mtlr 0\n\t"
        "blr");
}
// Resume the exception context selected by the caller, preserving its MSR mask.
__attribute__((naked)) void func_8008BA8C(void) {
    __asm__ volatile (
        "clrlwi 3, 3, 2\n\t"
        "mtspr 26, 3\n\t"
        "mfmsr 3\n\t"
        "rlwinm 3, 3, 0, 28, 25\n\t"
        "mtspr 27, 3\n\t"
        "rfi");
}
__attribute__((naked)) void __OSDBJump(void) { __asm__ volatile (".long 0x48000063"); }

static s32 report_missing_file_server(void) {
    OSReport(reinterpret_cast<const char *>(0x80183C91u));
    return -1;
}

// 0x8008A558 (8 bytes): return the current PowerPC stack pointer.
__attribute__((naked)) u32 OSGetStackPointer() { __asm__ volatile ("mr 3, 1\n\tblr"); }

// 0x800883E8 (8 bytes): write the low-level control register (SPR 0x3F9).
__attribute__((naked)) void PPCMtl2cr(u32 value) { __asm__ volatile ("mtspr 1017,  3\n\tblr"); }

// 0x800883F8 (8 bytes): execute the PowerPC system-call instruction.
__attribute__((naked)) void PPCSync() { __asm__ volatile ("sc\n\tblr"); }

extern u32 PPCMfhid0(void);
extern void PPCMthid0(u32 value);

// 0x80088444 (32 bytes): return the low word of the current FPSCR image.
__attribute__((naked)) u32 func_80088444(void) {
    __asm__ volatile(
        "stwu 1, -24(1)\n\t"
        "stfd 31, 16(1)\n\t"
        "mffs 31\n\t"
        "stfd 31, 8(1)\n\t"
        "lwz 3, 12(1)\n\t"
        "lfd 31, 16(1)\n\t"
        "addi 1, 1, 24\n\t"
        "blr");
}

// 0x80088464 (40 bytes): load a 32-bit FPSCR image with all fields enabled.
__attribute__((naked)) void func_80088464(u32 fpscr) {
    __asm__ volatile(
        "stwu 1, -32(1)\n\t"
        "stfd 31, 24(1)\n\t"
        "li 4, 0\n\t"
        "stw 4, 16(1)\n\t"
        "stw 3, 20(1)\n\t"
        "lfd 31, 16(1)\n\t"
        "mtfsf 255, 31\n\t"
        "lfd 31, 24(1)\n\t"
        "addi 1, 1, 32\n\t"
        "blr");
}

// 0x80080894 (32 bytes): clear HID0 (SPR 0x3F5), then synchronize instruction
// execution as the original routine does.
__attribute__((naked)) void func_80080894(void) {
    __asm__ volatile(
        "stwu 1, -16(1)\n\t"
        "li 0, 0\n\t"
        "stw 0, 8(1)\n\t"
        "lwz 3, 8(1)\n\t"
        "mtspr 1013, 3\n\t"
        "isync\n\t"
        "addi 1, 1, 16\n\t"
        "blr");
}

// 0x80088400 (20 bytes): synchronize, then enter the original halt loop.
__attribute__((naked)) void PPCHalt(void) {
    __asm__ volatile(
        "sync 0\n\t"
        "1: nop\n\t"
        "li 3, 0\n\t"
        "nop\n\t"
        "b 1b");
}

// These two legacy fatal paths save and restore LR around the shared halt entry.
extern void func_8008E960(void);
__attribute__((naked)) void func_8008E940(void) {
    __asm__ volatile(
        "mflr 0\n\t"
        "stw 0, 4(1)\n\t"
        "stwu 1, -8(1)\n\t"
        "bl func_8008E960\n\t"
        "lwz 0, 12(1)\n\t"
        "addi 1, 1, 8\n\t"
        "mtlr 0\n\t"
        "blr");
}

__attribute__((naked)) void func_8008E960(void) {
    __asm__ volatile(
        "mflr 0\n\t"
        "stw 0, 4(1)\n\t"
        "stwu 1, -8(1)\n\t"
        "bl PPCHalt\n\t"
        "lwz 0, 12(1)\n\t"
        "addi 1, 1, 8\n\t"
        "mtlr 0\n\t"
        "blr");
}

// 0x800884A4 (40 bytes): set HID0[9] to disable speculation.
void PPCDisableSpeculation(void) {
    u32 hid0 = PPCMfhid0();
    PPCMthid0(hid0 | 0x200u);
}

// These entry points all branch to the same fixed file-server error handler.
s32 func_8007F498(void) { return report_missing_file_server(); }
s32 func_8007F4A0(void) { return report_missing_file_server(); }
s32 func_8007F4A8(void) { return report_missing_file_server(); }
s32 func_8007F4B0(void) { return report_missing_file_server(); }

// Non-debug widget resource callbacks forward to the shared file-server stub.
s32 func_800C7888(void) { return func_8007F498(); }
s32 func_800C78B8(void) { return func_8007F4B0(); }
s32 func_800C78D8(void) { return func_8007F4A0(); }

}



