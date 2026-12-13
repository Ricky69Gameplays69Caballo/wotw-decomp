typedef unsigned int u32;
typedef unsigned short u16;

extern "C" void func_800CCF84(void *handle, const void *event);

static void notify(u32 handle, u32 event_word) {
    if (handle == 0) return;
    const u16 event[3] = {(u16)(event_word >> 24), 0, 0};
    func_800CCF84((void *)handle, event);
}

extern "C" __attribute__((section(".text.func_800C6CC0"))) void func_800C6CC0(const u32 *request, u32 first_event, u32 second_event) {
    if (request[0] == 0) return;
    const u32 object = request[0];
    const u32 first_index = *(const volatile u32 *)object;
    const u32 first_handle = *(const volatile u32 *)(0x80204E20 + first_index * 0x98);
    notify(first_handle, first_event);

    const u32 second_index = *(const volatile u32 *)(object + 4);
    const u32 second_handle = *(const volatile u32 *)(0x80204E20 + second_index * 0x98);
    notify(second_handle, second_event);
}
