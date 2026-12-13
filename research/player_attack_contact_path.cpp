#include <stdint.h>

// Sphere contact phase used by DoesAttackConnect (DOL 0x80036D34-0x80036DB4).
// The attack center/radius have already been selected by the preceding belly,
// carried-weapon, or animation-socket branches. The target body center and
// radius use the original CPlayerAnim/CPlayerObject offsets. Return 1 when the
// original routine's r8 contact flag is set. Vector magnitude remains the DOL
// helper so this candidate isolates the arithmetic and state access here.
extern "C" uint32_t PlayerAttackContactSpherePath(void *animation) {
    uint8_t *attacker = static_cast<uint8_t *>(animation);
    uint8_t *targetReference = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(attacker + 0x848));
    uint8_t *target = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(targetReference));
    float difference[3];
    const float *attackCenter = reinterpret_cast<const float *>(attacker + 0x8A4);
    const float *targetCenter = reinterpret_cast<const float *>(target + 0xB300);
    for (uint32_t axis = 0; axis < 3; ++axis)
        difference[axis] = attackCenter[axis] - targetCenter[axis];

    using VectorMagnitude = float (*)(float *);
    const VectorMagnitude magnitude =
        reinterpret_cast<VectorMagnitude>(0x800037C0u);
    const float distance = magnitude(difference);
    const float combinedRadius = *reinterpret_cast<float *>(attacker + 0x8BC) +
                                 *reinterpret_cast<float *>(target + 0xAFD0);
    return distance <= combinedRadius ? 1u : 0u;
}
