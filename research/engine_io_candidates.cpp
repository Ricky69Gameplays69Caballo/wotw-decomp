#include "types.h"

extern "C" void PSR_ReadBAD(void *bad, void (*read_callback)(void *, int));
extern "C" void PSR_ReadGDS(void *gds, void (*read_callback)(void *, int));
extern "C" void *memcpy(void *destination, const void *source, u32 byte_count);
extern "C" void *memset(void *destination, int value, u32 byte_count);
extern "C" void func_800B26C4(void *destination, void (*read_callback)(void *, int), int mode);
extern "C" void *APP_FastLoadFromCD__FPcb(const char *path, int use_temporary_heap);
extern "C" void APP_ResetTempMemHeap__Fv(void);
extern "C" int sceRead(int file_descriptor, void *destination, int byte_count);
extern "C" int sceLseek(int file_descriptor, int offset, int origin);
extern "C" int sceClose(int file_descriptor);
extern "C" int sceOpen(const char *path, int flags, ...);
extern "C" int func_8000A338(void *file_cache, const char *path, void *destination);
extern "C" void *func_8000A28C(void *file_cache, const char *path, int use_temporary_heap);
extern "C" void *APP_TempMalloc__FUiUi(u32 size, u32 alignment);
extern "C" void *APP_Malloc__FUiUiUi(u32 size, u32 alignment, u32 unused);
extern "C" void PSR_SetProjectionMatrices(int viewport, int widescreen,
                                               f32 value_1, f32 value_2, f32 value_3);
extern "C" void func_8000C1DC(const char *input, char *output);
extern "C" int func_8000C574(const char *path, void *destination);
extern "C" void func_800C01AC(void *vector);
extern "C" void func_800C01D0(void *vector);
extern "C" void func_800B849C(void);
extern "C" void func_800B8304(void);
extern "C" void VIWaitForRetrace(void);
extern "C" void GXDrawDone(void);
extern "C" void *func_800897C8(void *heap, u32 size);
extern "C" void *func_800AEE90(void *, void *, u32, void *, void *);
extern "C" void func_800AFD5C(void *, void *, u32, u32, u32, u32, u32);

extern "C" {

// 0x800B849C (60 bytes): wait for five retraces while draining GX after each
// frame boundary. VI and GX remain platform services; this recovers the game
// routine's fixed ordering and iteration count.
void func_800B849C(void) {
    for (s32 retrace = 0; retrace < 5; ++retrace) {
        VIWaitForRetrace();
        GXDrawDone();
        VIWaitForRetrace();
    }
}

// Probe a cached 16-bit tag relative to the resource cursor. A non-sentinel
// tag records the owning object and increments the global miss counter.
u32 func_8000A00C(void *owner, u32 offset) {
    u8 *cursor = reinterpret_cast<u8 *>(
        *reinterpret_cast<volatile u32 *>(static_cast<u8 *>(owner) + 8));
    volatile u16 *tag = reinterpret_cast<volatile u16 *>(cursor + offset - 2);
    if (*tag == 0xDEAD) {
        return 1;
    }
    *reinterpret_cast<volatile u32 *>(0x800FC2A8u) =
        reinterpret_cast<u32>(owner);
    volatile u32 *miss_count = reinterpret_cast<volatile u32 *>(0x800FC2ACu);
    *miss_count = *miss_count + 1;
    return 0;
}

// Return whether any active entry in this compact pointer list has its
// presence field (offset 0x0c) set.
u32 func_8000A488(void *list) {
    u8 count = *reinterpret_cast<volatile u8 *>(static_cast<u8 *>(list) + 1);
    u32 *entries = *reinterpret_cast<u32 **>(static_cast<u8 *>(list) + 4);
    for (u32 index = 0; index < count; ++index) {
        u32 entry = *reinterpret_cast<volatile u32 *>(entries + index);
        if (*reinterpret_cast<volatile u32 *>(entry + 0x0c) != 0) {
            return 1;
        }
    }
    return 0;
}

// Load the technical-data resource in permanent-heap mode and publish its
// returned buffer for the startup parser.
__attribute__((naked)) void APP_LoadTechnicalData__FPc(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "li 4, 0\n\t"
        ".long 0x4BFFC6F5\n\t"
        "lis 9, 0x801A\n\t"
        "stw 3, 0x5B20(9)\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// Select one 0x19-byte technical-data record, load it, and parse the result.
__attribute__((naked)) void APP_LoadAndParseTechnicalData__FUc(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "mulli 0, 3, 0x19\n\t"
        "lis 3, 0x8011\n\t"
        "addi 3, 3, -0x3010\n\t"
        "add 3, 0, 3\n\t"
        ".long 0x4BFFFCAD\n\t"
        ".long 0x4BFFFEB1\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// 0x80082D10 (40 bytes): route the caller's first argument and the shared
// per-game context at +0x5c through the common helper.
__attribute__((naked)) void func_80082D10(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "lwz 5, -0x7ed4(13)\n\t"
        "addi 5, 5, 0x5c\n\t"
        "bl func_80082D38\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// Stateful tokenizer used by the string parser. Leading separators are
// skipped, each returned token is terminated in place, and *save_position
// advances past the separator or becomes null at end of input.
char *func_80082D38(char *input, const char *separators, char **save_position) {
    if (input == 0) {
        input = *save_position;
        if (input == 0) {
            return 0;
        }
    }

    for (;;) {
        const s8 current = static_cast<s8>(*input);
        if (current == 0) {
            *save_position = 0;
            return 0;
        }
        bool is_separator = false;
        for (const char *separator = separators; *separator != 0; ++separator) {
            if (static_cast<s8>(*separator) == current) {
                is_separator = true;
                break;
            }
        }
        if (!is_separator) {
            break;
        }
        ++input;
    }

    char *token = input;
    while (*input != 0) {
        const s8 current = static_cast<s8>(*input);
        bool is_separator = false;
        for (const char *separator = separators; *separator != 0; ++separator) {
            if (static_cast<s8>(*separator) == current) {
                is_separator = true;
                break;
            }
        }
        if (is_separator) {
            *input = 0;
            *save_position = input + 1;
            return token;
        }
        ++input;
    }

    *save_position = 0;
    return token;
}

// 0x800B08EC (40 bytes): calculate the character's joints for its current
// frame, selecting the frame count from the character resource header.
__attribute__((naked)) void CHR_CalculateCharacterJoints(
        void *, void *, u32, u32) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "lhz 8, 0x30(4)\n\t"
        "li 7, 0\n\t"
        "bl func_800AFD5C\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// 0x800AF188 (36 bytes): load the main character resource with no callback.
__attribute__((naked)) void *CHR_Main_LoadCharacterWithFunction(
        void *, void *, u32, void *, void *) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "li 5, 0\n\t"
        "bl func_800AEE90\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// 0x800B61C4 (44 bytes): allocate from the currently selected game heap.
__attribute__((naked)) void *func_800B61C4(u32) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "lis 9, __OSCurrHeap@ha\n\t"
        "mr 4, 3\n\t"
        "lwz 3, __OSCurrHeap@l(9)\n\t"
        "bl func_800897C8\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// 0x800AE230 (32 bytes): forward the BAD reader's three ABI arguments to the
// shared parser implementation. Keeping the small frame is required by the
// original call sequence, which returns through the saved link register.
__attribute__((naked)) void func_800AE230(void *, void (*)(void *, int), void *) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "bl func_800AE274\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// 0x8000C0D0 (68 bytes): copy from the current memory-backed resource and
// advance its cursor by the requested byte count.
void APP_GetBytesFromMemory__FPvi(void *destination, int byte_count) {
    void *volatile *cursor = reinterpret_cast<void *volatile *>(0x80194BA8u);
    memcpy(destination, *cursor, static_cast<u32>(byte_count));
    *cursor = static_cast<u8 *>(*cursor) + byte_count;
}

// 0x8000C14C (88 bytes): clear the 0x30-byte GDS structure, install its
// memory cursor, then read one entry through the shared byte callback.
void func_8000C14C(void *gds, void *memory) {
    if (memory != 0) {
        memset(gds, 0, 0x30);
        *reinterpret_cast<void *volatile *>(0x80194BA8u) = memory;
        func_800B26C4(gds, APP_GetBytesFromMemory__FPvi, 1);
    }
}

// 0x8000C1A4 (56 bytes): read a BAD resource through the in-memory callback.
void APP_LoadBADFromMemory__FP7PSR_BADPv(void *bad, void *memory) {
    if (memory != 0) {
        *reinterpret_cast<void *volatile *>(0x80194BA8u) = memory;
        PSR_ReadBAD(bad, APP_GetBytesFromMemory__FPvi);
    }
}

// 0x8000C114 (56 bytes): read a GDS resource through the same memory callback.
void APP_LoadGDSFromMemory__FP7PSR_GDSPv(void *gds, void *memory) {
    if (memory != 0) {
        *reinterpret_cast<void *volatile *>(0x80194BA8u) = memory;
        PSR_ReadGDS(gds, APP_GetBytesFromMemory__FPvi);
    }
}

// 0x8000C314 (88 bytes): load BAD bytes from disc, parse them, and release
// the temporary file buffer.
int APP_LoadBAD__FP7PSR_BADPc(void *bad, const char *path) {
    memset(bad, 0, 0x14);
    void *memory = APP_FastLoadFromCD__FPcb(path, 1);
    APP_LoadBADFromMemory__FP7PSR_BADPv(bad, memory);
    APP_ResetTempMemHeap__Fv();
    return 1;
}

// 0x8000C440 (88 bytes): load GDS bytes from disc, parse them, and release
// the temporary file buffer.
int APP_LoadGDS__FP7PSR_GDSPc(void *gds, const char *path) {
    memset(gds, 0, 0x30);
    void *memory = APP_FastLoadFromCD__FPcb(path, 1);
    APP_LoadGDSFromMemory__FP7PSR_GDSPv(gds, memory);
    APP_ResetTempMemHeap__Fv();
    return 1;
}

// 0x8000C648 (60 bytes): report whether sceRead returned the requested size.
int func_8000C648(int file_descriptor, void *destination, int unused, int byte_count) {
    (void)unused;
    return sceRead(file_descriptor, destination, byte_count) == byte_count;
}

// 0x8000C534 (64 bytes): convert a source asset path, then load it into the
// caller's destination buffer through the shared file-loading routine.
int func_8000C534(const char *input_path, void *destination) {
    char converted_path[0x100];
    func_8000C1DC(input_path, converted_path);
    return func_8000C574(converted_path, destination);
}

// 0x8000C574 (172 bytes): use the game's path cache if possible, otherwise
// read the complete file into the caller's buffer and return the byte count.
int func_8000C574(const char *path, void *destination) {
    void *game_global = *reinterpret_cast<void *volatile *>(0x801A5B44u);
    void *file_cache = *reinterpret_cast<void **>(static_cast<u8 *>(game_global) + 0x2D898);
    int bytes_read = func_8000A338(file_cache, path, destination);
    if (bytes_read != 0) {
        return bytes_read;
    }

    int file_descriptor = sceOpen(path, 1);
    if (file_descriptor < 0) {
        return 0;
    }

    int file_size = sceLseek(file_descriptor, 0, 2);
    sceLseek(file_descriptor, 0, 0);
    bytes_read = sceRead(file_descriptor, destination, file_size);
    sceClose(file_descriptor);
    return bytes_read;
}

// 0x8000C498 (156 bytes): convert an asset path and query the resource
// manager first; if it has no cached size, fall back to the disc file length.
int func_8000C498(const char *input_path) {
    char converted_path[0x100];
    func_8000C1DC(input_path, converted_path);

    void *game_global = *reinterpret_cast<void *volatile *>(0x801A5B44u);
    u8 *resource_manager = static_cast<u8 *>(game_global) + 0x2D898;
    resource_manager = *reinterpret_cast<u8 **>(resource_manager);
    u8 *dispatch_table = *reinterpret_cast<u8 **>(resource_manager + 8);
    s16 this_adjustment = *reinterpret_cast<s16 *>(dispatch_table + 0x20);
    typedef int (*LookupSize)(void *, const char *);
    LookupSize lookup_size = *reinterpret_cast<LookupSize *>(dispatch_table + 0x24);
    int file_size = lookup_size(resource_manager + this_adjustment, converted_path);
    if (file_size != 0) {
        return file_size;
    }

    int file_descriptor = sceOpen(converted_path, 1);
    if (file_descriptor < 0) {
        return 0;
    }
    file_size = sceLseek(file_descriptor, 0, 2);
    sceClose(file_descriptor);
    return file_size;
}

// 0x8000C36C (212 bytes): return a cached resource when available; otherwise
// convert the path, allocate a full-file buffer, read it, close the file, and
// return the buffer.
void *APP_FastLoadFromCD__FPcb(const char *input_path, int use_temporary_heap) {
    char converted_path[0x100];
    func_8000C1DC(input_path, converted_path);

    void *game_global = *reinterpret_cast<void *volatile *>(0x801A5B44u);
    void *file_cache = *reinterpret_cast<void **>(static_cast<u8 *>(game_global) + 0x2D898);
    void *cached_data = func_8000A28C(file_cache, converted_path, use_temporary_heap);
    if (cached_data != 0) {
        return cached_data;
    }

    int file_descriptor = sceOpen(converted_path, 1);
    if (file_descriptor < 0) {
        return 0;
    }

    int file_size = sceLseek(file_descriptor, 0, 2);
    void *file_data = use_temporary_heap
        ? APP_TempMalloc__FUiUi(static_cast<u32>(file_size), 0x40)
        : APP_Malloc__FUiUiUi(static_cast<u32>(file_size), 0x40, 2);
    sceLseek(file_descriptor, 0, 0);
    sceRead(file_descriptor, file_data, file_size);
    sceClose(file_descriptor);
    return file_data;
}

// 0x8000C6A4 (64 bytes): set viewport zero's projection using constants from
// the original DOL's sdata: 1.0, 65536.0, and 900.0.
void APP_WidescreenMode__Fb(int enabled) {
    PSR_SetProjectionMatrices(0, enabled, 1.0f, 65536.0f, 900.0f);
}

// 0x800BF19C (32 bytes): delegate the vector operation to its shared body.
void func_800BF19C(void *vector) {
    func_800C01AC(vector);
}

// 0x800BF1BC (32 bytes): delegate the second vector operation to its body.
void func_800BF1BC(void *vector) {
    func_800C01D0(vector);
}

// 0x800B84D8 (32 bytes): prepare PSR rendering state before memory is freed.
void PSR_BeforeMemoryFree(void) {
    func_800B849C();
}

// 0x800B84F8 (32 bytes): restore PSR rendering state after memory is freed.
void PSR_AfterMemoryFree(void) {
    func_800B8304();
}

// 0x800C7180: run the shared cache operation with selector one.
__attribute__((naked)) void func_800C7180(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "li 4, 0\n\t"
        "li 3, 1\n\t"
        "ori 4, 4, 0xffff\n\t"
        "bl func_800C7110\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

// 0x800C71AC: corresponding shared cache operation with selector zero.
__attribute__((naked)) void func_800C71AC(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "li 4, 0\n\t"
        "li 3, 0\n\t"
        "ori 4, 4, 0xffff\n\t"
        "bl func_800C7110\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}


}
