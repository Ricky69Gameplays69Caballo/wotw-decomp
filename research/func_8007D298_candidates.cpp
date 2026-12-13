typedef unsigned int u32;
typedef signed int s32;

extern "C" {
void func_8008A9B4(const char *, s32);
void func_80080824(void);
void func_80080D8C(void);
}

extern "C" void func_8007D298(u32 arg0, u32 arg1) {
    volatile u32 *audioState = (volatile u32 *)0x801E4B20;
    typedef u32 (*InitCallback)(u32, u32, u32);

    audioState[0x6BC / 4] = 0;
    s32 callbackResult = ((InitCallback)audioState[0x698 / 4])(arg0, arg1, 0);
    func_8008A9B4((const char *)0x80183B18, callbackResult);

    if (audioState[0x6CC / 4] == 4) {
        func_80080824();
        func_80080D8C();
    }
}

