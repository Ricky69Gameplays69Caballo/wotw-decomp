typedef unsigned int u32;
typedef unsigned char u8;
typedef signed short s16;
typedef signed int s32;

extern "C" void *func_800C6F80(u32 bytes);

typedef void *(*CreateCallback)(void *);
typedef void (*InitializeCallback)(void *);

// 0x8000A154: allocate the entry table, create each object through the list
// descriptor, store it, and invoke that object's initialization method.
extern "C" void func_8000A154(void *list) {
    u8 *bytes = (u8 *)list;
    bytes[0] = 0;
    u8 capacity = bytes[1];
    u32 *table = (u32 *)func_800C6F80((u32)capacity * 4);
    *(volatile u32 *)(bytes + 4) = (u32)table;

    u8 index = 0;
    while (index < bytes[1]) {
        u8 *descriptor = (u8 *)*(volatile u32 *)(bytes + 8);
        s16 list_offset = *(volatile s16 *)(descriptor + 8);
        CreateCallback create = *(CreateCallback *)(descriptor + 0x0C);
        void *list_this = (void *)((u32)list + (u32)(s32)list_offset);
        u8 *object = (u8 *)create(list_this);
        table[index] = (u32)object;

        u8 *object_descriptor = (u8 *)*(volatile u32 *)(object + 0x10);
        s16 object_offset = *(volatile s16 *)(object_descriptor + 0x10);
        InitializeCallback initialize = *(InitializeCallback *)(object_descriptor + 0x14);
        void *object_this = (void *)((u32)object + (u32)(s32)object_offset);
        initialize(object_this);
        index = (u8)(index + 1);
    }
}
