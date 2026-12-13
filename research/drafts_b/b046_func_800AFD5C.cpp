// UNVERIFIED draft (OUTLINE level: control flow and call structure; the per-joint matrix arithmetic is summarised). func_800AFD5C (0x800AFD5C, 2960 B, stack frame 0x13D8).
// Evaluates an animated pose for a character: for joints [first, last) it decodes the (possibly compressed) joint channels, builds each local
// transform, concatenates with the parent's palette matrix and stores the result in the skinning palette; optionally also accumulates a bounding box.
#include "H_common.h"
extern "C" {

struct CHRPoseBlend;    // two poses + weight, see CHR_FrameInterpolate (b045)

// Arguments: r3 = optional output palette (NULL -> object+0x3C), r4 = character object, r5 = pose A/B pair, r7 = first joint, r8 = last joint (exclusive)
void func_800AFD5C(float *palette_out, uint8_t *object, void *pose_pair, uint32_t /*r6 unused*/, uint32_t first_joint, uint32_t last_joint) {
    const uint32_t obj = reinterpret_cast<uint32_t>(object);
    float *palette = palette_out ? palette_out : reinterpret_cast<float *>(obj + 0x3C);           // r17
    // --- 1. blend the two source poses into a temporary pose on the stack (0x1320): interpolate when pose_pair has a second key, else plain copy (0x18-byte blocks)
    uint8_t blended[0x18];                                                                       // joint array pointer -> stack scratch at +0xC20
    if (U32(reinterpret_cast<uint32_t>(pose_pair) + 4) != 0)
        reinterpret_cast<void (*)(void *, void *)>(0x800AF534u)(blended, pose_pair);                // CHR_FrameInterpolate(dest, src)
    else
        for (int i = 0; i < 0x18; i += 4) U32(reinterpret_cast<uint32_t>(blended) + i) = U32(reinterpret_cast<uint32_t>(pose_pair) + i);
    // --- 2. zero a 0x40-byte accumulator (bounding box + root offset) and seed three of its floats from K = *(0x800979AC)
    float accumulator[16] = {};
    const float K_SEED = *reinterpret_cast<volatile float *>(0x800979ACu);
    accumulator[0] = accumulator[11] = accumulator[7] = accumulator[3] = K_SEED;                  // stores at +0xA88, +0xAC4, +0xAB0, +0xA9C
    // --- 3. root translation delta = (second pose root - first pose root) (+0x38.. on the stack), several 0x30-byte block copies snapshot the previous
    //        palette rows (0xA48 / 0xAC8) so that joints above `last_joint` keep their previous matrices
    const uint32_t skeleton = U32(obj + 0x34);                                                    // joint table (0x38 bytes per joint, +0 parent/child count)
    for (uint32_t joint = first_joint; joint < last_joint; ++joint) {
        const uint32_t record = joint * 0xE;                                                      // 14-byte pose record
        const int16_t *pose = reinterpret_cast<const int16_t *>(U32(reinterpret_cast<uint32_t>(blended)) + record);
        const uint16_t flags = static_cast<uint16_t>(pose[4]);                                    // +8: bit15 = scale present, bit14 = signed scale
        // decode: translation/scale halfwords are scaled to floats with K(0x800979B8) (flag set) or K(0x800979BC) (flag clear); rotation as quaternion
        float tx, ty, tz;
        if (flags & 0x8000) { const int16_t base = (flags & 0x4000) ? static_cast<int16_t>(flags) : static_cast<int16_t>(flags & 0x7FFF);
                              const float k = *reinterpret_cast<volatile float *>(0x800979B8u); tx = base * k; ty = pose[5] * k; tz = pose[6] * k; }
        else                { const float k = *reinterpret_cast<volatile float *>(0x800979BCu); tx = static_cast<int16_t>(flags) * k; ty = pose[5] * k; tz = pose[6] * k; }
        (void)tx; (void)ty; (void)tz;
        // quaternion -> 3x4 matrix + concatenation with the parent palette entry (palette + 0x30*parent), done by 0x800B7058 (matrix helper) and
        // 0x800AFC98 (quaternion normalise/convert); channel keys beyond `last_joint` are walked through the child list at skeleton + 0x38*joint + 2.
        reinterpret_cast<void (*)(float *, const float *)>(0x800B7058u)(palette + 12 * joint, accumulator);
        // joints with flag bit 0x8000 clear and non-identity scale go through the slow path: build the scale matrix (0x800B7C04), concatenate
        // (0x800B6EE4) and write the per-vertex-group scale vector (0x800B7B8C).
    }
    // --- 4. after the loop: copy the 4x3 accumulator rows back to the palette tail (0x30-byte copies at 0x800B07D4..0x800B08B0) and finish with 0x800B7058
}
}
