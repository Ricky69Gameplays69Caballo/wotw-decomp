// UNVERIFIED draft. Debug EXI link (the "DB" ring-buffer protocol on EXI channel 0 device 2):
//   DBWrite (0x800AC018, 1232 B incl. neighbours; the part drafted here is the function body 0x800AC018..0x800AC278),
//   DBGRead (0x800AC670, 220 B), DBGEXIImm (0x800AC7F8, 664 B: synchronous immediate transfer helper, a polling variant of b040's DBGEXIImm).
#include "H_common.h"
extern "C" {

#define EXI0 0xCC006800u
// EXI channel 0 registers: +0x28 = CPR (clock/chip select), +0x34 = CR (transfer control), +0x38 = DATA (immediate data)

// ---- DBGEXIImm(buffer = r3, length = r4 (1..4 after clamping), type = r5 (0 = read, 1 = write))  -- polls until done, returns 1
int DBGEXIImm_sync(uint8_t *buffer, int length, int type) {
    if (type != 0) {                                                       // write: pack bytes big-endian into DATA
        uint32_t packed = 0;
        for (int i = 0; i < length; ++i) packed |= static_cast<uint32_t>(buffer[i]) << ((3 - i) * 8);
        U32(EXI0 + 0x38) = packed;
    }
    U32(EXI0 + 0x34) = (static_cast<uint32_t>(type) << 2) | 1u | (static_cast<uint32_t>(length - 1) << 4);
    while (U32(EXI0 + 0x34) & 1u) {}                                       // wait for the transfer-start bit to clear
    if (type == 0) {                                                       // read: unpack DATA MSB first
        const uint32_t value = U32(EXI0 + 0x38);
        for (int i = 0; i < length; ++i) buffer[i] = static_cast<uint8_t>(value >> ((3 - i) * 8));
    }
    return 1;
}

// ---- DBWrite(buffer = r3, length = r4): sends `length` bytes into the host ring buffer.  Returns 0 (or exits through the retry loops).
//   Protocol: (a) select device (CPR = (CPR & 0x405) | 0xC0: device 2 at 8 MHz... ), send word 0x40000000 and read a 4 byte status; repeat while
//   status bit 1 (0x02) is set ("host busy"); (b) toggle a 1-bit sequence counter (byte at r13-0x7CF0): flag = (counter & 1) ? 0x1000 : 0;
//   (c) push the payload with func_800AC594(flag | 0x1C000 + ..., buffer, roundup4(length)) until it reports success; (d) send the
//   word ((seq << 16) | 0x1F000000 | length) & 0x1FFFFFFF | 0xC0000000 (header) retrying until the immediate write succeeds; (e) send the
//   0x40000000 status query again and repeat until bit 1 is clear.
int DBWrite(const uint8_t *buffer, uint32_t length) {
    const uint32_t ie = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    uint8_t &sequence = U8(0x802613A0u - 0x7CF0u);
    uint32_t status;
    do {
        U32(EXI0 + 0x28) = (U32(EXI0 + 0x28) & 0x405u) | 0xC0u;            // select
        uint32_t command = 0x40000000u;
        DBGEXIImm_sync(reinterpret_cast<uint8_t *>(&command), 2, 1);
        uint32_t reply;
        DBGEXIImm_sync(reinterpret_cast<uint8_t *>(&reply), 4, 0);
        U32(EXI0 + 0x28) &= 0x405u;                                        // deselect
        status = reply;
    } while (status & 2u);                                                 // wait until the host is ready
    ++sequence;
    const uint32_t flag = (sequence & 1u) ? 0x1000u : 0u;
    const uint32_t rounded = (length + 3u) & ~3u;
    while (!reinterpret_cast<int (*)(uint32_t, const uint8_t *, uint32_t)>(0x800AC594u)(flag | 0x1C000u | 0x10000u, buffer, rounded)) {}   // DBGWriteMailbox
    do {
        U32(EXI0 + 0x28) = (U32(EXI0 + 0x28) & 0x405u) | 0xC0u;
        uint32_t command = 0x40000000u;
        DBGEXIImm_sync(reinterpret_cast<uint8_t *>(&command), 2, 1);
        uint32_t reply;
        DBGEXIImm_sync(reinterpret_cast<uint8_t *>(&reply), 4, 0);
        U32(EXI0 + 0x28) &= 0x405u;
        status = reply;
    } while (status & 2u);
    // header word: sequence in bits 16.., 0x1F000000 marker, payload length, top bits 0xC0000000 (write command)
    uint32_t header = (((static_cast<uint32_t>(sequence) << 16) | 0x1F000000u | length) & 0x1FFFFFFFu) | 0xC0000000u;
    for (;;) {
        U32(EXI0 + 0x28) = (U32(EXI0 + 0x28) & 0x405u) | 0xC0u;
        const int bad = !DBGEXIImm_sync(reinterpret_cast<uint8_t *>(&header), 4, 1);
        U32(EXI0 + 0x28) &= 0x405u;
        if (!bad) break;
    }
    // final handshake: query status again until the host accepted the packet (bit 1 clear)
    do {
        U32(EXI0 + 0x28) = (U32(EXI0 + 0x28) & 0x405u) | 0xC0u;
        uint32_t command = 0x40000000u;
        const int bad1 = !DBGEXIImm_sync(reinterpret_cast<uint8_t *>(&command), 2, 1);
        uint32_t reply;
        const int bad2 = !DBGEXIImm_sync(reinterpret_cast<uint8_t *>(&reply), 4, 0);
        U32(EXI0 + 0x28) &= 0x405u;
        status = reply;
        if (bad1 || bad2) continue;
    } while (status & 2u);
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(ie);
    return 0;
}

// ---- DBGRead(address = r3, buffer = r4, length = r5): reads `length` bytes of host memory starting at `address` into `buffer`, 4 bytes at a time
//   Command word: ((address << 8) & 0x1FFF00... ) | 0x20000000 (read); after the command, each 4-byte immediate read is stored big-endian.
int DBGRead(uint32_t address, uint32_t *buffer, int length) {
    uint32_t command = ((address << 8) & 0x007FFF00u) | 0x20000000u;
    U32(EXI0 + 0x28) = (U32(EXI0 + 0x28) & 0x405u) | 0xC0u;
    int err = !DBGEXIImm_sync(reinterpret_cast<uint8_t *>(&command), 4, 1);
    while (U32(EXI0 + 0x34) & 1u) {}
    while (length != 0) {
        uint32_t word;
        err |= !DBGEXIImm_sync(reinterpret_cast<uint8_t *>(&word), 4, 0);
        while (U32(EXI0 + 0x34) & 1u) {}
        *buffer++ = word;
        length -= 4;
        if (length < 0) length = 0;
    }
    U32(EXI0 + 0x28) &= 0x405u;
    return !err;
}
}
