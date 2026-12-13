// Compiler-generated (weak) front-end screen destructors with member arrays (0x800E3A0C, 0x800E40B4, 0x800E4274,
// 0x800E44FC, 0x800E4648): single members are destroyed directly with flag 2; each array [begin, end) is destroyed
// back to front through the element's virtual destructor (vtable pointer at element +0x70, this-adjust halfword at
// vtable +8, destructor at vtable +0xC, flag 0), as CodeWarrior's inline __destroy_arr does. All end with the FE
// screen base destructor 0x80013FC4(self, flags). 0x800E4274 is the same code as 0x800E40B4 (the second of the
// two panel screens built by 0x800E3200 / 0x800E3370).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))

extern "C" {
void func_8001080C(uint32_t obj, int flags);   // FE_CLabel::~FE_CLabel
void func_80010620(uint32_t obj, int flags);   // FE widget / bitmap destructor
void func_800106D0(uint32_t obj, int flags);   // FE button destructor
void func_80013FC4(uint32_t obj, int flags);   // FE screen base destructor

static inline void destroy_array(uint32_t begin, uint32_t end, uint32_t size) {
    if (begin == 0 || begin == end)
        return;
    uint32_t p = end;
    do {
        p -= size;
        uint32_t vt = W(p + 0x70);
        ((void (*)(uint32_t, int))W(vt + 0xC))(p + (int16_t)H(vt + 8), 0);
    } while (begin != p);
}

void func_800E3A0C(uint32_t self, int flags) {
    destroy_array(self + 0x619C, self + 0x641C, 0xA0);
    func_8001080C(self + 0x6110, 2);
    func_8001080C(self + 0x6084, 2);
    func_8001080C(self + 0x5FF8, 2);
    func_8001080C(self + 0x5F6C, 2);
    destroy_array(self + 0x426C, self + 0x5F6C, 0x740);
    destroy_array(self + 0x377C, self + 0x426C, 0x2BC);
    destroy_array(self + 0x354C, self + 0x377C, 0x8C);
    destroy_array(self + 0x330C, self + 0x354C, 0x90);
    destroy_array(self + 0x30DC, self + 0x330C, 0x8C);
    destroy_array(self + 0x2E9C, self + 0x30DC, 0x90);
    destroy_array(self + 0x2C6C, self + 0x2E9C, 0x8C);
    destroy_array(self + 0x8AC, self + 0x2C6C, 0x8F0);
    destroy_array(self + 0x67C, self + 0x8AC, 0x8C);
    destroy_array(self + 0x44C, self + 0x67C, 0x8C);
    destroy_array(self + 0x1CC, self + 0x44C, 0xA0);
    func_8001080C(self + 0x13C, 2);
    func_8001080C(self + 0xB0, 2);
    func_8001080C(self + 0x20, 2);
    func_80013FC4(self, flags);
}

static void panel_screen_dtor(uint32_t self, int flags) {
    func_8001080C(self + 0x463C, 2);
    destroy_array(self + 0x4524, self + 0x463C, 0x8C);
    func_8001080C(self + 0x4498, 2);
    func_8001080C(self + 0x440C, 2);
    func_80010620(self + 0x4398, 2);
    func_800106D0(self + 0x42F8, 2);
    destroy_array(self + 0x4078, self + 0x42F8, 0xA0);
    destroy_array(self + 0x2968, self + 0x4078, 0x5C4);
    destroy_array(self + 0x23F0, self + 0x2968, 0x2BC);
    destroy_array(self + 0x20, self + 0x23E0, 0x8F0);
    func_80013FC4(self, flags);
}

void func_800E40B4(uint32_t self, int flags) { panel_screen_dtor(self, flags); }
void func_800E4274(uint32_t self, int flags) { panel_screen_dtor(self, flags); }

void func_800E44FC(uint32_t self, int flags) {
    func_8001080C(self + 0x9AC, 2);
    func_8001080C(self + 0x920, 2);
    func_80010620(self + 0x8AC, 2);
    destroy_array(self + 0x62C, self + 0x8AC, 0xA0);
    destroy_array(self + 0x3FC, self + 0x62C, 0x8C);
    destroy_array(self + 0x1CC, self + 0x3FC, 0x8C);
    func_8001080C(self + 0x140, 2);
    func_8001080C(self + 0xB4, 2);
    func_8001080C(self + 0x28, 2);
    func_80013FC4(self, flags);
}

void func_800E4648(uint32_t self, int flags) {
    func_800106D0(self + 0x3608, 2);
    func_8001080C(self + 0x356C, 2);
    func_8001080C(self + 0x34E0, 2);
    func_80010620(self + 0x346C, 2);
    func_8001080C(self + 0x33E0, 2);
    func_8001080C(self + 0x3354, 2);
    func_8001080C(self + 0x32C8, 2);
    destroy_array(self + 0x2740, self + 0x32C8, 0x5C4);
    destroy_array(self + 0x2600, self + 0x2740, 0xA0);
    destroy_array(self + 0x2088, self + 0x2600, 0x2BC);
    destroy_array(self + 0x1200, self + 0x2080, 0x740);
    destroy_array(self + 0x20, self + 0x1200, 0x8F0);
    func_80013FC4(self, flags);
}
}
