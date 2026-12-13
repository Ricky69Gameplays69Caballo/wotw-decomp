#include <stdint.h>

// Verified prefix of FilterInvalidInputs__11CPlayerAnimUl (DOL 0x80038258-
// 0x8003831C). The remaining environment, effect, mode and timer filters stay
// in the original routine until their dependencies and paths are recovered.
extern "C" uint64_t FilterInvalidInputsStateMaskPath(void *animation,
                                                       uint32_t unused,
                                                       uint32_t inputHigh,
                                                       uint32_t inputLow) {
    (void)unused;
    uint8_t *self = static_cast<uint8_t *>(animation);
    const uint8_t state = self[0x7E04];

    if (state == 0x12 || (state >= 0x1E && state <= 0x26))
        inputLow &= ~(1u << 14);

    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x834));
    if ((inputLow & 0x100u) != 0) {
        inputLow |= 0x00100000u;
        *reinterpret_cast<uint32_t *>(owner + 0x87B4) = 0;
    } else if ((inputLow & 0x200u) != 0) {
        inputLow |= 0x00100000u;
        *reinterpret_cast<uint32_t *>(owner + 0x87B4) = 1;
    }

    return (static_cast<uint64_t>(inputHigh) << 32) | inputLow;
}

// Second verified FilterInvalidInputs segment (DOL 0x800383BC-0x80038498).
// It applies event/state-specific input masks and advances the two input
// suppression timers. Environment queries and effects occur outside this span.
extern "C" uint64_t FilterInvalidInputsModeAndTimerPath(void *animation,
                                                         uint32_t unused,
                                                         uint32_t inputHigh,
                                                         uint32_t inputLow) {
    (void)unused;
    uint8_t *self = static_cast<uint8_t *>(animation);
    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x834));
    const uint8_t state = self[0x7E04];

    if ((*reinterpret_cast<uint32_t *>(self + 0x7DFC) & 0x00080000u) != 0)
        inputLow |= 0x000000E0u;

    if (owner[0x87AF] == 7 && (inputLow & 0x00100000u) != 0 &&
        state >= 7 && state <= 10) {
        inputLow &= ~0x00100000u;
        inputHigh |= 0x10u;
    }

    if (state == 12 && (inputLow & 0x4u) != 0 && owner[0x87AD] != 2)
        *reinterpret_cast<uint32_t *>(self + 0x7DFC) |= 0x00010000u;

    if ((inputLow & 0x00080000u) != 0 &&
        !((state >= 7 && state <= 10) || state == 14 || state == 15))
        inputLow &= ~0x00080000u;

    if (self[0x942] != 0) {
        --self[0x942];
        if (owner[0xB3EC] == 0)
            inputLow &= ~1u;
    }

    if ((inputLow & 1u) != 0) {
        const uint32_t fps = *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
        self[0x942] = static_cast<uint8_t>((fps * 3u) >> 2);
        self[0x92D] = fps > 30 ? 4 : 2;
    }

    if (self[0x92D] != 0) {
        --self[0x92D];
        inputLow |= 1u;
    }

    if (owner[0x87AD] == 2 && state == 12)
        inputLow &= ~0x4u;

    return (static_cast<uint64_t>(inputHigh) << 32) | inputLow;
}

// Environment proximity/effect prefix (DOL 0x8003831C-0x800383BC).
// The called environment query and effect allocator remain original DOL
// dependencies; this candidate recovers their dispatch and surrounding logic.
extern "C" uint64_t FilterInvalidInputsEnvironmentEffectPath(void *animation,
                                                               uint32_t unused,
                                                               uint32_t inputHigh,
                                                               uint32_t inputLow) {
    (void)unused;
    using ObjectInRange = uint32_t (*)(void *, void *, float);
    using CreateEffect = void (*)(void *, uint32_t, void *, float, uint32_t,
                                  void *, uint32_t, void *);

    uint8_t *self = static_cast<uint8_t *>(animation);
    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x834));
    uint32_t game = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
    uint8_t *gameData = reinterpret_cast<uint8_t *>(game);
    void *environment = *reinterpret_cast<void **>(gameData + 0x2D87C);
    void *position = *reinterpret_cast<void **>(self + 0x89C);
    float radius = *reinterpret_cast<float *>(owner + 0xAFD0);
    uint32_t result = reinterpret_cast<ObjectInRange>(0x80031260u)(environment, position, radius);
    owner[0x87AC] = static_cast<uint8_t>(result);

    if (owner[0x87AC] != 0x63) {
        uint8_t *environmentBytes = static_cast<uint8_t *>(environment);
        uint8_t *object = environmentBytes + owner[0x87AC] * 0x1BB0u;
        uint8_t *characterInfo = *reinterpret_cast<uint8_t **>(self + 0x84C);
        if (object[0x3E50] == 3 && characterInfo[3] != 9) {
            void *effectSystem = *reinterpret_cast<void **>(gameData + 0x2D888);
            const float effectScale = *reinterpret_cast<volatile float *>(0x800F3F4Cu);
            reinterpret_cast<CreateEffect>(0x8004DFCCu)(effectSystem, 4, nullptr,
                effectScale, characterInfo[2], nullptr, 0, nullptr);
        }
    }

    return (static_cast<uint64_t>(inputHigh) << 32) | inputLow;
}

// Mode/state-dependent mask block (DOL 0x800385B0-0x800388EC).
// PPC bit ranges are numbered from the most-significant bit. rlwinm keeps
// the inclusive wrapping range and clears every other bit.
static uint32_t maskPpcRange(uint32_t value, unsigned first, unsigned last) {
    uint32_t mask = 0;
    for (unsigned bit = first;; bit = (bit + 1) & 31) {
        mask |= uint32_t(1) << (31 - bit);
        if (bit == last) break;
    }
    return value & mask;
}

extern "C" uint64_t FilterInvalidInputsModeStateMaskPath(void *animation,
                                                            uint32_t unused,
                                                            uint32_t inputHigh,
                                                            uint32_t inputLow) {
    (void)unused;
    uint8_t *self = static_cast<uint8_t *>(animation);
    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x834));
    uint8_t mode = owner[0x87AF];
    uint8_t state = self[0x7E04];
    uint8_t character = *reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x84C) + 3);

    if (owner[0x87AE] == 0x63) {
        inputLow = maskPpcRange(inputLow, 12, 10);
        inputLow = maskPpcRange(inputLow, 27, 25);
        inputLow = maskPpcRange(inputLow, 26, 24);
        inputLow = maskPpcRange(inputLow, 25, 23);
        inputLow = maskPpcRange(inputLow, 18, 16);
        goto proximity;
    }

    if (character != 9 || owner[0xB3EC] != 0) {
        inputLow = maskPpcRange(inputLow, 28, 26);
        inputLow = maskPpcRange(inputLow, 29, 27);
    }

    {
        uint16_t tableWord = *reinterpret_cast<volatile uint16_t *>(
            0x8017D03Cu + uint32_t(state) * 14);
        bool tableFlag = (tableWord >> 15) != 0;
        switch (mode) {
        case 0:
        case 7:
            inputLow = maskPpcRange(inputLow, 27, 25);
            inputLow = maskPpcRange(inputLow, 26, 24);
            inputLow = maskPpcRange(inputLow, 25, 23);
            break;
        case 1:
            inputLow = maskPpcRange(inputLow, 27, 25);
            inputLow = maskPpcRange(inputLow, 26, 24);
            inputLow = maskPpcRange(inputLow, 25, 23);
            inputLow = maskPpcRange(inputLow, 22, 20);
            inputLow = maskPpcRange(inputLow, 21, 19);
            break;
        case 2:
            if (tableFlag && (inputLow & (1u << 6)))
                *reinterpret_cast<uint32_t *>(self + 0x7DFC) |= 0x00080000u;
            inputLow = maskPpcRange(inputLow, 12, 10);
            inputLow = maskPpcRange(inputLow, 27, 25);
            inputLow = maskPpcRange(inputLow, 25, 23);
            break;
        case 3:
            if (tableFlag && (inputLow & (1u << 7)))
                *reinterpret_cast<uint32_t *>(self + 0x7DFC) |= 0x00080000u;
            inputLow = maskPpcRange(inputLow, 12, 10);
            inputLow = maskPpcRange(inputLow, 27, 25);
            inputLow = maskPpcRange(inputLow, 26, 24);
            break;
        case 4:
            if (tableFlag && (inputLow & (1u << 5)))
                *reinterpret_cast<uint32_t *>(self + 0x7DFC) |= 0x00080000u;
            inputLow = maskPpcRange(inputLow, 12, 10);
            inputLow = maskPpcRange(inputLow, 26, 24);
            inputLow = maskPpcRange(inputLow, 25, 23);
            break;
        case 99:
            inputLow = maskPpcRange(inputLow, 27, 25);
            inputLow = maskPpcRange(inputLow, 26, 24);
            inputLow = maskPpcRange(inputLow, 25, 23);
            inputLow = maskPpcRange(inputLow, 22, 20);
            inputLow = maskPpcRange(inputLow, 21, 19);
            inputLow = maskPpcRange(inputLow, 18, 16);
            inputLow = maskPpcRange(inputLow, 17, 15);
            inputLow = maskPpcRange(inputLow, 16, 14);
            break;
        default:
            break;
        }
    }

    if (*reinterpret_cast<uint32_t *>(owner + 0x87A8) != 0)
        inputLow = maskPpcRange(inputLow, 18, 16);

proximity:
    if (owner[0x87AC] == 0x63)
        inputLow &= ~1u;
    return (static_cast<uint64_t>(inputHigh) << 32) | inputLow;
}

// Owner distance/gate split (DOL 0x800388EC-0x80038958). The game selects
// one of two overlapping input masks around the owner's distance threshold.
extern "C" uint64_t FilterInvalidInputsOwnerDistanceMaskPath(void *animation,
                                                               uint32_t unused,
                                                               uint32_t inputHigh,
                                                               uint32_t inputLow) {
    (void)unused;
    uint8_t *self = static_cast<uint8_t *>(animation);
    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x834));
    float distance = *reinterpret_cast<float *>(owner + 0x87D4);
    uint32_t gate = *reinterpret_cast<uint32_t *>(owner + 0x87D8);
    float threshold = *reinterpret_cast<volatile float *>(0x800F3F50u);

    if (distance >= threshold || gate != 0)
        inputLow = maskPpcRange(inputLow, 16, 14);
    if (distance < threshold || gate != 0)
        inputLow = maskPpcRange(inputLow, 17, 15);
    return (static_cast<uint64_t>(inputHigh) << 32) | inputLow;
}

// Grabability, animation-state, and owner-flag filters (DOL
// 0x80038958-0x80038DF0). IsOtherPlayerGrabable and the character-state
// query remain original-code dependencies called through their DOL entries.
extern "C" uint64_t FilterInvalidInputsGrabStateOwnerFlagsPath(void *animation,
                                                                 uint32_t unused,
                                                                 uint32_t inputHigh,
                                                                 uint32_t inputLow) {
    (void)unused;
    using IsGrabable = int (*)(void *);
    uint8_t *self = static_cast<uint8_t *>(animation);
    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x834));
    uint8_t state = self[0x7E04];
    uint8_t *characterInfo = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x84C));
    uint8_t character = characterInfo[3];

    if (!reinterpret_cast<IsGrabable>(0x8003B7FCu)(self)) {
        inputLow = maskPpcRange(inputLow, 31, 29);
    } else {
        if (owner[0xB3EC] == 0)
            inputLow = maskPpcRange(inputLow, 0, 30);
    }
    if (state != 0x2F && state != 0x1B)
        inputLow = maskPpcRange(inputLow, 6, 4);

    if ((*reinterpret_cast<uint32_t *>(self + 0x7DFC) & 0x10u) != 0) {
        inputLow = maskPpcRange(inputLow, 30, 28);
        inputLow = maskPpcRange(inputLow, 29, 27);
        inputLow = maskPpcRange(inputLow, 28, 26);
        inputLow = maskPpcRange(inputLow, 0, 30);
        inputLow = maskPpcRange(inputLow, 22, 20);
        inputLow = maskPpcRange(inputLow, 10, 8);
        inputLow = maskPpcRange(inputLow, 9, 7);
        inputLow = maskPpcRange(inputLow, 16, 14);
        inputLow = maskPpcRange(inputLow, 15, 13);
        inputLow = maskPpcRange(inputLow, 14, 12);
    }

    uint32_t ownerFlags = *reinterpret_cast<uint32_t *>(owner + 0xB3E0);
    if ((ownerFlags & 0x80u) != 0) {
        inputLow = maskPpcRange(inputLow, 10, 8);
        inputLow = maskPpcRange(inputLow, 9, 7);
        inputLow = maskPpcRange(inputLow, 6, 4);
        inputLow |= 0x00200000u;
    }
    if ((ownerFlags & 0x800u) != 0) {
        inputHigh = 0;
        inputLow = maskPpcRange(inputLow, 1, 1) | 0x00200000u;
    }

    if ((inputLow & (1u << 17)) != 0) {
        uint32_t game = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
        uint32_t playerIndex = characterInfo[0];
        void *characterState = reinterpret_cast<void *>(
            game + 0x2D520u + playerIndex * 0x38u);
        using IsCharacterStateValid = int (*)(void *);
        if (!reinterpret_cast<IsCharacterStateValid>(0x800482A8u)(characterState))
            inputLow = maskPpcRange(inputLow, 15, 13);
    }

    if (character == 9) {
        inputLow = maskPpcRange(inputLow, 0, 30);
        inputLow = maskPpcRange(inputLow, 31, 29);
    }

    if ((*reinterpret_cast<uint32_t *>(self + 0x7DFC) & 0x8000u) != 0) {
        inputLow = maskPpcRange(inputLow, 29, 27);
        inputLow = maskPpcRange(inputLow, 28, 26);
        inputLow = maskPpcRange(inputLow, 26, 24);
        inputLow = maskPpcRange(inputLow, 25, 23);
        inputLow = maskPpcRange(inputLow, 27, 25);
    }

    if ((inputLow & (1u << 11)) == 0 && state == 0x11)
        inputLow |= 0x1000u;

    if ((ownerFlags & 0x00040000u) != 0) {
        inputLow |= 0x00200000u;
        inputLow = maskPpcRange(inputLow, 10, 8);
        inputLow = maskPpcRange(inputLow, 9, 7);
        inputLow = maskPpcRange(inputLow, 22, 20);
        inputLow = maskPpcRange(inputLow, 17, 15);
        inputLow = maskPpcRange(inputLow, 16, 14);
        inputLow = maskPpcRange(inputLow, 15, 13);
        inputHigh = maskPpcRange(inputHigh, 30, 28);
        inputHigh = maskPpcRange(inputHigh, 29, 27);
    }

    if (character == 9) {
        if ((inputLow & (1u << 20)) != 0) {
            inputLow = maskPpcRange(inputLow, 12, 10);
            if (owner[0xB3EC] != 0)
                inputHigh |= 1u;
        }
        if ((inputLow & (1u << 4)) != 0) {
            inputLow = maskPpcRange(inputLow, 28, 26);
            if (owner[0xB3EC] != 0)
                inputLow |= 8u;
            else
                inputHigh |= 1u;
        }
    }

    if (state == 0x3A) {
        inputLow &= ~1u;
        self[0x92D] = 0;
    }
    if (character != 9)
        inputLow = maskPpcRange(inputLow, 14, 12);

    *reinterpret_cast<uint32_t *>(owner + 0xB3D8) = inputHigh;
    *reinterpret_cast<uint32_t *>(owner + 0xB3DC) = inputLow;

    return (static_cast<uint64_t>(inputHigh) << 32) | inputLow;
}

// Full 2,996-byte parent routine composed from its individually recovered
// control-flow regions. The recovered regions preserve execution order and
// share the original game dependencies through their DOL entry points.
extern "C" uint64_t FilterInvalidInputsWholeCandidate(void *animation,
                                                        uint32_t unused,
                                                        uint32_t inputHigh,
                                                        uint32_t inputLow) {
    uint64_t words = FilterInvalidInputsStateMaskPath(animation, unused, inputHigh, inputLow);
    inputHigh = static_cast<uint32_t>(words >> 32);
    inputLow = static_cast<uint32_t>(words);
    words = FilterInvalidInputsEnvironmentEffectPath(animation, unused, inputHigh, inputLow);
    inputHigh = static_cast<uint32_t>(words >> 32);
    inputLow = static_cast<uint32_t>(words);
    words = FilterInvalidInputsModeAndTimerPath(animation, unused, inputHigh, inputLow);
    inputHigh = static_cast<uint32_t>(words >> 32);
    inputLow = static_cast<uint32_t>(words);
    words = FilterInvalidInputsModeStateMaskPath(animation, unused, inputHigh, inputLow);
    inputHigh = static_cast<uint32_t>(words >> 32);
    inputLow = static_cast<uint32_t>(words);
    words = FilterInvalidInputsOwnerDistanceMaskPath(animation, unused, inputHigh, inputLow);
    inputHigh = static_cast<uint32_t>(words >> 32);
    inputLow = static_cast<uint32_t>(words);
    return FilterInvalidInputsGrabStateOwnerFlagsPath(animation, unused, inputHigh, inputLow);
}
