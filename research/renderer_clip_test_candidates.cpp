#include <stdint.h>

extern "C" void func_800BCB68(float *center, float *extent, float *bounds,
                               float *clip_a, float *clip_b);

static volatile uint32_t *const g_call_count = reinterpret_cast<volatile uint32_t *>(0x80189C10u);
static volatile uint32_t *const g_reject_count = reinterpret_cast<volatile uint32_t *>(0x80189C0Cu);
static volatile uint32_t *const g_axis_x = reinterpret_cast<volatile uint32_t *>(0x801F9400u);
static volatile uint32_t *const g_axis_y = reinterpret_cast<volatile uint32_t *>(0x801F9418u);
static volatile uint32_t *const g_axis_z = reinterpret_cast<volatile uint32_t *>(0x801F9430u);
static volatile float *const g_plane_matrix = reinterpret_cast<volatile float *>(0x801F93A0u);
static volatile float *const g_clip_min = reinterpret_cast<volatile float *>(0x801F92CCu);
static volatile float *const g_clip_max = reinterpret_cast<volatile float *>(0x801F92DCu);
static volatile float *const g_clip_corner = reinterpret_cast<volatile float *>(0x801F92BCu);
static volatile float *const g_threshold = reinterpret_cast<volatile float *>(0x800F86C8u);

static inline float ppc_fmadds(float a, float b, float c) {
    float result;
    __asm__ volatile("fmadds %0, %1, %2, %3" : "=f"(result) : "f"(a), "f"(b), "f"(c));
    return result;
}

extern "C" uint32_t func_800BC4E4(void *record) {
    uint8_t *bytes = static_cast<uint8_t *>(record);
    float *actor = reinterpret_cast<float *>(*reinterpret_cast<uint32_t *>(bytes));
    float center[3] = {actor[0], actor[1], actor[2]};
    float extent[3] = {actor[4], actor[5], actor[6]};
    func_800BCB68(center, extent, reinterpret_cast<float *>(bytes + 0x10),
                  const_cast<float *>(g_clip_min), const_cast<float *>(g_clip_max));
    ++*g_call_count;

    for (uint32_t i = 0; i < 4; ++i) {
        uint32_t offset = i * 4;
        float x = g_axis_x[i] ? g_clip_max[0] : g_clip_min[0];
        float y = g_axis_y[i] ? g_clip_max[1] : g_clip_min[1];
        float z = g_axis_z[i] ? g_clip_max[2] : g_clip_min[2];
        g_clip_corner[0] = x;
        g_clip_corner[1] = y;
        g_clip_corner[2] = z;

        float yz = g_plane_matrix[offset + 1] * g_clip_corner[1];
        float xy = ppc_fmadds(g_plane_matrix[offset + 0], g_clip_corner[0], yz);
        float xyz = ppc_fmadds(g_plane_matrix[offset + 2], g_clip_corner[2], xy);
        float value = xyz + g_plane_matrix[offset + 3];
        if (value < *g_threshold) {
            ++*g_reject_count;
            return 1;
        }
    }
    return 0;
}

