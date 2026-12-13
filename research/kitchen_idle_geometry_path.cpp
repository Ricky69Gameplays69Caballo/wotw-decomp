#include "types.h"

extern "C" {
extern void *g_pGameGlob;
u32 PSR_ReturnGeometryFromID(void *geometryList, const char *name);

// The non-transitioning Kitchen phase copies the configured world position to
// the ice and condensation geometry records selected by the scene resource.
__attribute__((section(".text.ProcessKitchenIdleGeometryPath")))
void ProcessKitchenIdleGeometryPath(void *event) {
    u8 *e = static_cast<u8 *>(event);
    u8 *game = static_cast<u8 *>(g_pGameGlob);
    u8 *renderer = reinterpret_cast<u8 *>(*(volatile u32 *)(game + 0x2D87C));

    u32 ice = PSR_ReturnGeometryFromID(renderer + 0x2060,
        reinterpret_cast<const char *>(0x800F618C)) & 0xFFu;
    u8 *iceRecord = reinterpret_cast<u8 *>(*(volatile u32 *)(renderer + 0x2068)) + ice * 0x9Cu;
    *(volatile f32 *)(iceRecord + 0x40) = *(volatile f32 *)(e + 0xA8);
    *(volatile f32 *)(iceRecord + 0x44) = *(volatile f32 *)(e + 0xAC);
    *(volatile f32 *)(iceRecord + 0x48) = *(volatile f32 *)(e + 0xB0);

    u32 condensation = PSR_ReturnGeometryFromID(renderer + 0x20A4,
        reinterpret_cast<const char *>(0x800F61C8)) & 0xFFu;
    u8 *condensationRecord = reinterpret_cast<u8 *>(*(volatile u32 *)(renderer + 0x20AC)) + condensation * 0x9Cu;
    *(volatile f32 *)(condensationRecord + 0x40) = *(volatile f32 *)(e + 0xA8);
    *(volatile f32 *)(condensationRecord + 0x44) = *(volatile f32 *)(e + 0xAC);
    *(volatile f32 *)(condensationRecord + 0x48) = *(volatile f32 *)(e + 0xB0);
}
}
