// PSR scene mesh passes. 0x800AEA60 culls every mesh of every model in the scene (model table +8, 0x9C each; header
// +0x20 meshes of 0x18 bytes, +0x24 count) with the indexed (data type byte 1: 0x800AE7A8) or direct (0x800AE944)
// cull and reports how many vertices went (OSReport, format 0x800F7918). 0x800AEB34 poses an animated object's
// skinned mesh (+0x134) from its animation state (+0xC4: frame pair, blend, clip +0x20, bone count +0x22, optional
// root bone +0x24) and records the posed mesh (+0x138 = mesh + 0x3C).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))

extern "C" {
int func_800AE7A8(uint8_t *scene, uint8_t *mesh);
int func_800AE944(uint8_t *scene, uint8_t *mesh);
void func_8008A9B4(const char *fmt, ...);                       // OSReport
void func_800B0914(void *out, uint8_t *mesh, int clip, void *params);
void func_800B08EC(uint8_t *posed, uint8_t *mesh, void *pose, int bones);
void func_800B0A28(uint8_t *posed, uint8_t *mesh, int root);
}

extern "C" void func_800AEA60(uint8_t *scene) {
    int total = 0;
    for (uint32_t i = 0; i < W(scene); i++) {
        uint32_t model = W(W(scene + 8) + i * 0x9C);
        for (uint32_t j = 0; j < W(model + 0x24); j++) {
            uint8_t *mesh = (uint8_t *)(W(model + 0x20) + j * 0x18);
            int n;
            if (B(W(W((uint32_t)mesh) + 8)) == 1)
                n = func_800AE7A8(scene, mesh);
            else
                n = func_800AE944(scene, mesh);
            total += n;
        }
    }
    if (total > 0)
        func_8008A9B4((const char *)0x800F7918u, total);
}

extern "C" void func_800AEB34(uint8_t *obj) {
    uint8_t pose[0x2C];
    struct {
        float time;
        uint16_t a, b;
        float blend;
    } params;
    uint8_t *anim = obj + 0xC4;
    uint8_t *mesh = (uint8_t *)W(obj + 0x134);
    params.time = F(0x800F7954u);
    params.a = H(anim + 0x1C);
    params.b = H(anim + 0x1E);
    params.blend = F(anim + 0x18);
    func_800B0914(pose, mesh, H(anim + 0x20), &params);
    func_800B08EC(mesh + 0x3C, mesh, pose, H(anim + 0x22));
    if (B(anim + 0x24) != 0xFF)
        func_800B0A28(mesh + 0x3C, mesh, B(anim + 0x24));
    W(obj + 0x138) = (uint32_t)(mesh + 0x3C);
}
