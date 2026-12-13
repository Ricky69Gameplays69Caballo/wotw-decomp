#include "types.h"

extern "C" {

void func_800CA040(s32 initialization_mode);
void func_800C82DC(void *context, void (*callback)(void));
void func_800C7CD0(void);
u32 func_800ACD24(const char *asset_name);

// Start the common frontend initializer in its default mode.
void func_800CA01C(void) {
    func_800CA040(0);
}

// 0x800C7ED0: initialize the widget helper with its fixed callback.
__attribute__((naked)) void func_800C7ED0(void *) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "lis 4, func_800C7CD0@ha\n\t"
        "addi 4, 4, func_800C7CD0@l\n\t"
        "bl func_800C82DC\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// Load the frontend asset named by the fixed localization-table entry.
u32 func_800AD234(void) {
    return func_800ACD24((const char *)0x800F7300);
}

}
