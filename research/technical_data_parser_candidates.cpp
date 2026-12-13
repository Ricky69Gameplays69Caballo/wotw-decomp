#include "types.h"

extern "C" {
void func_800C7214(void *words, s32 count);
void func_800099D8(void *collision_record);

// 0x8000FC94 (476 bytes): convert the collision prefix of an arena TEC file
// and publish its static and grouped collision lists in CGameGlobal.
void *func_8000FC94(void *technical_data) {
    u8 *cursor = static_cast<u8 *>(technical_data);
    u8 *game = *reinterpret_cast<u8 **>(0x801A5B44u);

    const u32 static_count = __builtin_bswap32(
        *reinterpret_cast<u32 *>(cursor));
    cursor += 4;
    *reinterpret_cast<u32 *>(game + 0x2CC) = static_count;
    *reinterpret_cast<u32 *>(game + 0x2D0) = reinterpret_cast<u32>(cursor);
    for (u32 index = 0; index < static_count; ++index) {
        func_800099D8(cursor + index * 0x44);
    }
    cursor += static_count * 0x44;

    const u32 group_count = __builtin_bswap32(
        *reinterpret_cast<u32 *>(cursor));
    cursor += 4;
    *reinterpret_cast<u32 *>(game + 0x2D4) = group_count;

    for (u32 index = 0; index < group_count; ++index) {
        u8 *first_vector = cursor;
        func_800C7214(first_vector, 3);
        for (u32 axis = 0; axis < 3; ++axis) {
            *reinterpret_cast<f32 *>(game + 0x2D8 + index * 12 + axis * 4) =
                *reinterpret_cast<f32 *>(first_vector + axis * 4);
        }
        cursor += 12;

        u8 *second_vector = cursor;
        func_800C7214(second_vector, 3);
        for (u32 axis = 0; axis < 3; ++axis) {
            *reinterpret_cast<f32 *>(game + 0x38C + index * 12 + axis * 4) =
                *reinterpret_cast<f32 *>(second_vector + axis * 4);
        }
        cursor += 12;

        const u32 triangle_count = __builtin_bswap32(
            *reinterpret_cast<u32 *>(cursor));
        cursor += 4;
        *reinterpret_cast<u32 *>(game + 0x440 + index * 8) = triangle_count;
        *reinterpret_cast<u32 *>(game + 0x444 + index * 8) =
            reinterpret_cast<u32>(cursor);

        for (u32 triangle = 0; triangle < triangle_count; ++triangle) {
            func_800099D8(cursor);
            cursor += 0x44;
        }
    }

    return cursor;
}
}
