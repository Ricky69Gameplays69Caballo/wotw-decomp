// Memory-card save writer (0x80007E74, func_80007E74). One step of a five-state machine kept in 0x800FC1D0:
// 0 mounts through the slot worker (func_80007ABC), then (unless overwriting is refused) deletes the old save file;
// with check_owner set the card serial must match the one remembered in the slot record (+0x10/+0x14) first;
// 1 creates the file, size rounded up to 0x2000-byte sectors (kept in 0x801934EC); 2 stores the checksum
// (func_80008428) in the last halfword of the data and starts the write; 3 sets the file status (icon / banner
// fields of the CARDStat at 0x80193480); 4 remembers the card serial. Returns -1 while the machine advances,
// otherwise the card result, after unmounting the card and resetting the machine.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define STATE W(0x800FC1D0u)
#define FILE_SIZE W(0x801934ECu)
#define FILE_INFO 0x8019346Cu
#define STAT 0x80193480u

extern "C" {
int func_80007ABC(uint8_t *ctx, int keep_open);                          // slot worker (card_save_slot.cpp)
int func_800A1390(int chan, const char *name, void *file_info);          // CARDOpen
int func_800A2598(int chan, uint32_t *serial);                           // CARDGetSerialNo
int func_800A2008(int chan, const char *name, void *cb);                 // CARDDeleteAsync
int func_8009E4C8(int chan);                                             // CARDGetResultCode
int func_8009E648(int chan, uint32_t *size);                             // CARDGetSectorSize
int func_800A15E4(int chan, const char *name, uint32_t size, void *file_info, void *cb);   // CARDCreateAsync
uint16_t func_80008428(uint8_t *ctx, const uint8_t *data, int len);      // save checksum
int func_800A1E50(void *file_info, const void *buf, uint32_t len, uint32_t offset, void *cb);   // CARDWriteAsync
int func_800A2310(int chan, int file_no, void *stat);                    // CARDGetStatus
int func_800A2424(int chan, int file_no, void *stat, void *cb);          // CARDSetStatusAsync
int func_800A068C(int chan);                                             // CARDUnmount
}

extern "C" int func_80007E74(uint8_t *ctx, uint8_t *data, uint32_t size, int check_owner) {
    int state = STATE;
    int result = -0x102;
    uint8_t *rec = ctx + W(ctx + 4) * 0x18 + 0x48;
    uint32_t serial[2];
    uint32_t sector_size;
    volatile uint16_t sum_copy;

    if (state == 0) {
        result = func_80007ABC(ctx, 1);
        if (result != 0) {
            if (result == -1)
                return result;
            W(ctx + 0xA8) = state;
            goto done;
        }
        if (check_owner == 0) {
            if (func_800A1390(W(ctx + 4), (const char *)(ctx + 8), (void *)FILE_INFO) == 0) {
                result = -7;            // a save already exists and may not be replaced
                B(rec + 0xC) |= 4;
                goto done;
            }
        } else {
            func_800A2598(W(ctx + 4), serial);
            uint32_t lo = W(rec + 0x10);
            if (!(serial[0] == lo && serial[1] == W(rec + 0x14)) && (lo | W(rec + 0x14)) != 0) {
                result = -0x102;        // a different card than the one the game was loaded from
                B(rec + 0xC) |= 0x10;
                goto done;
            }
        }
        result = func_800A2008(W(ctx + 4), (const char *)(ctx + 8), 0);
        if (result == 0 || result == -4) {
            W(ctx + 0xA8) = 0;
            STATE = 1;
            result = -1;
        } else {
            W(ctx + 0xA8) = 0;
        }
    } else if (state == 1) {
        result = func_8009E4C8(W(ctx + 4));
        if (result == 0 || result == -4) {
            result = func_8009E648(W(ctx + 4), &sector_size);
            if (result >= 0) {
                if (sector_size != 0x2000) {
                    result = -0x104;
                } else {
                    FILE_SIZE = (size + 0x1FFF) & ~0x1FFFu;
                    result = func_800A15E4(W(ctx + 4), (const char *)(ctx + 8), FILE_SIZE, (void *)FILE_INFO, 0);
                    if (result >= 0) {
                        STATE = 2;
                        result = -1;
                    }
                }
            }
        }
    } else if (state == 2) {
        result = func_8009E4C8(W(ctx + 4));
        if (result == 0) {
            result = -1;
            uint16_t sum = func_80008428(ctx, data, FILE_SIZE - 2);
            *(volatile uint16_t *)(data + FILE_SIZE - 2) = sum;
            sum_copy = sum;
            func_800A1E50((void *)FILE_INFO, data, FILE_SIZE, 0, 0);
            STATE = 3;
        }
    } else if (state == 3) {
        result = func_8009E4C8(W(ctx + 4));
        if (result == 0) {
            result = func_800A2310(W(ctx + 4), W(FILE_INFO + 4), (void *)STAT);
            if (result >= 0) {
                W(STAT + 0x38) = 0;                             // comment offset
                W(STAT + 0x30) = 0x40;                          // icon offset
                B(STAT + 0x2E) = (B(STAT + 0x2E) | 2) & 0xFA;   // banner format
                for (int i = 0; i < 8; i++) {
                    int s = i * 2;
                    H(STAT + 0x36) = (H(STAT + 0x36) & ~(3 << s)) | (2 << s);   // icon speed
                    H(STAT + 0x34) = (H(STAT + 0x34) & ~(3 << s)) | (1 << s);   // icon format
                }
                result = func_800A2424(W(ctx + 4), W(FILE_INFO + 4), (void *)STAT, 0);
                if (result >= 0) {
                    STATE = 4;
                    result = -1;
                }
            }
        }
    } else if (state == 4) {
        result = func_8009E4C8(W(ctx + 4));
        if (result == 0)
            func_800A2598(W(ctx + 4), (uint32_t *)(rec + 0x10));
    }

done:
    if (result != -1) {
        if (result == -5)
            B(rec + 0xC) |= 0x80;
        func_800A068C(W(ctx + 4));
        STATE = 0;
    }
    return result;
}
