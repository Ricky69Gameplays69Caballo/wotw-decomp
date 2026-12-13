#include <stdint.h>

extern "C" uint32_t PlayerAttackContactSpherePath(void *animation);

// Belly-attack sphere setup in DoesAttackConnect (DOL 0x80036C58-0x80036C8C).
// The attack center is the attacker's body center; its radius is the body
// radius plus the original 3-unit belly extension at 0x800F3ED8.
extern "C" void PlayerAttackBellySetupPath(void *animation) {
    uint8_t *player = static_cast<uint8_t *>(animation);
    const float *bodyCenter = reinterpret_cast<const float *>(
        *reinterpret_cast<uint32_t *>(player + 0x89C));
    float *attackCenter = reinterpret_cast<float *>(player + 0x8A4);
    attackCenter[0] = bodyCenter[0];
    attackCenter[1] = bodyCenter[1];
    attackCenter[2] = bodyCenter[2];

    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(player + 0x834));
    const float bodyRadius = *reinterpret_cast<float *>(owner + 0xAFD0);
    const float extension =
        *reinterpret_cast<const volatile float *>(0x800F3ED8u);
    *reinterpret_cast<float *>(player + 0x8BC) = bodyRadius + extension;
}

// Composition from the belly branch through the shared original sphere gate.
extern "C" uint32_t PlayerAttackBellyContactPath(void *animation) {
    PlayerAttackBellySetupPath(animation);
    return PlayerAttackContactSpherePath(animation);
}
