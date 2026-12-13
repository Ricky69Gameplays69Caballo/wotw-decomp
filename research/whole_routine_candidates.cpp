#include <stdint.h>

extern "C" {
// Whole-routine candidates: complete original functions, ABI-matched to the DOL call sites.

typedef void (*VoidFn)(void);

// Original 0x800BFACC: calls func_800C124C (0x800C124C, called through its absolute address),
// then clears five 32-bit words in the 0x802583F8 block.
void func_800BFACC(void) {
    reinterpret_cast<VoidFn>(0x800C124Cu)();
    const uintptr_t base = 0x802583F8u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x00u) = 0;
    *reinterpret_cast<volatile uint32_t *>(base + 0x08u) = 0;
    *reinterpret_cast<volatile uint32_t *>(base + 0x14u) = 0;
    *reinterpret_cast<volatile uint32_t *>(base + 0x52Cu) = 0;
    *reinterpret_cast<volatile uint32_t *>(base + 0x530u) = 0;
}

typedef void *(*MemsetFn)(void *destination, int value, uint32_t size);

// Original 0x800BFC30: zeroes words at +0x10 and +0xC of the 0x802583F8 block, clears 0x200 bytes
// at +0x32C with the SDK memset (0x80082874, executed from the DOL), then zeroes +0x1C.
void func_800BFC30(void) {
    const uintptr_t base = 0x802583F8u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x10u) = 0;
    *reinterpret_cast<volatile uint32_t *>(base + 0x0Cu) = 0;
    reinterpret_cast<MemsetFn>(0x80082874u)(reinterpret_cast<void *>(base + 0x32Cu), 0, 0x200u);
    *reinterpret_cast<volatile uint32_t *>(base + 0x1Cu) = 0;
}

typedef void (*FloatCalleeFn)(float value);

// Original 0x800BFA78: clamps the float argument into [0x800F8C84, 0x800F8C88] (NaN passes through),
// stores the clamped value to 0x80258420, then calls func_800C1480 with it in f1.
void func_800BFA78(float value) {
    const float lower = *reinterpret_cast<volatile float *>(0x800F8C84u);
    const float upper = *reinterpret_cast<volatile float *>(0x800F8C88u);
    float clamped = value;
    if (value < lower) {
        clamped = lower;
    } else if (value > upper) {
        clamped = upper;
    }
    *reinterpret_cast<volatile float *>(0x80258420u) = clamped;
    reinterpret_cast<FloatCalleeFn>(0x800C1480u)(clamped);
}

// Original 0x800BFC80: one-shot latch. When word +4 is zero and word +0 is nonzero, sets +4 to 1 and
// calls func_800C152C (0x800C152C, through its absolute address).
void func_800BFC80(void) {
    const uintptr_t base = 0x802583F8u;
    volatile uint32_t *words = reinterpret_cast<volatile uint32_t *>(base);
    if (words[1] == 0 && words[0] != 0) {
        words[1] = 1;
        reinterpret_cast<VoidFn>(0x800C152Cu)();
    }
}

typedef void (*GXLoadTexObjFn)(void *tex_object, uint32_t id);

// Original 0x800B3FCC: runs func_800B3F54 (0x800B3F54) once while the flag at 0x801886C0 is zero, then
// loads the texture object at 0x801F7960 with the argument as the texture-map id through GXLoadTexObj.
void func_800B3FCC(uint32_t arg) {
    if (*reinterpret_cast<volatile uint32_t *>(0x801886C0u) == 0) {
        reinterpret_cast<VoidFn>(0x800B3F54u)();
    }
    reinterpret_cast<GXLoadTexObjFn>(0x800A78E4u)(reinterpret_cast<void *>(0x801F7960u), arg);
}

// Original 0x800CDA08: disables interrupts (OSDisableInterrupts at 0x8008B060), calls func_800CD878 with
// the argument, restores the saved interrupt state (OSRestoreInterrupts at 0x8008B088), and returns 1.
int32_t func_800CDA08(uint32_t arg) {
    const int32_t saved = reinterpret_cast<int32_t (*)(void)>(0x8008B060u)();
    reinterpret_cast<void (*)(uint32_t)>(0x800CD878u)(arg);
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
    return 1;
}

// Original 0x800BF46C: calls func_800BE498 and func_800C036C; then, when the small-data word at 0x80259704
// and the word at 0x80254B48 are both nonzero, calls func_800C27AC and, if it returns nonzero, func_800BF340,
// and finally calls func_800C0368. The small-data word is read through r13 in the original; the candidate
// uses its absolute address, which the verifier aligns with r13.
void func_800BF46C(void) {
    reinterpret_cast<void (*)(void)>(0x800BE498u)();
    reinterpret_cast<void (*)(void)>(0x800C036Cu)();
    if (*reinterpret_cast<volatile uint32_t *>(0x80259704u) != 0 &&
        *reinterpret_cast<volatile uint32_t *>(0x80254B48u) != 0) {
        if (reinterpret_cast<int32_t (*)(void)>(0x800C27ACu)() != 0) {
            reinterpret_cast<void (*)(void)>(0x800BF340u)();
        }
        reinterpret_cast<void (*)(void)>(0x800C0368u)();
    }
}

// Original 0x800CCDA0: with interrupts disabled (0x8008B060), stores the high halfword of the argument to
// object+0x1AA and its low halfword to object+0x1AC, sets bit 0x4000 in the word at object+0x1C, then restores
// the interrupt state (0x8008B088).
void func_800CCDA0(uint32_t object, uint32_t value) {
    const int32_t saved = reinterpret_cast<int32_t (*)(void)>(0x8008B060u)();
    *reinterpret_cast<volatile uint16_t *>(object + 0x1AAu) = static_cast<uint16_t>(value >> 16);
    *reinterpret_cast<volatile uint16_t *>(object + 0x1ACu) = static_cast<uint16_t>(value);
    *reinterpret_cast<volatile uint32_t *>(object + 0x1Cu) |= 0x4000u;
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
}

// Original 0x800CCB28: with interrupts disabled, stores the argument's low halfword to object+0x146, sets bit
// 0x4 in the word at object+0x1C, and sets the word at object+0x20 to 1 when that low halfword is zero.
void func_800CCB28(uint32_t object, uint32_t value) {
    const int32_t saved = reinterpret_cast<int32_t (*)(void)>(0x8008B060u)();
    *reinterpret_cast<volatile uint16_t *>(object + 0x146u) = static_cast<uint16_t>(value);
    *reinterpret_cast<volatile uint32_t *>(object + 0x1Cu) |= 0x4u;
    if (static_cast<uint16_t>(value) == 0) {
        *reinterpret_cast<volatile uint32_t *>(object + 0x20u) = 1u;
    }
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
}

// Original 0x800CCF84: with interrupts disabled, copies three halfwords from source[0..2] to object+0x1EC..0x1F0,
// then sets bit 0x100000 in the word at object+0x1C and restores the interrupt state.
void func_800CCF84(uint32_t object, uint32_t source) {
    const int32_t saved = reinterpret_cast<int32_t (*)(void)>(0x8008B060u)();
    for (uint32_t i = 0; i < 3; ++i) {
        const uint16_t half = *reinterpret_cast<volatile uint16_t *>(source + 2u * i);
        *reinterpret_cast<volatile uint16_t *>(object + 0x1ECu + 2u * i) = half;
    }
    *reinterpret_cast<volatile uint32_t *>(object + 0x1Cu) |= 0x100000u;
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
}

typedef int32_t (*FiveFloatCalleeFn)(uint32_t object, float f1, float f2, float f3, float f4, float f5);

// Original 0x800CD99C: with interrupts disabled, clears the byte at object+0x13C, calls func_800CD048 with the
// object and the floats at +0x140, +0x148, +0x144, +0x14C, +0x150 (in f1..f5), restores the interrupt state,
// and returns the callee's result.
int32_t func_800CD99C(uint32_t object) {
    const int32_t saved = reinterpret_cast<int32_t (*)(void)>(0x8008B060u)();
    *reinterpret_cast<volatile uint8_t *>(object + 0x13Cu) = 0;
    const float f1 = *reinterpret_cast<volatile float *>(object + 0x140u);
    const float f2 = *reinterpret_cast<volatile float *>(object + 0x148u);
    const float f3 = *reinterpret_cast<volatile float *>(object + 0x144u);
    const float f4 = *reinterpret_cast<volatile float *>(object + 0x14Cu);
    const float f5 = *reinterpret_cast<volatile float *>(object + 0x150u);
    const int32_t result = reinterpret_cast<FiveFloatCalleeFn>(0x800CD048u)(object, f1, f2, f3, f4, f5);
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
    return result;
}

typedef int32_t (*PartitionFn)(int32_t low, int32_t high);

// Original 0x800BBFE0: a recursive range routine. Returns when low >= high (signed). Otherwise calls the
// partition func_800BCD94 (0x800BCD94) with (low, high), stores its result to the word at 0x801F92A4, recurses
// on (low, result - 1), then recurses on (word + 1, high), reading the word again after the first recursion.
void func_800BBFE0(int32_t low, int32_t high) {
    if (low >= high) {
        return;
    }
    const int32_t pivot = reinterpret_cast<PartitionFn>(0x800BCD94u)(low, high);
    *reinterpret_cast<volatile int32_t *>(0x801F92A4u) = pivot;
    func_800BBFE0(low, pivot - 1);
    func_800BBFE0(*reinterpret_cast<volatile int32_t *>(0x801F92A4u) + 1, high);
}

// Original 0x800C5A8C: when the object pointer is non-null, stores ((int32)(float)(signed value * K)) << 16 to
// object+0x5C, where K is the float at 0x800F9A40. The conversion follows fctiwz semantics: truncation toward
// zero, with out-of-range values and NaN producing 0x80000000.
void func_800C5A8C(uint32_t object, uint32_t value) {
    if (object == 0) {
        return;
    }
    const float scale = *reinterpret_cast<volatile float *>(0x800F9A40u);
    const float scaled = static_cast<float>(static_cast<int32_t>(value)) * scale;
    int32_t truncated;
    if (scaled != scaled || scaled >= 2147483648.0f || scaled < -2147483648.0f) {
        truncated = static_cast<int32_t>(0x80000000u);
    } else {
        truncated = static_cast<int32_t>(scaled);
    }
    *reinterpret_cast<volatile uint32_t *>(object + 0x5Cu) = static_cast<uint32_t>(truncated) << 16;
}

// Original 0x800CCC34: with interrupts disabled, stores the low halfwords of the two arguments to object+0x178 and
// object+0x17A, sets bit 0x40 in the word at object+0x1C, and restores the interrupt state.
void func_800CCC34(uint32_t object, uint32_t first, uint32_t second) {
    const int32_t saved = reinterpret_cast<int32_t (*)(void)>(0x8008B060u)();
    *reinterpret_cast<volatile uint16_t *>(object + 0x178u) = static_cast<uint16_t>(first);
    *reinterpret_cast<volatile uint16_t *>(object + 0x17Au) = static_cast<uint16_t>(second);
    *reinterpret_cast<volatile uint32_t *>(object + 0x1Cu) |= 0x40u;
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
}

// Original 0x800BF340: reads the small-data count at 0x80259700. Zero: clears the small-data word at 0x80259704.
// Otherwise reads the table entry at 0x80255078 + 0x304 + (count - 1) * 0x338; a null entry calls func_800BF728,
// a nonnull entry calls func_800BD340. The small-data words are addressed through r13 in the original.
void func_800BF340(void) {
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x80259700u);
    if (count == 0) {
        *reinterpret_cast<volatile uint32_t *>(0x80259704u) = 0;
        return;
    }
    const uint32_t entry_offset = (count - 1u) * 0x338u;
    const uint32_t entry = *reinterpret_cast<volatile uint32_t *>(0x80255078u + 0x304u + entry_offset);
    if (entry == 0) {
        reinterpret_cast<void (*)(void)>(0x800BF728u)();
    } else {
        reinterpret_cast<void (*)(void)>(0x800BD340u)();
    }
}

typedef void (*StructCalleeFn)(void *record);

// Original 0x800826D0: builds a 24-byte local record {arg, (uninitialized), 0x7FFFFFFF, 0x0208 halfword, arg,
// 0x7FFFFFFF}, passes its address to func_80083524 (0x80083524), then clears the byte at the address held in the
// record's first word (which the callee may have changed). The original also copies the small-data word at
// 0x802594CC into a frame slot outside the record; that copy has no observable effect and is not modeled.
void func_800826D0(uint32_t arg) {
    struct {
        uint32_t first;
        uint32_t unused;
        uint32_t limit;
        uint16_t count;
        uint16_t pad;
        uint32_t second;
        uint32_t limit2;
    } record;
    record.first = arg;
    record.limit = 0x7FFFFFFFu;
    record.count = 0x0208u;
    record.second = arg;
    record.limit2 = 0x7FFFFFFFu;
    reinterpret_cast<StructCalleeFn>(0x80083524u)(&record);
    *reinterpret_cast<volatile uint8_t *>(record.first) = 0;
}

typedef void (*DeviceVoidFn)(void);
typedef int32_t (*DeviceStatusFn)(void);
typedef void (*DeviceArgFn)(int32_t argument);

// Original 0x8007FBFC: func_8007FAB4; wait while func_8007FB1C returns 0; then loop (func_8007FAE0 and
// func_8007FB1C) while the status is 0xFF; then func_8007FAE0 and func_8007FB5C(2). The device routines are
// addressed absolutely and intercepted by the verifier.
void func_8007FBFC(void) {
    reinterpret_cast<DeviceVoidFn>(0x8007FAB4u)();
    while (reinterpret_cast<DeviceStatusFn>(0x8007FB1Cu)() == 0) {
    }
    for (;;) {
        reinterpret_cast<DeviceVoidFn>(0x8007FAE0u)();
        if (reinterpret_cast<DeviceStatusFn>(0x8007FB1Cu)() != 0xFF) {
            break;
        }
    }
    reinterpret_cast<DeviceVoidFn>(0x8007FAE0u)();
    reinterpret_cast<DeviceArgFn>(0x8007FB5Cu)(2);
}

// Original 0x800A3AD8: the card-block table is at CARD_BLOCK_TABLE (0x801EF950, decoded from the lis/addi pair);
// block = table + index * 0x110. A zero first word returns -3. Otherwise stores the argument-derived fields at
// block+0xD4 (a7), block+0xAC (a5 >> 7), block+0xB0 (a4) and block+0xB4 (a6), then returns
// func_8009E0C4(index, 0x800A39FC).
int32_t func_800A3AD8(int32_t index, uint32_t a4, uint32_t a5, uint32_t a6, uint32_t a7) {
    const uint32_t block = 0x801EF950u + static_cast<uint32_t>(index * 0x110);
    if (*reinterpret_cast<volatile uint32_t *>(block) == 0) {
        return -3;
    }
    *reinterpret_cast<volatile uint32_t *>(block + 0xD4u) = a7;
    *reinterpret_cast<volatile uint32_t *>(block + 0xACu) = a5 >> 7;
    *reinterpret_cast<volatile uint32_t *>(block + 0xB0u) = a4;
    *reinterpret_cast<volatile uint32_t *>(block + 0xB4u) = a6;
    return reinterpret_cast<int32_t (*)(int32_t, uint32_t)>(0x8009E0C4u)(index, 0x800A39FCu);
}

typedef void *(*PsrMallocFn)(uint32_t size, uint32_t align, uint32_t flags);
typedef void *(*MemsetFn32)(void *destination, int value, uint32_t size);

// Original 0x800B28F4: allocates count*8 bytes (stored to 0x801886A8) and count*4 bytes (stored to 0x801886AC) with
// PSR_Malloc (0x800B9E80, alignment 0x10, flags 0). The count word at 0x801888EC is re-read before the second allocation.
void func_800B28F4(void) {
    uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x801888ECu);
    const uint32_t first = reinterpret_cast<uint32_t>(reinterpret_cast<PsrMallocFn>(0x800B9E80u)(count << 3, 0x10u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x801886A8u) = first;
    count = *reinterpret_cast<volatile uint32_t *>(0x801888ECu);
    const uint32_t second = reinterpret_cast<uint32_t>(reinterpret_cast<PsrMallocFn>(0x800B9E80u)(count << 2, 0x10u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x801886ACu) = second;
}

// Original 0x800B5A90: clears the word at 0x80188734, allocates count*0xF8 bytes with alignment 0x20 (PSR_Malloc at
// 0x800B9E80) and stores the pointer to 0x80188738, then clears count*0xF8 bytes at that pointer with the SDK
// memset (0x80082874). The count word at 0x801888D0 is re-read before the memset.
void func_800B5A90(void) {
    *reinterpret_cast<volatile uint32_t *>(0x80188734u) = 0;
    uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x801888D0u);
    void *block = reinterpret_cast<PsrMallocFn>(0x800B9E80u)(count * 0xF8u, 0x20u, 0u);
    *reinterpret_cast<volatile uint32_t *>(0x80188738u) = reinterpret_cast<uint32_t>(block);
    count = *reinterpret_cast<volatile uint32_t *>(0x801888D0u);
    reinterpret_cast<MemsetFn32>(0x80082874u)(block, 0, count * 0xF8u);
}

typedef void (*TwoArgDeviceFn)(uint32_t a, uint32_t b);
typedef void (*OneArgDeviceFn)(uint32_t a);

// Original 0x800AE1CC: when word 0 of the object is nonzero, computes diff = word[3] - word[0]; if diff > 0x80
// (unsigned) calls func_800C6FC8(word[0], diff), else calls func_800ACF24(word[0], diff). Then, when flags bit 0
// is set, calls func_800C6FC8(object).
void func_800AE1CC(uint32_t object, uint32_t flags) {
    volatile uint32_t *words = reinterpret_cast<volatile uint32_t *>(object);
    if (words[0] != 0) {
        const uint32_t diff = words[3] - words[0];
        if (diff > 0x80u) {
            reinterpret_cast<TwoArgDeviceFn>(0x800C6FC8u)(words[0], diff);
        } else {
            reinterpret_cast<TwoArgDeviceFn>(0x800ACF24u)(words[0], diff);
        }
    }
    if ((flags & 1u) != 0) {
        reinterpret_cast<OneArgDeviceFn>(0x800C6FC8u)(object);
    }
}

// Original 0x800CCBD0: with interrupts disabled, stores halfword 1 at object+0x16E, zero halfwords at +0x17A, +0x178,
// +0x176 and +0x174, clears bit 0x40 and sets bit 0x20 in the word at object+0x1C, then restores the interrupt state.
void func_800CCBD0(uint32_t object) {
    const int32_t saved = reinterpret_cast<int32_t (*)(void)>(0x8008B060u)();
    *reinterpret_cast<volatile uint16_t *>(object + 0x16Eu) = 1;
    *reinterpret_cast<volatile uint16_t *>(object + 0x17Au) = 0;
    *reinterpret_cast<volatile uint16_t *>(object + 0x178u) = 0;
    *reinterpret_cast<volatile uint16_t *>(object + 0x176u) = 0;
    *reinterpret_cast<volatile uint16_t *>(object + 0x174u) = 0;
    *reinterpret_cast<volatile uint32_t *>(object + 0x1Cu) &= ~0x40u;
    *reinterpret_cast<volatile uint32_t *>(object + 0x1Cu) |= 0x20u;
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
}

typedef void (*ReportFn)(uint32_t code);

// Original 0x800B5B04: when the counter at 0x80188734 is below the count at 0x801888D0, zeroes the halfword at +4 of
// the entry base(0x80188738) + counter * 0xF8, stores counter + 1, and returns the entry. Otherwise calls
// func_800B9E08(0x13) and returns the base pointer.
uint32_t func_800B5B04(void) {
    const uint32_t counter = *reinterpret_cast<volatile uint32_t *>(0x80188734u);
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x801888D0u);
    if (counter < count) {
        const uint32_t base = *reinterpret_cast<volatile uint32_t *>(0x80188738u);
        const uint32_t entry = base + counter * 0xF8u;
        *reinterpret_cast<volatile uint16_t *>(entry + 4u) = 0;
        *reinterpret_cast<volatile uint32_t *>(0x80188734u) = counter + 1u;
        return entry;
    }
    reinterpret_cast<ReportFn>(0x800B9E08u)(0x13u);
    return *reinterpret_cast<volatile uint32_t *>(0x80188738u);
}

// Original 0x800ABDEC: with interrupts disabled, unmasks interrupt bit 0x40 (__OSUnmaskInterrupts at 0x8008B4B0) when
// the argument is nonzero and masks it (__OSMaskInterrupts at 0x8008B428) otherwise. The pointer stored in the
// small-data word at 0x802596A8 addresses a word that receives the argument; the previous value is returned after
// the interrupt state is restored.
uint32_t func_800ABDEC(uint32_t value) {
    const int32_t saved = reinterpret_cast<int32_t (*)(void)>(0x8008B060u)();
    if (value != 0) {
        reinterpret_cast<void (*)(uint32_t)>(0x8008B4B0u)(0x40u);
    } else {
        reinterpret_cast<void (*)(uint32_t)>(0x8008B428u)(0x40u);
    }
    volatile uint32_t *slot = *reinterpret_cast<volatile uint32_t *const *>(0x802596A8u);
    const uint32_t previous = *slot;
    *slot = value;
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
    return previous;
}

// Original 0x800AD25C: when the size argument is nonzero, base = size > 0x80 (unsigned) ? func_800C6F38(size)
// : func_800AD198(size); stores base to object+0 and +4 and base + size to object+0xC. When the size is zero, calls
// func_800AD234(object).
void func_800AD25C(uint32_t *object, uint32_t size) {
    if (size != 0) {
        const uint32_t base = (size > 0x80u)
            ? reinterpret_cast<uint32_t (*)(uint32_t)>(0x800C6F38u)(size)
            : reinterpret_cast<uint32_t (*)(uint32_t)>(0x800AD198u)(size);
        object[0] = base;
        object[3] = base + size;
        object[1] = base;
    } else {
        reinterpret_cast<void (*)(uint32_t *)>(0x800AD234u)(object);
    }
}

// Original 0x800BF39C: with a zero argument, returns 1 when the small-data word at 0x80259704 is zero, else 0. With a
// nonzero argument, loops while that word is nonzero: when the word at 0x80254B48 is nonzero and func_800C27AC returns
// nonzero, calls func_800BF340; then calls func_800C0368. Returns 1 when the loop ends.
uint32_t func_800BF39C(uint32_t argument) {
    if (argument == 0) {
        return *reinterpret_cast<volatile uint32_t *>(0x80259704u) == 0 ? 1u : 0u;
    }
    while (*reinterpret_cast<volatile uint32_t *>(0x80259704u) != 0) {
        if (*reinterpret_cast<volatile uint32_t *>(0x80254B48u) != 0 &&
            reinterpret_cast<int32_t (*)(void)>(0x800C27ACu)() != 0) {
            reinterpret_cast<void (*)(void)>(0x800BF340u)();
        }
        reinterpret_cast<void (*)(void)>(0x800C0368u)();
    }
    return 1u;
}

// Original 0x800C21D4: two calls to func_800CCF84 (0x800CCF84). Each passes the object pointer read through the
// pointer at 0x80204970+0xB4 (or +0xB8), offset +4, and a stack record {byte at +0xC4 (or +0xC8), 0, 0}.
void func_800C21D4(void) {
    const uintptr_t block = 0x80204970u;
    const uint32_t first_pointer = *reinterpret_cast<volatile uint32_t *>(block + 0xB4u);
    const uint32_t second_pointer = *reinterpret_cast<volatile uint32_t *>(block + 0xB8u);
    uint16_t record[3] = {0, 0, 0};
    record[0] = *reinterpret_cast<volatile uint8_t *>(block + 0xC4u);
    reinterpret_cast<void (*)(uint32_t, uint16_t *)>(0x800CCF84u)(
        *reinterpret_cast<volatile uint32_t *>(first_pointer + 4u), record);
    record[0] = *reinterpret_cast<volatile uint8_t *>(block + 0xC8u);
    record[1] = 0;
    record[2] = 0;
    reinterpret_cast<void (*)(uint32_t, uint16_t *)>(0x800CCF84u)(
        *reinterpret_cast<volatile uint32_t *>(second_pointer + 4u), record);
}

typedef char *(*StrcpyFn)(char *destination, const char *source);

// Original 0x800C29DC: copies the source string into the buffer at 0x80204B60 with the SDK strcpy (0x800C2A08 call),
// then stores the second argument to 0x8025978C, the third to 0x8025976C, the fourth to 0x80259D84, and 1 to
// 0x80259770. The small-data words are addressed through r13 in the original; the candidate uses absolute addresses.
void func_800C29DC(const char *source, uint32_t a, uint32_t b, uint32_t c) {
    reinterpret_cast<StrcpyFn>(0x80082AD4u)(reinterpret_cast<char *>(0x80204B60u), source);
    *reinterpret_cast<volatile uint32_t *>(0x8025976Cu) = b;
    *reinterpret_cast<volatile uint32_t *>(0x8025978Cu) = a;
    *reinterpret_cast<volatile uint32_t *>(0x80259D84u) = c;
    *reinterpret_cast<volatile uint32_t *>(0x80259770u) = 1u;
}

// Original 0x8007FC4C: the handshake of func_8007FBFC without its init call: func_8007FAE0, a wait for a nonzero
// func_8007FB1C status, a loop while the status is 0xFF, func_8007FAE0, then the register writes at 0xCC00682C
// (a), 0xCC006830 (b), 0xCC006834 (3) and a set of bits 0xC in the word at 0xCC006828. The hardware writes are
// modeled as plain memory in verification; their hardware effect is not modeled.
void func_8007FC4C(uint32_t a, uint32_t b) {
    reinterpret_cast<DeviceVoidFn>(0x8007FAE0u)();
    while (reinterpret_cast<DeviceStatusFn>(0x8007FB1Cu)() == 0) {
    }
    for (;;) {
        reinterpret_cast<DeviceVoidFn>(0x8007FAE0u)();
        if (reinterpret_cast<DeviceStatusFn>(0x8007FB1Cu)() != 0xFF) {
            break;
        }
    }
    reinterpret_cast<DeviceVoidFn>(0x8007FAE0u)();
    *reinterpret_cast<volatile uint32_t *>(0xCC00682Cu) = a;
    *reinterpret_cast<volatile uint32_t *>(0xCC006830u) = b;
    *reinterpret_cast<volatile uint32_t *>(0xCC006834u) = 3u;
    *reinterpret_cast<volatile uint32_t *>(0xCC006828u) |= 0xCu;
}

// Original 0x80080824: disables interrupts (OSDisableInterrupts at 0x8008B060), installs the handler at 0x800806E8
// for interrupt 0x10 (__OSSetInterruptHandler at 0x8008B0AC), unmasks 0x8000 (__OSUnmaskInterrupts at 0x8008B4B0),
// sets bit 0x8 then clears bit 0x4 of the word at 0xCC006828, and restores the saved interrupt state (0x8008B088).
void func_80080824(void) {
    const int32_t saved = reinterpret_cast<int32_t (*)(void)>(0x8008B060u)();
    reinterpret_cast<void (*)(int32_t, const void *)>(0x8008B0ACu)(0x10, reinterpret_cast<const void *>(0x800806E8u));
    reinterpret_cast<void (*)(uint32_t)>(0x8008B4B0u)(0x8000u);
    *reinterpret_cast<volatile uint32_t *>(0xCC006828u) |= 0x8u;
    *reinterpret_cast<volatile uint32_t *>(0xCC006828u) &= ~0x4u;
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
}

// Original 0x8008E980: while object+0x2F4 holds a waiter, unlinks it (the successor's +0x14 back pointer is cleared,
// or object+0x2F8 is cleared at the tail), stores the successor as the new head, clears the waiter's +0xC and +0x8
// fields, and wakes it with OSWakeupThread (0x8008DEAC).
void func_8008E980(uint32_t object) {
    uint32_t node = *reinterpret_cast<volatile uint32_t *>(object + 0x2F4u);
    while (node != 0) {
        const uint32_t next = *reinterpret_cast<volatile uint32_t *>(node + 0x10u);
        if (next == 0) {
            *reinterpret_cast<volatile uint32_t *>(object + 0x2F8u) = 0;
        } else {
            *reinterpret_cast<volatile uint32_t *>(next + 0x14u) = 0;
        }
        *reinterpret_cast<volatile uint32_t *>(object + 0x2F4u) = next;
        *reinterpret_cast<volatile uint32_t *>(node + 0xCu) = 0;
        *reinterpret_cast<volatile uint32_t *>(node + 0x8u) = 0;
        reinterpret_cast<void (*)(uint32_t)>(0x8008DEACu)(node);
        node = *reinterpret_cast<volatile uint32_t *>(object + 0x2F4u);
    }
}

// Original 0x800B23F8: bump allocator. Rounds the size up to 32 bytes and advances the pointer at 0x80188668 (limit at
// 0x80188664); on overflow reports code 0x11 through 0x800B9E08 and returns 0. On success it writes the 16-bit counter
// at 0x8018866C to *out, increments that counter, and returns the previous pointer.
uint32_t func_800B23F8(uint32_t size, uint32_t out) {
    const uint32_t base = *reinterpret_cast<volatile uint32_t *>(0x80188668u);
    const uint32_t limit = *reinterpret_cast<volatile uint32_t *>(0x80188664u);
    const uint32_t next = base + ((size + 0x1Fu) & ~0x1Fu);
    if (next > limit) {
        reinterpret_cast<void (*)(int32_t)>(0x800B9E08u)(0x11);
        return 0;
    }
    *reinterpret_cast<volatile uint32_t *>(0x80188668u) = next;
    *reinterpret_cast<volatile uint16_t *>(out) = *reinterpret_cast<volatile uint16_t *>(0x8018866Cu);
    *reinterpret_cast<volatile uint16_t *>(0x8018866Cu) = static_cast<uint16_t>(*reinterpret_cast<volatile uint16_t *>(0x8018866Cu) + 1u);
    return base;
}

// Original 0x800B2384: allocates 32-byte-aligned storage of the size at 0x80188884+0x44 with PSR_Malloc, stores the
// pointer to 0x80188660, clears it with the SDK memset (0x80082874), calls func_800B2310, clears 0x80188670, and clears
// the 0x200-byte block at 0x801F031C. The size is re-read before the memset.
void func_800B2384(void) {
    const uint32_t first = reinterpret_cast<uint32_t>(reinterpret_cast<PsrMallocFn>(0x800B9E80u)(
        *reinterpret_cast<volatile uint32_t *>(0x80188884u + 0x44u), 0x20u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x80188660u) = first;
    reinterpret_cast<MemsetFn>(0x80082874u)(reinterpret_cast<void *>(first), 0,
        *reinterpret_cast<volatile uint32_t *>(0x80188884u + 0x44u));
    reinterpret_cast<VoidFn>(0x800B2310u)();
    *reinterpret_cast<volatile uint32_t *>(0x80188670u) = 0;
    reinterpret_cast<MemsetFn>(0x80082874u)(reinterpret_cast<void *>(0x801F031Cu), 0, 0x200u);
}

// Original 0x800B2570: calls func_800B9AF8(0), then, when the halfword at 0x80188876 is nonzero, clears the first halfword
// of each 12-byte entry of the table at 0x80188690 (count at 0x8018867C) whose nonzero value is not greater than that
// halfword.
void func_800B2570(void) {
    reinterpret_cast<void (*)(uint32_t)>(0x800B9AF8u)(0u);
    const uint32_t threshold = *reinterpret_cast<volatile uint16_t *>(0x80188876u);
    if (threshold == 0) {
        return;
    }
    const int32_t count = *reinterpret_cast<volatile int32_t *>(0x8018867Cu);
    const uint32_t table = *reinterpret_cast<volatile uint32_t *>(0x80188690u);
    for (int32_t i = 0; i < count; ++i) {
        volatile uint16_t *entry = reinterpret_cast<volatile uint16_t *>(table + 12u * static_cast<uint32_t>(i));
        const uint16_t value = *entry;
        if (value != 0 && threshold >= value) {
            *entry = 0;
        }
    }
}

// Original 0x800BB914: walks the 32-byte entries at the pointer in the global block at 0x801F7D64 (count at +0x20).
// While an entry's flag byte at +0x1F is zero, calls func_800BAF00 with the index and retries the same index (the
// index is decremented and then incremented at the loop tail).
void func_800BB914(void) {
    uint32_t index = 0;
    if (index >= *reinterpret_cast<volatile uint32_t *>(0x801F7D84u)) {
        return;
    }
    for (;;) {
        const uint32_t base = *reinterpret_cast<volatile uint32_t *>(0x801F7D80u);
        if (*reinterpret_cast<volatile uint8_t *>(base + (index << 5) + 0x1Fu) == 0) {
            reinterpret_cast<void (*)(uint32_t)>(0x800BAF00u)(index & 0xFFFFu);
            index -= 1u;
        }
        index += 1u;
        if (index >= *reinterpret_cast<volatile uint32_t *>(0x801F7D84u)) {
            break;
        }
    }
}

// Original 0x8008EB28: walks the list at object+0x2F4. Every node's +0x8 field must equal the object and
// func_8008E9F0(node) must return nonzero; otherwise returns 0. Returns 1 when the list ends.
uint32_t func_8008EB28(uint32_t object) {
    uint32_t node = *reinterpret_cast<volatile uint32_t *>(object + 0x2F4u);
    while (node != 0) {
        if (*reinterpret_cast<volatile uint32_t *>(node + 0x8u) != object) {
            return 0;
        }
        if (reinterpret_cast<int32_t (*)(uint32_t)>(0x8008E9F0u)(node) == 0) {
            return 0;
        }
        node = *reinterpret_cast<volatile uint32_t *>(node + 0x10u);
    }
    return 1;
}

// Original 0x800B3F54: memsets 0x801F7940 (32 bytes, 0xFF) with the SDK memset (0x80082874), flushes that range
// (DCFlushRange at 0x80089D20), initializes the texture object at 0x801F7960 from it with 4x4 format 4 and zero wrap
// (GXInitTexObj at 0x800A7350), and sets 0x801886C0 to 1.
void func_800B3F54(void) {
    reinterpret_cast<MemsetFn>(0x80082874u)(reinterpret_cast<void *>(0x801F7940u), 0xFF, 0x20u);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x80089D20u)(reinterpret_cast<void *>(0x801F7940u), 0x20u);
    reinterpret_cast<void (*)(void *, void *, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A7350u)(
        reinterpret_cast<void *>(0x801F7960u), reinterpret_cast<void *>(0x801F7940u), 4u, 4u, 4u, 0u, 0u, 0u);
    *reinterpret_cast<volatile uint32_t *>(0x801886C0u) = 1u;
}

// Original 0x800A3528 (InitCallback): selects the __CARDBlock sub-block at 0x801EF950, or 0x801EFA60 when the
// argument is not 0x801EF980, reads the word at +0x80, then sends the sentinel 0xFF000000 and that word over the DSP
// mailbox (DSPSendMailToDSP at 0x800D09B8), each followed by polling DSPCheckMailToDSP (0x800D0980) until it returns 0.
void InitCallback(uint32_t argument) {
    const uint32_t block = (argument == 0x801EF980u) ? 0x801EF950u : 0x801EFA60u;
    const uint32_t value = *reinterpret_cast<volatile uint32_t *>(block + 0x80u);
    reinterpret_cast<void (*)(uint32_t)>(0x800D09B8u)(0xFF000000u);
    while (reinterpret_cast<uint32_t (*)(void)>(0x800D0980u)() != 0) {
    }
    reinterpret_cast<void (*)(uint32_t)>(0x800D09B8u)(value);
    while (reinterpret_cast<uint32_t (*)(void)>(0x800D0980u)() != 0) {
    }
}

// Original 0x800BF7DC: when the argument is zero, calls func_800BF4C4 (0x800BF4C4) with 0x800F8C50; otherwise calls
// 0x800C10B0 (when the word at 0x80254B40 is nonzero) or 0x800C10D0 with the word at 0x80254B64 and the address
// 0x80254940, then sets the word at 0x80254B48 to 1. Finally calls func_800BF340 (0x800BF340).
void func_800BF7DC(uint32_t argument) {
    if (argument == 0) {
        reinterpret_cast<void (*)(uint32_t)>(0x800BF4C4u)(0x800F8C50u);
    } else {
        const uint32_t base = 0x80254840u;
        if (*reinterpret_cast<volatile uint32_t *>(base + 0x300u) != 0) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C10B0u)(
                *reinterpret_cast<volatile uint32_t *>(base + 0x324u), base + 0x100u);
        } else {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C10D0u)(
                *reinterpret_cast<volatile uint32_t *>(base + 0x324u), base + 0x100u);
        }
        *reinterpret_cast<volatile uint32_t *>(base + 0x308u) = 1u;
    }
    reinterpret_cast<VoidFn>(0x800BF340u)();
}

// Original 0x800B4048: clears 0x801886BC, allocates count*0x4C bytes (count at 0x801888E8) with PSR_Malloc (alignment
// 0x10), stores the pointer to 0x801886B8, clears the block with the SDK memset (0x80082874), calls func_800B3F54 when
// the word at 0x801886C0 is zero, and finally calls func_800B4018 (0x800B4018).
void func_800B4048(void) {
    *reinterpret_cast<volatile uint32_t *>(0x801886BCu) = 0u;
    const uint32_t first = reinterpret_cast<uint32_t>(reinterpret_cast<PsrMallocFn>(0x800B9E80u)(
        *reinterpret_cast<volatile uint32_t *>(0x80188884u + 0x64u) * 0x4Cu, 0x10u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x801886B8u) = first;
    reinterpret_cast<MemsetFn>(0x80082874u)(reinterpret_cast<void *>(first), 0,
        *reinterpret_cast<volatile uint32_t *>(0x80188884u + 0x64u) * 0x4Cu);
    if (*reinterpret_cast<volatile uint32_t *>(0x801886C0u) == 0) {
        reinterpret_cast<VoidFn>(0x800B3F54u)();
    }
    reinterpret_cast<VoidFn>(0x800B4018u)();
}

// Original 0x800898C4: unlinks the node at argument-0x20 from the list in the 12-byte entry at index (table pointer at
// 0x802599E8; entry+4 is the head, entry+8 the tail), updates the neighbouring links, and stores
// func_8008971C(entry+4) back into entry+4.
void func_800898C4(uint32_t index, uint32_t argument) {
    const uint32_t node = argument - 0x20u;
    const uint32_t entry = *reinterpret_cast<volatile uint32_t *>(0x802599E8u) + index * 12u;
    const uint32_t prev = *reinterpret_cast<volatile uint32_t *>(node + 4u);
    uint32_t tail = *reinterpret_cast<volatile uint32_t *>(entry + 8u);
    if (prev != 0) {
        *reinterpret_cast<volatile uint32_t *>(prev) = *reinterpret_cast<volatile uint32_t *>(node);
    }
    const uint32_t next = *reinterpret_cast<volatile uint32_t *>(node);
    if (next != 0) {
        *reinterpret_cast<volatile uint32_t *>(next + 4u) = *reinterpret_cast<volatile uint32_t *>(node + 4u);
    } else {
        tail = *reinterpret_cast<volatile uint32_t *>(node + 4u);
    }
    *reinterpret_cast<volatile uint32_t *>(entry + 8u) = tail;
    *reinterpret_cast<volatile uint32_t *>(entry + 4u) = reinterpret_cast<uint32_t (*)(uint32_t)>(0x8008971Cu)(
        *reinterpret_cast<volatile uint32_t *>(entry + 4u));
}

// Original 0x80080D8C: when the word at 0x80183D00 equals 0xFFFF8000, resets the globals at 0x801ED400, 0x801ED404,
// 0x801ED40C, 0x801ED3C0 (words) and 0x801ED410, 0x801ED411 (bytes = 1), calls func_800808B4 (0x800808B4), and
// installs the exception handler 0x80080A44 for vector 2 (__OSSetExceptionHandler at 0x80088E08).
void func_80080D8C(void) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80183D00u) != 0xFFFF8000u) {
        return;
    }
    *reinterpret_cast<volatile uint32_t *>(0x801ED400u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0x801ED404u) = 0xFFFFFFFFu;
    *reinterpret_cast<volatile uint32_t *>(0x801ED40Cu) = 0u;
    *reinterpret_cast<volatile uint8_t *>(0x801ED410u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(0x801ED3C0u) = 0u;
    *reinterpret_cast<volatile uint8_t *>(0x801ED411u) = 1u;
    reinterpret_cast<VoidFn>(0x800808B4u)();
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80088E08u)(2u, 0x80080A44u);
}

// Original 0x800BF25C: with the counter at 0x80259700 (through r13), returns 0x80255078 + counter*0x338 and increments
// the counter; when the counter equals 15, calls func_800BF4C4 with 0x800F8A48 and returns 0.
uint32_t func_800BF25C(void) {
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x80259700u);
    if (count == 0xFu) {
        reinterpret_cast<void (*)(uint32_t)>(0x800BF4C4u)(0x800F8A48u);
        return 0;
    }
    *reinterpret_cast<volatile uint32_t *>(0x80259700u) = count + 1u;
    return 0x80255078u + count * 0x338u;
}

// Original 0x800ABFD0: clears the 24-byte block at 0x801F01C0 with the SDK memset (0x80082874), then writes zero to the
// MMIO words at 0xCC006828 and 0xCC00643C.
void func_800ABFD0(void) {
    reinterpret_cast<MemsetFn>(0x80082874u)(reinterpret_cast<void *>(0x801F01C0u), 0, 0x18u);
    *reinterpret_cast<volatile uint32_t *>(0xCC006828u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0xCC00643Cu) = 0u;
}

// Original 0x8008BCB0: disables interrupts (OSDisableInterrupts at 0x8008B060; the result is not restored), clears the
// halfword at 0xCC002002, calls ICFlashInvalidate (0x80089E0C), then calls func_8008BC40 with argument << 3.
void func_8008BCB0(uint32_t argument) {
    reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    *reinterpret_cast<volatile uint16_t *>(0xCC002002u) = 0u;
    reinterpret_cast<VoidFn>(0x80089E0Cu)();
    reinterpret_cast<void (*)(uint32_t)>(0x8008BC40u)(argument << 3);
}

// Original 0x80088FC0 (fun_80088FC0): if the exception handler for vector 8 (__OSGetExceptionHandler at 0x80088E24) is not
// DecrementerExceptionHandler (0x8008962C), clears the words at 0x802599E0 and 0x802599E4, installs
// DecrementerExceptionHandler for vector 8 (__OSSetExceptionHandler at 0x80088E08), and registers the reset function
// 0x801845A0 (OSRegisterResetFunction at 0x8008BBBC).
void fun_80088FC0(void) {
    const uint32_t handler = reinterpret_cast<uint32_t (*)(uint32_t)>(0x80088E24u)(8u);
    if (handler != 0x8008962Cu) {
        *reinterpret_cast<volatile uint32_t *>(0x802599E4u) = 0u;
        *reinterpret_cast<volatile uint32_t *>(0x802599E0u) = 0u;
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80088E08u)(8u, 0x8008962Cu);
        reinterpret_cast<void (*)(uint32_t)>(0x8008BBBCu)(0x801845A0u);
    }
}

// Original 0x800C9F28: the halfword at 0x80259880 (through r13) is returned unchanged when it is 0 or 1. Otherwise, when
// the word at 0x800000CC is zero, it is set to 1 if bit 0x2 of the halfword at 0xCC00206E is set, and to 0 otherwise;
// when the word is nonzero it is set to 0. The stored halfword is returned.
uint32_t func_800C9F28(void) {
    const uint32_t state = *reinterpret_cast<volatile uint16_t *>(0x80259880u);
    if (state <= 1u) {
        return state;
    }
    if (*reinterpret_cast<volatile int32_t *>(0x800000CCu) == 0) {
        const uint16_t mmio = *reinterpret_cast<volatile uint16_t *>(0xCC00206Eu);
        *reinterpret_cast<volatile uint16_t *>(0x80259880u) = (mmio & 0x2u) != 0 ? 1u : 0u;
    } else {
        *reinterpret_cast<volatile uint16_t *>(0x80259880u) = 0u;
    }
    return *reinterpret_cast<volatile uint16_t *>(0x80259880u);
}

// Original 0x8008874C (InquiryCallback): when the word at argument2+0xC is zero, stores DriveInfo+2 (halfword at
// 0x801ED600) with bit 0x8000 set to 0x800030E6; otherwise stores 1 there. The first argument is unused.
void InquiryCallback(uint32_t unused, uint32_t argument2) {
    (void)unused;
    if (*reinterpret_cast<volatile uint32_t *>(argument2 + 0xCu) == 0) {
        const uint16_t info = *reinterpret_cast<volatile uint16_t *>(0x801ED600u + 2u);
        *reinterpret_cast<volatile uint16_t *>(0x800030E6u) = static_cast<uint16_t>(info | 0x8000u);
    } else {
        *reinterpret_cast<volatile uint16_t *>(0x800030E6u) = 1u;
    }
}

// Original 0x800BF854: when the second argument is nonzero, calls func_800BFC30 with the object. Then, with the state at
// 0x802583F8: wraps the counter at +0x10 to 0 when it exceeds 0x7F, increments the word at +0x1C, stores the object at
// +0x32C + counter*4, and advances the counter at +0x10.
void func_800BF854(uint32_t object, uint32_t flag) {
    if (flag != 0u) {
        reinterpret_cast<void (*)(uint32_t)>(0x800BFC30u)(object);
    }
    const uint32_t base = 0x802583F8u;
    if (*reinterpret_cast<volatile uint32_t *>(base + 0x10u) > 0x7Fu) {
        *reinterpret_cast<volatile uint32_t *>(base + 0x10u) = 0u;
    }
    const uint32_t index = *reinterpret_cast<volatile uint32_t *>(base + 0x10u);
    *reinterpret_cast<volatile uint32_t *>(base + 0x1Cu) = *reinterpret_cast<volatile uint32_t *>(base + 0x1Cu) + 1u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x32Cu + index * 4u) = object;
    *reinterpret_cast<volatile uint32_t *>(base + 0x10u) = index + 1u;
}

// Original 0x800BF8CC: for the entry at index in the table at 0x802583F8+0x32C, when the entry is nonzero, stores the index
// at +0xC, clears +0x8 and +0x14, stores the entry at +0x52C and +0x18 (the result of func_800C16DC on the entry). When
// that result is nonzero: if the flag word at +0x0 is nonzero, clears +0x14 and calls func_800C12CC(+0x52C, 0, argument,
// 0); otherwise calls func_800C11A4(+0x52C), sets +0x0 to 1 and stores +0x52C at +0x530.
void func_800BF8CC(uint32_t index, uint32_t argument) {
    const uintptr_t base = 0x802583F8u;
    const uint32_t entry = *reinterpret_cast<volatile uint32_t *>(base + 0x32Cu + index * 4u);
    if (entry == 0) {
        return;
    }
    *reinterpret_cast<volatile uint32_t *>(base + 0xCu) = index;
    *reinterpret_cast<volatile uint32_t *>(base + 0x8u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x14u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x52Cu) = entry;
    const uint32_t result = reinterpret_cast<uint32_t (*)(uint32_t)>(0x800C16DCu)(entry);
    *reinterpret_cast<volatile uint32_t *>(base + 0x18u) = result;
    if (result == 0) {
        return;
    }
    if (*reinterpret_cast<volatile uint32_t *>(base) != 0) {
        *reinterpret_cast<volatile uint32_t *>(base + 0x14u) = 0u;
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x800C12CCu)(
            *reinterpret_cast<volatile uint32_t *>(base + 0x52Cu), 0u, argument, 0u);
    } else {
        reinterpret_cast<void (*)(uint32_t)>(0x800C11A4u)(*reinterpret_cast<volatile uint32_t *>(base + 0x52Cu));
        const uint32_t value = *reinterpret_cast<volatile uint32_t *>(base + 0x52Cu);
        *reinterpret_cast<volatile uint32_t *>(base) = 1u;
        *reinterpret_cast<volatile uint32_t *>(base + 0x530u) = value;
    }
}

// Original 0x800C124C: when the flag at 0x80259730 is nonzero, calls func_800C03A8 with 0x800F9200. Then, if the flag at
// 0x80259758 is zero, calls func_800C03A8 with 0x800F921C; otherwise clears that flag, calls func_800C1C6C, clears
// object+0xC, calls func_800C1840 and func_800C191C, and clears the flag at 0x80259760.
void func_800C124C(uint32_t object) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u) {
        return;
    }
    reinterpret_cast<void (*)(uint32_t)>(0x800C03A8u)(0x800F9200u);
    if (*reinterpret_cast<volatile uint32_t *>(0x80259758u) == 0u) {
        reinterpret_cast<void (*)(uint32_t)>(0x800C03A8u)(0x800F921Cu);
        return;
    }
    *reinterpret_cast<volatile uint32_t *>(0x80259758u) = 0u;
    reinterpret_cast<VoidFn>(0x800C1C6Cu)();
    *reinterpret_cast<volatile uint32_t *>(object + 0xCu) = 0u;
    reinterpret_cast<VoidFn>(0x800C1840u)();
    reinterpret_cast<VoidFn>(0x800C191Cu)();
    *reinterpret_cast<volatile uint32_t *>(0x80259760u) = 0u;
}

// Original 0x800BF1DC: calls func_800C023C with 0x800BF9A8 in r7. If the result is zero, returns 0. Otherwise takes
// rand() forced odd, zeroes 0x400 bytes at 0x80254C78 (SDK memset at 0x80082874), calls func_800BFD04 with the value,
// then func_800BD464 and func_800BCF60, and returns 1.
uint32_t func_800BF1DC(void) {
    const uint32_t status = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(
        0x800C023Cu)(0u, 0u, 0u, 0u, 0x800BF9A8u);
    if (status == 0u) {
        return 0u;
    }
    uint32_t value = reinterpret_cast<uint32_t (*)(void)>(0x800827ACu)();
    if ((value & 1u) == 0u) {
        value += 1u;
    }
    reinterpret_cast<MemsetFn>(0x80082874u)(reinterpret_cast<void *>(0x80254C78u), 0, 0x400u);
    reinterpret_cast<void (*)(uint32_t)>(0x800BFD04u)(value);
    reinterpret_cast<VoidFn>(0x800BD464u)();
    reinterpret_cast<VoidFn>(0x800BCF60u)();
    return 1u;
}

// Original 0x800ABE58: with interrupts disabled (OSDisableInterrupts at 0x8008B060), reads the object pointer at 0x802596A8
// (through r13). If the object's word at +0xC has bit 0x4 set, restores the interrupt state (0x8008B088) and returns 0.
// Otherwise sets bit 0x4, writes ((argument << 4) | 0x80) into the MMIO word at 0xCC006828 keeping only its 0x405 bits,
// restores the interrupt state and returns 1.
uint32_t func_800ABE58(uint32_t argument) {
    const int32_t saved = reinterpret_cast<int32_t (*)(void)>(0x8008B060u)();
    const uint32_t object = *reinterpret_cast<volatile uint32_t *>(0x802596A8u);
    if ((*reinterpret_cast<volatile uint32_t *>(object + 0xCu) & 0x4u) != 0u) {
        reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
        return 0u;
    }
    *reinterpret_cast<volatile uint32_t *>(object + 0xCu) = *reinterpret_cast<volatile uint32_t *>(object + 0xCu) | 0x4u;
    const uint32_t mmio = *reinterpret_cast<volatile uint32_t *>(0xCC006828u);
    *reinterpret_cast<volatile uint32_t *>(0xCC006828u) = (mmio & 0x405u) | ((argument << 4) | 0x80u);
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
    return 1u;
}

// Original 0x800ACF24: calls func_80088140, which returns a node pointer p. Its stack-staged round trip through p+4 (node
// link) leaves p's node link unchanged, so the observable effect is: index = ((argument2 - 1) >> 1) & ~3 into the table at
// 0x80188344; the word at argument1 receives the table entry, and the entry becomes argument1.
void func_800ACF24(uint32_t argument1, uint32_t argument2) {
    reinterpret_cast<uint32_t (*)(void)>(0x80088140u)();
    const uint32_t index = ((argument2 - 1u) >> 1) & ~3u;
    volatile uint32_t *slot = reinterpret_cast<volatile uint32_t *>(0x80188344u + index);
    *reinterpret_cast<volatile uint32_t *>(argument1) = *slot;
    *slot = argument1;
}

// Original 0x800B9F74: when the word at 0x8018896C is nonzero, takes the size from func_800B9F2C, allocates it with
// PSR_Malloc (alignment 0x20), stores the pointer to 0x801F7D60, reads the halfword at +4 of func_800B65EC's result and
// the halfword at +6 of a second func_800B65EC result, and initializes the texture object at 0x801F7D40 with
// GXInitTexObj(pointer, first halfword, second halfword, format 6, zeros).
void func_800B9F74(void) {
    if (*reinterpret_cast<volatile uint32_t *>(0x8018896Cu) == 0u) {
        return;
    }
    const uint32_t size = reinterpret_cast<uint32_t (*)(void)>(0x800B9F2Cu)();
    const uint32_t pointer = reinterpret_cast<uint32_t>(reinterpret_cast<PsrMallocFn>(0x800B9E80u)(size, 0x20u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x801F7D60u) = pointer;
    const uint32_t first = reinterpret_cast<uint32_t (*)(void)>(0x800B65ECu)();
    const uint16_t width = *reinterpret_cast<volatile uint16_t *>(first + 4u);
    const uint32_t second = reinterpret_cast<uint32_t (*)(void)>(0x800B65ECu)();
    const uint16_t height = *reinterpret_cast<volatile uint16_t *>(second + 6u);
    reinterpret_cast<void (*)(void *, void *, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(
        0x800A7350u)(reinterpret_cast<void *>(0x801F7D40u), reinterpret_cast<void *>(pointer), width, height, 6u, 0u,
        0u, 0u);
}

// Original 0x800BF2B8: copies 0x338 bytes from 0x80254D40 + counter*0x338 (counter at 0x80259700, through r13) to
// 0x80254840, decrements the counter, and sets the word at 0x80259704 to 1.
void func_800BF2B8(void) {
    const uint32_t counter = *reinterpret_cast<volatile uint32_t *>(0x80259700u);
    const uint32_t source = 0x80254D40u + counter * 0x338u;
    for (uint32_t offset = 0u; offset < 0x338u; offset += 4u) {
        *reinterpret_cast<volatile uint32_t *>(0x80254840u + offset) =
            *reinterpret_cast<volatile uint32_t *>(source + offset);
    }
    *reinterpret_cast<volatile uint32_t *>(0x80259700u) = counter - 1u;
    *reinterpret_cast<volatile uint32_t *>(0x80259704u) = 1u;
}

// Original 0x80080064: builds a 24-byte record on the stack (bytes 0 and 8 hold 9 and 0x0B or 9 depending on the word at
// 0x801ED394; halfword 0x1000 at byte 2; big-endian words argument1 at 0xC, argument4 at 0x10 and argument3 at 0x14),
// calls func_8007FD24(0x18, argument2), then func_8007FE60(record, 0x18).
void func_80080064(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4) {
    uint8_t record[0x18] = {};
    record[0] = 9u;
    record[2] = 0x10u;
    record[8] = (*reinterpret_cast<volatile uint32_t *>(0x801ED394u) == 0u) ? 0x0Bu : 9u;
    const uint32_t fields[3] = {argument1, argument4, argument3};
    const uint32_t offsets[3] = {0xCu, 0x10u, 0x14u};
    for (int k = 0; k < 3; ++k) {
        record[offsets[k] + 0] = static_cast<uint8_t>(fields[k] >> 24);
        record[offsets[k] + 1] = static_cast<uint8_t>(fields[k] >> 16);
        record[offsets[k] + 2] = static_cast<uint8_t>(fields[k] >> 8);
        record[offsets[k] + 3] = static_cast<uint8_t>(fields[k]);
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8007FD24u)(0x18u, argument2);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8007FE60u)(record, 0x18u);
}

// UNVERIFIED reconstruction of func_8009F67C. It propagates a negative result
// from func_8009EF34, then checks the two page families and returns success
// only when their combined invalid-page count is zero.
int32_t func_8009F67C(uint32_t argument) {
    const int32_t first = reinterpret_cast<int32_t (*)(uint32_t)>(0x8009EF34u)(argument);
    if (first < 0) {
        return first;
    }
    const int32_t second = reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x8009F1B8u)(argument, 0u);
    const int32_t third = reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x8009F3F8u)(argument, 0u);
    return (second + third) == 0 ? 0 : -6;
}

// Original 0x800C91D4 (SDK memcmp): compares argument3 bytes of argument1 and argument2. A word-at-a-time fast path skips
// equal words; the result is the difference of the first mismatching unsigned bytes, or 0 when all bytes are equal.
int32_t func_800C91D4(uint32_t argument1, uint32_t argument2, uint32_t argument3) {
    for (uint32_t i = 0u; i < argument3; ++i) {
        const uint32_t left = *reinterpret_cast<volatile uint8_t *>(argument1 + i);
        const uint32_t right = *reinterpret_cast<volatile uint8_t *>(argument2 + i);
        if (left != right) {
            return static_cast<int32_t>(left - right);
        }
    }
    return 0;
}

// Original 0x800C5264: if func_800C5384(0) exceeds 0x3D090 returns. Otherwise scans 64 entries of 0x98 bytes from 0x80204EA4:
// an entry whose first word is 2 gets func_800CA394(0x1F, 0x800C4AAC, index); the result is stored 0x84 bytes before the
// entry, and when it is nonzero the entry's first word is cleared and the scan stops.
void func_800C5264(void) {
    if (reinterpret_cast<uint32_t (*)(uint32_t)>(0x800C5384u)(0u) > 0x3D090u) {
        return;
    }
    for (uint32_t index = 0u; index <= 0x3Fu; ++index) {
        const uint32_t entry = 0x80204EA4u + index * 0x98u;
        if (*reinterpret_cast<volatile uint32_t *>(entry) == 2u) {
            const uint32_t result = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800CA394u)(
                0x1Fu, 0x800C4AACu, index);
            *reinterpret_cast<volatile uint32_t *>(entry - 0x84u) = result;
            if (result != 0u) {
                *reinterpret_cast<volatile uint32_t *>(entry) = 0u;
                return;
            }
        }
    }
}

// Original 0x800CBDB4: adds the signed halfwords at argument+0x52, +0x54, +0x56, +0x58, +0x5A, +0x5C, +0x5E, +0x60 and +0x62
// (through r13 globals 0x80259E50, E5C, E68, E54, E60, E6C, E58, E64, E70 respectively) to those globals.
void func_800CBDB4(uint32_t argument) {
    struct Delta {
        uint32_t object_offset;
        uint32_t global;
    };
    static const Delta deltas[9] = {
        {0x52u, 0x80259E50u}, {0x54u, 0x80259E5Cu}, {0x56u, 0x80259E68u}, {0x58u, 0x80259E54u}, {0x5Au, 0x80259E60u},
        {0x5Cu, 0x80259E6Cu}, {0x5Eu, 0x80259E58u}, {0x60u, 0x80259E64u}, {0x62u, 0x80259E70u},
    };
    for (uint32_t k = 0u; k < 9u; ++k) {
        const int32_t delta = static_cast<int16_t>(*reinterpret_cast<volatile uint16_t *>(argument + deltas[k].object_offset));
        volatile uint32_t *global = reinterpret_cast<volatile uint32_t *>(deltas[k].global);
        *global = static_cast<uint32_t>(static_cast<int32_t>(*global) + delta);
    }
}

// Original 0x800C198C: clears argument3 bytes at argument1 with the SDK memset, flushes that range (DCFlushRange), calls
// func_800C0DE8(argument1, argument3) and func_800C0D88(); the result selects a 32-byte entry at 0x80204534, and an
// ARQPostRequest is posted with that entry, zero for the next three words and the argument1, argument2, argument3 values.
void func_800C198C(uint32_t argument1, uint32_t argument2, uint32_t argument3) {
    reinterpret_cast<MemsetFn>(0x80082874u)(reinterpret_cast<void *>(argument1), 0, argument3);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x80089D20u)(reinterpret_cast<void *>(argument1), argument3);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C0DE8u)(argument1, argument3);
    const uint32_t index = reinterpret_cast<uint32_t (*)(void)>(0x800C0D88u)();
    const uint32_t entry = 0x80204534u + (index << 5);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(
        0x8009B594u)(entry, 0u, 0u, 0u, argument1, argument2, argument3, 0u);
}

// Original 0x800808D8: calls func_80080894, writes 0x12000000 to 0xCC006008, 0 to 0xCC00600C, 0x20 to 0xCC006010 and
// 0xCC006018, the argument to 0xCC006014 and 3 to 0xCC00601C, then calls func_800808B4.
void func_800808D8(uint32_t argument) {
    reinterpret_cast<VoidFn>(0x80080894u)();
    *reinterpret_cast<volatile uint32_t *>(0xCC006008u) = 0x12000000u;
    *reinterpret_cast<volatile uint32_t *>(0xCC00600Cu) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0xCC006010u) = 0x20u;
    *reinterpret_cast<volatile uint32_t *>(0xCC006018u) = 0x20u;
    *reinterpret_cast<volatile uint32_t *>(0xCC006014u) = argument;
    *reinterpret_cast<volatile uint32_t *>(0xCC00601Cu) = 3u;
    reinterpret_cast<VoidFn>(0x800808B4u)();
}

// Original 0x8007F67C: device handshake: func_8007FAB4(); poll func_8007FB1C until nonzero; poll with func_8007FAE0 while the
// status is 0xFF; func_8007FAE0(); func_8007FB5C(1); func_8007FAE0(); poll until nonzero; poll with func_8007FAE0 while 0xFF;
// func_8007FAE0(); result = func_8007FB90(); a short delay; func_8007FACC(); returns result.
uint32_t func_8007F67C(void) {
    reinterpret_cast<DeviceVoidFn>(0x8007FAB4u)();
    do {
    } while (reinterpret_cast<DeviceStatusFn>(0x8007FB1Cu)() == 0);
    do {
        reinterpret_cast<DeviceVoidFn>(0x8007FAE0u)();
    } while (reinterpret_cast<DeviceStatusFn>(0x8007FB1Cu)() == 0xFF);
    reinterpret_cast<DeviceVoidFn>(0x8007FAE0u)();
    reinterpret_cast<DeviceArgFn>(0x8007FB5Cu)(1);
    reinterpret_cast<DeviceVoidFn>(0x8007FAE0u)();
    do {
    } while (reinterpret_cast<DeviceStatusFn>(0x8007FB1Cu)() == 0);
    do {
        reinterpret_cast<DeviceVoidFn>(0x8007FAE0u)();
    } while (reinterpret_cast<DeviceStatusFn>(0x8007FB1Cu)() == 0xFF);
    reinterpret_cast<DeviceVoidFn>(0x8007FAE0u)();
    const uint32_t result = reinterpret_cast<uint32_t (*)(void)>(0x8007FB90u)();
    reinterpret_cast<DeviceVoidFn>(0x8007FACCu)();
    return result;
}

// Original 0x800BEFE8: object = func_800BF4F8(); if it is null returns. Stores the two float arguments at object+0x160 and
// object+0x164, then calls func_800C5710(argument1, argument2, object+0x2C+4*i) for each of the count entries at
// object+0x6C (the count is re-read each step). The index is an 8-bit counter, so counts of 256 or more never end.
void func_800BEFE8(float argument1, float argument2) {
    const uint32_t object = reinterpret_cast<uint32_t (*)(void)>(0x800BF4F8u)();
    if (object == 0u) {
        return;
    }
    *reinterpret_cast<volatile float *>(object + 0x160u) = argument1;
    *reinterpret_cast<volatile float *>(object + 0x164u) = argument2;
    if (*reinterpret_cast<volatile uint32_t *>(object + 0x6Cu) == 0u) {
        return;
    }
    uint32_t index = 0u;
    do {
        reinterpret_cast<void (*)(float, float, uint32_t)>(0x800C5710u)(
            argument1, argument2, *reinterpret_cast<volatile uint32_t *>(object + 0x2Cu + index * 4u));
        index = (index + 1u) & 0xFFu;
    } while (index < *reinterpret_cast<volatile uint32_t *>(object + 0x6Cu));
}

// Original 0x800BF114: object = func_800BF4F8(); if null returns. Copies the three words of argument2 to object+0x190,
// +0x194 and +0x198, then calls func_800C59C0(object+0x2C+4*i, argument2) for each of the count entries at object+0x6C
// (count re-read each step; the index is an 8-bit counter, so counts of 256 or more never end).
void func_800BF114(uint32_t unused, uint32_t argument2) {
    (void)unused;
    const uint32_t object = reinterpret_cast<uint32_t (*)(void)>(0x800BF4F8u)();
    if (object == 0u) {
        return;
    }
    *reinterpret_cast<volatile uint32_t *>(object + 0x190u) = *reinterpret_cast<volatile uint32_t *>(argument2);
    *reinterpret_cast<volatile uint32_t *>(object + 0x194u) = *reinterpret_cast<volatile uint32_t *>(argument2 + 4u);
    *reinterpret_cast<volatile uint32_t *>(object + 0x198u) = *reinterpret_cast<volatile uint32_t *>(argument2 + 8u);
    if (*reinterpret_cast<volatile uint32_t *>(object + 0x6Cu) == 0u) {
        return;
    }
    uint32_t index = 0u;
    do {
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C59C0u)(
            *reinterpret_cast<volatile uint32_t *>(object + 0x2Cu + index * 4u), argument2);
        index = (index + 1u) & 0xFFu;
    } while (index < *reinterpret_cast<volatile uint32_t *>(object + 0x6Cu));
}

// Original 0x800B6568: if the low 15 bits of argument are nonzero, reports (OSReport at 0x8008A9B4) and rounds the value to
// the nearest 0x8000 multiple ((value + 0x8000) & 0xFFFF8000). If the result is 0xFFFF or less, reports (with 0x40 and the
// value) and sets it to 0x10000 (a result above 0xFFFF is kept). The result is stored to 0x801887C0.
void func_800B6568(uint32_t argument) {
    uint32_t value = argument;
    if ((value & 0x7FFFu) != 0u) {
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8008A9B4u)(0x800F7E98u, value);
        value = (value + 0x8000u) & 0xFFFF8000u;
    }
    if (value <= 0xFFFFu) {
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x8008A9B4u)(0x800F7EC0u, 0x40u, value);
        value = 0x10000u;
    }
    *reinterpret_cast<volatile uint32_t *>(0x801887C0u) = value;
}

// Original 0x800C1894: opens with DVDOpen (argument, 0x8020499C). On success reports with
// func_800C03A8(0x800F9350, argument) and returns 0. On failure, if the word at 0x8020499C+0x34 is nonzero, sets the word
// at 0x80204970 to 1 and returns 1; otherwise reports with func_800C03A8(0x800F9364,
// 0x8020499C) and returns 0.
uint32_t func_800C1894(uint32_t argument) {
    const int32_t status = reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x80092D90u)(argument, 0x8020499Cu);
    if (status == 0) {
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C03A8u)(0x800F9350u, argument);
        return 0u;
    }
    if (*reinterpret_cast<volatile uint32_t *>(0x8020499Cu + 0x34u) != 0u) {
        *reinterpret_cast<volatile uint32_t *>(0x8020499Cu - 0x2Cu) = 1u;
        return 1u;
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C03A8u)(0x800F9364u, 0x8020499Cu);
    return 0u;
}

// Original 0x800C233C: resets the 32-entry table at 0x80204A60 (word 0 = 0, word 1 = 0xFFFFFFFF), sets the word at
// 0x80259788 to 1, zeroes 0x180 bytes at 0x80204C9C with the SDK memset (0x80082874), then sets the word at 0x80204C9C
// to 1, the word at 0x80204CA4 to argument, the word at 0x80204CA0 to the word at 0x80259738, and the word at 0x80259DA8
// to 0x00020100.
void func_800C233C(uint32_t argument) {
    for (uint32_t k = 0u; k < 32u; ++k) {
        *reinterpret_cast<volatile uint32_t *>(0x80204A60u + k * 8u) = 0u;
        *reinterpret_cast<volatile uint32_t *>(0x80204A64u + k * 8u) = 0xFFFFFFFFu;
    }
    *reinterpret_cast<volatile uint32_t *>(0x80259788u) = 1u;
    reinterpret_cast<MemsetFn>(0x80082874u)(reinterpret_cast<void *>(0x80204C9Cu), 0, 0x180u);
    const uint32_t value = *reinterpret_cast<volatile uint32_t *>(0x80259738u);
    *reinterpret_cast<volatile uint32_t *>(0x80204C9Cu) = 1u;
    *reinterpret_cast<volatile uint32_t *>(0x80204CA4u) = argument;
    *reinterpret_cast<volatile uint32_t *>(0x80204CA0u) = value;
    *reinterpret_cast<volatile uint32_t *>(0x80259DA8u) = 0x00020100u;
}

// Original 0x8008014C: reads the word at 0x801ED384 (a), writes 0x1000 to 0xCC003000, calls func_800800F0, then if the word
// at 0x801ED388 (b) is nonzero adds 0x400 to 0x801ED384 and decrements b, and uses 0x400 as the count; otherwise uses the
// word at 0x801ED38C and clears it. Then calls func_8007FBFC and func_8007FC4C(a, count).
void func_8008014C(void) {
    const uint32_t a = *reinterpret_cast<volatile uint32_t *>(0x801ED384u);
    *reinterpret_cast<volatile uint32_t *>(0xCC003000u) = 0x1000u;
    reinterpret_cast<VoidFn>(0x800800F0u)();
    const uint32_t b = *reinterpret_cast<volatile uint32_t *>(0x801ED388u);
    uint32_t count = 0u;
    if (b != 0u) {
        *reinterpret_cast<volatile uint32_t *>(0x801ED384u) = a + 0x400u;
        *reinterpret_cast<volatile uint32_t *>(0x801ED388u) = b - 1u;
        count = 0x400u;
    } else {
        count = *reinterpret_cast<volatile uint32_t *>(0x801ED38Cu);
        *reinterpret_cast<volatile uint32_t *>(0x801ED38Cu) = b;
    }
    reinterpret_cast<VoidFn>(0x8007FBFCu)();
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8007FC4Cu)(a, count);
}

// Original 0x800B1B50: packs the four bytes at argument's record (word at argument+0x14, bytes +4..+7) into one word
// (the first three sign-extended, the last zero-extended) and calls OSReport(0x800F7A60, value4, &word,
// *(argument+0xC), *(*(argument+0x10)+0x24)). value4 is the caller's r4, passed through unchanged.
void func_800B1B50(uint32_t argument, uint32_t value4) {
    const uint32_t record = *reinterpret_cast<volatile uint32_t *>(argument + 0x14u);
    const uint32_t b0 = static_cast<uint32_t>(static_cast<int32_t>(*reinterpret_cast<volatile int8_t *>(record + 4u)));
    const uint32_t b1 = static_cast<uint32_t>(static_cast<int32_t>(*reinterpret_cast<volatile int8_t *>(record + 5u)));
    const uint32_t b2 = static_cast<uint32_t>(static_cast<int32_t>(*reinterpret_cast<volatile int8_t *>(record + 6u)));
    const uint32_t b3 = *reinterpret_cast<volatile uint8_t *>(record + 7u);
    volatile uint32_t word = b0 | (b1 << 8) | (b2 << 16) | (b3 << 24);
    const uint32_t link = *reinterpret_cast<volatile uint32_t *>(argument + 0x10u);
    const uint32_t sixth = *reinterpret_cast<volatile uint32_t *>(argument + 0xCu);
    const uint32_t seventh = *reinterpret_cast<volatile uint32_t *>(link + 0x24u);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x8008A9B4u)(
        0x800F7A60u, value4, reinterpret_cast<uint32_t>(&word), sixth, seventh);
}

// Original 0x800C59C0: when the flag at 0x80259730 (through r13) is nonzero, reports with func_800C03A8(0x800F99DC,
// argument2), gets an index from func_800C4C84(argument1), and if the index is not negative and the flag word at
// 0x8020741C+0x5C+100*index is nonzero, copies the three words of argument2 to 0x8020741C+0x20+100*index (+0, +4, +8).
void func_800C59C0(uint32_t argument1, uint32_t argument2) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u) {
        return;
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C03A8u)(0x800F99DCu, argument2);
    const int32_t index = static_cast<int32_t>(reinterpret_cast<uint32_t (*)(uint32_t)>(0x800C4C84u)(argument1));
    if (index < 0) {
        return;
    }
    const uint32_t offset = static_cast<uint32_t>(index) * 0x64u;
    if (*reinterpret_cast<volatile uint32_t *>(0x8020741Cu + 0x5Cu + offset) == 0u) {
        return;
    }
    const uint32_t entry = 0x8020741Cu + 0x20u + offset;
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(argument2);
    const uint32_t second = *reinterpret_cast<volatile uint32_t *>(argument2 + 4u);
    const uint32_t third = *reinterpret_cast<volatile uint32_t *>(argument2 + 8u);
    *reinterpret_cast<volatile uint32_t *>(entry) = first;
    *reinterpret_cast<volatile uint32_t *>(entry + 4u) = second;
    *reinterpret_cast<volatile uint32_t *>(entry + 8u) = third;
}

// Original 0x800C1C6C: clears the word at 0x8020497C. When the flag at 0x8025975C (through r13) is nonzero: for each of the two
// objects pointed to by the words at 0x80204A24 and 0x80204A28, if the object's word at +4 is nonzero, calls
// func_800CCB28(that word, 0) and then func_800D00C8(object+8); then clears the flag. Finally clears the word at 0x80204978.
void func_800C1C6C(void) {
    *reinterpret_cast<volatile uint32_t *>(0x8020497Cu) = 0u;
    if (*reinterpret_cast<volatile uint32_t *>(0x8025975Cu) != 0u) {
        if (*reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(0x80204A24u) + 4u) != 0u) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CCB28u)(
                *reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(0x80204A24u) + 4u), 0u);
            reinterpret_cast<void (*)(uint32_t)>(0x800D00C8u)(*reinterpret_cast<volatile uint32_t *>(0x80204A24u) + 8u);
        }
        if (*reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(0x80204A28u) + 4u) != 0u) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CCB28u)(
                *reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(0x80204A28u) + 4u), 0u);
            reinterpret_cast<void (*)(uint32_t)>(0x800D00C8u)(*reinterpret_cast<volatile uint32_t *>(0x80204A28u) + 8u);
        }
        *reinterpret_cast<volatile uint32_t *>(0x8025975Cu) = 0u;
    }
    *reinterpret_cast<volatile uint32_t *>(0x80204978u) = 0u;
}

// Original 0x800D1450: clears the node's word at +8 and sets its word at +0 to 3, then unlinks the node from the list
// whose head is at 0x80259EDC, tail at 0x80259ED8 and cursor at 0x80259EE0. Node +0x38 is the next link and +0x3C the
// previous link. A head node is replaced by its next link (or the list is emptied); a tail node is replaced by its previous
// link; a middle node is spliced out. The cursor is cleared, set to the head, or set to the removed node's next link.
void func_800D1450(uint32_t node) {
    *reinterpret_cast<volatile uint32_t *>(node + 8u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(node) = 3u;
    if (*reinterpret_cast<volatile uint32_t *>(0x80259EDCu) == node) {
        const uint32_t next = *reinterpret_cast<volatile uint32_t *>(node + 0x38u);
        if (next == 0u) {
            *reinterpret_cast<volatile uint32_t *>(0x80259EE0u) = 0u;
            *reinterpret_cast<volatile uint32_t *>(0x80259ED8u) = 0u;
            *reinterpret_cast<volatile uint32_t *>(0x80259EDCu) = 0u;
            return;
        }
        *reinterpret_cast<volatile uint32_t *>(0x80259EDCu) = next;
        *reinterpret_cast<volatile uint32_t *>(next + 0x3Cu) = 0u;
        return;
    }
    if (*reinterpret_cast<volatile uint32_t *>(0x80259ED8u) == node) {
        const uint32_t previous = *reinterpret_cast<volatile uint32_t *>(node + 0x3Cu);
        *reinterpret_cast<volatile uint32_t *>(0x80259ED8u) = previous;
        *reinterpret_cast<volatile uint32_t *>(previous + 0x38u) = 0u;
        *reinterpret_cast<volatile uint32_t *>(0x80259EE0u) = *reinterpret_cast<volatile uint32_t *>(0x80259EDCu);
        return;
    }
    const uint32_t next = *reinterpret_cast<volatile uint32_t *>(node + 0x38u);
    const uint32_t previous = *reinterpret_cast<volatile uint32_t *>(node + 0x3Cu);
    *reinterpret_cast<volatile uint32_t *>(0x80259EE0u) = next;
    *reinterpret_cast<volatile uint32_t *>(previous + 0x38u) = next;
    *reinterpret_cast<volatile uint32_t *>(next + 0x3Cu) = previous;
}

// Original 0x800A0F84: returns -4 when the record's first byte is 0xFF. Otherwise returns 0 when the context word at +0x10C
// is 0x801EFB70, or when the record's first 4 bytes and next 2 bytes match the bytes at that stored pointer (checked with
// func_800C91D4 at 4 and 2 bytes). A mismatch returns -10.
int32_t func_800A0F84(uint32_t context, uint32_t record) {
    if (*reinterpret_cast<volatile uint8_t *>(record) == 0xFFu) {
        return -4;
    }
    const uint32_t stored = *reinterpret_cast<volatile uint32_t *>(context + 0x10Cu);
    if (stored == 0x801EFB70u) {
        return 0;
    }
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C91D4u)(record, stored, 4u) == 0 &&
        reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C91D4u)(record + 4u, stored + 4u, 2u) == 0) {
        return 0;
    }
    return -10;
}

// Original 0x800CCEEC: with interrupts disabled, scales the float argument by the constant at 0x8025AD00 (65536.0f) and converts
// it with __cvt_fp2unsigned. A second conversion of the same value above 0x40000 clamps the result to 0x40000. The high halfword
// is stored at +0x1DE and the low halfword at +0x1E0, the flag 0x00080000 is set in the word at +0x1C, and interrupts are restored.
void func_800CCEEC(uint32_t context, float argument) {
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    const float scaled = *reinterpret_cast<volatile float *>(0x8025AD00u) * argument;
    uint32_t value = reinterpret_cast<uint32_t (*)(float)>(0x8007FF04u)(scaled);
    if (reinterpret_cast<uint32_t (*)(float)>(0x8007FF04u)(scaled) > 0x40000u) {
        value = 0x40000u;
    }
    *reinterpret_cast<volatile uint16_t *>(context + 0x1DEu) = static_cast<uint16_t>(value >> 16);
    *reinterpret_cast<volatile uint16_t *>(context + 0x1E0u) = static_cast<uint16_t>(value);
    *reinterpret_cast<volatile uint32_t *>(context + 0x1Cu) |= 0x00080000u;
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
}

// Original 0x80089E58 (L2GlobalInvalidate): clears the top bit of the L2 control register, sets 0x00200000 and waits while
// the busy bit (0x1) is set, then clears 0x00200000 and waits again, printing the debug string at 0x80184BB0 while the busy
// bit stays set. PPCMfl2cr is at 0x800883E0, PPCMtl2cr at 0x800883E8 and DBPrintf at 0x800928AC.
void L2GlobalInvalidate(void) {
    __asm__ volatile("sync" ::: "memory");
    uint32_t value = reinterpret_cast<uint32_t (*)(void)>(0x800883E0u)();
    reinterpret_cast<void (*)(uint32_t)>(0x800883E8u)(value & 0x7FFFFFFFu);
    __asm__ volatile("sync" ::: "memory");
    value = reinterpret_cast<uint32_t (*)(void)>(0x800883E0u)();
    reinterpret_cast<void (*)(uint32_t)>(0x800883E8u)(value | 0x00200000u);
    while ((reinterpret_cast<uint32_t (*)(void)>(0x800883E0u)() & 1u) != 0u) {
    }
    value = reinterpret_cast<uint32_t (*)(void)>(0x800883E0u)();
    reinterpret_cast<void (*)(uint32_t)>(0x800883E8u)(value & ~0x00200000u);
    while ((reinterpret_cast<uint32_t (*)(void)>(0x800883E0u)() & 1u) != 0u) {
        reinterpret_cast<void (*)(uint32_t)>(0x800928ACu)(0x80184BB0u);
    }
}

// Original 0x800C9350: strchr-style scan of the string at argument1 for the low byte of argument2. Returns the address of the first
// byte equal to that byte (the terminating zero when it is zero), or 0. Aligned 4-byte words are tested with the classic zero-byte
// and matching-byte masks; any word that contains a zero or the byte falls back to the bytewise scan from that word's start.
uint32_t func_800C9350(uint32_t argument1, uint32_t argument2) {
    const uint32_t character = argument2 & 0xFFu;
    uint32_t pointer = argument1;
    if ((argument1 & 3u) == 0u) {
        const uint32_t replicated = character * 0x01010101u;
        uint32_t word = *reinterpret_cast<volatile uint32_t *>(pointer);
        while (((word + 0xFEFEFEFFu) & ~word & 0x80808080u) == 0u) {
            const uint32_t matched = word ^ replicated;
            if (((matched + 0xFEFEFEFFu) & ~matched & 0x80808080u) != 0u) {
                break;
            }
            pointer += 4u;
            word = *reinterpret_cast<volatile uint32_t *>(pointer);
        }
    }
    uint32_t value = *reinterpret_cast<volatile uint8_t *>(pointer);
    while (value != 0u && value != character) {
        pointer += 1u;
        value = *reinterpret_cast<volatile uint8_t *>(pointer);
    }
    if (value == character) {
        return pointer;
    }
    return 0u;
}

// Original 0x8008DFB0: validates the doubly linked list whose two ends are the words at argument1 (+0) and argument1+4. Each node has
// its previous link at +0x2E0 and next link at +0x2E4. Returns 0 when the first end has a next link or the second end has a previous
// link, and 0 when any node's neighbour does not point back to it; otherwise walks backward from the first end and returns 1.
uint32_t func_8008DFB0(uint32_t argument1) {
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(argument1);
    if (first != 0u && *reinterpret_cast<volatile uint32_t *>(first + 0x2E4u) != 0u) {
        return 0u;
    }
    const uint32_t second = *reinterpret_cast<volatile uint32_t *>(argument1 + 4u);
    if (second != 0u && *reinterpret_cast<volatile uint32_t *>(second + 0x2E0u) != 0u) {
        return 0u;
    }
    uint32_t current = first;
    while (current != 0u) {
        const uint32_t previous = *reinterpret_cast<volatile uint32_t *>(current + 0x2E0u);
        if (previous != 0u && *reinterpret_cast<volatile uint32_t *>(previous + 0x2E4u) != current) {
            return 0u;
        }
        const uint32_t next = *reinterpret_cast<volatile uint32_t *>(current + 0x2E4u);
        if (next != 0u && *reinterpret_cast<volatile uint32_t *>(next + 0x2E0u) != current) {
            return 0u;
        }
        current = previous;
    }
    return 1u;
}

// Original 0x800BBDEC: does nothing unless argument2 is exactly 0xFFFF. Then, when argument1 is nonzero, clears three words in each of
// two 0x2C-byte entries at 0x801F9238 (at +0x20, +0x24 and +0x28, the second entry at +0x2C). When argument1 is zero, calls
// func_800E4F50 on 0x801F9264 and then on 0x801F9238.
void func_800BBDEC(uint32_t argument1, uint32_t argument2) {
    if (argument2 != 0x0000FFFFu) {
        return;
    }
    if (argument1 != 0u) {
        uint32_t entry = 0x801F9238u;
        for (int32_t remaining = 1;; --remaining) {
            *reinterpret_cast<volatile uint32_t *>(entry + 0x20u) = 0u;
            *reinterpret_cast<volatile uint32_t *>(entry + 0x24u) = 0u;
            *reinterpret_cast<volatile uint32_t *>(entry + 0x28u) = 0u;
            if (remaining == 0) {
                break;
            }
            entry += 0x2Cu;
        }
        return;
    }
    reinterpret_cast<void (*)(uint32_t)>(0x800E4F50u)(0x801F9238u + 0x2Cu);
    reinterpret_cast<void (*)(uint32_t)>(0x800E4F50u)(0x801F9238u);
}

// Original 0x800801D8: returns -1 unless argument2 and argument3 are both 32-byte aligned. Otherwise calls func_80080620, stores
// argument6 at 0x801ED394 and argument4 at 0x80183CF4, calls func_80080064(argument1, argument2, argument3, argument5), then stores
// argument3, argument1 and argument2 at 0x801ED390, 0x801ED380 and 0x801ED384, stores 1 at 0x80183CF0 and returns 0.
int32_t func_800801D8(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4, uint32_t argument5,
    uint32_t argument6) {
    if ((argument2 & 0x1Fu) != 0u || (argument3 & 0x1Fu) != 0u) {
        return -1;
    }
    reinterpret_cast<void (*)(void)>(0x80080620u)();
    *reinterpret_cast<volatile uint32_t *>(0x801ED394u) = argument6;
    *reinterpret_cast<volatile uint32_t *>(0x80183CF4u) = argument4;
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x80080064u)(argument1, argument2, argument3, argument5);
    *reinterpret_cast<volatile uint32_t *>(0x801ED390u) = argument3;
    *reinterpret_cast<volatile uint32_t *>(0x801ED380u) = argument1;
    *reinterpret_cast<volatile uint32_t *>(0x801ED384u) = argument2;
    *reinterpret_cast<volatile uint32_t *>(0x80183CF0u) = 1u;
    return 0;
}

// Original 0x800BF074: takes the object from func_800BF4F8 and does nothing when it is null. Otherwise it stores argument2 at +0x180,
// copies the three words of argument3 (at +0, +4 and +8) into the block at +0x184 (+0x184, +0x188 and +0x18C), sets +4 to 1, and
// calls func_800C57C0(element, argument2, argument3) for each of the count words at +0x6C (count from +0x6C, elements at the list
// at +0x18 plus 0x2C). The loop index is a byte, so a count of 256 or more never terminates.
void func_800BF074(uint32_t argument1, uint32_t argument2, uint32_t argument3) {
    static_cast<void>(argument1);
    const uint32_t object = reinterpret_cast<uint32_t (*)(void)>(0x800BF4F8u)();
    if (object == 0u) {
        return;
    }
    *reinterpret_cast<volatile uint32_t *>(object + 0x180u) = argument2;
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(argument3);
    const uint32_t middle = *reinterpret_cast<volatile uint32_t *>(argument3 + 4u);
    const uint32_t last = *reinterpret_cast<volatile uint32_t *>(argument3 + 8u);
    *reinterpret_cast<volatile uint32_t *>(object + 0x184u) = first;
    *reinterpret_cast<volatile uint32_t *>(object + 0x18Cu) = last;
    *reinterpret_cast<volatile uint32_t *>(object + 0x188u) = middle;
    *reinterpret_cast<volatile uint32_t *>(object + 4u) = 1u;
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(object + 0x6Cu);
    uint32_t index = 0u;
    while (index < count) {
        const uint32_t list = *reinterpret_cast<volatile uint32_t *>(object + 0x18u) + 0x2Cu;
        const uint32_t element = *reinterpret_cast<volatile uint32_t *>(list + index * 4u);
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800C57C0u)(element, argument2, argument3);
        index = (index + 1u) & 0xFFu;
    }
}

// Original 0x8008027C: saves the cursor at 0x801ED384, waits until func_8007F67C returns nonzero, writes 0x1000 to 0xCC003000 and
// calls func_800800F0. If the counter at 0x801ED388 is nonzero it decrements it, advances the cursor by 0x400 and uses 0x400 as the
// chunk. Otherwise it takes the chunk from 0x801ED38C and clears that word. It then calls func_8007FBFC and func_8007FCBC(saved, chunk).
void func_8008027C(void) {
    const uint32_t saved = *reinterpret_cast<volatile uint32_t *>(0x801ED384u);
    while (reinterpret_cast<uint32_t (*)(void)>(0x8007F67Cu)() == 0u) {
    }
    *reinterpret_cast<volatile uint32_t *>(0xCC003000u) = 0x1000u;
    reinterpret_cast<void (*)(void)>(0x800800F0u)();
    uint32_t chunk = 0u;
    if (*reinterpret_cast<volatile uint32_t *>(0x801ED388u) != 0u) {
        *reinterpret_cast<volatile uint32_t *>(0x801ED388u) = *reinterpret_cast<volatile uint32_t *>(0x801ED388u) - 1u;
        const uint32_t cursor = *reinterpret_cast<volatile uint32_t *>(0x801ED384u);
        chunk = 0x400u;
        *reinterpret_cast<volatile uint32_t *>(0x801ED384u) = cursor + 0x400u;
    } else {
        chunk = *reinterpret_cast<volatile uint32_t *>(0x801ED38Cu);
        *reinterpret_cast<volatile uint32_t *>(0x801ED38Cu) = 0u;
    }
    reinterpret_cast<void (*)(void)>(0x8007FBFCu)();
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8007FCBCu)(saved, chunk);
}

// Original 0x8008971C: inserts the free block argument2 into the address-sorted list of blocks headed by argument1. Each block has
// its previous link at +0, next link at +4 and size at +8. The block is linked after the last block below it; it merges with the
// following block when it ends where that block starts, and with the preceding block when that block ends where this one starts.
// Returns the block itself when it has no predecessor, otherwise the original head.
uint32_t func_8008971C(uint32_t argument1, uint32_t argument2) {
    uint32_t next = argument1;
    uint32_t previous = 0u;
    while (next != 0u && argument2 > next) {
        previous = next;
        next = *reinterpret_cast<volatile uint32_t *>(next + 4u);
    }
    *reinterpret_cast<volatile uint32_t *>(argument2 + 4u) = next;
    *reinterpret_cast<volatile uint32_t *>(argument2) = previous;
    if (next != 0u) {
        *reinterpret_cast<volatile uint32_t *>(next) = argument2;
        const uint32_t size = *reinterpret_cast<volatile uint32_t *>(argument2 + 8u);
        if (argument2 + size == next) {
            *reinterpret_cast<volatile uint32_t *>(argument2 + 8u) = size + *reinterpret_cast<volatile uint32_t *>(next + 8u);
            next = *reinterpret_cast<volatile uint32_t *>(next + 4u);
            *reinterpret_cast<volatile uint32_t *>(argument2 + 4u) = next;
            if (next != 0u) {
                *reinterpret_cast<volatile uint32_t *>(next) = argument2;
            }
        }
    }
    if (previous == 0u) {
        return argument2;
    }
    *reinterpret_cast<volatile uint32_t *>(previous + 4u) = argument2;
    const uint32_t previous_size = *reinterpret_cast<volatile uint32_t *>(previous + 8u);
    if (previous + previous_size != argument2) {
        return argument1;
    }
    *reinterpret_cast<volatile uint32_t *>(previous + 8u) =
        previous_size + *reinterpret_cast<volatile uint32_t *>(argument2 + 8u);
    *reinterpret_cast<volatile uint32_t *>(previous + 4u) = next;
    if (next != 0u) {
        *reinterpret_cast<volatile uint32_t *>(next) = previous;
    }
    return argument1;
}

// Original 0x800C1BCC: the setup counterpart of func_800C1C6C. Sets the flag at 0x8025975C to 1. For each of the two objects at the words
// 0x80204A24 and 0x80204A28, when the object is nonzero calls func_800CFDF8(object + 8), then when the word at object+4 is nonzero
// calls func_800CCB28(that word, 1). Finally sets the word at 0x8020497C to 1.
void func_800C1BCC(void) {
    *reinterpret_cast<volatile uint32_t *>(0x8025975Cu) = 1u;
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(0x80204A24u);
    if (first != 0u) {
        reinterpret_cast<void (*)(uint32_t)>(0x800CFDF8u)(first + 8u);
        const uint32_t inner = *reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(0x80204A24u) + 4u);
        if (inner != 0u) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CCB28u)(inner, 1u);
        }
    }
    const uint32_t second = *reinterpret_cast<volatile uint32_t *>(0x80204A28u);
    if (second != 0u) {
        reinterpret_cast<void (*)(uint32_t)>(0x800CFDF8u)(second + 8u);
        const uint32_t inner = *reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(0x80204A28u) + 4u);
        if (inner != 0u) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CCB28u)(inner, 1u);
        }
    }
    *reinterpret_cast<volatile uint32_t *>(0x8020497Cu) = 1u;
}

// Original 0x800B8248: when func_800B7F84 returns nonzero, sets up a texture copy: GXSetCopyFilter(0, 0, 0, 0), GXSetTexCopySrc(0, 0,
// 0x280, 0x1E0), GXSetTexCopyDst(0x140, 0xF0, 4, 1), GXCopyTex(word at 0x801887F0, byte at 0x801F7A83), GXPixModeSync(). It then
// takes the record from func_800B65EC, calls GXSetCopyFilter(byte at record+0x19, record+0x1A, 1, record+0x32) and GXInvalidateTexAll().
// GXCopyTex receives two arguments only; the original leaves r5 and r6 at their stale values there.
// GX addresses: GXSetCopyFilter 0x800A6684, GXSetTexCopySrc 0x800A60AC, GXSetTexCopyDst 0x800A615C, GXCopyTex 0x800A6A08,
// GXPixModeSync 0x800A5964, GXInvalidateTexAll 0x800A7B34.
void func_800B8248(void) {
    if (reinterpret_cast<uint32_t (*)(void)>(0x800B7F84u)() == 0u) {
        return;
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A6684u)(0u, 0u, 0u, 0u);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A60ACu)(0u, 0u, 0x280u, 0x1E0u);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A615Cu)(0x140u, 0xF0u, 4u, 1u);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800A6A08u)(
        *reinterpret_cast<volatile uint32_t *>(0x801887F0u), *reinterpret_cast<volatile uint8_t *>(0x801F7A83u));
    reinterpret_cast<void (*)(void)>(0x800A5964u)();
    const uint32_t record = reinterpret_cast<uint32_t (*)(void)>(0x800B65ECu)();
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A6684u)(
        *reinterpret_cast<volatile uint8_t *>(record + 0x19u), record + 0x1Au, 1u, record + 0x32u);
    reinterpret_cast<void (*)(void)>(0x800A7B34u)();
}

// Original 0x800C44A8: returns when the word at argument1+0x88 is 2. Otherwise clears every entry of the table at 0x8020901C that equals
// argument1 (the table has the count word at 0x80259790 entries). When the word at argument1+4 is nonzero it calls
// func_800CEC64(that word, -10000), func_800CCB28(that word, 0), and then func_800D00C8(argument1 + 8) when that address is nonzero.
void func_800C44A8(uint32_t argument1) {
    if (*reinterpret_cast<volatile uint32_t *>(argument1 + 0x88u) == 2u) {
        return;
    }
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x80259790u);
    for (uint32_t index = 0u; index < count; ++index) {
        volatile uint32_t *slot = reinterpret_cast<volatile uint32_t *>(0x8020901Cu + index * 4u);
        if (*slot == argument1) {
            *slot = 0u;
        }
    }
    const uint32_t child = *reinterpret_cast<volatile uint32_t *>(argument1 + 4u);
    if (child == 0u) {
        return;
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CEC64u)(child, 0xFFFFD8F0u);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CCB28u)(*reinterpret_cast<volatile uint32_t *>(argument1 + 4u), 0u);
    if (argument1 + 8u != 0u) {
        reinterpret_cast<void (*)(uint32_t)>(0x800D00C8u)(argument1 + 8u);
    }
}

// Original 0x800ABED8: with interrupts disabled, reads the block pointed to by the word at 0x802596A8. If bit 0x4 of its +0xC word is
// clear, restores interrupts and returns 0. Otherwise clears that bit, masks the word at 0xCC006828 with 0x405, restores interrupts and
// returns 1. OSDisableInterrupts is at 0x8008B060 and OSRestoreInterrupts at 0x8008B088.
int32_t func_800ABED8(void) {
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    const uint32_t block = *reinterpret_cast<volatile uint32_t *>(0x802596A8u);
    if ((*reinterpret_cast<volatile uint32_t *>(block + 0xCu) & 0x4u) == 0u) {
        reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
        return 0;
    }
    *reinterpret_cast<volatile uint32_t *>(block + 0xCu) = *reinterpret_cast<volatile uint32_t *>(block + 0xCu) & ~0x4u;
    *reinterpret_cast<volatile uint32_t *>(0xCC006828u) = *reinterpret_cast<volatile uint32_t *>(0xCC006828u) & 0x405u;
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
    return 1;
}

// Original 0x80082334: round-toward-zero helper on single-precision bits. Exponent e = ((bits >> 23) & 0xFF) - 127.
// e > 22: returns the argument, or argument + argument when e == 128. e in 0..22 with a fraction: when argument + 1e30f > 0 the
// result truncates the fraction (adding 0x00800000 >> e first for negative bits); otherwise the argument is returned.
// e < 0: when argument + 1e30f > 0 returns -0.0 for -0.0, -1.0 for negative values and +0.0 otherwise; otherwise the argument.
// The 1e30f constant is at 0x80259490 and 0.0f at 0x80259494.
float func_80082334(float argument1) {
    union {
        float value;
        uint32_t bits;
    } converter;
    converter.value = argument1;
    uint32_t bits = converter.bits;
    const int32_t exponent = static_cast<int32_t>((bits >> 23) & 0xFFu) - 127;
    union {
        uint32_t bits;
        float value;
    } large;
    large.bits = 0x7149F2CAu;
    const float sum = argument1 + large.value;
    if (exponent > 22) {
        if (exponent == 128) {
            return argument1 + argument1;
        }
        return argument1;
    }
    if (exponent >= 0) {
        const uint32_t mask = 0x007FFFFFu >> static_cast<uint32_t>(exponent);
        if ((bits & mask) == 0u) {
            return argument1;
        }
        if (!(sum > 0.0f)) {
            return argument1;
        }
        if (static_cast<int32_t>(bits) >= 0) {
            bits &= ~mask;
        } else {
            bits = (bits + (0x00800000u >> static_cast<uint32_t>(exponent))) & ~mask;
        }
        converter.bits = bits;
        return converter.value;
    }
    if (!(sum > 0.0f)) {
        return argument1;
    }
    if (static_cast<int32_t>(bits) < 0) {
        if ((bits & 0x7FFFFFFFu) == 0u) {
            return argument1;
        }
        converter.bits = 0xBF800000u;
        return converter.value;
    }
    converter.bits = 0u;
    return converter.value;
}

// Original 0x800C53BC: for the entry of the 0x64-byte table at 0x8020741C selected by argument1, does nothing when its word at +0x5C
// is zero. Otherwise it looks at the first 0xF0-byte record at 0x8020921C only (the scan counter exits after one step): when that record's
// word at +4 is nonzero and its word at +0 equals the entry address, it clears the record's +4, +0x80, +0x84 and +0xE4 words and
// remembers slot 0. Then it calls func_800C4E58(argument1) and func_800C4CF0(argument1) and, when slot 0 was found, func_800C6C00(record).
void func_800C53BC(uint32_t argument1) {
    const uint32_t entry = 0x8020741Cu + argument1 * 0x64u;
    if (*reinterpret_cast<volatile uint32_t *>(entry + 0x5Cu) == 0u) {
        return;
    }
    int32_t found = -1;
    uint32_t slot = 0u;
    uint32_t record = 0x8020921Cu;
    for (;;) {
        if (*reinterpret_cast<volatile uint32_t *>(record + 4u) != 0u && *reinterpret_cast<volatile uint32_t *>(record) == entry) {
            *reinterpret_cast<volatile uint32_t *>(record + 4u) = 0u;
            found = static_cast<int32_t>(slot);
            *reinterpret_cast<volatile uint32_t *>(record + 0x80u) = 0u;
            *reinterpret_cast<volatile uint32_t *>(record + 0x84u) = 0u;
            *reinterpret_cast<volatile uint32_t *>(record + 0xE4u) = 0u;
            break;
        }
        record += 0xF0u;
        slot += 1u;
        if (slot != 0u) {
            break;
        }
    }
    reinterpret_cast<void (*)(uint32_t)>(0x800C4E58u)(argument1);
    reinterpret_cast<void (*)(uint32_t)>(0x800C4CF0u)(argument1);
    if (found > -1) {
        reinterpret_cast<void (*)(uint32_t)>(0x800C6C00u)(0x8020921Cu + static_cast<uint32_t>(found) * 0xF0u);
    }
}

// Original 0x800A290C (DummyLen): a tick-seeded generator. The state word at 0x80259638 is seeded from OSGetTick and advanced by the LCG
// state * 0x41C64E6D + 0x3039; the value is ((state >> 16) & 0x1F) + 1. While the value is below 4 and fewer than 10 retries have run,
// the state is replaced by OSGetTick() shifted left by a shift that cycles 1..16, and the LCG step is applied again. Returns the value,
// or 4 when the value is below 4. OSGetTick is at 0x8008E860 (bl sites 0x800A292C and 0x800A295C).
uint32_t DummyLen(void) {
    volatile uint32_t *state = reinterpret_cast<volatile uint32_t *>(0x80259638u);
    *state = reinterpret_cast<uint32_t (*)(void)>(0x8008E860u)();
    *state = *state * 0x41C64E6Du + 0x3039u;
    uint32_t value = ((*state >> 16) & 0x1Fu) + 1u;
    uint32_t shift = 1u;
    uint32_t retries = 0u;
    while (static_cast<int32_t>(value) < 4 && retries < 10u) {
        const uint32_t tick = reinterpret_cast<uint32_t (*)(void)>(0x8008E860u)();
        *state = tick << shift;
        shift += 1u;
        if (shift > 0x10u) {
            shift = 1u;
        }
        retries += 1u;
        *state = *state * 0x41C64E6Du + 0x3039u;
        value = ((*state >> 16) & 0x1Fu) + 1u;
    }
    return static_cast<int32_t>(value) < 4 ? 4u : value;
}

// Original 0x80080E08: returns 0 unless the word at 0x80183D00 is 0xFFFF8000. Then, by argument1: 0 clears the byte at 0x801ED411; 1 stores 1 there;
// 2 clears the byte at 0x801ED410 and calls func_80080894; 3 stores 1 at 0x801ED410 and calls func_800808B4 (these two set the 0x80000000 bit
// of the result); any other value changes nothing. The result is ((byte 0x801ED410) << 8) | high bit | (byte 0x801ED411).
uint32_t func_80080E08(uint32_t argument1) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80183D00u) != 0xFFFF8000u) {
        return 0u;
    }
    uint32_t high = 0u;
    if (argument1 == 0u) {
        *reinterpret_cast<volatile uint8_t *>(0x801ED411u) = 0u;
    } else if (argument1 == 1u) {
        *reinterpret_cast<volatile uint8_t *>(0x801ED411u) = 1u;
    } else if (argument1 == 2u) {
        *reinterpret_cast<volatile uint8_t *>(0x801ED410u) = 0u;
        reinterpret_cast<void (*)(void)>(0x80080894u)();
        high = 0x80000000u;
    } else if (argument1 == 3u) {
        *reinterpret_cast<volatile uint8_t *>(0x801ED410u) = 1u;
        reinterpret_cast<void (*)(void)>(0x800808B4u)();
        high = 0x80000000u;
    }
    return (static_cast<uint32_t>(*reinterpret_cast<volatile uint8_t *>(0x801ED410u)) << 8) | high |
        static_cast<uint32_t>(*reinterpret_cast<volatile uint8_t *>(0x801ED411u));
}

// Original 0x800A2598: returns -128 unless the channel (argument1) is 0 or 1. Gets the control block for the channel through
// __CARDGetControlBlock (0x8009E3AC) and returns its status when negative. Otherwise XORs the words at +0, +8, +0x10 and +0x18 of the
// data block at the block's +0x80 pointer into output[0], and the words at +4, +0xC, +0x14 and +0x1C into output[1], then returns the
// result of __CARDPutControlBlock(block) (0x8009E464).
int32_t func_800A2598(int32_t argument1, uint32_t argument2) {
    if (argument1 < 0 || argument1 >= 2) {
        return -128;
    }
    uint32_t block = 0u;
    const int32_t status = reinterpret_cast<int32_t (*)(int32_t, uint32_t *)>(0x8009E3ACu)(argument1, &block);
    if (status < 0) {
        return status;
    }
    const uint32_t data = *reinterpret_cast<volatile uint32_t *>(block + 0x80u);
    const uint32_t even = *reinterpret_cast<volatile uint32_t *>(data) ^ *reinterpret_cast<volatile uint32_t *>(data + 8u) ^
        *reinterpret_cast<volatile uint32_t *>(data + 0x10u) ^ *reinterpret_cast<volatile uint32_t *>(data + 0x18u);
    const uint32_t odd = *reinterpret_cast<volatile uint32_t *>(data + 4u) ^ *reinterpret_cast<volatile uint32_t *>(data + 0xCu) ^
        *reinterpret_cast<volatile uint32_t *>(data + 0x14u) ^ *reinterpret_cast<volatile uint32_t *>(data + 0x1Cu);
    *reinterpret_cast<volatile uint32_t *>(argument2) = even;
    *reinterpret_cast<volatile uint32_t *>(argument2 + 4u) = odd;
    return reinterpret_cast<int32_t (*)(uint32_t)>(0x8009E464u)(block);
}

// Original 0x800B9BD0: GX clear and copy-out. Calls GXSetAlphaUpdate(1); copies the three bytes at 0x801F7A88..0x801F7A8A into
// 0x8018875C..0x8018875E and passes the word copy at 0x8018875C (through a stack copy, as the original does) with 0x00FFFFFF to
// GXSetCopyClear; then calls the gate func_800B7F84 and passes GXCopyDisp the word at 0x8018876C and the byte at 0x801F7A80 when the
// gate is zero (0 otherwise). Afterwards it stores 0x80188768 at 0x8018876C when the word there equals 0x80188764, or 0x80188764
// otherwise, then calls GXDrawDone and func_800B19B8. GX: GXSetAlphaUpdate 0x800AA6AC, GXSetCopyClear 0x800A660C, GXCopyDisp
// 0x800A68A0, GXDrawDone 0x800A58E4.
void func_800B9BD0(void) {
    reinterpret_cast<void (*)(uint32_t)>(0x800AA6ACu)(1u);
    *reinterpret_cast<volatile uint8_t *>(0x8018875Cu) = *reinterpret_cast<volatile uint8_t *>(0x801F7A88u);
    *reinterpret_cast<volatile uint8_t *>(0x8018875Eu) = *reinterpret_cast<volatile uint8_t *>(0x801F7A8Au);
    *reinterpret_cast<volatile uint8_t *>(0x8018875Du) = *reinterpret_cast<volatile uint8_t *>(0x801F7A89u);
    uint32_t clear_color = *reinterpret_cast<volatile uint32_t *>(0x8018875Cu);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800A660Cu)(reinterpret_cast<uint32_t>(&clear_color), 0x00FFFFFFu);
    uint32_t clear_byte = 0u;
    if (reinterpret_cast<uint32_t (*)(void)>(0x800B7F84u)() == 0u) {
        clear_byte = *reinterpret_cast<volatile uint32_t *>(0x801F7A80u) & 0xFFu;
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800A68A0u)(*reinterpret_cast<volatile uint32_t *>(0x8018876Cu), clear_byte);
    if (*reinterpret_cast<volatile uint32_t *>(0x8018876Cu) == *reinterpret_cast<volatile uint32_t *>(0x80188764u)) {
        *reinterpret_cast<volatile uint32_t *>(0x8018876Cu) = *reinterpret_cast<volatile uint32_t *>(0x80188768u);
    } else {
        *reinterpret_cast<volatile uint32_t *>(0x8018876Cu) = *reinterpret_cast<volatile uint32_t *>(0x80188764u);
    }
    reinterpret_cast<void (*)(void)>(0x800A58E4u)();
    reinterpret_cast<void (*)(void)>(0x800B19B8u)();
}

// UNVERIFIED reconstruction of 0x8009FCC0: a format-check predicate on argument1. When any of the top 16 bits is set, it passes only when argument1 + 0x80000000
// is 4 and the halfword at 0x80259630 is not 0xFFFF. Then the low two bits must be clear and the byte mask (argument1 & 0xFC) must be one of
// 4, 8, 0x10, 0x20, 0x40 or 0x80. The table word at 0x80186FC8 + ((argument1 >> 9) & 0x1C) must be nonzero; the result is 1 when
// ((mask << 17) / that word) is at least 8, otherwise 0.
uint32_t func_8009FCC0(uint32_t argument1) {
    if ((argument1 & 0xFFFF0000u) != 0u) {
        if (argument1 + 0x80000000u != 4u) {
            return 0u;
        }
        if (*reinterpret_cast<volatile uint16_t *>(0x80259630u) == 0xFFFFu) {
            return 0u;
        }
    }
    if ((argument1 & 3u) != 0u) {
        return 0u;
    }
    const uint32_t mask = argument1 & 0xFCu;
    if (mask != 4u && mask != 8u && mask != 0x10u && mask != 0x20u && mask != 0x40u && mask != 0x80u) {
        return 0u;
    }
    const uint32_t value = *reinterpret_cast<volatile uint32_t *>(0x80186FC8u + ((argument1 >> 9) & 0x1Cu));
    if (value == 0u) {
        return 0u;
    }
    return ((mask << 17) / value) >= 8u ? 1u : 0u;
}

// Original 0x8001FB50: returns when the byte at argument1+0xAC is above 1. Otherwise tallies four stack counters: for each entry i (0..3,
// at argument1 + 0x90*i), when the byte at +0x2F28 is not 2, the counter selected by the signed byte at +0x3398 is incremented (bytes,
// wrapping). If every counter is 1 or less, sets the byte at +0xAC to 0 and calls func_80010844(argument1 + 0x20, 0xAE); otherwise sets it
// to 1 and calls func_80010844(argument1 + 0x20, 0x77). The counter index is assumed to be 0..3 (out-of-range indices write outside the
// counters in the original and are not part of the verified input set).
void func_8001FB50(uint32_t argument1) {
    if (*reinterpret_cast<volatile uint8_t *>(argument1 + 0xACu) > 1u) {
        return;
    }
    uint8_t counters[4] = {0u, 0u, 0u, 0u};
    for (uint32_t entry = 0u; entry < 4u; ++entry) {
        const uint32_t base = argument1 + 0x90u * entry;
        if (*reinterpret_cast<volatile uint8_t *>(base + 0x2F28u) != 2u) {
            const int32_t index = static_cast<int8_t>(*reinterpret_cast<volatile uint8_t *>(base + 0x3398u));
            counters[index] = static_cast<uint8_t>(counters[index] + 1u);
        }
    }
    const bool pass = counters[0] <= 1u && counters[1] <= 1u && counters[2] <= 1u && counters[3] <= 1u;
    if (pass) {
        *reinterpret_cast<volatile uint8_t *>(argument1 + 0xACu) = 0u;
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80010844u)(argument1 + 0x20u, 0xAEu);
    } else {
        *reinterpret_cast<volatile uint8_t *>(argument1 + 0xACu) = 1u;
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80010844u)(argument1 + 0x20u, 0x77u);
    }
}

// Original 0x800C1B00: copies the 20 halfwords (40 bytes) at argument1+0x1C to argument2, in order, then calls func_800CCE48(argument3,
// argument2). The halfword copies are contiguous: destination offsets 0..0x26 take source offsets 0x1C..0x42 (the original's interleaved
// stores are the same bytes in the same order).
void func_800C1B00(uint32_t argument1, uint32_t argument2, uint32_t argument3) {
    for (uint32_t offset = 0u; offset < 0x28u; offset += 1u) {
        *reinterpret_cast<volatile uint8_t *>(argument2 + offset) = *reinterpret_cast<volatile uint8_t *>(argument1 + 0x1Cu + offset);
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CCE48u)(argument3, argument2);
}

// Original 0x800BA3AC: GX TEV and alpha state setup with fixed arguments. GXSetTevColorOp(0,0,0,0,1,0) (0x800A849C), GXSetTevColorIn(0,0xF,0xF,
// 0xF,2) (0x800A8414), GXSetTevAlphaOp(0,0xE,0,0,1,0) (0x800A8504), GXSetTevAlphaIn(0,4,7,1,7) (0x800A8458), GXSetAlphaCompare(7,0,1,7,0)
// (0x800A87DC), GXSetTevColor(1, &copy of the word at 0x80188968) (0x800A856C; the color is passed by stack address), GXSetZMode(0,3,0)
// (0x800AA6D8) and GXSetCullMode(0) (0x800A5F94).
void func_800BA3AC(void) {
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A849Cu)(0u, 0u, 0u, 0u, 1u, 0u);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A8414u)(0u, 0xFu, 0xFu, 0xFu, 2u);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A8504u)(0u, 0xEu, 0u, 0u, 1u, 0u);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A8458u)(0u, 4u, 7u, 1u, 7u);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A87DCu)(7u, 0u, 1u, 7u, 0u);
    uint32_t color = *reinterpret_cast<volatile uint32_t *>(0x80188968u);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800A856Cu)(1u, reinterpret_cast<uint32_t>(&color));
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800AA6D8u)(0u, 3u, 0u);
    reinterpret_cast<void (*)(uint32_t)>(0x800A5F94u)(0u);
}

// Original 0x80091C70: SI channel status. With interrupts disabled (OSDisableInterrupts 0x8008B060) it reads the word at 0xCC006438 shifted
// right by (3 - channel) * 8. When bit 0x8 is set and the table word at 0x80185D40 + channel*4 has bit 0x80 clear, that word becomes 8.
// Interrupts are restored (OSRestoreInterrupts 0x8008B088). When bit 0x20 is set, copies the MMIO words at 0xCC006400 + channel*12 +4 and +8
// into 0x801EE1E0 + channel*8 + 0x1C0 and + 0x1C4, sets the word at 0x801EE1E0 + channel*4 + 0x1B0 to 1, and returns 1; otherwise returns 0.
uint32_t func_80091C70(uint32_t argument1) {
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    const uint32_t status = *reinterpret_cast<volatile uint32_t *>(0xCC006438u) >> ((3u - argument1) * 8u);
    if ((status & 0x8u) != 0u) {
        volatile uint32_t *entry = reinterpret_cast<volatile uint32_t *>(0x80185D40u + argument1 * 4u);
        if ((*entry & 0x80u) == 0u) {
            *entry = 8u;
        }
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
    if ((status & 0x20u) != 0u) {
        const uint32_t channel = 0xCC006400u + argument1 * 12u;
        *reinterpret_cast<volatile uint32_t *>(0x801EE1E0u + argument1 * 8u + 0x1C0u) =
            *reinterpret_cast<volatile uint32_t *>(channel + 4u);
        *reinterpret_cast<volatile uint32_t *>(0x801EE1E0u + argument1 * 8u + 0x1C4u) =
            *reinterpret_cast<volatile uint32_t *>(channel + 8u);
        *reinterpret_cast<volatile uint32_t *>(0x801EE1E0u + argument1 * 4u + 0x1B0u) = 1u;
        return 1u;
    }
    return 0u;
}

// Original 0x800C93EC: strncmp. Compares at most argument3 bytes of the strings at argument1 and argument2 and returns the first unsigned byte
// difference (first minus second), or 0 when a zero byte is reached in both or the count runs out. The original's word-at-a-time path is
// used only for aligned blocks whose words are equal and contain no zero byte; it returns the same results as the byte loop below.
int32_t func_800C93EC(uint32_t argument1, uint32_t argument2, uint32_t argument3) {
    for (uint32_t index = 0u; index < argument3; ++index) {
        const uint32_t left = *reinterpret_cast<volatile uint8_t *>(argument1 + index);
        const uint32_t right = *reinterpret_cast<volatile uint8_t *>(argument2 + index);
        if (left != right) {
            return static_cast<int32_t>(left - right);
        }
        if (left == 0u) {
            return 0;
        }
    }
    return 0;
}

// Original 0x800C9264: memmove(argument1 = destination, argument2 = source, argument3 = count). Copies backward from the end when the source is
// below the destination and the destination is below source + count (overlap); otherwise copies forward. Returns the destination. The
// original's word-sized copies are used only for aligned blocks and copy exactly the same bytes as the byte loops below.
uint32_t func_800C9264(uint32_t argument1, uint32_t argument2, uint32_t argument3) {
    if (argument2 < argument1 && argument1 < argument2 + argument3) {
        for (uint32_t index = argument3; index > 0u; --index) {
            *reinterpret_cast<volatile uint8_t *>(argument1 + index - 1u) =
                *reinterpret_cast<volatile uint8_t *>(argument2 + index - 1u);
        }
    } else {
        for (uint32_t index = 0u; index < argument3; ++index) {
            *reinterpret_cast<volatile uint8_t *>(argument1 + index) =
                *reinterpret_cast<volatile uint8_t *>(argument2 + index);
        }
    }
    return argument1;
}

// Original 0x800C1A10: builds eight halfwords from argument1 (a record with words at +0x10 and +0x18 and halfwords at +0x0E, +0x12, +0x1A),
// argument2 (doubled) and argument3 (doubled) and calls four routines on the record pointer stored at 0x80204E20 + slot * 0x98, where slot is
// the word at 0x80259798 + argument4 * 4 (returns 0 when it is negative or the record pointer is zero): func_800CCB84(record, 1, 2b, halfword
// at +0x0E, 2b >> 16), func_800CCC90(record, halfwords), func_800CCA64(record, 0) and func_800C1B00(argument1, scratch, record). Returns
// 0x80204E1C + slot * 0x98.
uint32_t func_800C1A10(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4) {
    const int32_t slot = static_cast<int32_t>(*reinterpret_cast<volatile uint32_t *>(0x80259798u + argument4 * 4u));
    if (slot < 0) {
        return 0u;
    }
    const uint32_t offset = static_cast<uint32_t>(slot) * 0x98u;
    const uint32_t record = *reinterpret_cast<volatile uint32_t *>(0x80204E20u + offset);
    if (record == 0u) {
        return 0u;
    }
    const uint32_t doubled_a = argument2 + argument2;
    const uint32_t doubled_b = argument3 + argument3;
    uint16_t params[8];
    params[0] = 1u;
    params[1] = *reinterpret_cast<volatile uint16_t *>(argument1 + 0x0Eu);
    params[2] = static_cast<uint16_t>((*reinterpret_cast<volatile uint32_t *>(argument1 + 0x10u) + doubled_a) >> 16);
    params[3] = static_cast<uint16_t>(*reinterpret_cast<volatile uint16_t *>(argument1 + 0x12u) + doubled_a);
    params[4] = static_cast<uint16_t>(doubled_b >> 16);
    params[5] = static_cast<uint16_t>(doubled_b);
    params[6] = static_cast<uint16_t>((*reinterpret_cast<volatile uint32_t *>(argument1 + 0x18u) + doubled_a) >> 16);
    params[7] = static_cast<uint16_t>(*reinterpret_cast<volatile uint16_t *>(argument1 + 0x1Au) + doubled_a);
    const uint32_t high_b = doubled_b >> 16;
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800CCB84u)(
        record, 1u, doubled_b, *reinterpret_cast<volatile uint16_t *>(argument1 + 0x0Eu), high_b);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CCC90u)(record, reinterpret_cast<uint32_t>(params));
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CCA64u)(record, 0u);
    uint8_t scratch[0x28];
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800C1B00u)(argument1, reinterpret_cast<uint32_t>(scratch), record);
    return 0x80204E1Cu + offset;
}

// Original 0x8001FC80: for each of four entries i, with entry = argument1 + 0x1CC + 0xA0 * i and the signed mode byte at argument1 + 0x3398 + 0x90 * i:
// mode 0, 1, 2 or 3 calls func_80010700(entry, owner + 0x518 word + 0x468, constant) with the constant 0x800F22C8, 0x800F22D0, 0x800F22D8 or
// 0x800F22E0 respectively, where owner is the word at 0x801A5B44. Other modes do nothing.
void func_8001FC80(uint32_t argument1) {
    for (uint32_t index = 0u; index < 4u; ++index) {
        const uint32_t entry = argument1 + 0x1CCu + 0xA0u * index;
        const int32_t mode = static_cast<int8_t>(*reinterpret_cast<volatile uint8_t *>(argument1 + 0x3398u + 0x90u * index));
        uint32_t constant = 0u;
        if (mode == 0) {
            constant = 0x800F22C8u;
        } else if (mode == 1) {
            constant = 0x800F22D0u;
        } else if (mode == 2) {
            constant = 0x800F22D8u;
        } else if (mode == 3) {
            constant = 0x800F22E0u;
        } else {
            continue;
        }
        const uint32_t owner = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
        const uint32_t pointer = *reinterpret_cast<volatile uint32_t *>(owner + 0x518u) + 0x468u;
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x80010700u)(entry, pointer, constant);
    }
}

// Original 0x800897C8: first-fit allocator. The class table at 0x802599E8 (a pointer B) has a 12-byte entry per class at B + class * 12 whose
// words at +4 (free-list head) and +8 (allocated-list head) are used. The request is rounded up to a multiple of 32 (argument2 + 0x3F, low 5
// bits cleared). The first free block whose size word (+8) is at least that is taken; the search returns 0 when none qualifies. When the
// remainder is at least 0x40 the block is split: the block keeps the request as its size, and the remainder (at block + request, with the
// block's old prev and next links and size = remainder) takes its place in the free list. Otherwise the whole block is unlinked. The block is
// then pushed onto the allocated list (block +4 links it to the previous head, its +0 is 0), and the function returns block + 0x20.
uint32_t func_800897C8(uint32_t argument1, uint32_t argument2) {
    const uint32_t table = *reinterpret_cast<volatile uint32_t *>(0x802599E8u);
    const uint32_t entry = table + argument1 * 12u;
    const uint32_t request = (argument2 + 0x3Fu) & ~0x1Fu;
    uint32_t block = *reinterpret_cast<volatile uint32_t *>(entry + 4u);
    while (block != 0u && static_cast<int32_t>(request) > static_cast<int32_t>(*reinterpret_cast<volatile uint32_t *>(block + 8u))) {
        block = *reinterpret_cast<volatile uint32_t *>(block + 4u);
    }
    if (block == 0u) {
        return 0u;
    }
    const uint32_t size = *reinterpret_cast<volatile uint32_t *>(block + 8u);
    const uint32_t remainder = size - request;
    if (remainder >= 0x40u) {
        *reinterpret_cast<volatile uint32_t *>(block + 8u) = request;
        const uint32_t split = block + request;
        const uint32_t next = *reinterpret_cast<volatile uint32_t *>(block + 4u);
        const uint32_t previous = *reinterpret_cast<volatile uint32_t *>(block);
        *reinterpret_cast<volatile uint32_t *>(split + 8u) = remainder;
        *reinterpret_cast<volatile uint32_t *>(split + 4u) = next;
        *reinterpret_cast<volatile uint32_t *>(split) = previous;
        if (next != 0u) {
            *reinterpret_cast<volatile uint32_t *>(next) = split;
        }
        if (previous != 0u) {
            *reinterpret_cast<volatile uint32_t *>(previous + 4u) = split;
        } else {
            *reinterpret_cast<volatile uint32_t *>(entry + 4u) = split;
        }
    } else {
        const uint32_t next = *reinterpret_cast<volatile uint32_t *>(block + 4u);
        const uint32_t previous = *reinterpret_cast<volatile uint32_t *>(block);
        if (next != 0u) {
            *reinterpret_cast<volatile uint32_t *>(next) = previous;
        }
        if (previous != 0u) {
            *reinterpret_cast<volatile uint32_t *>(previous + 4u) = next;
        } else {
            *reinterpret_cast<volatile uint32_t *>(entry + 4u) = next;
        }
    }
    const uint32_t allocated_head = *reinterpret_cast<volatile uint32_t *>(entry + 8u);
    *reinterpret_cast<volatile uint32_t *>(block + 4u) = allocated_head;
    *reinterpret_cast<volatile uint32_t *>(block) = 0u;
    if (allocated_head != 0u) {
        *reinterpret_cast<volatile uint32_t *>(allocated_head) = block;
    }
    *reinterpret_cast<volatile uint32_t *>(entry + 8u) = block;
    return block + 0x20u;
}

// Original 0x8008E9F0: validates the doubly linked list of argument1's first and second words (as func_8008DFB0 does, previous link +0x2E0, next +0x2E4)
// and then, walking backward from the first node: each node's halfword at +0x2C8 must be 4 and its signed word at +0x2D0 must not decrease along
// the walk (the running maximum starts at 0). Afterwards the result is (word at argument1+0xC > 0) when the word at argument1+8 is nonzero, and
// (word at argument1+0xC == 0) otherwise. Returns 0 or 1.
uint32_t func_8008E9F0(uint32_t argument1) {
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(argument1);
    if (first != 0u && *reinterpret_cast<volatile uint32_t *>(first + 0x2E4u) != 0u) {
        return 0u;
    }
    const uint32_t second = *reinterpret_cast<volatile uint32_t *>(argument1 + 4u);
    if (second != 0u && *reinterpret_cast<volatile uint32_t *>(second + 0x2E0u) != 0u) {
        return 0u;
    }
    int32_t maximum = 0;
    uint32_t current = first;
    while (current != 0u) {
        const uint32_t previous = *reinterpret_cast<volatile uint32_t *>(current + 0x2E0u);
        if (previous != 0u && *reinterpret_cast<volatile uint32_t *>(previous + 0x2E4u) != current) {
            return 0u;
        }
        const uint32_t next = *reinterpret_cast<volatile uint32_t *>(current + 0x2E4u);
        if (next != 0u && *reinterpret_cast<volatile uint32_t *>(next + 0x2E0u) != current) {
            return 0u;
        }
        if (*reinterpret_cast<volatile uint16_t *>(current + 0x2C8u) != 4u) {
            return 0u;
        }
        const int32_t value = static_cast<int32_t>(*reinterpret_cast<volatile uint32_t *>(current + 0x2D0u));
        if (value < maximum) {
            return 0u;
        }
        maximum = value;
        current = previous;
    }
    if (*reinterpret_cast<volatile uint32_t *>(argument1 + 8u) != 0u) {
        return static_cast<int32_t>(*reinterpret_cast<volatile uint32_t *>(argument1 + 0xCu)) > 0 ? 1u : 0u;
    }
    return *reinterpret_cast<volatile uint32_t *>(argument1 + 0xCu) == 0u ? 1u : 0u;
}

// Original 0x800C2DE8: best-fit search over the 12-byte table entries at 0x80204C9C (count word at 0x80259788). Entries whose first word is zero
// are skipped, as are entries smaller than argument1; the smallest remaining entry (earliest on ties) is chosen. Returns 0 when none is chosen.
// When the remainder (entry size - argument1) is at most 0x3FFF, argument2 receives (0, the entry's second word, the entry's size), the entry's
// first word is cleared and the count is decremented. Otherwise argument2 receives (0, the entry's second word, argument1), the entry's
// second word is advanced by argument1 and its size is reduced by argument1. Returns 1 in both cases.
uint32_t func_800C2DE8(uint32_t argument1, uint32_t argument2) {
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x80259788u);
    uint32_t best = 0u;
    for (uint32_t index = 0u; index < count; ++index) {
        const uint32_t entry = 0x80204C9Cu + index * 12u;
        if (*reinterpret_cast<volatile uint32_t *>(entry) == 0u) {
            continue;
        }
        const uint32_t size = *reinterpret_cast<volatile uint32_t *>(entry + 8u);
        if (size < argument1) {
            continue;
        }
        if (best == 0u || *reinterpret_cast<volatile uint32_t *>(best + 8u) > size) {
            best = entry;
        }
    }
    if (best == 0u) {
        return 0u;
    }
    const uint32_t remainder = *reinterpret_cast<volatile uint32_t *>(best + 8u) - argument1;
    if (remainder <= 0x3FFFu) {
        *reinterpret_cast<volatile uint32_t *>(argument2) = 0u;
        *reinterpret_cast<volatile uint32_t *>(argument2 + 4u) = *reinterpret_cast<volatile uint32_t *>(best + 4u);
        *reinterpret_cast<volatile uint32_t *>(argument2 + 8u) = *reinterpret_cast<volatile uint32_t *>(best + 8u);
        *reinterpret_cast<volatile uint32_t *>(best) = 0u;
        *reinterpret_cast<volatile uint32_t *>(0x80259788u) = count - 1u;
        return 1u;
    }
    *reinterpret_cast<volatile uint32_t *>(argument2) = 0u;
    *reinterpret_cast<volatile uint32_t *>(argument2 + 8u) = argument1;
    *reinterpret_cast<volatile uint32_t *>(argument2 + 4u) = *reinterpret_cast<volatile uint32_t *>(best + 4u);
    *reinterpret_cast<volatile uint32_t *>(best + 4u) = *reinterpret_cast<volatile uint32_t *>(best + 4u) + argument1;
    *reinterpret_cast<volatile uint32_t *>(best + 8u) = *reinterpret_cast<volatile uint32_t *>(best + 8u) - argument1;
    return 1u;
}

// UNVERIFIED draft for SIRegisterPollingHandler at 0x800915DC. It disables
// interrupts, returns success if the pointer is already registered, otherwise
// inserts it in the first zero slot, calls func_80091544(1), and restores the
// prior interrupt state. Full static notes are in
// research/SI_REGISTER_POLLING_HANDLER_FIRST_DRAFT.md. No inventory credit.
uint32_t SIRegisterPollingHandler(uint32_t argument1) {
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    const uint32_t table = 0x801EE380u;
    for (uint32_t index = 0; index < 4u; ++index) {
        if (*reinterpret_cast<volatile uint32_t *>(table + index * 4u) == argument1) {
            reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
            return 1u;
        }
    }
    for (uint32_t index = 0; index < 4u; ++index) {
        volatile uint32_t *const slot = reinterpret_cast<volatile uint32_t *>(table + index * 4u);
        if (*slot == 0u) {
            *slot = argument1;
            reinterpret_cast<void (*)(uint32_t)>(0x80091544u)(1u);
            reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
            return 1u;
        }
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
    return 0u;
}

// UNVERIFIED draft for SIInit at 0x8009179C. It initializes four SI record
// sentinels, installs the local 0x80091200 interrupt handler, acknowledges the
// SI status, unmasks the SI interrupt and primes all four channel type queries.
// See research/SI_INIT_FIRST_DRAFT.md; no inventory credit is claimed.
void SIInit(void) {
    reinterpret_cast<void (*)(uint32_t)>(0x80088F94u)(
        *reinterpret_cast<volatile uint32_t *>(0x80259538u));
    const uint32_t records = 0x801EE1E0u;
    for (uint32_t channel = 0; channel < 4u; ++channel)
        *reinterpret_cast<volatile uint32_t *>(records + channel * 0x20u) = 0xFFFFFFFFu;
    *reinterpret_cast<volatile uint32_t *>(0x80185D30u) = 0u;

    reinterpret_cast<void (*)(uint32_t)>(0x80092708u)(0u);
    volatile uint32_t *const si_status = reinterpret_cast<volatile uint32_t *>(0xCC006434u);
    while ((*si_status & 1u) != 0u) { }
    *si_status = 0x80000000u;

    reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x8008B0ACu)(0x14u, 0x80091200u);
    reinterpret_cast<void (*)(uint32_t)>(0x8008B4B0u)(0x800u);
    typedef uint32_t (*GetType)(uint32_t);
    const GetType get_type = reinterpret_cast<GetType>(0x80092298u);
    for (uint32_t channel = 0; channel < 4u; ++channel) (void)get_type(channel);
}

// UNVERIFIED draft for 0x80091850. The assembly treats the six incoming
// arguments as channel, transmit buffer/length, receive buffer/length and
// completion callback. It reserves the channel under interrupt exclusion,
// stages transmit words in SI output registers, writes the command/status word,
// and returns whether this call was accepted. See the dedicated draft note.
uint32_t func_80091850(uint32_t channel, uint32_t transmit_buffer,
                       uint32_t transmit_bytes, uint32_t receive_buffer,
                       uint32_t receive_bytes, uint32_t callback) {
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    const uint32_t globals = 0x80185CE8u;
    if (*reinterpret_cast<volatile uint32_t *>(globals + 0x44u) != 0xFFFFFFFFu) {
        reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
        return 0u;
    }

    const uint32_t error_mask = 0x0F000000u >> (channel * 8u);
    volatile uint32_t *const error_register = reinterpret_cast<volatile uint32_t *>(0xCC006438u);
    *error_register &= error_mask;
    *reinterpret_cast<volatile uint32_t *>(globals + 0x44u) = channel;
    *reinterpret_cast<volatile uint32_t *>(globals + 0x54u) = callback;
    *reinterpret_cast<volatile uint32_t *>(globals + 0x4Cu) = receive_bytes;
    *reinterpret_cast<volatile uint32_t *>(globals + 0x50u) = receive_buffer;

    const uint32_t transmit_words = (transmit_bytes + 3u) >> 2;
    volatile uint32_t *const si_output = reinterpret_cast<volatile uint32_t *>(0xCC006480u);
    const volatile uint32_t *const source = reinterpret_cast<const volatile uint32_t *>(transmit_buffer);
    for (uint32_t word = 0; word < transmit_words; ++word) si_output[word] = source[word];

    volatile uint32_t *const control = reinterpret_cast<volatile uint32_t *>(0xCC006434u);
    const uint32_t original = *control;
    uint32_t command = original;
    uint8_t first = uint8_t(command >> 24);
    first = uint8_t(first | 0x80u);
    first = uint8_t((first & ~0x40u) | (callback != 0u ? 0x40u : 0u));
    const uint8_t tx_length = transmit_bytes == 0x80u ? 0u : uint8_t(transmit_bytes & 0x7Fu);
    const uint8_t rx_length = receive_bytes == 0x80u ? 0u : uint8_t(receive_bytes & 0x7Fu);
    uint8_t last = uint8_t(command);
    last = uint8_t((last & ~0x06u) | ((channel << 1) & 0x06u));
    last = uint8_t(last | 1u);
    command = (uint32_t(first) << 24) | (uint32_t(tx_length) << 16) |
              (uint32_t(rx_length) << 8) | last;
    *control = command;

    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
    return 1u;
}

// UNVERIFIED draft for SIGetResponse at 0x80091D44 (336 bytes). It polls
// SIGetStatus, snapshots two response words when the channel's transfer-done
// bit is set, consumes the per-channel response-pending word, optionally
// copies the snapshot to the caller, and returns whether a response was ready.
uint32_t SIGetResponse(uint32_t channel, uint32_t output_buffer) {
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    const uint32_t records = 0x801EE1E0u;
    const uint32_t status = reinterpret_cast<uint32_t (*)(uint32_t)>(0x80091A5Cu)(channel);
    if ((status & 0x20u) != 0u) {
        const uint32_t registers = 0xCC006400u + channel * 0xCu;
        *reinterpret_cast<volatile uint32_t *>(records + channel * 8u + 0x1C0u) =
            *reinterpret_cast<volatile uint32_t *>(registers + 4u);
        *reinterpret_cast<volatile uint32_t *>(records + channel * 8u + 0x1C4u) =
            *reinterpret_cast<volatile uint32_t *>(registers + 8u);
        *reinterpret_cast<volatile uint32_t *>(records + channel * 4u + 0x1B0u) = 1u;
    }

    volatile uint32_t *const pending = reinterpret_cast<volatile uint32_t *>(records + channel * 4u + 0x1B0u);
    const uint32_t ready = *pending;
    *pending = 0u;
    if (ready != 0u) {
        const uint32_t saved = records + channel * 8u + 0x1C0u;
        *reinterpret_cast<volatile uint32_t *>(output_buffer) =
            *reinterpret_cast<volatile uint32_t *>(saved);
        *reinterpret_cast<volatile uint32_t *>(output_buffer + 4u) =
            *reinterpret_cast<volatile uint32_t *>(saved + 4u);
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
    return ready;
}

// UNVERIFIED local alarm entry at 0x80091E08, used by SITransfer. The alarm
// object address encodes the channel as (alarm - 0x801EE260) / 0x28. A queued
// request is retried through func_80091850; successful submission frees its
// queue slot by restoring the -1 sentinel.
void SITransferAlarmCallback_Unverified(uint32_t alarm_address) {
    const uint32_t channel = (alarm_address - 0x801EE260u) / 0x28u;
    const uint32_t record = 0x801EE1E0u + channel * 0x20u;
    volatile uint32_t *const slot = reinterpret_cast<volatile uint32_t *>(record);
    if (*slot == 0xFFFFFFFFu) return;
    const uint32_t accepted = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t,
        uint32_t, uint32_t, uint32_t)>(0x80091850u)(
            *slot,
            *reinterpret_cast<volatile uint32_t *>(record + 4u),
            *reinterpret_cast<volatile uint32_t *>(record + 8u),
            *reinterpret_cast<volatile uint32_t *>(record + 0xCu),
            *reinterpret_cast<volatile uint32_t *>(record + 0x10u),
            *reinterpret_cast<volatile uint32_t *>(record + 0x14u));
    if (accepted != 0u) *slot = 0xFFFFFFFFu;
}

// UNVERIFIED draft for SITransfer at 0x80091E94 (1,028-byte inventory span).
// The timeout values are the final 64-bit argument pair (high, low). This
// models channel arbitration, immediate start, deadline scheduling, and the
// queued request record. The completion callback at 0x80092000 contains
// further wireless-controller classification and callback dispatch. The
// helper drafts for that callback follow this entry in the candidate file.
uint32_t SITransfer(uint32_t channel, uint32_t transmit_buffer,
                    uint32_t transmit_bytes, uint32_t receive_buffer,
                    uint32_t receive_bytes, uint32_t callback,
                    uint32_t timeout_high, uint32_t timeout_low) {
    const uint32_t records = 0x801EE1E0u;
    const uint32_t record = records + channel * 0x20u;
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    const uint32_t active_channel = *reinterpret_cast<volatile uint32_t *>(record);
    const uint32_t global_channel = *reinterpret_cast<volatile uint32_t *>(0x80185D2Cu);
    if (active_channel != 0xFFFFFFFFu || global_channel == channel) {
        reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
        return 0u;
    }

    const uint64_t now = reinterpret_cast<uint64_t (*)(void)>(0x8008E868u)();
    uint64_t deadline = now;
    if (timeout_high != 0u || timeout_low != 0u) {
        const uint32_t timeout_base = records + channel * 8u + 0x140u;
        const uint64_t offset = (uint64_t(*reinterpret_cast<volatile uint32_t *>(timeout_base)) << 32) |
            *reinterpret_cast<volatile uint32_t *>(timeout_base + 4u);
        deadline = ((uint64_t(timeout_high) << 32) | timeout_low) + offset;
    }

    if (deadline <= now) {
        const uint32_t accepted = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t,
            uint32_t, uint32_t, uint32_t)>(0x80091850u)(channel, transmit_buffer,
                transmit_bytes, receive_buffer, receive_bytes, callback);
        if (accepted != 0u) {
            reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
            return 1u;
        }
    } else {
        const uint32_t alarm = records + channel * 0x28u + 0x80u;
        typedef void (*SetAlarmFn)(uint32_t, uint64_t, uint32_t);
        reinterpret_cast<SetAlarmFn>(0x80089278u)(alarm, deadline - now,
                                                   0x80091E08u);
    }

    *reinterpret_cast<volatile uint32_t *>(record + 0x00u) = channel;
    *reinterpret_cast<volatile uint32_t *>(record + 0x04u) = transmit_buffer;
    *reinterpret_cast<volatile uint32_t *>(record + 0x08u) = transmit_bytes;
    *reinterpret_cast<volatile uint32_t *>(record + 0x0Cu) = receive_buffer;
    *reinterpret_cast<volatile uint32_t *>(record + 0x10u) = receive_bytes;
    *reinterpret_cast<volatile uint32_t *>(record + 0x14u) = callback;
    *reinterpret_cast<volatile uint32_t *>(record + 0x18u) = uint32_t(deadline >> 32);
    *reinterpret_cast<volatile uint32_t *>(record + 0x1Cu) = uint32_t(deadline);
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
    return 1u;
}

// UNVERIFIED static reconstruction of SIGetType at 0x80092298. It returns a
// recent cached type where possible; otherwise it marks the channel pending,
// refreshes the timestamp, and requests a three-word type response through
// SITransfer. The thresholds below preserve the integer operations visible
// in the assembly and have not been checked against an execution trace.
uint32_t SIGetType(uint32_t channel) {
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    const uint32_t status_address = 0x80185D40u + channel * 4u;
    volatile uint32_t *const status_word = reinterpret_cast<volatile uint32_t *>(status_address);
    uint32_t cached_type = *status_word;
    const uint32_t time_record = 0x801EE300u + channel * 8u;
    const uint64_t now = reinterpret_cast<uint64_t (*)(void)>(0x8008E868u)();
    const uint64_t previous = (uint64_t(*reinterpret_cast<volatile uint32_t *>(time_record)) << 32) |
        *reinterpret_cast<volatile uint32_t *>(time_record + 4u);
    const uint64_t elapsed = now - previous;
    const uint32_t polling_mask = *reinterpret_cast<volatile uint32_t *>(0x80185D30u);
    const uint32_t channel_mask = 0x80u >> channel;

    if ((polling_mask & channel_mask) != 0u) {
        if (cached_type != 8u) {
            const uint64_t fresh = reinterpret_cast<uint64_t (*)(void)>(0x8008E868u)();
            *reinterpret_cast<volatile uint32_t *>(time_record) = uint32_t(fresh >> 32);
            *reinterpret_cast<volatile uint32_t *>(time_record + 4u) = uint32_t(fresh);
            reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
            return cached_type;
        }
        *status_word = 0x80u;
        cached_type = 0x80u;
    } else {
        const uint32_t bus_clock = *reinterpret_cast<volatile uint32_t *>(0x800000F8u) >> 2;
        const uint32_t rate = uint32_t((uint64_t(0x10624DD3u) * bus_clock) >> 32) >> 6;
        if (elapsed <= uint64_t(rate) * 0x32u && cached_type != 8u) {
            reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
            return cached_type;
        }
        *status_word = 0x80u;
        if (elapsed > uint64_t(rate) * 0x4Bu) cached_type = 0x80u;
    }

    const uint64_t fresh = reinterpret_cast<uint64_t (*)(void)>(0x8008E868u)();
    *reinterpret_cast<volatile uint32_t *>(time_record) = uint32_t(fresh >> 32);
    *reinterpret_cast<volatile uint32_t *>(time_record + 4u) = uint32_t(fresh);
    const uint32_t timeout_clock = *reinterpret_cast<volatile uint32_t *>(0x800000F8u) >> 2;
    const uint32_t timeout_scaled = uint32_t((uint64_t(0x431BDE83u) * timeout_clock) >> 32) >> 15;
    const uint32_t timeout = (timeout_scaled * 0x41u) >> 3;
    reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t,
        uint32_t, uint32_t, uint32_t, uint32_t)>(0x80091E94u)(
            channel, 0x80259A84u, 1u, status_address, 3u, 0x80092000u, 0u, timeout);
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
    return cached_type;
}

// UNVERIFIED translation of SIGetTypeAsync at 0x8009245C. Pending requests
// register the callback in the channel's four-entry table, suppressing
// duplicates; completed requests invoke the callback immediately while the
// outer interrupt lock is still held, matching the observed control flow.
uint32_t SIGetTypeAsync(uint32_t channel, uint32_t callback) {
    const uint32_t outer_interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    const uint32_t result = SIGetType(channel);
    const uint32_t status = *reinterpret_cast<volatile uint32_t *>(0x80185D40u + channel * 4u);
    if ((status & 0x80u) != 0u) {
        volatile uint32_t *const slots = reinterpret_cast<volatile uint32_t *>(
            0x801EE340u + channel * 0x10u);
        for (uint32_t i = 0u; i < 4u; ++i) {
            if (slots[i] == callback) break;
            if (slots[i] == 0u) {
                slots[i] = callback;
                break;
            }
        }
    } else {
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(callback)(channel, result);
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(outer_interrupts);
    return result;
}

// UNVERIFIED translation of SISetSamplingRate at 0x80092708. It clamps the
// sampling index to 0..11, selects one of three XYNTSC table regions based on
// VI TV format, doubles the X value for the alternate field, and calls the
// local SISetXY routine. The table and MMIO values remain game-specific data.
void SISetSamplingRate(uint32_t sampling_index) {
    if (sampling_index > 11u) sampling_index = 11u;
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    *reinterpret_cast<volatile uint32_t *>(0x80189A90u) = sampling_index;

    uint32_t table = 0x80185E00u;
    const int32_t tv_format = reinterpret_cast<int32_t (*)(void)>(0x800AA4B8u)();
    if (tv_format == 1) {
        table += 0x30u;
    } else if (tv_format != 0 && tv_format != 2 && tv_format != 5) {
        reinterpret_cast<void (*)(uint32_t)>(0x8008A9B4u)(table + 0x60u);
        sampling_index = 0u;
    }

    const uint32_t field = *reinterpret_cast<volatile uint16_t *>(0xCC00206Cu) & 1u;
    const uint32_t x = *reinterpret_cast<volatile uint16_t *>(table + sampling_index * 4u);
    const uint32_t y = *reinterpret_cast<volatile uint8_t *>(table + sampling_index * 4u + 2u);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80091AFCu)(x * (field != 0u ? 2u : 1u), y);
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
}

// UNVERIFIED high-level draft for the audio stream state dispatcher at
// 0x8009D2A0. It translates the visible state transitions and callback gates;
// helper labels later in the 1,280-byte inventory span are not covered here.
void func_8009D2A0_Unverified(uint32_t requested_state) {
    volatile uint32_t *const current = reinterpret_cast<volatile uint32_t *>(0x80259CB4u);
    volatile uint32_t *const stream_ptr = reinterpret_cast<volatile uint32_t *>(0x80259CA8u);
    if (*current == requested_state || *current == 3u) return;

    if (requested_state == 0u) {
        if (*stream_ptr == 0u) return;
        *current = 3u;
        reinterpret_cast<void (*)(uint32_t)>(0x8009AE2Cu)(0u);
        reinterpret_cast<void (*)(uint32_t)>(0x8009AE58u)(0u);
        reinterpret_cast<void (*)(uint32_t)>(0x8009AB6Cu)(0u);
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800951DCu)(
            0x801EF8C0u, 0x8009D250u);
        return;
    }

    if (requested_state == 1u) {
        if (*current == 2u) {
            reinterpret_cast<void (*)(uint32_t)>(0x8009AE2Cu)(
                *reinterpret_cast<volatile uint8_t *>(0x80259CC8u));
            reinterpret_cast<void (*)(uint32_t)>(0x8009AE58u)(
                *reinterpret_cast<volatile uint8_t *>(0x80259CC9u));
            reinterpret_cast<void (*)(void)>(0x8009AB48u)();
            reinterpret_cast<void (*)(uint32_t)>(0x8009AB60u)(
                *reinterpret_cast<volatile uint32_t *>(0x80259CC4u));
            reinterpret_cast<void (*)(uint32_t)>(0x8009AB6Cu)(1u);
            *current = 1u;
            const uint32_t object = *stream_ptr;
            if (object != 0u) {
                const uint32_t fn = *reinterpret_cast<volatile uint32_t *>(object + 0x10u);
                const uint32_t flags = *reinterpret_cast<volatile uint32_t *>(object + 0x0Cu);
                if (fn != 0u && (flags & 1u) != 0u)
                    reinterpret_cast<void (*)(void)>(fn)();
            }
        } else {
            const uint32_t object = *stream_ptr;
            if (object != 0u) {
                *current = 3u;
                reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x80093190u)(
                    object + 0x14u, 0u, 0u, 0x8009D154u);
            } else {
                *current = 1u;
            }
        }
        *reinterpret_cast<volatile uint32_t *>(0x80259CD0u) = 0u;
        return;
    }

    if (requested_state == 2u) {
        reinterpret_cast<void (*)(uint32_t)>(0x8009AB6Cu)(0u);
        if (*current == 1u) *current = 2u;
        const uint32_t object = *stream_ptr;
        if (object != 0u) {
            const uint32_t fn = *reinterpret_cast<volatile uint32_t *>(object + 0x10u);
            const uint32_t flags = *reinterpret_cast<volatile uint32_t *>(object + 0x0Cu);
            if (fn != 0u && (flags & 4u) != 0u)
                reinterpret_cast<void (*)(void)>(fn)();
        }
        return;
    }

    if (requested_state == 4u && *current == 0u) {
        const uint32_t object = *stream_ptr;
        if (object != 0u) {
            *current = 3u;
            reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x80093190u)(
                object + 0x14u, 0u, 0u, 0x8009D1D8u);
        }
        *reinterpret_cast<volatile uint32_t *>(0x80259CD0u) = 0u;
    }
}
// UNVERIFIED local completion callback at 0x8009D484. It clears the active
// per-slot CARD flag, releases the slot, cancels its alarm, then reports the
// card error to the registered callbacks when their state gates permit.
void CARDStreamAbortCallback_Unverified(uint32_t slot) {
    const uint32_t block = 0x801FF950u + slot * 0x110u;
    volatile uint32_t *const active = reinterpret_cast<volatile uint32_t *>(block);
    if (*active == 0u) return;
    *active = 0u;
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8008F668u)(slot, 0u);
    reinterpret_cast<void (*)(uint32_t)>(0x800892E0u)(block + 0xE0u);

    uint32_t callback = *reinterpret_cast<volatile uint32_t *>(block + 0xCCu);
    if (callback != 0u) {
        *reinterpret_cast<volatile uint32_t *>(block + 0xCCu) = 0u;
        reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(slot, -3);
    }
    volatile uint32_t *const pending = reinterpret_cast<volatile uint32_t *>(block + 4u);
    if (*pending != 0xFFFFFFFFu) *pending = 0xFFFFFFFDu;

    callback = *reinterpret_cast<volatile uint32_t *>(block + 0xC4u);
    if (callback != 0u && *reinterpret_cast<volatile uint32_t *>(block + 0x24u) >= 7u) {
        *reinterpret_cast<volatile uint32_t *>(block + 0xC4u) = 0u;
        reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(slot, -3);
    }
}

// UNVERIFIED local CARD read/retry callback at 0x8009D55C.
void CARDStreamReadRetryCallback_Unverified(uint32_t slot) {
    const uint32_t block = 0x801FF950u + slot * 0x110u;
    reinterpret_cast<void (*)(uint32_t)>(0x800892E0u)(block + 0xE0u);
    if (*reinterpret_cast<volatile uint32_t *>(block) == 0u) return;

    int32_t result;
    uint8_t status = 0u;
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x80090314u)(slot, 0u, 0u) == 0) {
        result = -128;
        // The assembly callback path does not call EXIUnlock on this branch.
    } else {
        result = reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x8009D860u)(
            slot, static_cast<uint32_t>(reinterpret_cast<uintptr_t>(&status)));
        if (result >= 0) result = reinterpret_cast<int32_t (*)(uint32_t)>(0x8009D950u)(slot);
        if (result >= 0) {
            result = (status & 0x18u) != 0u ? -5 : 0;
            if (result == -5) {
                volatile int32_t *const retries = reinterpret_cast<volatile int32_t *>(block + 0xA8u);
                --*retries;
                if (*retries > 0) {
                    result = reinterpret_cast<int32_t (*)(uint32_t)>(0x8009DAA0u)(slot);
                    if (result >= 0) return;
                    // func_8009DAA0's failure branch proceeds directly to callback.
                    uint32_t callback = *reinterpret_cast<volatile uint32_t *>(block + 0xCCu);
                    if (callback != 0u) {
                        *reinterpret_cast<volatile uint32_t *>(block + 0xCCu) = 0u;
                        reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(slot, result);
                    }
                    return;
                }
            } else {
                reinterpret_cast<void (*)(uint32_t)>(0x80090408u)(slot);
                uint32_t callback = *reinterpret_cast<volatile uint32_t *>(block + 0xCCu);
                if (callback != 0u) {
                    *reinterpret_cast<volatile uint32_t *>(block + 0xCCu) = 0u;
                    reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(slot, result);
                }
                return;
            }
        }
        // CARDReadStatus/CARD sync errors and exhausted -5 retry unlock EXI.
        reinterpret_cast<void (*)(uint32_t)>(0x80090408u)(slot);
    }

    uint32_t callback = *reinterpret_cast<volatile uint32_t *>(block + 0xCCu);
    if (callback != 0u) {
        *reinterpret_cast<volatile uint32_t *>(block + 0xCCu) = 0u;
        reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(slot, result);
    }
}

// UNVERIFIED local EXI completion callback at 0x8009D674.
// UNVERIFIED helper at 0x8009E71C: return the current CARD buffer pointer.
uint32_t func_8009E71C_Unverified(uint32_t block) {
    return *reinterpret_cast<volatile uint32_t *>(block + 0x88u);
}

// UNVERIFIED local completion callback at 0x8009E724. On success it toggles
// the active 0x2000-byte card buffer and copies the newly selected page, then
// updates/releases the control block and dispatches the stored callback.
void CARDReadBufferComplete_Unverified(uint32_t slot, int32_t result) {
    const uint32_t block = 0x801FF950u + slot * 0x110u;
    if (result >= 0) {
        const uint32_t base = *reinterpret_cast<volatile uint32_t *>(block + 0x80u);
        const uint32_t current = *reinterpret_cast<volatile uint32_t *>(block + 0x88u);
        const uint32_t first = base + 0x6000u;
        const uint32_t second = base + 0x8000u;
        const uint32_t destination = current == first ? second : first;
        const uint32_t source = current == first ? first : second;
        *reinterpret_cast<volatile uint32_t *>(block + 0x88u) = destination;
        volatile uint8_t *dst = reinterpret_cast<volatile uint8_t *>(destination);
        volatile uint8_t *src = reinterpret_cast<volatile uint8_t *>(source);
        for (uint32_t i = 0u; i < 0x2000u; ++i) dst[i] = src[i];
    }
    if (*reinterpret_cast<volatile uint32_t *>(block + 0xD0u) == 0u)
        reinterpret_cast<int32_t (*)(uint32_t)>(0x8009E464u)(block);
    const uint32_t callback = *reinterpret_cast<volatile uint32_t *>(block + 0xD8u);
    if (callback != 0u) {
        *reinterpret_cast<volatile uint32_t *>(block + 0xD8u) = 0u;
        reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(slot, result);
    }
}

// UNVERIFIED CARD buffer-copy completion entry at 0x8009E7F8. A nonnegative
// result from func_800A3AD8 means asynchronous completion remains pending; a
// negative result is routed immediately through the shared completion path.
void CARDReadBufferAsyncComplete_Unverified(uint32_t slot, int32_t result) {
    const uint32_t block = 0x801FF950u + slot * 0x110u;
    int32_t started = result;
    if (started >= 0) {
        started = reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t,
            uint32_t, uint32_t)>(0x800A3AD8u)(
                slot,
                (*reinterpret_cast<volatile uint32_t *>(block + 0x0Cu) *
                 ((*reinterpret_cast<volatile uint32_t *>(block + 0x88u) -
                   *reinterpret_cast<volatile uint32_t *>(block + 0x80u)) >> 13)),
                0x2000u,
                *reinterpret_cast<volatile uint32_t *>(block + 0x88u),
                0x8009E724u);
    }
    if (started >= 0) return;
    if (*reinterpret_cast<volatile uint32_t *>(block + 0xD0u) == 0u)
        reinterpret_cast<int32_t (*)(uint32_t)>(0x8009E464u)(block);
    const uint32_t callback = *reinterpret_cast<volatile uint32_t *>(block + 0xD8u);
    if (callback != 0u) {
        *reinterpret_cast<volatile uint32_t *>(block + 0xD8u) = 0u;
        reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(slot, started);
    }
}
// UNVERIFIED reconstruction of func_8009DAA0 at 0x8009DAA0. It selects the
// EXI slot, schedules command-dependent retry alarms, issues the immediate
// command/optional data transfer, and starts the asynchronous transfer state.
int32_t func_8009DAA0_Unverified(uint32_t slot) {
    const uint32_t block = 0x801FF950u + slot * 0x110u;
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x8008FB54u)(slot, 0u, 4u) == 0) {
        reinterpret_cast<void (*)(uint32_t)>(0x80090408u)(slot);
        return -3;
    }
    reinterpret_cast<void (*)(uint32_t)>(0x800892E0u)(block + 0xE0u);

    const uint8_t command = *reinterpret_cast<volatile uint8_t *>(block + 0x94u);
    const uint32_t bus = *reinterpret_cast<volatile uint32_t *>(0x800000F8u) >> 2;
    uint64_t delay = 0u;
    bool schedule = false;
    if (command == 0xF4u) {
        const uint32_t millis = uint32_t((uint64_t(0x10624DD3u) * bus) >> 32) >> 6;
        delay = uint64_t(millis) * 100u;
        schedule = true;
    } else if (command == 0xF1u || command == 0xF2u) {
        const int32_t units = (*reinterpret_cast<volatile int32_t *>(block + 0x0Cu) + 0x1FFF) >> 13;
        delay = static_cast<uint64_t>(static_cast<int64_t>(units) * int64_t(uint64_t(bus) * 2u));
        schedule = true;
    }
    if (schedule) {
        reinterpret_cast<void (*)(uint32_t, uint64_t, uint32_t, uint32_t)>(0x80089278u)(
            block + 0xE0u, delay, 0x8009D9FCu, 0u);
    }

    const uint32_t command_length = *reinterpret_cast<volatile uint32_t *>(block + 0xA0u);
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x8008F248u)(
            slot, block + 0x94u, command_length, 1u) == 0) {
        reinterpret_cast<int32_t (*)(uint32_t)>(0x8008FC80u)(slot);
        reinterpret_cast<void (*)(uint32_t)>(0x80090408u)(slot);
        return -3;
    }

    if (command == 0x52u) {
        const uint32_t source = *reinterpret_cast<volatile uint32_t *>(block + 0x80u) + 0x200u;
        const uint32_t length = *reinterpret_cast<volatile uint32_t *>(block + 0x14u);
        if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x8008F248u)(
                slot, source, length, 1u) == 0) {
            reinterpret_cast<int32_t (*)(uint32_t)>(0x8008FC80u)(slot);
            reinterpret_cast<void (*)(uint32_t)>(0x80090408u)(slot);
            return -3;
        }
    }

    const uint32_t field = *reinterpret_cast<volatile uint32_t *>(block + 0xA4u);
    if (field + 0x10000u == 0xFFFFu) {
        reinterpret_cast<int32_t (*)(uint32_t)>(0x8008FC80u)(slot);
        reinterpret_cast<void (*)(uint32_t)>(0x80090408u)(slot);
        return 0;
    }
    const uint32_t transfer_length = command == 0x52u ? 0x200u : 0x80u;
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x8008F2E8u)(
            slot, block + 0xB4u, transfer_length, field, 0x8009D674u) == 0) {
        reinterpret_cast<int32_t (*)(uint32_t)>(0x8008FC80u)(slot);
        reinterpret_cast<void (*)(uint32_t)>(0x80090408u)(slot);
        return -3;
    }
    return 0;
}
// UNVERIFIED reconstruction of func_8009DDDC at 0x8009DDDC. It registers
// optional per-slot callbacks, installs the local probe callback, asks the
// CARD EXI layer to prepare, and schedules the command-dependent retry alarm.
int32_t func_8009DDDC_Unverified(uint32_t slot, uint32_t ready_callback,
                                 uint32_t completion_callback) {
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    const uint32_t block = 0x801FF950u + slot * 0x110u;
    if (*reinterpret_cast<volatile uint32_t *>(block) == 0u) {
        reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
        return -3;
    }
    if (ready_callback != 0u)
        *reinterpret_cast<volatile uint32_t *>(block + 0xC8u) = ready_callback;
    if (completion_callback != 0u)
        *reinterpret_cast<volatile uint32_t *>(block + 0xCCu) = completion_callback;
    *reinterpret_cast<volatile uint32_t *>(block + 0xDCu) = 0x8009DCCCu;

    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x80090314u)(
            slot, 0u, 0x8009D71Cu) == 0) {
        reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
        return -1;
    }
    *reinterpret_cast<volatile uint32_t *>(block + 0xDCu) = 0u;
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x8008FB54u)(slot, 0u, 4u) == 0) {
        reinterpret_cast<void (*)(uint32_t)>(0x80090408u)(slot);
        reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
        return -3;
    }

    reinterpret_cast<void (*)(uint32_t)>(0x800892E0u)(block + 0xE0u);
    const uint8_t command = *reinterpret_cast<volatile uint8_t *>(block + 0x94u);
    const uint32_t bus = *reinterpret_cast<volatile uint32_t *>(0x800000F8u) >> 2;
    uint64_t delay = 0u;
    bool schedule = false;
    if (command == 0xF4u) {
        const uint32_t millis = uint32_t((uint64_t(0x10624DD3u) * bus) >> 32) >> 6;
        delay = uint64_t(millis) * 100u;
        schedule = true;
    } else if (command == 0xF1u || command == 0xF2u) {
        const int32_t units = (*reinterpret_cast<volatile int32_t *>(block + 0x0Cu) + 0x1FFF) >> 13;
        delay = static_cast<uint64_t>(static_cast<int64_t>(units) * int64_t(uint64_t(bus) * 2u));
        schedule = true;
    }
    if (schedule) {
        reinterpret_cast<void (*)(uint32_t, uint64_t, uint32_t, uint32_t)>(0x80089278u)(
            block + 0xE0u, delay, 0x8009D9FCu, 0u);
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
    return 0;
}
// UNVERIFIED reconstruction of __CARDReadStatus at 0x8009D860. It selects
// the EXI device, sends the fixed 0x83000000 status command, reads one byte,
// completes each EXI transfer, and collapses any low-level failure to -3.
int32_t __CARDReadStatus_Unverified(uint32_t slot, uint32_t status_output) {
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x8008FB54u)(slot, 0u, 4u) == 0)
        return -3;
    uint32_t command = 0x83000000u;
    uint32_t failed = 0u;
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x8008EFECu)(
            slot, static_cast<uint32_t>(reinterpret_cast<uintptr_t>(&command)), 2u, 1u, 0u) == 0)
        failed |= 1u;
    if (reinterpret_cast<int32_t (*)(uint32_t)>(0x8008F3D4u)(slot) == 0) failed |= 1u;
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x8008EFECu)(
            slot, status_output, 1u, 0u, 0u) == 0)
        failed |= 1u;
    if (reinterpret_cast<int32_t (*)(uint32_t)>(0x8008F3D4u)(slot) == 0) failed |= 1u;
    if (reinterpret_cast<int32_t (*)(uint32_t)>(0x8008FC80u)(slot) == 0) failed |= 1u;
    return failed != 0u ? -3 : 0;
}
// UNVERIFIED reconstruction of func_8009F1B8. It validates the checksum on
// two adjacent 0x2000-byte CARD pages, reports invalid page indexes/count,
// and when no current page is selected chooses from their signed sequence
// fields and mirrors one page into the selected buffer.
uint32_t func_8009F1B8_Unverified(uint32_t block, uint32_t selected_index_output) {
    uint32_t pages[2] = {};
    uint32_t checksum_fields[2] = {};
    uint32_t invalid_count = 0u;
    uint32_t last_invalid_index = 0u;
    const uint32_t base = *reinterpret_cast<volatile uint32_t *>(block + 0x80u);

    for (uint32_t index = 0u; index < 2u; ++index) {
        const uint32_t page = base + (index + 1u) * 0x2000u;
        pages[index] = page;
        checksum_fields[index] = page + 0x1FC0u;
        uint32_t sum = 0u;
        uint32_t complement = 0u;
        const volatile uint16_t *const words = reinterpret_cast<const volatile uint16_t *>(page);
        for (uint32_t i = 0u; i < 0x1FFCu / 2u; ++i) {
            const uint16_t value = words[i];
            sum += value;
            complement += uint16_t(~value);
        }
        sum &= 0xFFFFu;
        complement &= 0xFFFFu;
        if (sum == 0xFFFFu) sum = 0u;
        if (complement == 0xFFFFu) complement = 0u;
        const uint32_t checksum = *reinterpret_cast<volatile uint32_t *>(checksum_fields[index]);
        if (uint16_t(checksum >> 16) != uint16_t(sum) || uint16_t(checksum) != uint16_t(complement)) {
            *reinterpret_cast<volatile uint32_t *>(block + 0x84u) = 0u;
            last_invalid_index = index;
            ++invalid_count;
        }
    }

    uint32_t selected = last_invalid_index;
    if (invalid_count == 0u) {
        uint32_t current_page = *reinterpret_cast<volatile uint32_t *>(block + 0x84u);
        if (current_page == 0u) {
            const int16_t sequence0 = *reinterpret_cast<volatile int16_t *>(pages[0] + 0x3Au);
            const int16_t sequence1 = *reinterpret_cast<volatile int16_t *>(pages[1] + 0x3Au);
            selected = sequence0 >= sequence1 ? 1u : 0u;
            current_page = pages[selected];
            *reinterpret_cast<volatile uint32_t *>(block + 0x84u) = current_page;
            volatile uint8_t *dst = reinterpret_cast<volatile uint8_t *>(current_page);
            const uint32_t other_page = pages[selected ^ 1u];
            volatile uint8_t *src = reinterpret_cast<volatile uint8_t *>(other_page);
            for (uint32_t i = 0u; i < 0x2000u; ++i) dst[i] = src[i];
        } else {
            selected = current_page == pages[0] ? 0u : 1u;
        }
    }
    if (selected_index_output != 0u)
        *reinterpret_cast<volatile uint32_t *>(selected_index_output) = selected;
    return invalid_count;
}
// UNVERIFIED reconstruction of func_8009F3F8. It checks the data checksum
// pair and zero-field count on the two CARD pages, invalidates the selected
// page pointer when either page fails, and selects/copies a page when none is
// currently selected. This is a distinct page pair from func_8009F1B8.
uint32_t func_8009F3F8_Unverified(uint32_t block, uint32_t selected_index_output) {
    uint32_t pages[2] = {};
    uint32_t invalid_count = 0u;
    uint32_t last_invalid_index = 0u;
    const uint32_t base = *reinterpret_cast<volatile uint32_t *>(block + 0x80u);
    const uint32_t header_halfword_count = *reinterpret_cast<volatile uint16_t *>(block + 0x10u);

    for (uint32_t index = 0u; index < 2u; ++index) {
        const uint32_t page = base + (index + 1u) * 0x2000u;
        pages[index] = page;
        uint32_t sum = 0u;
        uint32_t complement = 0u;
        const volatile uint16_t *const data = reinterpret_cast<const volatile uint16_t *>(page + 4u);
        for (uint32_t i = 0u; i < 0x1FFCu / 2u; ++i) {
            const uint16_t value = data[i];
            sum += value;
            complement += uint16_t(~value);
        }
        sum &= 0xFFFFu;
        complement &= 0xFFFFu;
        if (sum == 0xFFFFu) sum = 0u;
        if (complement == 0xFFFFu) complement = 0u;

        bool valid = (*reinterpret_cast<volatile uint16_t *>(page + 0u) == uint16_t(sum)) &&
                     (*reinterpret_cast<volatile uint16_t *>(page + 2u) == uint16_t(complement));
        if (valid) {
            uint32_t zero_count = 0u;
            const volatile uint16_t *const header = reinterpret_cast<const volatile uint16_t *>(page);
            for (uint32_t field = 5u; field < header_halfword_count; ++field) {
                if (header[field] == 0u) ++zero_count;
            }
            valid = uint16_t(zero_count) == *reinterpret_cast<volatile uint16_t *>(page + 6u);
        }
        if (!valid) {
            *reinterpret_cast<volatile uint32_t *>(block + 0x88u) = 0u;
            last_invalid_index = index;
            ++invalid_count;
        }
    }

    uint32_t selected = last_invalid_index;
    if (invalid_count == 0u) {
        uint32_t selected_page = *reinterpret_cast<volatile uint32_t *>(block + 0x88u);
        if (selected_page == 0u) {
            const int16_t sequence0 = *reinterpret_cast<volatile int16_t *>(pages[0] + 4u);
            const int16_t sequence1 = *reinterpret_cast<volatile int16_t *>(pages[1] + 4u);
            selected = sequence1 >= sequence0 ? 1u : 0u;
            selected_page = pages[selected];
            *reinterpret_cast<volatile uint32_t *>(block + 0x88u) = selected_page;
            volatile uint8_t *const destination = reinterpret_cast<volatile uint8_t *>(selected_page);
            const volatile uint8_t *const source = reinterpret_cast<volatile uint8_t *>(pages[selected ^ 1u]);
            for (uint32_t i = 0u; i < 0x2000u; ++i) destination[i] = source[i];
        } else {
            selected = selected_page == pages[0] ? 0u : 1u;
        }
    }
    if (selected_index_output != 0u)
        *reinterpret_cast<volatile uint32_t *>(selected_index_output) = selected;
    return invalid_count;
}
// UNVERIFIED reconstruction of func_8009F708 (CARD directory/FAT repair).
// This captures the assembly's page selection, chain walk, free-block map
// rebuild, checksum refresh, and asynchronous completion paths. Some details
// of the on-card directory format are deliberately kept in byte offsets.
int32_t func_8009F708_Unverified(uint32_t slot, uint32_t block_size_output, uint32_t callback) {
    if (block_size_output != 0u)
        *reinterpret_cast<volatile uint32_t *>(block_size_output) = 0u;

    uint32_t control = 0u;
    int32_t result = reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x8009E3ACu)(
        slot, reinterpret_cast<uint32_t>(&control));
    if (result < 0) return result;

    result = reinterpret_cast<int32_t (*)(uint32_t)>(0x8009EF34u)(control);
    if (result < 0)
        return reinterpret_cast<int32_t (*)(uint32_t, int32_t)>(0x8009E464u)(control, result);

    uint32_t directory_index = 0u;
    uint32_t fat_index = 0u;
    const uint32_t bad_directory_pages = func_8009F1B8_Unverified(control, reinterpret_cast<uint32_t>(&directory_index));
    const uint32_t bad_fat_pages = func_8009F3F8_Unverified(control, reinterpret_cast<uint32_t>(&fat_index));
    if (bad_directory_pages + bad_fat_pages > 1u)
        return reinterpret_cast<int32_t (*)(uint32_t, int32_t)>(0x8009E464u)(control, -6);

    const uint32_t buffer = *reinterpret_cast<volatile uint32_t *>(control + 0x80u);
    const uint32_t directory_pages[2] = {buffer + 0x2000u, buffer + 0x4000u};
    const uint32_t fat_pages[2] = {buffer + 0x6000u, buffer + 0x18000u};
    bool directory_page_created = false;
    bool fat_page_created = false;
    bool allocation_map_changed = false;

    if (bad_directory_pages + bad_fat_pages == 0u) {
        uint32_t current_directory = *reinterpret_cast<volatile uint32_t *>(control + 0x84u);
        if (current_directory == 0u) {
            current_directory = directory_pages[directory_index & 1u];
            *reinterpret_cast<volatile uint32_t *>(control + 0x84u) = current_directory;
            const uint32_t other = directory_pages[(directory_index ^ 1u) & 1u];
            volatile uint8_t *dst = reinterpret_cast<volatile uint8_t *>(current_directory);
            const volatile uint8_t *src = reinterpret_cast<volatile uint8_t *>(other);
            for (uint32_t i = 0u; i < 0x2000u; ++i) dst[i] = src[i];
            directory_page_created = true;
        } else {
            const uint32_t selected_fat = fat_pages[fat_index & 1u];
            *reinterpret_cast<volatile uint32_t *>(control + 0x88u) = selected_fat;
            const uint32_t other = fat_pages[(fat_index ^ 1u) & 1u];
            volatile uint8_t *dst = reinterpret_cast<volatile uint8_t *>(selected_fat);
            const volatile uint8_t *src = reinterpret_cast<volatile uint8_t *>(other);
            for (uint32_t i = 0u; i < 0x2000u; ++i) dst[i] = src[i];
            fat_page_created = true;
        }
    }

    uint32_t selected_fat = *reinterpret_cast<volatile uint32_t *>(control + 0x88u);
    if (selected_fat == 0u) selected_fat = fat_pages[fat_index & 1u];
    const uint32_t scratch_fat = fat_pages[(fat_index ^ 1u) & 1u];
    volatile uint8_t *scratch = reinterpret_cast<volatile uint8_t *>(scratch_fat);
    for (uint32_t i = 0u; i < 0x2000u; ++i) scratch[i] = 0u;

    const uint32_t directory = *reinterpret_cast<volatile uint32_t *>(control + 0x84u);
    const uint32_t header_halfwords = *reinterpret_cast<volatile uint16_t *>(control + 0x10u);
    const volatile uint8_t *entries = reinterpret_cast<const volatile uint8_t *>(directory);
    const volatile uint16_t *fat = reinterpret_cast<const volatile uint16_t *>(selected_fat);
    volatile uint16_t *usage = reinterpret_cast<volatile uint16_t *>(scratch_fat);
    for (uint32_t entry_index = 0u; entry_index < 127u; ++entry_index) {
        const uint32_t entry = directory + entry_index * 0x40u;
        if (entries[entry_index * 0x40u] == 0xFFu) continue;
        uint16_t block_index = *reinterpret_cast<const volatile uint16_t *>(entry + 0x36u);
        const uint16_t chain_length = *reinterpret_cast<const volatile uint16_t *>(entry + 0x38u);
        uint32_t chain_index = 0u;
        while (block_index != 0xFFFFu && chain_index < chain_length) {
            if (block_index < 5u || block_index >= header_halfwords)
                return reinterpret_cast<int32_t (*)(uint32_t, int32_t)>(0x8009E464u)(control, -6);
            const uint16_t previous_uses = usage[block_index];
            usage[block_index] = uint16_t(previous_uses + 1u);
            if (usage[block_index] > 1u)
                return reinterpret_cast<int32_t (*)(uint32_t, int32_t)>(0x8009E464u)(control, -6);
            block_index = fat[block_index];
            ++chain_index;
        }
        if (chain_index != chain_length || block_index != 0xFFFFu)
            return reinterpret_cast<int32_t (*)(uint32_t, int32_t)>(0x8009E464u)(control, -6);
    }

    uint32_t free_blocks = 0u;
    volatile uint16_t *directory_fat = reinterpret_cast<volatile uint16_t *>(directory + 0x0Au);
    volatile uint16_t *selected_fat_entries = reinterpret_cast<volatile uint16_t *>(selected_fat + 0x0Au);
    for (uint32_t block_index = 5u; block_index < header_halfwords; ++block_index) {
        const uint32_t offset = block_index - 5u;
        const uint16_t directory_value = directory_fat[offset];
        volatile uint16_t &fat_value = selected_fat_entries[offset];
        if (directory_value == 0u) {
            if (fat_value != 0u) {
                fat_value = 0u;
                allocation_map_changed = true;
            }
            ++free_blocks;
        } else if (fat_value < 5u || fat_value >= header_halfwords) {
            if (fat_value != 0xFFFFu)
                return reinterpret_cast<int32_t (*)(uint32_t, int32_t)>(0x8009E464u)(control, -6);
        }
    }
    if (free_blocks != *reinterpret_cast<volatile uint16_t *>(selected_fat + 6u)) {
        *reinterpret_cast<volatile uint16_t *>(selected_fat + 6u) = uint16_t(free_blocks);
        allocation_map_changed = true;
    }

    if (allocation_map_changed) {
        volatile uint16_t *checksum = reinterpret_cast<volatile uint16_t *>(selected_fat);
        checksum[0] = 0u;
        checksum[1] = 0u;
        uint32_t sum = 0u;
        uint32_t complement = 0u;
        const volatile uint16_t *data = reinterpret_cast<const volatile uint16_t *>(selected_fat + 4u);
        for (uint32_t i = 0u; i < 0x1FFCu / 2u; ++i) {
            sum += data[i];
            complement += uint16_t(~data[i]);
        }
        sum &= 0xFFFFu;
        complement &= 0xFFFFu;
        checksum[0] = uint16_t(sum == 0xFFFFu ? 0u : sum);
        checksum[1] = uint16_t(complement == 0xFFFFu ? 0u : complement);
        volatile uint8_t *mirror = reinterpret_cast<volatile uint8_t *>(fat_pages[(fat_index ^ 1u) & 1u]);
        const volatile uint8_t *source = reinterpret_cast<const volatile uint8_t *>(selected_fat);
        for (uint32_t i = 0u; i < 0x2000u; ++i) mirror[i] = source[i];
    }

    if (directory_page_created || fat_page_created || allocation_map_changed) {
        if (block_size_output != 0u)
            *reinterpret_cast<volatile uint32_t *>(block_size_output) = 0x2000u;
        if (directory_page_created)
            return reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x8009ECC0u)(slot, callback);
        return reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x8009EA74u)(
            slot, selected_fat, callback);
    }

    reinterpret_cast<int32_t (*)(uint32_t, int32_t)>(0x8009E464u)(control, 0);
    if (callback != 0u) {
        const uint32_t interrupts = reinterpret_cast<uint32_t (*)()>(0x8008B060u)();
        reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(slot, 0);
        reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
    }
    return 0;
}
// UNVERIFIED reconstruction of func_8009FC98: forward the slot and callback
// to func_8009F708, supplying a local output for the block size and returning
// the callee's result unchanged.
int32_t func_8009FC98_Unverified(uint32_t slot, uint32_t callback) {
    uint32_t block_size = 0u;
    return func_8009F708_Unverified(slot, reinterpret_cast<uint32_t>(&block_size), callback);
}
// UNVERIFIED reconstruction of func_8009FD8C, the CARD mount/volume setup
// path. It preserves the observed argument checks, mount-state fast path,
// format lookup, status/SRAM checks, and transfer setup as source-level logic.
int32_t func_8009FD8C_Unverified(int32_t slot, uint32_t sector_size_output, uint32_t capacity_output) {
    if (slot < 0 || slot >= 2) return -128;
    if ((*reinterpret_cast<volatile uint8_t *>(0x800030E3u) & 0x80u) != 0u) return -3;

    const uint32_t control = 0x801F7950u + uint32_t(slot) * 0x110u;
    const int32_t interrupt_state = reinterpret_cast<int32_t (*)()>(0x8008B060u)();
    int32_t result = 0;
    int32_t error = 0;
    int32_t probe_result = reinterpret_cast<int32_t (*)(int32_t)>(0x8008F8D8u)(slot);
    uint32_t format = 0u;
    uint32_t table_index = 0u;
    uint32_t block_size = 0u;
    uint8_t status = 0u;
    if (probe_result == -1) {
        error = -3;
        goto cleanup;
    }
    if (probe_result == 0) {
        error = -1;
        goto cleanup;
    }

    if (*reinterpret_cast<volatile uint32_t *>(control + 0x00u) != 0u) {
        if (*reinterpret_cast<volatile uint32_t *>(control + 0x24u) < 1u) {
            error = -1;
            goto cleanup;
        }
        if (sector_size_output != 0u)
            *reinterpret_cast<volatile uint32_t *>(sector_size_output) =
                *reinterpret_cast<volatile uint16_t *>(control + 0x08u);
        if (capacity_output != 0u)
            *reinterpret_cast<volatile uint32_t *>(capacity_output) =
                *reinterpret_cast<volatile uint32_t *>(control + 0x0Cu);
        goto cleanup;
    }

    if ((reinterpret_cast<uint32_t (*)(int32_t)>(0x800904E4u)(slot) & 0x10000000u) != 0u) {
        error = -2;
        goto cleanup;
    }
    if (reinterpret_cast<int32_t (*)(int32_t, uint32_t, uint32_t)>(0x80090524u)(
            slot, 0u, reinterpret_cast<uint32_t>(&format)) == 0) {
        error = -1;
        goto cleanup;
    }
    if (func_8009FCC0(format) == 0u) {
        error = -2;
        goto cleanup;
    }

    *reinterpret_cast<volatile uint32_t *>(control + 0x108u) = format;
    *reinterpret_cast<volatile uint16_t *>(control + 0x08u) = uint16_t(format & 0xFCu);
    table_index = (format >> 9u) & 0x1Cu;
    block_size = *reinterpret_cast<volatile uint32_t *>(0x80186FC8u + table_index);
    *reinterpret_cast<volatile uint32_t *>(control + 0x0Cu) = block_size;
    *reinterpret_cast<volatile uint16_t *>(control + 0x10u) =
        uint16_t(((format & 0xFCu) << 17u) / block_size);
    *reinterpret_cast<volatile uint32_t *>(control + 0x14u) =
        *reinterpret_cast<volatile uint32_t *>(0x80186FE8u + ((format >> 6u) & 0x1Cu));

    result = reinterpret_cast<int32_t (*)(int32_t)>(0x8009D950u)(slot);
    if (result < 0) goto cleanup;
    status = 0u;
    result = reinterpret_cast<int32_t (*)(int32_t, uint32_t)>(0x8009D860u)(
        slot, reinterpret_cast<uint32_t>(&status));
    if (result < 0) goto cleanup;
    if (reinterpret_cast<int32_t (*)(int32_t)>(0x8008F860u)(slot) == 0) {
        error = -3;
        goto cleanup;
    }

    if ((status & 0x40u) == 0u) {
        result = reinterpret_cast<int32_t (*)(int32_t, uint32_t)>(0x800A29D0u)(
            slot, control + 0x18u);
        if (result < 0) goto cleanup;
        uint32_t sram = reinterpret_cast<uint32_t (*)()>(0x8008C69Cu)();
        const uint32_t slot_record = sram + uint32_t(slot) * 0x0Cu;
        uint32_t sum = 0u;
        for (uint32_t i = 0u; i < 8u; ++i) {
            const uint8_t value = *reinterpret_cast<volatile uint8_t *>(control + 0x18u + i);
            *reinterpret_cast<volatile uint8_t *>(slot_record + i) = value;
            sum += value;
        }
        *reinterpret_cast<volatile uint8_t *>(sram + uint32_t(slot) + 0x26u) = uint8_t(~sum);
        reinterpret_cast<int32_t (*)(int32_t)>(0x8008CA58u)(1);
    } else {
        *reinterpret_cast<volatile uint32_t *>(control + 0x24u) = 1u;
        uint32_t sram = reinterpret_cast<uint32_t (*)()>(0x8008C69Cu)();
        const uint32_t slot_record = sram + uint32_t(slot) * 0x0Cu;
        uint32_t sum = 0u;
        for (uint32_t i = 0u; i < 8u; ++i)
            sum += *reinterpret_cast<volatile uint8_t *>(slot_record + i);
        if (uint8_t(~sum) != *reinterpret_cast<volatile uint8_t *>(sram + uint32_t(slot) + 0x26u)) {
            error = -5;
            goto cleanup;
        }
    }

    // Initialization continues through the recovered CARD status and DMA
    // setup helpers. The tail's callback bookkeeping is still provisional.
    result = reinterpret_cast<int32_t (*)(int32_t, uint32_t)>(0x8009D7A0u)(slot, 1u);
    if (result < 0) goto cleanup;
    reinterpret_cast<void (*)(int32_t, uint32_t)>(0x8008F668u)(slot, 0x8009D55Cu);
    reinterpret_cast<void (*)(int32_t)>(0x80090408u)(slot);
    result = reinterpret_cast<int32_t (*)(int32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A3998u)(
        slot, *reinterpret_cast<volatile uint32_t *>(control + 0x0Cu) *
                  (*reinterpret_cast<volatile uint32_t *>(control + 0x24u) - 2u),
        0x2000u,
        *reinterpret_cast<volatile uint32_t *>(control + 0x80u) +
            ((*reinterpret_cast<volatile uint32_t *>(control + 0x24u) - 2u) << 13u),
        0x800A0318u);
    if (result >= 0) {
        if (sector_size_output != 0u)
            *reinterpret_cast<volatile uint32_t *>(sector_size_output) = 0x2000u;
        return result;
    }

cleanup:
    reinterpret_cast<void (*)(int32_t)>(0x80090408u)(slot);
    reinterpret_cast<int32_t (*)(uint32_t, int32_t)>(0x8009E464u)(control, error != 0 ? error : result);
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(interrupt_state);
    return error != 0 ? error : result;
}
// UNVERIFIED reconstruction of func_8009FF08, the CARD mount worker. This
// follows the state-0 format negotiation and SRAM checksum branches, then
// schedules a 0x2000-byte read through the mount callback.
int32_t func_8009FF08_Unverified(int32_t slot) {
    const uint32_t control = 0x801F7950u + uint32_t(slot) * 0x110u;
    int32_t result = 0;
    int32_t error = 0;
    uint32_t format = 0u;
    uint32_t block_size = 0u;
    uint32_t table_index = 0u;
    uint32_t state = *reinterpret_cast<volatile uint32_t *>(control + 0x24u);
    uint8_t card_status = 0u;
    uint32_t sram = 0u;
    uint32_t slot_record = 0u;
    uint32_t sum = 0u;
    uint32_t i = 0u;

    if (state == 0u) {
        if (reinterpret_cast<int32_t (*)(int32_t, uint32_t, uint32_t)>(0x80090524u)(
                slot, 0u, reinterpret_cast<uint32_t>(&format)) == 0) {
            error = -3;
            goto fail;
        }
        if (func_8009FCC0(format) == 0u) {
            error = -2;
            goto fail;
        }
        *reinterpret_cast<volatile uint32_t *>(control + 0x108u) = format;
        *reinterpret_cast<volatile uint16_t *>(control + 0x08u) = uint16_t(format & 0xFCu);
        table_index = (format >> 9u) & 0x1Cu;
        block_size = *reinterpret_cast<volatile uint32_t *>(0x80186FC8u + table_index);
        *reinterpret_cast<volatile uint32_t *>(control + 0x0Cu) = block_size;
        *reinterpret_cast<volatile uint16_t *>(control + 0x10u) =
            uint16_t(((uint32_t(*reinterpret_cast<volatile uint16_t *>(control + 0x08u)) << 20u) >> 3u) /
                     block_size);
        *reinterpret_cast<volatile uint32_t *>(control + 0x14u) =
            *reinterpret_cast<volatile uint32_t *>(0x80186FE8u + ((format >> 6u) & 0x1Cu));

        result = reinterpret_cast<int32_t (*)(int32_t)>(0x8009D950u)(slot);
        if (result < 0) { error = result; goto fail; }
        result = reinterpret_cast<int32_t (*)(int32_t, uint32_t)>(0x8009D860u)(
            slot, reinterpret_cast<uint32_t>(&card_status));
        if (result < 0) { error = result; goto fail; }
        if (reinterpret_cast<int32_t (*)(int32_t)>(0x8008F858u)(slot) == 0) {
            error = -3;
            goto fail;
        }

        if ((card_status & 0x40u) == 0u) {
            result = reinterpret_cast<int32_t (*)(int32_t, uint32_t)>(0x800A29D0u)(
                slot, control + 0x18u);
            if (result < 0) { error = result; goto fail; }
            sram = reinterpret_cast<uint32_t (*)()>(0x8008C69Cu)();
            slot_record = sram + uint32_t(slot) * 0x0Cu;
            sum = 0u;
            for (i = 0u; i < 8u; ++i) {
                const uint8_t value = *reinterpret_cast<volatile uint8_t *>(control + 0x18u + i);
                *reinterpret_cast<volatile uint8_t *>(slot_record + i) = value;
                sum += value;
            }
            for (i = 8u; i < 12u; ++i) {
                const uint8_t value = *reinterpret_cast<volatile uint8_t *>(control + 0x18u + i);
                *reinterpret_cast<volatile uint8_t *>(slot_record + i) = value;
                sum += value;
            }
            *reinterpret_cast<volatile uint8_t *>(sram + uint32_t(slot) + 0x26u) = uint8_t(~sum);
            reinterpret_cast<int32_t (*)(int32_t)>(0x8008CA58u)(1);
            return result;
        }

        *reinterpret_cast<volatile uint32_t *>(control + 0x24u) = 1u;
        state = 1u;
        sram = reinterpret_cast<uint32_t (*)()>(0x8008C69Cu)();
        slot_record = sram + uint32_t(slot) * 0x0Cu;
        sum = 0u;
        for (i = 0u; i < 12u; ++i)
            sum += *reinterpret_cast<volatile uint8_t *>(slot_record + i);
        reinterpret_cast<int32_t (*)(int32_t)>(0x8008CA58u)(0);
        if (uint8_t(~sum) != *reinterpret_cast<volatile uint8_t *>(sram + uint32_t(slot) + 0x26u)) {
            error = -5;
            goto fail;
        }
    }

    if (state == 1u) {
        format = *reinterpret_cast<volatile uint32_t *>(control + 0x108u);
        if (format + 0x80000000u == 4u) {
            sram = reinterpret_cast<uint32_t (*)()>(0x8008C69Cu)();
            slot_record = sram + uint32_t(slot) * 0x0Cu;
            const uint16_t saved_id = *reinterpret_cast<volatile uint16_t *>(slot_record);
            reinterpret_cast<int32_t (*)(int32_t)>(0x8008CA58u)(0);
            const uint16_t active_id = *reinterpret_cast<volatile uint16_t *>(0x80259630u);
            if (active_id == 0xFFFFu || saved_id != active_id) {
                error = -2;
                goto fail;
            }
        }
        *reinterpret_cast<volatile uint32_t *>(control + 0x24u) = 2u;
        result = reinterpret_cast<int32_t (*)(int32_t, uint32_t)>(0x8009D7A0u)(slot, 1u);
        if (result < 0) { error = result; goto fail; }
        reinterpret_cast<void (*)(int32_t, uint32_t)>(0x8008F668u)(slot, 0x8009D55Cu);
        reinterpret_cast<void (*)(int32_t)>(0x80090408u)(slot);
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(
            *reinterpret_cast<volatile uint32_t *>(control + 0x80u), 0xA000u);
    }

    state = *reinterpret_cast<volatile uint32_t *>(control + 0x24u);
    result = reinterpret_cast<int32_t (*)(int32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A3998u)(
        slot,
        *reinterpret_cast<volatile uint32_t *>(control + 0x0Cu) * (state - 2u),
        0x2000u,
        *reinterpret_cast<volatile uint32_t *>(control + 0x80u) + ((state - 2u) << 13u),
        0x800A0318u);
    if (result < 0)
        reinterpret_cast<int32_t (*)(uint32_t, int32_t)>(0x8009E464u)(control, result);
    return result;

fail:
    reinterpret_cast<void (*)(int32_t)>(0x80090408u)(slot);
    reinterpret_cast<int32_t (*)(int32_t, int32_t)>(0x800A05F0u)(slot, error);
    return error;
}
// UNVERIFIED source reconstruction of func_8009ED84. It folds a byte-length
// byte range as length/2 halfwords (signed truncation toward zero) into a sum and one's-complement sum,
// then canonicalizes either 0xFFFF accumulator back to zero.
void func_8009ED84_Unverified(uint32_t halfword_source, int32_t byte_length,
                              uint32_t sum_output, uint32_t complement_output) {
    *reinterpret_cast<volatile uint16_t *>(sum_output) = 0u;
    *reinterpret_cast<volatile uint16_t *>(complement_output) = 0u;
    const int32_t count = byte_length / 2;
    uint16_t sum = 0u;
    uint16_t complement = 0u;
    const volatile uint16_t *const words = reinterpret_cast<const volatile uint16_t *>(halfword_source);
    for (int32_t i = 0; i < count; ++i) {
        const uint16_t value = words[i];
        sum = uint16_t(sum + value);
        complement = uint16_t(complement + uint16_t(~value));
    }
    if (sum == 0xFFFFu) sum = 0u;
    if (complement == 0xFFFFu) complement = 0u;
    *reinterpret_cast<volatile uint16_t *>(sum_output) = sum;
    *reinterpret_cast<volatile uint16_t *>(complement_output) = complement;
}
// UNVERIFIED translation of func_8009EF34, the CARD directory/data check.
// It validates the block header and 0x1FC-byte checksum, verifies the 12-byte
// SRAM-derived sequence, then compares the final CARD sequence value.
int32_t func_8009EF34_Unverified(uint32_t block) {
    const uint32_t data = *reinterpret_cast<volatile uint32_t *>(block + 0x80u);
    if (*reinterpret_cast<volatile uint16_t *>(data + 0x20u) != 0u ||
        *reinterpret_cast<volatile uint16_t *>(data + 0x22u) !=
        *reinterpret_cast<volatile uint16_t *>(block + 8u)) return -6;

    uint32_t sum = 0u;
    uint32_t complement = 0u;
    const volatile uint16_t *const words = reinterpret_cast<const volatile uint16_t *>(data);
    for (uint32_t i = 0u; i < 0x1FCu / 2u; ++i) {
        const uint16_t value = words[i];
        sum += value;
        complement += uint16_t(~value);
    }
    sum &= 0xFFFFu;
    complement &= 0xFFFFu;
    if (sum == 0xFFFFu) sum = 0u;
    if (complement == 0xFFFFu) complement = 0u;
    if (*reinterpret_cast<volatile uint16_t *>(data + 0x1FCu) != sum ||
        *reinterpret_cast<volatile uint16_t *>(data + 0x1FEu) != complement) return -6;

    uint32_t sram = reinterpret_cast<uint32_t (*)(void)>(0x8008C69Cu)();
    const uint32_t slot = (block - 0x801FF950u) / 0x110u;
    const uint32_t sram_sequence = sram + slot * 0xCu;
    uint32_t state_high = *reinterpret_cast<volatile uint32_t *>(block + 0x0Cu);
    uint32_t state_low = *reinterpret_cast<volatile uint32_t *>(block + 0x10u);
    for (uint32_t i = 0u; i < 12u; ++i) {
        const uint64_t state = (uint64_t(state_high) << 32) | state_low;
        const uint64_t next = state * 0x41C64E6Du + 0x3039u;
        const uint64_t shifted = next >> 16;
        const uint8_t expected = uint8_t(uint8_t(shifted) +
            *reinterpret_cast<volatile uint8_t *>(sram_sequence + i));
        if (*reinterpret_cast<volatile uint8_t *>(data + i) != expected) {
            reinterpret_cast<void (*)(uint32_t)>(0x8008CA58u)(0u);
            return -6;
        }
        state_high = 0u;
        state_low = uint32_t(shifted) & 0x7FFFu;
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8008CA58u)(0u);
    const uint32_t sequence = reinterpret_cast<uint32_t (*)(void)>(0x8009E36Cu)();
    return *reinterpret_cast<volatile uint16_t *>(data + 0x24u) == uint16_t(sequence) ? 0 : -13;
}
// UNVERIFIED getter and local completion callbacks in the 0x8009EB20 span.
uint32_t func_8009EB20_Unverified(uint32_t block) {
    return *reinterpret_cast<volatile uint32_t *>(block + 0x84u);
}

void CARDWriteBufferComplete_Unverified(uint32_t slot, int32_t result) {
    const uint32_t block = 0x801FF950u + slot * 0x110u;
    if (result >= 0) {
        const uint32_t base = *reinterpret_cast<volatile uint32_t *>(block + 0x80u);
        const uint32_t current = *reinterpret_cast<volatile uint32_t *>(block + 0x84u);
        const uint32_t first = base + 0x2000u;
        const uint32_t second = base + 0x4000u;
        const uint32_t destination = current == first ? second : first;
        const uint32_t source = current == first ? first : second;
        *reinterpret_cast<volatile uint32_t *>(block + 0x84u) = destination;
        volatile uint8_t *dst = reinterpret_cast<volatile uint8_t *>(destination);
        volatile uint8_t *src = reinterpret_cast<volatile uint8_t *>(source);
        for (uint32_t i = 0u; i < 0x2000u; ++i) dst[i] = src[i];
    }
    if (*reinterpret_cast<volatile uint32_t *>(block + 0xD0u) == 0u)
        reinterpret_cast<int32_t (*)(uint32_t)>(0x8009E464u)(block);
    const uint32_t callback = *reinterpret_cast<volatile uint32_t *>(block + 0xD8u);
    if (callback != 0u) {
        *reinterpret_cast<volatile uint32_t *>(block + 0xD8u) = 0u;
        reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(slot, result);
    }
}

void CARDWriteBufferAsyncComplete_Unverified(uint32_t slot, int32_t result) {
    const uint32_t block = 0x801FF950u + slot * 0x110u;
    int32_t started = result;
    if (started >= 0) {
        const uint32_t current = *reinterpret_cast<volatile uint32_t *>(block + 0x84u);
        const uint32_t base = *reinterpret_cast<volatile uint32_t *>(block + 0x80u);
        const uint32_t blocks = (current - base) >> 13;
        const uint32_t offset = *reinterpret_cast<volatile uint32_t *>(block + 0x0Cu) * blocks;
        started = reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t,
            uint32_t, uint32_t)>(0x800A3AD8u)(slot, offset, 0x2000u, current, 0x8009EB28u);
    }
    if (started >= 0) return;
    if (*reinterpret_cast<volatile uint32_t *>(block + 0xD0u) == 0u)
        reinterpret_cast<int32_t (*)(uint32_t)>(0x8009E464u)(block);
    const uint32_t callback = *reinterpret_cast<volatile uint32_t *>(block + 0xD8u);
    if (callback != 0u) {
        *reinterpret_cast<volatile uint32_t *>(block + 0xD8u) = 0u;
        reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(slot, started);
    }
}
void EXICompletionCallback_Unverified(uint32_t channel) {
    const uint32_t block = 0x801FF950u + channel * 0x110u;
    const uint32_t deselected = reinterpret_cast<uint32_t (*)(uint32_t)>(0x8008FC80u)(channel);
    reinterpret_cast<void (*)(uint32_t)>(0x80090408u)(channel);
    uint32_t callback = *reinterpret_cast<volatile uint32_t *>(block + 0xC8u);
    if (callback == 0u) return;
    *reinterpret_cast<volatile uint32_t *>(block + 0xC8u) = 0u;
    uint32_t result = -3;
    if (deselected != 0u && reinterpret_cast<int32_t (*)(uint32_t)>(0x8008F858u)(channel) != 0)
        result = 0u;
    reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(channel, static_cast<int32_t>(result));
}

// UNVERIFIED local probe completion callback at 0x8009D71C.
void EXIProbeCompletionCallback_Unverified(uint32_t channel) {
    const uint32_t block = 0x801FF950u + channel * 0x110u;
    volatile uint32_t *const callback_slot = reinterpret_cast<volatile uint32_t *>(block + 0xDCu);
    const uint32_t callback = *callback_slot;
    if (callback == 0u) return;
    *callback_slot = 0u;
    const int32_t result = reinterpret_cast<int32_t (*)(uint32_t)>(0x8008F858u)(channel) != 0 ? 1 : -3;
    reinterpret_cast<void (*)(uint32_t, int32_t)>(callback)(channel, result);
}
// UNVERIFIED high-level reconstruction of DBPrintf at 0x800928AC. The
// routine spills its variadic GPR/FPR argument registers into its own stack
// frame and returns without formatting or emitting output; those spills are
// local frame bookkeeping and are not exposed by this source-level draft.
void DBPrintf_Unverified(const char *format, ...) {
    (void)format;
}
// UNVERIFIED reconstruction of the fatal debug exception reporter at
// 0x80092838. It reads the exception-context token from low memory, reports
// it with the fixed debug format string, dumps the corresponding context in
// the cached address region, then halts the processor.
void __DBExceptionDestinationAux_Unverified(void) {
    const uint32_t context_token = *reinterpret_cast<volatile uint32_t *>(0x000000C0u);
    const uint32_t context = context_token + 0x80000000u;
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8008A9B4u)(0x80185E98u, context_token);
    reinterpret_cast<void (*)(uint32_t)>(0x8008A640u)(context);
    reinterpret_cast<void (*)(void)>(0x80088400u)();
}
// UNVERIFIED common tail of SITransfer's completion callback at 0x80092000.
// Wireless-ID clearing is conditional and happens at individual branch sites,
// so this helper only drains the callback slots as the common tail does.
void SITransferCompletionDispatch_Unverified(uint32_t channel) {
    const uint32_t status = *reinterpret_cast<volatile uint32_t *>(0x80185D40u + channel * 4u);
    const uint32_t callbacks = 0x801EE1E0u + channel * 0x10u + 0x160u;
    for (uint32_t index = 0u; index < 4u; ++index) {
        volatile uint32_t *const entry = reinterpret_cast<volatile uint32_t *>(callbacks + index * 4u);
        const uint32_t callback = *entry;
        if (callback == 0u) continue;
        *entry = 0u;
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(callback)(channel, status);
    }
}

// UNVERIFIED translation of the callback entry at 0x80092000. It records the
// completion/status time, clears this channel from the active-query mask,
// handles the observed 0x4E wireless-identification exchanges, and falls
// through to the callback table where the assembly does. The conditional
// status paths and packed wireless-ID fields are transcribed from the local
// assembly labels, not checked against an execution trace.
void SITransferCompletion_Unverified(uint32_t channel, uint32_t response) {
    const uint32_t status_address = 0x80185D40u + channel * 4u;
    volatile uint32_t *const status_word = reinterpret_cast<volatile uint32_t *>(status_address);
    *status_word = (*status_word & ~0x80u) | response;
    const uint64_t now = reinterpret_cast<uint64_t (*)(void)>(0x8008E868u)();
    const uint32_t records = 0x801EE1E0u;
    const uint32_t timestamp = records + channel * 8u + 0x120u;
    *reinterpret_cast<volatile uint32_t *>(timestamp) = uint32_t(now >> 32);
    *reinterpret_cast<volatile uint32_t *>(timestamp + 4u) = uint32_t(now);

    volatile uint32_t *const active_mask = reinterpret_cast<volatile uint32_t *>(0x80259A88u);
    const uint32_t channel_bit = 0x80000000u >> channel;
    const uint32_t was_active = *active_mask & channel_bit;
    *active_mask &= ~channel_bit;
    const uint32_t status = *status_word;
    const uint32_t wire_mask = 0x00CFFF00u;
    const uint32_t status_id = status & wire_mask;
    const auto set_wireless_id = reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8008CC34u);
    const auto get_wireless_id = reinterpret_cast<uint32_t (*)(uint32_t)>(0x8008CBB0u);
    const uint32_t status_buffer = status_address;
    const uint32_t command_buffer = records + channel * 4u + 0x1F0u;

    auto dispatch = [&]() { SITransferCompletionDispatch_Unverified(channel); };
    auto queue_wireless_probe = [&](uint32_t id, uint32_t command_prefix = 0x4E000000u) {
        *reinterpret_cast<volatile uint32_t *>(command_buffer) = id | command_prefix;
        *status_word = 0x80u;
        reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t,
            uint32_t, uint32_t, uint32_t, uint32_t)>(0x80091E94u)(
                channel, command_buffer, 3u, status_buffer, 3u, 0x80092000u, 0u, 0u);
    };

    const bool probe_response = (response & 0xFu) == 0u &&
        (status & 0x18000000u) == 0x08000000u && (status & 1u) != 0u &&
        (status & 0x20u) == 0u;
    if (!probe_response || was_active != 0u) {
        set_wireless_id(channel, 0u);
        dispatch();
        return;
    }

    uint32_t wireless_id = (get_wireless_id(channel) << 8) & 0x00FFFF00u;
    if (wireless_id != 0u && (wireless_id & 0x00100000u) != 0u) {
        // 0x92114 sends the current controller ID masked into a 0x4E10 query.
        queue_wireless_probe(wireless_id & wire_mask, 0x4E100000u);
        return;
    }

    if ((status & 0x00100000u) != 0u) {
        if ((wireless_id & wire_mask) == status_id) {
            dispatch();
            return;
        }
        if ((wireless_id & 0x00100000u) == 0u) {
            wireless_id = status_id | 0x00100000u;
            set_wireless_id(channel, wireless_id >> 8);
        }
        queue_wireless_probe(wireless_id);
        return;
    }
    if ((status & 0x40000000u) != 0u) {
        const uint32_t replacement = (status & wire_mask) | 0x00100000u;
        set_wireless_id(channel, replacement >> 8);
        queue_wireless_probe(replacement);
        return;
    }
    set_wireless_id(channel, 0u);
    dispatch();
}

// Original 0x800916A8: with interrupts disabled (OSDisableInterrupts 0x8008B060), searches the four-word table at 0x801EE380 for argument1. When a
// word matches, clears it and, if all four words are then zero, calls func_80091544(0). Restores interrupts (OSRestoreInterrupts 0x8008B088)
// and returns 1 on a match; otherwise restores interrupts and returns 0. Only the first matching word is handled.
uint32_t func_800916A8(uint32_t argument1) {
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    const uint32_t table = 0x801EE380u;
    for (uint32_t index = 0u; index < 4u; ++index) {
        volatile uint32_t *slot = reinterpret_cast<volatile uint32_t *>(table + index * 4u);
        if (*slot == argument1) {
            *slot = 0u;
            if (*reinterpret_cast<volatile uint32_t *>(table) == 0u && *reinterpret_cast<volatile uint32_t *>(table + 4u) == 0u &&
                *reinterpret_cast<volatile uint32_t *>(table + 8u) == 0u && *reinterpret_cast<volatile uint32_t *>(table + 0xCu) == 0u) {
                reinterpret_cast<void (*)(uint32_t)>(0x80091544u)(0u);
            }
            reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
            return 1u;
        }
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
    return 0u;
}

// Original 0x800810E4 (the `sqrt` entry): single-precision square root. NaN and infinity return argument * argument + argument. Zero returns
// the argument; other non-positive values return (argument - argument) / (argument - argument) (NaN). Positive values are reduced to a
// mantissa and an exponent (subnormals are normalised by shifting), the mantissa is square-rooted bit by bit (bits 24 down to 0), the
// result is rounded up when the remainder is nonzero and the lowest bit of the root is set, and the float is assembled as
// 0x3F000000 + (root >> 1) + (exponent << 23).
float func_800810E4(float argument1) {
    union {
        float value;
        uint32_t bits;
    } converter;
    converter.value = argument1;
    uint32_t bits = converter.bits;
    if ((bits & 0x7F800000u) == 0x7F800000u) {
        return argument1 * argument1 + argument1;
    }
    if (static_cast<int32_t>(bits) <= 0) {
        if ((bits & 0x7FFFFFFFu) == 0u) {
            return argument1;
        }
        return (argument1 - argument1) / (argument1 - argument1);
    }
    int32_t exponent = static_cast<int32_t>(bits) >> 23;
    uint32_t mantissa = bits;
    if (exponent == 0) {
        int32_t shifts = 0;
        while ((mantissa & 0x00800000u) == 0u) {
            mantissa <<= 1;
            ++shifts;
        }
        exponent = 1 - shifts;
    }
    const uint32_t fraction = mantissa & 0x007FFFFFu;
    exponent -= 127;
    uint32_t working = fraction | 0x00800000u;
    if ((exponent & 1) != 0) {
        working = working + working;
    }
    exponent = exponent >> 1;
    working = working + working;
    uint32_t root = 0u;
    uint32_t running = 0u;
    uint32_t bit = 0x01000000u;
    do {
        const uint32_t trial = running + bit;
        if (static_cast<int32_t>(trial) <= static_cast<int32_t>(working)) {
            working = working - trial;
            running = trial + bit;
            root = root + bit;
        }
        working = working + working;
        bit = bit >> 1;
    } while (bit != 0u);
    if (static_cast<int32_t>(working) != 0) {
        root = root + (root & 1u);
    }
    const uint32_t half = static_cast<uint32_t>(static_cast<int32_t>(root) >> 1);
    converter.bits = (half + 0x3F000000u) + (static_cast<uint32_t>(exponent) << 23);
    return converter.value;
}

// Original 0x800A114C: saves the word at argument1+0x10C, then calls func_800A0F84(argument1, argument2). If that returns -10: masks the byte at
// argument2+0x34 with the byte at 0x80259632 (value); with bit 0x20 set, a match of argument2's first 4 bytes with the table at 0x801EFB70 and
// of its next 2 bytes with the table's next 2 bytes (func_800C91D4 == 0) gives 0; otherwise, with bit 0x40 set, a match of the first 4 bytes
// with the table and of argument2+4 with the saved word's address + 4 (2 bytes) gives 0. Finally, when the result is still -10 and
// argument2+0x34 has bit 0x4 set, the result is 0. Returns the result.
int32_t func_800A114C(uint32_t argument1, uint32_t argument2) {
    const uint32_t saved = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x10Cu);
    int32_t result = reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x800A0F84u)(argument1, argument2);
    if (result == -10) {
        const uint32_t value = (*reinterpret_cast<volatile uint8_t *>(argument2 + 0x34u) &
            *reinterpret_cast<volatile uint8_t *>(0x80259632u)) & 0xFFu;
        bool matched = false;
        if ((value & 0x20u) != 0u) {
            if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C91D4u)(argument2, 0x801EFB70u, 4u) == 0 &&
                reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C91D4u)(argument2 + 4u, 0x801EFB74u, 2u) == 0) {
                result = 0;
                matched = true;
            }
        }
        if (!matched && (value & 0x40u) != 0u) {
            if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C91D4u)(argument2, 0x801EFB70u, 4u) == 0 &&
                reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C91D4u)(argument2 + 4u, saved + 4u, 2u) == 0) {
                result = 0;
            }
        }
    }
    if (result == -10 && (*reinterpret_cast<volatile uint8_t *>(argument2 + 0x34u) & 0x4u) != 0u) {
        return 0;
    }
    return result;
}

// Original 0x800C2CD4: compacts the 12-byte table at 0x80204C9C (count at 0x80259788; the count must be at least 1). Phase 1 walks k from count-1 down
// to 1: when entry k-1's word +4 plus its word +8 equals entry k's word +4, entry k-1 becomes active (word +0 = 1) with word +8 summed with entry
// k's word +8, and entry k is cleared (word +0 = 0). Phase 2 walks i from 0 to count-1: an entry whose word +0 is zero is recorded as the next
// free slot (and counted as empty); an active entry, once a free slot has been recorded, is moved into that slot (its words +4 and +8 copied,
// its word +0 set to 1) and its own word +0 is cleared, and the free-slot index advances. Finally the count is reduced by the number of empty
// entries when that is smaller. Returns the original count (the value the original leaves in r3).
uint32_t func_800C2CD4(void) {
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x80259788u);
    const uint32_t table = 0x80204C9Cu;
    if (count - 1u != 0u) {
        for (uint32_t k = count - 1u; k != 0u; k = k - 1u) {
            const uint32_t previous = k - 1u;
            const uint32_t current_first = *reinterpret_cast<volatile uint32_t *>(table + 4u + 12u * k);
            const uint32_t previous_size = *reinterpret_cast<volatile uint32_t *>(table + 8u + 12u * previous);
            if (*reinterpret_cast<volatile uint32_t *>(table + 4u + 12u * previous) + previous_size == current_first) {
                const uint32_t current_size = *reinterpret_cast<volatile uint32_t *>(table + 8u + 12u * k);
                *reinterpret_cast<volatile uint32_t *>(table + 12u * previous) = 1u;
                *reinterpret_cast<volatile uint32_t *>(table + 8u + 12u * previous) = previous_size + current_size;
                *reinterpret_cast<volatile uint32_t *>(table + 12u * k) = 0u;
            }
        }
    }
    int32_t free_slot = -1;
    uint32_t emptied = 0u;
    for (uint32_t i = 0u; i < count; ++i) {
        const uint32_t entry = table + 12u * i;
        if (*reinterpret_cast<volatile uint32_t *>(entry) == 0u) {
            free_slot = static_cast<int32_t>(i);
            emptied += 1u;
            continue;
        }
        if (free_slot != -1) {
            const uint32_t destination = table + 12u * static_cast<uint32_t>(free_slot);
            const uint32_t word_one = *reinterpret_cast<volatile uint32_t *>(entry + 4u);
            const uint32_t word_two = *reinterpret_cast<volatile uint32_t *>(entry + 8u);
            *reinterpret_cast<volatile uint32_t *>(destination + 8u) = word_two;
            *reinterpret_cast<volatile uint32_t *>(destination + 4u) = word_one;
            *reinterpret_cast<volatile uint32_t *>(destination) = 1u;
            free_slot += 1;
            *reinterpret_cast<volatile uint32_t *>(entry) = 0u;
        }
    }
    if (count > emptied) {
        *reinterpret_cast<volatile uint32_t *>(0x80259788u) = count - emptied;
    }
    return count;
}

// Original 0x800CD878: cleanup of argument1's pointer slots through the function pointer stored at 0x8025989C. For j = 0..5, each nonzero word
// at argument1 + 0x14*j + 0xC is passed to that function and then cleared; the same for the words at argument1 + 0x14*j + 0x84. When the word at
// argument1 + 0x120 is nonzero, each nonzero word at argument1 + 0x124 + 4*j (j = 0..2) is likewise passed and cleared. The return register is
// whatever the last callee left and is not part of this routine's contract, so the candidate returns nothing.
void func_800CD878(uint32_t argument1) {
    for (uint32_t index = 0u; index < 6u; ++index) {
        const uint32_t slot = argument1 + 0x14u * index + 0xCu;
        const uint32_t pointer = *reinterpret_cast<volatile uint32_t *>(slot);
        if (pointer != 0u) {
            reinterpret_cast<void (*)(uint32_t)>(*reinterpret_cast<volatile uint32_t *>(0x8025989Cu))(pointer);
            *reinterpret_cast<volatile uint32_t *>(slot) = 0u;
        }
    }
    for (uint32_t index = 0u; index < 6u; ++index) {
        const uint32_t slot = argument1 + 0x14u * index + 0x84u;
        const uint32_t pointer = *reinterpret_cast<volatile uint32_t *>(slot);
        if (pointer != 0u) {
            reinterpret_cast<void (*)(uint32_t)>(*reinterpret_cast<volatile uint32_t *>(0x8025989Cu))(pointer);
            *reinterpret_cast<volatile uint32_t *>(slot) = 0u;
        }
    }
    if (*reinterpret_cast<volatile uint32_t *>(argument1 + 0x120u) != 0u) {
        for (uint32_t index = 0u; index < 3u; ++index) {
            const uint32_t slot = argument1 + 0x124u + 4u * index;
            const uint32_t pointer = *reinterpret_cast<volatile uint32_t *>(slot);
            if (pointer != 0u) {
                reinterpret_cast<void (*)(uint32_t)>(*reinterpret_cast<volatile uint32_t *>(0x8025989Cu))(pointer);
                *reinterpret_cast<volatile uint32_t *>(slot) = 0u;
            }
        }
    }
}

// Original 0x800BB360: when the word at 0x80188978 is nonzero, walks the count word (at 0x801F7D64 + 0x28) of 0xE8-byte records whose base is the
// word at 0x801F7D64 + 0x10. A record whose word at +0xE0 is 0x0000FFFF is skipped. Any other record has 64 bytes copied from its +0x9C to its
// +0x10 and then PSR_ClipAndAddObjectToRenderList is called with the word at its +0xE4.
void func_800BB360(void) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80188978u) == 0u) {
        return;
    }
    const uint32_t block = 0x801F7D64u;
    for (uint32_t index = 0u; index < *reinterpret_cast<volatile uint32_t *>(block + 0x28u); ++index) {
        const uint32_t record = *reinterpret_cast<volatile uint32_t *>(block + 0x10u) + 0xE8u * index;
        if (*reinterpret_cast<volatile uint32_t *>(record + 0xE0u) == 0x0000FFFFu) {
            continue;
        }
        for (uint32_t offset = 0u; offset < 0x40u; offset += 4u) {
            *reinterpret_cast<volatile uint32_t *>(record + 0x10u + offset) = *reinterpret_cast<volatile uint32_t *>(record + 0x9Cu + offset);
        }
        reinterpret_cast<void (*)(uint32_t)>(0x800B8B68u)(*reinterpret_cast<volatile uint32_t *>(record + 0xE4u));
    }
}

// Original 0x8009E8C0: CARD block allocation of argument2 slots for channel argument1 (block = 0x801EF950 + channel * 0x110). Returns -3 when the
// block's first word is zero and -9 when the halfword at the table (word +0x88) +6 is below the request; the halfword at +6 is then reduced by the
// request. A cursor (table halfword +8) advances through the table's halfword array, clamped to 5 once it reaches the block's bound (halfword
// +0x10); each visit that finds a zero halfword links it into a chain (head returned in halfword +0xBE of the block) and marks it 0xFFFF. A visit
// count above the bound minus 5 returns -6. The cursor is saved to table +8 and the result is that of func_8009EA74(channel, table).
int32_t func_8009E8C0(uint32_t argument1, uint32_t argument2) {
    const uint32_t block = 0x801EF950u + argument1 * 0x110u;
    if (*reinterpret_cast<volatile uint32_t *>(block) == 0u) {
        return -3;
    }
    const uint32_t table = *reinterpret_cast<volatile uint32_t *>(block + 0x88u);
    if (static_cast<uint32_t>(*reinterpret_cast<volatile uint16_t *>(table + 6u)) < argument2) {
        return -9;
    }
    *reinterpret_cast<volatile uint16_t *>(table + 6u) = static_cast<uint16_t>(*reinterpret_cast<volatile uint16_t *>(table + 6u) - argument2);
    uint32_t head = 0xFFFFu;
    uint32_t cursor = *reinterpret_cast<volatile uint16_t *>(table + 8u);
    uint32_t last = 0xFFFFu;
    uint32_t remaining = argument2;
    uint32_t visits = 0u;
    while (remaining != 0u) {
        visits += 1u;
        const uint32_t bound = *reinterpret_cast<volatile uint16_t *>(block + 0x10u);
        if (static_cast<int32_t>(bound) - 5 < static_cast<int32_t>(visits & 0xFFFFu)) {
            return -6;
        }
        cursor += 1u;
        if ((cursor & 0xFFFFu) < 5u || (cursor & 0xFFFFu) >= bound) {
            cursor = 5u;
        }
        const uint32_t slot = table + ((cursor << 1) & 0x1FFFEu);
        if (*reinterpret_cast<volatile uint16_t *>(slot) == 0u) {
            if ((head & 0xFFFFu) == 0xFFFFu) {
                head = cursor;
            } else {
                *reinterpret_cast<volatile uint16_t *>(table + ((last << 1) & 0x1FFFEu)) = static_cast<uint16_t>(cursor);
            }
            *reinterpret_cast<volatile uint16_t *>(slot) = 0xFFFFu;
            last = cursor;
            remaining -= 1u;
        }
    }
    *reinterpret_cast<volatile uint16_t *>(table + 8u) = static_cast<uint16_t>(cursor);
    *reinterpret_cast<volatile uint16_t *>(block + 0xBEu) = static_cast<uint16_t>(head);
    return reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x8009EA74u)(argument1, table);
}

// Original 0x8001FD74: for i = 0..3 (argument1 = object): if func_800066C8(the word at g+0x4FC, i) is nonzero (g = the word at 0x801A5B44), sets the word at
// argument1+0x61E0+0xA0*i to 1. Otherwise it sets the word at argument1+0x641C+4*i to i, the word at argument1+0x642C+4*i to 1 and the word at
// argument1+0x61E0+0xA0*i to 0; calls the indirect target at [argument1+0x1C]+0x5C with (argument1 + sext16([..]+0x58), i); when that returns
// nonzero, calls it again the same way and stores 0 at the returned pointer + 0x4C. Then, when the signed mode byte at argument1+0x2F28+0x90*i
// is 0 or i+3, it sets that byte to 1 and calls func_80010844(argument1+0x2E9C+0x90*i, 0x76).
void func_8001FD74(uint32_t argument1) {
    for (uint32_t index = 0u; index < 4u; ++index) {
        const uint32_t glob = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
        const uint32_t flag_slot = argument1 + 0x61E0u + 0xA0u * index;
        const uint32_t value = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x800066C8u)(
            *reinterpret_cast<volatile uint32_t *>(glob + 0x4FCu), index);
        if (value != 0u) {
            *reinterpret_cast<volatile uint32_t *>(flag_slot) = 1u;
            continue;
        }
        *reinterpret_cast<volatile uint32_t *>(argument1 + 0x641Cu + 4u * index) = index;
        *reinterpret_cast<volatile uint32_t *>(argument1 + 0x642Cu + 4u * index) = 1u;
        *reinterpret_cast<volatile uint32_t *>(flag_slot) = 0u;
        const uint32_t target_block = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x1Cu);
        const uint32_t first = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
            *reinterpret_cast<volatile uint32_t *>(target_block + 0x5Cu))(
            argument1 + static_cast<uint32_t>(static_cast<int32_t>(*reinterpret_cast<volatile int16_t *>(target_block + 0x58u))), index);
        if (first != 0u) {
            const uint32_t second_block = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x1Cu);
            const uint32_t second = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
                *reinterpret_cast<volatile uint32_t *>(second_block + 0x5Cu))(
                argument1 + static_cast<uint32_t>(static_cast<int32_t>(*reinterpret_cast<volatile int16_t *>(second_block + 0x58u))), index);
            *reinterpret_cast<volatile uint32_t *>(second + 0x4Cu) = 0u;
        }
        const int32_t mode = static_cast<int8_t>(*reinterpret_cast<volatile uint8_t *>(argument1 + 0x2F28u + 0x90u * index));
        if (mode == 0 || mode == static_cast<int32_t>(index) + 3) {
            *reinterpret_cast<volatile uint8_t *>(argument1 + 0x2F28u + 0x90u * index) = 1u;
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80010844u)(argument1 + 0x2E9Cu + 0x90u * index, 0x76u);
        }
    }
}

// Original 0x800ADEB0: buffer grow-and-move on the object at argument1 (start at +0, end at +4, limit at +0xC). When argument2 is 0xFFFFFFFF, first
// calls func_800AD234(argument1, argument2). Let remaining = end - start and value = max(argument2, remaining). When value + 1 is zero the new
// block is 0; otherwise it is func_800C6F38(value + 1) when value + 1 > 0x80, and func_800AD198(value + 1) otherwise. When end != start the live
// bytes (end - start) are moved to the new block with func_800C9264 and the tail is the block plus that count; otherwise the tail is the block.
// A zero byte is written at the tail. When the old start is nonzero, func_800C6FC8(start, limit - start) is called when limit - start exceeds
// 0x80, otherwise func_800ACF24(start, limit - start). Finally end = tail, limit = block + value + 1, start = block.
void func_800ADEB0(uint32_t argument1, uint32_t argument2) {
    if (argument2 == 0xFFFFFFFFu) {
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800AD234u)(argument1, argument2);
    }
    const uint32_t start = *reinterpret_cast<volatile uint32_t *>(argument1);
    const uint32_t end = *reinterpret_cast<volatile uint32_t *>(argument1 + 4u);
    const uint32_t remaining = end - start;
    const uint32_t value = argument2 >= remaining ? argument2 : remaining;
    const uint32_t size = value + 1u;
    uint32_t block = 0u;
    if (size != 0u) {
        if (size > 0x80u) {
            block = reinterpret_cast<uint32_t (*)(uint32_t)>(0x800C6F38u)(size);
        } else {
            block = reinterpret_cast<uint32_t (*)(uint32_t)>(0x800AD198u)(size);
        }
    }
    uint32_t tail = block;
    if (end != start) {
        const uint32_t count = end - start;
        reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C9264u)(block, start, count);
        tail = block + count;
    }
    *reinterpret_cast<volatile uint8_t *>(tail) = 0u;
    const uint32_t old_start = *reinterpret_cast<volatile uint32_t *>(argument1);
    const uint32_t old_limit = *reinterpret_cast<volatile uint32_t *>(argument1 + 0xCu);
    if (old_start != 0u) {
        const uint32_t span = old_limit - old_start;
        if (span > 0x80u) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C6FC8u)(old_start, span);
        } else {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800ACF24u)(old_start, span);
        }
    }
    *reinterpret_cast<volatile uint32_t *>(argument1 + 4u) = tail;
    *reinterpret_cast<volatile uint32_t *>(argument1 + 0xCu) = block + size;
    *reinterpret_cast<volatile uint32_t *>(argument1) = block;
}

// Original 0x80021850: with g = the word at 0x801A5B44 and F = the word at g+0x4FC, for entry idx = argument2 on object argument1: returns unless
// func_8000650C(F, 7, idx) or func_8000650C(F, 8, idx) is nonzero. Then w = the word at argument1+0x641C+4*idx. When func_8000650C(F, 7, idx) is
// nonzero, the byte at (word g+0x518 + 0x564) + 23*w is incremented when it is at most 4; otherwise it is decremented when nonzero. Either way, a
// change calls StartFeSound(the word at g+0x2D894, 4).
void func_80021850(uint32_t argument1, uint32_t argument2) {
    const uint32_t glob = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
    const uint32_t file = *reinterpret_cast<volatile uint32_t *>(glob + 0x4FCu);
    using Probe = uint32_t (*)(uint32_t, uint32_t, uint32_t);
    if (reinterpret_cast<Probe>(0x8000650Cu)(file, 7u, argument2) == 0u &&
        reinterpret_cast<Probe>(0x8000650Cu)(file, 8u, argument2) == 0u) {
        return;
    }
    const uint32_t weight = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x641Cu + 4u * argument2);
    const uint32_t table = *reinterpret_cast<volatile uint32_t *>(glob + 0x518u) + 0x564u;
    const uint32_t byte_address = table + weight * 0x17u;
    const uint32_t sound = *reinterpret_cast<volatile uint32_t *>(glob + 0x2D894u);
    if (reinterpret_cast<Probe>(0x8000650Cu)(file, 7u, argument2) != 0u) {
        const uint8_t value = *reinterpret_cast<volatile uint8_t *>(byte_address);
        if (value <= 4u) {
            *reinterpret_cast<volatile uint8_t *>(byte_address) = static_cast<uint8_t>(value + 1u);
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8007AAACu)(sound, 4u);
        }
        return;
    }
    const uint8_t value = *reinterpret_cast<volatile uint8_t *>(byte_address);
    if (value != 0u) {
        *reinterpret_cast<volatile uint8_t *>(byte_address) = static_cast<uint8_t>(value - 1u);
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8007AAACu)(sound, 4u);
    }
}

// Original 0x800B0914 (CHR_ReturnFrameConstructor): returns 0 when the word at argument2+0x38 is zero. Otherwise it copies the three words of
// argument4 into a frame, calls CHRI_InitCharacterFrame(frame, argument2) (0x800AF1AC), and reads the frame's float at +8 (value), and its signed
// halfwords at +4 (first index) and +6 (second index). With entry = (the word at argument2+0x38) + argument3 * 16 and base = the word at entry+8:
// argument1 receives base+first*32's words +0, +4, +8 and +12 at +0, +8, +0xC and +0x10, and stores value at +0x20. When value >= 0.01f
// (0x800F79C4), the words of base+second*32 at +4, +8, +12 and +0 go to +0x14, +0x18, +0x1C and +4; otherwise +4 is cleared. The halfword at
// argument2+0x30 goes to +0x24 and the result is 1.
uint32_t CHR_ReturnFrameConstructor(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4) {
    const uint32_t table = *reinterpret_cast<volatile uint32_t *>(argument2 + 0x38u);
    if (table == 0u) {
        return 0u;
    }
    uint32_t frame[3];
    frame[0] = *reinterpret_cast<volatile uint32_t *>(argument4);
    frame[1] = *reinterpret_cast<volatile uint32_t *>(argument4 + 4u);
    frame[2] = *reinterpret_cast<volatile uint32_t *>(argument4 + 8u);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800AF1ACu)(reinterpret_cast<uint32_t>(frame), argument2);
    const uint8_t *bytes = reinterpret_cast<const uint8_t *>(frame);
    const int32_t first = static_cast<int16_t>((static_cast<uint16_t>(bytes[4]) << 8) | bytes[5]);
    const int32_t second = static_cast<int16_t>((static_cast<uint16_t>(bytes[6]) << 8) | bytes[7]);
    union {
        uint32_t bits;
        float value;
    } converter;
    converter.bits = frame[2];
    const float value = converter.value;
    *reinterpret_cast<volatile uint32_t *>(argument1 + 0x20u) = frame[2];
    const uint32_t entry = table + (argument3 << 4);
    const uint32_t base = *reinterpret_cast<volatile uint32_t *>(entry + 8u);
    const uint32_t first_entry = base + (static_cast<uint32_t>(first) << 5);
    *reinterpret_cast<volatile uint32_t *>(argument1) = *reinterpret_cast<volatile uint32_t *>(first_entry);
    *reinterpret_cast<volatile uint32_t *>(argument1 + 8u) = *reinterpret_cast<volatile uint32_t *>(first_entry + 4u);
    *reinterpret_cast<volatile uint32_t *>(argument1 + 0xCu) = *reinterpret_cast<volatile uint32_t *>(first_entry + 8u);
    *reinterpret_cast<volatile uint32_t *>(argument1 + 0x10u) = *reinterpret_cast<volatile uint32_t *>(first_entry + 12u);
    const float threshold = *reinterpret_cast<volatile float *>(0x800F79C4u);
    if (value >= threshold) {
        const uint32_t second_entry = base + (static_cast<uint32_t>(second) << 5);
        *reinterpret_cast<volatile uint32_t *>(argument1 + 4u) = *reinterpret_cast<volatile uint32_t *>(second_entry);
        *reinterpret_cast<volatile uint32_t *>(argument1 + 0x14u) = *reinterpret_cast<volatile uint32_t *>(second_entry + 4u);
        *reinterpret_cast<volatile uint32_t *>(argument1 + 0x18u) = *reinterpret_cast<volatile uint32_t *>(second_entry + 8u);
        *reinterpret_cast<volatile uint32_t *>(argument1 + 0x1Cu) = *reinterpret_cast<volatile uint32_t *>(second_entry + 12u);
    } else {
        *reinterpret_cast<volatile uint32_t *>(argument1 + 4u) = 0u;
    }
    *reinterpret_cast<volatile uint16_t *>(argument1 + 0x24u) = *reinterpret_cast<volatile uint16_t *>(argument2 + 0x30u);
    return 1u;
}

static uint32_t SingleBitsOf(float value) {
    union {
        float value;
        uint32_t bits;
    } converter;
    converter.value = value;
    return converter.bits;
}

static float SingleFromBits(uint32_t bits) {
    union {
        uint32_t bits;
        float value;
    } converter;
    converter.bits = bits;
    return converter.value;
}

// Original 0x80082518: keeps the magnitude of its first float and takes the sign bit of its second.
static float CopySignSingle(float magnitude, float sign_source) {
    return SingleFromBits((SingleBitsOf(magnitude) & 0x7FFFFFFFu) | (SingleBitsOf(sign_source) & 0x80000000u));
}

// Original 0x800823FC: scales the float argument (f1) by 2^n, where n is the integer argument (r3). The constants are 2^25 at
// 0x80259498, 1e-30f at 0x8025949C, 1e30f at 0x802594A0 and 2^-25 at 0x802594A4. Zero returns the argument. A subnormal is scaled
// up by 2^25 first, and n below -50000 returns the scaled value times 1e-30f. Infinities and NaNs return the argument doubled. Results
// whose exponent leaves 1 to 254 are clamped to copysign(1e30f or 1e-30f, argument) times the constant, and results just below the
// normal range are scaled by 2^-25 after the exponent is shifted into range.
float func_800823FC(int32_t argument1, float argument2) {
    const float scale_up = *reinterpret_cast<volatile float *>(0x80259498u);
    const float tiny = *reinterpret_cast<volatile float *>(0x8025949Cu);
    const float huge = *reinterpret_cast<volatile float *>(0x802594A0u);
    const float scale_down = *reinterpret_cast<volatile float *>(0x802594A4u);
    uint32_t bits = SingleBitsOf(argument2);
    int32_t exponent = static_cast<int32_t>((bits >> 23) & 0xFFu);
    if (exponent == 0) {
        if ((bits & 0x7FFFFFFFu) == 0u) {
            return argument2;
        }
        const float scaled = argument2 * scale_up;
        bits = SingleBitsOf(scaled);
        exponent = static_cast<int32_t>((bits >> 23) & 0xFFu) - 25;
        if (argument1 < -50000) {
            return scaled * tiny;
        }
    }
    if (exponent == 0xFF) {
        return argument2 + argument2;
    }
    const int32_t target = static_cast<int32_t>(static_cast<uint32_t>(exponent) + static_cast<uint32_t>(argument1));
    if (target > 0xFE) {
        return CopySignSingle(huge, argument2) * huge;
    }
    if (target > 0) {
        return SingleFromBits((bits & 0x807FFFFFu) | (static_cast<uint32_t>(target) << 23));
    }
    if (target <= -25) {
        if (argument1 > 50000) {
            return CopySignSingle(huge, argument2) * huge;
        }
        return CopySignSingle(tiny, argument2) * tiny;
    }
    return SingleFromBits((bits & 0x807FFFFFu) | (static_cast<uint32_t>(target + 25) << 23)) * scale_down;
}

// Original 0x800AE944: finds the first table slot at or after 2 whose word is 0xFF, then walks its row array of 3-byte rows.
// A row is reset when its first byte is at least the key at argument1+0x30, or when its second or third byte lies in
// [key, 0xFE]. Each reset row zeroes its bytes and the matching 6-byte halfword triples in the two slot arrays. Both arrays are
// then cleared with the cache helper at 0x80089D50, using (6 * rows + 0x20) rounded down to a multiple of 32 bytes. Returns the
// number of reset rows.
uint32_t func_800AE944(uint32_t argument1, uint32_t argument2) {
    const uint32_t key = *reinterpret_cast<volatile uint16_t *>(argument1 + 0x30u);
    const uint32_t state = *reinterpret_cast<volatile uint32_t *>(argument2);
    const uint32_t table = *reinterpret_cast<volatile uint32_t *>(state + 0x0Cu);
    uint32_t slot = 1u;
    do {
        slot = (slot + 1u) & 0xFFu;
    } while (*reinterpret_cast<volatile uint32_t *>(table + slot * 8u) != 0xFFu);
    const uint32_t descriptor = *reinterpret_cast<volatile uint32_t *>(state + 0x08u);
    const uint32_t entry = descriptor + slot * 8u;
    const uint32_t second = *reinterpret_cast<volatile uint32_t *>(descriptor + 0x04u);
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(entry + 0x14u);
    const uint32_t row_count = *reinterpret_cast<volatile uint16_t *>(descriptor + 0x02u);
    const uint32_t rows = *reinterpret_cast<volatile uint32_t *>(entry + 0x04u);
    uint32_t reset_count = 0u;
    for (uint32_t index = 0u; index < row_count; ++index) {
        const uint32_t row = rows + index * 3u;
        const uint32_t first_byte = *reinterpret_cast<volatile uint8_t *>(row);
        const uint32_t second_byte = *reinterpret_cast<volatile uint8_t *>(row + 1u);
        const uint32_t third_byte = *reinterpret_cast<volatile uint8_t *>(row + 2u);
        const bool reset = first_byte >= key || (second_byte >= key && second_byte <= 0xFEu) ||
            (third_byte >= key && third_byte <= 0xFEu);
        if (reset) {
            *reinterpret_cast<volatile uint8_t *>(row) = 0u;
            *reinterpret_cast<volatile uint8_t *>(row + 1u) = 0u;
            *reinterpret_cast<volatile uint8_t *>(row + 2u) = 0u;
            for (uint32_t offset = 0u; offset < 6u; offset += 2u) {
                *reinterpret_cast<volatile uint16_t *>(first + index * 6u + offset) = 0u;
                *reinterpret_cast<volatile uint16_t *>(second + index * 6u + offset) = 0u;
            }
            ++reset_count;
        }
    }
    const uint32_t size = (row_count * 6u + 0x20u) & ~0x1Fu;
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D50u)(first, size);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D50u)(second, size);
    return reset_count;
}

// Original 0x800BC040: rebuilds the float tables at 0x801F9340 to 0x801F937C from the record at *0x801F9330, which holds the values at
// offsets 0x28 and 0x38. The scale is 0x800F8690 when func_800B6E08 returns 1 and 0x800F8694 otherwise; the filler is 0x800F8698.
// The argument is passed through to func_800B6E08, which runs natively in the original.
void func_800BC040(uint32_t argument1) {
    const float one = *reinterpret_cast<volatile float *>(0x800F8690u);
    const float alternate = *reinterpret_cast<volatile float *>(0x800F8694u);
    const float filler = *reinterpret_cast<volatile float *>(0x800F8698u);
    const float scale = reinterpret_cast<int32_t (*)(uint32_t)>(0x800B6E08u)(argument1) == 1 ? one : alternate;
    const uint32_t record = *reinterpret_cast<volatile uint32_t *>(0x801F9330u);
    const float value_28 = *reinterpret_cast<volatile float *>(record + 0x28u);
    float value_38 = *reinterpret_cast<volatile float *>(record + 0x38u);
    float negative_38 = -value_38;
    float difference = one - value_28;
    const float product = difference * value_28;
    *reinterpret_cast<volatile float *>(0x801F9398u) = filler;
    value_38 = value_38 / product;
    *reinterpret_cast<volatile float *>(0x801F9388u) = filler;
    *reinterpret_cast<volatile float *>(0x801F9384u) = value_38;
    *reinterpret_cast<volatile float *>(0x801F938Cu) = value_38;
    *reinterpret_cast<volatile float *>(0x801F939Cu) = value_38;
    negative_38 = negative_38 / difference;
    *reinterpret_cast<volatile float *>(0x801F9354u) = negative_38;
    float negated = -negative_38;
    *reinterpret_cast<volatile float *>(0x801F9374u) = negated;
    float negative_value_38 = -value_38;
    *reinterpret_cast<volatile float *>(0x801F9394u) = negative_value_38;
    const float scaled_negated = negated * scale;
    const float scaled_negative_38 = negative_38 * scale;
    *reinterpret_cast<volatile float *>(0x801F9360u) = scaled_negated;
    const float scaled_value_38 = value_38 * scale;
    *reinterpret_cast<volatile float *>(0x801F9370u) = scaled_negative_38;
    const float scaled_negative_value_38 = negative_value_38 * scale;
    *reinterpret_cast<volatile float *>(0x801F9390u) = scaled_value_38;
    *reinterpret_cast<volatile float *>(0x801F9380u) = scaled_negative_value_38;
    *reinterpret_cast<volatile float *>(0x801F9340u) = scaled_negated;
    *reinterpret_cast<volatile float *>(0x801F9350u) = scaled_negative_38;
    *reinterpret_cast<volatile float *>(0x801F9344u) = negative_38;
    *reinterpret_cast<volatile float *>(0x801F9364u) = negated;
    *reinterpret_cast<volatile float *>(0x801F934Cu) = negative_38;
    *reinterpret_cast<volatile float *>(0x801F935Cu) = negative_38;
    *reinterpret_cast<volatile float *>(0x801F936Cu) = negative_38;
    *reinterpret_cast<volatile float *>(0x801F937Cu) = negative_38;
    *reinterpret_cast<volatile float *>(0x801F9348u) = negated;
    *reinterpret_cast<volatile float *>(0x801F9358u) = negated;
    *reinterpret_cast<volatile float *>(0x801F9368u) = negated;
    *reinterpret_cast<volatile float *>(0x801F9378u) = negated;
}

// Original 0x800BFB0C: at the state record 0x802583F8, func_800BFACC runs first when argument1 equals the word at +0x52C or +0x530.
// Then the first entry equal to argument1 in the word array at +0x32C is cleared, and the nonzero entries after it are shifted down
// one slot each, decrementing the count at +0x1C, until a zero or the end of the array. func_800C16A0 runs last with both arguments.
// Both callees run natively in the original.
void func_800BFB0C(uint32_t argument1, uint32_t argument2) {
    const uint32_t state = 0x802583F8u;
    if (*reinterpret_cast<volatile uint32_t *>(state + 0x52Cu) == argument1 ||
        *reinterpret_cast<volatile uint32_t *>(state + 0x530u) == argument1) {
        reinterpret_cast<void (*)(uint32_t)>(0x800BFACCu)(argument1);
    }
    volatile uint32_t *entries = reinterpret_cast<volatile uint32_t *>(state + 0x32Cu);
    uint32_t length = *reinterpret_cast<volatile uint32_t *>(state + 0x1Cu);
    for (uint32_t index = 0u; index < length; ++index) {
        if (entries[index] != argument1) {
            continue;
        }
        entries[index] = 0u;
        if (index + 1u >= length || entries[index + 1u] == 0u) {
            break;
        }
        uint32_t current = index;
        do {
            entries[current] = entries[current + 1u];
            ++current;
            --length;
            *reinterpret_cast<volatile uint32_t *>(state + 0x1Cu) = length;
            if (current + 1u >= length || entries[current + 1u] == 0u) {
                break;
            }
        } while (true);
        break;
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C16A0u)(argument1, argument2);
}

// Original 0x800A1018: classifies the buffer at argument2 against the record pointer stored at argument1+0x10C. Returns -4 when the first
// byte is 0xFF, 0 when it matches the record (or the built-in key at 0x801EFB70 when the record pointer is that key), and -10 otherwise.
// The compares use func_800C91D4 (0 on equal). Byte 0x80259632 masks the flags in byte 0x34 of the buffer: 0x20 selects the built-in
// key compare and 0x40 selects the built-in key compare on the first four bytes with the record on the next two.
static int32_t CompareBlock(uint32_t left, uint32_t right, uint32_t length) {
    return reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C91D4u)(left, right, length);
}

int32_t func_800A1018(uint32_t argument1, uint32_t argument2) {
    const uint32_t builtin = 0x801EFB70u;
    const uint32_t record = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x10Cu);
    if (*reinterpret_cast<volatile uint8_t *>(argument2) == 0xFFu) {
        return -4;
    }
    if (record == builtin ||
        (CompareBlock(argument2, record, 4u) == 0 && CompareBlock(argument2 + 4u, record + 4u, 2u) == 0)) {
        return 0;
    }
    const uint32_t flags = (*reinterpret_cast<volatile uint8_t *>(argument2 + 0x34u) &
        *reinterpret_cast<volatile uint8_t *>(0x80259632u)) & 0xFFu;
    if ((flags & 0x20u) != 0u &&
        CompareBlock(argument2, builtin, 4u) == 0 && CompareBlock(argument2 + 4u, builtin + 4u, 2u) == 0) {
        return 0;
    }
    if ((flags & 0x40u) != 0u &&
        CompareBlock(argument2, builtin, 4u) == 0 && CompareBlock(argument2 + 4u, record + 4u, 2u) == 0) {
        return 0;
    }
    return -10;
}

// Original 0x8002103C: when func_8000650C(owner, 7, index) or, failing that, func_8000650C(owner, 8, index) is nonzero, updates the entry
// selected by the word at argument1+0x641C+4*index (called W). The entry is at argument1+0x42DC+0x740*W and holds a pointer whose
// signed halfword at +0x20 offsets the 0x740-stride block at argument1+0x426C+0x740*W, and whose word at +0x24 is called with that
// block address. The block is then passed to func_800123A8 and func_80012358, the word at argument1+0x42B0+0x740*W is set to 1, and
// func_8001288C or func_80012988 runs on argument1+0x8AC+0x8F0*W with the low byte of W, 0 and 1. The owner is the word at *0x801A5B44+0x4FC.
// func_8000650C is probed again before the last call and selects which one runs. Callees run natively in the original except the probe,
// whose calls are intercepted in the verifier. The indirect callback is called natively.
void func_8002103C(uint32_t argument1, uint32_t argument2) {
    const uint32_t owner = *reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(0x801A5B44u) + 0x4FCu);
    const uint32_t index = argument2;
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x8000650Cu)(owner, 7u, index) == 0 &&
        reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x8000650Cu)(owner, 8u, index) == 0) {
        return;
    }
    const uint32_t slot_word = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x641Cu + index * 4u);
    const uint32_t stride = slot_word * 0x740u;
    const uint32_t entry = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x42DCu + stride);
    const uint32_t block = argument1 + 0x426Cu + stride;
    const int32_t adjust = *reinterpret_cast<volatile int16_t *>(entry + 0x20u);
    const uint32_t callback = *reinterpret_cast<volatile uint32_t *>(entry + 0x24u);
    reinterpret_cast<void (*)(uint32_t)>(callback)(block + static_cast<uint32_t>(adjust));
    reinterpret_cast<void (*)(uint32_t)>(0x800123A8u)(block);
    *reinterpret_cast<volatile uint32_t *>(argument1 + 0x42B0u + stride) = 1u;
    reinterpret_cast<void (*)(uint32_t)>(0x80012358u)(block);
    const uint32_t target = argument1 + 0x8ACu + slot_word * 0x8F0u;
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x8000650Cu)(owner, 7u, index) != 0) {
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x8001288Cu)(target, slot_word & 0xFFu, 0u, 1u);
    } else {
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x80012988u)(target, slot_word & 0xFFu, 0u, 1u);
    }
}

// Original 0x800B635C: display setup for the record at argument1. It stores the record at 0x80188760, configures and flushes VI, sets
// the black level to 1, sets the viewport and scissor from the halfwords at +4 (width) and +6 (height) with a 0.0 to 1.0 depth range,
// reads the Y scale from the height and the halfword at +8, and sets the copy source, destination and filter from the record. The
// pixel format is 2 when the byte at +0x19 is nonzero and the word at 0x801887B8 otherwise. Finally it sets 0x801887B4 to 1. All
// callees are SDK functions that run natively in the original.
void func_800B635C(uint32_t argument1) {
    *reinterpret_cast<volatile uint32_t *>(0x80188760u) = argument1;
    reinterpret_cast<void (*)(uint32_t)>(0x80097F60u)(argument1);
    reinterpret_cast<void (*)(uint32_t)>(0x80098924u)(1u);
    reinterpret_cast<void (*)(void)>(0x80098788u)();
    const uint32_t width = *reinterpret_cast<volatile uint16_t *>(argument1 + 4u);
    const uint32_t height = *reinterpret_cast<volatile uint16_t *>(argument1 + 6u);
    reinterpret_cast<void (*)(float, float, float, float, float, float)>(0x800A8DB8u)(
        0.0f, 0.0f, static_cast<float>(width), static_cast<float>(height), 0.0f, 1.0f);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A8E00u)(0u, 0u, width, height);
    const uint32_t y_scale = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x800A6308u)(
        height, *reinterpret_cast<volatile uint16_t *>(argument1 + 8u));
    const uint32_t copy_height = reinterpret_cast<uint32_t (*)(uint32_t)>(0x800A6540u)(y_scale) & 0xFFFFu;
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A6030u)(0u, 0u, width, height);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800A6128u)(width, copy_height);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x800A6684u)(
        *reinterpret_cast<volatile uint8_t *>(argument1 + 0x19u), argument1 + 0x1Au, 1u, argument1 + 0x32u);
    if (*reinterpret_cast<volatile uint8_t *>(argument1 + 0x19u) != 0u) {
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800AA740u)(2u, 0u);
    } else {
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800AA740u)(*reinterpret_cast<volatile uint32_t *>(0x801887B8u), 0u);
    }
    *reinterpret_cast<volatile uint32_t *>(0x801887B4u) = 1u;
}

// Original 0x800CCDF4: as func_800CCDA0, using object+0x1AE and object+0x1B0 with flag bit 0x8000.
void func_800CCDF4(uint32_t object, uint32_t value) {
    const int32_t saved = reinterpret_cast<int32_t (*)(void)>(0x8008B060u)();
    *reinterpret_cast<volatile uint16_t *>(object + 0x1AEu) = static_cast<uint16_t>(value >> 16);
    *reinterpret_cast<volatile uint16_t *>(object + 0x1B0u) = static_cast<uint16_t>(value);
    *reinterpret_cast<volatile uint32_t *>(object + 0x1Cu) |= 0x8000u;
    reinterpret_cast<void (*)(int32_t)>(0x8008B088u)(saved);
}

typedef int32_t (*ThreeArgStatusFn)(uint32_t a, uint32_t b, uint32_t c);

// Original 0x800C95CC: clears the small-data word at 0x80259F48, calls func_800C78D8(a, b, c); when the
// result is -1 and the word is nonzero, stores the word to *out. The small-data word is addressed through
// r13 in the original; the candidate uses its absolute address, which the verifier aligns with r13.
void func_800C95CC(uint32_t *out, uint32_t a, uint32_t b, uint32_t c) {
    *reinterpret_cast<volatile uint32_t *>(0x80259F48u) = 0;
    const int32_t status = reinterpret_cast<ThreeArgStatusFn>(0x800C78D8u)(a, b, c);
    if (status == -1) {
        const uint32_t word = *reinterpret_cast<volatile uint32_t *>(0x80259F48u);
        if (word != 0) {
            *out = word;
        }
    }
}

// Original 0x800C9624: as func_800C95CC, calling func_800C7868 instead of func_800C78D8.
void func_800C9624(uint32_t *out, uint32_t a, uint32_t b, uint32_t c) {
    *reinterpret_cast<volatile uint32_t *>(0x80259F48u) = 0;
    const int32_t status = reinterpret_cast<ThreeArgStatusFn>(0x800C7868u)(a, b, c);
    if (status == -1) {
        const uint32_t word = *reinterpret_cast<volatile uint32_t *>(0x80259F48u);
        if (word != 0) {
            *out = word;
        }
    }
}

// Original 0x800C16DC: when the small-data word at 0x80259730 is nonzero, calls func_800C03A8(0x800F9320)
// and returns the word at +8 of the argument (0 when the argument is null); otherwise returns 0.
// The small-data word is addressed through r13 in the original; the candidate uses its absolute address.
uint32_t func_800C16DC(uint32_t *argument) {
    uint32_t result = 0;
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) != 0) {
        reinterpret_cast<void (*)(uint32_t)>(0x800C03A8u)(0x800F9320u);
        if (argument != nullptr) {
            result = argument[2];
        }
    }
    return result;
}

// Original 0x800C27AC: returns 0 when the small-data word at 0x80259730 is zero. Otherwise calls
// func_800C03A8(0x800F94F4); then returns 1 and clears the small-data word at 0x80259780 when that word is
// nonzero, or returns 0 when it is zero. The small-data words are addressed through r13 in the original.
int32_t func_800C27AC(void) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0) {
        return 0;
    }
    reinterpret_cast<void (*)(uint32_t)>(0x800C03A8u)(0x800F94F4u);
    if (*reinterpret_cast<volatile uint32_t *>(0x80259780u) == 0) {
        return 0;
    }
    *reinterpret_cast<volatile uint32_t *>(0x80259780u) = 0;
    return 1;
}

// Original 0x800BB988: when the word at 0x80189BC0 is nonzero, calls func_800BCF18; if the word at 0x801F81C4
// is not 0x12345678, reports the message at 0x800F85EC (OSReport at 0x8008A9B4) and halts (PPCHalt at 0x80088400).
void func_800BB988(void) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80189BC0u) != 0) {
        reinterpret_cast<void (*)(void)>(0x800BCF18u)();
        if (*reinterpret_cast<volatile uint32_t *>(0x801F81C4u) != 0x12345678u) {
            reinterpret_cast<void (*)(const char *)>(0x8008A9B4u)(reinterpret_cast<const char *>(0x800F85ECu));
            reinterpret_cast<void (*)(void)>(0x80088400u)();
        }
    }
}
}

extern "C" {
// Original 0x80084A40: buffered write. When mode == 1 flushes the buffer: calls func_800C7868(file, 0x801ED544, count word at 0x802594B0), clears
// the count, sets the cursor word at 0x802594B4 to 0x801ED544 and returns the callee's result. Otherwise copies `length` bytes of `data` one at
// a time to the cursor, advancing it and counting; when the count exceeds 0x7F it calls func_800C7868(file, 0x801ED544, count), resets the
// cursor and count, and returns 0 if the callee returned 0. Returns the number of bytes consumed.
uint32_t func_80084A40(uint32_t file, const uint8_t *data, uint32_t length, int32_t mode) {
    typedef uint32_t (*FlushFunction)(uint32_t, uint32_t, uint32_t);
    const FlushFunction flush = reinterpret_cast<FlushFunction>(0x800C7868u);
    volatile int32_t *const count = reinterpret_cast<volatile int32_t *>(0x802594B0u);
    volatile uint8_t *volatile *const cursor = reinterpret_cast<volatile uint8_t *volatile *>(0x802594B4u);
    if (mode == 1) {
        const uint32_t result = flush(file, 0x801ED544u, static_cast<uint32_t>(*count));
        *count = 0;
        *cursor = reinterpret_cast<volatile uint8_t *>(0x801ED544u);
        return result;
    }
    uint32_t index = 0u;
    for (; index < length; ++index) {
        **cursor = data[index];
        *cursor = *cursor + 1;
        *count = *count + 1;
        if (*count > 0x7F) {
            const uint32_t result = flush(file, 0x801ED544u, static_cast<uint32_t>(*count));
            *cursor = reinterpret_cast<volatile uint8_t *>(0x801ED544u);
            *count = 0;
            if (result == 0u) {
                return 0u;
            }
        }
    }
    return index;
}

// Original 0x80083450: same buffered write as func_80084A40 with the buffer at 0x801ED4C4, count word 0x802594A8 and cursor word 0x802594AC.
uint32_t func_80083450(uint32_t file, const uint8_t *data, uint32_t length, int32_t mode) {
    typedef uint32_t (*FlushFunction)(uint32_t, uint32_t, uint32_t);
    const FlushFunction flush = reinterpret_cast<FlushFunction>(0x800C7868u);
    volatile int32_t *const count = reinterpret_cast<volatile int32_t *>(0x802594A8u);
    volatile uint8_t *volatile *const cursor = reinterpret_cast<volatile uint8_t *volatile *>(0x802594ACu);
    if (mode == 1) {
        const uint32_t result = flush(file, 0x801ED4C4u, static_cast<uint32_t>(*count));
        *count = 0;
        *cursor = reinterpret_cast<volatile uint8_t *>(0x801ED4C4u);
        return result;
    }
    uint32_t index = 0u;
    for (; index < length; ++index) {
        **cursor = data[index];
        *cursor = *cursor + 1;
        *count = *count + 1;
        if (*count > 0x7F) {
            const uint32_t result = flush(file, 0x801ED4C4u, static_cast<uint32_t>(*count));
            *cursor = reinterpret_cast<volatile uint8_t *>(0x801ED4C4u);
            *count = 0;
            if (result == 0u) {
                return 0u;
            }
        }
    }
    return index;
}

// Original 0x800C835C: stream buffer setup. file+0xC is a halfword of flags. When bit 2 is set it only points the buffer words (+0x10 and +0)
// at file+0x4A and sets the size word +0x14 to 1. Otherwise, when the signed halfword at +0xE is non-negative and func_800C951C(word +0x5C,
// that halfword, stack record) returns non-negative, the record's second word masks to a regular-file type (0xF000 bits == 0x8000) and the word
// at +0x28 equals 0x800C874C, it sets the word at +0x54 to 0x400 and flag 0x400; every other path sets flag 0x800. The flags then gain bit 2
// and the buffer words are set as in the first case.
void func_800C835C(uint32_t file) {
    uint32_t record[12];
    volatile uint16_t *const flags = reinterpret_cast<volatile uint16_t *>(file + 0xCu);
    if ((*flags & 2u) == 0u) {
        const int32_t descriptor = *reinterpret_cast<volatile int16_t *>(file + 0xEu);
        bool regular = false;
        if (descriptor >= 0) {
            const int32_t result = reinterpret_cast<int32_t (*)(uint32_t, int32_t, uint32_t *)>(0x800C951Cu)(
                *reinterpret_cast<volatile uint32_t *>(file + 0x5Cu), descriptor, record);
            if (result >= 0 && (record[1] & 0xF000u) == 0x8000u &&
                *reinterpret_cast<volatile uint32_t *>(file + 0x28u) == 0x800C874Cu) {
                regular = true;
            }
        }
        if (regular) {
            *reinterpret_cast<volatile uint32_t *>(file + 0x54u) = 0x400u;
            *flags = static_cast<uint16_t>(*flags | 0x400u);
        } else {
            *flags = static_cast<uint16_t>(*flags | 0x800u);
        }
        *flags = static_cast<uint16_t>(*flags | 2u);
    }
    *reinterpret_cast<volatile uint32_t *>(file + 0x10u) = file + 0x4Au;
    *reinterpret_cast<volatile uint32_t *>(file + 0x14u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(file) = file + 0x4Au;
}

// Original 0x800C2EE8: path normalizer. Finds the first ':' with func_800C9350 (a null result keeps the whole path, otherwise the text after it is
// used), copies it with strcpy into a stack buffer, then for each byte (signed char) maps '\\' to '/' and subtracts 32 when bit 2 of the byte's
// entry in the table at 0x800F6CA1 is set (lowercase to uppercase). A second func_800C9350 call with ';' follows, and the result is the value
// of func_80082BC4(arg2, buffer, arg3).
uint32_t func_800C2EE8(uint32_t path, uint32_t destination, uint32_t length) {
    char buffer[128];
    const uint32_t found = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x800C9350u)(path, 0x3Au);
    const uint32_t source = found == 0u ? path : found + 1u;
    reinterpret_cast<void (*)(char *, uint32_t)>(0x80082AD4u)(buffer, source);
    const uint32_t size = reinterpret_cast<uint32_t (*)(char *)>(0x80082B58u)(buffer);
    const volatile uint8_t *const table = reinterpret_cast<const volatile uint8_t *>(0x800F6CA1u);
    for (uint32_t index = 0u; index < size; ++index) {
        const int32_t character = static_cast<int8_t>(buffer[index]);
        if (character == 0x5C) {
            buffer[index] = '/';
        } else {
            int32_t mapped = character;
            if ((table[character] & 2u) != 0u) {
                mapped -= 32;
            }
            buffer[index] = static_cast<char>(mapped);
        }
    }
    reinterpret_cast<uint32_t (*)(char *, uint32_t)>(0x800C9350u)(buffer, 0x3Bu);
    return reinterpret_cast<uint32_t (*)(uint32_t, char *, uint32_t)>(0x80082BC4u)(destination, buffer, length);
}

// Original 0x800A05F0: CARD channel abort. The channel block is 0x801EF950 + channel * 0x110. With interrupts disabled (OSDisableInterrupts
// 0x8008B060), when the block's first word is non-zero it calls func_8008F668(channel, 0), func_8008FA98(channel) and OSCancelAlarm
// (0x800892E0) on block + 0xE0, then clears the first word, stores `result` in the word at +4 and clears the word at +0x24. Interrupts are
// restored (OSRestoreInterrupts 0x8008B088).
void func_800A05F0(uint32_t channel, uint32_t result) {
    const uint32_t block = 0x801EF950u + channel * 0x110u;
    const uint32_t interrupts = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    if (*reinterpret_cast<volatile uint32_t *>(block) != 0u) {
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8008F668u)(channel, 0u);
        reinterpret_cast<void (*)(uint32_t)>(0x8008FA98u)(channel);
        reinterpret_cast<void (*)(uint32_t)>(0x800892E0u)(block + 0xE0u);
        *reinterpret_cast<volatile uint32_t *>(block) = 0u;
        *reinterpret_cast<volatile uint32_t *>(block + 4u) = result;
        *reinterpret_cast<volatile uint32_t *>(block + 0x24u) = 0u;
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(interrupts);
}

// Original 0x800B55A4: when the pointer word at 0x80188728 is non-zero, builds a 19-word record on the stack (the pointer, zeros, 0xFF words and
// the three float words read from 0x800F7E00, 0x800F7E04 and 0x800F7E08, laid out as in the stores) and calls func_800B51BC(record).
void func_800B55A4(void) {
    const uint32_t pointer = *reinterpret_cast<volatile uint32_t *>(0x80188728u);
    if (pointer == 0u) {
        return;
    }
    const uint32_t a = *reinterpret_cast<volatile uint32_t *>(0x800F7E00u);
    const uint32_t b = *reinterpret_cast<volatile uint32_t *>(0x800F7E04u);
    const uint32_t c = *reinterpret_cast<volatile uint32_t *>(0x800F7E08u);
    uint32_t record[19];
    record[0] = pointer;   // +0x08
    record[1] = 0u;        // +0x0C
    record[2] = 0u;        // +0x10
    record[3] = 0xFFu;     // +0x14
    record[4] = 0xFFu;     // +0x18
    record[5] = 0xFFu;     // +0x1C
    record[6] = 0xFFu;     // +0x20
    record[7] = a;         // +0x24
    record[8] = a;         // +0x28
    record[9] = b;         // +0x2C
    record[10] = b;        // +0x30
    record[11] = a;        // +0x34
    record[12] = a;        // +0x38
    record[13] = c;        // +0x3C
    record[14] = c;        // +0x40
    record[15] = a;        // +0x44
    record[16] = a;        // +0x48
    record[17] = a;        // +0x4C
    record[18] = a;        // +0x50
    reinterpret_cast<void (*)(uint32_t *)>(0x800B51BCu)(record);
}

// Original 0x800C11A4: when the word at 0x80259730 is non-zero it prints the message at 0x800F91BC through the variadic func_800C03A8. If the
// word at 0x80204970 is non-zero it calls func_800C1734(file), stores 2 at 0x80204970 + 0xCC, 0 at +0xAC and `file` at +0xA4, and sets the
// word at file + 0xC to 1; otherwise it prints the message at 0x800F91D8. Both paths then set the words at 0x80259760 and 0x80259758 to 1
// and the word at 0x80204994 to 0.
void func_800C11A4(uint32_t file) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u) {
        return;
    }
    typedef void (*PrintFunction)(const char *, ...);
    const PrintFunction print = reinterpret_cast<PrintFunction>(0x800C03A8u);
    print(reinterpret_cast<const char *>(0x800F91BCu));
    const uint32_t state = 0x80204970u;
    if (*reinterpret_cast<volatile uint32_t *>(state) != 0u) {
        reinterpret_cast<void (*)(uint32_t)>(0x800C1734u)(file);
        *reinterpret_cast<volatile uint32_t *>(state + 0xCCu) = 2u;
        *reinterpret_cast<volatile uint32_t *>(state + 0xACu) = 0u;
        *reinterpret_cast<volatile uint32_t *>(state + 0xA4u) = file;
        *reinterpret_cast<volatile uint32_t *>(file + 0xCu) = 1u;
    } else {
        print(reinterpret_cast<const char *>(0x800F91D8u));
    }
    *reinterpret_cast<volatile uint32_t *>(0x80259760u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(0x80204994u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0x80259758u) = 1u;
}

// Original 0x8009E2C0: CARD initialization. Skipped when both the word at 0x801EF950 + 0x10C and the word at + 0x21C are non-zero. Otherwise it
// stores the halfword result of func_800C9F28 at 0x80259CD8, calls OSRegisterVersion (0x80088F94) with the word at 0x80259628, DSPInit
// (0x800D09CC) and fun_80088FC0, then for each of the two channel blocks (0x110 apart) stores -3 at +4, calls OSInitThreadQueue (0x8008CFE8) on
// +0x8C and OSCreateAlarm (0x80089018) on +0xE0; finally it calls func_8009E374(0x80000000) and OSRegisterResetFunction (0x8008BBBC) with
// 0x80186FB8.
void func_8009E2C0(void) {
    const uint32_t blocks = 0x801EF950u;
    if (*reinterpret_cast<volatile uint32_t *>(blocks + 0x10Cu) != 0u && *reinterpret_cast<volatile uint32_t *>(blocks + 0x21Cu) != 0u) {
        return;
    }
    *reinterpret_cast<volatile uint16_t *>(0x80259CD8u) = static_cast<uint16_t>(reinterpret_cast<uint32_t (*)(void)>(0x800C9F28u)());
    reinterpret_cast<void (*)(uint32_t)>(0x80088F94u)(*reinterpret_cast<volatile uint32_t *>(0x80259628u));
    reinterpret_cast<void (*)(void)>(0x800D09CCu)();
    reinterpret_cast<void (*)(void)>(0x80088FC0u)();
    uint32_t block = blocks;
    for (int32_t channel = 0; channel < 2; ++channel) {
        *reinterpret_cast<volatile int32_t *>(block + 4u) = -3;
        reinterpret_cast<void (*)(uint32_t)>(0x8008CFE8u)(block + 0x8Cu);
        reinterpret_cast<void (*)(uint32_t)>(0x80089018u)(block + 0xE0u);
        block += 0x110u;
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8009E374u)(0x80000000u);
    reinterpret_cast<void (*)(uint32_t)>(0x8008BBBCu)(0x80186FB8u);
}

// Original 0x8009EA74: CARD block write start. Increments the halfword at buffer + 4, calls func_8009ED84(buffer + 4, 0x1FFC, buffer,
// buffer + 2) and func_80089D50(buffer, 0x2000), stores `callback` at block + 0xD8 (block = 0x801EF950 + channel * 0x110), then calls
// func_8009E1E0(channel, block word +0xC * ((buffer - block word +0x80) >> 13), 0x8009E7F8).
void func_8009EA74(uint32_t channel, uint32_t buffer, uint32_t callback) {
    const uint32_t block = 0x801EF950u + channel * 0x110u;
    volatile uint16_t *const counter = reinterpret_cast<volatile uint16_t *>(buffer + 4u);
    *counter = static_cast<uint16_t>(*counter + 1u);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x8009ED84u)(buffer + 4u, 0x1FFCu, buffer, buffer + 2u);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D50u)(buffer, 0x2000u);
    *reinterpret_cast<volatile uint32_t *>(block + 0xD8u) = callback;
    const uint32_t index = (buffer - *reinterpret_cast<volatile uint32_t *>(block + 0x80u)) >> 13;
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x8009E1E0u)(
        channel, *reinterpret_cast<volatile uint32_t *>(block + 0xCu) * index, 0x8009E7F8u);
}

// Original 0x8009E9D8: CARD block chain walk. Returns -3 when the first word of the channel block (0x801EF950 + channel * 0x110) is zero.
// Otherwise walks the halfword chain starting at `start` through the table whose address is the block word +0x88: each entry index must be at
// least 5 and below the block halfword +0x10 (otherwise returns -6); the entry is read, cleared to 0, and the table halfword +6 is
// incremented. At the 0xFFFF terminator it returns func_8009EA74(channel, table, callback).
int32_t func_8009E9D8(uint32_t channel, uint32_t start, uint32_t callback) {
    const uint32_t block = 0x801EF950u + channel * 0x110u;
    if (*reinterpret_cast<volatile uint32_t *>(block) == 0u) {
        return -3;
    }
    const uint32_t table = *reinterpret_cast<volatile uint32_t *>(block + 0x88u);
    uint32_t entry = start;
    while ((entry & 0xFFFFu) != 0xFFFFu) {
        const uint32_t index = entry & 0xFFFFu;
        if (index < 5u || index >= *reinterpret_cast<volatile uint16_t *>(block + 0x10u)) {
            return -6;
        }
        volatile uint16_t *const slot = reinterpret_cast<volatile uint16_t *>(table + index * 2u);
        entry = *slot;
        *slot = 0;
        volatile uint16_t *const counter = reinterpret_cast<volatile uint16_t *>(table + 6u);
        *counter = static_cast<uint16_t>(*counter + 1u);
    }
    return reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x8009EA74u)(channel, table, callback);
}

// Original 0x800AD0EC: free-list carve. Rounds `bytes` up to a multiple of 8 and calls func_800ACFA8(size, &mode) with mode preset to 0x14; the
// callee returns a base pointer and updates mode. Mode 1 returns at once. Otherwise the word at 0x80188344 + (((size - 1) >> 1) & 0x3FFFFFFC)
// is set to base + size and the block is cut into size-byte cells linked through their first word: mode 2 terminates the single cell with 0;
// any other mode links cells until the count reaches mode - 1 and terminates the last with 0.
void func_800AD0EC(uint32_t bytes) {
    const uint32_t size = (bytes + 7u) & 0xFFFFFFF8u;
    volatile int32_t mode = 0x14;
    const uint32_t base = reinterpret_cast<uint32_t (*)(uint32_t, volatile int32_t *)>(0x800ACFA8u)(size, &mode);
    if (mode == 1) {
        return;
    }
    uint32_t current = base + size;
    *reinterpret_cast<volatile uint32_t *>(0x80188344u + (((size - 1u) >> 1) & 0x3FFFFFFCu)) = current;
    if (mode == 2) {
        *reinterpret_cast<volatile uint32_t *>(current) = 0u;
        return;
    }
    int32_t count = 1;
    uint32_t next = current + size;
    do {
        *reinterpret_cast<volatile uint32_t *>(current) = next;
        ++count;
        current = next;
        next = current + size;
    } while (mode - 1 != count);
    *reinterpret_cast<volatile uint32_t *>(current) = 0u;
}

// Original 0x80088140: indirect-call thunk. Calls the routine whose address is stored in the word at 0x801843A4 and returns its result.
uint32_t func_80088140(void) {
    return reinterpret_cast<uint32_t (*)(void)>(*reinterpret_cast<volatile uint32_t *>(0x801843A4u))();
}

// Original 0x8008816C (part of the 204-byte span listed for func_80088140): stores the address of the routine at 0x800881A0 in the word at
// 0x801843A4, calls it and returns its result.
uint32_t func_8008816C(void) {
    *reinterpret_cast<volatile uint32_t *>(0x801843A4u) = 0x800881A0u;
    return reinterpret_cast<uint32_t (*)(void)>(0x800881A0u)();
}

// Original 0x800881A0 (part of the same span): on first use (word at 0x801ED5D8 zero) sets that word to 1, clears 0x10 bytes at 0x801ED5C8 with
// memset (0x80082874) and stores 0x801ED5DC in the word at 0x801ED5CC. Returns 0x801ED5C8.
uint32_t func_800881A0(void) {
    if (*reinterpret_cast<volatile uint32_t *>(0x801ED5D8u) == 0u) {
        *reinterpret_cast<volatile uint32_t *>(0x801ED5D8u) = 1u;
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x80082874u)(0x801ED5C8u, 0u, 0x10u);
        *reinterpret_cast<volatile uint32_t *>(0x801ED5CCu) = 0x801ED5DCu;
    }
    return 0x801ED5C8u;
}

// Original 0x800AD198: guarded free-list pop. With P = func_80088140() and A = the word P[1], links a three-word frame {saved A[1], 0x800E4F28,
// &anchor} (anchor is the two words below it) into A[1] for the duration of the call, then pops the head cell from the list at
// 0x80188344 + (((size - 1) >> 1) & 0x3FFFFFFC): a non-zero head is replaced by its first word and returned; when the list is empty
// func_800AD0EC(size) is called and its register result is passed through. Finally A[1] is restored from the frame's first word.
uint32_t func_800AD198(uint32_t size) {
    const uint32_t record = reinterpret_cast<uint32_t (*)(void)>(0x80088140u)();
    volatile uint32_t *const anchor = reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(record + 4u));
    struct Frame {
        uint32_t slot[2];
        uint32_t previous;
        uint32_t handler;
        uint32_t anchor_address;
    };
    volatile Frame frame;
    frame.previous = anchor[1];
    frame.handler = 0x800E4F28u;
    frame.anchor_address = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(&frame.slot[0]));
    anchor[1] = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(&frame.previous));
    volatile uint32_t *const entry = reinterpret_cast<volatile uint32_t *>(0x80188344u + (((size - 1u) >> 1) & 0x3FFFFFFCu));
    uint32_t result = *entry;
    if (result != 0u) {
        *entry = *reinterpret_cast<volatile uint32_t *>(result);
    } else {
        result = reinterpret_cast<uint32_t (*)(uint32_t)>(0x800AD0ECu)(size);
    }
    volatile uint32_t *const restore = reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(record + 4u));
    restore[1] = *reinterpret_cast<volatile uint32_t *>(restore[1]);
    return result;
}

// UNVERIFIED draft for the 0x80090F04..0x80091543 assembly-fallback span.
// The span contains the exported SI completion reader and a second local
// interrupt entry at 0x80091200. This is a control-flow reconstruction only;
// its MMIO, interrupt, alarm, callback, and transfer behavior has not been
// compared with the pristine DOL. See research/SI_INTERRUPT_REGION_FIRST_DRAFT.md.
static uint32_t SIReadWord_Unverified(uint32_t address) {
    return *reinterpret_cast<volatile uint32_t *>(address);
}
static void SIWriteWord_Unverified(uint32_t address, uint32_t value) {
    *reinterpret_cast<volatile uint32_t *>(address) = value;
}
static uint64_t SIReadTime_Unverified(void) {
    return reinterpret_cast<uint64_t (*)(void)>(0x8008E868u)();
}

// UNVERIFIED: static reconstruction of the SI completion reader.
uint32_t func_80090F04(void) {
    const uint32_t si = 0xCC006400u;
    const uint32_t globals = 0x80185CE8u;
    uint32_t result = SIReadWord_Unverified(si + 0x38u);
    uint32_t control = SIReadWord_Unverified(si + 0x34u);
    control = (control | 0x80000000u) & ~1u;
    SIWriteWord_Unverified(si + 0x34u, control);

    const int32_t active = static_cast<int32_t>(SIReadWord_Unverified(globals + 0x44u));
    if (active < 0) return result;

    const uint64_t now = SIReadTime_Unverified();
    const uint32_t timestamp = 0x801EE320u + uint32_t(active) * 8u;
    SIWriteWord_Unverified(timestamp, uint32_t(now >> 32));
    SIWriteWord_Unverified(timestamp + 4u, uint32_t(now));

    const uint32_t byte_count = SIReadWord_Unverified(globals + 0x4Cu);
    uint32_t destination = SIReadWord_Unverified(globals + 0x50u);
    uint32_t words = byte_count >> 2;
    uint32_t copied = 0;
    while (copied < words) {
        const uint32_t source = si + 0x80u + copied * 4u;
        SIWriteWord_Unverified(destination + copied * 4u,
                               SIReadWord_Unverified(source));
        ++copied;
    }
    destination += words * 4u;
    const uint32_t tail = byte_count & 3u;
    if (tail != 0u) {
        const uint32_t packed = SIReadWord_Unverified(si + 0x80u + words * 4u);
        for (uint32_t i = 0; i < tail; ++i) {
            const uint32_t shift = 24u - i * 8u;
            *reinterpret_cast<volatile uint8_t *>(destination + i) = uint8_t(packed >> shift);
        }
    }

    const uint32_t status = SIReadWord_Unverified(si + 0x34u);
    if ((status & 0x20000000u) != 0u) {
        const unsigned shift = unsigned(3 - active) * 8u;
        result = (result >> shift) & 0xFu;
        if ((result & 8u) != 0u) {
            const uint32_t channel_state = globals + 0x58u + uint32_t(active) * 4u;
            if ((SIReadWord_Unverified(channel_state) & 0x80u) == 0u)
                SIWriteWord_Unverified(channel_state, 8u);
        }
        if (result == 0u) result = 4u;
    } else {
        const uint64_t completed = SIReadTime_Unverified();
        const uint32_t stamp = 0x801EE300u + uint32_t(active) * 8u;
        SIWriteWord_Unverified(stamp, uint32_t(completed >> 32));
        SIWriteWord_Unverified(stamp + 4u, uint32_t(completed));
        result = 0u;
    }
    SIWriteWord_Unverified(globals + 0x44u, 0xFFFFFFFFu);
    return result;
}

// UNVERIFIED: local handler installed at 0x80091200 by SIInit.
void SIInterruptHandler_UnverifiedDraft(uint32_t interrupt, uint32_t context) {
    const uint32_t si = 0xCC006400u;
    const uint32_t globals = 0x80185CE8u;
    const uint32_t records = 0x801EE1E0u;
    const uint32_t status = SIReadWord_Unverified(si + 0x34u);
    if ((status & 0xC0000000u) != 0xC0000000u) return;

    const uint32_t previous_channel = SIReadWord_Unverified(globals + 0x44u);
    const uint32_t completion = func_80090F04();
    const uint32_t callback = SIReadWord_Unverified(globals + 0x54u);
    SIWriteWord_Unverified(globals + 0x54u, 0u);

    // Alarm records are 0x20 bytes apart. The alarm object itself is in the
    // parallel 0x28-byte-stride array, as shown by the two address formulas.
    for (unsigned step = 1; step <= 4; ++step) {
        const unsigned channel = (previous_channel + step) & 3u;
        const uint32_t record = records + channel * 0x20u;
        if (static_cast<int32_t>(SIReadWord_Unverified(record)) == -1) continue;
        const uint64_t now = SIReadTime_Unverified();
        const uint64_t deadline = (uint64_t(SIReadWord_Unverified(record + 0x18u)) << 32) |
                                  SIReadWord_Unverified(record + 0x1Cu);
        if (now < deadline) continue;
        typedef int32_t (*ExpiredTransfer)(uint32_t,uint32_t,uint32_t,uint32_t,uint32_t,uint32_t);
        const int32_t expired = reinterpret_cast<ExpiredTransfer>(0x80091850u)(
            SIReadWord_Unverified(record), SIReadWord_Unverified(record + 4u),
            SIReadWord_Unverified(record + 8u), SIReadWord_Unverified(record + 0xCu),
            SIReadWord_Unverified(record + 0x10u), SIReadWord_Unverified(record + 0x14u));
        if (expired != 0) {
            reinterpret_cast<void (*)(uint32_t)>(0x800892E0u)(records + channel * 0x28u + 0x80u);
            SIWriteWord_Unverified(record, 0xFFFFFFFFu);
        }
    }
    if (callback != 0u)
        reinterpret_cast<void (*)(uint32_t,uint32_t,uint32_t)>(callback)(previous_channel, completion, context);

    const uint32_t channel = previous_channel;
    const uint32_t error_mask = 0x0F000000u >> (channel * 8u);
    SIWriteWord_Unverified(si + 0x38u, SIReadWord_Unverified(si + 0x38u) & error_mask);

    // The following dispatch is copied as a conservative outline. The r6
    // argument reaching SITransfer is not established by this isolated span;
    // retaining zero here is explicitly an unverified placeholder.
    const uint32_t channel_state = globals + 0x58u + channel * 4u;
    if (SIReadWord_Unverified(channel_state) == 0x80u &&
        static_cast<int32_t>(SIReadWord_Unverified(records + channel * 0x20u)) == -1 &&
        SIReadWord_Unverified(globals + 0x44u) != channel) {
        const uint32_t bus = SIReadWord_Unverified(0x800000F8u) >> 2;
        const uint32_t scaled = uint32_t((uint64_t(0x431BDE83u) * bus) >> 32);
        const uint32_t length = (((scaled >> 15) * 0x41u) >> 3);
        typedef void (*Transfer)(uint32_t,uint32_t,uint32_t,uint32_t,uint32_t,uint32_t,uint32_t,uint32_t);
        reinterpret_cast<Transfer>(0x80091E94u)(channel, 0x80259A80u, 1u, 0u, 3u,
                                                0x80092000u, 0u, length);
    }

    if ((status & 0x18000000u) != 0x18000000u) return;

    const uint32_t line = reinterpret_cast<uint32_t (*)(void)>(0x80098A08u)() + 1u;
    const uint32_t scanlines = 0x801EE3C0u;
    for (unsigned port = 0; port < 4; ++port) {
        if (reinterpret_cast<int32_t (*)(uint32_t)>(0x80091C70u)(port) != 0)
            SIWriteWord_Unverified(scanlines + port * 4u, line);
    }

    const uint32_t window_flags = SIReadWord_Unverified(globals + 0x48u);
    const uint32_t window = ((window_flags >> 6) & 0x3FFu) >> 1;
    for (unsigned port = 0; port < 4; ++port) {
        if ((window_flags & (0x80u >> port)) == 0u) continue;
        const uint32_t start_line = SIReadWord_Unverified(scanlines + port * 4u);
        if (start_line == 0u || start_line + window < line) return;
    }

    SIWriteWord_Unverified(scanlines, 0u);
    SIWriteWord_Unverified(records + 0x1E4u, 0u);
    SIWriteWord_Unverified(records + 0x1E8u, 0u);
    SIWriteWord_Unverified(records + 0x1ECu, 0u);
    const uint32_t callbacks = records + 0x1A0u;
    for (unsigned index = 0; index < 4; ++index) {
        const uint32_t fn = SIReadWord_Unverified(callbacks + index * 4u);
        if (fn != 0u)
            reinterpret_cast<void (*)(uint32_t,uint32_t)>(fn)(interrupt, context);
    }
}
}
