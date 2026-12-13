#include <stdint.h>

extern "C" int sprintf(char *destination, const char *format, ...);
extern "C" char *strcpy(char *destination, const char *source);
extern "C" void func_800BF4C4(const char *message, ...);
extern "C" void *func_800BF25C(void);
extern "C" int32_t func_800BF39C(int32_t mode);
extern "C" void func_800BD340(void);
extern "C" void func_800BF2B8(void);
extern "C" void func_800BF340(void);
extern "C" void event_bank_load_worker(void);
extern "C" char *strcat(char *destination, const char *source);
extern "C" uint32_t strlen(const char *text);
extern "C" uint32_t func_800C23C8(void *data, const char *path,
                                   uint32_t close_callback,
                                   uint32_t final_callback,
                                   uint32_t read_callback);
extern "C" uint32_t func_800C2594(void *data, const char *path);
extern "C" void func_800C2694(uint32_t request);
extern "C" void *memset(void *destination, int value, uint32_t size);
extern "C" void func_800BE270(void *item, uint32_t mode);
extern "C" void func_800BF4C0(const char *message, ...);
extern "C" void func_800BF4F8(void);
extern "C" uint32_t func_800BFEB8(void);
extern "C" void *func_800BD694(void *manager, uint32_t index,
                                 uint32_t type, uint32_t actor,
                                 uint32_t flags);
extern "C" int32_t func_800BE468(int32_t query);

using SizeCallback = int32_t (*)(const char *path);
using AllocCallback = void *(*)(uint32_t heap, uint32_t size,
                                uint32_t alignment);
using FallbackAllocCallback = void *(*)(uint32_t heap, uint32_t size,
                                        uint32_t alignment);

static volatile uint32_t *const g_event_registry =
    reinterpret_cast<volatile uint32_t *>(0x801FC3A0u);
static volatile uint32_t *const g_fallback_size =
    reinterpret_cast<volatile uint32_t *>(0x80249F34u);
static volatile uint32_t *const g_fallback_allocator_argument =
    reinterpret_cast<volatile uint32_t *>(0x802497FCu);
static volatile uint32_t *const g_event_context =
    reinterpret_cast<volatile uint32_t *>(0x80254840u);

extern "C" void *func_800BCFBC(const char *header_path,
                                const char *binary_path,
                                uint32_t load_callback,
                                uint32_t close_callback,
                                uint32_t final_callback,
                                uint32_t read_callback,
                                SizeCallback size_callback,
                                AllocCallback alloc_callback) {
    char message[0x80];
    const int32_t file_size = size_callback(header_path);
    sprintf(message, "File size = %d\n", file_size);
    func_800BF4C4(message);

    if (file_size == 0 || file_size == -1) {
        sprintf(message, "Could not open file: %s", header_path);
        func_800BF4C4(message);
        return nullptr;
    }

    uint8_t *context = static_cast<uint8_t *>(func_800BF25C());
    if (alloc_callback == nullptr && *g_fallback_size == 0) {
        func_800BF4C4(reinterpret_cast<const char *>(0x800F871Cu));
        return nullptr;
    }

    uint32_t slot = 0;
    for (; slot <= 0xFFu; ++slot) {
        if (g_event_registry[slot * 2] == 0)
            break;
    }
    volatile uint32_t *slot_entry = g_event_registry + slot * 2;

    void *file_buffer;
    const uint32_t fallback_allocator = *g_fallback_size;
    if (fallback_allocator == 0) {
        file_buffer = alloc_callback(0x40u, static_cast<uint32_t>(file_size),
                                     0x800825F8u);
        *reinterpret_cast<volatile uint32_t *>(context + 0x318) =
            reinterpret_cast<uint32_t>(alloc_callback);
        *reinterpret_cast<volatile uint32_t *>(context + 0x31C) = 0;
        slot_entry[1] = 0;
    } else {
        file_buffer = reinterpret_cast<FallbackAllocCallback>(fallback_allocator)(
            0x40u, static_cast<uint32_t>(file_size),
            *g_fallback_allocator_argument);
        *reinterpret_cast<volatile uint32_t *>(context + 0x31C) =
            fallback_allocator;
        *reinterpret_cast<volatile uint32_t *>(context + 0x318) = 0;
        slot_entry[1] = *g_fallback_allocator_argument;
        *g_fallback_size = 0;
    }

    if (file_buffer == nullptr) {
        sprintf(message,
                "HLA: Couldn't allocate %d bytes to hold .ebf file\n",
                file_size);
        return nullptr;
    }

    *reinterpret_cast<volatile uint32_t *>(
        static_cast<uintptr_t>(reinterpret_cast<uint32_t>(file_buffer)) +
        0x14u) = 1;
    slot_entry[0] = reinterpret_cast<uint32_t>(file_buffer);

    *reinterpret_cast<volatile uint32_t *>(context + 0x300) = 0;
    *reinterpret_cast<volatile uint32_t *>(context + 0x304) = 1;
    *reinterpret_cast<volatile uint32_t *>(context + 0x308) = 0;
    *reinterpret_cast<volatile uint32_t *>(context + 0x30C) = load_callback;
    *reinterpret_cast<volatile uint32_t *>(context + 0x310) = 0;
    *reinterpret_cast<volatile uint32_t *>(context + 0x314) =
        reinterpret_cast<uint32_t>(size_callback);
    *reinterpret_cast<volatile uint32_t *>(context + 0x320) =
        reinterpret_cast<uint32_t>(file_buffer);
    strcpy(reinterpret_cast<char *>(context), header_path);
    strcpy(reinterpret_cast<char *>(context + 0x100), binary_path);
    *reinterpret_cast<volatile uint32_t *>(context + 0x334) = 0;
    *reinterpret_cast<volatile uint32_t *>(context + 0x328) = close_callback;
    *reinterpret_cast<volatile uint32_t *>(context + 0x32C) = final_callback;
    *reinterpret_cast<volatile uint32_t *>(context + 0x330) = read_callback;

    if (func_800BF39C(0) != 0)
        func_800BD340();
    return file_buffer;
}

extern "C" void func_800BD340(void) {
    uint8_t *context = reinterpret_cast<uint8_t *>(
        const_cast<uint32_t *>(g_event_context));
    func_800BF2B8();
    if (*reinterpret_cast<volatile uint32_t *>(context + 0x300) != 0) {
        using PollCallback = void (*)(void *, void *, const char *);
        const uint32_t callback =
            *reinterpret_cast<volatile uint32_t *>(context + 0x310);
        PollCallback poll = reinterpret_cast<PollCallback>(callback);
        poll(context,
             reinterpret_cast<void *>(static_cast<uintptr_t>(
                 *reinterpret_cast<volatile uint32_t *>(context + 0x320))),
             reinterpret_cast<const char *>(0x800BD1E0u));
        return;
    }

    using LoadCallback = int32_t (*)(void *, void *);
    const uint32_t callback =
        *reinterpret_cast<volatile uint32_t *>(context + 0x30C);
    LoadCallback load = reinterpret_cast<LoadCallback>(callback);
    const int32_t complete = load(
        context, reinterpret_cast<void *>(static_cast<uintptr_t>(
                     *reinterpret_cast<volatile uint32_t *>(context + 0x320))));
    if (complete == 0) {
        func_800BF340();
        return;
    }
    event_bank_load_worker();
}

extern "C" void func_800BD1E0(void) {
    uint8_t *context = reinterpret_cast<uint8_t *>(
        const_cast<uint32_t *>(g_event_context));
    uint8_t *manager = reinterpret_cast<uint8_t *>(static_cast<uintptr_t>(
        *reinterpret_cast<volatile uint32_t *>(context + 0x320)));
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(manager + 0x1C);
    uint8_t *data_base = manager +
        *reinterpret_cast<volatile uint32_t *>(manager + 0x10);
    *reinterpret_cast<volatile uint32_t *>(manager + 0x20) =
        reinterpret_cast<uint32_t>(data_base);

    uint32_t accumulated = 0;
    for (uint32_t item = 0; item < count; ++item) {
        uint8_t *record = data_base + item * 0x9Cu;
        for (uint32_t entry = 0; entry < 10; ++entry) {
            uint8_t *subrecord = record + entry * 0x0Cu;
            uint32_t relative =
                *reinterpret_cast<volatile uint32_t *>(subrecord);
            if (relative != 0) {
                const uint16_t elements =
                    *reinterpret_cast<volatile uint16_t *>(subrecord + 8);
                relative += reinterpret_cast<uint32_t>(manager);
                *reinterpret_cast<volatile uint32_t *>(subrecord) = relative;
                accumulated += static_cast<uint32_t>(elements) << 3;
            }
        }
        const uint32_t relative_payload =
            *reinterpret_cast<volatile uint32_t *>(record + 0x78);
        *reinterpret_cast<volatile uint32_t *>(record + 0x80) =
            reinterpret_cast<uint32_t>(manager);
        *reinterpret_cast<volatile uint32_t *>(record + 0x7C) =
            relative_payload + reinterpret_cast<uint32_t>(manager);
    }

    uint8_t *last = data_base + (count - 1u) * 0x9Cu;
    const uint8_t type = *reinterpret_cast<volatile uint8_t *>(last + 0x97);
    uint8_t *payload = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(last + 0x7C));
    accumulated += reinterpret_cast<uint32_t>(payload + type * 0x24u);

    char path[0x110];
    strcpy(path, reinterpret_cast<const char *>(0x80254940u));
    const uint32_t path_length = strlen(path);
    path[path_length - 3u] = '\0';
    uint8_t *dispatch_context = reinterpret_cast<uint8_t *>(0x80254840u);
    uint32_t result;
    if (*reinterpret_cast<volatile uint32_t *>(dispatch_context + 0x300) != 0) {
        result = func_800C2594(reinterpret_cast<void *>(accumulated), path);
    } else {
        result = func_800C23C8(
            reinterpret_cast<void *>(accumulated), path,
            *reinterpret_cast<volatile uint32_t *>(dispatch_context + 0x328),
            *reinterpret_cast<volatile uint32_t *>(dispatch_context + 0x32C),
            *reinterpret_cast<volatile uint32_t *>(dispatch_context + 0x330));
    }
    *reinterpret_cast<volatile uint32_t *>(manager + 0x18) = result;
    *reinterpret_cast<volatile uint32_t *>(context + 0x308) = 1;
    if (result == 0)
        func_800BF4C4(reinterpret_cast<const char *>(0x800F8774u));
}

extern "C" void func_800BD3C0(void *context, uint32_t cleanup_callback) {
    volatile uint32_t *request =
        reinterpret_cast<volatile uint32_t *>(
            static_cast<uintptr_t>(reinterpret_cast<uint32_t>(context)) + 0x18u);
    if (*request != 0)
        func_800C2694(*request);

    volatile uint32_t *registry =
        reinterpret_cast<volatile uint32_t *>(0x801FC3A0u);
    for (uint32_t slot = 0; slot < 0x100u; ++slot) {
        if (registry[slot * 2u] == reinterpret_cast<uint32_t>(context)) {
            registry[slot * 2u] = 0;
            registry[slot * 2u + 1u] = 0;
            break;
        }
    }

    using CleanupCallback = void (*)(void *);
    reinterpret_cast<CleanupCallback>(cleanup_callback)(context);
}

extern "C" void func_800BD464(void) {
    *reinterpret_cast<volatile uint32_t *>(0x80249F3Cu) = 0;
    memset(reinterpret_cast<void *>(0x802033A0u), 0, 0x1000u);
    *reinterpret_cast<volatile uint32_t *>(0x80249D6Cu) = 0;
    *reinterpret_cast<volatile uint32_t *>(0x80249D68u) = 0;
    volatile uint32_t *const defaults =
        reinterpret_cast<volatile uint32_t *>(0x802043A0u);
    for (uint32_t i = 0; i < 4; ++i)
        defaults[i] = 0xFFFFFFFFu;
    memset(reinterpret_cast<void *>(0x801FCCA0u), 0, 0x6700u);
}

extern "C" void *func_800BD4F0(void *manager_pointer, uint32_t index,
                                uint32_t type, uint32_t actor,
                                uint32_t flags) {
    uint8_t *manager = static_cast<uint8_t *>(manager_pointer);
    if (type == 0) {
        uint8_t *record = reinterpret_cast<uint8_t *>(
            static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(manager + 0x20)) +
            index * 0x9Cu);
        type = *reinterpret_cast<volatile uint32_t *>(record + 0x88);
        if (type == 0)
            type = 0xFFFFFFFFu;
    }

    if (manager == nullptr || index == 0xFFFFFFFFu)
        return nullptr;
    volatile uint32_t *const object_count =
        reinterpret_cast<volatile uint32_t *>(0x80249F3Cu);
    if (*object_count == 0x40u) {
        func_800BF4C0(reinterpret_cast<const char *>(0x800F88F8u));
        return nullptr;
    }

    const uint32_t record_count =
        *reinterpret_cast<volatile uint32_t *>(manager + 0x1Cu);
    if (index >= record_count) {
        char *const message = reinterpret_cast<char *>(0x801FCBA0u);
        sprintf(message,
                reinterpret_cast<const char *>(0x800F8920u), index,
                manager, record_count);
        func_800BF4C0(message);
    }

    uint8_t *record = reinterpret_cast<uint8_t *>(
        static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(manager + 0x20)) +
        index * 0x9Cu);
    const uint32_t child_type =
        *reinterpret_cast<volatile uint16_t *>(record + 0x94);
    if (*reinterpret_cast<volatile uint32_t *>(manager + 0x24) != 0) {
        const uint32_t count = *object_count;
        for (uint32_t i = 0; i < count; ++i) {
            uint8_t *const object = reinterpret_cast<uint8_t *>(
                *reinterpret_cast<volatile uint32_t *>(0x80254B78u + i * 4u));
            uint8_t *const owner = reinterpret_cast<uint8_t *>(
                static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(object + 8)));
            const uint32_t child_index =
                *reinterpret_cast<volatile uint16_t *>(owner + 0x94) * 4u;
            const uint32_t *const child_table = reinterpret_cast<uint32_t *>(
                static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(
                    *reinterpret_cast<volatile uint32_t *>(manager + 0x28) +
                    child_type * 4u)));
            if (child_table[child_index / 4u] != 0 &&
                *reinterpret_cast<volatile uint32_t *>(object + 0x10) == actor)
                func_800BE270(reinterpret_cast<void *>(static_cast<uintptr_t>(
                                  *reinterpret_cast<volatile uint32_t *>(object + 0x0C))), 0);
        }
    }

    void *created = func_800BD694(manager_pointer, index, type, actor, flags);
    func_800BF4F8();
    if (created == nullptr)
        return nullptr;

    const uint32_t slot = *object_count;
    *reinterpret_cast<volatile uint32_t *>(0x80254B78u + slot * 4u) =
        reinterpret_cast<uint32_t>(created);
    *object_count = slot + 1u;
    uint8_t *const object_owner = reinterpret_cast<uint8_t *>(
        static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(
            static_cast<uintptr_t>(reinterpret_cast<uint32_t>(created)) + 8u)));
    ++(*reinterpret_cast<volatile uint8_t *>(object_owner + 0x99));
    return created;
}

extern "C" void *func_800BD694(void *manager_pointer, uint32_t index,
                                uint32_t type, uint32_t actor,
                                uint32_t flags) {
    uint8_t *const manager = static_cast<uint8_t *>(manager_pointer);
    uint8_t *const record = reinterpret_cast<uint8_t *>(
        static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(manager + 0x20)) +
        index * 0x9Cu);
    uint8_t *const instance_pool = reinterpret_cast<uint8_t *>(0x801FCCA0u);
    uint8_t *instance = nullptr;
    uint8_t *key_table = reinterpret_cast<uint8_t *>(0x802033A0u);

    for (uint32_t slot = 0; slot < 64u; ++slot) {
        uint8_t *const candidate = instance_pool + slot * 0x19Cu;
        if (*reinterpret_cast<volatile uint32_t *>(candidate) == 0) {
            instance = candidate;
            *reinterpret_cast<volatile uint32_t *>(candidate) = 1;
            break;
        }
    }
    if (instance == nullptr) {
        func_800BF4C0(reinterpret_cast<const char *>(0x800F8964u));
        return nullptr;
    }

    volatile uint32_t *const serial =
        reinterpret_cast<volatile uint32_t *>(0x80249D68u);
    uint32_t key_index;
    uint8_t *key;
    int32_t occupied;
    do {
        key_index = *serial;
        ++*serial;
        if (*serial > 0x3FFu)
            *serial = 0;
        key = key_table + key_index * 4u;
        occupied = func_800BE468(reinterpret_cast<int32_t>(key));
    } while (occupied != 0);
    *reinterpret_cast<volatile uint32_t *>(key) =
        reinterpret_cast<uint32_t>(instance);

    *reinterpret_cast<volatile uint32_t *>(instance + 0x70) = 0;
    *reinterpret_cast<volatile uint32_t *>(instance + 0x10) = actor;
    *reinterpret_cast<volatile uint32_t *>(instance + 0x14) = type;
    *reinterpret_cast<volatile uint32_t *>(instance + 4) = 0;
    *reinterpret_cast<volatile uint32_t *>(instance + 0x2C) = 0;
    *reinterpret_cast<volatile uint32_t *>(instance + 0x6C) = 1;
    *reinterpret_cast<volatile uint32_t *>(instance + 0x18) =
        reinterpret_cast<uint32_t>(instance);
    *reinterpret_cast<volatile uint32_t *>(instance + 0x74) = 0xFFFFFFFFu;

    if (flags == 0) {
        *reinterpret_cast<volatile uint32_t *>(instance + 0x84) = 0xFFFFFFFFu;
        *reinterpret_cast<volatile float *>(instance + 0x8C) = 1.0f;
        *reinterpret_cast<volatile uint32_t *>(instance + 0x80) = flags;
        *reinterpret_cast<volatile uint32_t *>(instance + 0x88) = flags;
    } else {
        *reinterpret_cast<volatile uint32_t *>(instance + 0x84) = flags;
        *reinterpret_cast<volatile float *>(instance + 0x8C) = 0.0f;
        *reinterpret_cast<volatile uint32_t *>(instance + 0x88) = 0;
        *reinterpret_cast<volatile uint32_t *>(instance + 0x80) = 1;
    }

    *reinterpret_cast<volatile uint32_t *>(instance + 8) =
        reinterpret_cast<uint32_t>(record);
    *reinterpret_cast<volatile float *>(instance + 0x16C) = 0.0f;
    *reinterpret_cast<volatile float *>(instance + 0x164) = 100000.0f;
    *reinterpret_cast<volatile float *>(instance + 0xD8) = 1.0f;
    *reinterpret_cast<volatile float *>(instance + 0x7C) = 1.0f;
    *reinterpret_cast<volatile float *>(instance + 0x11C) = 1.0f;
    *reinterpret_cast<volatile float *>(instance + 0x168) = 0.0f;
    *reinterpret_cast<volatile float *>(instance + 0x160) = 1.0f;
    for (uint32_t i = 0; i < 3; ++i) {
        *reinterpret_cast<volatile uint32_t *>(instance + 0x184 + i * 4u) = 0;
        *reinterpret_cast<volatile uint32_t *>(instance + 0x190 + i * 4u) = 0;
    }
    *reinterpret_cast<volatile uint32_t *>(instance + 0x180) = 1;
    *reinterpret_cast<volatile uint32_t *>(instance + 0x174) = 0;
    *reinterpret_cast<volatile uint32_t *>(instance + 0x94) = 0xFFFFFFFFu;
    *reinterpret_cast<volatile float *>(instance + 0x170) = 1.0f;
    *reinterpret_cast<volatile uint32_t *>(instance + 0xC) =
        reinterpret_cast<uint32_t>(key);
    *reinterpret_cast<volatile uint32_t *>(instance + 0x1C) = 0;
    *reinterpret_cast<volatile uint32_t *>(instance + 0x20) = 0;

    using InitializeCallback = int32_t (*)(void *);
    const int32_t initialized = reinterpret_cast<InitializeCallback>(0x800BD8D0u)(instance);
    if (initialized != 0)
        return key;

    *reinterpret_cast<volatile uint32_t *>(key) = 0;
    *reinterpret_cast<volatile uint32_t *>(instance) = 0;
    return nullptr;
}

extern "C" void func_800BE270(void *object, uint32_t mode) {
    func_800BF4F8();
    if (reinterpret_cast<uint32_t>(object) == 0xFFFFFFFFu) {
        const uint32_t count =
            *reinterpret_cast<volatile uint32_t *>(0x80249F3Cu);
        for (uint32_t i = 0; i < count; ++i) {
            uint8_t *const event = reinterpret_cast<uint8_t *>(
                static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(
                    0x80254B78u + i * 4u)));
            func_800BE270(reinterpret_cast<void *>(static_cast<uintptr_t>(
                              *reinterpret_cast<volatile uint32_t *>(event + 0x0C))),
                          mode);
        }
        if (count == 0) {
            __asm__ volatile("li 3, -1");
        } else {
            const uint32_t last_event = *reinterpret_cast<volatile uint32_t *>(
                0x80254B78u + (count - 1u) * 4u);
            const uint32_t last_item = *reinterpret_cast<volatile uint32_t *>(
                static_cast<uintptr_t>(last_event) + 0x0Cu);
            __asm__ volatile("mr 3, %0" : : "r"(last_item) : "r3");
        }
        return;
    }
    if (object == nullptr)
        return;
    uint8_t *const instance = static_cast<uint8_t *>(object);
    if (*reinterpret_cast<volatile uint32_t *>(instance + 0x74) == 0xFFFFFFFFu) {
        *reinterpret_cast<volatile uint32_t *>(instance + 0x78) = mode;
        *reinterpret_cast<volatile uint32_t *>(instance + 0x74) = mode;
        *reinterpret_cast<volatile float *>(instance + 0x7C) = 1.0f;
    }
    __asm__ volatile("mr 3, %0" : : "r"(object) : "r3");
}

extern "C" uint32_t func_800BED5C(uint32_t minimum, uint32_t maximum) {
    const uint32_t range = maximum - (minimum - 1u);
    return minimum + func_800BFEB8() % range;
}
