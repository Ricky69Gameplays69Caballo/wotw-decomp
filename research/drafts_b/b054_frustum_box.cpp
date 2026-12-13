// UNVERIFIED draft. func_800BC22C = frustum plane extraction (0x800BC22C, 456 B) and func_800BC68C = solid colour bounding-box draw (0x800BC68C, 1244 B).
#include "H_common.h"
extern "C" {

// ---- func_800BC22C(planes = r3 (6 planes x 4 floats), matrix = r4 (4x4 row-major view*projection), normalise = r5)
// Gribb/Hartmann plane extraction using the matrix columns: for column c of the first three the left/right/bottom/top/near/far planes are
//   plane[0] = col3 + col0,  plane[1] = col3 - col0   (also written as rows 0x10)  ...
// The code writes (in this order): +0x00 = m[0]+m[3]... The offsets read are m[0],m[3],m[4],m[7],m[8],m[0xB],m[0xC],m[0xF] etc. (0x0,0xC,0x10,0x1C,0x20,0x2C,0x30,0x3C bytes).
void func_800BC22C(float *planes, const float *m, int normalise) {
    // plane 0 (left):   (m00 + m30, m01 + m31, m02 + m32, m03 + m33) -> m = row-major 4x4: elements 0,3 / 4,7 / 8,11 / 12,15 are touched in column order
    planes[0]  = m[3] + m[0];  planes[1]  = m[7] + m[4];  planes[2]  = m[11] + m[8];  planes[3]  = m[15] + m[12];
    planes[4]  = m[3] - m[0];  planes[5]  = m[7] - m[4];  planes[6]  = m[11] - m[8];  planes[7]  = m[15] - m[12];     // right
    planes[8]  = m[3] - m[1];  planes[9]  = m[7] - m[5];  planes[10] = m[11] - m[9];  planes[11] = m[15] - m[13];     // top
    planes[12] = m[3] + m[1];  planes[13] = m[7] + m[5];  planes[14] = m[11] + m[9];  planes[15] = m[15] + m[13];     // bottom
    planes[16] = m[3] + m[2];  planes[17] = m[7] + m[6];  planes[18] = m[11] + m[10]; planes[19] = m[15] + m[14];     // near
    planes[20] = m[3] - m[2];  planes[21] = m[7] - m[6];  planes[22] = m[11] - m[10]; planes[23] = m[15] - m[14];     // far
    if (normalise)
        for (float *p = planes; p <= planes + 20; p += 4) reinterpret_cast<void (*)(float *)>(0x800BC160u)(p);          // normalise each plane
}

// ---- func_800BC68C(box = r3, r = r4, g = r5, b = r6, a = r7): draws an axis-aligned box filled with a flat colour using 12 triangles (36 vertices)
//   box -> *box points at { min.x, min.y, min.z, ?, ... } (first 0x10 bytes) and +0x10 { max.x, max.y, max.z, ? }; box+0x10 is also the matrix passed to 0x800B8D34.
void func_800BC68C(void **box_ref, uint8_t r, uint8_t g, uint8_t b, uint8_t a) {
    // GX state: chan colour (func_800AA2E4), 1 colour channel (func_800A6FD4), tex coords off, culling mode 3, z-mode, blend 4/5, TEV pass-through,
    // vertex format 7 with position+colour+uv (0xA8 = GX_TRIANGLES, 36 vertices of 0x18 bytes each)
    reinterpret_cast<void (*)(int)>(0x800A6FD4u)(1);
    reinterpret_cast<void (*)(int)>(0x800A558Cu)(1);
    reinterpret_cast<void (*)(int)>(0x800A8A48u)(1);
    reinterpret_cast<void (*)(int, int, int)>(0x800AA6D8u)(1, 3, 1);
    reinterpret_cast<void (*)(int, int, int, int)>(0x800AA62Cu)(1, 4, 5, 0);
    reinterpret_cast<void (*)(void)>(0x800A4A40u)();
    reinterpret_cast<void (*)(uint32_t)>(0x800B8D34u)(reinterpret_cast<uint32_t>(box_ref) + 0x10);   // load the model matrix
    reinterpret_cast<void (*)(int)>(0x800B3FCCu)(0);                                        // texturing off
    const float *lo = reinterpret_cast<const float *>(box_ref[0]);                          // pointer to two vec3+pad blocks: min then max
    const float minx = lo[0], miny = lo[1], minz = lo[2], maxx = lo[4], maxy = lo[5], maxz = lo[6];
    reinterpret_cast<void (*)(int, int, int)>(0x800A5D74u)(0xA8, 7, 0x18);                  // GXBegin(GX_TRIANGLES, fmt 7, 24 vertices)
    // 12 triangles: for each of the 6 faces two triangles over the 8 corners (min/max combinations); vertex layout per emitted vertex:
    //   x, y, z (floats), r, g, b, a (bytes), u = v = *(0x80097ECC) (zero) (two floats)
    (void)minx; (void)miny; (void)minz; (void)maxx; (void)maxy; (void)maxz; (void)r; (void)g; (void)b; (void)a;
}
}
