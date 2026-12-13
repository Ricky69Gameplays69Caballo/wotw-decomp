// UNVERIFIED draft. func_800A15E4 = CARDCreateAsync (0x800A15E4, 544 B) and func_800A1804 = __CARDSeek (0x800A1804, 0x800A1804..0x800A19BC).
#include "H_common.h"
extern "C" {

struct CARDFileInfo { int32_t chan; int32_t fileNo; int32_t offset; int32_t length; uint16_t iBlock; };   // +0 chan, +4 fileNo, +8 offset, +0xC length, +0x10 iBlock

// ---- CARDCreateAsync(chan = r3, fileName = r4, size = r5, fileInfo = r6, callback = r7)
//  errors: -12 name too long (> 32 bytes), -128 size not a multiple of the sector size (or 0), -7 file exists, -8 directory full, -9 no space
int32_t CARDCreateAsync(int32_t chan, const char *file_name, uint32_t size, CARDFileInfo *file_info, void (*callback)(int32_t, int32_t)) {
    if (reinterpret_cast<uint32_t (*)(const char *)>(0x80082B58u)(file_name) > 0x20) return -0xC;       // CARD_FILENAME_MAX
    uint32_t card;
    int32_t status = reinterpret_cast<int32_t (*)(int32_t, uint32_t *)>(0x8009E3ACu)(chan, &card);       // __CARDGetControlBlock
    if (status < 0) return status;
    const uint32_t sector_size = U32(card + 0xC);
    if (size == 0 || size % sector_size != 0) return -0x80;                                              // CARD_RESULT_FATAL_ERROR (never releases the block)
    uint16_t free_entry = 0xFFFF;
    const uint32_t dir = reinterpret_cast<uint32_t (*)(void)>(0x8009EB20u)();                            // __CARDGetDirBlock
    // scan the 127 directory entries (0x40 bytes each)
    uint32_t entry = dir;
    for (uint16_t i = 0; i < 0x7F; ++i, entry += 0x40) {
        if (U8(entry) == 0xFF) { if (free_entry == 0xFFFF) free_entry = i; continue; }                    // unused slot
        // used slot: same gamecode (4 bytes) and company (2 bytes) as the card's own ids -> compare names too
        if (reinterpret_cast<int (*)(uint32_t, uint32_t, int)>(0x800C91D4u)(entry, U32(card + 0x10C), 4) != 0) continue;       // strncmp(gamecode)
        if (reinterpret_cast<int (*)(uint32_t, uint32_t, int)>(0x800C91D4u)(entry + 4, U32(card + 0x10C) + 4, 2) != 0) continue;   // company
        if (reinterpret_cast<int (*)(uint32_t, const char *)>(0x800A0F1Cu)(entry, file_name) != 0) {      // same file name already present
            reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, -7);                          // __CARDPutControlBlock(card, CARD_RESULT_EXIST)
            return -7;
        }
    }
    if (free_entry == 0xFFFF) { reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, -8); return -8; }     // CARD_RESULT_NOENT
    const uint32_t fat = reinterpret_cast<uint32_t (*)(uint32_t)>(0x8009E71Cu)(card);                    // __CARDGetFatBlock
    if (U32(card + 0xC) * U16(fat + 6) < size) { reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, -9); return -9; }   // CARD_RESULT_INSSPACE
    U32(card + 0xD0) = callback ? reinterpret_cast<uint32_t>(callback) : 0x80090000u - 0x2B80u;          // default api callback
    const uint32_t slot = dir + (static_cast<uint32_t>(free_entry) << 6);
    U16(card + 0xBC) = free_entry;                                                                       // card->freeNo
    U16(slot + 0x38) = static_cast<uint16_t>(size / U32(card + 0xC));                                    // dir->length (in sectors)
    reinterpret_cast<void (*)(uint32_t, const char *, int)>(0x80082BC4u)(slot + 8, file_name, 0x20);   // strncpy(dir->fileName, name, 32)
    U32(card + 0xC0) = reinterpret_cast<uint32_t>(file_info);                                            // card->fileInfo
    file_info->chan = chan;
    file_info->fileNo = free_entry;
    const int32_t r = reinterpret_cast<int32_t (*)(int32_t, uint32_t, uint32_t)>(0x8009E8C0u)(chan, size / U32(card + 0xC), 0x80090000u + 0x14B4);   // __CARDAllocBlock(chan, blocks, CreateCallbackFat)
    if (r < 0) { reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, r); return r; }
    return r;
}

// ---- __CARDSeek(fileInfo = r3, length = r4, offset = r5, card_out = r6)
//  Positions the file cursor: validates the block chain from the directory entry and walks the FAT to the sector containing `offset`.
//  errors: -128 bad iBlock / out of range, -11 offset outside the file, -6 corrupt chain
int32_t __CARDSeek(CARDFileInfo *file_info, int32_t length, int32_t offset, uint32_t *card_out) {
    uint32_t card;
    int32_t status = reinterpret_cast<int32_t (*)(int32_t, uint32_t *)>(0x8009E3ACu)(file_info->chan, &card);
    if (status < 0) return status;
    const uint32_t card_blocks = U16(card + 0x10);
    if (file_info->iBlock < 5 || file_info->iBlock >= card_blocks || U32(card + 0xC) * card_blocks <= static_cast<uint32_t>(file_info->offset)) {
        reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, -0x80);                           // CARD_RESULT_FATAL_ERROR
        return -0x80;
    }
    const uint32_t dir = reinterpret_cast<uint32_t (*)(void)>(0x8009EB20u)();
    const uint32_t entry = dir + (static_cast<uint32_t>(file_info->fileNo) << 6);
    const uint32_t file_bytes = static_cast<uint32_t>(U16(entry + 0x38)) * U32(card + 0xC);
    if (static_cast<int32_t>(file_bytes) <= offset || file_bytes >= static_cast<uint32_t>(offset + length)) {   // offset is not inside the file
        reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, -11);                               // CARD_RESULT_LIMIT
        return -11;
    }
    U32(card + 0xC0) = reinterpret_cast<uint32_t>(file_info);
    U32(card + 0xC /* scratch */) = U32(card + 0xC);                                                         // (the original stores length into file_info->length)
    file_info->length = length;
    if (offset < file_info->offset) {                                                                        // seeking backwards: restart at the first block
        file_info->offset = 0;
        file_info->iBlock = U16(entry + 0x36);                                                               // dir->startBlock
        if (file_info->iBlock < 5 || file_info->iBlock >= U16(card + 0x10)) {
            reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, -6);                            // CARD_RESULT_BROKEN
            return -6;
        }
    }
    const uint32_t fat = reinterpret_cast<uint32_t (*)(uint32_t)>(0x8009E71Cu)(card);                        // FAT cache
    const uint32_t sector_mask = U32(card + 0xC) - 1u;
    while (static_cast<uint32_t>(file_info->offset) < (static_cast<uint32_t>(offset) & ~sector_mask)) {      // advance whole sectors
        file_info->offset += static_cast<int32_t>(U32(card + 0xC));
        file_info->iBlock = U16(fat + file_info->iBlock * 2u);
        if (file_info->iBlock < 5 || file_info->iBlock >= U16(card + 0x10)) {
            reinterpret_cast<void (*)(uint32_t, int32_t)>(0x8009E464u)(card, -6);
            return -6;
        }
    }
    file_info->offset = offset;
    *card_out = card;
    return 0;
}
}
