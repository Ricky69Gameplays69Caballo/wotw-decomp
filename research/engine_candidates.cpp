// Original GTJE5L rev 0 renderer / engine recovery. Behavioral reconstruction,
// not a claim of matching compiler output. Verified by tools/verify_engine.py.
#include "types.h"
typedef double f64;

namespace {
template<class T> inline T& at(u32 address) { return *reinterpret_cast<T*>(address); }
#pragma STDC FP_CONTRACT ON
inline f32 fused_multiply_add(f32 a, f32 b, f32 c) { return a * b + c; }
inline f32 fused_multiply_subtract(f32 a, f32 b, f32 c) { return a * b - c; }
#pragma STDC FP_CONTRACT DEFAULT
inline u32 ppc_shift_one(u32 shift) {
    shift &= 63;
    return shift < 32 ? (1u << shift) : 0;
}
inline u32 ppc_arithmetic_shift(u32 value, u32 shift) {
    shift &= 63;
    if (shift >= 32) return (value & 0x80000000u) ? 0xFFFFFFFFu : 0;
    return static_cast<u32>(static_cast<s32>(value) >> shift);
}
struct TreeNode {
    u32 colour;
    TreeNode* parent;
    TreeNode* left;
    TreeNode* right;
};
inline u8 shadow_channel(s32 input) {
    // PPC addi wraps before the signed clamp, including INT_MIN inputs.
    s32 adjusted = static_cast<s32>(static_cast<u32>(input) - 24u);
    if (adjusted < 0) adjusted = 0;
    return adjusted <= 126 ? static_cast<u8>(adjusted * 2) : 255;
}
inline void gx_bp_command(u32 word) {
    at<volatile u8>(0xCC008000) = 0x61;
    at<volatile u32>(0xCC008000) = word;
}
inline void gx_texture_tile_shifts(u32 format, u32& width, u32& height) {
    // Recovered from the three identical format dispatch tables in the DOL.
    switch (format) {
    case 0: case 8: case 14: case 32: case 48:
        width = 3; height = 3; break;
    case 1: case 2: case 9: case 17: case 34: case 39: case 40: case 41:
    case 42: case 57: case 58:
        width = 3; height = 2; break;
    case 3: case 4: case 5: case 6: case 10: case 19: case 22: case 35:
    case 43: case 44: case 60:
        width = 2; height = 2; break;
    default:
        width = 0; height = 0; break;
    }
}
inline void gx_channel_colour(s32 channel, const u8* colour, u32 offset, u32 command) {
    if (static_cast<u32>(channel) > 5) return;
    u32 gx = at<u32>(0x8025AAA8);
    u32 bank = static_cast<u32>(channel) & 1u;
    u32 value;
    if (channel < 2)
        value = (*reinterpret_cast<const u32*>(colour) & 0xFFFFFF00u) |
                (at<u32>(gx + offset + bank * 4u) & 255u);
    else if (channel < 4)
        value = (at<u32>(gx + offset + bank * 4u) & 0xFFFFFF00u) | colour[3];
    else value = *reinterpret_cast<const u32*>(colour);
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = command + bank;
    at<volatile u32>(0xCC008000) = value;
    at<u16>(gx + 2) = 1;
    at<u32>(gx + offset + bank * 4u) = value;
}
inline u32 gx_tev_operation(u32 old, u32 operation, u32 bias, u32 scale, u32 clamp, u32 output) {
    u32 value = (old & ~0xFF0000u) | ((operation & 1u) << 18) |
                ((clamp & 1u) << 19) | ((output & 3u) << 22);
    if (static_cast<s32>(operation) <= 1)
        value |= ((scale & 3u) << 20) | ((bias & 3u) << 16);
    else value |= ((operation << 19) & 0x300000u) | 0x30000u;
    return value;
}
inline void gx_field(u32 address, u32 value, u32 shift, u32 width) {
    u32 mask = ((1u << width) - 1u) << shift;
    at<volatile u32>(address) = (at<volatile u32>(address) & ~mask) | ((value << shift) & mask);
}
inline void gx_vcd_attribute(u32 gx, u32 attribute, u32 type) {
    if (attribute <= 8) gx_field(gx + 0x14, type, attribute, 1);
    else if (attribute == 9) gx_field(gx + 0x14, type, 9, 2);
    else if (attribute == 10 || attribute == 25) {
        u32 selected = attribute == 10 ? 0x4D4 : 0x4D5;
        if (type) {
            at<u8>(gx + selected) = 1;
            at<u8>(gx + (attribute == 10 ? 0x4D5 : 0x4D4)) = 0;
            at<u32>(gx + 0x4D0) = type;
        } else at<u8>(gx + selected) = 0;
    } else if (attribute == 11 || attribute == 12)
        gx_field(gx + 0x14, type, attribute == 11 ? 13 : 15, 2);
    else if (attribute >= 13 && attribute <= 20) gx_field(gx + 0x18, type, (attribute - 13) * 2, 2);
}
inline void gx_finish_vcd(u32 gx) {
    u32 normal = at<u8>(gx + 0x4D4) || at<u8>(gx + 0x4D5) ? at<u32>(gx + 0x4D0) : 0;
    gx_field(gx + 0x14, normal, 11, 2);
    at<u32>(gx + 0x5AC) |= 8u;
}
struct GxVatFields { u32 countAddress, countShift, fractionAddress, fractionShift; };
inline bool gx_vat_layout(u32 gx, u32 format, u32 attribute, GxVatFields& out) {
    u32 a = gx + 0x1C + format * 4u, b = gx + 0x3C + format * 4u, c = gx + 0x5C + format * 4u;
    if (attribute == 9) out = {a, 0, a, 4};
    else if (attribute == 11) out = {a, 13, 0, 0};
    else if (attribute == 12) out = {a, 17, 0, 0};
    else if (attribute == 13) out = {a, 21, a, 25};
    else if (attribute >= 14 && attribute <= 17) {
        u32 shift = (attribute - 14) * 9;
        out = {b, shift, attribute == 17 ? c : b, attribute == 17 ? 0 : shift + 4};
    } else if (attribute >= 18 && attribute <= 20) {
        u32 shift = 5 + (attribute - 18) * 9;
        out = {c, shift, c, shift + 4};
    } else return false;
    return true;
}
inline void gx_vat_attribute(u32 gx, u32 format, u32 attribute, u32 count, u32 type, u32 fraction) {
    if (attribute == 10 || attribute == 25) {
        u32 a = gx + 0x1C + format * 4u;
        gx_field(a, type, 10, 3);
        gx_field(a, count == 2 ? 1 : count, 9, 1);
        gx_field(a, count == 2 ? 1 : 0, 31, 1);
        return;
    }
    GxVatFields fields;
    if (!gx_vat_layout(gx, format, attribute, fields)) return;
    gx_field(fields.countAddress, count, fields.countShift, 1);
    gx_field(fields.countAddress, type, fields.countShift + 1, 3);
    if (fields.fractionAddress) gx_field(fields.fractionAddress, fraction, fields.fractionShift, 5);
}
inline void gx_finish_vat(u32 gx, u32 format) {
    at<u32>(gx + 0x5AC) |= 16u;
    at<u8>(gx + 0x5AB) |= static_cast<u8>(ppc_shift_one(format));
}
}

extern "C" {

// 800B4018: clear interface transform and its enable/auxiliary flags.
void func_800B4018() {
    f32 zero = at<f32>(0x800F7D48);
    at<f32>(0x801F7930) = zero;
    at<u32>(0x801F7920) = 0;
    at<u32>(0x801F7934) = 0;
    at<f32>(0x801F7924) = zero;
    at<f32>(0x801F7928) = zero;
    at<f32>(0x801F792C) = zero;
}

// 800B4B74: conditional interface coordinate adjustment, including one FMA.
f32 func_800B4B74(f32 value) {
    if (at<u32>(0x801886C4) == 0) return value;
    f32 origin = at<f32>(0x800F7DB4);
    value = value + value;
    value = value - origin;
    value = fused_multiply_add(value, at<f32>(0x800F7DB8), origin);
    return value * at<f32>(0x800F7DBC);
}

void PSR_SetNumberOfLightsStatic(u16* environment, u32 count) {
    environment[2] = static_cast<u16>(count);
    u32 mask = 0;
    // Only the low sixteen bits survive the original halfword store.
    for (u32 i = 0; i < (count & 0xffffu) && i < 16; ++i) mask |= 1u << i;
    environment[3] = static_cast<u16>(mask);
}

// 800ABDAC: retain the observable hardware read even when output is constant.
void func_800ABDAC(u32 processorInterrupt, u32 dspInterrupt) {
    if (processorInterrupt) {
        volatile u32& pi = at<volatile u32>(0xCC003000);
        u32 state = pi;
        pi = (state & 0x1000u) | 0x1000u;
    }
    if (dspInterrupt) {
        volatile u32& dsp = at<volatile u32>(0xCC006828);
        u32 state = dsp;
        dsp = (state & 0x7F5u) | 8u;
    }
}

u32 CHR_ReturnSkinnedJointPosition(u32* output, const u8* character, u32, u32 joint) {
    u32 base = *reinterpret_cast<const u32*>(character + 0x34);
    if (!base) return 0;
    const u32* position = reinterpret_cast<const u32*>(base + joint * 0x38u + 4);
    // Load all components before writing: output may overlap the source.
    u32 x = position[0], z = position[2], y = position[1];
    output[2] = z;
    output[0] = x;
    output[1] = y;
    return 1;
}

void func_800B26E8(u16* values, s32 count) {
    for (s32 i = 0; i < count; ++i) {
        u16 value = values[i];
        values[i] = static_cast<u16>((value >> 8) | (value << 8));
    }
}

u32 func_800B425C(u32 index, const u8* shader) {
    if (!shader) return 0;
    u32 objects = *reinterpret_cast<const u32*>(shader + 0x20);
    if (!objects) return 0;
    u32 lookup = *reinterpret_cast<const u32*>(shader + 0x10);
    u32 mapped = at<u32>(lookup + index * 8u + 4);
    u32 texture = at<u32>(objects + mapped * 12u);
    return ppc_shift_one(at<u8>(texture + 0x25));
}

u32 func_800B42A4(u32 index, const u8* shader) {
    if (!shader) return 0;
    u32 objects = *reinterpret_cast<const u32*>(shader + 0x20);
    if (!objects) return 0;
    u32 lookup = *reinterpret_cast<const u32*>(shader + 0x10);
    u32 mapped = at<u32>(lookup + index * 8u + 4);
    u32 texture = at<u32>(objects + mapped * 12u);
    return ppc_shift_one(at<u8>(texture + 0x24));
}

s32 CHR_ReturnAnimWithID(const u8* character, s32 id) {
    u32 count = *reinterpret_cast<const u16*>(character + 0x32);
    u32 table = *reinterpret_cast<const u32*>(character + 0x38);
    for (u32 i = 0; i < count; ++i)
        if (static_cast<s32>(at<u16>(table + i * 16u)) == id)
            return static_cast<s16>(i);
    return -1;
}

// 800AD5F0: left rotation of the renderer's ordered resource tree.
void func_800AD5F0(TreeNode* node, TreeNode** root) {
    TreeNode* right = node->right;
    node->right = right->left;
    if (right->left) right->left->parent = node;
    right->parent = node->parent;
    if (node == *root) *root = right;
    else if (node == node->parent->left) node->parent->left = right;
    else node->parent->right = right;
    right->left = node;
    node->parent = right;
}

u32 func_800B7F84() {
    return at<u32>(0x801887E0) != 0 && at<u32>(0x801887E8) != 0 &&
           at<u32>(0x801887F0) != 0;
}

// 800B1B00: initialize a renderer buffer descriptor; preserve source aliasing.
void func_800B1B00(const u32* source, u32* output, u32 parameter) {
    output[0] = 0; output[3] = 0xFFFFFFFFu; output[1] = 0; output[2] = 0;
    u32 head = *source;
    output[15] = 0;
    output[4] = head; output[5] = reinterpret_cast<u32>(source); output[6] = parameter;
    for (u32 i = 7; i < 15; ++i) output[i] = 0;
}

TreeNode* func_800AD818(TreeNode* node) {
    if (node->right) {
        node = node->right;
        while (node->left) node = node->left;
        return node;
    }
    TreeNode* parent = node->parent;
    while (node == parent->right) { node = parent; parent = parent->parent; }
    if (node->right != parent) node = parent;
    return node;
}

void PSR_SFX_SetInterfaceAngle(f32 x, f32 y, f32 z, f32 w) {
    f32 epsilon = at<f32>(0x800F7D50);
    if (__builtin_fabsf(x) < epsilon && __builtin_fabsf(y) < epsilon) {
        at<u32>(0x801F7920) = 0;
        return;
    }
    at<f32>(0x801F7928) = y;
    at<u32>(0x801F7920) = 1;
    at<f32>(0x801F7930) = at<f32>(0x800F7D54) - w;
    at<f32>(0x801F7924) = x;
    at<f32>(0x801F792C) = z;
}

void PSR_SetAmbientLightStatic(u8* environment, f32 red, f32 green, f32 blue) {
    f32 scale = at<f32>(0x800F7E20);
    environment[3] = 255;
    environment[0] = static_cast<u8>(static_cast<s32>(red * scale));
    environment[1] = static_cast<u8>(static_cast<s32>(green * scale));
    environment[2] = static_cast<u8>(static_cast<s32>(blue * scale));
}

void PSR_SetShadowVolumeColour(s32 red, s32 green, s32 blue) {
    at<u8>(0x80188968) = shadow_channel(red);
    at<u8>(0x80188969) = shadow_channel(green);
    at<u8>(0x8018896A) = shadow_channel(blue);
}

// Batch 02: resource trees, animation transforms and renderer matrix primitives.
void func_800AD650(TreeNode* node, TreeNode** root) {
    TreeNode* left = node->left;
    node->left = left->right;
    if (left->right) left->right->parent = node;
    left->parent = node->parent;
    if (node == *root) *root = left;
    else if (node == node->parent->right) node->parent->right = left;
    else node->parent->left = left;
    left->right = node;
    node->parent = left;
}

TreeNode* func_800AD870(TreeNode* node) {
    if (node->colour == 0 && node->parent->parent == node) return node->right;
    if (node->left) {
        node = node->left;
        while (node->right) node = node->right;
        return node;
    }
    TreeNode* parent = node->parent;
    while (node == parent->left) { node = parent; parent = parent->parent; }
    return parent;
}

// Quaternion (x,y,z,w) to a homogeneous 4x4 rotation, no normalization.
void func_800AFC98(f32* matrix, const f32* quaternion) {
    f32 x = quaternion[0], y = quaternion[1], z = quaternion[2], w = quaternion[3];
    f32 xx2 = x + x, yy2 = y + y, zz2 = z + z;
    f32 xx = x * xx2, yy = y * yy2, zz = z * zz2;
    f32 wz = w * zz2, xz = x * zz2, wx = w * xx2;
    f32 yz = y * zz2, wy = w * yy2, xy = x * yy2;
    f32 zero = at<f32>(0x800F79A8), one = at<f32>(0x800F79A4);
    matrix[14] = zero; matrix[3] = zero; matrix[7] = zero;
    matrix[11] = zero; matrix[12] = zero; matrix[13] = zero; matrix[15] = one;
    matrix[4] = xy + wz; matrix[8] = xz - wy; matrix[9] = yz + wx;
    matrix[0] = one - (yy + zz); matrix[5] = one - (xx + zz);
    matrix[10] = one - (xx + yy); matrix[1] = xy - wz;
    matrix[2] = xz + wy; matrix[6] = yz - wx;
}

// Byte count for one tiled mip level, preserving PPC wrapping/shift behavior.
u32 func_800B272C(u32 width, u32 height, s32 bitsPerPixel, u32 mip) {
    width = ppc_arithmetic_shift(width, mip);
    height = ppc_arithmetic_shift(height, mip);
    if (bitsPerPixel == 4)
        return ppc_arithmetic_shift(((width + 7u) & ~7u) * ((height + 7u) & ~7u), 1);
    if (bitsPerPixel == 8) return ((width + 7u) & ~7u) * ((height + 3u) & ~3u);
    if (bitsPerPixel == 32) return (((width + 3u) & ~3u) * ((height + 3u) & ~3u)) << 2;
    return 0;
}

// Accumulate proportional-font glyph advances at the requested pixel height.
f32 func_800B4800(const u8* font, const u8* text, f32 height) {
    f32 size = static_cast<f32>(*reinterpret_cast<const u16*>(font + 0x900));
    f32 scale = height / size;
    f32 width = at<f32>(0x800F7D98);
    for (u32 i = 0; text[i] != 0; ++i) {
        u32 glyph = font[0x800 + text[i]];
        s32 advance;
        if (glyph == 255) advance = *reinterpret_cast<const u16*>(font + 0x902);
        else {
            const u8* metrics = font + glyph * 16;
            advance = static_cast<s32>(*reinterpret_cast<const u16*>(metrics + 10)) -
                      static_cast<s32>(*reinterpret_cast<const u16*>(metrics + 6)) +
                      *reinterpret_cast<const s16*>(font + 0x904);
        }
        f32 scaled = scale * static_cast<f32>(advance);
        width = fused_multiply_add(scaled, *reinterpret_cast<const f32*>(font + 0x908), width);
    }
    return width;
}

void func_800B6AA8(u8* object, const f32* matrix, const u8* shader) {
    *reinterpret_cast<u32*>(object) = reinterpret_cast<u32>(shader);
    f32 scale = *reinterpret_cast<const f32*>(shader + 0x2C);
    f32* transform = reinterpret_cast<f32*>(object + 0x10);
    for (u32 i = 0; i < 16; ++i)
        transform[i] = (i < 12 && (i & 3) != 3) ? matrix[i] * scale : matrix[i];
    *reinterpret_cast<u32*>(object + 0x98) = 0;
    *reinterpret_cast<u32*>(object + 0x0C) = 0;
    *reinterpret_cast<u32*>(object + 4) = 0;
    *reinterpret_cast<u32*>(object + 8) = 0;
    object[0x90] = 0;
    *reinterpret_cast<u32*>(object + 0x94) = 0;
}

void func_800B6B74(u8* object, const f32* matrix) {
    u32 shader = *reinterpret_cast<u32*>(object);
    f32 scale = at<f32>(shader + 0x2C);
    f32* transform = reinterpret_cast<f32*>(object + 0x10);
    for (u32 i = 0; i < 16; ++i)
        transform[i] = (i < 12 && (i & 3) != 3) ? matrix[i] * scale : matrix[i];
}

void func_800B6E14(f32* output, const f32* matrix, const f32* vector) {
    f32 result[4];
    for (u32 i = 0; i < 4; ++i) {
        f32 sum = vector[1] * matrix[4 + i];
        sum = fused_multiply_add(vector[0], matrix[i], sum);
        sum = fused_multiply_add(vector[2], matrix[8 + i], sum);
        result[i] = fused_multiply_add(vector[3], matrix[12 + i], sum);
    }
    for (u32 i = 0; i < 4; ++i) output[i] = result[i];
}

void func_800B6EE4(f32* output, const f32* a, const f32* b) {
    f32 result[9];
    for (u32 row = 0; row < 3; ++row) {
        for (u32 column = 0; column < 3; ++column) {
            f32 sum = a[row * 3 + 1] * b[3 + column];
            sum = fused_multiply_add(a[row * 3], b[column], sum);
            result[row * 3 + column] = fused_multiply_add(a[row * 3 + 2], b[6 + column], sum);
        }
    }
    for (u32 i = 0; i < 9; ++i) output[i] = result[i];
}

// Original sequential transpose (callers normally use distinct matrices).
void func_800B7438(f32* output, const f32* matrix) {
    for (u32 row = 0; row < 4; ++row)
        for (u32 column = 0; column < 4; ++column)
            output[row * 4 + column] = matrix[column * 4 + row];
}

f32 func_800B74BC(const f32* m) {
    // Preserve the original cofactor grouping and single-precision FMA steps.
    f32 a = fused_multiply_subtract(m[0], m[6], m[2] * m[4]);
    f32 b = fused_multiply_subtract(m[9], m[15], m[11] * m[13]);
    f32 c = fused_multiply_subtract(m[0], m[5], m[1] * m[4]);
    f32 d = fused_multiply_subtract(m[10], m[15], m[11] * m[14]);
    f32 sum = fused_multiply_subtract(c, d, a * b);
    f32 e = fused_multiply_subtract(m[9], m[14], m[10] * m[13]);
    f32 f = fused_multiply_subtract(m[1], m[7], m[3] * m[5]);
    f32 g = fused_multiply_subtract(m[0], m[7], m[3] * m[4]);
    f32 h = fused_multiply_subtract(m[8], m[15], m[11] * m[12]);
    f32 i = fused_multiply_subtract(m[8], m[14], m[10] * m[12]);
    f32 j = fused_multiply_subtract(m[1], m[6], m[2] * m[5]);
    sum = fused_multiply_add(g, e, sum);
    sum = fused_multiply_add(j, h, sum);
    f32 k = fused_multiply_subtract(m[2], m[7], m[3] * m[6]);
    f32 l = fused_multiply_subtract(m[8], m[13], m[9] * m[12]);
    sum = sum - f * i;
    return fused_multiply_add(k, l, sum);
}

void func_800B7B1C(u32* output) {
    const u32* identity = reinterpret_cast<const u32*>(0x800F7FF0);
    for (u32 i = 0; i < 16; ++i) output[i] = identity[i];
}

void func_800B7B8C(f32* output, const f32* rotation) {
    f32 zero = at<f32>(0x800F7FD0), one = at<f32>(0x800F7FD4);
    output[0] = rotation[0]; output[1] = rotation[1];
    f32 z = rotation[2]; output[3] = zero; output[2] = z;
    output[4] = rotation[3]; output[5] = rotation[4];
    z = rotation[5]; output[7] = zero; output[6] = z;
    output[8] = rotation[6]; output[9] = rotation[7];
    z = rotation[8]; output[15] = one; output[10] = z;
    output[14] = zero; output[11] = zero; output[12] = zero; output[13] = zero;
}

void func_800B7EC4(f32* output, f32 a, f32 b, f32 c, f32 d, f32 e,
                   f32 f, f32 g, f32 h, f32 i, f32 j) {
    f32 one = at<f32>(0x800F7FE8), zero = at<f32>(0x800F7FEC);
    f32 numerator = g * i;
    f32 ratio = j / a;
    f32 denominator = -h + i;
    f32 depthTranslation = fused_multiply_add(-f, h, numerator);
    f32 depthScale = (f - g) / denominator;
    depthTranslation = depthTranslation / denominator;
    f32 vertical = (-c) * ratio;
    f32 horizontal = b * ratio;
    output[15] = one;
    output[11] = zero; output[1] = zero; output[2] = zero; output[3] = zero;
    output[4] = zero; output[6] = zero; output[7] = zero;
    output[8] = zero; output[9] = zero;
    output[0] = horizontal * one; output[5] = vertical * one;
    output[10] = depthScale * one; output[12] = d * one;
    output[13] = e * one; output[14] = depthTranslation * one;
}

void func_800BA620(u8* output, u32 red, u32 green, u32 blue, u32 alpha, u32 x, u32 y) {
    *reinterpret_cast<f32*>(output + 0x10) = static_cast<f32>(x);
    *reinterpret_cast<f32*>(output + 0x14) = static_cast<f32>(y);
    output[0x18] = red <= 126 ? static_cast<u8>(red * 2) : 255;
    output[0x19] = green <= 126 ? static_cast<u8>(green * 2) : 255;
    output[0x1A] = blue <= 126 ? static_cast<u8>(blue * 2) : 255;
    output[0x1B] = alpha <= 126 ? static_cast<u8>(alpha * 2) : 255;
}

u32 func_800BAE78(u32 object, u32 slot) {
    u32 state = 0x801F7D64;
    u32 objectState = at<u32>(state + 0x1C) + object * 32u;
    u32 slots = at<u32>(state + 0x14);
    u32 flagAddress = slots + (at<u16>(objectState + 0x1C) + slot) * 4u;
    if (slot > at<u8>(objectState + 0x1E) || (at<u16>(flagAddress) & 2u) == 0) return 0;
    at<u16>(flagAddress) &= 0xFFFDu;
    u32 entry = at<u32>(state + 0x18) + (at<u16>(objectState + 0x1C) + slot) * 28u;
    at<u32>(entry + 0x10) = 0xFFFFFFFFu;
    u8 remaining = static_cast<u8>(at<u8>(objectState + 0x1F) - 1);
    at<u8>(objectState + 0x1F) = remaining;
    return remaining == 0;
}

// Batch 03: compose real renderer/animation paths out of recovered primitives.
void func_800B7058(f32* output, const f32* a, const f32* b) {
    f32 temporary[16];
    f32* destination = (output == a || output == b) ? temporary : output;
    for (u32 row = 0; row < 4; ++row) {
        for (u32 column = 0; column < 4; ++column) {
            f32 sum = a[row * 4 + 1] * b[4 + column];
            sum = fused_multiply_add(a[row * 4], b[column], sum);
            sum = fused_multiply_add(a[row * 4 + 2], b[8 + column], sum);
            destination[row * 4 + column] = fused_multiply_add(a[row * 4 + 3], b[12 + column], sum);
        }
    }
    if (destination == temporary)
        for (u32 i = 0; i < 16; ++i) output[i] = temporary[i];
}

void func_800B7C04(f32* output, const f32* m) {
    f32 a = fused_multiply_subtract(m[4], m[8], m[5] * m[7]);
    f32 b = fused_multiply_subtract(m[3], m[8], m[5] * m[6]);
    f32 c = fused_multiply_subtract(m[3], m[7], m[4] * m[6]);
    f32 determinant = fused_multiply_subtract(m[0], a, m[1] * b);
    determinant = fused_multiply_add(m[2], c, determinant);
    // The original threshold is double precision, although the determinant is f32.
    if (static_cast<f64>(__builtin_fabsf(determinant)) < at<f64>(0x800F7FD8)) return;
    f32 inverse[9];
    inverse[0] = a / determinant;
    inverse[1] = -fused_multiply_subtract(m[1], m[8], m[7] * m[2]) / determinant;
    inverse[2] = fused_multiply_subtract(m[1], m[5], m[4] * m[2]) / determinant;
    inverse[3] = -b / determinant;
    inverse[4] = fused_multiply_subtract(m[0], m[8], m[6] * m[2]) / determinant;
    inverse[5] = -fused_multiply_subtract(m[0], m[5], m[3] * m[2]) / determinant;
    inverse[6] = c / determinant;
    inverse[7] = -fused_multiply_subtract(m[0], m[7], m[6] * m[1]) / determinant;
    inverse[8] = fused_multiply_subtract(m[0], m[4], m[1] * m[3]) / determinant;
    for (u32 i = 0; i < 9; ++i) output[i] = inverse[i];
}

void func_800AEDA0() {
    u32 entries = at<u32>(0x80188640);
    for (u32 i = 0; i < 200; ++i) {
        u32 entry = entries + i * 40u;
        u16 pending = at<u16>(entry + 0x16);
        if (pending) {
            at<u16>(entry + 0x16) = static_cast<u16>(pending - 1);
            at<u32>(entry + 0x18) += pending;
        }
        u32 lifetime = at<u32>(entry + 0x18);
        if (lifetime) {
            --lifetime;
            at<u32>(entry + 0x18) = lifetime > 0xF000u ? 0xF000u : lifetime;
        }
    }
    u32 i = 200, capacity = at<u32>(0x801888BC);
    if (i >= capacity) return;
    entries = at<u32>(0x80188640);
    while (at<u16>(entries + i * 40u + 0x16)) {
        at<u16>(entries + i * 40u + 0x16) -= 1;
        i = static_cast<u16>(i + 1);
        if (i >= at<u32>(0x801888BC)) return;
    }
}

s32 func_800AF478(const u8* character, u32 animation, u16* cursor, s32 target) {
    u32 current = *cursor;
    if (static_cast<s32>(current) == target) return -1;
    if (*reinterpret_cast<const u16*>(character + 0x32) <= animation) return -1;
    u32 entry = *reinterpret_cast<const u32*>(character + 0x38) + animation * 16u;
    u32 frames = at<u16>(entry + 4);
    if (frames <= current || frames <= static_cast<u32>(target)) return -1;
    u32 mapping = at<u32>(entry + 12);
    do {
        current = static_cast<u16>(current + 1);
        if (current == frames) current = 0;
        u32 key = at<u8>(mapping + current);
        if (key != 255) {
            s32 event = at<s16>(at<u32>(entry + 8) + key * 32u + 16);
            if (event > -1) { *cursor = static_cast<u16>(current); return event; }
        }
    } while (static_cast<s32>(current) != target);
    *cursor = static_cast<u16>(current);
    return -1;
}

void CHR_UndoOverrideSkinnedCharacterShader(u8* character, const u32* saved) {
    u32* shader = reinterpret_cast<u32*>(*reinterpret_cast<u32*>(character + 0x10));
    for (u32 i = 0; i < *reinterpret_cast<u32*>(character + 0xC); ++i, shader += 2) {
        if (shader[0] == saved[0] && (shader[1] & 0x8000FFFFu) == (saved[1] | 0x80000000u)) {
            u32 first = saved[2], second = saved[3];
            shader[0] = first; shader[1] = second;
        }
    }
}

void CHR_OverrideSkinnedCharacterShader(u8* character, const u8* name,
                                       const u8* replacement, u32 index, u32* saved) {
    u32 table = *reinterpret_cast<const u32*>(replacement + 0x10);
    u32 value = at<u32>(table + index * 8u + 4);
    u32* shader = reinterpret_cast<u32*>(*reinterpret_cast<u32*>(character + 0x10));
    bool backedUp = false;
    u32 encoded = (index << 16) | value | 0x80000000u;
    for (u32 i = 0; i < *reinterpret_cast<u32*>(character + 0xC); ++i, shader += 2) {
        // Original code sign-extends bytes 1..3 before packing the shader name.
        u32 key = (static_cast<u32>(name[0]) << 24) |
                  (static_cast<u32>(static_cast<s32>(static_cast<s8>(name[1]))) << 16) |
                  (static_cast<u32>(static_cast<s32>(static_cast<s8>(name[2]))) << 8) |
                  static_cast<u32>(static_cast<s32>(static_cast<s8>(name[3])));
        if (shader[0] != key) continue;
        if (saved && !backedUp) {
            saved[1] = value; backedUp = true;
            saved[0] = reinterpret_cast<u32>(replacement);
            u32 first = shader[0], second = shader[1];
            saved[2] = first; saved[3] = second;
        }
        shader[1] = encoded;
        shader[0] = reinterpret_cast<u32>(replacement);
    }
}

void func_800BAF00(u32 object) {
    u32 state = 0x801F7D64;
    u32 record = at<u32>(state + 0x1C) + object * 32u;
    u32 length = at<u8>(record + 0x1E);
    for (s32 i = static_cast<s32>(length) - 1; i >= 0; --i)
        at<u16>(at<u32>(state + 0x14) + (at<u16>(record + 0x1C) + static_cast<u32>(i)) * 4u) = 0;
    u32 start = at<u16>(record + 0x1C), next = start + length;
    if (next < at<u32>(0x801888AC)) {
        u32 flag = at<u32>(state + 0x14) + next * 4u;
        if (!(at<u16>(flag) & 1u)) length += at<u16>(flag + 2);
    }
    while (start > 0 && !(at<u16>(at<u32>(state + 0x14) + (start - 1) * 4u) & 1u)) {
        --start; ++length;
    }
    at<u16>(at<u32>(state + 0x14) + start * 4u) = 0;
    at<u16>(at<u32>(state + 0x14) + start * 4u + 2) = static_cast<u16>(length);
    s32 minimum = at<s32>(state + 0x24);
    if (minimum > static_cast<s32>(start) || minimum == -1) at<u32>(state + 0x24) = start;
    u32 oldCount = at<u32>(state + 0x20);
    at<u32>(state + 0x20) = oldCount - 1;
    if (oldCount - 1 == 0) return;
    u32 source = at<u32>(state + 0x1C) + (oldCount - 1) * 32u;
    u32 destination = at<u32>(state + 0x1C) + object * 32u;
    for (u32 i = 0; i < 8; ++i) at<u32>(destination + i * 4) = at<u32>(source + i * 4);
}

void CHRI_InitCharacterFrame(u8* frame, const u8* character, u32 animation) {
    if (animation >= *reinterpret_cast<const u16*>(character + 0x32)) animation = 0;
    u32 table = *reinterpret_cast<const u32*>(character + 0x38);
    if (!table) return;
    u32 entry = table + animation * 16u;
    if (!entry) return;
    u32 address = reinterpret_cast<u32>(frame);
    if (at<s16>(address + 4) == -1) {
        s32 integer = static_cast<s32>(at<f32>(address));
        at<u16>(address + 4) = static_cast<u16>(integer);
        at<u16>(address + 6) = static_cast<u16>(static_cast<u32>(integer) + 1u);
        if (at<s16>(address + 6) > static_cast<s32>(at<u16>(entry + 2))) at<u16>(address + 6) = 0;
        at<f32>(address + 8) = at<f32>(address) - static_cast<f32>(at<s16>(address + 4));
    }
    if (at<s16>(address + 4) >= static_cast<s32>(at<u16>(entry + 4))) at<u16>(address + 4) = 0;
    if (at<s16>(address + 6) >= static_cast<s32>(at<u16>(entry + 4))) at<u16>(address + 6) = 0;
    u32 counter = 1;
    while (at<u8>(at<u32>(entry + 12) + static_cast<u32>(at<s16>(address + 6))) == 255) {
        u32 nextCounter = counter + 1;
        f32 blend = at<f32>(address + 8);
        at<u16>(address + 6) += 1;
        f32 ratio = static_cast<f32>(counter) / static_cast<f32>(static_cast<s32>(nextCounter));
        counter = static_cast<u16>(nextCounter);
        at<f32>(address + 8) = blend * ratio;
    }
    while (at<u8>(at<u32>(entry + 12) + static_cast<u32>(at<s16>(address + 4))) == 255) {
        u32 nextCounter = counter + 1;
        f32 oldCounter = static_cast<f32>(counter);
        counter = static_cast<u16>(nextCounter);
        f32 blend = at<f32>(address + 8);
        at<u16>(address + 4) -= 1;
        f32 ratio = oldCounter / static_cast<f32>(static_cast<s32>(nextCounter));
        f32 addition = at<f32>(0x800F7988) / static_cast<f32>(static_cast<s32>(counter));
        at<f32>(address + 8) = fused_multiply_add(blend, ratio, addition);
    }
    s32 first = at<s16>(address + 4), second = at<s16>(address + 6);
    at<u16>(address + 4) = at<u8>(at<u32>(entry + 12) + static_cast<u32>(first));
    at<u16>(address + 6) = at<u8>(at<u32>(entry + 12) + static_cast<u32>(second));
}

void func_800AE640(const u8* geometry, const u8* animation) {
    u32 index = *reinterpret_cast<const u32*>(animation);
    if (index >= *reinterpret_cast<const u32*>(geometry)) return;
    u32 object = *reinterpret_cast<const u32*>(geometry + 8) + index * 156u;
    u32 matrix = *reinterpret_cast<const u32*>(animation + 0x1C) + 0x70u;
    func_800B6B74(reinterpret_cast<u8*>(object), reinterpret_cast<const f32*>(matrix));
}

void func_800AE684(const u8* geometry, const u8* animation, s32 frame) {
    u32 index = *reinterpret_cast<const u32*>(animation);
    if (index >= *reinterpret_cast<const u32*>(geometry)) return;
    s32 start = *reinterpret_cast<const s32*>(animation + 4);
    if (start == -1) { func_800AE640(geometry, animation); return; }
    s32 offset = static_cast<s32>(static_cast<u32>(frame) - static_cast<u32>(start));
    if (offset < 0 || offset >= *reinterpret_cast<const s32*>(animation + 12)) return;
    u32 object = *reinterpret_cast<const u32*>(geometry + 8) + index * 156u;
    u32 matrix = *reinterpret_cast<const u32*>(animation + 0x1C) + static_cast<u32>(offset) * 64u;
    func_800B6B74(reinterpret_cast<u8*>(object), reinterpret_cast<const f32*>(matrix));
}

u32 func_800B2808(u32 width, u32 height, s32 bitsPerPixel, u32 levels) {
    u32 total = 0;
    for (u32 i = levels; i != 0; --i) total += func_800B272C(width, height, bitsPerPixel, i - 1);
    return total;
}

void func_800B7D6C(f32* output, f32 a, f32 b, f32 c, f32 d, f32 e,
                   f32 f, f32 g, f32 h, f32 i, f32, f32, f32 horizontal, f32 vertical) {
    f32 range = -f + g;
    f32 depthScale = i * h;
    f32 farProduct = f * i;
    f32 denominator = -h + i;
    f32 depthTranslation = fused_multiply_add(-g, h, farProduct);
    depthScale = (depthScale * range) / denominator;
    depthTranslation = depthTranslation / denominator;
    func_800B7B1C(reinterpret_cast<u32*>(output));
    output[5] = a; output[0] = a;
    output[15] = at<f32>(0x800F7FE0); output[14] = at<f32>(0x800F7FE4);
    output[10] = at<f32>(0x800F7FE0); output[11] = at<f32>(0x800F7FE4);
    f32 adjustment[16];
    func_800B7B1C(reinterpret_cast<u32*>(adjustment));
    adjustment[0] = b; adjustment[5] = c; adjustment[10] = depthScale;
    adjustment[12] = d; adjustment[13] = e; adjustment[14] = depthTranslation;
    func_800B7058(output, output, adjustment);
    output[0] = output[0] * horizontal;
    output[5] = output[5] * vertical;
    if (at<u32>(0x801887C8) == 1) output[0] = -output[0];
    output[5] = -output[5];
}

void GXInitLightPos(u8* light, f32 x, f32 y, f32 z) {
    *reinterpret_cast<f32*>(light + 0x28) = x;
    *reinterpret_cast<f32*>(light + 0x2C) = y;
    *reinterpret_cast<f32*>(light + 0x30) = z;
}

void GXInitLightColor(u8* light, const u32* colour) {
    *reinterpret_cast<u32*>(light + 12) = *colour;
}

void GXSetNumChans(u32 channels) {
    u32 gx = at<u32>(0x8025AAA8); // r13 - 0x68F8
    u32 genMode = (at<u32>(gx + 0x204) & ~0x70u) | ((channels << 4) & 0x70u);
    at<u32>(gx + 0x204) = genMode;
    volatile u8& fifoByte = at<volatile u8>(0xCC008000);
    volatile u32& fifoWord = at<volatile u32>(0xCC008000);
    fifoByte = 0x10;
    fifoWord = 0x1009;
    fifoWord = channels & 255u;
    at<u32>(gx + 0x5AC) |= 4u;
}

void PSR_SetDirectionalLightStatic(u8* environment, u32 index, f32 red, f32 green,
                                   f32 blue, f32 x, f32 y, f32 z) {
    u8* entry = environment + index * 80u + 8;
    f32 scale = at<f32>(0x800F7E24);
    entry[12] = static_cast<u8>(static_cast<s32>(red * scale));
    entry[13] = static_cast<u8>(static_cast<s32>(green * scale));
    entry[14] = static_cast<u8>(static_cast<s32>(blue * scale));
    entry[15] = 255;
    u32 colour = *reinterpret_cast<u32*>(entry + 12);
    GXInitLightColor(entry + 16, &colour);
    *reinterpret_cast<f32*>(entry) = x;
    *reinterpret_cast<f32*>(entry + 8) = z;
    *reinterpret_cast<f32*>(entry + 4) = y;
    f32 positionScale = at<f32>(0x800F7E28);
    GXInitLightPos(entry + 16, z * positionScale,
                  *reinterpret_cast<f32*>(entry) * positionScale, y * positionScale);
}

// Batch 04: original dynamic-light entry points and the display-copy pipeline.
void func_800B5CF8(u8* environment, f32 red, f32 green, f32 blue) {
    PSR_SetAmbientLightStatic(environment, red, green, blue);
}

void func_800B5D18(u16* environment, u32 count) {
    PSR_SetNumberOfLightsStatic(environment, count);
}

void func_800B5D38(u8* environment, u32 index, f32 red, f32 green, f32 blue,
                   f32 x, f32 y, f32 z) {
    PSR_SetDirectionalLightStatic(environment, index, red, green, blue, x, y, z);
}

void CHR_SetNumberOfLights(u32 count) {
    func_800B5D18(reinterpret_cast<u16*>(0x801F0218), count);
    at<u32>(0x80188644) = 0x801F0218;
    at<u32>(0x80188648) = 0;
}

void func_800B0B48(f32 red, f32 green, f32 blue) {
    func_800B5CF8(reinterpret_cast<u8*>(0x801F0218), red, green, blue);
    at<u32>(0x80188644) = 0x801F0218;
    at<u32>(0x80188648) = 0;
}

void CHR_SetDirectionalLight(u32 index, f32 red, f32 green, f32 blue,
                            f32 x, f32 y, f32 z) {
    func_800B5D38(reinterpret_cast<u8*>(0x801F0218), index, red, green, blue, x, y, z);
    at<u32>(0x80188644) = 0x801F0218;
    at<u32>(0x80188648) = 0;
}

void PSR_SetCurrentLightingEnv(u32 environment) {
    at<u32>(0x80188730) = environment;
}

void func_800B5AF4() {
    at<u32>(0x80188734) = 0;
}

void GXSetChanAmbColor(s32 channel, const u8* colour) {
    gx_channel_colour(channel, colour, 0xA8, 0x100A);
}

void GXSetChanMatColor(s32 channel, const u8* colour) {
    gx_channel_colour(channel, colour, 0xB0, 0x100C);
}

void GXSetDispCopyFrame2Field(u32 mode) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x1EC) = (at<u32>(gx + 0x1EC) & ~0x3000u) | ((mode << 12) & 0x3000u);
    at<u32>(gx + 0x1FC) &= ~0x3000u;
}

void GXSetCopyClamp(u32 clamp) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x1EC) = (at<u32>(gx + 0x1EC) & ~3u) | (clamp & 3u);
    at<u32>(gx + 0x1FC) = (at<u32>(gx + 0x1FC) & ~3u) | (clamp & 3u);
}

void GXSetCopyClear(const u8* colour, u32 depth) {
    u32 red = colour[0], alpha = colour[3];
    u32 gx = at<u32>(0x8025AAA8);
    gx_bp_command(0x4F000000u | red | (alpha << 8));
    u32 blue = colour[2], green = colour[1];
    gx_bp_command(0x50000000u | blue | (green << 8));
    gx_bp_command(0x51000000u | (depth & 0xFFFFFFu));
    at<u16>(gx + 2) = 0;
}

void GXSetCopyFilter(u32 antialias, const u8* samples, u32 verticalFilter, const u8* coefficients) {
    u32 sampleWords[4];
    for (u32 group = 0; group < 4; ++group) {
        u32 value = (group + 1u) << 24;
        if (antialias & 255u) {
            for (u32 i = 0; i < 6; ++i) value |= (samples[group * 6 + i] & 15u) << (i * 4);
        } else value |= 0x666666u;
        sampleWords[group] = value;
    }
    for (u32 i = 0; i < 4; ++i) gx_bp_command(sampleWords[i]);
    u32 first = 0x53000000, second = 0x54000000;
    if (verticalFilter & 255u) {
        for (u32 i = 0; i < 4; ++i) first |= (coefficients[i] & 63u) << (i * 6);
        for (u32 i = 0; i < 3; ++i) second |= (coefficients[i + 4] & 63u) << (i * 6);
    } else {
        first |= (21u << 12) | (22u << 18);
        second |= 21u;
    }
    gx_bp_command(first);
    gx_bp_command(second);
    at<u16>(at<u32>(0x8025AAA8) + 2) = 0;
}

void GXSetDispCopyGamma(u32 gamma) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x1EC) = (at<u32>(gx + 0x1EC) & ~0x180u) | ((gamma << 7) & 0x180u);
}

void GXCopyDisp(u32 destination, u32 clear) {
    u32 gx = at<u32>(0x8025AAA8);
    if (clear & 255u) {
        gx_bp_command(at<u32>(gx + 0x1D8) | 15u);
        gx_bp_command(at<u32>(gx + 0x1D0) & ~3u);
    }
    bool restorePixelFormat = false;
    if ((clear & 255u) || (at<u32>(gx + 0x1DC) & 7u) == 3u) {
        u32 pixelFormat = at<u32>(gx + 0x1DC);
        if (pixelFormat & 0x40u) {
            gx_bp_command(pixelFormat & ~0x40u);
            restorePixelFormat = true;
        }
    }
    gx_bp_command(at<u32>(gx + 0x1E0));
    gx_bp_command(at<u32>(gx + 0x1E4));
    gx_bp_command(at<u32>(gx + 0x1E8));
    gx_bp_command(0x4B000000u | ((destination >> 5) & 0x1FFFFFu));
    u32 control = at<u32>(gx + 0x1EC);
    control = (control & ~0x800u) | ((clear & 1u) << 11);
    control |= 0x4000u;
    control = (control & 0xFFFFFFu) | 0x52000000u;
    at<u32>(gx + 0x1EC) = control;
    gx_bp_command(control);
    if (clear & 255u) {
        gx_bp_command(at<u32>(gx + 0x1D8));
        gx_bp_command(at<u32>(gx + 0x1D0));
    }
    if (restorePixelFormat) gx_bp_command(at<u32>(gx + 0x1DC));
    at<u16>(at<u32>(0x8025AAA8) + 2) = 0;
}

// Batch 05: resource-tree insertion and texture / indirect-rendering state.
void func_800AD6B0(TreeNode* node, TreeNode** root) {
    node->colour = 0; // red
    while (node != *root && node->parent->colour == 0) {
        TreeNode* parent = node->parent;
        TreeNode* grandparent = parent->parent;
        if (parent == grandparent->left) {
            TreeNode* uncle = grandparent->right;
            if (uncle && uncle->colour == 0) {
                parent->colour = 1; uncle->colour = 1;
                grandparent->colour = 0; node = grandparent;
            } else {
                if (node == parent->right) { node = parent; func_800AD5F0(node, root); }
                node->parent->colour = 1;
                node->parent->parent->colour = 0;
                func_800AD650(node->parent->parent, root);
            }
        } else {
            TreeNode* uncle = grandparent->left;
            if (uncle && uncle->colour == 0) {
                parent->colour = 1; uncle->colour = 1;
                grandparent->colour = 0; node = grandparent;
            } else {
                if (node == parent->left) { node = parent; func_800AD650(node, root); }
                node->parent->colour = 1;
                node->parent->parent->colour = 0;
                func_800AD5F0(node->parent->parent, root);
            }
        }
    }
    (*root)->colour = 1;
}

void GXSetChanCtrl(u32 channel, u32 enable, u32 ambientSource, u32 materialSource,
                   u32 lights, u32 diffuseFunction, u32 attenuationFunction) {
    if (attenuationFunction == 0) diffuseFunction = 0;
    u32 control = ((enable & 1u) << 1) | (materialSource & 1u) |
                  ((ambientSource & 1u) << 6) | ((diffuseFunction & 3u) << 7) |
                  ((attenuationFunction != 2) ? 0x200u : 0) |
                  ((attenuationFunction != 0) ? 0x400u : 0) |
                  ((lights & 15u) << 2) | ((lights & 0xF0u) << 7);
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = (channel & 3u) + 0x100Eu;
    at<volatile u32>(0xCC008000) = control;
    if (channel == 4 || channel == 5) {
        at<volatile u8>(0xCC008000) = 0x10;
        at<volatile u32>(0xCC008000) = channel == 4 ? 0x1010 : 0x1011;
        at<volatile u32>(0xCC008000) = control;
    }
    at<u16>(at<u32>(0x8025AAA8) + 2) = 1;
}

void func_800A70C8(u32 format, u32* widthShift, u32* heightShift) {
    u32 width, height;
    gx_texture_tile_shifts(format, width, height);
    // The default branch stores height before width in the original code.
    // Both are zero there, including the aliased-output case.
    *widthShift = width; *heightShift = height;
}

u32 GXGetTexBufferSize(u32 width, u32 height, u32 format, u32 mipmap, u32 levels) {
    u32 widthShift, heightShift;
    gx_texture_tile_shifts(format, widthShift, heightShift);
    u32 bytesPerTile = (format == 6 || format == 22) ? 64 : 32;
    width &= 0xFFFFu; height &= 0xFFFFu;
    u32 widthRound = (1u << widthShift) - 1, heightRound = (1u << heightShift) - 1;
    if ((mipmap & 255u) != 1)
        return ((width + widthRound) >> widthShift) * ((height + heightRound) >> heightShift) * bytesPerTile;
    u32 total = 0;
    for (u32 i = 0; i < (levels & 255u); ++i) {
        total += ((width + widthRound) >> widthShift) * ((height + heightRound) >> heightShift) * bytesPerTile;
        if (width == 1 && height == 1) break;
        width = width > 1 ? width >> 1 : 1;
        height = height > 1 ? height >> 1 : 1;
    }
    return total;
}

void __GetImageTileCount(u32 format, u32 width, u32 height, u32* columns, u32* rows, u32* planes) {
    u32 widthShift, heightShift;
    gx_texture_tile_shifts(format, widthShift, heightShift);
    width &= 0xFFFFu; height &= 0xFFFFu;
    if (!width) width = 1;
    if (!height) height = 1;
    *columns = (width + (1u << widthShift) - 1) >> widthShift;
    *rows = (height + (1u << heightShift) - 1) >> heightShift;
    *planes = (format == 6 || format == 22) ? 2 : 1;
}

void GXInitTlutObj(u32* object, u32 image, u32 format, u32 entries) {
    object[0] = (format & 3u) << 10;
    object[1] = (object[1] & 0x00E00000u) | ((image >> 5) & 0x1FFFFFu) | 0x64000000u;
    *reinterpret_cast<u16*>(reinterpret_cast<u8*>(object) + 8) = static_cast<u16>(entries);
}

void GXInitTexCacheRegion(u8* region, u32 mipmap, u32 evenAddress, u32 evenSize,
                          u32 oddAddress, u32 oddSize) {
    // The original leaves a scratch register undefined for invalid evenSize.
    // Callers must supply the documented cache-size enum 0..2.
    u32 encodedSize = evenSize + 3;
    *reinterpret_cast<u32*>(region) = ((evenAddress >> 5) & 0x7FFFu) |
        ((encodedSize & 7u) << 15) | ((encodedSize & 7u) << 18);
    if (oddSize <= 2) encodedSize = oddSize + 3;
    else if (oddSize == 3) encodedSize = 0;
    *reinterpret_cast<u32*>(region + 4) = ((oddAddress >> 5) & 0x7FFFu) |
        ((encodedSize & 7u) << 15) | ((encodedSize & 7u) << 18);
    region[12] = static_cast<u8>(mipmap); region[13] = 1;
}

void GXInitTlutRegion(u32* region, u32 address, u32 size) {
    *region = (((address - 0x80000u) >> 9) & 0x3FFu) | ((size & 0x7FFu) << 10) | 0x65000000u;
}

void GXSetTevIndirect(u32 stage, u32 indirectStage, u32 format, u32 bias,
                      u32 matrix, u32 wrapS, u32 wrapT, u32 addPrevious,
                      u32 utcLod, u32 alphaSelection) {
    u32 control = (indirectStage & 3u) | ((format & 3u) << 2) | ((bias & 7u) << 4) |
                  ((alphaSelection & 3u) << 7) | ((matrix & 15u) << 9) |
                  ((wrapS & 7u) << 13) | ((wrapT & 7u) << 16) |
                  ((utcLod & 1u) << 19) | ((addPrevious & 1u) << 20) |
                  (((stage + 16u) & 255u) << 24);
    gx_bp_command(control);
    at<u16>(at<u32>(0x8025AAA8) + 2) = 0;
}

void GXSetIndTexCoordScale(u32 stage, u32 scaleS, u32 scaleT) {
    u32 gx = at<u32>(0x8025AAA8);
    if (stage < 4) {
        u32 reg = gx + 0x128 + (stage / 2) * 4;
        u32 shift = (stage & 1u) * 8;
        u32 value = (at<u32>(reg) & ~(255u << shift)) |
                    ((scaleS & 15u) << shift) | ((scaleT & 15u) << (shift + 4));
        value = (value & 0xFFFFFFu) | ((0x25u + stage / 2) << 24);
        at<u32>(reg) = value;
        gx_bp_command(value);
    }
    at<u16>(gx + 2) = 0;
}

void GXSetNumIndStages(u32 count) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x204) = (at<u32>(gx + 0x204) & ~0x70000u) | ((count & 7u) << 16);
    at<u32>(gx + 0x5AC) |= 6u;
}

void GXSetTevDirect(u32 stage) {
    GXSetTevIndirect(stage, 0, 0, 0, 0, 0, 0, 0, 0, 0);
}

void __GXSetIndirectMask(u32 mask) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x124) = (at<u32>(gx + 0x124) & 0xFFFFFF00u) | (mask & 255u);
    gx_bp_command(at<u32>(gx + 0x124));
    at<u16>(gx + 2) = 0;
}

void __GXFlushTextureState() {
    u32 gx = at<u32>(0x8025AAA8);
    gx_bp_command(at<u32>(gx + 0x124));
    at<u16>(gx + 2) = 0;
}

void GXInvalidateTexAll() {
    __GXFlushTextureState();
    gx_bp_command(0x66001000);
    gx_bp_command(0x66001100);
    __GXFlushTextureState();
}

void GXSetTevColor(u32 index, const u8* colour) {
    u32 redAlpha = colour[0] | (static_cast<u32>(colour[3]) << 12) |
                   (((index * 2u + 0xE0u) & 255u) << 24);
    u32 blueGreen = colour[2] | (static_cast<u32>(colour[1]) << 12) |
                    (((index * 2u + 0xE1u) & 255u) << 24);
    gx_bp_command(redAlpha);
    gx_bp_command(blueGreen);
    gx_bp_command(blueGreen);
    gx_bp_command(blueGreen);
    at<u16>(at<u32>(0x8025AAA8) + 2) = 0;
}

// Batch 06: colour/alpha material combiners and texture-stage routing.
void GXSetTevOp(u32 stage, u32 mode) {
    u32 table = 0x80187F08;
    u32 colour = at<u32>(table + mode * 4u + (stage == 0 ? 0 : 20));
    u32 alphaAddress = table + mode * 4u + (stage == 0 ? 40 : 60);
    u32 gx = at<u32>(0x8025AAA8), entry = gx + stage * 4u;
    colour = (at<u32>(entry + 0x130) & 0xFF000000u) | (colour & 0xFFFFFFu);
    gx_bp_command(colour);
    at<u32>(entry + 0x130) = colour;
    u32 alpha = (at<u32>(entry + 0x170) & 0xFF00000Fu) | (at<u32>(alphaAddress) & 0xFFFFF0u);
    gx_bp_command(alpha);
    at<u32>(entry + 0x170) = alpha;
    at<u16>(gx + 2) = 0;
}

void GXSetTevColorIn(u32 stage, u32 a, u32 b, u32 c, u32 d) {
    u32 gx = at<u32>(0x8025AAA8), address = gx + 0x130 + stage * 4u;
    u32 value = (at<u32>(address) & 0xFFFF0000u) | ((a & 15u) << 12) |
                ((b & 15u) << 8) | ((c & 15u) << 4) | (d & 15u);
    gx_bp_command(value);
    at<u32>(address) = value;
    at<u16>(gx + 2) = 0;
}

void GXSetTevAlphaIn(u32 stage, u32 a, u32 b, u32 c, u32 d) {
    u32 gx = at<u32>(0x8025AAA8), address = gx + 0x170 + stage * 4u;
    u32 value = (at<u32>(address) & ~0xFFF0u) | ((a & 7u) << 13) |
                ((b & 7u) << 10) | ((c & 7u) << 7) | ((d & 7u) << 4);
    gx_bp_command(value);
    at<u32>(address) = value;
    at<u16>(gx + 2) = 0;
}

void GXSetTevColorOp(u32 stage, u32 operation, u32 bias, u32 scale, u32 clamp, u32 output) {
    u32 gx = at<u32>(0x8025AAA8), address = gx + 0x130 + stage * 4u;
    u32 value = gx_tev_operation(at<u32>(address), operation, bias, scale, clamp, output);
    gx_bp_command(value);
    at<u32>(address) = value;
    at<u16>(gx + 2) = 0;
}

void GXSetTevAlphaOp(u32 stage, u32 operation, u32 bias, u32 scale, u32 clamp, u32 output) {
    u32 gx = at<u32>(0x8025AAA8), address = gx + 0x170 + stage * 4u;
    u32 value = gx_tev_operation(at<u32>(address), operation, bias, scale, clamp, output);
    gx_bp_command(value);
    at<u32>(address) = value;
    at<u16>(gx + 2) = 0;
}

void GXSetTevKColor(u32 index, const u8* colour) {
    u32 first = colour[0] | (static_cast<u32>(colour[3]) << 12) | 0x800000u |
                (((index * 2u + 0xE0u) & 255u) << 24);
    u32 second = colour[2] | (static_cast<u32>(colour[1]) << 12) | 0x800000u |
                 (((index * 2u + 0xE1u) & 255u) << 24);
    gx_bp_command(first);
    gx_bp_command(second);
    at<u16>(at<u32>(0x8025AAA8) + 2) = 0;
}

void GXSetTevKColorSel(u32 stage, u32 selector) {
    u32 gx = at<u32>(0x8025AAA8);
    u32 address = gx + 0x1B0 + (ppc_arithmetic_shift(stage, 1) << 2);
    u32 shift = (stage & 1u) ? 14 : 4;
    at<u32>(address) = (at<u32>(address) & ~(31u << shift)) | ((selector & 31u) << shift);
    gx_bp_command(at<u32>(address));
    at<u16>(gx + 2) = 0;
}

void GXSetTevKAlphaSel(u32 stage, u32 selector) {
    u32 gx = at<u32>(0x8025AAA8);
    u32 address = gx + 0x1B0 + (ppc_arithmetic_shift(stage, 1) << 2);
    u32 shift = (stage & 1u) ? 19 : 9;
    at<u32>(address) = (at<u32>(address) & ~(31u << shift)) | ((selector & 31u) << shift);
    gx_bp_command(at<u32>(address));
    at<u16>(gx + 2) = 0;
}

void GXSetTevSwapMode(u32 stage, u32 raster, u32 texture) {
    u32 gx = at<u32>(0x8025AAA8), address = gx + 0x170 + stage * 4u;
    at<u32>(address) = (at<u32>(address) & ~15u) | (raster & 3u) | ((texture & 3u) << 2);
    gx_bp_command(at<u32>(address));
    at<u16>(gx + 2) = 0;
}

void GXSetTevSwapModeTable(u32 index, u32 red, u32 green, u32 blue, u32 alpha) {
    u32 gx = at<u32>(0x8025AAA8), address = gx + 0x1B0 + index * 8u;
    at<u32>(address) = (at<u32>(address) & ~15u) | (red & 3u) | ((green & 3u) << 2);
    gx_bp_command(at<u32>(address));
    at<u32>(address + 4) = (at<u32>(address + 4) & ~15u) | (blue & 3u) | ((alpha & 3u) << 2);
    gx_bp_command(at<u32>(address + 4));
    at<u16>(gx + 2) = 0;
}

void GXSetAlphaCompare(u32 firstFunction, u32 firstReference, u32 operation,
                       u32 secondFunction, u32 secondReference) {
    u32 value = 0xF3000000u | (firstReference & 255u) | ((secondReference & 255u) << 8) |
                ((firstFunction & 7u) << 16) | ((secondFunction & 7u) << 19) | ((operation & 3u) << 22);
    gx_bp_command(value);
    at<u16>(at<u32>(0x8025AAA8) + 2) = 0;
}

void GXSetZTexture(u32 operation, u32 format, u32 bias) {
    u32 encoded = format == 17 ? 0 : (format == 19 ? 1 : 2);
    gx_bp_command(0xF4000000u | (bias & 0xFFFFFFu));
    gx_bp_command(0xF5000000u | encoded | ((operation & 3u) << 2));
    at<u16>(at<u32>(0x8025AAA8) + 2) = 0;
}

void GXSetTevOrder(u32 stage, s32 coordinate, u32 textureMap, u32 channel) {
    u32 gx = at<u32>(0x8025AAA8), entry = gx + stage * 4u;
    // This pair index truncates signed division toward zero, unlike K selectors.
    u32 pair = static_cast<u32>(static_cast<s32>(stage) / 2);
    u32 address = gx + 0x100 + pair * 4u;
    at<u32>(entry + 0x554) = textureMap;
    u32 map = textureMap & ~0x100u;
    if (map >= 8) map = 0;
    u32 bit = ppc_shift_one(stage);
    if (coordinate >= 8) {
        at<u32>(gx + 0x598) &= ~bit;
        coordinate = 0;
    } else at<u32>(gx + 0x598) |= bit;
    u32 shift = (stage & 1u) ? 12 : 0;
    u32 value = (at<u32>(address) & ~(0x3FFu << shift)) | (map << shift) |
                ((static_cast<u32>(coordinate) & 7u) << (shift + 3));
    u32 colour = channel == 255 ? 7 : at<u32>(0x80187F58 + channel * 4u);
    value |= (colour & 7u) << (shift + 7);
    if (textureMap != 255 && !(textureMap & 0x100u)) value |= 1u << (shift + 6);
    at<u32>(address) = value;
    gx_bp_command(value);
    at<u16>(gx + 2) = 0;
    at<u32>(gx + 0x5AC) |= 1u;
}

void GXSetNumTevStages(u32 count) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x204) = (at<u32>(gx + 0x204) & ~0x3C00u) | ((((count & 255u) - 1u) & 15u) << 10);
    at<u32>(gx + 0x5AC) |= 4u;
}

u32 GXSetTexRegionCallback(u32 callback) {
    u32 gx = at<u32>(0x8025AAA8), old = at<u32>(gx + 0x4C8);
    at<u32>(gx + 0x4C8) = callback;
    return old;
}

u32 GXSetTlutRegionCallback(u32 callback) {
    u32 gx = at<u32>(0x8025AAA8), old = at<u32>(gx + 0x4CC);
    at<u32>(gx + 0x4CC) = callback;
    return old;
}

// Batch 07: texture descriptor setup, real callback-driven loads and SU state.
void GXInitTexObj(u8* object, u32 image, u32 width, u32 height, u32 format,
                   u32 wrapS, u32 wrapT, u32 mipmap) {
    for (u32 i = 0; i < 32; ++i) object[i] = 0;
    u32 mode = (wrapS & 3u) | ((wrapT & 3u) << 2) | 16u;
    width &= 0xFFFFu; height &= 0xFFFFu;
    if (mipmap & 255u) {
        object[31] |= 1;
        mode |= (format - 8u <= 2u ? 5u : 6u) << 5;
        u32 largest = width > height ? width : height;
        // For a zero-sized image the original fctiwz is indefinite; only its
        // low byte survives, and is zero. Nonzero dimensions have exact levels.
        u32 maximumLod = largest ? (31u - static_cast<u32>(__builtin_clz(largest))) * 16u : 0;
        *reinterpret_cast<u32*>(object + 4) = (maximumLod & 255u) << 8;
    } else mode |= 4u << 5;
    *reinterpret_cast<u32*>(object) = mode;
    *reinterpret_cast<u32*>(object + 20) = format;
    *reinterpret_cast<u32*>(object + 8) = ((width - 1u) & 0x3FFu) |
        (((height - 1u) & 0x3FFu) << 10) | ((format & 15u) << 20);
    *reinterpret_cast<u32*>(object + 12) = (image >> 5) & 0x1FFFFFu;
    u32 widthShift, heightShift, loadFormat;
    switch (format & 15u) {
    case 0: case 8: widthShift = 3; heightShift = 3; loadFormat = 1; break;
    case 1: case 2: case 9: widthShift = 3; heightShift = 2; loadFormat = 2; break;
    case 6: widthShift = 2; heightShift = 2; loadFormat = 3; break;
    case 14: widthShift = 3; heightShift = 3; loadFormat = 0; break;
    default: widthShift = 2; heightShift = 2; loadFormat = 2; break;
    }
    object[30] = static_cast<u8>(loadFormat);
    u32 tiles = ((width + (1u << widthShift) - 1) >> widthShift) *
                ((height + (1u << heightShift) - 1) >> heightShift);
    *reinterpret_cast<u16*>(object + 28) = static_cast<u16>(tiles & 0x7FFFu);
    object[31] |= 2;
}

void GXInitTexObjCI(u8* object, u32 image, u32 width, u32 height, u32 format,
                     u32 wrapS, u32 wrapT, u32 mipmap, u32 palette) {
    GXInitTexObj(object, image, width, height, format, wrapS, wrapT, mipmap);
    object[31] &= 0xFDu;
    *reinterpret_cast<u32*>(object + 24) = palette;
}

u32 GXGetTexObjFmt(const u8* object) {
    return *reinterpret_cast<const u32*>(object + 20);
}

u32 GXGetTexObjMipMap(const u8* object) {
    return object[31] & 1u;
}

void GXLoadTexObjPreLoaded(u8* object, u32* region, u32 id) {
    const u32 sda = 0x802613A0;
    // These hardware-facing descriptors are updated as full words in the
    // original, even where only the command byte changes. Keep that width.
    volatile u32* words = reinterpret_cast<volatile u32*>(object);
    volatile u32* regionWords = region;
    words[0] = (words[0] & 0xFFFFFFu) | (static_cast<u32>(at<u8>(sda - 0x7D50 + id)) << 24);
    words[1] = (words[1] & 0xFFFFFFu) | (static_cast<u32>(at<u8>(sda - 0x7D48 + id)) << 24);
    words[2] = (words[2] & 0xFFFFFFu) | (static_cast<u32>(at<u8>(sda - 0x7D40 + id)) << 24);
    regionWords[0] = (regionWords[0] & 0xFFFFFFu) | (static_cast<u32>(at<u8>(sda - 0x7D38 + id)) << 24);
    regionWords[1] = (regionWords[1] & 0xFFFFFFu) | (static_cast<u32>(at<u8>(sda - 0x7D30 + id)) << 24);
    words[3] = (words[3] & 0xFFFFFFu) | (static_cast<u32>(at<u8>(sda - 0x7D28 + id)) << 24);
    gx_bp_command(words[0]); gx_bp_command(words[1]); gx_bp_command(words[2]);
    gx_bp_command(regionWords[0]); gx_bp_command(regionWords[1]); gx_bp_command(words[3]);
    if (!(object[31] & 2u)) {
        u32 gx = at<u32>(0x8025AAA8);
        volatile u32* palette = reinterpret_cast<u32* (*)(u32)>(at<u32>(gx + 0x4CC))(words[6]);
        palette[1] = (palette[1] & 0xFFFFFFu) | (static_cast<u32>(at<u8>(sda - 0x7D20 + id)) << 24);
        gx_bp_command(palette[1]);
    }
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x514 + id * 4u) = words[2];
    at<u32>(gx + 0x534 + id * 4u) = words[0];
    at<u32>(gx + 0x5AC) |= 1u;
    at<u16>(gx + 2) = 0;
}

void GXLoadTexObj(u8* object, u32 id) {
    u32 gx = at<u32>(0x8025AAA8);
    u32* region = reinterpret_cast<u32* (*)(u8*, u32)>(at<u32>(gx + 0x4C8))(object, id);
    GXLoadTexObjPreLoaded(object, region, id);
}

void GXLoadTlut(u32* object, u32 palette) {
    u32 gx = at<u32>(0x8025AAA8);
    u32* region = reinterpret_cast<u32* (*)(u32)>(at<u32>(gx + 0x4CC))(palette);
    __GXFlushTextureState();
    gx_bp_command(object[1]); gx_bp_command(region[0]);
    __GXFlushTextureState();
    object[0] = (object[0] & ~0x3FFu) | (region[0] & 0x3FFu);
    u32 first = object[0], second = object[1];
    region[1] = first; region[2] = second;
    region[3] = object[2];
}

void __SetSURegs(u32 texture, u32 coordinate) {
    u32 gx = at<u32>(0x8025AAA8), textureEntry = gx + texture * 4u;
    u32 coordinateEntry = gx + coordinate * 4u;
    u32 image = at<u32>(textureEntry + 0x514);
    at<u32>(coordinateEntry + 0xB8) = (at<u32>(coordinateEntry + 0xB8) & 0xFFFF0000u) | (image & 0x3FFu);
    at<u32>(coordinateEntry + 0xD8) = (at<u32>(coordinateEntry + 0xD8) & 0xFFFF0000u) | ((image >> 10) & 0x3FFu);
    u32 mode = at<u32>(textureEntry + 0x534);
    at<u32>(coordinateEntry + 0xB8) = (at<u32>(coordinateEntry + 0xB8) & ~0x10000u) |
        ((mode & 3u) == 1 ? 0x10000u : 0);
    at<u32>(coordinateEntry + 0xD8) = (at<u32>(coordinateEntry + 0xD8) & ~0x10000u) |
        (((mode >> 2) & 3u) == 1 ? 0x10000u : 0);
    gx_bp_command(at<u32>(coordinateEntry + 0xB8));
    gx_bp_command(at<u32>(coordinateEntry + 0xD8));
    at<u16>(gx + 2) = 0;
}

void __GXSetSUTexRegs() {
    u32 gx = at<u32>(0x8025AAA8);
    if (at<u32>(gx + 0x594) == 255) return;
    u32 general = at<u32>(gx + 0x204);
    u32 stages = ((general >> 10) & 15u) + 1;
    u32 indirectStages = (general >> 16) & 7u;
    u32 texture = 0, coordinate = 0;
    for (u32 i = 0; i < indirectStages; ++i) {
        if (i < 4) {
            u32 order = at<u32>(at<u32>(0x8025AAA8) + 0x120);
            texture = (order >> (i * 6)) & 7u;
            coordinate = (order >> (i * 6 + 3)) & 7u;
        }
        gx = at<u32>(0x8025AAA8);
        if (!(at<u32>(gx + 0x594) & (1u << coordinate))) __SetSURegs(texture, coordinate);
    }
    for (u32 stage = 0; stage < stages; ++stage) {
        gx = at<u32>(0x8025AAA8);
        u32 map = at<u32>(gx + 0x554 + stage * 4u) & ~0x100u;
        u32 order = at<u32>(gx + 0x100 + (stage / 2) * 4u);
        coordinate = (order >> ((stage & 1u) ? 15 : 3)) & 7u;
        if (map != 255 && !(at<u32>(gx + 0x594) & (1u << coordinate)) &&
            (at<u32>(gx + 0x598) & (1u << stage))) __SetSURegs(map, coordinate);
    }
}

void __GXSetTmemConfig(u32 mode) {
    for (u32 i = 0; i < 8; ++i) {
        u32 evenRegister = i < 4 ? 0x8C + i : 0xAC + i - 4;
        u32 oddRegister = i < 4 ? 0x90 + i : 0xB0 + i - 4;
        u32 step = (mode == 1 || mode == 2) ? 0x800 : 0x400;
        u32 even = 0xD8000 + i * step;
        u32 odd = 0xDC000 + i * step;
        if (mode == 2 && i >= 4) odd = 0xDC400 + (i - 4) * step;
        gx_bp_command((evenRegister << 24) | even);
        gx_bp_command((oddRegister << 24) | odd);
    }
}

void __GXSetGenMode() {
    u32 gx = at<u32>(0x8025AAA8);
    gx_bp_command(at<u32>(gx + 0x204));
    at<u16>(gx + 2) = 0;
}

void GXSetDispCopySrc(u32 left, u32 top, u32 width, u32 height) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x1E0) = 0x49000000u | (left & 0x3FFu) | ((top & 0x3FFu) << 10);
    at<u32>(gx + 0x1E4) = 0x4A000000u | ((width - 1u) & 0x3FFu) | (((height - 1u) & 0x3FFu) << 10);
}

void GXSetTexCopySrc(u32 left, u32 top, u32 width, u32 height) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x1F0) = 0x49000000u | (left & 0x3FFu) | ((top & 0x3FFu) << 10);
    at<u32>(gx + 0x1F4) = 0x4A000000u | ((width - 1u) & 0x3FFu) | (((height - 1u) & 0x3FFu) << 10);
}

void GXSetDispCopyDst(u32 width) {
    at<u32>(at<u32>(0x8025AAA8) + 0x1E8) = 0x4D000000u | (((width & 0x7FFFu) >> 4) & 0x3FFu);
}

void GXSetTexCopyDst(u32 width, u32 height, u32 format, u32 mipmap) {
    u32 gx = at<u32>(0x8025AAA8), encoded = format & 15u;
    at<u8>(gx + 0x200) = 0;
    if (format == 19) encoded = 11;
    u32 packing = (format == 38 || static_cast<s32>(format) >= 0 && static_cast<s32>(format) < 4) ? 3 : 2;
    at<u32>(gx + 0x1FC) = (at<u32>(gx + 0x1FC) & ~0x18000u) | (packing << 15);
    at<u8>(gx + 0x200) = (format & 16u) != 0;
    at<u32>(gx + 0x1FC) = (at<u32>(gx + 0x1FC) & ~8u) | (encoded & 8u);
    u32 columns, rows, planes;
    __GetImageTileCount(format, width, height, &columns, &rows, &planes);
    gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x1F8) = 0x4D000000u | ((columns * planes) & 0x3FFu);
    at<u32>(gx + 0x1FC) = (at<u32>(gx + 0x1FC) & ~0x200u) | ((mipmap & 1u) << 9);
    at<u32>(gx + 0x1FC) = (at<u32>(gx + 0x1FC) & ~0x70u) | ((encoded & 7u) << 4);
}

u32 PSR_ReturnIndependentShaderFromID(const u8* geometry, const u8* name) {
    u32 key = (static_cast<u32>(name[0]) << 24) |
        (static_cast<u32>(static_cast<s32>(static_cast<s8>(name[1]))) << 16) |
        (static_cast<u32>(static_cast<s32>(static_cast<s8>(name[2]))) << 8) |
        static_cast<u32>(static_cast<s32>(static_cast<s8>(name[3])));
    u32 count = *reinterpret_cast<const u32*>(geometry + 12);
    u32 table = *reinterpret_cast<const u32*>(geometry + 16);
    for (u32 i = 0; i < count; ++i) if (at<u32>(table + i * 8u) == key) return i;
    // The original also copies an unused four-byte diagnostic name to its stack.
    return 0;
}

// Batch 08: rasterization, depth/blend state and framebuffer pixel formats.
void GXSetNumTexGens(u32 count) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x204) = (at<u32>(gx + 0x204) & ~15u) | (count & 15u);
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = 0x103F;
    at<volatile u32>(0xCC008000) = count & 255u;
    at<u32>(gx + 0x5AC) |= 4u;
}

void GXSetCullMode(u32 mode) {
    if (mode == 1) mode = 2;
    else if (mode == 2) mode = 1;
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x204) = (at<u32>(gx + 0x204) & ~0xC000u) | ((mode & 3u) << 14);
    at<u32>(gx + 0x5AC) |= 4u;
}

void GXSetCoPlanar(u32 enable) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x204) = (at<u32>(gx + 0x204) & ~0x80000u) | ((enable & 1u) << 19);
    gx_bp_command(0xFE080000);
    gx_bp_command(at<u32>(gx + 0x204));
}

void GXSetScissor(u32 left, u32 top, u32 width, u32 height) {
    u32 gx = at<u32>(0x8025AAA8);
    left += 342; top += 342;
    at<u32>(gx + 0xF8) = (at<u32>(gx + 0xF8) & ~0x7FF7FFu) |
                         (top & 0x7FFu) | ((left & 0x7FFu) << 12);
    at<u32>(gx + 0xFC) = (at<u32>(gx + 0xFC) & ~0x7FF7FFu) |
                         ((top + height - 1u) & 0x7FFu) | (((left + width - 1u) & 0x7FFu) << 12);
    gx_bp_command(at<u32>(gx + 0xF8));
    gx_bp_command(at<u32>(gx + 0xFC));
    at<u16>(gx + 2) = 0;
}

void GXSetScissorBoxOffset(u32 left, u32 top) {
    u32 gx = at<u32>(0x8025AAA8);
    u32 value = 0x59000000u | (((left + 342u) >> 1) & 0x3FFu) |
                ((((top + 342u) >> 1) & 0x3FFu) << 10);
    gx_bp_command(value);
    at<u16>(gx + 2) = 0;
}

void GXSetClipMode(u32 mode) {
    u32 gx = at<u32>(0x8025AAA8);
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = 0x1005;
    at<volatile u32>(0xCC008000) = mode;
    at<u16>(gx + 2) = 1;
}

void GXSetBlendMode(u32 mode, u32 source, u32 destination, u32 operation) {
    u32 gx = at<u32>(0x8025AAA8);
    u32 value = (at<u32>(gx + 0x1D0) & ~0xFFE3u) | (mode & 1u) |
                (mode == 2 ? 2u : 0) | (mode == 3 ? 0x800u : 0) |
                ((operation & 15u) << 12) | ((source & 7u) << 8) | ((destination & 7u) << 5);
    gx_bp_command(value);
    at<u32>(gx + 0x1D0) = value;
    at<u16>(gx + 2) = 0;
}

void GXSetColorUpdate(u32 enable) {
    u32 gx = at<u32>(0x8025AAA8);
    u32 value = (at<u32>(gx + 0x1D0) & ~8u) | ((enable & 1u) << 3);
    gx_bp_command(value); at<u32>(gx + 0x1D0) = value; at<u16>(gx + 2) = 0;
}

void GXSetAlphaUpdate(u32 enable) {
    u32 gx = at<u32>(0x8025AAA8);
    u32 value = (at<u32>(gx + 0x1D0) & ~16u) | ((enable & 1u) << 4);
    gx_bp_command(value); at<u32>(gx + 0x1D0) = value; at<u16>(gx + 2) = 0;
}

void GXSetZMode(u32 enable, u32 function, u32 update) {
    u32 gx = at<u32>(0x8025AAA8);
    u32 value = (at<u32>(gx + 0x1D8) & ~31u) | (enable & 1u) |
                ((function & 7u) << 1) | ((update & 1u) << 4);
    gx_bp_command(value); at<u32>(gx + 0x1D8) = value; at<u16>(gx + 2) = 0;
}

void GXSetZCompLoc(u32 beforeTexture) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x1DC) = (at<u32>(gx + 0x1DC) & ~0x40u) | ((beforeTexture & 1u) << 6);
    gx_bp_command(at<u32>(gx + 0x1DC)); at<u16>(gx + 2) = 0;
}

void GXSetPixelFmt(u32 format, u32 depthFormat) {
    u32 gx = at<u32>(0x8025AAA8);
    u32 mapped = at<u32>(0x801881C0 + format * 4u);
    u32 old = at<u32>(gx + 0x1DC);
    u32 value = (old & ~63u) | (mapped & 7u) | ((depthFormat & 7u) << 3);
    at<u32>(gx + 0x1DC) = value;
    if (value != old) {
        gx_bp_command(value);
        gx = at<u32>(0x8025AAA8);
        at<u32>(gx + 0x204) = (at<u32>(gx + 0x204) & ~0x200u) | (format == 2 ? 0x200u : 0);
        at<u32>(gx + 0x5AC) |= 4u;
    }
    if (at<u32>(0x801881C0 + format * 4u) == 4) {
        gx = at<u32>(0x8025AAA8);
        at<u32>(gx + 0x1D4) = (at<u32>(gx + 0x1D4) & ~0xFF000600u) |
                              (((format - 4u) & 3u) << 9) | 0x42000000u;
        gx_bp_command(at<u32>(gx + 0x1D4));
    }
    at<u16>(at<u32>(0x8025AAA8) + 2) = 0;
}

void GXSetDither(u32 enable) {
    u32 gx = at<u32>(0x8025AAA8);
    u32 value = (at<u32>(gx + 0x1D0) & ~4u) | ((enable & 1u) << 2);
    gx_bp_command(value); at<u32>(gx + 0x1D0) = value; at<u16>(gx + 2) = 0;
}

void GXSetDstAlpha(u32 enable, u32 alpha) {
    u32 gx = at<u32>(0x8025AAA8);
    u32 value = (at<u32>(gx + 0x1D4) & ~0x1FFu) | (alpha & 255u) | ((enable & 1u) << 8);
    gx_bp_command(value); at<u32>(gx + 0x1D4) = value; at<u16>(gx + 2) = 0;
}

void GXSetFieldMask(u32 even, u32 odd) {
    u32 gx = at<u32>(0x8025AAA8);
    gx_bp_command(0x44000000u | (odd & 1u) | ((even & 1u) << 1));
    at<u16>(gx + 2) = 0;
}

void GXSetFieldMode(u32 field, u32 halfPixelAspect) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x7C) = (at<u32>(gx + 0x7C) & ~0x400000u) | ((halfPixelAspect & 1u) << 22);
    gx_bp_command(at<u32>(gx + 0x7C));
    __GXFlushTextureState();
    gx_bp_command(0x68000000u | (field & 255u));
    __GXFlushTextureState();
}

// Batch 09: vertex descriptors/formats, array pointers and viewport transforms.
void GXSetVtxDesc(u32 attribute, u32 type) {
    u32 gx = at<u32>(0x8025AAA8);
    gx_vcd_attribute(gx, attribute, type);
    gx_finish_vcd(at<u32>(0x8025AAA8));
}

void func_800A4424(const u32* descriptors) {
    while (descriptors[0] != 255) {
        u32 attribute = descriptors[0], type = descriptors[1];
        gx_vcd_attribute(at<u32>(0x8025AAA8), attribute, type);
        descriptors += 2;
    }
    gx_finish_vcd(at<u32>(0x8025AAA8));
}

void func_800A488C(u32 attribute, u32* output) {
    u32 gx = at<u32>(0x8025AAA8), value = 0;
    if (attribute <= 8) value = (at<u32>(gx + 0x14) >> attribute) & 1u;
    else if (attribute == 9) value = (at<u32>(gx + 0x14) >> 9) & 3u;
    else if (attribute == 10 || attribute == 25) {
        if (at<u8>(gx + (attribute == 10 ? 0x4D4 : 0x4D5))) value = (at<u32>(gx + 0x14) >> 11) & 3u;
    } else if (attribute == 11 || attribute == 12)
        value = (at<u32>(gx + 0x14) >> (attribute == 11 ? 13 : 15)) & 3u;
    else if (attribute >= 13 && attribute <= 20) value = (at<u32>(gx + 0x18) >> ((attribute - 13) * 2)) & 3u;
    *output = value;
}

void __GXSetVCD() {
    u32 gx = at<u32>(0x8025AAA8);
    at<volatile u8>(0xCC008000) = 8; at<volatile u8>(0xCC008000) = 0x50;
    at<volatile u32>(0xCC008000) = at<u32>(gx + 0x14);
    at<volatile u8>(0xCC008000) = 8; at<volatile u8>(0xCC008000) = 0x60;
    at<volatile u32>(0xCC008000) = at<u32>(gx + 0x18);
    u32 normals = at<u8>(gx + 0x4D5) ? 2 : (at<u8>(gx + 0x4D4) ? 1 : 0);
    u32 colourBits = (at<u32>(gx + 0x14) >> 13) & 15u;
    u32 textureBits = at<u32>(gx + 0x18) & 0xFFFFu;
    u32 colourCount = (33u - (colourBits ? static_cast<u32>(__builtin_clz(colourBits)) : 32u)) >> 1;
    u32 textureCount = (33u - (textureBits ? static_cast<u32>(__builtin_clz(textureBits)) : 32u)) >> 1;
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = 0x1008;
    at<volatile u32>(0xCC008000) = colourCount | (normals << 2) | (textureCount << 4);
    at<u16>(at<u32>(0x8025AAA8) + 2) = 1;
}

void __GXCalculateVLim() {
    u32 gx = at<u32>(0x8025AAA8);
    if (!at<u16>(gx + 4)) return;
    u32 descriptor = at<u32>(gx + 0x14), textures = at<u32>(gx + 0x18);
    u32 size = 0;
    for (u32 i = 0; i < 9; ++i) size += (descriptor >> i) & 1u;
    size += at<u8>(0x80259648 + ((descriptor >> 9) & 3u));
    size += at<u8>(0x80259648 + ((descriptor >> 11) & 3u)) * ((at<u32>(gx + 0x1C) & 0x200u) ? 3u : 1u);
    size += at<u8>(0x80259640 + ((descriptor >> 13) & 3u));
    size += at<u8>(0x80259640 + ((descriptor >> 15) & 3u));
    for (u32 i = 0; i < 8; ++i) size += at<u8>(0x80259644 + ((textures >> (i * 2)) & 3u));
    at<u16>(gx + 6) = static_cast<u16>(size);
}

void GXClearVtxDesc() {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x14) = 0x200;
    at<u32>(gx + 0x18) = 0;
    at<u8>(gx + 0x4D4) = 0; at<u8>(gx + 0x4D5) = 0;
    at<u32>(gx + 0x5AC) |= 8u;
}

void GXSetVtxAttrFmt(u32 format, u32 attribute, u32 count, u32 type, u32 fraction) {
    u32 gx = at<u32>(0x8025AAA8);
    gx_vat_attribute(gx, format, attribute, count, type, fraction);
    gx_finish_vat(at<u32>(0x8025AAA8), format);
}

void GXSetVtxAttrFmtv(u32 format, const u8* attributes) {
    u32 gx = at<u32>(0x8025AAA8);
    while (*reinterpret_cast<const u32*>(attributes) != 255) {
        u32 attribute = *reinterpret_cast<const u32*>(attributes);
        u32 fraction = attributes[12];
        u32 type = *reinterpret_cast<const u32*>(attributes + 8);
        u32 count = *reinterpret_cast<const u32*>(attributes + 4);
        gx_vat_attribute(gx, format, attribute, count, type, fraction);
        attributes += 16;
    }
    gx_finish_vat(at<u32>(0x8025AAA8), format);
}

void func_800A4FF0(u32 format, u32 attribute, u32* count, u32* type, u8* fraction) {
    u32 gx = at<u32>(0x8025AAA8);
    if (attribute == 10 || attribute == 25) {
        u32 address = gx + 0x1C + format * 4u;
        *count = (at<volatile u32>(address) >> 9) & 1u;
        if (*count == 1 && (at<volatile u32>(address) & 0x80000000u)) *count = 2;
        *type = (at<volatile u32>(address) >> 10) & 7u;
        *fraction = *type == 1 ? 6 : (*type == 3 ? 14 : 0);
        return;
    }
    GxVatFields fields;
    if (!gx_vat_layout(gx, format, attribute, fields)) { *count = 1; *type = 0; *fraction = 0; return; }
    *count = (at<volatile u32>(fields.countAddress) >> fields.countShift) & 1u;
    *type = (at<volatile u32>(fields.countAddress) >> (fields.countShift + 1)) & 7u;
    *fraction = fields.fractionAddress ? static_cast<u8>((at<volatile u32>(fields.fractionAddress) >> fields.fractionShift) & 31u) : 0;
}

void __GXSetVAT() {
    u32 gx = at<u32>(0x8025AAA8);
    for (u32 format = 0; format < 8; ++format) {
        if (!(at<u8>(gx + 0x5AB) & (1u << format))) continue;
        for (u32 word = 0; word < 3; ++word) {
            at<volatile u8>(0xCC008000) = 8;
            at<volatile u8>(0xCC008000) = static_cast<u8>((0x70u + word * 16u) | format);
            at<volatile u32>(0xCC008000) = at<u32>(gx + 0x1C + word * 32u + format * 4u);
        }
    }
    at<u8>(at<u32>(0x8025AAA8) + 0x5AB) = 0;
}

void GXSetArray(u32 attribute, u32 base, u32 stride) {
    if (attribute == 25) attribute = 10;
    u32 index = attribute - 9u;
    u32 physical = base & 0x3FFFFFFFu;
    at<volatile u8>(0xCC008000) = 8;
    at<volatile u8>(0xCC008000) = static_cast<u8>(index | 0xA0u);
    at<volatile u32>(0xCC008000) = physical;
    s32 cached = static_cast<s32>(index - 12u);
    if (cached >= 0 && cached < 4) at<u32>(at<u32>(0x8025AAA8) + 0x88 + static_cast<u32>(cached) * 4u) = physical;
    at<volatile u8>(0xCC008000) = 8;
    at<volatile u8>(0xCC008000) = static_cast<u8>(index | 0xB0u);
    at<volatile u32>(0xCC008000) = stride & 255u;
    if (cached >= 0 && cached < 4) at<u32>(at<u32>(0x8025AAA8) + 0x98 + static_cast<u32>(cached) * 4u) = stride & 255u;
}

void GXInvalidateVtxCache() { at<volatile u8>(0xCC008000) = 0x48; }

void __GXSetMatrixIndex(s32 index) {
    u32 gx = at<u32>(0x8025AAA8);
    u32 value = at<u32>(gx + (index < 5 ? 0x80 : 0x84));
    at<volatile u8>(0xCC008000) = 8;
    at<volatile u8>(0xCC008000) = index < 5 ? 0x30 : 0x40;
    at<volatile u32>(0xCC008000) = value;
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = index < 5 ? 0x1018 : 0x1019;
    at<volatile u32>(0xCC008000) = value;
    at<u16>(at<u32>(0x8025AAA8) + 2) = 1;
}

void GXSetCurrentMtx(u32 index) {
    gx_field(at<u32>(0x8025AAA8) + 0x80, index, 0, 6);
    __GXSetMatrixIndex(0);
}

void __GXSetViewport() {
    u32 gx = at<u32>(0x8025AAA8);
    f32 half = at<f32>(0x8025AA98), offset = at<f32>(0x8025AA9C);
    f32 width = at<f32>(gx + 0x4FC), height = at<f32>(gx + 0x500);
    f32 halfWidth = width * half, halfHeight = height * half;
    f32 negativeHalfHeight = (-height) * half;
    f32 farDepth = at<f32>(gx + 0x508) * at<f32>(gx + 0x510);
    f32 nearDepth = at<f32>(gx + 0x504) * at<f32>(gx + 0x510);
    f32 centerX = at<f32>(gx + 0x4F4) + halfWidth;
    f32 centerY = at<f32>(gx + 0x4F8) + halfHeight;
    f32 zOffset = at<f32>(gx + 0x50C);
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = 0x0005101A;
    at<volatile f32>(0xCC008000) = halfWidth;
    at<volatile f32>(0xCC008000) = negativeHalfHeight;
    at<volatile f32>(0xCC008000) = farDepth - nearDepth;
    at<volatile f32>(0xCC008000) = offset + centerX;
    at<volatile f32>(0xCC008000) = offset + centerY;
    at<volatile f32>(0xCC008000) = farDepth + zOffset;
}

void GXSetViewport(f32 x, f32 y, f32 width, f32 height, f32 nearDepth, f32 farDepth) {
    u32 gx = at<u32>(0x8025AAA8);
    at<f32>(gx + 0x4F4) = x; at<f32>(gx + 0x4F8) = y;
    at<f32>(gx + 0x4FC) = width; at<f32>(gx + 0x500) = height;
    at<f32>(gx + 0x504) = nearDepth; at<f32>(gx + 0x508) = farDepth;
    __GXSetViewport();
    at<u16>(at<u32>(0x8025AAA8) + 2) = 1;
}


// Batch 10: texture-coordinate generation and command processor control.
void GXSetTexCoordGen2(u32 coordinate, s32 type, u32 source, u32 matrix, u32 normalize, u32 postMatrix) {
    u32 row = 5, form = 0, control = 0;
    if (source < 4) {
        const u8 rows[4] = {0, 1, 3, 4};
        row = rows[source]; form = 1;
    } else if (source < 12) row = source + 1;
    else if (source == 19 || source == 20) row = 2;
    if (type == 0 || type == 1) control = (type == 0 ? 2u : 0u) | (form << 2) | (row << 7);
    else if (type >= 2 && type <= 9)
        control = (form << 2) | 16u | (row << 7) | (((source - 12u) & 7u) << 12) | ((static_cast<u32>(type - 2) & 7u) << 15);
    else if (type == 10) control = (form << 2) | ((source == 19 ? 2u : 3u) << 4) | (2u << 7);
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = coordinate + 0x1040;
    at<volatile u32>(0xCC008000) = control;
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = coordinate + 0x1050;
    at<volatile u32>(0xCC008000) = ((postMatrix - 64u) & 63u) | ((normalize & 1u) << 8);
    u32 gx = at<u32>(0x8025AAA8);
    if (coordinate < 4) gx_field(gx + 0x80, matrix, (coordinate + 1) * 6, 6);
    else gx_field(gx + 0x84, matrix, (coordinate <= 6 ? coordinate - 4 : 3) * 6, 6);
    __GXSetMatrixIndex(static_cast<s32>(coordinate + 1));
}

void GXInitFifoLimits(u32 fifo, u32 high, u32 low) {
    at<u32>(fifo + 0xC) = high; at<u32>(fifo + 0x10) = low;
}
void __GXFifoReadEnable() {
    u32 gx = at<u32>(0x8025AAA8);
    gx_field(gx + 8, 1, 0, 1);
    at<volatile u16>(at<u32>(0x80259D1C) + 2) = at<u32>(gx + 8);
}
void __GXFifoReadDisable() {
    u32 gx = at<u32>(0x8025AAA8);
    gx_field(gx + 8, 0, 0, 1);
    at<volatile u16>(at<u32>(0x80259D1C) + 2) = at<u32>(gx + 8);
}
void __GXFifoLink(u32 enable) {
    u32 gx = at<u32>(0x8025AAA8);
    gx_field(gx + 8, (enable & 255u) != 0, 4, 1);
    at<volatile u16>(at<u32>(0x80259D1C) + 2) = at<u32>(gx + 8);
}
void __GXWriteFifoIntEnable(u32 high, u32 low) {
    u32 gx = at<u32>(0x8025AAA8);
    gx_field(gx + 8, high, 2, 1); gx_field(gx + 8, low, 3, 1);
    at<volatile u16>(at<u32>(0x80259D1C) + 2) = at<u32>(gx + 8);
}
void __GXWriteFifoIntReset(u32 high, u32 low) {
    u32 gx = at<u32>(0x8025AAA8);
    gx_field(gx + 0x10, high, 0, 1); gx_field(gx + 0x10, low, 1, 1);
    at<volatile u16>(at<u32>(0x80259D1C) + 4) = at<u32>(gx + 0x10);
}
u32 GXGetGPFifo() { return at<u32>(0x80259CE4); }
u32 GXReadDrawSync() { return at<volatile u16>(at<u32>(0x80259D20) + 0xE); }
void GXClearGPMetric() { at<volatile u16>(at<u32>(0x80259D1C) + 4) = 4; }
void GXSetMisc(s32 token, u32 value) {
    u32 gx = at<u32>(0x8025AAA8);
    if (token == 1) {
        at<u16>(gx + 4) = value;
        at<u16>(gx) = at<u16>(gx + 4) == 0;
        at<u16>(gx + 2) = 1;
        if (at<u16>(gx + 4)) at<volatile u32>(gx + 0x5AC) |= 8;
    } else if (token == 2) at<u8>(gx + 0x5A9) = value != 0;
    else if (token == 3) at<u8>(gx + 0x5AA) = value != 0;
}
void GXPixModeSync() {
    u32 gx = at<u32>(0x8025AAA8);
    gx_bp_command(at<u32>(gx + 0x1DC)); at<u16>(gx + 2) = 0;
}
void __GXSendFlushPrim() {
    u32 gx = at<u32>(0x8025AAA8);
    u32 count = at<u16>(gx + 4), bytes = count * at<u16>(gx + 6);
    at<volatile u8>(0xCC008000) = 0x98;
    at<volatile u16>(0xCC008000) = count;
    for (u32 words = (bytes + 3u) >> 2; words; --words) at<volatile u32>(0xCC008000) = 0;
    at<u16>(at<u32>(0x8025AAA8) + 2) = 1;
}
void GXSetLineWidth(u32 width, u32 offset) {
    u32 gx = at<u32>(0x8025AAA8);
    gx_field(gx + 0x7C, width, 0, 8); gx_field(gx + 0x7C, offset, 16, 3);
    gx_bp_command(at<u32>(gx + 0x7C)); at<u16>(gx + 2) = 0;
}
void GXSetPointSize(u32 size, u32 offset) {
    u32 gx = at<u32>(0x8025AAA8);
    gx_field(gx + 0x7C, size, 8, 8); gx_field(gx + 0x7C, offset, 19, 3);
    gx_bp_command(at<u32>(gx + 0x7C)); at<u16>(gx + 2) = 0;
}
void GXEnableTexOffsets(u32 coordinate, u32 line, u32 point) {
    u32 gx = at<u32>(0x8025AAA8), address = gx + 0xB8 + coordinate * 4u;
    gx_field(address, line, 18, 1); gx_field(address, point, 19, 1);
    gx_bp_command(at<u32>(address)); at<u16>(gx + 2) = 0;
}


// Batch 11: direct pixel-engine state, deferred GX updates and PSR settings.
void GXPokeAlphaMode(u32 function, u32 threshold) {
    at<volatile u16>(at<u32>(0x80259D20) + 6) = (threshold & 255u) | (function << 8);
}
void GXPokeAlphaRead(u32 mode) { at<volatile u16>(at<u32>(0x80259D20) + 8) = (mode & 3u) | 4u; }
void GXPokeAlphaUpdate(u32 enabled) {
    u32 pe = at<u32>(0x80259D20);
    u16 value = at<volatile u16>(pe + 2);
    at<volatile u16>(pe + 2) = (value & ~16u) | ((enabled & 1u) << 4);
}
void GXPokeBlendMode(u32 mode, u32 source, u32 destination, u32 logic) {
    u16 value = at<volatile u16>(at<u32>(0x80259D20) + 2);
    u32 word = (value & ~0xFFE3u) | (mode == 1 || mode == 3 ? 1u : 0u)
        | (mode == 3 ? 0x800u : 0u) | (mode == 2 ? 2u : 0u)
        | ((logic & 15u) << 12) | ((source & 7u) << 8) | ((destination & 7u) << 5);
    at<volatile u16>(at<u32>(0x80259D20) + 2) = word;
}
void GXPokeColorUpdate(u32 enabled) {
    u32 pe = at<u32>(0x80259D20);
    u16 value = at<volatile u16>(pe + 2);
    at<volatile u16>(pe + 2) = (value & ~8u) | ((enabled & 1u) << 3);
}
void GXPokeDstAlpha(u32 enabled, u32 alpha) {
    at<volatile u16>(at<u32>(0x80259D20) + 4) = (alpha & 255u) | ((enabled & 1u) << 8);
}
void GXPokeDither(u32 enabled) {
    u32 pe = at<u32>(0x80259D20);
    u16 value = at<volatile u16>(pe + 2);
    at<volatile u16>(pe + 2) = (value & ~4u) | ((enabled & 1u) << 2);
}
void GXPokeZMode(u32 enabled, u32 function, u32 update) {
    at<volatile u16>(at<u32>(0x80259D20)) = (enabled & 1u) | ((function & 7u) << 1) | ((update & 1u) << 4);
}
void __GXSetDirtyState() {
    u32 dirty = at<u32>(at<u32>(0x8025AAA8) + 0x5AC);
    if (dirty & 1u) __GXSetSUTexRegs();
    // __GXUpdateBPMask at 0x800A8330 is an original single blr.
    if (dirty & 4u) __GXSetGenMode();
    if (dirty & 8u) __GXSetVCD();
    if (dirty & 16u) __GXSetVAT();
    if (dirty & 24u) __GXCalculateVLim();
    at<u32>(at<u32>(0x8025AAA8) + 0x5AC) = 0;
}
void PSR_SetCurrentBackgroundTexture(u32 texture) { at<u32>(0x80188728) = texture; }
void PSR_SetRendererMaximum(s32 index, u32 maximum) {
    if (index <= 27 && maximum != 0) at<u32>(0x80188884 + static_cast<u32>(index) * 4u) = maximum;
}
void PSR_SetShadowVolumeIntensity(u32 intensity) {
    at<u8>(0x8018896B) = intensity <= 126 ? intensity * 2u : 255u;
}
void PSR_SetShadowVolumeMode(u32 mode) { at<u32>(0x80188970) = mode; }
void func_800B5F94() {
    GXSetNumTevStages(1);
    GXSetTevSwapMode(0, 0, 0);
    GXSetTevSwapModeTable(0, 0, 1, 2, 3);
    GXSetTevOrder(0, 0, 0, 4);
}
u32 func_800B6A90() { return 640; }
u32 func_800B6A98() { return 448; }


// Batch 12: primitive submission and PSR render-state/sizing interfaces.
void GXBegin(u32 primitive, u32 format, u32 count) {
    u32 gx = at<u32>(0x8025AAA8);
    if (at<u32>(gx + 0x5AC)) __GXSetDirtyState();
    gx = at<u32>(0x8025AAA8);
    if (at<u32>(gx) == 0) __GXSendFlushPrim();
    at<volatile u8>(0xCC008000) = primitive | format;
    at<volatile u16>(0xCC008000) = count;
}
// GXFlush is deferred: its original barrier calls the system-call instruction.
void func_800B2310() {
    u32 base = at<u32>(0x80188660), size = at<u32>(0x801888C8);
    at<u32>(0x80188664) = base + size;
    at<u16>(0x8018866C) = 0;
    at<u32>(0x80188670) = 0;
    at<u32>(0x80188668) = base;
    for (u32 i = 0; i < 0x200; ++i) at<u8>(0x801F031C + i) = 0;
}

s32 func_800B27B0(s32 value) {
    s32 exponent = -1;
    while (value != 0) { ++exponent; value >>= 1; }
    return exponent;
}
s32 func_800B27D0(s32 width, s32 height) { return func_800B27B0(width > height ? width : height) + 1; }
void func_800B654C(u32 first, u32 second) {
    at<u32>(first) = at<u32>(0x80188770);
    at<u32>(second) = at<u32>(0x8018876C);
}
u32 func_800B65EC() { return at<u32>(0x80188760); }
u32 func_800B9F2C() {
    u32 width = at<u16>(func_800B65EC() + 4);
    u32 height = at<u16>(func_800B65EC() + 6);
    return GXGetTexBufferSize(width, height, 6, 0, 0);
}
void func_800B3F1C(f32 value) { at<f32>(0x801886B4) = value; }
f32 func_800B3F28() { return at<f32>(0x801886B4); }
u32 func_800B3F34(u32 value) {
    u32 previous = at<u32>(0x801886B0); at<u32>(0x801886B0) = value; return previous;
}
u32 func_800B3F48() { return at<u32>(0x801886B0); }
void func_800B4B5C(u32 value) { at<u32>(0x801886C4) = value; }
u32 func_800B4B68() { return at<u32>(0x801886C4); }
u32 func_800B82E4(u32 index) { return at<u32>(0x80188810 + index * 4u); }
u32 func_800B82F8() { return at<u32>(0x801F7A68); }
u32 func_800B8518() { return 0x801F7C10; }


// Batch 13: projection/matrix/light uploads and PSR material lighting paths.
// Double-width transfers preserve the paired-single copy kernels' eight-byte
// accesses. Verified domain: QR0 unquantized, finite normal floats or signed zero.
void GXSetProjection(u32 matrix, u32 type) {
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x4D8) = type;
    at<f32>(gx + 0x4DC) = at<f32>(matrix);
    at<f32>(gx + 0x4E4) = at<f32>(matrix + 0x14);
    at<f32>(gx + 0x4EC) = at<f32>(matrix + 0x28);
    at<f32>(gx + 0x4F0) = at<f32>(matrix + 0x2C);
    at<f32>(gx + 0x4E0) = at<f32>(matrix + (type == 1 ? 0xC : 8));
    at<f32>(gx + 0x4E8) = at<f32>(matrix + (type == 1 ? 0x1C : 0x18));
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = 0x61020;
    gx = at<u32>(0x8025AAA8);
    f64 a = at<f64>(gx + 0x4DC), b = at<f64>(gx + 0x4E4), c = at<f64>(gx + 0x4EC);
    at<volatile f64>(0xCC008000) = a;
    at<volatile f64>(0xCC008000) = b;
    at<volatile f64>(0xCC008000) = c;
    at<volatile u32>(0xCC008000) = at<u32>(gx + 0x4D8);
    at<u16>(gx + 2) = 1;
}
void GXSetProjectionv(u32 vector) {
    u32 mode = at<f32>(vector) == at<f32>(0x8025AA90) ? 0u : 1u;
    u32 gx = at<u32>(0x8025AAA8);
    at<u32>(gx + 0x4D8) = mode;
    f64 a = at<f64>(vector + 4), b = at<f64>(vector + 12), c = at<f64>(vector + 20);
    at<f64>(gx + 0x4DC) = a; at<f64>(gx + 0x4E4) = b; at<f64>(gx + 0x4EC) = c;
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = 0x61020;
    a = at<f64>(gx + 0x4DC); b = at<f64>(gx + 0x4E4); c = at<f64>(gx + 0x4EC);
    at<volatile f64>(0xCC008000) = a; at<volatile f64>(0xCC008000) = b; at<volatile f64>(0xCC008000) = c;
    at<volatile u32>(0xCC008000) = at<u32>(gx + 0x4D8);
    at<u16>(gx + 2) = 1;
}
void GXLoadPosMtxImm(u32 matrix, u32 index) {
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = (index << 2) | 0xB0000u;
    f64 pairs[6]; for (u32 i = 0; i < 6; ++i) pairs[i] = at<f64>(matrix + i * 8);
    for (u32 i = 0; i < 6; ++i) at<volatile f64>(0xCC008000) = pairs[i];
}
void GXLoadNrmMtxImm(u32 matrix, u32 index) {
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = (index * 3u + 0x400u) | 0x80000u;
    f64 a = at<f64>(matrix), b = at<f64>(matrix + 16), c = at<f64>(matrix + 32);
    f32 x = at<f32>(matrix + 8), y = at<f32>(matrix + 24), z = at<f32>(matrix + 40);
    at<volatile f64>(0xCC008000) = a; at<volatile f32>(0xCC008000) = x;
    at<volatile f64>(0xCC008000) = b; at<volatile f32>(0xCC008000) = y;
    at<volatile f64>(0xCC008000) = c; at<volatile f32>(0xCC008000) = z;
}
void GXLoadTexMtxImm(u32 matrix, u32 index, u32 type) {
    u32 address = index >= 64 ? (index - 64u) * 4u + 0x500u : index * 4u;
    u32 length = type == 1 ? 8u : 12u;
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = address | ((length - 1u) << 16);
    u32 count = type == 0 ? 6u : 4u;
    f64 pairs[6]; for (u32 i = 0; i < count; ++i) pairs[i] = at<f64>(matrix + i * 8);
    for (u32 i = 0; i < count; ++i) at<volatile f64>(0xCC008000) = pairs[i];
}
void GXLoadLightObjImm(u32 light, u32 mask) {
    u32 bit = 0xFFFFFFFFu;
    for (u32 value = mask; value; value >>= 1) ++bit;
    at<volatile u8>(0xCC008000) = 0x10;
    at<volatile u32>(0xCC008000) = 0xF0000u | (0x600u + ((bit << 4) & 0x70u));
    u32 colour = at<u32>(light + 12);
    f64 pairs[6]; for (u32 i = 0; i < 6; ++i) pairs[i] = at<f64>(light + 16 + i * 8);
    at<volatile u32>(0xCC008000) = 0; at<volatile u32>(0xCC008000) = 0; at<volatile u32>(0xCC008000) = 0;
    at<volatile u32>(0xCC008000) = colour;
    for (u32 i = 0; i < 6; ++i) at<volatile f64>(0xCC008000) = pairs[i];
    at<u16>(at<u32>(0x8025AAA8) + 2) = 1;
}
void func_800B5D64(u32 environment) {
    u32 count = at<u16>(environment + 4);
    for (u32 i = 0; i < count; ++i) GXLoadLightObjImm(environment + 0x18 + i * 0x50u, ppc_shift_one(i));
}
void func_800B8AEC() { GXSetProjectionv(0x80188850); }
void func_800B5DBC(u32 lighting, u32 material) {
    if (lighting && (at<u8>(material + 0x14) & 2u)) {
        GXSetNumChans(1); GXSetChanCtrl(4, 1, 0, 0, at<u16>(lighting + 6), 2, 2);
        u32 colour = at<u32>(lighting); GXSetChanAmbColor(4, reinterpret_cast<u8*>(&colour));
        colour = 0xFFFFFF00u | at<u8>(material + 0x16); GXSetChanMatColor(4, reinterpret_cast<u8*>(&colour));
        GXSetTevOp(0, 0);
    } else {
        u32 source = 1, flags = at<u8>(material + 0x14);
        if (flags & 6u) GXSetTevOp(0, 0);
        else {
            source = 0;
            GXSetTevOp(0, at<u8>(material + 0x16) == 255 ? 3 : 0);
            u32 colour = at<u32>(0x80188748); GXSetChanAmbColor(4, reinterpret_cast<u8*>(&colour));
            colour = 0xFFFFFF00u | at<u8>(material + 0x16); GXSetChanMatColor(4, reinterpret_cast<u8*>(&colour));
        }
        GXSetNumChans(1); GXSetChanCtrl(4, 0, source, source, 0, 0, 2);
    }
}
void func_800B5F40(u32 object) {
    u32 lighting = at<u32>(object + 0x98), definition = at<u32>(object);
    if (lighting && (at<u8>(definition + 0x30) & 4u)) func_800B5D64(lighting);
    else func_800B5DBC(0, at<u32>(definition + 0x20));
}
void GXCopyTex(u32 destination, u32 clear) {
    u32 gx = at<u32>(0x8025AAA8);
    if (clear & 255u) {
        gx_bp_command(at<u32>(gx + 0x1D8) | 15u);
        gx_bp_command(at<u32>(gx + 0x1D0) & ~3u);
    }
    u32 pixel = at<u32>(gx + 0x1DC);
    bool restore = false;
    if (at<u8>(gx + 0x200) && (pixel & 7u) != 3) { pixel = (pixel & ~7u) | 3u; restore = true; }
    if (((clear & 255u) || (pixel & 7u) == 3) && (pixel & 0x40u)) { pixel &= ~0x40u; restore = true; }
    if (restore) gx_bp_command(pixel);
    gx_bp_command(at<u32>(gx + 0x1F0)); gx_bp_command(at<u32>(gx + 0x1F4)); gx_bp_command(at<u32>(gx + 0x1F8));
    gx_bp_command(0x4B000000u | ((destination >> 5) & 0x1FFFFFu));
    gx_field(gx + 0x1FC, clear, 11, 1); gx_field(gx + 0x1FC, 0, 14, 1); gx_field(gx + 0x1FC, 0x52, 24, 8);
    gx_bp_command(at<u32>(gx + 0x1FC));
    if (clear & 255u) { gx_bp_command(at<u32>(gx + 0x1D8)); gx_bp_command(at<u32>(gx + 0x1D0)); }
    if (restore) gx_bp_command(at<u32>(at<u32>(0x8025AAA8) + 0x1DC));
    at<u16>(at<u32>(0x8025AAA8) + 2) = 0;
}
void GXSetFogRangeAdj(u32 enabled, u32 center, u32 table) {
    if (enabled & 255u) for (u32 i = 0; i < 5; ++i)
        gx_bp_command(((0xE9u + i) << 24) | (at<u16>(table + i * 4u) & 0xFFFu) | ((at<u16>(table + i * 4u + 2) & 0xFFFu) << 12));
    u32 gx = at<u32>(0x8025AAA8);
    gx_bp_command(0xE8000000u | (((center & 0xFFFFu) + 342u) & 1023u) | ((enabled & 1u) << 10));
    at<u16>(gx + 2) = 0;
}
void GXClearBoundingBox() {
    u32 gx = at<u32>(0x8025AAA8);
    gx_bp_command(0x550003FF); gx_bp_command(0x560003FF); at<u16>(gx + 2) = 0;
}
void PSR_RegisterMalloc(u32 callback) { at<u32>(0x8018887C) = callback; }
u32 func_800B9F20() { return at<u32>(0x801F7D60); }
u32 func_800B9DFC() { return at<u32>(0x80188770); }


// Batch 14: light falloff, texture LOD, fog, display-copy scaling and OS/DSP.
f32 cosf(f32);
u32 __cvt_fp2unsigned(f64);
void func_800A6BCC(u32 light, u32 mode, f32 angle) {
    if (angle <= at<f32>(0x8025A9F8) || angle > at<f32>(0x8025A9FC)) mode = 0;
    f32 radians = (at<f32>(0x8025AA00) * angle) / at<f32>(0x8025AA04);
    f32 cosine = cosf(radians), a, b, c;
    f32 zero = at<f32>(0x8025A9F8), one = at<f32>(0x8025AA10);
    if (mode == 1) {
        a = at<f32>(0x8025AA08) * cosine; b = at<f32>(0x8025AA0C); c = zero;
    } else if (mode == 2) {
        f32 reciprocal = one / (one - cosine);
        a = (-cosine) * reciprocal; b = reciprocal; c = zero;
    } else if (mode == 3) {
        f32 reciprocal = one / (one - cosine);
        a = zero; b = (-cosine) * reciprocal; c = reciprocal;
    } else if (mode == 4) {
        f32 two = at<f32>(0x8025AA14), difference = one - cosine;
        f32 reciprocal = one / (difference * difference);
        a = reciprocal * (cosine * (cosine - two)); b = two * reciprocal; c = -reciprocal;
    } else if (mode == 5) {
        f32 difference = one - cosine, reciprocal = one / (difference * difference);
        f32 common = at<f32>(0x8025AA18) * reciprocal;
        a = common * cosine; b = (at<f32>(0x8025AA1C) * (one + cosine)) * reciprocal; c = common;
    } else if (mode == 6) {
        f32 difference = one - cosine, reciprocal = one / (difference * difference);
        f32 first = (at<f32>(0x8025AA14) * cosine) * cosine;
        a = one - reciprocal * first;
        b = (at<f32>(0x8025AA1C) * cosine) * reciprocal;
        c = at<f32>(0x8025AA20) * reciprocal;
    } else { a = one; b = zero; c = zero; }
    at<f32>(light + 0x10) = a; at<f32>(light + 0x14) = b; at<f32>(light + 0x18) = c;
}
void GXInitTexObjLOD(u32 object, u32 minFilter, u32 magFilter, u32 biasClamp, u32 edgeLOD, u32 anisotropy,
                     f32 minLOD, f32 maxLOD, f32 bias) {
    if (bias < at<f32>(0x8025AA50)) bias = at<f32>(0x8025AA50);
    else if (bias >= at<f32>(0x8025AA54)) bias = at<f32>(0x8025AA58);
    gx_field(object, static_cast<u32>(static_cast<s32>(at<f32>(0x8025AA5C) * bias)), 9, 8);
    gx_field(object, magFilter == 1, 4, 1);
    gx_field(object, at<u8>(0x80259688 + minFilter), 5, 3);
    gx_field(object, (edgeLOD & 255u) == 0, 8, 1);
    gx_field(object, 0, 17, 1); gx_field(object, 0, 18, 1);
    gx_field(object, anisotropy, 19, 2); gx_field(object, biasClamp, 21, 1);
    f32 minimum = at<f32>(0x8025AA60), maximum = at<f32>(0x8025AA64);
    if (minLOD < minimum) minLOD = minimum; else if (minLOD > maximum) minLOD = maximum;
    if (maxLOD < minimum) maxLOD = minimum; else if (maxLOD > maximum) maxLOD = maximum;
    gx_field(object + 4, static_cast<u32>(static_cast<s32>(at<f32>(0x8025AA40) * minLOD)), 0, 8);
    gx_field(object + 4, static_cast<u32>(static_cast<s32>(at<f32>(0x8025AA40) * maxLOD)), 8, 8);
}
u32 GXSetDispCopyYScale(f32 scale) {
    u32 quantized = __cvt_fp2unsigned(static_cast<f64>(at<f32>(0x8025A9C8) / scale)) & 511u;
    u32 gx = at<u32>(0x8025AAA8);
    gx_bp_command(0x4E000000u | quantized);
    at<u16>(gx + 2) = 0;
    gx_field(gx + 0x1EC, quantized != 256, 10, 1);
    u32 height = ((at<u32>(gx + 0x1E4) >> 10) & 1023u) + 1;
    u32 lines = ((height - 1u) * 256u) / quantized + 1u;
    if (quantized > 128 && quantized < 256) {
        u32 odd = quantized;
        while (!(odd & 1u)) odd >>= 1;
        if (height % odd == 0) ++lines;
    }
    return lines > 1024 ? 1024 : lines;
}
void GXSetFog(u32 type, const u8* colour, f32 start, f32 end, f32 nearZ, f32 farZ) {
    u32 projection = (type >> 3) & 1u, bWord = 0, shiftWord = 0;
    f32 zero = at<f32>(0x8025AAF0), one = at<f32>(0x8025AAF4);
    f32 a, c;
    if (projection) {
        if (farZ == nearZ || end == start) { a = zero; c = zero; }
        else {
            f32 reciprocal = one / (end - start);
            a = reciprocal * (farZ - nearZ); c = reciprocal * (start - nearZ);
        }
    } else {
        f32 b;
        if (farZ == nearZ || end == start) { a = zero; b = at<f32>(0x8025AAF8); c = zero; }
        else {
            f32 zDifference = farZ - nearZ, fogDifference = end - start;
            f32 product = farZ * nearZ;
            b = farZ / zDifference;
            a = product / (zDifference * fogDifference);
            c = start / fogDifference;
        }
        s32 exponent = 0;
        while (static_cast<f64>(b) > at<f64>(0x8025AB00)) { b = b * at<f32>(0x8025AAF8); ++exponent; }
        while (b > zero && static_cast<f64>(b) < at<f64>(0x8025AB10)) { b = b * at<f32>(0x8025AB08); --exponent; }
        ++exponent;
        f32 denominator = static_cast<f32>(static_cast<s32>(ppc_shift_one(static_cast<u32>(exponent))));
        a = a / denominator;
        bWord = 0xEF000000u | (__cvt_fp2unsigned(static_cast<f64>(at<f32>(0x8025AB18) * b)) & 0xFFFFFFu);
        shiftWord = 0xF0000000u | (static_cast<u32>(exponent) & 31u);
    }
    union FloatBits { f32 value; u32 bits; } aBits, cBits;
    aBits.value = a; cBits.value = c;
    u32 rgb = (static_cast<u32>(colour[0]) << 16) | (static_cast<u32>(colour[1]) << 8) | colour[2];
    gx_bp_command(0xEE000000u | ((aBits.bits >> 12) & 0xFFFFFu));
    gx_bp_command(bWord); gx_bp_command(shiftWord);
    gx_bp_command(0xF1000000u | ((cBits.bits >> 12) & 0xFFFFFu) | (projection << 20) | ((type & 7u) << 21));
    gx_bp_command(0xF2000000u | rgb);
    at<u16>(at<u32>(0x8025AAA8) + 2) = 0;
}
u32 OSDisableInterrupts() {
    u32 previous; asm volatile("mfmsr %0" : "=r"(previous));
    u32 next = previous & ~0x8000u; asm volatile("mtmsr %0" :: "r"(next) : "memory");
    return (previous >> 15) & 1u;
}
u32 OSEnableInterrupts() {
    u32 previous; asm volatile("mfmsr %0" : "=r"(previous));
    u32 next = previous | 0x8000u; asm volatile("mtmsr %0" :: "r"(next) : "memory");
    return (previous >> 15) & 1u;
}
u32 OSRestoreInterrupts(u32 enabled) {
    u32 previous; asm volatile("mfmsr %0" : "=r"(previous));
    u32 next = enabled ? previous | 0x8000u : previous & ~0x8000u;
    asm volatile("mtmsr %0" :: "r"(next) : "memory");
    return (previous >> 15) & 1u;
}
u32 OSGetConsoleType() {
    u32 info = at<u32>(0x802599A0), type = 0;
    if (info) type = at<u32>(info + 0x2C);
    return type ? type : 0x10000002u;
}
u32 OSGetArenaLo() { return at<u32>(0x802594E8); }
u32 OSGetArenaHi() { return at<u32>(0x802599F8); }
void OSSetArenaLo(u32 address) { at<u32>(0x802594E8) = address; }
void OSSetArenaHi(u32 address) { at<u32>(0x802599F8) = address; }
u32 DSPCheckMailToDSP() { return at<volatile u16>(0xCC005000) >> 15; }
u32 func_800D0990() { return at<volatile u16>(0xCC005004) >> 15; }
u32 DSPReadMailFromDSP() {
    u32 high = at<volatile u16>(0xCC005004);
    u32 low = at<volatile u16>(0xCC005006);
    return (high << 16) | low;
}
void DSPSendMailToDSP(u32 mail) {
    at<volatile u16>(0xCC005000) = mail >> 16;
    at<volatile u16>(0xCC005002) = mail;
}


// Batch 15: display scale search and native OS/SI state interfaces.
static inline f32 engine_unsigned_float(u32 value) {
    union { u64 bits; f64 value; } encoded;
    encoded.bits = 0x4330000000000000ULL | value;
    return static_cast<f32>(encoded.value - 4503599627370496.0);
}
static inline u32 engine_copy_height(u32 sourceHeight, u32 quantized) {
    u32 lines = ((sourceHeight - 1u) << 8) / quantized + 1u;
    if (quantized > 128 && quantized < 256) {
        u32 odd = quantized;
        while (!(odd & 1u)) odd >>= 1;
        if (sourceHeight % odd == 0) ++lines;
    }
    return lines > 1024 ? 1024 : lines;
}
f32 GXGetYScaleFactor(u32 source, u32 target) {
    u32 sourceHeight = source & 65535u, targetHeight = target & 65535u;
    u32 workingHeight = targetHeight;
    f32 scale = engine_unsigned_float(targetHeight) / engine_unsigned_float(sourceHeight);
    u32 quantized = __cvt_fp2unsigned(static_cast<f64>(at<f32>(0x8025A9C8) / scale)) & 511u;
    u32 lines = engine_copy_height(sourceHeight, quantized);
    while (lines > targetHeight) {
        --workingHeight;
        scale = engine_unsigned_float(workingHeight) / engine_unsigned_float(sourceHeight);
        quantized = __cvt_fp2unsigned(static_cast<f64>(at<f32>(0x8025A9C8) / scale)) & 511u;
        lines = engine_copy_height(sourceHeight, quantized);
    }
    f32 previous = scale;
    while (lines < targetHeight) {
        ++workingHeight;
        previous = scale;
        scale = engine_unsigned_float(workingHeight) / engine_unsigned_float(sourceHeight);
        quantized = __cvt_fp2unsigned(static_cast<f64>(at<f32>(0x8025A9C8) / scale)) & 511u;
        lines = engine_copy_height(sourceHeight, quantized);
    }
    return previous;
}
u32 __OSSetExceptionHandler(u32 exception, u32 handler) {
    u32 slot = at<u32>(0x802599C4) + (exception & 255u) * 4u;
    u32 previous = at<u32>(slot); at<u32>(slot) = handler; return previous;
}
u32 __OSGetExceptionHandler(u32 exception) {
    return at<u32>(at<u32>(0x802599C4) + (exception & 255u) * 4u);
}
u32 __OSGetDIConfig() { return at<volatile u32>(0xCC006024) & 255u; }
void OSCreateAlarm(u32 alarm) { at<u32>(alarm) = 0; at<u32>(alarm + 4) = 0; }
u32 OSSetCurrentHeap(u32 heap) {
    u32 previous = at<u32>(0x802594E0); at<u32>(0x802594E0) = heap; return previous;
}
u32 OSGetCurrentContext() { return at<u32>(0x800000D4); }
void OSClearContext(u32 context) {
    at<u16>(context + 0x1A0) = 0; at<u16>(context + 0x1A2) = 0;
    if (at<u32>(0x800000D8) == context) at<u32>(0x800000D8) = 0;
}
u32 __OSSetInterruptHandler(u32 interrupt, u32 handler) {
    u32 slot = at<u32>(0x80259A00) + static_cast<u32>(static_cast<s16>(interrupt)) * 4u;
    u32 previous = at<u32>(slot); at<u32>(slot) = handler; return previous;
}
u32 __OSGetInterruptHandler(u32 interrupt) {
    return at<u32>(at<u32>(0x80259A00) + static_cast<u32>(static_cast<s16>(interrupt)) * 4u);
}
void OSInitThreadQueue(u32 queue) { at<u32>(queue + 4) = 0; at<u32>(queue) = 0; }
u32 OSGetCurrentThread() { return at<u32>(0x800000E4); }
u32 OSDisableScheduler() {
    u32 interrupts = OSDisableInterrupts();
    u32 previous = at<u32>(0x80259A50);
    at<u32>(0x80259A50) = previous + 1u;
    OSRestoreInterrupts(interrupts);
    return previous;
}
u32 SIIsChanBusy(u32 channel) {
    if (at<u32>(0x801EE1E0 + channel * 32u) != 0xFFFFFFFFu) return 1;
    return at<u32>(0x80185D2C) == channel;
}
void SISetCommand(u32 channel, u32 command) { at<volatile u32>(0xCC006400 + channel * 12u) = command; }
void SITransferCommands() { at<volatile u32>(0xCC006438) = 0x80000000u; }

u32 func_80091544(u32 enabled) {
    u32 saved_interrupts = OSDisableInterrupts();
    u32 status = at<volatile u32>(0xCC006434);
    u32 was_enabled = (status & 0x08000000u) != 0;
    u32 callbacks = 0x801EE3C0u;
    if (enabled) {
        for (u32 i = 0; i < 4; ++i) at<u32>(callbacks + i * 4) = 0;
        status |= 0x08000000u;
    } else {
        status &= ~0x08000000u;
    }
    at<volatile u32>(0xCC006434) = status & 0x7FFFFFFEu;
    OSRestoreInterrupts(saved_interrupts);
    return was_enabled;
}

u32 SIGetStatus(u32 channel) {
    u32 saved_interrupts = OSDisableInterrupts();
    u32 shift = ((3u - channel) * 8u) & 31u;
    u32 status = at<volatile u32>(0xCC006438) >> shift;
    if ((status & 8u) != 0) {
        u32 *previous = reinterpret_cast<u32 *>(0x80185D40u + channel * 4u);
        if ((*previous & 0x80u) == 0) *previous = 8;
    }
    OSRestoreInterrupts(saved_interrupts);
    return status;
}

u32 SISetXY(u32 x, u32 y) {
    u32 xy = (x << 16) | (y << 8);
    u32 saved_interrupts = OSDisableInterrupts();
    u32 *polling = reinterpret_cast<u32 *>(0x80185D30u);
    u32 value = (*polling & 0xFC0000FFu) | xy;
    *polling = value;
    at<volatile u32>(0xCC006430) = value;
    OSRestoreInterrupts(saved_interrupts);
    return value;
}

u32 SIEnablePolling(u32 mask) {
    u32 *polling = reinterpret_cast<u32 *>(0x80185D30u);
    if (mask == 0) return *polling;
    u32 saved_interrupts = OSDisableInterrupts();
    u32 top_byte = mask >> 24;
    u32 clear = top_byte >> 4;
    u32 value = (*polling & ~clear) | (top_byte & (0xF0u | clear));
    *polling = value;
    at<volatile u32>(0xCC006438) = 0x80000000u;
    at<volatile u32>(0xCC006430) = value;
    OSRestoreInterrupts(saved_interrupts);
    return value;
}

u32 SIDisablePolling(u32 mask) {
    u32 *polling = reinterpret_cast<u32 *>(0x80185D30u);
    if (mask == 0) return *polling;
    u32 saved_interrupts = OSDisableInterrupts();
    u32 value = *polling & ~((mask >> 24) & 0xF0u);
    at<volatile u32>(0xCC006430) = value;
    *polling = value;
    OSRestoreInterrupts(saved_interrupts);
    return value;
}

void func_800CAA4C() {
    u32 *index = reinterpret_cast<u32 *>(0x80259E00u);
    u32 current = *index;
    *index = current + 1u;
    u32 base = 0x8022CCA0u;
    u32 next = base + current * 0x300u;
    *index &= 1u;
    *reinterpret_cast<u32 *>(0x80259E04u) = base + *index * 0x300u;
    (void)next;
}

void func_800CA6A4(u32 output) {
    u32 pointer = 0;
    if (at<u32>(0x80259DC8u) != 0) {
        pointer = 0x80229FA0u + at<u32>(0x80259DE8u) * 0x780u;
    }
    at<u32>(output) = pointer;
}

void func_800CA774(u32 output) {
    u32 pointer = 0;
    if (at<u32>(0x80259DCCu) != 0) {
        pointer = 0x8022B620u + at<u32>(0x80259DE8u) * 0x780u;
    }
    at<u32>(output) = pointer;
}

static void reset_widget_queues() {
    at<u32>(0x80259DC0u) = 0;
    for (u32 i = 0; i < 2; ++i) {
        for (u32 offset = 0; offset < 0x40; offset += 4) {
            at<u32>(0x80229F10u + i * 0x40u + offset) = 0;
            at<u32>(0x80229E90u + i * 0x40u + offset) = 0;
        }
    }
}
void func_800CA14C() { reset_widget_queues(); }
void func_800CA200() { reset_widget_queues(); }

void func_800CA300(u32 node) {
    u32 index = at<u32>(node + 12);
    u32 *head = reinterpret_cast<u32 *>(0x80229E90u + index * 4u);
    u32 *tail = reinterpret_cast<u32 *>(0x80229F10u + index * 4u);
    u32 first = *head;
    u32 last = *tail;
    if (first == last) {
        *head = 0;
        *tail = 0;
    } else if (node == first) {
        *head = at<u32>(node);
        at<u32>(*head + 4) = 0;
    } else if (node == last) {
        *tail = at<u32>(node + 4);
        at<u32>(*tail) = 0;
    } else {
        u32 previous = at<u32>(node + 4);
        u32 next = at<u32>(node);
        at<u32>(previous) = next;
        at<u32>(next + 4) = previous;
    }
}

void func_800CA508(u32 node, u32 destination) {
    u32 saved_interrupts = OSDisableInterrupts();
    func_800CA300(node);
    u32 *head = reinterpret_cast<u32 *>(0x80229E90u + destination * 4u);
    u32 old_head = *head;
    at<u32>(node) = old_head;
    at<u32>(node + 4) = 0;
    if (old_head != 0) {
        at<u32>(old_head + 4) = node;
        *head = node;
    } else {
        *reinterpret_cast<u32 *>(0x80229F10u + destination * 4u) = node;
        *head = node;
    }
    at<u32>(node + 12) = destination;
    OSRestoreInterrupts(saved_interrupts);
}

static u32 pop_widget_pending() {
    u32 *pending = reinterpret_cast<u32 *>(0x80259DC0u);
    u32 node = *pending;
    if (node != 0) *pending = at<u32>(node + 8);
    return node;
}

static void recycle_widget_node(u32 node) {
    u32 *free_head = reinterpret_cast<u32 *>(0x80229E90u);
    at<u32>(node) = *free_head;
    *free_head = node;
    at<u32>(node + 12) = 0;
}

void func_800CA0D8() {
    u32 node = pop_widget_pending();
    while (node != 0) {
        if (at<u32>(node + 12) != 0) {
            u32 callback = at<u32>(node + 16);
            if (callback != 0) reinterpret_cast<void (*)(u32)>(callback)(node);
            func_800CA300(node);
            recycle_widget_node(node);
        }
        node = pop_widget_pending();
    }
}

void func_800CA5B0() {
    at<u32>(0x80259DC8u) = 0;
    at<u32>(0x80259DCCu) = 0;
    at<u32>(0x80259DD0u) = 0;
    at<u32>(0x80259DD4u) = 0;
    at<u32>(0x80259DE8u) = 0;
    at<u32>(0x80259DECu) = 1;
    at<u32>(0x80259DF0u) = 0;
    at<u32>(0x80259DF4u) = 1;
    at<u32>(0x80259DF8u) = 2;
    for (u32 i = 0; i < 30; ++i) {
        for (u32 offset = 0; offset < 0x40; offset += 4) {
            at<u32>(0x80229FA0u + i * 0x40u + offset) = 0;
            at<u32>(0x8022B620u + i * 0x40u + offset) = 0;
        }
    }
}

u32 DSPCancelTask(u32 task) {
    u32 saved_interrupts = OSDisableInterrupts();
    at<u32>(task + 8) |= 2u;
    OSRestoreInterrupts(saved_interrupts);
    return task;
}

u32 func_800D0B48(u32 task) {
    u32 saved_interrupts = OSDisableInterrupts();
    u32 current = at<u32>(0x80259EE0u);
    if (current == task) {
        at<u32>(0x80259ED0u) = task;
        at<u32>(0x80259ECCu) = 1;
        OSRestoreInterrupts(saved_interrupts);
        return task;
    }
    if (at<u32>(task + 4) >= at<u32>(current + 4)) {
        OSRestoreInterrupts(saved_interrupts);
        return 0;
    }
    at<u32>(0x80259ED0u) = task;
    at<u32>(0x80259ECCu) = 1;
    if (at<u32>(current) == 1) {
        u32 nested_interrupts = OSDisableInterrupts();
        u16 control = at<volatile u16>(0xCC00500Au);
        control = static_cast<u16>((control & 0xFF57u) | 2u);
        at<volatile u16>(0xCC00500Au) = control;
        OSRestoreInterrupts(nested_interrupts);
    }
    OSRestoreInterrupts(saved_interrupts);
    return task;
}

u32 DSPAddTask(u32 task) {
    u32 saved_interrupts = OSDisableInterrupts();
    reinterpret_cast<void (*)(u32)>(0x800D13B0u)(task);
    at<u32>(task) = 0;
    at<u32>(task + 8) = 1;
    OSRestoreInterrupts(saved_interrupts);
    if (task == at<u32>(0x80259EDCu))
        reinterpret_cast<void (*)(u32)>(0x800D1224u)(task);
    return task;
}

u32 AIGetDSPSampleRate() {
    return ((at<volatile u32>(0xCC006C00u) >> 6) & 1u) ^ 1u;
}

u32 func_800B1AA8(u32 size) {
    u32 used = at<u32>(0x80188654u);
    u32 next = used + size;
    if (next >= at<u32>(0x801888F0u)) {
        reinterpret_cast<void (*)(u32)>(0x800B9E08u)(0x1Bu);
        return 0;
    }
    at<u32>(0x80188654u) = next;
    return at<u32>(0x80188650u) + used;
}


// Batch 16: PSR render-pass setup, quad submission, joints and frame/resource state.
u32 func_800B9AF8(u32 token) {
    u32 completed = GXReadDrawSync();
    at<u16>(0x80188876) = completed;
    u32 submitted = at<u16>(0x80188874);
    if (submitted >= completed) return token <= completed || token > submitted;
    return token > submitted && token <= completed;
}
u32 func_800B2870(u32 width, u32 height, s32 bitsPerPixel, u32 mipmaps) {
    u32 levels = mipmaps ? static_cast<u32>(func_800B27D0(static_cast<s32>(width), static_cast<s32>(height))) : 1u;
    return func_800B2808(width, height, bitsPerPixel, levels);
}
s32 func_800B28C8(const u32* first, const u32* second) {
    u32 a = *first, b = *second;
    return a < b ? -1 : a == b ? 0 : 1;
}
void func_800B0A28(u32 matrices, u32 character, u32 mask) {
    if (!matrices) return;
    for (u32 i = 0; i < at<u16>(character + 0x30); ++i) {
        u32 group = at<u8>(at<u32>(character + 0x34) + i * 0x38u + 0x34);
        if (!(ppc_arithmetic_shift(mask, group) & 1u))
            for (u32 j = 0; j < 0x40; ++j) at<u8>(matrices + i * 0x40u + j) = 0;
    }
}
void func_800B4A48(s32 mode) {
    if (mode == 0 || mode == 1 || mode == 3 || mode == 4) {
        GXSetColorUpdate(1); GXSetAlphaUpdate(0);
        GXSetBlendMode(1, mode == 1 ? 6u : 4u, mode == 1 ? 7u : 5u, 0);
        GXSetTevOp(0, 0); GXSetChanCtrl(4, 0, 1, 1, 0, 0, 2);
    } else if (mode == 2) {
        GXSetColorUpdate(0); GXSetAlphaUpdate(1); GXSetBlendMode(1, 1, 1, 0);
        GXSetTevAlphaOp(0, 0, 0, 0, 0, 0); GXSetTevAlphaIn(0, 7, 7, 7, 4);
    }
}
// Existing catalog symbol name retained; these are the original perspective
// coefficient formulas observed at 0x800C9F80, rather than guessed from its name.
void C_MTXOrtho(f32* matrix, f32 top, f32 bottom, f32 left, f32 right, f32 nearZ, f32 farZ) {
    f32 horizontal = right - left, vertical = top - bottom, depth = farZ - nearZ;
    f32 one = at<f32>(0x8025ACC0), twiceNear = at<f32>(0x8025ACC4) * nearZ;
    f32 reciprocalX = one / horizontal, reciprocalY = one / vertical, reciprocalZ = one / depth;
    f32 xSum = right + left, ySum = top + bottom, product = farZ * nearZ;
    f32 zero = at<f32>(0x8025ACC8);
    matrix[0] = twiceNear * reciprocalX; matrix[1] = zero;
    matrix[2] = reciprocalX * xSum; matrix[3] = zero;
    matrix[4] = zero; matrix[5] = twiceNear * reciprocalY;
    matrix[6] = reciprocalY * ySum; matrix[7] = zero;
    matrix[8] = zero; matrix[9] = zero;
    matrix[10] = (-nearZ) * reciprocalZ; matrix[11] = reciprocalZ * (-product);
    matrix[12] = zero; matrix[13] = zero; matrix[14] = at<f32>(0x8025ACCC); matrix[15] = zero;
}
void func_800B4BB0(u32, u32, u32, u32, u32 colour) {
    f32 aspect = at<f32>(at<u32>(0x8018884C) ? 0x800F7DC0 : 0x800F7DC4);
    f32 bottom = at<f32>(0x800F7DC8), zero = at<f32>(0x800F7DD4);
    at<f32>(0x801886D4) = at<f32>(0x800F7DD0);
    at<f32>(0x801886D0) = aspect * at<f32>(0x800F7DCC);
    at<f32>(0x801886C8) = aspect; at<f32>(0x801886CC) = bottom;
    GXSetFog(0, reinterpret_cast<u8*>(&colour), zero, zero, zero, zero);
    GXSetNumChans(1); GXSetNumTexGens(1); GXSetNumTevStages(1);
    GXSetBlendMode(1, 4, 5, 0); GXSetZMode(1, 7, 0);
    GXSetTevOp(0, 0); GXSetChanCtrl(4, 0, 1, 1, 0, 0, 2); GXSetCullMode(0);
    GXLoadPosMtxImm(0x801886D8, 0); GXSetCurrentMtx(0);
    GXClearVtxDesc(); func_800A4424(reinterpret_cast<const u32*>(0x80188708));
    f32 matrix[16];
    f32 nearZ = at<f32>(0x800F7DD8);
    C_MTXOrtho(matrix, nearZ, bottom, aspect, -aspect, nearZ, at<f32>(0x800F7DDC));
    matrix[0] = -matrix[0];
    GXSetProjection(reinterpret_cast<u32>(matrix), 0);
    func_800B4A48(0); GXSetAlphaCompare(4, 0, 0, 4, 0);
}
void func_800B7F78(u32 value) { at<u32>(0x801887E0) = value; }
u32 func_800B6E08() { return at<u32>(0x801887C8); }
void func_800B9E08(u32);
void func_800B40C4(u32 descriptor, u32 colours, f32 x0, f32 y0, f32 x1, f32 y1) {
    u32 count = at<u32>(0x801886BC);
    if (count >= at<u32>(0x801888E8)) { func_800B9E08(12); return; }
    u32 output = at<u32>(0x801886B8) + count * 0x4Cu;
    at<u32>(0x801886BC) = count + 1u;
    if (colours) {
        u32 a = at<u32>(colours), d = at<u32>(colours + 12), b = at<u32>(colours + 4), c = at<u32>(colours + 8);
        at<u32>(output + 12) = a; at<u32>(output + 24) = d;
        at<u32>(output + 16) = b; at<u32>(output + 20) = c;
    } else {
        at<u32>(output + 12) = 255; at<u32>(output + 24) = 255;
        at<u32>(output + 20) = 255; at<u32>(output + 16) = 255;
    }
    at<f32>(output + 28) = at<f32>(descriptor + 8); at<f32>(output + 32) = at<f32>(descriptor + 12);
    at<f32>(output + 36) = at<f32>(descriptor + 16); at<f32>(output + 40) = at<f32>(descriptor + 20);
    if (at<u32>(0x801F7920)) {
        f32 d = at<f32>(0x801F7930), a = at<f32>(0x801F7924), b = at<f32>(0x801F7928), c = at<f32>(0x801F792C);
        at<f32>(output + 64) = b; at<f32>(output + 60) = a;
        at<f32>(output + 68) = c; at<f32>(output + 72) = d;
    } else {
        f32 zero = at<f32>(0x800F7D4C);
        at<f32>(output + 72) = zero; at<f32>(output + 64) = zero;
        at<f32>(output + 60) = zero; at<f32>(output + 68) = zero;
    }
    at<f32>(output + 44) = x0; at<f32>(output + 48) = y0;
    at<f32>(output + 52) = x1; at<f32>(output + 56) = y1;
    at<u32>(output) = at<u32>(descriptor); at<u32>(output + 4) = at<u32>(descriptor + 4);
    at<u32>(output + 8) = at<u32>(0x801F7934);
}
void func_800B8088() {
    if (!func_800B7F84()) return;
    u32 base = 0x801F7980, head = 0x801F79AC, descriptor = 0x801F79B8, state = 0x801F79E8, quad = 0x801F79F0;
    at<u32>(base) = at<u32>(0x801887F0); at<u32>(base + 0x28) = 0;
    for (u32 i = 0; i < 8; ++i) at<u32>(base + 4 + i * 4) = at<u32>(0x801F7A08 + i * 4);
    at<u32>(head) = base; at<u32>(state) = 0; at<u32>(head + 8) = 0xFFFFFFFFu;
    at<u8>(base + 0x24) = 0; at<u8>(base + 0x25) = 0; at<u8>(base + 0x26) = 0; at<u8>(base + 0x27) = 0;
    at<u32>(head + 4) = 0; at<u32>(state + 4) = 0;
    for (u32 i = 0; i < 0x30; ++i) at<u8>(descriptor + i) = 0;
    at<u32>(quad) = descriptor;
    at<u32>(descriptor + 4) = 1; at<u32>(descriptor + 0x20) = head; at<u32>(descriptor + 0x10) = state;
    at<f32>(quad + 8) = at<f32>(0x800F803C); at<f32>(quad + 12) = at<f32>(0x800F8040);
    at<f32>(quad + 16) = at<f32>(0x800F8044); at<f32>(quad + 20) = at<f32>(0x800F8048);
    at<u32>(quad + 4) = 0;
    u32 colours[4] = {255, 255, 255, at<u32>(0x801887F4)};
    f32 near = at<f32>(0x800F804C), far = at<f32>(0x800F8050);
    func_800B40C4(quad, reinterpret_cast<u32>(colours), near, near, far, far);
}
void func_800B821C() { if (func_800B7F84()) func_800B8088(); }
void ResetRoundTickCounter() { at<u32>(0x801740E0) = 0; }
void TIME_ResetAll__Fv() { ResetRoundTickCounter(); }
u32 TIME_GetElapsedGameTime__Fv() { return at<u32>(0x801740E0); }
u32 CHR_ReturnNumberOfFrames(u32 character, u32 animation) {
    u32 table = at<u32>(character + 0x38);
    return table ? at<u16>(table + animation * 16u + 4) : 0;
}

void func_800B8524(u32, u32, f32, f32, f32);
void func_800B75B4(f32*, const f32*);
void func_800BC040();

void PSR_SetProjectionMatrices(u32 mode, u32 flags, f32 fov, f32 nearZ, f32 farZ) {
    func_800B8524(mode, flags, fov, nearZ, farZ);
    if (mode == 0) {
        f32 flagScale = at<f32>(flags ? 0x800F8090 : 0x800F808C);
        f32 common = at<f32>(0x800F808C);
        func_800B7D6C(reinterpret_cast<f32*>(0x801F7C10),
            at<f32>(0x80188840), flagScale, at<f32>(0x800F809C),
            at<f32>(0x800F8088), at<f32>(0x800F8088), common,
            at<f32>(0x800F80A0),
            at<f32>(0x80188844), at<f32>(0x80188848),
            at<f32>(0x800F8094), at<f32>(0x800F8098), common, common);
    } else if (mode == 1) {
        f32 side = at<f32>(0x800F808C);
        f32 edge = at<f32>(0x800F8088);
        func_800B7EC4(reinterpret_cast<f32*>(0x801F7C10),
            at<f32>(0x80188840), side, at<f32>(0x800F809C), edge, edge,
            side, at<f32>(0x800F80A0), at<f32>(0x80188844),
            at<f32>(0x80188848), at<f32>(0x800F8094));
    } else {
        return;
    }

    f32* transposed = reinterpret_cast<f32*>(0x801F7BD0);
    f32* projection = reinterpret_cast<f32*>(0x801F7B4C);
    func_800B7438(transposed, projection);
    if (mode == 0) func_800B75B4(reinterpret_cast<f32*>(0x801F7B8C), projection);

    u32 stored = 0x80188850;
    at<f32>(stored + 0x18) = projection[14];
    at<f32>(stored + 0x04) = projection[0];
    at<f32>(stored + 0x0C) = projection[5];
    at<f32>(stored + 0x10) = at<f32>(0x800F8078);
    at<f32>(stored + 0x14) = projection[10];
    at<f32>(stored + 0x08) = at<f32>(0x800F8078);
    func_800BC040();
}

// 0x800B6DC8 (64 bytes): bind the render-state object and select the fixed
// mode-2 projection preset. The shared projection builder remains DOL code.
void func_800B6DC8(void *renderState) {
    at<void *>(0x801887C8) = renderState;
    f32 preset = at<f32>(0x800F7FA8);
    func_800B8524(2, 0, preset, preset, preset);
}

} // extern "C"
