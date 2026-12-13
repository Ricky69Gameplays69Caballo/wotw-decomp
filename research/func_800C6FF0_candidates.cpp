typedef unsigned int u32;

extern "C" void func_800898C4(u32 mode, void *memory);
extern "C" void func_800897C8(u32 mode, void *context);
extern "C" void func_800C6EA4(void);

extern "C" __attribute__((section(".text.func_800C6FF0")))
void func_800C6FF0(void *memory) {
    func_800898C4(0, memory);
}

extern "C" __attribute__((section(".text.func_800C7018")))
void func_800C7018(void *context) {
    if (*(volatile u32 *)0x80189DE8 == 0) func_800C6EA4();
    func_800897C8(0, context);
}

extern "C" __attribute__((section(".text.func_800C7060")))
void func_800C7060(void *memory) {
    func_800898C4(0, memory);
}
