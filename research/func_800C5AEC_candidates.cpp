typedef unsigned int u32;
typedef int s32;
typedef float f32;
extern "C" s32 func_800C0E60(f32 normalized_time);
extern "C" void func_800C5A8C(void *renderer_slot, u32 fixed_time);

// Update both render records associated with an active resource slot.
extern "C" __attribute__((section(".text.func_800C5AEC")))
void func_800C5AEC(u32 resource_index, f32 time) {
    volatile unsigned char *table = (volatile unsigned char *)0x8020741C;
    volatile u32 *active = (volatile u32 *)(table + resource_index * 0x64 + 0x5C);
    if (*active == 0)
        return;

    const f32 upper = *(volatile const f32 *)0x800F9A44;
    const f32 lower = *(volatile const f32 *)0x800F9A48;
    if (time > upper)
        time = upper;
    else if (time < lower)
        time = lower;

    const f32 scale = *(volatile const f32 *)0x80259718;
    const u32 fixed_time = (u32)func_800C0E60(time * scale);
    volatile u32 *first_id = (volatile u32 *)(table + resource_index * 0x64);
    volatile u32 *second_id = first_id + 1;
    volatile unsigned char *renderer_table = (volatile unsigned char *)0x80204E1C;
    func_800C5A8C((void *)(renderer_table + *first_id * 0x98), fixed_time);
    const s32 next = (s32)*second_id;
    if (next >= 0)
        func_800C5A8C((void *)(renderer_table + (u32)next * 0x98), fixed_time);
}
