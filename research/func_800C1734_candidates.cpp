#include <stdint.h>

namespace {
using AllocateCueVoice = void *(*)(const void *, uint32_t, uint32_t, uint32_t);
using SetCueParameter = void (*)(void *, uint32_t, uint32_t, uint32_t);
using ConfigureCueVoice = void (*)(void *, float, float, float, float);

constexpr uintptr_t kAudioStateAddress = 0x80204970u;
constexpr uintptr_t kAudioAllocatorAddress = 0x800C1A10u;
constexpr uintptr_t kSetCueParameterAddress = 0x800C4B64u;
constexpr uintptr_t kConfigureCueVoiceAddress = 0x800C5A54u;

volatile float *audio_float(uintptr_t address) {
    return reinterpret_cast<volatile float *>(address);
}
}

// Initialize the two DSP cue voices for the current music record. The context
// points to the record table at +0x10 and the current cue index at +0x14.
extern "C" void func_800C1734(void *context) {
    uint8_t *audio = reinterpret_cast<uint8_t *>(kAudioStateAddress);
    uint8_t *ctx = static_cast<uint8_t *>(context);
    const uint32_t cueIndex =
        *reinterpret_cast<const uint32_t *>(
            *reinterpret_cast<const uint32_t *>(ctx + 0x14));
    uint8_t *recordTable = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<const uint32_t *>(ctx + 0x10));
    const uint32_t recordOffset = cueIndex * 0xC8u;

    const uint32_t allocatorTag =
        *reinterpret_cast<volatile uint32_t *>(audio + 0xC8);
    const uint32_t allocatorLimit = allocatorTag - 1;
    const uint32_t allocatorContext =
        *reinterpret_cast<volatile uint32_t *>(audio + 0xC4);
    const AllocateCueVoice allocate =
        reinterpret_cast<AllocateCueVoice>(kAudioAllocatorAddress);
    const SetCueParameter setParameter =
        reinterpret_cast<SetCueParameter>(kSetCueParameterAddress);
    const ConfigureCueVoice configure =
        reinterpret_cast<ConfigureCueVoice>(kConfigureCueVoiceAddress);

    uint8_t *record = recordTable + recordOffset;
    void *voice0 = allocate(record + 8, allocatorContext, allocatorLimit, 0);
    *reinterpret_cast<uint32_t *>(voice0) = 999;
    *reinterpret_cast<volatile uint32_t *>(audio + 0xB4) =
        reinterpret_cast<uintptr_t>(voice0);
    setParameter(voice0, *reinterpret_cast<uint32_t *>(record + 0x10), 0, 1);
    const float channel = *audio_float(0x800F9340u);
    configure(voice0, channel, *audio_float(0x800F9344u), channel,
              *audio_float(0x800F9348u));

    void *voice1 = allocate(record + 0x68, allocatorTag,
                            allocatorTag + 0x7FFFu, 1);
    *reinterpret_cast<uint32_t *>(voice1) = 999;
    *reinterpret_cast<volatile uint32_t *>(audio + 0xB8) =
        reinterpret_cast<uintptr_t>(voice1);
    setParameter(voice1, *reinterpret_cast<uint32_t *>(record + 0x70), 0, 1);
    configure(voice1, channel, *audio_float(0x800F9344u), channel,
              *audio_float(0x800F934Cu));

    *reinterpret_cast<volatile uint32_t *>(audio + 4) = 1;
}
