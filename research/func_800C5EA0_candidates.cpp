typedef int s32;
typedef float f32;
typedef double f64;
extern "C" s32 func_800C603C(const volatile f32 *curve);
extern "C" f32 func_800811DC(f32 value);
extern "C" void func_800C03A8(const char *format, ...);

static f32 evaluate(const volatile f32 *curve, s32 mode) {
    const f32 denominator = curve[2];
    f32 ratio = 0.0f;
    if (denominator != 0.0f)
        ratio = curve[0] / denominator;
    switch (mode) {
    case 1:
    case 2:
        return func_800811DC(ratio);
    case 3:
        return (f32)((f64)func_800811DC(ratio) - *(volatile const f64 *)0x800F9A88);
    case 4:
        return (f32)((f64)func_800811DC(ratio) + *(volatile const f64 *)0x800F9A88);
    default:
        func_800C03A8((const char *)0x800F9A68);
        return 0.0f;
    }
}

// Evaluate the difference between two renderer interpolation curves.
extern "C" __attribute__((section(".text.func_800C5EA0")))
f32 func_800C5EA0(const volatile f32 *position, volatile f32 *curve) {
    const s32 position_mode = func_800C603C(position);
    const f32 position_value = evaluate(position, position_mode);

    func_800C603C(curve);
    const s32 curve_mode = func_800C603C(curve);
    if (curve[2] == *(volatile const f32 *)0x800F9A80)
        curve[2] = *(volatile const f32 *)0x800F9A90;
    const f32 curve_value = evaluate(curve, curve_mode);
    return position_value - curve_value;
}
