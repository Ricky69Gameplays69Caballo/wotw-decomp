// UNVERIFIED draft (OUTLINE of the phases and call structure only). func_800B2958 (0x800B2958, 5572 B, stack frame 0x188):
// the character/model container parser called by func_800AEE90 (b044).  It streams the file through the `read(buffer, bytes)` callback and
// allocates every table with 0x800B9E80 (aligned allocator: size, alignment, ctx).
#include "H_common.h"
extern "C" {

typedef void (*ReadFn)(void *dest, int bytes);

// Arguments: r3 = model object being built, r4 = read callback, r5 = allocator context, r6 = out-parameter block {+0 ?, +4 header-size / -1 on failure}.
void func_800B2958(uint8_t *model, ReadFn read, uint32_t alloc_ctx, int32_t *status) {
    // Phase 0: clear a 0x40 byte header scratch (memset) and initialise the 128 model slots with func_800B7B1C; build the temporary job (func_800B6AA8) used
    //          while parsing; call the read callback for the 0x?? byte file header and verify it (magic/version) -> on mismatch status[1] = -1 and return.
    // Phase 1: for every section id in the table-of-contents the loader checks offsets against -1 (absent). The sections, in file order, are
    //          (offset slots at header+0x10, +0x14, +0x18, +0x1C ... compared with -1):
    //            A  texture list      : count N (r22);  per texture: read a 0x?? byte descriptor, allocate pixel storage 0x800B9E80(size, 0x20, ctx), read pixels,
    //                                    DCStoreRange (0x80089D50);  keeps the largest/aligned size;  a palette block follows for indexed formats
    //            B  material list     : count M; per material the four flag bytes (0x80..0x83 of the stack copy) select shading features (compared against
    //                                    0x30 flags of the shared material table at header+0x14); builds TEV stage lists
    //            C  vertex-attribute arrays (positions, normals, colours, texcoords): size computed from counts, one aligned allocation each
    //            D  display lists     : each list is read to an aligned buffer, DCStoreRange'd and its GX command stream scanned for the vertex format
    //                                    (0x800B27D0 / 0x800B2870 helpers decode a list header), relocating internal pointers
    //            E  mesh/sub-mesh table: per mesh min/max of three byte-indices (0x60..0x65 stack scratch) giving the joint range used by the mesh;
    //                                    flags 0xFF / 0 are checked to decide if the mesh is skinned
    //            F  shape/morph data  (optional; guarded by status[...] & flag)
    // Phase 2: error handling: size mismatches call the log function 0x8008A9B4 ("bad joint count", "texture count mismatch" style messages) and
    //          the engine error reporter 0x800B9E08.
    // Phase 3: finalisation: stores the counts into the model object (+0x30/+0x32), links the materials to the texture table (func_800AE7A4), and
    //          returns the total number of bytes consumed through status[1].
    (void)model; (void)read; (void)alloc_ctx; (void)status;
}
}
