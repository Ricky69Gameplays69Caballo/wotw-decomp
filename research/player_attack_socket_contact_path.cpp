#include <stdint.h>

extern "C" void PlayerAttackAnimationSocketSetupPath(void *animation);
extern "C" uint32_t PlayerAttackContactSpherePath(void *animation);

// Composed normal-animation attack path: select the animation socket and
// punch radius, then apply DoesAttackConnect's target sphere contact gate.
extern "C" uint32_t PlayerAttackSocketContactPath(void *animation) {
    PlayerAttackAnimationSocketSetupPath(animation);
    return PlayerAttackContactSpherePath(animation);
}
