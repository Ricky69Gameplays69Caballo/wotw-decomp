// Sound instance controls (sound up: small-data 0x80259730; instances 0x8020741C, 0x64 each: voice +0, second
// voice +4 or -1, position +0x14..+0x1C, active +0x5C; slot lookup 0x800C4C84). 0x800C42A0 stops a sound: when its
// voice is allocated (0x80208D1C table) it detaches a stream playing it (the single stream record 0x8020921C,
// 0xF0 bytes: owner +0, busy +4, link +0x80 cleared; the original's search loop runs once), stops and frees the
// instance (0x800C4E58, 0x800C4CF0) and closes that stream (0x800C6C00). 0x800C5870 places a sound at distance
// x * 10 on the x axis, derives the attenuation distance (length via 0x800C0EBC and sqrtf over the reference
// 0x8025971C, at least 1) and the pan (0x800C5EA0 against the up axis) and applies them to its voices
// (0x80204E1C, 0x98 each, 0x800C5A54).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define SOUND_UP W(0x80259730u)
#define SOUNDS 0x8020741Cu
#define STREAMS 0x8020921Cu
#define VOICES 0x80204E1Cu

extern "C" {
void func_800C03A8(const char *fmt, ...);                       // debug print
int func_800C4C84(uint32_t handle);
void func_800C4E58(int slot);
void func_800C4CF0(int slot);
void func_800C6C00(uint32_t stream);
float func_800C0EBC(float *a, float *b);
float func_800810E4(float x);                                   // sqrtf
float func_800C5EA0(float *pos, float *up);
void func_800C5A54(uint32_t voice, float a, float dist, float b, float pan);
}

extern "C" void func_800C42A0(uint32_t handle) {
    int res = -1;
    if (SOUND_UP == 0)
        return;
    func_800C03A8((const char *)0x800F97C0u);
    int slot = func_800C4C84(handle);
    if (slot < 0)
        return;
    uint32_t e = SOUNDS + slot * 0x64;
    if (W(e + 0x5C) == 0 || W(0x80208D1Cu + W(e) * 4) == 0)
        return;
    for (int k = 0; k < 1; k++) {
        uint32_t s = STREAMS + k * 0xF0;
        if (W(s + 4) != 0 && W(s) == e) {
            W(s + 0x80) = k;
            res = k;
            break;
        }
    }
    func_800C4E58(slot);
    func_800C4CF0(slot);
    if (res > -1)
        func_800C6C00(STREAMS + res * 0xF0);
}

extern "C" void func_800C5870(uint32_t handle, float x) {
    float pos[3], up[3];
    float one = F(0x800F99D0u);
    if (SOUND_UP == 0)
        return;
    int slot = func_800C4C84(handle);
    if (slot < 0)
        return;
    uint32_t e = SOUNDS + slot * 0x64;
    if (W(e + 0x5C) == 0)
        return;
    float zero = F(0x800F99D8u);
    float z = F(e + 0x1C);
    float px = x * F(0x800F99D4u);
    F(e + 0x14) = px;
    F(e + 0x18) = zero;
    *(volatile float *)&pos[0] = px;
    *(volatile float *)&pos[2] = z;
    *(volatile float *)&pos[1] = zero;
    float dist = func_800810E4(func_800C0EBC(pos, pos)) / F(0x8025971Cu);
    if (dist < one)
        dist = one;
    *(volatile float *)&up[0] = zero;
    *(volatile float *)&up[1] = one;
    *(volatile float *)&up[2] = zero;
    float pan = func_800C5EA0(pos, up);
    func_800C5A54(VOICES + W(e) * 0x98, one, dist, zero, pan);
    int v2 = (int)W(e + 4);
    if (v2 >= 0)
        func_800C5A54(VOICES + v2 * 0x98, one, dist, zero, pan);
}
