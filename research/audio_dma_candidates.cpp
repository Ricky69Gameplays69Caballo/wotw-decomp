#include <stdint.h>

namespace {
constexpr uintptr_t kAudioState = 0x80204970u;
constexpr uintptr_t kQueueState = 0x80204534u;
constexpr uint32_t kDmaHalf = 0x4000u;

using RangeCall = void (*)(void *, uint32_t);
using QueueIndexCall = uint32_t (*)();
using AudioQueueCall = void (*)(void *, uint32_t, uint32_t, uint32_t,
                                uint32_t, void *, uint32_t, void (*)(void *));
using CompletionCallback = void (*)(void *);

inline void flush(uint32_t address, uint32_t size) {
    reinterpret_cast<RangeCall>(0x80089D20u)(reinterpret_cast<void *>(address), size);
}

inline void mark_dma_source(uint32_t address, uint32_t size) {
    reinterpret_cast<RangeCall>(0x800C0DE8u)(reinterpret_cast<void *>(address), size);
}

inline uint32_t allocate_queue_index() {
    return reinterpret_cast<QueueIndexCall>(0x800C0D88u)();
}

inline void post_transfer(uint32_t *queue, uint32_t priority, uint32_t source,
                          uint32_t destination, uint32_t size,
                          CompletionCallback callback) {
    reinterpret_cast<AudioQueueCall>(0x8009B594u)(queue, priority, 0, 1,
        source, reinterpret_cast<void *>(destination), size, callback);
}

inline volatile uint32_t *audio_state() {
    return reinterpret_cast<volatile uint32_t *>(kAudioState);
}
}

// ARQ callbacks are local entries in the original assembly module.
extern "C" __attribute__((naked)) void lbl_800C2134(void *) {
    __asm__ volatile("blr");
}

extern "C" void lbl_800C2138(void *request) {
    volatile uint32_t *audio = audio_state();
    const uint32_t channel = *reinterpret_cast<const volatile uint16_t *>(
        reinterpret_cast<uintptr_t>(request) + 4);
    audio[0x14 / 4 + channel] = 0;
    if (channel == 1) {
        audio[0x08 / 4] = channel;
    }

    if (audio[0x1C / 4] != 0 || audio[0xEC / 4] == 0) {
        reinterpret_cast<void (*)()>(0x800C21ACu)();
        audio[0x1C / 4] = 0;
        audio[0xEC / 4] = 0xFFFFFFFFu;
    }
}

// Split each valid stereo DMA block into two aligned ARQ transfers.
extern "C" void func_800C1FE0() {
    volatile uint32_t *audio = audio_state();
    const uint32_t channel_is_one = audio[0xD0 / 4] == 0;
    const uint32_t half_size = ((audio[0xE4 / 4] >> 1) + 0x1Fu) & ~0x1Fu;

    uint32_t first_source;
    uint32_t first_destination;
    if (channel_is_one == 0) {
        first_source = audio[0xBC / 4];
        first_destination = audio[0xC4 / 4];
    } else {
        first_source = audio[0xC0 / 4];
        first_destination = audio[0xC4 / 4] + kDmaHalf;
    }

    flush(first_source, half_size);
    mark_dma_source(first_source, half_size);
    const uint32_t first_queue = allocate_queue_index();
    post_transfer(reinterpret_cast<uint32_t *>(kQueueState + first_queue * 32),
                  0, first_source, first_destination, half_size, lbl_800C2134);

    const uint32_t second_source =
        (channel_is_one == 0 ? audio[0xBC / 4] : audio[0xC0 / 4]) + half_size;
    const uint32_t second_destination = channel_is_one == 0
        ? audio[0xC8 / 4]
        : audio[0xC8 / 4] + kDmaHalf;
    const uint32_t second_priority = (channel_is_one << 16) +
        *reinterpret_cast<const volatile uint16_t *>(kAudioState + 0x2A);

    flush(second_source, half_size);
    mark_dma_source(second_source, half_size);
    const uint32_t second_queue = allocate_queue_index();
    post_transfer(reinterpret_cast<uint32_t *>(kQueueState + second_queue * 32),
                  second_priority, second_source, second_destination, half_size,
                  lbl_800C2138);

    audio[0x14 / 4 + channel_is_one] = 1;
}
