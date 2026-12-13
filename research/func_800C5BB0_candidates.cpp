typedef unsigned int u32;
typedef int s32;
typedef float f32;
typedef double f64;
extern "C" f32 func_800C0EBC(const f32 *a, const f32 *b);
extern "C" f64 sqrt(f64 value);
extern "C" f32 func_800C5EA0(const f32 *position, const f32 *curve);
extern "C" void func_800C5A54(void *renderer, f32 distance, f32 ratio, f32 zero, f32 curve);
extern "C" void func_800C5AEC(u32 resource_index, f32 time);

// Advance the renderer attached to one active resource record.
extern "C" __attribute__((section(".text.func_800C5BB0")))
void func_800C5BB0(u32 resource_index) {
    volatile unsigned char *table = (volatile unsigned char *)0x8020741C;
    volatile unsigned char *entry = table + resource_index * 0x64;
    if (*(volatile u32 *)(entry + 0x5C) == 0)
        return;

    f32 displacement[3];
    if (*(volatile u32 *)(entry + 0x2C) == 0) {
        volatile const f32 *origin = (volatile const f32 *)0x80204504;
        displacement[0] = *(volatile f32 *)(entry + 0x14) - origin[0];
        displacement[1] = *(volatile f32 *)(entry + 0x18) - origin[1];
        displacement[2] = *(volatile f32 *)(entry + 0x1C) - origin[2];
    } else {
        displacement[0] = *(volatile f32 *)(entry + 0x14);
        displacement[1] = *(volatile f32 *)(entry + 0x18);
        displacement[2] = *(volatile f32 *)(entry + 0x1C);
    }

    f32 distance_squared = func_800C0EBC(displacement, displacement);
    f32 distance = (f32)sqrt((f64)distance_squared);
    const f32 divisor = *(volatile const f32 *)0x8025971C;
    distance = distance / divisor;
    const f32 minimum = *(volatile const f32 *)0x800F9A4C;
    if (distance < minimum)
        distance = minimum;
    if (distance > *(volatile f32 *)(entry + 0x0C)) {
        func_800C5AEC(resource_index, *(volatile const f32 *)0x800F9A50);
        return;
    }

    f32 alpha = minimum;
    if (distance <= *(volatile f32 *)(entry + 0x08)) {
        alpha = minimum;
        distance = *(volatile const f32 *)0x800F9A50;
    }
    const f32 zero = *(volatile const f32 *)0x800F9A50;
    const f32 curve = func_800C5EA0(displacement, *(volatile u32 *)(entry + 0x2C) == 0
        ? (const f32 *)0x80204510 : (const f32 *)0x80189DDC);
    f32 curve_value = curve;
    if (*(volatile u32 *)0x80259720 == 0)
        curve_value = zero;

    volatile const f32 *target = (volatile const f32 *)0x80204504;
    f32 target_delta[3];
    target_delta[0] = *(volatile f32 *)(entry + 0x20) - target[0x24 / 4];
    target_delta[1] = *(volatile f32 *)(entry + 0x24) - target[0x28 / 4];
    target_delta[2] = *(volatile f32 *)(entry + 0x28) - target[0x2C / 4];
    f32 target_squared = func_800C0EBC(target_delta, target_delta);
    f32 target_distance = (f32)sqrt((f64)target_squared);

    volatile const f32 *renderer_defaults = (volatile const f32 *)entry;
    const u32 first_id = *(volatile u32 *)(entry + 0x00);
    volatile unsigned char *renderer_table = (volatile unsigned char *)0x80204E1C;
    f32 scaled_distance = distance * renderer_defaults[0x10 / 4];
    f32 ratio = scaled_distance / renderer_defaults[0x08 / 4];
    func_800C5A54((void *)(renderer_table + first_id * 0x98), target_distance, ratio, zero, curve_value);
    const s32 second_id = *(volatile s32 *)(entry + 0x04);
    if (second_id >= 0)
        func_800C5A54((void *)(renderer_table + (u32)second_id * 0x98), target_distance, ratio, zero, curve_value);

    const f32 fade_a = *(volatile f32 *)(entry + 0x34);
    const f32 fade_b = *(volatile f32 *)(entry + 0x30);
    if (fade_a > zero || !(fade_b <= zero)) {
        alpha = alpha * (*(volatile const f32 *)0x800F9A4C - fade_a);
        alpha = alpha * (*(volatile const f32 *)0x800F9A4C - fade_b);
    }
    func_800C5AEC(resource_index, alpha * *(volatile f32 *)(entry + 0x44));

    const u32 frame_count = *(volatile u32 *)(entry + 0x38);
    const f32 frame_value = (f32)frame_count;
    const f32 scaled_frame = frame_value * distance;
    const f64 half_range = *(volatile const f64 *)0x800F9A60;
    u32 frame_result;
    if ((f64)scaled_frame >= half_range)
        frame_result = ((u32)(s32)((f64)scaled_frame - half_range)) ^ 0x80000000u;
    else
        frame_result = (u32)(s32)scaled_frame;
    *(volatile u32 *)(entry + 0x3C) = frame_result;
}
