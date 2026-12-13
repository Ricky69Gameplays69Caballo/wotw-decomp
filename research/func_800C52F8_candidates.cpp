#include "types.h"

extern "C" void func_800CA508(void *node, u32 destination);

// Select the renderer resource class from the two format/palette flags before
// inserting the resource node into the corresponding list.
extern "C" __attribute__((section(".text.func_800C52F8")))
void func_800C52F8(void *node, s32 has_texture, s32 has_palette) {
    u32 destination;
    if (has_texture != 0)
        destination = has_palette != 0 ? 25u : 20u;
    else
        destination = has_palette != 0 ? 15u : 1u;
    func_800CA508(node, destination);
}
