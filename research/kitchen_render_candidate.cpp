#include "types.h"

extern "C" void *g_pGameGlob;
extern "C" void PSR_ClipAndAddObjectToRenderList(void *scene, void *object);
extern "C" void PSR_SetObjectAlpha(void *scene, void *object, u8 alpha);

static inline u8 *bytes(void *p) { return (u8 *)p; }
static inline u32 read32(const void *p) { return *(const volatile u32 *)p; }
static inline void write_float(void *p, f32 value) { *(volatile f32 *)p = value; }

// Kitchen event render pass. The event record stores four scene-object indices,
// a two-entry steam/frost pair, and the current phase in its byte fields.
extern "C" __attribute__((section(".text.Render__10CKitchenSE")))
void Render__10CKitchenSE(void *event) {
    u8 *e = bytes(event);
    u8 *game = bytes(g_pGameGlob);
    u8 *scene = game + 0x1e0;
    u8 *records = (u8 *)read32(game + 0x1e8);
    u8 phase = e[8];
    u8 *record = records + (u32)e[0x10] * 0x9c;

    if (phase != 4) {
        // The original pointer loop uses a signed <= end check, so the word at
        // +0x24 is included after the +0x1c and +0x20 entries.
        for (u32 i = 0; i != 3; ++i)
            PSR_ClipAndAddObjectToRenderList(scene, (void *)read32(e + 0x1c + i * 4));
    }

    PSR_ClipAndAddObjectToRenderList(scene, records + (u32)e[0x18] * 0x9c);
    for (u32 i = 0; i != 2; ++i)
        PSR_ClipAndAddObjectToRenderList(scene, records + (u32)e[0x16 + i] * 0x9c);
    PSR_ClipAndAddObjectToRenderList(scene, records + (u32)e[0x11] * 0x9c);
    PSR_ClipAndAddObjectToRenderList(scene, records + (u32)e[0x12] * 0x9c);

    switch (phase) {
    case 0:
        for (u32 i = 0; i != 2; ++i)
            PSR_SetObjectAlpha(scene, records + (u32)e[0x16 + i] * 0x9c, 0x7f);
        PSR_SetObjectAlpha(scene, records + (u32)e[0x11] * 0x9c, 0);
        PSR_SetObjectAlpha(scene, records + (u32)e[0x12] * 0x9c, 0);
        break;
    case 2: {
        // The transition counter is converted to a 0..127 opacity ramp.
        const u8 alpha = (u8)((u32)e[9] * 127u / 52u);
        u8 inverse = (u8)(0x7f - alpha);
        u8 *node = (u8 *)read32(record);
        f32 progress = (f32)e[9];
        f32 scale = *(volatile f32 *)(node + 0x2c) * progress / 52.0f;
        write_float(record + 0x44, 0.3f);
        write_float(record + 0x38, scale);
        write_float(record + 0x10, scale);
        PSR_SetObjectAlpha(scene, record, alpha);
        PSR_ClipAndAddObjectToRenderList(scene, record);
        for (u32 i = 0; i != 2; ++i)
            PSR_SetObjectAlpha(scene, records + (u32)e[0x16 + i] * 0x9c, inverse);
        PSR_SetObjectAlpha(scene, records + (u32)e[0x11] * 0x9c, alpha);
        PSR_SetObjectAlpha(scene, records + (u32)e[0x12] * 0x9c, alpha);
        break;
    }
    case 3: {
        const u8 alpha = (u8)((u32)e[9] * 127u / 52u);
        const u8 inverse = (u8)(0x7f - alpha);
        PSR_SetObjectAlpha(scene, record, alpha);
        PSR_ClipAndAddObjectToRenderList(scene, record);
        for (u32 i = 0; i != 2; ++i)
            PSR_SetObjectAlpha(scene, records + (u32)e[0x16 + i] * 0x9c, inverse);
        PSR_SetObjectAlpha(scene, records + (u32)e[0x11] * 0x9c, alpha);
        PSR_SetObjectAlpha(scene, records + (u32)e[0x12] * 0x9c, alpha);
        break;
    }
    case 4: {
        u8 *node = (u8 *)read32(record);
        f32 scale = *(volatile f32 *)(node + 0x2c);
        write_float(record + 0x38, scale);
        write_float(record + 0x10, scale);
        PSR_ClipAndAddObjectToRenderList(scene, record);
        for (u32 i = 0; i != 2; ++i)
            PSR_SetObjectAlpha(scene, records + (u32)e[0x16 + i] * 0x9c, 0);
        PSR_SetObjectAlpha(scene, records + (u32)e[0x11] * 0x9c, 0x7f);
        PSR_SetObjectAlpha(scene, records + (u32)e[0x12] * 0x9c, 0x7f);
        break;
    }
    default:
        break;
    }
}
