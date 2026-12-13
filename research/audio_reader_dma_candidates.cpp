#include <stdint.h>

namespace {
constexpr uintptr_t kAudioState = 0x80204970u;
constexpr uintptr_t kDiscCallback = 0x80259D74u;
constexpr uint32_t kBlockBytes = 0x8000u;

using DiscReadCall = int32_t (*)(void *, void *, uint32_t, uint32_t,
                                 void (*)(int32_t), uint32_t);
using LogCall = void (*)(const char *, ...);

inline volatile uint32_t *audio_state() {
    return reinterpret_cast<volatile uint32_t *>(kAudioState);
}

inline void log_audio(const char *format, uint32_t value) {
    reinterpret_cast<LogCall>(0x800C03A8u)(format, value);
}
}

extern "C" void lbl_800C1F8C(int32_t result) {
    if (result == -1) {
        log_audio(reinterpret_cast<const char *>(0x800F93CCu), 0);
        return;
    }

    volatile uint32_t *audio = audio_state();
    const uint32_t valid_bytes = reinterpret_cast<uint32_t (*)(uint32_t)>(
        0x800C2244u)(static_cast<uint32_t>(result));
    audio[0x10 / 4] = 0;
    audio[0xE4 / 4] = valid_bytes;
    reinterpret_cast<void (*)()>(0x800C1FE0u)();
}

// Advance one disc block in the current cue and queue the asynchronous read.
extern "C" void func_800C1E2C() {
    volatile uint32_t *audio = audio_state();
    const uint32_t object = audio[0xA4 / 4];
    const uint32_t cue_index = audio[0xAC / 4];
    const uint32_t cue_table = *reinterpret_cast<const volatile uint32_t *>(object + 0x14);
    const uint32_t cue = cue_table + cue_index * 12;
    const uint32_t cue_start = *reinterpret_cast<const volatile uint32_t *>(cue + 4);
    const uint32_t cue_end = *reinterpret_cast<const volatile uint32_t *>(cue + 8);
    const uint32_t offset = audio[0xD4 / 4];
    const uint32_t cue_length = cue_end - cue_start;
    uint32_t available = kBlockBytes;

    if (offset + kBlockBytes >= cue_length) {
        audio[0x1C / 4] = 1;
        audio[0xCC / 4] = 0;
        audio[0xE0 / 4] = audio[0xD0 / 4];
        available = cue_length - offset;
    }

    const uint32_t aligned_bytes = (available + 0x1Fu) & ~0x1Fu;
    if (static_cast<int32_t>(aligned_bytes) <= 0) {
        log_audio(reinterpret_cast<const char *>(0x800F9384u), aligned_bytes);
        return;
    }

    const uint32_t old_slot = audio[0xD0 / 4];
    const uint32_t new_slot = old_slot == 0 ? 1u : 0u;
    audio[0xD0 / 4] = new_slot;
    audio[0x10 / 4] = 1;
    audio[0xD4 / 4] = offset + aligned_bytes;
    audio[0xD8 / 4] = aligned_bytes;
    if (static_cast<int32_t>(audio[0xEC / 4]) > 0) {
        audio[0xEC / 4] -= aligned_bytes;
    }

    const uint32_t buffer = *reinterpret_cast<const volatile uint32_t *>(
        kAudioState + 0xBC + old_slot * 4);
    reinterpret_cast<void (*)(void *, uint32_t)>(0x800C0DE8u)(
        reinterpret_cast<void *>(buffer), aligned_bytes);
    const int32_t result = reinterpret_cast<DiscReadCall>(0x800930A0u)(
        reinterpret_cast<void *>(kAudioState + 0x2C),
        reinterpret_cast<void *>(buffer), aligned_bytes, cue_start + offset,
        lbl_800C1F8C, 2);

    if (result != 0) {
        if (audio[0xD4 / 4] == aligned_bytes) {
            reinterpret_cast<void (**)()>(kDiscCallback)[0]();
        }
        return;
    }

    log_audio(reinterpret_cast<const char *>(0x800F93A4u), 0);
    audio[0x10 / 4] = 0;
    audio[0xD8 / 4] = 0;
    audio[0xD4 / 4] -= aligned_bytes;
}
