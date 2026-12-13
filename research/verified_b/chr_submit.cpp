// Skinned character submit (0x800B10D0, func_800B10D0). Hardware path (model flag byte == 1): for each matrix slot used by the
// display list, scale the joint matrix translation by 1/scale, combine it with the model matrix and the camera, convert it to a
// GX 3x4 position matrix (and its inverse for normals when requested) and load it, then call the display list. Software path:
// allocate a vertex/normal buffer, run the CPU skinning routine into it and draw through indexed arrays.
#include <stdint.h>
extern "C" {

typedef struct { float m[16]; } Mtx44;

void func_800B7058(Mtx44 *out, Mtx44 *a, Mtx44 *b);           // out = a * b
void func_800A8BA0(float *mtx, uint32_t id);                   // GXLoadPosMtxImm
void func_80092928(const float *src, float *inv);              // PSMTXInverse
void func_800A8BF0(float *mtx, uint32_t id);                   // GXLoadNrmMtxImm
void func_800D14E4(void *list, uint32_t size);                 // GXCallDisplayList
void func_800A52FC(void);                                      // GXClearVtxDesc / vertex setup
void *func_800B23F8(uint32_t size, uint16_t *handle);          // frame buffer allocation
void func_800BB9E4(uint8_t *verts, uint8_t *inst, uint8_t *state, float scale);   // morph / blend pre-pass
void func_800A5270(uint32_t attr, void *base, uint32_t stride);   // GXSetArray
void func_800A4A78(uint32_t fmt, uint32_t attr, uint32_t cnt, uint32_t type, uint32_t frac);   // GXSetVtxAttrFmt
void func_800B1568(void *pos, void *nrm, uint8_t *verts, uint32_t a, uint32_t b, uint32_t c, uint32_t n, void *mtx, float s);
void func_80089D50(void *addr, uint32_t len);                  // DCStoreRange

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define B(p, off) (*(uint8_t *)((uint8_t *)(p) + (off)))

#define K_ONE (*(float *)0x800F7A3Cu)
#define gModelMtx (*(uint8_t **)0x8018886Cu)
#define gView ((float *)0x801F7A8Cu)
#define gPosMtx ((float *)0x801F01D8u)

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline uint32_t findSection(uint8_t *table) {
    uint32_t k = 1;
    do {
        k = (k + 1) & 0xFF;
    } while ((int32_t)W(table, k * 8) != 0xFF);
    return k;
}

void func_800B10D0(uint8_t *draw, uint8_t *inst, float scale) {
    uint8_t *model = (uint8_t *)W(inst, 0);

    if (B(W(model, 8), 0) == 1) {
        uint8_t *mats = (uint8_t *)W(draw, 0x138);
        float inv = K_ONE / scale;
        uint32_t flags = B(inst, 0x14);
        uint32_t n = B(inst, 0x15);
        uint32_t k = findSection((uint8_t *)W(model, 0xC));
        uint8_t *slots = (uint8_t *)W(W(model, 8) + k * 8, 0x1C);
        int normals = (flags >> 1) & 1;
        int i;

        for (i = 0; i < (int)n; i++) {
            Mtx44 local, mv;
            float nrm[12];
            const float *M = mv.m;
            const float *V = gView;
            float *O = gPosMtx;
            int r, c;

            for (r = 0; r < 16; r++) ((uint32_t *)&local)[r] = ((uint32_t *)(mats + slots[i] * 64))[r];
            local.m[12] = local.m[12] * inv;
            local.m[13] = local.m[13] * inv;
            local.m[14] = local.m[14] * inv;
            func_800B7058(&mv, &local, (Mtx44 *)(gModelMtx + 0x10));
            for (r = 0; r < 3; r++)
                for (c = 0; c < 3; c++)
                    O[c * 4 + r] = fmadds(M[r * 4 + 2], V[8 + c], fmadds(M[r * 4 + 0], V[0 + c], M[r * 4 + 1] * V[4 + c]));
            for (c = 0; c < 3; c++)
                O[c * 4 + 3] = fmadds(M[14], V[8 + c], fmadds(M[12], V[0 + c], M[13] * V[4 + c])) + V[12 + c];
            func_800A8BA0(O, i * 3);
            if (normals) {
                func_80092928(O, nrm);
                func_800A8BF0(nrm, i * 3);
            }
        }
        func_800D14E4((void *)W(model, 0), W(model, 4));
    } else {
        uint8_t *state = draw + 0xC4;
        void *mats = (void *)W(draw, 0x138);
        uint8_t *mdl;
        float inv;
        uint32_t k;
        uint8_t *geo;
        uint8_t *sec;
        uint32_t nverts, size;
        uint32_t a, b, c;
        uint8_t *verts;
        uint16_t handle;
        uint8_t *pos, *nrm;

        func_800A52FC();
        mdl = (uint8_t *)W(inst, 0);
        inv = K_ONE / scale;
        k = findSection((uint8_t *)W(mdl, 0xC));
        geo = (uint8_t *)W(mdl, 8);
        nverts = *(uint16_t *)(geo + 2);
        sec = geo + k * 8;
        a = W(geo, 0xC);
        size = nverts * 15;
        verts = (uint8_t *)W(sec, 0x14);
        b = W(sec, 4);
        c = W(sec, 0xC);
        handle = 0;
        pos = (uint8_t *)func_800B23F8(size, &handle);
        nrm = pos + nverts * 12;
        if (W(inst, 0x10)) func_800BB9E4(verts, inst, state, scale);
        if (!pos) return;
        func_800A5270(9, pos, 0xC);
        func_800A4A78(2, 9, 1, 4, 0);
        func_800A5270(10, nrm, 3);
        func_800B1568(pos, nrm, verts, a, b, c, nverts, mats, inv);
        func_80089D50(pos, (size + 0x20) & 0x001FFFE0);
        func_800D14E4((void *)W(mdl, 0), W(mdl, 4));
        func_800A4A78(2, 9, 1, 3, 0);
    }
}
}
