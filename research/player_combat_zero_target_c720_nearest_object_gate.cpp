#include <stdint.h>

extern "C" {
struct Func8004AFACC720NearestObjectInput {
    uint32_t instance;
    uint32_t player;
    uint32_t out_distance;
    uint32_t r29;
};
struct Func8004AFACC720NearestObjectOutput {
    uint32_t route;
    uint32_t result;
    uint32_t r29;
};

typedef int32_t (*NearestObject)(void *, float *, float);

// Reconstructs C720's verified nearest-object query and its sentinel/state gate.
void Func8004AFACC720NearestObjectGatePath(
    const Func8004AFACC720NearestObjectInput *input,
    Func8004AFACC720NearestObjectOutput *output) {
    NearestObject findNearest = reinterpret_cast<NearestObject>(0x8004A7C0u);
    const float margin = *reinterpret_cast<const float *>(0x800F4B40u);
    const int32_t result = findNearest(reinterpret_cast<void *>(input->instance),
        reinterpret_cast<float *>(input->out_distance), margin);
    output->result = static_cast<uint32_t>(result);
    uint32_t r29 = input->r29;
    if (result == 0x63) {
        output->route = 0x8004C850u;
    } else {
        r29 &= ~1u;
        output->route = *reinterpret_cast<const uint8_t *>(input->instance + 0x40u) != 0
            ? 0x8004C858u : 0x8004C75Cu;
    }
    output->r29 = r29;
}
}
