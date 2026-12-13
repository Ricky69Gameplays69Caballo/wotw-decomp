typedef unsigned int u32;
typedef int s32;

extern "C" s32 func_800BBDEC(u32 mode, u32 mask);

extern "C" s32 func_800BBE8C(void) {
    return func_800BBDEC(1, 0xFFFF);
}

extern "C" s32 func_800BBEB8(void) {
    return func_800BBDEC(0, 0xFFFF);
}
