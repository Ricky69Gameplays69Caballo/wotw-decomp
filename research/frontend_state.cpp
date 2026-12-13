typedef unsigned char u8;
typedef unsigned int u32;

extern "C" int func_8001F840(void *frontend_state);
extern "C" void func_80010660(void *destination, const void *configuration);

// 0x8001FC18: select the ready/unready frontend prompt for the current player state.
extern "C" void func_8001FC18(void *frontend_state) {
    u8 *state = (u8 *)frontend_state;
    if (func_8001F840(frontend_state) == 0) {
        *(volatile u32 *)(state + 0x6164) = 1;
        func_80010660(state + 0x6110, (const void *)0x80173D74);
    } else {
        *(volatile u32 *)(state + 0x6164) = 0;
        func_80010660(state + 0x6110, (const void *)0x80173D94);
    }
}
