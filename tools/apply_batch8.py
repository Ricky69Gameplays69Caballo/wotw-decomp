import os

with open('build/batch8_extracted.cpp', 'r', encoding='utf-8') as f:
    batch8 = f.read()

# Let's remove lines 1-8 of batch8_extracted.cpp which were the overlap with Batch 7
idx = batch8.find('// =============================================================================\n// ENVIRONMENT BATCH 8')
if idx != -1:
    batch8_clean = batch8[idx:]
else:
    batch8_clean = batch8

# Apply fixes in batch8_clean:
# 1. Forward declarations at top of batch8
old_decl = """// Helper declarations for Batch 8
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
f32 func_80003918(Vec3F *, Vec3F *);
void func_800814ec(void *, void *);
void func_800813ec(void *, void *);
void func_800825f8(void *, void *, ...);
void func_8003b8c8(void *, u32, u32, u32, u32);"""

new_decl = """// Helper declarations for Batch 8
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
f32 func_800037c0(void *);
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
u32 StartLevelSound__6CAudioi(void *, void *, u32);"""

batch8_clean = batch8_clean.replace(old_decl, new_decl)

# 2. Fix AddControlPoint calls in func_80072570
batch8_clean = batch8_clean.replace(
    'self[0x160] = AddControlPoint__7CCameraP5Vec3FT1b(cam, (Vec3F *)(self + 0x148), (Vec3F *)(self + 0x148), 1);',
    'self[0x160] = AddControlPoint__7CCameraP5Vec3FT1b(cam, (void *)(self + 0x148), (void *)(self + 0x148), true, false);'
)
batch8_clean = batch8_clean.replace(
    'self[0x161] = AddControlPoint__7CCameraP5Vec3FT1b(cam, (Vec3F *)(self + 0x154), (Vec3F *)(self + 0x154), 1);',
    'self[0x161] = AddControlPoint__7CCameraP5Vec3FT1b(cam, (void *)(self + 0x154), (void *)(self + 0x154), true, false);'
)
batch8_clean = batch8_clean.replace(
    'func_8004dfcc(sfx, 0x1E, 0, 0, zero, 0, 0, 0);',
    'func_8004dfcc(sfx, 0x1E, 0, zero, 0, 0, 0, 0);'
)
batch8_clean = batch8_clean.replace('slot[0x28] = func_80070a6c();', 'slot[0x28] = func_80070A6C();')

# 3. Fix f64 -> double
batch8_clean = batch8_clean.replace('f64', 'double')

# 4. Fix PSR_ReturnGeometryFromID casts in LoadAndInitialiseData__10CKitchenSE
batch8_clean = batch8_clean.replace('(void *)0x800F60C4', '(const char *)0x800F60C4')
batch8_clean = batch8_clean.replace('(void *)0x800F60CC', '(const char *)0x800F60CC')
batch8_clean = batch8_clean.replace('(void *)0x800F60D4', '(const char *)0x800F60D4')
batch8_clean = batch8_clean.replace('(void *)0x800F60DC', '(const char *)0x800F60DC')
batch8_clean = batch8_clean.replace('(void *)0x800F60E4', '(const char *)0x800F60E4')
batch8_clean = batch8_clean.replace('(void *)0x800F60EC', '(const char *)0x800F60EC')
batch8_clean = batch8_clean.replace('(void *)0x800F60F4', '(const char *)0x800F60F4')
batch8_clean = batch8_clean.replace('(void *)0x800F60FC', '(const char *)0x800F60FC')
batch8_clean = batch8_clean.replace('(void *)0x800F6104', '(const char *)0x800F6104')
batch8_clean = batch8_clean.replace('(void *)0x800F618C', '(const char *)0x800F618C')

# 5. Replace func_8002A3B0
old_func_8002a3b0 = '''// 11. 0x8002A3B0 (760 bytes) - Camera Spline / View Interpolator
void func_8002A3B0(void *this_ptr, Vec3F *arg1, Vec3F *arg2) {
    u8 *self = (u8 *)this_ptr;
    f32 d = func_80003918(arg1, arg2);
    f32 f3_5 = *(f32 *)0x800F2710;
    f32 f150 = *(f32 *)0x800F2714;
    f32 f4_5 = *(f32 *)0x800F2718;
    f32 f130 = *(f32 *)0x800F271C;
    f32 f170 = *(f32 *)0x800F2720;
    f32 f125 = *(f32 *)0x800F2724;
    f32 f105 = *(f32 *)0x800F2728;
    f32 f200 = *(f32 *)0x800F272C;
    f32 f2048 = *(f32 *)0x800F2730;
    f32 f20 = *(f32 *)0x800F2734;

    f32 zero = *(f32 *)0x800F40F0;
    f32 one = *(f32 *)0x800F40F4;
    f32 f0_4 = *(f32 *)0x800F40F8;
    f32 f0_6 = *(f32 *)0x800F40FC;

    f32 target_z = f150;
    if (d > f3_5) {
        target_z = f130;
    }
    if (d > f4_5) {
        target_z = f170;
    }

    *(f32 *)(self + 0x2F8) = arg1->x * f0_4 + arg2->x * f0_6;
    *(f32 *)(self + 0x2FC) = arg1->y * f0_4 + arg2->y * f0_6;
    *(f32 *)(self + 0x300) = arg1->z * f0_4 + arg2->z * f0_6;

    Vec3F v;
    v.x = arg1->x - arg2->x;
    v.y = arg1->y - arg2->y;
    v.z = arg1->z - arg2->z;
    f32 len = func_800037c0(&v);

    f32 blend = (len - f125) / (f200 - f125);
    if (blend < zero) blend = zero;
    if (blend > one) blend = one;

    *(f32 *)(self + 0x210) = target_z + blend * f20;
    *(f32 *)(self + 0x214) = f105 + blend * (f200 - f105);
}'''

new_func_8002a3b0 = '''// 11. 0x8002A3B0 (760 bytes) - Camera Spline / View Interpolator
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
}'''

batch8_clean = batch8_clean.replace(old_func_8002a3b0, new_func_8002a3b0)

# 6. Replace func_8002A7C8
old_func_8002a7c8 = '''// 12. 0x8002A7C8 (824 bytes) - Camera / Environment Collision Sphere Generator
void func_8002A7C8(void *this_ptr, void *arg1, void *arg2) {
    u8 *self = (u8 *)this_ptr;
    f32 f176 = *(f32 *)0x800F2748;
    f32 f0_25 = *(f32 *)0x800F2758;
    f32 f0_01 = *(f32 *)0x800F275C;
    f32 f0_005 = *(f32 *)0x800F2760;
    f32 f1_25 = *(f32 *)0x800F2764;
    f32 f0_75 = *(f32 *)0x800F2768;
    f32 f0_5 = *(f32 *)0x800F276C;
    f32 f0_9 = *(f32 *)0x800F2770;
    f32 zero = *(f32 *)0x800F2774;

    f32 rand1 = DUN_frand__Fv();
    f32 rand2 = DUN_frand__Fv();

    *(f32 *)(self + 0x1E8) = rand1 * f1_25 - f0_75;
    *(f32 *)(self + 0x1EC) = rand2 * f0_5;
    *(f32 *)(self + 0x1F0) = zero;

    Vec3F v1, v2;
    func_800814ec(arg1, &v1);
    func_800813ec(arg2, &v2);

    f32 dx = v1.x - v2.x;
    f32 dy = v1.y - v2.y;
    f32 dz = v1.z - v2.z;

    *(f32 *)(self + 0x228) = dx * f0_9;
    *(f32 *)(self + 0x22C) = dy * f0_9;
    *(f32 *)(self + 0x230) = dz * f0_9;
    *(f32 *)(self + 0x23C) = f176;
}'''

new_func_8002a7c8 = '''// 12. 0x8002A7C8 (824 bytes) - Camera / Environment Collision Sphere Generator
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
}'''

batch8_clean = batch8_clean.replace(old_func_8002a7c8, new_func_8002a7c8)

# 7. Replace func_8002AB78
old_func_8002ab78 = '''// 13. 0x8002AB78 (836 bytes) - Camera Orbit Matrix & Angle Clamping
void func_8002AB78(void *this_ptr, void *matrix) {
    u8 *self = (u8 *)this_ptr;
    f32 f1_29 = *(f32 *)0x800F2794;
    f32 f176 = *(f32 *)0x800F2798;
    f32 f60 = *(f32 *)0x800F27A0;
    f32 f360 = *(f32 *)0x800F27A4;
    f32 f1 = *(f32 *)0x800F27A8;
    f32 f180 = *(f32 *)0x800F27AC;
    f32 pi = *(f32 *)0x800F27B0;
    f32 f5 = *(f32 *)0x800F27B4;

    f32 pitch = *(f32 *)(self + 0x258);
    f32 yaw = *(f32 *)(self + 0x25C);
    f32 roll = *(f32 *)(self + 0x260);

    if (yaw >= f360) yaw -= f360;
    if (yaw < 0.0f) yaw += f360;
    *(f32 *)(self + 0x25C) = yaw;

    if (pitch > f60) pitch = f60;
    if (pitch < -f60) pitch = -f60;
    *(f32 *)(self + 0x258) = pitch;

    func_80082874(matrix, pitch * pi / f180, yaw * pi / f180, roll * pi / f180);

    *(f32 *)(self + 0x264) = *(f32 *)(self + 0x264) * f1_29;
    *(f32 *)(self + 0x268) = *(f32 *)(self + 0x268) * f1_29;
    *(f32 *)(self + 0x26C) = *(f32 *)(self + 0x26C) * f1_29;
    *(f32 *)(self + 0x270) = f176;
}'''

new_func_8002ab78 = '''// 13. 0x8002AB78 (836 bytes) - Camera Orbit Matrix & Angle Clamping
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

    for (u32 i = 0; i < 48; i++) {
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
}'''

batch8_clean = batch8_clean.replace(old_func_8002ab78, new_func_8002ab78)

# 8. Fix func_8004dfcc calls in func_80068674
batch8_clean = batch8_clean.replace(
    'func_8004dfcc(sfx, 0x13, 0, 0, *(f32 *)0x800F5C04, 0, 0, (u32)(unsigned long)stack_buf);',
    'func_8004dfcc(sfx, 0x13, 0, *(f32 *)0x800F5C04, 0, 0, 0, stack_buf);'
)
batch8_clean = batch8_clean.replace(
    'func_8004dfcc(sfx, 0x23, self + 0x4600 + i * 0xC, self[0x3F2B], f1, 0, 0x32, (u32)(unsigned long)stack_buf);',
    'func_8004dfcc(sfx, 0x23, (Vec3F *)(self + 0x4600 + i * 0xC), f1, self[0x3F2B], 0, 0x32, stack_buf);'
)
batch8_clean = batch8_clean.replace(
    'func_8004dfcc(sfx, 0x13, 0, 0, *(f32 *)0x800F5C04, 0, 1, (u32)(unsigned long)stack_buf);',
    'func_8004dfcc(sfx, 0x13, 0, *(f32 *)0x800F5C04, 0, 0, 1, stack_buf);'
)
batch8_clean = batch8_clean.replace(
    'func_8004dfcc(sfx, 0x13, 0, 0, *(f32 *)0x800F5C04, 0, 0, 0x800F5BE4);',
    'func_8004dfcc(sfx, 0x13, 0, *(f32 *)0x800F5C04, 0, 0, 0, (void *)0x800F5BE4);'
)
batch8_clean = batch8_clean.replace(
    'func_8004dfcc(sfx, 0x23, self + 0x45E8, self[0x3F2B], f1, 0, 5, 0x800F5BEC);',
    'func_8004dfcc(sfx, 0x23, (Vec3F *)(self + 0x45E8), f1, self[0x3F2B], 0, 5, (void *)0x800F5BEC);'
)
batch8_clean = batch8_clean.replace(
    'func_8004dfcc(sfx, 0x13, 0, 0, *(f32 *)0x800F5C04, 0, 0, 0x800F5BF4);',
    'func_8004dfcc(sfx, 0x13, 0, *(f32 *)0x800F5C04, 0, 0, 0, (void *)0x800F5BF4);'
)
batch8_clean = batch8_clean.replace(
    'func_8004dfcc(sfx, 0x23, self + 0x45F4, self[0x3F2B], f1, 0, 5, 0x800F5BFC);',
    'func_8004dfcc(sfx, 0x23, (Vec3F *)(self + 0x45F4), f1, self[0x3F2B], 0, 5, (void *)0x800F5BFC);'
)
batch8_clean = batch8_clean.replace(
    'func_8004dfcc(sfx, 0x1C, &pos, p, f0_c, 0, 0, 0);',
    'func_8004dfcc(sfx, 0x1C, &pos, f0_c, (u8)p, 0, 0, 0);'
)

with open('research/environment_candidates.cpp', 'r', encoding='utf-8') as f:
    orig = f.read()

idx = orig.rfind('} // extern \"C\"')
if idx == -1:
    idx = orig.rfind('}')

# Also ensure closing brace is at the end of batch8_clean
if not batch8_clean.rstrip().endswith('} // extern \"C\"'):
    batch8_clean = batch8_clean.rstrip() + '\n\n} // extern \"C\"\n'

final_content = orig[:idx] + batch8_clean
with open('research/environment_candidates.cpp', 'w', encoding='utf-8') as f:
    f.write(final_content)

print('Updated research/environment_candidates.cpp! Total length:', len(final_content))
