#include <stdint.h>

extern "C" void func_80008BA0(uint32_t);
extern "C" void func_80009234(uint32_t);
extern "C" void InformNewGameFrame__13CEventManager(uint32_t);
extern "C" void TIME_UpdateGameFrameCounter__Fv(void);
extern "C" void fadeFromBlack__5CFade(void *);
extern "C" void TIME_ResetAll__Fv(void);
extern "C" void ResetClockAndQueues__13CEventManager(void *);
extern "C" void Reset__4Csfx(void *);
extern "C" void Reset__12CEnvironment(void *);
extern "C" void Initialise__7CCamera(void *);
extern "C" void func_80048060(void *);
extern "C" void func_80048D3C(void *);
extern "C" void StartMusic__6CAudio(void *);
extern "C" void Reset__4COSD(void *);
extern "C" void Pause__6CAudio(void *);
extern "C" void SHK_Pause__Fv(void);
extern "C" void Unpause__6CAudio(void *);
extern "C" void SHK_Unpause__Fv(void);
extern "C" void func_8006255C(void *);
extern "C" void func_80060864(void *);
extern "C" void func_8000D748(void);
extern "C" void func_80007634(void *);
extern "C" void func_8002FC74(void *);
extern "C" uint32_t func_8000D814(uint32_t);
extern "C" void func_800474FC(void *);
extern "C" void UpdateEffects__4Csfx(void *);
extern "C" void func_8002BFE8(void *);
extern "C" void func_8007B378(void *);
extern "C" void func_80006450(void *);
extern "C" void func_800091B8(void *);
extern "C" void func_80048BF0(void *);
extern "C" void func_8002FC54(void *);
extern "C" void func_8007AA58(void *);
extern "C" void func_8003FB4C(void *);
extern "C" void StopShocks__12CPlayerShock(void *);
extern "C" void func_8005FA00(void *);
extern "C" void func_8007AC50(void *);
extern "C" void Shutdown__9CFrontEnd(void *);
extern "C" void CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21(void *, float *, float *, float *);
extern "C" void func_8000A3E4(void *);
extern "C" uint32_t func_8000A470(void *);
extern "C" void LoadData__9CFrontEndUc(void *, uint32_t);
extern "C" void Initialise__9CFrontEndUcUc(void *, uint32_t, uint32_t);
extern "C" void SetAnalogToDigitalCopying__12CControllersb(void *, uint32_t);
extern "C" void FeLoad__6CAudio(void *);
extern "C" void LoadAndInitMusic__6CAudiob(void *, uint32_t);
extern "C" void SetMasterVolumes__6CAudioff(void *, float, float);
extern "C" void InitialiseMPEG__9CFrontEnd(void *);
extern "C" void PSR_SetProjectionMatrices(uint32_t, void *, float, float, float);
extern "C" void PSR_SetBlackAsAlpha(uint32_t);

// Readable recovery of APP_Process's common per-frame prefix (DOL 0x8000D8EC–
// 0x8000D958). The enclosing state machine remains an assembly fallback.
extern "C" void APP_ProcessFramePreamble__Fv(void) {
    const uint32_t game = *reinterpret_cast<volatile uint32_t *>(0x801A5B44);
    func_80008BA0(*reinterpret_cast<volatile uint32_t *>(0x800FC1F0));
    func_80009234(*reinterpret_cast<volatile uint32_t *>(0x800FC218));
    InformNewGameFrame__13CEventManager(
        *reinterpret_cast<volatile uint32_t *>(game + 0x2D884));

    // The original rlwinm. selects bits 8..23 (mask 0x00FFFF00).
    if ((*reinterpret_cast<volatile uint32_t *>(game + 0x500) & 0x00FFFF00u) == 0)
        TIME_UpdateGameFrameCounter__Fv();

    volatile uint8_t *state = reinterpret_cast<volatile uint8_t *>(0x80194BB8);
    if (state[0] != state[1])
        state[1] = state[0];
}

// Readable recovery of APP_Process's state-6 pause/resume reset branch
// (DOL 0x8000EAC4–0x8000EC98). Called services are dependencies; their
// implementations are recovered/verified separately or remain outside scope.
extern "C" void APP_ProcessState6__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *match = *reinterpret_cast<uint8_t **>(game + 0x518);

    *reinterpret_cast<uint32_t *>(game + 0x2D89C) = 1;
    *reinterpret_cast<uint32_t *>(game + 0x2D8D0) = 0;
    *reinterpret_cast<uint32_t *>(game + 0x2D8D4) = 0;
    *reinterpret_cast<uint32_t *>(game + 0x2D8A4) = 0;

    uint32_t mode = match[0x5BD];
    *reinterpret_cast<uint32_t *>(game + 0x2D8CC) = (mode == 2 || mode == 5) ? 0 : 1;
    if (game[0x2D874] > 2 && *reinterpret_cast<uint32_t *>(match + 0x5CC) == 0)
        *reinterpret_cast<uint32_t *>(game + 0x2D8CC) = 0;

    // The original clears both the secondary state and the mode field again
    // before beginning reset services.
    *reinterpret_cast<uint32_t *>(game + 0x2D8AC) = 0;
    *reinterpret_cast<uint32_t *>(game + 0x2D8CC) = 0;

    fadeFromBlack__5CFade(*reinterpret_cast<void **>(game + 0x2D890));
    TIME_ResetAll__Fv();
    ResetClockAndQueues__13CEventManager(*reinterpret_cast<void **>(game + 0x2D884));
    Reset__4Csfx(*reinterpret_cast<void **>(game + 0x2D888));
    Reset__12CEnvironment(*reinterpret_cast<void **>(game + 0x2D87C));

    void *specialEvent = *reinterpret_cast<void **>(game + 0x2D880);
    if (specialEvent != nullptr) {
        uint32_t *vtable = *reinterpret_cast<uint32_t **>(specialEvent);
        int16_t thisAdjustment = *reinterpret_cast<int16_t *>(
            reinterpret_cast<uint8_t *>(vtable) + 0x18);
        typedef void (*SpecialEventReset)(void *);
        SpecialEventReset reset = reinterpret_cast<SpecialEventReset *>(vtable)[7];
        reset(reinterpret_cast<uint8_t *>(specialEvent) + thisAdjustment);
    }

    Initialise__7CCamera(*reinterpret_cast<void **>(game + 0x2D878));
    uint8_t playerCount = game[0x2D875];
    for (uint32_t i = 0; i < playerCount; ++i)
        func_80048060(game + 0x2D520 + i * 0x38);
    for (uint32_t i = 0; i < playerCount; ++i)
        func_80048D3C(game + 0x2D520 + i * 0x38);

    StartMusic__6CAudio(*reinterpret_cast<void **>(game + 0x2D894));
    Reset__4COSD(*reinterpret_cast<void **>(game + 0x2D88C));
    *reinterpret_cast<volatile uint8_t *>(0x80194BB8) = 7;
}

// Branch fixture entry: the prefix performs the same frame work as APP_Process,
// then executes state 6 without running the following state-7 branch.
extern "C" void APP_ProcessState6Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    APP_ProcessState6__Fv();
}

// Readable recovery of APP_Process's state-7 gameplay/pause branch
// (DOL 0x8000EC9C–0x8000EF14). Service bodies are separate dependencies.
extern "C" void APP_ProcessState7__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    void *audio = *reinterpret_cast<void **>(game + 0x2D894);
    void *osd = *reinterpret_cast<void **>(game + 0x2D88C);

    func_80006450(*reinterpret_cast<void **>(game + 0x4FC));
    func_800091B8(game + 0x500);

    if ((*reinterpret_cast<uint32_t *>(game + 0x500) & 0x00FFFF00u) != 0) {
        Pause__6CAudio(audio);
        SHK_Pause__Fv();
        *reinterpret_cast<volatile uint32_t *>(0x800FCC90) = 1;
        return;
    }

    if (*reinterpret_cast<volatile uint32_t *>(0x800FCC90) != 0) {
        if (*reinterpret_cast<uint32_t *>(game + 0x2D8AC) == 0) {
            Unpause__6CAudio(audio);
            SHK_Unpause__Fv();
        }
        *reinterpret_cast<volatile uint32_t *>(0x800FCC90) = 0;
    }

    if (*reinterpret_cast<uint32_t *>(game + 0x2D8AC) != 0 ||
        *reinterpret_cast<uint32_t *>(game + 0x2D8A8) != 0)
        func_8006255C(osd);
    func_80060864(osd);

    if (*reinterpret_cast<uint32_t *>(game + 0x2D8A8) == 0)
        func_8000D748();

    const uint32_t transition = *reinterpret_cast<uint32_t *>(game + 0x2D8AC);
    const uint32_t transitionReady = *reinterpret_cast<uint32_t *>(game + 0x2D8B0);
    if (transition == 0 || transitionReady != 0) {
        func_80007634(*reinterpret_cast<void **>(game + 0x510));
        func_8002FC74(*reinterpret_cast<void **>(game + 0x2D87C));

        void *specialEvent = *reinterpret_cast<void **>(game + 0x2D880);
        if (specialEvent != nullptr &&
            *reinterpret_cast<uint32_t *>(game + 0x2D8C0) == 0) {
            uint32_t *vtable = *reinterpret_cast<uint32_t **>(specialEvent);
            int16_t thisAdjustment = *reinterpret_cast<int16_t *>(
                reinterpret_cast<uint8_t *>(vtable) + 0x28);
            typedef void (*SpecialEventProcess)(void *);
            SpecialEventProcess process = reinterpret_cast<SpecialEventProcess *>(vtable)[11];
            process(reinterpret_cast<uint8_t *>(specialEvent) + thisAdjustment);
        }

        const uint8_t playerCount = game[0x2D875];
        for (uint32_t i = 0; i < playerCount; ++i)
            func_80048BF0(game + 0x2D520 + i * 0x38);

        if (*reinterpret_cast<uint32_t *>(game + 0x2D8A4) != 0 &&
            func_8000D814(0x10) != 0) {
            const uint8_t gamePlayers = game[0x2D874];
            for (uint32_t i = 0; i < gamePlayers; ++i) {
                if (*(game + i * 0xB400 + 0xB90C) != 0)
                    func_800474FC(game + i * 0xB400 + 0x8CDC);
            }
        }

        UpdateEffects__4Csfx(*reinterpret_cast<void **>(game + 0x2D888));
        func_8002BFE8(*reinterpret_cast<void **>(game + 0x2D878));
    }

    func_8007B378(audio);
}

extern "C" void APP_ProcessState7Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    APP_ProcessState7__Fv();
}

// Readable recovery of APP_Process's state-8 teardown/exit branch
// (DOL 0x8000EF14–0x8000F0E8). The camera service remains a separate dependency.
extern "C" void APP_ProcessState8__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    func_8002FC54(*reinterpret_cast<void **>(game + 0x2D87C));

    void *specialEvent = *reinterpret_cast<void **>(game + 0x2D880);
    if (specialEvent != nullptr) {
        uint32_t *vtable = *reinterpret_cast<uint32_t **>(specialEvent);
        int16_t thisAdjustment = *reinterpret_cast<int16_t *>(
            reinterpret_cast<uint8_t *>(vtable) + 0x18);
        typedef void (*SpecialEventTeardown)(void *);
        SpecialEventTeardown first = reinterpret_cast<SpecialEventTeardown *>(vtable)[7];
        first(reinterpret_cast<uint8_t *>(specialEvent) + thisAdjustment);

        thisAdjustment = *reinterpret_cast<int16_t *>(
            reinterpret_cast<uint8_t *>(vtable) + 0x20);
        SpecialEventTeardown second = reinterpret_cast<SpecialEventTeardown *>(vtable)[9];
        second(reinterpret_cast<uint8_t *>(specialEvent) + thisAdjustment);
    }

    void *audio = *reinterpret_cast<void **>(game + 0x2D894);
    func_8007AA58(audio);
    const uint8_t playerCount = game[0x2D874];
    for (uint32_t i = 0; i < playerCount; ++i) {
        uint8_t *player = game + i * 0xB400 + 0x520;
        func_8003FB4C(player);
        StopShocks__12CPlayerShock(game + i * 0xB400 + 0x8D10);
    }

    func_8005FA00(*reinterpret_cast<void **>(game + 0x2D88C));
    Reset__4Csfx(*reinterpret_cast<void **>(game + 0x2D888));
    func_8007AC50(audio);
    Shutdown__9CFrontEnd(*reinterpret_cast<void **>(game + 0x518));

    uint8_t *applicationState = reinterpret_cast<uint8_t *>(0x80194BB8);
    applicationState[3] = 1;
    applicationState[0] = 2;
    applicationState[1] = 2;
    uint8_t *match = *reinterpret_cast<uint8_t **>(game + 0x518);
    match[0x433] = 0;
    match[0x434] = 6;

    float zeroVector[3] = {0.0f, 0.0f, 0.0f};
    float *cameraFrom = reinterpret_cast<float *>(0x800F0EE8);
    float *cameraTarget = reinterpret_cast<float *>(0x800F0EDC);
    uint8_t *camera = *reinterpret_cast<uint8_t **>(game + 0x2D878);
    CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21(
        camera + 0x2AC, cameraFrom, zeroVector, cameraTarget);
}

extern "C" void APP_ProcessState8Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    APP_ProcessState8__Fv();
}

// State-5 match-load stage 0 heap/event reset and frontend stage advance
// (DOL 0x8000DED0-0x8000DF1C, including the shared stage increment).
extern "C" void APP_ResetMemHeap__Fv(void);
extern "C" void func_80015800(void *);
extern "C" void APP_ProcessState5Stage0__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    uint8_t stage = frontEnd[0x433];
    if (stage != 0)
        return;
    APP_ResetMemHeap__Fv();
    void *specialEvent = *reinterpret_cast<void **>(game + 0x2D880);
    if (specialEvent != nullptr) {
        uint32_t *vtable = *reinterpret_cast<uint32_t **>(specialEvent);
        int16_t adjustment = *reinterpret_cast<int16_t *>(
            reinterpret_cast<uint8_t *>(vtable) + 8);
        typedef void (*SpecialEventReset)(void *, uint32_t);
        SpecialEventReset reset = reinterpret_cast<SpecialEventReset *>(vtable)[3];
        reset(reinterpret_cast<uint8_t *>(specialEvent) + adjustment, 3);
    }
    *reinterpret_cast<void **>(game + 0x2D880) =
        reinterpret_cast<void *>(static_cast<uintptr_t>(stage));
    func_80015800(frontEnd);
    frontEnd[0x433] = static_cast<uint8_t>(stage + 1);
}
extern "C" void APP_ProcessState5Stage0Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    APP_ProcessState5Stage0__Fv();
}

// State-5 stage-1 team metadata and audio cue path for match modes 2 and 3
// (DOL 0x8000DF20-0x8000E0D8), followed by shared stage increment.
extern "C" void func_80006650(void *, uint32_t);
extern "C" void func_8007B0A4(void *, uint32_t, uint32_t, const uint8_t *);
extern "C" void APP_ProcessState5Stage1__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    uint8_t *match = frontEnd;
    if (match[0x433] != 1)
        return;
    if (match[0x5BF] == 2) {
        match[0x583] = 1;
        match[0x57A] = 2;
    }
    func_80006650(*reinterpret_cast<void **>(game + 0x4FC), 0);
    uint8_t mode = match[0x5BE];
    uint8_t soundData[0x100];
    uint32_t soundDataSize = 0;
    if (mode == 2 || mode == 3) {
        soundData[0] = match[0x56B];
        soundData[1] = match[0x56C];
        soundData[2] = match[0x582];
        soundData[3] = match[0x583];
        soundDataSize = 4;
    } else if (mode == 4 || mode == 5) {
        uint8_t teamCount = match[0x5BC];
        for (uint32_t team = 0; team < teamCount; ++team) {
            uint32_t slot = team * 0x17;
            uint8_t memberCount = match[0x563 + slot];
            for (uint32_t member = 0; member < memberCount; ++member)
                soundData[soundDataSize++] = match[0x56B + slot + member];
        }
        soundDataSize &= 0xFF;
    } else {
        soundData[0] = match[0x56B];
        if (match[0x5BF] == 2) {
            soundData[1] = match[0x582];
            soundData[2] = match[0x583];
            soundDataSize = 3;
        } else {
            soundData[1] = match[0x582];
            soundDataSize = 2;
        }
    }
    func_8007B0A4(*reinterpret_cast<void **>(game + 0x2D894),
                  match[0x5BD], soundDataSize, soundData);
    match[0x433] = 2;
}
extern "C" void APP_ProcessState5Stage1Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    APP_ProcessState5Stage1__Fv();
}

// State-5 match-screen resource load (DOL 0x8000E0DC-0x8000E0FC).
// The stage dispatcher selects this block for frontend stage 2; the shared
// tail advances the application frame but leaves the frontend stage unchanged.
extern "C" void func_8000C440(void *, const char *);
extern "C" void func_8000AB50(void *);
extern "C" uint32_t APP_ProcessState5Stage2__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 2)
        return 0;
    func_8000C440(game + 0x90, reinterpret_cast<const char *>(0x800F0E90));
    func_8000AB50(*reinterpret_cast<void **>(game + 0x514));
    frontEnd[0x433] = 3;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage2Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage2__Fv();
}

// State-5 frontend stage 3 passes byte 0x5BD to its helper (DOL
// 0x8000E104-0x8000E114), then the shared tail advances the stage to 4.
extern "C" void func_8000FFA0(uint32_t);
extern "C" uint32_t APP_ProcessState5Stage3__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 3)
        return 0;
    func_8000FFA0(frontEnd[0x5BD]);
    frontEnd[0x433] = 4;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage3Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage3__Fv();
}

// State-5 frontend stage 4 supplies the match's resource object and byte
// 0x5BD to its helper (DOL 0x8000E118-0x8000E130); then stage advances to 5.
extern "C" void func_8002F694(void *, uint32_t);
extern "C" uint32_t APP_ProcessState5Stage4__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 4)
        return 0;
    func_8002F694(*reinterpret_cast<void **>(game + 0x2D87C),
                  frontEnd[0x5BD]);
    frontEnd[0x433] = 5;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage4Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage4__Fv();
}

// State-5 frontend stage 5 loads the next frontend resource block (DOL
// 0x8000E134-0x8000E148), then the shared tail advances the stage to 6.
extern "C" uint32_t APP_ProcessState5Stage5__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 5)
        return 0;
    func_8000C440(game + 0xC0, reinterpret_cast<const char *>(0x800F0EF4));
    frontEnd[0x433] = 6;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage5Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage5__Fv();
}

// State-5 frontend stage 6 loads the following resource block (DOL
// 0x8000E14C-0x8000E15C), then the shared tail advances the stage to 7.
extern "C" uint32_t APP_ProcessState5Stage6__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 6)
        return 0;
    func_8000C440(game + 0xF0, reinterpret_cast<const char *>(0x800F0F08));
    frontEnd[0x433] = 7;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage6Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage6__Fv();
}

// State-5 stage 7 loads a blur texture for each selected team member
// (DOL 0x8000E160-0x8000E240), then advances through the shared tail.
extern "C" uint32_t APP_ProcessState5Stage7__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 7)
        return 0;

    typedef int (*FormatPath)(char *, const char *, ...);
    FormatPath formatPath = reinterpret_cast<FormatPath>(0x800825F8);
    const char *pathFormat = reinterpret_cast<const char *>(0x800F0F1C);
    const uint8_t *blurNames = reinterpret_cast<const uint8_t *>(0x800FCA74);
    char path[0x40];
    uint8_t teamCount = frontEnd[0x5BC];
    uint8_t playerIndex = 0;
    for (uint32_t team = 0; team < teamCount; ++team) {
        uint32_t slot = team * 0x17;
        uint8_t memberCount = frontEnd[0x563 + slot];
        for (uint32_t member = 0; member < memberCount; ++member) {
            uint8_t character = frontEnd[0x56B + slot + member];
            formatPath(path, pathFormat,
                       reinterpret_cast<const char *>(blurNames + character * 0x0E));
            func_8000C440(game + 0x120 + playerIndex * 0x30, path);
            playerIndex = static_cast<uint8_t>(playerIndex + 1);
        }
    }
    frontEnd[0x433] = 8;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage7Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage7__Fv();
}

// State-5 frontend stage 8 selects the arena resource (DOL 0x8000E244-
// 0x8000E288) and advances the frontend stage to 9 through the common tail.
extern "C" void func_80079644(void);
extern "C" uint32_t APP_ProcessState5Stage8__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 8)
        return 0;
    func_80079644();

    typedef int (*FormatPath)(char *, const char *, ...);
    FormatPath formatPath = reinterpret_cast<FormatPath>(0x800825F8);
    char path[0x40];
    uint8_t arena = frontEnd[0x5BD];
    const char *arenaName = reinterpret_cast<const char *>(
        0x800FCB0E + arena * 0x0E);
    formatPath(path, reinterpret_cast<const char *>(0x800F0F30), arenaName);
    func_8000C440(game + 0x1E0, path);
    frontEnd[0x433] = 9;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage8Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage8__Fv();
}

// State-5 frontend stage 9 loads its final resource block (DOL
// 0x8000E28C-0x8000E2A0), then the shared tail advances the stage to 10.
extern "C" uint32_t APP_ProcessState5Stage9__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 9)
        return 0;
    func_8000C440(game + 0x210, reinterpret_cast<const char *>(0x800F0F3C));
    frontEnd[0x433] = 10;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage9Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage9__Fv();
}

// State-5 stage 10 loads the arena OSD resource and creates/initializes its
// special event object (DOL 0x8000E2A4-0x8000E340).
extern "C" void *func_800701D0(uint8_t);
extern "C" void func_8006C2DC(void *);
extern "C" uint32_t APP_ProcessState5Stage10__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 10)
        return 0;

    typedef int (*FormatPath)(char *, const char *, ...);
    FormatPath formatPath = reinterpret_cast<FormatPath>(0x800825F8);
    char path[0x40];
    uint8_t arena = frontEnd[0x5BD];
    const char *arenaName = reinterpret_cast<const char *>(
        0x800FCBC4 + arena * 0x0E);
    formatPath(path, reinterpret_cast<const char *>(0x800F0F4C), arenaName);
    func_8000C440(game + 0x240, path);

    void *specialEvent = func_800701D0(arena);
    *reinterpret_cast<void **>(game + 0x2D880) = specialEvent;
    if (specialEvent != nullptr) {
        if (arena == 1)
            func_8006C2DC(specialEvent);

        uint8_t *vtable = *reinterpret_cast<uint8_t **>(specialEvent);
        int16_t adjustment = *reinterpret_cast<int16_t *>(vtable + 0x10);
        typedef void (*SpecialEventInitialize)(void *);
        SpecialEventInitialize initialize = reinterpret_cast<SpecialEventInitialize *>(
            vtable + 0x14)[0];
        initialize(reinterpret_cast<uint8_t *>(specialEvent) + adjustment);
    }
    frontEnd[0x433] = 11;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage10Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage10__Fv();
}

// State-5 frontend stage 11 prepares team/player slots and hands each player
// to the battle setup services (DOL 0x8000E344-0x8000E864).
extern "C" void func_8003CE3C(void *, uint32_t);
extern "C" uint32_t func_80029518(uint32_t);
extern "C" void func_8003EB3C(void *, uint32_t, uint32_t, uint32_t,
                               uint32_t, uint32_t, uint32_t, uint32_t,
                               uint32_t, uint32_t, uint32_t);
extern "C" void func_80047EA8(void *, uint32_t, uint32_t, uint32_t, void **);
extern "C" void func_8003CF44(void *);
extern "C" uint32_t APP_ProcessState5Stage11__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 11)
        return 0;

    func_8003CE3C(game + 0x2D600, 0);
    uint8_t teamCount = frontEnd[0x5BC];
    *reinterpret_cast<uint8_t *>(game + 0x2D874) = 0;
    *reinterpret_cast<uint8_t *>(game + 0x2D875) = teamCount;

    uint8_t playerColor[4] = {};
    uint32_t progression = 2;
    if (frontEnd[0x5BE] == 0) {
        uint8_t sharedColor = *reinterpret_cast<volatile uint8_t *>(0x801A5C15);
        for (uint32_t player = 0; player < 4; ++player)
            playerColor[player] = sharedColor;
        progression = func_80029518(frontEnd[0x56B]);
    } else {
        uint32_t player = 0;
        uint8_t sharedColor = *reinterpret_cast<volatile uint8_t *>(0x801A5C15);
        const uint8_t *colorTable = reinterpret_cast<const uint8_t *>(0x800FCC7A);
        for (uint32_t team = 0; team < teamCount; ++team) {
            uint32_t slot = team * 0x17;
            uint8_t memberCount = frontEnd[0x563 + slot];
            for (uint32_t member = 0; member < memberCount; ++member) {
                uint8_t character = frontEnd[0x564 + slot + member];
                playerColor[player++] = colorTable[character * 3 + sharedColor];
            }
        }
    }

    uint32_t duplicateCharacter[4][3] = {};
    for (uint32_t laterTeam = 1; laterTeam < teamCount; ++laterTeam) {
        uint32_t laterSlot = laterTeam * 0x17;
        uint8_t laterMembers = frontEnd[0x563 + laterSlot];
        for (uint32_t earlierTeam = 0; earlierTeam < laterTeam; ++earlierTeam) {
            uint32_t earlierSlot = earlierTeam * 0x17;
            for (uint32_t member = 0; member < laterMembers; ++member) {
                if (frontEnd[0x56B + earlierSlot + member] ==
                    frontEnd[0x56B + laterSlot + member])
                    duplicateCharacter[laterTeam][member] = 1;
            }
        }
    }

    uint8_t totalPlayers = 0;
    for (uint32_t team = 0; team < teamCount; ++team)
        totalPlayers = static_cast<uint8_t>(
            totalPlayers + frontEnd[0x563 + team * 0x17]);
    *reinterpret_cast<uint8_t *>(game + 0x2D874) = totalPlayers;

    uint8_t playerIndex = 0;
    for (uint32_t team = 0; team < teamCount; ++team) {
        uint32_t slot = team * 0x17;
        uint8_t *teamData = frontEnd + 0x560 + slot;
        uint8_t memberCount = teamData[3];
        void *teamPlayers[3] = {};

        for (uint32_t member = 0; member < memberCount; ++member) {
            uint32_t currentPlayer = playerIndex;
            void *playerData = game + 0x520 + currentPlayer * 0xB400;
            func_8003EB3C(
                playerData, team, member, currentPlayer,
                teamData[0x0B + member], teamData[0x0E + member],
                teamData[member], playerColor[currentPlayer],
                progression, teamData[0x08 + member],
                duplicateCharacter[team][member]);
            teamPlayers[member] = playerData;
            playerIndex = static_cast<uint8_t>(playerIndex + 1);
        }

        uint32_t linkMode = memberCount;
        if (*reinterpret_cast<uint32_t *>(frontEnd + 0x5CC) != 0 ||
            frontEnd[0x5BF] == 2)
            linkMode = 1;
        func_80047EA8(game + 0x2D520 + team * 0x38,
                      team, memberCount, linkMode, teamPlayers);
        func_8003CF44(game + 0x2D600);

    }
    frontEnd[0x433] = 12;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage11Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage11__Fv();
}

// State-0 controller polling and asynchronous frontend-readiness query
// (DOL 0x8000D9B8-0x8000DA10), before the ready/not-ready transition branch.
extern "C" uint32_t func_800064C4(void *, uint32_t);
extern "C" uint32_t func_8000A468(void *);
extern "C" uint32_t APP_ProcessState0Readiness__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    void *controllers = *reinterpret_cast<void **>(game + 0x4FC);
    func_80006450(controllers);
    uint32_t input = func_800064C4(controllers, 6);
    *reinterpret_cast<volatile uint8_t *>(0x800FCC8D) = static_cast<uint8_t>(input);

    void *loader = *reinterpret_cast<void **>(game + 0x2D898);
    uint32_t *vtable = *reinterpret_cast<uint32_t **>(reinterpret_cast<uint8_t *>(loader) + 8);
    int16_t adjustment = *reinterpret_cast<int16_t *>(
        reinterpret_cast<uint8_t *>(vtable) + 0x18);
    typedef void (*FrontendCallback)(void *);
    FrontendCallback callback = reinterpret_cast<FrontendCallback *>(vtable)[7];
    callback(reinterpret_cast<uint8_t *>(loader) + adjustment);
    return func_8000A468(loader);
}

extern "C" uint32_t APP_ProcessState0ReadinessPath__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState0Readiness__Fv();
}

// State-0 not-ready transition after the polling prefix (DOL 0x8000DA10-
// 0x8000DAF4). The ready/loading continuation is a separate unclaimed path.
extern "C" uint32_t APP_ProcessState0NotReadyPath__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    uint32_t ready = APP_ProcessState0Readiness__Fv();
    if (ready == 0) {
        *reinterpret_cast<volatile uint8_t *>(0x80194BB8) = 2;
        uint8_t *game = reinterpret_cast<uint8_t *>(
            *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
        uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
        frontEnd[0x433] = static_cast<uint8_t>(ready);
        frontEnd[0x434] = 6;
    }
    return ready;
}

// State-0 ready branch through frontend stage setup (DOL 0x8000DA10-0x8000DA64).
extern "C" void func_80015800(void *);
extern "C" uint32_t APP_ProcessState0ReadyPrefix__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    if (APP_ProcessState0Readiness__Fv() == 0)
        return 0;
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    volatile uint8_t *state = reinterpret_cast<volatile uint8_t *>(0x80194BB8);
    state[0] = 1;
    state[1] = 1;
    frontEnd[0x433] = 0;
    func_80015800(frontEnd);
    frontEnd[0x433] = 0;
    uint32_t secondaryStage =
        func_8000A468(*reinterpret_cast<void **>(game + 0x2D898));
    frontEnd[0x434] = static_cast<uint8_t>(secondaryStage);
    return secondaryStage;
}
extern "C" uint32_t APP_ProcessState0ReadyPrefixPath__Fv(void) {
    return APP_ProcessState0ReadyPrefix__Fv();
}

// State-0 ready path including zero-vector setup and camera-view dispatch
// through the common-tail join at 0x8000F0E8.
extern "C" void func_80082874(void *, uint32_t, uint32_t);
extern "C" void APP_ProcessState0Ready__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    if (APP_ProcessState0Readiness__Fv() == 0)
        return;
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    volatile uint8_t *state = reinterpret_cast<volatile uint8_t *>(0x80194BB8);
    state[0] = 1;
    state[1] = 1;
    frontEnd[0x433] = 0;
    func_80015800(frontEnd);
    frontEnd[0x433] = 0;
    frontEnd[0x434] = static_cast<uint8_t>(
        func_8000A468(*reinterpret_cast<void **>(game + 0x2D898)));

    uint32_t cameraFrom[3], cameraTarget[3], zero[3];
    volatile uint32_t *from = reinterpret_cast<volatile uint32_t *>(0x800F0EE8);
    volatile uint32_t *target = reinterpret_cast<volatile uint32_t *>(0x800F0EDC);
    for (uint32_t i = 0; i < 3; ++i) {
        cameraFrom[i] = from[i];
        cameraTarget[i] = target[i];
    }
    func_80082874(zero, 0, sizeof(zero));
    void *camera = *reinterpret_cast<void **>(game + 0x2D878);
    CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21(
        reinterpret_cast<uint8_t *>(camera) + 0x2AC,
        reinterpret_cast<float *>(cameraFrom), reinterpret_cast<float *>(zero),
        reinterpret_cast<float *>(cameraTarget));
}
extern "C" void APP_ProcessState0ReadyPath__Fv(void) {
    APP_ProcessState0Ready__Fv();
}

// State-3 gameplay-to-match-loading transition when the frontend reports ready
// (DOL 0x8000DD0C-0x8000DDF0). The pause-mask early-out is handled separately.
extern "C" void func_800091B8(void *);
extern "C" void func_80007634(void *);
extern "C" uint32_t func_80014FC4(void *);
extern "C" void func_8007AE9C(void *);
extern "C" void func_8007AC50(void *);
extern "C" void func_8001599C(void *);
extern "C" void func_80003604(void *, uint32_t, uint32_t, uint32_t);
extern "C" uint32_t APP_ProcessState3MatchTransition__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    void *controllers = *reinterpret_cast<void **>(game + 0x4FC);
    func_80006450(controllers);
    func_800091B8(game + 0x500);
    *reinterpret_cast<volatile uint32_t *>(0x801736D0) = 0;
    if ((*reinterpret_cast<volatile uint32_t *>(game + 0x500) & 0x00FFFF00u) != 0)
        return 0;

    *reinterpret_cast<volatile uint32_t *>(0x801736D0) = 1;
    func_80007634(*reinterpret_cast<void **>(game + 0x510));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    uint32_t transitionReady = func_80014FC4(frontEnd);
    void *audio = *reinterpret_cast<void **>(game + 0x2D894);
    func_8007AE9C(audio);
    if (transitionReady == 0)
        return 0;

    func_8007AC50(audio);
    func_8001599C(frontEnd);
    func_80003604(*reinterpret_cast<void **>(game + 0x2D884), 0x100, 0, 0);
    volatile uint8_t *state = reinterpret_cast<volatile uint8_t *>(0x80194BB8);
    state[3] = 0;
    state[0] = 4;
    state[1] = 4;
    frontEnd[0x433] = 0;
    frontEnd[0x434] = 2;
    return transitionReady;
}
extern "C" uint32_t APP_ProcessState3MatchTransitionPath__Fv(void) {
    return APP_ProcessState3MatchTransition__Fv();
}

// Readable recovery of APP_Process's state-1 frontend readiness transition
// (DOL 0x8000DAF4–0x8000DB4C). When ready, it advances application state to 2,
// resets the frontend stage bytes, and then reaches the common frame tail.
extern "C" uint32_t APP_ProcessState1__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    void *frontEndLoader = *reinterpret_cast<void **>(game + 0x2D898);
    func_8000A3E4(frontEndLoader);
    if (func_8000A470(frontEndLoader) == 0)
        return 0;

    volatile uint8_t *applicationState = reinterpret_cast<volatile uint8_t *>(0x80194BB8);
    applicationState[0] = 2;
    applicationState[1] = 2;
    uint8_t *match = *reinterpret_cast<uint8_t **>(game + 0x518);
    match[0x433] = 0;
    match[0x434] = 6;
    return 1;
}

extern "C" uint32_t APP_ProcessState1Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState1__Fv();
}

// State-2 frontend data stages 2, 3 and 4 (DOL 0x8000DC00–0x8000DC58), followed
// by the shared stage-byte increment at 0x8000EAA8.
// State-2 frontend stage 0 reset/event path (DOL 0x8000DB90–0x8000DBFC).
// The following state-2-stage dispatch remains outside this segment.
extern "C" void APP_ResetMemHeap__Fv(void);
extern "C" void func_80009190(void *, uint32_t);
extern "C" void func_80015800(void *);
extern "C" uint32_t APP_ProcessState2Stage0__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    *reinterpret_cast<uint32_t *>(game + 0x2D8B0) = 0;
    *reinterpret_cast<uint32_t *>(game + 0x2D8AC) = 0;
    func_80009190(game + 0x500, 0);
    ResetClockAndQueues__13CEventManager(*reinterpret_cast<void **>(game + 0x2D884));
    APP_ResetMemHeap__Fv();
    void *specialEvent = *reinterpret_cast<void **>(game + 0x2D880);
    if (specialEvent != nullptr) {
        uint32_t *vtable = *reinterpret_cast<uint32_t **>(specialEvent);
        int16_t adjustment = *reinterpret_cast<int16_t *>(
            reinterpret_cast<uint8_t *>(vtable) + 8);
        typedef void (*SpecialEventReset)(void *, uint32_t);
        SpecialEventReset reset = reinterpret_cast<SpecialEventReset *>(vtable)[3];
        reset(reinterpret_cast<uint8_t *>(specialEvent) + adjustment, 3);
    }
    *reinterpret_cast<void **>(game + 0x2D880) = nullptr;
    return 0;
}

extern "C" uint32_t APP_ProcessState2Stage0Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    APP_ProcessState2Stage0__Fv();
    func_80015800(*reinterpret_cast<void **>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44) + 0x518));
    return 0;
}

// State-2 frontend stage 1 loads the match screen and its resources
// (DOL 0x8000E0DC-0x8000E0FC), then uses the shared stage increment.
extern "C" void func_8000C440(void *, const char *);
extern "C" void func_8000AB50(void *);
extern "C" uint32_t APP_ProcessState2Stage1__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 1)
        return 0;
    func_8000C440(game + 0x90, reinterpret_cast<const char *>(0x800F0E90));
    func_8000AB50(*reinterpret_cast<void **>(game + 0x514));
    frontEnd[0x433] = 2;
    return 1;
}
extern "C" uint32_t APP_ProcessState2Stage1Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState2Stage1__Fv();
}

extern "C" uint32_t APP_ProcessState2FrontendStage24__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    uint8_t stage = frontEnd[0x433];
    if (stage == 2) {
        LoadData__9CFrontEndUc(frontEnd, 0);
    } else if (stage == 3) {
        LoadData__9CFrontEndUc(frontEnd, 1);
    } else if (stage == 4) {
        LoadData__9CFrontEndUc(frontEnd, 2);
        Initialise__9CFrontEndUcUc(frontEnd,
            *reinterpret_cast<volatile uint8_t *>(0x80194BBC),
            *reinterpret_cast<volatile uint8_t *>(0x800FCC8D));
        SetAnalogToDigitalCopying__12CControllersb(
            *reinterpret_cast<void **>(game + 0x4FC), 1);
    } else {
        return 0;
    }
    frontEnd[0x433] = static_cast<uint8_t>(stage + 1);
    return 1;
}

extern "C" uint32_t APP_ProcessState2FrontendStage24Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState2FrontendStage24__Fv();
}

// State-2 frontend/audio startup stage 5 (DOL 0x8000DC5C–0x8000DD08), plus
// the shared stage increment. Hardware services remain separate dependencies.
extern "C" uint32_t APP_ProcessState2Stage5__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 5)
        return 0;

    void *audio = *reinterpret_cast<void **>(game + 0x2D894);
    FeLoad__6CAudio(audio);
    LoadAndInitMusic__6CAudiob(audio, 1);
    volatile uint8_t *globalBase = reinterpret_cast<volatile uint8_t *>(0x801A5B48);
    SetMasterVolumes__6CAudioff(audio,
        *reinterpret_cast<volatile float *>(globalBase + 0xC4),
        *reinterpret_cast<volatile float *>(globalBase + 0xC0));
    StartMusic__6CAudio(audio);

    *reinterpret_cast<volatile uint8_t *>(0x80194BB8) = 3;
    fadeFromBlack__5CFade(*reinterpret_cast<void **>(game + 0x2D890));
    InitialiseMPEG__9CFrontEnd(frontEnd);
    PSR_SetProjectionMatrices(1, reinterpret_cast<void *>(
        *reinterpret_cast<volatile uint32_t *>(globalBase + 0xAC)),
        *reinterpret_cast<volatile float *>(0x800F0F58),
        *reinterpret_cast<volatile float *>(0x800F0F5C),
        *reinterpret_cast<volatile float *>(0x800F0F60));
    PSR_SetBlackAsAlpha(0);
    TIME_ResetAll__Fv();
    frontEnd[0x433] = 6;
    return 1;
}

extern "C" uint32_t APP_ProcessState2Stage5Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState2Stage5__Fv();
}


// State-4 frontend-stage dispatch (DOL 0x8000DDF4-0x8000DE54). A zero
// transition byte enters state 5 at frontend stage 0/substage 14; a nonzero
// byte enters state 2 at stage 0/substage 6.
extern "C" void APP_ProcessState4Dispatch__Fv(void) {
    volatile uint8_t *application = reinterpret_cast<volatile uint8_t *>(0x80194BB8);
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    const uint8_t transition = application[3];
    if (transition == 0) {
        application[0] = 5;
        frontEnd[0x433] = transition;
        frontEnd[0x434] = 14;
    } else {
        application[0] = 2;
        frontEnd[0x433] = 0;
        frontEnd[0x434] = 6;
    }
}

extern "C" void APP_ProcessState4DispatchPath__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    APP_ProcessState4Dispatch__Fv();
}


extern "C" void APP_WidescreenMode__Fb(uint32_t);
extern "C" void PSR_SetBlackAsAlpha(uint32_t);
extern "C" void setFadeChange__5CFadeSc(void *, int8_t);
extern "C" void StartLevelSound__6CAudioi(void *, void *, uint32_t);
extern "C" void musunk_FUN_8007c2f0(void *);

// State-5 stage 12 initializes the frontend music bank with mode 0; the shared
// APP_Process tail advances the frontend stage from 12 to 13.
extern "C" uint32_t APP_ProcessState5Stage12__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 12)
        return 0;
    LoadAndInitMusic__6CAudiob(*reinterpret_cast<void **>(game + 0x2D894), 0);
    frontEnd[0x433] = 13;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage12Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage12__Fv();
}

// State-5 stage 13 finalizes widescreen/render/camera presentation, starts the
// arena's level sound cues, sets application state 6, and advances to stage 14.
extern "C" uint32_t APP_ProcessState5Stage13__Fv(void) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<volatile uint32_t *>(0x801A5B44));
    uint8_t *frontEnd = *reinterpret_cast<uint8_t **>(game + 0x518);
    if (frontEnd[0x433] != 13)
        return 0;

    APP_WidescreenMode__Fb(*reinterpret_cast<volatile uint32_t *>(0x801A5BF4));
    PSR_SetBlackAsAlpha(1);
    setFadeChange__5CFadeSc(*reinterpret_cast<void **>(game + 0x2D890), 1);
    Initialise__7CCamera(*reinterpret_cast<void **>(game + 0x2D878));

    void *audio = *reinterpret_cast<void **>(game + 0x2D894);
    uint8_t arena = frontEnd[0x5BD];
    uint8_t soundBuffer[0x20] = {};
    auto play = [&](uint32_t sound) {
        StartLevelSound__6CAudioi(soundBuffer, audio, sound);
        musunk_FUN_8007c2f0(soundBuffer);
    };
    switch (arena) {
    case 1:
    case 2:
        play(0);
        play(1);
        break;
    case 3:
    case 6:
    case 7:
        play(1);
        break;
    case 4:
        play(0x10);
        break;
    case 5:
    case 10:
        play(0);
        break;
    case 8:
        play(1);
        play(2);
        break;
    case 9:
        play(0x0F);
        break;
    case 11:
        play(6);
        break;
    default:
        break;
    }

    *reinterpret_cast<volatile uint8_t *>(0x80194BB8) = 6;
    frontEnd[0x433] = 14;
    return 1;
}
extern "C" uint32_t APP_ProcessState5Stage13Path__Fv(void) {
    APP_ProcessFramePreamble__Fv();
    return APP_ProcessState5Stage13__Fv();
}
