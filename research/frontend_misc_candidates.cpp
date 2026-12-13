#include <stdint.h>

// Clear the frontend's 2 KiB temporary record area and reset its state word.
extern "C" void func_800BCF60() {
    volatile uint32_t *records = reinterpret_cast<volatile uint32_t *>(0x801FC3A0u);
    for (uint32_t index = 0; index < 0x200; ++index)
        records[index] = 0;
    *reinterpret_cast<volatile uint32_t *>(0x80259F34u) = 0;
}

// Consume the pending frontend reset request and run its reinitialization hook.
extern "C" void func_800BFCC8() {
    volatile uint32_t *pending = reinterpret_cast<volatile uint32_t *>(0x802583FCu);
    if (*pending != 0) {
        *pending = 0;
        reinterpret_cast<void (*)()>(0x800C15E8u)();
    }
}

// Initialize the frontend random stream's 624-word state using its LCG seed.
extern "C" uint32_t func_800BFD04(uint32_t seed) {
    volatile uint32_t *state = reinterpret_cast<volatile uint32_t *>(0x80258930u);
    seed |= 1u;
    state[0] = seed;
    *reinterpret_cast<volatile uint32_t *>(0x80259714u) = 0;
    for (uint32_t index = 1; index < 624; ++index) {
        seed *= 69069u;
        state[index] = seed;
    }
    return seed;
}

static uint32_t temperFrontendRandomWord(uint32_t value) {
    value ^= value >> 11;
    value ^= (value << 7) & 0x9D2C5680u;
    value ^= (value << 15) & 0xEFC60000u;
    value ^= value >> 18;
    return value;
}

// Twist the 624-word state and return its first tempered output word.
extern "C" uint32_t func_800BFD44() {
    volatile int32_t *index_address = reinterpret_cast<volatile int32_t *>(0x80259714u);
    const uint32_t old_index = static_cast<uint32_t>(*index_address);
    if ((old_index & 0x80000000u) != 0 && old_index != 0xFFFFFFFFu)
        (void)func_800BFD04(0x1105u);

    volatile uint32_t *state = reinterpret_cast<volatile uint32_t *>(0x80258930u);
    *index_address = 0x26Fu;
    *reinterpret_cast<volatile uint32_t *>(0x80259F44u) =
        static_cast<uint32_t>(reinterpret_cast<uintptr_t>(&state[1]));
    for (uint32_t i = 0; i < 227; ++i) {
        const uint32_t joined = (state[i] & 0x80000000u) |
                                (state[i + 1] & 0x7FFFFFFFu);
        state[i] = state[i + 397] ^ (joined >> 1) ^
                   ((joined & 1u) ? 0x9908B0DFu : 0u);
    }
    for (uint32_t i = 227; i < 623; ++i) {
        const uint32_t joined = (state[i] & 0x80000000u) |
                                (state[i + 1] & 0x7FFFFFFFu);
        state[i] = state[i - 227] ^ (joined >> 1) ^
                   ((joined & 1u) ? 0x9908B0DFu : 0u);
    }
    const uint32_t joined = (state[623] & 0x80000000u) |
                            (state[0] & 0x7FFFFFFFu);
    state[623] = state[396] ^ (joined >> 1) ^
                 ((joined & 1u) ? 0x9908B0DFu : 0u);
    return temperFrontendRandomWord(state[0]);
}

// Consume the next tempered word or refill the state when the index expires.
extern "C" uint32_t func_800BFEB8() {
    volatile uint32_t *index_address = reinterpret_cast<volatile uint32_t *>(0x80259714u);
    const uint32_t index = *index_address - 1u;
    *index_address = index;
    if ((index & 0x80000000u) != 0)
        return func_800BFD44();
    volatile uint32_t **cursor_address =
        reinterpret_cast<volatile uint32_t **>(0x80259F44u);
    volatile uint32_t *cursor = *cursor_address;
    const uint32_t value = *cursor;
    *cursor_address = cursor + 1;
    return temperFrontendRandomWord(value);
}

// Log and store the frontend RNG's primary float parameter.
extern "C" void func_800BFF34(float value) {
    using Log = void (*)(const char *, ...);
    reinterpret_cast<Log>(0x800C03A8u)(reinterpret_cast<const char *>(0x800F8C8Cu));
    *reinterpret_cast<volatile float *>(0x8025971Cu) = value;
}

// Log and store the secondary RNG parameter, capped by its original constant.
extern "C" void func_800BFF70(float value) {
    using Log = void (*)(const char *, ...);
    reinterpret_cast<Log>(0x800C03A8u)(reinterpret_cast<const char *>(0x800F8CACu));
    const float maximum = *reinterpret_cast<volatile const float *>(0x800F8CD0u);
    if (value > maximum)
        value = maximum;
    *reinterpret_cast<volatile float *>(0x80259718u) = value;
}

// Apply the frontend RNG mode and route the associated internal services.
extern "C" void func_800BFFC4(int32_t mode) {
    using Log = void (*)(const char *, ...);
    using ApplyMode = void (*)(int32_t);
    reinterpret_cast<Log>(0x800C03A8u)(reinterpret_cast<const char *>(0x800F8CD4u));
    ApplyMode configure = reinterpret_cast<ApplyMode>(0x800CB160u);
    ApplyMode select = reinterpret_cast<ApplyMode>(0x800CDC5Cu);
    volatile uint32_t *state = reinterpret_cast<volatile uint32_t *>(0x80259720u);
    if (mode == 0) {
        *state = 0;
        configure(0);
        select(0);
    } else if (mode == 1) {
        *state = 1;
        configure(0);
        select(1);
    } else if (mode == 2) {
        *state = 1;
        configure(0);
        select(1);
    } else if (mode == 3) {
        *state = 3;
        configure(1);
        select(2);
    } else if (mode >= 4 && mode <= 6) {
        *state = 4;
        configure(2);
        select(3);
    }
}

// Register a handle for frontend resource completion. The validity query and
// registration machinery are external service boundaries.
extern "C" void func_800C00A0(void *handle) {
    using IsValid = int32_t (*)(void *);
    using Log = void (*)(const char *, ...);
    using RegisterCallback = void (*)(void (*)(void *), void *);
    if (handle != nullptr && reinterpret_cast<IsValid>(0x800CD99Cu)(handle) == 0) {
        reinterpret_cast<Log>(0x800C03A8u)(reinterpret_cast<const char *>(0x800F8D44u));
    }
    reinterpret_cast<RegisterCallback>(0x800CAA38u)(
        reinterpret_cast<void (*)(void *)>(0x800CDA54u), handle);
}

// Initialize the global frontend object and register its completion callback.
extern "C" void func_800C00FC() {
    constexpr uintptr_t objectAddress = 0x802043B0u;
    volatile uint8_t *objectBytes = reinterpret_cast<volatile uint8_t *>(objectAddress);
    volatile uint32_t *objectWords = reinterpret_cast<volatile uint32_t *>(objectAddress);
    objectBytes[0x13C] = 0;
    objectWords[0x140 / 4] = 0;
    objectWords[0x144 / 4] = 0;
    objectWords[0x148 / 4] = 0x3C23D70A;
    objectWords[0x14C / 4] = 0;
    objectWords[0x150 / 4] = 0;
    reinterpret_cast<void (*)(void *)>(0x800C00A0u)(reinterpret_cast<void *>(objectAddress));
    *reinterpret_cast<volatile uint32_t *>(0x80259728u) = 1;
}

// Log the frontend service state and notify the active object when initialized.
extern "C" void func_800C015C() {
    using Log = void (*)(const char *, ...);
    using Notify = void (*)(void *);
    void *object = reinterpret_cast<void *>(0x802043B0u);
    reinterpret_cast<Log>(0x800C03A8u)(
        reinterpret_cast<const char *>(0x800F8D80u), object);
    if (*reinterpret_cast<volatile uint32_t *>(0x8025973Cu) != 0) {
        reinterpret_cast<Notify>(0x800CDA08u)(object);
    }
}

struct FrontendVector3 {
    float x;
    float y;
    float z;
};

static inline float frontend_fmadds(float a, float b, float c) {
    float result;
    __asm__ volatile("fmadds %0, %1, %2, %3"
                     : "=f"(result) : "f"(a), "f"(b), "f"(c));
    return result;
}

// Normalize a vector in place, leaving zero-length or infinite vectors intact.
extern "C" void func_800C0EE4(FrontendVector3 *vector) {
    const float x = vector->x;
    const float y = vector->y;
    const float z = vector->z;
    const float yy = y * y;
    const float xxyy = frontend_fmadds(x, x, yy);
    const float squaredLength = frontend_fmadds(z, z, xxyy);
    using Sqrt = float (*)(float);
    const float length = reinterpret_cast<Sqrt>(0x800810E4u)(squaredLength);
    float scale;
    if (length == 0.0f) {
        scale = 0.0f;
    } else {
        scale = 1.0f / reinterpret_cast<Sqrt>(0x800810E4u)(squaredLength);
    }
    if (scale != 0.0f) {
        vector->x = x * scale;
        vector->y = y * scale;
        vector->z = z * scale;
    }
}

static inline double frontend_fmadd_double(double a, double b, double c) {
    double result;
    __asm__ volatile("fmadd %0, %1, %2, %3"
                     : "=d"(result) : "d"(a), "d"(b), "d"(c));
    return result;
}

static inline double frontend_fmsub_double(double a, double b, double c) {
    double result;
    __asm__ volatile("fmsub %0, %1, %2, %3"
                     : "=d"(result) : "d"(a), "d"(b), "d"(c));
    return result;
}

// Natural logarithm using exponent splitting and the original range reducer.
extern "C" double func_800C7A24(double value) {
    union DoubleBits { double d; uint64_t u; } input{value};
    uint32_t high = static_cast<uint32_t>(input.u >> 32);
    const uint32_t low = static_cast<uint32_t>(input.u);
    if ((high & 0x7FFFFFFFu) == 0 && low == 0) {
        union DoubleBits negativeInfinity{0.0};
        negativeInfinity.u = 0xFFF0000000000000ULL;
        return negativeInfinity.d;
    }
    if ((high & 0x80000000u) != 0) {
        volatile double zero = 0.0;
        return zero / zero;
    }
    int32_t adjustment = 0;
    if (high <= 0x000FFFFFu) {
        value *= 18014398509481984.0;
        adjustment = -54;
        input.d = value;
        high = static_cast<uint32_t>(input.u >> 32);
    }
    if (high > 0x7FEFFFFFu)
        return value + value;

    const uint32_t fraction = high & 0x000FFFFFu;
    const uint32_t exponent_bit = (fraction + 0x00095F64u) & 0x00100000u;
    const uint32_t reduced_high = fraction | (exponent_bit ^ 0x3FF00000u);
    union DoubleBits reduced{0.0};
    reduced.u = (static_cast<uint64_t>(reduced_high) << 32) | low;
    const double f = reduced.d;
    int32_t k = static_cast<int32_t>(high >> 20) - 1023 + adjustment +
                static_cast<int32_t>(exponent_bit >> 20);
    volatile double x = f - 1.0;
    const uint32_t near_one = (fraction + 2u) & 0xFFFu;

    const volatile double ln2_high = *reinterpret_cast<volatile const double *>(0x80259808u);
    const volatile double ln2_low = *reinterpret_cast<volatile const double *>(0x80259810u);
    const double k_double = static_cast<double>(k);
    if (near_one <= 2u) {
        if (x == 0.0) {
            if (k == 0)
                return x;
            return frontend_fmadd_double(k_double, ln2_high, k_double * ln2_low);
        }
        volatile double x2 = x * x;
        volatile double x_over_three = x * (1.0 / 3.0);
        volatile double correction = 0.5 - x_over_three;
        volatile double r = x2 * correction;
        if (k == 0)
            return x - r;
        volatile double residual = r - k_double * ln2_low;
        residual = residual - x;
        return frontend_fmsub_double(k_double, ln2_high, residual);
    }

    volatile double denominator = x + 2.0;
    volatile double u = x / denominator;
    volatile double s = u * u;
    volatile double t = s * s;
    const volatile double lg1 = *reinterpret_cast<volatile const double *>(0x80259848u);
    const volatile double lg2 = *reinterpret_cast<volatile const double *>(0x80259850u);
    const volatile double lg3 = *reinterpret_cast<volatile const double *>(0x80259858u);
    const volatile double lg4 = *reinterpret_cast<volatile const double *>(0x80259830u);
    const volatile double lg5 = *reinterpret_cast<volatile const double *>(0x80259838u);
    const volatile double lg6 = *reinterpret_cast<volatile const double *>(0x80259840u);
    const volatile double lg7 = *reinterpret_cast<volatile const double *>(0x80259860u);
    volatile double p = frontend_fmadd_double(t, lg1, lg2);
    p = frontend_fmadd_double(t, p, lg3);
    volatile double q = frontend_fmadd_double(t, lg4, lg5);
    p = frontend_fmadd_double(t, p, lg7);
    q = frontend_fmadd_double(t, q, lg6);
    volatile double r = s * p;
    r = frontend_fmadd_double(t, q, r);

    const int32_t lower = static_cast<int32_t>(fraction - 0x0006147Au);
    const int32_t upper = static_cast<int32_t>(0x0006B851u - fraction);
    const int32_t split_selector = lower | upper;
    if (split_selector > 0) {
        volatile double half_x = x * 0.5;
        volatile double x2half = half_x * x;
        if (k == 0) {
            volatile double sum = x2half + r;
            volatile double product = u * sum;
            volatile double partial = x2half - product;
            return x - partial;
        }
        volatile double sum = x2half + r;
        volatile double product = frontend_fmadd_double(u, sum, k_double * ln2_low);
        volatile double partial = x2half - product;
        partial = partial - x;
        return frontend_fmsub_double(k_double, ln2_high, partial);
    }
    if (k == 0) {
        volatile double difference = x - r;
        volatile double product = u * difference;
        return x - product;
    }
    volatile double difference = x - r;
    volatile double partial = frontend_fmsub_double(u, difference, k_double * ln2_low);
    partial = partial - x;
    return frontend_fmsub_double(k_double, ln2_high, partial);
}

extern "C" void func_800C7E20(void *object);

extern "C" int32_t func_800C82DC(void *context, int32_t (*callback)(void *));

// Start an asynchronous DVD read and poll registered completion callbacks.
extern "C" uint32_t func_800C7298(void *file, void *buffer, uint32_t size,
                                    uint32_t offset) {
    constexpr uintptr_t completion_state_address = 0x80189DF0u;
    using CompletionCallback = void (*)(int32_t);
    using StartRead = int32_t (*)(void *, void *, uint32_t, uint32_t,
                                  CompletionCallback, int32_t);
    volatile uint32_t *state = reinterpret_cast<volatile uint32_t *>(completion_state_address);
    state[0] = 0;
    const int32_t started = reinterpret_cast<StartRead>(0x800930A0u)(
        reinterpret_cast<uint8_t *>(file) + 4, buffer, size, offset,
        reinterpret_cast<CompletionCallback>(0x800C7274u), 2);
    if (started == 0)
        return 0;
    while (state[0] == 0) {
        const uint32_t first = state[1];
        if (first != 0)
            reinterpret_cast<void (*)()>(static_cast<uintptr_t>(first))();
        const uint32_t second = state[2];
        if (second != 0)
            reinterpret_cast<void (*)()>(static_cast<uintptr_t>(second))();
    }
    return 1;
}

// Report an invalid file descriptor only when the requested sentinel matches.
extern "C" void func_800C7750(int32_t enabled, uint32_t descriptor) {
    if (descriptor == 0xFFFFu && enabled != 0)
        reinterpret_cast<void (*)(const char *)>(0x800E4F70u)(
            reinterpret_cast<const char *>(0x80209320u));
}

// Release a pending global descriptor before forwarding the supplied pair.
extern "C" uint32_t func_800C77BC(uint32_t first, uint32_t second) {
    constexpr uintptr_t descriptor_state_address = 0x80189E00u;
    volatile uint32_t *descriptor_state =
        reinterpret_cast<volatile uint32_t *>(descriptor_state_address);
    if (*descriptor_state != 0) {
        *descriptor_state = 0;
        reinterpret_cast<void (*)(uint32_t)>(0x80090C1Cu)(0);
    }
    reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x80090C8Cu)(first, second);
    return second;
}

// Route a descriptor operation by mode: reject zero, forward modes one/two,
// and delegate every other mode to the shared mode helper.
extern "C" int32_t func_800C7818(uint32_t mode, uint32_t first, uint32_t second) {
    if (mode == 1 || mode == 2)
        return static_cast<int32_t>(func_800C77BC(first, second));
    if (mode == 0)
        return -1;
    return reinterpret_cast<int32_t (*)(uint32_t)>(0x8007F4A8u)(mode);
}

// Read bytes through the aligned 128 KiB staging buffer used by sceRead.
extern "C" uint32_t func_800C733C(void *file, uint32_t size, void *destination) {
    constexpr uint32_t chunk_size = 0x20000u;
    constexpr uintptr_t staging_address = 0x80209760u;
    using ReadChunk = void (*)(void *, void *, uint32_t, uint32_t);
    using CopyBytes = void *(*)(void *, const void *, uint32_t);
    volatile uint32_t *file_words = reinterpret_cast<volatile uint32_t *>(file);
    uint32_t file_position = file_words[0x40 / 4];
    uint32_t alignment = file_position & 3u;
    uint32_t remaining = size + alignment;
    uint32_t read_position = file_position - alignment;
    if (read_position + remaining > file_words[0x38 / 4])
        remaining = file_words[0x38 / 4] - read_position;

    uint32_t copied = 0;
    uint8_t *output = reinterpret_cast<uint8_t *>(destination);
    auto copy_bytes = reinterpret_cast<CopyBytes>(0x800827D0u);
    while (remaining > chunk_size) {
        func_800C7298(file, reinterpret_cast<void *>(staging_address), chunk_size, read_position);
        const uint32_t copy_size = chunk_size - alignment;
        copy_bytes(output, reinterpret_cast<const void *>(staging_address + alignment), copy_size);
        output += copy_size;
        copied += copy_size;
        remaining -= chunk_size;
        read_position += chunk_size;
        alignment = 0;
    }
    const uint32_t padded_size = (remaining + 0x1Fu) & ~0x1Fu;
    func_800C7298(file, reinterpret_cast<void *>(staging_address), padded_size, read_position);
    const uint32_t final_size = remaining - alignment;
    copy_bytes(output, reinterpret_cast<const void *>(staging_address + alignment), final_size);
    copied += final_size;
    file_words[0x40 / 4] += copied;
    return copied;
}

// Dispatch a callback over active records in the context's linked record lists.
extern "C" int32_t func_800C82DC(void *context, int32_t (*callback)(void *)) {
    uint32_t result = 0;
    volatile uint8_t *node = reinterpret_cast<volatile uint8_t *>(context) + 0x1D8;
    while (node != nullptr) {
        const uint32_t remaining_bits =
            *reinterpret_cast<volatile uint32_t *>(node + 4) - 1u;
        int32_t remaining = static_cast<int32_t>(remaining_bits);
        volatile uint8_t *record = reinterpret_cast<volatile uint8_t *>(
            static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(node + 8)));
        while (remaining >= 0) {
            if (*reinterpret_cast<volatile int16_t *>(record + 0x0C) != 0)
                result |= static_cast<uint32_t>(callback(const_cast<uint8_t *>(record)));
            record += 0x60;
            --remaining;
        }
        const uint32_t next = *reinterpret_cast<volatile uint32_t *>(node);
        if (next == 0)
            break;
        node = reinterpret_cast<volatile uint8_t *>(static_cast<uintptr_t>(next));
    }
    return static_cast<int32_t>(result);
}

// Advance a frontend stream by reading the pending byte range in chunks.
extern "C" int32_t func_800C7CD0(void *stream) {
    if (stream == nullptr) {
        using Report = int32_t (*)(void *, int32_t (*)(void *));
        const uint32_t global_context =
            *reinterpret_cast<volatile uint32_t *>(0x802594CCu);
        return func_800C82DC(
            reinterpret_cast<void *>(static_cast<uintptr_t>(global_context)),
            func_800C7CD0);
    }
    volatile uint8_t *bytes = reinterpret_cast<volatile uint8_t *>(stream);
    volatile uint32_t *words = reinterpret_cast<volatile uint32_t *>(stream);
    if (words[0x5C / 4] == 0)
        words[0x5C / 4] = *reinterpret_cast<volatile uint32_t *>(0x802594CCu);
    volatile uint8_t *context = reinterpret_cast<volatile uint8_t *>(
        static_cast<uintptr_t>(words[0x5C / 4]));
    if (*reinterpret_cast<volatile uint32_t *>(context + 0x38) == 0)
        func_800C7E20(const_cast<uint8_t *>(context));

    const uint16_t flags = *reinterpret_cast<volatile uint16_t *>(bytes + 0x0C);
    if ((flags & 8u) == 0)
        return 0;
    uint32_t position = words[0x10 / 4];
    if (position == 0)
        return 0;
    const uint32_t prior_position = words[0];
    words[0] = position;
    int32_t remaining = static_cast<int32_t>(prior_position - position);
    const uint32_t requested = (flags & 3u) == 0 ? words[0x14 / 4] : 0;
    words[0x08 / 4] = requested;
    if (remaining <= 0)
        return 0;
    using Read = int32_t (*)(void *, uint32_t, uint32_t);
    const Read read = reinterpret_cast<Read>(static_cast<uintptr_t>(words[0x24 / 4]));
    void *read_context = reinterpret_cast<void *>(static_cast<uintptr_t>(words[0x1C / 4]));
    do {
        const int32_t count = read(read_context, position, static_cast<uint32_t>(remaining));
        if (count <= 0) {
            *reinterpret_cast<volatile uint16_t *>(bytes + 0x0C) = flags | 0x40u;
            return -1;
        }
        position += static_cast<uint32_t>(count);
        remaining -= count;
    } while (remaining > 0);
    return 0;
}

// Initialize one embedded frontend stream object and install its callbacks.
extern "C" void func_800C7DC4(void *object, uint16_t flags, uint16_t type,
                                uint32_t context) {
    volatile uint8_t *bytes = reinterpret_cast<volatile uint8_t *>(object);
    volatile uint16_t *halfwords = reinterpret_cast<volatile uint16_t *>(object);
    volatile uint32_t *words = reinterpret_cast<volatile uint32_t *>(object);
    words[0x5C / 4] = context;
    halfwords[0x0C / 2] = flags;
    halfwords[0x0E / 2] = type;
    words[0x18 / 4] = 0;
    words[0x20 / 4] = 0x800C8678u;
    words[0x24 / 4] = 0x800C86DCu;
    words[0x28 / 4] = 0x800C874Cu;
    words[0x2C / 4] = 0x800C87B0u;
    words[0x00 / 4] = 0;
    words[0x04 / 4] = 0;
    words[0x08 / 4] = 0;
    words[0x10 / 4] = 0;
    words[0x1C / 4] = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(object));
    (void)bytes;
}

// Construct the frontend stream bundle and publish its shared descriptor.
extern "C" void func_800C7E20(void *object) {
    volatile uint8_t *bytes = reinterpret_cast<volatile uint8_t *>(object);
    volatile uint32_t *words = reinterpret_cast<volatile uint32_t *>(object);
    words[0x3C / 4] = 0x800C7ED0u;
    words[0x38 / 4] = 1;
    func_800C7DC4(const_cast<uint8_t *>(bytes + 0x1E4), 4, 0, static_cast<uint32_t>(reinterpret_cast<uintptr_t>(object)));
    func_800C7DC4(const_cast<uint8_t *>(bytes + 0x244), 9, 1, static_cast<uint32_t>(reinterpret_cast<uintptr_t>(object)));
    func_800C7DC4(const_cast<uint8_t *>(bytes + 0x2A4), 10, 2, static_cast<uint32_t>(reinterpret_cast<uintptr_t>(object)));
    words[0x1D8 / 4] = 0x80229B20u;
    words[0x1DC / 4] = 3;
    words[0x1E0 / 4] = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(bytes + 0x1E4));
    volatile uint32_t *descriptor = reinterpret_cast<volatile uint32_t *>(0x80229B20u);
    descriptor[0] = 0;
    descriptor[1] = 10;
    descriptor[2] = 0x80229760u;
}

// Compute the common logarithm using the original natural-log reducer.
extern "C" double func_800C78F8(double value) {
    union DoubleBits { double d; uint64_t u; } input{value};
    const uint32_t high = static_cast<uint32_t>(input.u >> 32);
    const uint64_t magnitude = input.u & 0x7FFFFFFFFFFFFFFFULL;
    if (magnitude == 0) {
        union DoubleBits negativeInfinity{0.0};
        negativeInfinity.u = 0xFFF0000000000000ULL;
        return negativeInfinity.d;
    }
    if ((high & 0x80000000u) != 0) {
        volatile double zero = 0.0;
        return zero / zero;
    }
    int32_t exponent_adjustment = 0;
    if (high <= 0x000FFFFFu) {
        value *= 18014398509481984.0; // 2^54, normalizes positive subnormals.
        exponent_adjustment = -54;
        input.d = value;
    }
    const uint32_t normalized_high = static_cast<uint32_t>(input.u >> 32);
    if (normalized_high > 0x7FEFFFFFu)
        return value + value;
    const int32_t exponent = static_cast<int32_t>(normalized_high >> 20) - 1023 +
                             exponent_adjustment;
    union DoubleBits mantissa{0.0};
    mantissa.u = (input.u & 0x000FFFFFFFFFFFFFULL) | 0x3FF0000000000000ULL;
    const double ln_mantissa = func_800C7A24(mantissa.d);
    const double e = static_cast<double>(exponent);
    volatile double low_product = ln_mantissa * 0.4342944819032518;
    volatile double low_sum;
    __asm__ volatile("fmadd %0, %1, %2, %3"
                     : "=d"(low_sum) : "d"(e), "d"(3.694239077158931e-13), "d"(low_product));
    double result;
    __asm__ volatile("fmadd %0, %1, %2, %3"
                     : "=d"(result) : "d"(e), "d"(0.30102999566361177), "d"(low_sum));
    return result;
}

// Convert the frontend's logarithmic measure into signed hundredths.
extern "C" int32_t func_800C0E60(float value) {
    if (value < 0.02f) {
        return -10000;
    }
    using Transform = double (*)(double);
    const double transformed = reinterpret_cast<Transform>(0x800C78F8u)(value);
    volatile double scaledByTwenty = transformed * 20.0;
    volatile double scaledByHundred = scaledByTwenty * 100.0;
    return static_cast<int32_t>(scaledByHundred);
}

// Compare a resource's packed epoch against the requested threshold.
extern "C" uint32_t func_800C0BF0(const void *resource, uint32_t threshold) {
    if (resource == nullptr) {
        using Log = void (*)(const char *);
        reinterpret_cast<Log>(0x8008254Cu)(reinterpret_cast<const char *>(0x800F8E90u));
        return 0;
    }
    const volatile uint8_t *bytes = reinterpret_cast<const volatile uint8_t *>(resource);
    const uint32_t packed = (static_cast<uint32_t>(bytes[0x1B2] << 8 | bytes[0x1B3]) << 16) |
                            static_cast<uint32_t>(bytes[0x1B4] << 8 | bytes[0x1B5]);
    return packed >= threshold;
}

// Shut down every frontend object whose table entry is in an active state.
extern "C" void func_800C0C90() {
    using StopAnimation = void (*)(void *);
    using ResetObject = void (*)(void *, int32_t);
    using Log = void (*)(const char *, ...);
    volatile const uint32_t *states =
        reinterpret_cast<volatile const uint32_t *>(0x80208D1Cu);
    volatile uint8_t *object = reinterpret_cast<volatile uint8_t *>(0x80204E1Cu);
    for (uint32_t index = 0; index < 64; ++index, object += 0x98) {
        const uint32_t state = states[index];
        if (state >= 2 && state <= 3) {
            reinterpret_cast<StopAnimation>(0x800C44A8u)(const_cast<uint8_t *>(object));
            reinterpret_cast<ResetObject>(0x800C51CCu)(const_cast<uint8_t *>(object), 0);
            *reinterpret_cast<volatile uint32_t *>(object + 0x94) = 0;
            reinterpret_cast<Log>(0x800C0460u)(
                reinterpret_cast<const char *>(0x800F90A4u), index);
        }
    }
}

// Reset the frontend's temporary table and associated scalar state.
extern "C" void func_800C0C48() {
    volatile uint32_t *table = reinterpret_cast<volatile uint32_t *>(0x80208D1Cu);
    for (uint32_t i = 0; i < 64; ++i)
        table[i] = 0;
    *reinterpret_cast<volatile uint32_t *>(0x8025975Cu) = 0;
    const uint32_t one = *reinterpret_cast<volatile const uint32_t *>(0x800F90A0u);
    *reinterpret_cast<volatile uint32_t *>(0x8025971Cu) = one;
    *reinterpret_cast<volatile uint32_t *>(0x80259718u) = one;
    *reinterpret_cast<volatile uint32_t *>(0x80259728u) = 0;
    *reinterpret_cast<volatile uint32_t *>(0x8025973Cu) = 0;
    *reinterpret_cast<volatile uint32_t *>(0x80259758u) = 0;
}

// Normalize the supplied vector and store it as the frontend's oriented basis.
extern "C" void func_800C01D0(const FrontendVector3 *input) {
    volatile FrontendVector3 *state =
        reinterpret_cast<volatile FrontendVector3 *>(0x80204510u);
    state->x = input->x;
    state->y = input->y;
    state->z = input->z;
    func_800C0EE4(const_cast<FrontendVector3 *>(
        reinterpret_cast<volatile FrontendVector3 *>(0x80204510u)));
    volatile float *oriented = reinterpret_cast<volatile float *>(0x8020451Cu);
    oriented[0] = state->z;
    oriented[1] = state->y;
    oriented[2] = -state->x;
}

// Dispatch frontend shutdown services only while the frontend is active.
extern "C" void func_800C036C() {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) != 0) {
        reinterpret_cast<void (*)()>(0x800C5504u)();
        reinterpret_cast<void (*)()>(0x800C2310u)();
        reinterpret_cast<void (*)()>(0x800C6974u)();
        reinterpret_cast<void (*)()>(0x800C2FB8u)();
        reinterpret_cast<void (*)()>(0x800C1D04u)();
    }
}

// Run the frontend shutdown sequence when its active-state word is set.
extern "C" void func_800C0300() {
    using Log = void (*)(const char *, ...);
    using Service = void (*)();
    reinterpret_cast<Log>(0x800C03A8u)(reinterpret_cast<const char *>(0x800F8E10u));
    reinterpret_cast<Service>(0x800C0C90u)();
    volatile uint32_t *active = reinterpret_cast<volatile uint32_t *>(0x80259730u);
    if (*active != 0) {
        reinterpret_cast<Log>(0x800C03A8u)(reinterpret_cast<const char *>(0x800F8E28u));
        *active = 0;
        reinterpret_cast<Service>(0x800C015Cu)();
        reinterpret_cast<Service>(0x800C10ACu)();
        reinterpret_cast<Service>(0x800CFD58u)();
        reinterpret_cast<Service>(0x800CDC58u)();
        reinterpret_cast<Service>(0x800CA08Cu)();
    }
}

// Initialize the frontend service graph unless another instance is active.
extern "C" int32_t func_800C023C(uint32_t activeMode, uint32_t savedArgument,
                                  uint32_t resourceKey, uint32_t serviceArgument,
                                  uint32_t finalValue) {
    using Log = void (*)(const char *, ...);
    using ResourceInit = uint32_t (*)(uint32_t, uint32_t);
    using Service0 = void (*)();
    using Service1 = void (*)(uint32_t);
    reinterpret_cast<Log>(0x800C03A8u)(reinterpret_cast<const char *>(0x800F8DC8u));
    volatile uint32_t *state = reinterpret_cast<volatile uint32_t *>(0x80259730u);
    if (*state != 0) {
        reinterpret_cast<Log>(0x800C03A8u)(reinterpret_cast<const char *>(0x800F8DE0u));
        return 0;
    }
    const uint32_t resource = reinterpret_cast<ResourceInit>(0x800C0DACu)(
        resourceKey, savedArgument);
    *reinterpret_cast<volatile uint32_t *>(0x80259738u) = resource;
    *reinterpret_cast<volatile uint32_t *>(0x80259734u) = savedArgument;
    reinterpret_cast<Service0>(0x800C0C48u)();
    reinterpret_cast<Service0>(0x800C0518u)();
    reinterpret_cast<Service1>(0x800C233Cu)(serviceArgument);
    reinterpret_cast<Service0>(0x800C4928u)();
    *reinterpret_cast<volatile uint32_t *>(0x8025973Cu) = activeMode;
    if (activeMode != 0) {
        reinterpret_cast<Service0>(0x800C00FCu)();
    }
    reinterpret_cast<Service1>(0x800C60C0u)(serviceArgument);
    reinterpret_cast<Service1>(0x800C0F9Cu)(serviceArgument);
    *reinterpret_cast<volatile uint32_t *>(0x80259D74u) = finalValue;
    *state = 1;
    return 1;
}


// Frontend startup setup at DOL 0x800CFD24. The two helper routines configure
// separate frontend parameters; their bodies remain outside this function.
extern "C" void func_800CFD24() {
    constexpr uintptr_t sdaBase = 0x802613A0u;
    constexpr uintptr_t initializedFlag = sdaBase - 0x74F8u;
    constexpr uintptr_t firstParameter = sdaBase - 0x6610u;
    constexpr uintptr_t secondParameter = sdaBase - 0x660Cu;
    using SetParameter = void (*)(float);

    *reinterpret_cast<volatile uint32_t *>(initializedFlag) = 0;
    const float first = *reinterpret_cast<volatile const float *>(firstParameter);
    reinterpret_cast<SetParameter>(0x800D076Cu)(first);
    const float second = *reinterpret_cast<volatile const float *>(secondParameter);
    reinterpret_cast<SetParameter>(0x800D0764u)(second);
}

struct FrontendCleanupNode {
    uint32_t next;
    uint32_t reserved;
    uint32_t resource;
};

// Release every payload attached to the frontend's initialized list, then
// clear the list and restore the surrounding allocator/context state.
extern "C" void func_800CFD58() {
    constexpr uintptr_t sdaBase = 0x802613A0u;
    constexpr uintptr_t listHeadAddress = sdaBase - 0x74F8u;
    using BeginCleanup = uint32_t (*)();
    using DisposeResource = void (*)(uint32_t);
    using EndCleanup = void (*)(uint32_t);

    const uint32_t savedContext =
        reinterpret_cast<BeginCleanup>(0x8008B060u)();
    uint32_t nodeAddress =
        *reinterpret_cast<volatile uint32_t *>(listHeadAddress);
    while (nodeAddress != 0) {
        const auto *node = reinterpret_cast<const FrontendCleanupNode *>(nodeAddress);
        reinterpret_cast<DisposeResource>(0x800CEAE8u)(node->resource);
        nodeAddress = node->next;
    }
    *reinterpret_cast<volatile uint32_t *>(listHeadAddress) = 0;
    reinterpret_cast<EndCleanup>(0x8008B088u)(savedContext);
}

