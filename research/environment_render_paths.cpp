using u8 = unsigned char;
using u32 = unsigned int;

// Bounded renderer paths. Fixtures use one ordinary or event-geometry object
// among otherwise inactive slots.
extern "C" void PSR_SetCurrentLightingEnv(void *lightingEnvironment);
extern "C" void PSR_SetObjectAlpha(void *renderContext, void *geometry, u32 alpha);
extern "C" u32 PSR_ReturnGeometryFromID(void *renderContext, const char *name);
extern "C" void SetRotation__10CRotMatrixG5Vec3Ff(void *rotation, const float *angles, float scale);
extern "C" void MATHS_SetPSRMtxFromCRotMtx__FP10PSR_MATRIXP10CRotMatrix(void *matrix, void *rotation);
extern "C" void MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20(void *output, void *left, void *right);
extern "C" void PSR_ClipAndAddObjectToRenderList(void *renderContext, void *geometry);
extern "C" void MISC_RenderShadow(void *shadow, u32 alphaStep, float opacity);

static float render_fmadds(float a, float b, float c) {
    float result;
    __asm__ volatile("fmadds %0, %1, %2, %3" : "=f"(result) : "f"(a), "f"(b), "f"(c));
    return result;
}

static float render_curve_factor(u32 phase) {
    if (phase <= 0x13u)
        return 0.0f;
    if (phase <= 0x27u)
        return static_cast<float>(phase - 20u) / 20.0f;
    const u32 adjusted = phase - 40u;
    const float amplitude = 0.6f - static_cast<float>(adjusted) * 0.02f;
    const float sine = *reinterpret_cast<const volatile float *>(
        0x800FB660u + ((adjusted % 10u) * 0x90u));
    return render_fmadds(amplitude, sine, 1.0f);
}

static float render_oscillation_factor(u32 phase) {
    const float amplitude = 0.6f - static_cast<float>(phase) * 0.02f;
    const float sine = *reinterpret_cast<const volatile float *>(
        0x800FB660u + ((phase % 10u) * 0x90u));
    return render_fmadds(amplitude, sine, 1.0f);
}

extern "C" __attribute__((section(".text.render_objects_verified_paths")))
void RenderObjectsVerifiedPaths(void *environment) {
    volatile u8 *const env = static_cast<volatile u8 *>(environment);
    u8 *const envBytes = static_cast<u8 *>(environment);
    u8 *const game = *reinterpret_cast<u8 **>(0x801A5B44u);
    u8 *const lighting = *reinterpret_cast<u8 **>(game + 0x2D87Cu);
    PSR_SetCurrentLightingEnv(lighting + 0x212Cu);

    for (u32 slot = 0; slot != 50; ++slot) {
        const u32 objectOffset = 0x22ACu + slot * 0x1BB0u;
        const u8 status = env[objectOffset + 0x1BA4u];
        if (status == 1 || status == 2 || status == 3 || status == 4 || status == 6 ||
            status == 7 || status == 9 || status == 11) {
            u8 *const object = envBytes + objectOffset;
            u8 *const geometry = object + 0x750;
            PSR_SetObjectAlpha(envBytes + 0x20E8u, geometry,
                               object[0x1BAC]);

            alignas(16) u8 rotation[0x40];
            alignas(16) u8 rotationMatrix[0x4C];
            alignas(16) u8 outputMatrix[0x4C];
            const float unitScale = *reinterpret_cast<const volatile float *>(0x800F3854u);
            SetRotation__10CRotMatrixG5Vec3Ff(rotation, reinterpret_cast<float *>(object + 0x1B78), unitScale);
            MATHS_SetPSRMtxFromCRotMtx__FP10PSR_MATRIXP10CRotMatrix(rotationMatrix, rotation);
            MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20(outputMatrix, rotationMatrix,
                                                       object + 0x1018);

            const u32 modelAddress = *reinterpret_cast<u32 *>(geometry);
            const float modelScale = *reinterpret_cast<const float *>(modelAddress + 0x2Cu);
            float primaryScale = modelScale;
            float secondaryScale = 1.0f;
            const u32 animationPhase = object[0x1BAD];
            if (status == 2)
                primaryScale *= render_curve_factor(animationPhase);
            else if (status == 9)
                primaryScale *= 1.0f - static_cast<float>(animationPhase) / 20.0f;
            const u8 eventType = *reinterpret_cast<const u8 *>(
                *reinterpret_cast<u32 *>(object + 0x1B94) + 0x7Bu);
            if (eventType == 6 && animationPhase != 0)
                secondaryScale = render_oscillation_factor(animationPhase);
            const float minimumScale = *reinterpret_cast<const volatile float *>(0x800F3874u);
            if (primaryScale < 0.0f ? -primaryScale < minimumScale : primaryScale < minimumScale)
                primaryScale = minimumScale;
            if (secondaryScale < 0.0f ? -secondaryScale < minimumScale : secondaryScale < minimumScale)
                secondaryScale = minimumScale;
            const u32 matrixOffsets[] = {0x00, 0x04, 0x08, 0x10, 0x14, 0x18, 0x20, 0x24, 0x28};
            const u32 geometryOffsets[] = {0x10, 0x14, 0x18, 0x20, 0x24, 0x28, 0x30, 0x34, 0x38};
            const u32 objectOffsets[] = {0xFD8, 0xFDC, 0xFE0, 0xFE8, 0xFEC, 0xFF0, 0xFF8, 0xFFC, 0x1000};
            for (u32 i = 0; i != 9; ++i) {
                float value = *reinterpret_cast<float *>(outputMatrix + matrixOffsets[i]) * primaryScale;
                if (i >= 3 && i < 6)
                    value *= secondaryScale;
                *reinterpret_cast<float *>(geometry + geometryOffsets[i]) = value;
                *reinterpret_cast<float *>(object + objectOffsets[i]) =
                    *reinterpret_cast<float *>(outputMatrix + matrixOffsets[i]);
            }
            for (u32 axis = 0; axis != 3; ++axis) {
                const float position = *reinterpret_cast<float *>(object + 0x1B6Cu + axis * 4u);
                *reinterpret_cast<float *>(geometry + 0x40u + axis * 4u) = position;
                *reinterpret_cast<float *>(object + 0x1008u + axis * 4u) = position;
            }
            PSR_ClipAndAddObjectToRenderList(envBytes + 0x20E8u, geometry);
            if (status == 6)
                MISC_RenderShadow(object + 0x1058u, 0xFFu, unitScale);
        } else if (status == 5) {
            u8 *const object = envBytes + objectOffset;
            u8 *const event = *reinterpret_cast<u8 **>(object + 0x1B94u);
            u8 *const match = *reinterpret_cast<u8 **>(game + 0x518u);
            const u8 mode = match[0x5BDu];
            const u8 eventType = event[0x85u];
            const char *firstName = nullptr;
            const char *secondName = nullptr;
            if (mode == 11 && eventType == 7) {
                firstName = "PS04";
                secondName = "PP04";
            } else if (mode == 9 && eventType == 9) {
                firstName = "PH03";
                secondName = "PHT3";
            } else if (mode == 7 && eventType == 0) {
                firstName = "PH00";
                secondName = "PP00";
            } else if (mode == 5 && eventType == 6) {
                firstName = "HS04";
                secondName = "PH04";
            }
            if (firstName != nullptr) {
                const u32 selector = object[0x1BA5u];
                const u32 playerFlag = *reinterpret_cast<u32 *>(
                    game + selector * 0xB400u + 0x8CC8u);
                const u32 geometryId = PSR_ReturnGeometryFromID(
                    envBytes + 0x20E8u, playerFlag != 0 ? firstName : secondName);
                u8 *const bank = *reinterpret_cast<u8 **>(envBytes + 0x20F0u);
                const u8 *source = bank + geometryId * 0x9Cu;
                u8 *destination = object + 0x7ECu;
                for (u32 byte = 0; byte != 0x9Cu; ++byte)
                    destination[byte] = source[byte];
            }

            u8 *geometry = object + 0x750u;
            if (status == 5 && *reinterpret_cast<u32 *>(event + 4) != 0)
                geometry = object + 0x7ECu;
            PSR_SetObjectAlpha(envBytes + 0x20E8u, geometry, 0x7Fu);
            const u32 modelAddress = *reinterpret_cast<u32 *>(geometry);
            const float modelScale = *reinterpret_cast<const float *>(modelAddress + 0x2Cu);
            const u32 objectOffsets[] = {0xFD8, 0xFDC, 0xFE0, 0xFE8, 0xFEC, 0xFF0, 0xFF8, 0xFFC, 0x1000};
            const u32 geometryOffsets[] = {0x10, 0x14, 0x18, 0x20, 0x24, 0x28, 0x30, 0x34, 0x38};
            for (u32 i = 0; i != 9; ++i)
                *reinterpret_cast<float *>(geometry + geometryOffsets[i]) =
                    *reinterpret_cast<float *>(object + objectOffsets[i]) * modelScale;
            for (u32 axis = 0; axis != 3; ++axis)
                *reinterpret_cast<float *>(geometry + 0x40u + axis * 4u) =
                    *reinterpret_cast<float *>(object + 0x1008u + axis * 4u);
            PSR_ClipAndAddObjectToRenderList(envBytes + 0x20E8u, geometry);
        }
    }

    PSR_SetCurrentLightingEnv(nullptr);
}
