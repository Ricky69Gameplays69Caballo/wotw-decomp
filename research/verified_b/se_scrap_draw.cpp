// SpecialEvents/SE_Scrap: crane render (0x80073A40, func_80073A40). Builds the crane's model matrices from its turn angle
// (this+0x64) and path position (this+0x34): the base, the rotating jib (offset by the transformed pivot), the hook (only
// when draw_hook is set, its world position kept in this+0x4C) and the load below it; each goes into the arena geometry
// record (this+0xC + id * 0x9C: rotation rows at +0x10/+0x20/+0x30, position +0x40, w +0x4C) and is submitted.
#include <stdint.h>
extern "C" {

void func_800B5D58(uint8_t *light);                         // select the lighting set (0 = none)
void func_800045B8(float *m, float *rot, float scale);      // MATHS: rotation matrix from Euler angles, scaled
void func_80003E88(float *out, float *m);                   // MATHS: matrix copy (3x3 -> 4x4)
void func_800041C4(float *m);                               // MATHS: matrix transpose / inverse
void func_80003918(float *out, float *m, float *v);         // MATHS: transform a vector
void func_800B8B68(uint8_t *list, uint8_t *geo);            // submit the model
float func_800813EC(float x);                               // cosf
float func_800814EC(float x);                               // sinf

#define MGR (*(uint8_t **)0x801A5B44u)
#define B(p, o) (*(uint8_t *)((uint8_t *)(p) + (o)))
#define W(p, o) (*(uint32_t *)((uint8_t *)(p) + (o)))
#define F(p, o) (*(float *)((uint8_t *)(p) + (o)))
#define K(a) (*(const float *)(0x800F0000u + (a)))

static inline void copy3(void *d, const void *s) {
    W(d, 0) = W(s, 0);
    W(d, 4) = W(s, 4);
    W(d, 8) = W(s, 8);
}

static inline uint8_t *georec(uint8_t *self, uint32_t idb) {
    return (uint8_t *)W(self, 0xC) + B(self, idb) * 0x9C;
}

static inline float geoscale(uint8_t *self, uint32_t idb) {
    return F((uint8_t *)W((uint8_t *)W(self, 0xC) + B(self, idb) * 0x9C, 0), 0x2C);
}

static inline void place(uint8_t *g, const float *m, const float *pos) {
    F(g, 0x10) = m[0];
    F(g, 0x14) = m[1];
    F(g, 0x18) = m[2];
    F(g, 0x20) = m[3];
    F(g, 0x24) = m[4];
    F(g, 0x28) = m[5];
    F(g, 0x30) = m[6];
    F(g, 0x34) = m[7];
    F(g, 0x38) = m[8];
    F(g, 0x40) = pos[0];
    F(g, 0x44) = pos[1];
    F(g, 0x4C) = K(0x6514);
    F(g, 0x48) = pos[2];
}

void func_80073A40(uint8_t *self, int draw_hook) {
    float ang[3], rot[3], m[9], inv[16], v[3], piv[3], jib[3], jang[3], jrot[3], jm[9];
    float load[3], hang[3], hrot[3], hm[9], tmp[3];
    uint8_t *g;
    float a;
    copy3(ang, (const void *)0x800F64FCu);
    func_800B5D58((uint8_t *)W(MGR + 0x30000, -0x2784) + 0x212C);
    ang[1] = F(self, 0x64);
    copy3(rot, ang);
    g = georec(self, 0x69);
    func_800045B8(m, rot, geoscale(self, 0x69));
    place(g, m, (float *)(self + 0x34));
    func_800B8B68(self + 4, g);
    func_80003E88(inv, m);
    func_800041C4(inv);
    copy3(v, (const void *)0x800F6508u);
    func_80003918(rot, inv, v);
    a = ang[1] / K(0x6518);
    piv[0] = F(self, 0x34) + rot[0];
    piv[1] = F(self, 0x38) + rot[1];
    piv[2] = F(self, 0x3C) + rot[2];
    jang[0] = func_800814EC(a * K(0x651C)) * K(0x6520);
    jang[1] = ang[1];
    a = ang[1] / K(0x6518);
    jang[2] = func_800813EC(a * K(0x651C)) * K(0x6520);
    copy3(jrot, jang);
    g = georec(self, 0x68);
    func_800045B8(jm, jrot, geoscale(self, 0x68));
    place(g, jm, piv);
    func_800B8B68(self + 4, g);
    func_80003E88(inv, jm);
    func_800041C4(inv);
    v[0] = K(0x6524);
    v[1] = K(0x6528);
    v[2] = K(0x6524);
    func_80003918(jrot, inv, v);
    F(self, 0x4C) = piv[0] + jrot[0];
    F(self, 0x50) = piv[1] + jrot[1];
    F(self, 0x54) = piv[2] + jrot[2];
    v[1] = K(0x652C);
    v[2] = K(0x6524);
    v[0] = K(0x6524);
    func_80003918(tmp, inv, v);
    load[0] = piv[0] + tmp[0];
    load[1] = piv[1] + tmp[1];
    load[2] = piv[2] + tmp[2];
    copy3(hang, jang);
    copy3(hrot, hang);
    g = georec(self, 0x6A);
    func_800045B8(hm, hrot, geoscale(self, 0x6A));
    if (draw_hook) {
        place(g, hm, (float *)(self + 0x4C));
        func_800B8B68(self + 4, g);
    }
    func_800B5D58(0);
    copy3(hrot, hang);
    g = georec(self, 0x6B);
    func_800045B8(hm, hrot, geoscale(self, 0x6B));
    place(g, hm, load);
    func_800B8B68(self + 4, g);
}
}
