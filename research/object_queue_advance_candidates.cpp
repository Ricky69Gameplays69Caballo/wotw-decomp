typedef unsigned int u32;
typedef unsigned char u8;
typedef signed short s16;
typedef signed int s32;

static volatile u32 *const s_game_global = (volatile u32 *)0x801A5B44;

// 0x8000A3E4: dispatch the current queued object, then advance both the
// queue cursor and the live scene's processed-object counter.
extern "C" void func_8000A3E4(void *queue) {
    u8 *bytes = (u8 *)queue;
    u8 index = bytes[0];
    if (index >= bytes[1])
        return;

    void **entries = *(void ***)(bytes + 4);
    u8 *object = (u8 *)entries[index];
    u8 *dispatch = *(u8 **)(object + 0x10);
    s16 this_offset = *(volatile s16 *)(dispatch + 0x18);
    void (*callback)(void *, u32) = *(void (**)(void *, u32))(dispatch + 0x1C);
    void *callback_this = (void *)((u32)object + (u32)(s32)this_offset);
    callback(callback_this, *(volatile u32 *)object);

    u8 *game = (u8 *)(*s_game_global);
    u8 *state = (u8 *)*(volatile u32 *)(game + 0x518);
    state[0x433] = (u8)(state[0x433] + 1);
    bytes[0] = (u8)(index + 1);
}
