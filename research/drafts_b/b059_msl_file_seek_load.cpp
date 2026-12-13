// UNVERIFIED draft. MSL FILE layer:  func_800C7EF8 = _fseek (0x800C7EF8, 996 B),  func_800C8504 = __load_buffer (0x800C8504, 724 B),
// func_800C9C44 = tiny two-word object initialiser (0x800C9C44, 20 B... listed 740 B span).
#include "H_common.h"
extern "C" {

struct MSLFile {
    uint8_t *buffer_ptr;       // +0x00 current position inside the buffer
    uint32_t buffer_len;       // +0x04 valid bytes remaining in the buffer
    uint32_t pad8;
    uint16_t state;            // +0x0C flag bits: 1,2 = io mode bits, 4 = reading, 8 = writing, 0x10 = open for read, 0x20 = EOF, 0x40 = error, 0x400 = position known,
                               //        0x800 = position unknown (seek needed), 0x1000 = have cached position, 0x2000 = no buffer shortcut
    int16_t  handle;           // +0x0E
    uint8_t *buffer_start;     // +0x10
    uint32_t buffer_size;      // +0x14
    uint32_t pad18;
    void    *ref;              // +0x1C
    int32_t (*read_proc)(void *ref, void *dst, uint32_t n);     // +0x20
    int32_t (*write_proc)(void *ref, const void *src, uint32_t n);   // +0x24
    int32_t (*seek_proc)(void *ref, int32_t offset, int32_t whence); // +0x28 (NULL: stream is not seekable)
    uint32_t pad2c;
    int32_t  ungetc_flag;      // +0x30
    uint32_t pad34;
    uint32_t ungetc_buf_start; // +0x38
    uint32_t ungetc_len;       // +0x3C
    uint8_t  pad40[0x14];
    uint32_t file_position;    // +0x54 cached position / preloaded buffer length
    uint32_t cached_pos;       // +0x58 cached ftell result
    struct MSLGlobals *globals;// +0x5C -> r13-0x7ED4 default
};
struct MSLGlobals { uint8_t pad[0x38]; int32_t ready; /* errno at +0 */ };
#define ERRNO_OF(f) (*reinterpret_cast<int32_t *>((f)->globals))

extern int32_t __flush_buffer(MSLFile *f);        // 0x800C7CD0
extern void    __prep_buffer(MSLFile *f);         // 0x800C835C
extern int32_t __get_file_pos(MSLGlobals *g, int16_t handle, void *out);     // 0x800C951C

// ---- _fseek(file = r3, offset = r4, whence = r5)   returns 0, or -1 with errno 0x1D (no seek proc) / 0x16 (bad whence)
int32_t _fseek(MSLFile *f, int32_t offset, int32_t whence) {
    if (f->globals == nullptr) f->globals = reinterpret_cast<MSLGlobals *>(U32(0x802613A0u - 0x7ED4u));
    if (f->globals->ready == 0) reinterpret_cast<void (*)(void)>(0x800C7E20u)();      // first-use library initialisation
    MSLGlobals *g = f->globals;
    if ((f->state & 0x01080000u) == 0x01080000u) __flush_buffer(f);                    // writing with pending data
    auto seek = f->seek_proc;
    if (seek == nullptr) { ERRNO_OF(f) = 0x1D; return -1; }
    int32_t position;                                                                  // r29 : absolute position of the "current" point
    bool have_pos = false;                                                             // r24
    if (whence == 1) {                                                                 // SEEK_CUR: need the current stream position
        __flush_buffer(f);
        if (f->state & 0x1000) position = static_cast<int32_t>(f->cached_pos);
        else { position = seek(f->ref, 0, 1); if (position == -1) return -1; }
        if (f->state & 4) {                                                            // reading: subtract the bytes still unread in the buffer
            position -= static_cast<int32_t>(f->buffer_len);
            if (f->ungetc_flag != 0) position -= static_cast<int32_t>(f->ungetc_len);
        } else if ((f->state & 8) && f->buffer_ptr != nullptr) position += static_cast<int32_t>(f->buffer_ptr - f->buffer_start);
        offset += position; whence = 0; have_pos = true;
    } else if (whence != 0 && whence != 2) { ERRNO_OF(f) = 0x16; return -1; }          // invalid whence
    (void)g; (void)have_pos;
    if (f->buffer_start == nullptr) __prep_buffer(f);                                   // make sure a buffer exists
    // Fast path: the target lies inside the currently loaded buffer window -> only move the buffer pointer (no device seek)
    if (!(f->state & 0x081A)) {
        if (!(f->state & 0x400)) {                                                      // position not yet known: query the device
            uint32_t info[8];
            if (!(seek == reinterpret_cast<decltype(seek)>(0x80090000u - 0x78B4u)) || f->handle < 0 || __get_file_pos(g, f->handle, info) != 0 ||
                (info[1] & 0xF000u) != 0x8000u) { f->state |= 0x800; goto slow; }       // not a regular file: positions unknowable
            f->state |= 0x400; f->file_position = 0x400;
        }
        if (whence != 0) {                                                               // SEEK_END: translate with the file length
            uint32_t info[8];
            if (__get_file_pos(g, f->handle, info) != 0) goto slow;
            position = static_cast<int32_t>(info[6] /* size */) + offset;
        } else position = offset;
        uint32_t window_start = static_cast<uint32_t>(f->cached_pos) - f->buffer_len;
        (void)window_start;
        if (!(f->state & 0x2000) && position >= static_cast<int32_t>(f->cached_pos - f->buffer_len /* chunk start */) && position < static_cast<int32_t>(f->cached_pos)) {
            f->buffer_ptr = f->buffer_start + (position - (f->cached_pos - f->buffer_len)); f->buffer_len = f->cached_pos - position; f->state &= ~0x20;
            return 0;
        }
    }
slow:
    f->state |= 0x800;
    // device seek aligned to the buffer size, then reload the buffer and skip into it
    uint32_t align_mask = ~(f->buffer_size - 1u);
    int32_t base = static_cast<int32_t>(static_cast<uint32_t>(offset) & align_mask);
    if (seek(f->ref, base, whence) == -1) goto fail;
    f->state &= ~0x20; f->buffer_len = 0;
    if (static_cast<uint32_t>(offset) - base != 0) {
        if (reinterpret_cast<int32_t (*)(MSLFile *)>(0x800C8504u)(f) != 0) goto fail;       // __load_buffer
        if (f->buffer_len < static_cast<uint32_t>(offset) - base) goto fail;
        f->buffer_len -= static_cast<uint32_t>(offset) - base; f->buffer_ptr += static_cast<uint32_t>(offset) - base;
    }
    return 0;
fail:
    ERRNO_OF(f) = ERRNO_OF(f);
    __flush_buffer(f);
    return -1;
}

// ---- __load_buffer(file = r3): refill the read buffer.  returns 0 on success, -1 on EOF/error (sets state bits 0x20 EOF / 0x40 error)
int32_t __load_buffer(MSLFile *f) {
    if (f->globals == nullptr) f->globals = reinterpret_cast<MSLGlobals *>(U32(0x802613A0u - 0x7ED4u));
    if (f->globals->ready == 0) reinterpret_cast<void (*)(void)>(0x800C7E20u)();
    f->buffer_len = 0;
    if (f->state & 0x20) return -1;                                                      // already at EOF
    if (!(f->state & 4)) {                                                               // not yet in reading mode
        if (!(f->state & 0x10)) return -1;                                               // file not open for reading
        if (f->state & 8) { if (__flush_buffer(f) != 0) return -1; f->state &= ~8; f->pad8 = 0; f->pad18 = 0; }   // leave write mode
        f->state |= 4;
    } else if (f->ungetc_flag != 0 && f->ungetc_len != 0) {                              // consume a pushed-back character first
        f->buffer_len = f->ungetc_len; f->buffer_ptr = reinterpret_cast<uint8_t *>(f->ungetc_buf_start);
        return 0;
    }
    if (f->buffer_start == nullptr) __prep_buffer(f);
    if (f->state & 3) reinterpret_cast<void (*)(MSLGlobals *, const char *)>(0x800C82DCu)(f->globals, reinterpret_cast<const char *>(0x80090000u - 0x7B1Cu));   // translate newlines / console flush
    f->buffer_ptr = f->buffer_start;
    int32_t got = f->read_proc(f->ref, f->buffer_start, f->buffer_size);
    f->buffer_len = static_cast<uint32_t>(got);
    f->state &= ~0x2000;
    if (got > 0) return 0;
    if (got == 0) { f->state |= 0x20; return -1; }                                       // EOF
    f->state |= 0x40; f->buffer_len = 0; return -1;                                      // read error
}

// ---- func_800C9C44(object = r3, value = r4): if object != NULL { object[0] = value; object[1] = &vtable_0x801E1B98 }
void func_800C9C44(uint32_t *object, uint32_t value) {
    if (object == nullptr) return;
    object[0] = value;
    object[1] = 0x80190000u - 0x0u + 0x1B98u - 0x0u;          // lis -0x7fe7 (0x80190000... as signed) + 0x1B98 : static descriptor table
}
}
