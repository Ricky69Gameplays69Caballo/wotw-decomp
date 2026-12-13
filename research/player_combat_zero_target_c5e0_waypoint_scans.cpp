#include <stdint.h>

extern "C" {
struct Vec3F { float x, y, z; };
struct Func8004AFACC5E0WaypointScansInput {
    uint32_t instance;
    uint32_t player;
};
struct Func8004AFACC5E0WaypointScansOutput {
    uint32_t route;
};

typedef float (*VectorMagnitude)(const Vec3F *);

static void advanceScanCounter(uint8_t *self, uint32_t counterOffset,
                               uint32_t tableAddress, uint32_t player) {
    const uint8_t index = self[counterOffset];
    const float *waypoint = reinterpret_cast<const float *>(tableAddress + index * 12u);
    const float *position = reinterpret_cast<const float *>(player + 0xB300u);
    volatile float dx = waypoint[0] - position[0];
    volatile float dz = waypoint[2] - position[2];
    const Vec3F difference = {dx, 0.0f, dz};
    VectorMagnitude magnitude = reinterpret_cast<VectorMagnitude>(0x800037C0u);
    const float distance = magnitude(&difference);
    const float threshold = *reinterpret_cast<const float *>(0x800F4B3Cu);
    if (distance < threshold) {
        const uint8_t next = static_cast<uint8_t>(index + 1u);
        self[counterOffset] = next;
        if (next == 8u) self[counterOffset] = 0;
    }
}

void Func8004AFACC5E0WaypointScansPath(
    const Func8004AFACC5E0WaypointScansInput *input,
    Func8004AFACC5E0WaypointScansOutput *output) {
    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    const uint8_t *player = reinterpret_cast<const uint8_t *>(input->player);
    if (*reinterpret_cast<const uint32_t *>(self + 0x300u) != 0 &&
        *reinterpret_cast<const uint32_t *>(player + 0x87D8u) != 0) {
        advanceScanCounter(self, 0x130u, 0x801825BCu, input->player);
    }

    const uint8_t *game = *reinterpret_cast<const uint8_t *const *>(0x801A5B44u);
    const uint8_t *match = *reinterpret_cast<const uint8_t *const *>(game + 0x518u);
    const uint8_t arena = match[0x5BDu];
    const uint8_t playerState = player[0x8740u];
    if (arena == 6 && playerState >= 56 && playerState <= 57) {
        advanceScanCounter(self, 0x131u, 0x8018261Cu, input->player);
    }
    output->route = 0x8004C720u;
}
}
