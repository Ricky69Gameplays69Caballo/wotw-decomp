// PSR mesh vertex cull (0x800AE7A8). For a mesh (+0 -> data: display list +0, vertex descriptor table +8,
// attribute list +0xC of {type, format} pairs ending in 0xFF; +0x15 value count) it measures the display-list
// vertex stride from the attribute formats, then for each vertex of the list zeroes the referenced position (byte
// or halfword index by the position count) when the per-vertex value (indexed by the first index byte / 3) is at
// least the object's threshold (+0x30). Flushes both buffers, turns 0xFF values into 0 and returns how many
// vertices it zeroed.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))

extern "C" void func_80089D50(void *addr, uint32_t len);       // DCStoreRange

extern "C" int func_800AE7A8(uint8_t *obj, uint8_t *mesh) {
    uint32_t data = W(mesh);
    uint16_t thr = H(obj + 0x30);
    uint32_t attrs = W(data + 0xC);
    uint8_t i = 1;
    do
        i = (uint8_t)(i + 1);
    while (W(attrs + i * 8) != 0xFF);
    uint32_t dl = W(data + 0);
    uint32_t desc = W(data + 8);
    uint16_t n = H(dl + 1);
    uint8_t *cmds = (uint8_t *)(dl + 3);
    uint8_t count = B(mesh + 0x15);
    uint8_t *values = (uint8_t *)W(desc + i * 8 + 0x1C);
    int stride = 0;
    if (W(attrs) != 0xFF) {
        uint32_t k = 0;
        do {
            uint32_t fmt = W(attrs + k + 4);
            if (W(attrs + k) == 0)
                fmt = 2;
            stride += fmt == 2 ? 1 : 2;
            k += 8;
        } while (W(attrs + k) != 0xFF);
    }
    uint32_t pos = W(desc + 0xC);
    uint16_t nverts = H(desc + 0xA);
    int hits = 0;
    uint8_t *p = cmds;
    for (uint32_t j = 0; j < n; j++, p += stride) {
        uint8_t idx = B(p) / 3;
        uint32_t v = nverts > 0xFE ? H(p + 1) : B(p + 1);
        if (values[idx] >= thr) {
            hits++;
            H(pos + v * 6) = 0;
            H(pos + v * 6 + 4) = 0;
            H(pos + v * 6 + 2) = 0;
        }
    }
    func_80089D50((void *)pos, (nverts * 6 + 0x20) & 0xFFFE0u);
    func_80089D50(cmds, (n * stride + 0x20) & ~0x1Fu);
    for (int k = 0; k < count; k++)
        if (values[k] == 0xFF)
            values[k] = 0;
    return hits;
}
