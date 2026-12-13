// PSR set view matrix (0x800B8950). Copies the 4x4 camera matrix to 0x801F7B0C, flips its Z column into the
// right-handed view (0x801F7A8C, copied from the flipped matrix), builds the inverse view (0x800B75B4 into
// 0x801F7ACC), lets the camera (if any) refresh its frustum from the matrix and the current projection (0x800B7058
// with 0x800B8518), updates dependent state (0x800B8AEC) and, when enabled (0x801887F8), the shadow setup
// (0x800BC3F4).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define CAMERA_MTX 0x801F7B0Cu
#define VIEW_MTX 0x801F7A8Cu
#define INV_VIEW_MTX 0x801F7ACCu

extern "C" {
void func_800B75B4(uint32_t out, uint32_t in);
uint32_t func_800B8518(void);
void func_800B7058(void *cam, float *mtx, uint32_t proj);
void func_800B8AEC(void);
void func_800BC3F4(void);
}

extern "C" void func_800B8950(float *mtx, void *cam) {
    for (int k = 0; k < 0x40; k += 4)
        W(CAMERA_MTX + k) = *(volatile uint32_t *)((uint8_t *)mtx + k);
    float a = F(CAMERA_MTX + 8), b = F(CAMERA_MTX + 0x18), c = F(CAMERA_MTX + 0x28), d = F(CAMERA_MTX + 0x38);
    F(CAMERA_MTX + 8) = -a;
    F(CAMERA_MTX + 0x18) = -b;
    F(CAMERA_MTX + 0x28) = -c;
    F(CAMERA_MTX + 0x38) = -d;
    for (int k = 0; k < 0x40; k += 4)
        W(VIEW_MTX + k) = W(CAMERA_MTX + k);
    func_800B75B4(INV_VIEW_MTX, VIEW_MTX);
    if (cam != 0)
        func_800B7058(cam, mtx, func_800B8518());
    func_800B8AEC();
    if (W(0x801887F8u) != 0)
        func_800BC3F4();
}
