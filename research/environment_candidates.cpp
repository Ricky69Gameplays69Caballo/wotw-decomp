#include "types.h"

extern "C" {

// External functions called by environment / collision routines
void func_8009b524();
void func_800c6fc8(void *ptr);
void *OSGetCurrentThread();
void func_800087c8(void *ptr);
void func_8007b9f8(void *audio, void *handle);
void func_8002bf24(void *cam);
void func_8002b768(void *cam);
void func_80007634(void *iter);
u32 func_8008c36c();

// 1. 0x80008428 (44 bytes) - Checksum accumulation helper
u32 func_80008428(void *unused, const u8 *data, s32 len) {
    (void)unused;
    u16 sum = 0;
    if (len <= 0) {
        return 0;
    }
    for (s32 i = 0; i < len; i++) {
        sum = (u16)(sum + data[i]);
    }
    return sum;
}

// 2. 0x80008808 (44 bytes) - Collision init flag
void func_80008808() {
    func_8009b524();
    *(u32 *)0x800FC1E8 = 0x01000000;
}

// 3. 0x800089F4 (44 bytes) - Collision manager enable helper
void func_800089A0(s32 enable, u32 mask);
void func_800089F4() {
    func_800089A0(1, 0xFFFF);
}

// 4. 0x80008A20 (44 bytes) - Collision manager disable helper
void func_80008A20() {
    func_800089A0(0, 0xFFFF);
}

// 5. 0x800087D4 (52 bytes) - Collision manager destructor
void func_800087D4(void *obj, u32 flags) {
    *(u32 *)0x800FC1E0 = 0;
    if (flags & 1) {
        func_800c6fc8(obj);
    }
}

// 6. 0x80008AB8 (52 bytes) - Collision thread verification
u32 func_80008AB8() {
    return (u32)(OSGetCurrentThread() == *(void **)0x800FC1F4);
}

// 7. 0x8006E61C (52 bytes) - CKitchenSE audio event cleanup
void lbl_8006E61C(void *kitchen) {
    u8 *glob = *(u8 **)0x801A5B44;
    void *audio = *(void **)(glob + 0x2D894);
    func_8007b9f8(audio, (u8 *)kitchen + 0xC0);
}

// 8. 0x8002B37C (64 bytes) - Camera control point removal
void RemoveControlPoint__7CCameraUc(void *cam, u8 index) {
    if (index == 0xC7) {
        return;
    }
    u8 *cp = (u8 *)cam + ((u32)index * 0x28);
    if (cp[0x25] & 2) {
        ((u8 *)cam)[0x245]--;
    }
    ((u8 *)cam)[0x244]--;
    cp[0x25] = 0;
}

// 9. 0x8002BFE8 (64 bytes) - Camera local control check
void func_8002BFE8(void *cam) {
    func_8002bf24(cam);
    if (((u8 *)cam)[0x314] == 1) {
        func_8002b768(cam);
    }
}

// 10. 0x80007500 (64 bytes) - Grid cell dtor / cleanup
void func_80007500(void *obj, u32 flags) {
    *(u32 *)((u8 *)obj + 0xE4) = 0x801906D0;
    if (flags & 1) {
        func_800c6fc8(obj);
    }
}

// 11. 0x80007794 (64 bytes) - Grid cell list walk
void func_80007794(void *iter) {
    while (*(u32 *)iter != 0xFF) {
        func_80007634(iter);
    }
}

// 12. 0x80008A78 (64 bytes) - Collision object destructor
void func_80008A78(void *obj, u32 flags) {
    *(u32 *)((u8 *)obj + 0x1324) = 0x80190830;
    *(u32 *)0x800FC1F0 = 0;
    if (flags & 1) {
        func_800c6fc8(obj);
    }
}

// 13. 0x80008B58 (72 bytes) - Thread active check
void func_80008B58(void *arg) {
    u32 *p = (u32 *)arg;
    if (p[1] == 0) {
        if (func_8008c36c() != 0) {
            p[1] = 1;
        }
    }
}

// 14. 0x800089A0 (84 bytes) - Collision enable/disable router
void func_800089A0(s32 enable, u32 mask) {
    if (mask == 0xFFFF) {
        if (enable != 0) {
            func_800087c8((void *)0x801934F8);
        } else {
            func_800087D4((void *)0x801934F8, 2);
        }
    }
}

// 15. 0x800083D0 (88 bytes) - Collision status router
void func_800083D0(void *obj, s32 status, u32 flag = 0) {
    (void)obj;
    (void)status;
    (void)flag;
}

// 16. 0x8002C118 (92 bytes) - Arena boxing ring camera reset
void RemoveBoxingRingExtraControls__7CCamera(void *cam) {
    u8 *p = (u8 *)cam;
    if (p[0x330] != 0xC7) {
        RemoveControlPoint__7CCameraUc(cam, p[0x330]);
        p[0x330] = 0xC7;
    }
    if (p[0x331] != 0xC7) {
        RemoveControlPoint__7CCameraUc(cam, p[0x331]);
        p[0x331] = 0xC7;
    }
}

// ============================================================================
// ENVIRONMENT BATCH 2 (BATCH 34)
// ============================================================================

// Batch 2 external prototypes
s32 DUN_RandomNumber(s32 min, s32 max);
void ResetTextures__10CKitchenSEb(void *this_kitchen, u8 flag);
void *StartLevelSound__6CAudioi(void *handle, ...);
void func_8007c274(void *handle, void *out);
void func_8007c2f0(void *out);
void DCFlushRange(void *buf, u32 len);
void DCInvalidateRange(void *buf, u32 len);
void func_8009b594(void *p1, u32 p2, u32 p3, u32 p4, void *p5, void *p6, void *p7, void *p8);
s32 func_80009234(void *p);
void func_80007978(void *arg);
void func_8002aebc(void *cam);
f32 func_80004404(Vec3F *v1, Vec3F *v2);
u32 func_800087b0();
u32 func_80008454(void *arg, void *buf);
s32 func_80007abc(void *ctx, u32 flag);
s32 func_800a2008(u32 idx, void *ptr, u32 flag);
s32 func_8009e4c8();
void func_800a068c(u32 idx);
s32 func_800a0ed4(u32 idx, u32 flag);
void func_8009e2c0();
void func_80008c34(void *arg, u32 flag);
u32 OSCreateThread(void *thread, void *func, void *param, void *stack, u32 stack_size, u32 priority, u16 attr);
void OSResumeThread(void *thread);

// 1. 0x80008AEC (108 bytes) - Thread create
u32 func_80008AEC(void *arg) {
    void *thread = (u8 *)arg + 0x1008;
    if (OSCreateThread(thread, (void *)0x80008C10, 0, thread, 0x1000, 15, 1) != 0) {
        OSResumeThread(thread);
    }
    *(void **)0x800FC1F4 = OSGetCurrentThread();
    return 1;
}

// 2. 0x80008BA0 (148 bytes) - Thread monitor
void func_80008BA0(void *arg) {
    u32 *p = (u32 *)arg;
    if (p[0] == 0) {
        if (p[1] == 0) {
            if (func_8008c36c() != 0) {
                p[1] = 1;
            }
        } else {
            if (func_8008c36c() == 0) {
                func_80008c34(arg, 0);
            }
        }
    }
}

// 3. 0x8002B2E8 (148 bytes) - Camera control point add
u32 AddControlPoint__7CCameraP5Vec3FT1b(void *cam, void *pos1, void *pos2, bool b1, bool b2) {
    for (u32 i = 0; i < 12; i++) {
        u8 *cp = (u8 *)cam + (i * 0x28);
        if (!(cp[0x25] & 1)) {
            cp[0x25] |= 1;
            *(void **)cp = pos1;
            *(void **)(cp + 4) = pos2;
            cp[0x24] = 0;
            ((u8 *)cam)[0x244]++;
            if (b1) {
                cp[0x25] |= 2;
                ((u8 *)cam)[0x245]++;
            }
            if (b2) {
                cp[0x25] |= 4;
            }
            return i;
        }
    }
    return 0xC7;
}

// 4. 0x800078E0 (152 bytes) - Grid cell state transition
u32 func_800078E0(void *cell, u32 a1, u32 a2, u32 state) {
    (void)a1;
    (void)a2;
    switch (state) {
        case 0:
        case 1:
        case 5:
        case 6:
            *(u32 *)cell = state;
            return 1;
        case 3:
            func_80007978(cell);
            *(u32 *)cell = state;
            return 1;
        case 4:
            func_80007978(cell);
            *(u32 *)cell = 4;
            return 1;
        default:
            return 0;
    }
}

// 5. 0x8002BE8C (152 bytes) - Camera cut immediately
void UpdateLocalControls__7CCamera(void *cam);
void func_8002aebc(void *cam);
void CutImmediately__7CCameraf(void *cam, f32 angle) {
    u8 *p = (u8 *)cam;
    *(u32 *)(p + 0x24C) = 1;
    UpdateLocalControls__7CCamera(cam);
    for (int i = 0; i < 12; i++) {
        p[0x1DC - i * 0x28] = 0;
    }
    func_8002aebc(cam);
    Vec3F temp = {0.0f, 0.0f, 0.0f};
    f32 res = func_80004404((Vec3F *)(p + 0x21C), &temp);
    *(u32 *)(p + 0x24C) = 1;
    *(f32 *)(p + 0x1FC) = res + angle;
}

// 6. 0x80007A1C (160 bytes) - Grid cell data copy
void func_80007A1C() {
    u32 offset = func_800087b0();
    const u32 *src = (const u32 *)((const u8 *)0x80236740 + offset);
    u32 *dst = (u32 *)0x801A5B48;
    for (int i = 0; i < 52; i++) {
        dst[i] = src[i];
    }
}

// 7. 0x80007978 (164 bytes) - Grid cell buffer writeback
void func_80007978(void *arg) {
    u32 offset = func_80008454(arg, (void *)0x80236740);
    u32 *dst = (u32 *)((u8 *)0x80236740 + offset);
    const u32 *src = (const u32 *)0x801A5B48;
    for (int i = 0; i < 52; i++) {
        dst[i] = src[i];
    }
}

// 8. 0x80008834 (172 bytes) - Collision buffer flush and verify
u32 func_80008834(void *unused, u32 a1, void *buf, u32 len) {
    (void)unused;
    DCFlushRange(buf, len);
    *(u32 *)0x800FC1E4 = 1;
    func_8009b594((void *)0x801934FC, 0, 0, 1, buf, (void *)(u32)a1, (void *)len, (void *)0x800087B8);
    while (*(u32 *)0x800FC1E4 != 0) {
        func_80008BA0(*(void **)0x800FC1F0);
        func_80009234(*(void **)0x800FC218);
    }
    return 1;
}

// 9. 0x800088E0 (172 bytes) - Collision buffer invalidate and verify
u32 func_800088E0(void *unused, u32 a1, void *buf, u32 len) {
    (void)unused;
    DCInvalidateRange(buf, len);
    *(u32 *)0x800FC1E4 = 1;
    func_8009b594((void *)0x801934FC, 0, 1, 1, (void *)(u32)a1, buf, (void *)len, (void *)0x800087B8);
    while (*(u32 *)0x800FC1E4 != 0) {
        func_80008BA0(*(void **)0x800FC1F0);
        func_80009234(*(void **)0x800FC218);
    }
    return 1;
}

// 10. 0x8002BF24 (196 bytes) - Camera local controls update
void UpdateLocalControls__7CCamera(void *cam) {
    f32 f12 = *(f32 *)0x800F28C4;
    f32 f13_limit = *(f32 *)0x800F28C8;
    f32 thresh = *(f32 *)((u8 *)cam + 0x1F4);
    for (int i = 0; i < 12; i++) {
        u8 *cp = (u8 *)cam + (i * 0x28);
        if (cp[0x25] & 1) {
            Vec3F *v1 = *(Vec3F **)cp;
            Vec3F *v2 = *(Vec3F **)(cp + 4);
            *(Vec3F *)(cp + 8) = *v1;
            *(Vec3F *)(cp + 0x14) = *v2;
            f32 y1 = ((f32 *)(cp + 8))[1];
            if (y1 > thresh) {
                ((f32 *)(cp + 8))[1] = (y1 - thresh) * f12 + thresh;
            }
            f32 y2 = ((f32 *)(cp + 0x14))[1];
            if (y2 > thresh) {
                ((f32 *)(cp + 0x14))[1] = (y2 - thresh) * f12 + thresh;
            }
            if (((f32 *)(cp + 8))[1] < f13_limit) {
                ((f32 *)(cp + 8))[1] = f13_limit;
            }
            if (((f32 *)(cp + 0x14))[1] < f13_limit) {
                ((f32 *)(cp + 0x14))[1] = f13_limit;
            }
        }
    }
}

// 11. 0x8006E554 (200 bytes) - CKitchenSE match reset
void Reset__10CKitchenSE(void *this_kitchen) {
    u8 *k = (u8 *)this_kitchen;
    s32 factor = *(s32 *)0x800FC960;
    *(s32 *)(k + 4) = DUN_RandomNumber(factor * 20, factor * 30);
    *(u32 *)(k + 0xB8) = 1;
    *(u32 *)(k + 0xB4) = 1;
    k[8] = 0;
    k[0xDC] = 0xC7;
    ResetTextures__10CKitchenSEb(this_kitchen, 0);
    if (*(u32 *)(k + 0xBC) == 0) {
        u8 *glob = *(u8 **)0x801A5B44;
        void *audio = *(void **)(glob + 0x2D894);
        u32 temp[2];
        StartLevelSound__6CAudioi(temp, audio, 0);
        func_8007c274(k + 0xC0, temp);
        func_8007c2f0(temp);
        *(u32 *)(k + 0xBC) = 1;
    } else {
        lbl_8006E61C(this_kitchen);
    }
}

// 12. 0x800082F4 (220 bytes) - Collision subsystem query
s32 func_800082F4(void *ctx) {
    u8 *c = (u8 *)ctx;
    u32 idx = *(u32 *)(c + 4);
    u8 *entry = c + (idx * 0x18 + 0x48);
    s32 status = -0x102;
    u32 state = *(u32 *)0x800FC1D8;
    if (state == 0) {
        status = func_80007abc(ctx, 1);
        if (status == 0) {
            status = func_800a2008(*(u32 *)(c + 4), c + 8, 0);
            if (status == 0 || status == -4) {
                *(u32 *)0x800FC1D8 = 1;
                status = -1;
            }
        }
    } else if (state == 1) {
        status = func_8009e4c8();
    }
    if (status != -1) {
        if (status == -5) {
            entry[0xC] |= 0x80;
        }
        func_800a068c(*(u32 *)(c + 4));
        *(u32 *)0x800FC1D8 = 0;
    }
    return status;
}

// 13. 0x8002C030 (232 bytes) - Camera arena bounds setup
void func_8002C030(void *cam) {
    u8 *c = (u8 *)cam;
    u8 *glob = *(u8 **)0x801A5B44;
    Vec3F *arena_bounds = *(Vec3F **)(glob + 0x4F8);
    f32 f9 = *(f32 *)0x800F28CC;
    f32 f10 = *(f32 *)0x800F28D0;

    Vec3F *p1 = (Vec3F *)(c + 0x318);
    Vec3F *p2 = (Vec3F *)(c + 0x324);
    *p1 = arena_bounds[0];
    *p2 = arena_bounds[1];

    p1->y -= f9;
    p2->y -= f9;
    p1->z -= f10;
    p2->x -= f10;

    c[0x330] = (u8)AddControlPoint__7CCameraP5Vec3FT1b(cam, p1, p1, 0, 0);
    c[0x331] = (u8)AddControlPoint__7CCameraP5Vec3FT1b(cam, p2, p2, 0, 0);
}

// 14. 0x8002BDA0 (236 bytes) - Camera shake offset update
void func_8002BDA0(void *cam) {
    u8 *c = (u8 *)cam;
    s8 count = (s8)c[0x254];
    if (count > 0) {
        f32 f12 = *(f32 *)0x800F28A0;
        f32 f11 = *(f32 *)0x800F28A4;
        c[0x254] = (u8)(count - 1);
        *(f32 *)(c + 0x258) += f12;
        *(f32 *)(c + 0x264) += f11;
    } else {
        if (*(f32 *)(c + 0x258) > *(f32 *)0x800F28A8) {
            if (*(f32 *)(c + 0x264) > *(f32 *)0x800F28AC) {
                *(f32 *)(c + 0x264) -= *(f32 *)0x800F28B0;
            }
            *(f32 *)(c + 0x258) -= *(f32 *)0x800F28B0;
        }
    }

    f32 f13 = *(f32 *)(c + 0x264);
    if (f13 > *(f32 *)0x800F28B4) {
        *(f32 *)(c + 0x264) = f13 - *(f32 *)0x800F28B8;
    } else if (f13 < *(f32 *)0x800F28BC) {
        *(f32 *)(c + 0x264) = f13 + *(f32 *)0x800F28B8;
    } else {
        *(f32 *)(c + 0x264) = *(f32 *)0x800F28C0;
    }
}

// 15. 0x80007540 (244 bytes) - Spatial grid 2x2 cell initialize
void *func_80007540(void *grid) {
    u8 *g = (u8 *)grid;
    *(u32 *)(g + 0xA8) = 0;
    *(u32 *)(g + 0x34) = 0;
    *(u32 *)g = 0xFF;
    const u32 *init_data = (const u32 *)0x800EED50;
    for (int i = 0; i < 5; i++) {
        *(u32 *)(g + 8 + i * 4) = init_data[i];
    }
    *(u32 *)0x801934F0 = 0xD0;
    *(u32 *)0x801934F4 = 0x801A5B48;
    for (int row = 0; row < 2; row++) {
        for (int col = 0; col < 2; col++) {
            u8 *cell = g + 0x48 + row * 0x30 + col * 0x18;
            *(u32 *)cell = 0;
            *(u32 *)(cell + 4) = 0;
            cell[0xC] = 0;
            *(u32 *)(cell + 0x10) = 0;
            *(u32 *)(cell + 0x14) = 0;
        }
    }
    func_8009e2c0();
    return grid;
}

// 16. 0x80008200 (244 bytes) - Collision manager update
s32 func_80008200(void *ctx) {
    u8 *c = (u8 *)ctx;
    u32 idx = *(u32 *)(c + 4);
    u8 *entry = c + (idx * 0x18 + 0x48);
    s32 status = -0x102;
    u32 state = *(u32 *)0x800FC1D4;
    if (state == 0) {
        status = func_80007abc(ctx, 1);
        if (status == -1) {
            return status;
        }
        if (status == -0xD || status == -6) {
            status = func_800a0ed4(*(u32 *)(c + 4), 0);
            if (status >= 0) {
                *(u32 *)0x800FC1D4 = 1;
                status = -1;
            }
        }
    } else if (state == 1) {
        status = func_8009e4c8();
        if (status == 0) {
            entry[0xC] |= 2;
        }
    }
    if (status != -1) {
        if (status == -5) {
            entry[0xC] |= 0x80;
        }
        func_800a068c(*(u32 *)(c + 4));
        *(u32 *)0x800FC1D4 = 0;
    }
    return status;
}

// ============================================================================
// ENVIRONMENT BATCH 3 (BATCH 35)
// ============================================================================

// Batch 3 external prototypes
void func_800C7214(void *p, u32 count);
void func_80009f80(void *p);
void func_80008a4c(void *p);
void func_800091cc(void *p);

// Forward declarations
void func_800090C0(u32 a1, u32 a2);
void func_8000992C(u32 a1, u32 a2);
void func_80009D04(void *p);
void func_80009A38(void *p);
void func_80009BF0(void *p);

// 1. 0x80009114 (44 bytes) - Collision enable request
void func_80009114() {
    func_800090C0(1, 0xFFFF);
}

// 2. 0x80009140 (44 bytes) - Collision disable request
void func_80009140() {
    func_800090C0(0, 0xFFFF);
}

// 3. 0x80009980 (44 bytes) - Collision queue enable router
void func_80009980() {
    func_8000992C(1, 0xFFFF);
}

// 4. 0x800099AC (44 bytes) - Collision queue disable router
void func_800099AC() {
    func_8000992C(0, 0xFFFF);
}

// 5. 0x80009D04 (44 bytes) - Collision avoidance bounds reset
void func_80009D04(void *p) {
    u8 count = ((u8 *)p)[0x2D0];
    func_800C7214(p, (u32)count * 3);
}

// 6. 0x80009B40 (60 bytes) - Collision transform reset dual
void func_80009B40(void *p) {
    u8 *ptr = (u8 *)p;
    func_800C7214(ptr, 3);
    func_800C7214(ptr + 0xC, 3);
}

// 7. 0x80009F44 (60 bytes) - Collision list head init
void *func_80009F44(void *p) {
    u8 *ptr = (u8 *)p;
    *(u32 *)(ptr + 0x10) = 0x80190890;
    func_80009f80(p);
    return p;
}

// 8. 0x800091F0 (68 bytes) - Collision queue teardown
void func_800091F0(void *p, u32 flag) {
    u8 *ptr = (u8 *)p;
    *(u32 *)(ptr + 4) = 0x80190848;
    *(u32 *)0x800FC218 = 0;
    *(u32 *)ptr = 0;
    if (flag & 1) {
        func_800c6fc8(p);
    }
}

// 9. 0x80009A8C (80 bytes) - Collision transform reset triple
void func_80009A8C(void *p) {
    u8 *ptr = (u8 *)p;
    func_800C7214(ptr, 3);
    func_800C7214(ptr + 0xC, 3);
    u8 count = ptr[0x78];
    func_800C7214(ptr + 0x18, (u32)count * 3);
}

// 10. 0x800090C0 (84 bytes) - Collision manager dispatch router
void func_800090C0(u32 a1, u32 a2) {
    if (a2 == 0xFFFF) {
        if (a1 != 0) {
            func_80008a4c((void *)0x80193520);
        } else {
            func_80008A78((void *)0x80193520, 2);
        }
    }
}

// 11. 0x8000992C (84 bytes) - Collision queue router
void func_8000992C(u32 a1, u32 a2) {
    if (a2 == 0xFFFF) {
        if (a1 != 0) {
            func_800091cc((void *)0x801948B8);
        } else {
            func_800091F0((void *)0x801948B8, 2);
        }
    }
}

// 12. 0x80009A38 (84 bytes) - Collision transform reset 4-vector
void func_80009A38(void *p) {
    u8 *ptr = (u8 *)p;
    for (int i = 0; i < 4; i++) {
        func_800C7214(ptr + (i * 4), 1);
    }
}

// 13. 0x80009CAC (88 bytes) - Collision avoidance array walk
void func_80009CAC(void *p) {
    u8 *ptr = (u8 *)p;
    for (u32 i = 0; i < ptr[0x1C48]; i++) {
        func_80009D04(ptr + (i * 0x2D4));
    }
}

// 14. 0x80009C50 (92 bytes) - Collision avoidance elements walk
void func_80009C50(void *p) {
    u8 *ptr = (u8 *)p;
    for (u32 i = 0; i < ptr[0]; i++) {
        func_80009BF0(ptr + 4 + (i * 0x38));
    }
}

// 15. 0x800099D8 (96 bytes) - Collision bounds reset compound
void func_800099D8(void *p) {
    u8 *ptr = (u8 *)p;
    func_800C7214(ptr + 0x10, 3);
    func_800C7214(ptr + 0x1C, 3);
    func_800C7214(ptr + 0x28, 3);
    func_800C7214(ptr + 0x34, 3);
    func_80009A38(ptr);
}

// 16. 0x80009BF0 (96 bytes) - Collision avoidance node reset
void func_80009BF0(void *p) {
    u8 *ptr = (u8 *)p;
    func_800C7214(ptr, 3);
    func_800C7214(ptr + 0xC, 3);
    func_800C7214(ptr + 0x18, 3);
    func_800C7214(ptr + 0x24, 3);
    func_800C7214(ptr + 0x30, 1);
}

// ============================================================================
// ENVIRONMENT BATCH 4 (BATCH 36)
// ============================================================================

// Batch 4 external prototypes
void *memcpy(void *dst, const void *src, u32 n);
void *memset(void *dst, int val, u32 n);
void PSR_SetCurrentBackgroundTexture(u32 tex);
void Render__12CEnvironment(void *env);
u16 func_80009FA0();
u32 func_80009F98(void *p);
void func_800b88dc(void *p1, void *p2, u32 p3);
void func_800b8b14();
void func_800b9d1c();
void func_800b44ec(void *p1, u32 p2, u32 p3, f32 f1, f32 f2, f32 f3, f32 f4);
void *func_800b65ec();
void *func_80009664(void *p);
void func_800a7350(void *p1, void *p2, u16 p3, u16 p4, u32 p5, u32 p6, u32 p7, u32 p8);
void func_800a6684(u32 p1, void *p2, u32 p3, void *p4);
void func_800a60ac(u32 p1, u32 p2, u16 p3, u16 p4);
void func_800a615c(u16 p1, u16 p2, u32 p3, u32 p4);
void func_800a6a08(void *p1, u32 p2);
void func_800a5964();
void func_800a7b34();
f32 func_800037c0(Vec3F *v);
void func_8003bbe0(void *p);
void func_8007b7f4(void *out, s32 sound, u32 unk);
void MATHS_VectorTransform(Vec3F *out, void *mat, Vec3F *in);
void MATHS_VectorNormalise(Vec3F *v);
void MATHS_VectorCrossProduct(Vec3F *out, Vec3F *v1, Vec3F *v2);
s32 func_800a1390(u32 idx, void *p1, void *p2);
void func_800a1aec(void *p1, void *p2, u32 p3, u32 p4, u32 p5);
void func_800a2598(u32 idx, void *p);
u32 func_80031ecc(void *env, u32 unk);
s32 func_80004c18(s32 min, s32 max);
u32 func_8002d520(void *env, void *pos);
u8 func_80030768(void *env, u32 idx, u32 p3, void *p4, void *p5, u32 p6, u32 p7);

// Forward declarations
void func_80009800(void *p);
void CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21(void *out_mat, Vec3F *eye, Vec3F *target, Vec3F *up);

// 1. 0x8002AB4C (44 bytes) - Camera control state clear
void func_8002AB4C(void *cam) {
    u8 *c = (u8 *)cam;
    f32 zero = *(f32 *)0x800F2784;
    *(u16 *)(c + 0x234) = 0;
    *(f32 *)(c + 0x1F0) = zero;
    c[0x240] = 0;
    *(u16 *)(c + 0x236) = 0;
    *(f32 *)(c + 0x1E8) = zero;
    *(f32 *)(c + 0x1EC) = zero;
}

// 2. 0x8000D204 (56 bytes) - Environment render entry
void APP_RenderGameEnvironment__Fv() {
    PSR_SetCurrentBackgroundTexture(0);
    u8 *glob = *(u8 **)0x801A5B44;
    void *env = *(void **)(glob + 0x2D87C);
    Render__12CEnvironment(env);
}

// 3. 0x80009FAC (96 bytes) - Collision avoid entity unk
void func_80009FAC(void *p, void *dst) {
    u16 val = (u16)func_80009FA0();
    u32 sz = func_80009F98(p);
    u32 offset = *(u32 *)((u8 *)p + 8) - sz;
    memcpy((u8 *)dst + offset, &val, func_80009F98(p));
}

// 4. 0x80009ADC (100 bytes) - Collision transform reset vector
void func_80009ADC(void *p) {
    u8 *ptr = (u8 *)p;
    func_800C7214(ptr + 0x7C0, 3);
    for (u32 i = 0; i < ptr[0x7CC]; i++) {
        func_80009A8C(ptr + (i * 0x7C));
    }
}

// 5. 0x80009B7C (116 bytes) - Collision avoid bounds transform
void func_80009B7C(void *p) {
    u8 *ptr = (u8 *)p;
    u8 b0 = ptr[0];
    if (b0 != 0) {
        func_800C7214(ptr + 4, (u32)b0 * 3);
        func_800C7214(ptr + 0x7C, (u32)ptr[0] * 3);
    }
    u8 b1 = ptr[1];
    if (b1 != 0) {
        func_800C7214(ptr + 0xF4, (u32)b1 * 3);
    }
}

// 6. 0x8000974C (180 bytes) - Collision message send/dispatch
void func_8000974C(void *p) {
    u32 local_struct[7];
    const u32 *src = (const u32 *)0x800EEE10;
    for (int i = 0; i < 7; i++) {
        local_struct[i] = src[i];
    }
    for (u32 r31 = 1; r31 <= 4; r31++) {
        u8 *glob = *(u8 **)0x801A5B44;
        u8 *cam = *(u8 **)(glob + 0x2D878);
        func_800b88dc(local_struct, cam + 0x2AC, 0);
        func_800b8b14();
        PSR_SetCurrentBackgroundTexture(0);
        func_80009800(p);
        func_800b9d1c();
    }
}

// 7. 0x80009684 (200 bytes) - Collision thread step
void func_80009684(void *arg) {
    u8 *r30 = (u8 *)func_800b65ec();
    void *r29 = func_80009664(arg);
    u16 h4 = *(u16 *)(r30 + 4);
    u16 h6 = *(u16 *)(r30 + 6);
    func_800a7350((void *)0x801948C0, r29, h4, h6, 4, 0, 0, 0);
    func_800a6684(0, 0, 0, 0);
    func_800a60ac(0, 0, h4, h6);
    func_800a615c(h4, h6, 4, 0);
    func_800a6a08(r29, 0);
    func_800a5964();
    u8 b19 = r30[0x19];
    func_800a6684((u32)b19, r30 + 0x1A, 1, r30 + 0x32);
    func_800a7b34();
}

// 8. 0x8002B654 (276 bytes) - Camera target interpolation
void func_8002B654(void *cam) {
    u8 *c = (u8 *)cam;
    f32 f31 = *(f32 *)0x800F2834;
    Vec3F *cam_pos = (Vec3F *)(c + 0x2F8);
    for (int i = 0; i < 12; i++) {
        u8 *cp = c + (i * 0x28);
        if (cp[0x25] & 2) {
            Vec3F diff1;
            Vec3F *p1 = (Vec3F *)(cp + 8);
            diff1.x = cam_pos->x - p1->x;
            diff1.y = cam_pos->y - p1->y;
            diff1.z = cam_pos->z - p1->z;
            f32 dist = func_800037c0(&diff1);
            *(f32 *)(c + 0x20 + (i * 0x28)) = dist;
            if (dist > f31) {
                Vec3F diff2;
                Vec3F *p2 = (Vec3F *)(cp + 0x14);
                diff2.x = cam_pos->x - p2->x;
                diff2.y = cam_pos->y - p2->y;
                diff2.z = cam_pos->z - p2->z;
                dist = func_800037c0(&diff2);
                *(f32 *)(c + 0x20 + (i * 0x28)) = dist;
                cp[0x24] = 1;
            } else {
                cp[0x24] = 0;
            }
            *(f32 *)(c + 0x200) += *(f32 *)(c + 0x20 + (i * 0x28));
        }
    }
}

// 9. 0x8006E858 (276 bytes) - Kitchen SE audio/state shutdown
void SwitchOff__10CKitchenSE(void *this_kitchen) {
    u8 *k = (u8 *)this_kitchen;
    ResetTextures__10CKitchenSEb(this_kitchen, 1);
    *(u32 *)(k + 0xB8) = 0;
    *(u32 *)(k + 0xB4) = 0;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 num_players = *(u8 *)(glob + 0x2D874);
    for (u32 i = 0; i < num_players; i++) {
        u8 *player = glob + (i * 0x6E0);
        if (*(u32 *)(player + 0xB8A8) != 0) {
            func_8003bbe0(player + 0xE5C);
        }
    }
    if (k[0xDC] != 0xC7) {
        void *cam = *(void **)(glob + 0x2D878);
        RemoveControlPoint__7CCameraUc(cam, k[0xDC]);
    }
    if (*(u32 *)(k + 0xBC) == 0) {
        u32 temp[2];
        s32 sound_id = *(s32 *)(glob + 0x2D894);
        func_8007b7f4(temp, sound_id, 0);
        func_8007c274(k + 0xC0, temp);
        func_8007c2f0(temp);
        *(u32 *)(k + 0xBC) = 1;
    }
}

// 10. 0x8002A6A8 (288 bytes) - Camera viewport bounds check
u32 func_8002A6A8(void *cam) {
    u8 *c = (u8 *)cam;
    u8 *glob = *(u8 **)0x801A5B44;
    Vec3F out_v1;
    Vec3F out_v2;
    void *mat = glob + 0x270;
    MATHS_VectorTransform(&out_v1, mat, *(Vec3F **)(c + 0x1E0));
    MATHS_VectorTransform(&out_v2, mat, *(Vec3F **)(c + 0x1E4));

    s32 limit = 350;
    u8 *p518 = *(u8 **)(glob + 0x518);
    if (p518[0x5BD] == 4) {
        limit = 300;
    }
    f32 min_x = -(f32)limit;
    f32 max_x = (f32)limit;
    f32 min_y = *(f32 *)0x800F2740;
    f32 max_y = *(f32 *)0x800F2744;

    if (out_v1.x <= min_x || out_v1.x >= max_x) return 0;
    if (out_v1.y <= min_y || out_v1.y >= max_y) return 0;
    if (out_v2.x <= min_x || out_v2.x >= max_x) return 0;
    if (out_v2.y <= min_y || out_v2.y >= max_y) return 0;

    return 1;
}

// 11. 0x80009800 (300 bytes) - Collision avoidance resolution
void func_80009800(void *p) {
    u8 *r29 = (u8 *)0x80194848;
    *(u32 *)(r29 + 0x28) = 0;
    *(void **)0x80194848 = func_80009664(p);
    const u32 *src = (const u32 *)0x801948C0;
    u32 *dst = (u32 *)(r29 + 4);
    for (int i = 0; i < 7; i++) {
        dst[i] = src[i];
    }
    *(u32 *)(r29 + 0x24) = 0;
    *(u32 *)0x80194874 = 0x80194848;
    *(u32 *)0x80194878 = 0;
    *(s32 *)0x8019487C = -1;
    *(u32 *)0x801948B0 = 0;
    *(u32 *)0x801948B4 = 0;
    memset((void *)0x80194880, 0, 0x30);
    f32 f1 = *(f32 *)0x800EEE68;
    f32 f3 = *(f32 *)0x800EEE6C;
    *(u32 *)0x80194884 = 1;
    *(u32 *)0x801948A0 = 0x80194874;
    *(u32 *)0x80194890 = 0x801948B0;
    func_800b44ec((void *)0x80194880, 0, 0, f1, f1, f3, f3);
}

// 12. 0x80007D10 (356 bytes) - Grid cell neighbor walk
s32 func_80007D10(void *ctx, void *r4_buf, u32 len) {
    u8 *c = (u8 *)ctx;
    u32 idx = *(u32 *)(c + 4);
    u8 *entry = c + (idx * 0x18 + 0x48);
    s32 status = -0x102;
    u32 state = *(u32 *)0x800FC1CC;

    if (state == 0) {
        status = func_80007abc(ctx, 1);
        if (status == 0) {
            status = func_800a1390(idx, c + 8, (void *)0x80193454);
            if (status < 0) {
                entry[0xC] |= 4;
            } else {
                u32 r5 = (len + 0x1FF) & ~0x1FF;
                *(u32 *)0x80193468 = r5;
                func_800a1aec((void *)0x80193454, r4_buf, r5, 0, 0);
                status = -1;
                *(u32 *)0x800FC1CC = 3;
            }
        }
    } else if (state == 3) {
        status = func_8009e4c8();
        if (status == 0) {
            u32 sz = *(u32 *)0x80193468;
            u32 calc_sum = func_80008428(ctx, (const u8 *)r4_buf, sz - 2);
            u16 actual_sum = *(u16 *)((u8 *)r4_buf + sz - 2);
            if (actual_sum != calc_sum) {
                entry[0xC] |= 0x20;
                status = -0x100;
            } else {
                func_800a2598(idx, entry + 0x10);
            }
        }
    }

    if (status != -1) {
        if (status == -5) {
            entry[0xC] |= 0x80;
        }
        func_800a068c(idx);
        *(u32 *)0x800FC1CC = 0;
    }
    return status;
}

// 13. 0x8002A090 (392 bytes) - Camera view matrix
#pragma STDC FP_CONTRACT ON
void CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21(void *out_mat, Vec3F *eye, Vec3F *target, Vec3F *up) {
    f32 *m = (f32 *)out_mat;
    Vec3F fwd;
    fwd.x = target->x - eye->x;
    fwd.y = target->y - eye->y;
    fwd.z = target->z - eye->z;
    MATHS_VectorNormalise(&fwd);

    f32 dot = up->x * fwd.x + up->y * fwd.y + up->z * fwd.z;
    Vec3F up_ortho;
    up_ortho.x = up->x - dot * fwd.x;
    up_ortho.y = up->y - dot * fwd.y;
    up_ortho.z = up->z - dot * fwd.z;
    MATHS_VectorNormalise(&up_ortho);

    Vec3F right;
    MATHS_VectorCrossProduct(&right, &up_ortho, &fwd);

    f32 zero = *(f32 *)0x800F26F4;
    f32 one = *(f32 *)0x800F26F8;

    m[0] = right.x;
    m[1] = up_ortho.x;
    m[2] = fwd.x;
    m[3] = zero;

    m[4] = right.y;
    m[5] = up_ortho.y;
    m[6] = fwd.y;
    m[7] = zero;

    m[8] = right.z;
    m[9] = up_ortho.z;
    m[10] = fwd.z;
    m[11] = zero;

    m[12] = -(eye->x * right.x + eye->y * right.y + eye->z * right.z);
    m[13] = -(eye->x * up_ortho.x + eye->y * up_ortho.y + eye->z * up_ortho.z);
    m[14] = -(eye->x * fwd.x + eye->y * fwd.y + eye->z * fwd.z);
    m[15] = one;
}

// 14. 0x8002A218 (408 bytes) - Camera constructor / init
void Initialise__7CCamera(void *cam) {
    u8 *c = (u8 *)cam;
    c[0x314] = 1;
    c[0x238] = 0;
    c[0x240] = 0;
    *(s16 *)(c + 0x20C) = -1;
    *(f32 *)(c + 0x25C) = *(f32 *)0x800F26FC;
    *(f32 *)(c + 0x264) = *(f32 *)0x800F2700;
    *(f32 *)(c + 0x210) = *(f32 *)0x800F26FC;
    *(f32 *)(c + 0x214) = *(f32 *)0x800F26FC;
    *(u16 *)(c + 0x236) = 0;
    *(u16 *)(c + 0x234) = 0;

    u8 *glob = *(u8 **)0x801A5B44;
    u8 *p518 = *(u8 **)(glob + 0x518);
    u8 level_id = p518[0x5BD];
    if (level_id == 3) {
        c[0x2A8] = 1;
    } else {
        c[0x2A8] = 0;
    }

    *(f32 *)(c + 0x308) = *(f32 *)0x800F2700;
    *(f32 *)(c + 0x1FC) = *(f32 *)0x800F2704;
    *(f32 *)(c + 0x2F4) = *(f32 *)0x800F26FC;
    *(f32 *)(c + 0x2FC) = *(f32 *)0x800F270C;
    *(f32 *)(c + 0x300) = *(f32 *)0x800F2708;
    *(f32 *)(c + 0x304) = *(f32 *)0x800F26FC;
    *(f32 *)(c + 0x30C) = *(f32 *)0x800F26FC;
    *(f32 *)(c + 0x310) = *(f32 *)0x800F26FC;
    *(f32 *)(c + 0x1F8) = *(f32 *)0x800F26FC;
    *(f32 *)(c + 0x2EC) = *(f32 *)0x800F26FC;
    *(f32 *)(c + 0x2F0) = *(f32 *)0x800F26FC;
    *(f32 *)(c + 0x2F8) = *(f32 *)0x800F2708;

    CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21(c + 0x2AC, (Vec3F *)(c + 0x2F8), (Vec3F *)(c + 0x2EC), (Vec3F *)(c + 0x304));

    for (int i = 0; i < 12; i++) {
        c[i * 0x28 + 0x25] = 0;
    }

    c[0x245] = 0;
    c[0x244] = 0;
    *(u32 *)(c + 0x248) = 0;
    *(u32 *)(c + 0x24C) = 0;
    *(f32 *)(c + 0x204) = *(f32 *)0x800F26FC;
    *(void **)(c + 0x1E0) = *(void **)(glob + 0x4F8);
    c[0x254] = 0;
    *(void **)(c + 0x1E4) = (u8 *)*(void **)(glob + 0x4F8) + 0xC;
    *(u32 *)(c + 0x250) = 0;
    *(f32 *)(c + 0x258) = *(f32 *)0x800F26FC;

    f32 table_val = ((const f32 *)0x80174100)[level_id];
    *(f32 *)(c + 0x1F0) = *(f32 *)0x800F26FC;
    *(f32 *)(c + 0x1F4) = table_val;
    *(f32 *)(c + 0x1E8) = *(f32 *)0x800F26FC;
    *(f32 *)(c + 0x1EC) = *(f32 *)0x800F26FC;
}

// 15. 0x80031260 (432 bytes) - Object in range check
u8 ObjectInRange__12CEnvironmentP5Vec3Ff(void *env, Vec3F *pos, f32 range_val) {
    u8 *e = (u8 *)env;
    u8 best_idx = 0x63;
    f32 f27 = *(f32 *)0x800F3770;
    f32 f28 = *(f32 *)0x800F3774;

    for (u32 i = 0; i < 50; i++) {
        u8 *obj = e + 0x22AC + (i * 0x1BB0);
        u8 s = obj[0x1BA7];
        if (s == 2 || s == 3) continue;

        u8 type = obj[0x1BA4];
        if (type <= 1 || type == 4 || type == 7 || type == 8 || type == 10 || type == 11 || type == 13) {
            continue;
        }

        u8 *f1b94 = *(u8 **)(obj + 0x1B94);
        f32 field_7c = (f32)f1b94[0x7C];
        f32 thresh;
        if (type == 6) {
            thresh = (range_val + field_7c) * f27;
        } else {
            thresh = (range_val + field_7c) * f28;
        }

        if (type != 3 && type != 6) continue;

        Vec3F diff;
        Vec3F *obj_pos = (Vec3F *)(obj + 0x1B6C);
        diff.x = pos->x - obj_pos->x;
        diff.y = pos->y - obj_pos->y;
        diff.z = pos->z - obj_pos->z;
        f32 dist = func_800037c0(&diff);

        if (dist <= thresh) {
            if (best_idx == 0x63 || type == 6) {
                best_idx = (u8)i;
            }
        }
    }
    return best_idx;
}

// 16. 0x8002D6EC (560 bytes) - Prop generators update
void ProcessPropGenerators__12CEnvironment(void *env) {
    u8 *e = (u8 *)env;
    if (*(u32 *)(e + 0x1FF0) == 0 || e[0x2000] == 0) return;

    u32 r8 = (u32)func_80031ecc(env, 0);
    u32 active_gens = 0;
    for (u32 i = 0; i < e[0x2000]; i++) {
        u8 s = e[i * 0x1C + 0x1B56];
        if (s == 1 || s == 2) {
            active_gens++;
        }
    }
    u32 total_active = (u8)(r8 + active_gens);

    u8 *glob = *(u8 **)0x801A5B44;
    u8 *p518 = *(u8 **)(glob + 0x518);
    s32 fps = *(s32 *)0x800FC960;

    if (p518[0x5BD] == 8 && e[0x1B8E] == 0) {
        e[0x1B8E] = 1;
        *(s16 *)(e + 0x1B8C) = (s16)func_80004c18(fps * 5, fps * 10);
    }

    if (total_active <= 2) {
        u32 start = (u32)func_80004c18(0, (s32)e[0x2000] - 1);
        for (u32 i = 0; i < e[0x2000]; i++) {
            u32 slot = (u8)(start + i);
            if (slot >= e[0x2000]) {
                slot = (u8)(slot - e[0x2000]);
            }
            u8 *gen = e + (slot * 0x1C);
            if (gen[0x1B56] == 0) {
                gen[0x1B56] = 1;
                *(s16 *)(gen + 0x1B54) = (s16)func_80004c18(fps * 5, fps * 15);
                break;
            }
        }
    }

    for (u32 i = 0; i < e[0x2000]; i++) {
        u8 *gen = e + (i * 0x1C);
        u8 s = gen[0x1B56];
        if (s == 1) {
            s16 timer = *(s16 *)(gen + 0x1B54);
            if (timer == 0) {
                if (func_8002d520(env, gen + 0x1B3C) != 0) {
                    gen[0x1B56] = 2;
                }
            } else {
                *(s16 *)(gen + 0x1B54) = timer - 1;
            }
        } else if (s == 2) {
            u8 *p1b3c = gen + 0x1B3C;
            u8 ret = func_80030768(env, i, 0, p1b3c, p1b3c + 0xC, 0, 2);
            gen[0x1B57] = ret;
            gen[0x1B56] = 3;
        }
    }
}

// ============================================================================
// ENVIRONMENT BATCH 5 (BATCH 37)
// ============================================================================

// Batch 5 external prototypes
void func_80009d7c(void *p);
void func_800155bc(void *p);
u32 func_8000655c(void *p4fc, void *arg, u32 b384);
u32 func_8000650c(void *p4fc, u32 type, u32 b384);
void func_800036e8(void *mgr, u32 ev, u32 a, u32 b, u32 delay);
void StopEvent__6CAudioPv(void *audio, void *ev);
void func_8007b9f8(void *audio, void *ev);
u32 func_800b8b68(void *renderer, void *model);
u32 func_80007e74(void *f, void *buf, u32 size, u32 flag);
f32 MATHS_NormaliseVec__FP5Vec3F(Vec3F *v);
u32 func_800b1b00(void *model, void *buf, u32 a);
u32 func_800b1ec4(void *buf);
void func_8002d1f4(void *env);
void func_8002d2ac(void *env);
void *func_8000ffd4(u32 id);
void func_800b5598(u32 a);
void func_8000af9c(void *p, u32 a);
void func_8000afa4(void *p, f32 f);
void func_8000afac(void *p, void *buf);
void func_8000b91c(void *p, void *msg, f32 fx, f32 fy);
u8 func_800b6cc8(void *renderer, const char *name);
s32 func_800954b4();
void func_800bfc80();
void func_800bfcc8();
void func_8007cacc(u32 a);
void func_8007bce4(f32 f);
void func_80046b74();
void func_80046c2c();
void func_80006450(void *p);
void func_80082874(void *buf, u32 val, u32 size);
f32 sqrtf(f32);
f32 DUN_frand__Fv();
s32 DUN_RandomNumber__Fii(s32 a, s32 b);

// Forward declarations
void func_8007087C(void *this_ptr);
u8 func_80070A6C();
void func_800706C4(void *this_ptr, u32 flag);
Vec3F *CalcThrowVelocity__12CEnvironmentP5Vec3FUc(Vec3F *out, void *this_ptr, Vec3F *target_dir, u8 throw_type);

// 1. 0x8002AB00 (76 bytes) - Start camera shake
void StartShake__7CCamerafUsUc(void *this_ptr, f32 amount, u16 duration, u8 flags) {
    u8 *c = (u8 *)this_ptr;
    f32 f13 = amount * *(f32 *)0x800F2778;
    f32 f0 = amount * *(f32 *)0x800F277C;
    f32 f12 = *(f32 *)0x800F2780;
    c[0x240] = 1;
    *(u16 *)(c + 0x236) = 0;
    *(u16 *)(c + 0x234) = duration;
    c[0x238] = flags;
    *(f32 *)(c + 0x230) = f13;
    *(f32 *)(c + 0x22C) = f0;
    *(f32 *)(c + 0x23C) = f12;
    *(f32 *)(c + 0x228) = amount;
}

// 2. 0x8000D248 (108 bytes) - Camera matrix reset & stage render update
void func_8000D248(void *arg) {
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *cam = *(u8 **)(glob + 0x2D878);
    func_800b88dc(arg, cam + 0x2AC, 0);
    func_800b8b14();
    u8 *p2d890 = *(u8 **)(glob + 0x2D890);
    *(u32 *)(p2d890 + 0x14) = 0;
    func_80009d7c(p2d890);
    func_800155bc(*(void **)(glob + 0x518));
}

// 3. 0x8000D814 (192 bytes) - Player collision query check
u32 func_8000D814(void *arg) {
    u8 *glob = *(u8 **)0x801A5B44;
    if (*(u32 *)(glob + 0x2D8AC) != 0) {
        return 0;
    }
    u8 num_players = glob[0x2D874];
    for (u32 i = 0; i < num_players; i = (u8)(i + 1)) {
        u8 *player = glob + 0x520 + (i * 0xB400);
        if (player[0xB3EC] == 0) {
            void *p4fc = *(void **)(glob + 0x4FC);
            u8 b384 = player[0xB384];
            if (func_8000655c(p4fc, arg, b384) != 0) {
                return 1;
            }
        }
    }
    return 0;
}

// 4. 0x8000D748 (204 bytes) - Player hazard event trigger
void func_8000D748() {
    u8 *glob = *(u8 **)0x801A5B44;
    if (*(u32 *)(glob + 0x2D8AC) != 0) {
        return;
    }
    u8 num_players = glob[0x2D874];
    for (u32 i = 0; i < num_players; i = (u8)(i + 1)) {
        u8 *player = glob + 0x520 + (i * 0xB400);
        if (player[0xB3EC] == 0) {
            void *p4fc = *(void **)(glob + 0x4FC);
            u8 b384 = player[0xB384];
            if (func_8000650c(p4fc, 0xF, b384) != 0) {
                void *ev_mgr = *(void **)(glob + 0x2D884);
                func_800036e8(ev_mgr, 0x107, 0, (u32)b384, 1);
            }
        }
    }
}

// 5a. 0x80070A6C (68 bytes) - Market prop random speed calculation
u8 func_80070A6C() {
    f32 r = DUN_frand__Fv();
    f32 f0 = *(f32 *)0x800F62EC;
    f32 val = r * f0 * f0;
    f32 s = sqrtf(val);
    return (u8)(u32)s;
}

// 5b. 0x80070AB0 (176 bytes) - Market SE switch off / reset
void func_80070AB0(void *this_ptr) {
    u8 *m = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *cam = *(u8 **)(glob + 0x2D878);
    if (m[0x160] != 0xC7) {
        RemoveControlPoint__7CCameraUc(cam, m[0x160]);
        m[0x160] = 0xC7;
    }
    if (m[0x161] != 0xC7) {
        RemoveControlPoint__7CCameraUc(cam, m[0x161]);
        m[0x161] = 0xC7;
    }
    m[0xF54] = 0;
    *(u32 *)(m + 0x10) = 1;
    if (*(u32 *)(m + 0x164) != 0) {
        *(u32 *)(m + 0x164) = 0;
        u8 *audio = *(u8 **)(glob + 0x2D894);
        StopEvent__6CAudioPv(audio, m + 0x174);
    }
}

// 6a. 0x800700AC (56 bytes) - Lab special event state flags reset
void func_800700AC(void *this_ptr) {
    u8 *l = (u8 *)this_ptr;
    u32 count = *(u32 *)(l + 0x20);
    if (count == 0) return;
    u32 *arr = (u32 *)(l + 0x54);
    for (u32 i = 0; i < count; i = (u8)(i + 1)) {
        arr[i] = 1;
    }
}

// 6b. 0x800700E4 (208 bytes) - Lab special event model update router
void func_800700E4(void *this_ptr) {
    u8 *l = (u8 *)this_ptr;
    u32 flag = 0;
    if (l[4] == 0) {
        u8 val = l[5];
        if ((u8)(val - 1) <= 10) {
            flag = 1;
        } else if ((u8)(val - 0x10) <= 5) {
            flag = 1;
        } else if ((u8)(val - 0x18) <= 0xF) {
            flag = 1;
        }
    }
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *base_model = *(u8 **)(glob + 0x1E8);
    void *renderer = glob + 0x1E0;
    if (flag != 0) {
        void *model1 = base_model + ((u32)l[0x1D] * 0x9C);
        func_800b8b68(renderer, model1);
        void *model2 = base_model + ((u32)l[0x1E] * 0x9C);
        func_800b8b68(renderer, model2);
    } else {
        void *model = base_model + ((u32)l[0x1C] * 0x9C);
        func_800b8b68(renderer, model);
    }
}

// 6c. 0x800701B8 (4 bytes) - Lab SE stub
__attribute__((naked)) void func_800701B8(void *this_ptr) { __asm__ volatile ("blr"); }

// 6d. 0x800701BC (8 bytes) - Lab SE status stub
u32 func_800701BC(void *this_ptr) {
    return 0;
}

// 7. 0x80007634 (352 bytes) - Async DVD/file stream step
void func_80007634(void *this_ptr) {
    u8 *f = (u8 *)this_ptr;
    u32 state = *(u32 *)f;
    s32 res;
    void *buf = (void *)0x80246740;

    switch (state) {
    case 0:
        res = (s32)func_80007abc(f, 0);
        break;
    case 1:
        res = (s32)func_80008200(f);
        break;
    case 3:
        res = (s32)func_80007e74(f, buf, 0x4000, 0);
        break;
    case 4:
        res = (s32)func_80007e74(f, buf, 0x4000, 1);
        break;
    case 5:
        res = (s32)func_80007D10(f, buf, 0x4000);
        if (res == 0) {
            func_80007A1C();
        }
        break;
    case 6:
        res = (s32)func_800082F4(f);
        break;
    case 0xFF:
        res = 0;
        break;
    default:
        res = -0x80;
        break;
    }

    if (*(u32 *)f != 0xFF && res != -1) {
        *(u32 *)f = 0xFF;
        *(s32 *)(f + 0x30) = res;
        typedef void (*StreamCallback)(void *, u32);
        StreamCallback cb = *(StreamCallback *)(f + 0x2C);
        if (cb != 0) {
            func_800083D0(f, (u32)res, 0);
            cb(*(void **)(f + 0x28), 0);
        }
    }
}

// 8. 0x80031798 (432 bytes) - Calculate ballistic throw velocity
Vec3F *CalcThrowVelocity__12CEnvironmentP5Vec3FUc(Vec3F *out, void *this_ptr, Vec3F *target_dir, u8 throw_type) {
    Vec3F norm;
    norm.x = target_dir->x;
    norm.y = target_dir->y;
    norm.z = target_dir->z;
    MATHS_NormaliseVec__FP5Vec3F(&norm);

    f32 speed;
    if (throw_type == 1) {
        speed = 5.0f;
    } else if (throw_type == 2) {
        speed = 6.0f;
    } else {
        speed = 4.0f;
    }

    f32 tx = norm.x * speed;
    f32 tz = norm.z * speed;

    f32 abs_tx = tx < 0.0f ? -tx : tx;
    f32 abs_tz = tz < 0.0f ? -tz : tz;
    f32 f10;

    if (abs_tx < 0.00001f && abs_tz < 0.00001f) {
        tx = 0.0f;
        tz = 0.0f;
        f10 = *(f32 *)0x800F37A0; // 10.0f
    } else {
        if (abs_tx > abs_tz) {
            f10 = target_dir->x / tx;
        } else {
            f10 = target_dir->z / tz;
        }
    }

    f32 f12 = target_dir->y / f10;
    f32 grav = *(f32 *)0x801A5C20;
    f32 f13 = *(f32 *)0x800F37A4; // 1.0f
    f32 f11 = *(f32 *)0x800F37A8; // 0.5f

    f32 ty = (grav * (f13 - f10)) * f11 + f12;

    out->x = tx;
    out->y = ty;
    out->z = tz;
    return out;
}

// 9. 0x800706C4 (440 bytes) - Market SE bone/keyframe animation update
void func_800706C4(void *this_ptr, u32 flag) {
    u8 *m = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *base_model = *(u8 **)(glob + 0x1E8);

    if (flag != 0) {
        for (u32 i = 0; i < 2; i++) {
            u16 val0 = *(u16 *)(m + 0x18E);
            u16 val1 = *(u16 *)(m + 0x190);
            if ((i == 0 && val0 == 0x2000) || (i == 1 && val1 == 0xD000)) {
                u8 model_idx = m[0x180 + i];
                void *model = base_model + ((u32)model_idx * 0x9C);
                u8 stack_buf[0x40];
                func_800b1b00(model, stack_buf, 4);
                while (func_800b1ec4(stack_buf) != 0) {
                    u32 count = *(u32 *)(stack_buf + 0x34);
                    u16 *p10 = *(u16 **)(stack_buf + 0x38);
                    u16 *p_val = (u16 *)(m + 0x18E + (i * 2));
                    for (u32 k = 0; k < count; k++) {
                        p10[1] += (*p_val) >> 1;
                        p10 += 2;
                    }
                }
                *(u16 *)(m + 0x18E + (i * 2)) = 0;
            }
        }
    } else {
        for (u32 i = 0; i < 2; i++) {
            u8 model_idx = m[0x180 + i];
            void *model = base_model + ((u32)model_idx * 0x9C);
            u8 stack_buf[0x40];
            func_800b1b00(model, stack_buf, 4);
            while (func_800b1ec4(stack_buf) != 0) {
                u32 count = *(u32 *)(stack_buf + 0x34);
                u16 *p10 = *(u16 **)(stack_buf + 0x38);
                u16 *p_val = (u16 *)(m + 0x18E + (i * 2));
                for (u32 k = 0; k < count; k++) {
                    p10[1] += (*p_val) >> 1;
                    p10 += 2;
                }
            }
            *(u16 *)(m + 0x18E + (i * 2)) = 0;
        }
    }
}

// 10. 0x8002D35C (452 bytes) - CEnvironment prop generator init
void func_8002D35C(void *this_ptr) {
    u8 *e = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *p4ec = *(u8 **)(glob + 0x4EC);

    u8 cnt0 = p4ec[0];
    u8 cnt1 = p4ec[1];
    e[0x2000] = cnt0;
    e[0x2001] = cnt1;

    if (cnt0 != 0) {
        for (u32 i = 0; i < cnt0; i = (u8)(i + 1)) {
            u8 *src_pos = p4ec + 4 + (i * 0xC);
            u8 *src_rot = p4ec + 0x7C + (i * 0xC);
            u8 *dst = e + 0x1B3C + (i * 0x1C);
            *(Vec3F *)dst = *(Vec3F *)src_pos;
            *(Vec3F *)(dst + 0xC) = *(Vec3F *)src_rot;
            dst[0x1B] = 0xFF; // 0x1B57
            dst[0x1A] = 1;    // 0x1B56
            *(u16 *)(dst + 0x18) = 0; // 0x1B54
        }
    }

    if (cnt1 != 0) {
        for (u32 i = 0; i < cnt1; i = (u8)(i + 1)) {
            u8 *src = p4ec + 0xF4 + (i * 0xC);
            u8 *dst = e + 0x1C54 + (i * 0x1C);
            *(Vec3F *)dst = *(Vec3F *)src;
            dst[0x1B] = 0xFF; // 0x1C6F
            dst[0x1A] = 0;    // 0x1C6E
        }
    }

    func_8002d1f4(e);
    func_8002d2ac(e);

    u8 r9 = e[0x2014];
    u8 r10 = e[0x2001];
    u8 r11 = (u8)(r9 + 1);
    u8 r30 = e[0x2004 + r9];
    e[0x2014] = r11;
    if (r11 >= r10) {
        func_8002d1f4(e);
    }

    u8 *gen = e + 0x1C54 + ((u32)r30 * 0x1C);
    gen[0x1A] = 1; // 0x1C6E
    *(u16 *)(gen + 0x18) = 0; // 0x1C6C

    s32 fps = *(s32 *)0x800FC960;
    *(u16 *)(e + 0x2002) = (u16)DUN_RandomNumber__Fii(fps * 30, fps * 60);
}

// 11. 0x80009478 (492 bytes) - Warning / error screen render
void func_80009478(void *this_ptr, s32 type) {
    u32 str_id = 0;
    if (type == 5) {
        str_id = 0x10D;
    } else if (type == 4 || type == 6) {
        str_id = 0x10E;
    } else if (type == 0xB) {
        str_id = 0x10F;
    } else if (type == -1) {
        str_id = 0x110;
    }

    void *msg = 0;
    if (str_id != 0) {
        msg = func_8000ffd4(str_id);
    }
    if (msg == 0) return;

    u8 stack_buf[28];
    for (u32 i = 0; i < 7; i++) {
        *(u32 *)(stack_buf + i * 4) = *(u32 *)(0x800FEE10 + i * 4);
    }

    u8 *glob = *(u8 **)0x801A5B44;
    u8 *cam = *(u8 **)(glob + 0x2D878);
    func_800b88dc(stack_buf, cam + 0x2AC, 0);
    func_800b8b14();
    func_800b5598(0);
    func_80009800(this_ptr);

    u8 col_buf[16];
    for (u32 i = 0; i < 4; i++) {
        *(u32 *)(col_buf + i * 4) = *(u32 *)(0x800FEE2C + i * 4);
    }
    f32 f1 = *(f32 *)0x800FEE4C;
    f32 f2 = *(f32 *)0x800FEE50;
    f32 f3 = *(f32 *)0x800FEE54;
    f32 f4 = *(f32 *)0x800FEE58;
    func_800b44ec((void *)0, 0, (u32)(unsigned long)col_buf, f1, f2, f3, f4);

    void *p514 = *(void **)(glob + 0x514);
    func_8000af9c(p514, 1);
    func_8000afa4(p514, *(f32 *)0x800FEE5C);

    u8 font_buf[16];
    for (u32 i = 0; i < 4; i++) {
        *(u32 *)(font_buf + i * 4) = *(u32 *)(0x800FEE3C + i * 4);
    }
    func_8000afac(p514, font_buf);

    f32 fx = *(f32 *)0x800FEE60;
    f32 fy = *(f32 *)0x800FEE64;
    func_8000b91c((u8 *)p514 + 0x1238, msg, fx, fy);
    func_800b9d1c();
}

// 12. 0x8007087C (496 bytes) - Market prop debris physics & reset
#pragma STDC FP_CONTRACT ON
void func_8007087C(void *this_ptr) {
    u8 *m = (u8 *)this_ptr;
    f32 f26 = *(f32 *)0x800F62CC;
    f32 f27 = *(f32 *)0x800F62D0;
    f32 f28 = *(f32 *)0x800F62D4;
    f32 f29 = *(f32 *)0x800F62D8;
    f32 f30 = *(f32 *)0x800F62DC;
    f32 f31 = *(f32 *)0x800F62E0;

    for (u32 i = 0; i < 75; i++) {
        u8 *entry = m + 0x194 + (i * 0x2C);
        *(f32 *)(entry) = f26;
        *(f32 *)(entry + 4) = f27;
        *(f32 *)(entry + 8) = f28;
        *(f32 *)(entry + 0xC) = f29;
        *(f32 *)(entry + 0x10) = f29;
        *(f32 *)(entry + 0x14) = f29;
        *(f32 *)(entry + 0x18) = DUN_frand__Fv() * f30 - f31;
        *(f32 *)(entry + 0x1C) = DUN_frand__Fv() * f30 - f31;
        *(f32 *)(entry + 0x20) = DUN_frand__Fv() * f30 - f31;
        *(f32 *)(entry + 0x24) = DUN_frand__Fv() * f31 + f31;
        entry[0x28] = func_80070A6C();
        entry[0x29] = 0;
    }

    for (u32 i = 0; i < 5; i++) {
        u8 *stall = m + 0xE78 + (i * 0x2C);
        *(f32 *)stall = f26;
        *(f32 *)(stall + 4) = f27;
        *(f32 *)(stall + 8) = f28;
        m[0xEA0 + (i * 0x2C)] = 1;
        if ((m + (i * 0x2C)) > (m + 0x58)) {
            m[0xEA1 + (i * 0x2C)] = 1;
        } else {
            m[0xEA1 + (i * 0x2C)] = 2;
        }
    }

    f32 f0 = *(f32 *)0x800F62E4;
    for (u32 i = 0; i < 20; i++) {
        u8 *p = m + 0x44 + (i * 0xC);
        *(f32 *)p = f26;
        *(f32 *)(p + 4) = f27;
        *(f32 *)(p + 8) = f0;
    }

    m[0x134] = 0;
    *(f32 *)(m + 0x1C) = *(f32 *)0x800F62E8;
    *(f32 *)(m + 0x34) = f29;
    *(f32 *)(m + 0x38) = f29;
    *(f32 *)(m + 0x3C) = f29;
    *(f32 *)(m + 0x40) = f29;
    *(f32 *)(m + 0x2C) = f29;
    *(f32 *)(m + 0x30) = f29;
}

// 13. 0x8006E650 (520 bytes) - Kitchen SE texture reset
void ResetTextures__10CKitchenSEb(void *this_ptr, u8 flag) {
    u8 *k = (u8 *)this_ptr;
    for (u32 i = 0; i <= 2; i++) {
        bool do_reset = false;
        if (!flag) {
            do_reset = true;
        } else {
            if (i == 2) {
                if (*(u16 *)(k + 0xD6) == 0x6000) {
                    do_reset = true;
                }
            } else {
                if (*(u16 *)(k + 0xD2 + (i * 2)) == 0x5000) {
                    do_reset = true;
                }
            }
        }
        if (do_reset) {
            void *tex = *(void **)(k + 0x1C + (i * 4));
            u8 stack_buf[0x40];
            func_800b1b00(tex, stack_buf, 4);
            while (func_800b1ec4(stack_buf) != 0) {
                u32 count = *(u32 *)(stack_buf + 0x34);
                u16 *p10 = *(u16 **)(stack_buf + 0x38);
                u16 *p_val = (u16 *)(k + 0xD2 + (i * 2));
                for (u32 n = 0; n < count; n++) {
                    p10[1] += (*p_val) >> 1;
                    p10 += 2;
                }
            }
            *(u16 *)(k + 0xD2 + (i * 2)) = 0;
        }
    }

    if (!flag || *(u16 *)(k + 0xD8) == 0x3000) {
        u8 *glob = *(u8 **)0x801A5B44;
        u8 *base_model = *(u8 **)(glob + 0x1E8);
        void *model = base_model + ((u32)k[0x18] * 0x9C);
        u8 stack_buf[0x40];
        func_800b1b00(model, stack_buf, 4);
        while (func_800b1ec4(stack_buf) != 0) {
            u32 count = *(u32 *)(stack_buf + 0x34);
            u16 *p10 = *(u16 **)(stack_buf + 0x38);
            u16 val = *(u16 *)(k + 0xD8);
            for (u32 n = 0; n < count; n++) {
                p10[1] += val >> 1;
                p10 += 2;
            }
        }
        *(u16 *)(k + 0xD8) = 0;
    }

    if (!flag) {
        void *tex2 = *(void **)(k + 0x20);
        u8 stack_buf[0x40];
        func_800b1b00(tex2, stack_buf, 4);
        while (func_800b1ec4(stack_buf) != 0) {
            u32 count = *(u32 *)(stack_buf + 0x34);
            u16 *p10 = *(u16 **)(stack_buf + 0x38);
            u16 val = *(u16 *)(k + 0xDA);
            for (u32 n = 0; n < count; n++) {
                p10[0] -= val >> 1;
                p10 += 2;
            }
        }
        *(u16 *)(k + 0xDA) = 0;
    }
}

// 14. 0x80031C28 (540 bytes) - Environment throw object router
u32 ThrowObject__12CEnvironmentUcUcUcP5Vec3FT4Uc(
    void *this_ptr, u8 u1, u8 u2, u8 slot, Vec3F *dir, Vec3F *pos, u8 throw_type
) {
    u8 *e = (u8 *)this_ptr;
    u8 *obj = e + 0x22AC + ((u32)slot * 0x1BB0);
    if (obj[0x1BA4] != 5) {
        return 0;
    }

    obj[0x1BAA] = u2;
    obj[0x1BAB] = u1;

    u8 *glob = *(u8 **)0x801A5B44;
    if (*(u32 *)(glob + 0x2D8DC) == 0) {
        obj[0x1BA6]++;
    }

    Vec3F norm;
    norm.x = dir->x;
    norm.y = dir->y;
    norm.z = dir->z;
    MATHS_NormaliseVec__FP5Vec3F(&norm);

    Vec3F vel;
    CalcThrowVelocity__12CEnvironmentP5Vec3FUc(&vel, this_ptr, dir, throw_type);

    if (throw_type == 0) {
        obj[0x1BA9] = 0;
    } else if (throw_type == 1 || throw_type == 2) {
        obj[0x1BA9] = throw_type;
    }

    u8 *info = *(u8 **)(obj + 0x1B94);
    u8 is_broken = (obj[0x1BA6] >= info[0x7F]) ? 1 : 0;

    if (is_broken == 0) {
        u8 new_slot = func_80030768(this_ptr, (u32)obj[0x1BA8], (u32)obj[0x1BA7], pos, 0, 0, 3);
        u8 *new_obj = e + 0x22AC + ((u32)new_slot * 0x1BB0);
        new_obj[0x1BA4] = 6;
        *(Vec3F *)(new_obj + 0x1B60) = vel;
        *(Vec3F *)(new_obj + 0x1B6C) = *pos;
        new_obj[0x1BA5] = obj[0x1BA5];
        new_obj[0x1BA9] = obj[0x1BA9];
        obj[0x1BAA] = u2;
        new_obj[0x1BAA] = u2;
        obj[0x1BAB] = u1;
        new_obj[0x1BAB] = u1;
        *(Vec3F *)(new_obj + 0x1B84) = *(Vec3F *)(new_obj + 0x1B6C);
    } else {
        obj[0x1BA4] = 6;
        *(Vec3F *)(obj + 0x1B60) = vel;
        *(Vec3F *)(obj + 0x1B6C) = *pos;
        *(Vec3F *)(obj + 0x1B84) = *(Vec3F *)(obj + 0x1B6C);
    }

    return (u32)is_broken;
}

// 15a. 0x80070484 (148 bytes) - Market SE model asset loader
void LoadAndInitialiseData__9CMarketSE(void *this_ptr) {
    u8 *m = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    void *renderer = glob + 0x1E0;
    m[0x180] = func_800b6cc8(renderer, (const char *)0x800F62AC);
    m[0x181] = func_800b6cc8(renderer, (const char *)0x800F62B4);
    m[0x182] = func_800b6cc8(renderer, (const char *)0x800F62BC);
    *(u16 *)(m + 0x18E) = 0;
    *(u16 *)(m + 0x190) = 0;
    *(u32 *)(m + 0x168) = 0;
}

// 15b. 0x8007051C (340 bytes) - Market SE reset / initialization
void func_8007051C(void *this_ptr) {
    u8 *m = (u8 *)this_ptr;
    m[0xF54] = 0;
    *(u32 *)(m + 0x10) = 0;
    *(u32 *)(m + 0xC) = 1;
    *(u32 *)(m + 0x4) = 0;

    s32 fps = *(s32 *)0x800FC960;
    *(u32 *)(m + 0x8) = (u32)DUN_RandomNumber__Fii(fps * 20, fps * 30);

    func_8007087C(m);

    u8 *glob = *(u8 **)0x801A5B44;
    f32 *p4f8 = *(f32 **)(glob + 0x4F8);
    f32 f10 = *(f32 *)0x800F62C4;
    f32 f11 = *(f32 *)0x800F62C8;

    *(f32 *)(m + 0x148) = p4f8[0] - f10;
    *(f32 *)(m + 0x14C) = p4f8[1] + f11;
    *(f32 *)(m + 0x150) = p4f8[2];
    *(f32 *)(m + 0x154) = p4f8[3];
    *(f32 *)(m + 0x158) = p4f8[4] + f11;
    m[0x161] = 0xC7;
    *(f32 *)(m + 0x15C) = p4f8[5] - f10;
    m[0x160] = 0xC7;
    *(u32 *)(m + 0x164) = 0;

    if (*(u32 *)(m + 0x168) != 0) {
        *(u32 *)(m + 0x168) = 0;
        u8 *audio = *(u8 **)(glob + 0x2D894);
        StopEvent__6CAudioPv(audio, m + 0x16C);
    }

    *(u16 *)(m + 0x17C) = 0;
    func_800706C4(m, 0);

    m[0x183] = 1;
    m[0x186] = 0;
    m[0x185] = 0;

    s32 r3 = DUN_RandomNumber__Fii(fps * 10, fps * 15);
    *(u16 *)(m + 0x18C) = (u16)r3;

    u8 *audio = *(u8 **)(glob + 0x2D894);
    func_8007b9f8(audio, m + 0x16C);
    func_8007b9f8(audio, m + 0x174);
}

// 15c. 0x80070670 (88 bytes) - Market SE audio stop
void func_80070670(void *this_ptr) {
    u8 *m = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *audio = *(u8 **)(glob + 0x2D894);
    func_8007b9f8(audio, m + 0x16C);
    func_8007b9f8(audio, m + 0x174);
}

// 16. 0x80009234 (580 bytes) - Collision / memory card error check and draw step
s32 func_80009234(void *this_ptr) {
    s32 status = func_800954b4();
    u32 r26 = 0;
    u32 r25 = 1;
    u32 r27 = 1;

    while (1) {
        if (status > 6) {
            if (status == 0xB) {
                *(s32 *)0x800FC220 = status;
                r26 = 1;
                if (r27 != 0) {
                    func_80009684(this_ptr);
                }
                func_80009478(this_ptr, status);
            } else {
                r25 = 0;
            }
        } else if (status >= 4 || status == -1) {
            *(s32 *)0x800FC220 = status;
            r26 = 1;
            if (r27 != 0) {
                func_80009684(this_ptr);
            }
            func_80009478(this_ptr, status);
        } else if (status == 2) {
            s32 saved = *(s32 *)0x800FC220;
            if (saved != 0x3E8) {
                if (r27 != 0) {
                    func_80009684(this_ptr);
                }
                r26 = 1;
                func_80009478(this_ptr, saved);
            } else {
                r25 = 0;
            }
        } else {
            r25 = 0;
        }

        if (r26 != 0 && r27 != 0) {
            u8 *glob = *(u8 **)0x801A5B44;
            u8 *audio = *(u8 **)(glob + 0x2D894);
            if (*(u32 *)(audio + 0xC) != 0) {
                func_800bfc80();
                if (*(u32 *)(glob + 0x2D8AC) == 0) {
                    func_8007cacc(1);
                }
                func_8007bce4(*(f32 *)0x800FEE0C);
            }
            func_80046b74();
            r27 = 0;
            func_80006450(*(void **)(glob + 0x4FC));
        }

        if (r25 == 0) {
            break;
        }

        status = func_800954b4();
        if (status != -1) {
            func_80008BA0(*(void **)0x800FC1F0);
        }
    }

    if (r26 != 0) {
        u8 *glob = *(u8 **)0x801A5B44;
        u8 *audio = *(u8 **)(glob + 0x2D894);
        if (*(u32 *)(audio + 0xC) != 0) {
            func_800bfcc8();
            if (*(u32 *)(glob + 0x2D8AC) == 0) {
                func_8007cacc(0);
            }
            func_8007bce4(*(f32 *)0x800FEE0C);
        }
        func_80046c2c();
        func_80006450(*(void **)(glob + 0x4FC));

        u8 stack_buf[28];
        func_80082874(stack_buf, 0, 0x1C);
        *(f32 *)(stack_buf + 0xC) = *(f32 *)0x800FEE0C;
        *(f32 *)(stack_buf + 8) = *(f32 *)0x800FEE0C;

        u8 *cam = *(u8 **)(glob + 0x2D878);
        func_800b88dc(stack_buf, cam + 0x2AC, 0);
        func_800b8b14();
        func_800b9d1c();
        func_8000974C(this_ptr);
    }

    if (*(s32 *)0x800FC21C != status) {
        *(s32 *)0x800FC21C = status;
    }
    return status;
}

// ============================================================================
// ENVIRONMENT BATCH 6 FUNCTIONS (16 functions)
// ============================================================================

// Forward declarations
extern "C" void func_80030E00(void *env, u32 idx);
extern "C" u32 func_80031F18(void *env, void *prop);
extern "C" void func_80030E64(void *env, u32 a, u32 b, u32 c);
extern "C" void func_8004DFCC(void *mgr, u32 a, u32 b, f32 c, u32 d, u32 e, u32 f);
extern "C" void func_8002E338(void *env, void *a, void *b, void *c);
extern "C" void func_8002D64C(void);
extern "C" void func_8007B7F4(void *buf, void *snd, u32 a);
extern "C" void func_8007C274(void *dst, void *src);
extern "C" void func_8007C2F0(void *buf);
extern "C" void func_8007B9F8(void *snd, void *dst);
extern "C" void func_8003BBE0(void *player);
extern "C" void func_8006E650(void *kitchen, u32 mode);
extern "C" void func_8002B37C(void *cam, u32 id);

// 1. 0x8006E170 (48 bytes) - Kitchen SE Model Show
void func_8006E170(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    void *model = *(void **)(this_ + 0x20);
    u8 *glob = *(u8 **)0x801A5B44;
    func_800b8b68(glob + 0x1E0, model);
}

// 2. 0x8006E61C (48 bytes) - Kitchen SE Audio Release
void func_8006E61C(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *audio = *(u8 **)(glob + 0x2D894);
    func_8007B9F8(audio, this_ + 0xC0);
}

// 3. 0x8002C174 (40 bytes) - Environment Float Boundary Check
void func_8002C174(void *r3_unused, f32 *pos) {
    f32 y = pos[1] + *(f32 *)0x801A5C20;
    f32 limit = *(f32 *)0x800F28E4;
    pos[1] = y;
    if (y < limit) {
        pos[1] = limit;
    }
}

// 4. 0x8006FA64 (36 bytes) - Special Event Flag Setter
u32 func_8006FA64(void *r3_ptr, u32 r4_unused, u8 *flag_ptr) {
    u8 val = *(u8 *)((u8 *)r3_ptr + 8);
    if ((u8)(val - 1) <= 1) {
        *flag_ptr |= 1;
    }
    return 0;
}

// 5. 0x80031690 (28 bytes) - Set Prop State 5
void func_80031690(void *this_ptr, u8 arg1, u32 propIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *prop = this_ + propIdx * 0x1BB0 + 0x22AC;
    prop[0x1BA4] = 5;
    prop[0x1BA5] = arg1;
}

// 6. 0x800316AC (92 bytes) - Set Prop Throw Velocity & State
void func_800316AC(void *this_ptr, u8 arg1, u32 propIdx, Vec3F *dir) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *prop = this_ + propIdx * 0x1BB0 + 0x22AC;
    if (prop[0x1BA7] != 0) return;
    prop[0x1BA5] = arg1;
    prop[0x1BA4] = 7;
    prop[0x1BA9] = 3;
    f32 speed = *(f32 *)0x800F3780;
    *(f32 *)(prop + 0x1B60) = dir->x * speed;
    *(f32 *)(prop + 0x1B64) = dir->y * speed;
    *(f32 *)(prop + 0x1B68) = dir->z * speed;
}

// 7. 0x80031708 (132 bytes) - Copy Matrix to Prop Transforms
void func_80031708(void *this_ptr, u32 propIdx, f32 *mtx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *prop = this_ + propIdx * 0x1BB0 + 0x22AC;
    *(f32 *)(prop + 0xFD8) = mtx[0];
    *(f32 *)(prop + 0xFDC) = mtx[1];
    *(f32 *)(prop + 0xFE0) = mtx[2];
    *(f32 *)(prop + 0xFE8) = mtx[4];
    *(f32 *)(prop + 0xFEC) = mtx[5];
    *(f32 *)(prop + 0xFF0) = mtx[6];
    *(f32 *)(prop + 0xFF8) = mtx[8];
    *(f32 *)(prop + 0xFFC) = mtx[9];
    *(f32 *)(prop + 0x1000) = mtx[10];
    *(f32 *)(prop + 0x1008) = mtx[12];
    *(f32 *)(prop + 0x100C) = mtx[13];
    *(f32 *)(prop + 0x1010) = mtx[14];
    *(f32 *)(prop + 0x1B6C) = mtx[12];
    *(f32 *)(prop + 0x1B70) = mtx[13];
    *(f32 *)(prop + 0x1B74) = mtx[14];
}

// 8. 0x80031790 (8 bytes) - Prop Query Stub
u32 stub_80031790(void) {
    return 0;
}

// 9. 0x80031ECC (72 bytes) - Count Active Props by ID
u32 func_80031ECC(void *this_ptr, u32 targetId) {
    u8 *this_ = (u8 *)this_ptr;
    u32 count = 0;
    for (u32 i = 0; i < 50; i = (u8)(i + 1)) {
        u8 *prop = this_ + i * 0x1BB0 + 0x22AC;
        if (prop[0x1BA7] == (u8)targetId && prop[0x1BA4] != 0) {
            count = (u8)(count + 1);
        }
    }
    return count;
}

// 10. 0x80030E00 (96 bytes) - Reset Single Environment Prop
void func_80030E00(void *this_ptr, u32 propIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *prop = this_ + propIdx * 0x1BB0;
    prop[0x3E50] = 0;
    func_8002D64C();
    if (prop[0x3E5A] != 0xC7) {
        u8 *glob = *(u8 **)0x801A5B44;
        void *r3 = *(void **)(glob + 0x2D878);
        func_8002B37C(r3, prop[0x3E5A]);
        prop[0x3E5A] = 0xC7;
    }
}

// 11. 0x8006FA88 (8 bytes) - Special Event Query Stub
u32 stub_8006FA88(void) {
    return 0;
}

// 12. 0x80031560 (300 bytes) - Environment Prop Spawn & Dispatch
u32 func_80031560(void *this_ptr, u8 arg1, u32 propIdx) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *prop = this_ + propIdx * 0x1BB0 + 0x22AC;
    u32 res = 1;

    if (prop[0x1BA4] == 6) {
        u8 *sub = *(u8 **)(prop + 0x1B94);
        if (*(u32 *)(sub + 0x68) == 0) {
            res = 0;
        }
    }

    if (res != 0) {
        if (prop[0x1BA4] != 6) {
            if (func_80031F18(this_, prop) != 0) {
                *(u32 *)(prop + 0x1BA0) = *(u32 *)0x800FC960 * 11;
            }
        }

        u8 state = prop[0x1BA4];
        prop[0x1BA5] = arg1;
        if (state == 6) {
            u8 *sub = *(u8 **)(prop + 0x1B94);
            prop[0x1BA6] = (u8)(sub[0x7F] - 1);
        } else {
            u8 *sub = *(u8 **)(prop + 0x1B94);
            if (sub[0x81] != 0) {
                u8 val = func_80030768(this_, prop[0x1BA8], prop[0x1BA7], prop + 0x1B6C, prop + 0x1B78, 0, 3);
                func_80030E64(this_, val, 0xD, 0);
            }
        }

        u8 c = prop[0x1BAE];
        prop[0x1BA4] = 5;
        if (c != 0xC7) {
            u8 *glob = *(u8 **)0x801A5B44;
            void *cam = *(void **)(glob + 0x2D878);
            func_8002B37C(cam, c);
            prop[0x1BAE] = 0xC7;
        }
    }

    return res;
}

// 13. 0x8002C1A0 (148 bytes) - Cache Valid Landscape Mesh Pointers
void func_8002C1A0(void *this_ptr) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *r11 = *(u8 **)(this_ + 0x2224);
    this_[0x2228] = 1;
    *(u32 *)(this_ + 0x222C) = *(u32 *)r11;
    *(u32 *)(this_ + 0x2230) = *(u32 *)(r11 + 4);
    u8 count = this_[0x2228];
    for (u32 i = 0; i < 50; i = (u8)(i + 1)) {
        u8 *prop = this_ + i * 0x1BB0 + 0x22AC;
        if (prop[0x1BA4] == 3) {
            u8 *sub = *(u8 **)(prop + 0x1B94);
            if ((s8)sub[0x7E] != -1) {
                u32 val = *(u32 *)(prop + 0x1B9C);
                u8 *ptr = prop + 0x1128;
                *(u32 *)(this_ + 0x222C + count * 8) = val;
                *(u8 **)(this_ + 0x2230 + count * 8) = ptr;
                count = (u8)(count + 1);
                this_[0x2228] = count;
            }
        }
    }
}

// 14. 0x8002C234 (156 bytes) - Test Landscape Bounding Box Bounds
u32 func_8002C234(void *this_ptr, f32 *bbox) {
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *match = *(u8 **)(glob + 0x518);
    if (match[0x5BD] != 2) return 0;

    f32 f12 = bbox[1];
    if (bbox[3] - f12 > *(f32 *)0x800F28E8) return 0;
    f32 f11 = bbox[4];
    if (f11 + f12 > *(f32 *)0x800F28EC) return 0;
    if (f11 - f12 < *(f32 *)0x800F28F0) return 0;
    f32 z = bbox[2];
    if (z + f12 > *(f32 *)0x800F28F4) return 0;
    if (z - f12 < *(f32 *)0x800F28F8) return 0;
    return 1;
}

// 15. 0x80031F18 (164 bytes) - Check Stage Prop Eligibility
u32 func_80031F18(void *this_ptr, void *prop_ptr) {
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *match = *(u8 **)(glob + 0x518);
    u8 stage = match[0x5BD];
    u8 *prop = (u8 *)prop_ptr;
    u8 *sub = *(u8 **)(prop + 0x1B94);

    if (stage == 3) {
        if (sub[0x85] == 0) return 1;
    }
    if (stage == 9) {
        if (sub[0x85] == 3) return 1;
    }
    if (stage == 7) {
        if (sub[0x85] == 6) return 1;
    }
    if (stage == 0xC) {
        if (sub[0x85] == 2) return 1;
    }
    return 0;
}

// 16. 0x80031B60 (200 bytes) - Damage Prop & Trigger Debris Impact
u32 func_80031B60(void *this_ptr, u32 propIdx, void *arg2, Vec3F *dir) {
    u8 *this_ = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *prop = this_ + propIdx * 0x1BB0 + 0x22AC;

    if (*(u32 *)(glob + 0x30000 - 0x2724) == 0) {
        prop[0x1BA6] = (u8)(prop[0x1BA6] + 1);
    }

    u8 *sub = *(u8 **)(prop + 0x1B94);
    u32 res = 0;
    if (prop[0x1BA6] >= sub[0x7F]) {
        res = 1;
        func_80030E64(this_, propIdx, 0xC, 0);
    }

    Vec3F impact;
    impact.x = -dir->x;
    impact.y = *(f32 *)0x800F37B8;
    impact.z = -dir->z;

        func_8002E338(this_, arg2, dir, &impact);
    return res;
}

// =============================================================================
// ENVIRONMENT & SPECIAL EVENTS BATCH 7 (16 functions)
// =============================================================================

void func_800B1B00(void *, void *, u32);
u32 func_800B1EC4(void *);
void APP_LoadGDS__FP7PSR_GDSPc(void *, const char *);
u32 PSR_ReturnGeometryFromID(void *, const char *);
void CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(void *, u32, Vec3F *, f32, u8, void *, u8, void *);
void StopEvent__6CAudioPv(void *, void *);
void musunk_FUN_8007c274(void *, void *);
void musunk_FUN_8007c2f0(void *);
f32 DUN_frand__Fv(void);
void DestroyObject__12CEnvironmentUcUcb(void *, u8, u8, bool);
void APP_LoadBAD__FP7PSR_BADPc(void *, const char *);
void RemoveControlPoint__7CCameraUc(void *, u8);
void func_8002AB4C(void *);
void TornadoRelease__7CPlayerP5Vec3Ff(void *, Vec3F *, f32);
void SetRotation__10CRotMatrixG5Vec3Ff(void *, Vec3F *, f32);
void StartShake__7CCamerafUsUc(void *, f32, u16, u8);
void Start__12CPlayerShockUc(void *, u8);
double sqrt(double);
void KnockedOverByForce__11CPlayerAnimP5Vec3FffbN24(void *, Vec3F *, f32, f32, bool, bool, bool);
void *memset(void *, int, u32);

// 1. 0x800795E8 (76 bytes) - WildWest SE Hazard Query
u32 func_800795E8(void *this_ptr, void *out) {
    u8 *self = (u8 *)this_ptr;
    if (self[0xC4] != 2) return 0;
    u8 *dst = (u8 *)out;
    u8 *src = self + 0xC08;
    *(u32 *)(dst + 0) = *(u32 *)(src + 0);
    *(u32 *)(dst + 4) = *(u32 *)(src + 4);
    *(u32 *)(dst + 8) = *(u32 *)(src + 8);
    *(f32 *)(dst + 0xC) = *(f32 *)0x800F69A4; // 50.0f
    dst[0x10] = 0x68;
    return 1;
}

// 2. 0x8006C540 (104 bytes) - Cabin SE Prop State Trigger
void func_8006C540(u32 idx, u8 val) {
    u8 *base = (u8 *)0x801A5E18;
    u8 *elem = base + idx * 0x2C54;
    u8 b1 = elem[0x2C4E];
    u8 b2 = elem[0x2C4F];
    if (b1 != b2) return;
    if (b1 != 2 && val <= 1) return;
    elem[0x2C4F] = val;
    f32 zero = *(f32 *)0x800F5FB8;
    *(f32 *)(base + 0xB98 + idx * 0x2C54) = zero;
    *(f32 *)(base + 0x2C40 + idx * 0x2C54) = zero;
    elem[0x2C51] = 8;
    *(u16 *)(elem + 0xB9C) = 0;
    *(u16 *)(elem + 0xB9E) = 1;
}

// 3. 0x800779E0 (104 bytes) - WildWest SE Audio Release
void func_800779E0(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    void *audio = *(void **)(glob + 0x2D894);
    func_8007B9F8(audio, self + 0xAC);
    func_8007B9F8(audio, self + 0xB4);
    func_8007B9F8(audio, self + 0xBC);
}

// 4. 0x80068E7C (152 bytes) - Beach SE Mesh Element Decrement
void func_80068E7C(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 idx = self[0x3F21];
    u8 stack_buf[0x40];
    void *obj = *(u8 **)(glob + 0x1E8) + idx * 0x9C;
    func_800B1B00(obj, stack_buf, 2);
    while (func_800B1EC4(stack_buf) != 0) {
        u32 count = *(u32 *)(stack_buf + 0x20);
        u8 *ptr = *(u8 **)(stack_buf + 0x2C);
        for (u32 i = 0; i < count; i++) {
            u8 val = ptr[3];
            if (val != 0) {
                ptr[3] = (u8)(val - 1);
            }
            ptr += 4;
        }
    }
}

// 5. 0x8006CBC4 (160 bytes) - Haunted SE Load and Initialise Data
void LoadAndInitialiseData__10CHauntedSE(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    void *gds = self + 4;
    APP_LoadGDS__FP7PSR_GDSPc(gds, (const char *)0x800F5FF0);
    self[0xD0] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F600C);
    self[0xD1] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F6014);
    self[0xD2] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F601C);
    self[0xD3] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F6024);
    self[0xD4] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F602C);
}

// 6. 0x8006CC64 (184 bytes) - Haunted SE Reset Element Slots
void func_8006CC64(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    self[0xA4] = 0;
    self[0xE8] = 0;
    f32 zero = *(f32 *)0x800F6034;
    const char **names = (const char **)0x801832E8;
    for (u32 i = 0; i < 7; i = (u8)(i + 1)) {
        u8 *elem = self + (i << 4);
        *(f32 *)(elem + 0x34) = zero;
        *(f32 *)(elem + 0x38) = zero;
        *(f32 *)(elem + 0x3C) = zero;
        elem[0x40] = 0;
        elem[0x41] = (u8)PSR_ReturnGeometryFromID(self + 4, names[i]);
        if (i == 5 || i == 6) {
            elem[0x42] = 2;
        } else {
            elem[0x42] = 0;
        }
    }
}

// 7. 0x80076950 (184 bytes) - Skyscraper SE Trigger Particle Effects
void func_80076950(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    void *sfx = *(void **)(glob + 0x2D888);
    for (u32 i = 0; i < 24; i++) {
        u8 *elem = self + i * 0xC8;
        if (*(u32 *)(elem + 0xC58) != 0) {
            u16 angle = *(u16 *)(elem + 0xC7C);
            elem[0xC60] = 0;
            *(u32 *)(elem + 0xC5C) = 1;
            CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
                sfx, 0x1F, (Vec3F *)(elem + 0xC70), (f32)angle, 0, 0, 0, 0
            );
        }
    }
}

// 8. 0x80076880 (208 bytes) - Skyscraper SE Update Element Lifetimes
void func_80076880(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u32 fps = *(u32 *)0x8010C960;
    for (u32 i = 0; i < 24; i++) {
        u8 *elem = self + i * 0xC8;
        if (*(u32 *)(elem + 0xC58) == 0) continue;
        if (i == 23) {
            if (*(u32 *)(self + 0x1E80) != 0) {
                u8 val = *(u8 *)(self + 0x11F8 + 0xC60);
                if (val == 8) {
                    void *audio = *(void **)(glob + 0x2D894);
                    *(u32 *)(self + 0x1E80) = 0;
                    StopEvent__6CAudioPv(audio, self + 0x1E84);
                }
            }
        }
        if (*(u32 *)(elem + 0xC5C) == 0) {
            if (elem[0xC60] == 0x12) continue;
        } else {
            if ((u32)elem[0xC60] == fps) {
                *(u32 *)(elem + 0xC58) = 0;
            }
        }
        elem[0xC60]++;
    }
}

// 9. 0x80074E1C (324 bytes) - Ship SE 2D Oriented Box Collision Query
u32 func_80074E1C(void *this_ptr, f32 *box, Vec3F *pt) {
    f32 zero = *(f32 *)0x800F664C; // 0.0f
    f32 flag = box[6]; // 0x18
    if (flag == zero) {
        if (pt->x < box[0]) return 0;
        if (pt->z < box[2]) return 0;
        if (pt->x > box[3]) return 0;
        if (pt->z > box[5]) return 0;
        return 1;
    }
    f32 rx = pt->x - box[0];
    f32 rz = pt->z - box[2];
    f32 f9 = box[8]; // 0x20
    for (u32 i = 0; i < 2; i = (u8)(i + 1)) {
        f32 proj1 = rx * flag + rz * f9;
        if (i == 0) {
            if (proj1 < zero) return 0;
        } else {
            if (proj1 >= zero) return 0;
        }
        f32 proj2 = rx * box[9] + rz * box[11];
        if (i == 0) {
            if (proj2 <= zero) return 0;
        } else {
            if (proj2 > zero) return 0;
        }
        rx -= box[3];
        rz -= box[5];
    }
    return 1;
}

// 10. 0x8006AF90 (336 bytes) - Cabin SE Particle Burst Spawner
void func_8006AF90(void *this_ptr, u32 pIdx) {
    u8 *self = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 fps = *(u8 *)0x800FC963;
    f32 zero = *(f32 *)0x800F5E3C;
    f32 f0_5 = *(f32 *)0x800F5E34;
    f32 f7_0 = *(f32 *)0x800F5E30;
    f32 f1_0 = *(f32 *)0x800F5E38;
    u32 pOffset = pIdx * 0x3FC;
    u8 *player = glob + pIdx * 0xB400 + 0xB820;

    for (u32 i = 0; i < 5; i = (u8)(i + 1)) {
        u32 offset = pOffset + i * 0xCC;
        *(u32 *)(self + 0xCD8 + offset) = 1;
        self[0xCDC + offset] = fps;
        *(f32 *)(self + 0xCE0 + offset) = DUN_frand__Fv() * f7_0;
        *(u32 *)(self + 0xC18 + offset) = *(u32 *)(player + 0);
        *(u32 *)(self + 0xC1C + offset) = *(u32 *)(player + 4);
        *(u32 *)(self + 0xC20 + offset) = *(u32 *)(player + 8);
        *(f32 *)(self + 0xC24 + offset) = DUN_frand__Fv() - f0_5;
        *(f32 *)(self + 0xC28 + offset) = DUN_frand__Fv() * 2.0f + f1_0;
        *(f32 *)(self + 0xC2C + offset) = DUN_frand__Fv() - f0_5;
        *(f32 *)(self + 0xC30 + offset) = zero;
        *(f32 *)(self + 0xC34 + offset) = zero;
        *(f32 *)(self + 0xC38 + offset) = zero;
    }
}

// 11. 0x8007672C (340 bytes) - Skyscraper SE Spawn Element
void func_8007672C(void *this_ptr, Vec3F *arg1, Vec3F *arg2) {
    u8 *self = (u8 *)this_ptr;
    u8 count = self[0x1E7C];
    if (count == 0x18) return;
    if (*(u32 *)(self + 0x1E80) == 0) {
        u8 *glob = *(u8 **)0x801A5B44;
        *(u32 *)(self + 0x1E80) = 1;
        void *audio = *(void **)(glob + 0x2D894);
        u8 buf[0x10];
        StartLevelSound__6CAudioi(buf, audio, 7);
        musunk_FUN_8007c274(self + 0x1E84, buf);
        musunk_FUN_8007c2f0(buf);
    }
    u32 off = self[0x1E7C] * 0xC8;
    *(u32 *)(self + 0xC58 + off) = 1;
    *(u32 *)(self + 0xC64 + off) = *(u32 *)&arg1->x;
    *(u32 *)(self + 0xC68 + off) = *(u32 *)&arg1->y;
    *(u32 *)(self + 0xC6C + off) = *(u32 *)&arg1->z;
    *(u32 *)(self + 0xC70 + off) = *(u32 *)&arg2->x;
    *(u32 *)(self + 0xC74 + off) = *(u32 *)&arg2->y;
    *(u32 *)(self + 0xC78 + off) = *(u32 *)&arg2->z;
    *(u16 *)(self + 0xC7C + off) = *(u16 *)(self + 0xB94);
    *(u32 *)(self + 0xC5C + off) = 0;
    f32 rnd = DUN_frand__Fv();
    f32 f13 = *(f32 *)0x800F6748; // 0.75f
    f32 f0 = *(f32 *)0x800F674C;  // 0.3f
    *(f32 *)(self + 0xC80 + off) = rnd * f13 + f0;
    self[0xC60 + off] = 0;
    self[0x1E7C]++;
}

// 12. 0x80068CF4 (392 bytes) - Beach SE Water Level & Prop Destroyer
void func_80068CF4(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    if (self[0x4668] != 2) return;
    u32 r0 = *(u32 *)(self + 0x3F28);
    f32 tide = *(f32 *)0x800F5C38;
    if (r0 > 0x2D && r0 <= 0x45) {
        f32 f0 = (f32)r0;
        f32 f10 = *(f32 *)0x800F5C48;
        f32 f11 = *(f32 *)0x800F5C4C;
        f32 f12 = *(f32 *)0x800F5C50;
        f32 f13 = *(f32 *)0x800F5C54;
        tide = (f0 - f10) * f11 / f12 + f13;
    } else if (self[0x4668] == 2 && r0 <= 0x2D) {
        tide = *(f32 *)0x800F5C54;
    }
    f32 thresh = *(f32 *)0x800F5C58;
    u8 *glob = *(u8 **)0x801A5B44;
    void *env = *(void **)(glob + 0x2D87C);
    for (u32 i = 0; i < 50; i++) {
        u8 *prop = (u8 *)env + 0x22AC + i * 0x1BB0;
        u8 b = prop[0x1BA7];
        if (b == 2 || b == 3) continue;
        u8 state = prop[0x1BA4];
        if (state > 8) {
            if (state == 0xA || state == 0xB || state == 0xD) continue;
        } else {
            if (state >= 5) continue;
            if (state >= 0 && state <= 1) continue;
        }
        f32 py = *(f32 *)(prop + 0x1B70);
        if (py >= thresh) continue;
        f32 px = *(f32 *)(prop + 0x1B6C);
        if (px <= tide) continue;
        DestroyObject__12CEnvironmentUcUcb(env, (u8)i, 8, false);
    }
}

// 13. 0x800775B4 (440 bytes) - WildWest SE Load and Initialise Data
void LoadAndInitialiseData__11CWildWestSE(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    void *gds = *(u8 **)(glob + 0x1E0);
    self[0x40] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F67DC);
    self[0x41] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F67E4);
    self[0x42] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F67EC);
    self[0x43] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F67F4);
    self[0x44] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F67FC);
    self[0x45] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F6804);
    self[0x48] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F680C);
    self[0x46] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F6814);
    self[0x47] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F681C);
    self[0xC6E] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F6824);
    self[0xC82] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F682C);
    self[0xC96] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F6834);
    self[0xCAA] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F683C);
    self[0xCBE] = (u8)PSR_ReturnGeometryFromID(gds, (const char *)0x800F6844);
    for (u16 i = 0; i < 3; i++) {
        *(u16 *)(self + 0xC54 + i * 2) = 0;
    }
    *(u16 *)(self + 0x4E) = 0;
    APP_LoadBAD__FP7PSR_BADPc(self + 4, (const char *)0x800F684C);
}

// 14. 0x80077D08 (460 bytes) - WildWest SE Tornado Cleanup & Player Release
void func_80077D08(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    self[0xC4] = 0;
    *(u32 *)(self + 0xC8) = 0;
    u8 *glob = *(u8 **)0x801A5B44;
    void *cam = *(void **)(glob + 0x2D878);
    if (self[0xA0] != 0xC7) {
        RemoveControlPoint__7CCameraUc(cam, self[0xA0]);
        self[0xA0] = 0xC7;
    }
    if (self[0xA1] != 0xC7) {
        RemoveControlPoint__7CCameraUc(cam, self[0xA1]);
        self[0xA1] = 0xC7;
    }
    *(s16 *)(self + 0xA2) = -1;
    func_8002AB4C(cam);
    if (*(u32 *)(self + 0xA4) != 0) {
        void *audio = *(void **)(glob + 0x2D894);
        *(u32 *)(self + 0xA4) = 0;
        StopEvent__6CAudioPv(audio, self + 0xAC);
        StopEvent__6CAudioPv(audio, self + 0xB4);
        StopEvent__6CAudioPv(audio, self + 0xBC);
    }
    Vec3F v1, v2;
    v1 = *(Vec3F *)0x800F687C;
    v2 = *(Vec3F *)0x800F6888;
    u8 numPlayers = *(u8 *)(glob + 0x2D874);
    f32 rel_f = *(f32 *)0x800F6894;
    for (u32 p = 0; p < numPlayers; p = (u8)(p + 1)) {
        u8 *player = glob + p * 0xB400 + 0xB8A8;
        if (*(u32 *)player != 0) {
            void *pObj = glob + p * 0xB400 + 0xB820 + 0x520;
            if ((p & 1) != 0) {
                TornadoRelease__7CPlayerP5Vec3Ff(pObj, &v1, rel_f);
            } else {
                TornadoRelease__7CPlayerP5Vec3Ff(pObj, &v2, rel_f);
            }
        }
    }
}

// 15. 0x800773C8 (492 bytes) - Skyscraper SE Falling Debris Transform
void func_800773C8(Vec3F *out, u32 _pad, Vec3F *axis, f32 angle) {
    u8 buf[12];
    memset(buf, 0, 12);
    Vec3F axis_copy = *axis;
    u8 mtx[0x40];
    *(f32 *)(buf + 4) = angle;
    SetRotation__10CRotMatrixG5Vec3Ff(mtx, &axis_copy, *(f32 *)0x800F67CC);
    f32 f8 = *(f32 *)(buf + 4);
    f32 *m = (f32 *)mtx;
    out->x = f8 * m[3];
    out->y = f8 * m[4];
    out->z = f8 * m[5];
}

// 16. 0x8007283C (552 bytes) - Scrap SE Car Crusher Explosion & Shock
void SCRAP_CarCubeDestroyed__FP5Vec3F(Vec3F *pos) {
    u8 *glob = *(u8 **)0x801A5B44;
    void *sfx = *(void **)(glob + 0x2D888);
    CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(sfx, 0x10, pos, *(f32 *)0x800F6424, 0, 0, 0, 0);
    u32 fps = *(u32 *)0x8010C960;
    void *cam = *(void **)(glob + 0x2D878);
    StartShake__7CCamerafUsUc(cam, *(f32 *)0x800F6428, (u16)(fps >> 1), 0xF);

    u8 numPlayers = *(u8 *)(glob + 0x2D874);
    for (u32 p = 0; p < numPlayers; p = (u8)(p + 1)) {
        u8 *player_check = glob + p * 0xB400 + 0xB8A8;
        if (*(u32 *)player_check != 0) {
            void *pObj = glob + p * 0xB400 + 0x10000 - 0x7810;
            Start__12CPlayerShockUc(pObj, 2);
        }
    }

    u8 stack_buf[0x10];
    void *audio = *(void **)(glob + 0x2D894);
    StartLevelSound__6CAudioi(stack_buf, audio, 8);
    musunk_FUN_8007c2f0(stack_buf);

    numPlayers = *(u8 *)(glob + 0x2D874);
    f32 f30 = *(f32 *)0x800F642C; // 0.6f
    f32 f31 = *(f32 *)0x800F6430; // 40.0f
    for (u32 p = 0; p < numPlayers; p = (u8)(p + 1)) {
        u8 *player_check = glob + p * 0xB400 + 0xB8A8;
        if (*(u32 *)player_check == 0) continue;
        u8 *pState = glob + p * 0xB400 + 0x520;
        u32 flags = *(u32 *)(pState + 0x10000 - 0x78D0);
        if ((flags & 0x4000) != 0) continue;
        f32 dx = *(f32 *)(pState + 0x10000 - 0x4D00) - pos->x;
        f32 dy = *(f32 *)(pState + 0x10000 - 0x4CFC) - pos->y;
        f32 dz = *(f32 *)(pState + 0x10000 - 0x4CF8) - pos->z;
        f32 dist = (f32)sqrt(dx * dx + dy * dy + dz * dz);
        f32 force = f31 - dist * f30;
        if (force > *(f32 *)0x800F6434) {
            void *anim = pState + 0x93C;
            KnockedOverByForce__11CPlayerAnimP5Vec3FffbN24(anim, pos, 0.0f, 0.0f, false, false, false);
        }
    }
}


// =============================================================================
// ENVIRONMENT BATCH 8 (16 functions)
// =============================================================================

// Helper declarations for Batch 8
void DectivateAllObjects__12CEnvironment(void *);
void ResetWeakTerrain__12CWeakTerrain(void *);
void ResetFlamers__8CHazardsUc(void *, u8);
void ENV_ResetSurfaces__Fv();
void PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION(void *, void *);
void *CHR_ReturnAnimWithID(void *, u32);
u32 CHR_ReturnNumberOfFrames(void *);
void func_800b6db4(u32);
u32 func_800b6db8();
void func_800b6dc0(void *, u32, u32, u32, u32, u32, u32, u32);
void func_800b6dc4(void *, u32);
void func_800b879c(u32, u32, f32, f32, f32);
void func_8007a82c(void *, u32);
void func_8007a8ac(void *, u32);
void *func_800c6f38(u32);
void func_80079e40(void *);
void func_8007a3d8(void *, void *, void *, void *);
void func_80003918(Vec3F *, void *, Vec3F *);
f32 func_800814ec(f32);
f32 func_800813ec(f32);
void func_800825f8(void *, void *, ...);
void func_8003b8c8(void *, u32, u32, u32, u32);
void func_80077A48(void *this_ptr, u32 flag);
u8 func_80070A6C();
#define func_80070a6c func_80070A6C
void func_8004dfcc(void *sfx, u32 type, void *pos, f32 scale, u8 arg5, void *arg6, u8 arg7, void *arg8);
u32 func_800b8b68(void *, void *);
void PSR_ClipAndAddObjectToRenderListAsProjectedShadowReceiver(void *, void *, void *, u32);
void RenderWeakTerrain__12CWeakTerrain(void *);
void RenderHazards__8CHazards(void *);
void RenderObjects__12CEnvironment(void *);
void RenderObjectsDebugShit__12CEnvironment(void *);

// 1. 0x8002FA08 (588 bytes) - Reset Environment
void Reset__12CEnvironment(void *this_ptr) {
    u8 *env = (u8 *)this_ptr;

    u32 count = *(u32 *)(env + 0x204C);
    u8 *src = *(u8 **)(env + 0x2054);
    for (u32 i = 0; i < count; i = (u8)(i + 1)) {
        *(u32 *)(env + 0x1DA8 + i * 4) = *(u32 *)(src + i * 0x20 + 4);
    }

    count = *(u32 *)(env + 0x2090);
    src = *(u8 **)(env + 0x2098);
    for (u32 i = 0; i < count; i = (u8)(i + 1)) {
        *(u32 *)(env + 0x1EB0 + i * 4) = *(u32 *)(src + i * 0x20 + 4);
    }

    count = *(u32 *)(env + 0x20D4);
    src = *(u8 **)(env + 0x20DC);
    for (u32 i = 0; i < count; i = (u8)(i + 1)) {
        *(u32 *)(env + 0x1F30 + i * 4) = *(u32 *)(src + i * 0x20 + 4);
    }

    count = *(u32 *)(env + 0x2118);
    src = *(u8 **)(env + 0x2120);
    for (u32 i = 0; i < count; i = (u8)(i + 1)) {
        *(u32 *)(env + 0x1FB0 + i * 4) = *(u32 *)(src + i * 0x20 + 4);
    }

    count = *(u32 *)(env + 0x2050);
    src = *(u8 **)(env + 0x205C);
    for (u32 i = 0; i < count; i = (u8)(i + 1)) {
        *(u32 *)(env + 0x1CE0 + i * 4) = *(u32 *)(src + i * 0x20 + 4);
    }

    count = *(u32 *)(env + 0x2094);
    src = *(u8 **)(env + 0x20A0);
    for (u32 i = 0; i < count; i = (u8)(i + 1)) {
        *(u32 *)(env + 0x1E70 + i * 4) = *(u32 *)(src + i * 0x20 + 4);
    }

    count = *(u32 *)(env + 0x20D8);
    src = *(u8 **)(env + 0x20E4);
    for (u32 i = 0; i < count; i = (u8)(i + 1)) {
        *(u32 *)(env + 0x1EF0 + i * 4) = *(u32 *)(src + i * 0x20 + 4);
    }

    count = *(u32 *)(env + 0x211C);
    src = *(u8 **)(env + 0x2128);
    for (u32 i = 0; i < count; i = (u8)(i + 1)) {
        *(u32 *)(env + 0x1F70 + i * 4) = *(u32 *)(src + i * 0x20 + 4);
    }

    *(u32 *)(env + 0x1FF8) = 0;
    *(u32 *)(env + 0x1FFC) = 0;
    DectivateAllObjects__12CEnvironment(env);
    ResetWeakTerrain__12CWeakTerrain(env + 0x16C4);

    u8 *glob = *(u8 **)0x801A5B44;
    u8 *p518 = *(u8 **)(glob + 0x518);
    u8 arena = p518[0x5BD];
    ResetFlamers__8CHazardsUc(env, arena);
    ENV_ResetSurfaces__Fv();
    *(u32 *)(env + 0x1FF4) = 1;
}

// 2. 0x8006C2DC (612 bytes) - Cabin SE Prop State Initializer & Light Setup
void func_8006C2DC(void *this_ptr) {
    u8 *base = (u8 *)0x801A5E18;
    f32 zero = *(f32 *)0x800F5FA8;

    for (u32 i = 0; i < 2; i = (u8)(i + 1)) {
        u8 *sub = (u8 *)0x801A6A08 + i * 0x2C54;
        u8 *prop = base + i * 0x2C54;
        PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION((void *)0x800F5F1C, sub);
        *(u32 *)((u8 *)0x801A699C + i * 0x2C54) = 0;
        *(s16 *)(prop + 0xBAE) = -1;
        *(s16 *)(prop + 0xBA2) = 0;
        *(s16 *)(prop + 0xBA6) = 0;
        prop[0xBA4] = 0xFF;

        for (u32 j = 0; j < 3; j = (u8)(j + 1)) {
            void *anim = CHR_ReturnAnimWithID(sub, j);
            *(u8 *)((u8 *)0x801A8A5C + i * 0x2C54 + j) = (u8)(unsigned long)anim;
            u32 frames = CHR_ReturnNumberOfFrames(sub);
            *(u16 *)((u8 *)0x801A8A60 + i * 0x2C54 + j * 2) = (u16)frames;
        }

        *(f32 *)((u8 *)0x801A8A58 + i * 0x2C54) = zero;
        *(f32 *)(base + 0xB98 + i * 0x2C54) = zero;
        prop[0x2C4F] = 2;
        *(s16 *)(prop + 0xB9C) = 0;
        *(s16 *)(prop + 0xB9E) = 1;
        *(s16 *)(prop + 0xBA0) = 0;
        prop[0x2C50] = 0;
        prop[0x2C4E] = 2;
    }

    u8 stack_buf[96];
    u8 *src = (u8 *)0x800F5F34;
    for (u32 k = 0; k < 96; k++) {
        stack_buf[k] = src[k];
    }

    func_800b6db4(0x100);
    u32 val1 = func_800b6db8();
    u8 *r30 = (u8 *)0x80183344;
    *(u32 *)(r30 + 8) = val1 >> 5;

    u32 val2 = func_800b6db8();
    *(u32 *)(r30 + 0x34) = (val2 + 0x80) >> 5;

    func_800b6dc0((void *)0x801A5E00, 0x80, 0x80, 4, 0, 0, 0, (u32)(unsigned long)stack_buf);
    func_800b6dc0((void *)0x801A5E0C, 0x80, 0x80, 4, 0, 0, 0, (u32)(unsigned long)stack_buf);

    u32 h1 = func_800b6db8();
    func_800b6dc4((void *)0x801A5E00, h1);

    u32 h2 = func_800b6db8();
    func_800b6dc4((void *)0x801A5E0C, h2 + 0x80);

    f32 f1 = *(f32 *)0x800F5FAC;
    f32 f2 = *(f32 *)0x800F5FB0;
    f32 f3 = *(f32 *)0x800F5FB4;
    func_800b879c(0, 0, f1, f2, f3);
}

// 3. 0x8007776C (628 bytes) - WildWest SE Debris & Tornado Trigger
void func_8007776C(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    f32 f1_0 = *(f32 *)0x800F6864;
    *(u32 *)(self + 0xC44) = 0;
    *(f32 *)(self + 0xC50) = f1_0;
    *(u32 *)(self + 0xC3C) = 0;
    *(u32 *)(self + 0xC40) = 0;
    *(f32 *)(self + 0xC48) = f1_0;
    *(f32 *)(self + 0xC4C) = f1_0;

    for (u32 i = 0; i < 4; i = (u8)(i + 1)) {
        *(u32 *)(self + 0x50 + i * 0xC) = 0;
    }

    func_80077A48(self, 0);

    f32 f15 = *(f32 *)0x800F6868;
    f32 f25 = *(f32 *)0x800F686C;
    f32 f30 = *(f32 *)0x800F6870;
    f32 f50 = *(f32 *)0x800F6874;

    for (u32 i = 0; i < 5; i = (u8)(i + 1)) {
        u8 *slot = self + i * 0x14;
        *(f32 *)(self + 0xC60 + i * 0x14) = DUN_frand__Fv() * f15 + f25;
        *(u16 *)(slot + 0xC64) = (u16)DUN_RandomNumber__Fii(0, 0x14);
        *(f32 *)(self + 0xC5C + i * 0x14) = DUN_frand__Fv() * f30 + f50;
        *(u16 *)(slot + 0xC66) = (u16)DUN_RandomNumber__Fii(0, 0x167);
        *(u16 *)(slot + 0xC68) = (u16)DUN_RandomNumber__Fii(0, 0x167);
        *(u16 *)(slot + 0xC6A) = (u16)DUN_RandomNumber__Fii(0, 0x167);
        *(u16 *)(slot + 0xC6C) = (u16)DUN_RandomNumber__Fii(4, 9);
    }

    *(u32 *)(self + 0x80) = 0;
    self[0xC4] = 0;
    *(u32 *)(self + 0xC8) = 1;
    *(u32 *)(self + 0x84) = (u32)DUN_RandomNumber__Fii(0x960, 0xBB8);

    u8 *glob = *(u8 **)0x801A5B44;
    u8 *p4F8 = *(u8 **)(glob + 0x4F8);
    f32 f30_c = *(f32 *)0x800F6870;
    f32 f40_c = *(f32 *)0x800F6878;

    *(s16 *)(self + 0xA2) = -1;
    *(u16 *)(self + 0x4A) = 0;
    *(f32 *)(self + 0x88) = *(f32 *)(p4F8 + 0) - f30_c;
    *(f32 *)(self + 0x8C) = *(f32 *)(p4F8 + 4) + f40_c;
    *(f32 *)(self + 0x90) = *(f32 *)(p4F8 + 8);
    *(f32 *)(self + 0x94) = *(f32 *)(p4F8 + 0xC);
    *(f32 *)(self + 0x98) = *(f32 *)(p4F8 + 0x10) + f40_c;
    self[0xA1] = 0xC7;
    *(f32 *)(self + 0x9C) = *(f32 *)(p4F8 + 0x14) - f30_c;
    *(u16 *)(self + 0xA8) = 0;
    self[0xA0] = 0xC7;
    *(u32 *)(self + 0xA4) = 0;

    u32 n = *(u32 *)(self + 4);
    u8 *p0C = *(u8 **)(self + 0xC);
    for (u32 i = 0; i < n; i = (u8)(i + 1)) {
        *(u32 *)(self + 0x18 + i * 4) = *(u32 *)(p0C + i * 0x20 + 4);
    }

    void *audio = *(void **)(glob + 0x30000 - 0x276C);
    func_8007b9f8(audio, self + 0xAC);
    func_8007b9f8(audio, self + 0xB4);
    func_8007b9f8(audio, self + 0xBC);
}

// 4. 0x8002B3BC (664 bytes) - Camera / Environment Boundary Follower
void func_8002B3BC(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    f32 zero = *(f32 *)0x800F280C;
    f32 half = *(f32 *)0x800F2810;
    f32 sum_x = zero;
    f32 sum_z = zero;

    f32 f11 = *(f32 *)(*(u8 **)(self + 0x1E0));
    f32 f12 = *(f32 *)(*(u8 **)(self + 0x1E4) + 8);
    u8 *ptrs[12];

    for (u32 i = 0; i < 12; i++) {
        u8 *sub = self + i * 0x28;
        if ((sub[0x25] & 2) != 0) {
            u8 b = sub[0x24];
            u8 *target = sub + b * 0xC + 8;
            ptrs[i] = target;
            f32 tx = *(f32 *)target;
            f32 tz = *(f32 *)(target + 8);
            f32 fx = (f11 != zero) ? (tx / f11 - half) : zero;
            f32 fz = (f12 != zero) ? (tz / f12 - half) : zero;
            sum_x += fx;
            sum_z += fz;
        }
    }

    Vec3F v;
    v.x = *(f32 *)(ptrs[0]) - *(f32 *)(ptrs[1]);
    v.y = zero;
    v.z = *(f32 *)(ptrs[0] + 8) - *(f32 *)(ptrs[1] + 8);
    f32 len = func_800037c0(&v);

    f32 f0_6 = *(f32 *)0x800F2814;
    f32 f0_3 = *(f32 *)0x800F2818;
    f32 f_neg0_3 = *(f32 *)0x800F281C;
    f32 f80 = *(f32 *)0x800F2820;
    f32 f4 = *(f32 *)0x800F2824;
    f32 f20 = *(f32 *)0x800F2828;
    f32 f1_25 = *(f32 *)0x800F282C;
    f32 f_neg20 = *(f32 *)0x800F2830;

    if (sum_x > f0_6 && sum_z < f0_3 && sum_z > f_neg0_3 && len > f80) {
        f32 val = (sum_x - f0_6) * f4;
        *(f32 *)(self + 0x208) = val;
        f32 mult = (sum_z >= zero) ? (f0_3 - sum_z) : (sum_z + f0_3);
        val = val * mult * (len - f80);
        *(f32 *)(self + 0x208) = val;
        if (val > f20) {
            *(f32 *)(self + 0x208) = f20;
        }
        *(f32 *)(self + 0x218) = *(f32 *)(self + 0x208) * f1_25;
    } else if (sum_z > f0_6 && sum_x < f0_3 && sum_x > f_neg0_3 && len > f80) {
        f32 val = -(sum_z - f0_6) * f4;
        *(f32 *)(self + 0x208) = val;
        f32 mult = (sum_x >= zero) ? (f0_3 - sum_x) : (sum_x + f0_3);
        val = val * mult * (len - f80);
        *(f32 *)(self + 0x208) = val;
        if (val < f_neg20) {
            *(f32 *)(self + 0x208) = f_neg20;
        }
        *(f32 *)(self + 0x218) = -*(f32 *)(self + 0x208) * f1_25;
    }
}

static inline f32 environment_fmadds(f32 a, f32 b, f32 c) {
    f32 result;
    __asm__ volatile("fmadds %0, %1, %2, %3"
                     : "=f"(result) : "f"(a), "f"(b), "f"(c));
    return result;
}

// 5. 0x80068190 (692 bytes) - Beach SE Mesh Element Rotation & Transform
void func_80068190(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *p1E8 = *(u8 **)(glob + 0x1E8);

    for (u16 i = 0; i < 3; i = (u16)(i + 1)) {
        u8 idx = self[0x4660 + i];
        u32 param = (i == 2) ? 0x60 : 0x50;
        func_8007a82c(p1E8 + idx * 0x9C, param);
    }

    if (self[0x4668] == 2) {
        u32 timer = *(u32 *)(self + 0x3F28);
        if (timer != 0) {
            f32 f11 = environment_fmadds(*(f32 *)(0x800FBC00 + (timer % 360) * 4),
                                          *(f32 *)0x800F5B84, *(f32 *)0x800F5B88);
            f32 delta = (f11 - *(f32 *)(self + 0x3F38)) * *(f32 *)0x800F5B8C;
            *(f32 *)(self + 0x3F38) = f11;
            u16 angle = (u16)(s32)delta;
            u8 b0 = self[0x3F20];
            func_8007a8ac(p1E8 + b0 * 0x9C, angle);
            *(u16 *)(self + 0x3F2C) += angle;

            f32 f11_2 = environment_fmadds(*(f32 *)(0x800FBC00 + (timer % 360) * 4),
                                            *(f32 *)0x800F5B90, *(f32 *)0x800F5B94);
            f32 delta2 = (f11_2 - *(f32 *)(self + 0x3F3C)) * *(f32 *)0x800F5B8C;
            *(f32 *)(self + 0x3F3C) = f11_2;
            u16 angle2 = (u16)(s32)delta2;
            u8 b1 = self[0x3F21];
            func_8007a8ac(p1E8 + b1 * 0x9C, angle2);
            *(u16 *)(self + 0x3F2E) += angle2;
        }
    }

    if (self[0x4668] == 3) {
        u32 timer = *(u32 *)(self + 0x3F28);
        // The original reciprocal multiply reduces timer*180 to a table
        // byte offset of timer*10 (rather than timer modulo 180).
        f32 f0 = environment_fmadds(*(f32 *)(0x800FBC00 + timer * 10),
                                    *(f32 *)0x800F5B98, *(f32 *)0x800F5B9C);
        f32 delta = (f0 - *(f32 *)(self + 0x3F38)) * *(f32 *)0x800F5B8C;
        *(f32 *)(self + 0x3F38) = f0;
        u16 angle = (u16)(s32)delta;
        u8 b0 = self[0x3F20];
        func_8007a8ac(p1E8 + b0 * 0x9C, angle);
        *(u16 *)(self + 0x3F2C) += angle;
    }

    if (self[0x4668] == 0 && *(u32 *)(self + 0x3F28) == 0) {
        *(u16 *)(self + 0x3F30) += 0x376;
        *(u16 *)(self + 0x3F2C) -= 0x376;
        u8 b0 = self[0x3F20];
        func_8007a82c(p1E8 + b0 * 0x9C, *(u16 *)(self + 0x3F2C));
        u8 b1 = self[0x3F21];
        func_8007a82c(p1E8 + b1 * 0x9C, *(u16 *)(self + 0x3F2E));
        *(u16 *)(self + 0x3F2C) = 0;
        *(u16 *)(self + 0x3F2E) = 0;
        f32 zero_f = *(f32 *)0x800F5BA0;
        *(f32 *)(self + 0x3F38) = zero_f;
        *(f32 *)(self + 0x3F3C) = zero_f;
    }
}

// 6. 0x800701D0 (692 bytes) - SE Special Event Class Factory
void *SE_CreateSpecialEventClass__FUc(u8 type) {
    void *obj = 0;
    if (type == 6) {
        obj = func_800c6f38(0x466C);
        *(u32 *)obj = 0x80191558;
        u8 *sub = (u8 *)obj + 0x2728;
        for (u32 i = 0; i < 2; i++) {
            func_80079e40(sub + i * 0xBFC);
        }
        return obj;
    }
    if (type == 1) {
        obj = func_800c6f38(0x17BC);
        u8 *o = (u8 *)obj;
        *(u32 *)(o + 0xE0) = 0;
        *(u32 *)o = 0x80191678;
        *(u32 *)(o + 0xDC) = 0;
        u8 *sub = o + 0xEC;
        for (u32 i = 0; i < 2; i++) {
            func_80079e40(sub + i * 0xB68);
        }
        return obj;
    }
    if (type == 3) {
        obj = func_800c6f38(0x93B0);
        *(u32 *)obj = 0x801918B8;
        return obj;
    }
    if (type == 2) {
        obj = func_800c6f38(0xC38);
        u8 *o = (u8 *)obj;
        *(u32 *)o = 0x80191858;
        func_80079e40(o + 0x6C);
        *(u32 *)(o + 0xBD0) = 0;
        *(u32 *)(o + 0xBCC) = 0;
        return obj;
    }
    if (type == 4) {
        obj = func_800c6f38(0x1C18);
        u8 *o = (u8 *)obj;
        *(u32 *)(o + 0xC14) = 0;
        *(u32 *)o = 0x80191618;
        *(u32 *)(o + 0xC10) = 0;
        return obj;
    }
    if (type == 5) {
        obj = func_800c6f38(0x3454);
        u8 *o = (u8 *)obj;
        *(u32 *)(o + 0x3438) = 0;
        *(u32 *)o = 0x80191498;
        *(u32 *)(o + 0x3294) = 0;
        *(u32 *)(o + 0x3298) = 0;
        *(u32 *)(o + 0x3434) = 0;
        return obj;
    }
    if (type == 0) {
        obj = func_800c6f38(0xE0);
        u8 *o = (u8 *)obj;
        *(u32 *)(o + 0xC4) = 0;
        *(u32 *)o = 0x80191738;
        *(u32 *)(o + 0xC0) = 0;
        return obj;
    }
    if (type == 9) {
        obj = func_800c6f38(0xCC0);
        u8 *o = (u8 *)obj;
        *(u32 *)(o + 0xC0) = 0;
        *(u32 *)(o + 0xAC) = 0;
        *(u32 *)(o + 0xB0) = 0;
        *(u32 *)(o + 0xB4) = 0;
        *(u32 *)(o + 0xB8) = 0;
        *(u32 *)(o + 0xBC) = 0;
        *(u32 *)o = 0x80191978;
        func_80079e40(o + 0xCC);
        return obj;
    }
    if (type == 7) {
        obj = func_800c6f38(0x1EAC);
        u8 *o = (u8 *)obj;
        *(u32 *)o = 0x80191918;
        func_80079e40(o + 0x18);
        *(u32 *)(o + 0x1E88) = 0;
        *(u32 *)(o + 0x1E84) = 0;
        return obj;
    }
    if (type == 0xB) {
        obj = func_800c6f38(0xF58);
        u8 *o = (u8 *)obj;
        *(u32 *)(o + 0x178) = 0;
        *(u32 *)o = 0x801917F8;
        *(u32 *)(o + 0x16C) = 0;
        *(u32 *)(o + 0x170) = 0;
        *(u32 *)(o + 0x174) = 0;
        return obj;
    }
    if (type == 0xA) {
        obj = func_800c6f38(0x38);
        *(u32 *)obj = 0x801915B8;
        return obj;
    }
    if (type == 0xC) {
        obj = func_800c6f38(0x84);
        *(u32 *)obj = 0x801916D8;
        return obj;
    }
    if (type == 8) {
        obj = func_800c6f38(0x74);
        *(u32 *)obj = 0x80191798;
        return obj;
    }
    return 0;
}

// 7. 0x80077A48 (704 bytes) - WildWest SE Debris Spawner & Audio Update
void func_80077A48(void *this_ptr, u32 flag) {
    u8 *self = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 *p1E8 = *(u8 **)(glob + 0x1E8);

    if (flag != 0) {
        for (u16 i = 0; i < 3; i = (u16)(i + 1)) {
            u16 val = *(u16 *)(self + 0xC54 + i * 2);
            if ((i == 0 && val == 0xE000) || (i != 0 && val == 0xF000)) {
                u8 b = self[0x40 + i];
                u8 stack_obj[64];
                func_800b1b00(p1E8 + b * 0x9C, stack_obj, 4);
                while (func_800b1ec4(stack_obj) != 0) {
                    u32 count = *(u32 *)(stack_obj + 0x34);
                    u16 *pMesh = *(u16 **)(stack_obj + 0x38);
                    u16 sub = *(u16 *)(self + 0xC54 + i * 2) >> 1;
                    for (u16 j = 0; j < count; j = (u16)(j + 1)) {
                        pMesh[j * 2] -= sub;
                    }
                }
                *(u16 *)(self + 0xC54 + i * 2) = 0;
            }
        }

        if (*(u16 *)(self + 0x4E) == 0x3000) {
            u8 b = self[0x48];
            u8 stack_obj[64];
            func_800b1b00(p1E8 + b * 0x9C, stack_obj, 4);
            while (func_800b1ec4(stack_obj) != 0) {
                u32 count = *(u32 *)(stack_obj + 0x34);
                u16 *pMesh = *(u16 **)(stack_obj + 0x38);
                u16 sub = *(u16 *)(self + 0x4E) >> 1;
                for (u16 j = 0; j < count; j = (u16)(j + 1)) {
                    pMesh[j * 2] -= sub;
                }
            }
            *(u16 *)(self + 0x4E) = 0;
        }
    } else {
        for (u16 i = 0; i < 3; i = (u16)(i + 1)) {
            u8 b = self[0x40 + i];
            u8 stack_obj[64];
            func_800b1b00(p1E8 + b * 0x9C, stack_obj, 4);
            while (func_800b1ec4(stack_obj) != 0) {
                u32 count = *(u32 *)(stack_obj + 0x34);
                u16 *pMesh = *(u16 **)(stack_obj + 0x38);
                u16 sub = *(u16 *)(self + 0xC54 + i * 2) >> 1;
                for (u16 j = 0; j < count; j = (u16)(j + 1)) {
                    pMesh[j * 2] -= sub;
                }
            }
            *(u16 *)(self + 0xC54 + i * 2) = 0;
        }

        u8 b = self[0x48];
        u8 stack_obj[64];
        func_800b1b00(p1E8 + b * 0x9C, stack_obj, 4);
        while (func_800b1ec4(stack_obj) != 0) {
            u32 count = *(u32 *)(stack_obj + 0x34);
            u16 *pMesh = *(u16 **)(stack_obj + 0x38);
            u16 sub = *(u16 *)(self + 0x4E) >> 1;
            for (u16 j = 0; j < count; j = (u16)(j + 1)) {
                pMesh[j * 2] -= sub;
            }
        }
        *(u16 *)(self + 0x4E) = 0;
    }
}

// 8. 0x80072570 (716 bytes) - Market SE Debris Physics & Shockwave Spawner
void func_80072570(void *this_ptr, void *pos_ptr) {
    u8 *self = (u8 *)this_ptr;
    if (self[0xF54] != 0 || *(u32 *)(self + 0x10) != 0) return;

    self[0xF54] = 2;
    *(u32 *)(self + 4) = 0;

    f32 f80 = *(f32 *)0x800F6400;
    u8 *pos = (u8 *)pos_ptr;
    for (u16 i = 0; i < 20; i = (u16)(i + 1)) {
        u8 *slot = self + 0x44 + i * 0xC;
        *(u32 *)(slot + 0) = *(u32 *)(pos + 0);
        *(u32 *)(slot + 4) = *(u32 *)(pos + 4);
        *(u32 *)(slot + 8) = *(u32 *)(pos + 8);
        *(f32 *)(slot + 4) += f80;
    }

    self[0x134] = 0;
    *(f32 *)(self + 0x1C) = *(f32 *)0x800F6404;

    *(u32 *)(self + 0x20) = *(u32 *)(pos + 0);
    *(u32 *)(self + 0x24) = *(u32 *)(pos + 4);
    *(u32 *)(self + 0x28) = *(u32 *)(pos + 8);
    *(f32 *)(self + 0x24) += f80;

    f32 zero = *(f32 *)0x800F6408;
    *(f32 *)(self + 0x38) = zero;
    *(f32 *)(self + 0x3C) = zero;
    *(f32 *)(self + 0x40) = zero;
    *(f32 *)(self + 0x2C) = zero;
    *(f32 *)(self + 0x30) = zero;
    *(f32 *)(self + 0x34) = zero;

    f32 f6 = *(f32 *)0x800F640C;
    f32 f12 = *(f32 *)0x800F6410;

    for (u16 i = 0; i < 75; i = (u16)(i + 1)) {
        u8 *slot = self + 0x194 + i * 0x2C;
        *(f32 *)(slot + 0x24) = DUN_frand__Fv() * f6 + f6;
        slot[0x28] = func_80070A6C();
        slot[0x29] = 1;
        *(u32 *)(slot + 0) = *(u32 *)(pos + 0);
        *(u32 *)(slot + 4) = *(u32 *)(pos + 4);
        *(u32 *)(slot + 8) = *(u32 *)(pos + 8);
        *(f32 *)(slot + 0xC) = zero;
        *(f32 *)(slot + 0x10) = zero;
        *(f32 *)(slot + 0x14) = zero;
        *(f32 *)(slot + 0x18) = DUN_frand__Fv() * f12 - f6;
        *(f32 *)(slot + 0x1C) = DUN_frand__Fv() * f12 - f6;
        *(f32 *)(slot + 0x20) = DUN_frand__Fv() * f12 - f6;
    }

    u8 *glob = *(u8 **)0x801A5B44;
    void *sfx = *(void **)(glob + 0x30000 - 0x2778);
    func_8004dfcc(sfx, 0x1E, 0, zero, 0, 0, 0, 0);

    *(u32 *)(self + 0x164) = 1;
    void *audio = *(void **)(glob + 0x30000 - 0x276C);
    u8 audio_buf[16];
    StartLevelSound__6CAudioi(audio_buf, audio, 2);
    musunk_FUN_8007c274(self + 0x174, audio_buf);
    u8 stack_buf[16];
    musunk_FUN_8007c2f0(stack_buf);

    if (self[0x160] == 0xC7) {
        void *cam = *(void **)(glob + 0x30000 - 0x2788);
        self[0x160] = AddControlPoint__7CCameraP5Vec3FT1b(cam, (void *)(self + 0x148), (void *)(self + 0x148), true, false);
    }
    if (self[0x161] == 0xC7) {
        void *cam = *(void **)(glob + 0x30000 - 0x2788);
        self[0x161] = AddControlPoint__7CCameraP5Vec3FT1b(cam, (void *)(self + 0x154), (void *)(self + 0x154), true, false);
    }
}

// 9. 0x8002FFF8 (732 bytes) - Environment Render Subsystem
void Render__12CEnvironment(void *this_ptr) {
    u8 *env = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    u8 numPlayers = *(u8 *)(glob + 0x30000 - 0x278C);

    u8 *ptrs[8];
    Vec3F mins[8];
    Vec3F maxs[8];

    u32 activeCount = 0;
    for (u32 p = 0; p < numPlayers; p = (u8)(p + 1)) {
        u8 *player = glob + 0x520 + p * 0xB400;
        if (*(u32 *)(player + 0x610) != 0) {
            ptrs[activeCount] = player + 0x4F0;
            mins[activeCount] = *(Vec3F *)(player + 0x614);
            maxs[activeCount] = *(Vec3F *)(player + 0x620);
            activeCount = (u8)(activeCount + 1);
        }
    }

    u32 objCount = *(u32 *)(env + 0x201C);
    u8 *objArr = *(u8 **)(env + 0x2024);
    for (u32 i = 0; i < objCount; i++) {
        u8 *obj = objArr + i * 0x9C;
        if (func_800b8b68(env + 0x201C, obj) != 0) {
            u8 *sub = *(u8 **)obj;
            f32 scale = *(f32 *)(sub + 0x2C);
            Vec3F oMin, oMax;
            oMin.x = *(f32 *)(sub + 0) * scale + *(f32 *)(obj + 0x40);
            oMin.y = *(f32 *)(sub + 4) * scale + *(f32 *)(obj + 0x44);
            oMin.z = *(f32 *)(sub + 8) * scale + *(f32 *)(obj + 0x48);
            oMax.x = *(f32 *)(sub + 0x10) * scale + *(f32 *)(obj + 0x40);
            oMax.y = *(f32 *)(sub + 0x14) * scale + *(f32 *)(obj + 0x44);
            oMax.z = *(f32 *)(sub + 0x18) * scale + *(f32 *)(obj + 0x48);

            if (*(u32 *)(glob + 0x30000 - 0x2734) != 0) {
                for (u32 j = 0; j < activeCount; j = (u8)(j + 1)) {
                    if (mins[j].x < oMax.x && mins[j].y < oMax.y && mins[j].z < oMax.z &&
                        maxs[j].x > oMin.x && maxs[j].y > oMin.y && maxs[j].z > oMin.z) {
                        PSR_ClipAndAddObjectToRenderListAsProjectedShadowReceiver(env + 0x201C, obj, ptrs[j], 1);
                    }
                }
            }
        }
    }

    RenderWeakTerrain__12CWeakTerrain(env + 0x16C4);
    RenderHazards__8CHazards(env);
    RenderObjects__12CEnvironment(env);
    RenderObjectsDebugShit__12CEnvironment(env);
}

// 10. 0x80068A18 (732 bytes) - Beach SE Crab & Water Simulation
void func_80068A18(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    double d_magic1 = *(double *)0x800F5C10;
    double d_magic2 = *(double *)0x800F5C20;
    f32 f23_5 = *(f32 *)0x800F5C18;
    f32 f0_25 = *(f32 *)0x800F5C1C;
    f32 animation_rate = *(f32 *)0x800F5C28;
    f32 f16_5 = *(f32 *)0x800F5C30;
    f32 zero = *(f32 *)0x800F5C2C;

    for (u32 i = 0; i < 2; i = (u8)(i + 1)) {
        u8 *crab = self + i * 0xBFC;
        u8 state = crab[0x3280];
        if (state == 1) {
            u8 *p = self + 0x2728 + i * 0xBFC;
            func_8007a3d8(p, p + 0xB54, p + 0xB3C, p + 0xB48);
            u8 *sub = *(u8 **)(crab + 0x2728);
            f32 limit = (f32)((s32)(sub[0x2D0] - 3));
            f32 val = *(f32 *)(crab + 0x327C);
            if (val > limit) {
                crab[0x3280] = 3;
            } else {
                *(f32 *)(crab + 0x3270) = -*(f32 *)(crab + 0x3270);
                *(f32 *)(crab + 0x3274) = -*(f32 *)(crab + 0x3274);
                *(f32 *)(crab + 0x3278) = -*(f32 *)(crab + 0x3278);
                f32 v = *(f32 *)(crab + 0x3284);
                if (v < f23_5) {
                    *(f32 *)(crab + 0x3284) = v + f0_25;
                }
            }
        } else if (state == 2) {
            s16 step = *(s16 *)(self + 0x2722);
            // The routine advances by its 30 Hz animation rate divided by
            // the game's u8FramesPerSecond value (normally 60).
            f32 frame_count = (f32)*(u32 *)0x800FC960;
            f32 f11 = *(f32 *)(self + 0x2724) + animation_rate / frame_count;
            *(f32 *)(self + 0x2724) = f11;
            s32 idx = (s32)f11;
            *(f32 *)(self + 0x2060) = f11 - (f32)idx;
            s32 mod1 = idx % (s32)step;
            *(s16 *)(self + 0x2064) = (s16)mod1;
            *(s16 *)(self + 0x2066) = (s16)((mod1 + 1) % (s32)step);
            if (f11 < (f32)(step - 1)) {
                // continues
            } else {
                *(f32 *)(self + 0x2724) = zero;
                *(s16 *)(self + 0x2066) = 1;
                *(f32 *)(self + 0x2060) = zero;
                *(s16 *)(self + 0x2064) = 0;
                *(s16 *)(self + 0x2068) = 0;
                crab[0x3280] = 0;
            }
        } else if (state == 3) {
            f32 v = *(f32 *)(crab + 0x3284);
            if (v <= f16_5) {
                crab[0x3280] = 0;
            } else {
                *(f32 *)(crab + 0x3284) = v - f0_25;
                u8 *p = self + 0x2728 + i * 0xBFC;
                func_8007a3d8(p, p + 0xB54, p + 0xB3C, p + 0xB48);
                *(f32 *)(crab + 0x3270) = -*(f32 *)(crab + 0x3270);
                *(f32 *)(crab + 0x3274) = -*(f32 *)(crab + 0x3274);
                *(f32 *)(crab + 0x3278) = -*(f32 *)(crab + 0x3278);
            }
        }
    }
}

// 11. 0x8002A3B0 (760 bytes) - Camera Spline / View Interpolator
u32 func_8002A3B0(void *this_ptr, u32 cp_idx) {
    u8 *self = (u8 *)this_ptr;
    u8 *cp = self + cp_idx * 0x28;
    u8 *glob = *(u8 **)0x801A5B44;

    Vec3F screen_pos;
    Vec3F world_pos = *(Vec3F *)(cp + 8);
    func_80003918(&screen_pos, glob + 0x270, &world_pos);

    Vec3F diff;
    diff.x = *(f32 *)(self + 0x2F8) - *(f32 *)(cp + 8);
    diff.y = *(f32 *)(self + 0x2FC) - *(f32 *)(cp + 0xC);
    diff.z = *(f32 *)(self + 0x300) - *(f32 *)(cp + 0x10);
    f32 len = func_800037c0(&diff);

    f32 f11 = len / *(f32 *)0x800F2710;
    if (f11 > *(f32 *)0x800F2714) f11 = *(f32 *)0x800F2714;

    f32 f1 = len / *(f32 *)0x800F2718;
    if (f1 > *(f32 *)0x800F271C) f1 = *(f32 *)0x800F271C;

    f32 f6 = f11 + *(f32 *)0x800F2720;
    f32 f8 = f11 + *(f32 *)0x800F271C;
    f32 f5 = f1 + *(f32 *)0x800F2724;
    f32 f7 = f1 + *(f32 *)0x800F2728;
    f32 f4 = *(f32 *)0x800F272C;
    f32 f9 = *(f32 *)0x800F2714;

    if ((cp[0x25] & 4) != 0 && *(s16 *)(self + 0x20C) == 0) {
        f32 f2048 = *(f32 *)0x800F2730;
        if (screen_pos.y > (f9 + f2048)) {
            f32 d = screen_pos.y - (f9 + f2048);
            *(f32 *)(self + 0x210) -= d / *(f32 *)0x800F40F0;
            if (*(f32 *)(self + 0x210) < -*(f32 *)0x800F40F4) {
                *(f32 *)(self + 0x210) = -*(f32 *)0x800F40F4;
            }
        }
        if (screen_pos.y < (f2048 - f9)) {
            f32 d = (f2048 - f9) - screen_pos.y;
            *(f32 *)(self + 0x210) += d / *(f32 *)0x800F40F0;
            if (*(f32 *)(self + 0x210) > *(f32 *)0x800F40F4) {
                *(f32 *)(self + 0x210) = *(f32 *)0x800F40F4;
            }
        }
        if (screen_pos.x > (f4 + f2048)) {
            f32 d = screen_pos.x - (f4 + f2048);
            *(f32 *)(self + 0x214) -= d / *(f32 *)0x800F40F8;
            if (*(f32 *)(self + 0x214) < -*(f32 *)0x800F40FC) {
                *(f32 *)(self + 0x214) = -*(f32 *)0x800F40FC;
            }
        }
        if (screen_pos.x < (f2048 - f4)) {
            f32 d = (f2048 - f4) - screen_pos.x;
            *(f32 *)(self + 0x214) += d / *(f32 *)0x800F40F8;
            if (*(f32 *)(self + 0x214) > *(f32 *)0x800F40FC) {
                *(f32 *)(self + 0x214) = *(f32 *)0x800F40FC;
            }
        }
    }

    f32 f2048 = *(f32 *)0x800F2730;
    f32 f20 = *(f32 *)0x800F2734;

    if (screen_pos.x > (f2048 - f8) && screen_pos.x < (f2048 + f8) &&
        screen_pos.y > (f2048 - f7 + f20) && screen_pos.y < (f2048 + f7)) {
        return 0;
    }

    if (screen_pos.x < (f2048 - f6) || screen_pos.x > (f2048 + f6) ||
        screen_pos.y < (f2048 - f5 + f20) || screen_pos.y > (f2048 + f5)) {
        return 2;
    }

    return 1;
}

// 12. 0x8002A7C8 (824 bytes) - Camera / Environment Collision Sphere Generator
void func_8002A7C8(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    if (self[0x240] == 0) return;

    u32 fps = *(u32 *)0x800FC960;
    s32 step = (fps <= 30) ? 2 : 1;

    s16 r0 = *(u16 *)(self + 0x234);
    s16 r10 = *(s16 *)(self + 0x236);
    s16 r5 = (s16)(r0 / 3);

    f32 f29;
    if (r10 < r5) {
        f29 = ((f32)r10 / (f32)r5) * (f32)self[0x238];
    } else if (r10 > (r0 - r5)) {
        f29 = ((f32)(r0 - r10) / (f32)r5) * (f32)self[0x238];
    } else {
        f29 = (f32)self[0x238];
    }

    if ((r0 - r10) > (r5 / 2)) {
        f29 *= *(f32 *)0x800F2758; // 0.25f
        f32 r1 = DUN_frand__Fv();
        f32 c = *(f32 *)(self + 0x23C) + (r1 * *(f32 *)0x800F275C - *(f32 *)0x800F2760);
        if (c > *(f32 *)0x800F2764) c = *(f32 *)0x800F2764;
        if (c < *(f32 *)0x800F2768) c = *(f32 *)0x800F2768;
        *(f32 *)(self + 0x23C) = c;
        f29 *= c;

        f32 r2 = DUN_frand__Fv();
        f32 a = *(f32 *)(self + 0x228) + (r2 * *(f32 *)0x800F275C - *(f32 *)0x800F2760);
        if (a > *(f32 *)(self + 0x230)) a = *(f32 *)(self + 0x230);
        if (a < *(f32 *)(self + 0x22C)) a = *(f32 *)(self + 0x22C);
        *(f32 *)(self + 0x228) = a;

        f32 ang = (f32)(*(s16 *)(self + 0x236)) * a;
        f32 sin_val = func_800814ec(ang);
        f32 cos_val = func_800813ec(ang);
        f32 half = *(f32 *)0x800F276C; // 0.5f

        *(f32 *)(self + 0x1F0) += (cos_val * half) * f29;
        *(f32 *)(self + 0x1E8) += (sin_val * half) * f29;
        *(f32 *)(self + 0x1EC) += sin_val * f29;
    } else {
        f32 damp = *(f32 *)0x800F2770; // 0.9f
        *(f32 *)(self + 0x1E8) *= damp;
        *(f32 *)(self + 0x1EC) *= damp;
        *(f32 *)(self + 0x1F0) *= damp;
    }

    s16 next = (s16)(*(s16 *)(self + 0x236) + step);
    *(s16 *)(self + 0x236) = next;
    if (next >= *(s16 *)(self + 0x234)) {
        self[0x240] = 0;
        f32 zero = *(f32 *)0x800F2774;
        *(f32 *)(self + 0x1F0) = zero;
        *(f32 *)(self + 0x1E8) = zero;
        *(f32 *)(self + 0x1EC) = zero;
    }
}

// 13. 0x8002AB78 (836 bytes) - Camera Orbit Matrix & Angle Clamping
void func_8002AB78(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    f32 f60 = *(f32 *)0x800F27A0;
    f32 f1_29 = *(f32 *)0x800F2794;
    f32 f360 = *(f32 *)0x800F27A4;
    f32 f1 = *(f32 *)0x800F27A8;
    f32 f180 = *(f32 *)0x800F27AC;
    f32 pi = *(f32 *)0x800F27B0;
    f32 f5 = *(f32 *)0x800F27B4;

    u32 fps = *(u32 *)0x800FC960;
    f32 fps_f = (f32)fps;
    f32 dt = f60 / fps_f;
    f32 speed = *(f32 *)(self + 0x264) * f1_29 * dt;

    if (self[0x2A8] == 0) return;

    f32 yaw = *(f32 *)(self + 0x25C) + speed;
    *(f32 *)(self + 0x25C) = yaw;
    if (yaw > f360) {
        *(f32 *)(self + 0x25C) = yaw - f360;
    }

    u8 matrix[64];
    func_80082874(matrix, 0, 0x40);

    f32 pitch = *(f32 *)(self + 0x258);
    *(f32 *)(matrix + 0x34) = -pitch;
    *(f32 *)(matrix + 0x3C) = f1;
    *(f32 *)(matrix + 0x00) = f1;
    *(f32 *)(matrix + 0x14) = f1;
    *(f32 *)(matrix + 0x28) = f1;

    for (u32 i = 0; i < 64; i++) {
        self[0x268 + i] = matrix[i];
    }

    f32 cur_yaw = *(f32 *)(self + 0x25C);
    f32 sin_val = func_800813ec(cur_yaw / f180 * pi) * f5;
    *(f32 *)(self + 0x260) = sin_val;

    f32 cos_rot = func_800814ec(sin_val / f180 * pi);
    f32 sin_rot = func_800813ec(*(f32 *)(self + 0x260) / f180 * pi);

    Vec3F v_const = *(Vec3F *)0x800F2788;
    *(Vec3F *)matrix = v_const;

    f32 f_one = *(f32 *)0x800F27A8;
    f32 f0 = f_one - sin_rot;
    f32 f13 = *(f32 *)(matrix + 0);
    f32 f5_m = *(f32 *)(matrix + 4);
    f32 f12 = *(f32 *)(matrix + 8);

    f32 f10 = f5_m * f5_m;
    f32 f11 = f13 * f13;
    f32 f26 = f12 * f12;

    f32 f27 = cos_rot * f13;
    f32 f25 = f11 + f10;
    f32 f28 = f0 * f5_m;
    f32 f1_m = cos_rot * f12;
    f32 f13_m = f0 * f13;
    f28 = f28 * f12;
    f11 = f11 + f26;
    f10 = f10 + f26;
    f12 = f13_m * f12;
    f32 f29 = cos_rot * f5_m;
    f10 = f0 * f10;
    f11 = f0 * f11;
    f13_m = f13_m * f5_m;

    *(f32 *)(self + 0x278) = *(f32 *)(self + 0x278) - f1_m + f13_m;
    *(f32 *)(self + 0x288) = *(f32 *)(self + 0x288) + f29 + f12;
    *(f32 *)(self + 0x28C) = *(f32 *)(self + 0x28C) - f27 + f28;
    *(f32 *)(self + 0x26C) = *(f32 *)(self + 0x26C) + f1_m + f13_m;
    *(f32 *)(self + 0x270) = *(f32 *)(self + 0x270) - f29 + f12;
    *(f32 *)(self + 0x280) = *(f32 *)(self + 0x280) + f27 + f28;

    f0 = f0 * f25;
    *(f32 *)(self + 0x268) -= f10;
    *(f32 *)(self + 0x27C) -= f11;
    *(f32 *)(self + 0x290) -= f0;
}

// 14. 0x8006E1BC (920 bytes) - Kitchen SE Load and Initialise Data
void LoadAndInitialiseData__10CKitchenSE(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;
    void *gds = glob + 0x1E0;

    self[0x10] = (u8)(unsigned long)PSR_ReturnGeometryFromID(gds, (const char *)0x800F60C4);
    self[0x11] = (u8)(unsigned long)PSR_ReturnGeometryFromID(gds, (const char *)0x800F60CC);
    self[0x12] = (u8)(unsigned long)PSR_ReturnGeometryFromID(gds, (const char *)0x800F60D4);
    self[0x13] = (u8)(unsigned long)PSR_ReturnGeometryFromID(gds, (const char *)0x800F60DC);
    self[0x14] = (u8)(unsigned long)PSR_ReturnGeometryFromID(gds, (const char *)0x800F60E4);
    self[0x15] = (u8)(unsigned long)PSR_ReturnGeometryFromID(gds, (const char *)0x800F60EC);

    u8 *p1E8 = *(u8 **)(glob + 0x1E8);
    for (u32 i = 0; i < 3; i = (u8)(i + 1)) {
        u8 idx = self[0x13 + i];
        *(u32 *)(self + 0x1C + i * 4) = (u32)(unsigned long)(p1E8 + idx * 0x9C);
    }

    self[0x18] = (u8)(unsigned long)PSR_ReturnGeometryFromID(gds, (const char *)0x800F60F4);
    self[0x16] = (u8)(unsigned long)PSR_ReturnGeometryFromID(gds, (const char *)0x800F60FC);
    self[0x17] = (u8)(unsigned long)PSR_ReturnGeometryFromID(gds, (const char *)0x800F6104);

    for (u32 i = 0; i < 4; i = (u8)(i + 1)) {
        *(u16 *)(self + 0xD2 + i * 2) = 0;
    }
    *(u16 *)(self + 0xDA) = 0;

    u8 stack_buf1[64];
    u8 stack_buf2[64];
    u8 *src1 = (u8 *)0x800F610C;
    for (u32 i = 0; i < 64; i++) stack_buf1[i] = src1[i];
    u8 *src2 = (u8 *)0x800F614C;
    for (u32 i = 0; i < 64; i++) stack_buf2[i] = src2[i];

    for (u32 i = 0; i < 64; i++) {
        self[0x28 + i] = stack_buf1[i];
        self[0x68 + i] = stack_buf2[i];
    }

    void *r3 = *(void **)(glob + 0x30000 - 0x2784);
    u32 id = (u32)(unsigned long)PSR_ReturnGeometryFromID((u8 *)r3 + 0x2060, (const char *)0x800F618C);
    u8 *pObj = *(u8 **)((u8 *)r3 + 0x2068) + (id & 0xFF) * 0x9C;
    *(f32 *)(self + 0xA8) = *(f32 *)(pObj + 0x40);
    *(f32 *)(self + 0xAC) = *(f32 *)(pObj + 0x44);
    *(f32 *)(self + 0xB0) = *(f32 *)(pObj + 0x48);
    *(u32 *)(self + 0xBC) = 0;
    *(u32 *)(self + 0xB4) = 1;
}

// 15. 0x80068674 (932 bytes) - Beach SE Special FX & Player Interaction
void func_80068674(void *this_ptr) {
    u8 *self = (u8 *)this_ptr;
    u8 *glob = *(u8 **)0x801A5B44;

    if (self[0x4668] == 2) {
        u32 timer = *(u32 *)(self + 0x3F28);
        for (u32 i = 0; i < 8; i = (u8)(i + 1)) {
            if (timer == i * 2 + 0x3C) {
                u8 stack_buf[16];
                func_800825f8(stack_buf, (void *)0x800F5BCC, i + 1);
                void *sfx = *(void **)(glob + 0x30000 - 0x2778);
                func_8004dfcc(sfx, 0x13, 0, *(f32 *)0x800F5C04, 0, 0, 0, stack_buf);
                func_800825f8(stack_buf, (void *)0x800F5BD4, i + 1);
                f32 f1 = *(f32 *)(0x8017B1D4 + (i + 2) * 4);
                func_8004dfcc(sfx, 0x23, (Vec3F *)(self + 0x4600 + i * 0xC), f1, self[0x3F2B], 0, 0x32, stack_buf);
            }
        }

        for (u32 i = 0; i < 3; i = (u8)(i + 1)) {
            if (timer == i * 2 + 0x3C) {
                u8 stack_buf[16];
                func_800825f8(stack_buf, (void *)0x800F5BDC, i + 1);
                void *sfx = *(void **)(glob + 0x30000 - 0x2778);
                func_8004dfcc(sfx, 0x13, 0, *(f32 *)0x800F5C04, 0, 0, 1, stack_buf);
            }
        }

        if (timer == 0x3C) {
            void *sfx = *(void **)(glob + 0x30000 - 0x2778);
            func_8004dfcc(sfx, 0x13, 0, *(f32 *)0x800F5C04, 0, 0, 0, (void *)0x800F5BE4);
            f32 f1 = *(f32 *)0x8017B1D4;
            func_8004dfcc(sfx, 0x23, (Vec3F *)(self + 0x45E8), f1, self[0x3F2B], 0, 5, (void *)0x800F5BEC);
        }

        if (timer == 0x2E) {
            void *sfx = *(void **)(glob + 0x30000 - 0x2778);
            func_8004dfcc(sfx, 0x13, 0, *(f32 *)0x800F5C04, 0, 0, 0, (void *)0x800F5BF4);
            f32 f1 = *(f32 *)0x8017B1D8;
            func_8004dfcc(sfx, 0x23, (Vec3F *)(self + 0x45F4), f1, self[0x3F2B], 0, 5, (void *)0x800F5BFC);
        }
    }

    u8 numPlayers = *(u8 *)(glob + 0x30000 - 0x278C);
    f32 f2 = *(f32 *)0x800F5C08;
    f32 f0_c = *(f32 *)0x800F5C04;

    for (u32 p = 0; p < numPlayers; p = (u8)(p + 1)) {
        u8 *player = glob + p * 0xB400;
        Vec3F pos = *(Vec3F *)(player + 0x10000 - 0x7408);
        pos.y = *(f32 *)(self + 0x4664) + f2;
        u8 animState = player[0x10000 - 0x73A0];
        u32 timer = *(u32 *)(self + 0x3F28);

        if (animState == 0x38 && timer == (timer / 30) * 30) {
            void *sfx = *(void **)(glob + 0x30000 - 0x2778);
            func_8004dfcc(sfx, 0x1C, &pos, f0_c, (u8)p, 0, 0, 0);
        }

        if (animState == 0x39 && timer == (timer / 20) * 20) {
            void *sfx = *(void **)(glob + 0x30000 - 0x2778);
            func_8004dfcc(sfx, 0x1C, &pos, f0_c, (u8)p, 0, 0, 0);
        }
    }
}

// 16. 0x8006E96C (956 bytes) - Kitchen Level Specific Collision Sphere Test
u32 TestLevelSpecificCollision__10CKitchenSEP10COL_SPHEREP5Vec3F(void *this_ptr, void *sphere, Vec3F *dir) {
    u8 *self = (u8 *)this_ptr;
    u8 *sph = (u8 *)sphere;

    if (self[8] == 4) {
        Vec3F center = *(Vec3F *)(sph + 8);
        center.x += dir->x;
        center.y += dir->y;
        center.z += dir->z;

        if (center.x > *(f32 *)0x800F6194 &&
            center.x < *(double *)0x800F6198 &&
            center.z < *(double *)0x800F61A0) {
            u8 *glob = *(u8 **)0x801A5B44;
            u32 pIdx = (u32)sph[0] - 1;
            u8 *pObj = *(u8 **)(glob + 0x30000 - 0x2778);
            if (*(u32 *)(pObj + 0x88 + pIdx * 4) == 0) {
                f32 y_diff = (center.y - *(f32 *)(sph + 4)) - *(f32 *)0x800F61A8;
                if (y_diff < *(f32 *)0x800F61AC) {
                    return 1;
                }
            }
        }

        f32 r = *(f32 *)(sph + 4);
        if (center.y - r < *(f32 *)0x800F61B0) {
            u8 *glob = *(u8 **)0x801A5B44;
            u32 pIdx = (u32)sph[0] - 1;
            u8 *pObj = *(u8 **)(glob + 0x30000 - 0x2778);
            if (*(u32 *)(pObj + 0x88 + pIdx * 4) == 0) {
                dir->y += (r + *(f32 *)0x800F61B4) - center.y;
                return 1;
            }
        }
    } else if (self[8] == 2) {
        Vec3F center = *(Vec3F *)(sph + 8);
        center.x += dir->x;
        center.y += dir->y;
        center.z += dir->z;

        if (center.x > *(f32 *)0x800F6194 &&
            center.x < *(double *)0x800F6198 &&
            center.z < *(double *)0x800F61A0 &&
            center.y < *(f32 *)0x800F61B8) {
            u8 *glob = *(u8 **)0x801A5B44;
            u32 pIdx = (u32)sph[0] - 1;
            u8 *pObj = *(u8 **)(glob + 0x30000 - 0x2778);
            if (*(u32 *)(pObj + 0x88 + pIdx * 4) == 0 && self[9] > 0xD) {
                void *player = glob + (u32)sph[0] * 0xB400 - 0x10000 + 0x5A5C;
                func_8003b8c8(player, 0, 1, 0, 1);
            }
        }

        f32 r = *(f32 *)(sph + 4);
        if (*(f32 *)(sph + 0xC) < (double)r + *(double *)0x800F61C0) {
            Vec3F v1 = *(Vec3F *)(sph + 8);
            Vec3F v2 = v1;
            v2.x += dir->x;
            v2.z += dir->z;

            u8 *glob = *(u8 **)0x801A5B44;
            void *pObj = *(void **)(glob + 0x30000 - 0x2778);
            f32 limit1 = *(f32 *)((u8 *)pObj + 0x98);
            f32 limit2 = *(f32 *)((u8 *)pObj + 0x9C);

            u32 c1 = (v1.x < limit1 && v1.z < limit1) ? 1 : 0;
            u32 c2 = (v2.x < limit2 && v2.z < limit2) ? 1 : 0;

            if ((c1 != 0 && c2 == 0) || (c1 == 0 && c2 != 0)) {
                u32 pIdx = (u32)sph[0] - 1;
                void *player = glob + pIdx * 0xB400 + 0xE5C;
                func_8003b8c8(player, 0, 1, 0, 1);
            }
        }
    }
    return 0;
}

} // extern "C"
