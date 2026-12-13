// Game boot (0x8000CDF4, called once from main): OS / DVD / reset callbacks, the four required DVD files (halt on a
// missing one), audio heap sizes, GX / video setup, the centred 640x480 render window, the manager allocation
// (0x801A5B44), its message handlers (event ids 5 / 1 / 5 / 3), fonts, the default light setup copied from
// 0x800F0E74, the startup sound bank, pad-reader reset, the loading screen, and finally the frame-time scale
// constants 0x801A5C20 / 0x801A5C24 derived from the frame rate at 0x800FC960.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define D(a) (*(volatile double *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_8000CDA4(void);
void func_8000CDCC(void);
void func_800C70D0(void);
void func_800C7280(void (*cb)(void));
void func_800C728C(void (*cb)(void));
void func_8000F418(void);
void func_800C71D8(int a);
int func_800C71DC(uint32_t path, int a, int b);
void func_8008272C(int a);
void func_800B9E74(uint32_t cb);
void func_800B9E50(int id, uint32_t size);
void func_800B7F78(int a);
void func_800B6568(uint32_t size);
void func_800B3F34(int a);
void func_800B3F1C(float f);
void func_800B65F8(int a, int b, int c, int d);
void func_800B6DC8(int a);
void func_800B4B5C(int a);
void func_8000C6A4(int a);
void func_80004D18(uint32_t cb);
void func_800C71E4(void);
uint32_t func_800B6A90(void);
uint32_t func_800B6A98(void);
void func_800C71E8(uint32_t x, uint32_t y, int a, int b);
void func_800B6D84(void);
void func_800C6F38(uint32_t size);
uint32_t func_800292E8(void);
void func_80006650(uint32_t pads, int on);
void func_8000F508(void);
void func_80003508(uint32_t q);
void func_8000358C(uint32_t q, int ev, uint32_t handler);
uint32_t func_8000FC34(void);
void func_8000C14C(uint32_t obj, uint32_t a);
void func_8000A85C(uint32_t fonts);
void func_80008AEC(uint32_t obj);
void func_800B88DC(uint32_t *light, uint32_t dst, int a);
void func_800B8B14(void);
void func_800B9D1C(void);
void func_8000F15C(void);
void func_8007A9B0(void);
void func_800AEE8C(void);
void func_800BA52C(int a, int b);
void func_80004980(uint32_t id);
void func_800C71F0(int a);
void func_800B6AA0(int a);
void func_8000F3DC(void);
void func_8000C440(uint32_t obj, uint32_t name);
void func_8000AB50(uint32_t fonts);
int func_8000F518(void);
void func_8000F520(void);
void func_8005F3A0(uint32_t obj);
void func_8002E490(void);

void func_8000CDF4(void) {
    func_800C70D0();
    func_800C7280(func_8000CDA4);
    func_800C728C(func_8000CDCC);
    func_8000F418();
    func_800C71D8(0);
    if (func_800C71DC(0x800F0DC0u, 0, 0) < 0)
        func_8008272C(0);
    if (func_800C71DC(0x800F0DF0u, 0, 0) < 0)
        func_8008272C(0);
    if (func_800C71DC(0x800F0E1Cu, 0, 0) < 0)
        func_8008272C(0);
    if (func_800C71DC(0x800F0E48u, 0, 0) < 0)
        func_8008272C(0);
    func_800B9E74(0x8000F31Cu);
    func_800B9E50(0x14, 0x100);
    func_800B9E50(0xA, 0x640);
    func_800B9E50(0xB, 0x190);
    func_800B9E50(9, 0x64);
    func_800B9E50(0x11, 0x4B000);
    func_800B7F78(0);
    func_800B6568(0x80000);
    func_800B3F34(1);
    func_800B3F1C(F(0x800F0EA4u));
    func_800B65F8(4, 0, 0, 0);
    func_800B6DC8(1);
    func_800B4B5C(1);
    func_8000C6A4(0);
    func_80004D18(0x8000F3B8u);
    func_800C71E4();
    uint32_t x = (((0x1000 - func_800B6A90()) >> 1) + 0x10) << 4;
    uint32_t y = (((0x1000 - func_800B6A98()) >> 1) + 0x10) << 4;
    func_800C71E8(x, y, 0x4B, 8);
    func_800B6D84();
    func_800C6F38(0x2D8F0);
    uint32_t m = func_800292E8();
    MGR = m;
    func_80006650(W(m + 0x4FC), 1);
    func_8000F508();
    func_80003508(W(MGR + 0x2D884));
    func_8000358C(W(MGR + 0x2D884), 5, 0x8000C6FCu);
    func_8000358C(W(MGR + 0x2D884), 1, 0x8003FBB4u);
    func_8000358C(W(MGR + 0x2D884), 5, 0x8005F00Cu);
    func_8000358C(W(MGR + 0x2D884), 3, 0x8002F4ECu);
    uint32_t obj = MGR + 0x60;
    func_8000C14C(obj, func_8000FC34());
    func_8000A85C(W(MGR + 0x514));
    func_80008AEC(W(0x800FC1F0u));
    uint32_t light[7];
    for (int i = 0; i < 7; i++)
        light[i] = W(0x800F0E74u + 4 * i);
    func_800B88DC(light, W(MGR + 0x2D878) + 0x2AC, 0);
    func_800B8B14();
    func_800B9D1C();
    func_8000F15C();
    func_8007A9B0();
    func_800AEE8C();
    func_800BA52C(0x34, 0x64);
    func_80004980(0x13B43);
    func_800C71F0(0);
    func_800B6AA0(0x80);
    B(0x80194BBCu) = 1;
    B(0x80194BB8u) = 0;
    B(0x80194BBAu) = 0;
    B(0x80194BB9u) = 0;
    func_8000F3DC();
    func_8000C440(MGR + 0x90, 0x800F0E90u);
    func_8000AB50(W(MGR + 0x514));
    if (func_8000F518() != 0)
        func_8000F520();
    func_80006650(W(MGR + 0x4FC), 0);
    func_8005F3A0(W(MGR + 0x2D88C));
    union {
        uint64_t u;
        double d;
    } fps;
    fps.u = 0x4330000000000000ull | W(0x800FC960u);
    float rate = (float)(fps.d - D(0x800F0EA8u));
    float s = F(0x800F0EB0u) / rate;
    F(0x801A5C24u) = s * F(0x800F0EB8u);
    F(0x801A5C20u) = s * F(0x800F0EB4u);
    func_8002E490();
}
}
