typedef unsigned int u32;
typedef unsigned short u16;

extern "C" void func_800CCF84(void *handle, const void *event);

extern "C" __attribute__((section(".text.func_800C6C5C"))) void func_800C6C5C(const u32 *request, u32 event_word) {
    const u32 object = request[0];
    if (object == 0) return;
    const u32 index = *(const volatile u32 *)object;
    volatile u32 *handle_slot = (volatile u32 *)(0x80204E20 + index * 0x98);
    const u32 handle = *handle_slot;
    if (handle == 0) return;
    const u16 event[3] = {(u16)(event_word >> 24), 0, 0};
    func_800CCF84((void *)handle, event);
}
