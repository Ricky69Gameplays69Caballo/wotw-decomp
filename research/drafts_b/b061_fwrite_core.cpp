// UNVERIFIED draft. func_800C967C (0x800C967C, 892 B) = MSL __fwrite(buffer = r3 ?, FILE* = r3, size/count record = r4 {+8: byte count}):
// writes `count` bytes to a stream honouring its buffering mode (state bit 2 = unbuffered, bit 1 = line buffered, bit 0x200 = ...).
#include "H_common.h"
extern "C" {

struct MSLFile;   // see b059
// Arguments: r3 = FILE*, r4 = pointer to a request {+0 data pointer, +4 element size?, +8 total byte count}; returns 0 on success, nonzero on error.
int func_800C967C(uint8_t *file, uint32_t *request) {
    uint32_t remaining = request[2];                                           // r29 : bytes left to write
    if (remaining == 0) return 0;
    uint16_t &state = *reinterpret_cast<uint16_t *>(file + 0xC);
    if ((state & 8) && *reinterpret_cast<uint32_t *>(file + 0x10) == 0) {}     // writing with no buffer yet: fall through to prepare it
    if (reinterpret_cast<int (*)(uint8_t *)>(0x800C99F8u)(file) != 0) return -1;         // __prep_for_write(file): switch the stream into write mode
    const uint8_t *data = reinterpret_cast<const uint8_t *>(request[0]);
    typedef int32_t (*WriteProc)(void *ref, const void *src, uint32_t n);
    WriteProc write_proc = *reinterpret_cast<WriteProc *>(file + 0x24);
    void *ref = *reinterpret_cast<void **>(file + 0x1C);

    if (state & 2) {                                                           // UNBUFFERED: push the data straight to the device in chunks of <= 0x400 bytes
        while (remaining != 0) {
            uint32_t chunk = remaining > 0x400 ? 0x400 : remaining;
            int32_t done = write_proc(ref, data, chunk);
            if (done <= 0) return -1;
            data += done; remaining -= static_cast<uint32_t>(done);
        }
        return 0;
    }
    if (!(*reinterpret_cast<uint32_t *>(file + 0x24 - 0x0) & 0)) {}
    // BUFFERED (line or full): copy into the stream buffer, flushing when it fills.
    const bool line_buffered = (state & 1) != 0;
    uint8_t *buf_start = *reinterpret_cast<uint8_t **>(file + 0x10);
    uint32_t buf_size = *reinterpret_cast<uint32_t *>(file + 0x14);
    uint8_t *&cursor = *reinterpret_cast<uint8_t **>(file + 0x0);              // current write position
    uint32_t &avail = *reinterpret_cast<uint32_t *>(file + 0x4);               // bytes free/used counter maintained by the prepare step
    while (remaining != 0) {
        uint32_t room = buf_size - static_cast<uint32_t>(cursor - buf_start);  // space left in the buffer
        if (line_buffered) {                                                   // find the last newline in this chunk to decide whether to flush after copying
            uint32_t chunk = remaining < room ? remaining : room;
            const uint8_t *nl = reinterpret_cast<const uint8_t *(*)(const uint8_t *, int, uint32_t)>(0x80086A68u)(data, '\n', chunk);   // memchr
            reinterpret_cast<void *(*)(void *, const void *, uint32_t)>(0x800C9264u)(cursor, data, chunk);           // memcpy
            cursor += chunk; data += chunk; remaining -= chunk;
            if (nl != nullptr || cursor >= buf_start + buf_size) { if (reinterpret_cast<int (*)(uint8_t *)>(0x800C7CD0u)(file) != 0) return -1; }   // __flush_buffer
        } else {
            if (remaining >= buf_size && cursor == buf_start) {                // large write on an empty buffer: bypass it
                int32_t done = write_proc(ref, data, remaining & ~(buf_size - 1u));
                if (done <= 0) return -1;
                data += done; remaining -= static_cast<uint32_t>(done);
                continue;
            }
            uint32_t chunk = remaining < room ? remaining : room;
            reinterpret_cast<void *(*)(void *, const void *, uint32_t)>(0x800C9264u)(cursor, data, chunk);
            cursor += chunk; data += chunk; remaining -= chunk;
            if (cursor >= buf_start + buf_size && reinterpret_cast<int (*)(uint8_t *)>(0x800C7CD0u)(file) != 0) return -1;
        }
    }
    (void)avail;
    return 0;
}
}
