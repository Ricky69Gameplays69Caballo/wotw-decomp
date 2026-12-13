#include "types.h"

extern "C" {
void *func_8000FC94(void *technical_data);
void func_80009ADC(void *base);
void func_80009B40(void *entry);
void func_80009B7C(void *entries);
void func_80009C50(void *entries);
void func_80009CAC(void *entries);
void func_80009D30(void *entries);

// Build the application-owned technical-data tables from the loaded resource.
// The allocator/parser returns a block whose first 0x7d0 bytes hold shared
// header data, followed by twelve fixed-size player records and the remaining
// variable tables initialized by the existing record helpers.
void APP_ParseTechnicalData__Fv(void) {
    volatile u32 *const game_global_pointer =
        reinterpret_cast<volatile u32 *>(0x801A5B44u);
    volatile u32 *const technical_data_pointer =
        reinterpret_cast<volatile u32 *>(0x801A5B20u);
    u8 *const game = reinterpret_cast<u8 *>(*game_global_pointer);
    u8 *const technical_data = reinterpret_cast<u8 *>(
        *technical_data_pointer);
    u8 *const base = static_cast<u8 *>(
        func_8000FC94(technical_data));

    *reinterpret_cast<volatile u32 *>(game + 0x4B8) =
        reinterpret_cast<u32>(base);
    func_80009ADC(base);

    u8 *entry = base + 0x7D0;
    for (u32 index = 0; index < 12; ++index) {
        *reinterpret_cast<volatile u32 *>(game + 0x4BC + index * 4) =
            reinterpret_cast<u32>(entry);
        func_80009B40(entry);
        entry += 0x18;
    }

    // The selected arena contributes four 12-byte records to player slots
    // four through seven. The source table is read-only DOL data at 0x800F1010.
    const u8 *const arena_data = reinterpret_cast<const u8 *>(
        *reinterpret_cast<volatile u32 *>(game + 0x518));
    const u32 arena_index = *reinterpret_cast<const volatile u8 *>(
        arena_data + 0x5BD);
    const volatile u32 *const arena_records =
        reinterpret_cast<const volatile u32 *>(0x800F1010u +
                                                arena_index * 0x30);
    for (u32 player_index = 4; player_index <= 7; ++player_index) {
        u8 *const player = reinterpret_cast<u8 *>(
            *reinterpret_cast<volatile u32 *>(
                game + 0x4BC + player_index * 4));
        const volatile u32 *const record =
            arena_records + player_index * 3;
        volatile u32 *const destination =
            reinterpret_cast<volatile u32 *>(player);
        destination[0] = record[0];
        destination[1] = record[1];
        destination[2] = record[2];
    }

    *reinterpret_cast<volatile u32 *>(game + 0x4EC) =
        reinterpret_cast<u32>(entry);
    func_80009B7C(entry);

    u8 *secondary_entries = entry + 0x130;
    *reinterpret_cast<volatile u32 *>(game + 0x4F0) =
        reinterpret_cast<u32>(secondary_entries);
    func_80009C50(secondary_entries);

    secondary_entries += 0x234;
    *reinterpret_cast<volatile u32 *>(game + 0x4F4) =
        reinterpret_cast<u32>(secondary_entries);
    func_80009CAC(secondary_entries);

    secondary_entries += 0x1C4C;
    *reinterpret_cast<volatile u32 *>(game + 0x4F8) =
        reinterpret_cast<u32>(secondary_entries);
    func_80009D30(secondary_entries);
}
}
