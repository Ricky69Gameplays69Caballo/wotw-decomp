#include <stdint.h>

// Animation-socket attack-sphere setup in DoesAttackConnect
// (DOL 0x80036CFC-0x80036D34), reached for a non-belly animation with no
// carried weapon. The animation's attack-side byte indexes its three-float
// socket table; the normal punch radius comes from the original DOL constant.
extern "C" void PlayerAttackAnimationSocketSetupPath(void *animation) {
    uint8_t *player = static_cast<uint8_t *>(animation);
    const uint32_t side = player[0x7E05];
    const float *socket = reinterpret_cast<const float *>(
        player + 0x7D60 + side * 12u);
    float *attackCenter = reinterpret_cast<float *>(player + 0x8A4);
    attackCenter[0] = socket[0];
    attackCenter[1] = socket[1];
    attackCenter[2] = socket[2];

    const float normalAttackRadius =
        *reinterpret_cast<const volatile float *>(0x800F3EE0u);
    *reinterpret_cast<float *>(player + 0x8BC) = normalAttackRadius;
}
