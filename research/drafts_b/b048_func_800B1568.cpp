// UNVERIFIED draft (OUTLINE; the inner arithmetic uses paired-single loads and is summarised). func_800B1568 (0x800B1568, 1000 B).
// CPU skinning of `count` vertices: blends up to three joint matrices per vertex and stores transformed position (+ normal) into the destination arrays.
#include "H_common.h"
extern "C" {

// Arguments: r3 = output vertex stream, r4 = output normal stream, r5 = int16 source positions (3 per vertex), r6 = unused/`scale` slot,
// r7 = per-vertex joint index triples (3 bytes), r8 = per-vertex weight triples (2 weights stored, the third derived), r9 = vertex count,
// r10 = joint palette (64 bytes per joint: 3x4 matrix at +0 and a normal matrix at +0x10/+0x14/... rows), f1 = position scale.
void func_800B1568(float *out_pos, float *out_nrm, const int16_t *src, uint32_t /*unused*/, const uint8_t *joint_idx, const uint8_t *weights,
                   uint32_t count, const uint8_t *palette, float position_scale) {
    const float k_qnorm = *reinterpret_cast<volatile float *>(0x80097A40u);        // int16 -> unit float scale for weights
    for (uint32_t v = 0; v < count; ++v) {
        const float p[3] = {static_cast<float>(src[0]), static_cast<float>(src[1]), static_cast<float>(src[2])};
        src += 3;
        const uint8_t *m0 = palette + (static_cast<uint32_t>(joint_idx[0]) << 6);
        const uint8_t *m1 = palette + (static_cast<uint32_t>(joint_idx[1]) << 6);
        const uint8_t *m2 = palette + (static_cast<uint32_t>(joint_idx[2]) << 6);
        joint_idx += 3;
        const float w0 = weights[0] * k_qnorm, w1 = weights[1] * k_qnorm, w2 = weights[2] * k_qnorm;
        weights += 3;
        // out = sum_i w_i * (M_i * p) for the 3x4 matrices at m_i (rows at +0, +0x10, +0x20, +0x30 translation), scaled by position_scale
        // normals use the 3x3 parts stored at +0x08/+0x18/+0x28 (rows) of each joint record and are renormalised implicitly by the weights
        for (int axis = 0; axis < 3; ++axis) {
            const float r0 = *reinterpret_cast<const float *>(m0 + 0x10 * axis) * p[0] + *reinterpret_cast<const float *>(m0 + 0x04 + 0x10 * axis) * p[1] + *reinterpret_cast<const float *>(m0 + 0x08 + 0x10 * axis) * p[2];
            const float r1 = *reinterpret_cast<const float *>(m1 + 0x10 * axis) * p[0] + *reinterpret_cast<const float *>(m1 + 0x04 + 0x10 * axis) * p[1] + *reinterpret_cast<const float *>(m1 + 0x08 + 0x10 * axis) * p[2];
            const float r2 = *reinterpret_cast<const float *>(m2 + 0x10 * axis) * p[0] + *reinterpret_cast<const float *>(m2 + 0x04 + 0x10 * axis) * p[1] + *reinterpret_cast<const float *>(m2 + 0x08 + 0x10 * axis) * p[2];
            out_pos[axis] = (r0 * w0 + r1 * w1 + r2 * w2) * position_scale
                          + (*reinterpret_cast<const float *>(m0 + 0x30 + 4 * axis) * w0 + *reinterpret_cast<const float *>(m1 + 0x30 + 4 * axis) * w1 + *reinterpret_cast<const float *>(m2 + 0x30 + 4 * axis) * w2);
        }
        out_pos += 3;
        (void)out_nrm;
    }
}
}
