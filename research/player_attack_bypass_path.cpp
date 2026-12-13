#include <stdint.h>

// Combo-continuation gate in DoesAttackConnect (DOL 0x80036B88-0x80036BD0).
// Attack types 0->1 and 1->2 bypass the ordinary reaction/invulnerability
// gates only while the previous animation did not set blocker bit 0x200.
extern "C" uint32_t PlayerAttackComboBypassPath(const void *animation) {
    const uint8_t *player = static_cast<const uint8_t *>(animation);
    const uint32_t flags = *reinterpret_cast<const uint32_t *>(player + 0x7DFC);
    if ((flags & 0x200u) != 0)
        return 0;

    const uint32_t currentType = player[0x92C];
    const uint32_t previousType = player[0x92B];
    if ((previousType == 0 && currentType == 1) ||
        (previousType == 1 && currentType == 2))
        return 1;
    return 0;
}
