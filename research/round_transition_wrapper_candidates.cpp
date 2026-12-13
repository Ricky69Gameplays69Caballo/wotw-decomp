typedef unsigned int u32;
typedef unsigned char u8;

extern "C" void func_800143B4(void);
extern "C" void func_80027F58(void *self);

// 0x80027F18: refresh the round transition and update its presentation only
// when the transition object has an active presentation resource.
extern "C" void func_80027F18(void *self) {
    func_800143B4();
    if (*(volatile u32 *)((u8 *)self + 0x20) != 0)
        func_80027F58(self);
}
