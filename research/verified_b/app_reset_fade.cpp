// Reset / power-off fade (0x80008C34, func_80008C34). Runs once (guard 0x800FC1F8) when the reset path is allowed
// (func_80008AB8): stops the game systems, sets up an orthographic GX pass and for 60 frames draws a full-screen
// quad whose alpha rises by 4 a frame while the music volume (two floats behind the sound bank, MGR+0x2D894) ramps to
// zero, then blanks the video and resets: to the IPL menu when a power-off was requested, otherwise a hot reset (or a
// restart through func_8009D2A0 when func_80095914 reports a disc problem).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FIFO_F (*(volatile float *)0xCC008000u)
#define FIFO_B (*(volatile uint8_t *)0xCC008000u)

extern "C" {
int func_80008AB8(void);
void func_8008A9B4(const char *fmt, ...);                 // OSReport
int func_80095914(void);
void func_8008D80C(void *p);
void func_800A4164(void);
void func_80097A98(void);                                 // VIWaitForRetrace
void func_80007794(uint32_t p);
void func_800074A8(void);
void func_800A4A78(int fmt, int attr, int cnt, int type, int frac);   // GXSetVtxAttrFmt
void func_800A88AC(int a, int b, int c, int d);
void func_800A6FD4(int a);
void func_800A558C(int a);
void func_800A8388(int a, int b);
void func_800A7010(int a, int b, int c, int d, int e, int f, int g);
void func_800A4A40(void);
void func_800A4424(void *color);
void func_800B654C(uint32_t *a, uint32_t *xfb);
void func_800A8A70(float *mtx, int type);                 // GXSetProjection
void func_800928FC(float *mtx);                           // PSMTXIdentity
void func_800A8BA0(float *mtx, int id);                   // GXLoadPosMtxImm
void func_800A8C40(int id);                               // GXSetCurrentMtx
void func_8007AD0C(uint32_t bank, float a, float b);
void func_800A58E4(void);
void func_800A5D74(int prim, int fmt, int n);             // GXBegin
void func_800A68A0(uint32_t xfb, int clear);              // GXCopyDisp
void func_800988B8(uint32_t xfb);                         // VISetNextFrameBuffer
void func_80098788(void);                                 // VIFlush
void func_80098924(int black);                            // VISetBlack
void func_8009D2A0(int a);
void func_8008BCF8(int reset, int code, int force_menu);  // OSResetSystem
}

struct Vtx { float x, y, z; };

static inline void send(const Vtx &v, uint8_t r, uint8_t g, uint8_t b, uint8_t a) {
    FIFO_F = v.x;
    FIFO_F = v.y;
    FIFO_F = v.z;
    FIFO_B = r;
    FIFO_B = g;
    FIFO_B = b;
    FIFO_B = a;
}

extern "C" void func_80008C34(uint8_t *app, int power_off) {
    if (func_80008AB8() == 0) {
        func_8008A9B4((const char *)0x800EEDACu);
        return;
    }
    int guard = W(0x800FC1F8u);
    if (guard != 0)
        return;
    W(0x800FC1F8u) = 1;
    int disc_ok = func_80095914() == 0;
    func_8008D80C(app + 0x1008);
    func_800A4164();
    func_80097A98();
    if (MGR != 0)
        func_80007794(W(MGR + 0x510));
    func_800074A8();
    func_800A4A78(6, 9, 1, 4, 0);
    func_800A4A78(6, 0xB, 1, 5, 0);
    func_800A88AC(0, 0xFF, 0xFF, 4);
    func_800A6FD4(1);
    func_800A558C(0);
    func_800A8388(0, 4);
    func_800A7010(4, 0, 1, 1, 0, 0, 2);
    func_800A4A40();
    func_800A4424((void *)0x800FC1FCu);

    float right = F(0x800EEDDCu), zero = F(0x800EEDE0u), bottom = F(0x800EEDD8u);
    uint32_t unused, xfb;
    func_800B654C(&unused, &xfb);
    float one = F(0x800EEDE4u), two = F(0x800EEDE8u), neg = F(0x800EEDECu);
    float proj[16];
    proj[1] = zero; proj[2] = zero; proj[3] = neg;
    proj[4] = zero; proj[5] = two / (one - (right - one)); proj[6] = zero; proj[7] = one;
    proj[8] = zero; proj[9] = zero; proj[10] = neg; proj[11] = neg;
    proj[12] = zero; proj[13] = zero; proj[14] = zero; proj[15] = one;
    proj[0] = two / (bottom - one);
    func_800A8A70(proj, 1);
    float vol_l = zero, vol_r = zero, step_l = zero, step_r = zero;
    float mtx[12];
    func_800928FC(mtx);
    func_800A8BA0(mtx, 3);
    func_800A8C40(3);

    struct {
        Vtx v0, v3, v2, v1;
        uint32_t r, g, b, a;
    } q;
    q.v0.x = 0.0f; q.v0.y = zero; q.v0.z = zero;
    q.v3.x = 0.0f; q.v3.y = right; q.v3.z = zero;
    q.v2.x = bottom; q.v2.y = right; q.v2.z = zero;
    q.v1.x = bottom; q.v1.y = zero; q.v1.z = zero;
    q.r = guard; q.g = guard; q.b = guard; q.a = guard;
    func_80097A98();
    if (MGR != 0) {
        uint32_t vol = W(MGR + 0x2D894);
        float frames = F(0x800EEDF0u);
        vol_r = F(vol + 4);
        vol_l = F(vol + 0);
        step_r = vol_r / frames;
        step_l = vol_l / frames;
    }
    for (int n = 60; n != 0; n--) {
        vol_l -= step_l;
        vol_r -= step_r;
        if (MGR != 0)
            func_8007AD0C(W(MGR + 0x2D894), vol_r, vol_l);
        func_800A58E4();
        func_800A5D74(0x80, 6, 4);
        uint8_t r = (uint8_t)q.r, g = (uint8_t)q.g, b = (uint8_t)q.b, a = (uint8_t)q.a;
        send(q.v0, r, g, b, a);
        send(q.v1, r, g, b, a);
        send(q.v2, r, g, b, a);
        send(q.v3, r, g, b, a);
        q.a += 4;
        func_800A68A0(xfb, 0);
        func_800A58E4();
        func_800988B8(xfb);
        func_80098788();
        func_80097A98();
    }
    func_80097A98();
    int mode = 3;
    func_80098924(1);
    func_80098788();
    func_80097A98();
    if (power_off != 0)
        mode = 1;
    if (mode == 3) {
        if (disc_ok)
            mode = 2;
        else
            func_8009D2A0(0);
    }
    switch (mode) {
    case 1: func_8008BCF8(1, 0, 1); break;
    case 2: func_8008BCF8(1, 0, 0); break;
    case 3: func_8008BCF8(0, 0, 0); break;
    default: func_8008BCF8(1, 0, 0); break;
    }
}
