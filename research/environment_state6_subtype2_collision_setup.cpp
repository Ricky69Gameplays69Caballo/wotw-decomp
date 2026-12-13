#include <stdint.h>

struct CollisionState6Input {
    uint8_t mode;
    uint8_t unused1;
    uint8_t object_type;
    uint8_t unused3;
    float subobject_value;
    float position[3];
};

extern "C" void Func80031FBCState6Subtype2CollisionSetup(void *environment,
                                                            void *object) {
    uint8_t *bytes = static_cast<uint8_t *>(object);
    uint32_t subobject_address = *reinterpret_cast<uint32_t *>(bytes + 0x1B94);
    uint8_t *subobject = reinterpret_cast<uint8_t *>(
        static_cast<uintptr_t>(subobject_address));
    const float delta_time = *reinterpret_cast<volatile float *>(0x801A5C20u);
    float timer = *reinterpret_cast<float *>(bytes + 0x1B64) + delta_time;
    if (timer < -5.0f)
        timer = -5.0f;
    *reinterpret_cast<float *>(bytes + 0x1B64) = timer;

    uint8_t counter = bytes[0x1BAD];
    if (counter != 0) {
        counter = static_cast<uint8_t>(counter + 1);
        bytes[0x1BAD] = counter;
        if (counter > 30)
            bytes[0x1BAD] = 0;
    }
    if (subobject[0x7B] != 8) {
        float y = *reinterpret_cast<float *>(bytes + 0x1B7C);
        *reinterpret_cast<float *>(bytes + 0x1B7C) = y + 6.0f;
    }
    float *velocity = reinterpret_cast<float *>(bytes + 0x1B60);
    velocity[0] = velocity[0] * 0.9f;
    velocity[2] = velocity[2] * 0.9f;

    CollisionState6Input input;
    input.mode = bytes[0x1BAB] != 0 ? 10 :
                 (subobject[0x7B] >= 5 && subobject[0x7B] <= 9 ? 11 : 9);
    input.object_type = bytes[0x1BAA];
    input.subobject_value = static_cast<float>(subobject[0x7C]);
    input.position[0] = *reinterpret_cast<float *>(bytes + 0x1B6C);
    input.position[1] = *reinterpret_cast<float *>(bytes + 0x1B70);
    input.position[2] = *reinterpret_cast<float *>(bytes + 0x1B74);
    uint32_t conversion_scratch[4] = {0, 0, 0x43300000u, subobject[0x7C]};
    using Collision = uint32_t (*)(void *, CollisionState6Input *, float *,
                                   uint32_t, uint32_t, uint32_t, uint32_t *, uint32_t);
    reinterpret_cast<Collision>(0x8002C414u)(environment, &input, velocity,
                                             0, 0, 0, conversion_scratch, 0);
}
