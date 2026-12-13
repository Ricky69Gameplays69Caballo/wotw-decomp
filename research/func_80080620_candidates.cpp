typedef unsigned int u32;

extern "C" {
void func_80080548(void);
void func_8008031C(void);
}

extern "C" u32 func_80080620(void) {
    u32 audioMode = *(volatile u32 *)0x80183CF0;
    if (audioMode == 0) {
        return 0;
    }

    if (audioMode == 5) {
        func_80080548();
    } else {
        func_8008031C();
    }
    return *(volatile u32 *)0x801ED398;
}
