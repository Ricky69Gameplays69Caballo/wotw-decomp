typedef unsigned int u32;

extern "C" {
void func_800B4A48(u32);
void func_800AA6D8(u32, u32, u32);
void func_800BBD28(void);
}

extern "C" void func_800B4D64(void) {
    func_800B4A48(0);
    func_800AA6D8(1, 3, 1);
    func_800BBD28();
}
