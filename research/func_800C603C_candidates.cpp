typedef unsigned int u32;

struct Vec3Like { float x; float y; float z; };

extern "C" __attribute__((section(".text.func_800C603C"))) u32 func_800C603C(const Vec3Like *value) {
    const float x = value->x;
    const float z = value->z;
    if (x >= 0.0f && z >= 0.0f) return 1;
    if (x < 0.0f && z > 0.0f) return 2;
    if (x < 0.0f && z < 0.0f) return 3;
    return 4;
}
