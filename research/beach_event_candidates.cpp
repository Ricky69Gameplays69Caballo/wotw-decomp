#include <stdint.h>

namespace {
inline volatile float &dol_float(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}

// The renderer asks the active Beach geometry to enumerate its text tokens.
// The geometry and token iterator are engine objects addressed through the
// original game-global layout; their constructors/iteration remain the DOL
// implementations so this replacement preserves their ownership semantics.
extern "C" void func_80068F14(void *object) {
    using TokenInit = void (*)(void *, void *, int);
    using TokenNext = int (*)(void *);

    uint8_t *self = static_cast<uint8_t *>(object);
    uint32_t game = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
    uint32_t geometryArray = *reinterpret_cast<volatile uint32_t *>(game + 0x1E8u);
    uint32_t geometry = geometryArray + self[0x3F21] * 0x9Cu;
    alignas(4) uint8_t token[0x40];

    reinterpret_cast<TokenInit>(0x800B1B00u)(
        reinterpret_cast<void *>(geometry), token, 2);
    while (reinterpret_cast<TokenNext>(0x800B1EC4u)(token) != 0) {
        uint32_t count = *reinterpret_cast<uint32_t *>(token + 0x28);
        // The original stack local is based at r1+8; its +0x34(r1) access is
        // therefore field +0x2C in this token buffer.
        uint32_t entry = *reinterpret_cast<uint32_t *>(token + 0x2C);
        for (uint32_t index = 0; index < count; ++index) {
            *reinterpret_cast<uint8_t *>(entry + 3) = self[0x3F40 + index];
            entry += 4;
        }
    }
}

// Timed Beach event: camera intro, character reveal, and reset loop.
// Engine-owned helpers remain calls into the original DOL while this routine's
// state transitions and object updates are expressed in C++.
extern "C" void func_80068FA8(void *object) {
    using Random = int (*)(int, int);
    using AddCameraPoint = int (*)(void *, void *, void *, int, int);
    using RemoveCameraPoint = void (*)(void *, unsigned char);
    using AudioStart = void (*)(void *, void *, int);
    using AudioUpdate = void (*)(void *);
    using CharacterInit = void (*)(void *, void *);
    using CharacterConfigure = void (*)(void *, int, void *, void *, void *);
    using Update = void (*)(void *);

    uint8_t *self = static_cast<uint8_t *>(object);
    uint32_t game = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
    if (*reinterpret_cast<volatile uint32_t *>(game + 0x2D89Cu) != 0)
        *reinterpret_cast<uint32_t *>(self + 0x3F28) = 3;

    uint32_t frame = *reinterpret_cast<uint32_t *>(self + 0x3F28);
    switch (self[0x4668]) {
    case 0:
        frame += 3;
        *reinterpret_cast<uint32_t *>(self + 0x3F28) = frame;
        if (frame == 0x168) {
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = 3;
            int32_t delay = --*reinterpret_cast<int32_t *>(self + 0x3F24);
            *reinterpret_cast<int32_t *>(self + 0x3F24) = delay;
            if (delay == 0 && *reinterpret_cast<int32_t *>(self + 0x45E4) == 0) {
                self[0x4668] = 1;
                *reinterpret_cast<uint32_t *>(self + 0x3F28) = 0;
                if (self[0x45E0] == 0xC7) {
                    void *camera = *reinterpret_cast<void **>(game + 0x2D878);
                    self[0x45E0] = static_cast<unsigned char>(reinterpret_cast<AddCameraPoint>(0x8002B2E8u)(camera, self + 0x45C8, self + 0x45C8, 1, 0));
                    self[0x45E1] = static_cast<unsigned char>(reinterpret_cast<AddCameraPoint>(0x8002B2E8u)(camera, self + 0x45D4, self + 0x45D4, 1, 0));
                }
            }
        }
        break;
    case 1:
        if (++frame == 0x168) {
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = frame;
            alignas(8) uint8_t audio[8];
            void *audioObject = *reinterpret_cast<void **>(game + 0x2D894);
            reinterpret_cast<AudioStart>(0x8007B7F4u)(audio, audioObject, 0x1A);
            reinterpret_cast<AudioUpdate>(0x8007C2F0u)(audio);
            self[0x4668] = 2;
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = 0;
        } else {
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = frame;
        }
        break;
    case 2:
        if (++frame == 0x78) {
            self[0x4668] = 3;
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = 0;
            float start = *reinterpret_cast<volatile float *>(0x800F5C5Cu);
            void *roster = *reinterpret_cast<void **>(game + 0x4F4);
            int count = *reinterpret_cast<unsigned char *>(static_cast<uint8_t *>(roster) + 0x1C48);
            for (int slot = 0; slot < 2; ++slot) {
                uint8_t *player = self + slot * 0xBFC;
                player[0x3280] = 1;
                int index;
                if (slot == 0) {
                    index = reinterpret_cast<Random>(0x80004C18u)(0, count - 1);
                } else {
                    int offset = reinterpret_cast<Random>(0x80004C18u)(1, count - 1);
                    index = (self[0x3281] + offset) % count;
                }
                player[0x3281] = static_cast<uint8_t>(index);
                *reinterpret_cast<float *>(player + 0x3284) = start;
                void *character = player + 0x2728;
                void *rosterEntry = static_cast<uint8_t *>(roster) + index * 0x2D4;
                reinterpret_cast<CharacterInit>(0x80079E4Cu)(character, rosterEntry);
                reinterpret_cast<CharacterConfigure>(0x8007A30Cu)(character, 0, static_cast<uint8_t *>(character) + 0xB54, static_cast<uint8_t *>(character) + 0xB3C, static_cast<uint8_t *>(character) + 0xB48);
                for (unsigned component = 0; component < 3; ++component) {
                    unsigned offset = 0x3270u + component * 4u;
                    float value = *reinterpret_cast<float *>(player + offset);
                    *reinterpret_cast<float *>(player + offset) = -value;
                }
            }
        } else {
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = frame;
        }
        break;
    case 3:
        if (++frame == 0x48) {
            self[0x4668] = 4;
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = 0;
        } else {
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = frame;
        }
        break;
    case 4:
        if (++frame == 0x168) {
            self[0x4668] = 5;
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = 0;
            void *camera = *reinterpret_cast<void **>(game + 0x2D878);
            for (unsigned i = 0; i < 2; ++i) {
                if (self[0x45E0 + i] != 0xC7) {
                    reinterpret_cast<RemoveCameraPoint>(0x8002B37Cu)(camera, self[0x45E0 + i]);
                    self[0x45E0 + i] = 0xC7;
                }
            }
        } else {
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = frame;
        }
        break;
    case 5:
        if (++frame == 0xB4) {
            self[0x4668] = 0;
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = 0;
            *reinterpret_cast<int32_t *>(self + 0x3F24) = reinterpret_cast<Random>(0x80004C18u)(5, 10);
        } else {
            *reinterpret_cast<uint32_t *>(self + 0x3F28) = frame;
        }
        break;
    default:
        break;
    }

    reinterpret_cast<Update>(0x80068674u)(object);
    reinterpret_cast<Update>(0x80068A18u)(object);
    reinterpret_cast<Update>(0x80068CF4u)(object);
}

// Beach event vtable helper at 0x800696EC. It emits one 0x14-byte marker
// record for each active player and marks states 2 through 4 in the caller's
// flag byte.
extern "C" int func_800696EC(void *object, void *records, uint8_t *flags) {
    uint8_t *self = static_cast<uint8_t *>(object);
    uint8_t state = self[0x4668];
    if (state >= 2 && state <= 4)
        *flags |= 1;

    uint8_t *out = static_cast<uint8_t *>(records);
    uint32_t emitted = 0;
    float recordW = dol_float(0x800F5C80u);
    for (uint32_t playerIndex = 0; playerIndex < 2; ++playerIndex) {
        uint8_t *player = self + playerIndex * 0xBFCu;
        if (player[0x3280] != 1)
            continue;
        uint8_t *record = out + emitted * 0x14u;
        for (uint32_t component = 0; component < 3; ++component) {
            uint32_t bits = *reinterpret_cast<uint32_t *>(player + 0x3264u + component * 4u);
            *reinterpret_cast<uint32_t *>(record + component * 4u) = bits;
        }
        *reinterpret_cast<float *>(record + 0x0C) = recordW;
        record[0x10] = 0x66;
        ++emitted;
    }
    return static_cast<int>(emitted);
}

// Render the Beach event geometry and, during the reveal phase, the two
// special-event character instances. Renderer and character backends remain
// original DOL dependencies; this routine owns their ordering and arguments.
extern "C" void func_80069318(void *object) {
    using Update = void (*)(void *);
    using Submit = void (*)(void *, void *);
    using FaceMatrix = void (*)(void *, void *);
    using BuildFrame = void *(*)(void *, void *, uint32_t, void *);
    using Interpolate = void (*)(void *, void *);
    using BuildJoints = void (*)(void *, void *, void *, uint32_t);
    using Transform = void (*)(void *, void *, void *);
    using SetSceneMatrix = void (*)(float, float, float, float);
    using SetLight = void (*)(uint32_t, float, float, float, float, float, float);
    using DrawCharacter = void (*)(void *, void *, void *);

    uint8_t *self = static_cast<uint8_t *>(object);
    reinterpret_cast<Update>(0x80068190u)(object);
    reinterpret_cast<Update>(0x80068444u)(object);

    uint8_t state = self[0x4668];
    if (state == 4) {
        reinterpret_cast<Update>(0x80068E7Cu)(object);
    } else if (state == 0 && *reinterpret_cast<uint32_t *>(self + 0x3F28) == 0) {
        reinterpret_cast<Update>(0x80068F14u)(object);
    }

    uint32_t game = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
    uint32_t geometryArray = *reinterpret_cast<uint32_t *>(game + 0x1E8u);
    void *renderContext = reinterpret_cast<void *>(game + 0x1E0u);
    uint32_t geometryIndex = self[0x3F20];
    uint8_t *geometry = reinterpret_cast<uint8_t *>(geometryArray + geometryIndex * 0x9Cu);
    *reinterpret_cast<float *>(geometry + 0x44) = *reinterpret_cast<float *>(self + 0x4664);
    *reinterpret_cast<float *>(geometry + 0x48) = *reinterpret_cast<float *>(self + 0x3F34);
    reinterpret_cast<Submit>(0x800B8B68u)(renderContext, geometry);

    geometryIndex = self[0x3F21];
    geometry = reinterpret_cast<uint8_t *>(geometryArray + geometryIndex * 0x9Cu);
    *reinterpret_cast<float *>(geometry + 0x44) = *reinterpret_cast<float *>(self + 0x4664) + dol_float(0x800F5C60u);
    *reinterpret_cast<float *>(geometry + 0x48) = *reinterpret_cast<float *>(self + 0x3F34) - dol_float(0x800F5C64u);
    reinterpret_cast<Submit>(0x800B8B68u)(renderContext, geometry);

    for (uint32_t i = 0; i < 3; ++i) {
        geometryIndex = self[0x4660 + i];
        geometry = reinterpret_cast<uint8_t *>(geometryArray + geometryIndex * 0x9Cu);
        reinterpret_cast<Submit>(0x800B8B68u)(renderContext, geometry);
    }

    const float baseLight = dol_float(0x800F5C78u);
    const float secondaryLight = dol_float(0x800F5C7Cu);
    const float matrixIdentity = dol_float(0x800F5C68u);
    const float matrixUp = dol_float(0x800F5C6Cu);
    const float matrixDepth = dol_float(0x800F5C70u);
    const float matrixLast = dol_float(0x800F5C74u);

    for (uint32_t slot = 0; slot < 2; ++slot) {
        uint8_t *player = self + slot * 0xBFCu;
        uint8_t status = player[0x3280];
        if (status != 1 && status != 2 && status != 3)
            continue;

        if (status == 1 || status == 3) {
            uint8_t *character = player + 0x2728;
            uint8_t *matrix = character + 0xB60;
            reinterpret_cast<FaceMatrix>(0x80003A0Cu)(character + 0xB70, character + 0xB48);

            *reinterpret_cast<float *>(matrix + 0x40) = *reinterpret_cast<float *>(player + 0x3264);
            *reinterpret_cast<float *>(matrix + 0x44) = *reinterpret_cast<float *>(player + 0x3284);
            *reinterpret_cast<float *>(matrix + 0x48) = *reinterpret_cast<float *>(player + 0x326C);
            uint32_t scaleAddress = *reinterpret_cast<uint32_t *>(character + 0xB60);
            float scale = *reinterpret_cast<float *>(scaleAddress + 0x2Cu);
            const uint32_t scaledOffsets[] = {0x10, 0x14, 0x18, 0x20, 0x24, 0x28, 0x30, 0x34, 0x38};
            for (uint32_t offset : scaledOffsets)
                *reinterpret_cast<float *>(matrix + offset) *= scale;

            reinterpret_cast<Submit>(0x800B8B68u)(renderContext, matrix);
        } else {
            uint8_t *matrix = reinterpret_cast<uint8_t *>(0x801A5D80u + self[0x2720] * 0x40u);
            *reinterpret_cast<float *>(matrix + 0x00) = matrixIdentity;
            *reinterpret_cast<float *>(matrix + 0x04) = matrixIdentity;
            *reinterpret_cast<float *>(matrix + 0x08) = matrixUp;
            *reinterpret_cast<float *>(matrix + 0x0C) = matrixIdentity;
            *reinterpret_cast<float *>(matrix + 0x10) = matrixIdentity;
            *reinterpret_cast<float *>(matrix + 0x14) = matrixUp;
            *reinterpret_cast<float *>(matrix + 0x18) = matrixIdentity;
            *reinterpret_cast<float *>(matrix + 0x1C) = matrixIdentity;
            *reinterpret_cast<float *>(matrix + 0x20) = matrixDepth;
            *reinterpret_cast<float *>(matrix + 0x24) = matrixIdentity;
            *reinterpret_cast<float *>(matrix + 0x28) = matrixIdentity;
            *reinterpret_cast<float *>(matrix + 0x2C) = matrixIdentity;
            *reinterpret_cast<float *>(matrix + 0x30) = *reinterpret_cast<float *>(player + 0x3264);
            *reinterpret_cast<float *>(matrix + 0x34) = *reinterpret_cast<float *>(player + 0x3284);
            *reinterpret_cast<float *>(matrix + 0x38) = *reinterpret_cast<float *>(player + 0x326C);
            *reinterpret_cast<float *>(matrix + 0x3C) = matrixLast;
            *reinterpret_cast<uint32_t *>(self + 0x2048) = reinterpret_cast<uintptr_t>(matrix);

            alignas(8) uint8_t frameInfo[0x18];
            alignas(8) uint8_t constructor[0x28];
            alignas(8) uint8_t interpolated[0x28];
            alignas(8) uint8_t transformed[0x10];
            *reinterpret_cast<float *>(frameInfo + 0x00) = matrixIdentity;
            *reinterpret_cast<uint16_t *>(frameInfo + 0x04) = *reinterpret_cast<uint16_t *>(self + 0x2064);
            *reinterpret_cast<uint16_t *>(frameInfo + 0x06) = *reinterpret_cast<uint16_t *>(self + 0x2066);
            *reinterpret_cast<float *>(frameInfo + 0x08) = *reinterpret_cast<float *>(self + 0x2060);
            reinterpret_cast<BuildFrame>(0x800B0914u)(constructor, self + 4, 0, frameInfo);
            reinterpret_cast<Interpolate>(0x800AF534u)(interpolated, constructor);
            reinterpret_cast<BuildJoints>(0x800B08ECu)(self + 0x21E0, self + 4, interpolated,
                *reinterpret_cast<uint16_t *>(self + 0x206A));
            reinterpret_cast<Transform>(0x80003918u)(transformed, reinterpret_cast<void *>(game + 0x270u), player + 0x3264);
            reinterpret_cast<SetSceneMatrix>(0x800B0B48u)(baseLight, baseLight, baseLight, matrixLast);
            reinterpret_cast<SetLight>(0x800B0B90u)(0, baseLight, baseLight, baseLight,
                matrixIdentity, secondaryLight, matrixIdentity);
            reinterpret_cast<SetLight>(0x800B0B90u)(1, baseLight, baseLight, baseLight,
                matrixIdentity, secondaryLight, matrixIdentity);
            reinterpret_cast<DrawCharacter>(0x800B0BDCu)(self + 0x21E0, self + 4, self + 0x2048);
            if (self[0x2720] == 1)
                self[0x2720] = 0;
            else
                self[0x2720] = 1;
        }
    }
}
inline volatile float &curve_value(uint32_t index) {
    return dol_float(0x800FBC00u + index * 4u);
}
inline float ppc_fmadds(float value, float multiplier, float addend) {
    float result;
    __asm__ volatile ("fmadds %0, %1, %2, %3"
                      : "=f"(result) : "f"(value), "f"(multiplier), "f"(addend));
    return result;
}
}

// Beach special-event angle/height curves, recovered from DOL 0x80068444.
// The curve selector and frame live in the event object; the two outputs are
// stored at +0x3F34 and +0x4664.
extern "C" void func_80068444(void *object) {
    uint8_t *self = static_cast<uint8_t *>(object);
    uint32_t state = self[0x4668];
    uint32_t frame = *reinterpret_cast<uint32_t *>(self + 0x3F28);
    float value;
    float output;

    switch (state) {
    case 0:
        value = curve_value(frame);
        output = ppc_fmadds(value, dol_float(0x800F5BA4),
                                dol_float(0x800F5BA8));
        *reinterpret_cast<float *>(self + 0x3F34) = dol_float(0x800F5BAC);
        *reinterpret_cast<float *>(self + 0x4664) = output;
        return;
    case 1:
        if (frame <= 0xB3) {
            value = curve_value(frame) + dol_float(0x800F5BB0);
        } else {
            volatile float product = curve_value(frame - 0xB4) * dol_float(0x800F5BA4);
            value = dol_float(0x800F5BB4) - product;
        }
        *reinterpret_cast<float *>(self + 0x3F34) = dol_float(0x800F5BAC);
        *reinterpret_cast<float *>(self + 0x4664) = value;
        return;
    case 2: {
        uint32_t scaled = frame * 0xB4u;
        uint32_t reciprocalHigh = static_cast<uint32_t>(
            (static_cast<uint64_t>(scaled) * 0x88888889ull) >> 32);
        uint32_t byteOffset = (reciprocalHigh >> 4) & 0x0FFFFFFCu;
        value = curve_value(byteOffset >> 2);
        volatile float product = value * dol_float(0x800F5BA4);
        output = dol_float(0x800F5BA8) - product;
        float secondary = ppc_fmadds(value, dol_float(0x800F5BB8),
                                         dol_float(0x800F5BBC));
        *reinterpret_cast<float *>(self + 0x3F34) = secondary;
        *reinterpret_cast<float *>(self + 0x4664) = output;
        return;
    }
    case 3:
        value = curve_value(frame * 5u);
        *reinterpret_cast<float *>(self + 0x3F34) = dol_float(0x800F5BC0);
        *reinterpret_cast<float *>(self + 0x4664) = ppc_fmadds(
            value, dol_float(0x800F5BA4), dol_float(0x800F5BA8));
        return;
    case 4:
        value = curve_value((frame * 3u) % 360u);
        *reinterpret_cast<float *>(self + 0x3F34) = dol_float(0x800F5BC0);
        *reinterpret_cast<float *>(self + 0x4664) = ppc_fmadds(
            value, dol_float(0x800F5BA4), dol_float(0x800F5BA8));
        return;
    case 5:
        value = curve_value(frame);
        *reinterpret_cast<float *>(self + 0x3F34) = dol_float(0x800F5BC0);
        *reinterpret_cast<float *>(self + 0x4664) = ppc_fmadds(
            value, dol_float(0x800F5BC4), dol_float(0x800F5BC8));
        return;
    default:
        return;
    }
}
