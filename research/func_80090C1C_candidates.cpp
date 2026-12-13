typedef unsigned int u32;
extern "C" u32 OSGetConsoleType(void);

extern "C" __attribute__((section(".text.func_80090C1C")))
int func_80090C1C(void) {
    volatile u32 *channel = (volatile u32 *)0x80259A70u;
    volatile u32 *device = (volatile u32 *)0x80259A74u;
    volatile u32 *signature = (volatile u32 *)0x80259A78u;
    volatile u32 *signature_check = (volatile u32 *)0x80259A7Cu;
    if (*signature_check == 0xA5FF005Au)
        return 0;
    if ((OSGetConsoleType() & 0x10000000u) == 0) {
        *signature = 0;
        return 2;
    }
    *signature = 0xA5FF005Au;
    *channel = 0;
    *device = 1;
    return 0;
}
