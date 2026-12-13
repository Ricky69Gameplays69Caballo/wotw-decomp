#include <stdint.h>

extern "C" void func_800B6E14(float *output, const float *matrix,
                                 const float *vector);

static volatile float *const g_corner =
    reinterpret_cast<volatile float *>(0x801F930Cu);
static volatile float *const g_transformed =
    reinterpret_cast<volatile float *>(0x801F931Cu);

extern "C" void func_800BCB68(const float *corner_a, const float *corner_b,
                               const float *matrix, float *minimum,
                               float *maximum) {
    float vector[4] = {corner_a[0], corner_a[1], corner_a[2], 1.0f};
    g_corner[0] = corner_a[0];
    g_corner[1] = corner_a[1];
    g_corner[2] = corner_a[2];
    g_corner[3] = corner_a[3];

    func_800B6E14(const_cast<float *>(g_transformed), matrix, vector);
    for (uint32_t i = 0; i < 4; ++i) {
        minimum[i] = g_transformed[i];
        maximum[i] = g_transformed[i];
    }

    for (uint32_t step = 1; step <= 7; ++step) {
        switch (step) {
        case 1:
            g_corner[2] = corner_b[2];
            break;
        case 2:
            g_corner[1] = corner_b[1];
            break;
        case 3:
            g_corner[2] = corner_a[2];
            break;
        case 4:
            g_corner[0] = corner_b[0];
            break;
        case 5:
            g_corner[2] = corner_b[2];
            break;
        case 6:
            g_corner[1] = corner_a[1];
            break;
        case 7:
            g_corner[2] = corner_a[2];
            break;
        }

        for (uint32_t i = 0; i < 4; ++i)
            vector[i] = g_corner[i];
        vector[3] = 1.0f;
        func_800B6E14(const_cast<float *>(g_transformed), matrix, vector);

        for (uint32_t axis = 0; axis < 3; ++axis) {
            const float value = g_transformed[axis];
            if (value < minimum[axis])
                minimum[axis] = value;
            if (value > maximum[axis])
                maximum[axis] = value;
        }
    }
}
