// GMF model-file parser (0x800B2958, func_800B2958). Streams a 'GMF1'/'GMF2' file through the read callback: header, material
// records (0x9C), object records (0x34), material-texture records (0x18) with their packed shader data, texture-pair table,
// texture headers (0x2C, optional extension), texel/palette data, then builds the GX texture objects (with a second
// palette-split copy for CI textures that need it), relocates every file offset and measures each material's display list.
// The scratch records are read into one stack area exactly as the original frame lays them out (records overlap there).
#include <stdint.h>
extern "C" {

typedef void (*ReadFn)(void *dst, uint32_t len);

void *func_80082874(void *dst, int c, uint32_t n);                 // memset
void func_800B7B1C(void *slot);                                    // material defaults
void func_800B6AA8(uint8_t *mat, uint8_t *defaults, uint8_t *obj); // default material/object pair
void func_800B6178(const char *fmt, ...);                          // fatal report
void *func_800B9E80(uint32_t size, uint32_t align, int heap);      // heap allocation
void func_800B9E08(int err);                                       // CHR error
void func_80089D50(void *addr, uint32_t len);                      // DCStoreRange
void func_800AE7A4(uint8_t *tex);                                  // shader setup for single-stage textures
void func_8008A9B4(const char *fmt, ...);                          // OSReport
void func_800C880C(void *base, uint32_t n, uint32_t size, void *cmp);   // qsort
uint32_t func_800B27D0(uint32_t w, uint32_t h);                    // mip count
void func_800A712C(uint32_t w, uint32_t h, uint32_t fmt, uint32_t mip, uint32_t maxLod);   // GXGetTexBufferSize-style check
uint32_t func_800B2870(uint32_t w, uint32_t h, uint32_t bpp, uint32_t mip);                 // texel data size
void func_800A7938(void *tlut, void *data, uint32_t fmt, uint32_t n);                       // GXInitTlutObj
void func_800A759C(void *obj, void *data, uint32_t w, uint32_t h, uint32_t fmt, uint32_t ws, uint32_t wt, uint32_t mip, uint32_t tlut);   // GXInitTexObjCI
void func_800A7350(void *obj, void *data, uint32_t w, uint32_t h, uint32_t fmt, uint32_t ws, uint32_t wt, uint32_t mip);  // GXInitTexObj
int func_800B3F48(void);                                           // LOD bias override active
float func_800B3F28(void);                                         // LOD bias override value
void func_800A75E4(void *obj, uint32_t minf, uint32_t magf, uint32_t biasClamp, uint32_t edge, uint32_t aniso, float minLod, float maxLod, float bias);   // GXInitTexObjLOD
void func_800B26E8(void *pal, uint32_t n);                         // palette split
void func_800B1B00(uint8_t *mat, uint8_t *walker, uint32_t flags); // display-list walker start
int func_800B1EC4(uint8_t *walker);                                // walker step
void func_800B19B8(void);                                          // walker end

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define B(p, off) (*(uint8_t *)((uint8_t *)(p) + (off)))
#define F(p, off) (*(float *)((uint8_t *)(p) + (off)))

#define gTexIds (*(uint32_t **)0x801886ACu)
#define gTexPairs (*(uint32_t **)0x801886A8u)
#define gChrLimits ((uint8_t *)0x80188884u)
#define gDefMat ((uint8_t *)0x801F5220u)
#define gDefObj ((uint8_t *)0x801F4520u)
#define K_DEFAULT (*(uint32_t *)0x800F7D44u)

#define MAGIC_GMF1 0x474D4631
#define MAGIC_GMF2 0x474D4632

static inline uint32_t rel(uint32_t v, uint32_t from, uint32_t to) { return to + (v - from); }

void func_800B2958(uint8_t *chr, ReadFn read, int heap, uint32_t *info) {
    uint8_t L[0x118] __attribute__((aligned(8)));          // L[x] mirrors the original frame at r1 + x
    uint32_t pos;
    uint32_t i, k;
    uint32_t nMat, nObj, nTex, nPairs, nTexRec, nUniq, nIds, nTexHdr;
    uint32_t objBase, texBase, dataBase, v;
    uint8_t *mat, *obj, *data, *texRec;
    uint8_t *hdrs;
    int32_t m;

    W(chr, 0) = 0;
    func_80082874(chr, 0, 0x30);
    W(chr, 8) = (uint32_t)gDefMat;
    W(chr, 0x14) = (uint32_t)gDefObj;
    W(chr, 0) = 0x40;
    func_800B7B1C(L + 0x20);
    {
        uint8_t *dm = gDefMat, *dobj = gDefObj;
        uint32_t d = K_DEFAULT;
        do {
            func_80082874(dobj, 0, 0x34);
            W(dobj, 0) = d;
            W(dobj, 4) = d;
            W(dobj, 8) = d;
            W(dobj, 0x10) = d;
            W(dobj, 0x14) = d;
            W(dobj, 0x18) = d;
            func_800B6AA8(dm, L + 0x20, dobj);
            dm += 0x9C;
            dobj += 0x34;
        } while ((int32_t)dm <= (int32_t)(gDefMat + 0x2664));
    }

    W(L, 0xF8) = 0;
    read(L + 0xF8, 4);
    if (W(L, 0xF8) - MAGIC_GMF1 > 1) {
        func_800B6178((const char *)0x800F7B90u);
        return;
    }
    pos = 0xC;
    read(L + 0xFC, 4);
    read(L + 0x100, 4);
    if (W(L, 0xF8) == MAGIC_GMF2) {
        pos = 0x10;
        read(L + 0x104, 4);
    }
    W(L, 0x4C) = 0;
    k = W(L, 0xF8) == MAGIC_GMF1 ? 0x2C : 0x30;
    pos += k;
    read(L + 0x20, k);
    if ((int32_t)W(L, 0x2C) == -1) W(L, 0x2C) = 0;
    for (k = 0; k < 0x30; k += 4) W(chr, k) = W(L, 0x20 + k);
    if ((int32_t)W(chr, 8) == -1) W(chr, 8) = 0;
    if ((int32_t)W(chr, 0x14) == -1) W(chr, 0x14) = 0;
    if ((int32_t)W(chr, 0x18) == -1) W(chr, 0x18) = 0;
    if ((int32_t)W(chr, 0x24) == -1) W(chr, 0x24) = 0;
    if ((int32_t)W(chr, 0x1C) == -1) W(chr, 0x1C) = 0;
    if ((int32_t)W(chr, 0x20) == -1) W(chr, 0x1C) = 0;   // (sic) clears the display-list word, not the pair table
    W(L, 0x110) = 0;
    pos += 4;
    read(L + 0x108, 4);

    nMat = W(chr, 0);
    if (nMat != 0) {
        // materials
        W(chr, 8) = (uint32_t)func_800B9E80(nMat * 0x9C, 0x10, heap);
        for (i = 0; i < nMat; i++) {
            pos += 0x94;
            read(L + 0x60, 0x94);
            mat = (uint8_t *)W(chr, 8) + i * 0x9C;
            W(mat, 0) = W(L, 0x60);
            W(mat, 4) = W(L, 0x64);
            W(mat, 8) = W(L, 0x68);
            W(mat, 0xC) = W(L, 0x6C);
            for (k = 0; k < 0x40; k += 4) W(mat, 0x10 + k) = W(L, 0x70 + k);
            for (k = 0; k < 0x40; k += 4) W(mat, 0x50 + k) = W(L, 0xB0 + k);
            B(mat, 0x90) = B(L, 0xF0);
            B(mat, 0x91) = 0;
            W(mat, 0x94) = 0;
            W(mat, 0x98) = 0;
        }

        // objects
        nObj = W(L, 0x108);
        objBase = W(chr, 0x14);
        W(chr, 0x14) = (uint32_t)func_800B9E80(nObj * 0x34, 0x10, heap);
        for (i = 0; i < nObj; i++) {
            uint8_t f;
            pos += 0x34;
            read(L + 0x50, 0x34);
            obj = (uint8_t *)W(chr, 0x14) + i * 0x34;
            W(obj, 0) = W(L, 0x50);
            W(obj, 0xC) = W(L, 0x5C);
            W(obj, 4) = W(L, 0x54);
            W(obj, 8) = W(L, 0x58);
            W(obj, 0x10) = W(L, 0x60);
            W(obj, 0x1C) = W(L, 0x6C);
            W(obj, 0x14) = W(L, 0x64);
            W(obj, 0x18) = W(L, 0x68);
            W(obj, 0x20) = W(L, 0x70);
            W(obj, 0x24) = W(L, 0x74);
            F(obj, 0x2C) = F(L, 0x7C);
            B(obj, 0x30) = 0;
            B(obj, 0x30) = (B(L, 0x80) != 0) | B(obj, 0x30);
            f = B(obj, 0x30);
            if (B(L, 0x81)) f |= 2;
            B(obj, 0x30) = f;
            if (B(obj, 0x30) & 1) B(obj, 0x30) |= 0x80;
            B(obj, 0x31) = B(L, 0x82);
            B(obj, 0x32) = B(L, 0x83);
            B(obj, 0x33) = 0;
        }

        // material -> object links; count the distinct texture sets
        nTex = 0;
        nUniq = 0;
        for (i = 0; i < nMat; i++) {
            uint32_t tex;
            mat = (uint8_t *)W(chr, 8) + i * 0x9C;
            obj = (uint8_t *)W(chr, 0x14) + (W(mat, 0) - objBase);
            W(mat, 0) = (uint32_t)obj;
            tex = W(obj, 0x20);
            k = 0;
            if (k < nUniq && gTexIds[0] != tex) {
                uint32_t *p = gTexIds;
                for (;;) {
                    k++;
                    if (k >= nUniq) break;
                    if (*++p == tex) break;
                }
            }
            if (k == nUniq) {
                if (nUniq >= W(gChrLimits, 0x68)) func_800B9E08(0x1A);
                gTexIds[nUniq] = tex;
                nUniq++;
                nTex += W(obj, 0x24);
            }
        }

        // material-texture records
        W(L, 0x110) = nTex;
        texBase = pos;
        W(chr, 0x18) = (uint32_t)func_800B9E80(nTex * 0x18, 0x10, heap);
        for (i = 0; i < W(L, 0x110); i++) {
            uint8_t *t;
            pos += 0xC;
            read(L + 0x50, 0xC);
            t = (uint8_t *)W(chr, 0x18) + i * 0x18;
            W(t, 0) = W(L, 0x50);
            W(t, 4) = 0;
            W(t, 8) = W(L, 0x54);
            B(t, 0x14) = 0;
            B(t, 0x14) = (B(L, 0x58) != 0) | B(t, 0x14);
            if (B(t, 0x14) & 1) B(t, 0x14) |= 0x80;
            H(t, 0xE) = 0;
            W(t, 0x10) = 0;
            H(t, 0xC) = H(L, 0x56);
            B(t, 0x15) = B(L, 0x59);
            B(t, 0x16) = 0xFF;
            B(t, 0x17) = 0;
        }
        for (i = 0; i < nObj; i++) {
            obj = (uint8_t *)W(chr, 0x14) + i * 0x34;
            W(obj, 0x20) = W(chr, 0x18) + ((W(obj, 0x20) - texBase) / 12) * 0x18;
        }

        // packed shader data for the material-texture records
        dataBase = pos;
        v = W(chr, 0x24) - pos;
        data = (uint8_t *)func_800B9E80(v + 0x20, 0x20, heap) + (pos & 0x1F);
        pos += v;
        read(data, v);
        func_80089D50(data, v);
        for (i = 0; i < nTex; i++) {
            uint8_t *p;
            uint32_t stages;
            texRec = (uint8_t *)W(chr, 0x18) + i * 0x18;
            W(texRec, 0) = rel(W(texRec, 0), dataBase, (uint32_t)data);
            p = (uint8_t *)W(texRec, 0);
            stages = 0;
            W(p, 0) = rel(W(p, 0), dataBase, (uint32_t)data);
            W(p, 8) = rel(W(p, 8), dataBase, (uint32_t)data);
            W(p, 0xC) = rel(W(p, 0xC), dataBase, (uint32_t)data);
            if (W(W(p, 0xC), 0) != 0xFF) {
                k = 0;
                do {
                    uint8_t *q = (uint8_t *)W(p, 8) + k * 8;
                    W(q, 4) = rel(W(q, 4), dataBase, (uint32_t)data);
                    if (W(W(p, 0xC) + k * 8, 0) == 0xA) B(W(chr, 0x18) + i * 0x18, 0x14) |= 2;
                    if (W(W(p, 0xC) + k * 8, 0) == 0xB) B(W(chr, 0x18) + i * 0x18, 0x14) |= 4;
                    if (W(W(p, 0xC) + k * 8, 0) == 0xC) B(W(chr, 0x18) + i * 0x18, 0x14) |= 4;
                    k++;
                    stages++;
                } while (W(W(p, 0xC) + k * 8, 0) != 0xFF);
            }
            if ((int32_t)W(L, 0x100) == -1) continue;
            if (W(W(p, 0xC), 0) == 0) {
                uint8_t *tr = (uint8_t *)W(chr, 0x18) + i * 0x18;
                uint8_t *q;
                uint32_t n;
                func_800AE7A4(tr);
                q = (uint8_t *)W(p, 8) + stages * 8 + 0x18;
                W(q, 4) = rel(W(q, 4), dataBase, (uint32_t)data);
                n = H(W(p, 8) + stages * 8, 0x1A);
                if (n > 10) func_8008A9B4((const char *)0x800F7C08u, n);
                if (n != B(tr, 0x15)) func_8008A9B4((const char *)0x800F7C58u, n, B(tr, 0x15));
                if (B(W(p, 8) + stages * 8, 0x18) != 1) func_8008A9B4((const char *)0x800F7CB0u, B(W(p, 8) + stages * 8, 0x18));
            } else {
                uint8_t *q = (uint8_t *)W(p, 8);
                uint32_t n = H(q, 2);
                uint8_t *a, *b;
                uint8_t *ctr;
                W(q + stages * 8, 4) = rel(W(q + stages * 8, 4), dataBase, (uint32_t)data);
                W(W(p, 8) + stages * 8 + 8, 4) = rel(W(W(p, 8) + stages * 8 + 8, 4), dataBase, (uint32_t)data);
                W(W(p, 8) + stages * 8 + 0x10, 4) = rel(W(W(p, 8) + stages * 8 + 0x10, 4), dataBase, (uint32_t)data);
                b = (uint8_t *)W(W(p, 8) + stages * 8, 4);
                a = (uint8_t *)W(W(p, 8) + stages * 8, 0xC);
                W(L, 0x50) = 0;
                W(L, 0x54) = 0;
                W(L, 0x58) = 0;
                for (k = 0; k < n; k++) {
                    uint16_t t16;
                    B(L, 0x60) = a[0];
                    B(L, 0x62) = a[1];
                    B(L, 0x64) = a[2];
                    B(L, 0x61) = b[0];
                    B(L, 0x63) = b[1];
                    B(L, 0x65) = b[2];
                    if (a[0] < a[1]) { t16 = H(L, 0x60); H(L, 0x60) = H(L, 0x62); H(L, 0x62) = t16; }
                    if (B(L, 0x62) < B(L, 0x64)) { t16 = H(L, 0x62); H(L, 0x62) = H(L, 0x64); H(L, 0x64) = t16; }
                    if (B(L, 0x60) < B(L, 0x62)) { t16 = H(L, 0x60); H(L, 0x60) = H(L, 0x62); H(L, 0x62) = t16; }
                    if (B(L, 0x62) < B(L, 0x64)) { t16 = H(L, 0x62); H(L, 0x62) = H(L, 0x64); H(L, 0x64) = t16; }
                    a[0] = B(L, 0x60);
                    a[1] = B(L, 0x62);
                    a[2] = B(L, 0x64);
                    b[0] = B(L, 0x61);
                    b[1] = B(L, 0x63);
                    b[2] = B(L, 0x65);
                    if (B(L, 0x60) == 0xFF) {
                        ctr = L + 0x50;
                    } else {
                        ctr = L + 0x4C;
                        if (B(L, 0x60)) ctr = L + 0x50;
                        if (B(L, 0x62)) ctr += 4;
                        if (B(L, 0x64)) ctr += 4;
                    }
                    W(ctr, 0) += 1;
                    a += 3;
                    b += 3;
                }
            }
        }
    }

    // texture pairs and texture headers
    nIds = W(chr, 0xC);
    if (W(chr, 4) == 0) W(chr, 4) = nIds;
    nPairs = W(chr, 4);
    if (nPairs != 0) {
        uint32_t nSorted;
        uint32_t prev;
        if (nIds) W(chr, 0x10) = (uint32_t)func_800B9E80(nIds * 8, 0x10, heap);
        pos += nPairs * 12;
        W(chr, 0x20) = (uint32_t)func_800B9E80(nPairs * 12, 0x10, heap);
        read((void *)W(chr, 0x20), nPairs * 12);
        nSorted = 0;
        for (i = 0; i < nPairs; i++) {
            uint32_t *e = (uint32_t *)(W(chr, 0x20) + i * 12);
            uint32_t *end = e + 1;
            do {
                uint32_t id = *e++;
                if ((int32_t)id != -1) {
                    if (nSorted >= W(gChrLimits, 0x68)) func_800B9E08(0x1A);
                    gTexPairs[nSorted * 2] = id;
                    gTexPairs[nSorted * 2 + 1] = 0;
                    nSorted++;
                }
            } while (e <= end);
        }
        func_800C880C(gTexPairs, nSorted, 8, (void *)0x800B28C8u);
        nTexHdr = 0;
        prev = 0xFFFFFFFFu;
        for (k = 0; k < nSorted; k++) {
            uint32_t id = gTexPairs[k * 2];
            gTexPairs[k * 2 + 1] = nTexHdr;
            if (id != prev) {
                prev = id;
                nTexHdr++;
            }
        }
        hdrs = (uint8_t *)func_800B9E80(nTexHdr * 0x2C, 0x10, heap);
        for (i = 0; i < nPairs; i++) {
            uint32_t *e = (uint32_t *)(W(chr, 0x20) + i * 12);
            int s;
            for (s = 0; s <= 1; s++) {
                uint32_t id = e[s];
                if ((int32_t)id == -1) {
                    e[s] = 0;
                } else {
                    int32_t idx = -1;
                    uint32_t j;
                    for (j = 0; j < nSorted; j++) {
                        if (gTexPairs[j * 2] == id) {
                            idx = gTexPairs[j * 2 + 1];
                            break;
                        }
                    }
                    if (idx == -1) idx = 0;
                    e[s] = (uint32_t)(hdrs + idx * 0x2C);
                }
            }
        }
        if ((int32_t)nTexHdr > 0) {
            uint8_t *h = hdrs;
            for (m = nTexHdr; m != 0; m--, h += 0x2C) {
                pos += 0x2C;
                read(h, 0x2C);
                if ((int32_t)W(h, 0x28) == -1) {
                    W(h, 0x28) = 0;
                } else {
                    void *x;
                    pos += 0x2C;
                    x = func_800B9E80(0x2C, 0x20, heap);
                    W(h, 0x28) = (uint32_t)x;
                    read(x, 0x2C);
                }
            }
        }
        if (nIds) {
            pos += nIds * 8;
            read((void *)W(chr, 0x10), nIds * 8);
        }

        for (m = 0; m < (int32_t)nTexHdr; m++) {
            uint8_t *e = hdrs + m * 0x2C;
            uint32_t w = (1u << B(e, 0x24)) & 0xFFFF;
            uint32_t h = (1u << B(e, 0x25)) & 0xFFFF;
            uint8_t *ex = (uint8_t *)W(e, 0x28);
            uint32_t maxLod = 0;
            int ci = 0;
            int split = 0;
            uint32_t bpp, fmt, mip, size, palSize;
            uint8_t *buf;

            if (ex) {
                uint32_t f = B(ex, 1);
                W(ex, 0x1C) = 0;
                if (f - 8 <= 1) {
                    ci = 1;
                    bpp = f == 8 ? 4 : 8;
                    if (B(ex, 7) == 0) {
                        B(ex, 7) = 0;
                        split = 1;
                    }
                } else {
                    bpp = (f & 0xFF) == 0xE ? 4 : 0x20;
                }
                fmt = B(ex, 1);
                mip = B(ex, 0);
            } else {
                bpp = 4;
                fmt = 0xE;
                mip = 1;
            }
            if (mip) maxLod = func_800B27D0(w, h) & 0xFF;
            if (pos & 0x1F) {
                k = 0x20 - (pos & 0x1F);
                pos += k;
                read(L + 0x50, k);
            }
            func_800A712C(w, h, fmt, mip, maxLod);
            size = func_800B2870(w, h, bpp, maxLod > 1);
            palSize = 0;
            if (ci) {
                palSize = split ? H(ex, 0xC) << 2 : H(ex, 0xC) * 2;
                if (palSize & 0x1F) palSize = palSize + 0x20 - (palSize & 0x1F);
                size += palSize;
            }
            buf = (uint8_t *)func_800B9E80(size, 0x20, heap);
            if (buf) {
                pos += size;
                read(buf, size);
                func_80089D50(buf, size);
            }
            W(e, 0) = (uint32_t)buf;
            if (ci) W(ex, 8) = (uint32_t)(buf + size - palSize);

            if (ex) {
                void *tobj;
                uint32_t minf, magf;
                float lo, hi, bias;
                if ((uint32_t)B(ex, 1) - 8 <= 1) {
                    func_800A7938(ex + 0x10, (void *)W(ex, 8), B(ex, 7), H(ex, 0xC));
                    func_800A759C(e + 4, (void *)W(e, 0), w, h, B(ex, 1), B(e, 0x26), B(e, 0x27), B(ex, 0), 0);
                } else {
                    func_800A7350(e + 4, (void *)W(e, 0), w, h, B(ex, 1), B(e, 0x26), B(e, 0x27), B(ex, 0));
                }
                tobj = e + 4;
                minf = B(ex, 2);
                magf = B(ex, 3);
                lo = F(ex, 0x20);
                hi = F(ex, 0x24);
                bias = func_800B3F48() ? func_800B3F28() : F(ex, 0x28);
                func_800A75E4(tobj, minf, magf, B(ex, 4), B(ex, 5), B(ex, 6), lo, hi, bias);
            } else {
                func_800A7350(e + 4, (void *)W(e, 0), w, h, 0xE, 1, 1, 1);
            }

            if (ci && split) {
                uint8_t *dup = (uint8_t *)func_800B9E80(0x58, 0x20, 0);
                uint8_t *dx;
                uint8_t *pal, *pal2;
                uint32_t minf, magf;
                float lo, hi, bias;
                W(ex, 0x1C) = (uint32_t)dup;
                for (k = 0; k < 0x2C; k += 4) W(dup, k) = W(e, k);
                for (k = 0; k < 0x2C; k += 4) W(dup, 0x2C + k) = W(ex, k);
                pal = (uint8_t *)W(ex, 8);
                dup = (uint8_t *)W(ex, 0x1C);
                pal2 = pal + H(ex, 0xC) * 2;
                if ((uint32_t)pal2 & 0x1F) pal2 = pal2 + 0x20 - ((uint32_t)pal2 & 0x1F);
                dx = dup + 0x2C;
                W(dx, 8) = (uint32_t)pal2;
                func_800B26E8(pal, H(ex, 0xC));
                func_800B26E8(pal2, H(ex, 0xC));
                func_80089D50(pal, H(ex, 0xC) << 1);
                func_80089D50(pal2, H(ex, 0xC) << 1);
                func_800A7938(dup + 0x3C, (void *)W(dx, 8), B(dx, 7), H(dx, 0xC));
                func_800A759C(dup + 4, (void *)W(dup, 0), w, h, B(dx, 1), B(dup, 0x26), B(dup, 0x27), B(dup, 0x2C), 1);
                minf = B(dx, 2);
                magf = B(dx, 3);
                lo = F(dx, 0x20);
                hi = F(dx, 0x24);
                bias = func_800B3F48() ? func_800B3F28() : F(dx, 0x28);
                func_800A75E4(dup + 4, minf, magf, B(dx, 4), B(dx, 5), B(dx, 6), lo, hi, bias);
            }
        }
    }

    // material-texture records -> texture pair pointers
    v = W(chr, 0x18);
    if (v && W(L, 0x110)) {
        if (info) {
            for (i = 0; i < W(L, 0x110); i++) {
                uint8_t *t = (uint8_t *)W(chr, 0x18) + i * 0x18;
                uint32_t idx = W(t, 8);
                if ((int32_t)idx != -1 && idx >= W(chr, 4)) {
                    func_8008A9B4((const char *)0x800F7CFCu, i, idx, W(chr, 4));
                    W(W(chr, 0x18) + i * 0x18, 8) = W(chr, 4) - 1;
                }
            }
        }
        for (i = 0; i < W(L, 0x110); i++) {
            uint8_t *t = (uint8_t *)W(chr, 0x18) + i * 0x18;
            uint32_t idx = W(t, 8);
            if ((int32_t)idx != -1) {
                if (idx >= W(chr, 4)) {
                    func_8008A9B4((const char *)0x800F7CFCu, i, idx, W(chr, 4));
                    W(W(chr, 0x18) + i * 0x18, 8) = W(chr, 4) - 1;
                }
                t = (uint8_t *)W(chr, 0x18) + i * 0x18;
                W(t, 8) = W(chr, 0x20) + W(t, 8) * 12;
            }
        }
    }

    // objects inherit the alpha flag of their textures
    for (i = 0; i < W(L, 0x108); i++) {
        uint8_t *o = (uint8_t *)W(chr, 0x14) + i * 0x34;
        uint32_t n = W(o, 0x24);
        for (k = 0; k < n; k++)
            if (B(W(o, 0x20) + k * 0x18, 0x14) & 2) B(o, 0x30) |= 4;
    }

    // display-list sizes
    for (i = 0; i < W(chr, 0); i++) {
        uint32_t total = 0;
        func_800B1B00((uint8_t *)W(chr, 8) + i * 0x9C, L + 0x50, 0x8001);
        while (func_800B1EC4(L + 0x50)) total += W(L, 0x6C);
        W(W(W(chr, 8) + i * 0x9C, 0), 0x28) = total;
        func_800B19B8();
    }

    if (info) {
        info[0] = pos;
        info[1] = W(L, 0x100);
    }
}
}
