#include <stdint.h>

extern "C" void PlayerAttackAnimationSocketSetupPath(void *animation);
extern "C" uint32_t PlayerAttackContactSpherePath(void *animation);

// Non-belly attack-center dispatch in DoesAttackConnect (DOL
// 0x80036C90-0x80036D34). The original carried-object predicate determines
// whether carriedType is a weapon-object index or the animation socket side.
extern "C" uint32_t PlayerAttackCarryDispatchContactPath(void *animation) {
    uint8_t *player = static_cast<uint8_t *>(animation);
    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(player + 0x834));
    using IsCarriedWeapon = int32_t (*)(void *);
    const IsCarriedWeapon isWeapon =
        reinterpret_cast<IsCarriedWeapon>(0x800457A4u);

    if (isWeapon(owner + 0x8770)) {
        const uint32_t carriedObjectIndex = owner[0x87AE];
        uint8_t *game = reinterpret_cast<uint8_t *>(
            *reinterpret_cast<volatile uint32_t *>(0x801A5B44u));
        uint8_t *environment = reinterpret_cast<uint8_t *>(
            *reinterpret_cast<uint32_t *>(game + 0x2D87Cu));
        uint8_t *object = environment + 0x22ACu +
                          carriedObjectIndex * 0x1BB0u;
        const float *weaponPosition =
            reinterpret_cast<const float *>(object + 0x1B6Cu);
        float *attackCenter = reinterpret_cast<float *>(player + 0x8A4);
        attackCenter[0] = weaponPosition[0];
        attackCenter[1] = weaponPosition[1];
        attackCenter[2] = weaponPosition[2];
        *reinterpret_cast<float *>(player + 0x8BC) =
            *reinterpret_cast<const volatile float *>(0x800F3EDCu);
    } else {
        PlayerAttackAnimationSocketSetupPath(animation);
    }

    return PlayerAttackContactSpherePath(animation);
}
