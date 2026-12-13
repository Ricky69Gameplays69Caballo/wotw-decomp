// UNVERIFIED draft. func_800BB464 (0x800BB464, 1200 B): billboard particle renderer.  Walks every particle group of the effect system and emits
// camera-facing quads into the GX FIFO (0xCC008000).
#include "H_common.h"
extern "C" {

// Global effect-system state at 0x801F7D64 (r31 = lis(-0x7fe1)+0x7D64):  +0x18 particle storage base (28 bytes per particle),
// +0x1C group table base (32 bytes per group), +0x20 group count.   r13-0x7688 : "particles enabled" flag, r13-0x77C0 : projection scale divisor.
struct ParticleGroup {            // 32 bytes
    uint32_t pad0;
    uint32_t texture_index;       // +0x04
    uint32_t texture_set;         // +0x08
    float    scale_u, scale_v;    // +0x0C, +0x10 : texture-coordinate scale
    float    bias_u, bias_v;      // +0x14, +0x18 : texture-coordinate bias
    uint16_t first_particle;      // +0x1C : index of the first particle (28 byte stride)
    uint8_t  count;               // +0x1E : number of particles
    uint8_t  alive;               // +0x1F : zero -> group is dead and gets recycled (func_800BAF00)
};
struct Particle {                 // 28 bytes
    float x, y, z;                // +0x00
    float size;                   // +0x0C
    float u, v;                   // +0x10, +0x14   (corner texture coordinates before scale/bias)
    uint8_t r, g, b, a;           // +0x18
};

void func_800BB464(const float *camera /* 3x3 rotation rows: right = (c[0],c[4],c[8]?)... see below */) {
    if (U32(0x802613A0u - 0x7688u) == 0) return;                          // renderer disabled
    const uint32_t state = 0x801F7D64u;
    if (U32(state + 0x20) == 0) return;                                    // no groups
    // GX state: no culling by default, vertex colour = ch0, alpha compare off, blend src/dst = (4,5) ... see the call list:
    //   func_800AA2E4 (set chan colour), func_800A6FD4(1), func_800A558C(1), func_800A8A48(1), func_800AA62C(1,4,5,0), func_800AA6D8(1,3,0),
    //   func_800A8388(0,0), func_800A7010(4,0,1,1,0,0,2,0,0), func_800A5F94(0), identity matrix via func_800B7B1C / func_800B8D34, func_800AA70C(0),
    //   func_800A87DC(4,0,0,4,0), func_800A4A40(), vertex-attr enables func_800A41B8(9/0xB/0xD, 1), TEV stage 6: func_800A4A78(6,9,1,4,0) ...
    const float inv_scale = *reinterpret_cast<volatile float *>(0x80097AD0u) / *reinterpret_cast<volatile float *>(0x802613A0u - 0x77C0u);   // projection scale
    const float right_x = camera[0], right_y = camera[4], right_z = camera[8];              // f18, f19(=[0x10]), f20(=[0x20]) : columns of the camera matrix
    const float up_x    = camera[1], up_y    = camera[5], up_z    = camera[9];              // f21, f22, f23
    for (uint32_t gi = 0; gi < U32(state + 0x20); ++gi) {
        ParticleGroup *g = reinterpret_cast<ParticleGroup *>(U32(state + 0x1C)) + gi;
        if (g->alive == 0) {                                               // dead group: recycle and revisit the same slot
            reinterpret_cast<void (*)(uint32_t)>(0x800BAF00u)(gi & 0xFFFFu);
            --gi;
            continue;
        }
        // bind the group's texture (palette halves via func_800A7970, main via func_800A78E4) or disable texturing when the set is missing
        const uint32_t set = g->texture_set;
        const uint32_t entry = U32(set + 0x20) + U32(U32(set + 0x10) + 8 * g->texture_index + 4) * 12;
        (void)entry;
        reinterpret_cast<void (*)(uint32_t, int)>(0x800A78E4u)(entry + 4, 0);
        const Particle *p = reinterpret_cast<const Particle *>(U32(state + 0x18)) + g->first_particle;
        reinterpret_cast<void (*)(int, int, int)>(0x800A5D74u)(0x80, 6, g->count * 4);           // GXBegin(GX_QUADS, fmt 6, count*4 vertices)
        for (uint32_t k = 0; k < g->count; ++k, ++p) {
            const float half = p->size * inv_scale;
            const float rx = right_x * half, ry = right_y * half, rz = right_z * half;
            const float ux = up_x * half,    uy = up_y * half,    uz = up_z * half;
            const float tu = p->u * g->scale_u + g->bias_u, tv = p->v * g->scale_v + g->bias_v;
            // corner order -r-u, -r+u, +r+u, +r-u ... (position, RGBA, uv) each: 3 floats, 4 bytes, 2 floats
            const float corners[4][3] = {
                {p->x - rx - ux, p->y - ry - uy, p->z - rz - uz},
                {p->x - rx + ux, p->y - ry + uy, p->z - rz + uz},
                {p->x + rx + ux, p->y + ry + uy, p->z + rz + uz},
                {p->x + rx - ux, p->y + ry - uy, p->z + rz - uz}};
            const float uvs[4][2] = {{tu, tv}, {tu, g->bias_v}, {g->bias_u, g->bias_v}, {g->bias_u, tv}};   // scaled corners of the texture rectangle
            for (int c = 0; c < 4; ++c) {
                *reinterpret_cast<volatile float *>(0xCC008000u) = corners[c][0]; *reinterpret_cast<volatile float *>(0xCC008000u) = corners[c][1]; *reinterpret_cast<volatile float *>(0xCC008000u) = corners[c][2];
                *reinterpret_cast<volatile uint8_t *>(0xCC008000u) = p->r; *reinterpret_cast<volatile uint8_t *>(0xCC008000u) = p->g;
                *reinterpret_cast<volatile uint8_t *>(0xCC008000u) = p->b; *reinterpret_cast<volatile uint8_t *>(0xCC008000u) = p->a;
                *reinterpret_cast<volatile float *>(0xCC008000u) = uvs[c][0]; *reinterpret_cast<volatile float *>(0xCC008000u) = uvs[c][1];
            }
        }
    }
    reinterpret_cast<void (*)(int)>(0x800AA70Cu)(1);
    reinterpret_cast<void (*)(int, int, int, int, int)>(0x800A87DCu)(7, 0, 0, 7, 0);                    // restore default vertex state
}
}
