typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32 state);

// 0x8009E374: configure the two CARD current-control-block globals.
// Passing null selects the inline fallback control block at __CARDBlock + 0x220.
extern "C" void func_8009E374(void *control_block) {
    const u32 selected = control_block ? (u32)control_block : 0x801EFB70;
    *(volatile u32 *)0x801EFA5C = selected;
    *(volatile u32 *)0x801EFB6C = selected;
}

// 0x8009E4C8: return the per-slot CARD result/status field, or CARD_ERROR_FATAL.
extern "C" int func_8009E4C8(int slot) {
    if (slot < 0 || slot >= 2)
        return -128;
    volatile u32 *slot_block = (volatile u32 *)(0x801EF950 + (u32)slot * 0x110);
    return (int)slot_block[1];
}

// 0x8009E3AC: acquire a CARD slot's control block while interrupts are masked.
extern "C" int __CARDGetControlBlock(int slot, void **out_block) {
    if (slot < 0 || slot >= 2)
        return -128;
    volatile u32 *block = (volatile u32 *)(0x801EF950 + (u32)slot * 0x110);
    if (block[0x10c / 4] == 0)
        return -128;
    u32 interrupt_state = OSDisableInterrupts();
    int result;
    if (block[0] == 0) {
        result = -3;
    } else if ((int)block[1] == -1) {
        result = -1;
    } else {
        block[1] = 0xffffffff;
        block[0xd0 / 4] = 0;
        *out_block = (void *)block;
        result = 0;
    }
    OSRestoreInterrupts(interrupt_state);
    return result;
}

// 0x8009E464: release a control block and publish its result while interrupts are masked.
extern "C" int __CARDPutControlBlock(void *control_block, int result) {
    volatile u32 *block = (volatile u32 *)control_block;
    u32 interrupt_state = OSDisableInterrupts();
    if (block[0] != 0 || (int)block[1] == -1)
        block[1] = (u32)result;
    OSRestoreInterrupts(interrupt_state);
    return result;
}

// These two SDK entry points return pointers to the cached directory and block metadata.
extern "C" void *func_8009E71C(void *control_block) {
    return *(void **)((u8 *)control_block + 0x88);
}
extern "C" void *func_8009EB20(void *control_block) {
    return *(void **)((u8 *)control_block + 0x84);
}

// 0x8009E4F8: report free capacity and count unused directory entries.
extern "C" int CARDFreeBlocks(int slot, u32 *free_bytes, u32 *unused_entries) {
    void *raw_block = 0;
    int result = __CARDGetControlBlock(slot, &raw_block);
    if (result < 0)
        return result;
    volatile u32 *block = (volatile u32 *)raw_block;
    volatile u8 *metadata = (volatile u8 *)func_8009E71C(raw_block);
    volatile u8 *directory = (volatile u8 *)func_8009EB20(raw_block);
    if (metadata == 0 || directory == 0) {
        u32 interrupt_state = OSDisableInterrupts();
        if (block[0] != 0 || (int)block[1] == -1)
            block[1] = (u32)-6;
        OSRestoreInterrupts(interrupt_state);
        return -6;
    }
    if (free_bytes != 0)
        *free_bytes = block[3] * *(volatile u16 *)(metadata + 6);
    if (unused_entries != 0) {
        u32 count = 0;
        for (u32 i = 0; i < 127; ++i)
            if (directory[i * 0x40 + 8] == 0xff)
                ++count;
        *unused_entries = count;
    }
    u32 interrupt_state = OSDisableInterrupts();
    if (block[0] != 0 || (int)block[1] == -1)
        block[1] = 0;
    OSRestoreInterrupts(interrupt_state);
    return 0;
}
