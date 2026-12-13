// UNVERIFIED draft. func_800ADFB8 = string::insert(position, char) (0x800ADFB8, 492 B) and func_800AEE90 = character/skeleton data loader (0x800AEE90, 760 B).
#include "H_common.h"
extern "C" {

struct SimpleString { char *data; char *cursor; uint32_t unused; char *capacity_end; };

// ---- func_800ADFB8(string = r3, position = r4, ch = r5) : inserts one character before `position`; returns the position of the inserted char
//   fast path: if cursor+1 < capacity_end, shift the tail [position, cursor] up by one byte (memmove 0x800C9264 with the destination position+1)
//   slow path: new capacity = (cursor-data) * 2 (at least 1 more) + 1; buffers > 0x80 bytes come from the heap (0x800C6F38), smaller from the
//   pool (0x800AD198); the head and the tail are copied around the new character; the old buffer is released and the three pointers are updated.
char *func_800ADFB8(SimpleString *s, char *position, char ch) {
    char *insert_at = position;
    if (s->cursor + 1 < s->capacity_end) {                                   // room for one more byte
        s->cursor[1] = '\0';                                                  // new terminator
        const int tail = static_cast<int>(s->cursor - position);
        if (tail != 0) reinterpret_cast<void (*)(char *, const char *, int)>(0x800C9264u)(position + 1, position, tail);   // memmove(position+1, position, tail)
        *position = ch;
        s->cursor += 1;
        return insert_at;
    }
    const int used = static_cast<int>(s->cursor - s->data);
    const int grow = used < 1 ? 1 : used;                                     // min(1, used) selection through the two stack temporaries
    const int new_capacity = used + grow + 1;
    char *buffer = nullptr;
    if (new_capacity != 0) {
        buffer = (new_capacity > 0x80) ? reinterpret_cast<char *(*)(int)>(0x800C6F38u)(new_capacity)
                                       : reinterpret_cast<char *(*)(int)>(0x800AD198u)(new_capacity);
    }
    char *write = buffer;
    if (position != s->data) write = reinterpret_cast<char *(*)(char *, const char *, int)>(0x800C9264u)(buffer, s->data, static_cast<int>(position - s->data)) + (position - s->data);   // head
    if (write != nullptr) *write = ch;                                        // the new character (kept in a temporary across the EH region)
    char *tail_dest = write + 1;
    char *end;
    if (s->cursor != position) end = reinterpret_cast<char *(*)(char *, const char *, int)>(0x800C9264u)(tail_dest, position, static_cast<int>(s->cursor - position)) + (s->cursor - position);
    else end = tail_dest;
    *end = '\0';
    if (s->data != nullptr) {                                                 // release the old storage
        const int old_size = static_cast<int>(s->capacity_end - s->data);
        if (old_size > 0x80) reinterpret_cast<void (*)(char *)>(0x800C6FC8u)(s->data); else reinterpret_cast<void (*)(char *)>(0x800ACF24u)(s->data);
    }
    s->cursor = end;
    s->capacity_end = buffer + new_capacity;
    s->data = buffer;
    return write;                                                             // r28 : position of the inserted character in the new buffer
}

// ---- func_800AEE90(object = r3, read = r4, alloc = r5) : loads a character model/animation container
//   `read(buffer, bytes)` pulls bytes from the source stream; `alloc` is the allocator context passed to 0x800B9E80 (aligned allocate: size, alignment, ctx).
//   Header layout (16 bytes): +0 uint16 meshCount @ object+0x30 ... ; the loader allocates three arrays and fixes up the internal pointers.
//   Fields written: +0x30 halfword (joint count), +0x32 halfword (mesh table entries), +0x34 joint table pointer, +0x38 mesh table pointer (16 byte records),
//   +0x3C.. 128 slots of 0x40 bytes (initialised with func_800B7B1C), +0x203C halfword and +0x2040 pointer cleared at the end.
int func_800AEE90(uint8_t *object, void (*read)(void *, int), uint32_t alloc) {
    U16(reinterpret_cast<uint32_t>(object) + 0x32) = 0; U32(reinterpret_cast<uint32_t>(object) + 0x38) = 0;
    U16(reinterpret_cast<uint32_t>(object) + 0x30) = 0; U32(reinterpret_cast<uint32_t>(object) + 0x34) = 0;
    for (int i = 0; i < 0x80; ++i) reinterpret_cast<void (*)(uint8_t *)>(0x800B7B1Cu)(object + 0x3C + 0x40 * i);       // clear the 128 instance slots
    U32(reinterpret_cast<uint32_t>(object) + 0x2040) = 0;
    int32_t ctx[2] = {0, -1};                                                  // stack scratch: ctx[1] receives the parsed header size (-1 = failure)
    reinterpret_cast<void (*)(uint8_t *, void (*)(void *, int), uint32_t, int32_t *)>(0x800B2958u)(object, read, alloc, ctx);   // parse (large routine, separate fallback)
    if (ctx[1] == -1) return 0;                                                // parse failed
    uint8_t header[0x10];
    read(header, 0x10);
    uint32_t consumed = static_cast<uint32_t>(ctx[1]) + 0x10;
    const uint32_t joint_bytes = *reinterpret_cast<uint32_t *>(header + 8) - *reinterpret_cast<uint32_t *>(header + 4);
    U16(reinterpret_cast<uint32_t>(object) + 0x30) = *reinterpret_cast<uint16_t *>(header + 0);
    U16(reinterpret_cast<uint32_t>(object) + 0x32) = *reinterpret_cast<uint16_t *>(header + 2);
    consumed += joint_bytes;
    uint32_t joints = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800B9E80u)(joint_bytes, 0x20, alloc);
    U32(reinterpret_cast<uint32_t>(object) + 0x34) = joints;
    read(reinterpret_cast<void *>(joints), static_cast<int>(joint_bytes));
    const uint32_t mesh_bytes = static_cast<uint32_t>(U16(reinterpret_cast<uint32_t>(object) + 0x32)) << 4;           // 16 byte records
    consumed += mesh_bytes;
    const uint32_t meshes = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800B9E80u)(mesh_bytes, 0x20, alloc);
    U32(reinterpret_cast<uint32_t>(object) + 0x38) = meshes;
    read(reinterpret_cast<void *>(meshes), static_cast<int>(mesh_bytes));
    const uint32_t mesh_count = U16(reinterpret_cast<uint32_t>(object) + 0x32);
    uint32_t vertex_total = 0, index_bytes = 0;
    for (uint32_t i = 0; i < mesh_count; ++i) {
        vertex_total += U16(meshes + 16 * i + 4);                               // per mesh: u16 at +4 (vertex count)
        index_bytes += static_cast<uint32_t>(U16(meshes + 16 * i + 2)) << 5;      // u16 at +2 (sub-mesh count) * 32
    }
    uint32_t sub_bytes = 0;
    for (uint32_t i = 0; i < mesh_count; ++i)
        for (uint32_t k = 0; k < U16(meshes + 16 * i + 2); ++k) sub_bytes += static_cast<uint32_t>(U16(reinterpret_cast<uint32_t>(object) + 0x30)) * 0xE;
    const uint32_t blob_bytes = vertex_total + index_bytes + sub_bytes;
    uint32_t blob = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t)>(0x800B9E80u)(blob_bytes, 0x10, alloc);
    consumed += blob_bytes;
    read(reinterpret_cast<void *>(blob), static_cast<int>(blob_bytes));
    // relocate every pointer stored in the mesh records and sub-mesh tables from file-relative to blob-relative addresses (0x800AF0A8..0x800AF114)
    for (uint32_t i = 0; i < mesh_count; ++i) {
        const uint32_t rec = meshes + 16 * i;
        U32(rec + 8)  = blob + (U32(rec + 8)  - consumed);
        U32(rec + 0xC) = blob + (U32(rec + 0xC) - consumed);
        for (uint32_t k = 0; k < U16(rec + 2); ++k) U32(U32(rec + 8) + 0x20 * k) = blob + (U32(U32(rec + 8) + 0x20 * k) - consumed);
    }
    U16(reinterpret_cast<uint32_t>(object) + 0x203C) = 0;
    U32(reinterpret_cast<uint32_t>(object) + 0x2040) = 0;
    reinterpret_cast<void (*)(uint8_t *)>(0x800AEA60u)(object);                // post-load setup (bounding data / material binding)
    if (header[0x14 - 0x10 + 0x0 + 0] & 8) {                                   // flags word (0x14(sp) in the original frame) bit 3: payload has trailing padding to a 4 byte boundary
        const uint32_t misalign = consumed & 3u;
        if (misalign != 0) { uint8_t pad[4]; read(pad, static_cast<int>(4 - misalign)); }
        reinterpret_cast<void (*)(uint8_t *, void (*)(void *, int), uint32_t)>(0x800BBB18u)(object, read, alloc);        // load the optional animation block
    }
    return 0;
}
}
