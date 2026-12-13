// UNVERIFIED draft. CHR_FrameInterpolate (0x800AF534, 1892 B): blends two skeletal-animation key poses into a destination pose.
#include "H_common.h"
extern "C" {

struct CHRPose {                 // r31 = source description, r26 = destination (same layout)
    int16_t *joints;             // +0x00 array A (joint_count * 14 bytes: q[4], t[3] as int16)
    int16_t *joints_b;           // +0x04 array B (NULL: nothing to blend)
    float    root_a[3];          // +0x08, +0x0C, +0x10   root translation of A
    float    root_b[3];          // +0x14, +0x18, +0x1C   root translation of B
    float    weight;             // +0x20 blend factor 0..1 (the destination gets 0)
    uint16_t joint_count;        // +0x24
};
static inline float sdata(uint32_t addr) { return *reinterpret_cast<volatile float *>(addr); }

// constants: 0x80097000-based small table:  K_MIN = *(0x8009798C) (blend weight below which the pose is copied), K_ZERO = *(0x80097990) = 0.0f,
//            K_QSCALE = *(0x800979A0) (int16 -> float scale used only for the sign test of the quaternion dot product), magic 2^52 double at 0x80097998.
void CHR_FrameInterpolate(CHRPose *dest, const CHRPose *src) {
    const float K_MIN = sdata(0x8009798Cu), K_ZERO = sdata(0x80097990u), K_QSCALE = sdata(0x800979A0u);
    if (src->joints_b == nullptr || src->weight < K_MIN) {                       // no second key or negligible weight: plain copy of A
        dest->joints_b = nullptr;
        dest->weight = K_ZERO;
        dest->joint_count = src->joint_count;
        if (src->joints != dest->joints)
            reinterpret_cast<void (*)(void *, const void *, uint32_t)>(0x800827D0u)(dest->joints, src->joints, src->joint_count * 14u);   // memcpy
        if (src != dest) { dest->root_a[0] = src->root_a[0]; dest->root_a[1] = src->root_a[1]; dest->root_a[2] = src->root_a[2]; }   // copies the 12 root bytes
        return;
    }
    const float w = src->weight;
    for (uint16_t i = 0; i < src->joint_count; ++i) {
        const int16_t *a = src->joints   + 7 * i;
        const int16_t *b = src->joints_b + 7 * i;
        int16_t *d = dest->joints + 7 * i;
        // quaternion dot product of the two int16 quaternions (scaled), decides whether B must be negated (shortest arc)
        const float dot = (a[0] * K_QSCALE) * (b[0] * K_QSCALE) + (a[1] * K_QSCALE) * (b[1] * K_QSCALE) + (a[2] * K_QSCALE) * (b[2] * K_QSCALE) + (a[3] * K_QSCALE) * (b[3] * K_QSCALE);
        for (int k = 0; k < 4; ++k) {
            if (dot >= K_ZERO) d[k] = static_cast<int16_t>(static_cast<float>(b[k] - a[k]) * w + static_cast<float>(a[k]));       // lerp(a, b)
            else               d[k] = static_cast<int16_t>(static_cast<float>(b[k] + a[k]) * w + static_cast<float>(-a[k]));      // lerp(-a, b)
        }
        // translation part: only blended when the two entries carry the same flag bits (0xC000) in their first translation halfword
        const uint16_t ta = static_cast<uint16_t>(a[4]), tb = static_cast<uint16_t>(b[4]);
        if (((ta ^ tb) & 0xC000u) == 0) {
            for (int k = 4; k < 7; ++k) d[k] = static_cast<int16_t>(static_cast<float>(b[k] - a[k]) * w + static_cast<float>(a[k]));
        } else {
            d[4] = a[4]; d[5] = a[5]; d[6] = a[6];                                     // flags differ: keep A's translation
        }
    }
    // root translation: lerp(A, B, w) component-wise, the destination weight becomes 0 and it has no second key
    dest->root_a[0] = (src->root_b[0] - src->root_a[0]) * w + src->root_a[0];
    dest->root_a[1] = (src->root_b[1] - src->root_a[1]) * w + src->root_a[1];
    dest->root_a[2] = (src->root_b[2] - src->root_a[2]) * w + src->root_a[2];
    dest->joints_b = nullptr;
    dest->weight = K_ZERO;
    dest->joint_count = src->joint_count;
}
}
