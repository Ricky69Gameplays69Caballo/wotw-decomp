// Memory-card save-slot state worker (0x80007ABC, func_80007ABC). One step of a three-state machine kept in 0x800FC1C8:
// 0 checks the card and its sector size (0x2000) and mounts it, 1 checks and verifies the file system, 2 probes the save
// file and the free space. Each slot record (ctx + 0x48 + channel * 0x18) collects status bits in its byte at +0xC
// (1 mounted, 4 save file present, 8 room to save, 0x40 card error -2, 0x80 broken -5), the free block count at +4 and
// an "ok" flag at +8. Returns -1 while the machine advances, otherwise the card result; then the card is unmounted
// unless keep_open, and the machine restarts.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define STATE W(0x800FC1C8u)

extern "C" {
int func_8009FD8C(int chan, int32_t *mem_size, int32_t *sector_size);   // CARDProbeEx
int func_800A0450(int chan, void *work, void *detach_cb, void *attach_cb); // CARDMountAsync
int func_8009E4C8(int chan);                                             // CARDGetResultCode
int func_8009FC98(int chan, void *cb);                                   // CARDCheckAsync
int func_800A1390(int chan, const char *name, void *file_info);          // CARDOpen
int func_8009E4F8(int chan, int32_t *bytes_free, int32_t *files_free);   // CARDFreeBlocks
int func_800A068C(int chan);                                             // CARDUnmount
}

extern "C" int func_80007ABC(uint8_t *ctx, int keep_open) {
    int state = STATE;
    int result = -0x102;
    uint8_t *rec = ctx + W(ctx + 4) * 0x18 + 0x48;
    int32_t mem_size, sector_size, bytes_free, files_free;

    if (state == 0) {
        result = func_8009FD8C(W(ctx + 4), &mem_size, &sector_size);
        if (result < 0 || (result == 0 && sector_size != 0x2000)) {
            B(rec + 0xC) = state;
            W(rec + 8) = state;
            if (result == 0)
                result = -0x104;
            else if (result == -2)
                B(rec + 0xC) = 0x40;
        } else {
            B(rec + 0xC) = 1;
            result = func_800A0450(W(ctx + 4), (void *)0x8024A740u, 0, 0);
            if (result == -6 || (result != -2 && result >= 0)) {
                STATE = 1;
                result = -1;
            } else if (result == -2) {
                B(rec + 0xC) |= 0x40;
            }
        }
    } else if (state == 1) {
        result = func_8009E4C8(W(ctx + 4));
        if (result == 0 || result == -6) {
            result = func_8009FC98(W(ctx + 4), 0);
            if (result >= 0) {
                STATE = 2;
                result = -1;
            } else if (result == -5) {
                B(rec + 0xC) |= 0x80;
            }
        } else if (result == -5) {
            B(rec + 0xC) |= 0x80;
        }
    } else if (state == 2) {
        result = func_8009E4C8(W(ctx + 4));
        if (result == 0) {
            if (func_800A1390(W(ctx + 4), (const char *)(ctx + 8), (void *)0x80193440u) == 0)
                B(rec + 0xC) |= 4;
            result = func_8009E4F8(W(ctx + 4), &bytes_free, &files_free);
            if (result >= 0 && files_free > 0) {
                int blocks = bytes_free / 0x2000;
                W(rec + 4) = blocks;
                if (blocks > 1 || (B(rec + 0xC) & 4))
                    B(rec + 0xC) |= 8;
            }
        }
    }

    if (result != -1) {
        if (result == -5)
            B(rec + 0xC) |= 0x80;
        else if (result == 0)
            W(rec + 8) = 1;
        if (keep_open == 0)
            func_800A068C(W(ctx + 4));
        STATE = 0;
    }
    return result;
}
