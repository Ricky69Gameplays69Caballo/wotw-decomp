// UNVERIFIED draft. func_800A1AEC = CARDReadAsync (0x800A1AEC, 868 B incl. neighbours) and func_800A1E50 = CARDWriteAsync (0x800A1E50, 440 B).
#include "H_common.h"
extern "C" {

struct CARDFileInfo { int32_t chan; int32_t fileNo; int32_t offset; int32_t length; uint16_t iBlock; };

// ---- CARDReadAsync(fileInfo = r3, buf = r4, length = r5, offset = r6, callback = r7)
//  length and offset must be multiples of 512 (CARD_READ_SIZE): -128 otherwise.  Reads at most up to the end of the current sector per call; the
//  completion callback (0x800A19BC) chains the next sector read until `length` bytes were transferred.
int32_t CARDReadAsync(CARDFileInfo *file_info, void *buf, int32_t length, int32_t offset, void (*callback)(int32_t, int32_t)) {
    if ((offset & 0x1FF) != 0 || (length & 0x1FF) != 0) return -0x80;                                   // CARD_RESULT_FATAL_ERROR
    uint32_t card;
    int32_t r = __CARDSeek(file_info, length, offset, &card);                                            // 0x800A1804
    if (r < 0) return r;
    const uint32_t dir = reinterpret_cast<uint32_t (*)(void)>(0x8009EB20u)();                            // __CARDGetDirBlock
    const uint32_t entry = dir + (static_cast<uint32_t>(file_info->fileNo) << 6);
    r = reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x800A114Cu)(card, entry);                     // __CARDIsReadable(card, dir entry): permission check
    if (r < 0) { reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, r); return r; }
    reinterpret_cast<void (*)(void *, int32_t)>(0x80089CF4u)(buf, length);                               // DCInvalidateRange(buf, length)
    U32(card + 0xD0) = callback ? reinterpret_cast<uint32_t>(callback) : 0x80090000u - 0x2B80u;          // default api callback
    const uint32_t sector_size = U32(card + 0xC);
    const int32_t in_sector = file_info->offset & static_cast<int32_t>(sector_size - 1u);               // r8 : offset inside the current sector
    int32_t chunk = static_cast<int32_t>(sector_size) - in_sector;                                       // bytes up to the end of the sector
    if (length < chunk) chunk = length;
    const uint32_t card_address = sector_size * file_info->iBlock + static_cast<uint32_t>(in_sector);   // byte address on the card
    r = reinterpret_cast<int32_t (*)(int32_t, uint32_t, int32_t, void *, uint32_t)>(0x800A3998u)(
        file_info->chan, card_address, chunk, buf, 0x80090000u + 0x19BC);                                // __CARDRead(chan, addr, len, buf, ReadCallback)
    if (r < 0) { reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, r); }
    return r;
}

// ---- CARDWriteAsync(fileInfo = r3, buf = r4, length = r5, offset = r6, callback = r7)
//  length and offset must be multiples of the sector size (card+0xC): -128 otherwise.  Erases the target sector first (callback 0x800A1DA0 then programs it).
int32_t CARDWriteAsync(CARDFileInfo *file_info, const void *buf, int32_t length, int32_t offset, void (*callback)(int32_t, int32_t)) {
    uint32_t card;
    int32_t r = __CARDSeek(file_info, length, offset, &card);
    if (r < 0) return r;
    const uint32_t mask = U32(card + 0xC) - 1u;
    if ((static_cast<uint32_t>(offset) & mask) != 0 || (static_cast<uint32_t>(length) & mask) != 0) {
        reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, -0x80);
        return -0x80;
    }
    const uint32_t dir = reinterpret_cast<uint32_t (*)(void)>(0x8009EB20u)();
    const uint32_t entry = dir + (static_cast<uint32_t>(file_info->fileNo) << 6);
    r = reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(0x800A1018u)(card, entry);                     // __CARDIsWritable(card, entry)
    if (r < 0) { reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, r); return r; }
    reinterpret_cast<void (*)(const void *, int32_t)>(0x80089D50u)(buf, length);                         // DCStoreRange(buf, length)
    U32(card + 0xD0) = callback ? reinterpret_cast<uint32_t>(callback) : 0x80090000u - 0x2B80u;
    U32(card + 0xB4) = reinterpret_cast<uint32_t>(buf);                                                  // card->buffer
    r = reinterpret_cast<int32_t (*)(int32_t, uint32_t, uint32_t)>(0x8009E1E0u)(
        file_info->chan, U32(card + 0xC) * file_info->iBlock, 0x80090000u + 0x1DA0);                     // __CARDEraseSector(chan, addr, WriteCallback)
    if (r < 0) reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, r);
    return r;
}
}
