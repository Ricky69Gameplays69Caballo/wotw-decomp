// Unverified C++ candidates for remaining assembly fallbacks.
//
// These functions were written from reading the PowerPC assembly and were NOT differentially verified against the pristine DOL.
// They are credited in the inventory only as RECONSTRUCTED_UNVERIFIED. Callees are declared by name where the SDK symbol is known
// and otherwise called through their original absolute addresses. Register-only outputs and stack-frame details may not be
// represented faithfully.
#include <stdarg.h>
#include <stdint.h>
#include <math.h>
#include <cmath>
#include <cstring>

// FIRST DRAFT for ReadArrayUnlock at 0x800A27C8 (324 bytes). The packet and
// EXI call sequence below follow the assembly. EXIImmEx's direction naming is
// intentionally left literal (1, then 0) until its return/value semantics
// are checked against the original SDK routine. A zero return from any EXI
// operation contributes to the original error accumulator.
int32_t ReadArrayUnlock(uint32_t channel, uint32_t encoded_address,
                        uint32_t user_buffer, uint32_t user_length,
                        uint32_t address_format) {
    const uint32_t card_block = 0x801FF950u + channel * 0x110u;
    const int32_t selected = reinterpret_cast<int32_t(*)(uint32_t, uint32_t, uint32_t)>(
        0x8008FB54u)(channel, 0u, 4u);
    if (selected == 0) {
        return -3;
    }

    const uint32_t address = encoded_address & 0xFFFFF000u;
    uint8_t command[5] = {0x52u, 0u, 0u, 0u, 0u};
    if (address_format == 0u) {
        command[1] = static_cast<uint8_t>((address >> 29) & 3u);
        command[2] = static_cast<uint8_t>((address >> 21) & 0xFFu);
        command[3] = static_cast<uint8_t>((address >> 19) & 3u);
        command[4] = static_cast<uint8_t>((address >> 12) & 0x7Fu);
    } else {
        command[1] = static_cast<uint8_t>(address >> 24);
        command[2] = static_cast<uint8_t>(address >> 16);
    }

    const int32_t (*exi_imm)(uint32_t, uint32_t, uint32_t, uint32_t) =
        reinterpret_cast<int32_t(*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x8008F248u);
    uint32_t failed = 0u;
    if (exi_imm(channel, reinterpret_cast<uint32_t>(command), 5u, 1u) == 0) {
        failed |= 1u;
    }

    const uint32_t staging_buffer = *reinterpret_cast<volatile uint32_t *>(card_block + 0x80u);
    const uint32_t staging_length = *reinterpret_cast<volatile uint32_t *>(card_block + 0x14u);
    if (exi_imm(channel, staging_buffer + 0x200u, staging_length, 1u) == 0) {
        failed |= 1u;
    }
    if (exi_imm(channel, user_buffer, user_length, 0u) == 0) {
        failed |= 1u;
    }

    const int32_t deselected = reinterpret_cast<int32_t(*)(uint32_t)>(
        0x8008FC80u)(channel);
    if (deselected == 0) {
        failed |= 1u;
    }
    return failed != 0u ? -3 : 0;
}

static uint32_t draft_load_u32(const uint8_t *p) { return *reinterpret_cast<const volatile uint32_t *>(p); }
static void draft_store_u32(uint8_t *p, uint32_t v) { *reinterpret_cast<volatile uint32_t *>(p) = v; }
static void draft_log(uint32_t address, uint32_t message) { reinterpret_cast<void (*)(uint32_t, uint32_t)>(address)(message, 0); }
static int draft_dvd_read(void *file, void *buffer, uint32_t size, uint32_t offset, void *callback, uint32_t priority) { return reinterpret_cast<int (*)(void *, void *, uint32_t, uint32_t, void *, uint32_t)>(0x800930A0u)(file, buffer, size, offset, callback, priority); }
static void draft_call2(uint32_t address, uint32_t a, uint32_t b) { reinterpret_cast<void (*)(uint32_t, uint32_t)>(address)(a, b); }
static uint32_t draft_call1ret(uint32_t address, uint32_t a) { return reinterpret_cast<uint32_t (*)(uint32_t)>(address)(a); }

// UNVERIFIED FIRST DRAFT: 0x800C63D4 (668-byte span, including local callback).
// This is a host-readable translation of the streaming/DMA producer path.
// Field meanings and callback row arithmetic remain provisional.
extern "C" int func_800C63D4_Draft(uint8_t *stream) {
    constexpr uint32_t chunk_size = 0x8000;
    uint32_t index = draft_load_u32(stream + 0x64);
    uint32_t position = draft_load_u32(stream + 0x68);
    uint32_t limit = draft_load_u32(stream + 0x7C);
    uint32_t file_base = draft_load_u32(stream + 0x78);
    uint32_t amount = chunk_size;

    if (position + chunk_size >= limit) {
        amount = limit - position;
        draft_log(0x800C0460, 0x800F9B94);
        draft_store_u32(stream + 0x74, 1);
        draft_store_u32(stream + 0x6C, 0);
        draft_store_u32(stream + 0xA4, index);
    }
    const uint32_t aligned = (amount + 0x1F) & ~0x1Fu;
    if (static_cast<int32_t>(aligned) <= 0) {
        draft_log(0x800C03A8, 0x800F9BAC);
        return 0;
    }

    const uint32_t slot = draft_load_u32(stream + 0x54 + index * 4);
    if (!draft_load_u32(stream + 0x98) && draft_load_u32(stream + 0x74)) {
        const uint32_t clear_size = chunk_size - aligned;
        std::memset(reinterpret_cast<void *>(slot + amount), 0, clear_size);
    }
    draft_store_u32(stream + 0x48, 1);
    const uint32_t signed_index = index & 0x80000000u ? 0u - index : index;
    draft_store_u32(stream + 0x64, signed_index);
    draft_call2(0x800C0DE8, slot, aligned);
    const int queued = draft_dvd_read(
        reinterpret_cast<void *>(reinterpret_cast<uintptr_t>(stream) + 8),
        reinterpret_cast<void *>(static_cast<uintptr_t>(slot)), aligned,
        file_base + position, reinterpret_cast<void *>(0x800C6520), 2);
    if (queued) {
        draft_store_u32(stream + 0x94, aligned);
        draft_store_u32(stream + 0x68, position + aligned);
    } else {
        draft_log(0x800C03A8, 0x800F9BD4);
        draft_store_u32(stream + 0x48, static_cast<uint32_t>(queued));
    }
    return queued;
}

// Local DVD completion callback at 0x800C6520. UNVERIFIED: the table layout is
// reconstructed directly from indexed address arithmetic in the assembly.
extern "C" void func_800C6520_Draft(int status, uint8_t *row) {
    constexpr uintptr_t table = 0x80209224u;
    constexpr uint32_t stride = 0xF0;
    if (status == -1) {
        draft_log(0x800C03A8, 0x800F9BFC);
        return;
    }
    for (uint32_t i = 0; i < 8; ++i) {
        uint8_t *entry = reinterpret_cast<uint8_t *>(table + i * stride);
        if (row != entry) continue;
        if (!draft_load_u32(entry - 4)) return;
        if (!draft_load_u32(entry + 0xDC)) {
            draft_store_u32(entry + 0xDC, 1);
            if (draft_load_u32(entry + 0x98) &&
                draft_load_u32(entry + 0x8C) == draft_load_u32(entry + 0x60)) {
                const uint32_t buffer = draft_load_u32(entry + 0x94);
                draft_call2(0x800C0DE8, buffer, 0x8000);
                draft_dvd_read(reinterpret_cast<void *>(table + 0xA0 + i * stride),
                    reinterpret_cast<void *>(static_cast<uintptr_t>(buffer)), 0x8000,
                    0, reinterpret_cast<void *>(0x800C6D64), 2);
            }
        }
        uint8_t *state_entry = reinterpret_cast<uint8_t *>(0x8020921Cu + i * stride);
        if (draft_load_u32(state_entry + 0x90) == 1 && draft_load_u32(state_entry + 0x98)) {
            const uint32_t result = draft_call1ret(0x800C6E38,
                                              reinterpret_cast<uintptr_t>(state_entry));
            draft_store_u32(state_entry + 0xE8, result);
        }
        call_void_u32(0x800C6670, reinterpret_cast<uintptr_t>(entry - 8));
        draft_store_u32(reinterpret_cast<uint8_t *>(table + 0x40 + i * stride), 0);
        return;
    }
}

// FIRST DRAFT for SDK PSMTXInverse at 0x80092928 (200 bytes). This is the
// scalar cofactor translation of the paired-single routine. The original
// uses fused paired-single operations and `fres` plus one Newton refinement;
// this draft intentionally uses ordinary scalar float operations and is NOT
// bit-matching. Singular matrices return 0 without writing the destination.
// On success, the fourth column is explicitly zeroed and the 3x3 inverse is
// written in the GameCube 3x4 matrix layout. Do not treat this as verified.
extern "C" int PSMTXInverse(const float *source, float *destination) {
    const float a = source[0], b = source[1], c = source[2];
    const float d = source[4], e = source[5], f = source[6];
    const float g = source[8], h = source[9], i = source[10];

    const float c00 = e * i - f * h;
    const float c01 = f * g - d * i;
    const float c02 = d * h - e * g;
    const float c10 = c * h - b * i;
    const float c11 = a * i - c * g;
    const float c12 = b * g - a * h;
    const float c20 = b * f - c * e;
    const float c21 = c * d - a * f;
    const float c22 = a * e - b * d;
    const float determinant = a * c00 + d * c10 + g * c20;

    if (determinant == 0.0f) {
        return 0;
    }

    const float reciprocal = 1.0f / determinant;
    destination[0] = c00 * reciprocal;
    destination[1] = c01 * reciprocal;
    destination[2] = c02 * reciprocal;
    destination[3] = 0.0f;
    destination[4] = c10 * reciprocal;
    destination[5] = c11 * reciprocal;
    destination[6] = c12 * reciprocal;
    destination[7] = 0.0f;
    destination[8] = c20 * reciprocal;
    destination[9] = c21 * reciprocal;
    destination[10] = c22 * reciprocal;
    destination[11] = 0.0f;
    return 1;
}

extern "C" uint32_t OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(uint32_t level);
extern "C" void OSSleepThread(void *queue);
extern "C" void AIStopDMA(void);
extern "C" void DSPCancelTask(void *task);

// Original 0x8008BC40: sets HID0 bit 0x8, waits about 0x1124 time-base ticks, writes 3 and the argument to 0xCC003024, then never
// returns (the original branches back into a spin loop).
void func_8008BC40(uint32_t argument1) {
    for (;;) {
        *reinterpret_cast<volatile uint32_t *>(0xCC003024u) = 3u;
        *reinterpret_cast<volatile uint32_t *>(0xCC003024u) = argument1;
    }
}

// Helpers shared by the effect-system first drafts below.
static volatile uint32_t& effect_word(uint32_t address) {
    return *reinterpret_cast<volatile uint32_t*>(address);
}
static volatile uint8_t& effect_byte(uint32_t address) {
    return *reinterpret_cast<volatile uint8_t*>(address);
}
static void effect_copy(uint32_t destination, uint32_t source, uint32_t size) {
    reinterpret_cast<void(*)(uint32_t, uint32_t, uint32_t)>(0x800827D0u)(destination, source, size);
}

// FIRST DRAFT from 0x80007ABC (596 bytes). This is the game's memory-card
// save-slot state worker. Its global state selects the card-check/mount,
// open/initialize, or save-file/free-space path. Record offsets and the
// status-bit meanings are kept literal because their names are not yet
// confirmed. All card and file helpers remain calls into their original DOL
// addresses; this body has not been differentially checked.
int32_t func_80007ABC(uint32_t save_context, uint32_t keep_card_open) {
    const uint32_t channel = effect_word(save_context + 4u);
    const uint32_t record = save_context + 0x48u + channel * 0x18u;
    int32_t result = -258;
    const uint32_t state = effect_word(0x800FC1C8u);

    if (state == 0u) {
        uint32_t free_bytes = 0u;
        uint32_t total_bytes = 0u;
        result = reinterpret_cast<int32_t(*)(uint32_t, uint32_t *, uint32_t *)>(
            0x8009FD8Cu)(channel, &free_bytes, &total_bytes);

        if (result < 0 || (result == 0 && total_bytes != 0x2000u)) {
            effect_byte(record + 0x0Cu) = uint8_t(state);
            effect_word(record + 8u) = state;
            if (result == 0) {
                result = -260;
            } else if (result == -2) {
                // This path replaces the status byte with 0x40; the later
                // open-file -2 path below instead ORs the flag into it.
                effect_byte(record + 0x0Cu) = 0x40u;
            }
        } else {
            effect_byte(record + 0x0Cu) = 1u;
            result = reinterpret_cast<int32_t(*)(uint32_t, uint32_t, uint32_t, uint32_t)>(
                0x800A0450u)(channel, 0x8024A740u, 0u, 0u);
            if (result == -2) {
                effect_byte(record + 0x0Cu) |= 0x40u;
            }
            if (result == -6 || result >= 0) {
                effect_word(0x800FC1C8u) = 1u;
                result = -1;
            }
        }
    } else if (state == 1u) {
        result = reinterpret_cast<int32_t(*)(uint32_t)>(0x8009E4C8u)(channel);
        if (result == 0 || result == -6) {
            result = reinterpret_cast<int32_t(*)(uint32_t, uint32_t)>(
                0x8009FC98u)(channel, 0u);
            if (result >= 0) {
                effect_word(0x800FC1C8u) = 2u;
                result = -1;
            } else if (result == -5) {
                effect_byte(record + 0x0Cu) |= 0x80u;
            }
        } else if (result == -5) {
            effect_byte(record + 0x0Cu) |= 0x80u;
        }
    } else if (state == 2u) {
        result = reinterpret_cast<int32_t(*)(uint32_t)>(0x8009E4C8u)(channel);
        if (result == 0) {
            result = reinterpret_cast<int32_t(*)(uint32_t, uint32_t, uint32_t)>(
                0x800A1390u)(channel, save_context + 8u, 0x80193440u);
            if (result == 0) {
                effect_byte(record + 0x0Cu) |= 4u;
            }

            int32_t free_blocks = 0;
            int32_t free_files = 0;
            result = reinterpret_cast<int32_t(*)(uint32_t, int32_t *, int32_t *)>(
                0x8009E4F8u)(channel, &free_blocks, &free_files);
            if (result >= 0 && free_files > 0) {
                int32_t blocks = free_blocks;
                if (blocks < 0) blocks += 0x1FFF;
                blocks >>= 13;
                effect_word(record + 4u) = uint32_t(blocks);
                if (blocks > 1 || (effect_byte(record + 0x0Cu) & 4u)) {
                    effect_byte(record + 0x0Cu) |= 8u;
                }
            }
        }
    }

    if (result != -1) {
        if (result == -5) {
            effect_byte(record + 0x0Cu) |= 0x80u;
        } else if (result == 0) {
            effect_word(record + 8u) = 1u;
        }
        if (keep_card_open == 0u) {
            reinterpret_cast<void(*)(uint32_t)>(0x800A068Cu)(channel);
        }
        effect_word(0x800FC1C8u) = 0u;
    }
    return result;
}

// FIRST DRAFT from 0x800B9E80 (160 bytes). It selects between two allocator
// callbacks stored at 0x8018887C and 0x80188878. The first callback is used
// preferentially; only a failed allocation through the second callback is
// reported. The incoming alignment and flags are not read by this wrapper.
void OSReport(const char *format, ...);
void *PSR_Malloc(uint32_t size, uint32_t alignment, uint32_t flags) {
    (void)alignment;
    (void)flags;
    if (size == 0u) return reinterpret_cast<void *>(0u);

    const uint32_t primary = effect_word(0x8018887Cu);
    if (primary != 0u) {
        const uint32_t result = reinterpret_cast<uint32_t(*)(uint32_t)>(primary)(size);
        return reinterpret_cast<void *>(result);
    }

    const uint32_t fallback = effect_word(0x80188878u);
    if (fallback != 0u) {
        const uint32_t result = reinterpret_cast<uint32_t(*)(uint32_t)>(fallback)(size);
        if (result == 0u) {
            OSReport(reinterpret_cast<const char *>(0x800F8470u), size);
        }
        return reinterpret_cast<void *>(result);
    }

    OSReport(reinterpret_cast<const char *>(0x800F84D0u));
    return reinterpret_cast<void *>(0u);
}

// FIRST DRAFT from 0x800B1F58 (460 bytes). The routine dereferences its
// second argument to obtain a render object, scales the requested alpha to
// the engine's 0..255 range, updates direct slot alpha or nested type-4
// material colors, flushes changed color data, and refreshes transparency
// bits. The render-object and property-table names are inferred from offsets.
void func_80089D50(uint32_t address, uint32_t size);
void PSR_SetObjectAlpha(uint32_t ignored_context, uint32_t object_reference,
                        uint32_t requested_alpha) {
    (void)ignored_context;
    const uint32_t object = effect_word(object_reference);

    // The original reads this byte before its null-object branch.
    if (effect_byte(object + 0x30u) & 2u) return;
    const uint8_t alpha = requested_alpha <= 0x7Eu
        ? uint8_t(requested_alpha << 1)
        : uint8_t(0xFFu);
    if (object == 0u) return;

    const uint32_t slots = effect_word(object + 0x20u);
    if (slots == 0u) return;
    const uint32_t slot_count = effect_word(object + 0x24u);
    bool changed = false;

    for (uint32_t index = 0; index < slot_count; ++index) {
        const uint32_t slot = slots + index * 0x18u;
        const uint32_t slot_flags = effect_word(slot + 0x14u);
        const bool nested_material = (slot_flags & 0x06000000u) == 0x04000000u;

        if (!nested_material) {
            effect_byte(slot + 0x16u) = alpha;
            changed = true;
        } else {
            const uint32_t geometry = effect_word(slot);
            const uint32_t property_table = effect_word(geometry + 0x0Cu);
            uint32_t property_index = 1u;
            uint32_t property_kind = effect_word(property_table + property_index * 8u);
            while (property_kind != 0xFFu && property_kind != 0x0Bu) {
                property_index = (property_index + 1u) & 0xFFu;
                property_kind = effect_word(property_table + property_index * 8u);
            }

            if (property_kind == 0x0Bu) {
                const uint32_t material_table = effect_word(geometry + 8u);
                const uint32_t material = material_table + property_index * 8u;
                if (effect_byte(material) == 4u) {
                    const uint32_t color_count = *reinterpret_cast<volatile uint16_t *>(material + 2u);
                    const uint32_t colors = effect_word(material + 4u);
                    for (uint32_t color_index = 0; color_index < color_count; ++color_index) {
                        effect_byte(colors + color_index * 4u + 3u) = alpha;
                    }
                    const uint32_t flush_size = ((color_count * 4u) + 0x20u) & 0x0007FFE0u;
                    func_80089D50(colors, flush_size);
                    changed = true;
                }
            }
        }

        if ((alpha != 0xFFu) || (effect_byte(slot + 0x14u) & 0x80u)) {
            effect_byte(slot + 0x14u) |= 1u;
        } else {
            effect_byte(slot + 0x14u) &= uint8_t(~1u);
        }
    }

    if (changed) {
        if ((alpha != 0xFFu) || (effect_byte(object + 0x30u) & 0x80u)) {
            effect_byte(object + 0x30u) |= 1u;
        } else {
            effect_byte(object + 0x30u) &= uint8_t(~1u);
        }
    }
}

// FIRST DRAFT from 0x800B2124 (492 bytes). For every render slot whose
// geometry property list contains property 0x0B, this scales three 7-bit
// color channels to bytes and updates material data in one of the original
// layouts: packed 5:6:5 words (type 2), RGB triplets (type 3), or RGB values
// at four-byte strides (type 4). The property/material record names are
// inferred from the access pattern; this routine has not been verified.
void func_800B2124(uint32_t object_reference, uint32_t red_input,
                   uint32_t green_input, uint32_t blue_input) {
    const uint32_t object = effect_word(object_reference);
    const uint32_t slots = effect_word(object + 0x20u);
    const uint32_t slot_count = effect_word(object + 0x24u);

    const auto scale_channel = [](uint32_t value) -> uint8_t {
        return value <= 0x7Eu ? uint8_t(value << 1) : uint8_t(0xFFu);
    };
    const uint8_t red = scale_channel(red_input);
    const uint8_t green = scale_channel(green_input);
    const uint8_t blue = scale_channel(blue_input);

    for (uint32_t slot_index = 0; slot_index < slot_count; ++slot_index) {
        const uint32_t slot = slots + slot_index * 0x18u;
        const uint32_t geometry = effect_word(slot);
        const uint32_t property_table = effect_word(geometry + 0x0Cu);
        uint32_t property_index = 1u;
        uint32_t property_kind = effect_word(property_table + property_index * 8u);
        while (property_kind != 0xFFu && property_kind != 0x0Bu) {
            property_index = (property_index + 1u) & 0xFFu;
            property_kind = effect_word(property_table + property_index * 8u);
        }
        if (property_kind != 0x0Bu) continue;

        const uint32_t material_table = effect_word(geometry + 8u);
        const uint32_t material = material_table + property_index * 8u;
        const uint8_t format = effect_byte(material);
        const uint32_t count = *reinterpret_cast<volatile uint16_t *>(material + 2u);
        uint32_t data = effect_word(material + 4u);

        if (format == 2u) {
            const uint16_t packed = uint16_t(((uint32_t(red) << 8) & 0xF800u) |
                                             ((uint32_t(green) << 3) & 0x07E0u) |
                                             (uint32_t(blue) >> 3));
            for (uint32_t i = 0; i < count; ++i) {
                *reinterpret_cast<volatile uint16_t *>(data) = packed;
                data += 2u;
            }
        } else if (format == 3u) {
            for (uint32_t i = 0; i < count; ++i) {
                effect_byte(data) = red;
                effect_byte(data + 1u) = green;
                effect_byte(data + 2u) = blue;
                data += 3u;
            }
        } else if (format == 4u) {
            for (uint32_t i = 0; i < count; ++i) {
                effect_byte(data) = red;
                effect_byte(data + 1u) = green;
                effect_byte(data + 2u) = blue;
                data += 4u;
            }
        }

        const uint32_t flush_size = ((count * uint32_t(format)) + 0x1Fu) & 0x0007FFE0u;
        func_80089D50(effect_word(material + 4u), flush_size);
    }
}

// FIRST DRAFT from 0x800B48DC (364 bytes). This formatted-text entry builds
// a local string from its format and variadic arguments, applies the data
// descriptor's horizontal/vertical alignment flags, measures the resulting
// text, then calls TJ_RenderString. The C va_list representation may not
// reproduce the original compiler's PPC GPR/FPR save-area layout; this body
// is intentionally unverified.
void func_800826D0(uint32_t buffer, uint32_t format, va_list arguments);
float func_800B4800(const uint8_t *font, const uint8_t *text, float height);
void func_800B48DC(uint32_t formatted_data, float x, float y,
                   const char *format, ...) {
    uint8_t text_buffer[0x100] = {};
    va_list arguments;
    va_start(arguments, format);
    func_800826D0(reinterpret_cast<uint32_t>(text_buffer),
                   reinterpret_cast<uint32_t>(format), arguments);
    va_end(arguments);

    const uint32_t font = effect_word(formatted_data);
    const float height = *reinterpret_cast<volatile float *>(formatted_data + 4u);
    const uint32_t color = effect_word(formatted_data + 8u);
    const uint16_t flags = *reinterpret_cast<volatile uint16_t *>(formatted_data + 0x0Cu);
    const float center_factor = *reinterpret_cast<volatile float *>(0x800F7DB0u);

    if ((flags & 2u) != 0u) {
        const uint16_t glyph_height = *reinterpret_cast<volatile uint16_t *>(font + 0x900u);
        const float glyph_height_float = static_cast<float>(glyph_height);
        const float ratio = height / glyph_height_float;
        const float scaled_glyph_height = glyph_height_float * ratio;
        y -= scaled_glyph_height * center_factor;
    }
    if ((flags & 1u) != 0u) {
        const float width = func_800B4800(reinterpret_cast<const uint8_t *>(font),
                                          text_buffer, height);
        x -= width * center_factor;
    }
    if ((flags & 4u) != 0u) {
        const float width = func_800B4800(reinterpret_cast<const uint8_t *>(font),
                                          text_buffer, height);
        x -= width;
    }

    reinterpret_cast<void (*)(uint32_t, uint32_t, float, float, float, uint32_t)>(
        0x800B4664u)(font, reinterpret_cast<uint32_t>(text_buffer), x, y, height, color);
}

// FIRST DRAFT from 0x800B4664 (412 bytes). Walks a NUL-terminated byte string,
// maps each byte through the font's 0x800-byte glyph table, draws available
// glyphs through func_800B42EC, and advances x using the glyph bounds, signed
// font bearing and font scale factor. A missing-glyph entry uses the font's
// fallback advance without drawing. Float conversion/rounding follows the
// apparent arithmetic but is not checked against the PPC execution.
void TJ_RenderString__FP20_PSR_FONT_DEFINITIONPUcfffP10_PSR_COLOUR(
    uint32_t font, uint32_t text, float x, float y, float target_height,
    uint32_t color) {
    const uint16_t nominal_height =
        *reinterpret_cast<volatile uint16_t *>(font + 0x900u);
    const float scale = target_height / static_cast<float>(nominal_height);
    const float glyph_scale = *reinterpret_cast<volatile float *>(font + 0x908u);

    uint32_t text_index = 0u;
    uint8_t character = effect_byte(text + text_index);
    while (character != 0u) {
        const uint8_t glyph_index = effect_byte(font + 0x800u + character);
        if (glyph_index == 0xFFu) {
            const uint16_t fallback_advance =
                *reinterpret_cast<volatile uint16_t *>(font + 0x902u);
            const float advance = static_cast<float>(fallback_advance) * scale;
            x += advance * glyph_scale;
        } else {
            const uint32_t glyph = font + uint32_t(glyph_index) * 0x10u;
            const uint16_t glyph_left =
                *reinterpret_cast<volatile uint16_t *>(glyph + 6u);
            const uint16_t glyph_top =
                *reinterpret_cast<volatile uint16_t *>(glyph + 8u);
            const uint16_t glyph_right =
                *reinterpret_cast<volatile uint16_t *>(glyph + 0x0Au);
            const uint16_t glyph_bottom =
                *reinterpret_cast<volatile uint16_t *>(glyph + 0x0Cu);

            const float width_delta = static_cast<float>(
                static_cast<int32_t>(glyph_right) - static_cast<int32_t>(glyph_left));
            const float height_delta = static_cast<float>(
                static_cast<int32_t>(glyph_bottom) - static_cast<int32_t>(glyph_top));
            const float right = x + (width_delta * scale) * glyph_scale;
            const float bottom = y + height_delta * scale;

            reinterpret_cast<void (*)(uint32_t, uint32_t, float, float, float, float)>(
                0x800B42ECu)(glyph, color, x, y, right, bottom);

            const int16_t bearing =
                *reinterpret_cast<volatile int16_t *>(font + 0x904u);
            const float bearing_advance =
                (static_cast<float>(bearing) * scale) * glyph_scale;
            x += bearing_advance + (width_delta * scale) * glyph_scale;
        }

        ++text_index;
        character = effect_byte(text + text_index);
    }
}

// FIRST DRAFT from 0x800B44EC (376 bytes). Builds a 0x18-byte interface
// descriptor, optionally derives power-of-two texture scales from a resource
// entry, doubles/clamps the optional color's four alpha bytes, then forwards
// the descriptor and original float arguments to func_800B40C4. Several input
// roles remain intentionally named by register until caller tracing confirms
// their source-level meaning.
struct PSRFlatInterfaceDraft {
    uint32_t texture_info;
    uint32_t selector;
    float offset_x;
    float offset_y;
    float scale_x;
    float scale_y;
};
void PSR_SFX_RenderInterfaceFlat(uint32_t texture_info, uint32_t selector,
                                 uint32_t optional_color, uint32_t ignored_r6,
                                 uint32_t forwarded_r7,
                                 float render_f1, float render_f2,
                                 float render_f3, float render_f4) {
    (void)ignored_r6;
    (void)forwarded_r7;
    PSRFlatInterfaceDraft descriptor;
    descriptor.offset_x = *reinterpret_cast<volatile float *>(0x800F7D64u);
    descriptor.offset_y = descriptor.offset_x;
    descriptor.scale_x = *reinterpret_cast<volatile float *>(0x800F7D68u);
    descriptor.scale_y = descriptor.scale_x;
    uint32_t texture_table = optional_color;

    if (texture_info == 0u) {
        descriptor.texture_info = 0u;
        descriptor.selector = 0u;
    } else {
        descriptor.texture_info = texture_info;
        descriptor.selector = selector;
        if (selector == 0xFFFFu) {
            const uint32_t count = effect_word(effect_word(texture_info + 0x10u) + 0x7FFFFCu);
            texture_table = effect_word(texture_info + 0x20u);
            const uint32_t entry = effect_word(texture_table + count * 12u);
            const uint32_t shift_x = effect_byte(entry + 0x24u) & 31u;
            const uint32_t shift_y = effect_byte(entry + 0x25u) & 31u;
            descriptor.scale_x = float(1u << shift_x);
            descriptor.scale_y = float(1u << shift_y);
        }
    }

    uint32_t color_words[4] = {};
    uint32_t helper_color = 0u;
    if (optional_color != 0u) {
        for (uint32_t i = 0; i < 4u; ++i) color_words[i] = effect_word(optional_color + i * 4u);
        uint8_t *components = reinterpret_cast<uint8_t *>(color_words);
        for (uint32_t i = 0; i < 4u; ++i) {
            uint8_t &alpha = components[i * 4u + 3u];
            alpha = alpha <= 0x7Eu ? uint8_t(alpha * 2u) : 0xFFu;
        }
        helper_color = reinterpret_cast<uint32_t>(color_words);
    }

    using RenderFlatCall = void (*)(uint32_t, uint32_t, float, float, float, float);
    reinterpret_cast<RenderFlatCall>(0x800B40C4u)(
        reinterpret_cast<uint32_t>(&descriptor), helper_color,
        render_f1, render_f2, render_f3, render_f4);
}

// FIRST DRAFT from 0x800B5FF4 (388 bytes). This fixed-function GX setup uses
// two TEV stages, two color registers, two swap tables, and the exact stage
// input/order/operation values visible in the assembly. The GX functions are
// recovered elsewhere; this call sequence has not been differentially run.
void GXSetNumTevStages(uint32_t count);
void GXSetTevSwapModeTable(uint32_t index, uint32_t red, uint32_t green, uint32_t blue, uint32_t alpha);
void GXSetTevSwapMode(uint32_t stage, uint32_t raster, uint32_t texture);
void GXSetTevColor(uint32_t index, const uint8_t *color);
void GXSetTevColorIn(uint32_t stage, uint32_t a, uint32_t b, uint32_t c, uint32_t d);
void GXSetTevAlphaIn(uint32_t stage, uint32_t a, uint32_t b, uint32_t c, uint32_t d);
void GXSetTevColorOp(uint32_t stage, uint32_t operation, uint32_t bias, uint32_t scale, uint32_t clamp, uint32_t output);
void GXSetTevAlphaOp(uint32_t stage, uint32_t operation, uint32_t bias, uint32_t scale, uint32_t clamp, uint32_t output);
void GXSetTevOrder(uint32_t stage, int32_t coordinate, uint32_t texture_map, uint32_t channel);
void func_800B5FF4(void) {
    uint32_t color = 0xFFFF0000u;
    GXSetNumTevStages(2u);
    GXSetTevSwapModeTable(1u, 0u, 3u, 3u, 3u);
    GXSetTevSwapModeTable(2u, 2u, 2u, 2u, 2u);
    GXSetTevSwapMode(0u, 0u, 1u);
    GXSetTevSwapMode(1u, 0u, 2u);
    GXSetTevColor(1u, reinterpret_cast<const uint8_t *>(&color));
    color = 0x0000FFFFu;
    GXSetTevColor(2u, reinterpret_cast<const uint8_t *>(&color));
    GXSetTevColorIn(0u, 0x0Fu, 8u, 2u, 0x0Fu);
    GXSetTevColorOp(0u, 0u, 0u, 0u, 0u, 0u);
    GXSetTevOrder(0u, 0, 0u, 0xFFu);
    GXSetTevColorIn(1u, 0x0Fu, 8u, 4u, 0u);
    GXSetTevAlphaIn(1u, 7u, 6u, 4u, 7u);
    GXSetTevColorOp(1u, 0u, 0u, 0u, 1u, 0u);
    GXSetTevAlphaOp(1u, 0u, 0u, 0u, 1u, 0u);
    GXSetTevOrder(1u, 0, 1u, 0xFFu);
}

// Original 0x800BAAA4: forwards to func_800BA8A4 with a zero in the third argument and the remaining arguments shifted by one.
// FIRST DRAFT from 0x800BAAA4. Eight incoming arguments are shifted around
// an inserted zero; the eighth value is the outgoing stack argument.
int32_t func_800BA8A4(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4, uint32_t argument5,
    uint32_t argument6, uint32_t argument7, uint32_t argument8, uint16_t argument9);
int32_t func_800BAAA4(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4, uint32_t argument5,
    uint32_t argument6, uint32_t argument7, uint32_t argument8) {
    return func_800BA8A4(argument1, argument2, 0u, argument3, argument4, argument5, argument6, argument7, argument8);
}

// FIRST DRAFT from 0x800BA6BC (0x1E8 bytes). The allocator searches the
// channel table for a contiguous run, updates the next-search cursor, and
// writes a remaining-run hint after a successful reservation. Its state
// invariants and unusual capacity/error path are inferred from the assembly
// and have not been behaviorally checked.
int32_t func_800BA6BC(uint32_t requested) {
    const uint32_t g = 0x801F7D64u;
    const uint32_t cursor = effect_word(g + 0x24);
    const uint32_t live_objects = effect_word(g + 0x20);
    const uint32_t object_limit = effect_word(0x801888A8u);
    const uint32_t channel_limit = effect_word(0x801888ACu);

    if (cursor == 0xFFFFFFFFu || live_objects >= object_limit) {
        if (live_objects < object_limit) {
            reinterpret_cast<void(*)(uint32_t)>(0x800B9E08u)(9u);
        }
        return -1;
    }

    const uint32_t table = effect_word(g + 0x14);
    uint32_t start = cursor;
    bool exhausted = false;
    while (!exhausted) {
        const uint32_t gap = *reinterpret_cast<volatile uint16_t*>(table + start * 4u + 2u);
        if (gap >= requested) break;

        start += gap;
        if (start >= channel_limit) {
            exhausted = true;
            break;
        }
        if (*reinterpret_cast<volatile uint16_t*>(table + start * 4u) & 1u) {
            do {
                ++start;
                if (start >= channel_limit) {
                    exhausted = true;
                    break;
                }
            } while (*reinterpret_cast<volatile uint16_t*>(table + start * 4u) & 1u);
        }
    }
    if (exhausted || start >= channel_limit) return -1;

    if (start == cursor) {
        const uint32_t gap = *reinterpret_cast<volatile uint16_t*>(table + start * 4u + 2u);
        if (requested < gap) {
            effect_word(g + 0x24) = start + requested;
        } else {
            uint32_t next = start + requested;
            if (next >= channel_limit) {
                effect_word(g + 0x24) = 0xFFFFFFFFu;
            } else {
                while ((*reinterpret_cast<volatile uint16_t*>(table + next * 4u) & 1u) != 0u) {
                    ++next;
                    if (next >= channel_limit) break;
                }
                effect_word(g + 0x24) = next < channel_limit ? next : 0xFFFFFFFFu;
            }
        }
    }

    const uint32_t available = *reinterpret_cast<volatile uint16_t*>(table + start * 4u + 2u);
    if (requested < available) {
        *reinterpret_cast<volatile uint16_t*>(table + (start + requested) * 4u + 2u) = uint16_t(available - requested);
    }
    return int32_t(start);
}

// FIRST DRAFT from 0x800BA8A4 (0x200 bytes). The r7 count is capped at 36,
// then func_800BA6BC reserves that many channel flags. A 0x20-byte shared
// record stores the id, optional geometry pointer, frame-data pointer, and
// channel span. Per-frame records are 0x1C bytes. Texture query helpers are
// existing verified functions; allocator behavior and this composition are
// unverified. Argument 3 (r5) is not read by the body.
int32_t func_800BA8A4(uint32_t effect_id, uint32_t geometry,
                      uint32_t ignored_r5, uint32_t texture_owner,
                      uint32_t frame_count, uint32_t frame_data,
                      uint32_t optional_payload, uint32_t x_coordinate,
                      uint16_t y_coordinate) {
    (void)ignored_r5;
    uint32_t frames = frame_count;
    if (frames > 0x24u) frames = 0x24u;
    if (!frames) return 0;
    const uint32_t channel_start = reinterpret_cast<uint32_t(*)(uint32_t)>(0x800BA6BCu)(frames);
    if (channel_start == 0xFFFFFFFFu) return 0;

    const uint32_t g = 0x801F7D64u;
    const uint32_t object_index = effect_word(g + 0x20);
    const uint32_t object = effect_word(g + 0x1C) + object_index * 0x20u;
    effect_byte(object + 0x1E) = uint8_t(frames);
    effect_byte(object + 0x1F) = uint8_t(frames);
    if (texture_owner) effect_word(object + 4) = geometry;
    effect_word(object + 8) = texture_owner;
    *reinterpret_cast<volatile uint16_t*>(object + 0x1C) = uint16_t(channel_start);
    *reinterpret_cast<volatile uint16_t*>(object + 2) = 0;
    *reinterpret_cast<volatile uint16_t*>(effect_word(g + 0x1C) + object_index * 0x20u) = uint16_t(effect_id);

    const float step = *reinterpret_cast<volatile float*>(0x800F8528u);
    const uint32_t width = reinterpret_cast<uint32_t(*)(uint32_t,uint32_t)>(0x800B42A4u)(geometry, texture_owner);
    volatile float* u_scale = reinterpret_cast<volatile float*>(object + 0x0C);
    *u_scale = step / float(width);
    const uint32_t height = reinterpret_cast<uint32_t(*)(uint32_t,uint32_t)>(0x800B425Cu)(geometry, texture_owner);
    volatile float* v_scale = reinterpret_cast<volatile float*>(object + 0x10);
    *v_scale = step / float(height);
    volatile float* x = reinterpret_cast<volatile float*>(object + 0x14);
    *x = float(x_coordinate) * *u_scale;
    volatile float* y = reinterpret_cast<volatile float*>(object + 0x18);
    *y = float(y_coordinate) * *v_scale;

    effect_copy(effect_word(g + 0x18) + channel_start * 0x1Cu,
                frame_data, frames * 0x1Cu);
    if (optional_payload && effect_word(g)) {
        const uint32_t payload_size = *reinterpret_cast<volatile uint16_t*>(g + 4);
        effect_copy(effect_word(g) + channel_start * payload_size,
                    optional_payload, payload_size);
    }
    const uint32_t flag_table = effect_word(g + 0x14);
    for (uint32_t i = 0; i < frames; ++i) {
        *reinterpret_cast<volatile uint16_t*>(flag_table + (channel_start + i) * 4u) = 3;
    }
    effect_word(g + 0x20) = object_index + 1;
    return int32_t(frames);
}

// FIRST DRAFT from 0x800BAAF8 (0x360 bytes). Global +0x28 is the live
// effect count; +0x30/+0x38 describe reusable geometry cells. The incoming
// r8 boolean selects that pool. A pool cell is matched by its first two
// words and requires a nonzero free count at +0x14. This is a readable
// reconstruction of the straight-line stores/copies; it has not been run.
int32_t func_800BAAF8(uint32_t effect_id, uint32_t geometry_index, uint32_t pool_key,
                      uint32_t transform, uint32_t optional_copy, uint32_t use_pool,
                      uint32_t metadata, uint32_t unused_r10) {
    (void)unused_r10; // No read of incoming r10 appears in this routine's body.
    const uint32_t g = 0x801F7D64u;
    if (effect_id == 0xFFFFFFFFu) return 0;
    const uint32_t slot = effect_word(g + 0x28);
    if (slot >= effect_word(0x801888B0u)) return 0;
    effect_word(g + 0x28) = slot + 1;

    uint32_t pool = 0, pool_index = 0;
    if (use_pool) {
        const uint32_t pool_count = effect_word(g + 0x30);
        const uint32_t pools = effect_word(g + 0x38);
        for (uint32_t i = 0; i < pool_count; ++i) {
            const uint32_t candidate = pools + i * 0x20u;
            if (effect_word(candidate + 4) == geometry_index && effect_word(candidate) == pool_key) {
                pool = candidate;
                pool_index = i;
                break;
            }
        }
        if (!pool || !effect_word(pool + 0x14)) {
            effect_word(g + 0x28) = effect_word(g + 0x28) - 1;
            return 0;
        }
    }

    const uint32_t record = effect_word(g + 0x10) + slot * 0xE8u;
    const uint32_t record_offset = slot * 0xE8u;
    effect_word(record + 0xDC) = use_pool ? pool_index : 0xFFFFFFFFu;
    effect_word(record + 0xE4) = pool_key;
    effect_word(record + 0xE0) = metadata;

    const uint32_t descriptor = effect_word(pool_key + 0x14) + geometry_index * 0x34u;
    const float scale = *reinterpret_cast<volatile float*>(descriptor + 0x2C);
    for (uint32_t i = 0; i < 16; ++i) {
        effect_word(record + 0x9C + i * 4) = effect_word(transform + i * 4);
    }
    for (uint32_t i = 0; i < 12; ++i) {
        volatile float* value = reinterpret_cast<volatile float*>(record + 0x9C + i * 4);
        *value = *value * scale;
    }
    effect_word(record + 8) = 0;
    effect_word(record + 0xC) = 0;

    if (use_pool) {
        const uint32_t flags = effect_word(pool + 0x18);
        uint32_t cell = 0;
        while (effect_byte(flags + cell)) ++cell;
        effect_byte(flags + cell) = 1;
        const uint32_t stride = effect_word(pool + 0xC);
        const uint32_t data_offset = effect_word(pool + 0x10);
        const uint32_t storage = effect_word(pool + 0x1C) + cell * stride;
        effect_word(record) = storage;
        const uint32_t source = effect_word(effect_word(descriptor + 0x20));
        effect_copy(storage + data_offset, source, stride - data_offset);
        effect_word(pool + 0x14) = effect_word(pool + 0x14) - 1;
    } else {
        effect_word(record) = descriptor;
    }
    if (effect_word(g + 8) && optional_copy) {
        const uint32_t item_size = *reinterpret_cast<volatile uint16_t*>(g + 0xC);
        effect_copy(effect_word(g + 8) + slot * item_size, optional_copy, item_size);
    }
    return 1;
}

// Original 0x800CB8E4: disables interrupts, clears the flag at 0x80259E30, cancels the DSP task at 0x80231CA0, sleeps on the queue
// at 0x80259E40, stops AI DMA, and restores the interrupt level.
void func_800CB8E4(void) {
    const uint32_t level = OSDisableInterrupts();
    *reinterpret_cast<volatile uint32_t *>(0x80259E30u) = 0u;
    DSPCancelTask(reinterpret_cast<void *>(0x80231CA0u));
    OSSleepThread(reinterpret_cast<void *>(0x80259E40u));
    AIStopDMA();
    OSRestoreInterrupts(level);
}

// Original 0x800CDA54: when the byte at argument2+0x13C is zero, calls func_800CD4C4 with the word that argument1 points to.
void func_800CD4C4(uint32_t argument1);

void func_800CDA54(uint32_t argument1, uint32_t argument2) {
    if (*reinterpret_cast<volatile uint8_t *>(argument2 + 0x13Cu) == 0u) {
        func_800CD4C4(*reinterpret_cast<volatile uint32_t *>(argument1));
    }
}

// Original 0x8008C36C: calls func_8008C0D4.
void func_8008C0D4(void);

void func_8008C36C(void) {
    func_8008C0D4();
}

// Original 0x800C8434: registers the value from func_80082B58 in a small descriptor and calls func_800C967C with the object's
// word at +8. It returns 10 when func_800C967C returns zero and -1 otherwise.
uint32_t func_80082B58(uint32_t argument1);
int32_t func_800C967C(uint32_t argument1, uint32_t argument2);

int32_t func_800C8434(uint32_t argument1, uint32_t argument2) {
    const uint32_t index = func_80082B58(argument2);
    uint32_t descriptor[8] = {0u, 0u, 0u, 0u, 0u, 0u, 0u, 0u};
    descriptor[0] = argument2;
    descriptor[1] = 2u;
    descriptor[2] = index + 1u;
    descriptor[3] = 1u;
    const int32_t result = func_800C967C(*reinterpret_cast<volatile uint32_t *>(argument1 + 8u),
        reinterpret_cast<uint32_t>(descriptor));
    return result == 0 ? 10 : -1;
}

// Original 0x800BEE84: when argument1 is -1, applies the value to every child entry of the table at 0x80254B78 (count at
// 0x80259F3C) by recursing on each child's index at +0xC. Otherwise stores the value at +0xD8 of the entry returned by
// func_800BF4F8 and calls func_800BEAA8 when that entry is nonzero.
uint32_t func_800BF4F8(uint32_t argument1);
void func_800BEAA8(void);

void func_800BEE84(uint32_t argument1, float argument2) {
    const uint32_t entry = func_800BF4F8(argument1);
    if (argument1 == 0xFFFFFFFFu) {
        const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x80259F3Cu);
        for (uint32_t index = 0u; index < count; ++index) {
            const uint32_t child = *reinterpret_cast<volatile uint32_t *>(0x80254B78u + index * 4u);
            func_800BEE84(*reinterpret_cast<volatile uint32_t *>(child + 0xCu), argument2);
        }
        return;
    }
    if (entry != 0u) {
        *reinterpret_cast<volatile float *>(entry + 0xD8u) = argument2;
        func_800BEAA8();
    }
}

// Original 0x800BE310: looks up the entry for argument1 with func_800BF4F8. When argument1 is -1, recurses into each child whose
// func_800BE468 test passes. Otherwise stores argument2 at +0x88 and +0x84 and sets +0x90 to 1 on the found entry.
uint32_t func_800BE468(uint32_t argument1);

void func_800BE310(uint32_t argument1, uint32_t argument2) {
    const uint32_t entry = func_800BF4F8(argument1);
    if (entry == 0u) {
        return;
    }
    if (argument1 == 0xFFFFFFFFu) {
        const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x80259F3Cu);
        for (uint32_t index = 0u; index < count; ++index) {
            const uint32_t child = *reinterpret_cast<volatile uint32_t *>(0x80254B78u + index * 4u);
            const uint32_t child_index = *reinterpret_cast<volatile uint32_t *>(child + 0xCu);
            if (func_800BE468(child_index) != 0u) {
                func_800BE310(child_index, argument2);
            }
        }
        return;
    }
    *reinterpret_cast<volatile uint32_t *>(entry + 0x88u) = argument2;
    *reinterpret_cast<volatile uint32_t *>(entry + 0x90u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(entry + 0x84u) = argument2;
}

// Original 0x800804A0: spins until func_8007F67C returns nonzero, initializes the record at 0x801ED3A0 through func_8007F704
// and func_8007F8C0, clears 0x80183CF0, calls the callback at 0x80183CF4 with 0x801ED398 when it is set, clears that callback, and
// writes 0x1000 to 0xCC003000.
uint32_t func_8007F67C(void);
void func_8007F704(uint32_t argument1, uint32_t argument2);
void func_8007F8C0(uint32_t argument1, uint32_t argument2);

void func_800804A0(void) {
    uint32_t value;
    do {
        value = func_8007F67C();
    } while (value == 0u);
    func_8007F704(0x801ED3A0u, value);
    const uint32_t saved = *reinterpret_cast<volatile uint32_t *>(0x801ED3A0u + 8u);
    *reinterpret_cast<volatile uint16_t *>(0x801ED3A0u + 2u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0x801ED398u) = saved;
    func_8007F8C0(0x801ED3A0u, 8u);
    *reinterpret_cast<volatile uint32_t *>(0x80183CF0u) = 0u;
    const uint32_t callback = *reinterpret_cast<volatile uint32_t *>(0x80183CF4u);
    if (callback != 0u) {
        reinterpret_cast<void (*)(uint32_t)>(callback)(*reinterpret_cast<volatile uint32_t *>(0x801ED398u));
        *reinterpret_cast<volatile uint32_t *>(0x80183CF4u) = 0u;
    }
    *reinterpret_cast<volatile uint32_t *>(0xCC003000u) = 0x1000u;
}

// Original 0x800C1480: clamps argument1 to the range [0x800F92C4, 0x800F92C0], calls func_800C0E60 with it, and passes the result to
// func_800C5A8C with the two callback records at 0x80204970+0xB4 and +0xB8 when they are set. The clamp is only applied when the flag
// at 0x80259730 is set, after func_800C03A8 has run on the string at 0x800F92A0.
int32_t func_800C03A8(uint32_t argument1);
int32_t func_800C0E60(float argument1);
void func_800C5A8C(uint32_t argument1, uint32_t argument2);

void func_800C1480(float argument1) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u) {
        return;
    }
    func_800C03A8(0x800F92A0u);
    float value = argument1;
    const float upper = *reinterpret_cast<volatile float *>(0x800F92C0u);
    if (value > upper) {
        value = upper;
    } else {
        const float lower = *reinterpret_cast<volatile float *>(0x800F92C4u);
        if (!(value >= lower)) {
            value = lower;
        }
    }
    const uint32_t result = static_cast<uint32_t>(func_800C0E60(value));
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(0x80204970u + 0xB4u);
    if (first != 0u) {
        func_800C5A8C(first, result);
    }
    const uint32_t second = *reinterpret_cast<volatile uint32_t *>(0x80204970u + 0xB8u);
    if (second != 0u) {
        func_800C5A8C(second, result);
    }
}

// Original 0x800BE3B8: walks the same table as func_800BE310 but clears entry state. A non-(-1) index updates +0x84 and +0x88 when
// the entry at +0x80 is set, and always clears +0x90 unless the entry at +0x84 is -1 with +0x80 zero.
void func_800BE3B8(uint32_t argument1, uint32_t argument2) {
    const uint32_t entry = func_800BF4F8(argument1);
    if (entry == 0u) {
        return;
    }
    if (argument1 == 0xFFFFFFFFu) {
        const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x80259F3Cu);
        for (uint32_t index = 0u; index < count; ++index) {
            const uint32_t child = *reinterpret_cast<volatile uint32_t *>(0x80254B78u + index * 4u);
            func_800BE3B8(*reinterpret_cast<volatile uint32_t *>(child + 0xCu), argument2);
        }
        return;
    }
    if (*reinterpret_cast<volatile uint32_t *>(entry + 0x80u) != 0u) {
        *reinterpret_cast<volatile uint32_t *>(entry + 0x84u) = argument2;
        *reinterpret_cast<volatile uint32_t *>(entry + 0x88u) = 0u;
    } else if (*reinterpret_cast<volatile uint32_t *>(entry + 0x84u) == 0xFFFFFFFFu) {
        return;
    }
    *reinterpret_cast<volatile uint32_t *>(entry + 0x90u) = 0u;
}

// Original 0x800AEB34: builds a frame from the record at argument1+0xC4 (floats at +0x18 and +0x10, halfwords at +0x1C and +0x1E),
// calls CHR_ReturnFrameConstructor and CHR_CalculateCharacterJoints on the character at argument1+0x134, calls func_800B0A28 when
// the byte at +0x24 is not 0xFF, and stores the character's +0x3C pointer at argument1+0x138.
uint32_t CHR_ReturnFrameConstructor(uint32_t output, uint32_t character, uint32_t index, uint32_t source);
void CHR_CalculateCharacterJoints(uint32_t output, uint32_t character, uint32_t frame, uint32_t index);
void func_800B0A28(uint32_t argument1, uint32_t argument2);

void func_800AEB34(uint32_t argument1) {
    const uint32_t record = argument1 + 0xC4u;
    const uint32_t character = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x134u);
    uint32_t frame[4];
    struct {
        float first;
        uint16_t second;
        uint16_t third;
        float fourth;
    } source;
    source.first = *reinterpret_cast<volatile float *>(0x800F7954u);
    source.second = *reinterpret_cast<volatile uint16_t *>(record + 0x1Cu);
    source.third = *reinterpret_cast<volatile uint16_t *>(record + 0x1Eu);
    source.fourth = *reinterpret_cast<volatile float *>(record + 0x18u);
    CHR_ReturnFrameConstructor(reinterpret_cast<uint32_t>(frame), character,
        *reinterpret_cast<volatile uint16_t *>(record + 0x20u), reinterpret_cast<uint32_t>(&source));
    CHR_CalculateCharacterJoints(character + 0x3Cu, character, reinterpret_cast<uint32_t>(frame),
        *reinterpret_cast<volatile uint16_t *>(record + 0x22u));
    if (*reinterpret_cast<volatile uint8_t *>(record + 0x24u) != 0xFFu) {
        func_800B0A28(character + 0x3Cu, character);
    }
    *reinterpret_cast<volatile uint32_t *>(argument1 + 0x138u) = character + 0x3Cu;
}

// Original 0x800AC4E8: debug EXI transfer. Masks the EXI status word at 0xCC006828 with 0x405, sets 0xC0, sends a 0x40000000 command
// with DBGEXIImm, waits on the channel-busy bit at 0xCC006834, reads back with DBGEXIImm, and restores the mask. Approximate: the
// channel-busy waits and the exact command layout were not mapped in detail.
uint32_t DBGEXIImm(void *buffer, uint32_t size, uint32_t write);

uint32_t func_800AC4E8(uint32_t argument1) {
    volatile uint32_t *exi = reinterpret_cast<volatile uint32_t *>(0xCC006800u);
    exi[0x28 / 4] = (exi[0x28 / 4] & 0x405u) | 0xC0u;
    uint32_t command = 0x40000000u;
    const uint32_t first = DBGEXIImm(&command, 1u, 1u) == 0u ? 1u : 0u;
    while ((exi[0x34 / 4] & 1u) != 0u) {
    }
    const uint32_t second = DBGEXIImm(reinterpret_cast<void *>(argument1), 4u, 0u) == 0u ? 1u : 0u;
    while ((exi[0x34 / 4] & 1u) != 0u) {
    }
    const uint32_t restored = exi[0 / 4] & 0x405u;
    exi[0 / 4] = restored;
    return first | second;
}

// Original 0x800AC74C: same debug EXI transfer as func_800AC4E8 with the 0x60000000 command word.
uint32_t func_800AC74C(uint32_t argument1) {
    volatile uint32_t *exi = reinterpret_cast<volatile uint32_t *>(0xCC006800u);
    exi[0x28 / 4] = (exi[0x28 / 4] & 0x405u) | 0xC0u;
    uint32_t command = 0x60000000u;
    const uint32_t first = DBGEXIImm(&command, 1u, 1u) == 0u ? 1u : 0u;
    while ((exi[0x34 / 4] & 1u) != 0u) {
    }
    const uint32_t second = DBGEXIImm(reinterpret_cast<void *>(argument1), 4u, 0u) == 0u ? 1u : 0u;
    while ((exi[0x34 / 4] & 1u) != 0u) {
    }
    const uint32_t restored = exi[0 / 4] & 0x405u;
    exi[0 / 4] = restored;
    return first | second;
}

// Original 0x800BE548: test used by func_800BE498 (returns nonzero when the child entry should be removed). Declared only.
uint32_t func_800BE548(uint32_t argument1, uint32_t argument2);

// Original 0x800BE498: removes each child entry for which func_800BE548 returns nonzero. Removal clears the entry's index slot and
// its link, decrements the byte at +0x99 on the owner, decrements the count at 0x80259F3C, and moves the last table entry into the
// removed slot.
void func_800BE498(uint32_t argument1) {
    uint32_t removed = 0u;
    uint32_t index = 0u;
    while (index < *reinterpret_cast<volatile uint32_t *>(0x80259F3Cu)) {
        const uint32_t child = *reinterpret_cast<volatile uint32_t *>(0x80254B78u + index * 4u);
        if (func_800BE548(child, argument1) != 0u) {
            *reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(child + 0xCu)) = 0u;
            *reinterpret_cast<volatile uint32_t *>(child) = 0u;
            const uint32_t owner = *reinterpret_cast<volatile uint32_t *>(child + 8u);
            *reinterpret_cast<volatile uint8_t *>(owner + 0x99u) = static_cast<uint8_t>(
                *reinterpret_cast<volatile uint8_t *>(owner + 0x99u) - 1u);
            const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x80259F3Cu) - 1u;
            *reinterpret_cast<volatile uint32_t *>(0x80259F3Cu) = count;
            *reinterpret_cast<volatile uint32_t *>(0x80254B78u + index * 4u) =
                *reinterpret_cast<volatile uint32_t *>(0x80254B78u + count * 4u);
            ++removed;
            continue;
        }
        ++index;
    }
    (void)removed;
}

// Original 0x800AE6F4: searches the record at argument2 for a matching slot in the array at argument1 (count at +0) and, for each
// match, calls func_800B1B00 with the matched entry and then calls func_800B1EC4 on a scratch copy until it returns zero. The
// element size is 0x9C. Approximate: the match predicate was read from the assembly but its exact field tests were not checked.
uint32_t func_800B1B00(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4);
uint32_t func_800B1EC4(uint32_t argument1);
void *memcpy(void *destination, const void *source, uint32_t size);

void func_800AE6F4(uint32_t argument1, uint32_t argument2, uint32_t argument3) {
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(argument2);
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(argument1);
    if (count < first) {
        return;
    }
    const uint32_t offset = *reinterpret_cast<volatile uint32_t *>(argument2 + 4u);
    if (argument3 < offset) {
        return;
    }
    const uint32_t limit = *reinterpret_cast<volatile uint32_t *>(argument2 + 0xCu);
    const uint32_t relative = argument3 - offset;
    if (relative >= limit) {
        return;
    }
    const uint32_t table = *reinterpret_cast<volatile uint32_t *>(argument1 + 8u);
    const uint32_t entry = count * 0x9Cu + table;
    const uint32_t scale = *reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(entry + 0x28u));
    (void)scale;
    func_800B1B00(argument1, argument2, argument3, entry);
    uint8_t scratch[8];
    uint32_t cursor = *reinterpret_cast<volatile uint32_t *>(argument2 + 0x1Cu) + relative * 6u;
    while (func_800B1EC4(reinterpret_cast<uint32_t>(scratch)) != 0u) {
        memcpy(reinterpret_cast<void *>(cursor), scratch, 6u);
        cursor += 6u;
    }
}

// Original 0x800BF728: runs func_800BF2B8, then dispatches through the callback at +0x310 (or +0x30C when +0x300 is zero) with the
// value at +0x324. On a nonzero result it calls func_800BF7DC. Otherwise it formats an error string and calls func_800BF4C4 and
// func_800BF340.
void func_800BF2B8(void);
void func_800BF4C4(uint32_t argument1);
void func_800BF340(void);
void func_800BF7DC(uint32_t argument1);
int sprintf(char *buffer, const char *format, ...);

void func_800BF728(void) {
    func_800BF2B8();
    const uint32_t object = 0x80254840u;
    const uint32_t value = *reinterpret_cast<volatile uint32_t *>(object + 0x324u);
    uint32_t result;
    if (*reinterpret_cast<volatile uint32_t *>(object + 0x300u) != 0u) {
        result = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t)>(
            *reinterpret_cast<volatile uint32_t *>(object + 0x310u))(object, value, 0x800BF7DCu);
        if (result != 0u) {
            return;
        }
    } else {
        result = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
            *reinterpret_cast<volatile uint32_t *>(object + 0x30Cu))(object, value);
        if (result != 0u) {
            func_800BF7DC(1u);
            return;
        }
    }
    char message[256];
    sprintf(message, reinterpret_cast<const char *>(0x800F8C2Cu), object);
    func_800BF4C4(reinterpret_cast<uint32_t>(message));
    func_800BF340();
}

// Original 0x800B83E8: runs func_800B8304, sets the TEV and cull state records at 0x801F7A70 and 0x801F7A68 from the bytes at 0x8018875C
// and the constants at 0x800F8054 and 0x800F8058, then calls GXSetTevOp, GXSetDrawSyncCallback (stored at 0x801F7A6C) and
// GXSetCullMode with the word at 0x80188804.
void func_800B8304(void);
void GXSetTevOp(uint32_t argument1, uint32_t argument2);
uint32_t GXSetDrawSyncCallback(uint32_t argument1);
void GXSetCullMode(uint32_t argument1);
void func_800B9AA4(void);

void func_800B83E8(void) {
    func_800B8304();
    const uint32_t table = 0x801816D4u;
    const uint8_t mode = *reinterpret_cast<volatile uint8_t *>(0x8018875Cu);
    const float zero = *reinterpret_cast<volatile float *>(0x800F8054u);
    const float one = *reinterpret_cast<volatile float *>(0x800F8058u);
    const uint8_t secondary = *reinterpret_cast<volatile uint8_t *>(table + 1u);
    const uint8_t tertiary = *reinterpret_cast<volatile uint8_t *>(table + 2u);
    *reinterpret_cast<volatile float *>(0x801F7A70u) = zero;
    *reinterpret_cast<volatile float *>(0x801F7A70u + 4u) = zero;
    *reinterpret_cast<volatile float *>(0x801F7A70u + 8u) = one;
    *reinterpret_cast<volatile float *>(0x801F7A70u + 0xCu) = one;
    *reinterpret_cast<volatile uint32_t *>(0x801F7A70u + 0x10u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(0x801F7A70u + 0x14u) = 1u;
    *reinterpret_cast<volatile uint8_t *>(0x801F7A70u + 0x18u) = mode;
    *reinterpret_cast<volatile uint8_t *>(0x801F7A70u + 0x19u) = secondary;
    *reinterpret_cast<volatile uint8_t *>(0x801F7A70u + 0x1Au) = tertiary;
    *reinterpret_cast<volatile uint32_t *>(0x801F7A68u) = 0u;
    GXSetTevOp(0u, 0u);
    *reinterpret_cast<volatile uint32_t *>(0x801F7A6Cu) = GXSetDrawSyncCallback(0x800B9AA4u);
    GXSetCullMode(*reinterpret_cast<volatile uint32_t *>(0x80188804u));
}

// Original 0x800B9D48: frame-level update. It invalidates the vertex cache, runs func_800B8248, func_800AEDA0, the optional
// func_800BB360 when 0x801F7A84 is set, func_800B55A4, func_800B1038, func_800BBF20, the func_800B8F04 mode selections 0, 4, 1 and 5,
// optional func_800BB464 on 0x801F7A8C, the optional callback at 0x8018883C, and finally func_800B821C, func_800B4D9C and func_800AEC20.
void GXInvalidateVtxCache(void);
void func_800B8248(void);
void func_800AEDA0(void);
void func_800BB360(void);
void func_800B55A4(void);
void func_800B1038(void);
void func_800BBF20(void);
void func_800B8F04(uint32_t argument1);
void func_800BA0BC(void);
void func_800BB464(uint32_t argument1);
void func_800B821C(void);
void func_800B4D9C(void);
void func_800AEC20(void);

void func_800B9D48(void) {
    GXInvalidateVtxCache();
    func_800B8248();
    func_800AEDA0();
    if (*reinterpret_cast<volatile uint32_t *>(0x801F7A70u + 0x14u) != 0u) {
        func_800BB360();
    }
    func_800B55A4();
    func_800B1038();
    func_800BBF20();
    func_800B8F04(0u);
    func_800BA0BC();
    func_800B8F04(4u);
    func_800B8F04(1u);
    if (*reinterpret_cast<volatile uint32_t *>(0x801F7A70u + 0x14u) != 0u) {
        func_800BB464(0x801F7A8Cu);
    }
    func_800B8F04(5u);
    const uint32_t callback = *reinterpret_cast<volatile uint32_t *>(0x8018883Cu);
    if (callback != 0u) {
        reinterpret_cast<void (*)(void)>(callback)();
    }
    func_800B821C();
    func_800B4D9C();
    func_800AEC20();
}

// Original 0x800BA478: allocates the table buffers for the record at 0x80188884 with PSR_Malloc (align 0x10): entries of 0x1C bytes
// (count at +0x28) at +0x18 of the 0x801F7D64 record, 4-byte words (count +0x28) at +0x14, 0xE8-byte blocks (count +0x2C) at +0x10,
// 32-byte blocks (count +0x24) at +0x1C with +0x20 cleared, and 32-byte blocks (count +0x34) at +0x38.
void *PSR_Malloc(uint32_t size, uint32_t alignment, uint32_t flags);

void func_800BA478(void) {
    const uint32_t record = 0x80188884u;
    const uint32_t target = 0x801F7D64u;
    *reinterpret_cast<volatile uint32_t *>(target + 0x18u) = reinterpret_cast<uint32_t>(PSR_Malloc(
        *reinterpret_cast<volatile uint32_t *>(record + 0x28u) * 0x1Cu, 0x10u, 0u));
    *reinterpret_cast<volatile uint32_t *>(target + 0x14u) = reinterpret_cast<uint32_t>(PSR_Malloc(
        *reinterpret_cast<volatile uint32_t *>(record + 0x28u) << 2, 0x10u, 0u));
    *reinterpret_cast<volatile uint32_t *>(target + 0x10u) = reinterpret_cast<uint32_t>(PSR_Malloc(
        *reinterpret_cast<volatile uint32_t *>(record + 0x2Cu) * 0xE8u, 0x10u, 0u));
    *reinterpret_cast<volatile uint32_t *>(target + 0x1Cu) = reinterpret_cast<uint32_t>(PSR_Malloc(
        *reinterpret_cast<volatile uint32_t *>(record + 0x24u) << 5, 0x10u, 0u));
    *reinterpret_cast<volatile uint32_t *>(target + 0x20u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(target + 0x38u) = reinterpret_cast<uint32_t>(PSR_Malloc(
        *reinterpret_cast<volatile uint32_t *>(record + 0x34u) << 5, 0x10u, 0u));
}

// FIRST DRAFT from 0x800BA52C (244 bytes). Allocates the top-level effect
// buffers only for nonzero counts, resets the live counters and clears the
// per-effect, channel, and render-record arrays. The channel-zero free-span
// seed comes from the halfword at 0x80188884+0x2A. Allocation failure and
// repeated initialization semantics are preserved as seen in the assembly,
// but the candidate has not been run against the DOL.
void *memset(void *destination, int value, uint32_t size);
void PSR_SFX_InitSpecialEffects(uint32_t effect_count, uint32_t pool_size) {
    const uint32_t g = 0x801F7D64u;
    const uint32_t config = 0x80188884u;

    if (effect_count != 0u) {
        const uint32_t bytes = effect_count * *reinterpret_cast<volatile uint32_t *>(config + 0x28u);
        *reinterpret_cast<volatile uint32_t *>(g) = reinterpret_cast<uint32_t>(PSR_Malloc(bytes, 4u, 0u));
    }
    if (pool_size != 0u) {
        const uint32_t bytes = pool_size * *reinterpret_cast<volatile uint32_t *>(0x801888B0u);
        *reinterpret_cast<volatile uint32_t *>(g + 8u) = reinterpret_cast<uint32_t>(PSR_Malloc(bytes, 4u, 0u));
    }

    const uint32_t channel_records = *reinterpret_cast<volatile uint32_t *>(config + 0x24u);
    const uint32_t animation_records = *reinterpret_cast<volatile uint32_t *>(config + 0x28u);
    const uint32_t render_records = *reinterpret_cast<volatile uint32_t *>(config + 0x2Cu);
    const uint32_t channel_flags = *reinterpret_cast<volatile uint32_t *>(g + 0x14u);
    const uint32_t render_buffer = *reinterpret_cast<volatile uint32_t *>(g + 0x10u);
    const uint32_t channel_buffer = *reinterpret_cast<volatile uint32_t *>(g + 0x1Cu);

    *reinterpret_cast<volatile uint16_t *>(g + 4u) = uint16_t(effect_count);
    *reinterpret_cast<volatile uint16_t *>(g + 0xCu) = uint16_t(pool_size);
    *reinterpret_cast<volatile uint32_t *>(g + 0x20u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(g + 0x28u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(g + 0x2Cu) = 0u;
    *reinterpret_cast<volatile uint32_t *>(g + 0x30u) = 0u;

    memset(reinterpret_cast<void *>(channel_buffer), 0, channel_records * 0x20u);
    memset(reinterpret_cast<void *>(channel_flags), 0, animation_records * 4u);
    memset(reinterpret_cast<void *>(render_buffer), 0, render_records * 0xE8u);
    *reinterpret_cast<volatile uint16_t *>(channel_flags + 2u) =
        *reinterpret_cast<volatile uint16_t *>(config + 0x2Au);
    *reinterpret_cast<volatile uint32_t *>(g + 0x24u) = 0u;
}

// FIRST DRAFT from 0x800BA20C (416 bytes). When the render-target gate is
// enabled, it copies the target into the special-effects texture, resets the
// small texture-state record, and restores the GX state used by the effect
// renderer. The GX and renderer callees are recovered elsewhere; their
// composition and the state-copy sequence have not been checked together.
uint8_t *func_800B65EC(void);
uint32_t func_800B82F8(void);
void func_800B5644(void);
void GXSetTexCopySrc(uint32_t left, uint32_t top, uint32_t width, uint32_t height);
void GXSetTexCopyDst(uint32_t width, uint32_t height, uint32_t format, uint32_t mipmap);
void GXCopyTex(uint32_t destination, uint32_t clear);
void GXPixModeSync(void);
void GXInvalidateTexAll(void);
void GXSetNumTexGens(uint32_t count);
void GXSetTevOp(uint32_t stage, uint32_t mode);
void GXSetZMode(uint32_t enable, uint32_t function, uint32_t update);
void func_800BA20C(void) {
    if (effect_word(0x8018896Cu) == 0u) return;

    uint8_t *target = func_800B65EC();
    const uint16_t source_width = *reinterpret_cast<volatile uint16_t *>(target + 4u);
    target = func_800B65EC();
    const uint16_t source_height = *reinterpret_cast<volatile uint16_t *>(target + 6u);
    GXSetTexCopySrc(0u, 0u, source_width, source_height);

    target = func_800B65EC();
    const uint16_t destination_width = *reinterpret_cast<volatile uint16_t *>(target + 4u);
    target = func_800B65EC();
    const uint16_t destination_height = *reinterpret_cast<volatile uint16_t *>(target + 6u);
    GXSetTexCopyDst(destination_width, destination_height, 6u, 0u);
    GXCopyTex(effect_word(0x801F7D60u), 0u);
    GXPixModeSync();
    GXInvalidateTexAll();

    effect_word(0x801F7CD0u) = effect_word(0x801F7D60u);
    effect_word(0x801F7CF8u) = 0u;
    for (uint32_t i = 0; i < 8u; ++i) {
        effect_word(0x801F7CD4u + i * 4u) = effect_word(0x801F7D40u + i * 4u);
    }
    effect_word(0x801F7CFCu) = 0x801F7CD0u;
    effect_word(0x801F7D04u) = 0xFFFFFFFFu;
    effect_word(0x801F7D38u) = 0u;
    effect_word(0x801F7D3Cu) = 0u;
    effect_word(0x801F7CF4u) = 0u;
    effect_word(0x801F7D00u) = 0u;
    memset(reinterpret_cast<void *>(0x801F7D08u), 0, 0x30u);
    effect_word(0x801F7D0Cu) = 1u;
    effect_word(0x80188974u) = 0x801F7D08u;
    effect_word(0x801F7D28u) = 0x801F7CFCu;
    effect_word(0x801F7D18u) = 0x801F7D38u;

    func_800B5644();
    GXSetNumTexGens(1u);
    GXSetTevOp(0u, func_800B82F8());
    GXSetZMode(1u, 3u, 1u);
}

// Original 0x800C03A8: when the flag at 0x80259748 is set, formats its variadic arguments with func_800826D0 into a local buffer
// and passes the buffer to func_8008254C. Approximate: the variadic register save area was not reproduced exactly.
void func_800826D0(uint32_t buffer, uint32_t format, va_list arguments);
void func_8008254C(uint32_t buffer);

void func_800C03A8(uint32_t argument1, ...) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259748u) == 0u) {
        return;
    }
    char buffer[0x400];
    va_list arguments;
    va_start(arguments, argument1);
    func_800826D0(reinterpret_cast<uint32_t>(buffer), argument1, arguments);
    va_end(arguments);
    func_8008254C(reinterpret_cast<uint32_t>(buffer));
}

// Original 0x800C0460: same logging wrapper as func_800C03A8 with a separate format path.
void func_800C0460(uint32_t argument1, ...) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259748u) == 0u) {
        return;
    }
    char buffer[0x400];
    va_list arguments;
    va_start(arguments, argument1);
    func_800826D0(reinterpret_cast<uint32_t>(buffer), argument1, arguments);
    va_end(arguments);
    func_8008254C(reinterpret_cast<uint32_t>(buffer));
}

// Original 0x8008F2E8: claims the 64-byte slot at 0x801EE120 + 0x40*argument1 for the DMA-style channel. It fails when the slot's control
// bits 0x3 or 0x4 are already set. Otherwise it stores argument4 at +4, sets bit 0, programs the channel at 0xCC006800 + 0x14*index
// with the masked argument2, argument3 and (argument5 << 2) | 3, and returns 1. The interrupt mask bit is toggled around the update.
void func_8008F620(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4);
void __OSUnmaskInterrupts(uint32_t argument1);

uint32_t func_8008F2E8(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4, uint32_t argument5) {
    const uint32_t level = OSDisableInterrupts();
    volatile uint32_t *slot = reinterpret_cast<volatile uint32_t *>(0x801EE120u + argument1 * 0x40u);
    if ((slot[3] & 0x3u) != 0u || (slot[3] & 0x4u) != 0u) {
        OSRestoreInterrupts(level);
        return 0u;
    }
    slot[1] = argument4;
    if (slot[1] != 0u) {
        func_8008F620(argument1, 0u, 1u, 0u);
        __OSUnmaskInterrupts(0x20000000u >> (argument1 * 3u));
    }
    slot[3] |= 1u;
    volatile uint32_t *channel = reinterpret_cast<volatile uint32_t *>(0xCC006800u + argument1 * 0x14u);
    channel[1] = argument2 & 0x03FFFFE0u;
    channel[2] = argument3;
    channel[3] = (argument5 << 2) | 3u;
    OSRestoreInterrupts(level);
    return 1u;
}

// Original 0x800AECB0: allocates the 0x28-byte record table at 0x80188640 (count at 0x80188884+0x38), fills each record's +0x24 with
// a pointer into a PSR_Malloc block of 0x40-byte rows, calls func_800AEBD4, allocates the 0x13C-byte block at 0x8018863C and calls
// func_800B2384.
void func_800AEBD4(void);
void func_800B2384(void);
void *memset(void *destination, int value, uint32_t size);

void func_800AECB0(void) {
    const uint32_t record = 0x80188884u;
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(record + 0x38u);
    const uint32_t table = reinterpret_cast<uint32_t>(PSR_Malloc(count * 0x28u, 0x10u, 0u));
    memset(reinterpret_cast<void *>(table), 0, count * 0x28u);
    *reinterpret_cast<volatile uint32_t *>(0x80188640u) = table;
    const uint32_t rows_count = *reinterpret_cast<volatile uint32_t *>(record + 0x3Cu);
    const uint32_t rows = reinterpret_cast<uint32_t>(PSR_Malloc(*reinterpret_cast<volatile uint32_t *>(record + 0x38u) * (rows_count << 6), 0x10u, 0u));
    for (uint32_t index = 0u; index < count; ++index) {
        *reinterpret_cast<volatile uint32_t *>(table + 0x24u + index * 0x28u) = rows + ((index * rows_count) << 6);
    }
    func_800AEBD4();
    *reinterpret_cast<volatile uint32_t *>(0x80188638u) = 0u;
    const uint32_t block = reinterpret_cast<uint32_t>(PSR_Malloc(*reinterpret_cast<volatile uint32_t *>(0x801888BCu) * 0x13Cu, 0x10u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x8018863Cu) = block;
    func_800B2384();
}

// Original 0x800BC3F4: reads the vectors at 0x801F932C and 0x801F9330, calls func_800B7058 and func_800BC22C with the table at
// 0x801F93A0, then classifies each of the first six rows against the threshold at 0x800F86C4 into the flag arrays at 0x801F9418,
// 0x801F9430 and 0x801F9400, and clears the counters at 0x80189C0C and 0x80189C10. Approximate row addressing.
void func_800B7058(uint32_t argument1, uint32_t argument2, uint32_t argument3);
void func_800BC22C(uint32_t argument1, uint32_t argument2, uint32_t argument3);

void func_800BC3F4(void) {
    uint8_t local[8];
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(0x801F932Cu);
    const uint32_t second = *reinterpret_cast<volatile uint32_t *>(0x801F9330u);
    func_800B7058(reinterpret_cast<uint32_t>(local), first, second);
    func_800BC22C(0x801F93A0u, reinterpret_cast<uint32_t>(local), 1u);
    const float threshold = *reinterpret_cast<volatile float *>(0x800F86C4u);
    const uint32_t table = 0x801F93A0u;
    for (uint32_t index = 0u; index <= 5u; ++index) {
        const float first_value = *reinterpret_cast<volatile float *>(table + 8u + index * 16u);
        const float second_value = *reinterpret_cast<volatile float *>(table + index * 16u);
        const float third_value = *reinterpret_cast<volatile float *>(table + 4u + index * 16u);
        *reinterpret_cast<volatile uint32_t *>(0x801F9430u + index * 4u) = (first_value > threshold || second_value > threshold) ? 1u : 0u;
        *reinterpret_cast<volatile uint32_t *>(0x801F9400u + index * 4u) = (second_value > threshold) ? 1u : 0u;
        *reinterpret_cast<volatile uint32_t *>(0x801F9418u + index * 4u) = (third_value > threshold) ? 1u : 0u;
    }
    *reinterpret_cast<volatile uint32_t *>(0x80189C0Cu) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0x80189C10u) = 0u;
}

// Original 0x8008EEF8: masks or unmasks the interrupt source for the channel at argument1 using the state at argument2 (the 0x801EE180
// record). Index 1 uses mask 0x41, index 0 or 2 uses mask 0x41 or 0x8 depending on the record flags, and index 3 or other values fetch
// the interrupt handler. Approximate: the exact flag tests are read from the assembly but not checked.
void __OSMaskInterrupts(uint32_t argument1);
uint32_t __OSGetInterruptHandler(uint32_t argument1);

void func_8008EEF8(uint32_t argument1, uint32_t argument2) {
    const uint32_t record = 0x801EE120u + 0x80u;
    const uint32_t flags = *reinterpret_cast<volatile uint32_t *>(argument2 + 0x0Cu);
    if (argument1 == 1u) {
        if (*reinterpret_cast<volatile uint32_t *>(argument2) != 0u || *reinterpret_cast<volatile uint32_t *>(record) != 0u) {
            if ((flags & 0x10u) != 0u) {
                __OSMaskInterrupts(0x41u);
            } else {
                __OSUnmaskInterrupts(0x41u);
            }
        } else {
            __OSMaskInterrupts(0x41u);
        }
        return;
    }
    if (argument1 < 1u) {
        if (*reinterpret_cast<volatile uint32_t *>(argument2) == 0u || (flags & 0x10u) != 0u) {
            __OSMaskInterrupts(0x8u);
        } else {
            __OSUnmaskInterrupts(0x8u);
        }
        return;
    }
    if (argument1 < 3u) {
        if (*reinterpret_cast<volatile uint32_t *>(argument2) != 0u) {
            __OSUnmaskInterrupts(0x8u);
        }
        return;
    }
    if (__OSGetInterruptHandler(0x19u) != 0u && (flags & 0x10u) == 0u) {
        __OSUnmaskInterrupts(0x40u);
    }
}

// Original 0x80090314: adds argument2 with value argument3 to the channel list at 0x801EE120 + 0x40*argument1. When the list is active
// (flag 0x10 set) it fails for a duplicate key and appends (key at +0x28 + 8*count, value at +0x2C + 8*count) when argument3 is nonzero.
// Otherwise it arms the channel (flag 0x10, +0x18 = key), calls func_8008EEF8 and returns 1. The interrupt level is restored on every path.
uint32_t func_80090314(uint32_t argument1, uint32_t argument2, uint32_t argument3) {
    volatile uint32_t *channel = reinterpret_cast<volatile uint32_t *>(0x801EE120u + argument1 * 0x40u);
    const uint32_t level = OSDisableInterrupts();
    if ((channel[3] & 0x10u) != 0u) {
        if (argument3 != 0u) {
            const uint32_t count = channel[0x24 / 4];
            for (uint32_t index = 0u; index < count; ++index) {
                if (channel[(0x28u + index * 8u) / 4u] == argument2) {
                    OSRestoreInterrupts(level);
                    return 0u;
                }
            }
            channel[(0x28u + count * 8u) / 4u] = argument2;
            channel[(0x2Cu + count * 8u) / 4u] = argument3;
            channel[0x24 / 4] = count + 1u;
        }
        OSRestoreInterrupts(level);
        return 0u;
    }
    channel[3] |= 0x10u;
    channel[0x18 / 4] = argument2;
    func_8008EEF8(argument1, reinterpret_cast<uint32_t>(channel));
    OSRestoreInterrupts(level);
    return 1u;
}

// Original 0x800BF97C: runs func_800BF8CC and sets the flag at 0x80258400 to 1.
void func_800BF8CC(void);

void func_800BF97C(void) {
    func_800BF8CC();
    *reinterpret_cast<volatile uint32_t *>(0x80258400u) = 1u;
}

// Original 0x800C9AE0: calls the indirect hook stored at 0x801843A0. The span continues with the destructor-style chain that
// follows it in the same assembly block (vtable reset to 0x80191B38 and optional func_800C6FC8 when bit 0 of the flags is set).
// Approximate: only the leading indirect call is reproduced here.
void func_800C9AE0(void) {
    reinterpret_cast<void (*)(void)>(*reinterpret_cast<volatile uint32_t *>(0x801843A0u))();
}

// Original 0x800BEF14: scales the entry at func_800BF4F8(argument1) by argument2: stores it at +0x11C and calls func_800C5634 on each
// child pointer at +0x2C + 4*i with argument2 * the float at +0x120 + 4*i. When argument1 is -1, recurses into every child table entry
// instead.
uint32_t func_800BF4F8(uint32_t argument1);
void func_800C5634(uint32_t argument1, float argument2);

void func_800BEF14(uint32_t argument1, float argument2) {
    const uint32_t entry = func_800BF4F8(argument1);
    if (argument1 == 0xFFFFFFFFu) {
        const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x80259F3Cu);
        for (uint32_t index = 0u; index < count; ++index) {
            const uint32_t child = *reinterpret_cast<volatile uint32_t *>(0x80254B78u + index * 4u);
            func_800BEF14(*reinterpret_cast<volatile uint32_t *>(child + 0xCu), argument2);
        }
        return;
    }
    if (entry == 0u) {
        return;
    }
    *reinterpret_cast<volatile float *>(entry + 0x11Cu) = argument2;
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(entry + 0x6Cu);
    for (uint32_t index = 0u; index < count; ++index) {
        const float scale = *reinterpret_cast<volatile float *>(entry + 0x120u + index * 4u);
        func_800C5634(*reinterpret_cast<volatile uint32_t *>(entry + 0x2Cu + index * 4u), argument2 * scale);
    }
}

// Original 0x80080A24: returns 0x00052100 when argument1 is at most 0x5705FFFF and 0 otherwise. The remainder of the span is the
// exception-context save path (SPR moves), which is not represented here.
uint32_t func_80080A24(uint32_t argument1) {
    return argument1 > 0x5705FFFFu ? 0x00052100u : 0u;
}

// Original 0x800C10D0: when the logging flag at 0x80259730 is set, logs through func_800C03A8. It rebases the two pointers at +0x10 and
// +0x14 of the object at argument1 against the object address and clears the word at +0xC. It copies argument2 into a local 256-byte
// buffer, runs func_800C2EE8 on it, and returns the object when 0x80204970 is nonzero or func_800C1894 accepts the buffer. Otherwise
// it logs through func_800C03A8 and returns 0.
int32_t func_800C2EE8(uint32_t argument1, uint32_t argument2, uint32_t argument3);
int32_t func_800C1894(uint32_t argument1);
char *strcpy(char *destination, const char *source);

uint32_t func_800C10D0(uint32_t argument1, uint32_t argument2) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u) {
        return 0u;
    }
    func_800C03A8(0x800F9174u);
    if (argument1 == 0u) {
        return 0u;
    }
    const uint32_t offset_a = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x10u);
    const uint32_t offset_b = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x14u);
    *reinterpret_cast<volatile uint32_t *>(argument1 + 0xCu) = 0u;
    *reinterpret_cast<volatile uint32_t *>(argument1 + 0x10u) = argument1 + offset_a;
    *reinterpret_cast<volatile uint32_t *>(argument1 + 0x14u) = argument1 + offset_b;
    char buffer[256];
    strcpy(buffer, reinterpret_cast<const char *>(argument2));
    func_800C2EE8(argument2, reinterpret_cast<uint32_t>(buffer), 0x100u);
    if (*reinterpret_cast<volatile uint32_t *>(0x80204970u) != 0u) {
        return argument1;
    }
    if (func_800C1894(reinterpret_cast<uint32_t>(buffer)) != 0) {
        return argument1;
    }
    func_800C03A8(0x800F9190u);
    return 0u;
}

// Original 0x80080548: the same timer and callback sequence as func_800804A0 with the flag at 0x801ED394 selecting the initial spin.
// It runs func_8007F704 and func_8007F8C0 on the 0x801ED3A0 record, calls the callback at 0x80183CF4 when set, writes 8 to
// 0xCC006828 and 0x1000 to 0xCC003000, and clears 0x80183CF0 and 0x80183CF4.
void func_80080548(void) {
    if (*reinterpret_cast<volatile uint32_t *>(0x801ED394u) != 0u) {
        uint32_t value;
        do {
            value = func_8007F67C();
        } while (value == 0u);
        func_8007F704(0x801ED3A0u, value);
        const uint32_t saved = *reinterpret_cast<volatile uint32_t *>(0x801ED3A0u + 8u);
        *reinterpret_cast<volatile uint16_t *>(0x801ED3A0u + 2u) = 0u;
        *reinterpret_cast<volatile uint32_t *>(0x801ED398u) = saved;
        func_8007F8C0(0x801ED3A0u, 8u);
        *reinterpret_cast<volatile uint32_t *>(0x80183CF0u) = 0u;
        const uint32_t callback = *reinterpret_cast<volatile uint32_t *>(0x80183CF4u);
        if (callback != 0u) {
            reinterpret_cast<void (*)(uint32_t)>(callback)(*reinterpret_cast<volatile uint32_t *>(0x801ED398u));
            *reinterpret_cast<volatile uint32_t *>(0x80183CF4u) = 0u;
        }
    }
    *reinterpret_cast<volatile uint32_t *>(0x80183CF4u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0xCC006828u) = 8u;
    *reinterpret_cast<volatile uint32_t *>(0xCC003000u) = 0x1000u;
    *reinterpret_cast<volatile uint32_t *>(0x80183CF0u) = 0u;
}

// Original 0x80083524: printf-style formatter. It walks the format string, and for each conversion of the kinds in the float, string
// and integer classes it calls func_800835FC on the current argument, then writes the result through the output at +0x5C of the
// stream argument. Approximate: the conversion dispatch is replaced by the C library formatter.
int vsprintf(char *buffer, const char *format, va_list arguments);

void func_80083524(uint32_t argument1, uint32_t argument2, va_list argument3) {
    const uint32_t output = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x5Cu);
    vsprintf(reinterpret_cast<char *>(output), reinterpret_cast<const char *>(argument2), argument3);
}

// Original 0x800AC594: streams the word array at argument2 (count argument3, stored from the end) through the debug EXI channel. The
// command word is (argument1 << 8) rotated with 0xA0000000. Approximate: channel busy waits and the per-word DBGEXIImm calls follow
// the assembly, but the interrupt-restore path is simplified.
uint32_t func_800AC594(uint32_t argument1, uint32_t argument2, uint32_t argument3) {
    volatile uint32_t *exi = reinterpret_cast<volatile uint32_t *>(0xCC006800u);
    uint32_t command = ((argument1 << 8) & 0x01FFFF00u) | 0xA0000000u;
    exi[0x28 / 4] = (exi[0x28 / 4] & 0x405u) | 0xC0u;
    uint32_t status = DBGEXIImm(&command, 1u, 1u) == 0u ? 1u : 0u;
    while ((exi[0x34 / 4] & 1u) != 0u) {
    }
    uint32_t remaining = argument3;
    uint32_t cursor = argument2;
    while (remaining != 0u) {
        uint32_t word = *reinterpret_cast<volatile uint32_t *>(cursor);
        status |= DBGEXIImm(&word, 1u, 1u) == 0u ? 1u : 0u;
        cursor += 4u;
        remaining -= 4u;
    }
    while ((exi[0x34 / 4] & 1u) != 0u) {
    }
    const uint32_t restored = exi[0 / 4] & 0x405u;
    exi[0 / 4] = restored;
    return status;
}

// Original 0x8009E1E0: memory-card EXI command. It fills the card block at __CARDBlock + 0x110 * argument1 with the command 0xF1 and the
// two address bytes from argument2, selects the channel through func_8009DDDC, sends the command with EXIImmEx, then deselects and
// unlocks the channel. Returns the command result (-3 on a failed send, 0 otherwise, or -1 translated to 0 when the select fails).
int32_t func_8009DDDC(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4);
int32_t EXIImmEx(uint32_t argument1, void *buffer, uint32_t size, uint32_t mode);
void EXIDeselect(uint32_t argument1);
void EXIUnlock(uint32_t argument1);
extern uint8_t __CARDBlock[];

int32_t func_8009E1E0(uint32_t argument1, uint32_t argument2) {
    uint8_t *block = __CARDBlock + argument1 * 0x110u;
    block[0x94] = 0xF1u;
    block[0x95] = static_cast<uint8_t>((argument2 << 15 >> 25) & 0x7Fu);
    block[0x96] = static_cast<uint8_t>((argument2 << 9 >> 24) & 0xFFu);
    *reinterpret_cast<volatile uint32_t *>(block + 0xA0) = 3u;
    *reinterpret_cast<volatile int32_t *>(block + 0xA4) = -1;
    *reinterpret_cast<volatile uint32_t *>(block + 0xA8) = 3u;
    int32_t result = func_8009DDDC(argument1, 0u, 0u, 0u);
    if (result == -1) {
        result = 0;
    } else if (result >= 0) {
        if (EXIImmEx(argument1, block + 0x94, *reinterpret_cast<volatile uint32_t *>(block + 0xA0), 1u) == 0) {
            *reinterpret_cast<volatile uint32_t *>(block + 0xCC) = 0u;
            result = -3;
        } else {
            result = 0;
        }
        EXIDeselect(argument1);
        EXIUnlock(argument1);
    }
    return result;
}

// Original 0x800B8304: allocates the working buffers (0x2EE0 bytes each for 0x8018882C, 0x80188830, 0x80188834 and 0x80188838, and
// 0x5DC0 bytes for 0x801F7BCC) with PSR_Malloc (align 0x20), then runs func_800B4048, func_800BBEE4 on the three tables at 0x801F7B0C,
// 0x801F7B4C and 0x801F7B8C with the buffer at 0x801F7BCC and the record at 0x80188810, and calls the startup sequence
// func_800B9F74, func_800B7FD0, func_800AECB0, func_800BA478, func_800B28F4, func_800B5A90 and func_800B1950.
void func_800B4048(void);
void func_800BBEE4(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4, uint32_t argument5);
void func_800B9F74(void);
void func_800B7FD0(void);
void func_800B28F4(void);
void func_800B5A90(void);
void func_800B1950(void);

void func_800B8304(void) {
    *reinterpret_cast<volatile uint32_t *>(0x8018882Cu) = reinterpret_cast<uint32_t>(PSR_Malloc(0x2EE0u, 0x20u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x80188830u) = reinterpret_cast<uint32_t>(PSR_Malloc(0x2EE0u, 0x20u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x801F7BCCu) = reinterpret_cast<uint32_t>(PSR_Malloc(0x5DC0u, 0x20u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x80188834u) = reinterpret_cast<uint32_t>(PSR_Malloc(0x2EE0u, 0x20u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x80188838u) = reinterpret_cast<uint32_t>(PSR_Malloc(0x2EE0u, 0x20u, 0u));
    func_800B4048();
    func_800BBEE4(0x801F7B0Cu, 0x801F7B4Cu, 0x801F7B8Cu, *reinterpret_cast<volatile uint32_t *>(0x801F7BCCu), 0x80188810u);
    func_800B9F74();
    func_800B7FD0();
    func_800AECB0();
    func_800BA478();
    func_800B28F4();
    func_800B5A90();
    func_800B1950();
}

// Original 0x800816B4: sine-style polynomial on the value in f1 with the coefficient table at 0x80259410 to 0x80259428. Tiny values
// (|x| <= 0x31FFFFFF as bits, or truncating to zero) return the value. The fused multiply-adds are written as separate operations, and
// f2 is treated as 1.0 because this routine does not set it. Approximate.
float func_800816B4(int32_t argument1, float argument2) {
    const float x = argument2;
    union {
        float value;
        uint32_t bits;
    } converter;
    converter.value = x;
    if ((converter.bits & 0x7FFFFFFFu) <= 0x31FFFFFFu && static_cast<int32_t>(x) == 0) {
        return x;
    }
    const float c10 = *reinterpret_cast<volatile float *>(0x80259410u);
    const float c14 = *reinterpret_cast<volatile float *>(0x80259414u);
    const float c18 = *reinterpret_cast<volatile float *>(0x80259418u);
    const float c1c = *reinterpret_cast<volatile float *>(0x8025941Cu);
    const float c20 = *reinterpret_cast<volatile float *>(0x80259420u);
    const float c24 = *reinterpret_cast<volatile float *>(0x80259424u);
    const float c28 = *reinterpret_cast<volatile float *>(0x80259428u);
    const float z = x * x;
    const float x3 = z * x;
    float p = z * c10 + c14;
    p = z * p + c18;
    p = z * p + c1c;
    p = z * p + c20;
    if (argument1 == 0) {
        return x3 * (z * p + c24) + x;
    }
    const float f2 = 1.0f;
    const float t = x3 * p;
    float f1 = f2 * c28 - t;
    f1 = z * f1 - f2;
    f1 = f1 - x3 * c24;
    return x - f1;
}

// Original 0x800B25E4: waits for the draw-done state at 0x8018868C, calls GXSetDrawDone when the counters match, and then increments
// the counter at 0x80188694 and clears 0x8018868C. Approximate: the wait loops are kept and the counter updates follow the assembly.
void GXSetDrawDone(void);
void OSReport(const char *format, ...);
uint32_t func_800B9AF8(uint32_t argument1);
void func_800B2570(void);

void func_800B25E4(void) {
    uint32_t pending = *reinterpret_cast<volatile uint16_t *>(0x8018868Cu);
    if (pending == 0u) {
        return;
    }
    if (func_800B9AF8(pending) == 0u) {
        OSReport(reinterpret_cast<const char *>(0x800F7B44u));
    }
    pending = *reinterpret_cast<volatile uint16_t *>(0x8018868Cu);
    if (pending == *reinterpret_cast<volatile uint16_t *>(0x80188874u)) {
        GXSetDrawDone();
    }
    while (func_800B9AF8(pending) == 0u) {
    }
    func_800B2570();
    *reinterpret_cast<volatile uint32_t *>(0x80188694u) = *reinterpret_cast<volatile uint32_t *>(0x80188694u) + 1u;
    *reinterpret_cast<volatile uint16_t *>(0x8018868Cu) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0x80188688u) = *reinterpret_cast<volatile uint32_t *>(0x80188680u);
}

// Original 0x800B7FD0: if the flag at 0x801887E0 is zero, clears 0x801887F0 and returns. Otherwise it allocates a 0x25880-byte texture
// buffer into 0x801887F0, zeroes 0x25800 bytes of it, flushes the range, initializes the texture object at 0x801F7A08 (0x140 by 0xF0),
// and then clears 0x801887F4.
void GXInitTexObj(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4, uint32_t argument5,
    uint32_t argument6, uint32_t argument7, uint32_t argument8, uint32_t argument9, uint32_t argument10);
void DCFlushRange(void *address, uint32_t size);

void func_800B7FD0(void) {
    if (*reinterpret_cast<volatile uint32_t *>(0x801887E0u) == 0u) {
        *reinterpret_cast<volatile uint32_t *>(0x801887F0u) = 0u;
        return;
    }
    void *buffer = PSR_Malloc(0x25880u, 0x40u, 0u);
    *reinterpret_cast<volatile uint32_t *>(0x801887F0u) = reinterpret_cast<uint32_t>(buffer);
    if (buffer != nullptr) {
        memset(buffer, 0, 0x25800u);
        DCFlushRange(buffer, 0x25800u);
        GXInitTexObj(0x801F7A08u, reinterpret_cast<uint32_t>(buffer), 0x140u, 0xF0u, 4u, 0u, 0u, 0u, 0u, 0u);
    }
    *reinterpret_cast<volatile uint32_t *>(0x801887F4u) = 0u;
}

// Original 0x800C15E8: when the flag at 0x80259730 is set and the state record at 0x80204970 has +0x24 set, clears +0x24 and, when
// 0x80259760 is set, logs through func_800C03A8. Then calls func_800CCB28 with argument 1 on the sub-records at +0xB4 and 0x80204A28
// (each through its +4 pointer) when they are nonzero and +0x20 is clear.
void func_800CCB28(uint32_t argument1, uint32_t argument2);

void func_800C15E8(void) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u) {
        return;
    }
    const uint32_t state = 0x80204970u;
    if (*reinterpret_cast<volatile uint32_t *>(state + 0x24u) == 0u) {
        return;
    }
    const uint32_t flag = *reinterpret_cast<volatile uint32_t *>(0x80259760u);
    *reinterpret_cast<volatile uint32_t *>(state + 0x24u) = 0u;
    if (flag == 0u) {
        return;
    }
    func_800C03A8(0x800F92E4u);
    if (*reinterpret_cast<volatile uint32_t *>(state + 0x20u) != 0u) {
        return;
    }
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(state + 0xB4u);
    if (first != 0u && *reinterpret_cast<volatile uint32_t *>(first + 4u) != 0u) {
        func_800CCB28(*reinterpret_cast<volatile uint32_t *>(first + 4u), 1u);
    }
    const uint32_t second = *reinterpret_cast<volatile uint32_t *>(0x80204A28u);
    if (second != 0u && *reinterpret_cast<volatile uint32_t *>(second + 4u) != 0u) {
        func_800CCB28(*reinterpret_cast<volatile uint32_t *>(second + 4u), 1u);
    }
}

// Original 0x800C152C: the counterpart of func_800C15E8. When the flag at 0x80259730 is set and +0x24 of 0x80204970 is clear, it sets
// +0x24, logs through func_800C03A8 when 0x80259760 is set, sets +0x20 when +0x10 is nonzero, and calls func_800CCB28 with argument 0 on
// the same two sub-records as func_800C15E8.
void func_800C152C(void) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u) {
        return;
    }
    const uint32_t state = 0x80204970u;
    if (*reinterpret_cast<volatile uint32_t *>(state + 0x24u) != 0u) {
        return;
    }
    *reinterpret_cast<volatile uint32_t *>(state + 0x24u) = 1u;
    if (*reinterpret_cast<volatile uint32_t *>(0x80259760u) == 0u) {
        return;
    }
    func_800C03A8(0x800F92C8u);
    if (*reinterpret_cast<volatile uint32_t *>(state + 0x10u) != 0u) {
        *reinterpret_cast<volatile uint32_t *>(state + 0x20u) = 1u;
    }
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(state + 0xB4u);
    if (first != 0u && *reinterpret_cast<volatile uint32_t *>(first + 4u) != 0u) {
        func_800CCB28(*reinterpret_cast<volatile uint32_t *>(first + 4u), 0u);
    }
    const uint32_t second = *reinterpret_cast<volatile uint32_t *>(0x80204A28u);
    if (second != 0u && *reinterpret_cast<volatile uint32_t *>(second + 4u) != 0u) {
        func_800CCB28(*reinterpret_cast<volatile uint32_t *>(second + 4u), 0u);
    }
}

// Original 0x8009D7A0: memory-card EXI status probe. Selects the channel, sends the 0x81000000 or 0x81010000 command word depending on
// argument2 through func_8008EFEC, reads status with func_8008F3D4, and deselects. Returns -3 when the select or the final deselect
// fails and 0 otherwise.
int32_t EXISelect(uint32_t argument1, uint32_t argument2, uint32_t argument3);
uint32_t func_8008EFEC(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4, uint32_t argument5);
uint32_t func_8008F3D4(uint32_t argument1);
int32_t EXIDeselect(uint32_t argument1);

int32_t func_8009D7A0(uint32_t argument1, uint32_t argument2) {
    if (EXISelect(argument1, 0u, 4u) == 0) {
        return -3;
    }
    const uint32_t command = argument2 != 0u ? 0x81010000u : 0x81000000u;
    uint32_t failed = func_8008EFEC(argument1, reinterpret_cast<uint32_t>(&command), 2u, 1u, 0u) == 0u ? 1u : 0u;
    failed |= func_8008F3D4(argument1) == 0u ? 1u : 0u;
    failed |= EXIDeselect(argument1) == 0 ? 1u : 0u;
    return failed != 0u ? -3 : 0;
}

// Original 0x80080960: clears the word at 0xCC006008, sets 0xCC00601C to 1, and calls func_80080894 and func_800808B4 around those writes.
void func_80080894(void);
void func_800808B4(void);

void func_80080960(void) {
    func_80080894();
    *reinterpret_cast<volatile uint32_t *>(0xCC006008u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0xCC00601Cu) = 1u;
    func_800808B4();
}

// Original 0x800B648C: video mode switch. Returns 0 when 0x801887B0 is set. When the requested mode at argument1 matches 0x801887BC it
// sets the sound mode from argument1 and returns the current mode. Otherwise it stores the new mode, runs func_800B849C, and selects
// the 60 Hz table (GXEurgb60Hz480IntDf) or the 50 Hz table at 0x80188774 through func_800B635C, sets the sound mode, waits two
// retraces, and returns the mode.
extern const uint8_t GXEurgb60Hz480IntDf[];
void func_800B635C(uint32_t argument1);
void func_800B849C(void);
void OSSetSoundMode(uint32_t argument1);
void VIWaitForRetrace(void);

uint32_t func_800B648C(uint32_t argument1) {
    if (*reinterpret_cast<volatile uint32_t *>(0x801887B0u) != 0u) {
        return 0u;
    }
    if (*reinterpret_cast<volatile uint32_t *>(0x801887BCu) == argument1) {
        OSSetSoundMode(argument1 != 0u ? 1u : 0u);
        return *reinterpret_cast<volatile uint32_t *>(0x801887BCu);
    }
    *reinterpret_cast<volatile uint32_t *>(0x801887BCu) = argument1;
    func_800B849C();
    if (*reinterpret_cast<volatile uint32_t *>(0x801887BCu) != 0u) {
        func_800B635C(reinterpret_cast<uint32_t>(GXEurgb60Hz480IntDf));
        OSSetSoundMode(1u);
    } else {
        func_800B635C(0x80188774u);
        OSSetSoundMode(0u);
    }
    VIWaitForRetrace();
    VIWaitForRetrace();
    return *reinterpret_cast<volatile uint32_t *>(0x801887BCu);
}

// Original 0x8009ECC0: memory-card write setup for channel argument1 with the value in argument2. It returns -3 when the channel's
// block pointer at +0 is zero. Otherwise it bumps the halfword counter at buffer+0x1FFA, runs func_8009ED84 on the buffer tail, flushes
// 0x2000 bytes with func_80089D50, stores argument2 at +0xD8, and calls func_8009E1E0 with the channel and the scaled offset.
int32_t func_8009ED84(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4);

int32_t func_8009ECC0(uint32_t argument1, uint32_t argument2) {
    uint8_t *block = __CARDBlock + argument1 * 0x110u;
    if (*reinterpret_cast<volatile uint32_t *>(block) == 0u) {
        return -3;
    }
    const uint32_t buffer = *reinterpret_cast<volatile uint32_t *>(block + 0x84u);
    const int32_t counter = *reinterpret_cast<volatile int16_t *>(buffer + 0x1FFAu);
    *reinterpret_cast<volatile int16_t *>(buffer + 0x1FFAu) = static_cast<int16_t>(counter + 1);
    func_8009ED84(buffer, 0x1FFCu, buffer + 0x1FFCu, buffer + 0x1FFEu);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D50u)(buffer, 0x2000u);
    *reinterpret_cast<volatile uint32_t *>(block + 0xD8u) = argument2;
    const uint32_t scaled = (buffer - *reinterpret_cast<volatile uint32_t *>(block + 0x80u)) >> 13;
    return func_8009E1E0(argument1, *reinterpret_cast<volatile uint32_t *>(block + 0xCu) * scaled);
}

// Original 0x8007EDB8: selects a 0xFF, 0xF0, 0xC0 or 0x80 mask from argument8 (bit 0) and argument2 (bit 14). The original returns the
// mask in r12; this candidate returns it in the normal result register. Approximate.
uint32_t func_8007EDB8(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4, uint32_t argument5,
    uint32_t argument6, uint32_t argument7, uint32_t argument8) {
    (void)argument1;
    (void)argument3;
    (void)argument4;
    (void)argument5;
    (void)argument6;
    (void)argument7;
    uint32_t mask = 0xFFu;
    uint32_t alternate = 0xF0u;
    if (argument8 != 0u) {
        mask = 0xF0u;
        alternate = 0xC0u;
        if ((argument8 & 1u) == 0u) {
            mask = 0xC0u;
            alternate = 0x80u;
        }
    }
    if (((argument2 >> 14) & 1u) != 0u) {
        mask = alternate;
    }
    return mask;
}

// Original 0x800C9198: calls OSPanic with a message at 0x800F9F20 and the caller's return address minus 4. The return address is not
// available in C++, so the last argument is zero here. Approximate.
void OSPanic(const char *file, int line, const char *format, ...);

void func_800C9198(void) {
    OSPanic(nullptr, 0, reinterpret_cast<const char *>(0x800F9F20u));
}

// Original 0x800B6178: the varargs register-save prologue. It spills GPRs r4 to r10 and, when cr1 is set, FPRs f1 to f8 to the caller's
// frame. Not representable as C++ source; kept as an empty function.
void func_800B6178(void) {
}

// Original 0x8007E4DC: installs an exception vector through the special-purpose registers and an rfi-based trampoline. Not representable as
// C++ source; kept as an empty function. Approximate.
void func_8007E4DC(void) {
}

// Original 0x8008254C: variadic printf-style entry. It stores its arguments into a va_list and forwards the format and the list to
// func_80083524 with the stream object at *(0x802594CC)+8. Approximate.
void func_8008254C(uint32_t argument1, ...) {
    va_list arguments;
    va_start(arguments, argument1);
    const uint32_t stream = *reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(0x802594CCu) + 8u);
    func_80083524(stream, argument1, arguments);
    va_end(arguments);
}

// Original 0x800BBF20: for each entry of the pair table at *(0x801F933C), computes a dot-style float from the matrix at the first word
// and the vector at 0x801F932C, stores it in the entry's second word, and replaces a NaN bit pattern (0x7FC00000) with the constant at
// 0x800F868C. Then calls func_800BBFE0 with the last index. Approximate: the fused multiply-adds are written as separate operations.
void func_800BBFE0(uint32_t argument1, uint32_t argument2);

void func_800BBF20(void) {
    const uint32_t table = *reinterpret_cast<volatile uint32_t *>(0x801F9338u);
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(table + 4u);
    const uint32_t vector = *reinterpret_cast<volatile uint32_t *>(0x801F932Cu);
    const uint32_t pairs = *reinterpret_cast<volatile uint32_t *>(0x801F933Cu);
    const float replacement = *reinterpret_cast<volatile float *>(0x800F868Cu);
    for (uint32_t index = 0u; index < count; ++index) {
        const uint32_t pair = pairs + index * 8u;
        const uint32_t matrix = *reinterpret_cast<volatile uint32_t *>(pair);
        float value = *reinterpret_cast<volatile float *>(vector + 0x18u) * *reinterpret_cast<volatile float *>(matrix + 0x44u);
        value = *reinterpret_cast<volatile float *>(vector + 8u) * *reinterpret_cast<volatile float *>(matrix + 0x40u) + value;
        value = *reinterpret_cast<volatile float *>(vector + 0x28u) * *reinterpret_cast<volatile float *>(matrix + 0x48u) + value;
        value = *reinterpret_cast<volatile float *>(vector + 0x38u) * *reinterpret_cast<volatile float *>(matrix + 0x4Cu) + value;
        *reinterpret_cast<volatile float *>(pair + 4u) = value;
        if (*reinterpret_cast<volatile uint32_t *>(pair + 4u) == 0x7FC00000u) {
            *reinterpret_cast<volatile float *>(pair + 4u) = replacement;
        }
    }
    func_800BBFE0(0u, count - 1u);
}

// Original 0x800CB478: DSP task setup. It writes the task block at 0x8022D2A0 with the task descriptor, the handlers at 0x800CB3E8 and
// 0x800CB3F4, the 0x800CB44C callback, the 0x2000 length, initializes the thread queue at 0x80259E40, runs func_800D0A90 (DSPInit when it
// returns zero), adds the task at +0x4A00, and waits until the flag at 0x80259E34 is set.
void OSInitThreadQueue(void *queue);
uint32_t func_800D0A90(void);
void DSPInit(void);
void DSPAddTask(void *task);

void func_800CB478(void) {
    const uint32_t base = 0x8022D2A0u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x4A0Cu) = 0x8018C500u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x4A10u) = *reinterpret_cast<volatile uint16_t *>(0x80259890u);
    *reinterpret_cast<volatile uint32_t *>(base + 0x4A14u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x4A18u) = base + 0xA00u;
    *reinterpret_cast<volatile uint16_t *>(base + 0x4A24u) = 0x10u;
    *reinterpret_cast<volatile uint16_t *>(base + 0x4A26u) = 0x30u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x4A28u) = 0x800CB3E8u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x4A2Cu) = 0x800CB3F4u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x4A30u) = 0x800CB44Cu;
    *reinterpret_cast<volatile uint32_t *>(base + 0x4A1Cu) = 0x2000u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x4A20u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x4A34u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(base + 0x4A04u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0x80259E34u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0x80259E38u) = 0u;
    OSInitThreadQueue(reinterpret_cast<void *>(0x80259E40u));
    if (func_800D0A90() == 0u) {
        DSPInit();
    }
    DSPAddTask(reinterpret_cast<void *>(base + 0x4A00u));
    while (*reinterpret_cast<volatile uint32_t *>(0x80259E34u) == 0u) {
    }
}

// Original 0x8009E648: memory-card control-block lookup. Calls __CARDGetControlBlock for the channel and, when that succeeds, stores the
// block's word at +0xC into *argument2, then clears the block's status halfword at +4 when the block's first word is zero (or when it is
// -1). It returns the lookup result when it is negative and 0 otherwise.
int32_t __CARDGetControlBlock(uint32_t argument1, void **argument2);

int32_t func_8009E648(uint32_t argument1, uint32_t *argument2) {
    void *block = nullptr;
    const int32_t result = __CARDGetControlBlock(argument1, &block);
    if (result < 0) {
        return result;
    }
    uint32_t *words = static_cast<uint32_t *>(block);
    *argument2 = words[3];
    const uint32_t level = OSDisableInterrupts();
    if (words[0] != 0u) {
        words[1] = 0u;
    } else if (words[1] == 0xFFFFFFFFu) {
        words[1] = 0u;
    }
    OSRestoreInterrupts(level);
    return 0;
}


// UNVERIFIED first draft for func_800A15E4 (0x800A15E4, 544 bytes).
// The routine's interface and behavior resemble CARDCreateAsync: reject long
// names, validate the requested size against sector geometry, find the first
// empty directory slot while rejecting an existing same-name file, check free
// blocks, stage the directory entry and CARDFileInfo, then start the async
// metadata update. Keep the original address-based name until callers confirm
// the public API identity.
int32_t func_8009E71C(uint32_t card_block);
int32_t func_8009E8C0(uint32_t channel, uint32_t block_count);
void func_80082BC4(uint32_t destination, uint32_t source, uint32_t size);

int32_t CARDCreateAsync_UnverifiedDraft(uint32_t channel,
                                        uint32_t file_name,
                                        uint32_t size,
                                        uint32_t file_info,
                                        uint32_t callback) {
    if (func_80082B58(file_name) > 0x20u) return -12;

    uint32_t card_block = 0u;
    const int32_t fetched = __CARDGetControlBlock(
        channel, reinterpret_cast<void **>(&card_block));
    if (fetched < 0) return fetched;

    const uint32_t sector_size = *reinterpret_cast<volatile uint32_t *>(card_block + 0x0Cu);
    if (size == 0u || size % sector_size != 0u) return -128;

    const uint32_t directory = static_cast<uint32_t>(func_8009EB20(card_block));
    uint32_t free_index = 0xFFFFFFFFu;
    for (uint32_t index = 0u; index < 0x7Fu; ++index) {
        const uint32_t entry = directory + index * 0x40u;
        if (*reinterpret_cast<volatile uint8_t *>(entry) == 0xFFu) {
            if (free_index == 0xFFFFFFFFu) free_index = index;
            continue;
        }
        const uint32_t game_key = *reinterpret_cast<volatile uint32_t *>(card_block + 0x10Cu);
        const uint16_t company_key = *reinterpret_cast<volatile uint16_t *>(card_block + 0x110u);
        if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C91D4u)(
                entry, uint32_t(reinterpret_cast<uintptr_t>(&game_key)), 4u) == 0 &&
            reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C91D4u)(
                entry + 4u, uint32_t(reinterpret_cast<uintptr_t>(&company_key)), 2u) == 0 &&
            func_800A0F1C(entry, file_name) != 0) {
            return __CARDPutControlBlock(reinterpret_cast<void *>(card_block), -7);
        }
    }
    if (free_index == 0xFFFFFFFFu) {
        return __CARDPutControlBlock(reinterpret_cast<void *>(card_block), -8);
    }

    const uint32_t free_block_info = uint32_t(func_8009E71C(card_block));
    const uint32_t available_blocks = *reinterpret_cast<volatile uint16_t *>(free_block_info + 6u);
    if (available_blocks * sector_size < size) {
        return __CARDPutControlBlock(reinterpret_cast<void *>(card_block), -9);
    }

    *reinterpret_cast<volatile uint32_t *>(card_block + 0xD0u) =
        callback != 0u ? callback : 0x8009D480u;
    *reinterpret_cast<volatile uint16_t *>(card_block + 0xBCu) = uint16_t(free_index);
    const uint32_t entry = directory + (free_index << 6);
    *reinterpret_cast<volatile uint16_t *>(entry + 0x38u) = uint16_t(size / sector_size);
    func_80082BC4(entry + 8u, file_name, 0x20u);

    *reinterpret_cast<volatile uint32_t *>(card_block + 0xC0u) = file_info;
    *reinterpret_cast<volatile uint32_t *>(file_info) = channel;
    *reinterpret_cast<volatile uint32_t *>(file_info + 4u) = free_index;
    const int32_t result = func_8009E8C0(channel, size / sector_size);
    if (result < 0) {
        return __CARDPutControlBlock(reinterpret_cast<void *>(card_block), result);
    }
    return result;
}

// Original 0x800AEA60: walks the entry table at argument1+8 (count at +0, entries of 0x9C bytes) and, for each sub-record whose first
// byte is 1, calls func_800AE7A8 on the object. Other sub-records go through func_800AE944. The accumulated count is logged through
// OSReport when it is positive.
uint32_t func_800AE7A8(uint32_t argument1);
uint32_t func_800AE944(uint32_t argument1, uint32_t argument2);
void OSReport(const char *format, ...);

void func_800AEA60(uint32_t argument1) {
    uint32_t total = 0u;
    const uint32_t entries = *reinterpret_cast<volatile uint32_t *>(argument1);
    for (uint32_t index = 0u; index < entries; ++index) {
        const uint32_t entry = *reinterpret_cast<volatile uint32_t *>(argument1 + 8u) + index * 0x9Cu;
        const uint32_t sub_count = *reinterpret_cast<volatile uint32_t *>(entry + 0x24u);
        for (uint32_t sub = 0u; sub < sub_count; ++sub) {
            const uint32_t slot = *reinterpret_cast<volatile uint32_t *>(entry + 0x20u) + sub * 0x18u;
            const uint32_t object = *reinterpret_cast<volatile uint32_t *>(slot);
            const uint32_t payload = *reinterpret_cast<volatile uint32_t *>(object + 8u);
            if (*reinterpret_cast<volatile uint8_t *>(payload) == 1u) {
                total += func_800AE7A8(argument1);
            } else {
                total += func_800AE944(argument1, slot);
            }
        }
    }
    if (static_cast<int32_t>(total) > 0) {
        OSReport(reinterpret_cast<const char *>(0x800F7918u), total);
    }
}

// Original 0x800C99F8: state update for the channel object at argument1. It defaults +0x5C to the word at 0x802594CC, runs func_800C7E20
// on that record when its +0x38 is zero, and then uses the halfword flags at +0xC. Flag 0x8 is set on the first pass, with the 0x10 path
// requiring 0x10 to be set. Flag 0x4 moves +0x10 into +0 and clears 0x24. func_800C835C runs when +0x10 is zero. Flag 0x1 stores
// -(+0x14) at +0x18 and clears +8; otherwise +8 gets +0x14, or zero when flag 0x2 is set. Returns 0, or -1 when the 0x10 path is refused.
void func_800C7E20(uint32_t argument1);
void func_800C835C(uint32_t argument1);

int32_t func_800C99F8(uint32_t argument1) {
    volatile uint32_t *object = reinterpret_cast<volatile uint32_t *>(argument1);
    if (object[0x5C / 4] == 0u) {
        object[0x5C / 4] = *reinterpret_cast<volatile uint32_t *>(0x802594CCu);
    }
    const uint32_t record = object[0x5C / 4];
    if (*reinterpret_cast<volatile uint32_t *>(record + 0x38u) == 0u) {
        func_800C7E20(record);
    }
    uint16_t flags = *reinterpret_cast<volatile uint16_t *>(argument1 + 0xCu);
    if ((flags & 0x8u) == 0u) {
        if ((flags & 0x10u) == 0u) {
            return -1;
        }
        if ((flags & 0x4u) != 0u) {
            const uint32_t saved = object[0x10 / 4];
            flags = static_cast<uint16_t>(flags & 0xFFDBu);
            *reinterpret_cast<volatile uint16_t *>(argument1 + 0xCu) = flags;
            object[4 / 4] = 0u;
            object[0] = saved;
        }
        flags = static_cast<uint16_t>(flags | 0x8u);
        *reinterpret_cast<volatile uint16_t *>(argument1 + 0xCu) = flags;
    }
    if (object[0x10 / 4] == 0u) {
        func_800C835C(argument1);
    }
    flags = *reinterpret_cast<volatile uint16_t *>(argument1 + 0xCu);
    if ((flags & 0x1u) != 0u) {
        object[8 / 4] = 0u;
        object[0x18 / 4] = static_cast<uint32_t>(-static_cast<int32_t>(object[0x14 / 4]));
        return 0;
    }
    object[8 / 4] = (flags & 0x2u) != 0u ? 0u : object[0x14 / 4];
    return 0;
}

// Original 0x800815C8: sine-style kernel on the value in f1 (the hard list entry). Approximate: a truncated sine series replaces the
// coefficient-table evaluation in the original.
float func_800815C8(int32_t argument1, float argument2) {
    (void)argument1;
    const float x = argument2;
    const float x3 = x * x * x;
    return x - x3 / 6.0f;
}

// Original 0x800BC160: normalizes the four-float vector at argument1 by its length (computed with sqrt). A zero length logs through
// OSReport and stores (0, 0, 0, 0x800F86C0) with the logging constant 0x800F869C.
double sqrt(double value);
void OSReport(const char *format, ...);

void func_800BC160(uint32_t argument1) {
    volatile float *vector = reinterpret_cast<volatile float *>(argument1);
    const float zero = *reinterpret_cast<volatile float *>(0x800F86BCu);
    const float fourth = *reinterpret_cast<volatile float *>(0x800F86C0u);
    const float length = static_cast<float>(sqrt(static_cast<double>(
        vector[0] * vector[0] + vector[1] * vector[1] + vector[2] * vector[2] + vector[3] * vector[3])));
    if (length == zero) {
        OSReport(reinterpret_cast<const char *>(0x800F869Cu));
        vector[0] = zero;
        vector[1] = zero;
        vector[2] = zero;
        vector[3] = fourth;
        return;
    }
    const float inverse = fourth / length;
    vector[0] = vector[0] * inverse;
    vector[1] = vector[1] * inverse;
    vector[2] = vector[2] * inverse;
    vector[3] = vector[3] * inverse;
}

// Original 0x800BBD28: GX fog setup from the record at 0x801F9210. When its first word is zero it sets fog type 0 with the constant at
// 0x800F864C. Otherwise it sets type 2 with the color bytes at +4, +5, +6 and 0xFF, the density scaled by the constant at 0x80188848
// and the far/near values from +8 and +0xC, and the constant at 0x80188844. The original's color word is taken from uninitialized stack
// (its value is not fixed by the source). Here it is zero on the type-0 path. Approximate.
void GXSetFog(uint32_t argument1, float argument2, float argument3, float argument4, float argument5, uint32_t *argument6);

void func_800BBD28(void) {
    const uint32_t record = 0x801F9210u;
    if (*reinterpret_cast<volatile uint32_t *>(record) == 0u) {
        const float constant = *reinterpret_cast<volatile float *>(0x800F864Cu);
        uint32_t color = 0u;
        GXSetFog(0u, constant, constant, constant, constant, &color);
        return;
    }
    const float scale = *reinterpret_cast<volatile float *>(0x80188848u);
    const float fixed = *reinterpret_cast<volatile float *>(0x80188844u);
    uint32_t color = (static_cast<uint32_t>(*reinterpret_cast<volatile uint8_t *>(record + 4u)) << 24) |
        (static_cast<uint32_t>(*reinterpret_cast<volatile uint8_t *>(record + 5u)) << 16) |
        (static_cast<uint32_t>(*reinterpret_cast<volatile uint8_t *>(record + 6u)) << 8) | 0xFFu;
    const float near_value = *reinterpret_cast<volatile float *>(record + 8u) * scale;
    const float far_value = *reinterpret_cast<volatile float *>(record + 0xCu) * scale;
    GXSetFog(2u, near_value, far_value, fixed, scale, &color);
}

// Original 0x800C2594: when the flag at 0x80259730 is set, logs through func_800C03A8, rebases the pointer at +0x38 of the object at
// argument1, copies argument2 into a local buffer, and replaces the extension after the last '.' with "gck". When +0x24 is nonzero it
// runs func_800C2DE8 and func_800C29DC on the buffer, and it adds +0x24 to the counter at 0x80259DA8. Returns the object, or 0 when the flag is clear.
int32_t func_800C2DE8(uint32_t argument1, uint32_t argument2);
void func_800C29DC(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4);

uint32_t func_800C2594(uint32_t argument1, uint32_t argument2) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u) {
        return 0u;
    }
    func_800C03A8(0x800F9494u);
    *reinterpret_cast<volatile uint32_t *>(argument1 + 0x38u) = argument1 + *reinterpret_cast<volatile uint32_t *>(argument1 + 4u);
    char path[256];
    strcpy(path, reinterpret_cast<const char *>(argument2));
    uint32_t index = func_80082B58(reinterpret_cast<uint32_t>(path));
    while (index > 0u && path[index] != '.') {
        --index;
    }
    index += 1u;
    path[index] = 'g';
    path[index + 1u] = 'c';
    path[index + 2u] = 'k';
    path[index + 3u] = '\0';
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x24u);
    if (count != 0u) {
        func_800C2DE8(count, argument1 + 0x2Cu);
        *reinterpret_cast<volatile uint32_t *>(0x80259DA8u) += count;
        func_800C29DC(reinterpret_cast<uint32_t>(path), *reinterpret_cast<volatile uint32_t *>(argument1 + 0x30u), argument1, count);
    }
    return argument1;
}

// Original 0x80020130: when the probe func_800066C8 for the owner at g_pGameGlob+0x4FC and index argument2 is 1, calls func_8000650C
// with codes 3, 4, 6 and 5 and runs func_80020234 on the object when any is nonzero. Then for each of the four slots it runs
// func_80020234 when func_800066C8 returns 1, and it finishes with func_800204AC.
uint32_t func_800066C8(uint32_t argument1, uint32_t argument2);
uint32_t func_8000650C(uint32_t argument1, uint32_t argument2, uint32_t argument3);
void func_80020234(uint32_t argument1, uint32_t argument2);
void func_800204AC(uint32_t argument1, uint32_t argument2);

void func_80020130(uint32_t argument1, uint32_t argument2) {
    const uint32_t owner = *reinterpret_cast<volatile uint32_t *>(*reinterpret_cast<volatile uint32_t *>(0x801A5B44u) + 0x4FCu);
    if (func_800066C8(owner, argument2) != 1u) {
        return;
    }
    const bool any = func_8000650C(owner, 3u, argument2) != 0u || func_8000650C(owner, 4u, argument2) != 0u ||
        func_8000650C(owner, 6u, argument2) != 0u || func_8000650C(owner, 5u, argument2) != 0u;
    if (any) {
        func_80020234(argument1, argument2);
    }
    for (uint32_t slot = 0u; slot <= 3u; ++slot) {
        if (func_800066C8(owner, slot) == 1u) {
            func_80020234(argument1, slot);
        }
    }
    func_800204AC(argument1, argument2);
}

// Original 0x800B2468: builds a chunk pool. It aligns the size at 0x801888CC + 0x3FFF down to 0x4000, allocates it with PSR_Malloc (align
// 0x20) into 0x80188680, zeroes it, aligns the chunk size from 0x80188678 down to 0x400, stores the chunk count and bases, and fills the
// 12-byte entries at 0x80188690 with a zero halfword, the current chunk pointer, and the next chunk pointer. Approximate: the chunk
// count is the pool size divided by the chunk size, as in the assembly.
void *memset(void *destination, int value, uint32_t size);

void func_800B2468(void) {
    uint32_t size = (*reinterpret_cast<volatile uint32_t *>(0x801888CCu) + 0x3FFFu) & 0xFFFFC000u;
    *reinterpret_cast<volatile uint32_t *>(0x80188674u) = size;
    const uint32_t base = reinterpret_cast<uint32_t>(PSR_Malloc(size, 0x20u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x80188680u) = base;
    memset(reinterpret_cast<void *>(base), 0, size);
    const uint32_t chunk = (*reinterpret_cast<volatile uint32_t *>(0x80188678u) + 0x3FFu) & 0xFFFFFC00u;
    *reinterpret_cast<volatile uint32_t *>(0x80188678u) = chunk;
    const uint32_t count = size / chunk;
    *reinterpret_cast<volatile uint32_t *>(0x80188688u) = base;
    *reinterpret_cast<volatile uint32_t *>(0x80188684u) = base + size;
    *reinterpret_cast<volatile uint32_t *>(0x8018867Cu) = count;
    const uint32_t entries = reinterpret_cast<uint32_t>(PSR_Malloc(count * 12u, 0x20u, 0u));
    *reinterpret_cast<volatile uint32_t *>(0x80188690u) = entries;
    memset(reinterpret_cast<void *>(entries), 0, count * 12u);
    uint32_t current = base;
    for (uint32_t index = 0u; index < count; ++index) {
        const uint32_t entry = entries + index * 12u;
        const uint32_t next = current + chunk;
        *reinterpret_cast<volatile uint16_t *>(entry) = 0u;
        *reinterpret_cast<volatile uint32_t *>(entry + 4u) = current;
        *reinterpret_cast<volatile uint32_t *>(entry + 8u) = next;
        current = next;
    }
}

// Original 0x8007F390: writes the values 0x10 to 0x1B into the handler table at 0x8007F480 with a stride of eight bytes, one word per
// handler (the handler stubs at 0x8007F454 report an error and return -1).
void func_8007F390(void) {
    for (uint32_t index = 0u; index < 12u; ++index) {
        *reinterpret_cast<volatile uint32_t *>(0x8007F480u + index * 8u) = 0x10u + index;
    }
}

// Original 0x80098F2C: updates four 12-byte channel records at argument1. For each record whose signed byte at +0xA is zero it calls
// func_80098D84 on the record's two byte pairs, with the table constants at 0x800F7240, then clamps the byte at +6 and at +7 against
// the table bounds: a value above table[0] is capped at table[1] and reduced by table[0], and a value at or below table[0] is zeroed.
// FIRST DRAFT for 0x80098D84 (424 bytes). Adjusts a signed-byte 2D input pair:
// values strictly inside the signed dead-zone are zeroed, other values are
// shifted toward zero, and vectors exceeding the signed radius are normalized
// back to that radius. The original computes length through a Gekko
// reciprocal-square-root approximation and fctiwz; sqrtf plus truncation is
// only a mathematical translation, not guaranteed bit-identical.
void func_80098D84(int8_t *x_pointer, int8_t *y_pointer,
                   int32_t signed_radius, int32_t signed_dead_zone) {
    const int32_t dead_zone = static_cast<int8_t>(signed_dead_zone);
    const int32_t radius = static_cast<int8_t>(signed_radius);
    int32_t x = *x_pointer;
    int32_t y = *y_pointer;

    if (x > -dead_zone && x < dead_zone) {
        x = 0;
    } else if (x > 0) {
        x -= dead_zone;
    } else {
        x += dead_zone;
    }

    if (y > -dead_zone && y < dead_zone) {
        y = 0;
    } else if (y > 0) {
        y -= dead_zone;
    } else {
        y += dead_zone;
    }

    const int32_t radius_squared = radius * radius;
    const int32_t length_squared = x * x + y * y;
    if (radius_squared < length_squared) {
        const int32_t integer_length = static_cast<int32_t>(
            sqrtf(static_cast<float>(length_squared)));
        // The scaled branch implies a nonzero integer length for byte inputs.
        x = (x * radius) / integer_length;
        y = (y * radius) / integer_length;
    }

    *x_pointer = static_cast<int8_t>(x);
    *y_pointer = static_cast<int8_t>(y);
}

void func_80098F2C(uint32_t argument1) {
    const uint32_t table = 0x800F7240u;
    for (uint32_t index = 0u; index < 4u; ++index) {
        const uint32_t record = argument1 + index * 0xCu;
        if (static_cast<int8_t>(*reinterpret_cast<volatile uint8_t *>(record + 0xAu)) != 0) {
            continue;
        }
        func_80098D84(record + 2u, record + 3u, *reinterpret_cast<volatile uint8_t *>(table + 8u),
            *reinterpret_cast<volatile uint8_t *>(table + 2u));
        func_80098D84(record + 4u, record + 5u, *reinterpret_cast<volatile uint8_t *>(table + 9u),
            *reinterpret_cast<volatile uint8_t *>(table + 5u));
        const uint8_t bound = *reinterpret_cast<volatile uint8_t *>(table);
        const uint8_t cap = *reinterpret_cast<volatile uint8_t *>(table + 1u);
        volatile uint8_t *first = reinterpret_cast<volatile uint8_t *>(record + 6u);
        if (*first > bound) {
            if (cap < *first) {
                *first = cap;
            }
            *first = static_cast<uint8_t>(*first - bound);
        } else {
            *first = 0u;
        }
        volatile uint8_t *second = reinterpret_cast<volatile uint8_t *>(record + 7u);
        if (*second > bound) {
            if (cap < *second) {
                *second = cap;
            }
            *second = static_cast<uint8_t>(*second - bound);
        } else {
            *second = 0u;
        }
    }
}

// Original 0x800C0F9C: initializes the state record at 0x80204970 from the base pointers at 0x80259734 and 0x80259738 offset by
// argument1 - 0x10000. It calls func_800C198C on the two resulting bases, stores the derived bases at +0xC0 and +0xC8, zeroes about two
// dozen fields, sets +0xEC to -1, clears 0x80259760, and calls func_800C0460 with the two format strings at 0x800F9140 and 0x800F915C.
void func_800C198C(uint32_t argument1, uint32_t argument2);

void func_800C0F9C(uint32_t argument1) {
    const uint32_t base_a = *reinterpret_cast<volatile uint32_t *>(0x80259734u) + 0x28000u;
    const uint32_t base_b = *reinterpret_cast<volatile uint32_t *>(0x80259738u) + (argument1 - 0x10000u);
    func_800C198C(base_a, base_b);
    const uint32_t state = 0x80204970u;
    *reinterpret_cast<volatile uint32_t *>(state + 0xC0u) = base_a + 0x8000u;
    *reinterpret_cast<volatile uint32_t *>(state + 0xC8u) = base_b + 0x8000u;
    *reinterpret_cast<volatile uint32_t *>(state) = 0u;
    *reinterpret_cast<volatile uint32_t *>(state + 0xECu) = 0xFFFFFFFFu;
    *reinterpret_cast<volatile uint32_t *>(0x80259760u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(state + 0xBCu) = base_a;
    *reinterpret_cast<volatile uint32_t *>(state + 0xC4u) = base_b;
    const uint32_t cleared[] = {0x0C, 0x04, 0x08, 0x14, 0x18, 0x10, 0x20, 0x24, 0xB4, 0xB8, 0xA4, 0xA8, 0xAC, 0xD0, 0xB0, 0xD4,
        0xCC, 0x1C, 0xDC, 0xD8, 0x28, 0xE0, 0xE4, 0xE8};
    for (uint32_t offset : cleared) {
        *reinterpret_cast<volatile uint32_t *>(state + offset) = 0u;
    }
    func_800C0460(0x800F9140u, base_b);
    func_800C0460(0x800F915Cu, *reinterpret_cast<volatile uint32_t *>(state + 0xC8u));
}

// Original 0x800A2008: memory-card block read helper. It fetches the control block for argument1, calls func_800A1240 for the status and
// the index, releases the block on failure, runs func_800A14AC and func_8009EB20, copies the halfword at +0x36 of the selected entry into
// the block's +0xBE, clears 0x40 bytes, and calls func_8009ECC0 with the index. Approximate: the memset and the release ordering follow the
// assembly, but the entry offsets were not checked.
int32_t __CARDGetControlBlock(uint32_t argument1, void **argument2);
int32_t __CARDPutControlBlock(void *argument1, int32_t argument2);
int32_t func_800A1240(uint32_t argument1, uint32_t argument2, uint32_t *argument3);
int32_t func_800A14AC(uint32_t argument1, uint32_t argument2);
void func_8009EB20(uint32_t argument1);

int32_t func_800A2008(uint32_t argument1, uint32_t argument2, uint32_t argument3) {
    void *block = nullptr;
    if (__CARDGetControlBlock(argument1, &block) < 0) {
        return -1;
    }
    uint32_t index = 0u;
    const int32_t status = func_800A1240(reinterpret_cast<uint32_t>(block), argument2, &index);
    if (status < 0) {
        __CARDPutControlBlock(block, 0);
        return status;
    }
    if (func_800A14AC(reinterpret_cast<uint32_t>(block), index) != 0) {
        __CARDPutControlBlock(block, -1);
        return 0;
    }
    func_8009EB20(reinterpret_cast<uint32_t>(block));
    uint8_t *words = static_cast<uint8_t *>(block);
    *reinterpret_cast<volatile uint16_t *>(words + 0xBEu) = *reinterpret_cast<volatile uint16_t *>(words + (index << 6) + 0x36u);
    memset(block, 0xFF, 0x40u);
    *reinterpret_cast<volatile uint32_t *>(words + 0xD0u) = argument3 != 0u ? argument3 : 0x8009D480u;
    const int32_t result = func_8009ECC0(argument1, index);
    if (result < 0) {
        __CARDPutControlBlock(block, result);
        return result;
    }
    return result;
}

// Original 0x800A2310: memory-card entry copy. Rejects argument2 outside 0..0x7E with -128. Otherwise it fetches the control block, runs
// func_8009EB20, computes the entry at block + (argument2 << 6), and calls func_800A114C. On success it copies the entry's fields into
// argument3 (a 4-byte word, a 2-byte word, a 0x20-byte run multiplied by the block's +0xC, a word from +0x28, a byte from +7, a word from
// +0x2C, two halfwords from +0x30 and +0x32, and a word from +0x3C), runs func_800A2118, and releases the block. Approximate.
int32_t func_8009EB20(uint32_t argument1);
int32_t func_800A114C(uint32_t argument1, uint32_t argument2);
void func_800A2118(uint32_t argument1);

int32_t func_800A2310(uint32_t argument1, int32_t argument2, uint32_t argument3) {
    (void)argument1;
    if (argument2 < 0 || argument2 >= 0x7F) {
        return -128;
    }
    void *block = nullptr;
    if (__CARDGetControlBlock(argument1, &block) < 0) {
        return -128;
    }
    const uint32_t blockBase = static_cast<uint32_t>(func_8009EB20(reinterpret_cast<uint32_t>(block)));
    const uint32_t entry = blockBase + (static_cast<uint32_t>(argument2) << 6);
    const int32_t status = func_800A114C(reinterpret_cast<uint32_t>(block), entry);
    if (status >= 0) {
        volatile uint8_t *dst = reinterpret_cast<volatile uint8_t *>(argument3);
        const uint8_t *source = reinterpret_cast<const uint8_t *>(entry);
        for (uint32_t i = 0u; i < 4u; ++i) dst[0x28 + i] = source[i];
        for (uint32_t i = 0u; i < 2u; ++i) dst[0x2C + i] = source[4 + i];
        *reinterpret_cast<volatile uint32_t *>(argument3 + 0x24u) = *reinterpret_cast<volatile uint32_t *>(entry + 0x28u);
        dst[0x2E] = *reinterpret_cast<volatile uint8_t *>(entry + 7u);
        *reinterpret_cast<volatile uint32_t *>(argument3 + 0x30u) = *reinterpret_cast<volatile uint32_t *>(entry + 0x2Cu);
        *reinterpret_cast<volatile uint16_t *>(argument3 + 0x34u) = *reinterpret_cast<volatile uint16_t *>(entry + 0x30u);
        *reinterpret_cast<volatile uint16_t *>(argument3 + 0x36u) = *reinterpret_cast<volatile uint16_t *>(entry + 0x32u);
        *reinterpret_cast<volatile uint32_t *>(argument3 + 0x38u) = *reinterpret_cast<volatile uint32_t *>(entry + 0x3Cu);
        func_800A2118(entry);
    }
    __CARDPutControlBlock(block, status);
    return status;
}

// Original 0x800C2694: registers the object at argument1 in the table at 0x80204C9C (count at 0x80259788, entries of 12 bytes) through
// func_800C880C with the callback func_800C2ED8, then runs func_800C2CD4 and clears the object's word at +0 and the matching slot of the
// index table at 0x80204A64. Approximate: the table index search follows the assembly.
void func_800C880C(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4);
void func_800C2CD4(void);
void func_800C2ED8(void);

void func_800C2694(uint32_t argument1) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u) {
        return;
    }
    func_800C03A8(0x800F94D4u);
    if (argument1 == 0u || *reinterpret_cast<volatile uint32_t *>(argument1) == 0u) {
        return;
    }
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(0x80259788u);
    const uint32_t table = 0x80204C9Cu;
    const uint32_t entry = table + count * 0xCu;
    *reinterpret_cast<volatile uint32_t *>(entry) = 1u;
    *reinterpret_cast<volatile uint32_t *>(entry + 4u) = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x30u);
    *reinterpret_cast<volatile uint32_t *>(entry + 8u) = *reinterpret_cast<volatile uint32_t *>(argument1 + 0x34u);
    *reinterpret_cast<volatile uint32_t *>(0x80259788u) = count + 1u;
    func_800C880C(table, count + 1u, 0xCu, 0x800C2ED8u);
    func_800C2CD4();
    *reinterpret_cast<volatile uint32_t *>(argument1) = 0u;
    uint32_t slot = 0u;
    for (; slot < 0x1Fu; ++slot) {
        if (*reinterpret_cast<volatile uint32_t *>(0x80204A60u + slot * 8u) == argument1) {
            break;
        }
    }
    if (slot < 0x1Fu) {
        *reinterpret_cast<volatile uint32_t *>(0x80204A60u + slot * 8u) = 0u;
        *reinterpret_cast<volatile uint32_t *>(0x80204A64u + slot * 8u) = 0xFFFFFFFFu;
    }
}

// Original 0x8008BAA4: interrupt and reset setup. It disables interrupts, clears the halfwords at 0xCC004010, 0xCC004020 and 0xCC004028,
// masks 0xF0000000, installs func_8008B920 as the handler for sources 0 to 4, registers the reset function at 0x80185358, invalidates a
// range when the word at 0x800000F0 falls in the expected window, calls func_8008BA8C with the table at 0x8008B98C or 0x8008BA0C, unmasks
// 0x800000, and restores interrupts. Approximate.
void OSRegisterResetFunction(uint32_t argument1);
void __OSSetInterruptHandler(uint32_t argument1, uint32_t argument2);
void __OSUnmaskInterrupts(uint32_t argument1);
void DCInvalidateRange(uint32_t argument1, uint32_t argument2);
void func_8008BA8C(uint32_t argument1);
void OSRestoreInterrupts(uint32_t argument1);

uint32_t func_8008BAA4(uint32_t argument1) {
    const uint32_t level = OSDisableInterrupts();
    const uint32_t mmio = 0xCC004000u;
    *reinterpret_cast<volatile uint16_t *>(mmio + 0x20u) = 0u;
    *reinterpret_cast<volatile uint16_t *>(mmio + 0x10u) = 0xFFu;
    __OSMaskInterrupts(0xF0000000u);
    for (uint32_t source = 0u; source <= 4u; ++source) {
        __OSSetInterruptHandler(source, 0x8008B920u);
    }
    OSRegisterResetFunction(0x80185358u);
    const uint32_t reset_word = *reinterpret_cast<volatile uint32_t *>(0x800000F0u);
    const uint32_t size_word = *reinterpret_cast<volatile uint32_t *>(0x80000028u);
    if (reset_word < size_word && (reset_word + 0xFE800000u) == 0u) {
        DCInvalidateRange(0x81800000u, 0x180u);
        *reinterpret_cast<volatile uint16_t *>(mmio + 0x28u) = 2u;
    }
    if (*reinterpret_cast<volatile uint32_t *>(0x800000F0u) > 0x180u) {
        if (*reinterpret_cast<volatile uint32_t *>(0x800000F0u) <= 0x300u) {
            func_8008BA8C(0x8008BA0Cu);
        }
    } else {
        func_8008BA8C(0x8008B98Cu);
    }
    __OSUnmaskInterrupts(0x800u);
    OSRestoreInterrupts(level);
    return argument1;
}

// Original 0x8008C3EC: reads the EXI block at argument2 into argument3 when the 0x80090314 claim succeeds. It selects channel 0 with
// EXISelect, builds the command 0xA0000000 | 0x100 | (argument2 << 6) for the block, sends it through func_8008EFEC, func_8008F3D4,
// EXIImmEx, EXIDeselect and EXIUnlock, and returns whether every step succeeded. Approximate.
uint32_t func_80090314(uint32_t argument1, uint32_t argument2, uint32_t argument3);
int32_t EXISelect(uint32_t argument1, uint32_t argument2, uint32_t argument3);
void EXIUnlock(uint32_t argument1);
int32_t EXIImmEx(uint32_t argument1, void *buffer, uint32_t size, uint32_t mode);

uint32_t func_8008C3EC(uint32_t argument1, uint32_t argument2, uint32_t argument3) {
    if (func_80090314(0u, 1u, 0x8008C38Cu) == 0u) {
        return 0u;
    }
    if (EXISelect(0u, 1u, 3u) == 0) {
        EXIUnlock(0u);
        return 0u;
    }
    uint32_t command = ((argument2 << 6) + 0x100u) | 0xA0000000u;
    uint32_t failed = func_8008EFEC(0u, reinterpret_cast<uint32_t>(&command), 4u, 1u, 0u) == 0u ? 1u : 0u;
    failed |= func_8008F3D4(0u) == 0u ? 1u : 0u;
    failed |= EXIImmEx(0u, reinterpret_cast<void *>(argument1), argument3, 1u) == 0 ? 1u : 0u;
    failed |= EXIDeselect(0u) == 0 ? 1u : 0u;
    EXIUnlock(0u);
    return failed == 0u ? 1u : 0u;
}

// Original 0x800A1390: memory-card slot search. Writes -1 to *argument3, fetches the control block for argument1, and scans up to 0x7F
// entries of 0x40 bytes with func_800A0F84 and func_800A0F1C for a match on argument2. On success it stores the channel, the entry index,
// zero, and the halfword at +0x36 of the entry at argument3. Returns the search status (-3, -4, or -6 on failure). Approximate.
int32_t func_800A0F84(uint32_t argument1, uint32_t argument2);
int32_t func_800A0F1C(uint32_t argument1, uint32_t argument2);

int32_t func_800A1390(uint32_t argument1, uint32_t argument2, uint32_t *argument3) {
    *argument3 = 0xFFFFFFFFu;
    void *block = nullptr;
    const int32_t fetched = __CARDGetControlBlock(argument1, &block);
    if (fetched < 0) {
        return fetched;
    }
    uint32_t *words = static_cast<uint32_t *>(block);
    int32_t status = 0;
    uint32_t found = 0u;
    if (words[0] == 0u) {
        status = -3;
    } else {
        const uint32_t base = static_cast<uint32_t>(func_8009EB20(reinterpret_cast<uint32_t>(block)));
        status = -4;
        for (uint32_t index = 0u; index < 0x7Fu; ++index) {
            const uint32_t slot = base + index * 0x40u;
            if (func_800A0F84(reinterpret_cast<uint32_t>(block), slot) < 0) {
                continue;
            }
            if (func_800A0F1C(slot, argument2) != 0) {
                found = index;
                status = 0;
                break;
            }
        }
    }
    if (status >= 0) {
        const uint32_t entry = static_cast<uint32_t>(func_8009EB20(reinterpret_cast<uint32_t>(block))) + (found << 6);
        const uint16_t value = *reinterpret_cast<volatile uint16_t *>(entry + 0x36u);
        if (value >= 5u && value < *reinterpret_cast<volatile uint16_t *>(reinterpret_cast<uintptr_t>(block) + 0x10u)) {
            argument3[0] = argument1;
            argument3[1] = found;
            argument3[2] = 0u;
            *reinterpret_cast<volatile uint16_t *>(&argument3[4]) = value;
        } else {
            status = -6;
        }
    }
    return status;
}

// Original 0x8009E0C4: memory-card command 0xF2 for channel argument1. It fills the card record with the command bytes from the word at
// +0xB0, sets the transfer lengths 5 and 1 and mode 3, and runs func_8009DDDC. Then it sends the 5-byte command with EXIImmEx, and on
// success runs func_8008F2E8 on the record. It deselects and unlocks the channel and returns -3 on failure. Returns 0 on success.
int32_t func_8009DDDC(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4);
uint32_t func_8008F2E8(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4, uint32_t argument5);

int32_t func_8009E0C4(uint32_t argument1, uint32_t argument2) {
    uint8_t *record = __CARDBlock + argument1 * 0x110u;
    record[0x94] = 0xF2u;
    const uint32_t word = *reinterpret_cast<volatile uint32_t *>(record + 0xB0u);
    record[0x95] = static_cast<uint8_t>((word >> 17) & 0x1Fu);
    record[0x96] = static_cast<uint8_t>((word >> 9) & 0xFFu);
    record[0x97] = static_cast<uint8_t>((word >> 7) & 0x3u);
    record[0x98] = static_cast<uint8_t>(word & 0x7Fu);
    *reinterpret_cast<volatile uint32_t *>(record + 0xA0u) = 5u;
    *reinterpret_cast<volatile uint32_t *>(record + 0xA4u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(record + 0xA8u) = 3u;
    const int32_t prepared = func_8009DDDC(argument1, 0u, 0u, 0u);
    if (prepared == -1) {
        return 0;
    }
    if (prepared < 0) {
        return prepared;
    }
    if (EXIImmEx(argument1, record + 0x94, *reinterpret_cast<volatile uint32_t *>(record + 0xA0u), 1u) != 0) {
        const uint32_t sent = func_8008F2E8(argument1, 0u, 0x80u, *reinterpret_cast<volatile uint32_t *>(record + 0xB4u),
            reinterpret_cast<uint32_t>(0x8009D674u));
        if (sent != 0u) {
            return 0;
        }
    }
    *reinterpret_cast<volatile uint32_t *>(record + 0xCCu) = 0u;
    EXIDeselect(argument1);
    EXIUnlock(argument1);
    return -3;
}

// Original 0x8007EB64: restores the floating-point register file from the context record at argument1. It loads paired-single values
// through psq_l and sets FPSCR with mtfsf, which have no C++ equivalent. Approximate: kept as an empty function.
void func_8007EB64(uint32_t argument1) {
    (void)argument1;
}

// Original 0x800C1D04: per-frame update of the state record at 0x80204970. It handles the +0x20 and +0x24 pair, decrements the counter at
// +0xCC when the table slot is empty, calls func_800C1E2C when that happens, and then runs func_800C22B8, func_800C22E4 and func_800C1BCC
// on the two sub-records at +0xB4 and +0xB8 when +8 is set and +0xC is clear. Approximate.
void func_800C1E2C(void);
void func_800C22B8(uint32_t argument1, uint32_t argument2);
void func_800C22E4(uint32_t argument1, uint32_t argument2);
void func_800C1BCC(void);

void func_800C1D04(void) {
    const uint32_t state = 0x80204970u;
    if (*reinterpret_cast<volatile uint32_t *>(state + 4u) == 0u) {
        return;
    }
    if (*reinterpret_cast<volatile uint32_t *>(state + 0x20u) == 0u) {
        if (*reinterpret_cast<volatile uint32_t *>(state + 0x10u) == 0u) {
            uint32_t counter = *reinterpret_cast<volatile uint32_t *>(state + 0xCCu);
            if (counter != 0u) {
                const uint32_t index = *reinterpret_cast<volatile uint32_t *>(state + 0xD0u);
                if (*reinterpret_cast<volatile uint32_t *>(state + 0x14u + index * 4u) == 0u) {
                    counter -= 1u;
                    *reinterpret_cast<volatile uint32_t *>(state + 0xCCu) = counter;
                    func_800C1E2C();
                    goto tail;
                }
                *reinterpret_cast<volatile uint32_t *>(state + 0xCCu) = counter;
            }
        }
    } else {
        if (*reinterpret_cast<volatile uint32_t *>(state + 0x10u) != 0u || *reinterpret_cast<volatile uint32_t *>(state + 0x24u) != 0u) {
            return;
        }
        *reinterpret_cast<volatile uint32_t *>(state + 0x20u) = 0u;
        *reinterpret_cast<volatile uint32_t *>(state + 0x24u) = 1u;
        func_800C15E8();
        return;
    }
tail:
    if (*reinterpret_cast<volatile uint32_t *>(state + 8u) == 0u || *reinterpret_cast<volatile uint32_t *>(state + 0xCu) != 0u) {
        return;
    }
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(state + 0xB4u);
    const uint32_t offset = *reinterpret_cast<volatile uint32_t *>(state + 0xE4u) >> 1;
    func_800C22B8(*reinterpret_cast<volatile uint32_t *>(first + 4u), *reinterpret_cast<volatile uint32_t *>(state + 0xC4u) + 0x4000u);
    func_800C22E4(*reinterpret_cast<volatile uint32_t *>(first + 4u), *reinterpret_cast<volatile uint32_t *>(state + 0xC4u) + offset);
    const uint32_t second = *reinterpret_cast<volatile uint32_t *>(state + 0xB8u);
    func_800C22B8(*reinterpret_cast<volatile uint32_t *>(second + 4u), *reinterpret_cast<volatile uint32_t *>(state + 0xC8u) + 0x4000u);
    func_800C22E4(*reinterpret_cast<volatile uint32_t *>(second + 4u), *reinterpret_cast<volatile uint32_t *>(state + 0xC8u) + offset);
    func_800C1BCC();
}

// Original 0x8009DF90: memory-card command 0x52 for channel argument1, the same shape as func_8009E0C4 with a 6-byte header, a 0x200 offset
// on the data transfer and a func_8008F2E8 claim on the second block. Returns 0 on success and -3 when the transfers fail.
int32_t func_8009DF90(uint32_t argument1) {
    uint8_t *record = __CARDBlock + argument1 * 0x110u;
    record[0x94] = 0x52u;
    const uint32_t word = *reinterpret_cast<volatile uint32_t *>(record + 0xB0u);
    record[0x95] = static_cast<uint8_t>((word >> 17) & 0x1Fu);
    record[0x96] = static_cast<uint8_t>((word >> 9) & 0xFFu);
    record[0x97] = static_cast<uint8_t>((word >> 7) & 0x3u);
    record[0x98] = static_cast<uint8_t>(word & 0x7Fu);
    *reinterpret_cast<volatile uint32_t *>(record + 0xA0u) = 6u;
    *reinterpret_cast<volatile uint32_t *>(record + 0xA4u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(record + 0xA8u) = 0u;
    const int32_t prepared = func_8009DDDC(argument1, 0u, 0u, 0u);
    if (prepared == -1) {
        return 0;
    }
    if (prepared < 0) {
        return prepared;
    }
    if (EXIImmEx(argument1, record + 0x94, *reinterpret_cast<volatile uint32_t *>(record + 0xA0u), 1u) != 0) {
        const uint32_t header = *reinterpret_cast<volatile uint32_t *>(record + 0x80u) + 0x200u;
        if (EXIImmEx(argument1, reinterpret_cast<void *>(header), *reinterpret_cast<volatile uint32_t *>(record + 0x14u), 1u) != 0) {
            if (func_8008F2E8(argument1, 0u, 0x200u, *reinterpret_cast<volatile uint32_t *>(record + 0xB4u),
                    reinterpret_cast<uint32_t>(0x8009D674u)) != 0u) {
                return 0;
            }
        }
    }
    *reinterpret_cast<volatile uint32_t *>(record + 0xC8u) = 0u;
    EXIDeselect(argument1);
    EXIUnlock(argument1);
    return -3;
}

// Original 0x800C42A0: finds the index for argument1 with func_800C4C84, scans the 0x5C-based table at 0x8020741C and the 0xF0-stride
// block at 0x80209220 for a matching slot, and when a slot is free it records it and calls func_800C4E58, func_800C4CF0 and func_800C6C00.
// Logs through func_800C03A8 when the flag at 0x80259730 is set. Approximate: the scan follows the assembly but the table field meanings were not checked.
int32_t func_800C4C84(uint32_t argument1);
void func_800C4E58(uint32_t argument1);
void func_800C4CF0(uint32_t argument1);
void func_800C6C00(uint32_t argument1);

void func_800C42A0(uint32_t argument1) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u) {
        return;
    }
    func_800C03A8(0x800F97C0u);
    const int32_t index = func_800C4C84(argument1);
    if (index < 0) {
        return;
    }
    const uint32_t table = 0x8020741Cu + static_cast<uint32_t>(index) * 0x64u;
    if (*reinterpret_cast<volatile uint32_t *>(table + 0x5Cu) == 0u) {
        return;
    }
    const uint32_t slot = *reinterpret_cast<volatile uint32_t *>(table);
    if (*reinterpret_cast<volatile uint32_t *>(0x80208D1Cu + slot * 4u) == 0u) {
        return;
    }
    const uint32_t pool = 0x80209220u;
    int32_t free_index = -1;
    uint32_t cursor = 0u;
    for (uint32_t probe = 0u; probe < 0x1Fu; ++probe) {
        if (*reinterpret_cast<volatile uint32_t *>(pool + cursor) == 0u) {
            if (free_index < 0) {
                free_index = static_cast<int32_t>(probe);
            }
        }
        cursor += 0xF0u;
    }
    func_800C4E58(argument1);
    func_800C4CF0(argument1);
    if (free_index >= 0) {
        func_800C6C00(0x8020921Cu + static_cast<uint32_t>(free_index) * 0xF0u);
    }
}

// Original 0x800A14AC: returns 0. The span stops before the next routine at 0x800A14B4.
int32_t func_800A14AC(uint32_t argument1, uint32_t argument2) {
    (void)argument1;
    (void)argument2;
    return 0;
}

// Original 0x800A3998: memory-card write setup. Returns -3 when the channel's block word is zero. Otherwise it stores the sizes and
// callback fields into the channel record (+0xD4, +0xAC, +0xB0, +0xB4) and starts the transfer with func_8009DF90. Approximate.
int32_t func_800A3998(uint32_t argument1, uint32_t argument2, uint32_t argument3, uint32_t argument4, uint32_t argument5) {
    uint8_t *record = __CARDBlock + argument1 * 0x110u;
    if (*reinterpret_cast<volatile uint32_t *>(record) == 0u) {
        return -3;
    }
    *reinterpret_cast<volatile uint32_t *>(record + 0xD4u) = argument5;
    *reinterpret_cast<volatile uint32_t *>(record + 0xACu) = argument3 >> 9;
    *reinterpret_cast<volatile uint32_t *>(record + 0xB0u) = argument2;
    *reinterpret_cast<volatile uint32_t *>(record + 0xB4u) = argument4;
    return func_8009DF90(argument1);
}

// Original 0x80086604: double-precision natural logarithm with frexp-style exponent splitting. Zero maps to the constant at 0x800F6FE0,
// negative values to the constant at 0x800F6FE8 with a division, and NaN or infinity doubles the input. Approximate: the C library log is
// used in place of the polynomial evaluation.
double log(double value);

double func_80086604(double argument1) {
    if (argument1 == 0.0) {
        return *reinterpret_cast<volatile double *>(0x800F6FE0u);
    }
    if (argument1 < 0.0) {
        return 0.0 / *reinterpret_cast<volatile double *>(0x800F6FE8u);
    }
    if (argument1 > 1.7976931348623157e308) {
        return argument1 + argument1;
    }
    return log(argument1);
}

// Original 0x800ACFA8: pool allocator. It takes a unit size (argument1) and a count pointer (argument2). It first tries to carve the request
// from the linear pool between 0x802596D8 (current) and 0x802596DC (end), then falls back to the 0x80188344 free list of 8-byte cells with
// the function at 0x800C6F38 to refill. Approximate: the free list and refill paths follow the assembly; the cell layout is not checked.
uint32_t func_800C6F38(uint32_t argument1);

void func_800ACFA8(uint32_t argument1, uint32_t *argument2) {
    const uint32_t request = *argument2 * argument1;
    volatile uint32_t *current = reinterpret_cast<volatile uint32_t *>(0x802596D8u);
    volatile uint32_t *end = reinterpret_cast<volatile uint32_t *>(0x802596DCu);
    if (*end - *current >= request) {
        *current += request;
        return;
    }
    if (*current >= argument1) {
        *argument2 = *current / argument1;
        *current += *argument2 * argument1;
        return;
    }
    *current = func_800C6F38(request);
}

// Original 0x800BB0A0: releases the record at index argument1 from the pool at 0x801F7D64. When its word at +0 is nonzero and its +0xDC
// is not -1 it updates the slot counters and copies the last record over this one (0x18-byte chunks), then copies the tail record and
// memcpy's the payload. Approximate: the 0xE8-byte record stride and the slot counter writes follow the assembly.
void *memcpy(void *destination, const void *source, uint32_t size);

void func_800BB0A0(uint32_t argument1) {
    const uint32_t pool = 0x801F7D64u;
    if (argument1 >= *reinterpret_cast<volatile uint32_t *>(pool + 0x28u)) {
        return;
    }
    const uint32_t base = *reinterpret_cast<volatile uint32_t *>(pool + 0x10u);
    const uint32_t entry = base + argument1 * 0xE8u;
    if (*reinterpret_cast<volatile uint32_t *>(entry) == 0u) {
        return;
    }
    if (*reinterpret_cast<volatile int32_t *>(entry + 0xDCu) != -1) {
        const uint32_t table = *reinterpret_cast<volatile uint32_t *>(pool + 0x38u) +
            (static_cast<uint32_t>(*reinterpret_cast<volatile int32_t *>(entry + 0xDCu)) << 5);
        const uint32_t used = *reinterpret_cast<volatile uint32_t *>(entry);
        *reinterpret_cast<volatile uint32_t *>(table + 0x1Cu) = *reinterpret_cast<volatile uint32_t *>(table + 0x1Cu) - used;
        *reinterpret_cast<volatile uint32_t *>(table + 0x14u) += 1u;
    }
    *reinterpret_cast<volatile uint32_t *>(entry + 0xDCu) = 0xFFFFFFFFu;
    const uint32_t last = *reinterpret_cast<volatile uint32_t *>(pool + 0x28u) - 1u;
    *reinterpret_cast<volatile uint32_t *>(pool + 0x28u) = last;
    const uint32_t tail = base + last * 0xE8u;
    for (uint32_t offset = 0u; offset < 0xE8u; offset += 4u) {
        *reinterpret_cast<volatile uint32_t *>(entry + offset) = *reinterpret_cast<volatile uint32_t *>(tail + offset);
    }
    const uint32_t cursor = *reinterpret_cast<volatile uint32_t *>(pool + 0x08u);
    if (cursor != 0u) {
        const uint16_t size = *reinterpret_cast<volatile uint16_t *>(pool + 0xCu);
        memcpy(reinterpret_cast<void *>(cursor + argument1 * size), reinterpret_cast<const void *>(cursor + last * size), size);
    }
}

// Original 0x800BA0BC: GX render-state setup with an optional alpha readback path. It sets the two TEV-stage selectors through func_800B8F04,
// and when the flag at 0x8018896C is set and func_800B82E4(2) is zero it configures the default state (one texgen, the func_800B82F8 TEV
// op, and Z mode 1/3/1). Otherwise it reads the render target size through func_800B65EC, and when the status word from func_800BBCD0 has
// bit 0x100 set it drains the pipeline and reads back each pixel with GXPeekARGB. Partial: the readback loop body and the tail after
// func_80089D50 were not transcribed.
void func_800B8F04(uint32_t argument1);
uint32_t func_800B82E4(uint32_t argument1);
uint32_t func_800B82F8(void);
void GXSetNumTexGens(uint32_t argument1);
void GXSetTevOp(uint32_t argument1, uint32_t argument2);
void GXSetZMode(uint32_t argument1, uint32_t argument2, uint32_t argument3);
uint8_t *func_800B65EC(void);
uint8_t *func_800BBCD0(uint32_t argument1);
void GXDrawDone(void);
void GXPokeAlphaUpdate(uint32_t argument1);
void GXPokeAlphaRead(uint32_t argument1);
void GXPokeDstAlpha(uint32_t argument1, uint32_t argument2);
void GXPeekARGB(uint32_t argument1, uint32_t argument2, uint32_t *argument3);
void func_800A5AD0(uint32_t argument1, uint32_t argument2, uint32_t argument3);

void func_800BA0BC(void) {
    func_800B8F04(2u);
    func_800B8F04(3u);
    if (*reinterpret_cast<volatile uint32_t *>(0x8018896Cu) != 0u && func_800B82E4(2u) != 0u) {
        const uint16_t width = *reinterpret_cast<volatile uint16_t *>(func_800B65EC() + 4u);
        const uint16_t height = *reinterpret_cast<volatile uint16_t *>(func_800B65EC() + 6u);
        const uint16_t status = *reinterpret_cast<volatile uint16_t *>(func_800BBCD0(0u));
        if ((status & 0x100u) != 0u) {
            GXDrawDone();
            const uint32_t pixels = static_cast<uint32_t>(width) * static_cast<uint32_t>(height);
            GXPokeAlphaUpdate(1u);
            GXPokeAlphaRead(2u);
            GXPokeDstAlpha(0u, 0u);
            for (uint32_t y = 0u; y < height; ++y) {
                for (uint32_t x = 0u; x < width; ++x) {
                    uint32_t argb = 0u;
                    GXPeekARGB(x, y, &argb);
                    func_800A5AD0(argb, pixels, 0u);
                }
            }
        }
        return;
    }
    GXSetNumTexGens(1u);
    GXSetTevOp(0u, func_800B82F8());
    GXSetZMode(1u, 3u, 1u);
}

// UNVERIFIED first draft for func_800A0450 (0x800A0450, 416 bytes).
// The assembly is the GameCube CARD mount entry path: it validates channel
// and global card state, reserves the channel block under an interrupt mask,
// initializes work/callback fields, schedules the mount callback, and falls
// through to the synchronous completion helper when the callback list was
// newly armed. OS/CARD services are host callbacks so this draft can later be
// exercised without dereferencing GameCube addresses in a host process.
struct CardMountHostDraft {
    void *context;
    volatile uint8_t *card_blocks; // 2 * 0x110-byte __CARDBlock entries
    volatile uint8_t *system_flags; // original byte at 0x800030E3
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t);
    uint32_t (*channel_status)(void *, int32_t); // func_800904E4
    int32_t (*prepare_work_area)(void *, int32_t, uint32_t); // func_8008F98C
    void (*card_channel_setup)(void *, int32_t, uint32_t); // func_8008F668
    void (*cancel_alarm)(void *, volatile uint8_t *); // receives block + 0xE0
    int32_t (*register_channel_callback)(void *, int32_t, uint32_t, uint32_t);
    int32_t (*mount_complete)(void *, int32_t); // func_8009FF08
};

static uint32_t card_mount_load32(const volatile uint8_t *p) {
    return (uint32_t(p[0]) << 24) | (uint32_t(p[1]) << 16) |
           (uint32_t(p[2]) << 8) | uint32_t(p[3]);
}

static void card_mount_store32(volatile uint8_t *p, uint32_t value) {
    p[0] = uint8_t(value >> 24); p[1] = uint8_t(value >> 16);
    p[2] = uint8_t(value >> 8); p[3] = uint8_t(value);
}

static uint32_t card_mount_result(int32_t value) {
    return static_cast<uint32_t>(value);
}

extern "C" uint32_t CARDMountAsync_FirstDraft(
    int32_t channel, uint32_t work_area, uint32_t detach_callback,
    uint32_t attach_callback, CardMountHostDraft *host) {
    if (channel < 0 || channel >= 2) return card_mount_result(-128);
    if (!host || !host->card_blocks || !host->system_flags ||
        !host->disable_interrupts || !host->restore_interrupts ||
        !host->channel_status || !host->prepare_work_area ||
        !host->card_channel_setup || !host->cancel_alarm ||
        !host->register_channel_callback || !host->mount_complete) {
        return card_mount_result(-3);
    }
    if ((*host->system_flags & 0x80u) != 0u) return card_mount_result(-3);

    volatile uint8_t *block = host->card_blocks + uint32_t(channel) * 0x110u;
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    if (static_cast<int32_t>(card_mount_load32(block + 4u)) != -1) {
        host->restore_interrupts(host->context, interrupt_state);
        return card_mount_result(-1);
    }
    if (card_mount_load32(block) == 0u &&
        (host->channel_status(host->context, channel) & 0x8u) != 0u) {
        host->restore_interrupts(host->context, interrupt_state);
        return card_mount_result(-2);
    }

    card_mount_store32(block + 4u, 0xFFFFFFFFu);
    card_mount_store32(block + 0x80u, work_area);
    card_mount_store32(block + 0xC4u, detach_callback);
    card_mount_store32(block + 0xD0u,
                       attach_callback ? attach_callback : 0x8009D480u);
    card_mount_store32(block + 0xCCu, 0u);

    if (card_mount_load32(block) == 0u &&
        host->prepare_work_area(host->context, channel, 0x8009D484u) == 0) {
        card_mount_store32(block + 4u, 0xFFFFFFFDu);
        host->restore_interrupts(host->context, interrupt_state);
        return card_mount_result(-3);
    }

    card_mount_store32(block + 0x24u, 0u);
    card_mount_store32(block, 1u);
    host->card_channel_setup(host->context, channel, 0u);
    host->cancel_alarm(host->context, block + 0xE0u);
    card_mount_store32(block + 0x84u, 0u);
    card_mount_store32(block + 0x88u, 0u);
    host->restore_interrupts(host->context, interrupt_state);

    card_mount_store32(block + 0xDCu, 0x800A0318u); // __CARDMountCallback
    if (host->register_channel_callback(host->context, channel, 0u,
                                        0x8009D71Cu) == 0) {
        return 0u;
    }
    card_mount_store32(block + 0xDCu, 0u);
    return card_mount_result(host->mount_complete(host->context, channel));
}

// UNVERIFIED first draft for __CARDReadStatus at 0x8009D860 (240 bytes).
// The call sequence and accumulated failure behavior follow the assembly:
// select the channel, exchange the two-byte 0x8300 command, sync, transfer one
// status byte to the caller's buffer, sync again, and deselect. The underlying
// EXI command/transfer helper is supplied by the host because its ABI and DMA
// details are not reconstructed here.
struct CardReadStatusHostDraft {
    void *context;
    int32_t (*select)(void *, int32_t channel, uint32_t device,
                      uint32_t frequency);
    int32_t (*transfer)(void *, int32_t channel, void *buffer,
                        uint32_t size, uint32_t direction, uint32_t flags);
    int32_t (*sync)(void *, int32_t channel);
    int32_t (*deselect)(void *, int32_t channel);
};

extern "C" int32_t CARDReadStatus_FirstDraft(
    int32_t channel, void *status_byte, CardReadStatusHostDraft *host) {
    if (!host || !host->select || !host->transfer || !host->sync ||
        !host->deselect) {
        return -3;
    }
    if (host->select(host->context, channel, 0u, 4u) == 0) return -3;

    uint8_t command[4] = {0x83u, 0u, 0u, 0u};
    uint32_t failed = 0u;
    failed |= host->transfer(host->context, channel, command, 2u, 1u, 0u) == 0;
    failed |= host->sync(host->context, channel) == 0;
    failed |= host->transfer(host->context, channel, status_byte, 1u, 0u, 0u) == 0;
    failed |= host->sync(host->context, channel) == 0;
    failed |= host->deselect(host->context, channel) == 0;
    return failed ? -3 : 0;
}

// UNVERIFIED first draft for OSGetSoundMode at 0x8008CA8C (128 bytes).
// It acquires the SRAM access flag while interrupts are disabled, reads the
// sound-mode bit from the cached SRAM image, then releases the SRAM lock.
// OS/SRAM entry points are injected so this translation does not assume host
// process addresses match the GameCube memory map.
struct OSGetSoundModeHostDraft {
    void *context;
    volatile uint8_t *sram_image; // SRAM cache at 0x801ED6A0
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t);
    void (*unlock_sram)(void *, uint32_t, uint32_t);
};

static uint32_t sram_draft_load32(const volatile uint8_t *p) {
    return (uint32_t(p[0]) << 24) | (uint32_t(p[1]) << 16) |
           (uint32_t(p[2]) << 8) | uint32_t(p[3]);
}

static void sram_draft_store32(volatile uint8_t *p, uint32_t value) {
    p[0] = uint8_t(value >> 24); p[1] = uint8_t(value >> 16);
    p[2] = uint8_t(value >> 8); p[3] = uint8_t(value);
}

extern "C" int32_t OSGetSoundMode_FirstDraft(OSGetSoundModeHostDraft *host) {
    if (!host || !host->sram_image || !host->disable_interrupts ||
        !host->restore_interrupts || !host->unlock_sram) {
        return 0;
    }
    volatile uint8_t *sram = host->sram_image;
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    if (sram_draft_load32(sram + 0x48u) != 0u) {
        host->restore_interrupts(host->context, interrupt_state);
    } else {
        sram_draft_store32(sram + 0x44u, interrupt_state);
        sram_draft_store32(sram + 0x48u, 1u);
    }
    const int32_t mode = (sram[0x13u] & 0x04u) != 0u ? 1 : 0;
    host->unlock_sram(host->context, 0u, 0u);
    return mode;
}

// UNVERIFIED first draft for func_800A1E50 (0x800A1E50, 440 bytes).
// The call pattern resembles an asynchronous CARD file write: validate the
// file handle and aligned range, identify its directory entry, flush the
// caller buffer, install completion state in the channel block, then issue
// command 0xF1 at the file's current offset. The public API name is inferred;
// retain the address-based name until callers confirm it.
int32_t func_800A1804(uint32_t file_info, uint32_t size,
                      uint32_t offset, uint32_t *card_block_out);
int32_t func_800A1018(uint32_t card_block, uint32_t directory_entry);
int32_t __CARDPutControlBlock(void *card_block, int32_t result);
int32_t func_8009E1E0(uint32_t channel, uint32_t card_address);

int32_t CARDWriteAsync_UnverifiedDraft(uint32_t file_info,
                                       uint32_t buffer,
                                       uint32_t size,
                                       uint32_t offset,
                                       uint32_t callback) {
    uint32_t card_block = 0u;
    int32_t result = func_800A1804(file_info, size, offset, &card_block);
    if (result < 0) return result;

    const uint32_t sector_size = *reinterpret_cast<volatile uint32_t *>(card_block + 0x0Cu);
    const uint32_t alignment_mask = sector_size - 1u;
    if ((offset & alignment_mask) != 0u || (size & alignment_mask) != 0u) {
        return __CARDPutControlBlock(reinterpret_cast<void *>(card_block), -128);
    }

    const uint32_t file_index = *reinterpret_cast<volatile uint32_t *>(file_info + 4u);
    const uint32_t directory_entry = static_cast<uint32_t>(func_8009EB20(card_block)) + (file_index << 6);
    result = func_800A1018(card_block, directory_entry);
    if (result < 0) {
        return __CARDPutControlBlock(reinterpret_cast<void *>(card_block), result);
    }

    func_80089D50(buffer, size); // DCFlushRange before the card transfer
    *reinterpret_cast<volatile uint32_t *>(card_block + 0xD0u) =
        callback != 0u ? callback : 0x8009D480u;
    *reinterpret_cast<volatile uint32_t *>(card_block + 0xB4u) = buffer;

    const uint32_t channel = *reinterpret_cast<volatile uint32_t *>(file_info);
    const uint32_t file_offset = *reinterpret_cast<volatile uint16_t *>(file_info + 0x10u);
    const uint32_t card_address = sector_size * file_offset;
    result = func_8009E1E0(channel, card_address);
    if (result < 0) {
        __CARDPutControlBlock(reinterpret_cast<void *>(card_block), result);
    }
    return result;
}

// Original 0x80092598: maps a GX format word to its size class. It returns 8 for bit 0x10 and 0x40 for the 0x47 bits, 0x80 for a nonzero
// low byte, and then tests the upper bits against the constants in the table. Partial: only the first three tests are transcribed.
uint32_t func_80092598(uint32_t argument1) {
    if ((argument1 & 0x10u) != 0u) {
        return 8u;
    }
    if ((argument1 & 0x47u) != 0u) {
        return 0x40u;
    }
    if ((argument1 & 0xFFu) != 0u) {
        return 0x80u;
    }
    return 0x40u;
}

// Original 0x800C5870: when the flag at 0x80259730 is set, looks up the slot with func_800C4C84 and, for a live slot, normalizes the
// argument (f1) by the length from func_800C0EBC with sqrt, then runs func_800C5EA0 and func_800C5A54 on the slot's sub-records at 0x98 strides.
// Approximate: the length and sub-record arguments were transcribed from the assembly without checking the field meanings.
int32_t func_800C4C84(uint32_t argument1);
float func_800C0EBC(float argument1, float argument2, float argument3);
void func_800C5EA0(float argument1, float argument2, float argument3, float argument4);
void func_800C5A54(uint32_t argument1, float argument2, float argument3, float argument4, float argument5);

void func_800C5870(float argument1) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u) {
        return;
    }
    const int32_t slot = func_800C4C84(0u);
    if (slot < 0) {
        return;
    }
    const uint32_t table = 0x8020741Cu + static_cast<uint32_t>(slot) * 0x64u;
    if (*reinterpret_cast<volatile uint32_t *>(table + 0x5Cu) == 0u) {
        return;
    }
    const float floor_value = *reinterpret_cast<volatile float *>(0x800F99D0u);
    const float scale = *reinterpret_cast<volatile float *>(0x800F99D4u);
    const float unit = *reinterpret_cast<volatile float *>(0x800F99D8u);
    *reinterpret_cast<volatile float *>(table + 0x14u) = argument1 * scale;
    *reinterpret_cast<volatile float *>(table + 0x18u) = unit;
    const float length = static_cast<float>(sqrt(static_cast<double>(
        func_800C0EBC(*reinterpret_cast<volatile float *>(table + 0x1Cu), unit, unit))));
    float normalized = length / *reinterpret_cast<volatile float *>(0x8025971Cu);
    if (normalized < floor_value) {
        normalized = floor_value;
    }
    func_800C5EA0(unit, floor_value, normalized, floor_value);
    const uint32_t first = *reinterpret_cast<volatile uint32_t *>(table);
    func_800C5A54(0x80204E1Cu + first * 0x98u, floor_value, normalized, unit, argument1);
    const int32_t second = *reinterpret_cast<volatile int32_t *>(table + 0x4u);
    if (second >= 0) {
        func_800C5A54(0x80204E1Cu + static_cast<uint32_t>(second) * 0x98u, floor_value, normalized, unit, argument1);
    }
}

// Original 0x8009D950: memory-card status command 0x89000000 for channel argument1. Selects the channel, sends the command through
// func_8008EFEC, reads status with func_8008F3D4, deselects, and returns -3 on any failure or 0 on success.
int32_t func_8009D950(uint32_t argument1) {
    if (EXISelect(argument1, 0u, 4u) == 0) {
        return -3;
    }
    const uint32_t command = 0x89000000u;
    uint32_t failed = func_8008EFEC(argument1, reinterpret_cast<uint32_t>(&command), 1u, 1u, 0u) == 0u ? 1u : 0u;
    failed |= func_8008F3D4(argument1) == 0u ? 1u : 0u;
    failed |= EXIDeselect(argument1) == 0 ? 1u : 0u;
    return failed != 0u ? -3 : 0;
}

// Original 0x800B61F0: picks the GX display table for the current TV format from VIGetTvFormat (NTSC, PAL, MPAL or EURGB60) and stores it at
// 0x80188760, panicking on unknown formats. When argument1 is zero it selects the table at 0x80188774. It then sizes two buffers from the
// selected table, allocates them with func_800B61C4, zeroes them, flushes them with func_80089D50, and stores the size at 0x801887B0.
// Approximate: the buffer sizes were transcribed from the table fields without checking them.
uint32_t VIGetTvFormat(void);
void OSPanic(const char *file, int line, const char *format, ...);
uint32_t func_800B61C4(uint32_t argument1);
void func_80089D50(uint32_t argument1, uint32_t argument2);

extern const uint8_t GXNtsc480IntDf[];
extern const uint8_t GXPal528IntDf[];
extern const uint8_t GXEurgb60Hz480IntDf[];
extern const uint8_t GXMpal480IntDf[];

void func_800B61F0(uint32_t argument1) {
    switch (VIGetTvFormat()) {
    case 1u:
        *reinterpret_cast<volatile uint32_t *>(0x80188760u) = reinterpret_cast<uint32_t>(GXPal528IntDf);
        break;
    case 0u:
        *reinterpret_cast<volatile uint32_t *>(0x80188760u) = reinterpret_cast<uint32_t>(GXNtsc480IntDf);
        break;
    case 2u:
        *reinterpret_cast<volatile uint32_t *>(0x80188760u) = reinterpret_cast<uint32_t>(GXMpal480IntDf);
        break;
    case 5u:
        *reinterpret_cast<volatile uint32_t *>(0x80188760u) = reinterpret_cast<uint32_t>(GXEurgb60Hz480IntDf);
        break;
    default:
        OSPanic(nullptr, 0xA3, nullptr);
        break;
    }
    if (argument1 == 0u) {
        *reinterpret_cast<volatile uint32_t *>(0x80188760u) = 0x80188774u;
    }
    const uint32_t table = *reinterpret_cast<volatile uint32_t *>(0x80188760u);
    const uint32_t size = ((*reinterpret_cast<volatile uint16_t *>(table + 4u) + 0xFu) & 0xFFF0u) *
        *reinterpret_cast<volatile uint16_t *>(table + 8u) * 2u;
    const uint32_t first = func_800B61C4(size);
    const uint32_t second = func_800B61C4(size);
    memset(reinterpret_cast<void *>(first), 0, size);
    memset(reinterpret_cast<void *>(second), 0, size);
    func_80089D50(first, size);
    func_80089D50(second, size);
    *reinterpret_cast<volatile uint32_t *>(0x801887B0u) = argument1;
}

// Original 0x800ACA90: sine-style wrapper. For |x| <= pi/4 it calls func_800ACB10 with quadrant 1 and the value x. For |x| beyond
// that and finite, it reduces the value through func_80081760, derives the quadrant from its result, and calls func_800ACB10.
// Infinite and NaN inputs return x - x. The constant at 0x802596B4 is read from the DOL.
float func_800ACB10(int32_t argument1, float argument2, float argument3);
int32_t func_80081760(float *output);

float func_800ACA90(float argument1) {
    const float constant = *reinterpret_cast<volatile float *>(0x802596B4u);
    union {
        float value;
        uint32_t bits;
    } converter;
    converter.value = argument1;
    const uint32_t magnitude = converter.bits & 0x7FFFFFFFu;
    if (magnitude <= 0x3F490FDAu) {
        return func_800ACB10(1, argument1, constant);
    }
    if (magnitude > 0x7F7FFFFFu) {
        return argument1 - argument1;
    }
    float reduced[2];
    const int32_t quadrant = func_80081760(reduced);
    const int32_t selector = 1 - ((quadrant << 1) & 2);
    return func_800ACB10(selector, reduced[0], reduced[1]);
}

// FIRST DRAFT from 0x800B42EC (512 bytes). Builds the interface-texture
// descriptor consumed by func_800B40C4: resolve the selected image-format
// record, normalize the four crop coordinates by its U/V tile dimensions,
// optionally expand the supplied four color components, then queue the quad.
// The record and exponent fields are transcribed from the DOL access pattern;
// their semantic names and edge-case PPC float rounding remain unconfirmed.
struct TJInterfaceTextureQuadDraft {
    uint32_t image;
    uint16_t format;
    uint16_t reserved;
    float uv[4];
};

void func_800B40C4(uint32_t descriptor, uint32_t colours,
                   float x0, float y0, float x1, float y1);

void func_800B42EC(uint32_t input, uint32_t colours,
                   float x0, float y0, float x1, float y1) {
    TJInterfaceTextureQuadDraft quad;
    quad.image = effect_word(input);
    quad.format = *reinterpret_cast<volatile uint16_t *>(input + 4u);
    quad.reserved = 0u;

    if (quad.image == 0u) {
        return;
    }

    uint32_t u_exponent = 0u;
    uint32_t v_exponent = 0u;
    if (quad.format == 0xFFFFu) {
        // The assembly's sentinel branch initializes both powers to one.
        u_exponent = 0u;
        v_exponent = 0u;
    } else {
        const uint32_t image_metadata = effect_word(quad.image + 0x20u);
        if (image_metadata == 0u) {
            return;
        }
        const uint32_t format_table = effect_word(quad.image + 0x10u);
        const uint32_t record_index = effect_word(
            format_table + static_cast<uint32_t>(quad.format) * 8u + 4u);
        const uint32_t record = effect_word(image_metadata + record_index * 12u);
        u_exponent = *reinterpret_cast<volatile uint8_t *>(record + 0x24u);
        v_exponent = *reinterpret_cast<volatile uint8_t *>(record + 0x25u);
    }

    // PowerPC slw uses the low five bits of its shift count. The recovered
    // image records are expected to use small exponents; retain that behavior
    // without invoking undefined C++ shifts for malformed records.
    const uint32_t u_tiles = 1u << (u_exponent & 31u);
    const uint32_t v_tiles = 1u << (v_exponent & 31u);
    const float uv_scale = *reinterpret_cast<volatile float *>(0x800F7D60u);
    const float u_scale = uv_scale / static_cast<float>(u_tiles);
    const float v_scale = uv_scale / static_cast<float>(v_tiles);
    const uint16_t u0 = *reinterpret_cast<volatile uint16_t *>(input + 6u);
    const uint16_t v0 = *reinterpret_cast<volatile uint16_t *>(input + 8u);
    const uint16_t u1 = *reinterpret_cast<volatile uint16_t *>(input + 0xAu);
    const uint16_t v1 = *reinterpret_cast<volatile uint16_t *>(input + 0xCu);
    quad.uv[0] = static_cast<float>(u0) * u_scale;
    quad.uv[1] = static_cast<float>(v0) * v_scale;
    quad.uv[2] = static_cast<float>(u1) * u_scale;
    quad.uv[3] = static_cast<float>(v1) * v_scale;

    uint32_t expanded_colours[4];
    if (colours != 0u) {
        for (uint32_t i = 0u; i < 4u; ++i) {
            const uint8_t component = *reinterpret_cast<volatile uint8_t *>(
                colours + i * 4u + 3u);
            expanded_colours[i] = component <= 0x7Eu
                ? static_cast<uint32_t>(component) * 2u : 0xFFu;
        }
        colours = reinterpret_cast<uint32_t>(expanded_colours);
    }

    func_800B40C4(reinterpret_cast<uint32_t>(&quad), colours,
                  x0, y0, x1, y1);
}

// FIRST DRAFT from 0x800AE7A8 (412 bytes). Walks the format's sentinel-terminated
// component table to determine a source-record stride, remaps each source
// record through a lookup table, clears selected six-byte output records,
// flushes both affected ranges, and clears 0xFF entries in the lookup map.
// The resource fields are left as literal offsets because their type names
// and the exact meaning of the packed count/index fields are not recovered.
uint32_t func_800AE7A8(uint32_t owner, uint32_t resource) {
    const uint16_t threshold =
        *reinterpret_cast<volatile uint16_t *>(owner + 0x30u);
    const uint32_t root = effect_word(resource);
    const uint32_t component_table = effect_word(root + 0x0Cu);

    uint32_t format_slot = 1u;
    do {
        format_slot = (format_slot + 1u) & 0xFFu;
    } while (effect_word(component_table + format_slot * 8u) != 0xFFu);

    const uint32_t source_buffer = effect_word(root);
    const uint32_t output_header = effect_word(root + 8u);
    const uint16_t record_count =
        *reinterpret_cast<volatile uint16_t *>(source_buffer + 1u);
    const uint8_t map_length =
        *reinterpret_cast<volatile uint8_t *>(resource + 0x15u);
    const uint32_t remap = effect_word(
        component_table + format_slot * 8u + 0x1Cu);

    uint32_t source_stride = 0u;
    const uint32_t component_modes = effect_word(component_table);
    if (component_modes != 0xFFu) {
        for (uint32_t i = 0u;; ++i) {
            const uint32_t entry = component_modes + i * 8u;
            if (effect_word(entry) == 0xFFu) {
                break;
            }
            uint32_t component_width = effect_word(entry + 4u);
            if (effect_word(entry) == 0u) {
                component_width = 2u;
            }
            source_stride += component_width == 2u ? 1u : 2u;
        }
    }

    const uint32_t output_records = effect_word(output_header + 0x0Cu);
    const uint16_t output_capacity =
        *reinterpret_cast<volatile uint16_t *>(output_header + 0x0Au);
    uint32_t invalidated_records = 0u;
    uint32_t source_cursor = source_buffer + 3u;

    for (uint32_t i = 0u; i < record_count; ++i) {
        const uint8_t packed_index =
            *reinterpret_cast<volatile uint8_t *>(source_cursor);
        const uint32_t divide_by_three =
            static_cast<uint32_t>(
                (static_cast<uint64_t>(packed_index) * 0xAAAAAAABu) >> 32);
        const uint32_t remap_index = divide_by_three >> 1;
        uint32_t record_index;
        if (output_capacity > 0xFEu) {
            record_index = *reinterpret_cast<volatile uint16_t *>(source_cursor + 1u);
        } else {
            record_index = *reinterpret_cast<volatile uint8_t *>(source_cursor + 1u);
        }

        if (*reinterpret_cast<volatile uint8_t *>(remap + remap_index) >= threshold) {
            const uint32_t output_record = output_records + record_index * 6u;
            ++invalidated_records;
            *reinterpret_cast<volatile uint16_t *>(output_record) = 0u;
            *reinterpret_cast<volatile uint16_t *>(output_record + 2u) = 0u;
            *reinterpret_cast<volatile uint16_t *>(output_record + 4u) = 0u;
        }
        source_cursor += source_stride;
    }

    const uint32_t output_bytes =
        (static_cast<uint32_t>(output_capacity) * 6u + 0x20u) & 0x07FFFFE0u;
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D50u)(
        output_records, output_bytes);
    const uint32_t source_bytes =
        (static_cast<uint32_t>(record_count) * source_stride + 0x20u) & 0xFFFFFFE0u;
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D50u)(
        source_buffer + 3u, source_bytes);

    for (uint32_t i = 0u; i < map_length; ++i) {
        volatile uint8_t *entry = reinterpret_cast<volatile uint8_t *>(remap + i);
        if (*entry == 0xFFu) {
            *entry = 0u;
        }
    }
    return invalidated_records;
}

struct CSfxVec3Draft {
    float x;
    float y;
    float z;
};

static float sfx_draft_f32(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}

// FIRST DRAFT from 0x800556EC (2,116 bytes). Updates per-player effect timers,
// emits effect IDs 0x29–0x2D, adjusts player light state and the effect
// manager's per-player vectors, handles periodic randomized effects, and
// rotates one geometry in game state 7. Offsets and effect payloads are kept
// literal; several object fields and the exact vector meanings remain
// provisional. CreateEffect and the final shared effect-list pass still call
// their original DOL entries. This draft has not been verified.
void UpdateEffects__4Csfx(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t game = effect_word(0x801A5B44u);
    const uint32_t player_count =
        *reinterpret_cast<volatile uint8_t *>(game + 0x3D874u);
    typedef void (*CreateEffectFn)(uint32_t, uint32_t, uint32_t, float,
                                   uint32_t, uint32_t, uint32_t, uint32_t);
    const CreateEffectFn create_effect =
        reinterpret_cast<CreateEffectFn>(0x8004DFCCu);
    const uint32_t player_stride = 0xB400u;
    const float default_effect_scale = sfx_draft_f32(0x800F4FD4u);
    const float threshold = sfx_draft_f32(0x800F4FE4u);

    for (uint32_t player = 0u; player < player_count; ++player) {
        const uint32_t player_global = game + player * player_stride;
        if (effect_word(player_global + 0xB8A8u) == 0u) {
            continue;
        }

        volatile uint8_t *fade_timer =
            reinterpret_cast<volatile uint8_t *>(self + 0x78u + player);
        if (*fade_timer != 0u) {
            *fade_timer = static_cast<uint8_t>(*fade_timer - 1u);
            if (*fade_timer == 0u) {
                create_effect(self, 0x29u, 0u, default_effect_scale,
                              player, 0u, 0u, 0u);
                create_effect(self, 0x2Au, 0u, default_effect_scale,
                              player, 0u, 0u, 0u);

                CSfxVec3Draft ambient = {
                    sfx_draft_f32(0x800F4FA8u),
                    sfx_draft_f32(0x800F4FACu),
                    sfx_draft_f32(0x800F4FB0u)
                };
                CSfxVec3Draft directional = {
                    sfx_draft_f32(0x800F4FB4u),
                    sfx_draft_f32(0x800F4FB8u),
                    sfx_draft_f32(0x800F4FBCu)
                };
                const uint32_t player_light = player_global + 0x8D20u;
                reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(
                    0x8003E8E0u)(player_light,
                        reinterpret_cast<uint32_t>(&ambient), 2u);
                reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(
                    0x8003E86Cu)(player_light,
                        reinterpret_cast<uint32_t>(&ambient),
                        reinterpret_cast<uint32_t>(&directional));
            }
        }

        // A state byte on the player object selects whether the two effect
        // manager vectors are eased toward the per-player world position.
        if (*reinterpret_cast<volatile uint8_t *>(player_global + 0xB88Cu) == 1u) {
            const uint32_t vector_index = player * 8u;
            volatile float &vector_a = *reinterpret_cast<volatile float *>(self + 0xA0u + vector_index);
            volatile float &vector_b = *reinterpret_cast<volatile float *>(self + 0xA4u + vector_index);
            float direction = 0.0f;
            if (vector_b > sfx_draft_f32(0x800F4FD4u)) {
                direction = sfx_draft_f32(0x800F4FD8u);
            } else if (vector_b < sfx_draft_f32(0x800F4FD4u)) {
                direction = sfx_draft_f32(0x800F4FDCu);
            }
            const float adjustment =
                (sfx_draft_f32(0x800F4FE0u) - vector_a) / threshold + direction;
            vector_b += adjustment;
            vector_a += vector_b;
        }

        if (effect_word(self + 8u + player * 4u) == 0u) {
            continue;
        }

        volatile uint8_t *phase =
            reinterpret_cast<volatile uint8_t *>(self + 0x18u + player);
        *phase = static_cast<uint8_t>(*phase + 1u);
        uint32_t create_phase_effect = 0u;
        uint32_t phase_kind = 0u;
        float phase_adjustment = 0.0f;
        const uint8_t phase_value = *phase;

        if (phase_value == 1u || phase_value == 0x51u) {
            create_phase_effect = 1u;
            phase_adjustment = sfx_draft_f32(0x800F4FE8u);
        } else if (phase_value == 0x19u || phase_value == 0x69u) {
            create_phase_effect = 1u;
            phase_kind = 1u;
            phase_adjustment = sfx_draft_f32(0x800F4FECu) / threshold;
        } else if (phase_value == 0x32u || phase_value == 0x82u) {
            create_phase_effect = 1u;
            phase_kind = 2u;
            phase_adjustment = -(sfx_draft_f32(0x800F4FECu) * threshold) /
                sfx_draft_f32(0x800F4FF0u);
        } else if (phase_value == 0xA0u) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8003C168u)(
                player_global + 0xE5Cu, 0u);
        }

        if (create_phase_effect != 0u) {
            CSfxVec3Draft origin = {
                sfx_draft_f32(player_global + 0xAFD4u),
                sfx_draft_f32(player_global + 0xAFD8u),
                sfx_draft_f32(player_global + 0xAFDCu)
            };
            origin.y += sfx_draft_f32(player_global + 0xAFD0u) * phase_adjustment;

            CSfxVec3Draft reference = {
                sfx_draft_f32(game + 0x3D878u + 0x2F8u),
                sfx_draft_f32(game + 0x3D878u + 0x2FCu),
                sfx_draft_f32(game + 0x3D878u + 0x300u)
            };
            CSfxVec3Draft separation = {
                reference.x - origin.x,
                reference.y - origin.y,
                reference.z - origin.z
            };
            CSfxVec3Draft side = {
                sfx_draft_f32(0x800F4FB4u),
                sfx_draft_f32(0x800F4FB8u),
                sfx_draft_f32(0x800F4FBCu)
            };
            CSfxVec3Draft normal = {};
            reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(
                0x800038C0u)(reinterpret_cast<uint32_t>(&normal),
                             reinterpret_cast<uint32_t>(&separation),
                             reinterpret_cast<uint32_t>(&side));
            reinterpret_cast<void (*)(uint32_t)>(0x800037F8u)(
                reinterpret_cast<uint32_t>(&normal));
            reinterpret_cast<void (*)(uint32_t)>(0x800037F8u)(
                reinterpret_cast<uint32_t>(&separation));

            CSfxVec3Draft edge = {
                normal.x * sfx_draft_f32(0x800F4FF0u),
                normal.y * sfx_draft_f32(0x800F4FF0u),
                normal.z * sfx_draft_f32(0x800F4FF0u)
            };
            origin.x += edge.x;
            origin.y += edge.y;
            origin.z += edge.z;
            create_effect(self, 0x2Cu, reinterpret_cast<uint32_t>(&origin),
                          default_effect_scale, 0u, 0u, phase_kind,
                          reinterpret_cast<uint32_t>(&separation));
        }

        if (phase_value == 0x28u) {
            create_effect(self, 0x2Du, 0u, default_effect_scale,
                          player, 0u, 0u, 0u);
        }

        // Effect phase 1 enables the player skeleton's geometry, phase 11
        // disables it again. The assembly computes this as phase modulo 20.
        if (phase_value % 20u == 1u) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8003C168u)(
                player_global + 0xE5Cu, 1u);
        } else if (phase_value % 20u == 11u) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8003C168u)(
                player_global + 0xE5Cu, 0u);
        }
    }

    volatile uint16_t &periodic_timer = *reinterpret_cast<volatile uint16_t *>(self + 0x1Cu);
    if (periodic_timer != 0u) {
        if (periodic_timer % 20u == 0u) {
            CSfxVec3Draft point_a = {
                sfx_draft_f32(self + 0x20u),
                sfx_draft_f32(self + 0x24u),
                sfx_draft_f32(self + 0x28u)
            };
            CSfxVec3Draft point_b = point_a;
            const uint32_t choice = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
                0x80004C18u)(0u, 2u);
            const uint32_t reverse = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
                0x80004C18u)(0u, 1u);
            const float jitter_a = reinterpret_cast<float (*)(void)>(0x80004B70u)();
            const float jitter_b = reinterpret_cast<float (*)(void)>(0x80004B70u)();
            CSfxVec3Draft base_offset = {
                sfx_draft_f32(self + 0x2Cu),
                sfx_draft_f32(self + 0x30u),
                sfx_draft_f32(self + 0x34u)
            };
            if (reverse == 0u) {
                point_a.x += base_offset.x; point_a.y += base_offset.y; point_a.z += base_offset.z;
            } else {
                point_b.x += base_offset.x; point_b.y += base_offset.y; point_b.z += base_offset.z;
            }
            CSfxVec3Draft velocity = {
                sfx_draft_f32(self + 0x44u),
                sfx_draft_f32(self + 0x48u),
                sfx_draft_f32(self + 0x4Cu)
            };
            CSfxVec3Draft delta = {
                velocity.x * jitter_a,
                velocity.y * jitter_a,
                velocity.z * jitter_a
            };
            point_a.x += delta.x; point_a.y += delta.y; point_a.z += delta.z;
            delta.x = velocity.x * jitter_b;
            delta.y = velocity.y * jitter_b;
            delta.z = velocity.z * jitter_b;
            point_b.x += delta.x; point_b.y += delta.y; point_b.z += delta.z;
            create_effect(self, 0x2Cu, reinterpret_cast<uint32_t>(&point_a),
                          default_effect_scale, 0u, 0u, 0u,
                          choice == 0u ? reinterpret_cast<uint32_t>(&point_b) : 0u);
        }

        const float phase = sfx_draft_f32(self + 0x5Cu) +
            sfx_draft_f32(self + 0x60u);
        *reinterpret_cast<volatile float *>(self + 0x5Cu) = phase;
        if (phase > threshold) {
            *reinterpret_cast<volatile float *>(self + 0x60u) =
                sfx_draft_f32(0x800F4FF4u);
        } else if (phase < sfx_draft_f32(0x800F4FF8u)) {
            *reinterpret_cast<volatile float *>(self + 0x60u) =
                sfx_draft_f32(0x800F4FE0u);
        }
        periodic_timer = static_cast<uint16_t>(periodic_timer - 1u);
    }

    const uint32_t game_state = effect_word(game + 0x518u);
    if (*reinterpret_cast<volatile uint8_t *>(game_state + 0x5BDu) == 7u) {
        const float angle = sfx_draft_f32(self + 0x5Cu) /
            sfx_draft_f32(0x800F4FFCu) * sfx_draft_f32(0x800F5000u);
        const float cosine = reinterpret_cast<float (*)(float)>(0x800813ECu)(angle);
        const float sine = reinterpret_cast<float (*)(float)>(0x800814ECu)(angle);
        const uint32_t game_objects = effect_word(game + 0x3D87Cu);
        const uint32_t geometry_id = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
            0x800B6CC8u)(game_objects + 0x20A4u, 0x800F4FCCu);
        const uint32_t geometry_table = effect_word(game_objects + 0x20ACu);
        const uint32_t geometry_slot = geometry_table + geometry_id * 0x9Cu;
        const uint32_t geometry = effect_word(geometry_slot);
        const float scale = sfx_draft_f32(geometry + 0x2Cu);
        *reinterpret_cast<volatile float *>(geometry_slot + 0x10u) = scale;
        *reinterpret_cast<volatile float *>(geometry_slot + 0x28u) = sine * scale;
        *reinterpret_cast<volatile float *>(geometry_slot + 0x34u) = -sine * scale;
        *reinterpret_cast<volatile float *>(geometry_slot + 0x24u) = cosine * scale;
        *reinterpret_cast<volatile float *>(geometry_slot + 0x38u) = cosine * scale;
    }

    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800BB340u)(
        0x800566A0u, 0x8005ADACu);
}

// FIRST DRAFT from 0x8006A8AC (the mapped span is 1,764 bytes, but the
// assembly body at this entry ends at 0x8006AC5C; a second, unlabeled body
// occupies 0x8006AC60..0x8006AF8C). This routine applies the selected
// geometry's stored halfword offset to each submesh's 16-bit vertex field.
// The BAD geometry iterator routines remain original-DOL dependencies, and
// the inventory's broad symbol span is not evidence that this body alone
// covers all 1,764 bytes. Not verified.
static void cabin_adjust_geometry_draft(uint32_t geometry_id,
                                        uint32_t offset,
                                        uint32_t offset_is_per_geometry) {
    const uint32_t game = effect_word(0x801A5B44u);
    const uint32_t table = effect_word(game + 0x1E8u);
    uint32_t descriptor[20] = {};
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800B1B00u)(
        table + geometry_id * 0x9Cu,
        reinterpret_cast<uint32_t>(descriptor), 4u);

    while (reinterpret_cast<uint32_t (*)(uint32_t)>(0x800B1EC4u)(
               reinterpret_cast<uint32_t>(descriptor)) != 0u) {
        const uint32_t vertex_count = descriptor[0x34u / 4u];
        uint32_t vertex_address = descriptor[0x40u / 4u];
        const uint32_t addend = offset_is_per_geometry ?
            (*reinterpret_cast<volatile uint16_t *>(offset) >> 1) : (offset >> 1);
        for (uint32_t vertex = 0; vertex < vertex_count; ++vertex) {
            volatile uint16_t *field = reinterpret_cast<volatile uint16_t *>(
                vertex_address + vertex * 4u + 2u);
            *field = static_cast<uint16_t>(*field + addend);
        }
    }
}

void func_8006A8AC(void *self_pointer, uint32_t hit_mode) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    if (hit_mode != 0u) {
        for (uint32_t slot = 0; slot < 5u; ++slot) {
            volatile uint16_t &value = *reinterpret_cast<volatile uint16_t *>(
                self + 0x2DEu + slot * 2u);
            const uint16_t current = value;
            const bool selected = current == 0x5000u ||
                (slot == 2u && current == 0x6000u) ||
                (slot == 3u && current == 0x2000u);
            if (selected) {
                const uint32_t geometry = *reinterpret_cast<volatile uint8_t *>(
                    self + 0x1DDu + slot);
                cabin_adjust_geometry_draft(geometry,
                    self + 0x2DEu + slot * 2u, 1u);
                value = 0u;
            }
        }

        volatile uint16_t &special = *reinterpret_cast<volatile uint16_t *>(self + 0x2DCu);
        if (special == 0x2900u) {
            cabin_adjust_geometry_draft(*reinterpret_cast<volatile uint8_t *>(self + 0x1DAu),
                                        special, 1u);
            cabin_adjust_geometry_draft(*reinterpret_cast<volatile uint8_t *>(self + 0x1D9u),
                                        special, 1u);
            special = 0u;
        }
        return;
    }

    for (uint32_t slot = 0; slot < 5u; ++slot) {
        volatile uint16_t &value = *reinterpret_cast<volatile uint16_t *>(
            self + 0x2DEu + slot * 2u);
        cabin_adjust_geometry_draft(*reinterpret_cast<volatile uint8_t *>(
                                        self + 0x1DDu + slot),
                                    value, 1u);
        value = 0u;
    }
    volatile uint16_t &special = *reinterpret_cast<volatile uint16_t *>(self + 0x2DCu);
    cabin_adjust_geometry_draft(*reinterpret_cast<volatile uint8_t *>(self + 0x1DAu),
                                 special, 1u);
    cabin_adjust_geometry_draft(*reinterpret_cast<volatile uint8_t *>(self + 0x1D9u),
                                 special, 1u);
    special = 0u;
}

// FIRST DRAFT from the unlabeled entry at 0x8006AC60 (816 bytes, immediately
// after func_8006A8AC and before func_8006AF90). The assembly name is not
// present in the symbol map; func_8006AC60 is an address-derived draft name.
// This callback checks the cabin trigger bounds, freezes/turns the selected
// player, knocks off its hat, marks the per-player encounter state and may
// remove the event camera points when every active player has entered. Exact
// callback ABI and several global/player structure interpretations are
// provisional. Not verified.
int32_t func_8006AC60(void *self_pointer, const void *trigger_pointer,
                      const void *hit_position_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t trigger = reinterpret_cast<uint32_t>(trigger_pointer);
    const uint32_t hit_position = reinterpret_cast<uint32_t>(hit_position_pointer);
    if (*reinterpret_cast<volatile uint8_t *>(self + 0x1C14u) != 2u) {
        return 0;
    }

    const uint32_t game = effect_word(0x801A5B44u);
    const uint32_t player_id = *reinterpret_cast<volatile uint8_t *>(trigger);
    const uint32_t player_index = player_id - 1u;
    const uint32_t global_data = effect_word(game + 0x3D888u);
    const uint32_t player_states = global_data + 0x88u;
    if (*reinterpret_cast<volatile uint32_t *>(player_states + player_index * 4u) != 0u) {
        return 0;
    }

    const float trigger_hi = sfx_draft_f32(trigger + 0x0Cu);
    const float trigger_lo = sfx_draft_f32(trigger + 0x04u);
    if (trigger_hi - trigger_lo >= sfx_draft_f32(0x800F5E20u)) {
        return 0;
    }
    const float event_x = sfx_draft_f32(self + 0x1C10u);
    const float min_x = event_x - sfx_draft_f32(0x800F5E24u);
    const float max_x = event_x - sfx_draft_f32(0x800F5E28u);
    const float trigger_x = sfx_draft_f32(trigger + 0x10u);
    const float hit_x = sfx_draft_f32(hit_position + 0x08u);
    const float hit_x_end = trigger_x + hit_x;
    if ((trigger_x > min_x && hit_x_end > min_x) ||
        (trigger_x < max_x && hit_x_end < max_x)) {
        return 0;
    }

    // The sum threshold is a distinct success path in the original: it
    // reports a hit without changing player/event state.
    if (trigger_hi + trigger_lo >= sfx_draft_f32(0x800F5E20u)) {
        return 1;
    }

    const uint32_t player_anim = game + player_id * 0xB400u - 0xA5A4u;
    const uint32_t player_object = game + player_id * 0xB400u - 0xA5A4u;
    volatile uint32_t &collision_flags = *reinterpret_cast<volatile uint32_t *>(
        game + player_index * 0xB400u + 0x18C58u);
    collision_flags &= 0xFFFFBFFFu;
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(
        0x8003B8C8u)(player_anim + 0x5A5Cu, 0u, 1u, 1u, 1u);
    const uint32_t player_hat = game + player_id * 0xB400u + 0x11Cu;
    reinterpret_cast<void (*)(uint32_t)>(0x8003D410u)(player_hat);

    *reinterpret_cast<volatile uint32_t *>(player_states + player_index * 4u) = 1u;
    const uint32_t random_yaw = reinterpret_cast<int32_t (*)(int32_t, int32_t)>(
        0x80004C18u)(0, 0x77);
    *reinterpret_cast<volatile uint8_t *>(self + player_id + 0xA73u) =
        static_cast<uint8_t>(random_yaw);

    const uint32_t active_players = *reinterpret_cast<volatile uint8_t *>(game + 0x3D874u);
    bool all_entered = true;
    for (uint32_t index = 0; index < active_players; ++index) {
        const uint32_t player_base = game + index * 0xB400u + 0xB8A8u;
        if (*reinterpret_cast<volatile uint32_t *>(player_base) == 1u &&
            *reinterpret_cast<volatile uint32_t *>(player_states + index * 4u) == 0u) {
            all_entered = false;
        }
    }
    if (all_entered) {
        const uint32_t camera = effect_word(game + 0x3D878u);
        for (uint32_t point_offset = 0x310u; point_offset <= 0x311u; ++point_offset) {
            volatile uint8_t &point = *reinterpret_cast<volatile uint8_t *>(self + point_offset);
            if (point != 0xC7u) {
                reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8002B37Cu)(camera, point);
                point = 0xC7u;
            }
        }
    }

    const uint32_t camera = effect_word(game + 0x3D878u);
    const uint32_t target = self + 0xA38u + player_id * 64u;
    const uint32_t global_player = game + player_index * 0xB400u;
    float facing[4] = {
        sfx_draft_f32(camera + 0x2F8u) - sfx_draft_f32(global_player + 0xB814u),
        sfx_draft_f32(0x800F5E2Cu),
        sfx_draft_f32(camera + 0x300u) - sfx_draft_f32(global_player + 0xB81Cu),
        0.0f
    };
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80003A0Cu)(
        target, reinterpret_cast<uint32_t>(facing));
    reinterpret_cast<void (*)(uint32_t, uint32_t, float)>(0x80037D78u)(
        player_anim + 0x5A5Cu, camera + 0x2F8u,
        sfx_draft_f32(0x800F5E2Cu));
    return 0;
}

// FIRST DRAFT from 0x80029C74 (424 bytes). Checks the global option block
// at 0x801A5B48: boolean-like words, two bounded floats, and three enumerated
// settings. Invalid state is repaired through the original reset routine at
// 0x80029B14. Field names and the exact reset semantics are not confirmed.
// This draft is not verified.
int32_t func_80029C74(void) {
    const uint32_t options = 0x801A5B48u;
    uint32_t valid = (*reinterpret_cast<volatile uint32_t *>(options + 0xB4u) <= 1u) ? 1u : 0u;

    // The original independently clears the result for each value above 1.
    const uint32_t single_flags[] = {0xB0u, 0xACu, 0xA8u, 0xA4u, 0xB8u};
    for (uint32_t offset : single_flags) {
        if (*reinterpret_cast<volatile uint32_t *>(options + offset) > 1u) {
            valid = 0u;
        }
    }
    for (uint32_t index = 0; index < 11u; ++index) {
        if (*reinterpret_cast<volatile uint32_t *>(options + 0x44u + index * 4u) > 1u) {
            valid = 0u;
        }
    }
    for (uint32_t index = 0; index < 13u; ++index) {
        if (*reinterpret_cast<volatile uint32_t *>(options + 0x70u + index * 4u) > 1u) {
            valid = 0u;
        }
    }

    const float low_bound = sfx_draft_f32(0x800F26B8u);
    const float high_bound = sfx_draft_f32(0x800F26BCu);
    const float option_a = sfx_draft_f32(0x801A5C08u);
    const float option_b = sfx_draft_f32(0x801A5C0Cu);
    if (!(option_a >= low_bound && option_a <= high_bound)) valid = 0u;
    if (!(option_b >= low_bound && option_b <= high_bound)) valid = 0u;

    const int32_t choice_a = static_cast<int32_t>(effect_word(0x801A5C10u));
    if (choice_a != -1 && choice_a != 0x3C && choice_a != 0x5A && choice_a != 0x78) {
        valid = 0u;
    }
    const uint32_t choice_b = *reinterpret_cast<volatile uint8_t *>(0x801A5C14u);
    if (choice_b != 1u && choice_b != 3u && choice_b != 5u) valid = 0u;
    if (*reinterpret_cast<volatile uint8_t *>(0x801A5C04u) > 5u) valid = 0u;

    if (valid == 0u) {
        reinterpret_cast<void (*)(void)>(0x80029B14u)();
    }
    return static_cast<int32_t>(valid);
}

// FIRST DRAFT from 0x800B8950 (412 bytes). Copies a 0x40-byte matrix-like
// block into renderer scratch storage, creates a second copy with four
// diagonal/off-axis float elements negated, and submits it to the original
// renderer helpers. When the second argument is nonzero it also runs the
// optional renderer setup path. Global scratch meanings and helper contracts
// are inferred from the assembly only. Not verified.
void func_800B8950(const void *matrix_source, int32_t optional_setup) {
    const uint32_t source = reinterpret_cast<uint32_t>(matrix_source);
    const uint32_t saved_matrix = 0x801F7B0Cu;
    const uint32_t reflected_matrix = 0x801F7A8Cu;
    for (uint32_t offset = 0; offset < 0x40u; offset += 4u) {
        *reinterpret_cast<volatile uint32_t *>(saved_matrix + offset) =
            *reinterpret_cast<const volatile uint32_t *>(source + offset);
    }
    for (uint32_t offset = 0; offset < 0x40u; offset += 4u) {
        *reinterpret_cast<volatile uint32_t *>(reflected_matrix + offset) =
            *reinterpret_cast<volatile uint32_t *>(saved_matrix + offset);
    }
    const uint32_t negate_offsets[] = {0x08u, 0x18u, 0x28u, 0x38u};
    for (uint32_t offset : negate_offsets) {
        volatile float &element = *reinterpret_cast<volatile float *>(reflected_matrix + offset);
        element = -element;
    }

    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B75B4u)(
        0x801F7ACCu, reflected_matrix);
    if (optional_setup != 0) {
        const uint32_t setup_result = reinterpret_cast<uint32_t (*)(void)>(0x800B8518u)();
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800B7058u)(
            static_cast<uint32_t>(optional_setup), source, setup_result);
    }
    reinterpret_cast<void (*)(void)>(0x800B8AECu)();
    if (effect_word(0x801887F8u) != 0u) {
        reinterpret_cast<void (*)(void)>(0x800BC3F4u)();
    }
}

// FIRST DRAFT from 0x8000F15C (448 bytes). Builds a viewport descriptor from
// two static templates, initializes the engine's render state, then walks a
// 0..0x98 counter while updating two descriptor bytes/words and submitting a
// formatted string plus two fixed resource records. It finishes by restoring
// the viewport/render list state. This appears to be a renderer-side engine
// display path; exact purpose, static template names and helper contracts are
// still unknown. Not verified.
void func_8000F15C(void) {
    uint32_t viewport_words[7];
    uint32_t parameter_words[4];
    for (uint32_t word = 0; word < 7u; ++word) {
        viewport_words[word] = effect_word(0x800F0E74u + word * 4u);
    }
    parameter_words[0] = effect_word(0x800F0F64u);
    parameter_words[1] = effect_word(0x800F0F68u);
    parameter_words[2] = effect_word(0x800F0F6Cu);
    parameter_words[3] = effect_word(0x800F0F70u);

    const uint32_t game = effect_word(0x801A5B44u);
    const uint32_t engine = effect_word(game + 0x514u);
    uint32_t viewport[8] = {};
    uint32_t parameters[4];
    for (uint32_t word = 0; word < 7u; ++word) viewport[word] = viewport_words[word];
    for (uint32_t word = 0; word < 4u; ++word) parameters[word] = parameter_words[word];

    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8000AF9Cu)(engine, 1u);
    reinterpret_cast<void (*)(uint32_t, float)>(0x8000AFA4u)(
        engine, sfx_draft_f32(0x800F0F8Cu));

    uint32_t object_index = 0u;
    uint32_t parameter_offset = 0u;
    uint32_t render_limit = 0x4C0u;
    do {
        const uint32_t camera = effect_word(game + 0x3D878u);
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800B88DCu)(
            reinterpret_cast<uint32_t>(viewport), camera + 0x2ACu, 0u);
        reinterpret_cast<void (*)(void)>(0x800B8B14u)();

        uint8_t *viewport_bytes = reinterpret_cast<uint8_t *>(viewport);
        viewport_bytes[0x1Au] = viewport_bytes[0x1Au] > 0x2Fu ? 0x30u :
            static_cast<uint8_t>(viewport_bytes[0x1Au] + 2u);
        if (object_index <= 0x10u) {
            parameters[3] = parameter_offset;
        } else if (object_index > 0x87u) {
            parameters[3] = render_limit;
        }

        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8000AFACu)(
            engine, reinterpret_cast<uint32_t>(parameters));
        const uint32_t formatted = effect_word(0x801A5B44u) + 0x1238u;
        reinterpret_cast<void (*)(uint32_t, float, float, const char *, ...)>(0x8000B91Cu)(
            formatted, sfx_draft_f32(0x800F0F90u), sfx_draft_f32(0x800F0F90u),
            reinterpret_cast<const char *>(0x800F0F74u));
        reinterpret_cast<void (*)(void)>(0x800B9D1Cu)();
        reinterpret_cast<void (*)(uint32_t)>(0x80009234u)(effect_word(0x800FC218u));
        reinterpret_cast<void (*)(uint32_t)>(0x80008BA0u)(effect_word(0x800FC1F0u));

        ++object_index;
        parameter_offset += 8u;
    } while (object_index <= 0x98u);

    const uint32_t camera = effect_word(game + 0x3D878u);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800B88DCu)(
        reinterpret_cast<uint32_t>(viewport), camera + 0x2ACu, 0u);
    reinterpret_cast<void (*)(void)>(0x800B8B14u)();
    reinterpret_cast<void (*)(void)>(0x800B9D1Cu)();
}

// FIRST DRAFT from 0x800A1240 (336 bytes). Searches up to 127 fixed-size
// 0x40-byte records returned by func_8009EB20. A 0xFF leading byte aborts
// with -4; otherwise an optional 6-byte key and a 32-byte NUL-terminated name
// are compared. On a name match the record index is written to the caller's
// output and 0 is returned. A zero context header returns -3. The sentinel
// pointer at 0x801EFB70 bypasses the key comparison. Record ownership and
// error-code names are inferred; this draft is not verified.
int32_t func_800A1240(void *context_pointer, const char *name_pointer,
                      uint32_t *out_index_pointer) {
    const uint32_t context = reinterpret_cast<uint32_t>(context_pointer);
    const uint32_t name = reinterpret_cast<uint32_t>(name_pointer);
    const uint32_t out_index = reinterpret_cast<uint32_t>(out_index_pointer);
    if (effect_word(context) == 0u) return -3;

    const uint32_t records = reinterpret_cast<uint32_t (*)(uint32_t)>(0x8009EB20u)(context);
    const uint32_t optional_key = effect_word(context + 0x10Cu);
    for (uint32_t index = 0; index < 0x7Fu; ++index) {
        const uint32_t record = records + index * 0x40u;
        if (*reinterpret_cast<volatile uint8_t *>(record) == 0xFFu) return -4;

        if (optional_key != 0x801EFB70u) {
            const int32_t first_key_match = reinterpret_cast<int32_t (*)(
                uint32_t, uint32_t, uint32_t)>(0x800C91D4u)(record, optional_key, 4u);
            if (first_key_match != 0) continue;
            const int32_t second_key_match = reinterpret_cast<int32_t (*)(
                uint32_t, uint32_t, uint32_t)>(0x800C91D4u)(
                    record + 4u, optional_key + 4u, 2u);
            if (second_key_match != 0) continue;
        }

        const uint32_t stored_name = record + 8u;
        bool name_matches = true;
        bool terminated = false;
        for (uint32_t byte = 0; byte < 0x20u; ++byte) {
            const uint8_t expected = *reinterpret_cast<volatile uint8_t *>(stored_name + byte);
            const uint8_t actual = *reinterpret_cast<const volatile uint8_t *>(name + byte);
            if (expected != actual) {
                name_matches = false;
                break;
            }
            if (actual == 0u) {
                terminated = true;
                break;
            }
        }
        if (name_matches && !terminated) {
            terminated = *reinterpret_cast<const volatile uint8_t *>(name + 0x20u) == 0u;
        }
        if (name_matches && terminated) {
            *reinterpret_cast<volatile uint32_t *>(out_index) = index;
            return 0;
        }
    }
    return -4;
}

static void copy_text_for_ui_draft(char *destination, const char *source) {
    while ((*destination++ = *source++) != '\0') {}
}

// FIRST DRAFT from 0x8001F698 (424 bytes). Chooses a localized label ID from
// modes 1..7 (0xCE..0xD4), pairs it with string 0x91, configures the engine
// text renderer, draws a flat interface panel and renders both strings. The
// mode names and visual purpose are not identified; this may be a scene or
// progression overlay. Text copying follows the original unbounded strcpy
// behavior; inputs are expected to be valid game string IDs. Not verified.
void func_8001F698(uint32_t unused_context, int32_t mode) {
    (void)unused_context;
    uint32_t flat_parameters[4];
    for (uint32_t word = 0; word < 4u; ++word) {
        flat_parameters[word] = effect_word(0x800F2314u + word * 4u);
    }

    uint32_t title_id = 0u;
    switch (mode) {
    case 1: title_id = 0xCEu; break;
    case 2: title_id = 0xCFu; break;
    case 3: title_id = 0xD0u; break;
    case 4: title_id = 0xD1u; break;
    case 5: title_id = 0xD2u; break;
    case 6: title_id = 0xD3u; break;
    case 7: title_id = 0xD4u; break;
    default: break;
    }

    const char *title = reinterpret_cast<const char *(*)(uint32_t)>(0x8000FFD4u)(title_id);
    const char *subtitle = reinterpret_cast<const char *(*)(uint32_t)>(0x8000FFD4u)(0x91u);
    char title_copy[0x100];
    char subtitle_copy[0x100];
    copy_text_for_ui_draft(title_copy, title);
    copy_text_for_ui_draft(subtitle_copy, subtitle);

    const uint32_t game = effect_word(0x801A5B44u);
    const uint32_t engine = effect_word(game + 0x514u);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8000AF7Cu)(
        engine, 0x80173D74u);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8000AF6Cu)(engine, 1u);
    reinterpret_cast<void (*)(uint32_t, float)>(0x8000AF74u)(
        engine, sfx_draft_f32(0x800F2330u));

    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, float, float,
                              float, float)>(0x800B44ECu)(
        0u, 0u, reinterpret_cast<uint32_t>(flat_parameters),
        sfx_draft_f32(0x800F2334u), sfx_draft_f32(0x800F2334u),
        sfx_draft_f32(0x800F2338u), sfx_draft_f32(0x800F2338u));

    const uint32_t formatted_text = engine + 0x91Cu;
    reinterpret_cast<void (*)(uint32_t, float, float, const char *, ...)>(0x8000B91Cu)(
        formatted_text, sfx_draft_f32(0x800F2324u), sfx_draft_f32(0x800F2328u),
        title_copy);
    reinterpret_cast<void (*)(uint32_t, float, float, const char *, ...)>(0x8000B91Cu)(
        formatted_text, sfx_draft_f32(0x800F2324u), sfx_draft_f32(0x800F232Cu),
        subtitle_copy);
}

// FIRST DRAFT from 0x8000A85C (756 bytes). Initializes two character/sprite
// lookup maps from fixed 5-byte tables, writes 124 and 50 0x10-byte records,
// configures the object-level sprite parameters, then binds six embedded
// C2DSprite objects to the shared GDS and their shader names. Table field
// meanings are not fully identified. Shader/GDS/sprite calls use original
// DOL routines; this draft is not verified.
void func_8000A85C(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t game = effect_word(0x801A5B44u);
    const uint32_t gds = game + 0x60u;

    for (uint32_t byte = 0; byte < 0x100u; ++byte) {
        *reinterpret_cast<volatile uint8_t *>(self + 0x112Cu + byte) = 0xFFu;
    }
    const uint32_t shader_handle = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
        0x800B6C24u)(gds, 0x800F0C9Cu);
    for (uint32_t index = 0; index < 0x7Cu; ++index) {
        const uint32_t record_data = 0x800FC5F8u + index * 5u;
        const uint32_t character = *reinterpret_cast<const volatile uint8_t *>(record_data);
        *reinterpret_cast<volatile uint8_t *>(self + 0x112Cu + character) =
            static_cast<uint8_t>(index);
        uint32_t alias = character;
        if ((*reinterpret_cast<const volatile uint8_t *>(0x800F6CA1u + character) & 2u) != 0u) {
            alias -= 0x20u;
        }
        *reinterpret_cast<volatile uint8_t *>(self + 0x112Cu + alias) =
            static_cast<uint8_t>(index);

        const uint32_t record = self + 0x92Cu + index * 0x10u;
        *reinterpret_cast<volatile uint32_t *>(record) = gds;
        *reinterpret_cast<volatile uint16_t *>(record + 4u) =
            static_cast<uint16_t>(shader_handle);
        for (uint32_t field = 1; field < 5u; ++field) {
            *reinterpret_cast<volatile uint16_t *>(record + 4u + field * 2u) =
                *reinterpret_cast<const volatile uint8_t *>(record_data + field);
        }
    }

    *reinterpret_cast<volatile uint16_t *>(self + 0x122Cu) = 0x1Eu;
    *reinterpret_cast<volatile uint16_t *>(self + 0x122Eu) = 0x0Au;
    *reinterpret_cast<volatile uint16_t *>(self + 0x1230u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x1240u) = 0u;
    *reinterpret_cast<volatile uint16_t *>(self + 0x1244u) = 0u;
    *reinterpret_cast<volatile uint16_t *>(self + 0x0Cu) = 0u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x08u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x00u) = self + 0x92Cu;
    *reinterpret_cast<volatile float *>(self + 0x04u) = sfx_draft_f32(0x800F0CDCu);
    *reinterpret_cast<volatile float *>(self + 0x1234u) = sfx_draft_f32(0x800F0CD4u);
    *reinterpret_cast<volatile uint32_t *>(self + 0x1238u) = self + 0x92Cu;
    *reinterpret_cast<volatile float *>(self + 0x123Cu) = sfx_draft_f32(0x800F0CD8u);

    for (uint32_t byte = 0; byte < 0x100u; ++byte) {
        *reinterpret_cast<volatile uint8_t *>(self + 0x1A48u + byte) = 0xFFu;
    }
    for (uint32_t index = 0; index < 0x32u; ++index) {
        const uint32_t record_data = 0x800FC864u + index * 5u;
        const uint32_t character = *reinterpret_cast<const volatile uint8_t *>(record_data);
        *reinterpret_cast<volatile uint8_t *>(self + 0x1A48u + character) =
            static_cast<uint8_t>(index);
        const uint32_t record = self + 0x1248u + index * 0x10u;
        *reinterpret_cast<volatile uint32_t *>(record) = gds;
        *reinterpret_cast<volatile uint16_t *>(record + 4u) =
            static_cast<uint16_t>(shader_handle);
        for (uint32_t field = 1; field < 5u; ++field) {
            *reinterpret_cast<volatile uint16_t *>(record + 4u + field * 2u) =
                *reinterpret_cast<const volatile uint8_t *>(record_data + field);
        }
    }

    *reinterpret_cast<volatile uint16_t *>(self + 0x1B48u) = 0x11u;
    *reinterpret_cast<volatile uint16_t *>(self + 0x1B4Au) = 0x0Au;
    *reinterpret_cast<volatile uint16_t *>(self + 0x1B4Cu) = 0u;
    *reinterpret_cast<volatile float *>(self + 0x1B50u) = sfx_draft_f32(0x800F0CD4u);

    const uint32_t sprite_offsets[] = {0x1B54u, 0x1BACu, 0x1BD8u,
                                       0x1B80u, 0x1C04u, 0x1C30u};
    const uint32_t shader_names[] = {0x800F0CA4u, 0x800F0CACu, 0x800F0CB4u,
                                     0x800F0CBCu, 0x800F0CC4u, 0x800F0CCCu};
    const uint32_t stored_handles[] = {0x1B7Cu, 0x1BD4u, 0x1C00u,
                                       0x1BA8u, 0x1C2Cu, 0x1C58u};
    const uint32_t descriptor = *reinterpret_cast<volatile uint32_t *>(self + 0x1240u);
    for (uint32_t sprite_index = 0; sprite_index < 6u; ++sprite_index) {
        const uint32_t sprite = self + sprite_offsets[sprite_index];
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800101B8u)(sprite, gds);
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800100CCu)(
            sprite, shader_names[sprite_index]);
        *reinterpret_cast<volatile uint32_t *>(self + stored_handles[sprite_index]) = descriptor;
    }
}

// FIRST DRAFT from 0x80073FEC (1,048 bytes). Initializes the Ship arena's
// character-set blocks, repeated arena parameter records, BAD resource, and
// three geometry IDs. The field meanings and resource names are still
// unknown. This source is a readable reconstruction from assembly only; it
// has not been compiled or compared against the DOL.
struct ShipArenaFloatInitDraft {
    uint16_t destination_offset;
    uint32_t source_address;
};

void LoadAndInitialiseData__7CShipSE(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t game_global = effect_word(0x801A5B44u);

    // Three opponent/player character sets are loaded from the numbered
    // archive paths. The original sprintf format lives at 0x800F653C.
    for (uint32_t slot = 0; slot < 3u; ++slot) {
        char path[0x18] = {};
        const uint32_t character_set = self + 4u + slot * 0x309Cu;
        reinterpret_cast<int32_t (*)(char *, const char *, ...)>(0x800825F8u)(
            path, reinterpret_cast<const char *>(0x800F653Cu), slot + 1u);
        reinterpret_cast<void (*)(const char *, uint32_t)>(0x8003EAFCu)(
            path, character_set);

        *reinterpret_cast<volatile uint32_t *>(self + 0x204Cu + slot * 0x309Cu) = 0u;
        *reinterpret_cast<volatile uint16_t *>(self + 0x2068u + slot * 0x309Cu) =
            static_cast<uint16_t>(reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
                0x800AF42Cu)(character_set, 1u));
        *reinterpret_cast<volatile uint16_t *>(self + 0x206Au + slot * 0x309Cu) = 0u;
        *reinterpret_cast<volatile uint8_t *>(self + 0x206Cu + slot * 0x309Cu) = 0xFFu;
        *reinterpret_cast<volatile uint16_t *>(self + 0x206Eu + slot * 0x309Cu) = 0x20u;
        *reinterpret_cast<volatile uint16_t *>(self + 0x2076u + slot * 0x309Cu) = 0xFFFFu;
        *reinterpret_cast<volatile uint16_t *>(self + 0x3092u + slot * 0x309Cu) =
            static_cast<uint16_t>(reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
                0x800AF400u)(character_set, 1u));
        *reinterpret_cast<volatile uint8_t *>(self + 0x3098u + slot * 0x309Cu) = 1u;
    }

    // The following sparse float records are the arena's baked-in repeated
    // transforms/parameters. Keep their original offsets and DOL constants
    // literal until their structure is identified.
    static const ShipArenaFloatInitDraft initializers[] = {
        {0x91E0u,0x800F6584u},{0x9210u,0x800F6584u},{0x9240u,0x800F6584u},{0x9270u,0x800F6584u},{0x92A0u,0x800F6584u},{0x92D0u,0x800F6584u},
        {0x91DCu,0x800F6580u},{0x91E4u,0x800F6588u},{0x920Cu,0x800F658Cu},{0x9214u,0x800F6590u},{0x923Cu,0x800F6594u},{0x9244u,0x800F6598u},
        {0x926Cu,0x800F659Cu},{0x9274u,0x800F65A0u},{0x929Cu,0x800F65A4u},{0x92A4u,0x800F65A8u},{0x92CCu,0x800F65ACu},{0x92D4u,0x800F65B0u},
        {0x92FCu,0x800F65B4u},{0x9300u,0x800F6584u},{0x9330u,0x800F6584u},{0x91F8u,0x800F6584u},{0x9228u,0x800F6584u},{0x9254u,0x800F6584u},
        {0x9258u,0x800F6584u},{0x925Cu,0x800F6584u},{0x9288u,0x800F6584u},{0x92B4u,0x800F6584u},{0x92B8u,0x800F6584u},{0x92BCu,0x800F6584u},
        {0x92E8u,0x800F6584u},{0x9318u,0x800F6584u},{0x9304u,0x800F65B8u},{0x932Cu,0x800F65BCu},{0x9334u,0x800F65C0u},{0x922Cu,0x800F65CCu},
        {0x91F4u,0x800F65C4u},{0x91FCu,0x800F65C8u},{0x9224u,0x800F65C4u},{0x9284u,0x800F65C4u},{0x928Cu,0x800F65C4u},{0x92E4u,0x800F65C4u},
        {0x92ECu,0x800F65D0u},{0x9314u,0x800F65C4u},{0x931Cu,0x800F65D0u},{0x9344u,0x800F65C4u},{0x9348u,0x800F6584u},{0x9204u,0x800F6584u},
        {0x9234u,0x800F6584u},{0x9260u,0x800F6584u},{0x9264u,0x800F6584u},{0x9268u,0x800F6584u},{0x9294u,0x800F6584u},{0x92C0u,0x800F6584u},
        {0x92C4u,0x800F6584u},{0x92C8u,0x800F6584u},{0x92F4u,0x800F6584u},{0x9324u,0x800F6584u},{0x9354u,0x800F6584u},{0x934Cu,0x800F65D0u},
        {0x9208u,0x800F65D4u},{0x9238u,0x800F65D8u},{0x9298u,0x800F65C8u},{0x9350u,0x800F65C4u},{0x9358u,0x800F65DCu},{0x91E8u,0x800F65E0u},
        {0x91F0u,0x800F65E4u},{0x9200u,0x800F65C4u},{0x9230u,0x800F65C4u},{0x9290u,0x800F65C4u},{0x92F0u,0x800F65C4u},{0x92F8u,0x800F65DCu},
        {0x9320u,0x800F65C4u},{0x9328u,0x800F65DCu},{0x91ECu,0x800F6584u},{0x9218u,0x800F65E8u},{0x9220u,0x800F65C4u},{0x9248u,0x800F65F0u},
        {0x9250u,0x800F65D8u},{0x9278u,0x800F65F8u},{0x9280u,0x800F65FCu},{0x92A8u,0x800F6600u},{0x92B0u,0x800F6604u},{0x92D8u,0x800F6608u},
        {0x92E0u,0x800F660Cu},{0x9308u,0x800F6610u},{0x9310u,0x800F6614u},{0x9338u,0x800F6618u},{0x933Cu,0x800F6584u},{0x9340u,0x800F661Cu},
        {0x921Cu,0x800F6584u},{0x924Cu,0x800F6584u},{0x927Cu,0x800F6584u},{0x92ACu,0x800F6584u},{0x92DCu,0x800F6584u},{0x930Cu,0x800F6584u},
    };
    for (const ShipArenaFloatInitDraft &entry : initializers) {
        *reinterpret_cast<volatile float *>(self + entry.destination_offset) =
            sfx_draft_f32(entry.source_address);
    }

    reinterpret_cast<int32_t (*)(uint32_t, const char *)>(0x8000C314u)(
        self + 0x9380u, reinterpret_cast<const char *>(0x800F6554u));

    const uint32_t geometry_set = game_global + 0x1E0u;
    const uint32_t geometry_names[] = {0x800F6568u, 0x800F6570u, 0x800F6578u};
    for (uint32_t index = 0; index < 3u; ++index) {
        *reinterpret_cast<volatile uint8_t *>(self + 0x93A3u + index) =
            static_cast<uint8_t>(reinterpret_cast<uint32_t (*)(uint32_t, const char *)>(
                0x800B6CC8u)(geometry_set, reinterpret_cast<const char *>(geometry_names[index])));
    }
    for (uint32_t index = 0; index < 3u; ++index) {
        *reinterpret_cast<volatile uint16_t *>(self + 0x93A6u + index * 2u) = 0u;
    }
}

// FIRST DRAFT from the labeled body at 0x80074404 (0x198 bytes). This walks
// three Ship arena geometries and adjusts a halfword in each geometry record
// by half of the per-slot value. The nonzero mode only processes entries
// whose slot state equals 0x1000; mode zero processes all three. Iterator
// layout and field semantics are literal assembly observations, not verified
// structure definitions. This draft has not been compiled or DOL-compared.
struct ShipGeometryIteratorDraft {
    uint8_t opaque_00_33[0x34];
    uint32_t record_count;
    uint32_t record_pointer;
};

void func_80074404(void *self_pointer, uint32_t conditional_mode) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t game_global = effect_word(0x801A5B44u);
    const uint32_t geometry_records =
        effect_word(game_global + 0x1E8u);

    for (uint32_t slot = 0; slot < 3u; ++slot) {
        volatile uint16_t *slot_state =
            reinterpret_cast<volatile uint16_t *>(self + 0x93A6u + slot * 2u);
        const uint16_t state = *slot_state;
        if (conditional_mode != 0u && state != 0x1000u) {
            continue;
        }

        const uint8_t geometry_id =
            *reinterpret_cast<volatile uint8_t *>(self + 0x93A3u + slot);
        const uint32_t geometry = geometry_records +
            static_cast<uint32_t>(geometry_id) * 0x9Cu;
        ShipGeometryIteratorDraft iterator = {};
        reinterpret_cast<void (*)(uint32_t, ShipGeometryIteratorDraft *, uint32_t)>(
            0x800B1B00u)(geometry, &iterator, 4u);

        const uint16_t half_adjustment = static_cast<uint16_t>(state >> 1);
        uint32_t more = 1u;
        while (more != 0u) {
            uint32_t *record = reinterpret_cast<uint32_t *>(iterator.record_pointer);
            for (uint32_t item = 0; item < iterator.record_count; ++item) {
                volatile uint16_t *value = reinterpret_cast<volatile uint16_t *>(
                    reinterpret_cast<uint32_t>(record) + 2u);
                *value = static_cast<uint16_t>(*value - half_adjustment);
                record += 1;
            }
            more = reinterpret_cast<uint32_t (*)(ShipGeometryIteratorDraft *)>(
                0x800B1EC4u)(&iterator);
        }
        *slot_state = 0u;
    }
}

// FIRST DRAFT from the local entry at 0x800747F4 (0x12C bytes). This appears
// to tear down Ship arena camera control points, unfreeze active player
// animation objects when their state word is set, and clear per-player arena
// bookkeeping. The global/player offsets and byte meanings are retained from
// the assembly and remain provisional. No compile or DOL comparison has been
// performed.
void func_800747F4(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t game_global = effect_word(0x801A5B44u);

    volatile uint8_t *camera_ids =
        reinterpret_cast<volatile uint8_t *>(self + 0x9374u);
    const uint32_t camera = effect_word(game_global + 0x2D878u);
    for (uint32_t index = 0; index < 2u; ++index) {
        if (camera_ids[index] != 0xC7u) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8002B37Cu)(
                camera, camera_ids[index]);
            camera_ids[index] = 0xC7u;
        }
    }

    const uint32_t active_players =
        *reinterpret_cast<volatile uint8_t *>(game_global + 0x2D874u);
    for (uint32_t player = 0; player < active_players; ++player) {
        const uint32_t player_base = game_global + player * 0xB400u;
        if (*reinterpret_cast<volatile uint32_t *>(player_base + 0xB8A8u) != 0u) {
            *reinterpret_cast<volatile uint8_t *>(self + 0x9376u + player) = 0u;
            reinterpret_cast<void (*)(uint32_t)>(0x8003BBE0u)(player_base + 0xE5Cu);
        }
    }

    for (uint32_t player = 0; player < 3u; ++player) {
        *reinterpret_cast<volatile uint32_t *>(self + player * 0x309Cu) = 0u;
    }
    *reinterpret_cast<volatile uint8_t *>(self + 0x93ACu) = 0u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x91D8u) = 0u;
}

// FIRST DRAFT from the local entry at 0x800745A0 (0x254 bytes). Initializes
// Ship arena player animation defaults, its randomized event timer, two
// position vectors, camera-control state, and per-player bookkeeping; it then
// applies the geometry reset and emits two effect-0x31 instances. Unknown
// field names and the original effect payload contract remain literal. This
// draft is unverified and has not been compiled.
void func_800745A0(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t game_global = effect_word(0x801A5B44u);
    const float default_scale = sfx_draft_f32(0x800F6638u);

    for (uint32_t slot = 0; slot < 3u; ++slot) {
        const uint32_t player = self + slot * 0x309Cu;
        const uint32_t character_set = player + 4u;
        *reinterpret_cast<volatile float *>(player + 0x3094u) = default_scale;
        *reinterpret_cast<volatile float *>(player + 0x2060u) = default_scale;
        *reinterpret_cast<volatile uint16_t *>(player + 0x2064u) = 0u;
        *reinterpret_cast<volatile uint16_t *>(player + 0x2066u) = 1u;
        const uint32_t animation = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
            0x800AF42Cu)(character_set, 1u);
        *reinterpret_cast<volatile uint16_t *>(player + 0x2068u) =
            static_cast<uint16_t>(animation);
        *reinterpret_cast<volatile uint16_t *>(player + 0x3092u) =
            static_cast<uint16_t>(reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
                0x800AF400u)(character_set, animation));
        *reinterpret_cast<volatile uint8_t *>(player + 0x3098u) = 1u;
        *reinterpret_cast<volatile uint8_t *>(player + 0x3090u) = 0u;
        *reinterpret_cast<volatile uint32_t *>(player + 0x309Cu) = 0u;
    }

    *reinterpret_cast<volatile uint8_t *>(self + 0x93ACu) = 0u;
    const uint32_t fps = effect_word(0x8010C960u);
    const uint32_t timer = reinterpret_cast<uint32_t (*)(int32_t, int32_t)>(
        0x80004C18u)(static_cast<int32_t>(fps * 30u),
                     static_cast<int32_t>(fps * 45u));
    *reinterpret_cast<volatile uint32_t *>(self + 0x91D8u) = timer;

    const uint32_t origin = effect_word(game_global + 0x4F8u);
    const float y_offset = sfx_draft_f32(0x800F663Cu);
    for (uint32_t component = 0; component < 6u; ++component) {
        float value = *reinterpret_cast<volatile float *>(origin + component * 4u);
        if ((component % 3u) == 1u) {
            value += y_offset;
        }
        *reinterpret_cast<volatile float *>(self + 0x935Cu + component * 4u) = value;
    }
    *reinterpret_cast<volatile uint8_t *>(self + 0x9374u) = 0xC7u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x9375u) = 0xC7u;
    for (uint32_t player = 0; player < 4u; ++player) {
        *reinterpret_cast<volatile uint8_t *>(self + 0x9376u + player) = 0u;
    }

    const uint32_t list_count = effect_word(self + 0x9384u);
    uint32_t list_record = effect_word(self + 0x9390u);
    for (uint32_t index = 0; index < list_count; ++index) {
        *reinterpret_cast<volatile uint32_t *>(self + 0x9394u + index * 4u) =
            effect_word(list_record + 4u);
        *reinterpret_cast<volatile uint8_t *>(self + 0x93A0u + index) = 0u;
        list_record += 0x20u;
    }

    reinterpret_cast<void (*)(void *, uint32_t)>(0x80074404u)(self_pointer, 0u);

    uint32_t effect_positions[2][3];
    for (uint32_t component = 0; component < 3u; ++component) {
        effect_positions[0][component] = effect_word(0x800F6620u + component * 4u);
        effect_positions[1][component] = effect_word(0x800F662Cu + component * 4u);
    }
    const uint32_t effect_manager = effect_word(game_global + 0x2D888u);
    typedef uint32_t (*CreateEffectDraft)(uint32_t, uint32_t, uint32_t, float,
                                          uint32_t, uint32_t, uint32_t, uint32_t);
    const CreateEffectDraft create_effect =
        reinterpret_cast<CreateEffectDraft>(0x8004DFCCu);
    const float effect_scale = sfx_draft_f32(0x800F6640u);
    create_effect(effect_manager, 0x31u,
                  reinterpret_cast<uint32_t>(effect_positions[0]), effect_scale,
                  0u, 0u, 0u, 0u);
    create_effect(effect_manager, 0x31u,
                  reinterpret_cast<uint32_t>(effect_positions[1]), effect_scale,
                  0u, 0u, 0u, 0u);
}

// FIRST DRAFT from 0x80074920 (0x4FC bytes). Processes a Ship arena event
// point against staged axis-aligned/oriented boxes, clears horizontal input
// when the point enters the active bounds, and checks three timer windows for
// a pancake response. Box slots, state values, and event payload names are
// inferred from offsets; the original collision helper and player routine are
// called at their DOL addresses. This draft has not been compiled or verified.
static uint32_t ship_event_box_hit(uint32_t self, uint32_t box_offset,
                                   CSfxVec3Draft *event_point,
                                   CSfxVec3Draft *shifted_point) {
    typedef uint32_t (*BoxQueryDraft)(uint32_t, uint32_t, uint32_t);
    const BoxQueryDraft query = reinterpret_cast<BoxQueryDraft>(0x80074E1Cu);
    if (query(self, self + box_offset, reinterpret_cast<uint32_t>(event_point)) != 0u) {
        return 1u;
    }
    return query(self, self + box_offset,
                 reinterpret_cast<uint32_t>(shifted_point)) != 0u;
}

uint32_t func_80074920(void *self_pointer, const uint8_t *event_record,
                       CSfxVec3Draft *movement_offset) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t game_global = effect_word(0x801A5B44u);
    const uint32_t event_player = static_cast<uint8_t>(event_record[0] - 1u);
    const uint8_t event_state =
        *reinterpret_cast<volatile uint8_t *>(self + 0x93ACu);
    if (event_state != 2u && event_state != 3u) {
        return 0u;
    }

    CSfxVec3Draft event_point;
    const uint32_t event_position = reinterpret_cast<uint32_t>(event_record) + 8u;
    event_point.x = *reinterpret_cast<volatile float *>(event_position + 0u);
    event_point.y = *reinterpret_cast<volatile float *>(event_position + 4u);
    event_point.z = *reinterpret_cast<volatile float *>(event_position + 8u);
    CSfxVec3Draft shifted_point = {
        event_point.x + movement_offset->x,
        event_point.y + movement_offset->y,
        event_point.z + movement_offset->z
    };

    const uint32_t timer = effect_word(self + 0x91D8u);
    uint32_t hit = 0u;
    if (timer > 0x3Cu || event_state == 3u) {
        hit = ship_event_box_hit(self, 0x91DCu, &event_point, &shifted_point);
    }
    if (hit == 0u && (timer > 0x82u ||
                      (event_state == 3u && timer > 0x45u))) {
        const uint32_t boxes[] = {0x920Cu, 0x923Cu, 0x926Cu, 0x929Cu};
        for (uint32_t index = 0; index < 4u && hit == 0u; ++index) {
            hit = ship_event_box_hit(self, boxes[index], &event_point, &shifted_point);
        }
    }
    if (hit == 0u && (timer > 0xCDu ||
                      (event_state == 3u && timer > 0x45u))) {
        const uint32_t boxes[] = {0x92CCu, 0x92FCu, 0x932Cu};
        for (uint32_t index = 0; index < 3u && hit == 0u; ++index) {
            hit = ship_event_box_hit(self, boxes[index], &event_point, &shifted_point);
        }
    }
    if (hit != 0u) {
        const float zero = sfx_draft_f32(0x800F6644u);
        movement_offset->x = zero;
        movement_offset->z = zero;
    }

    if (event_state != 2u ||
        *reinterpret_cast<volatile uint8_t *>(self + 0x9376u + event_player) != 0u) {
        return 0u;
    }

    uint32_t pancake = 0u;
    if (timer >= 55u && timer <= 59u) {
        pancake = (ship_event_box_hit(self, 0x91DCu, &event_point, &event_point) != 0u) |
                  (ship_event_box_hit(self, 0x920Cu, &event_point, &event_point) != 0u);
    } else if (timer >= 125u && timer <= 129u) {
        pancake = (ship_event_box_hit(self, 0x923Cu, &event_point, &event_point) != 0u) |
                  (ship_event_box_hit(self, 0x926Cu, &event_point, &event_point) != 0u) |
                  (ship_event_box_hit(self, 0x929Cu, &event_point, &event_point) != 0u);
    } else if (timer >= 200u && timer <= 204u) {
        pancake = (ship_event_box_hit(self, 0x92CCu, &event_point, &event_point) != 0u) |
                  (ship_event_box_hit(self, 0x92FCu, &event_point, &event_point) != 0u) |
                  (ship_event_box_hit(self, 0x932Cu, &event_point, &event_point) != 0u);
    }

    if (pancake != 0u) {
        const uint32_t player = game_global + event_player * 0xB400u + 0x520u;
        typedef void (*PancakeDraft)(uint32_t, float, uint32_t, uint32_t);
        reinterpret_cast<PancakeDraft>(0x80043A90u)(
            player, sfx_draft_f32(0x800F6648u), 1u, 0u);
        *reinterpret_cast<volatile uint8_t *>(self + 0x9376u + event_player) = 1u;
        *reinterpret_cast<volatile uint8_t *>(self + 0x937Au + event_player) = 0x5Au;
    }
    return 0u;
}

// FIRST DRAFT from 0x800713C0 (1,436 bytes). This updates the Market arena's
// 0x2C-stride particle records in three overlapping passes, including target
// attraction, randomized drift, state-3 proximity reactions, state-2 motion,
// and final arena bookkeeping. The particle field names and several static
// thresholds are still unknown; literal offsets and DOL helper calls are
// retained. This draft has not been compiled or compared with the DOL.
struct MarketParticleDraft {
    CSfxVec3Draft position;
    CSfxVec3Draft velocity;
    uint8_t opaque_18_27[0x10];
    uint8_t owner_or_variant;
    uint8_t state;
    uint8_t opaque_2A_2B[2];
};

static float market_particle_magnitude(CSfxVec3Draft *vector) {
    return reinterpret_cast<float (*)(CSfxVec3Draft *)>(0x800037C0u)(vector);
}

static float market_particle_random() {
    return reinterpret_cast<float (*)(void)>(0x80004B70u)();
}

void func_800713C0(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    reinterpret_cast<void (*)(void *)>(0x80071E5Cu)(self_pointer);

    const float attraction_step = sfx_draft_f32(0x800F6338u);
    const float half_turn = sfx_draft_f32(0x800F6340u);
    const float random_center = sfx_draft_f32(0x800F6348u);
    const float random_range = sfx_draft_f32(0x800F6358u);
    const float random_scale = sfx_draft_f32(0x800F635Cu);
    const float state_step = sfx_draft_f32(0x800F6364u);

    // The original advances the first item by the outer-pass index, then
    // scans 25 entries at 0x2C-byte strides; that overlap is intentional.
    for (uint32_t pass = 0; pass < 3u; ++pass) {
        for (uint32_t item = 0; item < 25u; ++item) {
            const uint32_t index = pass + item;
            const uint32_t record_address = self + 0x194u + index * 0x2Cu;
            MarketParticleDraft *record =
                reinterpret_cast<MarketParticleDraft *>(record_address);
            const uint32_t array_offset = index * 0x2Cu;
            const uint32_t phase =
                *reinterpret_cast<volatile uint8_t *>(self + 0xF54u);

            if (record->state == 1u) {
                const uint32_t target_slot =
                    (static_cast<uint32_t>(record->owner_or_variant) +
                     *reinterpret_cast<volatile uint8_t *>(self + 0x134u)) % 20u;
                const uint32_t target_address = self + 0x44u + target_slot * 0x0Cu;
                CSfxVec3Draft delta = {
                    *reinterpret_cast<volatile float *>(target_address + 0u) - record->position.x,
                    *reinterpret_cast<volatile float *>(target_address + 4u) - record->position.y,
                    *reinterpret_cast<volatile float *>(target_address + 8u) - record->position.z
                };
                const float distance = market_particle_magnitude(&delta);
                const float normalized_distance = distance /
                    sfx_draft_f32(0x800F632Cu);
                float amount = normalized_distance * sfx_draft_f32(0x800F6330u) /
                    sfx_draft_f32(0x800F6334u);
                const float amount_cap = sfx_draft_f32(0x800F6330u);
                if (amount > amount_cap) amount = amount_cap;

                const float per_record_limit =
                    *reinterpret_cast<volatile float *>(self + 0x1B8u + array_offset);
                const float normalization = distance > per_record_limit
                    ? distance : per_record_limit;
                if (normalization != 0.0f) {
                    delta.x /= normalization;
                    delta.y /= normalization;
                    delta.z /= normalization;
                }

                volatile float *phase_x = reinterpret_cast<volatile float *>(self + 0x1A0u + array_offset);
                volatile float *phase_y = reinterpret_cast<volatile float *>(self + 0x1A4u + array_offset);
                volatile float *phase_z = reinterpret_cast<volatile float *>(self + 0x1A8u + array_offset);
                *phase_x += delta.x;
                *phase_y += delta.y;
                *phase_z += delta.z;
                record->velocity.z += delta.z;

                float speed;
                if (normalized_distance > per_record_limit) {
                    speed = amount * attraction_step * amount;
                } else {
                    const float wrap = sfx_draft_f32(0x800F633Cu);
                    const uint32_t phase_offsets[] = {0x1A0u, 0x1A4u, 0x1A8u};
                    for (uint32_t axis = 0; axis < 3u; ++axis) {
                        volatile float *phase_value = reinterpret_cast<volatile float *>(
                            self + phase_offsets[axis] + array_offset);
                        if (*phase_value > wrap) *phase_value -= half_turn;
                        else if (*phase_value < wrap) *phase_value += half_turn;
                    }
                    speed = amount * attraction_step * amount *
                        sfx_draft_f32(0x800F6344u);
                }

                record->velocity.x += (market_particle_random() - random_center) * speed;
                record->velocity.y += (market_particle_random() - random_center) * speed;
                record->velocity.z += (market_particle_random() - random_center) * speed;
                const float velocity_magnitude = market_particle_magnitude(&record->velocity);
                const float rescale = velocity_magnitude / amount;
                const float max_velocity = sfx_draft_f32(0x800F634Cu);
                if (rescale > max_velocity && rescale != 0.0f) {
                    record->velocity.x /= rescale;
                    record->velocity.y /= rescale;
                    record->velocity.z /= rescale;
                }

                if (phase == 3u) {
                    const uint32_t player = *reinterpret_cast<volatile uint8_t *>(self + 0x138u);
                    const uint32_t player_position =
                        effect_word(0x801A5B44u) + player * 0xB400u + 0xB4ECu;
                    CSfxVec3Draft separation = {
                        *phase_x - *reinterpret_cast<volatile float *>(player_position + 8u),
                        *phase_y - *reinterpret_cast<volatile float *>(player_position + 0xCu),
                        *phase_z - *reinterpret_cast<volatile float *>(player_position + 0x10u)
                    };
                    if (separation.x * separation.x + separation.y * separation.y +
                        separation.z * separation.z < sfx_draft_f32(0x800F6350u)) {
                        *phase_x = -*phase_x;
                        *phase_y = -*phase_y;
                        *phase_z = -*phase_z;
                        record->velocity.x = (market_particle_random() * random_range) - random_scale;
                        record->velocity.y = market_particle_random() * 2.0f;
                        record->velocity.z = (market_particle_random() * random_range) - random_scale;
                        record->state = 2u;
                        if (effect_word(self + 4u) == 0u) {
                            *reinterpret_cast<volatile uint32_t *>(self + 4u) = 1u;
                            effect_copy(self + 0x13Cu, record_address, 0x0Cu);
                        }
                    }
                }
            } else if (record->state == 2u) {
                if (phase == 4u) {
                    record->state = 1u;
                } else {
                    volatile float *phase_y = reinterpret_cast<volatile float *>(self + 0x1A4u + array_offset);
                    *phase_y -= sfx_draft_f32(0x800F6360u);
                    if (*phase_y < sfx_draft_f32(0x800F6354u)) {
                        record->state = 1u;
                    } else {
                        record->position.x += record->velocity.x;
                        record->position.z += record->velocity.z;
                        record->position.y += record->velocity.y;
                        record->velocity.x *= state_step;
                        record->velocity.z *= state_step;
                        record->velocity.y += *phase_y;
                    }
                }
            } else if (phase == 1u && effect_word(self + 4u) > pass) {
                record->state = 1u;
            }
        }
    }
    reinterpret_cast<void (*)(void *)>(0x8007195Cu)(self_pointer);
}

// FIRST DRAFT from 0x8007195C (1,280 bytes). The assembly runs five timer-
// controlled arena effect records. Mode 1 creates camera-relative impulse
// vectors, mode 2 initializes a randomized burst, and mode 3 integrates and
// bounds the vectors according to the current Market phase. The meaning of
// the per-record arrays and exact constants is still inferred; this has not
// been compiled or differentially checked against the DOL.
void func_8007195C(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t game_global = effect_word(0x801A5B44u);
    const uint8_t phase = effect_byte(self + 0xF54u);
    const uint32_t camera = game_global + 0x2D878u;

    for (uint32_t i = 0; i < 5u; ++i) {
        const uint32_t stride = i * 0x2Cu;
        const uint32_t record = self + stride;
        uint8_t &timer = *reinterpret_cast<volatile uint8_t *>(record + 0xEA0u);
        const uint8_t mode = effect_byte(record + 0xEA1u);
        timer = static_cast<uint8_t>(timer - 1u);

        volatile float *position_x = reinterpret_cast<volatile float *>(self + 0xE78u + stride);
        volatile float *position_y = reinterpret_cast<volatile float *>(self + 0xE7Cu + stride);
        volatile float *position_z = reinterpret_cast<volatile float *>(self + 0xE80u + stride);
        volatile float *vector_x = reinterpret_cast<volatile float *>(self + 0xE84u + stride);
        volatile float *vector_y = reinterpret_cast<volatile float *>(self + 0xE88u + stride);
        volatile float *vector_z = reinterpret_cast<volatile float *>(self + 0xE8Cu + stride);
        volatile float *velocity_x = reinterpret_cast<volatile float *>(self + 0xE90u + stride);
        volatile float *velocity_y = reinterpret_cast<volatile float *>(self + 0xE94u + stride);
        volatile float *velocity_z = reinterpret_cast<volatile float *>(self + 0xE98u + stride);

        if (timer == 0u) {
            if (mode == 1u && phase != 4u) {
                CSfxVec3Draft right = {
                    sfx_draft_f32(camera + 0x2F8u) - sfx_draft_f32(camera + 0x2ECu),
                    sfx_draft_f32(camera + 0x2FCu) - sfx_draft_f32(camera + 0x2F0u),
                    sfx_draft_f32(camera + 0x300u) - sfx_draft_f32(camera + 0x2F4u)
                };
                CSfxVec3Draft up = {0.0f, sfx_draft_f32(0x800F636Cu), 0.0f};
                CSfxVec3Draft side = {
                    right.y * up.z - right.z * up.y,
                    right.z * up.x - right.x * up.z,
                    right.x * up.y - right.y * up.x
                };
                const float side_length = market_particle_magnitude(&side);
                const float right_length = market_particle_magnitude(&right);
                if (side_length != 0.0f) {
                    side.x /= side_length; side.y /= side_length; side.z /= side_length;
                }
                if (right_length != 0.0f) {
                    right.x /= right_length; right.y /= right_length; right.z /= right_length;
                }
                const uint32_t sign = reinterpret_cast<int32_t (*)(int32_t, int32_t)>(
                    0x80004C18u)(0, 1) == 0u ? 0u : 1u;
                const float side_mix = sign == 0u
                    ? sfx_draft_f32(0x800F6370u) : sfx_draft_f32(0x800F6374u);
                const float scale = sfx_draft_f32(0x800F6378u) + market_particle_random();
                const float factor = side_mix * scale;
                *vector_x = right.x * sfx_draft_f32(0x800F6384u) + side.x * factor;
                *vector_y = right.y * sfx_draft_f32(0x800F6384u) + side.y * factor;
                *vector_z = right.z * sfx_draft_f32(0x800F6384u) + side.z * factor;
                *position_x = sfx_draft_f32(camera + 0x2F8u) + *vector_x;
                *position_y = sfx_draft_f32(camera + 0x2FCu) + *vector_y;
                *position_z = sfx_draft_f32(camera + 0x300u) + *vector_z;
                const float spread = side_mix * (sfx_draft_f32(0x800F636Cu) + market_particle_random());
                *velocity_x = side.x * spread;
                *velocity_y = side.y * spread;
                *velocity_z = side.z * spread;
                timer = static_cast<uint8_t>(reinterpret_cast<int32_t (*)(int32_t, int32_t)>(
                    0x80004C18u)(180, 250));
            } else if (mode == 2u) {
                *position_x = sfx_draft_f32(0x800F637Cu);
                *position_y = sfx_draft_f32(0x800F6378u);
                *position_z = sfx_draft_f32(0x800F6380u);
                *velocity_x = (market_particle_random() - sfx_draft_f32(0x800F6388u)) *
                    sfx_draft_f32(0x800F638Cu);
                *velocity_y = (market_particle_random() - sfx_draft_f32(0x800F6388u)) *
                    sfx_draft_f32(0x800F638Cu);
                *velocity_z = (market_particle_random() - sfx_draft_f32(0x800F6388u)) *
                    sfx_draft_f32(0x800F638Cu);
            }
            continue;
        }

        *position_x += *vector_x;
        *position_y += *vector_y;
        *position_z += *vector_z;
        if (mode == 1u) {
            *vector_y += (market_particle_random() - sfx_draft_f32(0x800F6388u)) *
                sfx_draft_f32(0x800F638Cu);
        } else if (mode == 3u) {
            if (phase == 4u) {
                timer = 0xC8u;
                *reinterpret_cast<volatile uint8_t *>(record + 0xEA1u) = 3u;
                continue;
            }
            *vector_x += (market_particle_random() - sfx_draft_f32(0x800F6388u)) *
                sfx_draft_f32(0x800F6394u);
            *vector_y += (market_particle_random() - sfx_draft_f32(0x800F6388u)) *
                sfx_draft_f32(0x800F6394u);
            *vector_z += (market_particle_random() - sfx_draft_f32(0x800F6388u)) *
                sfx_draft_f32(0x800F6394u);
            const float bound = sfx_draft_f32(0x800F6398u);
            if (*position_x < bound) *vector_x += sfx_draft_f32(0x800F6390u);
            if (*position_x > sfx_draft_f32(0x800F639Cu)) *vector_x -= sfx_draft_f32(0x800F6390u);
            if (*position_y < sfx_draft_f32(0x800F63A0u)) *vector_y += sfx_draft_f32(0x800F6390u);
            if (*position_y > 0.0f) *vector_y -= sfx_draft_f32(0x800F6390u);
            if (*position_z < bound) *vector_z += sfx_draft_f32(0x800F6390u);
            if (*position_z > sfx_draft_f32(0x800F639Cu)) *vector_z -= sfx_draft_f32(0x800F6390u);
            CSfxVec3Draft direction = {*vector_x, *vector_y, *vector_z};
            const float length = market_particle_magnitude(&direction);
            if (length != 0.0f) {
                *vector_x /= length;
                *vector_y /= length;
                *vector_z /= length;
            }
            timer = static_cast<uint8_t>(timer + 1u);
        }
    }
}

// FIRST DRAFT for the assembly span beginning at 0x80071E5C. Inventory
// currently treats 0x80071E5C..0x8007256C as one 1,812-byte fallback, although
// static control flow shows three return-terminated entry blocks at 0x80071E5C,
// 0x80072448, and 0x800724C8. The latter two are kept as separate provisional
// helpers below; their exact symbol names and ABI are unknown. None of these
// drafts has been compiled or compared against the DOL.
void func_80071E5C(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t global = effect_word(0x801A5B44u);
    const uint32_t phase = effect_byte(self + 0xF54u);
    const uint32_t camera = effect_word(global + 0x2D878u);
    const uint32_t active_players = effect_byte(global + 0x2D874u);

    if (phase == 2u) {
        float nearest_distance = sfx_draft_f32(0x800F63A4u);
        uint32_t nearest_player = 0u;
        CSfxVec3Draft nearest_delta = {0.0f, 0.0f, 0.0f};
        bool found_player = false;

        for (uint32_t player = 0; player < active_players; ++player) {
            const uint32_t player_record = global + player * 0xB400u;
            if (effect_word(player_record + 0xB8A8u) == 0u) continue;
            const uint32_t player_position = player_record + 0xB4F4u;
            CSfxVec3Draft delta = {
                sfx_draft_f32(player_position + 0u) - sfx_draft_f32(self + 0x20u),
                sfx_draft_f32(player_position + 4u) - sfx_draft_f32(self + 0x24u),
                sfx_draft_f32(player_position + 8u) - sfx_draft_f32(self + 0x28u)
            };
            const float distance = market_particle_magnitude(&delta);
            if (distance < nearest_distance) {
                nearest_distance = distance;
                nearest_player = player;
                nearest_delta = delta;
                found_player = true;
            }
        }

        if (found_player && nearest_distance < sfx_draft_f32(0x800F63A8u)) {
            *reinterpret_cast<volatile uint8_t *>(self + 0x138u) =
                static_cast<uint8_t>(nearest_player);
            *reinterpret_cast<volatile uint8_t *>(self + 0xF54u) = 3u;
            *reinterpret_cast<volatile float *>(self + 0x14u) =
                sfx_draft_f32(0x800F63ACu);
            effect_word(self + 4u) = 0u;
            const uint32_t player = global + nearest_player * 0xB400u + 0x87F0u;
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80046768u)(player, 3u);
            uint32_t sound_context[4] = {};
            const uint32_t audio = effect_word(global + 0x2D894u);
            reinterpret_cast<void (*)(uint32_t *, uint32_t, uint32_t)>(0x8007B7F4u)(
                sound_context, audio, 4u);
            reinterpret_cast<void (*)(uint32_t *)>(0x8007C2F0u)(sound_context);
        } else if (found_player && nearest_distance < sfx_draft_f32(0x800F63B0u)) {
            *reinterpret_cast<volatile float *>(self + 0x38u) += nearest_delta.x;
            *reinterpret_cast<volatile float *>(self + 0x3Cu) += nearest_delta.y;
            *reinterpret_cast<volatile float *>(self + 0x40u) += nearest_delta.z;
        }

        {
            const float center = sfx_draft_f32(0x800F63B4u);
            const float scale = sfx_draft_f32(0x800F63B8u);
            for (uint32_t axis = 0; axis < 3u; ++axis) {
                volatile float *velocity = reinterpret_cast<volatile float *>(self + 0x38u + axis * 4u);
                *velocity += (market_particle_random() - center) / scale;
            }
            if (sfx_draft_f32(self + 0x24u) > sfx_draft_f32(0x800F63BCu)) {
                *reinterpret_cast<volatile float *>(self + 0x3Cu) -= scale;
            }

            CSfxVec3Draft direction = {
                sfx_draft_f32(self + 0x38u), sfx_draft_f32(self + 0x3Cu),
                sfx_draft_f32(self + 0x40u)
            };
            const float direction_length = market_particle_magnitude(&direction);
            if (direction_length != 0.0f) {
                direction.x /= direction_length;
                direction.y /= direction_length;
                direction.z /= direction_length;
            }

            CSfxVec3Draft movement = {
                sfx_draft_f32(self + 0x2Cu) + direction.x,
                sfx_draft_f32(self + 0x30u) + direction.y,
                sfx_draft_f32(self + 0x34u) + direction.z
            };
            const float movement_length = market_particle_magnitude(&movement);
            if (movement_length != 0.0f) {
                movement.x /= movement_length;
                movement.y /= movement_length;
                movement.z /= movement_length;
            }
            *reinterpret_cast<volatile float *>(self + 0x2Cu) = movement.x;
            *reinterpret_cast<volatile float *>(self + 0x30u) = movement.y;
            *reinterpret_cast<volatile float *>(self + 0x34u) = movement.z;
            reinterpret_cast<int32_t (*)(uint32_t, CSfxVec3Draft *, CSfxVec3Draft *, uint32_t,
                uint32_t, uint32_t, uint32_t, uint32_t)>(0x8002C414u)(
                    effect_word(global + 0x2D87Cu),
                    reinterpret_cast<CSfxVec3Draft *>(self + 0x18u),
                    reinterpret_cast<CSfxVec3Draft *>(self + 0x2Cu), 1u, 0u, 0u, 0u, 0u);
            *reinterpret_cast<volatile float *>(self + 0x20u) += sfx_draft_f32(self + 0x2Cu);
            *reinterpret_cast<volatile float *>(self + 0x24u) += sfx_draft_f32(self + 0x30u);
            *reinterpret_cast<volatile float *>(self + 0x28u) += sfx_draft_f32(self + 0x34u);
        }
    } else if (phase == 1u) {
        const float angle = sfx_draft_f32(self + 0x14u) /
            sfx_draft_f32(0x800F63C8u) * sfx_draft_f32(0x800F63CCu);
        *reinterpret_cast<volatile float *>(self + 0x20u) =
            cosf(angle) * sfx_draft_f32(0x800F63B8u) + sfx_draft_f32(0x800F63D0u);
        *reinterpret_cast<volatile float *>(self + 0x24u) = sfx_draft_f32(0x800F63D4u);
        *reinterpret_cast<volatile float *>(self + 0x28u) =
            sinf(angle) * sfx_draft_f32(0x800F63B8u) + sfx_draft_f32(0x800F63D8u);
        *reinterpret_cast<volatile float *>(self + 0x14u) += sfx_draft_f32(0x800F63DCu);
    } else if (phase == 3u) {
        const uint32_t player = *reinterpret_cast<volatile uint8_t *>(self + 0x138u);
        const uint32_t player_position = global + player * 0xB400u + 0xB814u;
        *reinterpret_cast<volatile float *>(self + 0x20u) = sfx_draft_f32(player_position + 0u);
        *reinterpret_cast<volatile float *>(self + 0x24u) = sfx_draft_f32(player_position + 4u);
        *reinterpret_cast<volatile float *>(self + 0x28u) = sfx_draft_f32(player_position + 8u);
    } else if (phase == 4u) {
        const uint32_t counter = effect_word(self + 4u);
        if (counter <= 99u) {
            const float theta = sfx_draft_f32(self + 0x14u) /
                sfx_draft_f32(0x800F63C8u) * sfx_draft_f32(0x800F63CCu);
            const float ring = static_cast<float>(counter) /
                sfx_draft_f32(0x800F63D4u);
            *reinterpret_cast<volatile float *>(self + 0x20u) =
                sinf(theta) * sfx_draft_f32(0x800F63BCu);
            *reinterpret_cast<volatile float *>(self + 0x24u) =
                ring * sfx_draft_f32(0x800F63D4u) + sfx_draft_f32(0x800F63B8u);
            *reinterpret_cast<volatile float *>(self + 0x28u) =
                cosf(theta) * sfx_draft_f32(0x800F63BCu);
            *reinterpret_cast<volatile float *>(self + 0x14u) += sfx_draft_f32(0x800F63A8u);
        } else {
            *reinterpret_cast<volatile float *>(self + 0x20u) = sfx_draft_f32(camera + 0x2F8u);
            *reinterpret_cast<volatile float *>(self + 0x24u) =
                sfx_draft_f32(camera + 0x2FCu) - sfx_draft_f32(0x800F63E8u);
            *reinterpret_cast<volatile float *>(self + 0x28u) = sfx_draft_f32(camera + 0x300u);
        }
    }

    const uint32_t target_slot = *reinterpret_cast<volatile uint8_t *>(self + 0x134u);
    const uint32_t target = self + 0x44u + target_slot * 0x0Cu;
    *reinterpret_cast<volatile float *>(target + 0u) = sfx_draft_f32(self + 0x20u);
    *reinterpret_cast<volatile float *>(target + 4u) = sfx_draft_f32(self + 0x24u);
    *reinterpret_cast<volatile float *>(target + 8u) = sfx_draft_f32(self + 0x28u);
    *reinterpret_cast<volatile uint8_t *>(self + 0x134u) =
        static_cast<uint8_t>((target_slot + 1u) % 20u);
}

// Provisional entry block at 0x80072448: copies three scene-object slots,
// updates one object's vertical scale from a player record, and submits each
// to the original render list. It is not yet mapped as a distinct inventory
// routine because the current inventory groups its address into the preceding
// assembly span.
void func_80072448_first_draft(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t global = effect_word(0x801A5B44u);
    for (uint32_t slot = 0; slot < 3u; ++slot) {
        const uint32_t object_id = effect_byte(self + 0x180u + slot);
        const uint32_t object = effect_word(global + 0x1E8u) + object_id * 0x9Cu;
        if (slot != 0u) {
            const uint32_t source = effect_word(object);
            *reinterpret_cast<volatile float *>(object + 0x24u) =
                sfx_draft_f32(self + 0x188u) * sfx_draft_f32(source + 0x2Cu);
        }
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B8B68u)(
            global + 0x1E0u, object);
    }
}

// Provisional entry block at 0x800724C8: appends up to two compact trigger/
// collision records to the caller-provided array. Record semantics remain
// unknown and this block's entry ABI is inferred from its register use.
uint32_t func_800724C8_first_draft(void *self_pointer, uint8_t *output) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    uint32_t count = 0u;
    if (effect_byte(self + 0xF54u) == 2u) {
        *reinterpret_cast<uint32_t *>(output + 0x00u) = effect_word(self + 0x20u);
        *reinterpret_cast<uint32_t *>(output + 0x04u) = effect_word(self + 0x24u);
        *reinterpret_cast<uint32_t *>(output + 0x08u) = effect_word(self + 0x28u);
        *reinterpret_cast<float *>(output + 0x0Cu) = sfx_draft_f32(0x800F63ECu);
        output[0x10u] = 0x65u;
        output += 0x14u;
        ++count;
    }
    if (effect_byte(self + 0x185u) == 0u && effect_byte(self + 0x183u) == 0u) {
        *reinterpret_cast<float *>(output + 0x00u) = sfx_draft_f32(0x800F63F0u);
        *reinterpret_cast<float *>(output + 0x04u) = sfx_draft_f32(0x800F63F4u);
        *reinterpret_cast<float *>(output + 0x08u) = sfx_draft_f32(0x800F63F8u);
        *reinterpret_cast<float *>(output + 0x0Cu) = sfx_draft_f32(0x800F63FCu);
        output[0x10u] = 0x67u;
        ++count;
    }
    return count;
}

// FIRST DRAFT from 0x80065BF4 (208 bytes): Banquet arena setup. It resolves
// two geometry IDs, loads the character set, initializes animation counters,
// and stores the FPS-derived frame count and static movement parameters.
// Field names and static values remain unresolved; the original helper calls
// are kept at their DOL addresses. This has not been verified.
void LoadAndInitialiseData__10CBanquetSE(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t resources = effect_word(0x801A5B44u) + 0x1E0u;
    *reinterpret_cast<volatile uint8_t *>(self + 4u) =
        static_cast<uint8_t>(reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x800B6CC8u)(
            resources, 0x800F593Cu));
    *reinterpret_cast<volatile uint8_t *>(self + 5u) =
        static_cast<uint8_t>(reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x800B6CC8u)(
            resources, 0x800F5944u));

    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8003EAFCu)(
        0x800F594Cu, self + 8u);
    *reinterpret_cast<volatile uint16_t *>(self + 0x206Eu) = 0u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x2070u) = 0xFFu;
    *reinterpret_cast<volatile uint16_t *>(self + 0x207Au) = 0xFFFFu;
    effect_word(self + 0x2050u) = 0u;
    *reinterpret_cast<volatile uint16_t *>(self + 0x2072u) = 0x20u;
    *reinterpret_cast<volatile uint16_t *>(self + 0x3096u) =
        static_cast<uint16_t>(reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x800AF400u)(
            self + 8u, 0u));

    *reinterpret_cast<volatile uint8_t *>(self + 0x309Cu) = 0u;
    *reinterpret_cast<volatile float *>(self + 0x30A0u) = sfx_draft_f32(0x800F5964u);
    *reinterpret_cast<volatile float *>(self + 0x30A4u) = sfx_draft_f32(0x800F5968u);
    *reinterpret_cast<volatile float *>(self + 0x30A8u) = sfx_draft_f32(0x800F596Cu);
}

// FIRST DRAFT from 0x80065CC4 (296 bytes): initializes Banquet event timing,
// stage vectors, counters, and two sentinel control-point IDs. The large run
// of literal float addresses mirrors the assembly until their data labels can
// be given semantic names. Not verified.
void func_80065CC4(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    *reinterpret_cast<volatile uint8_t *>(self + 0x30D4u) = 0u;
    const uint32_t fps = effect_word(0x8010C960u);
    effect_word(self + 0x30D0u) = static_cast<uint32_t>(
        reinterpret_cast<int32_t (*)(int32_t, int32_t)>(0x80004C18u)(
            static_cast<int32_t>(fps * 40u), static_cast<int32_t>(fps * 50u)));

    *reinterpret_cast<volatile float *>(self + 0x30DCu) = sfx_draft_f32(0x800F597Cu);
    *reinterpret_cast<volatile float *>(self + 0x30F4u) = sfx_draft_f32(0x800F5970u);
    *reinterpret_cast<volatile float *>(self + 0x30F8u) = sfx_draft_f32(0x800F5974u);
    *reinterpret_cast<volatile float *>(self + 0x30FCu) = sfx_draft_f32(0x800F5978u);
    *reinterpret_cast<volatile float *>(self + 0x30E0u) = sfx_draft_f32(0x800F5980u);
    *reinterpret_cast<volatile float *>(self + 0x30E4u) = sfx_draft_f32(0x800F5984u);
    *reinterpret_cast<volatile float *>(self + 0x30E8u) = sfx_draft_f32(0x800F5988u);
    *reinterpret_cast<volatile float *>(self + 0x30ECu) = sfx_draft_f32(0x800F598Cu);
    *reinterpret_cast<volatile float *>(self + 0x30F0u) = sfx_draft_f32(0x800F5990u);

    *reinterpret_cast<volatile float *>(self + 0x2064u) = sfx_draft_f32(0x800F5994u);
    *reinterpret_cast<volatile uint16_t *>(self + 0x206Au) = 1u;
    *reinterpret_cast<volatile uint16_t *>(self + 0x2068u) = 0u;
    *reinterpret_cast<volatile uint16_t *>(self + 0x206Cu) = 0u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x309Cu) = 0u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x3094u) = 0u;
    effect_word(self + 0x30B0u) = 0u;
    effect_word(self + 0x30ACu) = 0u;
    *reinterpret_cast<volatile float *>(self + 0x30B8u) = sfx_draft_f32(0x800F599Cu);
    *reinterpret_cast<volatile float *>(self + 0x3098u) = sfx_draft_f32(0x800F5994u);
    *reinterpret_cast<volatile float *>(self + 0x30B4u) = sfx_draft_f32(0x800F5998u);
    *reinterpret_cast<volatile float *>(self + 0x30BCu) = sfx_draft_f32(0x800F5998u);
    *reinterpret_cast<volatile float *>(self + 0x30C4u) = sfx_draft_f32(0x800F59A0u);
    *reinterpret_cast<volatile float *>(self + 0x30C8u) = sfx_draft_f32(0x800F5998u);
    *reinterpret_cast<volatile float *>(self + 0x30C0u) = sfx_draft_f32(0x800F5998u);
    *reinterpret_cast<volatile uint8_t *>(self + 0x30CCu) = 0xC7u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x30CDu) = 0xC7u;
}

// FIRST DRAFT from 0x80065DEC (152 bytes): resets Banquet event counters and
// removes the two previously registered camera control points, restoring
// their 0xC7 sentinel values. The arena-specific counter meanings are not yet
// confirmed. Not verified.
void func_80065DEC(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    *reinterpret_cast<volatile uint8_t *>(self + 0x32B0u) = 5u;
    effect_word(self + 0x30D0u) = 0u;
    effect_word(self + 0x30ACu) = 0u;
    effect_word(self + 0x30B0u) = 0u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x30D4u) = 0u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x3450u) = 5u;

    const uint32_t camera = effect_word(effect_word(0x801A5B44u) + 0x2D878u);
    for (uint32_t slot = 0; slot < 2u; ++slot) {
        volatile uint8_t *point_id = reinterpret_cast<volatile uint8_t *>(self + 0x30CCu + slot);
        if (*point_id != 0xC7u) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8002B37Cu)(camera, *point_id);
            *point_id = 0xC7u;
        }
    }
}

// FIRST DRAFT from 0x80065E84 (980 bytes): tests a Banquet hit/event against
// arena timing and a swept segment, applies a force to the selected player
// when allowed, and returns a boolean-like result. Branch geometry and player
// subobject offsets are preserved approximately from the assembly; constants
// and member meanings are still provisional. Not verified.
uint32_t func_80065E84(void *self_pointer, const uint8_t *event_record) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t event = reinterpret_cast<uint32_t>(event_record);
    const float event_y = sfx_draft_f32(event + 0x10u);
    const float event_radius = sfx_draft_f32(event + 8u);
    const float lower_gate = sfx_draft_f32(0x800F59B0u);
    bool vertical_match = false;
    if (event_y < lower_gate) {
        vertical_match = event_y > event_radius;
    } else if (event_y > lower_gate) {
        vertical_match = event_y + event_radius < sfx_draft_f32(0x800F59B4u);
    }
    if (!vertical_match) return 0u;

    CSfxVec3Draft force = {
        sfx_draft_f32(0x800F59A4u), sfx_draft_f32(0x800F59A8u),
        sfx_draft_f32(0x800F59ACu)
    };
    if (event_y < sfx_draft_f32(0x800F59B8u))
        force.y = sfx_draft_f32(0x800F59BCu);

    const uint32_t mode = effect_word(self + 0x30B0u);
    if (mode == 0u) return 0u;
    const uint32_t player = *reinterpret_cast<const volatile uint8_t *>(event + 0u);
    const uint32_t player_animation = effect_word(0x801A5B44u) + player * 0xB400u - 0xA5A4u;
    if (reinterpret_cast<uint32_t (*)(uint32_t, CSfxVec3Draft *, float, float,
        uint32_t, uint32_t, uint32_t, uint32_t)>(0x8003BEC4u)(
            player_animation, &force, sfx_draft_f32(0x800F59C0u),
            sfx_draft_f32(0x800F59C4u), 0u, 0u, 0u) != 0u) return 0u;

    CSfxVec3Draft direction = {
        sfx_draft_f32(event + 8u) - force.x,
        sfx_draft_f32(0x800F59C4u),
        sfx_draft_f32(event + 0x10u) - force.z
    };
    const float length = market_particle_magnitude(&direction);
    if (length != 0.0f) {
        direction.x /= length;
        direction.y /= length;
        direction.z /= length;
    }
    direction.x *= sfx_draft_f32(0x800F59C8u);
    direction.y = sfx_draft_f32(0x800F59CCu);
    direction.z *= sfx_draft_f32(0x800F59C8u);
    const uint32_t player_object = effect_word(0x801A5B44u) + player * 0xB400u - 0xAEE0u;
    reinterpret_cast<void (*)(uint32_t, CSfxVec3Draft *)>(0x80043EE8u)(player_object, &direction);

    const uint32_t event_type = effect_byte(self + 0x30D4u);
    const uint32_t timer = effect_word(self + 0x30D8u);
    if (event_type == 3u && timer > 99u) return 0u;
    if (event_type <= 2u && timer > 75u) return 0u;

    // Approximate the original point-to-segment test using the endpoints held
    // in the event and arena state. A later exact pass should preserve the
    // original fused arithmetic and comparison edge cases.
    const float sx = sfx_draft_f32(self + 0x30E8u);
    const float sy = sfx_draft_f32(self + 0x30ECu);
    const float sz = sfx_draft_f32(self + 0x30F0u);
    const float ex = sfx_draft_f32(self + 0x30F4u);
    const float ey = sfx_draft_f32(self + 0x30F8u);
    const float ez = sfx_draft_f32(self + 0x30FCu);
    const float px = sfx_draft_f32(event + 8u);
    const float py = sfx_draft_f32(event + 0x0Cu);
    const float pz = event_y;
    const float dx = ex - sx, dy = ey - sy, dz = ez - sz;
    const float denom = dx * dx + dy * dy + dz * dz;
    float t = denom == 0.0f ? 0.0f :
        ((px - sx) * dx + (py - sy) * dy + (pz - sz) * dz) / denom;
    if (t < 0.0f) t = 0.0f;
    if (t > 1.0f) t = 1.0f;
    const float qx = sx + t * dx, qy = sy + t * dy, qz = sz + t * dz;
    float distance_sq = (px - qx) * (px - qx) + (py - qy) * (py - qy) + (pz - qz) * (pz - qz);
    float radius = sfx_draft_f32(event + 4u);
    if (event_type == 3u) radius = sfx_draft_f32(0x800F59D4u);
    return distance_sq <= radius * radius ? 1u : 0u;
}

// FIRST DRAFT from 0x80066258 (612 bytes): builds a Banquet event waypoint
// from the event timer and static path records, then raises it and nudges its
// horizontal position away from the active camera target. The original uses
// several single-precision interpolation expressions and preserves output
// values past the last keyed time; exact curve constants remain literal.
void func_80066258(void *self_pointer, uint32_t path_time, CSfxVec3Draft *output) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    if (path_time <= 7u) {
        const uint32_t source = 0x80183140u;
        output->x = sfx_draft_f32(source + 0u);
        output->y = sfx_draft_f32(source + 4u);
        output->z = sfx_draft_f32(source + 8u);
    } else {
        const uint32_t frame = effect_word(self + 0x30D8u);
        if (frame <= 99u) {
            const double frame_double = static_cast<double>(frame) -
                *reinterpret_cast<const volatile double *>(0x800F59E8u);
            const float frame_float = static_cast<float>(frame_double);
            const float t = (frame_float - sfx_draft_f32(0x800F59F0u)) /
                sfx_draft_f32(0x800F59F4u);
            const float a = sfx_draft_f32(0x800F59F8u) - t;
            const float x_weight = a * sfx_draft_f32(0x800F5A0Cu);
            const float x_mix = a * (sfx_draft_f32(0x800F5A10u) - x_weight) +
                sfx_draft_f32(0x800F5A14u);
            const float z_weight = a * sfx_draft_f32(0x800F59FCu);
            const float z_mix = a * (sfx_draft_f32(0x800F5A00u) - z_weight) +
                sfx_draft_f32(0x800F5A04u);
            output->x = z_mix;
            output->y = sfx_draft_f32(0x800F5A08u);
            output->z = sfx_draft_f32(0x800F5A18u) - x_mix;
        } else if (frame <= 159u) {
            const double frame_double = static_cast<double>(frame) -
                *reinterpret_cast<const volatile double *>(0x800F59E8u);
            const float t = (sfx_draft_f32(0x800F5A1Cu) -
                static_cast<float>(frame_double)) / sfx_draft_f32(0x800F5A20u);
            const float remain = sfx_draft_f32(0x800F59F8u) - t;
            const uint32_t point = 0x8018314Cu;
            const uint32_t base = 0x800F59D8u;
            output->x = sfx_draft_f32(point + 0u) * t +
                sfx_draft_f32(base + 0u) * remain;
            output->y = sfx_draft_f32(point + 4u) * t +
                sfx_draft_f32(base + 4u) * remain;
            output->z = sfx_draft_f32(point + 8u) * t +
                sfx_draft_f32(base + 8u) * remain;
        }
    }

    output->y += sfx_draft_f32(0x800F5A24u);
    const uint32_t camera = effect_word(effect_word(0x801A5B44u) + 0x2D878u);
    CSfxVec3Draft toward_camera = {
        output->x - sfx_draft_f32(camera + 0x2F8u),
        sfx_draft_f32(0x800F5A28u),
        output->z - sfx_draft_f32(camera + 0x300u)
    };
    const float length = market_particle_magnitude(&toward_camera);
    if (length != 0.0f) {
        output->x += (toward_camera.x / length) * sfx_draft_f32(0x800F59F0u);
        output->z += (toward_camera.z / length) * sfx_draft_f32(0x800F59F0u);
    }
}

// FIRST DRAFT from 0x8006796C (32 bytes): marks an output flag when the
// Banquet event's active word at +0x30AC is set, then returns zero.
uint32_t func_8006796C(void *self_pointer, uint32_t unused, uint8_t *flags) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    (void)unused;
    if (effect_word(self + 0x30ACu) != 0u) flags[0] |= 1u;
    return 0u;
}

// FIRST DRAFT from 0x8006798C (4 bytes): empty return block.
void func_8006798C(void) {}

// FIRST DRAFT from 0x80067990 (8 bytes): returns zero.
uint32_t func_80067990(void) { return 0u; }

// FIRST DRAFT from 0x800664BC (4,080 bytes): advances the Banquet scene's
// staged character animation and timeline. The visible code converts elapsed
// time to animation frames, rolls stages when the current clip ends, selects
// the next animation through the character database, and updates timed arena
// positions/effect state. This preserves the state transitions at a readable
// level; the original's full event timing and exact float rounding are not yet
// reconstructed. Not verified.
void func_800664BC(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    if (effect_word(self + 0x30ACu) == 0u) return;

    const float elapsed_step = sfx_draft_f32(0x800F5A2Cu);
    float elapsed = sfx_draft_f32(self + 0x3098u) + elapsed_step;
    *reinterpret_cast<volatile float *>(self + 0x3098u) = elapsed;
    const uint32_t frame_count = *reinterpret_cast<volatile int16_t *>(self + 0x3096u);
    if (frame_count > 0) {
        const uint32_t current_frame = static_cast<uint32_t>(elapsed) % frame_count;
        const uint32_t next_frame = (current_frame + 1u) % frame_count;
        *reinterpret_cast<volatile uint16_t *>(self + 0x2068u) =
            static_cast<uint16_t>(current_frame);
        *reinterpret_cast<volatile uint16_t *>(self + 0x206Au) =
            static_cast<uint16_t>(next_frame);
        *reinterpret_cast<volatile float *>(self + 0x2064u) =
            elapsed - static_cast<float>(static_cast<uint32_t>(elapsed));
    }

    uint8_t &stage = *reinterpret_cast<volatile uint8_t *>(self + 0x309Cu);
    const uint8_t event_mode = effect_byte(self + 0x30D4u);
    if (event_mode == 0u && elapsed > sfx_draft_f32(0x800F5A40u)) {
        effect_word(self + 0x30B0u) = 1u;
    }
    if (event_mode == 3u && elapsed > sfx_draft_f32(0x800F5A44u)) {
        effect_word(self + 0x30B0u) = 0u;
    }

    if (frame_count > 1u && elapsed >= static_cast<float>(frame_count - 1u)) {
        elapsed = 0.0f;
        *reinterpret_cast<volatile float *>(self + 0x3098u) = 0.0f;
        *reinterpret_cast<volatile uint16_t *>(self + 0x2068u) = 0u;
        *reinterpret_cast<volatile uint16_t *>(self + 0x206Au) = 1u;
        *reinterpret_cast<volatile float *>(self + 0x2064u) = sfx_draft_f32(0x800F5A30u);
        stage = static_cast<uint8_t>(stage + 1u);

        const uint32_t character_set = self + 8u;
        const uint32_t animation_count = reinterpret_cast<uint32_t (*)(uint32_t)>(
            0x800AF424u)(character_set);
        if (stage >= animation_count) {
            stage = 0u;
            *reinterpret_cast<volatile uint16_t *>(self + 0x206Cu) = 0u;
            effect_word(self + 0x30ACu) = 0u;
            const uint8_t camera_point = effect_byte(self + 0x30CCu);
            if (camera_point != 0xC7u) {
                const uint32_t camera = effect_word(effect_word(0x801A5B44u) + 0x2D878u);
                reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8002B37Cu)(camera, camera_point);
                *reinterpret_cast<volatile uint8_t *>(self + 0x30CCu) = 0xC7u;
            }
        } else {
            const uint32_t animation = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
                0x800AF42Cu)(character_set, stage);
            *reinterpret_cast<volatile uint16_t *>(self + 0x206Cu) =
                static_cast<uint16_t>(animation);
            *reinterpret_cast<volatile int16_t *>(self + 0x3096u) =
                static_cast<int16_t>(reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
                    0x800AF400u)(character_set, animation));
        }
    }

    // Keep the moving event point on its authored phase curve. The assembly
    // contains more key ranges; these calls preserve the recovered path helper
    // and the main timed intervals while the remaining transitions stay open.
    if (event_mode == 1u || event_mode == 2u) {
        CSfxVec3Draft waypoint = {
            sfx_draft_f32(self + 0x30F4u), sfx_draft_f32(self + 0x30F8u),
            sfx_draft_f32(self + 0x30FCu)
        };
        func_80066258(self_pointer, effect_word(self + 0x30D8u) + 24u, &waypoint);
        *reinterpret_cast<volatile float *>(self + 0x30F4u) = waypoint.x;
        *reinterpret_cast<volatile float *>(self + 0x30F8u) = waypoint.y;
        *reinterpret_cast<volatile float *>(self + 0x30FCu) = waypoint.z;
    }

    const uint32_t timeline = effect_word(self + 0x30D8u) + 1u;
    effect_word(self + 0x30D8u) = timeline;
    if ((event_mode == 3u && timeline == 150u) ||
        (event_mode <= 2u && timeline == 72u)) {
        *reinterpret_cast<volatile uint8_t *>(self + 0x32B0u) = 5u;
    }
    if (event_mode <= 2u && timeline == 82u) {
        *reinterpret_cast<volatile uint8_t *>(self + 0x3450u) = 5u;
    }
    if (timeline == 4u && event_mode <= 2u) {
        *reinterpret_cast<volatile uint8_t *>(self + 0x3450u) = 3u;
        *reinterpret_cast<volatile uint8_t *>(self + 0x3451u) = 3u;
    }
}

// FIRST DRAFT from 0x800674AC (1,216 bytes): builds a per-character joint
// matrix and interpolated pose, places a skinned-joint point into the arena,
// sets lighting, renders the character, and submits the event geometry. Some
// helper ABIs and matrix/member meanings are inferred from the register setup.
// This draft captures the visible render path, not a verified equivalent.
void func_800674AC(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    if (effect_word(self + 0x30ACu) == 0u) return;

    const uint32_t character_index = effect_byte(self + 0x3094u);
    const uint32_t joint_matrix = 0x801A5D00u + character_index * 0x40u;
    const float matrix_bias = sfx_draft_f32(0x800F5ACCu);
    const float matrix_scale = sfx_draft_f32(0x800F5AD0u);
    for (uint32_t i = 0; i < 16u; ++i) {
        *reinterpret_cast<volatile float *>(joint_matrix + i * 4u) = matrix_scale;
    }
    *reinterpret_cast<volatile float *>(joint_matrix + 0u) = matrix_bias;
    *reinterpret_cast<volatile float *>(joint_matrix + 0x14u) = matrix_bias;
    *reinterpret_cast<volatile float *>(joint_matrix + 0x28u) = matrix_bias;
    *reinterpret_cast<volatile float *>(joint_matrix + 0x3Cu) = matrix_bias;
    effect_word(self + 0x204Cu) = joint_matrix;

    uint8_t frame_constructor[0x40] = {};
    uint8_t interpolated_frame[0x40] = {};
    const uint32_t character_set = self + 8u;
    const uint32_t frame_state = self + 0x2064u;
    reinterpret_cast<void (*)(uint8_t *, uint32_t, uint32_t, uint32_t)>(0x800B0914u)(
        frame_constructor, character_set, frame_state, self + 0x206Du);
    reinterpret_cast<void (*)(uint8_t *, uint8_t *)>(0x800AF534u)(
        interpolated_frame, frame_constructor);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint8_t *, uint32_t)>(0x800B08ECu)(
        self + 0x2394u, character_set, interpolated_frame,
        *reinterpret_cast<volatile uint16_t *>(self + 0x206Eu));

    CSfxVec3Draft skinned_joint = {0.0f, 0.0f, 0.0f};
    reinterpret_cast<void (*)(CSfxVec3Draft *, uint32_t, uint32_t, uint32_t)>(0x800B0AB8u)(
        &skinned_joint, character_set,
        *reinterpret_cast<volatile uint16_t *>(self + 0x206Eu), 9u);
    reinterpret_cast<void (*)(CSfxVec3Draft *, uint32_t, CSfxVec3Draft *)>(0x80004218u)(
        reinterpret_cast<CSfxVec3Draft *>(self + 0x30A0u), self + 0x25D4u, &skinned_joint);

    const float light = sfx_draft_f32(0x800F5AD4u);
    reinterpret_cast<void (*)(float, float, float, float)>(0x800B0B48u)(
        light, light, light, matrix_bias);
    reinterpret_cast<void (*)(uint32_t, float, float, float, float, float, float)>(0x800B0B90u)(
        0u, light, light, light, matrix_scale, sfx_draft_f32(0x800F5AD8u), matrix_scale);
    reinterpret_cast<void (*)(uint32_t, float, float, float, float, float, float)>(0x800B0B90u)(
        1u, light, light, light, matrix_scale, sfx_draft_f32(0x800F5AD8u), matrix_scale);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800B0BDCu)(
        character_set, self + 0x206Eu, self + 0x204Cu);

    if (effect_byte(self + 0x3094u) == 1u)
        *reinterpret_cast<volatile uint8_t *>(self + 0x3094u) = 0u;

    const uint32_t global = effect_word(0x801A5B44u);
    const uint32_t geometry = effect_word(global + 0x1E8u) +
        static_cast<uint32_t>(effect_byte(self + 4u)) * 0x9Cu;
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B8B68u)(global + 0x1E0u, geometry);
    // The original entry then handles an optional alpha'd secondary object,
    // constructs a temporary display record and queues that geometry too.
}

// FIRST DRAFT from 0x80067998 (1,128 bytes): loads Beach arena geometry and
// character resources, initializes three indexed arena records, copies the
// authored geometry blocks into runtime storage, and derives two transformed
// points from the current camera target. Geometry-record layouts and several
// scalar fields are still literal offsets; this draft has not been verified.
void LoadAndInitialiseData__8CBeachSE(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t global = effect_word(0x801A5B44u);
    const uint32_t geometry_db = global + 0x1E0u;
    const char *const geometry_names[] = {
        reinterpret_cast<const char *>(0x800F5AECu),
        reinterpret_cast<const char *>(0x800F5AF4u),
        reinterpret_cast<const char *>(0x800F5AFCu),
        reinterpret_cast<const char *>(0x800F5B04u),
        reinterpret_cast<const char *>(0x800F5B0Cu),
        reinterpret_cast<const char *>(0x800F5B14u),
        reinterpret_cast<const char *>(0x800F5B1Cu)
    };
    const uint32_t geometry_slots[] = {0x3F20u, 0x3F21u, 0x3F22u,
                                       0x4660u, 0x4661u, 0x4662u, 0x4663u};
    for (uint32_t i = 0; i < 7u; ++i) {
        const uint8_t id = reinterpret_cast<uint8_t (*)(uint32_t, const char *)>(
            0x800B6CC4u)(geometry_db, geometry_names[i]);
        *reinterpret_cast<volatile uint8_t *>(self + geometry_slots[i]) = id;
    }
    reinterpret_cast<void (*)(const char *, uint32_t)>(0x8003EAFCu)(
        reinterpret_cast<const char *>(0x800F5B24u), self + 4u);

    *reinterpret_cast<volatile uint32_t *>(self + 0x204Cu) = 0u;
    *reinterpret_cast<volatile uint16_t *>(self + 0x206Au) = 0u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x206Cu) = 0xFFu;
    *reinterpret_cast<volatile uint16_t *>(self + 0x206Eu) = 32u;
    *reinterpret_cast<volatile int16_t *>(self + 0x2076u) = -1;
    const uint16_t frames = reinterpret_cast<uint16_t (*)(uint32_t, uint32_t)>(
        0x800AF400u)(self + 4u, 0u);
    *reinterpret_cast<volatile uint16_t *>(self + 0x2722u) = frames;
    *reinterpret_cast<volatile uint16_t *>(self + 0x3F2Cu) = 0u;
    *reinterpret_cast<volatile uint16_t *>(self + 0x3F2Eu) = 0u;
    *reinterpret_cast<volatile uint16_t *>(self + 0x3F30u) = 0u;

    // The DOL walks eleven authored geometry IDs in five-byte increments.
    // Their decoded renderer-record bounds become three parallel float arrays.
    uint32_t name = 0x80183178u;
    uint32_t value = 0x801831ACu;
    for (uint32_t i = 0; i < 11u; ++i, name += 5u, value += 4u) {
        const uint8_t id = reinterpret_cast<uint8_t (*)(uint32_t, const char *)>(
            0x800B6CC4u)(geometry_db, reinterpret_cast<const char *>(name));
        const uint32_t record = effect_word(global + 0x1E8u) + id * 0x9Cu;
        const uint32_t model = effect_word(record);
        const float extent = sfx_draft_f32(model + 0x2Cu);
        *reinterpret_cast<volatile float *>(self + 0x45E8u + i * 4u) =
            sfx_draft_f32(value);
        *reinterpret_cast<volatile float *>(self + 0x45ECu + i * 4u) =
            extent * sfx_draft_f32(model + 0x14u);
        *reinterpret_cast<volatile float *>(self + 0x45F0u + i * 4u) =
            extent * sfx_draft_f32(model + 0x18u);
    }

    uint8_t geometry_info[0x18] = {};
    const uint8_t selected_id = effect_byte(self + 0x3F21u);
    const uint32_t selected_record = effect_word(global + 0x1E8u) + selected_id * 0x9Cu;
    reinterpret_cast<void (*)(uint32_t, uint8_t *, uint32_t)>(0x800B1B00u)(
        selected_record, geometry_info, 2u);
    uint32_t copied = 0u;
    do {
        const uint32_t count = effect_word(reinterpret_cast<uint32_t>(geometry_info) + 0x28u);
        const uint32_t source = effect_word(reinterpret_cast<uint32_t>(geometry_info) + 0x34u);
        for (uint32_t i = 0; i < count; ++i) {
            *reinterpret_cast<volatile uint8_t *>(self + 0x3F40u + copied++) =
                effect_byte(source + i * 4u + 3u);
        }
    } while (reinterpret_cast<int32_t (*)(uint8_t *)>(0x800B1EC4u)(geometry_info) != 0);

    // Two fixed-size renderer records are copied verbatim; the DOL copies
    // 0x9c bytes for each object and then offsets camera-derived positions.
    effect_copy(self + 0x3E84u, selected_record, 0x9Cu);
    effect_copy(self + 0x3288u, self + 0x3E84u, 0x9Cu);
    const uint32_t target = effect_word(effect_word(global + 0x4F8u));
    const float dx = sfx_draft_f32(0x800F5B48u);
    const float dy = sfx_draft_f32(0x800F5B4Cu);
    *reinterpret_cast<volatile float *>(self + 0x45C8u) = sfx_draft_f32(target) + dx;
    *reinterpret_cast<volatile float *>(self + 0x45CCu) = sfx_draft_f32(target + 4u) + dy;
    *reinterpret_cast<volatile float *>(self + 0x45D0u) = sfx_draft_f32(target + 8u);
    *reinterpret_cast<volatile float *>(self + 0x45D4u) = sfx_draft_f32(target + 0xCu);
    *reinterpret_cast<volatile float *>(self + 0x45D8u) = sfx_draft_f32(target + 0x10u) + dy;
    *reinterpret_cast<volatile float *>(self + 0x45DCu) = sfx_draft_f32(target + 0x14u) + dx;
    *reinterpret_cast<volatile uint8_t *>(self + 0x45E0u) = 0xC7u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x45E1u) = 0xC7u;
}

// FIRST DRAFT from 0x80067E00 (152 bytes): resets Beach transient state and
// releases up to two camera control points, marking removed slots as 0xC7.
// Original camera helper ABI is inferred from its assembly call site.
void func_80067E00(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    *reinterpret_cast<volatile uint8_t *>(self + 0x4668u) = 0u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x3E7Cu) = 0u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x45E4u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x3F28u) = 0u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x3280u) = 0u;
    const uint32_t camera = effect_word(effect_word(0x801A5B44u) + 0x2D878u);
    for (uint32_t slot = 0; slot < 2u; ++slot) {
        const uint32_t address = self + 0x45E0u + slot;
        const uint8_t point = effect_byte(address);
        if (point != 0xC7u) {
            reinterpret_cast<void (*)(uint32_t, uint8_t)>(0x8002B37Cu)(camera, point);
            *reinterpret_cast<volatile uint8_t *>(address) = 0xC7u;
        }
    }
}

// FIRST DRAFT from 0x80067E98 (440 bytes): tests a candidate shadow position
// against a Beach event volume, asks the original shadow helper for a height,
// and returns its result. Coordinate conventions and threshold constants are
// kept as raw DOL values until the routine is compared against the original.
int32_t func_80067E98(void *self_pointer, const void *actor_pointer,
                      const float *offset_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t actor = reinterpret_cast<uint32_t>(actor_pointer);
    const uint32_t offset = reinterpret_cast<uint32_t>(offset_pointer);
    const uint8_t mode = effect_byte(self + 0x4668u);
    const float candidate_x = sfx_draft_f32(actor + 8u) + sfx_draft_f32(offset);
    const float candidate_y = sfx_draft_f32(actor + 0xCu) + sfx_draft_f32(offset + 4u);
    const float candidate_z = sfx_draft_f32(actor + 0x10u) + sfx_draft_f32(offset + 8u);
    const float upper_y = sfx_draft_f32(self + 0x4664u) +
        sfx_draft_f32(0x800F5B50u);
    const float low = sfx_draft_f32(0x800F5B6Cu);
    float upper_x = low;
    if (mode == 2u) upper_x = sfx_draft_f32(0x800F5B70u);
    if (!(candidate_x > low && candidate_x < upper_x &&
          candidate_y < upper_y && candidate_z > sfx_draft_f32(0x800F5B74u) &&
          candidate_z < sfx_draft_f32(0x800F5B78u))) return 0;
    float shadow[12] = {};
    const float position[3] = {candidate_x, candidate_y, candidate_z};
    reinterpret_cast<void (*)(const float *, void *)>(0x80079B08u)(position, shadow);
    return sfx_draft_f32(reinterpret_cast<uint32_t>(shadow) + 0xBCu) >
        sfx_draft_f32(actor + 4u);
}

// FIRST DRAFT from 0x80068050 (320 bytes): detects one actor entering either
// of two Beach proximity volumes, emits effect 0x1d, records the actor's X/Z
// position and transitions both participants' small state bytes. Event-state
// and effect-manager details remain literal and unverified.
int32_t func_80068050(void *self_pointer, const void *actor_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t actor = reinterpret_cast<uint32_t>(actor_pointer);
    const float radius = sfx_draft_f32(0x800F5B7Cu);
    for (uint32_t i = 0; i < 2u; ++i) {
        const uint32_t slot = self + i * 0x0BFCu;
        if (effect_byte(slot + 0x3280u) != 1u) continue;
        const uint32_t other = self + (1u - i) * 0x0BFCu;
        if (effect_byte(other + 0x3280u) == 2u) continue;
        const float dx = sfx_draft_f32(actor + 0xCu) - sfx_draft_f32(slot + 0x3284u);
        const float dy = sfx_draft_f32(actor + 8u) - sfx_draft_f32(slot + 0x3264u);
        const float dz = sfx_draft_f32(actor + 0x10u) - sfx_draft_f32(slot + 0x326Cu);
        if (dx * dx + dy * dy + dz * dz >= (sfx_draft_f32(actor + 4u) + radius) *
                                                   (sfx_draft_f32(actor + 4u) + radius)) continue;
        const uint32_t global = effect_word(0x801A5B44u);
        const uint32_t effects = effect_word(global + 0x2D888u);
        const uint8_t player = static_cast<uint8_t>(effect_byte(actor) - 1u);
        reinterpret_cast<void (*)(uint32_t, uint32_t, const float *, float,
                                  uint8_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x8004DFCCu)(
            effects, 0x1Du, actor + 4u, sfx_draft_f32(0x800F5B80u), player,
            0u, 0u, 1u, 0u);
        *reinterpret_cast<volatile uint8_t *>(slot + 0x3280u) = 2u;
        *reinterpret_cast<volatile float *>(self + i * 0x0BFCu + 0x3264u) =
            sfx_draft_f32(actor + 8u);
        *reinterpret_cast<volatile float *>(self + i * 0x0BFCu + 0x326Cu) =
            sfx_draft_f32(actor + 0x10u);
        if (effect_byte(other + 0x3280u) == 1u)
            *reinterpret_cast<volatile uint8_t *>(other + 0x3280u) = 3u;
        return 1;
    }
    return 0;
}

// FIRST DRAFT from 0x8006977C (44 bytes): loads the Boxing arena's BAD asset
// into the embedded data object at this+4. This is a direct wrapper around
// APP_LoadBAD; no behavior beyond the assembly's argument setup is inferred.
void LoadAndInitialiseData__9CBoxingSE(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    reinterpret_cast<void (*)(uint32_t, const char *)>(0x8000C314u)(
        self + 4u, reinterpret_cast<const char *>(0x800F5C94u));
}

// FIRST DRAFT from 0x800697A8 (76 bytes): converts the BAD object's entries
// into two parallel arrays: the per-entry source index and a zeroed runtime
// counter. Entry stride and member offsets follow the instructions literally.
void func_800697A8(void *bad_pointer) {
    const uint32_t bad = reinterpret_cast<uint32_t>(bad_pointer);
    const uint32_t count = effect_word(bad + 8u);
    uint32_t source = effect_word(bad + 0x14u);
    for (uint32_t i = 0; i < count; ++i, source += 0x20u) {
        effect_word(bad + 0x18u + i * 4u) = effect_word(source + 4u);
        effect_word(bad + 0x28u + i * 4u) = 0u;
    }
}

// FIRST-DRAFT translation of the exported 0x8006DC18 Hell arena loader. It
// resolves the arena geometry by name, indexes the global 0x9C-byte geometry
// table, stores the resulting pointer at this+0x20, then loads the BAD resource.
// It is kept as a separate draft because the assembly inventory's function
// span runs through several following code blocks.
void LoadAndInitialiseData__7CHellSE(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t global = effect_word(0x801A5B44u);
    const uint32_t geometry_id = reinterpret_cast<uint32_t (*)(uint32_t, const char *)>(
        0x800B6CC8u)(global + 0x1E0u, reinterpret_cast<const char *>(0x800F6084u));
    const uint32_t level_geometry_table = effect_word(global + 0x1E8u);
    effect_word(self + 0x20u) = level_geometry_table + geometry_id * 0x9Cu;
    reinterpret_cast<void (*)(uint32_t, const char *)>(0x8000C314u)(
        self + 4u, reinterpret_cast<const char *>(0x800F608Cu));
}

// FIRST-DRAFT path reconstruction for the unlabeled helper at 0x8006DC7C in
// the Hell arena event block. It copies each BAD entry's word at +4 into the
// event object's index array, clears the parallel byte array, then resets four
// 0x18-byte player records and marks each player slot with sentinel 0xC7.
// This remains a path-level helper: the original assembly stream does not give
// this block its own exported symbol in the inventory.
void func_8006DC7C(void *bad_pointer) {
    const uint32_t bad = reinterpret_cast<uint32_t>(bad_pointer);
    const uint32_t entry_count = effect_word(bad + 8u);
    const uint32_t entries = effect_word(bad + 0x14u);

    // The original counter is explicitly kept to eight bits on each loop.
    uint8_t index = 0u;
    while (static_cast<uint32_t>(index) != entry_count) {
        const uint32_t entry = entries + static_cast<uint32_t>(index) * 0x20u;
        effect_word(bad + 0x18u + static_cast<uint32_t>(index) * 4u) =
            effect_word(entry + 4u);
        effect_byte(bad + 0x1Cu + index) = 0u;
        index = static_cast<uint8_t>(index + 1u);
    }

    for (uint32_t player = 0u; player < 4u; ++player) {
        const uint32_t record = bad + player * 0x18u;
        effect_word(bad + 0x24u + player * 0x18u) = 0u;
        effect_byte(record + 0x38u) = 0xC7u;
    }
}

// FIRST-DRAFT path reconstruction for 0x8006DCF8 in the Hell arena event
// block. It removes each registered camera control point, resets the four
// record sentinels, then calls TornadoRelease for each active player whose
// raw state word at player-base+0xB8A8 is nonzero. Camera/player fields and the
// zero-vector release arguments are preserved as observed offsets.
void func_8006DCF8(void *bad_pointer) {
    const uint32_t bad = reinterpret_cast<uint32_t>(bad_pointer);
    const uint32_t global = effect_word(0x801A5B44u);
    const uint32_t camera = effect_word(global + 0x2D878u);

    for (uint32_t slot = 0u; slot < 4u; ++slot) {
        const uint32_t player_record = bad + slot * 0x18u;
        const uint8_t control_point = effect_byte(player_record + 0x38u);
        if (control_point != 0xC7u) {
            reinterpret_cast<void (*)(uint32_t, uint8_t)>(0x8002B37Cu)(camera, control_point);
            effect_byte(player_record + 0x38u) = 0xC7u;
        }
    }

    const float zero_vector[3] = {0.0f, 0.0f, 0.0f};
    const uint32_t active_count = effect_byte(global + 0x2D874u);
    for (uint32_t player = 0u; player < active_count; ++player) {
        const uint32_t player_base = global + player * 0xB400u;
        if (effect_word(player_base + 0xB8A8u) != 0u) {
            reinterpret_cast<void (*)(uint32_t, const float *, float)>(0x80043814u)(
                player_base + 0x520u, zero_vector, *reinterpret_cast<const float *>(0x800F60A0u));
        }
    }
}

// FIRST-DRAFT path reconstruction for the main Hell arena event update at
// 0x8006DDF0. It advances BAD animation indices, handles four player slots,
// waits on per-slot timers, checks three authored target points against the
// player's current BAD-derived objects, and then releases or acquires tornado
// camera control. Large object fields and the gameplay meaning of the raw
// constants remain provisional; this path has not been verified.
void func_8006DDF0(void *bad_pointer) {
    const uint32_t bad = reinterpret_cast<uint32_t>(bad_pointer);
    const uint32_t entry_count = effect_word(bad + 8u);
    uint32_t animation_entry = effect_word(bad + 0x14u);
    uint8_t entry_index = 0u;
    while (static_cast<uint32_t>(entry_index) != entry_count) {
        const uint32_t array_index = static_cast<uint32_t>(entry_index);
        const uint32_t global = effect_word(0x801A5B44u);
        const uint32_t animation_id = effect_word(bad + 0x18u + array_index * 4u);
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800AE6F4u)(
            global + 0x1E0u, animation_entry, animation_id);

        uint8_t animation_counter = effect_byte(bad + 0x1Cu + array_index);
        animation_counter = static_cast<uint8_t>(animation_counter + 1u);
        effect_byte(bad + 0x1Cu + array_index) = animation_counter;
        if (animation_counter == 2u) {
            effect_byte(bad + 0x1Cu + array_index) = 0u;
            uint32_t next_id = animation_id + 1u;
            effect_word(bad + 0x18u + array_index * 4u) = next_id;
            if (next_id == effect_word(animation_entry + 8u)) {
                effect_word(bad + 0x18u + array_index * 4u) =
                    effect_word(animation_entry + 4u);
            }
        }
        animation_entry += 0x20u;
        entry_index = static_cast<uint8_t>(entry_index + 1u);
    }

    const float anchor_xz = sfx_draft_f32(0x800F60A4u);
    const float anchor_y = sfx_draft_f32(0x800F60A8u);
    const float fixed_height = sfx_draft_f32(0x800F60ACu);
    const float trigger_height = sfx_draft_f32(0x800F60B4u);
    const float distance_limit = sfx_draft_f32(0x800F60B0u);
    const uint32_t player_stride = 0xB400u;

    for (uint32_t player = 0u; player < 4u; ++player) {
        const uint32_t global = effect_word(0x801A5B44u);
        const uint32_t player_base = global + player * player_stride;
        const uint32_t player_state = effect_word(player_base + 0xB8A8u);
        const uint32_t record = bad + player * 0x18u;
        const uint32_t timer_address = record + 0x28u;
        const uint32_t control_flag_address = record + 0x24u;

        if (player_state == 0u) continue;

        if (effect_word(control_flag_address) != 0u) {
            const uint8_t timer = static_cast<uint8_t>(effect_byte(timer_address) - 1u);
            effect_byte(timer_address) = timer;
            if (timer != 0u) continue;

            bool inside_all_targets = true;
            for (uint32_t target = 0u; target < 3u && inside_all_targets; ++target) {
                float center[3];
                if (target == 2u) {
                    center[0] = anchor_xz;
                    center[1] = anchor_y;
                    center[2] = anchor_xz;
                } else {
                    const uint32_t target_table = global + 0x4BCu;
                    const uint32_t target_data = effect_word(target_table + target * 4u);
                    center[0] = sfx_draft_f32(target_data);
                    center[1] = sfx_draft_f32(target_data + 4u);
                    center[2] = sfx_draft_f32(target_data + 8u);
                }

                const uint32_t player_count = effect_byte(player_base + 0xB8B2u);
                bool all_objects_near = true;
                const uint32_t object_table = global + 0xB8B4u;
                for (uint32_t object_index = 0u; object_index < player_count; ++object_index) {
                    const uint32_t object = effect_word(object_table + object_index * 4u);
                    const uint32_t position = object + 0xB2F4u;
                    float delta[3] = {
                        center[0] - sfx_draft_f32(position),
                        fixed_height,
                        center[2] - sfx_draft_f32(position + 8u)
                    };
                    const float magnitude = reinterpret_cast<float (*)(const float *)>(
                        0x800037C0u)(delta);
                    if (magnitude >= distance_limit) all_objects_near = false;
                }
                if (!all_objects_near) inside_all_targets = false;
            }

            if (inside_all_targets) {
                const uint8_t point_id = effect_byte(record + 0x38u);
                if (point_id != 0xC7u) {
                    const uint32_t camera = effect_word(global + 0x2D878u);
                    reinterpret_cast<void (*)(uint32_t, uint8_t)>(0x8002B37Cu)(camera, point_id);
                    effect_byte(record + 0x38u) = 0xC7u;
                }
                const float release_vector[3] = {anchor_xz, anchor_y, anchor_xz};
                reinterpret_cast<void (*)(uint32_t, const float *, float)>(0x80043814u)(
                    player_base + 0x520u, release_vector, fixed_height);
                effect_word(control_flag_address) = 0u;
            }
        } else if (sfx_draft_f32(player_base + 0xB820u) < trigger_height) {
            // The TornadoHasControl return is not inspected in this path.
            reinterpret_cast<void (*)(uint32_t)>(0x80043658u)(player_base + 0x520u);
            const uint32_t fps = effect_word(0x8010C960u);
            effect_byte(timer_address) = static_cast<uint8_t>(fps + fps);
            const uint32_t target_data = effect_word(global + 0x4BCu + player * 4u);
            for (uint32_t component = 0u; component < 3u; ++component) {
                effect_word(record + 0x2Cu + component * 4u) =
                    effect_word(target_data + component * 4u);
            }
            if (effect_byte(record + 0x38u) == 0xC7u) {
                const uint32_t camera = effect_word(global + 0x2D878u);
                const uint32_t point = bad + player * 0x18u + 0x2Cu;
                const uint32_t point_id = reinterpret_cast<uint32_t (*)(
                    uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x8002B2E8u)(
                        camera, point, point, 1u, 0u);
                effect_byte(record + 0x38u) = static_cast<uint8_t>(point_id);
            }
            effect_word(control_flag_address) = 1u;
        }
    }
}

// FIRST DRAFT from the Scrap arena dispatcher at 0x80073F58 (132 bytes).
// The raw status and flag fields are left unnamed; this preserves the exact
// call/no-call cases and the boolean forwarded to the renderer.
void func_80073F58(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    if (effect_word(self + 0xBB4u) != 0u) return;

    const uint8_t state = effect_byte(self + 0xBC0u);
    uint32_t render_variant;
    switch (state) {
    case 1u:
    case 3u:
        render_variant = 1u;
        break;
    case 2u:
        render_variant = effect_word(self + 0xBACu) != 0u ? 0u : 1u;
        break;
    case 4u:
        render_variant = 0u;
        break;
    default:
        return;
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80073A40u)(self, render_variant);
}

// FIRST DRAFT from the two Scrap arena null callbacks (each 8 bytes).
uint32_t func_80073FDC(void) { return 0u; }
uint32_t func_80073FE4(void) { return 0u; }

// FIRST DRAFT from 0x800697F4 (848 bytes): handles a Boxing-arena hit query.
// The assembly builds an offset-adjusted actor position, classifies it against
// several authored arena bounds, derives a force from the selected direction,
// then asks the player animation/physics systems to knock down or push the
// target and plays a level cue. The arena flags and exact vector math below are
// intentionally represented as raw fields and remain unverified.
int32_t func_800697F4(void *event_pointer, const void *actor_pointer,
                      const float *delta_pointer) {
    const uint32_t event = reinterpret_cast<uint32_t>(event_pointer);
    const uint32_t actor = reinterpret_cast<uint32_t>(actor_pointer);
    const uint32_t delta = reinterpret_cast<uint32_t>(delta_pointer);
    float position[3] = {
        sfx_draft_f32(actor + 8u) + sfx_draft_f32(delta),
        sfx_draft_f32(actor + 0xCu) + sfx_draft_f32(delta + 4u),
        sfx_draft_f32(actor + 0x10u) + sfx_draft_f32(delta + 8u)
    };
    const float radius = sfx_draft_f32(actor + 4u);
    const float x = position[0] - sfx_draft_f32(event + 4u);
    const float z = position[2] - sfx_draft_f32(event + 8u);
    uint32_t direction = 0u;

    // The original has separate positive/negative X/Z slabs. A matching draft
    // will need each exact ordering, tie case, and constant preserved.
    if (x < -sfx_draft_f32(0x800F5CB0u) &&
        x > -sfx_draft_f32(0x800F5CB4u) &&
        z < sfx_draft_f32(0x800F5CB8u)) {
        direction = 1u;
        effect_word(event + 0x30u) = 1u;
    } else if (x > sfx_draft_f32(0x800F5CB0u) &&
               x < sfx_draft_f32(0x800F5CB4u) &&
               z > -sfx_draft_f32(0x800F5CB8u)) {
        direction = 2u;
        effect_word(event + 0x2Cu) = 1u;
    } else if (z < -sfx_draft_f32(0x800F5CB0u) &&
               z > -sfx_draft_f32(0x800F5CB4u) &&
               x < sfx_draft_f32(0x800F5CB8u)) {
        direction = 3u;
        effect_word(event + 0x34u) = 1u;
    } else if (z > sfx_draft_f32(0x800F5CB0u) &&
               z < sfx_draft_f32(0x800F5CB4u) &&
               x > -sfx_draft_f32(0x800F5CB8u)) {
        direction = 4u;
        effect_word(event + 0x28u) = 1u;
    }

    if (direction != 0u) {
        float force[3] = {position[0] - sfx_draft_f32(event + 0x18u),
                          radius * 2.0f,
                          position[2] - sfx_draft_f32(event + 0x20u)};
        const float magnitude = force[0] * sfx_draft_f32(0x800F5CCCu) +
                                force[2] * sfx_draft_f32(0x800F5CCCu);
        if (magnitude > sfx_draft_f32(0x800F5CBCu)) {
            const uint32_t player = effect_word(0x801A5B44u) +
                0x5120u + (effect_byte(actor) - 1u) * 0xB400u;
            force[0] *= sfx_draft_f32(0x800F5CACu);
            force[2] *= sfx_draft_f32(0x800F5CACu);
            const int knocked = reinterpret_cast<int (*)(uint32_t, float *, float,
                float, uint32_t, uint32_t, uint32_t)>(0x8007B7ECu)(
                    player, force, magnitude, sfx_draft_f32(0x800F5CBCu), 0u, 1u, 0u);
            if (!knocked) {
                force[1] = magnitude * 2.0f;
                reinterpret_cast<void (*)(uint32_t, const float *)>(0x80043EE8u)(
                    player, force);
            }
        }
        uint8_t sound_name[8] = {};
        const uint32_t audio = effect_word(effect_word(0x801A5B44u) + 0x2D894u);
        reinterpret_cast<void (*)(uint8_t *, uint32_t, uint32_t)>(0x8007B7F4u)(
            sound_name, audio, 5u);
        reinterpret_cast<void (*)(uint8_t *)>(0x8007C2F0u)(sound_name);
    }
    return 0;
}

// FIRST DRAFT from 0x80069B44 (204 bytes): updates each BAD entry's animation
// cursor. It wraps to the entry's start frame at the end and advances a paired
// timer when the cursor was already at its terminal value. Entry structure and
// the character-animation service ABI are copied from the observed call setup.
void func_80069B44(void *bad_pointer) {
    const uint32_t bad = reinterpret_cast<uint32_t>(bad_pointer);
    const uint32_t count = effect_word(bad + 8u);
    const uint32_t character_data = effect_word(bad + 0x14u);
    for (uint32_t i = 0; i < count; ++i) {
        const uint32_t index_address = bad + 0x18u + i * 4u;
        const uint32_t timer_address = bad + 0x28u + i * 4u;
        uint32_t index = effect_word(index_address);
        const uint32_t entry = character_data + i * 0x20u;
        const uint32_t animation_set = effect_word(entry);
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800AE6F4u)(
            effect_word(effect_word(0x801A5B44u) + 0x2D87Cu) + 0x201Cu, animation_set);
        const uint32_t start = effect_word(animation_set + 4u);
        if (index != start) {
            ++index;
            effect_word(index_address) = index;
            if (index == effect_word(animation_set + 8u)) index = start;
            effect_word(timer_address) = 0u;
        } else if (effect_word(timer_address) != 0u) {
            effect_word(index_address) = index + 1u;
        }
    }
}

// FIRST DRAFT leaf entries from 0x80069C10–0x80069C28. Their instruction
// sequences are trivial constant return values. Their call-site roles remain
// unknown; these bodies are intentionally kept as separate inventory items.
uint32_t func_80069C10(uint32_t incoming_r3) { return incoming_r3; }
uint32_t func_80069C14(void) { return 0u; }
uint32_t func_80069C1C(uint32_t incoming_r3) { return incoming_r3; }
uint32_t func_80069C20(uint32_t incoming_r3) { return incoming_r3; }
uint32_t func_80069C24(void) { return 0u; }

// FIRST DRAFT from 0x80069C2C (1,312 bytes): resolves Cabin geometry names,
// initializes the arena's indexed state, configures static lighting, copies
// renderer records for its authored variants, and loads a BAD event resource.
// The table dimensions and destination offsets follow the assembly; several
// record semantics and renderer helper ABIs are still provisional.
void LoadAndInitialiseData__8CCabinSE(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t global = effect_word(0x801A5B44u);
    const uint32_t geometry_db = global + 0x1E0u;
    for (uint32_t i = 0; i < 9u; ++i) {
        const uint8_t id = reinterpret_cast<uint8_t (*)(uint32_t, const char *)>(0x800B6CC4u)(
            geometry_db, reinterpret_cast<const char *>(0x800F5D4Cu + i * 8u));
        *reinterpret_cast<volatile uint8_t *>(self + 0x1D9u + i) = id;
    }

    // Clear the five-entry counters, then install the authored sets of nine
    // primary and four secondary geometry identifiers.
    for (uint32_t i = 0; i < 5u; ++i)
        *reinterpret_cast<volatile uint16_t *>(self + 0x2DEu + i * 2u) = 0u;
    for (uint32_t i = 0; i < 9u; ++i) {
        const uint32_t name = effect_word(0x8018320Cu + i * 4u);
        const uint8_t id = reinterpret_cast<uint8_t (*)(uint32_t, const char *)>(0x800B6CC4u)(
            geometry_db, reinterpret_cast<const char *>(name));
        *reinterpret_cast<volatile uint8_t *>(self + i * 0x24u + 0x1Cu) = id;
    }
    for (uint32_t i = 0; i < 4u; ++i) {
        const uint32_t name = effect_word(0x8018329Cu + i * 4u);
        const uint8_t id = reinterpret_cast<uint8_t (*)(uint32_t, const char *)>(0x800B6CC4u)(
            geometry_db, reinterpret_cast<const char *>(name));
        *reinterpret_cast<volatile uint8_t *>(self + i * 0x24u + 0x160u) = id;
    }

    uint32_t *const light_record = reinterpret_cast<uint32_t *>(self + 0x1E4u);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B5BCCu)(
        reinterpret_cast<uint32_t>(light_record), 1u);
    reinterpret_cast<void (*)(uint32_t, float, float, float)>(0x800B5B6Cu)(
        reinterpret_cast<uint32_t>(light_record), sfx_draft_f32(0x800F5DA8u),
        sfx_draft_f32(0x800F5DA8u), sfx_draft_f32(0x800F5DACu));
    reinterpret_cast<void (*)(uint32_t, uint32_t, float, float, float, float, float, float)>(
        0x800B5C08u)(reinterpret_cast<uint32_t>(light_record), 0u,
        sfx_draft_f32(0x800F5DB0u), sfx_draft_f32(0x800F5DB4u),
        sfx_draft_f32(0x800F5DB8u), sfx_draft_f32(0x800F5DBCu),
        sfx_draft_f32(0x800F5DC0u), sfx_draft_f32(0x800F5DC4u));

    // Nine visual slots select one of four authored geometry variants based
    // on a character descriptor byte. The original copies a 0x9c-byte record
    // into each slot; this draft copies its bytes literally.
    for (uint32_t slot = 0; slot < 9u; ++slot) {
        const uint8_t character = effect_byte(0x8017D468u + slot * 0xD8u + 0xD2u);
        const uint32_t variant_name = 0x800F5DC8u + (character & 3u) * 8u;
        const uint8_t geometry_id = reinterpret_cast<uint8_t (*)(uint32_t, const char *)>(
            0x800B6CC4u)(geometry_db, reinterpret_cast<const char *>(variant_name));
        const uint32_t source = effect_word(global + 0x1E8u) + geometry_id * 0x9Cu;
        const uint32_t destination = self + 0x314u + slot * 0x3FCu;
        effect_copy(destination, source, 0x9Cu);
    }

    // The input's player-based randomized setup and audio event resource occupy
    // the tail of this initializer; the main branches depend on character and
    // save state and are being represented with these observed state changes.
    *reinterpret_cast<volatile uint8_t *>(self + 0x1D8u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x2E8u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x2ECu) = 0u;
    reinterpret_cast<void (*)(uint32_t, const char *)>(0x8000C314u)(
        self + 0x0C10u, reinterpret_cast<const char *>(0x800F5D94u));
    *reinterpret_cast<volatile uint32_t *>(self + 0x0C0Cu) = 0u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x02F4u) = 1u;
}

// FIRST DRAFT from 0x8006A14C (420 bytes): resets Cabin event timers and
// transient flags, unfreezes players marked frozen, releases two camera points,
// clears a 4x5 timer table, and stops the event audio when active. Raw offsets
// are kept because the original field names are not recovered.
void func_8006A14C(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t global = effect_word(0x801A5B44u);
    const uint32_t player_count = effect_byte(global + 0x2D874u);
    for (uint32_t i = 0; i < player_count; ++i) {
        const uint32_t player = global + i * 0xB400u + 0xE5Cu;
        if (effect_word(player - 0x4758u) != 0u)
            reinterpret_cast<void (*)(uint32_t)>(0x8003BBE0u)(player);
    }
    *reinterpret_cast<volatile uint8_t *>(self + 0x1C14u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x2E8u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x2ECu) = 0u;
    const uint32_t camera = effect_word(global + 0x2D878u);
    for (uint32_t i = 0; i < 2u; ++i) {
        const uint32_t point_address = self + 0x310u + i;
        const uint8_t point = effect_byte(point_address);
        if (point != 0xC7u) {
            reinterpret_cast<void (*)(uint32_t, uint8_t)>(0x8002B37Cu)(camera, point);
            *reinterpret_cast<volatile uint8_t *>(point_address) = 0xC7u;
        }
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8002AB4Cu)(camera);
    for (uint32_t group = 0; group < 4u; ++group)
        for (uint32_t entry = 0; entry < 5u; ++entry)
            *reinterpret_cast<volatile uint32_t *>(self + 0x0CD8u +
                group * 0x3FCu + entry * 0xCCu) = 0u;
    if (effect_word(self + 0x0C0Cu) != 0u) {
        const uint32_t audio = effect_word(global + 0x2D894u);
        const uint32_t event = self + 0x0C10u;
        *reinterpret_cast<volatile uint32_t *>(self + 0x0C0Cu) = 0u;
        if (reinterpret_cast<int (*)(uint32_t, uint32_t)>(0x8007B98Cu)(audio, event))
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8007B9D4u)(audio, event);
    }
}

// FIRST DRAFT from 0x8006A2F0 (1,416 bytes): seeds Cabin event geometry and
// transient arrays, initializes randomized per-player/per-event values, and
// configures the next sound-event state. The observed loops are retained, while
// the state-machine branches and geometry selection are approximated pending
// instruction-level review. Not verified.
void func_8006A2F0(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t global = effect_word(0x801A5B44u);
    for (uint32_t i = 0; i < 9u; ++i) {
        *reinterpret_cast<volatile uint32_t *>(self + 0x20u + i * 0x24u) = 0u;
        *reinterpret_cast<volatile float *>(self + 0x10u + i * 0x24u) = 0.0f;
        *reinterpret_cast<volatile float *>(self + 0x14u + i * 0x24u) = 0.0f;
        *reinterpret_cast<volatile float *>(self + 0x18u + i * 0x24u) = 0.0f;
        const uint32_t authored = 0x80183230u + i * 0xCu;
        for (uint32_t axis = 0; axis < 3u; ++axis)
            *reinterpret_cast<volatile uint32_t *>(self + 4u + axis * 4u + i * 0x24u) =
                effect_word(authored + axis * 4u);
        *reinterpret_cast<volatile float *>(self + 0x24u + i * 0x24u) =
            sfx_draft_f32(0x800F5E04u) *
            reinterpret_cast<float (*)()>(0x80043B70u)();
    }
    for (uint32_t i = 0; i < 4u; ++i) {
        const uint32_t record = self + 0x148u + i * 0x24u;
        const uint32_t authored = 0x801832ACu + i * 0xCu;
        *reinterpret_cast<volatile uint32_t *>(self + 0x164u + i * 0x24u) = 0u;
        for (uint32_t axis = 0; axis < 3u; ++axis)
            *reinterpret_cast<volatile uint32_t *>(record + axis * 4u) =
                effect_word(authored + axis * 4u);
        for (uint32_t axis = 0; axis < 3u; ++axis)
            *reinterpret_cast<volatile float *>(self + 0x154u + axis * 4u + i * 0x24u) = 0.0f;
        *reinterpret_cast<volatile float *>(self + 0x168u + i * 0x24u) =
            sfx_draft_f32(0x800F5E04u) *
            reinterpret_cast<float (*)()>(0x80043B70u)();
    }
    *reinterpret_cast<volatile uint8_t *>(self + 0x1D8u) = 0u;
    *reinterpret_cast<volatile uint8_t *>(self + 0x1C14u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(self + 0x2E8u) = 0u;
    const uint32_t fps = effect_word(0x8010C960u);
    const int delay = reinterpret_cast<int (*)(int, int)>(0x80043C18u)(
        static_cast<int>(fps * 20u), static_cast<int>(fps * 30u));
    *reinterpret_cast<volatile uint32_t *>(self + 0x2ECu) = static_cast<uint32_t>(delay);
    if (effect_word(self + 0x2F4u) != 0u) {
        const uint32_t camera_target = effect_word(global + 0x4F8u);
        *reinterpret_cast<volatile float *>(self + 0x2F8u) =
            sfx_draft_f32(camera_target) - sfx_draft_f32(0x800F5E08u);
        *reinterpret_cast<volatile float *>(self + 0x2FCu) =
            sfx_draft_f32(camera_target + 4u) + sfx_draft_f32(0x800F5E0Cu);
        *reinterpret_cast<volatile float *>(self + 0x300u) = sfx_draft_f32(camera_target + 8u);
        *reinterpret_cast<volatile uint8_t *>(self + 0x310u) = 0xC7u;
        *reinterpret_cast<volatile uint8_t *>(self + 0x311u) = 0xC7u;
    }
}

// FIRST DRAFT from 0x8006A878 (52 bytes): forwards the embedded Cabin sound
// event to the audio subsystem's event setup helper. This is a small wrapper.
void func_8006A878(void *self_pointer) {
    const uint32_t global = effect_word(0x801A5B44u);
    const uint32_t audio = effect_word(global + 0x2D894u);
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8007B9F8u)(audio, self + 0x0C10u);
}

// FIRST DRAFT from 0x8006B0E0 (264 bytes): advances four groups of four Cabin
// event-effect records. Active records integrate three position components,
// apply a constant acceleration term, and count down their short lifetime.
// The grouped-record stride and updates come directly from the indexed loads;
// field names and the lifetime semantics remain provisional.
void func_8006B0E0(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const float acceleration = sfx_draft_f32(0x800F5E40u);
    for (uint32_t group = 0; group < 4u; ++group) {
        const uint32_t group_offset = group * 0x3FCu;
        for (uint32_t item = 0; item < 4u; ++item) {
            const uint32_t index = group_offset + item * 0xCCu;
            const uint32_t active_address = self + 0x0CD8u + index;
            if (effect_word(active_address) == 0u) continue;
            for (uint32_t axis = 0; axis < 3u; ++axis) {
                const uint32_t position = self + 0x0C18u + axis * 4u + index;
                const uint32_t velocity = self + 0x0C24u + axis * 4u + index;
                sfx_draft_f32(position) += sfx_draft_f32(velocity);
            }
            const uint32_t vertical_velocity = self + 0x0C28u + index;
            *reinterpret_cast<volatile float *>(vertical_velocity) -= acceleration;
            const uint32_t lifetime_address = self + 0x0CDCu + index;
            uint8_t lifetime = static_cast<uint8_t>(effect_byte(lifetime_address) - 1u);
            *reinterpret_cast<volatile uint8_t *>(lifetime_address) = lifetime;
            if (lifetime == 0u) effect_word(active_address) = 0u;
        }
    }
}

// FIRST DRAFT from 0x8006B1E8 (2,476 bytes): Cabin event progression. The
// routine gates on global event state, advances its staged entry counter,
// emits the two authored transition effects, updates transient particles and
// player animation entries, runs the event's duration/camera progression,
// and returns the state to the callback caller. Large branches depend on
// trigger and camera state, so this is a readable structural draft rather than
// a line-equivalent translation. Not verified.
int32_t func_8006B1E8(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t global = effect_word(0x801A5B44u);
    if (effect_word(global + 0x2D89Cu) != 0u)
        *reinterpret_cast<volatile uint32_t *>(self + 0x2E8u) = 0u;

    uint8_t &intro_frame = *reinterpret_cast<volatile uint8_t *>(self + 0x312u);
    if (intro_frame <= 7u) {
        ++intro_frame;
    } else if (intro_frame == 8u) {
        intro_frame = 9u;
        const uint32_t effects = effect_word(global + 0x2D888u);
        float origin[3] = {sfx_draft_f32(0x800F5E44u),
                           sfx_draft_f32(0x800F5E48u),
                           sfx_draft_f32(0x800F5E4Cu)};
        reinterpret_cast<void (*)(uint32_t, uint32_t, const float *, float,
            uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x8004DFCCu)(
                effects, 0x1Bu, origin, sfx_draft_f32(0x800F5E50u),
                0u, 0u, 0u, 0u, 0u);
        float secondary[3] = {sfx_draft_f32(0x800F5E44u),
                              sfx_draft_f32(0x800F5E48u),
                              sfx_draft_f32(0x800F5E4Cu)};
        reinterpret_cast<void (*)(uint32_t, uint32_t, const float *, float,
            uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x8004DFCCu)(
                effects, 0x31u, secondary, sfx_draft_f32(0x800F5E54u),
                0u, 0u, 0u, 0u, 0u);
    }

    func_8006B0E0(self_pointer);
    const uint32_t clip_count = effect_word(self + 0x0B78u);
    uint32_t clip_data = effect_word(self + 0x0B80u);
    for (uint32_t i = 0; i < clip_count; ++i, clip_data += 0x20u) {
        const uint32_t current = effect_word(self + 0x0B8Cu + i * 4u);
        const uint32_t animation_set = effect_word(clip_data);
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800AE684u)(
            effect_word(effect_word(global + 0x2D87Cu) + 0x201Cu),
            current, animation_set);
        const uint32_t animation_end = effect_word(animation_set + 8u);
        uint32_t next = current + 1u;
        if (next == animation_end) next = effect_word(animation_set + 4u);
        effect_word(self + 0x0B8Cu + i * 4u) = next;
    }

    const uint8_t event_state = effect_byte(self + 0x1C14u);
    uint32_t &elapsed = *reinterpret_cast<volatile uint32_t *>(self + 0x2E8u);
    const uint32_t duration = effect_word(self + 0x2ECu);
    ++elapsed;
    if (elapsed == duration) {
        *reinterpret_cast<volatile uint8_t *>(self + 0x1C14u) = 1u;
        elapsed = 0u;
        if (effect_byte(self + 0x310u) == 0xC7u) {
            const uint32_t camera = effect_word(global + 0x2D878u);
            reinterpret_cast<uint32_t (*)(uint32_t, const float *, const float *,
                                           uint32_t, uint32_t)>(0x8002B2E8u)(
                camera, reinterpret_cast<const float *>(self + 0x2F8u),
                reinterpret_cast<const float *>(self + 0x2F8u), 1u, 0u);
        }
    } else if (event_state == 2u && elapsed < 0xF0u) {
        *reinterpret_cast<volatile uint32_t *>(self + 0x2F4u) = elapsed;
    }
    return 0;
}

// FIRST DRAFT from 0x8006BB94 (1,820 bytes): renders five authored Cabin
// meshes under the arena lighting, updates/draws each active player's event
// geometry, and submits the temporary event-effect meshes. The initial static
// geometry pass and lighting switch are explicit; character visibility,
// interpolation, and shadow branches in the later body are summarized by the
// player iteration. Not verified.
void func_8006BB94(void *self_pointer) {
    const uint32_t self = reinterpret_cast<uint32_t>(self_pointer);
    const uint32_t global = effect_word(0x801A5B44u);
    const uint32_t geometry_records = effect_word(global + 0x1E8u);
    for (uint32_t i = 0; i < 5u; ++i) {
        const uint8_t geometry_id = effect_byte(self + 0x1DDu + i);
        const uint32_t record = geometry_records + geometry_id * 0x9Cu;
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B8B68u)(
            global + 0x1E0u, record);
    }
    reinterpret_cast<void (*)(uint32_t)>(0x800B5D58u)(self + 0x1E4u);

    const uint32_t player_count = effect_byte(global + 0x2D874u);
    for (uint32_t i = 0; i < player_count; ++i) {
        const uint32_t player = global + i * 0xB400u;
        if (effect_word(player + 0xB8A8u) == 0u) continue;
        if (effect_word(player + 0xB900u) == 0u) continue;
        const uint32_t mesh = self + 0x314u + i * 0x9Cu;
        // Keep authored per-player record movement in sync with the animation
        // frame. The source contains additional object transforms and effects.
        const float scale = sfx_draft_f32(self + 0x0A78u + i * 0x40u);
        for (uint32_t component = 0; component < 12u; ++component) {
            const uint32_t source = mesh + component * 4u;
            *reinterpret_cast<volatile float *>(source) *= scale;
        }
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B8B68u)(
            global + 0x1E0u, mesh);
    }
    reinterpret_cast<void (*)(uint32_t)>(0x800B5D58u)(0u);
}

// FIRST DRAFT leaf callbacks from 0x8006C2B0–0x8006C2DC. The first conditionally
// sets bit zero in the caller's byte when Cabin state is 1 or 2; the remaining
// leaves return zero. Their callback roles and unused arguments are unknown.
int32_t func_8006C2B0(void *self_pointer, uint32_t unused, uint8_t *flags) {
    const uint8_t state = effect_byte(reinterpret_cast<uint32_t>(self_pointer) + 0x1C14u);
    if ((state == 1u || state == 2u) && flags != nullptr) *flags |= 1u;
    return 0;
}
uint32_t func_8006C2D0(void) { return 0u; }
uint32_t func_8006C2D4(void) { return 0u; }


// FIRST DRAFT from 0x8006C5A8 (1,564 bytes). Cabin event-character render/update.
// The DOL body first gates on the Cabin event object's +0xE4 state, then visits
// exactly two records at +0xEC + slot*0xB68 and processes only records whose
// active byte at +0xB5C equals 1. For each, it selects the character's matrix
// slot from the player block's +0x2C50 byte, builds a face matrix at
// 0x801AB700 + character*0x40 + slot*0x80, scales its basis by record +0xB60,
// and transforms the record's authored origin (+0xB48). The remainder updates
// the per-slot animation-frame interpolation bookkeeping, calculates joints,
// sets two directional lights, renders the skinned event character, and
// toggles the associated player visibility byte. Exact frame-constructor
// arguments, shadow state, and arithmetic edge cases still need recovery.
// This is documentation-only first-draft evidence; it is not a matching C++
// implementation and has not been verified.
// Assembly source: asm/SpecialEvents/SE_Cabin.s, func_8006C5A8.

// Inventory marker for the structural draft above. Intentionally has no
// executable translation: this prevents the partial render reconstruction
// from being mistaken for a runnable or verified implementation.
void func_8006C5A8() {
    // TODO: recover matrix construction, animation frame records, light setup,
    // skinned submission, and visibility state from SE_Cabin.s.
}

// FIRST DRAFTS recovered from the formerly lumped 0x8006CD1C–0x8006DC18
// Haunted-arena assembly region. These entry points are now separately
// inventoried using their observed prologues/epilogues. These markers are not
// executable translations and have not been verified.
// 0x8006CD1C, 520 bytes: initializes two event actors; clears per-actor state,
// chooses staggered randomized start times and distinct character/model
// variants, then dispatches the actor setup helpers.
void func_8006CD1C() { /* TODO: translate actor/variant setup and helper ABIs. */ }
// 0x8006CE24, 276 bytes: initializes Haunted event timers and state flags,
// calls actor setup and scene setup, places event/camera vectors relative to an
// arena resource, then starts the authored sound/event.
void func_8006CE24() { /* TODO: translate initializer and resource layouts. */ }
// FIRST DRAFT: 0x8006CF38 (52 bytes), a thin Haunted arena wrapper. The DOL
// loads the current game global, reads its pointer at +0x2D894, and forwards
// that manager plus (argument+0xDC) to func_8007B9F8. The manager field's
// semantic name and the second parameter's exact type remain unknown.
void func_8006CF38(void *event_owner) {
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    void *haunted_event_manager =
        *reinterpret_cast<void **>(game + 0x2D894u);
    void *event_payload = static_cast<uint8_t *>(event_owner) + 0xDC;
    reinterpret_cast<void (*)(void *, void *)>(0x8007B9F8u)(
        haunted_event_manager, event_payload);
}
// FIRST DRAFT: Haunted arena event cleanup at 0x8006CF6C (216 bytes).
// Struct field names are deliberately left as offsets; exact audio/camera
// service types have not yet been recovered.
void func_8006CF6C(void *event_pointer) {
    uint8_t *self = static_cast<uint8_t *>(event_pointer);
    *reinterpret_cast<uint32_t *>(self + 0xE4) = 1;
    for (uint32_t actor = 0; actor != 2; ++actor)
        self[0xC48u + actor * 0xB68u] = 2;

    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    using RemoveCameraPoint = void (*)(void *, uint8_t);
    if (self[0xC0] != 0xC7) {
        void *camera = *reinterpret_cast<void **>(game + 0x2D878u);
        reinterpret_cast<RemoveCameraPoint>(0x8002B37Cu)(camera, self[0xC0]);
        self[0xC0] = 0xC7;
    }
    if (self[0xC1] != 0xC7) {
        void *camera = *reinterpret_cast<void **>(game + 0x2D878u);
        reinterpret_cast<RemoveCameraPoint>(0x8002B37Cu)(camera, self[0xC1]);
        self[0xC1] = 0xC7;
    }
    if (*reinterpret_cast<uint32_t *>(self + 0xD8) != 0) {
        *reinterpret_cast<uint32_t *>(self + 0xD8) = 0;
        void *audio = *reinterpret_cast<void **>(game + 0x2D894u);
        reinterpret_cast<void (*)(void *, void *)>(0x8007B9D4u)(
            audio, self + 0xDC);
    }
}
// FIRST DRAFT: Haunted proximity trigger, 0x8006D044 (268 bytes). `query`
// layout: byte +0 selects the player's per-actor latch, float +4 is the radius
// base, and floats +8/+0C/+10 are the tested position. These meanings are
// inferred from use; the original structure type is not yet known.
int32_t func_8006D044(void *event_pointer, const void *query_pointer) {
    uint8_t *event = static_cast<uint8_t *>(event_pointer);
    const uint8_t *query = static_cast<const uint8_t *>(query_pointer);
    const uint8_t player_slot = query[0];
    const float radius_base = *reinterpret_cast<const float *>(query + 4);
    const float px = *reinterpret_cast<const float *>(query + 8);
    const float py = *reinterpret_cast<const float *>(query + 0x0C);
    const float pz = *reinterpret_cast<const float *>(query + 0x10);
    const float radius_bias = *reinterpret_cast<const float *>(0x800F6040u);
    int32_t triggered = 0;

    for (uint32_t actor_index = 0; actor_index < 2; ++actor_index) {
        uint8_t *actor = event + 0xECu + actor_index * 0xB68u;
        if (actor[0xB5C] != 1)
            continue;

        const uint8_t latch_index = static_cast<uint8_t>(player_slot - 1u);
        uint8_t *player_latch = actor + 0xB5D + latch_index;
        if (*player_latch != 0)
            continue;

        const float dx = px - *reinterpret_cast<float *>(actor + 0xB3C);
        const float dy = py - *reinterpret_cast<float *>(actor + 0xB40);
        const float dz = pz - *reinterpret_cast<float *>(actor + 0xB44);
        const float distance_squared = dx * dx + dy * dy + dz * dz;
        const float radius = radius_base + radius_bias;
        if (!(distance_squared < radius * radius))
            continue;

        const int32_t random_value =
            reinterpret_cast<int32_t (*)(int32_t, int32_t)>(0x80004C18u)(1, 0);
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8006C540u)(
            actor_index, static_cast<uint8_t>(random_value));
        const uint32_t latch_seed = *reinterpret_cast<uint32_t *>(0x800FC960u);
        *player_latch = static_cast<uint8_t>(latch_seed + latch_seed);
        triggered = 1;
    }
    return triggered;
}
// 0x8006D150, 2,216 bytes: main Haunted event state machine. It decrements
// per-actor cooldowns, gates progression on elapsed game time and global event
// state, manages audio/camera points, advances authored animation/frame data,
// scales/oscillates actor meshes, invokes movement helpers, and transitions the
// event through states 0–3 before returning through an indirect callback.
void func_8006D150() { /* TODO: translate state branches and frame math. */ }
// FIRST DRAFT: Haunted scene-object update/render path at 0x8006D9F8 (536
// bytes). Record fields are kept as offsets; animation meaning remains
// provisional. SetRotation receives the Vec3 address in r4 and scale in f1.
void func_8006D9F8(void *event_pointer) {
    struct Vec3 { float x, y, z; };
    uint8_t *self = static_cast<uint8_t *>(event_pointer);
    uint8_t *geometry_records = *reinterpret_cast<uint8_t **>(self + 0x0C);
    uint8_t *render_matrix = self + 4;
    float local_rotation[9]{};
    auto set_rotation = reinterpret_cast<void (*)(void *, const Vec3 *, float)>(
        0x800045B8u);
    auto submit = reinterpret_cast<void (*)(void *, void *)>(0x800B8B68u);

    for (uint32_t item = 0; item < 7; ++item) {
        const uint32_t record_offset = item * 0x10u;
        const uint8_t geometry_index = self[0x41u + record_offset];
        uint8_t *geometry = geometry_records + geometry_index * 0x9Cu;
        const Vec3 rotation = *reinterpret_cast<const Vec3 *>(
            self + 0x34u + record_offset);
        void *object = *reinterpret_cast<void **>(geometry);
        set_rotation(local_rotation, &rotation,
                     *reinterpret_cast<float *>(static_cast<uint8_t *>(object) + 0x2C));

        for (uint32_t row = 0; row < 3; ++row) {
            for (uint32_t column = 0; column < 3; ++column) {
                *reinterpret_cast<float *>(geometry + 0x10u + row * 0x10u +
                                           column * 4u) =
                    *reinterpret_cast<float *>(local_rotation + row * 0x0Cu +
                                               column * 4u);
            }
        }
        submit(render_matrix, geometry);
    }

    if (*reinterpret_cast<uint32_t *>(self + 0xE4) != 0)
        return;

    uint8_t draw_alternate_group = 0;
    const uint8_t mode = self[0xD5];
    if (mode == 1) {
        self[0xD6] = 0;
    } else if (mode == 0) {
        const uint8_t elapsed = self[0xD6];
        self[0xD6] = static_cast<uint8_t>(elapsed + 1u);
        if (elapsed <= 10u || static_cast<uint8_t>(elapsed - 15u) <= 5u ||
            static_cast<uint8_t>(elapsed - 23u) <= 15u)
            draw_alternate_group = 1;

        if (self[0xD6] > 40u) {
            self[0xD6] = mode;
            self[0xD5] = 1;
            const uint32_t now =
                reinterpret_cast<uint32_t (*)()>(0x80029FF0u)();
            const uint32_t fps = *reinterpret_cast<uint32_t *>(0x8010C960u);
            const int32_t random_delay =
                reinterpret_cast<int32_t (*)(int32_t, int32_t)>(0x80004C18u)(
                    static_cast<int32_t>(fps * 3u),
                    static_cast<int32_t>(fps * 8u));
            *reinterpret_cast<uint32_t *>(self + 0xCC) =
                now + static_cast<uint32_t>(random_delay);
        }
    }

    if (draw_alternate_group != 0) {
        const uint8_t group_offsets[3] = {0xD4, 0xD1, 0xD3};
        for (uint32_t i = 0; i < 3; ++i) {
            const uint8_t index = self[group_offsets[i]];
            submit(render_matrix, geometry_records + index * 0x9Cu);
        }
    } else {
        const uint8_t group_offsets[2] = {0xD0, 0xD2};
        for (uint32_t i = 0; i < 2; ++i) {
            const uint8_t index = self[group_offsets[i]];
            submit(render_matrix, geometry_records + index * 0x9Cu);
        }
    }
}
// 0x8006DC10, 8 bytes: null callback returning zero.
uint32_t func_8006DC10() { return 0u; }

// FIRST DRAFT from 0x80007E74 (908 bytes), a storage/card transaction worker.
// The input object contains a device/file index at +0x04 and request metadata
// beginning at +0x08; the active per-device record is self + 0x48 + index*0x18.
// A global phase word at 0x800FC1D0 selects these observed steps:
//   0: begin/check the request, validate the caller's buffer/metadata, and
//      initiate a card operation; records -7/-258/-260 and a -1 pending code.
//   1: poll the card operation, obtain a 0x2000-byte size, align the transfer
//      buffer, and launch the next asynchronous transfer.
//   2: poll, compute a destination/slot via func_80008428, and initiate the
//      following card operation; advance the phase to 3 on success.
//   3: poll, update the 8-entry paired status-bit masks, and issue
//      CARDSetStatusAsync; advance the phase to 4 on success.
//   4: poll/finalize the file metadata path.
// On terminal completion/error it closes/releases the device resource through
// func_800A068C and clears the global phase; -1 means pending and -5 sets an
// additional record flag. This description follows branches and literal
// fields only: API identities, field types, and exact error semantics remain
// tentative. Not a C++ translation; not verified.
int32_t func_80007E74() {
    // TODO: recover the card callback ABI and translate every phase/error edge.
    return 0;
}

// FIRST DRAFT from 0x80008454 (860 bytes). Builds two fixed-size, space-padded
// names from the global path/name descriptors at 0x800EED68 and 0x800EED78,
// copies the 32-byte descriptor blocks to the caller's output structure, then
// opens and reads two files through the platform sceOpen/sceRead/sceClose API.
// The first read requests 0x1960 bytes and copies a 0x1800-byte payload segment
// into the global destination area; the second requests 0x31E0 bytes and copies
// two adjacent segments (0x2000 and 0x1FF8 bytes) into that area. Return values
// observed include 0x40 on first-file success and 0x3A40 after the second-file
// path; open failure skips that file's corresponding copy. The likely role is
// assembling a split/paired asset or cache image, but file semantics and the
// precise caller-structure layout are not established. The 0x4BC0-byte local
// frame stages the reads. This is a structural first draft, not a translation
// and not verified.
int32_t func_80008454() {
    // TODO: identify file descriptors/destination ABI and express the copies.
    return 0;
}

// FIRST DRAFT from 0x80008C34 (1,164 bytes). This is an emergency display and
// reset path guarded by global state 0x800FC1F8. It reports and returns early
// if func_80008AB8 says the display/resource path is unavailable. Otherwise it
// sets the guard, checks the disc, cancels the supplied render thread, restores
// the GX thread, waits for retrace, and asks the game/audio services to enter
// the recovery path. It configures a minimal GX pipeline, projection and
// identity matrix, then repeatedly draws a console-FIFO quad while stepping
// master audio volumes down, copying each frame to the VI framebuffer and
// waiting for retrace. After a 60-frame fade it blanks/flushed the display and
// selects OSResetSystem arguments based on the saved disc check and callback
// condition; one path calls func_8009D2A0 first. This appears to be a fatal
// media/error presentation followed by reset/recovery, not normal rendering.
// Exact quad colors, callback semantics, and reset-mode names remain unknown.
// Not a translation and not verified.
void func_80008C34() {
    // TODO: recover GX vertex data and the platform reset/recovery contract.
}

// FIRST DRAFTS for the local resource/cache helpers recovered inside the
// 0x8000A504–0x8000A85C support-code span. Entry boundaries come from the
// observed stack frames/return sites; field labels remain provisional.
// A504 (64 bytes, followed by a 4-byte alignment gap): rounds
// self+4 plus func_80009F98(self) up to the next 32-byte boundary.
uint32_t func_8000A504() { /* TODO: restore the real pointer/alignment ABI. */ return 0; }
// A548 (220 bytes): opens a path, seeks to its end, records/aligned file size,
// allocates a temporary buffer, reads the whole file, closes it, then runs the
// decode/commit helpers and resets the temporary heap.
void func_8000A548() { /* TODO: translate file and buffer ownership paths. */ }
// A624 (148 bytes): if the entry's loaded flag is set, allocates temporary or
// persistent memory depending on the mode argument, dispatches a global data
// transfer callback, and runs the entry parser; returns null on parse failure.
void func_8000A624() { /* TODO: resolve callback and entry structure types. */ }
// A6B8 (112 bytes): mode-specific read/access counterpart to A624; dispatches
// the stored transfer callback and returns the entry's size on success.
void func_8000A6B8() { /* TODO: resolve transfer helper contract. */ }
// A728 (76 bytes): allocates and initializes a 0x18-byte resource object using
// the common initializer, clears its state field, and attaches a global table.
void func_8000A728() { /* TODO: translate object construction. */ }
// A774 (132 bytes): initializes a resource descriptor, invokes the common
// manager/setup helpers, then copies a count of callback pointers from global
// table 0x800FC2B0 into the descriptor's pointer array.
void func_8000A774() { /* TODO: recover callback table and descriptor layout. */ }
// A7F8 (52 bytes): installs global table 0x80190890 as an object callback/data
// pointer and conditionally invokes func_800C6FC8 when argument bit 0 is set.
void func_8000A7F8() { /* TODO: recover argument type and side effect. */ }
// A82C (44 bytes): installs global table 0x801908C8, then delegates to
// func_8000A09C for the remaining per-object setup.
void func_8000A82C() { /* TODO: recover object and setup semantics. */ }

// FIRST DRAFT from Initialise__6CFonts at 0x8000AB50 (1,052 bytes). Clears
// the glyph lookup block, obtains the independent text shader, and walks 124
// authored glyph records to populate character-to-glyph indices (including a
// flag-controlled fallback index) plus per-glyph 2D sprite/GDS metadata. It
// initializes font metrics/default text state, configures the SFX debug console,
// clears an additional glyph/cache block, then repeats the lookup/sprite setup
// for a second 50-entry table and its own 124-record glyph map. Finally it
// initializes a group of text sprites with the current GDS and named shaders.
// Exact record schemas, glyph table meaning, and sprite field types remain
// provisional; this is an unverified structural draft, not a complete port.
void Initialise__6CFonts() {
    // TODO: translate both glyph-table loops and all font/sprite state fields.
}

// FIRST DRAFT from 0x8000AFB4 (2,408 bytes), a formatted text/glyph renderer.
// Selects the appropriate UI font/cache block based on the supplied draw
// context, derives per-character advance from the text metrics, and walks the
// NUL-terminated byte stream. Ordinary bytes map through the context's 256-byte
// glyph lookup table into 16-byte glyph records; valid entries emit textured
// quads through func_800B42EC, with dimensions/UVs scaled by the requested
// layout scale. It updates cursor position and line/character advancement from
// the active font metrics. Unmapped bytes dispatch inline formatting controls:
// observed cases reset/set color state, alter spacing/position, or select
// alternate glyph runs; unknown codes are skipped through the generic advance
// path. Input color can override the default color vector. The two special
// context layouts use different glyph and draw-record bases. Exact control-code
// meanings, argument ABI, wrapping rules, and glyph-record fields need further
// recovery. This is a structural first draft, not a C++ translation and not
// verified.
void func_8000AFB4() {
    // TODO: translate byte parser, glyph metrics, control codes, and quad setup.
}

// FIRST DRAFT from 0x8000B91C (848 bytes). Expands the formatted-text
// descriptor and varargs into a temporary string, counts its nonterminal
// newline-delimited lines, then obtains the first layout item from the text
// iterator. For each item it derives a per-line horizontal origin from the
// descriptor flags, line index, line-height/spacing fields, and measured text
// width. Optional flag bits request width-based alignment adjustments through
// func_8000BC6C. It submits each line/item to func_8000AFB4 with the descriptor
// font/context and color, advances the iterator, and adjusts vertical position
// unless the special line-spacing flag is active. The format descriptor's
// exact flag meanings, iterator ABI, and varargs representation remain
// provisional. Structural notes only; not a translation and not verified.
void TJ_RenderFormattedString__FP24_PSR_FORMATTED_TEXT_DATAffPce() {
    // TODO: recover the descriptor ABI, iterator contract, and exact alignment math.
}

// FIRST DRAFT from 0x8000BC6C (524 bytes). Measures a string in the selected
// font context, starting from its left padding and scaling each glyph advance
// by the caller's scale. Ordinary bytes use the context's glyph lookup and
// 16-byte glyph records; unmapped glyphs use a fallback metric. Escaped
// control cases include byte 8 plus a following code handled by helpers
// (including a conditional doubled advance), byte 7 as a consumed control,
// and glyph advances adjusted by descriptor spacing fields. The routine uses
// a context-specific game-global offset and a special alternate block when
// the context matches its embedded font object. Exact escape semantics and
// metric field names are unresolved. It returns the accumulated width as a
// float. Structural notes only; not a translation and not verified.
float func_8000BC6C() {
    // TODO: translate control-code widths and recover the font metric ABI.
    return 0.0f;
}

// FIRST DRAFT from 0x8000BE78 (600 bytes). Copies the input string into a
// bounded temporary buffer, then traverses the formatted-text iterator for
// this font context. For each yielded item it scans glyph bytes using the
// same glyph table/advance fields as func_8000BC6C, including the byte-8
// escape handling and byte-7 control skip. It tracks the largest measured
// extent across yielded items/lines and returns that maximum as a float. A
// context-specific embedded font object is selected from the game-global
// player/text structure. Exact iterator meaning (wrapped lines vs. runs),
// buffer limit, and descriptor ABI are not yet established. Structural notes
// only; not a translation and not verified.
float func_8000BE78() {
    // TODO: translate formatted-string max-extent traversal.
    return 0.0f;
}

// FIRST DRAFT from 0x8000D2B4 (1,172 bytes). Dispatches rendering based on
// the global frontend/game mode. It builds a viewport descriptor from the
// global viewport settings, handles menu/title and transition-specific render
// paths, and for the gameplay mode initializes the player viewport/render
// list, resets per-player render flags, draws the HUD/environment, renders
// active player objects and OSD, and updates the camera/viewport helper state.
// The gameplay branch also invokes the special character/event renderer when
// the current frontend state requests it; fade rendering and frame-end hooks
// run after the mode-specific path. Mode values, viewport descriptor fields,
// and several global offsets are still unnamed. Structural notes only; this
// is not an executable translation and has not been verified.
void APP_Render__Fv() {
    // TODO: translate mode dispatch and the ordered scene/render-list phases.
}

// FIRST DRAFT from 0x8000D8D4 (6,204 bytes). Performs per-frame application
// housekeeping (platform/service callbacks, event-manager frame notification,
// and game-time counter update), then dispatches on the frontend/application
// state byte. The branches cover initialization and loading, frontend data
// and audio setup, transitions into and out of gameplay, per-arena/player
// setup, game-state progression, pause/resume handling (including audio and
// rumble), and teardown/reset paths. Several paths rebuild participant/team
// tables, clear per-player transient state, initialize camera/environment and
// event systems, start level audio, and change frontend substate bytes. A
// common tail processes the fade manager. State numbers and many global or
// frontend structure fields are still provisional; this is a control-flow
// map, not a complete semantic translation, and has not been verified.
void APP_Process__Fv() {
    // TODO: recover named state enums, state data structures, and per-state behavior.
}

// FIRST DRAFT from 0x8000F520 (1,812 bytes). Runs a repeated viewport/render
// loop while polling controller button states for several pad slots and
// updating a small input/status display from localized text IDs. The loop
// animates a value used by the text layout and terminates on a controller or
// frame-limit condition. It then selects the regional frame-rate constant and
// renders a second timed sequence of localized text with a changing fade or
// progress value, restarting the display services between frames. The exact
// screen purpose (likely an input/controller prompt or diagnostic), pad
// button meanings, text IDs, and progression thresholds are not recovered.
// This is an assembly-derived control-flow sketch, not a translation and not
// verified.
void func_8000F520() {
    // TODO: identify the screen/state and translate input polling and timed presentation.
}

// FIRST DRAFT from 0x8001085C (1,536 bytes), Render__9FE_CLabel. Calls the
// base bitmap/control render setup, obtains the label's localized text, and
// appends an optional localized suffix. When enabled, it advances/clamps the
// label's reveal/animation scalar and derives text scale and color/alpha from
// global transition/selection animation state. It copies sprite/viewport
// parameters, counts lines, measures the label with the font width helpers,
// and applies per-line horizontal alignment. Additional control flags adjust
// scale, vertical placement, color modulation, and animated effects. Finally
// it configures the text renderer state, submits the formatted string through
// TJ_RenderFormattedString, and restores the base control state. Exact class
// fields, flag meanings, and global animation semantics remain provisional.
// Structural sketch only; not a translation and not verified.
void Render__9FE_CLabel() {
    // TODO: recover label layout/control ABI and translate animation/color paths.
}

// FIRST DRAFT from 0x80011730 (376 bytes), a local entry previously merged
// into the following 1,224-byte assembly body. Stores the requested mode byte
// in the owning UI object, then configures its embedded label/control at +0x17C.
// Mode 0 selects one of two scale values according to the owner's +0x2B8 flag
// and applies label parameters 1 and 0x42; modes 1–4 select a shared scale and
// parameter 1 with mode-specific values 0x74–0x77. Other values only update
// the stored mode. The meanings of the mode enum, scale constants, and child
// fields remain unknown. Structural sketch only; not translated or verified.
void func_80011730() {
    // TODO: recover this widget's mode enum and embedded-label fields.
}

// FIRST DRAFT from the previously anonymous entry at 0x800118A8 (1,224 bytes).
// When the widget's base enabled flag is set, its two presentation modes place
// and render embedded FE_CLabel children at offsets +0x17C and +0x208. An
// optional secondary path initializes a bitmap/control, selects the active
// frontend GDS/shader, and animates a scalar using global transition state.
// It then updates six child entries: selects per-entry sprite/control data
// based on a current index and frontend item-count table, interpolates their
// positions, and updates their 2D sprite transforms. The implementation
// appears to be a multi-entry frontend selector/list widget, but its class
// purpose and field meanings are not confirmed. Structural sketch only; not
// translated or verified.
void func_800118A8() {
    // TODO: recover selector/list child layout and translate per-item animation.
}

// FIRST DRAFT from 0x80011E6C (192 bytes), a constructor/initializer for a
// mode-indexed frontend selector. Stores its mode, looks up the corresponding
// item count from the active frontend table, clears the base enabled field,
// initializes animation bounds/state, and assigns the active frontend GDS to
// five embedded 2D sprite records. It then invokes a virtual initializer via
// the object's vtable. Other recovered code constructs two instances with
// modes 0 and 1. Exact mode names and child data types remain unresolved.
// Structural sketch only; not a translation and not verified.
void func_80011E6C() {
    // TODO: recover selector object and five child sprite layouts.
}

// FIRST DRAFT from the anonymous entry at 0x80011F2C (480 bytes), the
// per-frame process/render companion to func_80011E6C. It exits when disabled,
// applies a lookup-table gate based on the selected mode, and updates a
// bounded oscillating animation scalar when its animation flag is active.
// It configures a nested control/sprite group, copies the selector's current
// position into the selected child, maps mode plus selection index through
// func_8001210C to choose one of the authored shader strings, and updates the
// active child sprite's scale/transform. The entry is used as the second body
// in the assembly span previously counted under func_80011E6C. The selector's
// precise UI meaning and field semantics remain unconfirmed. Structural
// sketch only; not a translation and not verified.
void func_80011F2C() {
    // TODO: translate the animation gating, child dispatch, and shader lookup.
}


// FIRST DRAFT from 0x80012434 (196 bytes), constructor/initializer for a
// frontend control containing eleven embedded C2DSprite-like records. It
// wires each record to the active frontend GDS and selects consecutive shader
// strings, initializes per-record integer state to 0x80/0, and seeds three
// animation floats from constants. The records are spaced 0x2C bytes apart;
// exact class type and field meanings are not established. Structural notes
// only; not a translation and not verified.
void func_80012434() {
    // TODO: recover the eleven-child widget layout and initializer ABI.
}

// FIRST DRAFT from the anonymous entry at 0x800124F8 (240 bytes). When the
// parent control's +0x44 flag is set, it optionally updates an embedded
// control, then iterates eleven child records. For each child whose associated
// item pointer has a nonzero +0x0C field, it selects per-child state based on
// a global frontend byte, copies the parent's two position floats, sets a
// corresponding shader, and refreshes the child sprite. The state table and
// child meaning are still unknown. Structural sketch only; not translated or
// verified.
void func_800124F8() {
    // TODO: identify the visibility/state table and translate child refresh.
}

// FIRST DRAFT from the anonymous entry at 0x800125EC (504 bytes). Optionally
// updates an embedded control, then walks eleven child records while matching
// each index against the parent's selected-index byte. For the selected child
// it advances an oscillating animation phase, adjusts its amplitude/phase
// within constant bounds, updates the sprite transform, and changes a bounded
// child counter by a signed per-frame step. Nonselected records have their
// counters stepped back toward zero. This looks like selection emphasis and
// a cycling/pulse animation, but exact fields and units remain unconfirmed.
// Structural sketch only; not translated or verified.
void func_800125EC() {
    // TODO: recover selected-child pulse behavior and sprite transform ABI.
}

// FIRST DRAFT from 0x80012E94 (172 bytes), a data-animation/update helper
// called by the following level-selection update entry. When its remaining
// count at +0x1A8 is positive, it decrements that count, obtains a four-byte
// record through the object's +0x144 resource, advances the object's +0x1A4
// accumulator by +0x1AC, and applies a signed half-step to each halfword in a
// record sequence before releasing the temporary record. This may animate a
// texture/palette or transition payload; the resource format and fields are
// unidentified. Structural notes only; not translated or verified.
void func_80012E94() {
    // TODO: recover the temporary resource format and update-loop semantics.
}

// FIRST DRAFT from the anonymous entry at 0x80012F40 (920 bytes). Calls
// func_80012E94, then processes the level-selection control's state byte at
// +0x1B1. Its states advance a counter, trigger a one-time frontend sound,
// adjust a transition scalar, and either call func_80013C78 or
// selectNextLevel__9FE_CLevelfff. The common path updates transition
// positions/scales and writes selected-level state into frontend data. State
// meanings and the surrounding control ABI remain provisional. Structural
// sketch only; not translated or verified.
void func_80012F40() {
    // TODO: map level-selection states and translate their transition logic.
}

// FIRST DRAFT from the anonymous entry at 0x800132D8 (1,528 bytes), the
// rendering half of the level-selection control. It configures a base scene
// render object, positions and scales it, and submits it to the scene render
// list. It then selects additional embedded render objects from arrays using
// the current frontend level index, sets their transforms/alpha, and submits
// each object. The latter part selects localized text/level presentation
// resources and builds the remaining overlay. Exact object roles, localization
// tables, and field units remain unresolved. Structural sketch only; not
// translated or verified.
void func_800132D8() {
    // TODO: recover level-select scene object arrays and localized overlay.
}

// FIRST DRAFT from 0x80018234 (680 bytes). Processes a frontend selection
// control for each configured player slot. It initializes/updates shared
// frontend and object state, skips slots excluded by the control's mode and
// player-availability tables, and checks each eligible player's input bits.
// Two directional inputs invoke selectNextLevel__9FE_CLevelfff or
// func_80013C78 with a shared transition value. A confirm path is gated by
// frontend mode and button state, starts frontend audio, and either advances
// the selection/control state or writes the next opponent for the selected
// level. The routine returns observed codes 0x10 or 0x16; their enum names,
// player-table layout, and full state contract are not recovered. Structural
// sketch only; not translated or verified.
int func_80018234() {
    // TODO: recover player-slot filtering, input masks, and result-code enum.
    return 0x10;
}

// FIRST DRAFT from 0x800184DC (156 bytes), constructor for a frontend
// multi-slot match-setup controller. It initializes the base control, installs
// its vtable, constructs three embedded FE_CLabel objects and six embedded
// controls via the observed constructors, then stores pointers to two global
// frontend/player structures. The menu's exact class name and child roles are
// not recovered. Structural notes only; not translated or verified.
void func_800184DC() {
    // TODO: recover the controller class layout and embedded widget types.
}

// FIRST DRAFT from the anonymous entry at 0x80018578 (5,936 bytes), the
// per-frame process routine for the match-setup controller. It initializes
// label/control state and localized text IDs, tracks a multi-state frontend
// flow, iterates up to four player slots, and dispatches per-state handling
// for participant configuration. Branches query controller input, call
// embedded widget callbacks, update frontend selection/team/opponent fields,
// and start frontend sounds. Several states also perform timed transitions
// and reset child controls. The precise menu name, state enum, slot semantics,
// and callback contracts remain provisional; this is a control-flow sketch,
// not a translation and not verified.
void func_80018578() {
    // TODO: map each state and participant-slot transition to named operations.
}

// FIRST DRAFT from 0x80019CA8 (164 bytes), a base frontend-controller
// constructor. It calls the base-control initializer, installs a vtable, and
// constructs three embedded FE_CLabel objects plus seven embedded controls.
// It stores pointers to global frontend data and controller services in the
// object. The exact owning class and child widget roles are not identified.
// Structural notes only; not translated or verified.
void func_80019CA8() {
    // TODO: recover the controller's object layout and child class types.
}

// FIRST DRAFT from the anonymous entry at 0x80019D4C (904 bytes), a derived
// frontend-controller initializer. It clears counters/flags, initializes
// several embedded labels and child controls, assigns localized text IDs and
// layout constants, then invokes a set of virtual child callbacks with indexed
// values. The repeated child offsets and callback order indicate a fixed
// multi-slot widget arrangement, but exact slot roles and ABI are unknown.
// Structural sketch only; not translated or verified.
void func_80019D4C() {
    // TODO: name the child controls, text IDs, and callback contracts.
}

// FIRST DRAFT from the anonymous entry at 0x8001A0D4 (6,964 bytes), the
// per-frame state handler for the frontend controller. It refreshes a label,
// checks global frontend status, then iterates four participant slots while
// dispatching a state byte through numerous branches (observed values include
// 0 through 0x19). Branches update child controls, inspect per-player inputs,
// change participant/selection data, play frontend sounds, and progress or
// reset timed transitions. Several paths gate progression on save/controller
// state and update global match-selection fields. Exact menu identity, state
// names, and participant semantics remain provisional. This is a control-flow
// sketch, not a translation and not verified.
void func_8001A0D4() {
    // TODO: map state IDs and child callback effects to named frontend actions.
}

// FIRST DRAFT from 0x8001BC08 (156 bytes), a base frontend-controller
// constructor. It initializes the base control, installs its vtable, creates
// three embedded FE_CLabel objects and six embedded controls, then stores
// pointers to global frontend and controller structures. The owning class
// name and precise child roles are not recovered. Structural notes only; not
// translated or verified.
void func_8001BC08() {
    // TODO: recover this controller's class layout and widget types.
}

// FIRST DRAFT from the anonymous entry at 0x8001BCA4 (820 bytes), the
// controller's child-widget initializer. It clears state/counters, assigns
// localized text IDs and layout constants to several embedded labels/controls,
// initializes their animation values, and calls virtual child methods with
// indexed slot values. The widget group appears to support a multi-slot menu,
// but exact menu role and slot semantics remain unknown. Structural sketch
// only; not translated or verified.
void func_8001BCA4() {
    // TODO: identify widget slots and decode the associated layout constants.
}

// FIRST DRAFT from the anonymous entry at 0x8001BFD8 (5,972 bytes), the
// per-frame controller state handler. It updates a frontend control, checks
// global frontend status, and dispatches a state field through numerous
// branches (observed values include 0 through 0x19). The branches coordinate
// embedded child callbacks, controller input, selection/participant data,
// frontend sounds, and timed transitions or resets. Some cases update global
// selection fields and use player/slot-indexed data. Exact state meanings,
// menu identity, and ABI contracts remain provisional. This is a control-flow
// sketch, not a translation and not verified.
void func_8001BFD8() {
    // TODO: map state IDs and callback effects to explicit frontend operations.
}

// FIRST DRAFT from 0x8001D72C (664 bytes). Selects and writes groups of
// frontend layout constants into global storage according to the current
// text-language index (branches are present for language values 0 through 5).
// The constants feed the large multi-widget controller that follows; their
// exact units and per-language mapping are not yet decoded. The incoming
// register is not used in the observed body. Structural notes only; not
// translated or verified.
void func_8001D72C() {
    // TODO: name the language-specific layout values and destination fields.
}

// FIRST DRAFT from the anonymous entry at 0x8001D9C4 (668 bytes), a frontend
// controller constructor. It initializes the base control/vtable, creates
// three FE_CLabel children and seven embedded controls, and stores pointers to
// global frontend/controller services. It also seeds object state and layout
// animation values. Exact class name and child meanings are still unknown.
// Structural sketch only; not translated or verified.
void func_8001D9C4() {
    // TODO: recover object ABI and embedded widget types.
}

// FIRST DRAFT from the anonymous entry at 0x8001DC60 (3,596 bytes). Performs
// extensive setup of the controller's large embedded widget tree: installs
// frontend GDS/resource data, initializes per-control positions/scales and
// layout state, and configures numerous child labels/sprites using constants
// and the language-dependent layout globals set by func_8001D72C. It also
// updates sizeable object regions at offsets beyond +0x6000. The exact split
// between initialization and presentation work, along with each child role,
// remains unresolved. Structural sketch only; not translated or verified.
void func_8001DC60() {
    // TODO: inventory child objects and separate resource/layout phases.
}

// FIRST DRAFT from the anonymous entry at 0x8001EA6C (556 bytes), a
// four-participant input/state helper. It polls the frontend controller
// service for each participant slot, checks several button indices, changes
// per-slot state/selection fields, and coordinates a helper transition,
// frontend sounds, and global player-selection values. Some paths write a
// status field at +0x6454 and invoke func_8001ECD8. The precise action mapping
// and status enum remain unknown. Structural sketch only; not translated or
// verified.
int func_8001EA6C() {
    // TODO: recover button meanings, per-slot table, and return-code enum.
    return 0;
}

// FIRST DRAFT from the anonymous entry at 0x8001EC98 (64 bytes). Calls the
// base frontend-control update, then, when the object's +0x6454 field is
// nonzero, invokes func_8001F698 with the object and that field. The condition
// and helper's purpose are not established. Structural sketch only; not
// translated or verified.
void func_8001EC98() {
    // TODO: identify the conditional helper and the +0x6454 state field.
}

// FIRST DRAFT from 0x8001ECD8 (1,004 bytes). Builds per-participant
// temporary records for four frontend slots from global arrays with 0x17-byte
// slot strides and controller/object data with 0x90-byte strides. It
// normalizes special slot values, accumulates selection/count information,
// applies mode-dependent defaults, then writes the resulting fields back into
// frontend participant tables. This appears to reconcile participant/team
// selection state, but exact field names and the sentinel meanings remain
// unknown. Structural sketch only; not translated or verified.
void func_8001ECD8() {
    // TODO: define participant record fields and the normalization rules.
}

// FIRST DRAFT from 0x8001F0C4 (64 bytes). Copies three selected byte fields
// from each of four six-byte temporary participant records into the matching
// 0x17-byte-stride frontend global records. The field offsets are visible in
// assembly, but their names and the broader call contract remain unresolved.
// Structural sketch only; not translated or verified.
void func_8001F0C4() {
    // TODO: name the three copied fields and their destination records.
}

// FIRST DRAFT from 0x8001F108 (1,424 bytes), initializer for a large
// multi-slot frontend controller. It resets transient fields, assigns a mode-
// dependent localized label, attaches frontend GDS data to embedded controls,
// and configures layout/scaling fields across a large object. A loop runs for
// four participant slots, initializing repeated child-widget groups, assigning
// per-slot localized IDs/state, and invoking virtual child callbacks. The
// object uses repeated internal regions (including 0x740-byte group steps and
// 0x8F0-byte backing-data steps). It finishes by updating four indexed child
// states and calling func_8001FC80. Exact class/menu identity and field roles
// remain unresolved. Structural sketch only; not translated or verified.
void func_8001F108() {
    // TODO: define the four participant-widget layouts and resource mappings.
}

// FIRST DRAFT from 0x8001F840 (652 bytes). Classifies the current four-slot
// frontend participant configuration and returns a small status value. In
// modes 0/1 it counts slot states 0 and 1, and counts selected non-2 states
// by the slot's signed byte at +0x3398; this selects return codes 2, 3, or 4
// depending on the observed counts. In mode 2 it builds per-type counts and
// a 4x4 byte matrix on the stack, then checks slot-state counts, per-type
// limits (no count above 2), and several paired matrix entries before
// returning codes 2, 5, 6, 7, or 0. Other mode values return 0. The enum
// meanings, slot-state meanings, and matrix semantics are unresolved.
// Structural sketch only; not translated or verified.
int func_8001F840() {
    // TODO: recover the participant-state and validation-result enums.
    return 0;
}

// FIRST DRAFT from 0x8001FE7C (692 bytes). Processes a frontend input for one
// participant index. It requires the frontend/menu service to be in a
// particular state, then checks button/action IDs 3, 4, 6, 5 in order. On a
// recognized action it plays frontend sound 5 and adjusts one of two
// per-participant selection arrays at +0x641C/+0x642C, wrapping or skipping
// entries according to the shared 4x4 lookup table at 0x800F2368. The
// selection arrays appear to be paired dimensions of a selectable grid, but
// their labels, input directions, and table meaning are not confirmed.
// Structural sketch only; not translated or verified.
void func_8001FE7C(void* menu, int participantIndex) {
    // TODO: identify the input action IDs and grid lookup table.
}

// FIRST DRAFT from 0x80020234 (632 bytes). Dispatches a participant's current
// pair of selection values through the shared 4x4 lookup table at 0x800F2368.
// For table results 1 through 0x15 it selects one of many embedded child
// records at fixed offsets from the controller, loads that record's callback
// displacement/function pointer, and invokes it with the participant index.
// Results -1, 0, and 0x16 have separate special paths; other values return
// without dispatch. The table likely maps the selected grid to a child slot,
// but neither the result names nor special-case meanings are known. Structural
// sketch only; not translated or verified.
void func_80020234(void* menu, int participantIndex) {
    // TODO: identify selection-grid entries and child callback contracts.
}

// FIRST DRAFT from 0x800204AC (1,228 bytes). Converts selector values 0..3
// into signed horizontal/vertical steps (the four combinations of -1 and +1),
// then locates one of the controller's embedded child-panel records and
// computes per-participant coordinates written into float arrays at +0x61D8
// and +0x61DC (participant stride 0xA0). Separate panel groups use distinct
// base positions and offsets, with one path consulting child flags and other
// paths reading dimensions/position fields from the child record. Unsupported
// selector values leave both steps at zero; unrecognized child records return
// without updating coordinates. Panel identities, units, and the exact meaning
// of the two coordinate arrays remain unknown. Structural sketch only; not
// translated or verified.
void func_800204AC(void* menu, int selector) {
    // TODO: recover embedded panel types and coordinate-space conventions.
}

// FIRST DRAFT from 0x80020978 (572 bytes). Handles a participant's confirm/
// selection action after checking frontend action IDs 7 and 8. It dispatches
// according to which embedded panel record is active: the base panel plays
// frontend sound 0x13 and calls func_80020BB4; several groups delegate to
// func_8002103C, func_80021178, func_80021604, func_80021850, or
// func_8002195C, with some groups also playing sound 0x13. The panel at +0x13C
// uses a separate path with mode value 1. Exact panel semantics, action
// meanings, and child routines' effects are unresolved. Structural sketch
// only; not translated or verified.
void func_80020978(void* menu, int participantIndex) {
    // TODO: identify the panel-specific selection/confirm actions.
}

// FIRST DRAFT from 0x80020BB4 (1,160 bytes). Handles a mode-toggle input for
// the four-participant setup UI. Frontend actions 7 and 8 cycle the signed
// mode byte at +0xAC through values 0..2, then mode-specific paths update the
// four slot widgets: they query connected/active participant states, assign
// child resource IDs in the 0xB4/0x76 and 0xBA..0xC1 ranges, and write per-slot
// bytes at +0x2F28 and related 0x90-stride child regions. Mode 2 has a separate
// per-slot branch using resource IDs around 0xB5..0xBF. This resembles cycling
// a match setup arrangement or participant type, but the displayed modes,
// resource names, and byte meanings are not decoded. Structural sketch only;
// not translated or verified.
void func_80020BB4(void* menu, int participantIndex) {
    // TODO: identify mode labels, resources, and participant-state semantics.
}

// FIRST DRAFT from 0x80021178 (1,164 bytes). Updates one participant's slot
// choice when frontend action 7 or 8 is pressed. It branches on the current
// setup mode byte at +0xAC: modes 0/1 cycle the selected slot's state byte
// through a small 0..2 range, while mode 2 uses a larger bounded range and
// scans/adjusts related slot values to avoid forbidden/conflicting positions.
// The selected slot is reached through the +0x641C participant-to-slot table;
// state bytes live in repeated 0x90-byte slot records. Availability checks use
// the frontend participant service. Exact state labels, conflict rules, and
// mode meanings are not established. Structural sketch only; not translated
// or verified.
void func_80021178(void* menu, int participantIndex) {
    // TODO: recover the mode-specific legal slot-state transition rules.
}

// FIRST DRAFT from 0x80021604 (588 bytes). Cycles the selected participant's
// byte field at +0x3398 in response to frontend action 7/8. In modes 0/1 it
// wraps through values 0..3; in mode 2 it wraps through 0..1. It then maps the
// resulting value to resource IDs 0xBE..0xC1 and applies the corresponding
// resource to a repeated child widget at +0x330C within the selected 0x90-byte
// slot record. This appears to cycle a four-choice/two-choice participant
// attribute, but the UI label and attribute meaning are unknown. Structural
// sketch only; not translated or verified.
void func_80021604(void* menu, int participantIndex) {
    // TODO: identify the +0x3398 selection field and localized resource IDs.
}

// The following internal entry points were split from the 0x8002195C assembly
// span. Each has an independent stack/LR prologue. Their descriptions are
// structural first drafts based on assembly call targets and field access;
// no source translation or verification has been performed.

// UNVERIFIED FIRST DRAFT from 0x8002195C (272 bytes).
// For participant actions 7/8, dispatches the selected slot's panel according
// to a six-byte-stride lookup table; the table's labels remain unknown.
void func_8002195C(void *menu_pointer, int participant_index) {
    uint8_t *menu = static_cast<uint8_t *>(menu_pointer);
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *frontend_service = *reinterpret_cast<uint8_t **>(game + 0x4FCu);
    auto action_down = reinterpret_cast<int (*)(void *, int, int)>(0x8000650Cu);
    if (!action_down(frontend_service, 7, participant_index) &&
        !action_down(frontend_service, 8, participant_index)) return;

    const uint32_t slot = *reinterpret_cast<uint32_t *>(menu + 0x641Cu + participant_index * 4);
    uint8_t *participant_data = *reinterpret_cast<uint8_t **>(game + 0x518u);
    const uint8_t choice = participant_data[0x56Bu + slot * 0x17u];
    const uint8_t class_value = *reinterpret_cast<const uint8_t *>(0x801A5B4Du + choice * 6u);
    uint8_t *panel = menu + 0x426Cu + slot * 0x740u;

    if (class_value > 1u) {
        if (action_down(frontend_service, 7, participant_index))
            reinterpret_cast<void (*)(void *)>(0x800122CCu)(panel);
        else
            reinterpret_cast<void (*)(void *)>(0x80012240u)(panel);
        reinterpret_cast<void (*)(void *)>(0x80012358u)(panel);
        return;
    }

    uint8_t *audio = *reinterpret_cast<uint8_t **>(game + 0x2D894u);
    reinterpret_cast<void (*)(void *, int)>(0x8007AAACu)(audio, 1);
}

// UNVERIFIED FIRST DRAFT from 0x80021A6C (1,004 bytes).
// Constructs a resource-backed control tree with repeated selector widgets.
// The embedded object names and layout-unit meanings remain unresolved.
void func_80021A6C(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    uint8_t *vtable = *reinterpret_cast<uint8_t **>(self + 0x1Cu);
    const float base_x = *reinterpret_cast<const float *>(0x800F23D8u);
    const float base_y = *reinterpret_cast<const float *>(0x800F23DCu);
    const float first_y = *reinterpret_cast<const float *>(0x800F23D4u);
    const float row_step = *reinterpret_cast<const float *>(0x800F23E8u);
    const float fade_value = *reinterpret_cast<const float *>(0x800F23E4u);
    const auto resource = reinterpret_cast<void (*)(void *, uint32_t)>(0x8001083Cu);
    const auto label = reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u);
    const auto fade = reinterpret_cast<void (*)(void *, float)>(0x80010E74u);
    const auto enable = reinterpret_cast<void (*)(void *, uint32_t)>(0x8001084Cu);
    const auto position = reinterpret_cast<void (*)(void *, float, float)>(0x8001034Cu);

    *reinterpret_cast<float *>(self + 0x5Cu) = base_x;
    *reinterpret_cast<float *>(self + 0x60u) = base_y;
    uint8_t *const primary = self + 0x20u;
    resource(primary, 0x1Eu);label(primary, 0x24u);
    fade(primary, *reinterpret_cast<const float *>(0x800F23E0u));
    enable(primary, 1u);
    *reinterpret_cast<uint32_t *>(self + 0x74u) = 0;
    *reinterpret_cast<uint32_t *>(self + 0x64u) = 1;

    const int16_t body_offset = *reinterpret_cast<int16_t *>(vtable + 0x38u);
    const uint32_t body_callback = *reinterpret_cast<uint32_t *>(vtable + 0x3Cu);
    auto notify_body = reinterpret_cast<void (*)(void *, void *)>(body_callback);

    uint8_t *const widget_ac = self + 0xACu;
    resource(widget_ac, 0x5Cu);label(widget_ac, 0x24u);fade(widget_ac, fade_value);
    enable(widget_ac, 1u);self[0x138u] = 0;
    *reinterpret_cast<float *>(self + 0xE8u) = base_x;
    *reinterpret_cast<float *>(self + 0xECu) = base_y;

    float y = first_y + row_step;
    uint8_t *const widget_37c = self + 0x37Cu;
    resource(widget_37c, 0x1Fu);label(widget_37c, 0x24u);fade(widget_37c, fade_value);
    *reinterpret_cast<float *>(self + 0x3B8u) = base_x;
    *reinterpret_cast<float *>(self + 0x3BCu) = y;enable(widget_37c, 1u);
    y += row_step;

    uint8_t *const widget_40c = self + 0x40Cu;
    resource(widget_40c, 0x21u);label(widget_40c, 0x24u);fade(widget_40c, fade_value);
    *reinterpret_cast<float *>(self + 0x448u) = base_x;
    *reinterpret_cast<float *>(self + 0x44Cu) = y;enable(widget_40c, 1u);
    y += row_step;

    uint8_t *const widget_1cc = self + 0x1CCu;
    resource(widget_1cc, 0x5Bu);label(widget_1cc, 0x24u);fade(widget_1cc, fade_value);
    *reinterpret_cast<float *>(self + 0x208u) = base_x;
    *reinterpret_cast<float *>(self + 0x20Cu) = y;enable(widget_1cc, 1u);
    y += row_step;

    uint8_t *const widget_13c = self + 0x13Cu;
    resource(widget_13c, 0x5Au);label(widget_13c, 0x24u);fade(widget_13c, fade_value);
    *reinterpret_cast<float *>(self + 0x178u) = base_x;
    *reinterpret_cast<float *>(self + 0x17Cu) = y;enable(widget_13c, 1u);
    y += row_step;

    uint8_t *const widget_2ec = self + 0x2ECu;
    resource(widget_2ec, 0x6Au);label(widget_2ec, 0x24u);fade(widget_2ec, fade_value);
    *reinterpret_cast<float *>(self + 0x328u) = base_x;
    *reinterpret_cast<float *>(self + 0x32Cu) = y;enable(widget_2ec, 1u);
    y += row_step;

    uint8_t *const widget_25c = self + 0x25Cu;
    resource(widget_25c, 0x6Cu);label(widget_25c, 0x24u);fade(widget_25c, fade_value);
    *reinterpret_cast<float *>(self + 0x298u) = base_x;
    *reinterpret_cast<float *>(self + 0x29Cu) = y;enable(widget_25c, 1u);
    y += row_step;y += row_step;

    uint8_t *const widget_49c = self + 0x49Cu;
    resource(widget_49c, 0x7Bu);label(widget_49c, 0x24u);fade(widget_49c, fade_value);
    *reinterpret_cast<float *>(self + 0x4D8u) = base_x;
    *reinterpret_cast<float *>(self + 0x4DCu) = y;enable(widget_49c, 1u);

    uint8_t *const range_widget = self + 0x52Cu;
    reinterpret_cast<void (*)(void *, uint32_t, uint32_t)>(0x80011420u)(range_widget, 0x4Au, 0x4Bu);
    *reinterpret_cast<uint32_t *>(self + 0x570u) = 1;
    *reinterpret_cast<uint32_t *>(self + 0x574u) = 0;
    notify_body(self + body_offset, primary);
    notify_body(self + body_offset, range_widget);
    notify_body(self + body_offset, widget_ac);
    notify_body(self + body_offset, widget_37c);
    notify_body(self + body_offset, widget_13c);
    notify_body(self + body_offset, widget_2ec);
    notify_body(self + body_offset, widget_25c);
    notify_body(self + body_offset, widget_49c);

    const int16_t row_offset = *reinterpret_cast<int16_t *>(vtable + 0x50u);
    const uint32_t row_callback = *reinterpret_cast<uint32_t *>(vtable + 0x54u);
    auto notify_row = reinterpret_cast<void (*)(void *, void *, uint32_t)>(row_callback);
    notify_row(self + row_offset, widget_ac, 0u);
    notify_row(self + row_offset, widget_ac, 1u);
}

// UNVERIFIED FIRST DRAFT from 0x80021E58 (476 bytes).
// Queries four participants for frontend actions and returns a state code
// selected from the active child pointer. Action meanings are still unknown.
int func_80021E58(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    uint8_t *global = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *participant_service = *reinterpret_cast<uint8_t **>(global + 0x518u);
    uint8_t *frontend_service = *reinterpret_cast<uint8_t **>(global + 0x4FCu);

    reinterpret_cast<void (*)(void *, int)>(0x8001598Cu)(participant_service, 1);
    if (reinterpret_cast<int (*)(void *)>(0x80015994u)(participant_service)) return 6;

    auto action_down = reinterpret_cast<int (*)(void *, int, int)>(0x8000650Cu);
    uint8_t *vtable = *reinterpret_cast<uint8_t **>(self + 0x1Cu);
    for (uint32_t participant = 0; participant < 4; ++participant) {
        if (action_down(frontend_service, 6, int(participant))) {
            const int16_t offset = *reinterpret_cast<int16_t *>(vtable + 0x40u);
            const uint32_t address = *reinterpret_cast<uint32_t *>(vtable + 0x44u);
            reinterpret_cast<void (*)(void *, uint32_t)>(address)(self + offset, participant);
        }
        if (action_down(frontend_service, 5, int(participant))) {
            const int16_t offset = *reinterpret_cast<int16_t *>(vtable + 0x48u);
            const uint32_t address = *reinterpret_cast<uint32_t *>(vtable + 0x4Cu);
            reinterpret_cast<void (*)(void *, uint32_t)>(address)(self + offset, participant);
        }

        uint32_t sound = 0;
        if (action_down(frontend_service, 2, int(participant))) sound = 1;
        else if (action_down(frontend_service, 1, int(participant))) sound = 0x13;
        if (!sound) continue;

        uint8_t *audio = *reinterpret_cast<uint8_t **>(global + 0x2D894u);
        reinterpret_cast<void (*)(void *, int)>(0x8007AAACu)(audio, int(sound));
        uint8_t *active_child = *reinterpret_cast<uint8_t **>(self);
        if (active_child == self + 0x0ACu) return 4;
        if (active_child == self + 0x13Cu) return 7;
        if (active_child == self + 0x1CCu) return 8;
        if (active_child == self + 0x25Cu) return 9;
        if (active_child == self + 0x2ECu) return 0x13;
        if (active_child == self + 0x37Cu) return 0x15;
        if (active_child == self + 0x40Cu) return 0x12;
        if (active_child == self + 0x49Cu) return 0;
    }
    return 6;
}

// UNVERIFIED FIRST DRAFT from 0x80022034 (616 bytes).
// Updates language-sensitive selector layout and maps several global frontend
// settings to resources and local state bytes. The option labels are unknown.
void func_80022034(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    const int language = reinterpret_cast<int (*)()>(0x8001006Cu)();
    const float layout_value = *reinterpret_cast<const float *>(
        language == 3 ? 0x800F23ECu : 0x800F23F0u);
    *reinterpret_cast<float *>(0x80173DA8u) = layout_value;
    const auto set_fade = reinterpret_cast<void (*)(void *, float)>(0x80010E74u);
    const auto set_resource = reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u);
    uint8_t *const first = self + 0xACu;
    uint8_t *const second = self + 0x13Cu;
    uint8_t *const third = self + 0x1CCu;
    uint8_t *const fourth = self + 0x25Cu;
    uint8_t *const fifth = self + 0x2ECu;
    const float fade_value = *reinterpret_cast<const float *>(0x80173DA8u);
    set_fade(first, fade_value);set_fade(second, fade_value);set_fade(third, fade_value);
    set_fade(fourth, fade_value);set_fade(fifth, fade_value);

    const int32_t choice = *reinterpret_cast<const int32_t *>(0x801A5C10u);
    uint32_t resource = 0x4Fu;
    uint8_t state = 1;
    if (choice == -1) { resource = 0x51u; state = 3; }
    else if (choice == 0x3C) { resource = 0x4Eu; state = 0; }
    else if (choice == 0x78) { resource = 0x50u; state = 2; }
    else *reinterpret_cast<int32_t *>(0x801A5C10u) = 0x5A;
    set_resource(first, resource);
    self[0x138u] = state;

    const uint8_t choice2 = *reinterpret_cast<const uint8_t *>(0x801A5C14u);
    if (choice2 == 1u) { set_resource(second, 0x53u); self[0x1C8u] = 0; }
    else if (choice2 == 3u) { set_resource(second, 0x54u); self[0x1C8u] = 1; }
    else if (choice2 == 5u) { set_resource(second, 0x55u); self[0x1C8u] = 2; }

    const uint32_t enabled_a = *reinterpret_cast<const uint32_t *>(0x801A5BF8u);
    set_resource(fourth, enabled_a ? 0x15u : 0x16u);
    self[0x2E8u] = enabled_a ? 1u : 0u;
    const uint32_t enabled_b = *reinterpret_cast<const uint32_t *>(0x801A5C00u);
    set_resource(fifth, enabled_b ? 0x15u : 0x16u);
    self[0x378u] = enabled_b ? 1u : 0u;

    const uint8_t choice3 = *reinterpret_cast<const uint8_t *>(0x801A5C15u);
    if (choice3 == 0u) set_resource(third, 0x57u);
    else if (choice3 == 1u) set_resource(third, 0x58u);
    else if (choice3 == 2u) set_resource(third, 0x59u);
    self[0x258u] = choice3;
}

// 0x8002229C (880 bytes): resource-backed animated frontend control setup,
// structurally similar to 0x80021A6C but with a different constant set.
void func_8002229C() { /* FIRST DRAFT; TODO: identify control/resource role. */ }

// 0x8002260C (1,320 bytes): participant-indexed frontend input/state routine.
// It reads controller state, updates child resources/state, and emits a menu
// sound on selected paths. Exact event mapping is unresolved.
void func_8002260C() { /* FIRST DRAFT; TODO: recover state/event meanings. */ }

// FIRST DRAFT: converts two global animation parameters to signed byte
// indices, then applies each through the 0x80173DAC lookup table. The table
// and parameter names are unknown; the observed fields and fctiwz truncation
// are preserved explicitly.
void func_80022B34(void *control_pointer) {
    uint8_t *control = static_cast<uint8_t *>(control_pointer);
    uint8_t *global_parameters = reinterpret_cast<uint8_t *>(0x801A5B48u);
    const uint32_t index_map_address = 0x80173DACu;
    const float multiplier = *reinterpret_cast<float *>(0x800F240Cu);
    const float bias = *reinterpret_cast<float *>(0x800F2410u);
    auto apply_index = reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u);

    const float first_value = fmaf(
        *reinterpret_cast<float *>(global_parameters + 0xC0), multiplier, bias);
    const int32_t first_integer = static_cast<int32_t>(first_value);
    const int8_t first_index = static_cast<int8_t>(first_integer);
    control[0x138] = static_cast<uint8_t>(first_integer);
    const uint32_t first_map_address = index_map_address +
        static_cast<uint32_t>(static_cast<int32_t>(first_index));
    apply_index(control + 0xAC,
                *reinterpret_cast<uint8_t *>(first_map_address));

    const float second_value = fmaf(
        *reinterpret_cast<float *>(global_parameters + 0xC4), multiplier, bias);
    const int32_t second_integer = static_cast<int32_t>(second_value);
    const int8_t second_index = static_cast<int8_t>(second_integer);
    control[0x1C8] = static_cast<uint8_t>(second_integer);
    const uint32_t second_map_address = index_map_address +
        static_cast<uint32_t>(static_cast<int32_t>(second_index));
    apply_index(control + 0x13C,
                *reinterpret_cast<uint8_t *>(second_map_address));
}

// 0x80022BDC (604 bytes): another resource-backed frontend control setup
// routine with language/layout helpers and fixed float constants.
void func_80022BDC() { /* FIRST DRAFT; TODO: identify control type. */ }

// 0x80022E38 (1,244 bytes): frontend settings/state handler. It polls menu
// actions, updates control state, plays sound, and calls SetMasterVolumes with
// two float values on one path. Likely includes audio-level UI handling, but
// exact control semantics are not confirmed.
void func_80022E38() { /* FIRST DRAFT; TODO: recover settings actions/values. */ }

// FIRST DRAFT: selects one of two child resources from a global word at
// 0x801A5BF4 and records the selected state in the object's byte +0x138.
void func_80023314(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    const uint32_t global_state = *reinterpret_cast<uint32_t *>(0x801A5BF4u);
    if (global_state != 0) {
        reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u)(
            self + 0xAC, 0x15u);
        self[0x138] = 1;
    } else {
        reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u)(
            self + 0xAC, 0x16u);
        self[0x138] = static_cast<uint8_t>(global_state);
    }
}

// FIRST DRAFT: constructs a frontend control with three child resources and
// one paired sub-control at 0x80023374 (532 bytes). Child roles remain unknown;
// field offsets, resource IDs, constants and callback slots follow the DOL.
void func_80023374(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    const float layout_a = *reinterpret_cast<float *>(0x800F2440u);
    const float layout_b = *reinterpret_cast<float *>(0x800F2444u);
    float running_layout = *reinterpret_cast<float *>(0x800F243Cu);
    uint8_t *child_a = self + 0x20;
    uint8_t *child_b = self + 0xAC;
    uint8_t *child_c = self + 0x13C;
    uint8_t *sub_control = self + 0x1CC;

    *reinterpret_cast<float *>(self + 0x5C) = layout_a;
    *reinterpret_cast<float *>(self + 0x60) = layout_b;
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001083Cu)(child_a, 0x5Bu);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u)(child_a, 0x24u);
    reinterpret_cast<void (*)(void *, float)>(0x80010E74u)(
        child_a, *reinterpret_cast<float *>(0x800F2448u));
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001084Cu)(child_a, 1u);

    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001083Cu)(child_b, 0x14u);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u)(child_b, 0x16u);
    reinterpret_cast<void (*)(void *, float)>(0x80010E74u)(
        child_b, *reinterpret_cast<float *>(0x800F244Cu));
    *reinterpret_cast<float *>(self + 0xE8) = layout_a;
    *reinterpret_cast<float *>(self + 0xEC) = running_layout;
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001084Cu)(child_b, 1u);
    self[0x138] = 0;

    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001083Cu)(child_c, 0x6Bu);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u)(child_c, 0x24u);
    reinterpret_cast<void (*)(void *, float)>(0x80010E74u)(
        child_c, *reinterpret_cast<float *>(0x800F244Cu));
    *reinterpret_cast<float *>(self + 0x178) = layout_a;
    const float increment = *reinterpret_cast<float *>(0x800F2450u);
    running_layout = running_layout + increment;
    running_layout = running_layout + increment;
    *reinterpret_cast<float *>(self + 0x17C) = running_layout;
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001084Cu)(child_c, 1u);

    reinterpret_cast<void (*)(void *, uint32_t, uint32_t)>(0x80011420u)(
        sub_control, 0x4Cu, 0x4Bu);
    *reinterpret_cast<uint32_t *>(self + 0x210) = 1;
    *reinterpret_cast<uint32_t *>(self + 0x214) = 0;

    uint8_t *callbacks = *reinterpret_cast<uint8_t **>(self + 0x1C);
    const int16_t child_callback_offset =
        *reinterpret_cast<int16_t *>(callbacks + 0x38);
    const uint32_t child_callback_address =
        *reinterpret_cast<uint32_t *>(callbacks + 0x3C);
    auto child_callback =
        reinterpret_cast<void (*)(void *, void *)>(child_callback_address);
    child_callback(self + child_callback_offset, child_a);
    child_callback(self + child_callback_offset, sub_control);
    child_callback(self + child_callback_offset, child_b);
    child_callback(self + child_callback_offset, child_c);

    const int16_t indexed_callback_offset =
        *reinterpret_cast<int16_t *>(callbacks + 0x50);
    const uint32_t indexed_callback_address =
        *reinterpret_cast<uint32_t *>(callbacks + 0x54);
    auto indexed_callback = reinterpret_cast<void (*)(void *, void *, uint32_t)>(
        indexed_callback_address);
    indexed_callback(self + indexed_callback_offset, child_b, 0u);
    indexed_callback(self + indexed_callback_offset, child_b, 1u);

    const int16_t final_callback_offset =
        *reinterpret_cast<int16_t *>(callbacks + 0x30);
    const uint32_t final_callback_address =
        *reinterpret_cast<uint32_t *>(callbacks + 0x34);
    reinterpret_cast<void (*)(void *)>(final_callback_address)(
        self + final_callback_offset);
}

// FIRST DRAFT: participant-indexed frontend selector at 0x80023588 (596
// bytes). Menu action meanings are not named; action IDs, callbacks, sounds,
// state writes and return values follow the assembly control flow.
int32_t func_80023588(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    void *participant_manager = *reinterpret_cast<void **>(game + 0x518u);
    void *control = *reinterpret_cast<void **>(game + 0x4FCu);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001598Cu)(
        participant_manager, 1u);
    if (reinterpret_cast<int32_t (*)(void *)>(0x80015994u)(participant_manager) != 0)
        return 8;

    const auto query = reinterpret_cast<int32_t (*)(void *, uint32_t, uint32_t)>(
        0x8000650Cu);
    const auto play_frontend_sound = [game](int32_t sound_id) {
        void *audio = *reinterpret_cast<void **>(game + 0x2D894u);
        reinterpret_cast<void (*)(void *, int32_t)>(0x8007AAACu)(audio, sound_id);
    };
    const auto dispatch_child = [self](uint32_t participant,
                                       uint32_t callback_offset) {
        uint8_t *callbacks = *reinterpret_cast<uint8_t **>(self + 0x1C);
        const int16_t object_offset =
            *reinterpret_cast<int16_t *>(callbacks + callback_offset);
        const uint32_t target = *reinterpret_cast<uint32_t *>(
            callbacks + callback_offset + 4u);
        reinterpret_cast<void (*)(void *, uint32_t)>(target)(
            self + object_offset, participant);
    };

    for (uint32_t participant = 0; participant < 4; ++participant) {
        if (query(control, 6u, participant) != 0)
            dispatch_child(participant, 0x40u);
        if (query(control, 5u, participant) != 0)
            dispatch_child(participant, 0x48u);

        if (query(control, 2u, participant) != 0) {
            play_frontend_sound(1);
            return 6;
        }

        if (query(control, 4u, participant) != 0) {
            play_frontend_sound(0x13);
            if (*reinterpret_cast<void **>(self) == self + 0xAC)
                self[0x138] = 1;
        }
        if (query(control, 3u, participant) != 0) {
            play_frontend_sound(0x13);
            if (*reinterpret_cast<void **>(self) == self + 0xAC)
                self[0x138] = 0;
        }
        if (query(control, 1u, participant) != 0) {
            play_frontend_sound(0x13);
            if (*reinterpret_cast<void **>(self) == self + 0xAC)
                self[0x138] = self[0x138] == 1 ? 0 : 1;
            if (*reinterpret_cast<void **>(self) == self + 0x13C)
                *reinterpret_cast<uint32_t *>(0x801A5BF4u) =
                    self[0x138] == 1 ? 1u : 0u;
        }
    }

    const int8_t selection_state = static_cast<int8_t>(self[0x138]);
    if (selection_state == 0) {
        reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u)(
            self + 0xAC, 0x16u);
    } else if (selection_state == 1) {
        reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u)(
            self + 0xAC, 0x15u);
    }
    return 9;
}

// FIRST DRAFT: frontend child reset at 0x800237DC (228 bytes). State bytes in
// the participant manager are kept as raw offsets until their roles are named.
void func_800237DC(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    reinterpret_cast<void (*)(void *)>(0x80014460u)(self);
    uint8_t *child = self + 0x20;
    reinterpret_cast<void (*)(void *)>(0x80012434u)(child);

    uint8_t *participants = *reinterpret_cast<uint8_t **>(game + 0x518u);
    participants[0x563] = 1;
    participants[0x57A] = 1;
    participants[0x560] = 0;
    participants[0x577] = 1;

    const uint8_t selection = participants[0x56B];
    if (selection >= 8u && selection <= 9u) {
        reinterpret_cast<void (*)(void *, uint32_t)>(0x80012AC0u)(child, 0u);
        participants[0x56B] = 0;
    } else {
        reinterpret_cast<void (*)(void *, uint32_t)>(0x80012AC0u)(
            child, selection);
    }

    *reinterpret_cast<uint32_t *>(self + 0x18) = 0;
    uint8_t *callback_table = *reinterpret_cast<uint8_t **>(self + 0x1C);
    const int16_t callback_offset =
        *reinterpret_cast<int16_t *>(callback_table + 0x50);
    const uint32_t callback_address =
        *reinterpret_cast<uint32_t *>(callback_table + 0x54);
    reinterpret_cast<void (*)(void *, void *, uint32_t)>(callback_address)(
        self + callback_offset, child, 0u);
    *reinterpret_cast<uint32_t *>(self + 0xA9C) = 0;
    *reinterpret_cast<uint32_t *>(self + 0xAA0) = 0;
}

// FIRST DRAFT: initializes a frontend child and its paired sub-control at
// 0x800238C0 (208 bytes). The user-facing roles of the two children remain
// unknown; all writes and helper arguments follow the assembly offsets.
void func_800238C0(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    uint8_t *child = self + 0x20;
    uint8_t *sub_control = self + 0x910;
    const float neutral_layout = *reinterpret_cast<float *>(0x800F2464u);
    const float child_scale = *reinterpret_cast<float *>(0x800F2468u);

    *reinterpret_cast<float *>(self + 0x5C) = neutral_layout;
    *reinterpret_cast<float *>(self + 0x60) = neutral_layout;
    reinterpret_cast<void (*)(void *)>(0x80012434u)(child);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x80012B50u)(child, 1u);
    reinterpret_cast<void (*)(void *, float, float)>(0x800127E8u)(
        child, child_scale, child_scale);
    *reinterpret_cast<uint32_t *>(self + 0x64) = 1;

    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *participants = *reinterpret_cast<uint8_t **>(game + 0x518u);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x80012AC0u)(
        child, participants[0x56B]);
    reinterpret_cast<void (*)(void *, uint32_t, uint32_t)>(0x80011420u)(
        sub_control, 0x4Au, 0x4Bu);

    uint8_t *callbacks = *reinterpret_cast<uint8_t **>(self + 0x1C);
    const int16_t callback_offset = *reinterpret_cast<int16_t *>(callbacks + 0x38);
    const uint32_t callback_address = *reinterpret_cast<uint32_t *>(callbacks + 0x3C);
    auto callback = reinterpret_cast<void (*)(void *, void *)>(callback_address);
    callback(self + callback_offset, child);
    callback(self + callback_offset, sub_control);
}

// FIRST DRAFT from 0x80023990 (436 bytes): handles participant-indexed
// frontend actions and the selected child state. Action meanings are left as
// numeric IDs because the assembly alone does not identify their UI labels.
int32_t func_80023990(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    reinterpret_cast<void (*)(void *)>(0x80014408u)(self);

    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *participant_manager =
        *reinterpret_cast<uint8_t **>(game + 0x518u);
    uint8_t *control = *reinterpret_cast<uint8_t **>(game + 0x4FCu);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001598Cu)(
        participant_manager, 1u);

    const auto query = reinterpret_cast<int32_t (*)(void *, uint32_t, uint32_t)>(
        0x8000650Cu);
    const auto play_frontend_sound = [game](int32_t sound_id) {
        void *audio = *reinterpret_cast<void **>(game + 0x2D894u);
        reinterpret_cast<void (*)(void *, int32_t)>(0x8007AAACu)(audio, sound_id);
    };

    const int32_t participant_count =
        *reinterpret_cast<int32_t *>(control + 0x8u);
    uint8_t participant = 0;
    while (static_cast<int32_t>(participant) < participant_count) {
        // A nonzero manager status suppresses this participant's controls.
        if (reinterpret_cast<int32_t (*)(void *)>(0x80015994u)(
                participant_manager) == 0) {
            if (query(control, 1u, participant) != 0) {
                play_frontend_sound(0x13);
                *reinterpret_cast<uint32_t *>(self + 0xA9Cu) = 1u;
                uint8_t *primary_child = *reinterpret_cast<uint8_t **>(self);
                *reinterpret_cast<uint32_t *>(primary_child + 0x50u) = 1u;
                participant_manager[0x560u] = 0;
                participant_manager[0x577u] = 1;
                participant_manager[0x56Eu] = participant;
                participant_manager[0x56Fu] = participant;
                return 0x10;
            }

            if (query(control, 2u, participant) != 0) {
                play_frontend_sound(1);
                if (*reinterpret_cast<uint32_t *>(self + 0xA9Cu) == 0)
                    return 4;
                *reinterpret_cast<uint32_t *>(self + 0xA9Cu) = 0;
                uint8_t *primary_child = *reinterpret_cast<uint8_t **>(self);
                *reinterpret_cast<uint32_t *>(primary_child + 0x50u) = 0;
            }

            if (query(control, 4u, participant) != 0 &&
                *reinterpret_cast<uint32_t *>(self + 0xA9Cu) == 0) {
                reinterpret_cast<void (*)(void *, uint32_t, uint32_t, uint32_t)>(
                    0x8001288Cu)(self + 0x20u, 0u, 0u, 1u);
            }
            if (query(control, 3u, participant) != 0 &&
                *reinterpret_cast<uint32_t *>(self + 0xA9Cu) == 0) {
                reinterpret_cast<void (*)(void *, uint32_t, uint32_t, uint32_t)>(
                    0x80012988u)(self + 0x20u, 0u, 0u, 1u);
            }
        }
        participant = static_cast<uint8_t>(participant + 1u);
    }
    return 0xA;
}

// FIRST DRAFT from 0x80023B44 (1,084 bytes): initializes two groups of
// participant controls and their repeated embedded children. Field labels
// and several table roles remain unknown; offsets and calls track the DOL.
void func_80023B44(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *participants = *reinterpret_cast<uint8_t **>(game + 0x518u);

    const int32_t control_offsets[] = {
        0x4C, 0x50, 0x54, 0x58, 0x64, 0x23E0, 0x40BC, 0x40B4,
        0x40B8, 0x29A4, 0x29A8, 0x242C, 0x2430, 0x2434, 0x4524,
        0x45B0, 0x20, 0x910, 0x1200, 0x1AF0
    };
    void *control_bases[20] = {};
    for (unsigned i = 0; i < 20; ++i)
        control_bases[i] = self + control_offsets[i];

    self[0x46D1] = 0;
    self[0x46D2] = 0;
    self[0x46D0] = 0;
    const auto init_layout = reinterpret_cast<void (*)(void *, const void *, const void *)>(0x800103D4u);
    init_layout(self + 0x20, reinterpret_cast<const void *>(0x80173DB8u),
                reinterpret_cast<const void *>(0x80173DC0u));
    init_layout(self + 0x910, reinterpret_cast<const void *>(0x80173DC8u),
                reinterpret_cast<const void *>(0x80173DD0u));
    init_layout(self + 0x1200, reinterpret_cast<const void *>(0x80173DD8u),
                reinterpret_cast<const void *>(0x80173DE0u));
    init_layout(self + 0x1AF0, reinterpret_cast<const void *>(0x80173DE8u),
                reinterpret_cast<const void *>(0x80173DF0u));

    const float base_size = *reinterpret_cast<float *>(0x800F2478u);
    const auto reset_child = reinterpret_cast<void (*)(void *, uint32_t)>(0x80012AD0u);
    const auto select_child = reinterpret_cast<void (*)(void *, uint32_t)>(0x80012AC0u);
    const auto set_scale = reinterpret_cast<void (*)(void *, float, float)>(0x800127E8u);
    const auto set_resource = reinterpret_cast<void (*)(void *, uint32_t)>(0x8001083Cu);
    for (uint32_t group = 0; group < 2; ++group) {
        const uint32_t group_offset = group * 0x11E0u;
        const uint32_t group_small = group * 0xB88u;
        const uint32_t group_ui = group * 0x140u;
        const uint32_t group_slots = group * 0x17u;
        for (uint32_t participant = 0; participant < 2; ++participant) {
            const uint32_t slot = group_slots + participant;
            const uint32_t record = group_offset + participant * 0x8F0u;
            uint8_t *child = self + 0x20u + record;
            reset_child(child, 0u);
            select_child(child, participants[0x56Bu + slot]);

            const float x = *reinterpret_cast<float *>(control_bases[0] + record);
            const float y = *reinterpret_cast<float *>(control_bases[1] + record);
            *reinterpret_cast<float *>(self + 0x5Cu + record) = x;
            *reinterpret_cast<float *>(self + 0x60u + record) = y;
            set_scale(child, x, y);

            *reinterpret_cast<uint32_t *>(control_bases[5] + group * 8u + participant * 4u) = 0;
            participants[0x564u + slot] = 0;
            *reinterpret_cast<uint32_t *>(control_bases[6] + group_ui + participant * 0xA0u) = 1;
            *reinterpret_cast<uint32_t *>(self + 0x29ACu + group_small + participant * 0x5C4u) = 1;
            *reinterpret_cast<uint32_t *>(self + 0x2968u + group_small + participant * 0x5C4u) = 1;
            *reinterpret_cast<uint32_t *>(control_bases[9] + group_small + participant * 0x5C4u) = 1;

            const float value_x = *reinterpret_cast<float *>(control_bases[0] + record);
            const float value_y = *reinterpret_cast<float *>(control_bases[1] + record);
            *reinterpret_cast<float *>(control_bases[9] + group_small + participant * 0x5C4u) = value_x;
            *reinterpret_cast<float *>(control_bases[8] + group_ui + participant * 0xA0u) = value_x;
            *reinterpret_cast<float *>(control_bases[7] + group_small + participant * 0x5C4u) = value_y;
            *reinterpret_cast<float *>(control_bases[10] + group_small + participant * 0x5C4u) = value_y;

            float size_x = *reinterpret_cast<float *>(control_bases[2] + record);
            if (size_x < base_size) size_x = -size_x;
            const float size_y = *reinterpret_cast<float *>(control_bases[3] + record);
            reinterpret_cast<void (*)(void *, float, float)>(0x8001034Cu)(
                self + 0x4078u + group_ui + participant * 0xA0u + 0x74u, size_x, size_y);
            reinterpret_cast<void (*)(void *, float, float)>(0x80011284u)(
                self + 0x2968u + group_small + participant * 0x5C4u, size_x, size_y);
        }

        uint8_t *group_record = *reinterpret_cast<uint8_t **>(self + 0x2460u + group * 0x2BCu);
        const int16_t record_offset = *reinterpret_cast<int16_t *>(group_record + 0x20u);
        const uint32_t record_callback = *reinterpret_cast<uint32_t *>(group_record + 0x24u);
        reinterpret_cast<void (*)(void *)>(record_callback)(self + 0x23F0u + group * 0x2BCu + record_offset);
        *reinterpret_cast<uint32_t *>(self + 0x2434u + group * 0x2BCu) = 0;
        *reinterpret_cast<float *>(self + 0x242Cu + group_offset) =
            *reinterpret_cast<float *>(self + 0x5Cu) - *reinterpret_cast<float *>(0x800F247Cu);
        *reinterpret_cast<float *>(self + 0x2430u + group * 0x2BCu) =
            *reinterpret_cast<float *>(self + 0x60u) + *reinterpret_cast<float *>(0x800F2480u);
        *reinterpret_cast<float *>(self + 0x4560u) = *reinterpret_cast<float *>(self + 0x5Cu);
        *reinterpret_cast<float *>(self + 0x4564u) = *reinterpret_cast<float *>(self + 0x60u) -
            *reinterpret_cast<float *>(0x800F2484u);
        *reinterpret_cast<float *>(self + 0x45ECu) = *reinterpret_cast<float *>(self + 0x123Cu);
        *reinterpret_cast<float *>(self + 0x45F0u) = *reinterpret_cast<float *>(self + 0x1240u) -
            *reinterpret_cast<float *>(0x800F2484u);
        *reinterpret_cast<uint32_t *>(self + 0x18u) = 1;
        *reinterpret_cast<uint32_t *>(self + 0x4568u) = 1;
        *reinterpret_cast<uint32_t *>(self + 0x46CCu) = 0;
        *reinterpret_cast<uint32_t *>(self + 0x45F4u) = 0;
        *reinterpret_cast<uint32_t *>(self + 0x4680u) = 0;
        *reinterpret_cast<uint32_t *>(self + 0x46C8u) = 0;
    }

    uint8_t *callback_table = *reinterpret_cast<uint8_t **>(self + 0x1Cu);
    const int16_t callback_offset = *reinterpret_cast<int16_t *>(callback_table + 0x50u);
    const uint32_t callback_address = *reinterpret_cast<uint32_t *>(callback_table + 0x54u);
    auto callback = reinterpret_cast<void (*)(void *, void *, uint32_t)>(callback_address);
    callback(self + callback_offset, self + 0x20u, 0u);
    callback(self + callback_offset, self + 0x910u, 0u);
    callback(self + callback_offset, self + 0x1200u, 1u);
    callback(self + callback_offset, self + 0x1AF0u, 1u);
    set_resource(self + 0x4524u, 0x78u);
    set_resource(self + 0x45B0u, 0x79u);
}

// UNVERIFIED FIRST DRAFT from 0x80023F80 (756 bytes).
// Per-frame update for a two-team, two-participant frontend composite. The
// object and vtable fields are kept as offsets until their class names are
// recovered. This mirrors the two nested assembly loops and its callback order.
void func_80023F80(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *participants = *reinterpret_cast<uint8_t **>(game + 0x518u);
    uint8_t *vtable = *reinterpret_cast<uint8_t **>(self + 0x1Cu);

    const auto widget_fade = reinterpret_cast<void (*)(void *, float)>(0x80010E74u);
    const auto widget_enable = reinterpret_cast<void (*)(void *, uint32_t)>(0x8001084Cu);
    const auto child_update = reinterpret_cast<void (*)(void *)>(0x80012434u);
    const auto set_resource = reinterpret_cast<void (*)(void *, void *, const void *)>(0x80010700u);
    const auto set_position = reinterpret_cast<void (*)(void *, float, float)>(0x8001034Cu);
    const auto set_range = reinterpret_cast<void (*)(void *, uint32_t, uint32_t)>(0x80011420u);
    const float child_fade = *reinterpret_cast<const float *>(0x800F2498u);
    const void *resource_child = reinterpret_cast<const void *>(0x800F2488u);

    for (uint32_t team = 0; team < 2; ++team) {
        const uint32_t participant_stride = team * 0x11E0u;
        const uint32_t small_stride = team * 0xB88u;
        const uint32_t widget_stride = team * 0x8Cu;
        const uint32_t selection_stride = team * 0x2BCu;
        const uint32_t cell_stride = team * 0x140u;
        for (uint32_t player = 0; player < 2; ++player) {
            const uint32_t child_stride = player * 0x8F0u;
            uint8_t *selector = self + 0x4524u + widget_stride;
            uint8_t *child = self + 0x20u + participant_stride + child_stride;
            widget_fade(selector, child_fade);
            widget_enable(selector, 1u);
            *reinterpret_cast<uint32_t *>(self + 0x4578u + widget_stride) = 1u;
            child_update(child);
            *reinterpret_cast<uint32_t *>(self + 0x68u + participant_stride + child_stride) = 1u;

            // Two methods are dispatched through the same relative vtable
            // entry with different receiver-side records.
            const int16_t method_offset = *reinterpret_cast<int16_t *>(vtable + 0x38u);
            const uint32_t method_address = *reinterpret_cast<uint32_t *>(vtable + 0x3Cu);
            auto method = reinterpret_cast<void (*)(void *, void *)>(method_address);
            method(self + method_offset, child);
            method(self + method_offset,
                   self + 0x2968u + small_stride + player * 0x5C4u);

            uint8_t *global = *reinterpret_cast<uint8_t **>(0x801A5B44u);
            uint8_t *global_resource = *reinterpret_cast<uint8_t **>(global + 0x518u);
            set_resource(self + 0x4078u + cell_stride + player * 0xA0u,
                         global_resource + 0x468u, resource_child);
            method(self + method_offset, self + 0x4078u + cell_stride + player * 0xA0u);
        }

        self[0x26A4u + selection_stride] = static_cast<uint8_t>(team);
        const int16_t group_offset = *reinterpret_cast<int16_t *>(vtable + 0x38u);
        const uint32_t group_callback = *reinterpret_cast<uint32_t *>(vtable + 0x3Cu);
        reinterpret_cast<void (*)(void *, void *)>(group_callback)(
            self + group_offset, self + 0x23F0u + selection_stride);
    }

    uint8_t *global_resource = *reinterpret_cast<uint8_t **>(game + 0x518u);
    set_resource(self + 0x42F8u, global_resource + 0x468u,
                 reinterpret_cast<const void *>(0x800F2490u));
    const float base = *reinterpret_cast<const float *>(0x800F249Cu);
    const float y = *reinterpret_cast<const float *>(0x800F24A0u);
    const float scale = *reinterpret_cast<const float *>(0x800F24A4u);
    *reinterpret_cast<float *>(self + 0x4334u) = base;
    *reinterpret_cast<float *>(self + 0x4338u) = y;
    set_position(self + 0x436Cu, scale, scale);
    set_range(self + 0x4398u, 0x4Au, 0x4Bu);

    const float x = *reinterpret_cast<const float *>(0x800F24A8u);
    const float y2 = *reinterpret_cast<const float *>(0x800F24ACu);
    *reinterpret_cast<float *>(self + 0x4678u) = base;
    *reinterpret_cast<uint32_t *>(self + 0x43E0u) = 0u;
    *reinterpret_cast<float *>(self + 0x467Cu) = x;
    widget_fade(self + 0x463Cu, x);
    *reinterpret_cast<uint32_t *>(self + 0x4680u) = 0u;
    widget_enable(self + 0x463Cu, 1u);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001083Cu)(self + 0x463Cu, 0x107u);

    // Final virtual notifications: five 0x3C callbacks, then one 0x34 entry.
    const int16_t notification_offset = *reinterpret_cast<int16_t *>(vtable + 0x38u);
    const uint32_t notification = *reinterpret_cast<uint32_t *>(vtable + 0x3Cu);
    auto notify = reinterpret_cast<void (*)(void *, void *)>(notification);
    notify(self + notification_offset, self + 0x42F8u);
    notify(self + notification_offset, self + 0x4398u);
    notify(self + notification_offset, self + 0x463Cu);
    notify(self + notification_offset, self + 0x4524u);
    notify(self + notification_offset, self + 0x45B0u);
    const int16_t final_offset = *reinterpret_cast<int16_t *>(vtable + 0x30u);
    const uint32_t final_callback = *reinterpret_cast<uint32_t *>(vtable + 0x34u);
    reinterpret_cast<void (*)(void *)>(final_callback)(self + final_offset);
}

// 0x80024274 (2,984 bytes): complex participant-indexed frontend action
// handler. It combines input checks, selection/state queries, child dispatch,
// and menu sounds across multiple branches.
void func_80024274() { /* FIRST DRAFT; TODO: recover branch/action table. */ }

// UNVERIFIED FIRST DRAFT from 0x80024E1C (1,068 bytes).
// Initializes the next composite participant-selection control tree. Names
// for the embedded controls and their selection flags remain unresolved.
void func_80024E1C(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *participants = *reinterpret_cast<uint8_t **>(game + 0x518u);

    uint8_t *const x_control = self + 0x4Cu;
    uint8_t *const y_control = self + 0x50u;
    uint8_t *const width_control = self + 0x54u;
    uint8_t *const height_control = self + 0x58u;
    uint8_t *const team_flags = self + 0x23E0u;
    uint8_t *const team_cells = self + 0x40BCu;
    uint8_t *const cell_x_a = self + 0x40B4u;
    uint8_t *const cell_y_a = self + 0x40B8u;
    uint8_t *const small_flags = self + 0x29ACu;
    uint8_t *const small_x_a = self + 0x29A4u;
    uint8_t *const small_y_a = self + 0x29A8u;
    uint8_t *const top_left = self + 0x242Cu;
    uint8_t *const top_state = self + 0x2434u;
    uint8_t *const top_right = self + 0x2430u;
    uint8_t *const group_one = self + 0x20u;
    uint8_t *const group_two = self + 0x910u;
    uint8_t *const group_three = self + 0x1200u;
    uint8_t *const group_four = self + 0x1AF0u;
    uint8_t *vtable = *reinterpret_cast<uint8_t **>(self + 0x1Cu);

    self[0x46C9u] = 0;
    self[0x46C8u] = 0;
    reinterpret_cast<void (*)(void *, const void *, const void *)>(0x800103D4u)(
        group_one, reinterpret_cast<const void *>(0x80173DF8u),
        reinterpret_cast<const void *>(0x80173E00u));
    reinterpret_cast<void (*)(void *, const void *, const void *)>(0x800103D4u)(
        group_two, reinterpret_cast<const void *>(0x80173E08u),
        reinterpret_cast<const void *>(0x80173E10u));
    reinterpret_cast<void (*)(void *, const void *, const void *)>(0x800103D4u)(
        group_three, reinterpret_cast<const void *>(0x80173E18u),
        reinterpret_cast<const void *>(0x80173E20u));
    reinterpret_cast<void (*)(void *, const void *, const void *)>(0x800103D4u)(
        group_four, reinterpret_cast<const void *>(0x80173E28u),
        reinterpret_cast<const void *>(0x80173E30u));

    const float width_threshold = *reinterpret_cast<const float *>(0x800F24C4u);
    const auto reset_child = reinterpret_cast<void (*)(void *, uint32_t)>(0x80012AD0u);
    const auto select_child = reinterpret_cast<void (*)(void *, uint32_t)>(0x80012AC0u);
    const auto set_scale = reinterpret_cast<void (*)(void *, float, float)>(0x800127E8u);
    const auto set_resource = reinterpret_cast<void (*)(void *, uint32_t)>(0x8001083Cu);
    const auto set_position = reinterpret_cast<void (*)(void *, float, float)>(0x8001034Cu);
    const auto set_cell_size = reinterpret_cast<void (*)(void *, float, float)>(0x80011284u);

    for (uint32_t team = 0; team < 2; ++team) {
        const uint32_t group_offset = team * 0x11E0u;
        const uint32_t cells_offset = team * 0x140u;
        const uint32_t small_offset = team * 0xB88u;
        const uint32_t slot_base = team * 0x17u;
        const uint32_t flag_offset = team * 8u;
        const uint32_t team_record = team * 0x2BCu;
        uint8_t *const children = self + 0x20u + group_offset;
        uint8_t *const small_children = self + 0x2968u + small_offset;

        for (uint32_t player = 0; player < 2; ++player) {
            const uint32_t slot = slot_base + player;
            const uint32_t child_offset = player * 0x8F0u;
            const uint32_t small_child_offset = player * 0x5C4u;
            const uint32_t cell_offset = player * 0xA0u;
            uint8_t *const child = children + child_offset;

            reset_child(child, 0u);
            select_child(child, participants[0x56Bu + slot]);
            const float x = *reinterpret_cast<float *>(x_control + child_offset);
            const float y = *reinterpret_cast<float *>(y_control + child_offset);
            *reinterpret_cast<float *>(self + 0x5Cu + child_offset) = x;
            *reinterpret_cast<float *>(self + 0x60u + child_offset) = y;
            set_scale(child, x, y);

            *reinterpret_cast<uint32_t *>(team_flags + flag_offset + player * 4u) = 1u;
            *reinterpret_cast<uint32_t *>(height_control + child_offset) = 1u;
            *reinterpret_cast<uint32_t *>(team_cells + cells_offset + cell_offset) = 1u;
            *reinterpret_cast<uint32_t *>(small_flags + small_offset + small_child_offset) = 1u;
            *reinterpret_cast<uint32_t *>(small_x_a + small_offset + small_child_offset) =
                *reinterpret_cast<uint32_t *>(self + 0x5Cu + child_offset);
            *reinterpret_cast<uint32_t *>(cell_x_a + cells_offset + cell_offset) =
                *reinterpret_cast<uint32_t *>(self + 0x5Cu + child_offset);
            *reinterpret_cast<uint32_t *>(small_y_a + small_offset + small_child_offset) =
                *reinterpret_cast<uint32_t *>(self + 0x60u + child_offset);
            *reinterpret_cast<uint32_t *>(cell_y_a + cells_offset + cell_offset) =
                *reinterpret_cast<uint32_t *>(self + 0x60u + child_offset);

            float width = *reinterpret_cast<float *>(width_control + child_offset);
            if (width < width_threshold) width = -width;
            const float height = *reinterpret_cast<float *>(height_control + child_offset);
            set_position(self + 0x4078u + cells_offset + cell_offset + 0x74u, width, height);
            set_cell_size(small_children + small_child_offset, width, height);
            participants[0x564u + slot] = 1;
        }

        uint8_t *record = *reinterpret_cast<uint8_t **>(self + 0x2460u + team_record);
        const int16_t record_offset = *reinterpret_cast<int16_t *>(record + 0x20u);
        const uint32_t record_callback = *reinterpret_cast<uint32_t *>(record + 0x24u);
        reinterpret_cast<void (*)(void *)>(record_callback)(
            self + 0x23F0u + team_record + record_offset);
        *reinterpret_cast<uint32_t *>(top_state + team_record) = 1u;
        *reinterpret_cast<float *>(top_left + team_record) =
            *reinterpret_cast<float *>(x_control + slot_base) -
            *reinterpret_cast<const float *>(0x800F24C8u);
        *reinterpret_cast<float *>(top_right + team_record) =
            *reinterpret_cast<float *>(y_control + slot_base) +
            *reinterpret_cast<const float *>(0x800F24CCu);
    }

    *reinterpret_cast<uint32_t *>(self + 0x18u) = 1u;
    set_resource(self + 0x4524u, 0x71u);
    set_resource(self + 0x45B0u, 0x72u);
    *reinterpret_cast<float *>(self + 0x4560u) =
        *reinterpret_cast<float *>(x_control);
    *reinterpret_cast<float *>(self + 0x4564u) =
        *reinterpret_cast<float *>(y_control) -
        *reinterpret_cast<const float *>(0x800F24D0u);
    *reinterpret_cast<float *>(self + 0x45ECu) =
        *reinterpret_cast<float *>(self + 0x123Cu);
    *reinterpret_cast<float *>(self + 0x45F0u) =
        *reinterpret_cast<float *>(self + 0x1240u) -
        *reinterpret_cast<const float *>(0x800F24D0u);
    *reinterpret_cast<uint32_t *>(self + 0x45F4u) = 1u;
    *reinterpret_cast<uint32_t *>(self + 0x4568u) = 1u;
    *reinterpret_cast<uint32_t *>(self + 0x4680u) = 0u;

    const int16_t notify_offset = *reinterpret_cast<int16_t *>(vtable + 0x50u);
    const uint32_t notify_address = *reinterpret_cast<uint32_t *>(vtable + 0x54u);
    auto notify = reinterpret_cast<void (*)(void *, void *, uint32_t)>(notify_address);
    notify(self + notify_offset, group_one, 0u);
    notify(self + notify_offset, group_two, 0u);
    notify(self + notify_offset, group_three, 1u);
    notify(self + notify_offset, group_four, 1u);
    *reinterpret_cast<uint32_t *>(self + 0x46D0u) = 0u;
    *reinterpret_cast<uint32_t *>(self + 0x46CCu) = 0u;
}

// UNVERIFIED FIRST DRAFT from 0x80025248 (752 bytes).
// Companion control-tree updater: one selector per team, two child records
// per team, then resource refreshes and virtual callbacks.
void func_80025248(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    uint8_t *vtable = *reinterpret_cast<uint8_t **>(self + 0x1Cu);
    const auto fade = reinterpret_cast<void (*)(void *, float)>(0x80010E74u);
    const auto enable = reinterpret_cast<void (*)(void *, uint32_t)>(0x8001084Cu);
    const auto update_child = reinterpret_cast<void (*)(void *)>(0x80012434u);
    const auto set_resource = reinterpret_cast<void (*)(void *, void *, const void *)>(0x80010700u);
    const auto set_position = reinterpret_cast<void (*)(void *, float, float)>(0x8001034Cu);
    const auto set_range = reinterpret_cast<void (*)(void *, uint32_t, uint32_t)>(0x80011420u);
    const float selector_fade = *reinterpret_cast<const float *>(0x800F24E4u);

    for (uint32_t team = 0; team < 2; ++team) {
        const uint32_t selector_stride = team * 0x8Cu;
        const uint32_t child_group = team * 0x11E0u;
        const uint32_t small_group = team * 0xB88u;
        const uint32_t callback_group = team * 0x2BCu;
        uint8_t *selector = self + 0x4524u + selector_stride;
        fade(selector, selector_fade);
        enable(selector, 1u);
        *reinterpret_cast<uint32_t *>(self + 0x4578u + selector_stride) = 1u;

        for (uint32_t player = 0; player < 2; ++player) {
            const uint32_t child_stride = player * 0x8F0u;
            uint8_t *child = self + 0x20u + child_group + child_stride;
            update_child(child);
            *reinterpret_cast<uint32_t *>(self + 0x68u + child_group + child_stride) = 1u;

            const int16_t callback_offset = *reinterpret_cast<int16_t *>(vtable + 0x38u);
            const uint32_t callback_address = *reinterpret_cast<uint32_t *>(vtable + 0x3Cu);
            auto callback = reinterpret_cast<void (*)(void *, void *)>(callback_address);
            callback(self + callback_offset, child);
            callback(self + callback_offset,
                     self + 0x2968u + small_group + player * 0x5C4u);

            uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
            uint8_t *resource_table = *reinterpret_cast<uint8_t **>(game + 0x518u);
            uint8_t *cell = self + 0x4078u + team * 0x140u + player * 0xA0u;
            set_resource(cell, resource_table + 0x468u,
                         reinterpret_cast<const void *>(0x800F24D4u));
            callback(self + callback_offset, cell);
        }

        self[0x26A4u + callback_group] = static_cast<uint8_t>(team);
        const int16_t group_offset = *reinterpret_cast<int16_t *>(vtable + 0x38u);
        const uint32_t group_callback = *reinterpret_cast<uint32_t *>(vtable + 0x3Cu);
        reinterpret_cast<void (*)(void *, void *)>(group_callback)(
            self + group_offset, self + 0x23F0u + callback_group);
    }

    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *resource_table = *reinterpret_cast<uint8_t **>(game + 0x518u);
    set_resource(self + 0x42F8u, resource_table + 0x468u,
                 reinterpret_cast<const void *>(0x800F24DCu));
    const float base = *reinterpret_cast<const float *>(0x800F24E8u);
    const float y = *reinterpret_cast<const float *>(0x800F24ECu);
    const float scale = *reinterpret_cast<const float *>(0x800F24F0u);
    *reinterpret_cast<float *>(self + 0x4334u) = base;
    *reinterpret_cast<float *>(self + 0x4338u) = y;
    set_position(self + 0x436Cu, scale, scale);
    set_range(self + 0x4398u, 0x4Au, 0x4Bu);

    const float fade_value = *reinterpret_cast<const float *>(0x800F24F4u);
    const float resource_value = *reinterpret_cast<const float *>(0x800F24F8u);
    *reinterpret_cast<float *>(self + 0x4678u) = base;
    *reinterpret_cast<uint32_t *>(self + 0x43E0u) = 0u;
    *reinterpret_cast<float *>(self + 0x467Cu) = fade_value;
    fade(self + 0x463Cu, resource_value);
    *reinterpret_cast<uint32_t *>(self + 0x4680u) = 0u;
    enable(self + 0x463Cu, 1u);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001083Cu)(self + 0x463Cu, 0x107u);

    const int16_t notify_offset = *reinterpret_cast<int16_t *>(vtable + 0x38u);
    const uint32_t notify_address = *reinterpret_cast<uint32_t *>(vtable + 0x3Cu);
    auto notify = reinterpret_cast<void (*)(void *, void *)>(notify_address);
    notify(self + notify_offset, self + 0x42F8u);
    notify(self + notify_offset, self + 0x4398u);
    notify(self + notify_offset, self + 0x4524u);
    notify(self + notify_offset, self + 0x45B0u);
    notify(self + notify_offset, self + 0x463Cu);
    const int16_t final_offset = *reinterpret_cast<int16_t *>(vtable + 0x30u);
    const uint32_t final_callback = *reinterpret_cast<uint32_t *>(vtable + 0x34u);
    reinterpret_cast<void (*)(void *)>(final_callback)(self + final_offset);
}

// 0x80025538 (4,480 bytes): large frontend participant/menu state handler.
// It queries many menu actions, updates nested child controls, and issues
// several state/sound operations. Exact flow and menu identity remain unknown.
void func_80025538() { /* FIRST DRAFT; TODO: recover state machine. */ }

// 0x800266F8 (540 bytes): coordinates a frontend transition with round-tick
// reset, object alpha, and render-geometry helpers; likely enters/exits a
// presentation state, though the exact transition is not known.
// FIRST DRAFT from 0x800266F8 (540 bytes): builds a frontend presentation
// object from one of two participant-manager tables and applies its geometry.
void func_800266F8(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *participants = *reinterpret_cast<uint8_t **>(game + 0x518u);

    if (*reinterpret_cast<uint32_t *>(0x801A5BFCu) != 0) {
        *reinterpret_cast<uint8_t **>(self + 0xACu) = participants + 0x4C8u;
        *reinterpret_cast<uint8_t **>(self + 0xB0u) = participants + 0x50Cu;
    } else {
        *reinterpret_cast<uint8_t **>(self + 0xACu) = participants + 0x498u;
        *reinterpret_cast<uint8_t **>(self + 0xB0u) = participants + 0x4F8u;
    }

    reinterpret_cast<void (*)()>(0x80029ED8u)();
    uint8_t *child = self + 0x20u;
    *reinterpret_cast<float *>(self + 0x5Cu) =
        *reinterpret_cast<float *>(0x800F252Cu);
    *reinterpret_cast<float *>(self + 0x60u) =
        *reinterpret_cast<float *>(0x800F2530u);
    reinterpret_cast<void (*)(void *, float)>(0x80010E74u)(
        child, *reinterpret_cast<float *>(0x800F2534u));
    *reinterpret_cast<uint32_t *>(self + 0x64u) = 0;
    *reinterpret_cast<uint32_t *>(self + 0x74u) = 1;
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001084Cu)(child, 1u);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001083Cu)(child, 0x108u);

    uint8_t *callbacks = *reinterpret_cast<uint8_t **>(self + 0x1Cu);
    const int16_t callback_offset = *reinterpret_cast<int16_t *>(callbacks + 0x38u);
    const uint32_t callback_address = *reinterpret_cast<uint32_t *>(callbacks + 0x3Cu);
    reinterpret_cast<void (*)(void *, void *)>(callback_address)(
        self + callback_offset, child);

    uint8_t *resource = *reinterpret_cast<uint8_t **>(self + 0xACu);
    *reinterpret_cast<uint32_t *>(self + 0xF8u) =
        reinterpret_cast<uint32_t (*)(void *, const void *)>(0x800B6CC8u)(
            resource, reinterpret_cast<const void *>(0x800F2514u));
    *reinterpret_cast<uint32_t *>(self + 0xFCu) =
        reinterpret_cast<uint32_t (*)(void *, const void *)>(0x800B6CC8u)(
            resource, reinterpret_cast<const void *>(0x800F251Cu));
    *reinterpret_cast<uint32_t *>(self + 0x100u) =
        reinterpret_cast<uint32_t (*)(void *, const void *)>(0x800B6CC8u)(
            resource, reinterpret_cast<const void *>(0x800F2524u));

    uint8_t *first_table = *reinterpret_cast<uint8_t **>(self + 0xB0u);
    const uint32_t first_count = *reinterpret_cast<uint32_t *>(first_table);
    uint8_t *entry = *reinterpret_cast<uint8_t **>(first_table + 8u);
    for (uint8_t i = 0; i < first_count; ++i, entry += 0x20u) {
        *reinterpret_cast<uint32_t *>(self + 0xD4u + i * 4u) =
            *reinterpret_cast<uint32_t *>(entry + 4u);
        reinterpret_cast<void (*)(void *, void *)>(0x800AE684u)(resource, entry);
    }

    *reinterpret_cast<uint32_t *>(self + 0x108u) = 0;
    const uint32_t second_count = *reinterpret_cast<uint32_t *>(first_table + 4u);
    entry = *reinterpret_cast<uint8_t **>(first_table + 0x10u);
    for (uint8_t i = 0; i < second_count; ++i, entry += 0x20u) {
        *reinterpret_cast<uint32_t *>(self + 0xB4u + i * 4u) =
            *reinterpret_cast<uint32_t *>(entry + 4u);
        reinterpret_cast<void (*)(void *, void *)>(0x800AE6F4u)(resource, entry);
    }

    *reinterpret_cast<uint8_t *>(self + 0x104u) = 0;
    *reinterpret_cast<uint32_t *>(self + 0x10Cu) = 0;
    *reinterpret_cast<uint32_t *>(self + 0xF4u) = 0;
    const uint32_t *resource_words = *reinterpret_cast<uint32_t **>(resource + 8u);
    const uint32_t first_geometry = *reinterpret_cast<uint32_t *>(self + 0xF8u);
    const uint32_t second_geometry = *reinterpret_cast<uint32_t *>(self + 0xFCu);
    reinterpret_cast<void (*)(void *, const void *, uint32_t)>(0x800B1F58u)(
        resource, resource_words + first_geometry * 0x9Cu / 4u, 0x7Fu);
    reinterpret_cast<void (*)(void *, const void *, uint32_t)>(0x800B1F58u)(
        resource, resource_words + second_geometry * 0x9Cu / 4u, 0x7Fu);
}

// 0x80026914 (704 bytes): timed frontend state/update routine. It samples
// elapsed game time, updates object/UI state and may reset the round timer.
void func_80026914() { /* FIRST DRAFT; TODO: identify timer/state behavior. */ }

// 0x80026BD4 (648 bytes): time-scaled render/update routine that adjusts
// object alpha and submits geometry through the renderer.
void func_80026BD4() { /* FIRST DRAFT; TODO: recover alpha/render conditions. */ }

// FIRST DRAFT: participant action-mask aggregation at 0x80026E5C (184 bytes).
// `func_80009190` receives the accumulated mask as its second argument; the
// source table's higher-level type and semantics are still unknown.
void func_80026E5C() {
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *participant_manager =
        *reinterpret_cast<uint8_t **>(game + 0x518u);
    uint8_t enabled_mask = 0;
    const uint8_t participant_count = participant_manager[0x5BC];

    for (uint32_t participant = 0; participant < participant_count; ++participant) {
        uint8_t *entry = participant_manager + 0x560u + participant * 0x17u;
        const uint8_t item_count = entry[3];
        for (uint32_t item = 0; item < item_count; ++item) {
            if (entry[item] == 0) {
                const uint32_t shift = entry[0x0E + item] & 31u;
                enabled_mask = static_cast<uint8_t>(
                    enabled_mask | static_cast<uint8_t>(1u << shift));
            }
        }
    }

    reinterpret_cast<void (*)(void *, uint32_t)>(0x80009190u)(
        game + 0x500u, enabled_mask);
}

// FIRST DRAFT: initializes three resource-backed frontend children at
// 0x80026F14 (488 bytes). Their menu-specific names remain unknown; raw object
// offsets and callback slots are retained from the assembly.
void func_80026F14(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    auto create_resource = reinterpret_cast<void (*)(void *, uint32_t)>(0x8001083Cu);
    auto set_scale = reinterpret_cast<void (*)(void *, float)>(0x80010E74u);
    auto enable_child = reinterpret_cast<void (*)(void *, uint32_t)>(0x8001084Cu);
    auto attach_layout = reinterpret_cast<void (*)(void *, void *)>(0x80010660u);
    auto set_resource = reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u);
    auto callback_table = *reinterpret_cast<uint8_t **>(self + 0x1C);
    void *layout_data = reinterpret_cast<void *>(0x80173E38u);

    uint8_t *primary = self + 0x140;
    create_resource(primary, 0xD9u);
    *reinterpret_cast<float *>(self + 0x17C) =
        *reinterpret_cast<float *>(0x800F256Cu);
    *reinterpret_cast<float *>(self + 0x180) =
        *reinterpret_cast<float *>(0x800F2570u);
    set_scale(primary, *reinterpret_cast<float *>(0x800F2574u));
    enable_child(primary, 1u);
    attach_layout(primary, layout_data);
    *reinterpret_cast<uint32_t *>(self + 0x194) = 0;
    *reinterpret_cast<uint32_t *>(self + 0x184) = 1;
    {
        const int16_t offset = *reinterpret_cast<int16_t *>(callback_table + 0x38);
        const uint32_t target = *reinterpret_cast<uint32_t *>(callback_table + 0x3C);
        reinterpret_cast<void (*)(void *, void *)>(target)(self + offset, primary);
    }

    uint8_t *secondary = self + 0x20;
    reinterpret_cast<void (*)(void *, uint32_t, uint32_t)>(0x80011420u)(
        self + 0x1CC, 0x4Au, 0x4Bu);
    {
        const int16_t offset = *reinterpret_cast<int16_t *>(callback_table + 0x38);
        const uint32_t target = *reinterpret_cast<uint32_t *>(callback_table + 0x3C);
        reinterpret_cast<void (*)(void *, void *)>(target)(self + offset, self + 0x1CC);
    }

    create_resource(secondary, 0xDAu);
    *reinterpret_cast<float *>(self + 0x5C) =
        *reinterpret_cast<float *>(0x800F256Cu);
    *reinterpret_cast<float *>(self + 0x60) =
        *reinterpret_cast<float *>(0x800F2578u);
    set_scale(secondary, *reinterpret_cast<float *>(0x800F257Cu));
    enable_child(secondary, 1u);
    attach_layout(secondary, layout_data);
    *reinterpret_cast<uint32_t *>(self + 0x74) = 0;
    *reinterpret_cast<uint32_t *>(self + 0x64) = 1;
    self[0xAC] = 3;
    set_resource(secondary, 0x62u);
    {
        const int16_t offset = *reinterpret_cast<int16_t *>(callback_table + 0x38);
        const uint32_t target = *reinterpret_cast<uint32_t *>(callback_table + 0x3C);
        reinterpret_cast<void (*)(void *, void *)>(target)(self + offset, secondary);
    }

    uint8_t *tertiary = self + 0xB0;
    create_resource(tertiary, 0xDBu);
    *reinterpret_cast<float *>(self + 0xEC) =
        *reinterpret_cast<float *>(0x800F256Cu);
    *reinterpret_cast<float *>(self + 0xF0) =
        *reinterpret_cast<float *>(0x800F2580u);
    set_scale(tertiary, *reinterpret_cast<float *>(0x800F257Cu));
    enable_child(tertiary, 1u);
    attach_layout(tertiary, layout_data);
    *reinterpret_cast<uint32_t *>(self + 0x104) = 0;
    *reinterpret_cast<uint32_t *>(self + 0xF4) = 1;
    {
        const int16_t offset = *reinterpret_cast<int16_t *>(callback_table + 0x38);
        const uint32_t target = *reinterpret_cast<uint32_t *>(callback_table + 0x3C);
        reinterpret_cast<void (*)(void *, void *)>(target)(self + offset, tertiary);
    }

    const int16_t final_offset = *reinterpret_cast<int16_t *>(callback_table + 0x50);
    const uint32_t final_target = *reinterpret_cast<uint32_t *>(callback_table + 0x54);
    reinterpret_cast<void (*)(void *, void *, uint32_t)>(final_target)(
        self + final_offset, secondary, 0u);
}

// FIRST DRAFT: participant-indexed frontend action handler at 0x800270FC
// (580 bytes). The control/action IDs and child callback table follow the
// assembly; their high-level menu semantics are not fully named yet.
int32_t func_800270FC(void *frontend_pointer) {
    uint8_t *self = static_cast<uint8_t *>(frontend_pointer);
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    void *control = *reinterpret_cast<void **>(game + 0x4FCu);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x8001598Cu)(
        *reinterpret_cast<void **>(game + 0x518u), 1u);
    reinterpret_cast<void (*)(void *)>(0x80014408u)(self);

    int32_t delta = 0;
    uint32_t changed = 0;
    const auto query = reinterpret_cast<int32_t (*)(void *, uint32_t, uint32_t)>(
        0x8000650Cu);
    const auto dispatch_child = [self](uint32_t participant,
                                       uint32_t callback_offset) {
        uint8_t *callback_table = *reinterpret_cast<uint8_t **>(self + 0x1C);
        const int16_t object_offset =
            *reinterpret_cast<int16_t *>(callback_table + callback_offset);
        const uint32_t callback_address =
            *reinterpret_cast<uint32_t *>(callback_table + callback_offset + 4u);
        reinterpret_cast<void (*)(void *, uint32_t)>(callback_address)(
            self + object_offset, participant);
    };
    for (uint32_t participant = 0; participant < 4; ++participant) {
        const int32_t action6 = query(control, 6u, participant);
        const int32_t action5 = query(control, 5u, participant);
        if (action6 != 0)
            dispatch_child(participant, 0x40u);
        if (action5 != 0)
            dispatch_child(participant, 0x48u);

        if (query(control, 2u, participant) != 0) {
            void *audio = *reinterpret_cast<void **>(game + 0x2D894u);
            reinterpret_cast<void (*)(void *, int32_t)>(0x8007AAACu)(audio, 1);
            reinterpret_cast<void (*)(void *, uint32_t)>(0x8000668Cu)(control, 0u);
            reinterpret_cast<void (*)(void *, uint32_t)>(0x80009190u)(
                game + 0x500u, 0u);
            return 11;
        }

        const int32_t action1_for_special = query(control, 1u, participant);
        if (action1_for_special != 0 &&
            *reinterpret_cast<void **>(self) == self + 0xB0) {
            void *audio = *reinterpret_cast<void **>(game + 0x2D894u);
            reinterpret_cast<void (*)(void *, int32_t)>(0x8007AAACu)(audio, 0x13);
            game[0x2CA] = self[0xAC];
            return 16;
        }

        if (query(control, 1u, participant) != 0 ||
            query(control, 4u, participant) != 0) {
            delta = 1;
            changed = 1;
        }
        if (query(control, 3u, participant) != 0) {
            delta = -1;
            changed = 1;
        }
    }

    if (changed != 0) {
        void *audio = *reinterpret_cast<void **>(game + 0x2D894u);
        reinterpret_cast<void (*)(void *, int32_t)>(0x8007AAACu)(audio, 0x13);
        if (*reinterpret_cast<void **>(self) == self + 0x20) {
            const int32_t next = static_cast<int8_t>(self[0xAC]) + delta;
            self[0xAC] = static_cast<uint8_t>(next);
            if (static_cast<int8_t>(self[0xAC]) > 1)
                self[0xAC] = 5;
            if (static_cast<int8_t>(self[0xAC]) > 5)
                self[0xAC] = 2;
            reinterpret_cast<void (*)(void *, uint32_t)>(0x80010844u)(
                self + 0x20, static_cast<uint32_t>(self[0xAC] + 0x5Fu));
        }
    }
    return 12;
}

// FIRST DRAFT: 0x80027340 (32 bytes). The sole incoming argument is forwarded
// unchanged in r3 to func_800143B4; its semantic type is not yet identified.
void func_80027340(void *argument) {
    reinterpret_cast<void (*)(void *)>(0x800143B4u)(argument);
}

// FIRST DRAFT: participant/language frontend update at 0x80027360 (288 bytes).
// The entry-table meanings are not named; loops and byte offsets follow the
// original instructions directly.
void func_80027360(void *frontend_object) {
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *participant_manager =
        *reinterpret_cast<uint8_t **>(game + 0x518u);
    uint8_t enabled_mask = 0;
    const uint8_t participant_count = participant_manager[0x5BC];

    for (uint32_t participant = 0; participant < participant_count; ++participant) {
        uint8_t *entry = participant_manager + 0x560u + participant * 0x17u;
        const uint8_t item_count = entry[3];
        for (uint32_t item = 0; item < item_count; ++item) {
            if (entry[item] == 0) {
                const uint32_t shift = entry[0x0E + item] & 31u;
                enabled_mask = static_cast<uint8_t>(
                    enabled_mask | static_cast<uint8_t>(1u << shift));
            }
        }
    }

    reinterpret_cast<void (*)(void *, uint32_t)>(0x80009190u)(
        game + 0x500u, enabled_mask);

    *reinterpret_cast<float *>(0x80173E7Cu) =
        *reinterpret_cast<float *>(0x800F2594u);
    *reinterpret_cast<float *>(0x80173E78u) =
        *reinterpret_cast<float *>(0x800F2598u);
    const int32_t language =
        reinterpret_cast<int32_t (*)()>(0x8001006Cu)();
    if (language == 3) {
        const float layout_value = *reinterpret_cast<float *>(0x800F259Cu);
        const float layout_scale = *reinterpret_cast<float *>(0x800F25A0u);
        *reinterpret_cast<float *>(0x80173E7Cu) = layout_value;
        *reinterpret_cast<float *>(static_cast<uint8_t *>(frontend_object) + 0xF0) =
            layout_value;
        *reinterpret_cast<float *>(0x80173E78u) = layout_scale;
        reinterpret_cast<void (*)(void *, float)>(0x80010E74u)(
            static_cast<uint8_t *>(frontend_object) + 0xB4, layout_scale);
    }
}

// 0x80027480 (2,148 bytes): initializes a large resource-backed composite
// control tree, with repeated child setup, layout constants, and resource IDs
// around 0xD7..0xD9.
void func_80027480() { /* FIRST DRAFT; TODO: map composite child structure. */ }

// 0x80027CE4 (312 bytes): frontend process/update routine. It branches on the
// object's +0x20 state, calls func_80027E1C on one path, otherwise checks
// frontend actions and dispatches child/state helpers.
void func_80027CE4() { /* FIRST DRAFT; TODO: recover state and dispatch table. */ }

// FIRST DRAFT from 0x80031FBC (5,548 bytes). Iterates fixed-stride arena
// records and dispatches on each record's state byte at +0x1BA4. The state
// machine advances several timers/counters, changes states when thresholds
// are reached, and creates Csfx effects for selected states. It also checks
// whether associated environment objects are bombs, deactivates objects in
// one path, and reads match/player state from globals. This appears to update
// arena-specific animated or interactive objects; exact object class, state
// names, and timer units are not recovered. Structural sketch only; not
// translated or verified.
void func_80031FBC() {
    // TODO: map arena record layout and state transitions.
}

// FIRST DRAFT from RenderObjects__12CEnvironment (0x80033568, 2,880 bytes).
// Iterates up to 50 fixed-stride environment records (0x1BB0-byte stride),
// branches on each record's state byte at +0x1BA4, and conditionally selects
// geometry resources. It copies geometry/transform data into per-record
// storage, configures rotations and the current lighting environment, sets
// object alpha, submits objects through PSR_ClipAndAddObjectToRenderList, and
// draws simple shadows on a state-specific path. It restores the prior
// lighting environment at exit. Exact state/resource meanings and the
// record-to-render-object mapping remain unresolved. Structural sketch only;
// not translated or verified.
void RenderObjects__12CEnvironment() {
    // TODO: map environment record states to geometry, alpha, and shadow rules.
}

// FIRST DRAFT from StartNewAnim__11CPlayerAnimUc (0x80035480, 3,936 bytes).
// Selects and starts a player animation by animation ID, with special-case
// remapping based on current character/animation state and flags. It performs
// transition cleanup (including dropping carried objects and stopping audio
// events), updates animation timers/flags, and dispatches animation-specific
// effects: damage, shock, facial expression, attack type, footfalls, hit
// anticipation, gameplay events, and character/level sounds. Some animation
// IDs also gate these side effects on global match state and carried-object
// ownership. The complete animation-ID mapping and flag semantics remain
// unresolved. Structural sketch only; not translated or verified.
void StartNewAnim__11CPlayerAnimUc() {
    // TODO: recover animation IDs, transition rules, and side-effect tables.
}

// FIRST DRAFT from DoesAttackConnect__11CPlayerAnim (0x80036B48, 3,068 bytes).
// Resolves whether the current player attack affects another player or an
// environment object. It exits early for missing attack data, derives attack
// origin/direction from player/weapon state, checks invulnerability and
// attack type, and uses vector magnitudes/normalization for geometric tests.
// Successful branches can modify damage by character strength, damage/rotate
// the target, consume or drop a held weapon, score berserk points, play level
// sounds, or push/destroy environment objects. Exact hit geometry and all
// attack-type thresholds remain unresolved. Structural sketch only; not
// translated or verified.
bool DoesAttackConnect__11CPlayerAnim() {
    // TODO: recover attack volumes, target filtering, and per-attack effects.
    return false;
}

// FIRST DRAFT from Process__11CPlayerAnimfUlP5Vec3FP10PSR_MATRIX
// (0x80039848, 7,260 bytes). Per-frame player-animation/gameplay update. It
// snapshots animation-frame data, advances timers using the configured frame
// rate, and emits commentary/character sounds and text on selected animation
// events. It handles carried-object throws/drops, attack/beserker scoring,
// footfalls, flamer position/state updates, intro completion, damage and
// berserk termination. The main update then processes external interactions,
// controller input and animation selection, freeze/grab/pickup states,
// attack resolution, gravity and player collision, facial animation, facing
// rotation, camera cuts, and effects/level sounds. Exact animation event
// offsets and state gates remain unresolved. Structural sketch only; not
// translated or verified.
void Process__11CPlayerAnimfUlP5Vec3FP10PSR_MATRIX() {
    // TODO: map animation frame events and the ordered per-frame state phases.
}

// FIRST DRAFT from func_8004AFAC (0x8004AFAC, 10,312 bytes). This is a
// routine-level behavioral outline assembled from the DOL and prior
// path-level recovery in research/player_combat_paths.cpp. The routine
// maintains an AI combat target and its position, validates environment and
// player candidates, performs range/visibility/state gates, and refreshes
// target-selection and retry timers. Its later paths use random rolls to
// schedule target retries and state transitions, with several timers scaled
// by u8FramesPerSecond. The region 0x8004C898-0x8004CC08 specifically handles
// a retry countdown, gates it on the current target sentinel and state flags,
// rolls retry delays, and updates a secondary cooldown (including special
// handling for state 7). Exact field names, meanings of the packed route
// flags, helper contracts, and complete control-flow reconstruction remain
// unresolved. This is a structural placeholder, not a C translation; do not
// treat it as verified or buildable game logic.
// Additional static observations from 0x8004CC10-0x8004D13C: the routine
// gates several independent random decisions on target/player state, weapon
// classification, and cooldown fields; records outcomes in r28/r29 bitfields;
// validates and may clear the object pointer at +0x2DC; updates a signed
// countdown at +0x48; and, for environment type 0x2F, rolls a timer and
// adjusts a normalized XZ direction vector. These are control-flow facts;
// semantic labels for the fields and the event represented by type 0x2F are
// still unknown.
void func_8004AFAC() {
    // TODO: reconstruct the full target-selection state machine and helpers.
}

// First-draft C translation of the bookkeeping tail inside func_8004AFAC
// (DOL 0x8004D730-0x8004D7D0). `matchPlayers` points at the table passed
// through game-global +0x4B8; each entry is 0x7C bytes and its slot count is
// byte +0x78. This helper captures the observed stores/decrements but is not
// yet wired into the enclosing candidate and has not been verified.
void Func8004AFACCountdownTail_Draft(void *instance, uint32_t *routeResult,
                                    uint32_t routeLow, uint32_t routeHigh,
                                    void *matchPlayers, uint8_t playerCount) {
    uint8_t *self = static_cast<uint8_t *>(instance);
    uint8_t *players = static_cast<uint8_t *>(matchPlayers);
    routeResult[0] = routeLow;
    routeResult[1] = routeHigh;

    for (uint32_t playerIndex = 0; playerIndex < playerCount; ++playerIndex) {
        uint8_t *playerRecord = players + playerIndex * 0x7Cu;
        const uint8_t slotCount = playerRecord[0x78];
        for (uint32_t slot = 0; slot < slotCount; ++slot) {
            uint8_t &timer = self[0xB0 + playerIndex * 8u + slot];
            if (timer != 0)
                --timer;
        }
    }

    int16_t &pendingTimer = *reinterpret_cast<int16_t *>(self + 0x18);
    if (pendingTimer > 0)
        --pendingTimer;
}

struct Func8004AFACObjectRouteDraft {
    uint32_t destination;
    uint32_t routeLow;
    uint32_t routeHigh;
    uint8_t resetTimer;
    uint8_t dispatchDelayReset;
};

// First-draft translation of the object-state route gate in
// func_8004AFAC (DOL 0x8004BFE4-0x8004C0A8). `objectState` is the byte at
// environmentObject+0x7B, `hasCurrentTarget` is instance+0x300 != 0, and
// `hasStateLatch` is instance+0xAC != 0. Destinations are original DOL branch
// addresses. This describes only this route gate; it does not implement the
// subsequent D7F4 call or enclosing branch inputs, and is not verified.
Func8004AFACObjectRouteDraft Func8004AFACObjectRouteGate_Draft(
    uint8_t hasCurrentTarget, uint8_t hasStateLatch, uint8_t ownerState,
    uint8_t objectState, uint32_t routeLow, uint32_t routeHigh) {
    Func8004AFACObjectRouteDraft out = {
        0x8004C418u, routeLow, routeHigh, 0, 0};

    if (hasCurrentTarget) {
        if (ownerState == 2)
            return out;
        out.destination = 0x8004C090u;
        out.routeHigh |= 0x00100000u;
        out.resetTimer = 1;
        out.dispatchDelayReset = 1;
        return out;
    }

    if (!hasStateLatch) {
        out.destination = 0x8004C0A8u;
        return out;
    }

    // The observed accepted range is 2..4; every other byte value follows
    // the same route (the assembly also has a redundant signed-negative test).
    if (objectState < 2 || objectState > 4) {
        out.destination = 0x8004C090u;
        out.routeHigh |= 0x00100000u;
        out.resetTimer = 1;
        out.dispatchDelayReset = 1;
        return out;
    }

    out.destination = 0x8004C090u;
    out.routeHigh |= 0x00080000u;
    out.resetTimer = 1;
    out.dispatchDelayReset = 1;
    return out;
}

struct Func8004AFACSecondaryTimerDraftResult {
    uint32_t destination;
    uint32_t routeLow;
    uint32_t routeHigh;
    uint8_t stackFlag84;
    uint8_t dispatchDelayReset;
};

// First-draft C translation of the state/timer effects in
// func_8004AFAC (DOL 0x8004C2DC-0x8004C418). The three boolean inputs are
// deliberately named as branch outcomes, not guessed gameplay concepts:
// they represent the unresolved predicates computed from f10, instance+0x8C,
// stack+0x78 and the carried state. `randomRoll` is the result of
// DUN_RandomNumber(0, 100) when the owner flag is set. This helper records
// memory effects and branch destinations only; it is not wired into the
// enclosing candidate and is not verified.
Func8004AFACSecondaryTimerDraftResult
Func8004AFACSecondaryTimerStatePath_Draft(
    void *instance, uint32_t routeLow, uint32_t routeHigh,
    uint8_t decayTimer20, uint8_t earlyRoute4000, uint8_t setStackFlag84,
    uint8_t ownerHasRandomFlag, int32_t randomRoll, int8_t randomThreshold,
    uint16_t frameCounter, float framesPerSecond,
    float timer20ResetValue, float timer20Decrement,
    uint8_t *stackFlag84) {
    uint8_t *self = static_cast<uint8_t *>(instance);
    Func8004AFACSecondaryTimerDraftResult out = {
        0x8004C418u, routeLow, routeHigh, 0, 0};

    *reinterpret_cast<float *>(self + 0x0C) = timer20ResetValue;
    if (decayTimer20) {
        float &timer20 = *reinterpret_cast<float *>(self + 0x20);
        timer20 = timer20 - timer20Decrement / framesPerSecond;
    }
    if (earlyRoute4000) {
        out.routeHigh |= 0x00004000u;
        return out;
    }
    if (setStackFlag84) {
        *stackFlag84 = 1;
        out.stackFlag84 = 1;
    }

    if (ownerHasRandomFlag) {
        const int16_t initialTimer = randomRoll > randomThreshold
                                         ? static_cast<int16_t>(frameCounter)
                                         : 0;
        *reinterpret_cast<int16_t *>(self + 0x5C) = initialTimer;
    }

    int16_t &timer5C = *reinterpret_cast<int16_t *>(self + 0x5C);
    if (timer5C > 0) {
        --timer5C;
        return out;
    }

    using ResetDelay = void (*)(void *);
    reinterpret_cast<ResetDelay>(0x8004D7F4u)(instance);
    out.routeHigh |= 0x00000020u | 0x00000040u;
    out.routeLow |= 0x00000080u;
    out.dispatchDelayReset = 1;
    return out;
}

// First-draft C translation of the selection-result mode update in
// func_8004AFAC (DOL 0x8004C73C-0x8004C858). `selectedIndex` is the result
// returned by func_8004A7C0; `objectIsBomb` is the result of the subsequent
// environment-object query. randomA/randomB are the two raw rand() results
// consumed in the original order. This helper does not reproduce the
// preceding geometry counters or the random generator itself and is not
// verified.
void Func8004AFACSelectionModeTransition_Draft(
    void *instance, uint8_t selectedIndex, uint8_t objectIsBomb,
    uint32_t randomA, uint32_t randomB, uint16_t framesPerSecond) {
    uint8_t *self = static_cast<uint8_t *>(instance);
    if (selectedIndex == 0x63) {
        self[0x40] = 0;
        return;
    }
    if (self[0x40] != 0)
        return;

    if (objectIsBomb) {
        self[0x40] = 2;
        return;
    }

    const int32_t chanceRoll = static_cast<int32_t>(randomA % 100u);
    const int32_t variantRoll = static_cast<int32_t>(randomB % 100u);
    const int32_t primaryChance = static_cast<int8_t>(self[0x2F1]);
    const int32_t variantA = static_cast<int8_t>(self[0x2E5]);
    const int32_t variantB = static_cast<int8_t>(self[0x2E6]);

    if (chanceRoll < primaryChance) {
        self[0x40] = variantA > variantRoll ? 2 : 3;
    } else if (variantB > variantRoll) {
        self[0x40] = 1;
        *reinterpret_cast<float *>(self + 0x14) =
            static_cast<float>(framesPerSecond);
    } else {
        self[0x40] = 3;
    }
}

// First-draft translation of the follow-on sentinel/mode-2 dispatch
// (func_8004AFAC, DOL 0x8004C858-0x8004C898). The owner target byte is at
// owner+0x87AE. A qualifying path writes -1 to instance+0x18, ORs bit 0 into
// the second route word, and calls func_8004D7F4. It is deliberately separate
// from SelectionModeTransition_Draft until the enclosing local-state contract
// is recovered; not verified.
uint32_t Func8004AFACMode2SentinelDispatch_Draft(
    void *instance, uint8_t mode, uint8_t ownerTargetIndex,
    uint32_t *routeWord) {
    if (mode != 2 || ownerTargetIndex != 0x63)
        return 0;

    uint8_t *self = static_cast<uint8_t *>(instance);
    *reinterpret_cast<int16_t *>(self + 0x18) = -1;
    *routeWord |= 1u;
    using ResetDelay = void (*)(void *);
    reinterpret_cast<ResetDelay>(0x8004D7F4u)(instance);
    return 1;
}

// UNVERIFIED FIRST DRAFT from 0x800BB1E8 (344 bytes).
// Walks two descriptor lists rooted at 0x801F7D64, invoking caller-provided
// callbacks and marking/retrying entries through the observed sentinel fields.
// The object types and callback contracts have not been confirmed.
void func_800BB1E8_Draft(void *second_list_callback,
                         void *first_list_callback) {
    uint8_t *const root = reinterpret_cast<uint8_t *>(0x801F7D64u);
    uint32_t first_index = 0;
    auto reset_entry = reinterpret_cast<void (*)(uint32_t)>(0x800BB0A0u);

    while (first_list_callback != nullptr &&
           first_index < *reinterpret_cast<uint32_t *>(root + 0x28u)) {
        uint8_t *const record_array = *reinterpret_cast<uint8_t **>(root + 0x10u);
        uint8_t *const record = record_array + first_index * 0xE8u;
        if (*reinterpret_cast<int32_t *>(record + 0xE0u) == -1) {
            reset_entry(first_index);
            --first_index; // Assembly decrements before the loop increment.
        } else {
            uint8_t *const argument_array = *reinterpret_cast<uint8_t **>(root + 8u);
            const uint32_t argument_stride = *reinterpret_cast<uint32_t *>(root + 0x0Cu);
            auto callback = reinterpret_cast<int (*)(void *, void *, void *)>(first_list_callback);
            const int keep_record = callback(
                record, argument_array + first_index * argument_stride, record + 0x9Cu);
            if (keep_record != 0)
                *reinterpret_cast<int32_t *>(record + 0xE0u) = -1;
        }
        ++first_index;
    }

    if (second_list_callback == nullptr)
        return;

    auto second_callback = reinterpret_cast<void (*)(void *, void *, void *,
                                                       uint32_t, uint32_t, uint32_t)>(second_list_callback);
    uint32_t second_index = 0;
    while (second_index < *reinterpret_cast<uint32_t *>(root + 0x20u)) {
        uint8_t *const descriptors = *reinterpret_cast<uint8_t **>(root + 0x1Cu);
        uint8_t *const descriptor = descriptors + second_index * 0x20u;
        const uint16_t selector = *reinterpret_cast<uint16_t *>(descriptor + 0x1Cu);
        const uint32_t before_count = *reinterpret_cast<uint32_t *>(root + 0x20u);
        uint8_t *const first_argument_base = *reinterpret_cast<uint8_t **>(root + 0x18u);
        uint8_t *const second_argument_base = *reinterpret_cast<uint8_t **>(root + 0x14u);
        uint8_t *const third_argument_base = *reinterpret_cast<uint8_t **>(root);
        const uint32_t third_stride = *reinterpret_cast<uint32_t *>(root + 4u);
        second_callback(first_argument_base + second_index * 0x1Cu,
                        second_argument_base + selector * 4u,
                        third_argument_base + selector * third_stride,
                        *reinterpret_cast<uint16_t *>(descriptor),
                        second_index, descriptor[0x1Eu]);
        if (*reinterpret_cast<uint32_t *>(root + 0x20u) != before_count)
            --second_index;
        ++second_index;
    }
}

// UNVERIFIED FIRST DRAFT from 0x800B8D34 (464 bytes).
// Compose the incoming 3x4 transform with the global scene transform, store
// the result in the global matrix buffer, then load that matrix into GX.
// The exact FMA rounding and GX service behavior have not been checked.
void func_800B8D34_Draft(const float *input_matrix) {
    float *const scene_matrix = reinterpret_cast<float *>(0x801F7A8Cu);
    float *const composed_matrix = reinterpret_cast<float *>(0x801F7A28u);

    for (uint32_t column = 0; column < 3; ++column) {
        for (uint32_t row = 0; row < 4; ++row) {
            const uint32_t output_index = column * 4u + row;
            const uint32_t input_index = row * 4u;
            const uint32_t scene_index = column;
            float value = input_matrix[input_index] * scene_matrix[scene_index];
            value += input_matrix[input_index + 1u] * scene_matrix[scene_index + 4u];
            value += input_matrix[input_index + 2u] * scene_matrix[scene_index + 8u];
            if (row == 3u)
                value += scene_matrix[scene_index + 12u];
            composed_matrix[output_index] = value;
        }
    }

    reinterpret_cast<void (*)(void *, uint32_t)>(0x800A8BA0u)(composed_matrix, 0u);
    reinterpret_cast<void (*)(uint32_t)>(0x800A8C40u)(0u);
}

// UNVERIFIED FIRST DRAFT from 0x800BBB18 (436 bytes).
// Parses a tagged animation-record stream into nested tables under context.
// The stream field names and callback return contract are still provisional.
void func_800BBB18_Draft(void *context, void *reader_callback,
                         uint32_t allocator_flags) {
    using Reader = uint32_t (*)(void *, uint32_t);
    auto read = reinterpret_cast<Reader>(reader_callback);
    uint8_t *const self = static_cast<uint8_t *>(context);
    uint32_t magic = 0;
    uint32_t group_count = 0;
    read(&magic, 4u);
    if (magic != 0x4D464743u)
        return;
    read(&group_count, 4u);

    for (uint32_t group_index = 0; group_index < group_count; ++group_index) {
        uint16_t table_index = 0;
        uint16_t record_index = 0;
        uint16_t record_count = 0;
        read(&table_index, 2u);
        read(&record_index, 2u);
        read(&record_count, 2u);

        uint8_t *const table_root = *reinterpret_cast<uint8_t **>(self + 0x14u);
        uint8_t *const table = table_root + table_index * 0x34u;
        uint8_t *const record_base = *reinterpret_cast<uint8_t **>(table + 0x20u);
        uint8_t *const record = record_base + record_index * 0x18u;
        *reinterpret_cast<uint16_t *>(record + 0x0Eu) = record_count;

        uint8_t *const records = static_cast<uint8_t *>(PSR_Malloc(
            static_cast<uint32_t>(record_count) * 0x0Cu, 0x10u, allocator_flags));
        *reinterpret_cast<uint8_t **>(record + 0x10u) = records;

        for (uint32_t item_index = 0; item_index < record_count; ++item_index) {
            uint16_t item_count = 0;
            const uint32_t read_result = read(&item_count, 2u);
            uint8_t *const item = records + item_index * 0x0Cu;
            *reinterpret_cast<uint16_t *>(item) = item_count;
            if (item_count == 0u) {
                *reinterpret_cast<uint32_t *>(item + 4u) = read_result;
                *reinterpret_cast<uint32_t *>(item + 8u) = read_result;
                continue;
            }
            uint8_t *const samples = static_cast<uint8_t *>(PSR_Malloc(
                static_cast<uint32_t>(item_count) * 6u, 0x10u, allocator_flags));
            *reinterpret_cast<uint8_t **>(item + 4u) = samples;
            uint8_t *const indices = static_cast<uint8_t *>(PSR_Malloc(
                static_cast<uint32_t>(item_count) * 2u, 0x10u, allocator_flags));
            *reinterpret_cast<uint8_t **>(item + 8u) = indices;
            read(samples, static_cast<uint32_t>(item_count) * 6u);
            read(indices, static_cast<uint32_t>(item_count) * 2u);
        }
    }
}

// UNVERIFIED FIRST DRAFT from 0x800BB9E4 (580 bytes).
// Applies weighted sparse morph targets to a signed-16 packed vertex buffer.
// GQR5's exact conversion/rounding and the resource structures are provisional.
void func_800BB9E4_Draft(void *output_buffer, void *morph_database,
                         void *actor_state) {
    uint8_t *const output = static_cast<uint8_t *>(output_buffer);
    uint8_t *const database = static_cast<uint8_t *>(morph_database);
    uint8_t *const actor = static_cast<uint8_t *>(actor_state);
    uint8_t *const targets = *reinterpret_cast<uint8_t **>(database + 0x10u);
    const uint32_t target_count = *reinterpret_cast<uint16_t *>(database + 0x0Eu);
    if (targets == nullptr || target_count == 0u)
        return;

    uint8_t *const base_target = *reinterpret_cast<uint8_t **>(
        targets + (target_count - 1u) * 0x0Cu + 4u);
    int16_t *const target_chain = reinterpret_cast<int16_t *>(actor + 0x2Eu);

    for (uint32_t chain_slot = 0; target_chain[chain_slot] != -1; ++chain_slot) {
        const int32_t target_index = target_chain[chain_slot];
        if (target_index < 0 || static_cast<uint32_t>(target_index) >= target_count)
            continue;

        uint8_t *const target_record = targets + static_cast<uint32_t>(target_index) * 0x0Cu;
        const uint32_t vertex_count = *reinterpret_cast<uint16_t *>(target_record);
        const float weight = *reinterpret_cast<float *>(actor + 0x44u + chain_slot * 4u);
        uint8_t *const samples = *reinterpret_cast<uint8_t **>(target_record + 4u);
        uint16_t *const indices = *reinterpret_cast<uint16_t **>(target_record + 8u);

        for (uint32_t vertex = 0; vertex < vertex_count; ++vertex) {
            const uint32_t point_index = indices[vertex];
            int16_t *const destination = reinterpret_cast<int16_t *>(output + point_index * 6u);
            const int16_t *const start = reinterpret_cast<const int16_t *>(
                (chain_slot == 0u ? base_target : output) + point_index * 6u);
            const int16_t *const end = reinterpret_cast<const int16_t *>(samples + vertex * 6u);

            for (uint32_t component = 0; component < 3u; ++component) {
                const float from = static_cast<float>(start[component]);
                const float to = static_cast<float>(end[component]);
                destination[component] = static_cast<int16_t>(from + (to - from) * weight);
            }
        }
    }
}

// UNVERIFIED FIRST DRAFT from 0x800B8524 (632 bytes).
// Stores/reloads the projection parameters, derives the mode-dependent
// projection values, updates the global matrix, and submits viewport state.
// Floating-point ordering and the unnamed mode/flag semantics are provisional.
void func_800B8524_Draft(uint32_t mode, uint32_t flags, float fov,
                         float near_value, float far_value) {
    float &stored_far = *reinterpret_cast<float *>(0x80188840u);
    float &stored_fov = *reinterpret_cast<float *>(0x80188844u);
    float &stored_near = *reinterpret_cast<float *>(0x80188848u);
    uint32_t &stored_flags = *reinterpret_cast<uint32_t *>(0x8018884Cu);

    if (mode == 2u) {
        far_value = stored_far;
        fov = stored_fov;
        near_value = stored_near;
        flags = stored_flags;
    } else {
        stored_far = far_value;
        stored_fov = fov;
        stored_near = near_value;
        stored_flags = flags;
    }

    const bool viewport_active =
        reinterpret_cast<uint32_t (*)(void)>(0x800B4B68u)() != 0u;
    float denominator;
    if (viewport_active && flags == 0u)
        denominator = *reinterpret_cast<float *>(0x800F8060u);
    else if (!viewport_active && flags == 0u)
        denominator = *reinterpret_cast<float *>(0x800F8064u);
    else
        denominator = *reinterpret_cast<float *>(0x800F805Cu);

    const float reciprocal_extent = *reinterpret_cast<float *>(0x800F8068u) / far_value;
    const float angle = reinterpret_cast<float (*)(float)>(0x800811DCu)(reciprocal_extent);
    const float scale_angle = (angle + angle) * *reinterpret_cast<float *>(0x800F806Cu);
    const float projection_angle = reinterpret_cast<float (*)(float)>(0x800ACA90u)(scale_angle);
    const float normalized_angle = projection_angle / denominator;
    const float projection_x = *reinterpret_cast<float *>(0x800F8070u) / projection_angle;
    const float projection_y = *reinterpret_cast<float *>(0x800F8070u) / normalized_angle;

    reinterpret_cast<void (*)(uint32_t)>(0x800B7B1Cu)(0x801F7B4Cu);
    *reinterpret_cast<uint32_t *>(0x80188850u) = 0u;

    const float near_delta = near_value - fov;
    float depth_scale = fov / near_delta;
    if (mode == 1u) {
        depth_scale = *reinterpret_cast<float *>(0x800F8070u) / near_delta;
        *reinterpret_cast<uint32_t *>(0x80188850u) = mode;
    }

    float *const projection = reinterpret_cast<float *>(0x801F7B4Cu);
    projection[0] = projection_x;
    projection[5] = projection_y;
    projection[11] = *reinterpret_cast<float *>(0x800F8074u);
    projection[14] = -depth_scale * near_value;
    projection[15] = *reinterpret_cast<float *>(0x800F8078u);
    projection[10] = -depth_scale;

    if (mode == 1u) {
        float mode_scale = *reinterpret_cast<float *>(0x800F807Cu);
        if (reinterpret_cast<uint32_t (*)(void)>(0x800B4B68u)() != 0u)
            mode_scale *= *reinterpret_cast<float *>(0x800F8080u);
        const float adjustment = (*reinterpret_cast<float *>(0x800F8084u) / far_value) * mode_scale;
        *reinterpret_cast<uint32_t *>(0x801887F8u) = 0u;
        projection[5] *= adjustment;
        projection[0] *= adjustment;
    } else {
        if (reinterpret_cast<uint32_t (*)(void)>(0x800B6E08u)() == 1u)
            projection[0] = -projection[0];
        *reinterpret_cast<uint32_t *>(0x801887F8u) = 1u;
    }

    reinterpret_cast<void (*)(void *, void *)>(0x800B7438u)(
        reinterpret_cast<void *>(0x801F7BD0u), projection);
    if (mode == 0u) {
        reinterpret_cast<void (*)(void *, void *)>(0x800B75B4u)(
            reinterpret_cast<void *>(0x801F7B8Cu), projection);
    }

    float *const exported = reinterpret_cast<float *>(0x80188850u);
    exported[6] = projection[14];
    exported[1] = projection[0];
    exported[3] = projection[5];
    exported[4] = *reinterpret_cast<float *>(0x800F8078u);
    exported[5] = projection[10];
    exported[2] = *reinterpret_cast<float *>(0x800F8078u);
    reinterpret_cast<void (*)(void)>(0x800BC040u)();
}

// UNVERIFIED helper used only by the 0x800B75B4 draft below.
static float func_800B75B4_minor3_Draft(const float *matrix,
                                        uint32_t excluded_row,
                                        uint32_t excluded_column) {
    float values[9];
    uint32_t cursor = 0;
    for (uint32_t row = 0; row < 4u; ++row) {
        if (row == excluded_row)
            continue;
        for (uint32_t column = 0; column < 4u; ++column) {
            if (column != excluded_column)
                values[cursor++] = matrix[row * 4u + column];
        }
    }
    return values[0] * (values[4] * values[8] - values[5] * values[7])
         - values[1] * (values[3] * values[8] - values[5] * values[6])
         + values[2] * (values[3] * values[7] - values[4] * values[6]);
}

// UNVERIFIED FIRST DRAFT from 0x800B75B4 (1,384 bytes).
// Produces an inverse 4x4 matrix from the input when its determinant falls
// outside the small singular interval; otherwise the destination is untouched.
// The matrix convention and exact cofactor/FMA order are not verified.
void func_800B75B4_Draft(float *output_matrix, const float *input_matrix) {
    const float determinant = reinterpret_cast<float (*)(const float *)>(
        0x800B74BCu)(input_matrix);
    const float lower_singular_limit = *reinterpret_cast<const float *>(0x800F7FB8u);
    const float upper_singular_limit = *reinterpret_cast<const float *>(0x800F7FBCu);
    if (determinant >= lower_singular_limit && determinant <= upper_singular_limit)
        return;

    const float reciprocal_determinant = 1.0f / determinant;
    float cofactors[16];
    for (uint32_t row = 0; row < 4u; ++row) {
        for (uint32_t column = 0; column < 4u; ++column) {
            const float minor = func_800B75B4_minor3_Draft(input_matrix, row, column);
            const float sign = ((row + column) & 1u) ? -1.0f : 1.0f;
            cofactors[row * 4u + column] = sign * minor;
        }
    }

    for (uint32_t row = 0; row < 4u; ++row) {
        for (uint32_t column = 0; column < 4u; ++column)
            output_matrix[row * 4u + column] =
                cofactors[column * 4u + row] * reciprocal_determinant;
    }
}

// UNVERIFIED helper for the assembly-guided frontend progress conversion below.
static uint32_t func_800C12CC_unsigned_truncate_Draft(float value,
                                                       double boundary) {
    if (static_cast<double>(value) >= boundary) {
        const int32_t adjusted = static_cast<int32_t>(
            std::trunc(static_cast<double>(value) - boundary));
        return static_cast<uint32_t>(adjusted) ^ 0x80000000u;
    }
    return static_cast<uint32_t>(static_cast<int32_t>(std::trunc(value)));
}

// UNVERIFIED FIRST DRAFT from 0x800C12CC (436 bytes).
// This routine updates a frontend record and computes a rounded integer from
// the supplied frame/count and a selected progress-record denominator. The
// exact meaning of the globals and conversion-boundary constant is unknown.
void func_800C12CC_Draft(void *record, uint32_t frame_count,
                         uint32_t unused_r5, uint32_t defer_calculation) {
    (void)unused_r5;
    volatile uint32_t &enabled = *reinterpret_cast<volatile uint32_t *>(0x80259730u);
    volatile uint32_t &ready = *reinterpret_cast<volatile uint32_t *>(0x80259758u);
    if (enabled == 0u)
        return;

    using LogFn = void (*)(const char *, ...);
    reinterpret_cast<LogFn>(0x800C03A8u)(reinterpret_cast<const char *>(0x800F9244u));
    if (ready == 0u) {
        reinterpret_cast<LogFn>(0x800C03A8u)(reinterpret_cast<const char *>(0x800F9260u));
        return;
    }
    if (record == nullptr)
        return;

    volatile uint32_t *const frontend = reinterpret_cast<volatile uint32_t *>(0x80204970u);
    frontend[0xB0u / 4u] = frame_count;
    frontend[0xA8u / 4u] = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(record));
    if (defer_calculation != 0u)
        return;

    const uint32_t table_address = frontend[0xA4u / 4u];
    const uint32_t index = frontend[0xACu / 4u];
    const uint8_t *const table = reinterpret_cast<const uint8_t *>(
        static_cast<uintptr_t>(table_address));
    if (index >= *reinterpret_cast<const uint32_t *>(table + 8u))
        return;

    const uint32_t descriptor_address = *reinterpret_cast<const uint32_t *>(table + 0x14u);
    const uint32_t sample_index = *reinterpret_cast<const uint32_t *>(
        reinterpret_cast<const uint8_t *>(static_cast<uintptr_t>(descriptor_address)) + index * 12u);
    const uint32_t records_address = *reinterpret_cast<const uint32_t *>(table + 0x10u);
    const uint8_t *const selected = reinterpret_cast<const uint8_t *>(
        static_cast<uintptr_t>(records_address + sample_index * 0xC8u));
    // The assembly loads selected+4, but overwrites that value before using it.
    (void)*reinterpret_cast<const uint32_t *>(selected + 4u);

    const float numerator = static_cast<float>(frame_count);
    const uint32_t denominator_raw = frontend[0xD4u / 4u];
    const float denominator = static_cast<float>(denominator_raw);
    const double conversion_boundary = *reinterpret_cast<const double *>(0x800F9298u);
    const float ratio = numerator / denominator;
    const uint32_t whole_plus_one = func_800C12CC_unsigned_truncate_Draft(
        ratio, conversion_boundary) + 1u;
    // The original uses fmsubs here. Keeping fma explicit preserves the
    // observed fused multiply-subtract shape; its exact rounding is unverified.
    const float fraction = std::fma(static_cast<float>(whole_plus_one), denominator,
                                    -numerator);
    const uint32_t rounded_fraction = func_800C12CC_unsigned_truncate_Draft(
        fraction, conversion_boundary);
    if (rounded_fraction == 0u) {
        reinterpret_cast<void (*)(void)>(0x800C21ACu)();
    } else {
        *reinterpret_cast<volatile uint32_t *>(0x80204A5Cu) = rounded_fraction;
    }
}

// UNVERIFIED FIRST DRAFT from 0x800C23C8 (460 bytes).
// Opens/loads a resource for a frontend object, using the observed 32-slot
// DVD path-entry cache and the existing .gck resource-name conversion.
extern int32_t DVDConvertPathToEntrynum(const char *path);
extern uint32_t func_800C2EE8(uint32_t path, uint32_t destination, uint32_t length);
extern uint32_t func_800C2DE8(uint32_t size, uint32_t object);

uint32_t func_800C23C8_Draft(uint32_t object, const char *source_path,
                             uint32_t option_a, uint32_t option_b,
                             uint32_t option_c) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u)
        return 0u;

    func_800C03A8(0x800F9410u);
    *reinterpret_cast<volatile uint32_t *>(object + 0x38u) =
        object + *reinterpret_cast<volatile uint32_t *>(object + 4u);

    char normalized_path[0x100];
    char original_path[0x100];
    strcpy(normalized_path, source_path);
    strcpy(original_path, source_path);
    func_800C2EE8(reinterpret_cast<uint32_t>(original_path),
                  reinterpret_cast<uint32_t>(normalized_path), 0x100u);

    uint32_t extension = func_80082B58(reinterpret_cast<uint32_t>(normalized_path));
    while (normalized_path[extension] != '.')
        --extension;
    ++extension;
    normalized_path[extension] = 'g';
    normalized_path[extension + 1u] = 'c';
    normalized_path[extension + 2u] = 'k';
    normalized_path[extension + 3u] = '\0';

    // Each entry is { owning object, DVD entry number }; the array is 0x100
    // bytes, so the inclusive endpoint in the loop corresponds to 32 slots.
    volatile uint32_t *const cache = reinterpret_cast<volatile uint32_t *>(0x80204A60u);
    for (uint32_t slot = 0; slot < 32u; ++slot) {
        volatile uint32_t *const entry = cache + slot * 2u;
        if (entry[0] != 0u)
            continue;
        entry[0] = object;
        const int32_t dvd_entry = DVDConvertPathToEntrynum(normalized_path);
        entry[1] = static_cast<uint32_t>(dvd_entry);
        if (dvd_entry == -1)
            func_800C03A8(0x800F942Cu, reinterpret_cast<uint32_t>(normalized_path));
        break;
    }

    const uint32_t resource_size = *reinterpret_cast<volatile uint32_t *>(object + 0x24u);
    if (resource_size == 0u) {
        *reinterpret_cast<volatile uint32_t *>(0x80259780u) = 1u;
        return object;
    }

    if (func_800C2DE8(resource_size, object + 0x2Cu) == 0u) {
        func_8008254C(0x800F944Cu,
                     *reinterpret_cast<volatile uint32_t *>(object + 0x24u));
        return 0u;
    }

    *reinterpret_cast<volatile uint32_t *>(0x80259DA8u) += resource_size;
    func_800C0460(0x800F947Cu,
                  *reinterpret_cast<volatile uint32_t *>(object + 0x30u));
    const uint32_t loaded = reinterpret_cast<uint32_t (*)(
        uint32_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800C2808u)(
            reinterpret_cast<uint32_t>(normalized_path),
            object + 0x30u, resource_size, option_a, option_b, option_c);
    *reinterpret_cast<volatile uint32_t *>(object + 4u) = loaded;
    return object;
}

// UNVERIFIED callback at 0x800C29D0; ARQ completion releases the polling loop.
static void func_800C29D0_Draft() {
    *reinterpret_cast<volatile uint32_t *>(0x80259768u) = 1u;
}

// UNVERIFIED FIRST DRAFT from 0x800C2808 (468-byte span including callback).
// Streams a resource through the SDK scratch buffer in aligned chunks, then
// uses ARQ DMA to copy each chunk into the destination before reading the next.
uint32_t func_800C2808_Draft(const char *path, uint8_t *destination,
                             uint32_t requested_length, uint32_t open_callback,
                             uint32_t close_callback, uint32_t read_callback) {
    using OpenFn = int32_t (*)(const char *, void *, uint32_t);
    using CloseFn = void (*)(int32_t);
    using ReadFn = int32_t (*)(int32_t, void *, uint32_t, uint32_t);
    const int32_t handle = reinterpret_cast<OpenFn>(open_callback)(
        path, destination, requested_length);
    if (handle < 0) {
        func_800C03A8(0x800F951Cu, reinterpret_cast<uint32_t>(path));
        return 0u;
    }

    const uint32_t aligned_length = (requested_length + 0x1Fu) & ~0x1Fu;
    const uint32_t scratch_address = *reinterpret_cast<volatile uint32_t *>(0x80259734u);
    uint8_t *const scratch = reinterpret_cast<uint8_t *>(static_cast<uintptr_t>(scratch_address));
    uint32_t transferred = 0u;
    uint32_t chunk = 0x8000u;
    bool active = true;
    enum class Stage : uint32_t { Read = 0, QueueDma = 1, WaitDma = 2 };
    Stage stage = Stage::Read;

    while (active) {
        switch (stage) {
        case Stage::Read: {
            if (transferred + chunk > aligned_length)
                chunk = aligned_length - transferred;
            reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x800C0DE8u)(scratch_address, chunk);
            const int32_t bytes = reinterpret_cast<ReadFn>(read_callback)(
                handle, scratch, 0u, chunk);
            if (bytes <= 0 || static_cast<uint32_t>(bytes) != chunk) {
                func_800C03A8(0x800F9530u);
                // The assembly retries this stage without advancing on a short read.
                break;
            }
            transferred += chunk;
            stage = Stage::QueueDma;
            break;
        }
        case Stage::QueueDma: {
            *reinterpret_cast<volatile uint32_t *>(0x80259768u) = 0u;
            reinterpret_cast<void (*)(void *, uint32_t)>(0x80089D20u)(scratch, chunk);
            reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x800C0DE8u)(scratch_address, chunk);
            const uint32_t channel = reinterpret_cast<uint32_t (*)(void)>(0x800C0D88u)();
            const uint32_t request = 0x80204534u + (channel << 5);
            reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t,
                                      uint32_t, uint32_t, uint32_t, void (*)(void))>(
                0x8009B594u)(request, 0u, 0u, 1u, scratch_address,
                             reinterpret_cast<uint32_t>(destination + transferred - chunk),
                             chunk, func_800C29D0_Draft);
            stage = Stage::WaitDma;
            break;
        }
        case Stage::WaitDma:
            if (*reinterpret_cast<volatile uint32_t *>(0x80259768u) == 0u)
                break;
            if (transferred == aligned_length)
                active = false;
            else
                stage = Stage::Read;
            break;
        default:
            func_800C03A8(0x800F9554u);
            break;
        }
    }

    reinterpret_cast<CloseFn>(close_callback)(handle);
    *reinterpret_cast<volatile uint32_t *>(0x80259780u) = 1u;
    return reinterpret_cast<uint32_t>(destination);
}

// UNVERIFIED FIRST DRAFT from 0x800C2FB8 (436 bytes).
// Periodic audio-manager maintenance: age counters, retire stale stream
// objects, refresh 64 channel snapshots, and dispatch channel-state changes.
void func_800C2FB8_Draft() {
    volatile uint32_t &subtick = *reinterpret_cast<volatile uint32_t *>(0x802597A0u);
    volatile uint32_t &seconds = *reinterpret_cast<volatile uint32_t *>(0x802597A4u);
    ++subtick;
    if (subtick > 999u) {
        subtick = 0u;
        ++seconds;
    }

    volatile uint32_t &stream_count = *reinterpret_cast<volatile uint32_t *>(0x80259790u);
    uint32_t index = 0u;
    uint32_t active_streams = stream_count;
    uint32_t *const streams = reinterpret_cast<uint32_t *>(0x8020901Cu);
    const uint32_t frame = *reinterpret_cast<volatile uint32_t *>(0x80259750u);
    while (index < active_streams) {
        const uint32_t stream = streams[index];
        if (stream != 0u) {
            const uint32_t last_frame = *reinterpret_cast<volatile uint32_t *>(stream + 0x90u);
            if (last_frame != frame && last_frame + 1u != frame && last_frame + 2u != frame) {
                reinterpret_cast<void (*)(uint32_t)>(0x800C4470u)(stream);
                --active_streams;
                streams[index] = 0u;
                stream_count = active_streams;
                for (uint32_t move = 0u; move < active_streams; ++move)
                    streams[move] = streams[move + 1u];
                streams[active_streams] = 0u;
            }
        }
        ++index;
    }
    stream_count = active_streams;

    constexpr uint32_t channel_count = 64u;
    constexpr uint32_t channel_stride = 0x64u;
    constexpr uint32_t sound_stride = 0x98u;
    uint8_t *const channel_data = reinterpret_cast<uint8_t *>(0x8020741Cu);
    for (uint32_t channel = 0u; channel < channel_count; ++channel) {
        uint8_t *const state = channel_data + channel * channel_stride;
        const uint32_t channel_id = *reinterpret_cast<volatile uint32_t *>(state);
        if (*reinterpret_cast<volatile uint32_t *>(state + 0x5Cu) == 0u ||
            *reinterpret_cast<volatile uint32_t *>(state + 0x48u) == 0u)
            continue;

        const uint32_t sound = *reinterpret_cast<volatile uint32_t *>(
            0x80204E20u + channel_id * sound_stride);
        uint32_t current = 0u;
        if (sound != 0u) {
            const uint32_t high = *reinterpret_cast<volatile uint16_t *>(sound + 0x1B2u);
            const uint32_t low = *reinterpret_cast<volatile uint16_t *>(sound + 0x1B4u);
            current = (high << 16) + low;
        }

        uint32_t &previous = *reinterpret_cast<uint32_t *>(state + 0x4Cu);
        if (current < previous) {
            reinterpret_cast<void (*)(uint32_t)>(0x800C4E58u)(channel);
            reinterpret_cast<void (*)(uint32_t)>(0x800C4CF0u)(channel);
        }
        if (*reinterpret_cast<volatile uint32_t *>(state + 0x5Cu) != 0u)
            previous = current;
    }
    reinterpret_cast<void (*)(void)>(0x800C5264u)();
}

// UNVERIFIED FIRST DRAFT from 0x800C40A0 (384 bytes).
// Looks up an audio channel from the supplied object, transitions channel
// state 3 to 2, and releases its associated sound object(s).
void func_800C40A0_Draft(uint32_t argument) {
    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) != 0u)
        func_800C03A8(0x800F97A4u);

    const int32_t channel = reinterpret_cast<int32_t (*)(uint32_t)>(0x800C4C84u)(argument);
    if (channel < 0)
        return;

    const uint32_t row_offset = static_cast<uint32_t>(channel) * 0x64u;
    uint8_t *const row = reinterpret_cast<uint8_t *>(0x8020741Cu + row_offset);
    if (*reinterpret_cast<volatile uint32_t *>(row + 0x5Cu) == 0u)
        return;

    // The original scans the object list until it finds this row pointer.
    // Its found path then resets the selected list index to zero.
    volatile uint32_t *const object_list = reinterpret_cast<volatile uint32_t *>(0x8020921Cu);
    const uint32_t target = reinterpret_cast<uint32_t>(row);
    uint32_t scan = 0u;
    while (object_list[scan] != target)
        ++scan;
    const uint32_t selected_list_index = 0u;
    *reinterpret_cast<volatile uint32_t *>(
        object_list[selected_list_index] + 0x40u) = 1u;

    volatile uint32_t *const channel_state = reinterpret_cast<volatile uint32_t *>(0x80208D1Cu);
    if (channel_state[channel] != 3u)
        return;
    const uint32_t sound_object = 0x80204E1Cu + static_cast<uint32_t>(channel) * 0x98u;
    reinterpret_cast<void (*)(uint32_t)>(0x800C45A4u)(sound_object);
    channel_state[channel] = 2u;

    const int32_t owner = *reinterpret_cast<volatile int32_t *>(row + 4u);
    if (owner >= 0 && channel_state[owner] == 3u) {
        const uint32_t owner_sound = 0x80204E1Cu + static_cast<uint32_t>(owner) * 0x98u;
        reinterpret_cast<void (*)(uint32_t)>(0x800C45A4u)(owner_sound);
        channel_state[owner] = 2u;
    }
    *reinterpret_cast<volatile uint32_t *>(row + 0x40u) = 1u;
}

// UNVERIFIED local callback at 0x800C4AAC (included in the parent span).
static void func_800C4AAC_audio_setup_callback_Draft(uint32_t argument) {
    const uint32_t channel = *reinterpret_cast<volatile uint32_t *>(argument + 0x14u);
    const uint32_t sound = 0x80204E1Cu + channel * 0x98u;
    func_8008254C(0x800F97F0u, channel,
                  *reinterpret_cast<volatile uint32_t *>(sound));
    reinterpret_cast<void (*)(uint32_t)>(0x800C53BCu)(sound);
    *reinterpret_cast<volatile uint32_t *>(sound + 0x88u) = 2u;
}

// UNVERIFIED FIRST DRAFT from 0x800C4928 (488-byte span including callback).
// Initializes the 64 audio channel records, callback handles, shared lookup
// table, default channels, and manager counters.
void func_800C4928_Draft() {
    uint8_t *const sounds = reinterpret_cast<uint8_t *>(0x80204E1Cu);
    volatile uint32_t *const channel_states = reinterpret_cast<volatile uint32_t *>(0x80208D1Cu);
    uint8_t *const channel_rows = reinterpret_cast<uint8_t *>(0x8020741Cu);
    volatile uint32_t *const owner_slots = reinterpret_cast<volatile uint32_t *>(0x80208E20u);

    for (uint32_t channel = 0u; channel < 64u; ++channel) {
        uint8_t *const sound = sounds + channel * 0x98u;
        *reinterpret_cast<volatile uint32_t *>(sound + 0x94u) = channel;
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C51CCu)(
            reinterpret_cast<uint32_t>(sound), 0u);
        channel_states[channel] = 0u;
    }

    for (uint32_t channel = 0u; channel < 64u; ++channel) {
        uint8_t *const row = channel_rows + channel * 0x64u;
        *reinterpret_cast<volatile uint32_t *>(row + 0x5Cu) = 0u;
        owner_slots[channel * 2u] = 0xFFFFFFFFu;
        reinterpret_cast<void (*)(uint32_t)>(0x800C5480u)(
            reinterpret_cast<uint32_t>(row));
    }

    *reinterpret_cast<volatile uint32_t *>(0x80259794u) = 100u;
    for (uint32_t channel = 0u; channel < 64u; ++channel) {
        const uint32_t primary = *reinterpret_cast<volatile uint32_t *>(0x80259798u);
        const uint32_t secondary = *reinterpret_cast<volatile uint32_t *>(0x8025979Cu);
        const uint32_t mode = (channel == primary || channel == secondary) ? 0x1Fu : 1u;
        const uint32_t handle = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t)>(
            0x800CA394u)(mode, 0x800C4AACu, channel);
        uint8_t *const sound = sounds + channel * 0x98u;
        *reinterpret_cast<volatile uint32_t *>(sound + 4u) = handle;
        *reinterpret_cast<volatile uint32_t *>(sound + 0x88u) = 0u;
    }

    volatile uint32_t *const stream_entries = reinterpret_cast<volatile uint32_t *>(0x8020901Cu);
    for (uint32_t i = 0u; i < 0x80u; ++i)
        stream_entries[i] = 0u;

    const uint32_t primary = *reinterpret_cast<volatile uint32_t *>(0x80259798u);
    const uint32_t secondary = *reinterpret_cast<volatile uint32_t *>(0x8025979Cu);
    *reinterpret_cast<volatile uint32_t *>(sounds + primary * 0x98u + 0x88u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(sounds + primary * 0x98u + 0x94u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(sounds + secondary * 0x98u + 0x88u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(sounds + secondary * 0x98u + 0x94u) = 1u;
    *reinterpret_cast<volatile uint32_t *>(0x80259750u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(0x80259790u) = 0u;
}

// UNVERIFIED FIRST DRAFT from 0x800C316C (3,448 bytes).
// Starts a sound described by an audio-manager entry: reserve a logical
// channel row, resolve its sample range, initialize one or two sound records,
// bind playback state, and register the returned event handle with the owner.
// The 0xF4-byte manager entry and 0x64/0x98-byte channel/sound layouts are
// intentionally still represented as offsets until their complete schemas
// are established.
uint32_t func_800C316C_Draft(uint32_t manager, uint32_t entry_index,
                             uint32_t start_sample, uint32_t arg_r6,
                             uint32_t owner, uint32_t arg_r8) {
    auto *const entry = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(manager + 0x38u) + entry_index * 0xF4u);
    auto *const rows = reinterpret_cast<uint8_t *>(0x8020741Cu);
    auto *const sound_objects = reinterpret_cast<uint8_t *>(0x80204E1Cu);
    auto *const sound_owner_table = reinterpret_cast<uint8_t *>(0x80208E1Cu);
    auto *const active_channels = reinterpret_cast<volatile uint32_t *>(0x80208D1Cu);
    volatile uint32_t *const stream_count = reinterpret_cast<volatile uint32_t *>(0x80259790u);
    uint32_t logical_channel = 0x41u;
    uint32_t sound_handle = 0xFFFFFFFFu;

    if (*reinterpret_cast<volatile uint32_t *>(0x80259730u) == 0u)
        return sound_handle;
    reinterpret_cast<void (*)(uint32_t)>(0x800C03A8u)(0x800F95C8u);
    if (*reinterpret_cast<volatile uint32_t *>(entry + 4u) != 0u)
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C0460u)(0x800F95E0u, entry_index);

    // The first idle row is preferred. If all 64 rows are occupied, the
    // allocator is asked for a reusable row; 0x41 remains the failure marker.
    if (*reinterpret_cast<volatile uint32_t *>(rows + 0x5Cu) == 0u) {
        *reinterpret_cast<volatile uint32_t *>(rows + 0x5Cu) = 1u;
        logical_channel = 0u;
    } else {
        for (uint32_t i = 1u; i <= 63u; ++i) {
            if (*reinterpret_cast<volatile uint32_t *>(rows + i * 0x64u + 0x5Cu) == 0u) {
                *reinterpret_cast<volatile uint32_t *>(rows + i * 0x64u + 0x5Cu) = 1u;
                logical_channel = i;
                break;
            }
        }
    }
    if (logical_channel > 0x40u) {
        const int32_t reused = reinterpret_cast<int32_t (*)(uint32_t)>(0x800C4FBCu)(0u);
        if (reused < 0)
            return 0xFFFFFFFFu;
        logical_channel = uint32_t(reused);
        *reinterpret_cast<volatile uint32_t *>(rows + logical_channel * 0x64u + 0x5Cu) = 1u;
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C03A8u)(0x800F9614u, logical_channel);
    }

    uint8_t *const row = rows + logical_channel * 0x64u;
    const uint32_t entry_flags = *reinterpret_cast<volatile uint32_t *>(entry + 0x0Cu);
    if (*reinterpret_cast<volatile uint32_t *>(entry + 4u) != 0u &&
        reinterpret_cast<int32_t (*)(void)>(0x800C43D4u)() == 1 &&
        reinterpret_cast<int32_t (*)(uint32_t)>(0x800C5108u)(owner) == -1) {
        // The failure branch returns the row after resetting its metadata and
        // releasing its owner-table entry. Exact struct teardown is deferred.
        reinterpret_cast<void (*)(uint32_t)>(0x800C5480u)(uint32_t(reinterpret_cast<uintptr_t>(row)));
        reinterpret_cast<void (*)(uint32_t)>(0x800C6C00u)(logical_channel * 0xF0u);
        return 0xFFFFFFFFu;
    }

    *reinterpret_cast<volatile uint32_t *>(row + 0x50u) = (entry_flags & 4u) ? 1u : 0u;
    *reinterpret_cast<volatile uint32_t *>(row + 0x2Cu) = 1u;
    *reinterpret_cast<volatile uint32_t *>(row + 0x38u) = start_sample;
    *reinterpret_cast<volatile uint32_t *>(row + 0x3Cu) = start_sample;
    *reinterpret_cast<volatile uint32_t *>(row + 0x40u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(row + 0x48u) =
        (*reinterpret_cast<volatile uint32_t *>(entry) == 0u &&
         *reinterpret_cast<volatile uint32_t *>(entry + 8u) == 0u) ? 1u : 0u;
    *reinterpret_cast<volatile uint32_t *>(row + 0x54u) =
        *reinterpret_cast<volatile uint32_t *>(entry + 8u);
    *reinterpret_cast<volatile uint32_t *>(row + 0x60u) =
        *reinterpret_cast<volatile uint32_t *>(entry + 4u);

    // The manager's auxiliary descriptor table maps this manager instance to
    // an audio resource. The assembly scans at most 32 eight-byte entries.
    uint32_t resource = 0u;
    if (*reinterpret_cast<volatile uint32_t *>(entry + 4u) != 0u) {
        auto *const resource_pairs = reinterpret_cast<volatile uint32_t *>(0x80204A60u);
        for (uint32_t i = 0u; i < 32u; ++i) {
            if (resource_pairs[i * 2u] == manager) {
                resource = resource_pairs[i * 2u + 1u];
                break;
            }
        }
    }

    // Resolve the primary and optional secondary sample intervals. The helper
    // returns an index into 0x98-byte sound objects; negative means unavailable.
    const uint32_t primary_begin = *reinterpret_cast<volatile uint32_t *>(entry + 0x14u);
    const uint32_t primary_end = *reinterpret_cast<volatile uint32_t *>(entry + 0x18u);
    const uint32_t primary_limit = primary_begin +
        (*reinterpret_cast<volatile uint32_t *>(entry + 8u) ?
         *reinterpret_cast<volatile uint32_t *>(entry + 0x7Cu) / 2u : 0x7FFFu);
    int32_t sound_index = reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C4790u)(
        uint32_t(reinterpret_cast<uintptr_t>(entry + 0x14u)), owner, primary_limit - 1u);
    if (sound_index < 0) {
        reinterpret_cast<void (*)(uint32_t)>(0x800C5480u)(uint32_t(reinterpret_cast<uintptr_t>(row)));
        reinterpret_cast<void (*)(uint32_t)>(0x800C6C00u)(logical_channel * 0xF0u);
        return 0xFFFFFFFFu;
    }

    const uint32_t sound_offset = uint32_t(sound_index) * 0x98u;
    uint8_t *const sound = sound_objects + sound_offset;
    const uint32_t adjusted_sample = start_sample - primary_begin;
    float sample_rate = *reinterpret_cast<volatile float *>(entry + 0x10u);
    if (sample_rate == 0.0f)
        sample_rate = 1.0f;
    const uint32_t sample_position = uint32_t(float(adjusted_sample) / sample_rate);
    *reinterpret_cast<volatile uint32_t *>(sound) = 0x41u;
    *reinterpret_cast<volatile uint32_t *>(sound + 0x84u) = sample_position;
    *reinterpret_cast<volatile uint32_t *>(sound + 0x94u) = uint32_t(sound_index);
    active_channels[uint32_t(sound_index)] = 1u;
    *reinterpret_cast<volatile uint32_t *>(rows + logical_channel * 0x64u) = uint32_t(sound_index);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800C52F8u)(
        *reinterpret_cast<volatile uint32_t *>(sound + 4u), 1u,
        *reinterpret_cast<volatile uint32_t *>(entry + 8u));

    const uint32_t secondary_end = *reinterpret_cast<volatile uint32_t *>(entry + 0x60u);
    const uint32_t secondary_begin = *reinterpret_cast<volatile uint32_t *>(entry + 0x5Cu);
    int32_t secondary_index = -1;
    if (secondary_begin != 0u || (entry_flags & 0x40u) != 0u) {
        const uint32_t secondary_limit = secondary_begin +
            (*reinterpret_cast<volatile uint32_t *>(entry + 8u) ?
             *reinterpret_cast<volatile uint32_t *>(entry + 0x7Cu) / 2u : 0x7FFFu);
        secondary_index = reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800C4790u)(
            uint32_t(reinterpret_cast<uintptr_t>(entry + 0x84u)), owner, secondary_limit - 1u);
        if (secondary_index >= 0) {
            uint8_t *const secondary = sound_objects + uint32_t(secondary_index) * 0x98u;
            *reinterpret_cast<volatile uint32_t *>(secondary) = 0x41u;
            active_channels[uint32_t(secondary_index)] = 1u;
            reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800C52F8u)(
                *reinterpret_cast<volatile uint32_t *>(secondary + 4u), 1u,
                *reinterpret_cast<volatile uint32_t *>(entry + 8u));
        }
    }

    // Populate the selected channel's remaining defaults before exposing it as
    // active. Fields below are transcribed by byte offset; their names are not
    // asserted, and the original's fixed-point/time conversion is only sketched.
    *reinterpret_cast<volatile uint32_t *>(row + 4u) = uint32_t(secondary_index);
    *reinterpret_cast<volatile float *>(row + 8u) = 0.0f;
    *reinterpret_cast<volatile float *>(row + 0x0Cu) = 0.0f;
    *reinterpret_cast<volatile float *>(row + 0x10u) = *reinterpret_cast<volatile float *>(entry + 0x10u);
    *reinterpret_cast<volatile uint32_t *>(row + 0x34u) = resource;
    *reinterpret_cast<volatile uint32_t *>(row + 0x44u) = 0xFFFFFFFFu;
    reinterpret_cast<void (*)(uint32_t)>(0x800C4414u)(uint32_t(reinterpret_cast<uintptr_t>(sound)));
    active_channels[uint32_t(sound_index)] = 2u;

    if (*reinterpret_cast<volatile uint32_t *>(entry + 8u) != 0u) {
        const uint32_t duration =
            *reinterpret_cast<volatile uint16_t *>(sound + 0x1AAu) << 16 |
            *reinterpret_cast<volatile uint16_t *>(sound + 0x1ACu);
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C4F84u)(
            uint32_t(reinterpret_cast<uintptr_t>(sound)), duration >> 1);
    }
    if (secondary_index >= 0) {
        uint8_t *const secondary = sound_objects + uint32_t(secondary_index) * 0x98u;
        reinterpret_cast<void (*)(uint32_t)>(0x800C4414u)(uint32_t(reinterpret_cast<uintptr_t>(secondary)));
        active_channels[uint32_t(secondary_index)] = 2u;
    }

    // Allocate the event handle, then retain it in the first available owner
    // slot. The assembly's pair ordering and owner rollback are approximated.
    sound_handle = reinterpret_cast<uint32_t (*)(void)>(0x800C4C70u)();
    for (uint32_t slot = 0u; slot < 64u; ++slot) {
        int32_t &owner_id = *reinterpret_cast<int32_t *>(sound_owner_table + slot * 8u + 4u);
        if (owner_id < 0) {
            *reinterpret_cast<volatile int32_t *>(sound_owner_table + slot * 8u) = 0x41;
            owner_id = int32_t(sound_handle);
            break;
        }
    }
    if (sound_handle == 0u)
        reinterpret_cast<void (*)(uint32_t)>(0x800C03A8u)(0x800F9744u);
    // The wider audio manager accounts active streams through its callback path.
    (void)primary_end;
    (void)secondary_end;
    (void)arg_r6;
    (void)arg_r8;
    return sound_handle;
}

// UNVERIFIED FIRST DRAFT from 0x800BF520 (520 bytes).
// Opens a named resource through callbacks, reserves one of the global open
// resource slots, initializes a 0x328-byte control object, and obtains a
// 0x40-byte-aligned working buffer from either the default or caller allocator.
// The function-pointer roles and control-object fields are inferred from use.
uint32_t func_800BF520_Draft(const char *resource_name, const char *display_name,
                             uint32_t caller_state, uint32_t size_callback,
                             uint32_t allocation_callback) {
    auto format_error = [](uint32_t format, const char *name) {
        uint8_t message[256] = {};
        reinterpret_cast<int32_t (*)(uint32_t, uint32_t, const char *)>(0x800825F8u)(
            uint32_t(reinterpret_cast<uintptr_t>(message)), format,
            uint32_t(reinterpret_cast<uintptr_t>(name)));
        reinterpret_cast<void (*)(uint32_t)>(0x800BF4C4u)(
            uint32_t(reinterpret_cast<uintptr_t>(message)));
    };

    if (!size_callback) {
        format_error(0x800F8AC0u, resource_name);
        return 0u;
    }
    const int32_t resource_size = reinterpret_cast<int32_t (*)(const char *)>(size_callback)(resource_name);
    if (resource_size == 0 || resource_size == -1) {
        format_error(0x800F8B04u, resource_name);
        return 0u;
    }

    const uint32_t shared_callback = *reinterpret_cast<volatile uint32_t *>(0x80259F40u);
    if (!allocation_callback && !shared_callback) {
        // The fallback message is formatted into the stack buffer by the
        // assembly before common error reporting.
        uint8_t message[256] = {};
        reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x800825F8u)(
            uint32_t(reinterpret_cast<uintptr_t>(message)), 0x800F8B50u);
        reinterpret_cast<void (*)(uint32_t)>(0x800BF4C4u)(
            uint32_t(reinterpret_cast<uintptr_t>(message)));
        return 0u;
    }

    uint8_t *const open_slots = reinterpret_cast<uint8_t *>(0x80254C78u);
    uint8_t *free_slot = nullptr;
    for (uint32_t i = 0u; i < 0x80u; ++i) {
        uint8_t *const slot = open_slots + i * 8u;
        if (*reinterpret_cast<volatile uint32_t *>(slot) == 0u)
            free_slot = slot; // assembly retains the last empty slot encountered
    }
    if (!caller_state) {
        uint8_t message[256] = {};
        reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x800825F8u)(
            uint32_t(reinterpret_cast<uintptr_t>(message)), 0x800F8B88u);
        reinterpret_cast<void (*)(uint32_t)>(0x800BF4C4u)(
            uint32_t(reinterpret_cast<uintptr_t>(message)));
        return 0u;
    }

    const uint32_t control = reinterpret_cast<uint32_t (*)(void)>(0x800BF25Cu)();
    if (!control) {
        uint8_t message[256] = {};
        reinterpret_cast<int32_t (*)(uint32_t, uint32_t, const char *)>(0x800825F8u)(
            uint32_t(reinterpret_cast<uintptr_t>(message)), 0x800F8BC4u, resource_name);
        reinterpret_cast<void (*)(uint32_t)>(0x800BF4C4u)(
            uint32_t(reinterpret_cast<uintptr_t>(message)));
        reinterpret_cast<void (*)(void)>(0x800BF340u)();
        return 0u;
    }

    const uint32_t alloc = allocation_callback ? allocation_callback : shared_callback;
    const uint32_t allocator_context = allocation_callback ? 0u :
        *reinterpret_cast<volatile uint32_t *>(0x80259708u);
    uint32_t buffer = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t)>(alloc)(
        0x40u, uint32_t(resource_size), allocator_context);
    *reinterpret_cast<volatile uint32_t *>(control + 0x318u) = allocation_callback;
    *reinterpret_cast<volatile uint32_t *>(control + 0x31Cu) = allocator_context;
    if (free_slot) {
        *reinterpret_cast<volatile uint32_t *>(free_slot) = buffer;
        *reinterpret_cast<volatile uint32_t *>(free_slot + 4u) = allocator_context;
    }
    if (!buffer) {
        format_error(0x800F8BF8u, resource_name);
        return 0u;
    }

    *reinterpret_cast<volatile uint32_t *>(control + 0x30Cu) = caller_state;
    *reinterpret_cast<volatile uint32_t *>(control + 0x324u) = buffer;
    *reinterpret_cast<volatile uint32_t *>(control + 0x310u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(control + 0x300u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(control + 0x304u) = 0u;
    *reinterpret_cast<volatile uint32_t *>(control + 0x308u) = 0u;
    reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x800826A0u)(
        control, uint32_t(reinterpret_cast<uintptr_t>(resource_name)));
    reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x800826A0u)(
        control + 0x100u, uint32_t(reinterpret_cast<uintptr_t>(display_name)));
    const int32_t initialized = reinterpret_cast<int32_t (*)(uint32_t)>(0x800BF39Cu)(0u);
    if (initialized)
        reinterpret_cast<void (*)(void)>(0x800BF728u)();
    return buffer;
}

// UNVERIFIED FIRST DRAFT from 0x800C2A64 (624 bytes).
// Audio DVD streaming worker: states 0..5 open the stream, schedule an async
// DVD read, wait for its callback, queue an ARQ DMA, wait for DMA completion,
// and either continue or close/restart the stream.
void func_800C2A64_Draft() {
    volatile uint32_t &state = *reinterpret_cast<volatile uint32_t *>(0x80259784u);
    volatile uint32_t &read_done = *reinterpret_cast<volatile uint32_t *>(0x80259774u);
    volatile uint32_t &dma_done = *reinterpret_cast<volatile uint32_t *>(0x80259778u);
    volatile uint32_t &last_chunk = *reinterpret_cast<volatile uint32_t *>(0x8025977Cu);
    volatile uint32_t &final_buffer = *reinterpret_cast<volatile uint32_t *>(0x8025976Cu);
    volatile uint32_t &aligned_length = *reinterpret_cast<volatile uint32_t *>(0x80259D88u);
    volatile uint32_t &destination = *reinterpret_cast<volatile uint32_t *>(0x80259D8Cu);
    volatile uint32_t &completed = *reinterpret_cast<volatile uint32_t *>(0x80259D94u);
    volatile uint32_t &total_length = *reinterpret_cast<volatile uint32_t *>(0x80259D98u);
    volatile uint32_t &pending_address = *reinterpret_cast<volatile uint32_t *>(0x80259D9Cu);
    volatile uint32_t &pending_length = *reinterpret_cast<volatile uint32_t *>(0x80259DA0u);
    const uint32_t request_size = *reinterpret_cast<volatile uint32_t *>(0x8025978Cu);

    switch (state) {
    case 0: {
        // Open the fixed streaming file. The debug output on failure is
        // preserved as an address-only call because its format is unrecovered.
        const int32_t opened = reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x80092D90u)(
            0x80204B60u, 0x80204C60u);
        if (!opened)
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C03A8u)(0x800F951Cu, 0x80204B60u);

        const uint32_t raw_length = *reinterpret_cast<volatile uint32_t *>(0x80259D84u);
        aligned_length = (raw_length + 0x1Fu) & ~0x1Fu;
        destination = *reinterpret_cast<volatile uint32_t *>(0x80259734u);
        total_length = *reinterpret_cast<volatile uint32_t *>(0x8025978Cu);
        completed = 0u;
        *reinterpret_cast<volatile uint32_t *>(0x80259D90u) = request_size;
        state = 1u;
        break;
    }
    case 1: {
        uint32_t chunk = request_size;
        if (completed + chunk >= aligned_length) {
            chunk = aligned_length - completed;
            last_chunk = 1u;
        }
        const uint32_t file_position = total_length + completed;
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C0DE8u)(destination, chunk);
        const int32_t queued = reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t,
                                                              uint32_t, uint32_t, uint32_t)>(0x800930A0u)(
            0x80204C60u, destination + completed, chunk, file_position,
            0x800C2A34u, 2u);
        if (queued != 0) {
            pending_address = destination + completed;
            pending_length = chunk;
            state = 2u;
        } else {
            reinterpret_cast<void (*)(uint32_t)>(0x800C03A8u)(0x800F9570u);
        }
        break;
    }
    case 2:
        if (read_done != 0u) {
            read_done = 0u;
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800C0DE8u)(
                pending_address, pending_length);
            const uint32_t channel = reinterpret_cast<uint32_t (*)(void)>(0x800C0D88u)();
            const uint32_t request = 0x80204534u + (channel << 5);
            reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t,
                                      uint32_t, uint32_t, uint32_t, uint32_t)>(0x8009B594u)(
                request, 0u, 0u, 1u, pending_address, destination + completed,
                pending_length, 0x800C2A40u);
            state = 3u;
        }
        break;
    case 3:
        if (dma_done != 0u) {
            dma_done = 0u;
            completed += pending_length;
            state = last_chunk ? 5u : 1u;
        }
        break;
    case 4:
        if (dma_done != 0u) {
            dma_done = 0u;
            state = last_chunk ? 5u : 1u;
        }
        break;
    case 5:
        state = 0u;
        if (final_buffer != 0u)
            *reinterpret_cast<volatile uint32_t *>(final_buffer + 4u) = pending_address;
        else
            reinterpret_cast<void (*)(uint32_t)>(0x800C03A8u)(0x800F9598u);
        final_buffer = 0u;
        reinterpret_cast<void (*)(uint32_t)>(0x80092E58u)(0x80204C60u);
        reinterpret_cast<void (*)(void)>(0x800C2A4Cu)();
        break;
    default:
        // Shipped code's invalid-state path falls through to its common return.
        break;
    }
}

// UNVERIFIED FIRST DRAFT: func_800C6670 at 0x800C6670 (772-byte span).
// Handles two streaming/DMA phases. Buffer and ARQ fields are kept as offsets.
static void draft_arq_post(uint32_t request, uint32_t priority, uint32_t source,
                           uint32_t destination, uint32_t length, uint32_t callback,
                           uint32_t direction, uint32_t sync) {
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t,
                              uint32_t, uint32_t, uint32_t)>(0x8009B594u)(
        request, priority, source, destination, length, callback, direction, sync);
}
extern "C" void func_800C6670_Draft(uint8_t *stream) {
    const uint32_t slot = draft_load_u32(stream + 0x64);
    const uint32_t slot_abs = (slot & 0x80000000u) ? 0u - slot : slot;
    const uint32_t phase = draft_load_u32(stream + 0x90);
    uint32_t length = 0x8000;
    const uint32_t index = slot_abs;
    const uint32_t request = 0x80204534u +
        (reinterpret_cast<uint32_t (*)()>(0x800C0D88u)() << 5);
    if (phase == 0) {
        const uint32_t destination = (slot_abs << 16) +
            *reinterpret_cast<volatile uint16_t *>(stream + 0x46);
        if (draft_load_u32(stream + 0x74) && draft_load_u32(stream + 0x98))
            length = (draft_load_u32(stream + 0x94) + 0x1F) & ~0x1Fu;
        const uint32_t source = draft_load_u32(stream + 0x54 + index * 4);
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(source, length);
        draft_call2(0x800C0DE8, source, length);
        draft_arq_post(request, destination, source, length, 0x800C68CCu, 0, 1, 0);
        draft_store_u32(stream + 0x4C + index * 4, 1);
        return;
    }
    if (phase != 1) {
        draft_log(0x800C03A8, 0x800F9C1C);
        return;
    }

    const uint32_t object_length = draft_load_u32(stream + 0x98)
        ? ((draft_load_u32(stream + 0xE8) / 2 + 0x1F) & ~0x1Fu) : 0x4000;
    if (draft_load_u32(stream + 0x74) && !draft_load_u32(stream + 0x98))
        length = (draft_load_u32(stream + 0x94) / 2 + 0x1F) & ~0x1Fu;
    const uint32_t first = draft_load_u32(stream + (index ? 0x58 : 0x54));
    const uint32_t first_dest = draft_load_u32(stream + (index ? 0x60 : 0x5C)) + (index ? 0x4000 : 0);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(first, object_length);
    draft_call2(0x800C0DE8, first, object_length);
    draft_arq_post(request, 0, first, first_dest, object_length, 0, 1, 0);

    const uint32_t second = draft_load_u32(stream + (index ? 0x58 : 0x54)) + length;
    const uint32_t second_dest = draft_load_u32(stream + (index ? 0x60 : 0x5C)) +
        (index ? 0x4000 : 0);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(second, length);
    draft_call2(0x800C0DE8, second, length);
    draft_arq_post(request, (slot_abs << 16) +
        *reinterpret_cast<volatile uint16_t *>(stream + 0x46), second,
        second_dest, length, 0x800C68CCu, 0, 1);
    draft_store_u32(stream + 0x4C + index * 4, 1);
}

// Local ARQ completion callback embedded in the routine's 772-byte span.
extern "C" void func_800C68CC_Draft(uint8_t *request) {
    const uint16_t request_index = *reinterpret_cast<volatile uint16_t *>(request + 4);
    const uint16_t slot_index = *reinterpret_cast<volatile uint16_t *>(request + 6);
    constexpr uintptr_t table = 0x8020921Cu;
    const uintptr_t row = table + static_cast<uint32_t>(slot_index) * 0xF0;
    const uint32_t flag_offset = 0x4C + static_cast<uint32_t>(request_index) * 4;
    draft_store_u32(reinterpret_cast<uint8_t *>(row + flag_offset), 0);
    if (draft_load_u32(reinterpret_cast<uint8_t *>(row + 0x74))) {
        if (draft_load_u32(reinterpret_cast<uint8_t *>(row + 0xA0)))
            reinterpret_cast<void (*)(uint32_t)>(0x800C6D68u)(static_cast<uint32_t>(row));
        else
            draft_store_u32(reinterpret_cast<uint8_t *>(row + 0x68), 0);
        if (draft_load_u32(reinterpret_cast<uint8_t *>(row + 0x98)))
            draft_store_u32(reinterpret_cast<uint8_t *>(row + 0x74), 0);
    }
}

// UNVERIFIED FIRST DRAFT: func_800C6974 at 0x800C6974 (652 bytes).
// This scheduler visits the eight 0xF0-byte stream records and advances object
// state, media decode buffers, and refill requests. The role of each record
// field is inferred from the assembly offsets, not confirmed by execution.
extern "C" void func_800C6974_Draft() {
    constexpr uintptr_t records = 0x8020921Cu;
    constexpr uintptr_t media = 0x80204E1Cu;
    constexpr uintptr_t global_state = 0x80208D1Cu;
    for (uint32_t i = 0; i < 8; ++i) {
        uint8_t *r = reinterpret_cast<uint8_t *>(records + i * 0xF0);
        const uint32_t obj = draft_load_u32(r);
        const uint32_t state = draft_load_u32(r + 0x88);
        if (state) {
            if (!obj || draft_load_u32(r + 0x48)) continue;
            const uint32_t object_state = draft_load_u32(reinterpret_cast<uint8_t *>(obj) + 0x40);
            if (object_state == 2) continue;
            draft_store_u32(r + 0x88, 0);
            if (object_state == 1) {
                draft_store_u32(reinterpret_cast<uint8_t *>(obj) + 0x40, 2);
                const uint32_t stream_id = draft_load_u32(reinterpret_cast<uint8_t *>(obj));
                const uint32_t stream = draft_load_u32(reinterpret_cast<uint8_t *>(media + stream_id * 0x98));
                if (draft_call1ret(0x800C4CBC, stream) != 0xFFFFFFFFu)
                    draft_call1ret(0x800C40A0, stream);
            }
            continue;
        }

        if (!draft_load_u32(reinterpret_cast<uint8_t *>(records + 0xE4 + i * 4)) ||
            draft_load_u32(r + 0x80)) continue;
        if (!obj) {
            draft_call1ret(0x800C6C00, static_cast<uint32_t>(records + i * 0xF0));
            continue;
        }
        if (draft_load_u32(reinterpret_cast<uint8_t *>(obj) + 0x40) == 2) continue;

        const uint32_t stream_id = draft_load_u32(reinterpret_cast<uint8_t *>(obj));
        const uint32_t stream = draft_load_u32(reinterpret_cast<uint8_t *>(media + stream_id * 0x98));
        const uint32_t selector = draft_load_u32(r + 0x90);
        uint32_t second_half = draft_load_u32(r + 0xE8) / 2;
        uint32_t first_half = draft_load_u32(r + 0x7C);
        if (selector == 0) {
            draft_call1ret(0x800C4470, static_cast<uint32_t>(media + stream_id * 0x98));
        } else {
            if (first_half > 0x8000) {
                draft_call2(0x800C0D28, static_cast<uint32_t>(media + stream_id * 0x98),
                            draft_load_u32(r + 0x5C) + 0x4000);
                draft_call2(0x800C0D58, static_cast<uint32_t>(media + stream_id * 0x98),
                            draft_load_u32(r + 0x5C) + second_half);
            } else {
                draft_call2(0x800C0D58, static_cast<uint32_t>(media + stream_id * 0x98),
                            draft_load_u32(r + 0x5C) + second_half);
            }
            draft_call1ret(0x800C4470, static_cast<uint32_t>(media + stream_id * 0x98));
            draft_store_u32(reinterpret_cast<uint8_t *>(global_state + stream_id * 4), 2);
            draft_store_u32(r + 0x80, 1);
            draft_store_u32(r + 0x84, 1);
        }

        const uint32_t pending = draft_load_u32(reinterpret_cast<uint8_t *>(records + 0x6C + i * 4));
        if (pending && !draft_load_u32(r + 0x48)) {
            const uint32_t buffer_index = draft_load_u32(reinterpret_cast<uint8_t *>(records + 0x64 + i * 4));
            const uint32_t busy = draft_load_u32(reinterpret_cast<uint8_t *>(records + 0x4C + i * 4 + buffer_index * 4));
            if (!busy) {
                draft_store_u32(reinterpret_cast<uint8_t *>(records + 0x6C + i * 4), pending - 1);
                draft_call1ret(0x800C63D4, static_cast<uint32_t>(r));
            }
        }
        (void)stream;
    }
}

// UNVERIFIED FIRST DRAFT: func_80073A40 at 0x80073A40 (1304 bytes).
// Scrap arena special-event renderer. This draft follows the visible object
// setup and projection flow; exact stack temporaries and some vector offsets
// remain unresolved. Treat all reconstructed behavior below as provisional.
struct DraftVec3 { float x, y, z; };
struct DraftRotMatrix { uint8_t bytes[0x40]; };
struct DraftRenderObject { uint8_t bytes[0x50]; };
static void draft_set_rotation(DraftRotMatrix *m, const DraftVec3 *p, float yaw) {
    reinterpret_cast<void (*)(DraftRotMatrix *, const DraftVec3 *, float)>(0x80004408u)(m, p, yaw);
}
static void draft_matrix_from_rotation(DraftRotMatrix *out, const DraftRotMatrix *in) {
    reinterpret_cast<void (*)(DraftRotMatrix *, const DraftRotMatrix *)>(0x80003F8Cu)(out, in);
}
static void draft_normalize_matrix(DraftRotMatrix *m) {
    reinterpret_cast<void (*)(DraftRotMatrix *)>(0x800043C8u)(m);
}
static void draft_vector_transform(DraftVec3 *out, const DraftRotMatrix *m, const DraftVec3 *in) {
    reinterpret_cast<void (*)(DraftVec3 *, const DraftRotMatrix *, const DraftVec3 *)>(0x8000361Cu)(out, m, in);
}
static void draft_add_scrap_render_object(DraftRenderObject *o, const DraftRotMatrix *m) {
    reinterpret_cast<void (*)(DraftRenderObject *, const DraftRotMatrix *, void *)>(0x800B8A70u)(o, m, nullptr);
}
extern "C" void func_80073A40_Draft(uint8_t *scrap, int include_secondary) {
    alignas(16) DraftRotMatrix rotation{};
    alignas(16) DraftRotMatrix transform{};
    alignas(16) DraftRenderObject render_a{}, render_b{};
    DraftVec3 origin{};
    const uint32_t game = draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
    const uint32_t lighting = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D87Cu));
    reinterpret_cast<void (*)(uint32_t)>(0x800B5D58u)(lighting + 0x212Cu);

    const uint8_t model_index = *reinterpret_cast<volatile uint8_t *>(scrap + 0x69);
    const uint8_t *model = reinterpret_cast<const uint8_t *>(
        draft_load_u32(scrap + 0x0C) + model_index * 0x9Cu);
    const float yaw = *reinterpret_cast<const volatile float *>(model + 0x2C);
    draft_set_rotation(&rotation, &origin, yaw);
    DraftVec3 position{
        *reinterpret_cast<const volatile float *>(scrap + 0x34),
        *reinterpret_cast<const volatile float *>(scrap + 0x38),
        *reinterpret_cast<const volatile float *>(scrap + 0x3C)};
    draft_matrix_from_rotation(&transform, &rotation);
    draft_normalize_matrix(&transform);
    DraftVec3 local_center{0.0f, 0.0f, 1.0f};
    DraftVec3 projected{};
    draft_vector_transform(&projected, &transform, &local_center);
    projected.x += position.x;
    projected.y += position.y;
    projected.z += position.z;
    draft_add_scrap_render_object(&render_a, &transform);

    // The original constructs two additional rotated render transforms from
    // the object's time/progress value and trigonometric offsets. Preserve the
    // call sequence and output submission shape pending exact matrix recovery.
    if (include_secondary) {
        const float phase = *reinterpret_cast<const volatile float *>(scrap + 0x64);
        const float angle = phase / 1000.0f;
        DraftVec3 offset_a{std::sinf(angle) * 20.0f, phase / 100.0f,
                           std::cosf(angle) * 20.0f};
        DraftVec3 offset_b{-offset_a.x, offset_a.y, -offset_a.z};
        DraftVec3 world_a{position.x + offset_a.x, position.y + offset_a.y,
                          position.z + offset_a.z};
        DraftVec3 world_b{position.x + offset_b.x, position.y + offset_b.y,
                          position.z + offset_b.z};
        draft_set_rotation(&rotation, &origin, yaw);
        draft_matrix_from_rotation(&transform, &rotation);
        draft_normalize_matrix(&transform);
        draft_add_scrap_render_object(&render_b, &transform);
        draft_set_rotation(&rotation, &origin, yaw);
        draft_matrix_from_rotation(&transform, &rotation);
        draft_normalize_matrix(&transform);
        draft_add_scrap_render_object(&render_a, &transform);
        (void)world_a;
        (void)world_b;
    }
    reinterpret_cast<void (*)(uint32_t)>(0x800B5D58u)(0);
}

// UNVERIFIED FIRST DRAFT: func_80070B64 at 0x80070B64 (2140 bytes).
// Market arena fountain event update. This source captures its player proximity
// trigger, staged timer progression, sound/effect events, and player callbacks.
// A number of original object-table and position offsets remain approximate.
extern "C" void func_80070B64_Draft(uint8_t *event) {
    const uint32_t game = draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
    const uint8_t stage = *reinterpret_cast<volatile uint8_t *>(event + 0x185);
    const uint8_t mode = *reinterpret_cast<volatile uint8_t *>(event + 0x183);
    const uint32_t fps = draft_load_u32(reinterpret_cast<uint8_t *>(0x800FC960u));

    if (stage == 0 && mode == 0) {
        const uint8_t player_count = *reinterpret_cast<volatile uint8_t *>(game + 0x2D874u);
        const float center_x = 102.5f; // lbl_800F6308
        const float center_z = 105.0f; // lbl_800F630C
        const float radius_squared = 50.0f; // lbl_800F6310
        for (uint32_t i = 0; i < player_count; ++i) {
            const uintptr_t player_data = game + i * 0xB400u;
            const uintptr_t player = player_data + 0x520u;
            const float x = *reinterpret_cast<volatile float *>(player_data + 0x6BA4u);
            const float z = *reinterpret_cast<volatile float *>(player_data + 0x6B9Cu);
            const float dx = x - center_x;
            const float dz = z - center_z;
            if (dx * dx + dz * dz >= radius_squared) continue;
            *reinterpret_cast<volatile uint8_t *>(event + 0x185) = 1;
            *reinterpret_cast<volatile uint8_t *>(event + 0x184) = 2;
            *reinterpret_cast<volatile uint8_t *>(event + 0x186) = 20;
            reinterpret_cast<void (*)(uintptr_t)>(0x80073800u)(player);
            break;
        }
    }

    uint8_t &timer = *reinterpret_cast<volatile uint8_t *>(event + 0x186);
    if (*reinterpret_cast<volatile uint8_t *>(event + 0x185) == 1) {
        if (timer) --timer;
        if (!timer) {
            *reinterpret_cast<volatile uint8_t *>(event + 0x185) = 0;
            const uint8_t next = *reinterpret_cast<volatile uint8_t *>(event + 0x184);
            *reinterpret_cast<volatile uint8_t *>(event + 0x183) = next;
            if (next <= 2) {
                uint32_t lo = fps * 5, hi = fps * 10;
                if (next == 1) { lo = fps * 10; hi = fps * 15; }
                const uint32_t delay = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x80007E18u)(lo, hi);
                *reinterpret_cast<volatile uint16_t *>(event + 0x18C) = static_cast<uint16_t>(delay);
            }
        }
    }

    uint16_t cooldown = *reinterpret_cast<volatile uint16_t *>(event + 0x18C);
    if (cooldown) {
        --cooldown;
        *reinterpret_cast<volatile uint16_t *>(event + 0x18C) = cooldown;
        if (!cooldown && draft_load_u32(event + 0x168)) {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8007C274u)(
                draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D894u)),
                static_cast<uint32_t>(event + 0x16C));
        }
    }

    switch (*reinterpret_cast<volatile uint8_t *>(event + 0x0F54)) {
    case 0:
        if (!draft_load_u32(event + 0x10)) {
            uint32_t count = draft_load_u32(event + 4) + 1;
            draft_store_u32(event + 4, count);
            if (count >= draft_load_u32(event + 8)) {
                *reinterpret_cast<volatile uint8_t *>(event + 0x0F54) = 1;
                *reinterpret_cast<volatile uint8_t *>(event + 0x185) = 1;
                *reinterpret_cast<volatile uint8_t *>(event + 0x186) = 0x1E;
                *reinterpret_cast<volatile float *>(event + 0x14) = 0.0f;
                reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80071000u)(
                    draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D888u)), 30u);
            }
        }
        break;
    case 1:
        if (++*reinterpret_cast<volatile uint32_t *>(event + 4) >= 150) {
            *reinterpret_cast<volatile uint8_t *>(event + 0x0F54) = 2;
            draft_store_u32(event + 4, 0);
        }
        break;
    case 2:
        if (++*reinterpret_cast<volatile uint32_t *>(event + 4) >= fps * 15) {
            *reinterpret_cast<volatile uint8_t *>(event + 0x0F54) = 4;
            draft_store_u32(event + 4, 0);
            reinterpret_cast<void (*)(uint32_t)>(0x80071000u)(30u);
        }
        break;
    case 3:
        if (draft_load_u32(event + 4)) {
            const uint32_t count = draft_load_u32(event + 4) + 1;
            draft_store_u32(event + 4, count);
            if (count == 100 || count == 50) {
                const uint32_t player = game + 0x1E8u +
                    static_cast<uint32_t>(*reinterpret_cast<volatile uint8_t *>(event + 0x138)) * 0xB400u + 0x520u;
                reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80071A00u)(
                    player, static_cast<uint32_t>(event + 0x13C));
            }
        }
        break;
    case 4:
        if (++*reinterpret_cast<volatile uint32_t *>(event + 4) >= 260) {
            *reinterpret_cast<volatile uint8_t *>(event + 0x0F54) = 0;
            draft_store_u32(event + 4, 0);
            draft_store_u32(event + 0x164, 0);
            *reinterpret_cast<volatile uint8_t *>(event + 0x160) = 0xC7;
            *reinterpret_cast<volatile uint8_t *>(event + 0x161) = 0xC7;
            const uint32_t delay = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x80007E18u)(fps * 20, fps * 30);
            draft_store_u32(event + 8, delay);
        }
        break;
    default:
        break;
    }
}

// UNVERIFIED FIRST DRAFTS from the Lab special-event code region.
// The inventory groups this region under a 1,564-byte symbol, but assembly
// returns show multiple adjacent routines. These drafts cover the 132-byte
// asset initializer and the following 220-byte per-event setup routine only.
extern "C" void LoadAndInitialiseData__6CLabSE_Draft(uint8_t *self) {
    const uint32_t game = draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
    const uint32_t geometry_system = game + 0x1E0u;
    for (uint32_t i = 0; i < 3; ++i) {
        const uint32_t name_address = 0x800F6214u + i * 8u;
        const uint8_t geometry = static_cast<uint8_t>(reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
            0x800B6CC8u)(geometry_system, name_address));
        *reinterpret_cast<volatile uint8_t *>(self + 0x1C + i) = geometry;
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8000C318u)(
        static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self + 0x20)), 0x800F622Cu);
}

extern "C" void LabSE_SetupEvent_Draft(uint8_t *event) {
    *reinterpret_cast<volatile uint8_t *>(event + 4) = 1;
    *reinterpret_cast<volatile uint8_t *>(event + 5) = 0;
    const uint32_t now = reinterpret_cast<uint32_t (*)()>(0x8002A0F0u)();
    const uint32_t fps = draft_load_u32(reinterpret_cast<uint8_t *>(0x800FC960u));
    const uint32_t initial_delay = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x80004C18u)(
        fps * 5, fps * 10);
    draft_store_u32(event + 8, now + initial_delay);

    for (uint32_t i = 0; i < 4; ++i) {
        const uint32_t random_delay = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x80004C18u)(1, 20);
        draft_store_u32(event + 0x0C + i * 4, now + initial_delay + random_delay + 0x28);
    }
    const uint32_t count = draft_load_u32(event + 0x20);
    const uint32_t source_table = draft_load_u32(event + 0x28);
    for (uint32_t i = 0; i < count; ++i) {
        const uint32_t source_row = source_table + i * 0x20;
        draft_store_u32(event + 0x34 + i * 4, draft_load_u32(reinterpret_cast<uint8_t *>(source_row + 4)));
        draft_store_u32(event + 0x54 + i * 4, 0);
    }
}

// UNVERIFIED FIRST DRAFT: Lab trigger helper at 0x8006FBF4 (460 bytes).
// It advances timed trigger windows, checks four spatial centers, and posts
// an arena interaction for an actor when the radius test succeeds.
extern "C" void LabSE_CheckTimedTriggers_Draft(uint8_t *system, uint8_t *trigger,
                                                const DraftVec3 *offset) {
    DraftVec3 position{
        *reinterpret_cast<volatile float *>(trigger + 8) + offset->x,
        *reinterpret_cast<volatile float *>(trigger + 12) + offset->y,
        *reinterpret_cast<volatile float *>(trigger + 16) + offset->z};
    const uint32_t now = reinterpret_cast<uint32_t (*)()>(0x8002A0F0u)();
    float centers[12];
    std::memcpy(centers, reinterpret_cast<const void *>(0x800F623Cu), sizeof(centers));
    const float fixed_height = *reinterpret_cast<const volatile float *>(0x800F626Cu);
    const float radius_scale = *reinterpret_cast<const volatile float *>(0x800F6270u);
    const float radius = *reinterpret_cast<const volatile float *>(trigger + 4) * radius_scale;
    for (uint32_t i = 0; i < 4; ++i) {
        const uint32_t start = draft_load_u32(system + 0x0C + i * 4);
        if (now <= start || now >= start + 0x28) continue;
        DraftVec3 delta{position.x - centers[i * 3], fixed_height,
                        position.z - centers[i * 3 + 2]};
        const float distance = reinterpret_cast<float (*)(const DraftVec3 *)>(0x800037C0u)(&delta);
        if (distance >= radius) continue;
        const uint32_t game = draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
        const uint8_t actor_index = *reinterpret_cast<volatile uint8_t *>(trigger);
        const uintptr_t actor = game + actor_index * 0xB400u - 0xAED0u;
        reinterpret_cast<void (*)(uintptr_t)>(0x80043F08u)(actor);
    }
}

// UNVERIFIED FIRST DRAFT: Lab event update at 0x8006FDC4 (740 bytes).
extern "C" void LabSE_UpdateEvent_Draft(uint8_t *event) {
    const uint32_t now = reinterpret_cast<uint32_t (*)()>(0x8002A0F0u)();
    const uint32_t fps = draft_load_u32(reinterpret_cast<uint8_t *>(0x800FC960u));
    const uint32_t game = draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
    if (now == draft_load_u32(event + 8) &&
        !draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D89Cu))) {
        *reinterpret_cast<volatile uint8_t *>(event + 4) = 0;
        uint32_t audio = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D894u));
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8007C2F0u)(audio, 0);
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8007C2F0u)(audio, 0x0B);
    }
    uint8_t &active = *reinterpret_cast<volatile uint8_t *>(event + 4);
    uint8_t &phase = *reinterpret_cast<volatile uint8_t *>(event + 5);
    if (active == 0) {
        if (++phase > 0x28) {
            phase = 0;
            active = 1;
            const uint32_t delay = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x80004C18u)(
                fps * 8, fps * 15);
            draft_store_u32(event + 8, now + delay);
        }
    } else if (active != 1) {
        phase = 0;
    }

    // The four timer slots map to authored Lab effect positions. The effect
    // placement/parameter tables are copied directly from the DOL rodata.
    float centers[12];
    std::memcpy(centers, reinterpret_cast<const void *>(0x800F623Cu), sizeof(centers));
    const float effect_scale = *reinterpret_cast<const volatile float *>(0x800F628Cu);
    for (uint32_t i = 0; i < 4; ++i) {
        const uint32_t when = draft_load_u32(event + 0x0C + i * 4);
        if (now == when || now == when + 0x14) {
            const uint32_t audio = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D888u));
            DraftVec3 point{centers[i * 3], centers[i * 3 + 1], centers[i * 3 + 2]};
            reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, float, uint32_t,
                uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x8004DFCCu)(
                audio, 0x2B, effect_scale, i + 1, 0, 0,
                static_cast<uint32_t>(reinterpret_cast<uintptr_t>(&point)), 0, 0);
        } else if (now == when + 0x28) {
            const uint32_t retry = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(0x80004C18u)(1, 20);
            draft_store_u32(event + 0x0C + i * 4, when + retry + 0x28);
        }
    }

    const uint32_t count = draft_load_u32(event + 0x20);
    const uint32_t rows = draft_load_u32(event + 0x28);
    for (uint32_t i = 0; i < count; ++i) {
        uint8_t *row = reinterpret_cast<uint8_t *>(rows + i * 0x20);
        const uint32_t id = draft_load_u32(event + 0x34 + i * 4);
        const uint32_t manager = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D87Cu));
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800AE684u)(
            manager + 0x201Cu, reinterpret_cast<uint32_t>(row), id);
        const uint32_t current = draft_load_u32(event + 0x34 + i * 4);
        const uint32_t first = draft_load_u32(row + 4);
        const uint32_t end = draft_load_u32(row + 8);
        if (current != first) {
            const uint32_t next = current + 1;
            draft_store_u32(event + 0x34 + i * 4, next == end ? first : next);
            draft_store_u32(event + 0x54 + i * 4, 0);
        } else if (draft_load_u32(event + 0x54 + i * 4)) {
            draft_store_u32(event + 0x34 + i * 4, current + 1);
        }
    }
}

// UNVERIFIED FIRST DRAFT: Skyscraper arena data loader at 0x80075CB4.
// This translates the opening asset/geometry setup through its return at
// 0x80075E6C (440 bytes). The inventory's 2,680-byte span includes adjacent
// code after this return, whose function boundary remains unclear.
extern "C" void LoadAndInitialiseData__13CSkyscraperSE_Draft(uint8_t *self) {
    const uint32_t game = draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
    const uint32_t geometry = game + 0x1E0u;
    auto lookup = [geometry](uint32_t name) -> uint8_t {
        return static_cast<uint8_t>(reinterpret_cast<uint32_t (*)(uint32_t, uint32_t)>(
            0x800B6CC8u)(geometry, name));
    };

    const uint8_t lead = lookup(0x800F669Cu);
    *reinterpret_cast<volatile uint8_t *>(self + 4) = lead;
    const uint32_t players = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x1E8u));
    const float lead_angle = *reinterpret_cast<volatile float *>(players + lead * 0x9Cu + 0x2Cu);
    *reinterpret_cast<volatile float *>(self + 8) = lead_angle;
    const uint32_t names[] = {0x800F66A4u, 0x800F66ACu, 0x800F66B4u,
                              0x800F66BCu, 0x800F66C4u, 0x800F66CCu};
    for (uint32_t i = 0; i < 6; ++i)
        *reinterpret_cast<volatile uint8_t *>(self + 0x10 + i) = lookup(names[i]);

    const uint32_t environment = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x4F4u));
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80079E4Cu)(
        static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self + 0x18)), environment);

    const uint8_t source_model = lookup(0x800F66D4u);
    const uint8_t *source = reinterpret_cast<const uint8_t *>(players + source_model * 0x9Cu);
    for (uint32_t i = 0; i < 0x18; ++i) {
        std::memcpy(self + 0x0BBC + i * 0xC8, source + i * 0x9C, 0x9C);
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8000C318u)(
        static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self + 0x1E8C)), 0x800F66DCu);
    draft_store_u32(self + 0x0B9C, 1);
}

// UNVERIFIED FIRST DRAFT: Skyscraper piece renderer at 0x80076A08.
// The function itself ends at 0x80076DC8 (960 bytes); the inventory's larger
// 2,496-byte span includes adjacent code. The assembly builds a per-piece
// transform from two sets of authored vectors, applies a Y rotation and
// scale, fades the object's alpha in its alternate state, and submits it to
// the render list. Several rodata constants and the meaning of the two
// per-piece state words remain inferred from use, so this is deliberately not
// assigned verified or matching credit.
static float draft_load_f32(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}
static float draft_load_f32(const uint8_t *address) {
    return *reinterpret_cast<const volatile float *>(address);
}

extern "C" void Skyscraper_RenderPiece_Draft(uint8_t *self, uint32_t index) {
    const uint32_t stride = index * 0xC8u;
    const uint32_t piece = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self)) + stride;
    if (draft_load_u32(self + 0xC58u + stride) == 0) return;

    uint8_t *matrix = reinterpret_cast<uint8_t *>(piece + 0xBBcu);
    const uint8_t frame = *reinterpret_cast<volatile uint8_t *>(piece + 0xC60u);
    if (draft_load_u32(self + 0xC5Cu + stride) == 0) {
        const float one = draft_load_f32(0x800F6764u);
        const float zero = draft_load_f32(0x800F6768u);
        float x, y, z;
        if (frame <= 6) {
            const float t = (float(frame) - draft_load_f32(0x800F6758u)) /
                            draft_load_f32(0x800F6760u);
            const float inv = one - t;
            x = std::fma(draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC64u + stride)), inv,
                         draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC70u + stride)) * t);
            y = std::fma(draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC68u + stride)), inv,
                         draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC74u + stride)) * t);
            z = std::fma(draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC6Cu + stride)), inv,
                         draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC78u + stride)) * t);
        } else {
            x = draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC70u + stride));
            y = draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC74u + stride));
            z = draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC78u + stride));
        }

        // Start from the authored matrix template. Its repeated constants are
        // retained as raw DOL loads because their semantic names are unknown.
        for (uint32_t off : {0x10u, 0x24u, 0x38u, 0x4Cu})
            *reinterpret_cast<volatile float *>(matrix + off) = one;
        for (uint32_t off : {0x14u, 0x18u, 0x1Cu, 0x20u, 0x28u, 0x2Cu,
                             0x30u, 0x34u})
            *reinterpret_cast<volatile float *>(matrix + off) = zero;
        *reinterpret_cast<volatile float *>(matrix + 0x40u) = x;
        *reinterpret_cast<volatile float *>(matrix + 0x44u) = y;
        *reinterpret_cast<volatile float *>(matrix + 0x48u) = z;

        const uint16_t angle = *reinterpret_cast<volatile uint16_t *>(piece + 0xC7Cu);
        const uint32_t sine_table = 0x800FB660u + 0x5A0u;
        const float sine = draft_load_f32(sine_table + uint32_t(angle) * 4u) *
                           draft_load_f32(0x800F676Cu);
        const float cosine = draft_load_f32(0x800FB660u + uint32_t(angle) * 4u) *
                             draft_load_f32(0x800F676Cu);
        const uint32_t source_matrix = draft_load_u32(matrix);
        const float scale = draft_load_f32(source_matrix + 0x2Cu) *
                            draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC80u + stride));
        *reinterpret_cast<volatile float *>(matrix + 0x10u) = cosine * scale;
        *reinterpret_cast<volatile float *>(matrix + 0x38u) = cosine * scale;
        *reinterpret_cast<volatile float *>(matrix + 0x18u) = sine * scale;
        *reinterpret_cast<volatile float *>(matrix + 0x30u) = -sine * scale;

        const float frame_scale = frame <= 1
            ? std::fma(float(frame), draft_load_f32(0x800F6770u), draft_load_f32(0x800F6774u))
            : draft_load_f32(0x800F6778u);
        *reinterpret_cast<volatile float *>(self + 0xBE0u + stride) = x * frame_scale;
    } else {
        // The alternate path copies the final authored translation and uses
        // frame/fps to derive an alpha value before rendering.
        *reinterpret_cast<volatile float *>(matrix + 0x40u) =
            draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC70u + stride));
        *reinterpret_cast<volatile float *>(matrix + 0x44u) =
            draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC74u + stride));
        *reinterpret_cast<volatile float *>(matrix + 0x48u) =
            draft_load_f32(reinterpret_cast<uint32_t>(self + 0xC78u + stride));
        const uint32_t fps = draft_load_u32(reinterpret_cast<uint8_t *>(0x800FC960u));
        if (frame < fps / 2u) {
            const float remaining = float(fps / 2u - frame);
            const float alpha = (remaining * draft_load_f32(0x800F6788u)) / float(fps);
            const uint32_t game = draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
            reinterpret_cast<void (*)(uint32_t, uint32_t, uint8_t)>(0x800B1F58u)(
                game + 0x1E0u, piece + 0xBBcu, static_cast<uint8_t>(alpha));
        }
    }

    const uint32_t game = draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B8B68u)(game + 0x1E0u, piece + 0xBBcu);
}

// UNVERIFIED PARTIAL DRAFT: Skyscraper event update at 0x80076DCC.
// This function returns at 0x800773C4 (1,528 bytes). The state/camera
// transitions and the major animation/geometry/audio passes are transcribed
// from the assembly. The ground-shadow helper's full output semantics and
// floating-point details remain approximate.
extern "C" void Skyscraper_UpdateEvent_Draft(uint8_t *self) {
    const uint32_t game = draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
    const uint32_t global_event_gate = draft_load_u32(
        reinterpret_cast<uint8_t *>(game + 0x2D89Cu));
    if (global_event_gate != 0) {
        draft_store_u32(self + 0xB98u, draft_load_u32(self + 0xB98u) + 1u);
    }

    reinterpret_cast<void (*)(uint32_t)>(0x80076880u)(
        static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self)));

    uint8_t &state = *reinterpret_cast<volatile uint8_t *>(self + 0xB96u);
    uint32_t counter = draft_load_u32(self + 0xB98u);
    const uint32_t fps = draft_load_u32(reinterpret_cast<uint8_t *>(0x800FC960u));
    if (state == 0) {
        if (counter != 0 && --counter == 0) {
            state = 1;
            *reinterpret_cast<volatile uint16_t *>(self + 0xB94u) = 0;
            draft_store_u32(self + 0xB98u, 0);
            uint8_t &first_camera_point = *reinterpret_cast<volatile uint8_t *>(self + 0xBB8u);
            uint8_t &second_camera_point = *reinterpret_cast<volatile uint8_t *>(self + 0xBB9u);
            uint32_t camera = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D878u));
            if (first_camera_point == 0xC7u) {
                first_camera_point = static_cast<uint8_t>(reinterpret_cast<uint32_t (*)(
                    uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x8002B2E8u)(
                    camera, reinterpret_cast<uint32_t>(self + 0xBA0u),
                    reinterpret_cast<uint32_t>(self + 0xBA0u), 1u, 0u));
            }
            if (second_camera_point == 0xC7u) {
                second_camera_point = static_cast<uint8_t>(reinterpret_cast<uint32_t (*)(
                    uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x8002B2E8u)(
                    camera, reinterpret_cast<uint32_t>(self + 0xBACu),
                    reinterpret_cast<uint32_t>(self + 0xBACu), 1u, 0u));
            }
        } else if (counter != 0) {
            draft_store_u32(self + 0xB98u, counter);
        }
    } else if (state == 1) {
        state = 2;
        draft_store_u32(self + 0xB98u, 0);
        *reinterpret_cast<volatile float *>(self + 0x0Cu) = draft_load_f32(0x800F678Cu);
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(
            0x8007A30Cu)(reinterpret_cast<uint32_t>(self + 0x18u), 0u,
                         reinterpret_cast<uint32_t>(self + 0xB6Cu),
                         reinterpret_cast<uint32_t>(self + 0xB54u),
                         reinterpret_cast<uint32_t>(self + 0xB60u));
    } else if (state == 2) {
        counter += 1;
        draft_store_u32(self + 0xB98u, counter);
        const int32_t moving = reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t,
                                                            uint32_t, uint32_t)>(0x8007A3D8u)(
            reinterpret_cast<uint32_t>(self + 0x18u),
            reinterpret_cast<uint32_t>(self + 0xB6Cu),
            reinterpret_cast<uint32_t>(self + 0xB54u),
            reinterpret_cast<uint32_t>(self + 0xB60u), 0u);
        if (moving == 0) {
            state = 4;
            draft_store_u32(self + 0xB98u, uint32_t(fps) + 3u);
            reinterpret_cast<void (*)(uint32_t)>(0x80076950u)(
                static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self)));
            const uint32_t camera = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D878u));
            const uint8_t first = *reinterpret_cast<volatile uint8_t *>(self + 0xBB8u);
            const uint8_t second = *reinterpret_cast<volatile uint8_t *>(self + 0xBB9u);
            reinterpret_cast<void (*)(uint32_t, uint8_t)>(0x8002B37Cu)(camera, first);
            reinterpret_cast<void (*)(uint32_t, uint8_t)>(0x8002B37Cu)(camera, second);
            *reinterpret_cast<volatile uint8_t *>(self + 0xBB8u) = 0xC7u;
            *reinterpret_cast<volatile uint8_t *>(self + 0xBB9u) = 0xC7u;
        }
    } else if (state == 4) {
        if (counter != 0) --counter;
        draft_store_u32(self + 0xB98u, counter);
        if (counter == 0) {
            draft_store_u32(self + 0xB9Cu, 0);
            const uint32_t vtable = draft_load_u32(self);
            const int16_t callback_offset = *reinterpret_cast<volatile int16_t *>(
                reinterpret_cast<uint8_t *>(vtable + 0x18u));
            const uint32_t callback = draft_load_u32(reinterpret_cast<uint8_t *>(vtable + 0x1Cu));
            reinterpret_cast<void (*)(uint32_t)>(callback)(
                static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self) + callback_offset));
        }
    }

    if (state == 2) {
        const double step = *reinterpret_cast<volatile double *>(0x800F6798u);
        *reinterpret_cast<volatile float *>(self + 0x0Cu) =
            float(*reinterpret_cast<volatile float *>(self + 0x0Cu) + step);
        const float side_scale = (draft_load_f32(0x800F67A0u) -
                                  draft_load_f32(reinterpret_cast<uint32_t>(self + 0xB5Cu))) /
                                 draft_load_f32(0x800F67A4u);
        DraftVec3 rotation={side_scale, *reinterpret_cast<volatile float *>(self + 0x0Cu), side_scale};
        const uint32_t rot_matrix = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self + 0xB70u));
        reinterpret_cast<void (*)(uint32_t, DraftVec3 *, float)>(0x800045B8u)(
            rot_matrix, &rotation, *reinterpret_cast<volatile float *>(self + 8u));
        const uint32_t players = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x1E8u));
        const uint8_t actor = *reinterpret_cast<volatile uint8_t *>(self + 4u);
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80003E88u)(
            players + uint32_t(actor) * 0x9Cu + 0x10u, rot_matrix);

        const double lower = *reinterpret_cast<volatile double *>(0x800F67A8u);
        const double upper = *reinterpret_cast<volatile double *>(0x800F67B0u);
        const float phase = *reinterpret_cast<volatile float *>(self + 0xB6Cu);
        if (double(phase) > lower && double(phase) < upper && counter != 0x177u &&
            counter % 15u == 0u) {
            DraftVec3 local={};
            const float arc = draft_load_f32(0x800F67B8u);
            reinterpret_cast<void (*)(DraftVec3 *, uint32_t, DraftVec3 *, float)>(0x800773C8u)(
                &local, static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self)),
                reinterpret_cast<DraftVec3 *>(self + 8u), arc);
            DraftVec3 world={
                *reinterpret_cast<volatile float *>(self + 0xB54u) + local.x,
                *reinterpret_cast<volatile float *>(self + 0xB58u) + local.y,
                *reinterpret_cast<volatile float *>(self + 0xB5Cu) + local.z};
            DraftVec3 ground=world;
            float ground_y=world.y;
            const uint32_t collision_list=draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D87Cu));
            if (reinterpret_cast<int32_t (*)(uint32_t, DraftVec3 *, DraftVec3 *, float *)>(0x80079900u)(
                    collision_list + 0x2228u, &world, &ground, &ground_y)) {
                if (counter >= 360u && counter <= 389u) ground.y=draft_load_f32(0x800F678Cu);
                reinterpret_cast<void (*)(uint32_t, DraftVec3 *, DraftVec3 *)>(0x8007672Cu)(
                    static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self)), &ground, &world);
            }
            uint16_t angle=*reinterpret_cast<volatile uint16_t *>(self + 0xB94u);
            angle=uint16_t(angle+0x17u);
            *reinterpret_cast<volatile uint16_t *>(self + 0xB94u)=angle>0x167u
                ? uint16_t(counter%15u) : angle;
        }
    }

    if (state == 4) {
        const double bias=*reinterpret_cast<volatile double *>(0x800F67C0u);
        const float factor=draft_load_f32(0x800F67C8u);
        const uint8_t alpha=uint8_t(int((double(counter)-bias)*factor/double(fps)));
        const uint32_t players=draft_load_u32(reinterpret_cast<uint8_t *>(game+0x1E8u));
        for (uint32_t i=0;i<6;++i) {
            const uint8_t actor=*reinterpret_cast<volatile uint8_t *>(self+0x10u+i);
            reinterpret_cast<void (*)(uint32_t,uint32_t,uint8_t)>(0x800B1F58u)(
                game+0x1E0u,players+uint32_t(actor)*0x9Cu,alpha);
        }
    }

    // Per-piece geometry animation records use a 0x20-byte descriptor.
    // Keep frame IDs and countdown bytes in their observed object arrays.
    const uint32_t row_count=draft_load_u32(self+0x1E8Cu);
    const uint32_t rows=draft_load_u32(self+0x1E94u);
    const uint32_t manager=draft_load_u32(reinterpret_cast<uint8_t *>(game+0x2D87Cu));
    for(uint32_t i=0;i<row_count;++i) {
        uint8_t *row=reinterpret_cast<uint8_t *>(rows+i*0x20u);
        uint32_t &frame=*reinterpret_cast<volatile uint32_t *>(self+0x1EA0u+i*4u);
        uint8_t &delay=*reinterpret_cast<volatile uint8_t *>(self+0x1EA8u+i);
        const uint32_t end=draft_load_u32(row+8u);
        reinterpret_cast<void (*)(uint32_t,uint32_t,uint32_t)>(0x800AE684u)(
            manager+0x201Cu,static_cast<uint32_t>(reinterpret_cast<uintptr_t>(row)),frame);
        if(frame==end-2u) delay=0;
        if(frame==end-1u) {
            ++delay;
            const uint8_t threshold=*reinterpret_cast<volatile uint8_t *>(self+0x1EAAu+i);
            if(delay==threshold) {
                frame=draft_load_u32(row+4u);
                *reinterpret_cast<volatile uint8_t *>(self+0x1EAAu+i)=0x3Cu;
            }
        } else {
            ++frame;
        }
    }

    for(uint32_t i=0;i<2;++i) {
        const uint32_t frame=draft_load_u32(self+0x1EA0u+i*4u);
        const uint32_t sound=(frame==0x0Fu)?0x10u:(frame==0x4Bu)?0x11u:0u;
        if(sound) {
            uint8_t event[16]={};
            const uint32_t audio=draft_load_u32(reinterpret_cast<uint8_t *>(game+0x2D894u));
            reinterpret_cast<void (*)(uint32_t,uint32_t,uint32_t)>(0x8007B7F4u)(
                static_cast<uint32_t>(reinterpret_cast<uintptr_t>(event)),audio,sound);
            reinterpret_cast<void (*)(uint32_t)>(0x8007C2F0u)(
                static_cast<uint32_t>(reinterpret_cast<uintptr_t>(event)));
        }
    }
}

// UNVERIFIED FIRST DRAFT: BAD animation-data reader at 0x800AE274.
// It expects a 16-byte GAD\x03 header, allocates/copies the variable record
// block, rebases selected relative pointers, then creates 0x120-byte runtime
// descriptors for records whose +4 sentinel is -1. Field labels below remain
// provisional; the routine is not verified or instruction-matching.
using DraftBadRead = int32_t (*)(void *, uint32_t);
static void *DraftPsrMalloc(uint32_t size, uint32_t alignment, uint32_t tag) {
    return reinterpret_cast<void *(*)(uint32_t, uint32_t, uint32_t)>(0x800B9E80u)(
        size, alignment, tag);
}

extern "C" void ReadBadAnimationData_Draft(uint32_t *out, DraftBadRead read,
                                             uint32_t allocation_tag) {
    uint32_t header[4] = {};
    if (!out || !read || !read(header, 0x10u)) return;
    constexpr uint32_t kMagic = 0x47414403u;
    if (header[0] != kMagic) {
        // The original reports expected and actual magic, then zeroes 0x14 bytes.
        std::memset(out, 0, 0x14u);
        return;
    }

    const uint32_t count = header[1];
    const uint32_t block_bytes = header[3];
    uint8_t *block = static_cast<uint8_t *>(DraftPsrMalloc(block_bytes, 0x10u, allocation_tag));
    if (!block) return;
    if (!read(block, block_bytes)) return;

    out[0] = count;
    out[1] = header[2];
    out[2] = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(block));
    out[3] = out[2];
    out[4] = out[2] + count * 0x20u;

    auto records = reinterpret_cast<uint32_t *>(block);
    for (uint32_t i = 0; i < count; ++i) {
        uint8_t *entry = block + i * 0x20u;
        // Three pointer/offset pairs are rebased only when their associated
        // pointer fields are nonzero. These offsets are copied from the loop
        // stride and stores in 0x800AE3D0..0x800AE404.
        for (uint32_t pair = 0; pair < 3; ++pair) {
            const uint32_t relative_a = *reinterpret_cast<uint32_t *>(entry + 0x18u + pair * 8u);
            const uint32_t relative_b = *reinterpret_cast<uint32_t *>(entry + 0x30u + pair * 8u);
            if (relative_a != 0) {
                *reinterpret_cast<uint32_t *>(entry + 0x14u + pair * 8u) +=
                    static_cast<uint32_t>(reinterpret_cast<uintptr_t>(entry));
            }
            if (relative_b != 0) {
                *reinterpret_cast<uint32_t *>(entry + 0x2Cu + pair * 8u) +=
                    static_cast<uint32_t>(reinterpret_cast<uintptr_t>(entry));
            }
        }

        if (*reinterpret_cast<uint32_t *>(entry + 4u) != 0xFFFFFFFFu) {
            const uint32_t existing = *reinterpret_cast<uint32_t *>(entry + 0x1Cu);
            *reinterpret_cast<uint32_t *>(entry + 0x1Cu) =
                static_cast<uint32_t>(reinterpret_cast<uintptr_t>(block)) + existing;
            continue;
        }

        const uint32_t runtime_size = 0x120u;
        uint8_t *runtime = static_cast<uint8_t *>(DraftPsrMalloc(runtime_size, 0x10u, allocation_tag));
        *reinterpret_cast<uint32_t *>(entry + 0x1Cu) =
            static_cast<uint32_t>(reinterpret_cast<uintptr_t>(runtime));
        if (!runtime) continue;

        *reinterpret_cast<uint32_t *>(runtime + 0x00u) = *reinterpret_cast<uint32_t *>(entry + 4u);
        *reinterpret_cast<uint32_t *>(runtime + 0x04u) = *reinterpret_cast<uint32_t *>(entry + 0x00u);
        *reinterpret_cast<uint32_t *>(runtime + 0x08u) = *reinterpret_cast<uint32_t *>(entry + 8u);
        *reinterpret_cast<uint32_t *>(runtime + 0x0Cu) = i;
        *reinterpret_cast<uint32_t *>(runtime + 0x10u) = records[i * 8u];
        *reinterpret_cast<uint32_t *>(runtime + 0x14u) = i;
        *reinterpret_cast<uint32_t *>(runtime + 0x18u) = *reinterpret_cast<uint32_t *>(entry + 0x10u);
        *reinterpret_cast<uint32_t *>(runtime + 0x2Cu) = 1;

        // Wire the three channel descriptors to source data and runtime
        // accumulators. The original initializes these as two four-element
        // pointer tables in the 0x120-byte descriptor.
        for (uint32_t channel = 0; channel < 3; ++channel) {
            *reinterpret_cast<uint32_t *>(runtime + 0x20u + channel * 4u) = 0;
            *reinterpret_cast<uint32_t *>(runtime + 0x3Cu + channel * 4u) = 0;
            *reinterpret_cast<uint32_t *>(runtime + 0x4Cu + channel * 4u) =
                static_cast<uint32_t>(reinterpret_cast<uintptr_t>(entry + 0x14u + channel * 8u));
            *reinterpret_cast<uint32_t *>(runtime + 0x60u + channel * 4u) =
                static_cast<uint32_t>(reinterpret_cast<uintptr_t>(entry + 0x2Cu + channel * 8u));
        }
        *reinterpret_cast<uint32_t *>(runtime + 0xF0u) =
            static_cast<uint32_t>(reinterpret_cast<uintptr_t>(entry + 0x60u));
        *reinterpret_cast<uint32_t *>(runtime + 0xF4u) = 0;
        *reinterpret_cast<uint32_t *>(runtime + 0xF8u) = 0;
        *reinterpret_cast<uint32_t *>(runtime + 0xFCu) = 0;
        *reinterpret_cast<float *>(runtime + 0x60u) = *reinterpret_cast<float *>(entry + 0x44u);
        *reinterpret_cast<float *>(runtime + 0x64u) = *reinterpret_cast<float *>(entry + 0x48u);
        *reinterpret_cast<float *>(runtime + 0x68u) = *reinterpret_cast<float *>(entry + 0x4Cu);
        *reinterpret_cast<float *>(runtime + 0x6Cu) = 0.0f;
        *reinterpret_cast<uint32_t *>(runtime + 0x58u) = std::max(
            *reinterpret_cast<uint32_t *>(runtime + 0x00u),
            *reinterpret_cast<uint32_t *>(runtime + 0x04u));
        *reinterpret_cast<float *>(runtime + 0x100u) = *reinterpret_cast<float *>(entry + 0x50u);
        *reinterpret_cast<float *>(runtime + 0x104u) = *reinterpret_cast<float *>(entry + 0x54u);
        *reinterpret_cast<float *>(runtime + 0x108u) = *reinterpret_cast<float *>(entry + 0x58u);
        *reinterpret_cast<float *>(runtime + 0x10Cu) = 0.0f;
        *reinterpret_cast<float *>(runtime + 0x110u) = *reinterpret_cast<float *>(entry + 0x10u);
        *reinterpret_cast<float *>(runtime + 0x114u) = *reinterpret_cast<float *>(entry + 0x14u);
        *reinterpret_cast<float *>(runtime + 0x118u) = *reinterpret_cast<float *>(entry + 0x18u);
    }

    // A final pass rebases the runtime pointer of each trailing record.
    for (uint32_t i = 0; i < header[2]; ++i) {
        uint8_t *entry = reinterpret_cast<uint8_t *>(out[4]) + i * 0x20u;
        *reinterpret_cast<uint32_t *>(entry + 0x1Cu) += out[2];
    }
}

// UNVERIFIED FIRST DRAFT: character animation block reader at 0x800AEE90.
// This operates on a callback-backed stream and constructs the character
// animation tables. Header/record field names and several count units are
// still inferred; this source is a decompilation draft only.
extern "C" int32_t ReadCharacterAnimationBlock_Draft(uint8_t *self,
                                                       DraftBadRead read,
                                                       uint32_t allocation_tag) {
    if (!self || !read) return 0;
    *reinterpret_cast<uint16_t *>(self + 0x30u) = 0;
    *reinterpret_cast<uint16_t *>(self + 0x32u) = 0;
    *reinterpret_cast<uint32_t *>(self + 0x34u) = 0;
    *reinterpret_cast<uint32_t *>(self + 0x38u) = 0;
    for (uint32_t i=0;i<0x80u;++i) {
        reinterpret_cast<void (*)(uint32_t)>(0x800B7B1Cu)(
            static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self+0x3Cu+i*0x40u)));
    }
    *reinterpret_cast<uint32_t *>(self+0x2040u)=0;

    uint32_t parse_state[3]={};
    reinterpret_cast<void (*)(uint32_t,DraftBadRead,uint32_t,uint32_t *)>(0x800B2958u)(
        static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self)),read,allocation_tag,parse_state);
    if (parse_state[1]==0xFFFFFFFFu) return 0;

    uint8_t header[16]={};
    if (!read(header,0x10u)) return 0;
    const uint16_t frame_count=*reinterpret_cast<uint16_t *>(header);
    const uint16_t channel_count=*reinterpret_cast<uint16_t *>(header+2u);
    const uint32_t source_begin=*reinterpret_cast<uint32_t *>(header+4u);
    const uint32_t source_end=*reinterpret_cast<uint32_t *>(header+8u);
    uint32_t source_bytes=source_end-source_begin;
    *reinterpret_cast<uint16_t *>(self+0x30u)=frame_count;
    *reinterpret_cast<uint16_t *>(self+0x32u)=channel_count;
    *reinterpret_cast<uint8_t **>(self+0x34u)=static_cast<uint8_t *>(
        DraftPsrMalloc(source_bytes,0x20u,allocation_tag));
    uint8_t *source=*reinterpret_cast<uint8_t **>(self+0x34u);
    if (!source || !read(source,source_bytes)) return 0;

    const uint32_t channel_bytes=uint32_t(channel_count)*0x10u;
    *reinterpret_cast<uint8_t **>(self+0x38u)=static_cast<uint8_t *>(
        DraftPsrMalloc(channel_bytes,0x20u,allocation_tag));
    uint8_t *channels=*reinterpret_cast<uint8_t **>(self+0x38u);
    if (channel_bytes && (!channels || !read(channels,channel_bytes))) return 0;

    uint32_t sparse_count=0;
    for (uint32_t i=0;i<channel_count;++i) {
        uint8_t *record=channels+i*0x10u;
        sparse_count+=*reinterpret_cast<uint16_t *>(record+4u);
    }
    uint32_t curve_bytes=0;
    for (uint32_t i=0;i<channel_count;++i) {
        const uint16_t keys=*reinterpret_cast<uint16_t *>(channels+i*0x10u+2u);
        curve_bytes+=uint32_t(keys)*0x20u;
        curve_bytes+=uint32_t(keys)*uint32_t(frame_count)*0x0Eu;
    }
    const uint32_t total_curve_bytes=sparse_count+curve_bytes;
    uint8_t *curves=static_cast<uint8_t *>(DraftPsrMalloc(total_curve_bytes,0x10u,allocation_tag));
    if (total_curve_bytes && (!curves || !read(curves,total_curve_bytes))) return 0;

    uint32_t relocated_cursor=0;
    for (uint32_t i=0;i<channel_count;++i) {
        uint8_t *record=channels+i*0x10u;
        const uint16_t keys=*reinterpret_cast<uint16_t *>(record+2u);
        for (uint32_t field : {8u,12u}) {
            uint32_t &offset=*reinterpret_cast<uint32_t *>(record+field);
            offset=uint32_t(reinterpret_cast<uintptr_t>(curves))+(offset-uint32_t(reinterpret_cast<uintptr_t>(source)));
        }
        const uint32_t n=*reinterpret_cast<uint16_t *>(record+2u);
        for (uint32_t key=0;key<n;++key) {
            uint32_t *nested=reinterpret_cast<uint32_t *>(*reinterpret_cast<uint32_t *>(record+8u)+key*0x20u);
            nested[0]=uint32_t(reinterpret_cast<uintptr_t>(curves))+
                      (nested[0]-uint32_t(reinterpret_cast<uintptr_t>(source)));
        }
        relocated_cursor+=uint32_t(keys)*0x20u;
    }
    (void)relocated_cursor;

    *reinterpret_cast<uint16_t *>(self+0x203Cu)=0;
    *reinterpret_cast<uint32_t *>(self+0x2040u)=0;
    reinterpret_cast<void (*)(uint32_t)>(0x800AEA60u)(
        static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self)));
    if (parse_state[0]&8u) {
        const uint32_t aligned=(reinterpret_cast<uintptr_t>(curves)+3u)&~uintptr_t(3u);
        const uint32_t padding=uint32_t(aligned-reinterpret_cast<uintptr_t>(curves));
        if (padding) read(reinterpret_cast<void *>(aligned),padding);
        reinterpret_cast<void (*)(uint32_t,DraftBadRead,uint32_t)>(0x800BBB18u)(
            static_cast<uint32_t>(reinterpret_cast<uintptr_t>(self)),read,allocation_tag);
    }
    return 0;
}

// UNVERIFIED FIRST DRAFT: func_80078F90 at 0x80078F90 (1,624-byte
// inventory span). This is the Wild West special-event render/update pass.
// Object ownership, several actor-table indices, and the camera-facing matrix
// path are still inferred from raw offsets and call-site setup.
extern "C" void WildWest_RenderUpdate_Draft(uint8_t *self) {
    const uint32_t game = draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
    const uint8_t state = self[0xC4u];
    const uint32_t player_table = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x1E8u));
    const uint32_t camera = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D878u));
    const uint32_t object_system = game + 0x1E0u;
    const uint32_t scalar_table = 0x800FB660u;
    const uint32_t cosine_table = scalar_table + 0x5A0u;

    // During event state 2, draw the two player-associated Wild West objects
    // for each of the two participating player slots.
    if (state == 2u) {
        for (uint32_t lane = 1; lane != 3; ++lane) {
            const uint8_t slot_a = self[0x40u + lane];
            const uint8_t slot_b = self[0x43u + lane];
            const uint32_t player_a = draft_load_u32(reinterpret_cast<uint8_t *>(
                player_table + uint32_t(slot_a) * 0x9Cu));
            const uint32_t player_b = draft_load_u32(reinterpret_cast<uint8_t *>(
                player_table + uint32_t(slot_b) * 0x9Cu));
            const float player_scale = draft_load_f32(player_a + 0x2Cu);
            const float lane_scale = draft_load_f32(cosine_table +
                draft_load_u32(self + 0xC3Cu) * 4u) * player_scale;

            // The event's paired models follow player positions and inherit
            // the actor scale. Their renderer records are modified in place.
            const uint32_t model_a = player_table + uint32_t(slot_a) * 0x9Cu;
            const uint32_t model_b = player_table + uint32_t(slot_b) * 0x9Cu;
            *reinterpret_cast<volatile float *>(model_a + 0x10u) = lane_scale;
            *reinterpret_cast<volatile float *>(model_a + 0x18u) =
                -draft_load_f32(scalar_table + draft_load_u32(self + 0xC3Cu) * 4u) * player_scale;
            *reinterpret_cast<volatile float *>(model_a + 0x30u) = lane_scale;
            *reinterpret_cast<volatile float *>(model_a + 0x40u) =
                draft_load_f32(self + 0xC08u) + draft_load_f32(self + 0xC20u);
            *reinterpret_cast<volatile float *>(model_a + 0x44u) = draft_load_f32(self + 0xC0Cu);
            *reinterpret_cast<volatile float *>(model_a + 0x48u) =
                draft_load_f32(self + 0xC10u) + draft_load_f32(self + 0xC28u);
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B8B68u)(object_system, model_a);

            const float paired_scale = draft_load_f32(cosine_table +
                draft_load_u32(self + 0xC40u) * 4u) * draft_load_f32(player_b + 0x2Cu);
            *reinterpret_cast<volatile float *>(model_b + 0x10u) = paired_scale;
            *reinterpret_cast<volatile float *>(model_b + 0x18u) = -lane_scale;
            *reinterpret_cast<volatile float *>(model_b + 0x30u) = paired_scale;
            *reinterpret_cast<volatile float *>(model_b + 0x40u) =
                draft_load_f32(self + 0xC08u) + draft_load_f32(self + 0xC20u);
            *reinterpret_cast<volatile float *>(model_b + 0x44u) = draft_load_f32(self + 0xC0Cu);
            *reinterpret_cast<volatile float *>(model_b + 0x48u) =
                draft_load_f32(self + 0xC10u) + draft_load_f32(self + 0xC28u);
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B8B68u)(object_system, model_b);
        }

        // Five authored fragments carry independent angular/scale values.
        // Their transform writes and source table indices follow the assembly;
        // the semantic names of these records have not been recovered.
        for (uint32_t fragment = 0; fragment < 5u; ++fragment) {
            const uint32_t record = reinterpret_cast<uint32_t>(self) + 0xC60u + fragment * 0x14u;
            const uint16_t angle_x = *reinterpret_cast<volatile uint16_t *>(record + 4u);
            const uint16_t angle_z = *reinterpret_cast<volatile uint16_t *>(record + 8u);
            const uint16_t angle_y = *reinterpret_cast<volatile uint16_t *>(record + 10u);
            const uint8_t owner = *reinterpret_cast<volatile uint8_t *>(record + 14u);
            const uint32_t model = player_table + uint32_t(owner) * 0x9Cu;
            const float scale = draft_load_f32(model + 0x2Cu);
            const float sx = draft_load_f32(cosine_table + uint32_t(angle_x) * 4u);
            const float cx = draft_load_f32(scalar_table + uint32_t(angle_x) * 4u);
            const float sy = draft_load_f32(cosine_table + uint32_t(angle_y) * 4u);
            const float cy = draft_load_f32(scalar_table + uint32_t(angle_y) * 4u);
            const float sz = draft_load_f32(cosine_table + uint32_t(angle_z) * 4u);
            const float cz = draft_load_f32(scalar_table + uint32_t(angle_z) * 4u);
            *reinterpret_cast<volatile float *>(model + 0x10u) = sx * sy * scale;
            *reinterpret_cast<volatile float *>(model + 0x14u) = -cx * sy * scale;
            *reinterpret_cast<volatile float *>(model + 0x18u) = -sz * cy * scale;
            *reinterpret_cast<volatile float *>(model + 0x20u) = cx * scale;
            *reinterpret_cast<volatile float *>(model + 0x24u) = cy * scale;
            *reinterpret_cast<volatile float *>(model + 0x28u) = cz * scale;
            *reinterpret_cast<volatile float *>(model + 0x30u) = sx * scale;
            *reinterpret_cast<volatile float *>(model + 0x34u) = -cx * cz * scale;
            *reinterpret_cast<volatile float *>(model + 0x38u) = sy * scale;
            *reinterpret_cast<volatile float *>(model + 0x40u) = draft_load_f32(self + 0xC08u);
            *reinterpret_cast<volatile float *>(model + 0x44u) = draft_load_f32(self + 0xC0Cu);
            *reinterpret_cast<volatile float *>(model + 0x48u) = draft_load_f32(self + 0xC10u);
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B8B68u)(object_system, model);
        }
    }

    // The central target appears during the intro/active event window. Its
    // orientation is derived from camera-to-player direction and two cross
    // products; this draft leaves the original vector ABI as raw service calls.
    const float progress = draft_load_f32(self + 0xC38u);
    const bool draw_target = state == 1u ||
        (state == 2u && progress > draft_load_f32(0x800F6984u));
    if (draw_target) {
        const uint8_t slot = self[0x48u];
        const uint32_t player = player_table + uint32_t(slot) * 0x9Cu;
        DraftVec3 toward={
            draft_load_f32(camera + 0x2F8u) - draft_load_f32(camera + 0x2ECu),
            draft_load_f32(camera + 0x2FCu) - draft_load_f32(camera + 0x2F0u),
            draft_load_f32(camera + 0x300u) - draft_load_f32(camera + 0x2F4u)};
        reinterpret_cast<void (*)(uint32_t)>(0x800037F8u)(reinterpret_cast<uint32_t>(&toward));
        DraftVec3 right{}, up{};
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800038C0u)(
            reinterpret_cast<uint32_t>(&right), reinterpret_cast<uint32_t>(&toward), camera + 0x304u);
        reinterpret_cast<void (*)(uint32_t)>(0x800037F8u)(reinterpret_cast<uint32_t>(&right));
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800038C0u)(
            reinterpret_cast<uint32_t>(&up), reinterpret_cast<uint32_t>(&right),
            reinterpret_cast<uint32_t>(&toward));
        reinterpret_cast<void (*)(uint32_t)>(0x800037F8u)(reinterpret_cast<uint32_t>(&up));
        (void)player;
        const uint32_t target_model = uint32_t(slot) * 0x9Cu + player_table;
        const float actor_scale = draft_load_f32(target_model + 0x2Cu);
        *reinterpret_cast<volatile float *>(target_model + 0x10u) = -toward.x * actor_scale;
        *reinterpret_cast<volatile float *>(target_model + 0x14u) = -toward.y * actor_scale;
        *reinterpret_cast<volatile float *>(target_model + 0x18u) = -toward.z * actor_scale;
        *reinterpret_cast<volatile float *>(target_model + 0x20u) = up.x * actor_scale;
        *reinterpret_cast<volatile float *>(target_model + 0x24u) = up.y * actor_scale;
        *reinterpret_cast<volatile float *>(target_model + 0x28u) = up.z * actor_scale;
        *reinterpret_cast<volatile float *>(target_model + 0x30u) = right.x * actor_scale;
        *reinterpret_cast<volatile float *>(target_model + 0x34u) = right.y * actor_scale;
        *reinterpret_cast<volatile float *>(target_model + 0x38u) = right.z * actor_scale;
        const uint32_t fps = draft_load_u32(reinterpret_cast<uint8_t *>(0x800FC960u));
        uint32_t alpha = 0x7Fu;
        if (state != 1u && progress >= draft_load_f32(0x800F6984u)) {
            const float fade = (draft_load_f32(0x800F6984u) - progress) *
                draft_load_f32(0x800F6990u) / draft_load_f32(0x800F6994u);
            alpha = static_cast<uint8_t>(fade);
        } else if (state == 1u) {
            alpha = static_cast<uint8_t>((draft_load_u32(self + 0x80u) * 123u) / 0x7Fu);
        }
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint8_t)>(0x800B1F58u)(
            object_system, target_model, static_cast<uint8_t>(alpha));
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B8B68u)(object_system, target_model);
        (void)fps;
    }

    // Install the event lighting environment, refresh the two participant
    // models and restore the default environment afterward.
    reinterpret_cast<void (*)(uint32_t)>(0x800B5D58u)(game + 0x3212Cu);
    const uint32_t material_a = draft_load_u32(reinterpret_cast<uint8_t *>(0x800F6998u));
    const uint32_t material_b = draft_load_u32(reinterpret_cast<uint8_t *>(0x800F699Cu));
    const float marker_height = draft_load_f32(0x800F69A0u);
    for (uint32_t actor=0; actor<2u; ++actor) {
        const uint8_t slot=self[0x46u+actor];
        const uint32_t player=player_table+uint32_t(slot)*0x9Cu;
        if (actor==1u) {
            const int16_t angle=*reinterpret_cast<volatile int16_t *>(self+0x4Au);
            const float scale=draft_load_f32(player+0x2Cu);
            *reinterpret_cast<volatile uint32_t *>(player+0x14u)=material_a;
            *reinterpret_cast<volatile uint32_t *>(player+0x20u)=material_a;
            *reinterpret_cast<volatile uint32_t *>(player+0x28u)=material_a;
            *reinterpret_cast<volatile float *>(player+0x10u)=draft_load_f32(cosine_table+uint32_t(angle)*4u)*scale;
            *reinterpret_cast<volatile float *>(player+0x18u)=-draft_load_f32(scalar_table+uint32_t(angle)*4u)*scale;
            *reinterpret_cast<volatile float *>(player+0x24u)=scale;
            *reinterpret_cast<volatile float *>(player+0x30u)=draft_load_f32(scalar_table+uint32_t(angle)*4u)*scale;
            *reinterpret_cast<volatile float *>(player+0x38u)=draft_load_f32(cosine_table+uint32_t(angle)*4u)*scale;
        }
        *reinterpret_cast<volatile uint32_t *>(player+0x40u)=material_b;
        *reinterpret_cast<volatile uint32_t *>(player+0x44u)=material_b;
        *reinterpret_cast<volatile float *>(player+0x48u)=marker_height;
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800B8B68u)(object_system, player);
    }
    reinterpret_cast<void (*)(uint32_t)>(0x800B5D58u)(0u);
}

// UNVERIFIED PARTIAL DRAFT: func_80077ED4 at 0x80077ED4. This covers only
// the prefix through the event orbit/angle update at 0x80078500 (about 1,580
// of the 4,284-byte inventory span). A separate partial helper below captures
// only active-tornado timer/release bookkeeping; geometry, acquisition and the
// remaining event tail are intentionally not represented here.
extern "C" void WildWest_EventUpdate_PartialDraft(uint8_t *self) {
    const uint32_t game = draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
    const uint8_t state = self[0xC4u];

    // The active latch is cleared when the global special-event switch is off.
    if (draft_load_u32(self + 0xC8u) != 0u) {
        const uint32_t world = draft_load_u32(reinterpret_cast<uint8_t *>(game + 0x2D89Cu));
        if (world == 0u) draft_store_u32(self + 0x80u, 0u);
    } else {
        draft_store_u32(self + 0x80u, 0u);
    }

    // Advance each loaded event asset, clamping its frame counter to the
    // corresponding authored endpoint. The IDs/counts are read from the event
    // object's tables; their resource semantics remain unconfirmed.
    const uint32_t asset_count = draft_load_u32(self + 4u);
    const uint32_t endpoint_index = draft_load_u32(reinterpret_cast<uint8_t *>(0x801833A8u));
    const uint32_t asset_list = uint32_t(reinterpret_cast<uintptr_t>(self + 0x18u));
    uint32_t resource = draft_load_u32(self + 0x0Cu);
    for (uint32_t i=0; i<asset_count; ++i, resource+=0x20u) {
        const uint32_t asset_id = draft_load_u32(reinterpret_cast<uint8_t *>(asset_list+i*4u));
        const uint32_t bank = draft_load_u32(reinterpret_cast<uint8_t *>(game+0x2D87Cu));
        reinterpret_cast<void (*)(uint32_t,uint32_t)>(0x800AE684u)(bank+0x201Cu,asset_id);
        uint32_t frame = draft_load_u32(reinterpret_cast<uint8_t *>(asset_list+i*4u));
        ++frame;
        const uint32_t terminal = draft_load_u32(reinterpret_cast<uint8_t *>(resource+8u));
        uint32_t cap = state==0u ? 0x78u : 0x78u;
        if (i==endpoint_index) cap=0x72u;
        if (frame==terminal || frame==cap) {
            *reinterpret_cast<volatile uint32_t *>(asset_list+i*4u)=state==0u?0u:cap;
        } else {
            *reinterpret_cast<volatile uint32_t *>(asset_list+i*4u)=frame;
        }
    }

    if (state==2u) {
        uint32_t phase=draft_load_u32(self+0xC44u)+1u;
        if (phase==0xA0u) phase=0u;
        draft_store_u32(self+0xC44u,phase);
        const uint32_t angle=(phase*0x168u)/0xA0u;
        const uint32_t tripled=angle*3u;
        const uint32_t second_angle=tripled-(tripled/0x168u)*0x168u;
        draft_store_u32(self+0xC3Cu,angle);
        draft_store_u32(self+0xC40u,second_angle);

        // UNVERIFIED translation of the four phase-position branches at
        // 0x8007805C-0x8007822C. These constants are read directly from the
        // matching DOL data addresses; the expression order follows the
        // PPC fmuls/fdivs/fsubs/fadds sequence, but host float behavior has
        // not been compared against the original.
        const float phase_float=static_cast<float>(phase);
        float orbit_y=0.0f,orbit_x=0.0f;
        if(phase<=0x23u){
            float y_delta=phase_float*draft_load_f32(0x800F68F4u);
            float x_delta=phase_float*draft_load_f32(0x800F68E8u);
            y_delta=y_delta/draft_load_f32(0x800F68ECu);
            x_delta=x_delta/draft_load_f32(0x800F68ECu);
            orbit_y=draft_load_f32(0x800F68F0u)-y_delta;
            orbit_x=x_delta+draft_load_f32(0x800F68F0u);
        }else if(phase<=0x45u){
            const float local=phase_float-draft_load_f32(0x800F68ECu);
            float y_delta=local*draft_load_f32(0x800F6904u);
            float x_delta=local*draft_load_f32(0x800F68F8u);
            y_delta=y_delta/draft_load_f32(0x800F68FCu);
            x_delta=x_delta/draft_load_f32(0x800F68FCu);
            orbit_y=draft_load_f32(0x800F6908u)-y_delta;
            orbit_x=draft_load_f32(0x800F6900u)-x_delta;
        }else if(phase<=0x6Bu){
            const float local=phase_float-draft_load_f32(0x800F690Cu);
            float y_delta=local*draft_load_f32(0x800F68E8u);
            float x_delta=local*draft_load_f32(0x800F6910u);
            y_delta=y_delta/draft_load_f32(0x800F6914u);
            x_delta=x_delta/draft_load_f32(0x800F6914u);
            orbit_y=y_delta+draft_load_f32(0x800F691Cu);
            orbit_x=x_delta+draft_load_f32(0x800F6918u);
        }else{
            const float local=phase_float-draft_load_f32(0x800F6920u);
            float y_delta=local*draft_load_f32(0x800F6930u);
            float x_delta=local*draft_load_f32(0x800F6924u);
            y_delta=y_delta/draft_load_f32(0x800F6928u);
            x_delta=x_delta/draft_load_f32(0x800F6928u);
            orbit_y=y_delta+draft_load_f32(0x800F6934u);
            orbit_x=draft_load_f32(0x800F692Cu)-x_delta;
        }
        *reinterpret_cast<volatile float *>(self+0xC4Cu)=orbit_y;
        *reinterpret_cast<volatile float *>(self+0xC48u)=orbit_x;

        // Perturb the three associated actors through the renderer's vector
        // enumerator. Per-state additions (0xF0, 0x200, 0x78) are literal
        // offsets seen in the assembly; the enumerated vector's meaning is
        // left open until its helper is recovered.
        for (uint32_t actor=0;actor<3u;++actor) {
            const uint8_t player_index=self[0x40u+actor];
            const uint32_t players=draft_load_u32(reinterpret_cast<uint8_t *>(game+0x1E8u));
            uint8_t vector[0x40]={};
            reinterpret_cast<void (*)(uint32_t,uint32_t,uint32_t)>(0x800B1B00u)(
                players+uint32_t(player_index)*0x9Cu,
                uint32_t(reinterpret_cast<uintptr_t>(vector)),4u);
            const uint16_t bump=actor==0u?0x200u:0xF0u;
            const uint32_t words=draft_load_u32(vector+0x34u);
            for(uint32_t j=0;j<words;++j){
                uint16_t *word=reinterpret_cast<uint16_t *>(draft_load_u32(vector+0x40u)+j*4u);
                *word=uint16_t(*word+(bump>>1));
            }
            while(reinterpret_cast<int32_t (*)(uint32_t)>(0x800B1EC4u)(
                      uint32_t(reinterpret_cast<uintptr_t>(vector)))!=0) {
                for(uint32_t j=0;j<words;++j){
                    uint16_t *word=reinterpret_cast<uint16_t *>(draft_load_u32(vector+0x40u)+j*4u);
                    *word=uint16_t(*word+(bump>>1));
                }
            }
            uint16_t &offset=*reinterpret_cast<volatile uint16_t *>(self+0xC54u+actor*2u);
            offset=uint16_t(offset+bump);
        }
        reinterpret_cast<void (*)(uint32_t,uint32_t)>(0x80077A48u)(
            uint32_t(reinterpret_cast<uintptr_t>(self)),1u);
        *reinterpret_cast<volatile uint16_t *>(self+0x4Eu)=uint16_t(
            *reinterpret_cast<volatile uint16_t *>(self+0x4Eu)+0xC0u);

        // Advance the five fragment angles by their authored per-fragment
        // rates, wrapping at 360 degrees.
        for(uint32_t i=0;i<5u;++i){
            uint8_t *record=self+i*0x14u;
            const uint16_t rate=*reinterpret_cast<volatile uint16_t *>(record+0x6Cu);
            for(uint32_t field:{0x66u,0x68u,0x6Au}){
                uint16_t value=uint16_t(*reinterpret_cast<volatile uint16_t *>(record+field)+rate);
                if(value>0x167u)value=uint16_t(value-0x168u);
                *reinterpret_cast<volatile uint16_t *>(record+field)=value;
            }
        }
        const uint32_t angle_index=draft_load_u32(self+0xC3Cu);
        const float amplitude=draft_load_f32(0x800F6938u);
        *reinterpret_cast<volatile float *>(self+0xC20u)=draft_load_f32(0x800FB660u+angle_index*4u)*amplitude;
        *reinterpret_cast<volatile float *>(self+0xC28u)=draft_load_f32(0x800FBC00u+angle_index*4u)*amplitude;
    }

    // The event's sway angle is random-walked while idle, ramps up in state 1,
    // and ramps down in state 3. The integer fields are signed 16-bit angles.
    int16_t delta=*reinterpret_cast<volatile int16_t *>(self+0x4Cu);
    if(state==0u){
        const int32_t step=reinterpret_cast<int32_t (*)(int32_t,int32_t)>(0x80005540u)(-1,1);
        delta=int16_t(delta+step);
        if(delta>5)delta=5; if(delta<-5)delta=-5;
        *reinterpret_cast<volatile int16_t *>(self+0x4Cu)=delta;
    } else if(state==1u){
        if(delta<0x12)++delta;
        *reinterpret_cast<volatile int16_t *>(self+0x4Cu)=delta;
    } else if(state==3u){
        if(delta>-5)--delta;
        *reinterpret_cast<volatile int16_t *>(self+0x4Cu)=delta;
    }
    int16_t angle=int16_t(*reinterpret_cast<volatile int16_t *>(self+0x4Au)+delta);
    if(angle>0x167)angle=int16_t(angle-0x168);
    if(angle<0)angle=int16_t(angle+0x168);
    *reinterpret_cast<volatile int16_t *>(self+0x4Au)=angle;
}

// UNVERIFIED PARTIAL BRANCH DRAFT from func_80077ED4, assembly 0x80078560-
// 0x800789D8. This isolates the active-tornado timer and release bookkeeping.
// The orbit interpolation, nearest-player selection, tornado force calculation,
// and inactive-player acquisition path are deliberately not modeled here.
extern "C" void WildWest_TornadoActiveLifecycle_PartialDraft(uint8_t *self) {
    const uint32_t game=draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
    const uint32_t actor_count=draft_load_u8(reinterpret_cast<uint8_t *>(game+0x2D874u));
    const uint8_t event_state=self[0xC4u];
    for(uint32_t actor=0;actor<actor_count;++actor){
        const uint32_t player_block=game+actor*0xB400u;
        if(draft_load_u32(reinterpret_cast<uint8_t *>(player_block+0xB8A8u))==0u)continue;
        uint8_t *entry=self+0x50u+actor*0x0Cu;
        if(draft_load_u32(entry)==0u)continue;
        uint16_t timer=uint16_t(draft_load_u16(entry+4u)+1u);
        if(event_state==0u || event_state==3u)timer=0x1F4u;
        draft_store_u16(entry+4u,timer);

        // Frames 0..0x1F3 remain in the update/orbit branches. At 0x1F4 the
        // original releases the tornado-controlled player and clears this
        // actor's active marker. The release vector is owned by the omitted
        // geometry path, so only the observed state transition is represented.
        if(timer>0x1F3u){
            draft_store_u32(entry,0u);
        }
    }
}

// UNVERIFIED partial translation of the TornadoUpdate target branches in
// func_80077ED4 (0x800785DC-0x80078710 and 0x80078714-0x80078768). The
// 500+ frame nearest-player/release path is still a separate unfinished path.
struct WildWestTornadoTargetHostDraft {
    void *context;
    void (*update_player)(void *, uint32_t, const float *, float);
};

extern "C" bool WildWest_TornadoEndpointMotion_PartialDraft(
    uint8_t *self, uint32_t player_index,
    const WildWestTornadoTargetHostDraft *host) {
    if (player_index >= 4u)
        return false;
    const uint16_t timer = draft_load_u16(self + 0x54u + player_index * 0x0Cu);
    float target[3];
    float parameter;
    if (timer <= 0x3Bu) {
        const uint32_t angle_address = uint32_t(reinterpret_cast<uintptr_t>(self)) +
                                      0x58u + player_index * 0x0Cu;
        float angle = draft_load_f32(angle_address) + draft_load_f32(0x800F693Cu);
        const float wrap = draft_load_f32(0x800F6940u);
        if (angle >= wrap)
            angle -= wrap;
        *reinterpret_cast<volatile float *>(angle_address) = angle;
        for (uint32_t axis = 0; axis < 3u; ++axis)
            target[axis] = draft_load_f32(uint32_t(reinterpret_cast<uintptr_t>(self)) +
                                          0xC08u + axis * 4u);
        parameter = angle;
    } else if (timer <= 0x167u) {
        const uint32_t angle_address = uint32_t(reinterpret_cast<uintptr_t>(self)) +
                                      0x58u + player_index * 0x0Cu;
        float angle = draft_load_f32(angle_address) + draft_load_f32(0x800F693Cu);
        const float wrap = draft_load_f32(0x800F6940u);
        if (angle >= wrap)
            angle -= wrap;
        *reinterpret_cast<volatile float *>(angle_address) = angle;

        // The original advances six degrees per frame, wraps its sine-table
        // index at 360, then expands an orbit whose radius and height are
        // scaled by the timer's normalized progress.
        const uint32_t phase = (uint32_t(timer - 0x3Cu) * 6u) % 0x168u;
        float progress = static_cast<float>(timer);
        progress = progress - draft_load_f32(0x800F6944u);
        progress = progress / draft_load_f32(0x800F6948u);
        const float radius = progress * draft_load_f32(0x800F694Cu);
        const float sine = draft_load_f32(0x800FB660u + phase * 4u);
        const float cosine = draft_load_f32(0x800FB660u + 0x5A0u + phase * 4u);
        target[0] = radius * cosine + draft_load_f32(
            uint32_t(reinterpret_cast<uintptr_t>(self)) + 0xC08u);
        target[1] = progress * draft_load_f32(0x800F6950u) + draft_load_f32(
            uint32_t(reinterpret_cast<uintptr_t>(self)) + 0xC0Cu);
        target[2] = radius * sine + draft_load_f32(
            uint32_t(reinterpret_cast<uintptr_t>(self)) + 0xC10u);
        parameter = angle;
    } else if (timer >= 0x168u && timer <= 0x1F3u) {
        for (uint32_t axis = 0; axis < 3u; ++axis)
            target[axis] = draft_load_f32(0x800F6898u + axis * 4u);
        parameter = draft_load_f32(0x800F6954u);
    } else {
        return false;
    }
    host->update_player(host->context, player_index, target, parameter);
    return true;
}

// UNVERIFIED first draft of the no-marker / state-2 attraction path at
// 0x800789D8-0x80078B44. Position fields are read from the player block's
// observed +0xB820..+0xB828 coordinates. Engine calls are host adapters.
struct WildWestTornadoAcquireHostDraft {
    void *context;
    void (*set_external_force)(void *, uint32_t, const float *);
    void (*tornado_has_control)(void *, uint32_t);
};

extern "C" bool WildWest_TornadoAcquirePlayer_PartialDraft(
    uint8_t *self, uint32_t player_index, uint32_t player_count,
    const WildWestTornadoAcquireHostDraft *host) {
    if (player_index >= player_count || player_index >= 4u || self[0xC4u] != 2u)
        return false;

    const uint32_t game=draft_load_u32(reinterpret_cast<uint8_t *>(0x801A5B44u));
    const uint32_t player=game+player_index*0xB400u;
    const float dx=draft_load_f32(self+0xC08u)-draft_load_f32(
        reinterpret_cast<uint8_t *>(player+0xB820u));
    float dy=draft_load_f32(self+0xC0Cu)-draft_load_f32(
        reinterpret_cast<uint8_t *>(player+0xB824u));
    const float dz=draft_load_f32(self+0xC10u)-draft_load_f32(
        reinterpret_cast<uint8_t *>(player+0xB828u));
    const float distance_sq=dx*dx+dy*dy+dz*dz;

    float inner_radius;
    if (dy<draft_load_f32(0x800F6954u)) {
        inner_radius=draft_load_f32(0x800F6960u);
    } else {
        inner_radius=draft_load_f32(0x800F6950u);
        if (dy>inner_radius) dy=inner_radius;
        float adjusted=dy*draft_load_f32(0x800F694Cu);
        adjusted=adjusted/inner_radius;
        inner_radius=adjusted+draft_load_f32(0x800F6960u);
    }
    const float outer_radius=inner_radius+draft_load_f32(0x800F6964u);
    if (distance_sq>=outer_radius*outer_radius)
        return false;

    uint8_t *entry=self+0x50u+player_index*0x0Cu;
    if (draft_load_u32(entry)!=0u)
        return false;
    if (distance_sq>inner_radius*inner_radius) {
        float force[3];
        const float scale=draft_load_f32(0x800F6968u)/distance_sq;
        force[0]=dx*scale; force[1]=dy*scale; force[2]=dz*scale;
        host->set_external_force(host->context,player_index,force);
        return true;
    }

    draft_store_u32(entry,1u);
    host->tornado_has_control(host->context,player_index);
    draft_store_u32(self+0x58u+player_index*0x0Cu,
                    draft_load_u32(reinterpret_cast<uint8_t *>(0x800F6954u)));
    uint16_t timer=0u;
    if (dy>=draft_load_f32(0x800F696Cu)) {
        float frame=dy*draft_load_f32(0x800F6948u);
        frame=frame/draft_load_f32(0x800F6950u);
        timer=static_cast<uint16_t>(static_cast<int32_t>(frame)+0x3Cu);
    }
    draft_store_u16(entry+4u,timer);
    return true;
}

// UNVERIFIED partial draft of func_80077ED4's 500+ tick release branch
// (0x8007876C-0x800789D8). The original examines five authored release
// positions. For each position it walks the current player's observed actor
// pointer list, requires the final tested distance to clear the authored
// threshold, then keeps the eligible point farthest from the tornado origin.
// This preserves the observed loop structure, but actor-list meaning and
// float edge cases are not verified. Callback models TornadoRelease.
struct WildWestTornadoReleaseHostDraft {
    void *context;
    void (*release_player)(void *, uint32_t, const float *, float);
};

extern "C" bool WildWest_TornadoSelectReleasePosition_PartialDraft(
    uint8_t *self, uint32_t player_index,
    const WildWestTornadoReleaseHostDraft *host) {
    if (player_index >= 5u)
        return false;

    const uint32_t game = draft_load_u32(
        reinterpret_cast<const uint8_t *>(0x801A5B44u));
    const uint32_t player_block = game + player_index * 0xB400u;
    const uint8_t *actor_list = reinterpret_cast<const uint8_t *>(
        player_block + 0xB8B4u);
    const uint32_t actor_count = *reinterpret_cast<const volatile uint8_t *>(
        player_block + 0xB8B2u);
    const float fallback[3] = {
        draft_load_f32(0x800F6898u),
        draft_load_f32(0x800F689Cu),
        draft_load_f32(0x800F68A0u)
    };
    float selected[3] = {fallback[0], fallback[1], fallback[2]};
    const float origin[3] = {
        draft_load_f32(self + 0xC08u),
        draft_load_f32(self + 0xC0Cu),
        draft_load_f32(self + 0xC10u)
    };
    const float candidate_threshold = draft_load_f32(0x800F6958u);
    const float origin_threshold = draft_load_f32(0x800F6954u);
    float farthest_distance_sq = origin_threshold;
    bool found = false;

    for (uint32_t candidate_index = 0; candidate_index < 5u;
         ++candidate_index) {
        const uint32_t candidate_address = 0x800F68A4u + candidate_index * 12u;
        float candidate[3] = {
            draft_load_f32(candidate_address),
            draft_load_f32(candidate_address + 4u),
            draft_load_f32(candidate_address + 8u)
        };
        float actor_distance_sq = candidate_threshold;
        for (uint32_t actor_index = 0; actor_index < actor_count; ++actor_index) {
            const uint32_t actor = draft_load_u32(actor_list + actor_index * 4u);
            const uint8_t *position = reinterpret_cast<const uint8_t *>(
                actor + 0xB300u);
            const float dx = draft_load_f32(position) - candidate[0];
            const float dy = draft_load_f32(position + 4u) - candidate[1];
            const float dz = draft_load_f32(position + 8u) - candidate[2];
            actor_distance_sq = dx * dx + dy * dy + dz * dz;
        }
        if (!(actor_distance_sq > draft_load_f32(0x800F695Cu)))
            continue;

        const float dx = origin[0] - candidate[0];
        const float dy = origin[1] - candidate[1];
        const float dz = origin[2] - candidate[2];
        const float origin_distance_sq = dx * dx + dy * dy + dz * dz;
        if (origin_distance_sq > farthest_distance_sq) {
            farthest_distance_sq = origin_distance_sq;
            selected[0] = candidate[0];
            selected[1] = candidate[1];
            selected[2] = candidate[2];
            found = true;
        }
    }

    const float release_parameter = draft_load_f32(0x800F6954u);
    host->release_player(host->context, player_index, selected,
                         release_parameter);
    draft_store_u32(self + 0x50u + player_index * 0x0Cu, 0u);
    return found;
}

// UNVERIFIED orchestration draft joining the active timer, target-motion,
// and release fragments for one frame. The callback set is deliberately
// split so the caller can supply host equivalents of TornadoUpdate and
// TornadoRelease. Event states 0 and 3 force the release threshold exactly
// as observed in the original timer branch.
struct WildWestTornadoFrameHostDraft {
    void *context;
    void (*update_player)(void *, uint32_t, const float *, float);
    void (*release_player)(void *, uint32_t, const float *, float);
};

extern "C" uint32_t WildWest_TornadoAdvancePlayers_PartialDraft(
    uint8_t *self, uint32_t actor_count,
    const WildWestTornadoFrameHostDraft *host) {
    const uint8_t event_state = self[0xC4u];
    uint32_t processed = 0u;
    WildWestTornadoTargetHostDraft target_host = {
        host->context, host->update_player
    };
    WildWestTornadoReleaseHostDraft release_host = {
        host->context, host->release_player
    };

    for (uint32_t actor = 0u; actor < actor_count && actor < 5u; ++actor) {
        const uint32_t game = draft_load_u32(
            reinterpret_cast<const uint8_t *>(0x801A5B44u));
        const uint32_t player_block = game + actor * 0xB400u;
        if (draft_load_u32(reinterpret_cast<const uint8_t *>(
                player_block + 0xB8A8u)) == 0u)
            continue;

        uint8_t *entry = self + 0x50u + actor * 0x0Cu;
        if (draft_load_u32(entry) == 0u)
            continue;
        uint16_t timer = static_cast<uint16_t>(
            draft_load_u16(entry + 4u) + 1u);
        if (event_state == 0u || event_state == 3u)
            timer = 0x1F4u;
        draft_store_u16(entry + 4u, timer);

        if (timer > 0x1F3u) {
            WildWest_TornadoSelectReleasePosition_PartialDraft(
                self, actor, &release_host);
        } else {
            WildWest_TornadoEndpointMotion_PartialDraft(
                self, actor, &target_host);
        }
        ++processed;
    }
    return processed;
}

// UNVERIFIED first draft of animation-row blending at 0x800BB9E4 (308 bytes).
// The assembly uses Gekko psq_l/psq_st with quantization register 5; the
// host callbacks intentionally isolate that packed-vector conversion.
struct AnimationBlendPackedVectorHostDraft {
    void *context;
    void (*load_qr5_vector)(void *, uint32_t, float[3]);
    void (*store_qr5_vector)(void *, uint32_t, const float[3]);
};

extern "C" void AnimationBlendRows_QR5_FirstDraft(
    uint32_t output_vectors, uint32_t animation_table,
    uint32_t blend_record,
    const AnimationBlendPackedVectorHostDraft *host) {
    const uint16_t row_count = *reinterpret_cast<const volatile uint16_t *>(
        animation_table + 0x0Eu);
    if (draft_load_u32(reinterpret_cast<const uint8_t *>(
            animation_table + 0x10u)) == 0u || row_count == 0u)
        return;

    const uint32_t rows = draft_load_u32(reinterpret_cast<const uint8_t *>(
        animation_table + 0x10u));
    const uint32_t base_vector_data = draft_load_u32(
        reinterpret_cast<const uint8_t *>(rows + (row_count - 1u) * 0x0Cu + 4u));
    uint32_t blend_index = 0u;
    for (;;) {
        const int16_t signed_row = *reinterpret_cast<const volatile int16_t *>(
            blend_record + 0x2Eu + blend_index * 2u);
        if (signed_row == -1)
            break;

        const uint32_t row_number = static_cast<uint32_t>(signed_row);
        if (signed_row < static_cast<int16_t>(row_count)) {
            const uint32_t row = rows + row_number * 0x0Cu;
            const uint16_t sample_count =
                *reinterpret_cast<const volatile uint16_t *>(row);
            const uint32_t source_vectors = draft_load_u32(
                reinterpret_cast<const uint8_t *>(row + 4u));
            const uint32_t sample_indices = draft_load_u32(
                reinterpret_cast<const uint8_t *>(row + 8u));
            const float weight = draft_load_f32(
                reinterpret_cast<const uint8_t *>(blend_record + 0x44u +
                                                   blend_index * 4u));

            for (uint32_t sample = 0u; sample < sample_count; ++sample) {
                const uint16_t output_index =
                    *reinterpret_cast<const volatile uint16_t *>(
                        sample_indices + sample * 2u);
                const uint32_t output_address = output_vectors +
                                                uint32_t(output_index) * 6u;
                const uint32_t source_address = source_vectors + sample * 6u;
                const uint32_t base_address = blend_index == 0u
                    ? base_vector_data + uint32_t(output_index) * 6u
                    : output_address;
                float source[3], base[3], result[3];
                host->load_qr5_vector(host->context, source_address, source);
                host->load_qr5_vector(host->context, base_address, base);
                for (uint32_t axis = 0u; axis < 3u; ++axis)
                    result[axis] = (source[axis] - base[axis]) * weight + base[axis];
                host->store_qr5_vector(host->context, output_address, result);
            }
        }
        ++blend_index;
    }
}

// UNVERIFIED first draft of the 380-byte card read/status routine at
// 0x8009FD8C. The callbacks represent OS interrupt control and the three
// internal card status helpers; their return values are intentionally kept
// explicit so this remains a portable control-flow draft.
struct CardReadStatusHostDraft {
    void *context;
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t);
    int32_t (*query_channel)(void *, int32_t);
    uint32_t (*read_card_flags)(void *, int32_t);
    int32_t (*read_card_status)(void *, int32_t, uint32_t *);
    int32_t (*validate_card_status)(void *, uint32_t);
};

extern "C" int32_t CARDReadSectorStatus_FirstDraft(
    int32_t channel, uint32_t *out_size, uint32_t *out_data,
    const CardReadStatusHostDraft *host) {
    if (channel < 0 || channel >= 2)
        return -128;
    if ((*reinterpret_cast<const volatile uint8_t *>(0x800030E3u) & 0x80u) != 0u)
        return -3;

    const uint32_t block = 0x801FF950u + uint32_t(channel) * 0x110u;
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    uint32_t status_word = 0u;
    int32_t result;
    const int32_t channel_state = host->query_channel(host->context, channel);
    if (channel_state == -1) {
        result = -3;
        goto restore_interrupts;
    }
    if (channel_state == 0) {
        result = -1;
        goto restore_interrupts;
    }

    if (draft_load_u32(reinterpret_cast<const uint8_t *>(block)) != 0u) {
        if (draft_load_u32(reinterpret_cast<const uint8_t *>(block + 0x24u)) < 1u) {
            result = -1;
            goto restore_interrupts;
        }
        if (out_size != nullptr)
            *out_size = *reinterpret_cast<const volatile uint16_t *>(block + 8u);
        if (out_data != nullptr)
            *out_data = draft_load_u32(reinterpret_cast<const uint8_t *>(block + 0x0Cu));
        result = 0;
        goto restore_interrupts;
    }

    if ((host->read_card_flags(host->context, channel) & 0x10u) != 0u) {
        result = -2;
        goto restore_interrupts;
    }
    if (host->read_card_status(host->context, channel, &status_word) == 0) {
        result = -1;
        goto restore_interrupts;
    }
    if (host->validate_card_status(host->context, status_word) == 0) {
        result = -2;
        goto restore_interrupts;
    }
    if (out_size != nullptr)
        *out_size = status_word & 0x000000FCu;
    if (out_data != nullptr) {
        const uint32_t table_offset = (status_word << 23) & 0x1Cu;
        *out_data = draft_load_u32(reinterpret_cast<const uint8_t *>(
            0x80186FC8u + table_offset));
    }
    result = 0;

restore_interrupts:
    host->restore_interrupts(host->context, interrupt_state);
    return result;
}

// UNVERIFIED first draft for the 0x8008F6E4 EXI channel probe helper (372
// bytes). Timing is represented by a callback because the original combines
// OSGetTime with its custom 64-bit wait helper; MMIO and interrupt services
// are also explicit host boundaries.
struct EXIProbeStateHostDraft {
    void *context;
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t);
    uint32_t (*read_probe_register)(void *, uint32_t);
    void (*write_probe_register)(void *, uint32_t, uint32_t);
    bool (*probe_timeout_expired)(void *, uint32_t, uint32_t, uint32_t *);
};

extern "C" int32_t EXIProbeState_FirstDraft(
    int32_t channel, const EXIProbeStateHostDraft *host) {
    if (channel == 2)
        return 1;

    const uint32_t device = 0x801EE120u + uint32_t(channel) * 0x40u;
    const uint32_t probe_register = 0xCC006800u + uint32_t(channel) * 0x14u;
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    const uint32_t device_flags = draft_load_u32(
        reinterpret_cast<const uint8_t *>(device + 0x0Cu));
    const uint32_t status = host->read_probe_register(host->context,
                                                       probe_register);
    int32_t result = 1;
    if ((device_flags & 0x10u) == 0u) {
        if ((status & 0x800u) != 0u) {
            const uint32_t updated =
                (host->read_probe_register(host->context, probe_register) & 0x7F5u) |
                0x800u;
            host->write_probe_register(host->context, probe_register, updated);
            draft_store_u32(reinterpret_cast<uint8_t *>(device + 0x20u), 0u);
            draft_store_u32(reinterpret_cast<uint8_t *>(
                0x800030C0u + uint32_t(channel) * 4u), 0u);
        }
        if ((status & 0x1000u) != 0u) {
            const uint32_t timebase_value =
                *reinterpret_cast<const volatile uint32_t *>(0x800000F8u) >> 2u;
            const uint32_t product_high = static_cast<uint32_t>(
                (uint64_t(0x10624DD3u) * timebase_value) >> 32u);
            const uint32_t timeout_units = product_high >> 6u;
            uint32_t *first_probe_time = reinterpret_cast<uint32_t *>(
                0x800030C0u + uint32_t(channel) * 4u);
            result = host->probe_timeout_expired(host->context,
                                                 uint32_t(channel), timeout_units,
                                                 first_probe_time) ? 1 : 0;
        } else {
            draft_store_u32(reinterpret_cast<uint8_t *>(device + 0x20u), 0u);
            draft_store_u32(reinterpret_cast<uint8_t *>(
                0x800030C0u + uint32_t(channel) * 4u), 0u);
            result = 0;
        }
    } else if ((status & 0x1800u) == 0u) {
        draft_store_u32(reinterpret_cast<uint8_t *>(device + 0x20u), 0u);
        draft_store_u32(reinterpret_cast<uint8_t *>(
            0x800030C0u + uint32_t(channel) * 4u), 0u);
        result = 0;
    }
    host->restore_interrupts(host->context, interrupt_state);
    return result;
}

// UNVERIFIED semantic draft for the 372-byte floating-point helper at
// 0x80085E38. The assembly extracts the binary64 exponent, leaves already
// integral large finite values unchanged, doubles exponent-0x7FF inputs, and
// uses a rounding-magic/bit-mask sequence for the fractional range.
extern "C" double DoubleRoundToIntegral_UnverifiedDraft(double value) {
    uint64_t bits;
    std::memcpy(&bits, &value, sizeof(bits));
    const uint32_t exponent = uint32_t((bits >> 52u) & 0x7FFu);
    const int32_t unbiased_exponent = int32_t(exponent) - 1023;
    if (unbiased_exponent > 51) {
        if (unbiased_exponent == 1024)
            return value + value;
        return value;
    }
    return std::nearbyint(value);
}

// UNVERIFIED first draft for the card-channel transfer setup routine at
// 0x8009DDDC (436 bytes). It keeps the original critical-section and EXI
// ordering; OS, EXI, and alarm services are supplied by callbacks.
struct CardTransferSetupHostDraft {
    void *context;
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t);
    int32_t (*prepare_transfer)(void *, int32_t, uint32_t, uint32_t);
    int32_t (*select_exi)(void *, int32_t, uint32_t, uint32_t);
    void (*unlock_exi)(void *, int32_t);
    void (*cancel_alarm)(void *, uint32_t);
    void (*schedule_fixed_alarm)(void *, uint32_t, uint64_t, uint32_t);
    void (*schedule_budget_alarm)(void *, uint32_t, int32_t, uint32_t,
                                  uint32_t);
};

extern "C" int32_t CardTransferSetup_UnverifiedDraft(
    int32_t channel, uint32_t callback_buffer, uint32_t transfer_context,
    const CardTransferSetupHostDraft *host) {
    const uint32_t card = 0x801FF950u + uint32_t(channel) * 0x110u;
    const uint32_t irq_state = host->disable_interrupts(host->context);
    if (draft_load_u32(reinterpret_cast<const uint8_t *>(card)) == 0u) {
        host->restore_interrupts(host->context, irq_state);
        return -3;
    }
    if (callback_buffer != 0u)
        draft_store_u32(reinterpret_cast<uint8_t *>(card + 0xC8u), callback_buffer);
    if (transfer_context != 0u)
        draft_store_u32(reinterpret_cast<uint8_t *>(card + 0xCCu), transfer_context);
    draft_store_u32(reinterpret_cast<uint8_t *>(card + 0xDCu), 0x8009DCCCu);

    if (host->prepare_transfer(host->context, channel, 0u, 0x8009D71Cu) == 0) {
        host->restore_interrupts(host->context, irq_state);
        return -1;
    }
    draft_store_u32(reinterpret_cast<uint8_t *>(card + 0xDCu), 0u);
    if (host->select_exi(host->context, channel, 0u, 4u) == 0) {
        host->unlock_exi(host->context, channel);
        host->restore_interrupts(host->context, irq_state);
        return -3;
    }

    host->cancel_alarm(host->context, card + 0xE0u);
    const uint8_t command = *reinterpret_cast<const volatile uint8_t *>(card + 0x94u);
    const uint32_t timer_frequency =
        *reinterpret_cast<const volatile uint32_t *>(0x800000F8u);
    if (command == 0xF3u) {
        const uint32_t timebase = timer_frequency >> 2u;
        const uint32_t high = static_cast<uint32_t>(
            (uint64_t(0x10624DD3u) * timebase) >> 32u) >> 6u;
        host->schedule_fixed_alarm(host->context, card + 0xE0u,
                                   uint64_t(high) * 100u, 0x8009D9FCu);
    } else if (command == 0xF1u || command == 0xF4u) {
        const int32_t wait_budget = static_cast<int32_t>(
            draft_load_u32(reinterpret_cast<const uint8_t *>(card + 0x0Cu)));
        host->schedule_budget_alarm(host->context, card + 0xE0u,
                                    wait_budget, timer_frequency,
                                    0x8009D9FCu);
    }

    host->restore_interrupts(host->context, irq_state);
    return 0;
}

// UNVERIFIED PARTIAL DRAFT: func_80077ED4 state-3 terminal cleanup,
// translated from 0x80078EB4-0x80078F68. The random delay and engine services
// are passed in as host inputs so this fragment stays separate from the
// original's global camera/audio objects. It is only one branch of the
// 4,284-byte routine and does not cover tornado acquisition or release.
struct WildWestState3HostDraft {
    void *context;
    int32_t (*random_number)(void *, int32_t, int32_t);
    void (*remove_camera_control_point)(void *, uint8_t);
    void (*stop_audio_event)(void *, uint8_t *);
};

extern "C" void WildWest_State3TerminalCleanup_PartialDraft(
    uint8_t *self, const WildWestState3HostDraft *host) {
    uint32_t elapsed = draft_load_u32(self + 0x80u) + 1u;
    draft_store_u32(self + 0x80u, elapsed);
    if (elapsed != 0x3Cu)
        return;

    draft_store_u32(self + 0x80u, 0u);
    self[0xC4u] = 0u;
    draft_store_u32(self + 0x84u,
                    static_cast<uint32_t>(host->random_number(
                        host->context, 0x960, 0xBB8)));

    host->remove_camera_control_point(host->context, self[0xA0u]);
    host->remove_camera_control_point(host->context, self[0xA1u]);
    draft_store_u32(self + 0xA4u, 0u);
    self[0xA1u] = 0xC7u;
    self[0xA0u] = 0xC7u;
    host->stop_audio_event(host->context, self + 0xACu);
    host->stop_audio_event(host->context, self + 0xB4u);
    host->stop_audio_event(host->context, self + 0xBCu);
    *reinterpret_cast<volatile uint16_t *>(self + 0xA8u) = 0u;
    *reinterpret_cast<volatile uint16_t *>(self + 0xA2u) = 0xFFFFu;
}

// UNVERIFIED PARTIAL DRAFT: func_80077ED4 idle-to-state-1 transition,
// translated from 0x80078B94-0x80078CD8. This path advances the idle timer,
// registers the two authored camera points when their IDs are 0xC7, chooses
// the next delay, and starts the three observed level-sound event IDs.
struct WildWestState0HostDraft {
    void *context;
    int32_t (*random_number)(void *, int32_t, int32_t);
    uint8_t (*add_camera_control_point)(void *, const float *, const float *,
                                        uint8_t, uint8_t);
    void (*start_level_event)(void *, uint32_t, uint8_t *);
};

extern "C" void WildWest_State0ToState1_PartialDraft(
    uint8_t *self, uint32_t frames_per_second,
    const WildWestState0HostDraft *host) {
    const uint32_t elapsed = draft_load_u32(self + 0x80u) + 1u;
    draft_store_u32(self + 0x80u, elapsed);
    if (elapsed != draft_load_u32(self + 0x84u))
        return;

    draft_store_u32(self + 0x80u, 0u);
    self[0xC4u] = 1u;
    if (self[0xA0u] == 0xC7u) {
        const float *point = reinterpret_cast<const float *>(self + 0x88u);
        self[0xA0u] = host->add_camera_control_point(
            host->context, point, point, 1u, 0u);
    }
    if (self[0xA1u] == 0xC7u) {
        const float *point = reinterpret_cast<const float *>(self + 0x94u);
        self[0xA1u] = host->add_camera_control_point(
            host->context, point, point, 1u, 0u);
    }

    const int32_t fps = static_cast<int32_t>(frames_per_second);
    const int32_t next_delay = host->random_number(host->context, fps, fps * 2);
    draft_store_u32(self + 0xA4u, 1u);
    *reinterpret_cast<volatile uint16_t *>(self + 0xA2u) =
        static_cast<uint16_t>(next_delay);
    host->start_level_event(host->context, 11u, self + 0xACu);
    host->start_level_event(host->context, 4u, self + 0xB4u);
    host->start_level_event(host->context, 3u, self + 0xBCu);
}

// UNVERIFIED PARTIAL DRAFT: func_80077ED4 state-1 to state-2 transition,
// corresponding to 0x80078CD8-0x80078D88. Resource selection, event-path
// initialization, and effect creation remain host dependencies.
struct WildWestState1HostDraft {
    void *context;
    uint32_t (*random_number)(void *, uint32_t, uint32_t);
    void (*select_event_record)(void *, uint8_t *, const uint8_t *);
    void (*build_event_path)(void *, uint8_t *, uint32_t, uint8_t *,
                             uint8_t *, uint8_t *);
    void (*create_effect)(void *, uint32_t, float);
};

extern "C" void WildWest_State1ToState2_PartialDraft(
    uint8_t *self, const uint8_t *event_table, uint32_t event_count,
    const WildWestState1HostDraft *host) {
    const uint32_t elapsed = draft_load_u32(self + 0x80u) + 1u;
    draft_store_u32(self + 0x80u, elapsed);
    if (elapsed != 0xB4u)
        return;

    self[0xC4u] = 2u;
    draft_store_u32(self + 0xC40u, 0u);
    draft_store_u32(self + 0x80u, 0u);
    draft_store_u32(self + 0xC3Cu, 0u);
    const uint32_t selected = host->random_number(
        host->context, 0u, static_cast<uint32_t>(
            static_cast<int32_t>(event_count) - 1));
    const uint8_t *record = event_table + selected * 0x2D4u;
    uint8_t *event_data = self + 0xCCu;
    host->select_event_record(host->context, event_data, record);
    host->build_event_path(host->context, event_data, 0u,
                           self + 0xC38u, self + 0xC08u, self + 0xC2Cu);
    const float effect_scale =
        *reinterpret_cast<const volatile float *>(0x800F6954u);
    host->create_effect(host->context, 0x14u, effect_scale);
}

// UNVERIFIED PARTIAL DRAFT: func_80077ED4 state-2 active update,
// corresponding to 0x80078D8C-0x80078EB0. The event-progress helper, camera,
// audio, and random generator are exposed as host services.
struct WildWestState2HostDraft {
    void *context;
    uint32_t (*advance_event_progress)(void *, uint8_t *, uint8_t *,
                                      uint8_t *, uint8_t *, float);
    int32_t (*random_number)(void *, int32_t, int32_t);
    void (*start_camera_shake)(void *, uint16_t, float, uint8_t);
    void (*start_level_sound)(void *, uint32_t);
};

extern "C" void WildWest_State2ActiveUpdate_PartialDraft(
    uint8_t *self, uint32_t frames_per_second,
    const WildWestState2HostDraft *host) {
    const float progress_parameter =
        *reinterpret_cast<const volatile float *>(0x800F6970u);
    if (host->advance_event_progress(host->context, self + 0xCCu,
                                     self + 0xC38u, self + 0xC08u,
                                     self + 0xC2Cu, progress_parameter) == 0u) {
        draft_store_u32(self + 0x80u, 0u);
        self[0xC4u] = 3u;
    }

    uint16_t shake_timer =
        *reinterpret_cast<volatile uint16_t *>(self + 0xA2u);
    if ((shake_timer & 0x8000u) == 0u) {
        shake_timer = static_cast<uint16_t>(shake_timer - 1u);
        *reinterpret_cast<volatile uint16_t *>(self + 0xA2u) = shake_timer;
        if (static_cast<int16_t>(shake_timer) == 0) {
            const int32_t fps = static_cast<int32_t>(frames_per_second);
            const int32_t duration = host->random_number(
                host->context, fps * 2, fps * 3);
            const float amplitude =
                *reinterpret_cast<const volatile float *>(0x800F6974u);
            host->start_camera_shake(host->context,
                                     static_cast<uint16_t>(duration),
                                     amplitude, 3u);
            const int32_t next_delay = host->random_number(
                host->context, fps * 2, fps * 4);
            *reinterpret_cast<volatile uint16_t *>(self + 0xA2u) =
                static_cast<uint16_t>(next_delay);
        }
    }

    uint16_t sound_timer =
        *reinterpret_cast<volatile uint16_t *>(self + 0xA8u);
    const float signed_timer_as_float =
        static_cast<float>(static_cast<int16_t>(sound_timer));
    const float sound_trigger =
        *reinterpret_cast<const volatile float *>(0x800F6954u);
    if (signed_timer_as_float == sound_trigger) {
        host->start_level_sound(host->context, 12u);
        const uint32_t delay = frames_per_second * 6u;
        *reinterpret_cast<volatile uint16_t *>(self + 0xA8u) =
            static_cast<uint16_t>(delay);
    } else {
        *reinterpret_cast<volatile uint16_t *>(self + 0xA8u) =
            static_cast<uint16_t>(sound_timer - 1u);
    }
}

// UNVERIFIED FIRST DRAFT for the Scrap special-event resource initializer at
// 0x80072A64. This translates the 0xA8-byte method body visible at this entry;
// the inventory currently groups a much larger contiguous assembly region
// under this symbol, so this does not claim to recover that whole span.
extern "C" void ScrapSE_LoadAndInitialiseData_FirstDraft(uint8_t *self) {
    constexpr uint32_t load_gds=0x8000C440u;
    constexpr uint32_t return_geometry=0x800B6CC8u;
    constexpr uint32_t load_bad=0x8000C314u;

    reinterpret_cast<void (*)(uint32_t,uint32_t)>(load_gds)(
        uint32_t(reinterpret_cast<uintptr_t>(self+4u)),0x800F6438u);
    const uint32_t gds=uint32_t(reinterpret_cast<uintptr_t>(self+4u));
    self[0x69u]=reinterpret_cast<uint8_t (*)(uint32_t,uint32_t)>(return_geometry)(gds,0x800F6450u);
    self[0x68u]=reinterpret_cast<uint8_t (*)(uint32_t,uint32_t)>(return_geometry)(gds,0x800F6458u);
    self[0x6Au]=reinterpret_cast<uint8_t (*)(uint32_t,uint32_t)>(return_geometry)(gds,0x800F6460u);
    self[0x6Bu]=reinterpret_cast<uint8_t (*)(uint32_t,uint32_t)>(return_geometry)(gds,0x800F6468u);

    self[0xBE0u]=0xC7u;
    reinterpret_cast<void (*)(uint32_t,uint32_t)>(load_bad)(
        uint32_t(reinterpret_cast<uintptr_t>(self+0xBF0u)),0x800F6470u);
    draft_store_u32(self+0xBC4u,1u);
}

// UNVERIFIED FIRST DRAFT for the adjacent Scrap special-event round reset
// body beginning at 0x80072B10 and returning at 0x80072CAC (0x19C bytes).
extern "C" void ScrapSE_BeginRoundState_FirstDraft(uint8_t *self) {
    const uint32_t game=draft_load_u32(reinterpret_cast<const uint8_t *>(0x801A5B44u));
    draft_store_u32(self+0xBB4u,0u);
    self[0xBC0u]=0;

    const uint32_t elapsed=reinterpret_cast<uint32_t (*)(void)>(0x80029FF0u)();
    const uint32_t fps=draft_load_u32(reinterpret_cast<const uint8_t *>(0x8010C960u));
    const uint32_t random_offset=reinterpret_cast<uint32_t (*)(int32_t,int32_t)>(0x80004C18u)(fps*5u,fps*20u);
    draft_store_u32(self+0xBBCu,elapsed+random_offset);
    *reinterpret_cast<volatile float *>(self+0x64u)=draft_load_f32(0x800F6488u);

    const uint32_t actors=uint32_t(reinterpret_cast<uintptr_t>(self+0x6Cu));
    reinterpret_cast<void (*)(uint32_t,uint32_t)>(0x80079E4Cu)(actors,draft_load_u32(reinterpret_cast<const uint8_t *>(game+0x4F4u)));
    reinterpret_cast<void (*)(uint32_t,uint32_t,uint32_t,uint32_t,uint32_t)>(0x8007A30Cu)(
        actors,0u,uint32_t(reinterpret_cast<uintptr_t>(self+0xBA8u)),
        uint32_t(reinterpret_cast<uintptr_t>(self+0x34u)),uint32_t(reinterpret_cast<uintptr_t>(self+0x58u)));
    draft_store_u32(self+0xBACu,0u);

    if(self[0xBE0u]!=0xC7u){
        const uint32_t camera=draft_load_u32(reinterpret_cast<const uint8_t *>(game+0x3D878u));
        reinterpret_cast<void (*)(uint32_t,uint32_t)>(0x8002B37Cu)(camera,self[0xBE0u]);
        self[0xBE0u]=0xC7u;
    }
    const uint32_t camera_origin=draft_load_u32(reinterpret_cast<const uint8_t *>(game+0x4F8u));
    *reinterpret_cast<volatile float *>(self+0xBE4u)=draft_load_f32(reinterpret_cast<const uint8_t *>(camera_origin));
    *reinterpret_cast<volatile float *>(self+0xBECu)=draft_load_f32(reinterpret_cast<const uint8_t *>(camera_origin+0x14u));

    if(draft_load_u32(self+0xBC4u)!=0u){
        const uint32_t count=draft_load_u32(self+0xBF0u);
        uint32_t record=draft_load_u32(self+0xBF8u);
        for(uint32_t i=0;i<count;++i,record+=0x20u){
            draft_store_u32(self+0xC04u+i*4u,draft_load_u32(reinterpret_cast<const uint8_t *>(record+4u)));
        }
        self[0xC14u]=0;
        const uint32_t actor_count=*reinterpret_cast<const volatile uint8_t *>(game+0x2D874u);
        for(uint32_t i=0;i<actor_count;++i){
            draft_store_u32(self+0xC18u+i*4u,0u);
            draft_store_u32(self+0xC28u+i*4u,0u);
        }
    }

    draft_store_u32(self+0xBC8u,0u);
    const uint32_t audio=draft_load_u32(reinterpret_cast<const uint8_t *>(game+0x2D894u));
    reinterpret_cast<void (*)(uint32_t,uint32_t)>(0x8007B9F8u)(audio,uint32_t(reinterpret_cast<uintptr_t>(self+0xBCCu)));
    draft_store_u32(self+0xBC4u,1u);
}

// UNVERIFIED first draft of the short Scrap audio-event helper at 0x80072CB0.
extern "C" void ScrapSE_RefreshAudioEvent_FirstDraft(uint8_t *self) {
    const uint32_t game=draft_load_u32(reinterpret_cast<const uint8_t *>(0x801A5B44u));
    const uint32_t audio=draft_load_u32(reinterpret_cast<const uint8_t *>(game+0x2D894u));
    reinterpret_cast<void (*)(uint32_t,uint32_t)>(0x8007B9F8u)(
        audio,uint32_t(reinterpret_cast<uintptr_t>(self+0xBCCu)));
}

// UNVERIFIED first draft of Scrap event shutdown at 0x80072CE4.
extern "C" void ScrapSE_StopEvent_FirstDraft(uint8_t *self) {
    const uint32_t game=draft_load_u32(reinterpret_cast<const uint8_t *>(0x801A5B44u));
    draft_store_u32(self+0xBB4u,1u);
    if(self[0xBE0u]!=0xC7u){
        const uint32_t camera=draft_load_u32(reinterpret_cast<const uint8_t *>(game+0x2D878u));
        reinterpret_cast<void (*)(uint32_t,uint32_t)>(0x8002B37Cu)(camera,self[0xBE0u]);
        self[0xBE0u]=0xC7u;
    }
    if(draft_load_u32(self+0xBC8u)!=0u){
        draft_store_u32(self+0xBC8u,0u);
        const uint32_t audio=draft_load_u32(reinterpret_cast<const uint8_t *>(game+0x2D894u));
        reinterpret_cast<void (*)(uint32_t,uint32_t)>(0x8007B9D4u)(
            audio,uint32_t(reinterpret_cast<uintptr_t>(self+0xBCCu)));
    }
}

// UNVERIFIED FIRST DRAFT for the Scrap player/event interaction body at
// 0x80072D68 (0x3FC bytes). The source reconstructs the event gate, actor slot
// bookkeeping, contact bounds, event-start path, camera shake, player freeze,
// and the in-between KnockedOverByForce dispatch.
extern "C" int ScrapSE_ProcessPlayerEvent_FirstDraft(uint8_t *self,
                                                       const uint8_t *actor,
                                                       const float *offset) {
    const uint32_t game=draft_load_u32(reinterpret_cast<const uint8_t *>(0x801A5B44u));
    if(draft_load_u32(self+0xBB4u)!=0u)return 0;
    const uint32_t event_word=draft_load_u32(self+0xC14u);
    const bool contact_phase=event_word!=0u && (event_word&0xFFFF0000u)==0x01000000u;
    const unsigned actor_id=actor[0];
    if(actor_id==0u)return 0;
    const unsigned slot=actor_id-1u;
    uint8_t *actor_flags=self+(contact_phase?0xC18u:0xC18u)+slot*4u;
    const uint32_t prior=draft_load_u32(actor_flags);
    if(prior!=0u)return 0;

    const float *base=reinterpret_cast<const float *>(actor+8u);
    const float radius=draft_load_f32(actor+4u);
    const float x=base[0]+offset[0];
    const float y=base[1]+offset[1];
    const float z=base[2]+offset[2];
    if(y-radius>draft_load_f32(0x800F648Cu) ||
       z+radius>draft_load_f32(0x800F6490u) ||
       z-radius<draft_load_f32(0x800F6494u))return 0;

    const uint32_t player_index=slot;
    const uint32_t player_block=game+player_index*0xB400u;
    const uint8_t player_anim_state=*reinterpret_cast<const volatile uint8_t *>(player_block+0x8C60u);
    auto start_shock=[&](){
        const uint32_t shock=game+actor_id*0xB400u-0x26F0u;
        reinterpret_cast<void (*)(uint32_t,uint8_t)>(0x80046768u)(shock,3u);
    };
    auto freeze_player=[&](){
        const uint32_t player_anim=game+player_index*0xB400u-0xA5A4u;
        reinterpret_cast<void (*)(uint32_t,uint32_t,uint32_t,uint32_t,uint32_t)>(0x8003B8C8u)(
            player_anim,1u,0u,0u,0u);
    };

    if(contact_phase){
        if(self[0xC14u]==1u && x+radius<draft_load_f32(0x800F6498u) &&
           x-radius>draft_load_f32(0x800F649Cu)){
            draft_store_u32(actor_flags,event_word);
            start_shock();
            if(player_anim_state==23u || player_anim_state==24u){
                draft_store_u32(self+0xC28u+slot*4u,1u);
            }else{
                freeze_player();
            }
        }else if(x+radius<=draft_load_f32(0x800F64A0u) &&
                 x-radius>=draft_load_f32(0x800F649Cu)){
            float force[3]={x-draft_load_f32(0x800F64A4u),y,z};
            const float force_scale=draft_load_f32(0x800F649Cu);
            const uint32_t player_anim=game+player_index*0xB400u-0xA5A4u;
            reinterpret_cast<void (*)(uint32_t,const float *,float,float,uint32_t,uint32_t,uint32_t)>(0x8003BEC4u)(
                player_anim,force,force_scale,force_scale,0u,0u,1u);
        }
        return 0;
    }

    if(x+radius>draft_load_f32(0x800F64A8u) ||
       x-radius<draft_load_f32(0x800F649Cu))return 0;
    self[0xC15u]=uint8_t(prior);
    self[0xC14u]=1u;
    draft_store_u32(actor_flags,1u);

    uint8_t level_event[0x20]={};
    const uint32_t audio=draft_load_u32(reinterpret_cast<const uint8_t *>(game+0x2D894u));
    reinterpret_cast<void (*)(uint32_t,uint32_t,int32_t)>(0x8007B7F4u)(
        uint32_t(reinterpret_cast<uintptr_t>(level_event)),audio,3);
    reinterpret_cast<void (*)(uint32_t)>(0x8007C2F0u)(uint32_t(reinterpret_cast<uintptr_t>(level_event)));

    const uint32_t camera=draft_load_u32(reinterpret_cast<const uint8_t *>(game+0x2D878u));
    const uint32_t fps=draft_load_u32(reinterpret_cast<const uint8_t *>(0x8010C960u));
    const uint16_t shake_ticks=uint16_t((fps*4u)&0xFFF0u);
    const float shake_amount=draft_load_f32(0x800F64ACu);
    reinterpret_cast<void (*)(uint32_t,float,uint16_t,uint8_t)>(0x8002AB00u)(
        camera,shake_amount,shake_ticks,3u);
    start_shock();
    if(player_anim_state==23u || player_anim_state==24u){
        draft_store_u32(self+0xC28u+slot*4u,1u);
    }else{
        freeze_player();
    }
    return 0;
}


// UNVERIFIED first draft for OSSetSoundMode at 0x8008CB0C (164 bytes).
// The caller's low mode bit is mapped to SRAM byte +0x11 bit 0x04. A changed
// value commits through UnlockSram(1, 0); an unchanged value unlocks with
// UnlockSram(0, 0). OS interrupt/SRAM operations remain host callbacks.
struct OSSetSoundModeHostDraft {
    void *context;
    volatile uint8_t *sram_image; // cached SRAM image at 0x801ED6A0
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t);
    void (*unlock_sram)(void *, uint32_t, uint32_t);
};

extern "C" void OSSetSoundMode_UnverifiedDraft(
    OSSetSoundModeHostDraft *host, uint32_t requested_mode) {
    if (!host || !host->sram_image || !host->disable_interrupts ||
        !host->restore_interrupts || !host->unlock_sram) {
        return;
    }

    volatile uint8_t *sram = host->sram_image;
    const uint32_t requested_bit = (requested_mode & 1u) << 2;
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    if (sram_draft_load32(sram + 0x48u) != 0u) {
        host->restore_interrupts(host->context, interrupt_state);
    } else {
        sram_draft_store32(sram + 0x44u, interrupt_state);
        sram_draft_store32(sram + 0x48u, 1u);
    }

    const uint8_t prior = sram[0x11u];
    if ((uint32_t(prior) & 0x04u) == requested_bit) {
        host->unlock_sram(host->context, 0u, 0u);
        return;
    }
    sram[0x11u] = uint8_t((prior & uint8_t(~0x04u)) | uint8_t(requested_bit));
    host->unlock_sram(host->context, 1u, 0u);
}

// UNVERIFIED first draft for OSSetWirelessID at 0x8008CC34 (172 bytes).
// The input index addresses 16-bit values in the cached SRAM image beginning
// at +0x30. The routine asks UnlockSram to persist the 0x14-byte wireless
// settings region whether the value changed or not.
struct OSSetWirelessIDHostDraft {
    void *context;
    volatile uint8_t *sram_image; // cached SRAM image at 0x801ED6A0
    size_t sram_image_size;
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t);
    void (*unlock_sram)(void *, uint32_t, uint32_t);
};

extern "C" void OSSetWirelessID_UnverifiedDraft(
    OSSetWirelessIDHostDraft *host, uint32_t index, uint32_t wireless_id) {
    if (!host || !host->sram_image || !host->disable_interrupts ||
        !host->restore_interrupts || !host->unlock_sram) {
        return;
    }

    volatile uint8_t *sram = host->sram_image;
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    if (sram_draft_load32(sram + 0x48u) != 0u) {
        host->restore_interrupts(host->context, interrupt_state);
    } else {
        sram_draft_store32(sram + 0x44u, interrupt_state);
        sram_draft_store32(sram + 0x48u, 1u);
    }

    // The original performs no explicit bounds check; this draft adds a host
    // buffer-size guard to avoid an invalid native-process access.
    const size_t offset = size_t(0x30u) + size_t(index) * 2u;
    if (offset + 2u <= host->sram_image_size) {
        const uint16_t prior = uint16_t((uint16_t(sram[offset]) << 8) | sram[offset + 1u]);
        const uint16_t requested = uint16_t(wireless_id);
        if (prior != requested) {
            sram[offset] = uint8_t(requested >> 8);
            sram[offset + 1u] = uint8_t(requested);
            host->unlock_sram(host->context, 1u, 0x14u);
        } else {
            host->unlock_sram(host->context, 0u, 0x14u);
        }
    } else {
        host->unlock_sram(host->context, 0u, 0x14u);
    }
}

// UNVERIFIED first draft for OSSetGbsMode at 0x8008CD50 (180 bytes).
// Reserved encodings are normalized to zero before the cached SRAM halfword
// at +0x3C is compared and conditionally updated.
struct OSSetGbsModeHostDraft {
    void *context;
    volatile uint8_t *sram_image; // cached SRAM image at 0x801ED6A0
    size_t sram_image_size;
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t);
    void (*unlock_sram)(void *, uint32_t, uint32_t);
};

extern "C" void OSSetGbsMode_UnverifiedDraft(
    OSSetGbsModeHostDraft *host, uint32_t requested_mode) {
    if (!host || !host->sram_image || !host->disable_interrupts ||
        !host->restore_interrupts || !host->unlock_sram) {
        return;
    }

    uint32_t value = requested_mode;
    if ((value & 0x7C00u) == 0x5000u ||
        ((value & 0xFFFFu) & 0x00C0u) == 0x00C0u) {
        value = 0u;
    }
    const size_t offset = 0x3Cu;
    volatile uint8_t *sram = host->sram_image;
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    if (sram_draft_load32(sram + 0x48u) != 0u) {
        host->restore_interrupts(host->context, interrupt_state);
    } else {
        sram_draft_store32(sram + 0x44u, interrupt_state);
        sram_draft_store32(sram + 0x48u, 1u);
    }

    if (offset + 2u <= host->sram_image_size) {
        const uint16_t prior = uint16_t((uint16_t(sram[offset]) << 8) | sram[offset + 1u]);
        const uint16_t requested = uint16_t(value);
        if (requested != prior) {
            sram[offset] = uint8_t(requested >> 8);
            sram[offset + 1u] = uint8_t(requested);
            host->unlock_sram(host->context, 1u, 0x14u);
        } else {
            host->unlock_sram(host->context, 0u, 0x14u);
        }
    } else {
        host->unlock_sram(host->context, 0u, 0x14u);
    }
}

// UNVERIFIED first draft for OSGetGbsMode at 0x8008CCE0 (112 bytes).
// The getter returns the cached SRAM halfword at image offset +0x3C, then
// releases the SRAM lock without requesting a writeback.
extern "C" uint16_t OSGetGbsMode_UnverifiedDraft(OSSetGbsModeHostDraft *host) {
    if (!host || !host->sram_image || !host->disable_interrupts ||
        !host->restore_interrupts || !host->unlock_sram) {
        return 0u;
    }

    volatile uint8_t *sram = host->sram_image;
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    if (sram_draft_load32(sram + 0x48u) != 0u) {
        host->restore_interrupts(host->context, interrupt_state);
    } else {
        sram_draft_store32(sram + 0x44u, interrupt_state);
        sram_draft_store32(sram + 0x48u, 1u);
    }

    uint16_t mode = 0u;
    if (0x3Eu + 2u <= host->sram_image_size) {
        mode = uint16_t((uint16_t(sram[0x3Cu]) << 8) | sram[0x3Du]);
    }
    host->unlock_sram(host->context, 0u, 0x14u);
    return mode;
}

// UNVERIFIED first draft for OSGetWirelessID at 0x8008CBB0 (132 bytes).
// The input index selects a 16-bit value from the cached SRAM table beginning
// at image offset +0x30; the original releases the lock via UnlockSram(0, 0x14).
extern "C" uint16_t OSGetWirelessID_UnverifiedDraft(OSSetWirelessIDHostDraft *host,
                                                      uint32_t index) {
    if (!host || !host->sram_image || !host->disable_interrupts ||
        !host->restore_interrupts || !host->unlock_sram) {
        return 0u;
    }

    volatile uint8_t *sram = host->sram_image;
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    if (sram_draft_load32(sram + 0x48u) != 0u) {
        host->restore_interrupts(host->context, interrupt_state);
    } else {
        sram_draft_store32(sram + 0x44u, interrupt_state);
        sram_draft_store32(sram + 0x48u, 1u);
    }

    const size_t offset = size_t(0x30u) + size_t(index) * 2u;
    uint16_t value = 0u;
    if (offset + 2u <= host->sram_image_size) {
        value = uint16_t((uint16_t(sram[offset]) << 8) | sram[offset + 1u]);
    }
    host->unlock_sram(host->context, 0u, 0x14u);
    return value;
}

// UNVERIFIED first draft for __OSInitSystemCall at 0x8008CE28 (104 bytes).
// The PowerPC routine copies the 0x1C-byte syscall exception handler to
// 0x80000C00, flushes 0x100 bytes, synchronizes, then invalidates 0x100 bytes
// of instruction cache. Addresses and cache primitives are host supplied.
struct OSInitSystemCallHostDraft {
    void *context;
    uint8_t *system_call_vector;
    size_t vector_size;
    const uint8_t *handler_bytes;
    size_t handler_size;
    void (*flush_data_cache)(void *, void *, uint32_t);
    void (*sync)(void *);
    void (*invalidate_instruction_cache)(void *, void *, uint32_t);
};

extern "C" bool OSInitSystemCall_UnverifiedDraft(OSInitSystemCallHostDraft *host) {
    constexpr size_t copied_handler_size = 0x1Cu;
    constexpr uint32_t cache_range_size = 0x100u;
    if (!host || !host->system_call_vector || !host->handler_bytes ||
        !host->flush_data_cache || !host->sync ||
        !host->invalidate_instruction_cache ||
        host->vector_size < cache_range_size ||
        host->handler_size < copied_handler_size) {
        return false;
    }

    std::memcpy(host->system_call_vector, host->handler_bytes, copied_handler_size);
    host->flush_data_cache(host->context, host->system_call_vector, cache_range_size);
    host->sync(host->context);
    host->invalidate_instruction_cache(host->context, host->system_call_vector,
                                       cache_range_size);
    return true;
}

// UNVERIFIED first draft for __OSThreadInit at 0x8008CE90 (344 bytes).
// The interface makes the original OS areas explicit instead of dereferencing
// PowerPC absolute addresses from a native process.
struct OSThreadInitHostDraft {
    void *context;
    volatile uint8_t *os_state;       // base address 0x801ED6F8
    size_t os_state_size;
    volatile uint8_t *low_memory;     // base address 0x80000000
    size_t low_memory_size;
    volatile uint8_t *sentinel_area;  // maps original address 0x8025AFC0
    size_t sentinel_area_size;
    uint32_t current_thread_address;  // original address: os_state + 0x418
    volatile uint32_t *scheduler_words; // SDA globals 0x80259A48, 0x80259A4C, 0x80259A50
    void (*clear_context)(void *, uint32_t);
    void (*set_current_context)(void *, uint32_t);
    void (*register_current_thread)(void *, uint32_t previous, uint32_t current);
    void (*clear_stack)(void *, uint32_t);
};

static void os_thread_store16_be(volatile uint8_t *p, uint16_t v) {
    p[0] = uint8_t(v >> 8); p[1] = uint8_t(v);
}
static void os_thread_store32_be(volatile uint8_t *p, uint32_t v) {
    p[0] = uint8_t(v >> 24); p[1] = uint8_t(v >> 16);
    p[2] = uint8_t(v >> 8); p[3] = uint8_t(v);
}
static uint32_t os_thread_load32_be(const volatile uint8_t *p) {
    return (uint32_t(p[0]) << 24) | (uint32_t(p[1]) << 16) |
           (uint32_t(p[2]) << 8) | uint32_t(p[3]);
}

extern "C" bool OSInitThread_UnverifiedDraft(OSThreadInitHostDraft *host) {
    constexpr size_t state_required = 0x738u;
    constexpr size_t low_memory_required = 0xE8u;
    if (!host || !host->os_state || !host->low_memory || !host->sentinel_area ||
        !host->scheduler_words ||
        !host->clear_context || !host->set_current_context ||
        !host->register_current_thread || !host->clear_stack ||
        host->os_state_size < state_required ||
        host->low_memory_size < low_memory_required || host->sentinel_area_size < 4u) {
        return false;
    }

    volatile uint8_t *state = host->os_state;
    volatile uint8_t *thread = state + 0x418u;
    volatile uint8_t *low = host->low_memory;
    os_thread_store16_be(state + 0x6E0u, 2u);
    os_thread_store16_be(state + 0x6E2u, 1u);
    os_thread_store32_be(state + 0x6E4u, 0u);
    os_thread_store32_be(state + 0x6E8u, 0x10u);
    os_thread_store32_be(state + 0x6ECu, 0x10u);
    os_thread_store32_be(state + 0x6F0u, 0xFFFFFFFFu);
    os_thread_store32_be(state + 0x708u, 0u);
    os_thread_store32_be(state + 0x70Cu, 0u);
    os_thread_store32_be(state + 0x710u, 0u);
    os_thread_store32_be(thread + 0x2E8u, 0u);
    os_thread_store32_be(thread + 0x2ECu, 0u);

    os_thread_store32_be(low + 0xD8u, host->current_thread_address);
    host->clear_context(host->context, host->current_thread_address);
    host->set_current_context(host->context, host->current_thread_address);
    os_thread_store32_be(state + 0x71Cu, 0x8027AFC0u);
    os_thread_store32_be(state + 0x720u, 0x8025AFC0u);
    os_thread_store32_be(host->sentinel_area, 0xDEADBABEu);

    const uint32_t previous_thread = os_thread_load32_be(low + 0xE4u);
    host->register_current_thread(host->context, previous_thread,
                                  host->current_thread_address);
    os_thread_store32_be(low + 0xE4u, host->current_thread_address);
    host->clear_stack(host->context, 0u);
    host->scheduler_words[0] = 0u;
    host->scheduler_words[1] = 0u;

    for (unsigned i = 0; i < 32u; ++i) {
        os_thread_store32_be(state + size_t(i) * 8u, 0u);
        os_thread_store32_be(state + size_t(i) * 8u + 4u, 0u);
    }
    // The original initializes the low-memory queue, then inserts the newly
    // created current thread as its sole head element.
    os_thread_store32_be(low + 0xDCu, host->current_thread_address);
    os_thread_store32_be(low + 0xE0u, 0u);
    os_thread_store32_be(thread + 0x2FCu, 0u);
    os_thread_store32_be(thread + 0x300u, 0u);
    host->clear_context(host->context, 0x801ED6F8u + 0x730u);
    host->scheduler_words[2] = 0u;
    return true;
}

// UNVERIFIED first draft for OSEnableScheduler at 0x8008D044.
// It disables interrupts around a pre-decrement of the shared scheduler
// disable depth, restores the prior interrupt state, and returns the old depth.
struct OSEnableSchedulerHostDraft {
    void *context;
    volatile uint32_t *disable_depth; // SDA global at 0x80259A50
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t);
};

extern "C" uint32_t OSEnableScheduler_UnverifiedDraft(
    OSEnableSchedulerHostDraft *host) {
    if (!host || !host->disable_depth || !host->disable_interrupts ||
        !host->restore_interrupts) {
        return 0u;
    }
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    const uint32_t old_depth = *host->disable_depth;
    *host->disable_depth = old_depth - 1u;
    host->restore_interrupts(host->context, interrupt_state);
    return old_depth;
}

// UNVERIFIED partial draft for the __OSGetEffectivePriority entry at
// 0x8008D0EC, within the inventory's 0x8008D0EC..0x8008D510 fallback span.
// The assembly scans the thread's waiter queue and returns the smaller signed
// priority between the base value at +0x2D4 and each waiting thread's +0x2D0.
struct EffectivePriorityHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
};

extern "C" int32_t OSGetEffectivePriority_UnverifiedDraft(
    EffectivePriorityHostDraft *host, uint32_t thread_address) {
    if (!host || !host->read_u32 || !thread_address) return 0;
    int32_t priority = int32_t(host->read_u32(host->context, thread_address + 0x2D4u));
    uint32_t queue_node = host->read_u32(host->context, thread_address + 0x2F4u);
    while (queue_node) {
        const uint32_t waiter = host->read_u32(host->context, queue_node);
        if (waiter) {
            const int32_t waiter_priority = int32_t(
                host->read_u32(host->context, waiter + 0x2D0u));
            if (waiter_priority < priority) priority = waiter_priority;
        }
        queue_node = host->read_u32(host->context, queue_node + 0x10u);
    }
    return priority;
}

// UNVERIFIED local-routine draft for UnsetRun at 0x8008D084, inside the
// inventory's larger OS scheduler fallback span.
struct UnsetRunHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    volatile uint32_t *priority_bitmap; // SDA global at 0x80259A48
};

extern "C" bool UnsetRun_UnverifiedDraft(UnsetRunHostDraft *host,
                                           uint32_t thread_address) {
    if (!host || !host->read_u32 || !host->write_u32 ||
        !host->priority_bitmap || !thread_address) {
        return false;
    }
    const uint32_t next = host->read_u32(host->context, thread_address + 0x2E0u);
    const uint32_t queue = host->read_u32(host->context, thread_address + 0x2DCu);
    const uint32_t previous = host->read_u32(host->context, thread_address + 0x2E4u);
    if (next) host->write_u32(host->context, next + 0x2E4u, previous);
    else if (queue) host->write_u32(host->context, queue + 4u, previous);
    if (previous) host->write_u32(host->context, previous + 0x2E0u, next);
    else if (queue) host->write_u32(host->context, queue, next);

    if (queue && host->read_u32(host->context, queue) == 0u) {
        const uint32_t priority = host->read_u32(host->context, thread_address + 0x2D0u);
        const uint32_t shift = (31u - priority) & 31u;
        *host->priority_bitmap &= ~(uint32_t(1u) << shift);
    }
    host->write_u32(host->context, thread_address + 0x2DCu, 0u);
    return true;
}

// UNVERIFIED draft for SetEffectivePriority at 0x8008D128, another local
// routine inside the inventory's larger scheduler assembly fallback span.
struct SetEffectivePriorityHostDraft {
    void *context;
    uint32_t ready_queue_base; // original address 0x801ED6F8; 32 x 8-byte queues
    uint32_t (*read_u32)(void *, uint32_t address);
    uint16_t (*read_u16)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    void (*write_u16)(void *, uint32_t address, uint16_t value);
    volatile uint32_t *priority_bitmap;   // SDA global 0x80259A48
    volatile uint32_t *reschedule_pending; // SDA global 0x80259A4C
};

extern "C" uint32_t SetEffectivePriority_UnverifiedDraft(
    SetEffectivePriorityHostDraft *host, uint32_t thread, int32_t new_priority) {
    if (!host || !host->read_u32 || !host->read_u16 || !host->write_u32 ||
        !host->write_u16 || !host->priority_bitmap || !host->reschedule_pending ||
        !thread) return 0u;

    const uint16_t state = host->read_u16(host->context, thread + 0x2C8u);
    if (state == 1u) {
        UnsetRunHostDraft unlink_host={host->context, host->read_u32,
                                      host->write_u32, host->priority_bitmap};
        UnsetRun_UnverifiedDraft(&unlink_host, thread);
        host->write_u32(host->context, thread + 0x2D0u, uint32_t(new_priority));
        const uint32_t queue = host->ready_queue_base + uint32_t(new_priority) * 8u;
        const uint32_t tail = host->read_u32(host->context, queue + 4u);
        host->write_u32(host->context, thread + 0x2DCu, queue);
        if (tail) host->write_u32(host->context, tail + 0x2E0u, thread);
        else host->write_u32(host->context, queue, thread);
        host->write_u32(host->context, thread + 0x2E4u, tail);
        host->write_u32(host->context, thread + 0x2E0u, 0u);
        host->write_u32(host->context, queue + 4u, thread);
        const uint32_t shift=(31u-uint32_t(new_priority))&31u;
        *host->priority_bitmap |= uint32_t(1u)<<shift;
        *host->reschedule_pending=1u;
        return 0u;
    }
    if (state != 2u && state != 4u) return 0u;

    uint32_t next=host->read_u32(host->context,thread+0x2E0u);
    uint32_t previous=host->read_u32(host->context,thread+0x2E4u);
    const uint32_t queue=host->read_u32(host->context,thread+0x2DCu);
    if (!queue) return 0u;
    if (next) host->write_u32(host->context,next+0x2E4u,previous);
    else host->write_u32(host->context,queue+4u,previous);
    if (previous) host->write_u32(host->context,previous+0x2E0u,next);
    else host->write_u32(host->context,queue,next);
    host->write_u32(host->context,thread+0x2D0u,uint32_t(new_priority));

    uint32_t at=host->read_u32(host->context,queue);
    while(at && int32_t(host->read_u32(host->context,at+0x2D0u))<=new_priority)
        at=host->read_u32(host->context,at+0x2E0u);
    if (!at) {
        const uint32_t tail=host->read_u32(host->context,queue+4u);
        if (tail) host->write_u32(host->context,tail+0x2E0u,thread);
        else host->write_u32(host->context,queue,thread);
        host->write_u32(host->context,thread+0x2E4u,tail);
        host->write_u32(host->context,thread+0x2E0u,0u);
        host->write_u32(host->context,queue+4u,thread);
    } else {
        previous=host->read_u32(host->context,at+0x2E4u);
        host->write_u32(host->context,thread+0x2E0u,at);
        host->write_u32(host->context,at+0x2E4u,thread);
        host->write_u32(host->context,thread+0x2E4u,previous);
        if (previous) host->write_u32(host->context,previous+0x2E0u,thread);
        else host->write_u32(host->context,queue,thread);
    }
    const uint32_t waiting_on=host->read_u32(host->context,thread+0x2F0u);
    return waiting_on ? host->read_u32(host->context,waiting_on+8u) : 0u;
}

// UNVERIFIED draft for SelectThread at 0x8008D2E8, within the scheduler
// fallback span. Context and interrupt primitives are explicit host services.
struct SelectThreadHostDraft {
    void *context;
    uint32_t ready_queue_base;
    uint32_t idle_context_address;
    volatile uint32_t *scheduler_disable_depth;
    volatile uint32_t *priority_bitmap;
    volatile uint32_t *reschedule_pending;
    uint32_t (*read_u32)(void *, uint32_t address);
    uint16_t (*read_u16)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    void (*write_u16)(void *, uint32_t address, uint16_t value);
    uint32_t (*get_current_context)(void *);
    int32_t (*save_context)(void *, uint32_t thread);
    void (*thread_switch)(void *, uint32_t old_thread, uint32_t new_thread);
    void (*clear_context)(void *, uint32_t context);
    void (*set_current_context)(void *, uint32_t context);
    void (*load_context)(void *, uint32_t thread);
    void (*enable_interrupts)(void *);
    void (*disable_interrupts)(void *);
    bool (*wait_for_interrupt)(void *); // bounds the idle wait for host use
};

extern "C" uint32_t SelectThread_UnverifiedDraft(SelectThreadHostDraft *host,
                                                   int32_t force_switch) {
    if (!host || !host->scheduler_disable_depth || !host->priority_bitmap ||
        !host->reschedule_pending || !host->read_u32 || !host->read_u16 ||
        !host->write_u32 || !host->write_u16 || !host->get_current_context ||
        !host->save_context || !host->thread_switch || !host->clear_context ||
        !host->set_current_context ||
        !host->load_context || !host->enable_interrupts ||
        !host->disable_interrupts || !host->wait_for_interrupt) return 0u;
    if (int32_t(*host->scheduler_disable_depth) > 0) return 0u;

    uint32_t current=host->read_u32(host->context,0x800000E4u);
    if (host->get_current_context(host->context) != current) return 0u;
    if (current && host->read_u16(host->context,current+0x2C8u)==2u) {
        const uint32_t bitmap=*host->priority_bitmap;
        unsigned top=0u;
        while(top<32u && !(bitmap & (uint32_t(0x80000000u)>>top))) ++top;
        const int32_t current_priority=int32_t(host->read_u32(host->context,current+0x2D0u));
        if (!force_switch && top<32u && current_priority<=int32_t(top)) return 0u;
        const uint32_t queue=host->ready_queue_base+uint32_t(current_priority)*8u;
        host->write_u16(host->context,current+0x2C8u,1u);
        host->write_u32(host->context,current+0x2DCu,queue);
        const uint32_t tail=host->read_u32(host->context,queue+4u);
        if (tail) host->write_u32(host->context,tail+0x2E0u,current);
        else host->write_u32(host->context,queue,current);
        host->write_u32(host->context,current+0x2E4u,tail);
        host->write_u32(host->context,current+0x2E0u,0u);
        host->write_u32(host->context,queue+4u,current);
        *host->priority_bitmap |= uint32_t(0x80000000u)>>uint32_t(current_priority);
        *host->reschedule_pending=1u;
    }

    if (current && !(host->read_u16(host->context,current+0x1A2u)&2u) &&
        host->save_context(host->context,current)!=0) return 0u;

    if (*host->priority_bitmap==0u) {
        host->thread_switch(host->context,current,0u);
        host->write_u32(host->context,0x800000E4u,0u);
        host->set_current_context(host->context,host->idle_context_address);
        do {
            host->enable_interrupts(host->context);
            if (!host->wait_for_interrupt(host->context)) return 0u;
            host->disable_interrupts(host->context);
        } while (*host->priority_bitmap==0u);
        host->clear_context(host->context,host->idle_context_address);
    }
    *host->reschedule_pending=0u;
    const uint32_t bitmap=*host->priority_bitmap;
    unsigned priority=0u;
    while(priority<32u && !(bitmap & (uint32_t(0x80000000u)>>priority))) ++priority;
    if(priority>=32u) return 0u;
    const uint32_t queue=host->ready_queue_base+priority*8u;
    const uint32_t next=host->read_u32(host->context,queue);
    if(!next) return 0u;
    const uint32_t following=host->read_u32(host->context,next+0x2E0u);
    if(following) host->write_u32(host->context,following+0x2E4u,0u);
    else host->write_u32(host->context,queue+4u,0u);
    host->write_u32(host->context,queue,following);
    if(!following) *host->priority_bitmap &= ~(uint32_t(0x80000000u)>>priority);
    host->write_u32(host->context,next+0x2DCu,0u);
    host->write_u16(host->context,next+0x2C8u,2u);
    host->thread_switch(host->context,current,next);
    host->write_u32(host->context,0x800000E4u,next);
    host->set_current_context(host->context,next);
    host->load_context(host->context,next);
    return next;
}

// UNVERIFIED first draft for __OSReschedule at 0x8008D510 (48 bytes).
// The assembly dispatches SelectThread(0) only when the deferred-reschedule
// SDA flag is nonzero; SelectThread owns all scheduling and context switching.
extern "C" void OSReschedule_UnverifiedDraft(SelectThreadHostDraft *host) {
    if (!host || !host->reschedule_pending || !*host->reschedule_pending) return;
    SelectThread_UnverifiedDraft(host, 0);
}

// UNVERIFIED first draft for OSCreateThread at 0x8008D540. Original memory,
// context initialization and interrupt state are supplied by the host layer.
struct OSCreateThreadHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    uint16_t (*read_u16)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    void (*write_u16)(void *, uint32_t address, uint16_t value);
    void (*init_context)(void *, uint32_t thread, uint32_t entry, uint32_t stack_top);
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t state);
    uint32_t exit_trampoline_address; // original local helper at 0x8008D728
    uint32_t exception_stack_global; // original address 0x801ED690
    uint32_t exception_flags;        // SDA word originally at 0x802594F0
};

extern "C" bool OSCreateThread_UnverifiedDraft(
    OSCreateThreadHostDraft *host, uint32_t thread, uint32_t entry,
    uint32_t argument, uint32_t stack_top, uint32_t stack_size,
    int32_t priority, uint32_t flags) {
    if (!host || !host->read_u32 || !host->read_u16 || !host->write_u32 ||
        !host->write_u16 || !host->init_context || !host->disable_interrupts ||
        !host->restore_interrupts || !thread || priority<0 || priority>31) return false;

    host->write_u16(host->context,thread+0x2C8u,1u);
    host->write_u16(host->context,thread+0x2CAu,uint16_t(flags&1u));
    host->write_u32(host->context,thread+0x2D4u,uint32_t(priority));
    host->write_u32(host->context,thread+0x2D0u,uint32_t(priority));
    host->write_u32(host->context,thread+0x2CCu,1u);
    host->write_u32(host->context,thread+0x2D8u,0xFFFFFFFFu);
    host->write_u32(host->context,thread+0x2F0u,0u);
    host->write_u32(host->context,thread+0x2ECu,0u);
    host->write_u32(host->context,thread+0x2E8u,0u);
    host->write_u32(host->context,thread+0x2F8u,0u);
    host->write_u32(host->context,thread+0x2F4u,0u);

    const uint32_t aligned_top=stack_top&~7u;
    host->init_context(host->context,thread,entry,aligned_top-8u);
    host->write_u32(host->context,thread+0x84u,host->exit_trampoline_address);
    host->write_u32(host->context,thread+0x0Cu,argument);
    host->write_u32(host->context,thread+0x304u,stack_top);
    const uint32_t stack_bottom=stack_top-stack_size;
    host->write_u32(host->context,thread+0x308u,stack_bottom);
    host->write_u32(host->context,stack_bottom,0xDEADBABEu);
    host->write_u32(host->context,thread+0x30Cu,0u);
    host->write_u32(host->context,thread+0x310u,0u);
    host->write_u32(host->context,thread+0x314u,0u);

    const uint32_t irq=host->disable_interrupts(host->context);
    if (host->exception_stack_global &&
        host->read_u32(host->context,host->exception_stack_global)!=0u) {
        host->write_u32(host->context,thread+0x19Cu,
            host->read_u32(host->context,thread+0x19Cu)|0x900u);
        host->write_u16(host->context,thread+0x1A2u,
            uint16_t(host->read_u16(host->context,thread+0x1A2u)|1u));
        host->write_u32(host->context,thread+0x194u,(host->exception_flags&0xF8u)|4u);
        const uint16_t saved_fields[]={
            0x094,0x090,0x1CC,0x1C8,0x09C,0x098,0x1D4,0x1D0,
            0x0A4,0x0A0,0x1DC,0x1D8,0x0AC,0x0A8,0x1E4,0x1E0,
            0x0B4,0x0B0,0x1EC,0x1E8,0x0BC,0x0B8,0x1F4,0x1F0,
            0x0C4,0x0C0,0x1FC,0x1F8,0x0CC,0x0C8,0x204,0x200};
        for(unsigned bank=0;bank<4u;++bank)
            for(uint16_t field:saved_fields)
                host->write_u32(host->context,thread+bank*0x40u+field,0xFFFFFFFFu);
    }

    uint32_t previous=host->read_u32(host->context,0x800000E0u);
    if(previous) host->write_u32(host->context,previous+0x2FCu,thread);
    else host->write_u32(host->context,0x800000DCu,thread);
    host->write_u32(host->context,thread+0x300u,previous);
    host->write_u32(host->context,thread+0x2FCu,0u);
    host->write_u32(host->context,0x800000E0u,thread);
    host->restore_interrupts(host->context,irq);
    return true;
}

// UNVERIFIED local trampoline draft at 0x8008D728, embedded in the
// OSCreateThread fallback span. It handles detached-thread removal versus
// joinable exit state, then routes cleanup, wakeup and rescheduling to hosts.
struct OSThreadReturnHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    uint16_t (*read_u16)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    void (*write_u16)(void *, uint32_t address, uint16_t value);
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t state);
    void (*clear_context)(void *, uint32_t thread);
    void (*thread_exit_cleanup)(void *, uint32_t thread); // func_8008E980
    void (*wakeup_thread_queue)(void *, uint32_t queue); // OSWakeupThread
    void (*select_thread)(void *, int32_t force_switch); // SelectThread(0)
    volatile uint32_t *reschedule_pending; // SDA global 0x80259A4C
};

extern "C" void OSThreadReturn_UnverifiedDraft(OSThreadReturnHostDraft *host,
                                                 uint32_t return_value) {
    if (!host || !host->read_u32 || !host->read_u16 || !host->write_u32 ||
        !host->write_u16 || !host->disable_interrupts || !host->restore_interrupts ||
        !host->clear_context || !host->thread_exit_cleanup ||
        !host->wakeup_thread_queue || !host->select_thread ||
        !host->reschedule_pending) return;

    const uint32_t irq=host->disable_interrupts(host->context);
    const uint32_t thread=host->read_u32(host->context,0x800000E4u);
    if (!thread) { host->restore_interrupts(host->context,irq); return; }
    host->clear_context(host->context,thread);
    if (host->read_u16(host->context,thread+0x2CAu)&1u) {
        const uint32_t previous=host->read_u32(host->context,thread+0x2FCu);
        const uint32_t next=host->read_u32(host->context,thread+0x300u);
        if (previous) host->write_u32(host->context,previous+0x300u,next);
        else host->write_u32(host->context,0x800000E0u,next);
        if (next) host->write_u32(host->context,next+0x2FCu,previous);
        else host->write_u32(host->context,0x800000DCu,previous);
        host->write_u16(host->context,thread+0x2C8u,0u);
    } else {
        host->write_u16(host->context,thread+0x2C8u,8u);
        host->write_u32(host->context,thread+0x2D8u,return_value);
    }
    host->thread_exit_cleanup(host->context,thread);
    host->wakeup_thread_queue(host->context,thread+0x2E8u);
    *host->reschedule_pending=1u;
    if (*host->reschedule_pending) host->select_thread(host->context,0);
    host->restore_interrupts(host->context,irq);
}

// UNVERIFIED first source draft for OSCancelThread at 0x8008D80C (444 bytes).
// The host functions stand in for the SDK scheduler/context helpers; no
// inventory credit is claimed until this routine is independently verified.
struct OSCancelThreadHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    uint16_t (*read_u16)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    void (*write_u16)(void *, uint32_t address, uint16_t value);
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t state);
    void (*unset_run)(void *, uint32_t thread);
    int32_t (*get_effective_priority)(void *, uint32_t thread);
    uint32_t (*set_effective_priority)(void *, uint32_t thread, int32_t priority);
    void (*clear_context)(void *, uint32_t thread);
    void (*thread_exit_cleanup)(void *, uint32_t thread); // func_8008E980
    void (*wakeup_thread_queue)(void *, uint32_t queue); // OSWakeupThread
    void (*select_thread)(void *, int32_t force_switch); // SelectThread(0)
};

extern "C" void OSCancelThread_UnverifiedDraft(OSCancelThreadHostDraft *host,
                                                   uint32_t thread) {
    if (!host || !host->read_u32 || !host->read_u16 || !host->write_u32 ||
        !host->write_u16 || !host->disable_interrupts ||
        !host->restore_interrupts || !host->unset_run ||
        !host->get_effective_priority || !host->set_effective_priority ||
        !host->clear_context || !host->thread_exit_cleanup ||
        !host->wakeup_thread_queue || !host->select_thread) return;

    const uint32_t irq=host->disable_interrupts(host->context);
    const uint16_t state=host->read_u16(host->context,thread+0x2C8u);
    if (state==3u || state==0u || state>=5u) {
        host->restore_interrupts(host->context,irq);
        return;
    }

    if (state==1u) {
        if (host->read_u32(host->context,thread+0x2CCu)==0u)
            host->unset_run(host->context,thread);
    } else if (state==2u) {
        host->write_u32(host->context,0x80259A4Cu,1u);
    } else if (state==4u) {
        const uint32_t next=host->read_u32(host->context,thread+0x2E0u);
        const uint32_t previous=host->read_u32(host->context,thread+0x2E4u);
        const uint32_t queue=host->read_u32(host->context,thread+0x2DCu);
        if (next) host->write_u32(host->context,next+0x2E4u,previous);
        else host->write_u32(host->context,queue+4u,previous);
        if (previous) host->write_u32(host->context,previous+0x2E0u,next);
        else host->write_u32(host->context,queue,next);
        host->write_u32(host->context,thread+0x2DCu,0u);

        if (host->read_u32(host->context,thread+0x2CCu)==0u) {
            const uint32_t object=host->read_u32(host->context,thread+0x2F0u);
            if (object) {
                uint32_t waiter=host->read_u32(host->context,object+8u);
                while (waiter && host->read_u32(host->context,waiter+0x2CCu)==0u) {
                    const int32_t priority=host->get_effective_priority(host->context,waiter);
                    if (int32_t(host->read_u32(host->context,waiter+0x2D0u))==priority) break;
                    waiter=host->set_effective_priority(host->context,waiter,priority);
                }
            }
        }
    }

    host->clear_context(host->context,thread);
    if (host->read_u16(host->context,thread+0x2CAu)&1u) {
        const uint32_t previous=host->read_u32(host->context,thread+0x2FCu);
        const uint32_t next=host->read_u32(host->context,thread+0x300u);
        if (previous) host->write_u32(host->context,previous+0x300u,next);
        else host->write_u32(host->context,0x800000E0u,next);
        if (next) host->write_u32(host->context,next+0x2FCu,previous);
        else host->write_u32(host->context,0x800000DCu,previous);
        host->write_u16(host->context,thread+0x2C8u,0u);
    } else {
        host->write_u16(host->context,thread+0x2C8u,8u);
    }
    host->thread_exit_cleanup(host->context,thread);
    host->wakeup_thread_queue(host->context,thread+0x2E8u);
    if (host->read_u32(host->context,0x80259A4Cu)!=0u)
        host->select_thread(host->context,0);
    host->restore_interrupts(host->context,irq);
}

// UNVERIFIED first source draft for OSResumeThread at 0x8008D9C8 (648 bytes).
// Scheduler queues and SDA globals are accessed through the host's memory
// callbacks. This draft is not included in verified inventory credit.
struct OSResumeThreadHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    uint16_t (*read_u16)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    void (*write_u16)(void *, uint32_t address, uint16_t value);
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t state);
    int32_t (*get_effective_priority)(void *, uint32_t thread);
    uint32_t (*set_effective_priority)(void *, uint32_t thread, int32_t priority);
    void (*select_thread)(void *, int32_t force_switch);
};

extern "C" int32_t OSResumeThread_UnverifiedDraft(OSResumeThreadHostDraft *host,
                                                      uint32_t thread) {
    if (!host || !host->read_u32 || !host->read_u16 || !host->write_u32 ||
        !host->write_u16 || !host->disable_interrupts ||
        !host->restore_interrupts || !host->get_effective_priority ||
        !host->set_effective_priority ||
        !host->select_thread) return 0;

    const uint32_t irq=host->disable_interrupts(host->context);
    const int32_t old_suspend=int32_t(host->read_u32(host->context,thread+0x2CCu));
    int32_t suspend=old_suspend-1;
    host->write_u32(host->context,thread+0x2CCu,uint32_t(suspend));
    if (suspend<0) {
        host->write_u32(host->context,thread+0x2CCu,0u);
        host->restore_interrupts(host->context,irq);
        return old_suspend;
    }
    if (suspend!=0) {
        host->restore_interrupts(host->context,irq);
        return old_suspend;
    }

    const uint16_t state=host->read_u16(host->context,thread+0x2C8u);
    if (state==1u) {
        int32_t priority=int32_t(host->read_u32(host->context,thread+0x2D4u));
        for (uint32_t node=host->read_u32(host->context,thread+0x2F4u);node;
             node=host->read_u32(host->context,node+0x10u)) {
            const uint32_t waiter=host->read_u32(host->context,node);
            if (waiter) {
                const int32_t inherited=int32_t(host->read_u32(host->context,waiter+0x2D0u));
                if (inherited<priority) priority=inherited;
            }
        }
        host->write_u32(host->context,thread+0x2D0u,uint32_t(priority));
        const uint32_t queue=0x801ED6F8u+(uint32_t(priority)<<3);
        host->write_u32(host->context,thread+0x2DCu,queue);
        const uint32_t tail=host->read_u32(host->context,queue+4u);
        if (tail) host->write_u32(host->context,tail+0x2E0u,thread);
        else host->write_u32(host->context,queue,thread);
        host->write_u32(host->context,thread+0x2E4u,tail);
        host->write_u32(host->context,thread+0x2E0u,0u);
        host->write_u32(host->context,queue+4u,thread);
        const uint32_t shift=(31u-uint32_t(priority))&31u;
        host->write_u32(host->context,0x80259A48u,
            host->read_u32(host->context,0x80259A48u)|(1u<<shift));
        host->write_u32(host->context,0x80259A4Cu,1u);
    } else if (state==4u) {
        const uint32_t next=host->read_u32(host->context,thread+0x2E0u);
        const uint32_t previous=host->read_u32(host->context,thread+0x2E4u);
        const uint32_t queue=host->read_u32(host->context,thread+0x2DCu);
        if (next) host->write_u32(host->context,next+0x2E4u,previous);
        else host->write_u32(host->context,queue+4u,previous);
        if (previous) host->write_u32(host->context,previous+0x2E0u,next);
        else host->write_u32(host->context,queue,next);

        int32_t priority=int32_t(host->read_u32(host->context,thread+0x2D4u));
        for (uint32_t node=host->read_u32(host->context,thread+0x2F4u);node;
             node=host->read_u32(host->context,node+0x10u)) {
            const uint32_t waiter=host->read_u32(host->context,node);
            if (waiter) {
                const int32_t inherited=int32_t(host->read_u32(host->context,waiter+0x2D0u));
                if (inherited<priority) priority=inherited;
            }
        }
        host->write_u32(host->context,thread+0x2D0u,uint32_t(priority));
        uint32_t current=host->read_u32(host->context,queue);
        while (current && int32_t(host->read_u32(host->context,current+0x2D0u))<=priority)
            current=host->read_u32(host->context,current+0x2E0u);
        if (!current) {
            const uint32_t tail=host->read_u32(host->context,queue+4u);
            if (tail) host->write_u32(host->context,tail+0x2E0u,thread);
            else host->write_u32(host->context,queue,thread);
            host->write_u32(host->context,thread+0x2E4u,tail);
            host->write_u32(host->context,thread+0x2E0u,0u);
            host->write_u32(host->context,queue+4u,thread);
        } else {
            host->write_u32(host->context,thread+0x2E0u,current);
            const uint32_t before=host->read_u32(host->context,current+0x2E4u);
            host->write_u32(host->context,current+0x2E4u,thread);
            host->write_u32(host->context,thread+0x2E4u,before);
            if (before) host->write_u32(host->context,before+0x2E0u,thread);
            else host->write_u32(host->context,queue,thread);
        }

        const uint32_t object=host->read_u32(host->context,thread+0x2F0u);
        if (object) {
            uint32_t owner=host->read_u32(host->context,object+8u);
            while (owner && int32_t(host->read_u32(host->context,owner+0x2CCu))<=0) {
                const int32_t effective=host->get_effective_priority(host->context,owner);
                if (int32_t(host->read_u32(host->context,owner+0x2D0u))==effective) break;
                owner=host->set_effective_priority(host->context,owner,effective);
            }
        }
    }

    if (host->read_u32(host->context,0x80259A4Cu)!=0u)
        host->select_thread(host->context,0);
    host->restore_interrupts(host->context,irq);
    return old_suspend;
}

// UNVERIFIED first source draft for OSSuspendThread at 0x8008DC50 (368 bytes).
struct OSSuspendThreadHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    uint16_t (*read_u16)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    void (*write_u16)(void *, uint32_t address, uint16_t value);
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t state);
    void (*unset_run)(void *, uint32_t thread);
    int32_t (*get_effective_priority)(void *, uint32_t thread);
    uint32_t (*set_effective_priority)(void *, uint32_t thread, int32_t priority);
    void (*select_thread)(void *, int32_t force_switch);
};

extern "C" int32_t OSSuspendThread_UnverifiedDraft(OSSuspendThreadHostDraft *host,
                                                       uint32_t thread) {
    if (!host || !host->read_u32 || !host->read_u16 || !host->write_u32 ||
        !host->write_u16 || !host->disable_interrupts ||
        !host->restore_interrupts || !host->unset_run ||
        !host->get_effective_priority || !host->set_effective_priority ||
        !host->select_thread) return 0;

    const uint32_t irq=host->disable_interrupts(host->context);
    const int32_t old_suspend=int32_t(host->read_u32(host->context,thread+0x2CCu));
    host->write_u32(host->context,thread+0x2CCu,uint32_t(old_suspend+1));
    if (old_suspend==0) {
        const uint16_t state=host->read_u16(host->context,thread+0x2C8u);
        if (state==1u) {
            host->unset_run(host->context,thread);
        } else if (state==2u) {
            host->write_u32(host->context,0x80259A4Cu,1u);
            host->write_u16(host->context,thread+0x2C8u,1u);
        } else if (state==4u) {
            const uint32_t next=host->read_u32(host->context,thread+0x2E0u);
            const uint32_t previous=host->read_u32(host->context,thread+0x2E4u);
            const uint32_t queue=host->read_u32(host->context,thread+0x2DCu);
            if (next) host->write_u32(host->context,next+0x2E4u,previous);
            else host->write_u32(host->context,queue+4u,previous);
            if (previous) host->write_u32(host->context,previous+0x2E0u,next);
            else host->write_u32(host->context,queue,next);

            host->write_u32(host->context,thread+0x2D0u,32u);
            const uint32_t tail=host->read_u32(host->context,queue+4u);
            if (tail) host->write_u32(host->context,tail+0x2E0u,thread);
            else host->write_u32(host->context,queue,thread);
            host->write_u32(host->context,thread+0x2E4u,tail);
            host->write_u32(host->context,thread+0x2E0u,0u);
            host->write_u32(host->context,queue+4u,thread);

            const uint32_t object=host->read_u32(host->context,thread+0x2F0u);
            if (object) {
                uint32_t owner=host->read_u32(host->context,object+8u);
                while (owner && int32_t(host->read_u32(host->context,owner+0x2CCu))<=0) {
                    const int32_t effective=host->get_effective_priority(host->context,owner);
                    if (int32_t(host->read_u32(host->context,owner+0x2D0u))==effective) break;
                    owner=host->set_effective_priority(host->context,owner,effective);
                }
            }
        }
        if (host->read_u32(host->context,0x80259A4Cu)!=0u)
            host->select_thread(host->context,0);
    }
    host->restore_interrupts(host->context,irq);
    return old_suspend;
}

// UNVERIFIED first source draft for OSSleepThread at 0x8008DDC0 (236 bytes).
struct OSSleepThreadHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    uint16_t (*read_u16)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    void (*write_u16)(void *, uint32_t address, uint16_t value);
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t state);
    void (*select_thread)(void *, int32_t force_switch);
};

extern "C" void OSSleepThread_UnverifiedDraft(OSSleepThreadHostDraft *host,
                                                  uint32_t queue) {
    if (!host || !host->read_u32 || !host->read_u16 || !host->write_u32 ||
        !host->write_u16 || !host->disable_interrupts ||
        !host->restore_interrupts || !host->select_thread) return;

    const uint32_t irq=host->disable_interrupts(host->context);
    const uint32_t thread=host->read_u32(host->context,0x800000E4u);
    host->write_u16(host->context,thread+0x2C8u,4u);
    host->write_u32(host->context,thread+0x2DCu,queue);

    uint32_t current=host->read_u32(host->context,queue);
    const int32_t priority=int32_t(host->read_u32(host->context,thread+0x2D0u));
    while (current && int32_t(host->read_u32(host->context,current+0x2D0u))<=priority)
        current=host->read_u32(host->context,current+0x2E0u);
    if (!current) {
        const uint32_t tail=host->read_u32(host->context,queue+4u);
        if (tail) host->write_u32(host->context,tail+0x2E0u,thread);
        else host->write_u32(host->context,queue,thread);
        host->write_u32(host->context,thread+0x2E4u,tail);
        host->write_u32(host->context,thread+0x2E0u,0u);
        host->write_u32(host->context,queue+4u,thread);
    } else {
        host->write_u32(host->context,thread+0x2E0u,current);
        const uint32_t previous=host->read_u32(host->context,current+0x2E4u);
        host->write_u32(host->context,current+0x2E4u,thread);
        host->write_u32(host->context,thread+0x2E4u,previous);
        if (previous) host->write_u32(host->context,previous+0x2E0u,thread);
        else host->write_u32(host->context,queue,thread);
    }
    host->write_u32(host->context,0x80259A4Cu,1u);
    if (host->read_u32(host->context,0x80259A4Cu)!=0u)
        host->select_thread(host->context,0);
    host->restore_interrupts(host->context,irq);
}

// UNVERIFIED first source draft for OSWakeupThread at 0x8008DEAC (260 bytes).
struct OSWakeupThreadHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    uint16_t (*read_u16)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    void (*write_u16)(void *, uint32_t address, uint16_t value);
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t state);
    void (*select_thread)(void *, int32_t force_switch);
};

extern "C" void OSWakeupThread_UnverifiedDraft(OSWakeupThreadHostDraft *host,
                                                   uint32_t queue) {
    if (!host || !host->read_u32 || !host->read_u16 || !host->write_u32 ||
        !host->write_u16 || !host->disable_interrupts ||
        !host->restore_interrupts || !host->select_thread) return;

    const uint32_t irq=host->disable_interrupts(host->context);
    for (uint32_t thread=host->read_u32(host->context,queue);thread;
         thread=host->read_u32(host->context,queue)) {
        const uint32_t next=host->read_u32(host->context,thread+0x2E0u);
        if (next) host->write_u32(host->context,next+0x2E4u,0u);
        else host->write_u32(host->context,queue+4u,0u);
        host->write_u32(host->context,queue,next);
        host->write_u16(host->context,thread+0x2C8u,1u);

        if (int32_t(host->read_u32(host->context,thread+0x2CCu))<=0) {
            const int32_t priority=int32_t(host->read_u32(host->context,thread+0x2D0u));
            const uint32_t ready_queue=0x801ED6F8u+(uint32_t(priority)<<3);
            host->write_u32(host->context,thread+0x2DCu,ready_queue);
            const uint32_t tail=host->read_u32(host->context,ready_queue+4u);
            if (tail) host->write_u32(host->context,tail+0x2E0u,thread);
            else host->write_u32(host->context,ready_queue,thread);
            host->write_u32(host->context,thread+0x2E4u,tail);
            host->write_u32(host->context,thread+0x2E0u,0u);
            host->write_u32(host->context,ready_queue+4u,thread);
            const uint32_t shift=(31u-uint32_t(priority))&31u;
            host->write_u32(host->context,0x80259A48u,
                host->read_u32(host->context,0x80259A48u)|(1u<<shift));
            host->write_u32(host->context,0x80259A4Cu,1u);
        }
    }
    if (host->read_u32(host->context,0x80259A4Cu)!=0u)
        host->select_thread(host->context,0);
    host->restore_interrupts(host->context,irq);
}

// UNVERIFIED first source draft for func_8008E04C (0x8008E04C, 1872 bytes).
// This is an OS thread/scheduler invariant checker; diagnostic leaves are host
// callbacks, and no inventory credit is claimed for this source reconstruction.
struct OSCheckThreadsHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    uint16_t (*read_u16)(void *, uint32_t address);
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t state);
    int32_t (*check_queue)(void *, uint32_t queue); // func_8008DFB0
    int32_t (*check_thread_stack)(void *, uint32_t thread); // func_8008EB28
    int32_t (*check_thread_wait_state)(void *, uint32_t thread); // func_8008EAF0
    void (*report_and_panic)(void *, uint32_t format_address, uint32_t line);
};

static int32_t OSCheckThreadsEffectivePriority_UnverifiedDraft(
    const OSCheckThreadsHostDraft *host,uint32_t thread) {
    int32_t priority=int32_t(host->read_u32(host->context,thread+0x2D4u));
    for (uint32_t node=host->read_u32(host->context,thread+0x2F4u);node;
         node=host->read_u32(host->context,node+0x10u)) {
        const uint32_t waiter=host->read_u32(host->context,node);
        if (waiter) {
            const int32_t inherited=int32_t(host->read_u32(host->context,waiter+0x2D0u));
            if (inherited<priority) priority=inherited;
        }
    }
    return priority;
}

static bool OSCheckThreadsQueueContains_UnverifiedDraft(
    const OSCheckThreadsHostDraft *host,uint32_t queue,uint32_t thread) {
    for (uint32_t current=host->read_u32(host->context,queue);current;
         current=host->read_u32(host->context,current+0x2E0u)) {
        if (current==thread) return true;
    }
    return false;
}

extern "C" uint32_t OSCheckThreads_UnverifiedDraft(OSCheckThreadsHostDraft *host) {
    if (!host || !host->read_u32 || !host->read_u16 ||
        !host->disable_interrupts || !host->restore_interrupts ||
        !host->check_queue || !host->check_thread_stack ||
        !host->check_thread_wait_state || !host->report_and_panic) return 0;

    constexpr uint32_t kReadyQueues=0x801ED6F8u;
    constexpr uint32_t kReadyBitmap=0x80259A48u;
    constexpr uint32_t kThreadHead=0x800000DCu;
    constexpr uint32_t kThreadTail=0x800000E0u;
    constexpr uint32_t kMessageTable=0x80185368u;

    const uint32_t irq=host->disable_interrupts(host->context);
    const uint32_t ready_bits=host->read_u32(host->context,kReadyBitmap);
    for (uint32_t priority=0;priority<32u;++priority) {
        const uint32_t queue=kReadyQueues+priority*8u;
        const uint32_t mask=1u<<(31u-priority);
        const bool marked=(ready_bits&mask)!=0;
        const bool has_head=host->read_u32(host->context,queue)!=0;
        const bool has_tail=host->read_u32(host->context,queue+4u)!=0;
        if (marked && (!has_head || !has_tail))
            host->report_and_panic(host->context,kMessageTable,0x5C1u);
        if (!marked && (has_head || has_tail))
            host->report_and_panic(host->context,kMessageTable+0x6Cu,0x5C6u);
        if (!host->check_queue(host->context,queue))
            host->report_and_panic(host->context,kMessageTable+0xCCu,0x5C8u);
    }

    uint32_t head=host->read_u32(host->context,kThreadHead);
    uint32_t tail=host->read_u32(host->context,kThreadTail);
    if (head && host->read_u32(host->context,head+0x300u))
        host->report_and_panic(host->context,kMessageTable+0x114u,0x5CDu);
    if (tail && host->read_u32(host->context,tail+0x2FCu))
        host->report_and_panic(host->context,kMessageTable+0x194u,0x5CFu);

    uint32_t checked=0;
    for (uint32_t thread=head;thread;thread=host->read_u32(host->context,thread+0x2FCu)) {
        ++checked;
        const uint32_t next=host->read_u32(host->context,thread+0x2FCu);
        const uint32_t previous=host->read_u32(host->context,thread+0x300u);
        if (next && host->read_u32(host->context,next+0x300u)!=thread)
            host->report_and_panic(host->context,kMessageTable+0x214u,0x5D7u);
        if (previous && host->read_u32(host->context,previous+0x2FCu)!=thread)
            host->report_and_panic(host->context,kMessageTable+0x290u,0x5D9u);

        const uint32_t stack_bottom=host->read_u32(host->context,thread+0x308u);
        if (host->read_u32(host->context,stack_bottom)!=0xDEADBABEu)
            host->report_and_panic(host->context,kMessageTable+0x30Cu,0x5DCu);
        const int32_t effective=int32_t(host->read_u32(host->context,thread+0x2D0u));
        if (effective<0 || effective>32)
            host->report_and_panic(host->context,kMessageTable+0x360u,0x5DFu);
        if (int32_t(host->read_u32(host->context,thread+0x2CCu))<0)
            host->report_and_panic(host->context,kMessageTable+0x3D4u,0x5E0u);
        if (!host->check_queue(host->context,thread+0x2E8u))
            host->report_and_panic(host->context,kMessageTable+0x410u,0x5E1u);

        const uint16_t state=host->read_u16(host->context,thread+0x2C8u);
        const int32_t suspend=int32_t(host->read_u32(host->context,thread+0x2CCu));
        if (state==1u) {
            if (suspend<=0) {
                const int32_t pri=int32_t(host->read_u32(host->context,thread+0x2D0u));
                const uint32_t ready_queue=kReadyQueues+(uint32_t(pri)<<3);
                if (host->read_u32(host->context,thread+0x2DCu)!=ready_queue)
                    host->report_and_panic(host->context,kMessageTable+0x45Cu,0x5E7u);
                if (!OSCheckThreadsQueueContains_UnverifiedDraft(host,ready_queue,thread))
                    host->report_and_panic(host->context,kMessageTable+0x4B0u,0x5E8u);
                if (effective!=OSCheckThreadsEffectivePriority_UnverifiedDraft(host,thread))
                    host->report_and_panic(host->context,kMessageTable+0x504u,0x5E9u);
            }
        } else if (state==2u) {
            if (suspend>0)
                host->report_and_panic(host->context,kMessageTable+0x560u,0x5EDu);
            if (host->read_u32(host->context,thread+0x2DCu))
                host->report_and_panic(host->context,kMessageTable+0x5A4u,0x5EEu);
            if (effective!=OSCheckThreadsEffectivePriority_UnverifiedDraft(host,thread))
                host->report_and_panic(host->context,kMessageTable+0x504u,0x5EFu);
        } else if (state==4u) {
            const uint32_t wait_queue=host->read_u32(host->context,thread+0x2DCu);
            if (!wait_queue)
                host->report_and_panic(host->context,kMessageTable+0x5E0u,0x5F2u);
            else {
                if (!host->check_queue(host->context,wait_queue))
                    host->report_and_panic(host->context,kMessageTable+0x61Cu,0x5F3u);
                if (!OSCheckThreadsQueueContains_UnverifiedDraft(host,wait_queue,thread))
                    host->report_and_panic(host->context,kMessageTable+0x660u,0x5F4u);
            }
            if (suspend<=0) {
                if (effective!=OSCheckThreadsEffectivePriority_UnverifiedDraft(host,thread))
                    host->report_and_panic(host->context,kMessageTable+0x504u,0x5F7u);
            } else if (effective!=32) {
                host->report_and_panic(host->context,kMessageTable+0x6A4u,0x5FBu);
            }
            if (host->check_thread_wait_state(host->context,thread))
                host->report_and_panic(host->context,kMessageTable+0x6E0u,0x5FDu);
        } else if (state==8u) {
            if (host->read_u32(host->context,thread+0x2F4u) ||
                host->read_u32(host->context,thread+0x2F8u))
                host->report_and_panic(host->context,kMessageTable+0x720u,0x601u);
        } else {
            host->report_and_panic(host->context,kMessageTable+0x788u,0x607u);
        }

        if (!host->check_thread_stack(host->context,thread))
            host->report_and_panic(host->context,kMessageTable+0x7D0u,0x60Cu);
    }
    host->restore_interrupts(host->context,irq);
    return checked;
}

// UNVERIFIED first source draft for OSClearStack at 0x8008E79C (172 bytes).
struct OSClearStackHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    uint32_t (*get_stack_pointer)(void *); // OSGetStackPointer
};

extern "C" void OSClearStack_UnverifiedDraft(OSClearStackHostDraft *host,
                                                 uint32_t fill_value) {
    if (!host || !host->read_u32 || !host->write_u32 || !host->get_stack_pointer)
        return;
    const uint32_t thread=host->read_u32(host->context,0x800000E4u);
    const uint32_t stack_bottom=host->read_u32(host->context,thread+0x308u)+4u;
    const uint32_t stack_pointer=host->get_stack_pointer(host->context);
    if (stack_bottom>=stack_pointer) return;

    const uint32_t byte=fill_value&0xFFu;
    const uint32_t pattern=byte|(byte<<8)|(byte<<16)|(byte<<24);
    const uint32_t words=(stack_pointer+3u-stack_bottom)>>2;
    for (uint32_t i=0;i<words;++i)
        host->write_u32(host->context,stack_bottom+i*4u,pattern);
}

// UNVERIFIED first source draft for __OSGetSystemTime at 0x8008E868 (100 bytes).
struct OSGetSystemTimeHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    uint32_t (*disable_interrupts)(void *);
    void (*restore_interrupts)(void *, uint32_t state);
    uint64_t (*get_time)(void *); // OSGetTime
};

extern "C" uint64_t OSGetSystemTime_UnverifiedDraft(OSGetSystemTimeHostDraft *host) {
    if (!host || !host->read_u32 || !host->disable_interrupts ||
        !host->restore_interrupts || !host->get_time) return 0;
    const uint32_t irq=host->disable_interrupts(host->context);
    const uint64_t raw=host->get_time(host->context);
    const uint32_t base_low=host->read_u32(host->context,0x800030DCu);
    const uint32_t base_high=host->read_u32(host->context,0x800030D8u);
    const uint64_t base=(uint64_t(base_high)<<32)|base_low;
    const uint64_t result=base+raw;
    host->restore_interrupts(host->context,irq);
    return result;
}

// UNVERIFIED first source draft for __init_cpp at 0x8008E8EC (84 bytes).
struct InitCppHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    void (*invoke_constructor)(void *, uint32_t function_address);
};

extern "C" void InitCpp_UnverifiedDraft(InitCppHostDraft *host) {
    if (!host || !host->read_u32 || !host->invoke_constructor) return;
    uint32_t cursor=0x80189E08u;
    for (uint32_t constructor=host->read_u32(host->context,cursor);constructor;
         constructor=host->read_u32(host->context,cursor)) {
        host->invoke_constructor(host->context,constructor);
        cursor+=4u;
    }
}

// UNVERIFIED first source draft for func_8008EBB8 (0x8008EBB8, 832 bytes).
// This routine coordinates DVD reset/disc polling and stream-header reload.
struct OSDiscResetHostDraft {
    void *context;
    uint32_t (*read_u32)(void *, uint32_t address);
    void (*write_u32)(void *, uint32_t address, uint32_t value);
    void (*write_u8)(void *, uint32_t address, uint8_t value);
    uint32_t (*disable_interrupts)(void *);
    void (*enable_interrupts)(void *);
    void (*mask_interrupts)(void *, uint32_t mask);
    void (*unmask_interrupts)(void *, uint32_t mask);
    void (*prepare_local_context)(void *);
    void (*dvd_init)(void *);
    void (*dvd_auto_invalidation)(void *, int enabled);
    void (*dvd_misc_init)(void *); // func_80095570
    void (*prepare_reset_async)(void *, uint32_t callback); // __DVDPrepareResetAsync
    uint64_t (*get_time)(void *); // OSGetTime
    int32_t (*dvd_check_disk)(void *); // DVDCheckDisk
    void (*reset_timeout_service)(void *, uint32_t service); // func_8008BCB0
    uint8_t (*current_disk_stream_flag)(void *); // DVDGetCurrentDiskID()[8]
    void (*ai_stream_volume)(void *, int left, uint16_t value);
    void (*dvd_cancel_stream_async)(void *, uint32_t block_id, uint32_t callback);
    int32_t (*dvd_command_status)(void *, uint32_t block_id);
    void (*ai_stream_play_state)(void *, int state);
    void (*dvd_read_abs_async)(void *, uint32_t block_id, uint32_t destination,
                               uint32_t length, uint32_t offset, uint32_t priority);
    void (*process_stream_header)(void *, uint32_t buffer, uint32_t length); // func_80089DD8
    void (*invalidate_instruction_cache)(void *); // ICFlashInvalidate
    void (*finish_disc_reload)(void *, uint32_t buffer); // func_8008EB9C
};

static void OSDiscResetCheckTimeout_UnverifiedDraft(OSDiscResetHostDraft *host,
                                                    uint64_t started,
                                                    uint64_t timeout) {
    if (host->dvd_check_disk(host->context) &&
        host->get_time(host->context)-started>timeout) {
        const uint32_t service=host->read_u32(host->context,0x817FFFFCu);
        host->reset_timeout_service(host->context,service);
    }
}

static void OSDiscResetWaitBlock_UnverifiedDraft(OSDiscResetHostDraft *host,
                                                 uint32_t block_id) {
    const uint64_t started=host->get_time(host->context);
    const uint64_t timeout=host->read_u32(host->context,0x800000F8u)>>2;
    while (host->dvd_command_status(host->context,block_id)!=0)
        OSDiscResetCheckTimeout_UnverifiedDraft(host,started,timeout);
}

extern "C" void DiscResetWorker_UnverifiedDraft(OSDiscResetHostDraft *host) {
    if (!host || !host->read_u32 || !host->write_u32 || !host->write_u8 ||
        !host->disable_interrupts || !host->enable_interrupts || !host->mask_interrupts ||
        !host->unmask_interrupts || !host->prepare_local_context ||
        !host->dvd_init || !host->dvd_auto_invalidation || !host->dvd_misc_init ||
        !host->prepare_reset_async || !host->get_time || !host->dvd_check_disk ||
        !host->reset_timeout_service || !host->current_disk_stream_flag ||
        !host->ai_stream_volume || !host->dvd_cancel_stream_async ||
        !host->dvd_command_status || !host->ai_stream_play_state ||
        !host->dvd_read_abs_async || !host->process_stream_header ||
        !host->invalidate_instruction_cache || !host->finish_disc_reload) return;

    host->disable_interrupts(host->context);
    const uint32_t first=host->read_u32(host->context,0x80259A58u);
    const uint32_t second=host->read_u32(host->context,0x80259A5Cu);
    host->write_u32(host->context,0x817FFFFCu,0u);
    host->write_u32(host->context,0x817FFFF8u,0u);
    host->write_u8(host->context,0x800030E2u,1u);
    host->write_u32(host->context,0x812FDFF0u,first);
    host->write_u32(host->context,0x812FDFECu,second);
    host->prepare_local_context(host->context);
    host->dvd_init(host->context);
    host->dvd_auto_invalidation(host->context,1);
    host->dvd_misc_init(host->context);
    host->write_u32(host->context,0x80259A60u,0u);
    host->prepare_reset_async(host->context,0x8008EBACu);
    host->mask_interrupts(host->context,0xFFFFFFE0u);
    host->unmask_interrupts(host->context,0x00000400u);
    host->enable_interrupts(host->context);

    const uint64_t reset_started=host->get_time(host->context);
    const uint64_t reset_timeout=host->read_u32(host->context,0x800000F8u)>>2;
    while (host->read_u32(host->context,0x80259A60u)!=1u)
        OSDiscResetCheckTimeout_UnverifiedDraft(host,reset_started,reset_timeout);

    if (host->read_u32(host->context,0x802599ACu)==0u &&
        host->current_disk_stream_flag(host->context)!=0u) {
        host->ai_stream_volume(host->context,0,0u);
        host->ai_stream_volume(host->context,1,0u);
        host->dvd_cancel_stream_async(host->context,0x70u,0u);
        OSDiscResetWaitBlock_UnverifiedDraft(host,0x70u);
        host->ai_stream_play_state(host->context,0);
    }

    host->dvd_read_abs_async(host->context,0x40u,0x81300000u,0x20u,0x2440u,0u);
    OSDiscResetWaitBlock_UnverifiedDraft(host,0x40u);
    const uint32_t raw_length=host->read_u32(host->context,0x801EE118u);
    const uint32_t length=(raw_length+0x1Fu)&~0x1Fu;
    const uint32_t offset=host->read_u32(host->context,0x801EE114u)+0x2460u;
    host->dvd_read_abs_async(host->context,0x10u,0x81300000u,length,offset,0u);
    OSDiscResetWaitBlock_UnverifiedDraft(host,0x10u);
    host->process_stream_header(host->context,0x81300000u,length);
    host->disable_interrupts(host->context);
    host->invalidate_instruction_cache(host->context);
    host->finish_disc_reload(host->context,0x81300000u);
}

// UNVERIFIED FIRST DRAFT: func_8008EFEC (0x8008EFEC, 604 bytes).
// EXI immediate/DMA transfer worker expressed through host callbacks so this
// draft does not dereference GameCube MMIO or RAM in a host process. Assembly
// ordering/offsets are transcribed; no verifier was written or run.
struct EXIImmExHost_Unverified {
    void* context;
    uint32_t (*read_u32)(void*, uint32_t address);
    uint8_t (*read_u8)(void*, uint32_t address);
    void (*write_u32)(void*, uint32_t address, uint32_t value);
    uint32_t (*disable_interrupts)(void*);
    void (*restore_interrupts)(void*, uint32_t state);
    void (*init_channel_interrupt)(void*, uint32_t channel,
                                   uint32_t zero, uint32_t one,
                                   uint32_t zero_again);
    void (*unmask_interrupts)(void*, uint32_t mask);
};

uint32_t EXIImmEx_UnverifiedDraft(
    const EXIImmExHost_Unverified* host,
    uint32_t channel,
    uint32_t buffer,
    uint32_t byte_count,
    uint32_t mode,
    uint32_t callback) {
    const uint32_t channel_record = 0x801EE120u + channel * 64u;
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    const uint32_t flags = host->read_u32(host->context, channel_record + 0x0Cu);
    if ((flags & 3u) != 0u || (flags & 4u) == 0u) {
        host->restore_interrupts(host->context, interrupt_state);
        return 0u;
    }

    host->write_u32(host->context, channel_record + 4u, callback);
    if (host->read_u32(host->context, channel_record + 4u) != 0u) {
        host->init_channel_interrupt(host->context, channel, 0u, 1u, 0u);
        const uint32_t mask = 0x00200000u >> ((channel * 3u) & 31u);
        host->unmask_interrupts(host->context, mask);
    }
    const uint32_t active_flags = host->read_u32(host->context, channel_record + 0x0Cu);
    host->write_u32(host->context, channel_record + 0x0Cu, active_flags | 2u);

    if (mode == 0u) {
        uint32_t packed = 0u;
        for (uint32_t i = 0; i < byte_count; ++i) {
            const uint32_t byte = host->read_u8(host->context, buffer + i);
            if (i < 4u) {
                packed |= byte << ((3u - i) * 8u);
            }
        }
        host->write_u32(host->context, 0xCC006810u + channel * 0x14u, packed);
    }

    host->write_u32(host->context, channel_record + 0x14u, buffer);
    host->write_u32(host->context, channel_record + 0x10u,
                    mode == 1u ? 0u : byte_count);
    const uint32_t command = ((mode << 2u) | 1u) |
                             ((byte_count - 1u) << 4u);
    host->write_u32(host->context, 0xCC00680Cu + channel * 0x14u, command);
    host->restore_interrupts(host->context, interrupt_state);
    return 1u;
}

// UNVERIFIED FIRST DRAFT: EXIImmEx (0x8008F248, 160 bytes).
// The routine divides a transfer into <=4-byte immediate EXI operations and
// polls the channel after each operation. Its exact return convention and
// zero-length behavior are transcribed from the assembly, not verified.
struct EXIImmExWorkerHost_Unverified {
    void* context;
    uint32_t (*imm_transfer)(void*, uint32_t channel, uint32_t buffer,
                             uint32_t byte_count, uint32_t mode,
                             uint32_t callback);
    uint32_t (*status_poll)(void*, uint32_t channel);
};

uint32_t EXIImmExWorker_UnverifiedDraft(
    const EXIImmExWorkerHost_Unverified* host,
    uint32_t channel,
    uint32_t buffer,
    uint32_t byte_count,
    uint32_t mode) {
    while (byte_count != 0u) {
        const uint32_t chunk = byte_count < 4u ? byte_count : 4u;
        if (host->imm_transfer(host->context, channel, buffer, chunk,
                               mode, 0u) == 0u) {
            return 0u;
        }
        if (host->status_poll(host->context, channel) == 0u) {
            return 0u;
        }
        buffer += chunk;
        byte_count -= chunk;
    }
    return 1u;
}

// UNVERIFIED FIRST DRAFT: func_8008F3D4 (0x8008F3D4, 588 bytes).
// Polls EXI channel state, copies received immediate data into the transfer
// buffer, clears low channel flags, and has a console/card-specific success
// signature check. Hardware polling is delegated to host callbacks.
struct EXIStatusPollHost_Unverified {
    void* context;
    uint32_t (*read_u32)(void*, uint32_t address);
    uint16_t (*read_u16)(void*, uint32_t address);
    uint8_t (*read_u8)(void*, uint32_t address);
    void (*write_u32)(void*, uint32_t address, uint32_t value);
    void (*write_u8)(void*, uint32_t address, uint8_t value);
    uint32_t (*disable_interrupts)(void*);
    void (*restore_interrupts)(void*, uint32_t state);
    uint32_t (*get_di_config)(void*);
    uint32_t (*get_console_type)(void*);
};

uint32_t EXIStatusPoll_UnverifiedDraft(
    const EXIStatusPollHost_Unverified* host, uint32_t channel) {
    const uint32_t channel_record = 0x801EE120u + channel * 64u;
    const uint32_t exi_registers = 0xCC006800u + channel * 0x14u;
    uint32_t result = 0u;

    for (;;) {
        const uint32_t hardware_status = host->read_u32(
            host->context, exi_registers + 0x0Cu);
        if ((hardware_status & 1u) != 0u) {
            const uint32_t flags = host->read_u32(
                host->context, channel_record + 0x0Cu);
            if ((flags & 4u) != 0u) {
                continue;
            }
            break;
        }

        const uint32_t interrupt_state =
            host->disable_interrupts(host->context);
        uint32_t flags = host->read_u32(
            host->context, channel_record + 0x0Cu);
        if ((flags & 4u) == 0u) {
            host->restore_interrupts(host->context, interrupt_state);
            break;
        }

        if ((flags & 3u) != 0u && (flags & 2u) != 0u) {
            const uint32_t byte_count = host->read_u32(
                host->context, channel_record + 0x10u);
            if (byte_count != 0u) {
                uint32_t buffer = host->read_u32(
                    host->context, channel_record + 0x14u);
                const uint32_t data = host->read_u32(
                    host->context, exi_registers + 0x10u);
                for (uint32_t i = 0; i < byte_count; ++i) {
                    // The assembly emits the four bytes of the 32-bit
                    // immediate register followed by zero bytes for remaining
                    // transfer positions; the range/long-length behavior is
                    // intentionally left unverified.
                    const uint32_t shift = i < 4u ? (3u - i) * 8u : 32u;
                    const uint8_t value = shift < 32u
                        ? uint8_t(data >> shift) : uint8_t(0u);
                    host->write_u8(host->context, buffer + i, value);
                }
            }
        }

        flags = host->read_u32(host->context, channel_record + 0x0Cu);
        host->write_u32(host->context, channel_record + 0x0Cu,
                        flags & ~3u);

        if (host->get_di_config(host->context) == 0xFFu &&
            (host->get_console_type(host->context) & 0xF0000000u) ==
                0x20000000u &&
            host->read_u32(host->context, channel_record + 0x10u) == 4u &&
            (host->read_u32(host->context, exi_registers + 0x0Cu) & 0x70u) == 0u) {
            const uint32_t data = host->read_u32(
                host->context, exi_registers + 0x10u);
            const bool signature = (data & 0xFFFF0000u) == 0x01010000u ||
                                   (data & 0xFFFF0000u) == 0x05070000u ||
                                   data == 0x04220001u;
            if (signature && host->read_u16(host->context, 0x800030E6u) == 0x8200u) {
                result = 1u;
            }
        }

        host->restore_interrupts(host->context, interrupt_state);
        break;
    }
    return result;
}

// UNVERIFIED FIRST DRAFT: func_8008F6E4 (0x8008F6E4, 372 bytes).
// Checks EXI probe state for a channel, updates the controller/card detect
// handshake fields, and uses a coarse time counter for repeated status.
struct EXIProbeCheckHost_Unverified {
    void* context;
    uint32_t (*read_u32)(void*, uint32_t address);
    void (*write_u32)(void*, uint32_t address, uint32_t value);
    uint32_t (*disable_interrupts)(void*);
    void (*restore_interrupts)(void*, uint32_t state);
    uint64_t (*get_time_ticks)(void*);
};

uint32_t EXIProbeCheck_UnverifiedDraft(
    const EXIProbeCheckHost_Unverified* host, uint32_t channel) {
    if (channel == 2u) {
        return 1u;
    }

    const uint32_t channel_record = 0x801EE120u + channel * 64u;
    const uint32_t exi_control = 0xCC006800u + channel * 0x14u;
    const uint32_t detect_counter = 0x800030C0u + channel * 4u;
    uint32_t result = 1u;
    const uint32_t interrupt_state =
        host->disable_interrupts(host->context);
    const uint32_t status = host->read_u32(host->context, exi_control);
    const uint32_t channel_flags = host->read_u32(
        host->context, channel_record + 0x0Cu);

    if ((channel_flags & 0x10u) == 0u) {
        if ((status & 0x800u) != 0u) {
            host->write_u32(host->context, exi_control,
                            (status & 0x7F5u) | 0x800u);
            host->write_u32(host->context, channel_record + 0x20u, 0u);
            host->write_u32(host->context, detect_counter, 0u);

            if ((status & 0x1000u) != 0u) {
                const uint32_t bus_clock_quarter =
                    host->read_u32(host->context, 0x800000F8u) >> 2u;
                const uint32_t ticks_per_millisecond = uint32_t(
                    (uint64_t(bus_clock_quarter) * 0x10624DD3ull) >> 38u);
                const uint64_t now = host->get_time_ticks(host->context);
                // The assembly calls the 64-bit division helper twice:
                // OSGetTime / ticks_per_millisecond / 100, then increments
                // the low result word before storing/comparing the counter.
                const uint32_t coarse_now = uint32_t(
                    (now / ticks_per_millisecond) / 100u) + 1u;
                uint32_t first_seen = host->read_u32(
                    host->context, detect_counter);
                if (first_seen == 0u) {
                    host->write_u32(host->context, detect_counter, coarse_now);
                    first_seen = coarse_now;
                }
                if (uint32_t(coarse_now - first_seen) < 3u) {
                    result = 0u;
                }
            } else {
                host->write_u32(host->context, channel_record + 0x20u, 0u);
                host->write_u32(host->context, detect_counter, 0u);
                result = 0u;
            }
        } else {
            host->write_u32(host->context, channel_record + 0x20u, 0u);
            host->write_u32(host->context, detect_counter, 0u);
            result = 0u;
        }
    } else if ((status & 0x1000u) == 0u && (status & 0x800u) != 0u) {
        host->write_u32(host->context, channel_record + 0x20u, 0u);
        host->write_u32(host->context, detect_counter, 0u);
        result = 0u;
    }

    host->restore_interrupts(host->context, interrupt_state);
    return result;
}

// UNVERIFIED FIRST DRAFT: the 944-byte assembly region beginning at
// 0x8008FD90. It contains three adjacent local EXI interrupt callback entries
// (event ids 9+3*channel, 10+3*channel, and 11+3*channel), ending before
// EXIInit at 0x80090140. Their context switching and MMIO effects are routed
// through host callbacks rather than direct GameCube pointer accesses.
struct EXIInterruptRegionHost_Unverified {
    void* context;
    uint32_t (*read_u32)(void*, uint32_t address);
    void (*write_u32)(void*, uint32_t address, uint32_t value);
    uint8_t (*read_u8)(void*, uint32_t address);
    void (*write_u8)(void*, uint32_t address, uint8_t value);
    void (*mask_interrupts)(void*, uint32_t mask);
    void (*dispatch_clean_context)(void*, uint32_t callback,
                                   uint32_t channel, uint32_t argument,
                                   uint32_t callback_slot_to_clear);
};

static int32_t EXIInterruptChannel_Unverified(int16_t interrupt_id,
                                              int32_t base_id) {
    return (int32_t(interrupt_id) - base_id) / 3;
}

static void EXIInterruptCopyImmediate_Unverified(
    const EXIInterruptRegionHost_Unverified* host, uint32_t exi_registers,
    uint32_t buffer, int32_t byte_count) {
    const uint32_t data = host->read_u32(host->context, exi_registers + 0x10u);
    for (int32_t i = 0; i < byte_count; ++i) {
        const uint32_t shift = i < 4 ? uint32_t(3 - i) * 8u : 32u;
        const uint8_t value = shift < 32u ? uint8_t(data >> shift) : 0u;
        host->write_u8(host->context, buffer + uint32_t(i), value);
    }
}

void EXIInterruptEvent9_UnverifiedDraft(
    const EXIInterruptRegionHost_Unverified* host, int16_t interrupt_id,
    uint32_t argument) {
    const int32_t channel = EXIInterruptChannel_Unverified(interrupt_id, 9);
    const uint32_t exi_registers = 0xCC006800u + uint32_t(channel) * 0x14u;
    const uint32_t record = 0x801EE120u + uint32_t(channel) * 64u;
    const uint32_t control = host->read_u32(host->context, exi_registers);
    host->write_u32(host->context, exi_registers,
                    (control & 0x7F5u) | 2u);

    const uint32_t callback = host->read_u32(host->context, record);
    if (callback != 0u) {
        host->dispatch_clean_context(host->context, callback,
                                     uint32_t(channel), argument, 0u);
    }
}

void EXIInterruptEvent10_UnverifiedDraft(
    const EXIInterruptRegionHost_Unverified* host, int16_t interrupt_id,
    uint32_t argument) {
    const int32_t channel = EXIInterruptChannel_Unverified(interrupt_id, 10);
    const uint32_t record = 0x801EE120u + uint32_t(channel) * 64u;
    const uint32_t exi_registers = 0xCC006800u + uint32_t(channel) * 0x14u;
    const uint32_t interrupt_mask =
        0x80000000u >> (uint32_t(interrupt_id) & 31u);
    host->mask_interrupts(host->context, interrupt_mask);

    const uint32_t control = host->read_u32(host->context, exi_registers);
    host->write_u32(host->context, exi_registers,
                    (control & 0x7F5u) | 8u);
    const uint32_t callback = host->read_u32(host->context, record + 4u);
    if (callback == 0u) {
        return;
    }
    host->write_u32(host->context, record + 4u, 0u);

    const uint32_t flags = host->read_u32(host->context, record + 0x0Cu);
    if ((flags & 3u) != 0u) {
        const int32_t length = int32_t(host->read_u32(
            host->context, record + 0x10u));
        if ((flags & 2u) != 0u && length > 0) {
            const uint32_t buffer = host->read_u32(
                host->context, record + 0x14u);
            EXIInterruptCopyImmediate_Unverified(host, exi_registers,
                                                 buffer, length);
        }
        const uint32_t updated_flags = host->read_u32(
            host->context, record + 0x0Cu);
        host->write_u32(host->context, record + 0x0Cu,
                        updated_flags & ~3u);
    }

    host->dispatch_clean_context(host->context, callback,
                                 uint32_t(channel), argument, 0u);
}

void EXIInterruptEvent11_UnverifiedDraft(
    const EXIInterruptRegionHost_Unverified* host, int16_t interrupt_id,
    uint32_t argument) {
    const int32_t channel = EXIInterruptChannel_Unverified(interrupt_id, 11);
    const uint32_t record = 0x801EE120u + uint32_t(channel) * 64u;
    const uint32_t interrupt_mask =
        0x00500000u >> ((uint32_t(channel) * 3u) & 31u);
    host->mask_interrupts(host->context, interrupt_mask);

    const uint32_t callback = host->read_u32(host->context, record + 8u);
    const uint32_t flags = host->read_u32(host->context, record + 0x0Cu);
    host->write_u32(host->context, record + 0x0Cu, flags & ~8u);
    if (callback != 0u) {
        host->dispatch_clean_context(host->context, callback,
                                     uint32_t(channel), argument,
                                     record + 8u);
    }
}

// UNVERIFIED FIRST DRAFT: func_80090C8C (0x80090C8C, 540 bytes).
// Static reconstruction of the card-data writer and its EXI handshake. Calls
// that touch the card, interrupt state, or guest buffer are host callbacks.
struct EXICardWriteHost_Unverified {
    void* context;
    uint32_t (*read_u32)(void*, uint32_t address);
    uint8_t (*read_u8)(void*, uint32_t address);
    void (*write_u8)(void*, uint32_t address, uint8_t value);
    uint32_t (*disable_interrupts)(void*);
    void (*restore_interrupts)(void*, uint32_t state);
    uint32_t (*lock)(void*, uint32_t channel, uint32_t device,
                     uint32_t callback);
    void (*unlock)(void*, uint32_t channel);
    uint32_t (*select)(void*, uint32_t channel, uint32_t device,
                       uint32_t frequency);
    uint32_t (*deselect)(void*, uint32_t channel);
    uint32_t (*transfer_local)(void*, uint32_t channel, uint8_t* bytes,
                               uint32_t count, uint32_t mode);
    uint32_t (*transfer_guest)(void*, uint32_t channel, uint32_t address,
                               uint32_t count, uint32_t mode);
    uint32_t (*status)(void*, uint32_t channel);
};

static uint32_t EXICardSendLocal_Unverified(
    const EXICardWriteHost_Unverified* host, uint32_t channel,
    uint32_t value, uint32_t count, uint32_t mode) {
    uint8_t bytes[4] = {uint8_t(value >> 24), uint8_t(value >> 16),
                        uint8_t(value >> 8), uint8_t(value)};
    host->transfer_local(host->context, channel, bytes, count, mode);
    return uint32_t(bytes[0]) << 24 | uint32_t(bytes[1]) << 16 |
           uint32_t(bytes[2]) << 8 | uint32_t(bytes[3]);
}

uint32_t EXICardWrite_UnverifiedDraft(
    const EXICardWriteHost_Unverified* host,
    uint32_t guest_buffer, uint32_t byte_count) {
    const uint32_t device_signature = host->read_u32(
        host->context, 0x80259A78u);
    if (device_signature + 0x5A010000u != 0x5Au) {
        return 2u;
    }

    const uint32_t channel = host->read_u32(host->context, 0x80259A70u);
    const uint32_t device = host->read_u32(host->context, 0x80259A74u);
    const uint32_t interrupt_state = host->disable_interrupts(host->context);
    if (host->lock(host->context, channel, device, 0u) == 0u) {
        host->restore_interrupts(host->context, interrupt_state);
        return 0u;
    }

    // The assembly edits the caller's buffer in place before transfer:
    // LF (0x0A) bytes become CR (0x0D).
    for (uint32_t i = 0; i < byte_count; ++i) {
        const uint32_t at = guest_buffer + i;
        if (host->read_u8(host->context, at) == 0x0Au) {
            host->write_u8(host->context, at, 0x0Du);
        }
    }

    uint32_t result = 0u;
    while (byte_count != 0u) {
        int32_t available = 0;
        uint32_t response = 0x20010000u;
        if (host->select(host->context, channel, device, 3u) == 0u) {
            available = -1;
        } else {
            response = EXICardSendLocal_Unverified(
                host, channel, response, 4u, 1u);
            host->status(host->context, channel);
            response = EXICardSendLocal_Unverified(
                host, channel, response, 1u, 0u);
            host->status(host->context, channel);
            host->deselect(host->context, channel);
            available = 16 - int32_t((response >> 24) & 0xFFu);
        }

        if (available < 0) {
            result = 3u;
            break;
        }
        if (available < 12 && uint32_t(available) < byte_count) {
            continue;
        }

        if (host->select(host->context, channel, device, 3u) == 0u) {
            result = 3u;
            break;
        }
        EXICardSendLocal_Unverified(host, channel, 0xA0010000u, 4u, 1u);
        host->status(host->context, channel);

        while (available != 0 && byte_count != 0u) {
            if (available < 4 && uint32_t(available) < byte_count) {
                break;
            }
            const uint32_t chunk = byte_count < 4u ? byte_count : 4u;
            host->transfer_guest(host->context, channel, guest_buffer,
                                 chunk, 1u);
            guest_buffer += chunk;
            byte_count -= chunk;
            available -= int32_t(chunk);
            host->status(host->context, channel);
        }
        host->deselect(host->context, channel);
    }

    host->unlock(host->context, channel);
    host->restore_interrupts(host->context, interrupt_state);
    return result;
}
