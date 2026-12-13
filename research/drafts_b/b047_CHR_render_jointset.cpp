// UNVERIFIED draft (outline of control flow + the main data movements).
//   CHR_RenderSkinnedCharacterWithJointset (0x800B0BDC, 808 B) and func_800B10D0 (0x800B10D0, 1176 B incl. the GX display-list branch).
#include "H_common.h"
extern "C" {

// Render job pool (0x13C bytes per job): base pointer at r13-0x79C4 (0x8025xxxx pool), used count at r13-0x79C8, capacity at r13-0x7744,
// shared joint-palette copy pointer at r13-0x79B8, template palette at r13-0x79BC.
#define JOB_BASE   U32(0x80260000u - 0x79C4u + 0x0u - 0x0u)
static inline uint32_t &job_used()  { return *reinterpret_cast<uint32_t *>(0x802613A0u - 0x79C8u); }
static inline uint32_t &job_cap()   { return *reinterpret_cast<uint32_t *>(0x802613A0u - 0x7744u); }
static inline uint32_t &job_pool()  { return *reinterpret_cast<uint32_t *>(0x802613A0u - 0x79C4u); }
static inline uint32_t &shared_palette()  { return *reinterpret_cast<uint32_t *>(0x802613A0u - 0x79B8u); }
static inline uint32_t &palette_template(){ return *reinterpret_cast<uint32_t *>(0x802613A0u - 0x79BCu); }

// ---- CHR_RenderSkinnedCharacterWithJointset(jointset = r3 (optional 64-byte-per-joint override), model = r4, instance = r5)
//   queues one skinned-character draw: copies the instance state into a free job and optionally clones the supplied joint palette.
void CHR_RenderSkinnedCharacterWithJointset(const uint8_t *jointset, uint8_t *model, uint8_t *instance) {
    uint8_t *mesh_set = reinterpret_cast<uint8_t *>(U32(reinterpret_cast<uint32_t>(model) + 8));
    if (mesh_set == nullptr) return;                                                      // model without geometry
    if (job_used() >= job_cap()) { reinterpret_cast<void (*)(int)>(0x800B9E08u)(0xE); return; }       // pool exhausted: report error 0xE
    uint32_t mesh_index = U16(reinterpret_cast<uint32_t>(instance) + 0x22);               // instance->mesh
    if (mesh_index >= U32(reinterpret_cast<uint32_t>(model) + 0)) mesh_index = U16(reinterpret_cast<uint32_t>(model) + 2) - 1u;   // clamp to the last mesh
    const uint32_t job = job_pool() + job_used() * 0x13C;
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800B6AA8u)(job, 0, U32(reinterpret_cast<uint32_t>(model) + 0x14) + mesh_index * 0x34);   // init job from the mesh descriptor
    U8(job + 0x90) = U8(reinterpret_cast<uint32_t>(mesh_set) + mesh_index * 0x9C + 0x90);   // material flags byte
    if (U16(reinterpret_cast<uint32_t>(instance) + 0x26) & 0x10) U32(job + 0xC) |= 0x10000000u; else U32(job + 0xC) &= ~0x10000000u;   // double-sided flag from the instance
    for (int i = 0; i < 0x64; i += 4) U32(job + 0xC4 + i) = U32(reinterpret_cast<uint32_t>(instance) + i);                          // copy the 0x64 byte instance block
    U16(job + 0xC0) = static_cast<uint16_t>(mesh_index);
    U32(job + 0xBC) = reinterpret_cast<uint32_t>(model);
    U32(job + 0x138) = reinterpret_cast<uint32_t>(jointset);
    U32(job + 0x94) = job;
    U32(job + 0x134) = reinterpret_cast<uint32_t>(model);
    if (palette_template() != 0 && (U8(U32(job) + 0x30) & 4)) {                           // shared palette needed by this material
        if (shared_palette() == 0) {                                                       // first user: allocate and clone the template (0xF0+ bytes in 0x18 steps)
            shared_palette() = reinterpret_cast<uint32_t (*)(void)>(0x800B5B04u)();
            for (uint32_t i = 0; i < 0xF8; i += 4) U32(shared_palette() + i) = U32(palette_template() + i);
        }
        U32(job + 0x98) = shared_palette();
    }
    if (jointset != nullptr) {                                                             // private joint palette: clone it (joint_count * 64 bytes)
        const uint32_t joints = U16(reinterpret_cast<uint32_t>(model) + 0x30);
        void *copy = reinterpret_cast<void *(*)(uint32_t)>(0x800AEC50u)(joints);           // allocate a palette
        if (copy == nullptr) return;
        reinterpret_cast<void *(*)(void *, const void *, uint32_t)>(0x800827D0u)(copy, jointset, joints << 6);
        if (U8(reinterpret_cast<uint32_t>(instance) + 0x24) != 0xFF)
            reinterpret_cast<void (*)(void *, uint8_t *)>(0x800B0A28u)(copy, model);        // apply the instance's current animation to the copy
        U32(job + 0x138) = reinterpret_cast<uint32_t>(copy);
    }
    for (int k = 0; k < 8; ++k) U32(job + 0x9C + 4 * k) = 0;                                // material texture slots
    U16(job + 0xC2) = 0;
    if (U8(U32(U32(U32(job + 0x134) + 0x18)) + 8) == 1) U16(job + 0xC2) = 0x8000;           // skin type flag
    if (U32(reinterpret_cast<uint32_t>(instance) + 4) != 0) {                              // per-instance texture overrides (8 slots of 16-bit indices)
        const uint32_t overrides = U32(reinterpret_cast<uint32_t>(instance) + 4);
        for (int k = 0; k < 8; ++k) {
            const uint16_t index = U16(reinterpret_cast<uint32_t>(instance) + 8 + 2 * k);
            uint32_t texture = 0;
            if (index < U16(overrides + 6)) texture = U32(overrides + 0x20) + U32(U32(overrides + 0x10) + 8 * index + 4) * 12;
            U32(job + 0x9C + 4 * k) = texture;
        }
        U16(job + 0xC2) |= 1;
    }
    ++job_used();
}

// ---- func_800B10D0(character = r3, state = r4, f1 = scale): immediate-mode draw of a character instance
//   Branch A (model type byte == 1): for each of the `count` (state+0x15) attached parts, take part-transform index (state's byte list),
//     copy the 4x3 matrix from the character palette (character+0x138 + 64*index), scale its translation by 1/scale, concatenate with the camera matrix
//     (r13-0x7794 + 0x10) via func_800B7058 and write the resulting rows to the GX position matrix slot (0x801E... + 0x1D8), then draw the part (func_800A8BA0),
//     optionally (flag bit 0x80 of state+0x14) also the lighting matrix (func_80092928 / func_800A8BF0). Ends with func_800D14E4(state->0, state->4).
//   Branch B (any other model type): build a display list in the temporary display-list buffer (0x800B23F8 allocates 0xF*parts*... bytes), set up
//     the TEV/vertex format with func_800A4A78 / func_800A5270, run the inner emitter func_800B1568 and DCStoreRange the list (func_80089D50), then
//     call func_800D14E4 again with the same arguments and restore the vertex format.
void func_800B10D0(uint8_t *character, uint8_t *state, float scale) {
    const uint32_t part_model = U32(reinterpret_cast<uint32_t>(state));
    if (U8(U32(part_model + 8)) == 1) {
        const float inv_scale = *reinterpret_cast<volatile float *>(0x80097A3Cu) / scale;
        const uint32_t palette = U32(reinterpret_cast<uint32_t>(character) + 0x138);
        const uint8_t count = U8(reinterpret_cast<uint32_t>(state) + 0x15);
        const uint8_t *list = reinterpret_cast<const uint8_t *>(U32(U32(part_model + 0xC)) /* byte list base */ );
        (void)palette; (void)count; (void)list; (void)inv_scale;
        // per part: matrix = camera * (palette[part] with translation * inv_scale) ; GXLoadPosMtxImm ; draw ; free joint-mtx slot
    } else {
        // display-list branch as described above
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800D14E4u)(U32(part_model), U32(part_model + 4));
}
}
