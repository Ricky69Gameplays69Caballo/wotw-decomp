#include "types.h"

extern "C" {
extern void *g_pGameGlob;
void ResetTextures__10CKitchenSEb(void *event, u32 enabled);
u32 PSR_ReturnGeometryFromID(void *geometryList, const char *name);
f32 RandomGeometryOffset__Fv();
u32 ProcessKitchenIdleGeometryPath(void *event);

static void place_randomized(u8 *record, const u8 *event, f32 centerOffset) {
    volatile f32 x = *(volatile f32 *)(event + 0xA8);
    volatile f32 y = *(volatile f32 *)(event + 0xAC);
    volatile f32 z = *(volatile f32 *)(event + 0xB0);
    volatile f32 dx = RandomGeometryOffset__Fv();
    volatile f32 twiceX = dx + dx;
    volatile f32 shiftedX = x + twiceX;
    *(volatile f32 *)(record + 0x40) = shiftedX - centerOffset;
    volatile f32 dy = RandomGeometryOffset__Fv();
    volatile f32 twiceY = dy + dy;
    volatile f32 shiftedY = y + twiceY;
    *(volatile f32 *)(record + 0x44) = shiftedY - centerOffset;
    volatile f32 dz = RandomGeometryOffset__Fv();
    volatile f32 twiceZ = dz + dz;
    volatile f32 shiftedZ = z + twiceZ;
    *(volatile f32 *)(record + 0x48) = shiftedZ - centerOffset;
}

// Phase-1 randomized geometry setup; other phases use the recovered static
// ice/condensation position update. Both routes continue at 0x8006F260.
__attribute__((section(".text.ProcessKitchenIdleGeometryDispatchPath")))
u32 ProcessKitchenIdleGeometryDispatchPath(void *event) {
    u8 *e = static_cast<u8 *>(event);
    ResetTextures__10CKitchenSEb(event, 1);
    if (e[8] != 1) {
        ProcessKitchenIdleGeometryPath(event);
        return 0x8006F260u;
    }

    u8 *game = static_cast<u8 *>(g_pGameGlob);
    u8 *renderer = reinterpret_cast<u8 *>(*(volatile u32 *)(game + 0x2D87C));
    u32 iceId = PSR_ReturnGeometryFromID(renderer + 0x2060,
        reinterpret_cast<const char *>(0x800F618C)) & 0xFFu;
    u8 *ice = reinterpret_cast<u8 *>(*(volatile u32 *)(renderer + 0x2068)) + iceId * 0x9Cu;
    const f32 minimumCenter = *(volatile f32 *)0x800F61D8;
    place_randomized(ice, e, minimumCenter);

    u32 condensationId = PSR_ReturnGeometryFromID(renderer + 0x20A4,
        reinterpret_cast<const char *>(0x800F61C8)) & 0xFFu;
    u8 *condensation = reinterpret_cast<u8 *>(*(volatile u32 *)(renderer + 0x20AC)) + condensationId * 0x9Cu;
    place_randomized(condensation, e, minimumCenter);
    return 0x8006F260u;
}
}
