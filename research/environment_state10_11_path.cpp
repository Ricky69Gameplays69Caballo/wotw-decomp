#include <stdint.h>

// States 10 and 11 lose two counter units per update. Reaching zero
// deactivates the object; surviving state 10 objects advance and clamp their
// vertical velocity, while state 11 waits without movement.
extern "C" void Func80031FBCState10And11MotionPath(void *environment) {
    using DeactivateObject = void (*)(void *, uint32_t);
    DeactivateObject deactivate = reinterpret_cast<DeactivateObject>(0x80030E00u);
    volatile float *vertical_step = reinterpret_cast<volatile float *>(0x800F380Cu);
    volatile float *vertical_scale = reinterpret_cast<volatile float *>(0x800F3810u);
    volatile float *vertical_limit_base = reinterpret_cast<volatile float *>(0x801A5C20u);
    volatile float *velocity_damping = reinterpret_cast<volatile float *>(0x800F37ECu);
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        const uint8_t state = object[0x1BA4];
        if (state == 10 || state == 11) {
            uint8_t counter = object[0x1BAC];
            counter = counter > 2 ? static_cast<uint8_t>(counter - 2) : 0;
            object[0x1BAC] = counter;
            if (counter == 0) {
                deactivate(environment, index);
            } else if (state != 11) {
                float vertical_velocity =
                    *reinterpret_cast<float *>(object + 0x1B64) - *vertical_step;
                *reinterpret_cast<float *>(object + 0x1B64) = vertical_velocity;
                const float vertical_limit = *vertical_limit_base * *vertical_scale;
                if (vertical_velocity < vertical_limit) {
                    vertical_velocity = vertical_limit;
                    *reinterpret_cast<float *>(object + 0x1B64) = vertical_velocity;
                }
                const float velocity_x =
                    *reinterpret_cast<float *>(object + 0x1B60) * *velocity_damping;
                const float velocity_z =
                    *reinterpret_cast<float *>(object + 0x1B68) * *velocity_damping;
                *reinterpret_cast<float *>(object + 0x1B6C) += velocity_x;
                *reinterpret_cast<float *>(object + 0x1B70) += vertical_velocity;
                *reinterpret_cast<float *>(object + 0x1B74) += velocity_z;
                *reinterpret_cast<float *>(object + 0x1B60) = velocity_x;
                *reinterpret_cast<float *>(object + 0x1B68) = velocity_z;
            }
        }
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}
