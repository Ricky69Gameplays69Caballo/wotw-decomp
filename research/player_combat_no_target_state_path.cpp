#include <stdint.h>

extern "C" {
struct Func8004AFACNoTargetStateInput {
    uint32_t instance;
    int32_t category;
    float rangeBase;
    uint32_t cr4Equal;
    uint32_t frame;
};

// The no-target-state block entered at 0x8004BACC. The preceding selector
// supplies the live category, FPR30 range base and CR4 equality condition.
// This block resets target-search state, applies the range/FPS gates, and
// continues either at the shared cooldown reset or at the no-target exit.
uint32_t Func8004AFACNoTargetStatePath(
    const Func8004AFACNoTargetStateInput *input) {
    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    const uint8_t *owner = reinterpret_cast<const uint8_t *>(
        *reinterpret_cast<const uint32_t *>(self + 0x64));
    if (owner[0x87AE] != 0x63)
        // r16 is set to 1 immediately before the BDBC branch in the DOL, so
        // that continuation routes directly to the shared C418 exit.
        return 0x8004C418;

    *reinterpret_cast<uint16_t *>(self + 0x4A) = 0xFFFF;
    const float sentinel = *reinterpret_cast<const float *>(0x800F4AE8u);
    const float minimum = *reinterpret_cast<const float *>(0x800F4AD0u);
    *reinterpret_cast<float *>(self + 0x2D4) = minimum;
    *reinterpret_cast<float *>(self + 0x0C) = sentinel;
    *reinterpret_cast<float *>(self + 0x1C) = sentinel;
    *reinterpret_cast<float *>(self + 0x20) = sentinel;

    const bool specialCategory = input->category == 0x16;
    const float rangeOffset = *reinterpret_cast<const float *>(
        specialCategory ? 0x800F4B0Cu : 0x800F4B08u);
    if (specialCategory)
        *reinterpret_cast<float *>(self + 0x34) = minimum;

    volatile float maxDistance = input->rangeBase + rangeOffset;
    if (!(*reinterpret_cast<const float *>(self + 0x8C) < maxDistance))
        return 0x8004BCBC;

    const uint32_t fps = *reinterpret_cast<volatile const uint32_t *>(0x800FC960u);
    const uint32_t threeFrameRate = fps * 3u;
    volatile float attackLimit = static_cast<float>(threeFrameRate);
    if (!(*reinterpret_cast<const float *>(self + 0x34) < attackLimit))
        return 0x8004BCBC;
    if (!specialCategory && input->cr4Equal != 0)
        return 0x8004BCBC;

    *reinterpret_cast<uint32_t *>(input->frame + 0x84) = 1;
    if (*reinterpret_cast<const float *>(self + 0x10) == sentinel)
        *reinterpret_cast<float *>(self + 0x10) = minimum;
    return 0x8004C418;
}
}
