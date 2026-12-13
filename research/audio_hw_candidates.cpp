#include "types.h"

extern "C" {

// 0x8007DB3C (24 bytes): read ARAM status and return the control-register address.
u32 func_8007DB3C() {
    volatile u32 *aram_control = (volatile u32 *)0xCC006000;
    (void)(*aram_control & 0x14u);
    return (u32)aram_control;
}

// 0x8007DB54 (20 bytes): wait for ARAM status, then acknowledge the set bits.
void func_8007DB54(volatile u32 *aram_control) {
    u32 status;
    do {
        status = *aram_control & 0x14u;
    } while (status == 0);
    *aram_control = status;
}

// 0x8007FAE0 (40 bytes): acknowledge status, wait briefly, then arm the DSP.
void func_8007FAE0() {
    volatile u32 *dsp_control = (volatile u32 *)0xCC006828;
    u32 status = *dsp_control & 5;
    *dsp_control = status;
    for (u32 delay = 0; delay < 6; ++delay) {
        __asm__ volatile("nop");
    }
    *dsp_control = status | 0xD0;
}

// 0x8007FB08 (20 bytes): wait until the DSP DMA busy flag clears.
__attribute__((noinline)) void func_8007FB08() {
    volatile u32 *dsp_dma_control = (volatile u32 *)0xCC006834;
    while ((*dsp_dma_control & 1) != 0) {
    }
}

// 0x8007FB1C (64 bytes): request a DSP response and return its high byte.
__attribute__((noinline)) u32 func_8007FB1C() {
    *(volatile u32 *)0xCC006838 = 0;
    *(volatile u32 *)0xCC006834 = 1;
    func_8007FB08();
    return *(volatile u32 *)0xCC006838 >> 24;
}

// 0x8007FB5C (52 bytes): submit one DSP word and wait for DMA completion.
void func_8007FB5C(u32 word) {
    *(volatile u32 *)0xCC006838 = word << 24;
    *(volatile u32 *)0xCC006834 = 5;
    func_8007FB08();
}

// 0x8007FB90 (60 bytes): request a DSP word and return the received word.
u32 func_8007FB90() {
    *(volatile u32 *)0xCC006838 = 0;
    *(volatile u32 *)0xCC006834 = 0x31;
    func_8007FB08();
    return *(volatile u32 *)0xCC006838;
}

// 0x8007FCBC (104 bytes): wait for DSP state, then submit a DMA transfer.
void func_8007FCBC(u32 command_address, u32 transfer_length) {
    func_8007FAE0();
    while (func_8007FB1C() == 0) {
    }
    u32 response;
    do {
        func_8007FAE0();
        response = func_8007FB1C();
    } while (response == 0xFF);
    func_8007FAE0();
    *(volatile u32 *)0xCC00682C = command_address;
    *(volatile u32 *)0xCC006830 = transfer_length;
    *(volatile u32 *)0xCC006834 = 3;
    func_8007FB08();
}

// 0x8007FD24 (316 bytes): synchronize the DSP and transmit a three-byte command.
void func_8007FD24(u32 command) {
    volatile u32 *dsp_control = (volatile u32 *)0xCC006828;
    *dsp_control = (*dsp_control & 5u) | 0xD0u;
    while (func_8007FB1C() == 0) {
    }
    u32 response;
    do {
        *dsp_control = (*dsp_control & 5u) | 0xD0u;
        response = func_8007FB1C();
    } while (response == 0xFF);
    *dsp_control = (*dsp_control & 5u) | 0xD0u;
    func_8007FB5C(3);
    func_8007FB5C(command >> 8);
    func_8007FB5C(command);
}

// 0x8007FD88 (112 bytes): submit a DSP transfer without waiting for completion.
void func_8007FD88(u32 command_address, u32 transfer_length) {
    func_8007FAE0();
    while (func_8007FB1C() == 0) {
    }
    u32 response;
    do {
        func_8007FAE0();
        response = func_8007FB1C();
    } while (response == 0xFF);
    func_8007FAE0();
    *(volatile u32 *)0xCC00682C = command_address;
    *(volatile u32 *)0xCC006830 = transfer_length;
    *(volatile u32 *)0xCC006834 = 7;
    *(volatile u32 *)0xCC006828 |= 0xC;
}

// 0x8007FDF8 (104 bytes): submit a DSP transfer and wait for completion.
void func_8007FDF8(u32 command_address, u32 transfer_length) {
    func_8007FAE0();
    while (func_8007FB1C() == 0) {
    }
    u32 response;
    do {
        func_8007FAE0();
        response = func_8007FB1C();
    } while (response == 0xFF);
    func_8007FAE0();
    *(volatile u32 *)0xCC00682C = command_address;
    *(volatile u32 *)0xCC006830 = transfer_length;
    *(volatile u32 *)0xCC006834 = 7;
    func_8007FB08();
}

void func_8007FBCC(u32 address);

// 0x8007FE60 (164 bytes): send flag-selected words followed by trailing bytes.
void func_8007FE60(const void *data, u32 flags) {
    func_8007FAE0();
    while (func_8007FB1C() == 0) {
    }
    u32 response;
    do {
        func_8007FAE0();
        response = func_8007FB1C();
    } while (response == 0xFF);
    func_8007FAE0();

    const u8 *bytes = (const u8 *)data;
    u32 word_bytes = flags & 0x1C;
    for (u32 offset = 0; offset < word_bytes; offset += 4) {
        u32 word = *(const u32 *)(bytes + offset);
        func_8007FBCC(word);
    }
    bytes += word_bytes;
    for (u32 offset = 0; offset < (flags & 3); ++offset)
        func_8007FB5C(bytes[offset]);
    for (u32 delay = 0; delay < 15; ++delay)
        __asm__ volatile ("nop");
    *(volatile u32 *)0xCC006828 &= 5;
}

// 0x8007FBCC (48 bytes): submit a DSP DMA address and wait for completion.
void func_8007FBCC(u32 address) {
    *(volatile u32 *)0xCC006838 = address;
    *(volatile u32 *)0xCC006834 = 0x35;
    func_8007FB08();
}

}

