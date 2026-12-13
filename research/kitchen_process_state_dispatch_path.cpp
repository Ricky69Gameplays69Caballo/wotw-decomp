#include "types.h"

extern "C" {
u32 ProcessKitchenIdleGeometryDispatchPath(void *event);
u32 ProcessKitchenUnfreezePlayersPath(void *event);
void ProcessKitchenIdleCountdownTransitionPath(void *event, void *scratch);
void ProcessKitchenCountdownExpiryPath(void *event, void *scratch);
u32 ProcessKitchenFreezeDispatchPath(void *event);
u32 ProcessKitchenFreezeRearmPath(void *event);
u32 ProcessKitchenFreezeDelayExpiryPath(void *event, void *scratch);

// Compose the Kitchen event's geometry/unfreeze prelude with its phase 0-4
// state dispatch. This bounded entry begins after the periodic geometry loop.
__attribute__((section(".text.ProcessKitchenStateDispatchPath")))
u32 ProcessKitchenStateDispatchPath(void *event, void *scratch) {
    u8 *e = static_cast<u8 *>(event);
    ProcessKitchenIdleGeometryDispatchPath(event);
    ProcessKitchenUnfreezePlayersPath(event);

    switch (e[8]) {
    case 0:
        ProcessKitchenIdleCountdownTransitionPath(event, scratch);
        break;
    case 1:
        ProcessKitchenCountdownExpiryPath(event, scratch);
        break;
    case 2:
        ProcessKitchenFreezeDispatchPath(event);
        break;
    case 3:
        ProcessKitchenFreezeRearmPath(event);
        break;
    case 4:
        ProcessKitchenFreezeDelayExpiryPath(event, scratch);
        break;
    default:
        break;
    }
    return 0x8006F674u;
}
}
