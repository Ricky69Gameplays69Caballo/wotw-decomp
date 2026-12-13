typedef unsigned int u32;
typedef unsigned char u8;
typedef signed short s16;
typedef signed int s32;

extern "C" void func_800C6FF0(void *memory);
extern "C" void func_800C6FC8(void *object);

// 0x8000A09C: call each live entry's cleanup method, clear the entry table,
// release the table, and optionally release the list object itself.
extern "C" void func_8000A09C(void *list, u32 flags) {
    u8 *bytes = (u8 *)list;
    *(volatile u32 *)(bytes + 8) = 0x80190860;
    u8 index = 0;
    while (index < bytes[1]) {
        volatile u32 *table = (volatile u32 *)*(volatile u32 *)(bytes + 4);
        u8 *entry = (u8 *)table[index];
        u32 table_offset = (u32)index * 4;
        if (entry != 0) {
            u8 *dispatch = (u8 *)*(volatile u32 *)(entry + 0x10);
            s16 this_offset = *(volatile s16 *)(dispatch + 8);
            void (*cleanup)(void *, u32) = *(void (**)(void *, u32))(dispatch + 0x0C);
            void *this_pointer = (void *)((u32)entry + (u32)(s32)this_offset);
            cleanup(this_pointer, 3);
        }
        table = (volatile u32 *)*(volatile u32 *)(bytes + 4);
        table[table_offset / 4] = 0;
        index = (u8)(index + 1);
    }

    void *table = (void *)*(volatile u32 *)(bytes + 4);
    if (table != 0)
        func_800C6FF0(table);
    if ((flags & 1) != 0)
        func_800C6FC8(list);
}
