typedef unsigned int u32;
typedef unsigned char u8;
typedef signed short s16;
typedef signed int s32;

extern "C" int func_80082908(const char *left, const char *right);

typedef u32 (*SearchCallback)(void *, u32);

static inline u32 search_and_dispatch(void *list, const char *name, u32 argument,
                                      u32 this_offset_field, u32 callback_field) {
    u8 *bytes = (u8 *)list;
    u8 index = 0;
    while (index < bytes[1]) {
        volatile u32 *table = (volatile u32 *)*(volatile u32 *)(bytes + 4);
        u8 *entry = (u8 *)table[index];
        const char *entry_name = (const char *)*(volatile u32 *)entry;
        if (func_80082908(entry_name, name) == 0) {
            if (*(volatile u32 *)(entry + 0x0C) == 0)
                return 0;
            u8 *dispatch = (u8 *)*(volatile u32 *)(entry + 0x10);
            s16 signed_offset = *(volatile s16 *)(dispatch + this_offset_field);
            SearchCallback callback = *(SearchCallback *)(dispatch + callback_field);
            void *this_pointer = (void *)((u32)entry + (u32)(s32)signed_offset);
            return callback(this_pointer, argument);
        }
        index = (u8)(index + 1);
    }
    return 0;
}

// 0x8000A28C: search by case-insensitive name and invoke descriptor method 1.
extern "C" u32 func_8000A28C(void *list, const char *name, u32 argument) {
    return search_and_dispatch(list, name, argument, 0x20, 0x24);
}

// 0x8000A338: search by case-insensitive name and invoke descriptor method 2.
extern "C" u32 func_8000A338(void *list, const char *name, u32 argument) {
    return search_and_dispatch(list, name, argument, 0x28, 0x2C);
}

// 0x8000A1FC: find the first case-insensitive name match and return its
// payload only when the entry's active field is set.
extern "C" u32 func_8000A1FC(void *list, const char *name) {
    u8 *bytes = (u8 *)list;
    u8 index = 0;
    while (index < bytes[1]) {
        volatile u32 *table = (volatile u32 *)*(volatile u32 *)(bytes + 4);
        u8 *entry = (u8 *)table[index];
        const char *entry_name = (const char *)*(volatile u32 *)entry;
        if (func_80082908(entry_name, name) == 0) {
            if (*(volatile u32 *)(entry + 0x0C) == 0)
                return 0;
            return *(volatile u32 *)(entry + 4);
        }
        index = (u8)(index + 1);
    }
    return 0;
}
