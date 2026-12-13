// Joint hierarchy matrix builder (0x800AFD5C, func_800AFD5C): resolves the (possibly blended) frame, then walks joints
// [start, end) keeping two matrix stacks indexed by hierarchy depth. Each joint gets translate(pos [+ animated offset]) *
// rotate(quaternion) [* scaled bind rotation] * translate(-pos) composed onto its parent, written to out[joint].
#include <stdint.h>
extern "C" {

struct CHRFrame {
    int16_t *a;
    int16_t *b;
    float rootA[3];
    float rootB[3];
    float t;
    uint16_t count;
    uint16_t pad;
};

typedef struct { float m[16]; } Mtx44;
typedef struct { float m[9]; } Mtx33;

void *func_80082874(void *dst, int c, uint32_t n);                 // memset
void CHR_FrameInterpolate_(CHRFrame *dst, CHRFrame *src) __asm__("func_800AF534");
void func_800B7058(Mtx44 *out, Mtx44 *a, Mtx44 *b);                // out = a * b (row-vector convention)
void func_800AFC98(Mtx44 *out, float *quat);                       // quaternion -> rotation matrix
void func_800B7C04(Mtx33 *out, const void *src);                   // bind rotation (3x3)
void func_800B6EE4(Mtx33 *a, Mtx33 *b, const void *c);             // 3x3 combine
void func_800B7B8C(Mtx44 *out, Mtx33 *src);                        // 3x3 -> 4x4

#define K_ONE (*(float *)0x800F79ACu)
#define K_TRANS (*(float *)0x800F79B8u)
#define K_SCALE (*(float *)0x800F79BCu)
#define K_QUAT (*(float *)0x800F79C0u)

static inline void copy44(Mtx44 *d, const Mtx44 *s) {
    uint32_t *dw = (uint32_t *)d;
    const uint32_t *sw = (const uint32_t *)s;
    dw[0] = sw[0]; dw[1] = sw[1]; dw[2] = sw[2]; dw[3] = sw[3];
    dw[4] = sw[4]; dw[5] = sw[5]; dw[6] = sw[6]; dw[7] = sw[7];
    dw[8] = sw[8]; dw[9] = sw[9]; dw[10] = sw[10]; dw[11] = sw[11];
    dw[12] = sw[12]; dw[13] = sw[13]; dw[14] = sw[14]; dw[15] = sw[15];
}

void func_800AFD5C(Mtx44 *out, uint8_t *chr, CHRFrame *frame, int unused, uint32_t start, uint32_t end) {
    Mtx44 stackA[20];                    // world matrices by depth
    Mtx44 stackB[20];                    // translation-only chain by depth
    Mtx44 local, chainB, chainA, ident, toOrigin, quatMtx, saved;
    Mtx33 bind;
    float trans[3], scale[3], quat[4];
    int16_t jointBuf[0x380];
    CHRFrame f;
    uint16_t depth = 0;
    uint16_t j;
    int hasTrans;
    int scaled;
    uint8_t *jt;

    if (!out) out = (Mtx44 *)(chr + 0x3C);
    if (frame->b) {
        f.a = jointBuf;
        CHR_FrameInterpolate_(&f, frame);
    } else {
        uint32_t *d = (uint32_t *)&f, *s = (uint32_t *)frame;   // 0x28-byte frame copied word by word
        d[0] = s[0]; d[1] = s[1]; d[2] = s[2]; d[3] = s[3]; d[4] = s[4];
        d[5] = s[5]; d[6] = s[6]; d[7] = s[7]; d[8] = s[8]; d[9] = s[9];
    }

    func_80082874(&ident, 0, 0x40);
    ident.m[0] = K_ONE;
    ident.m[15] = K_ONE;
    ident.m[10] = K_ONE;
    ident.m[5] = K_ONE;

    jt = *(uint8_t **)(chr + 0x34);
    if (start == 0) {
        depth = 0;
        copy44(&stackA[0], &ident);
        stackA[0].m[12] = f.rootA[0] - *(float *)(jt + 4);
        stackA[0].m[13] = f.rootA[1] - *(float *)(jt + 8);
        stackA[0].m[14] = f.rootA[2] - *(float *)(jt + 0xC);
        copy44(&stackB[0], &stackA[0]);
        copy44(&chainB, &stackB[0]);
        copy44(&chainA, &chainB);
    }

    for (j = (uint16_t)start; j < end; j++) {
        int16_t *e = f.a + j * 7;
        uint16_t h = (uint16_t)e[4];
        uint16_t parent;

        if (h & 0x8000) {
            hasTrans = 1;
            trans[0] = (float)(int16_t)((h & 0x4000) ? h : (h & 0x7FFF)) * K_TRANS;
            trans[1] = (float)e[5] * K_TRANS;
            trans[2] = (float)e[6] * K_TRANS;
        } else {
            hasTrans = 0;
            scale[0] = (float)(int16_t)h * K_SCALE;
            scale[1] = (float)e[5] * K_SCALE;
            scale[2] = (float)e[6] * K_SCALE;
        }

        jt = *(uint8_t **)(chr + 0x34) + j * 0x38;
        parent = *(uint16_t *)jt;
        if (parent > depth) {
            copy44(&stackA[depth + 1], &chainA);
            depth = (uint16_t)(depth + 1);
            copy44(&stackB[depth], &chainB);
        } else {
            depth = parent;
            copy44(&chainA, &stackA[depth]);
            copy44(&chainB, &stackB[depth]);
        }

        copy44(&local, &ident);
        local.m[12] = *(float *)(jt + 4);
        local.m[13] = *(float *)(jt + 8);
        local.m[14] = *(float *)(jt + 0xC);
        if (hasTrans) {
            local.m[12] = local.m[12] + trans[0];
            local.m[13] = local.m[13] + trans[1];
            local.m[14] = local.m[14] + trans[2];
        }
        func_800B7058(&chainA, &local, &chainA);
        func_800B7058(&chainB, &local, &chainB);
        chainA.m[12] = chainB.m[12];
        chainA.m[13] = chainB.m[13];
        chainA.m[14] = chainB.m[14];

        quat[0] = (float)e[0] * K_QUAT;
        quat[1] = (float)e[1] * K_QUAT;
        quat[2] = (float)e[2] * K_QUAT;
        quat[3] = (float)e[3] * K_QUAT;
        func_800AFC98(&quatMtx, quat);
        func_800B7058(&chainA, &quatMtx, &chainA);

        scaled = 0;
        if (!hasTrans && (scale[0] != K_ONE || scale[1] != K_ONE || scale[2] != K_ONE)) {
            copy44(&saved, &chainA);
            func_800B7C04(&bind, jt + 0x10);
            bind.m[0] = bind.m[0] * scale[0];
            bind.m[3] = bind.m[3] * scale[0];
            bind.m[6] = bind.m[6] * scale[0];
            bind.m[1] = bind.m[1] * scale[1];
            bind.m[4] = bind.m[4] * scale[1];
            bind.m[7] = bind.m[7] * scale[1];
            bind.m[2] = bind.m[2] * scale[2];
            bind.m[5] = bind.m[5] * scale[2];
            bind.m[8] = bind.m[8] * scale[2];
            func_800B6EE4(&bind, &bind, jt + 0x10);
            func_800B7B8C(&local, &bind);
            func_800B7058(&chainA, &local, &chainA);
            scaled = 1;
        }

        copy44(&toOrigin, &ident);
        toOrigin.m[12] = -*(float *)(jt + 4);
        toOrigin.m[13] = -*(float *)(jt + 8);
        toOrigin.m[14] = -*(float *)(jt + 0xC);
        func_800B7058(&chainA, &toOrigin, &chainA);
        copy44(&out[j], &chainA);
        copy44(&chainB, &chainA);
        if (scaled) func_800B7058(&chainA, &toOrigin, &saved);
    }
}
}
