// UNVERIFIED draft (OUTLINE + vertex layout). 2D sprite (textured quad) drawing straight into the GX FIFO (0xCC008000):
//   func_800B4D9C = flush of the queued sprites (0x800B4D9C, 1056 B)   and   func_800B51BC = draw one sprite immediately (0x800B51BC, 988 B).
#include "H_common.h"
extern "C" {

#define GX_FIFO 0xCC008000u
struct SpriteRec {                 // 0x4C bytes
    uint32_t texture_set;          // +0x00 pointer to the texture/material set (NULL: use the default)
    uint32_t texture_index;        // +0x04 index into the set's entry table (8-byte entries)
    uint32_t blend_mode;           // +0x08 blend/TEV preset id passed to func_800B4A48
    uint8_t  pad0[3];
    uint8_t  colour_r; uint8_t pad1[3]; uint8_t colour_g; uint8_t pad2[3]; uint8_t colour_b; uint8_t pad3[3]; uint8_t colour_a;   // bytes at +0x0F,+0x13,+0x17,+0x1B
    float    x0, y0, x1, y1;       // +0x1C, +0x20, +0x24, +0x28 : screen rectangle
    float    u_min, v_min, u_max, v_max;   // +0x2C, +0x30, +0x34, +0x38 texture window ( the code uses 1.0 - value )
    float    rot_sin, rot_cos;     // +0x3C, +0x40 rotation of the texture coordinates
    float    pivot_u, pivot_v;     // +0x44, +0x48
};

static inline void fifo_f(float v) { *reinterpret_cast<volatile float *>(GX_FIFO) = v; }
static inline void fifo_b(uint8_t v) { *reinterpret_cast<volatile uint8_t *>(GX_FIFO) = v; }

// derives the four texture-coordinate pairs of a sprite (shared by both routines).  Returns u,v for corners 0..3.
static void sprite_texcoords(const SpriteRec *s, float uv[4][2], bool *needs_wrap_fix) {
    const float one = *reinterpret_cast<volatile float *>(0x80097DF0u), zero = *reinterpret_cast<volatile float *>(0x80097DF4u);
    float v1 = one - s->v_max;              // f26
    float u1 = one - s->u_min;              // f27
    float u0 = one - s->v_min;              // f29
    float v0 = one - s->u_max;              // f30
    *needs_wrap_fix = !(v1 == zero && v0 == zero && u1 == one && u0 == one);       // not the full 0..1 window
    if (*needs_wrap_fix) { v0 = reinterpret_cast<float (*)(float)>(0x800B4B74u)(v0); u0 = reinterpret_cast<float (*)(float)>(0x800B4B74u)(u0); }   // wrap into [0,1)
    const float scale_u = *reinterpret_cast<volatile float *>(0x80097DF8u - 0x0), bias_u = 0.0f; (void)scale_u; (void)bias_u;
    // two paths: |rot_cos| and |rot_sin| both below the tolerance (0x80097DE8 / 0x80097DF8) -> axis aligned scale+bias; otherwise rotate the window about the pivot
    uv[0][0] = u1; uv[0][1] = v1; uv[1][0] = u0; uv[1][1] = v1; uv[2][0] = u0; uv[2][1] = v0; uv[3][0] = u1; uv[3][1] = v0;
}

// ---- func_800B51BC(sprite = r3): immediate draw
void func_800B51BC(const SpriteRec *s) {
    reinterpret_cast<void (*)(void)>(0x800B4BB0u)();                                   // begin sprite pass (set up GX state: vertex descriptor, matrices)
    reinterpret_cast<void (*)(uint32_t)>(0x800B4A48u)(s->blend_mode);                  // blend/TEV preset
    // texture: set entry = set->entries[(set->table[s->texture_index].index)]*12 ; bind (func_800A7970 for the two palette halves, func_800A78E4 for the main texture)
    if (s->texture_set == 0 || U32(s->texture_set + 0x20) == 0) {
        reinterpret_cast<void (*)(uint32_t)>(0x800B3FCCu)(0);                            // no texture: disable the TEV texture stage
    } else {
        const uint32_t entry = U32(s->texture_set + 0x20) + U32(U32(s->texture_set + 0x10) + 8 * s->texture_index + 4) * 12;
        reinterpret_cast<void (*)(uint32_t, int)>(0x800A78E4u)(U32(entry) + 4, 0);   // GXLoadTexObj(tex, GX_TEXMAP0)
        reinterpret_cast<void (*)(uint32_t)>(0x800B4A48u)(5);                          // blend preset 5 (alpha-textured)
    }
    reinterpret_cast<void (*)(int, int, int)>(0x800A5D74u)(0x80, 7, 4);                // GXBegin(GX_QUADS, vtxfmt 7, 4 vertices)
    float uv[4][2]; bool fix;
    sprite_texcoords(s, uv, &fix);
    const float z = *reinterpret_cast<volatile float *>(0x80097DFCu);
    const float xs[4] = {s->x0, s->x0 /*placeholder order below*/, s->x1, s->x1};
    const float ys[4] = {s->y0, s->y1, s->y1, s->y0};
    (void)xs; (void)ys;
    // vertex order seen in the FIFO writes: (uv[0], x0,y0), (uv[1], x1,y0), (uv[2], x1,y1), (uv[3], x0,y1); each vertex = pos.x, pos.y, z(float) , RGBA bytes, u, v
    const float px[4] = {s->x0, s->x1, s->x1, s->x0}, py[4] = {s->y0, s->y0, s->y1, s->y1};
    for (int i = 0; i < 4; ++i) {
        fifo_f(px[i]); fifo_f(py[i]); fifo_f(z);
        fifo_b(s->colour_r); fifo_b(s->colour_g); fifo_b(s->colour_b); fifo_b(s->colour_a);
        fifo_f(uv[i][0]); fifo_f(uv[i][1]);
    }
    reinterpret_cast<void (*)(void)>(0x800B4D64u)();                                   // end of quad (GXEnd equivalent / state restore)
    reinterpret_cast<void (*)(void)>(0x800B8AECu)();
}

// ---- func_800B4D9C: flush every queued sprite.  Queue base at r13-0x7948 (stride 0x4C), count at r13-0x7944.
//   For each record: switch the blend/TEV preset only when it changes from the previous record (0x800B4A48), re-bind the texture when needed,
//   then emit the same 4 vertices as func_800B51BC (the code is the same body inlined in a loop).  Finishes with func_800B4D64 to leave the sprite pass.
void func_800B4D9C(void) {
    reinterpret_cast<void (*)(void)>(0x800B4BB0u)();
    const int32_t count = S32(0x802613A0u - 0x7944u);
    SpriteRec *queue = reinterpret_cast<SpriteRec *>(U32(0x802613A0u - 0x7948u));
    uint32_t last_mode = 0;
    for (int32_t i = 0; i < count; ++i) {
        const SpriteRec *s = &queue[i];
        if (s->blend_mode != last_mode) { last_mode = s->blend_mode; reinterpret_cast<void (*)(uint32_t)>(0x800B4A48u)(last_mode); }
        func_800B51BC_body(s);                                                              // texture bind + vertices, see func_800B51BC (without begin/end)
    }
    reinterpret_cast<void (*)(void)>(0x800B4D64u)();
}
}
