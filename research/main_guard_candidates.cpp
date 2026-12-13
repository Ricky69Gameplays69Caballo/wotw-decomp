typedef unsigned int u32;

extern "C" void func_80086B28(void);

extern "C" __attribute__((section(".text.__main")))
void __main(void) {
    volatile u32 *initialized = (volatile u32 *)0x801ED5C4;
    if (*initialized == 0) {
        *initialized = 1;
        func_80086B28();
    }
}
