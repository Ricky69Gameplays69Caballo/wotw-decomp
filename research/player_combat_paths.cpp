#include <stdint.h>

// UNVERIFIED DECOMPILATION NOTES:
// Every Func8004AFAC* routine in this file is a static C/C++ reconstruction
// of one path in the 0x8004AFAC combat/AI routine. No compiler, runtime, or
// DOL differential verifier was run for these drafts in this work session.

// Early return in func_8004AFAC when neither the current collision target nor
// the owner's pending target exists (DOL 0x8004AFAC-0x8004B018, then the shared
// epilogue at 0x8004D7D0).
extern "C" float Func8004AFACNullTargetPath(void *instance,
                                             void *outputPosition,
                                             void *unused) {
    (void)unused;
    uint8_t *self = static_cast<uint8_t *>(instance);
    uint8_t *targetHandle = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x68));
    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x64));
    if (*reinterpret_cast<uint32_t *>(targetHandle) != 0 ||
        *reinterpret_cast<uint32_t *>(owner + 0x87B8) != 0)
        return 1.0f;

    float *position = static_cast<float *>(outputPosition);
    position[0] = 0.0f;
    position[1] = 0.0f;
    position[2] = 0.0f;
    return 0.0f;
}

// Initial normal-target state setup in func_8004AFAC (DOL 0x8004B018-
// 0x8004B138). The target's type-2 state latches instance+0xAC; positive
// horizontal/vertical timers decay by one frame at the current frame rate.
extern "C" void Func8004AFACStateInitAndTimerPath(void *instance,
                                                   void *currentTarget) {
    uint8_t *self = static_cast<uint8_t *>(instance);
    uint8_t *target = static_cast<uint8_t *>(currentTarget);
    *reinterpret_cast<uint32_t *>(self + 0xAC) = target[0xB36C] == 2 ? 1u : 0u;

    const uint32_t framesPerSecond = *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
    const float frameStep = 1.0f / static_cast<float>(framesPerSecond);
    float &horizontalTimer = *reinterpret_cast<float *>(self + 0x150);
    float &verticalTimer = *reinterpret_cast<float *>(self + 0x154);
    if (horizontalTimer > 0.0f)
        horizontalTimer = horizontalTimer - frameStep;
    if (verticalTimer > 0.0f)
        verticalTimer = verticalTimer - frameStep;
}

// Selects whether the active proximity object is marked as a target in
// func_8004AFAC (DOL 0x8004B138-0x8004B19C). The sentinel 0xC7 is accepted,
// 0x63 means no object, and other indices inspect object+0x7B.
extern "C" uint32_t Func8004AFACEnvironmentTargetEligibilityPath(void *instance) {
    uint8_t *self = static_cast<uint8_t *>(instance);
    if (*reinterpret_cast<uint32_t *>(self + 0x300) != 0)
        return 0;

    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x64));
    const uint32_t index = owner[0x87AE];
    if (index == 0xC7)
        return 1;
    if (index == 0x63)
        return 0;

    uint32_t game = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
    uint8_t *gameData = reinterpret_cast<uint8_t *>(game);
    uint8_t *environment = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(gameData + 0x2D87C));
    uint8_t *object = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(environment + index * 0x1BB0u + 0x3E40u));
    return object[0x7B] == 1 ? 1u : 0u;
}

// Match-state and per-player gate for the environment target latch in
// func_8004AFAC (DOL 0x8004B19C-0x8004B208).
extern "C" void Func8004AFACMatchTargetLatchPath(void *instance) {
    uint8_t *self = static_cast<uint8_t *>(instance);
    uint32_t game = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
    uint8_t *gameData = reinterpret_cast<uint8_t *>(game);
    uint8_t *match = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(gameData + 0x518));
    if (*reinterpret_cast<uint32_t *>(match + 0x5CC) == 0)
        return;

    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x64));
    const float halfSpeed = *reinterpret_cast<float *>(self + 0x2D8) * 0.5f;
    const float ownerThreshold = *reinterpret_cast<float *>(owner + 0x87E0);
    uint32_t result = 0;
    if (ownerThreshold < halfSpeed) {
        const uint32_t playerIndex = owner[0xB380];
        uint8_t *playerStateTable = reinterpret_cast<uint8_t *>(game + 0x2D540u);
        uint8_t *playerState = reinterpret_cast<uint8_t *>(
            *reinterpret_cast<uint32_t *>(playerStateTable + playerIndex * 0x38u));
        result = (playerState[0xB3EC] & 1u) != 0 ? 1u : 0u;
    }
    *reinterpret_cast<uint32_t *>(self + 0x2DC) = result;
}

// Classifies the owner's state for subsequent target searches in
// func_8004AFAC (DOL 0x8004B208-0x8004B238).
extern "C" void Func8004AFACOwnerStateFlagPath(void *instance) {
    uint8_t *self = static_cast<uint8_t *>(instance);
    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(self + 0x64));
    const uint32_t ownerState = owner[0x8740];
    const uint32_t stateFlag = ((ownerState >= 12 && ownerState <= 14) ||
                                ownerState == 0x48) ? 1u : 0u;
    *reinterpret_cast<uint32_t *>(self + 0xA8) = stateFlag;
}

// Per-frame target-scan setup and random environment selection in
// func_8004AFAC (DOL 0x8004B238-0x8004B2A8). Random-helper internals remain a
// dependency; the path forwards the original environment pointer unchanged.
extern "C" void Func8004AFACScanTimerAndRandomPath(void *instance) {
    using RandomValue = uint32_t (*)(void *);
    uint8_t *self = static_cast<uint8_t *>(instance);
    self[0x2C0] = 0;
    self[0x2C1] = 0;

    const uint32_t framesPerSecond = *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
    const float frameStep = 1.0f / static_cast<float>(framesPerSecond);
    float &scanTimer = *reinterpret_cast<float *>(self + 0x2F8);
    scanTimer = scanTimer + frameStep;

    uint32_t game = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
    uint8_t *gameData = reinterpret_cast<uint8_t *>(game);
    void *environment = *reinterpret_cast<void **>(gameData + 0x2D87C);
    const uint32_t randomValue = reinterpret_cast<RandomValue>(0x8002F338u)(environment);
    self[0x2C0] = static_cast<uint8_t>(self[0x2C0] + randomValue);
}

// Dispatch environment target-data selection in func_8004AFAC
// (DOL 0x8004B2A8-0x8004B2F8). The manager's virtual method is a dependency.
extern "C" void Func8004AFACEnvironmentTargetDispatchPath(void *instance) {
    using SelectTargetData = uint32_t (*)(void *, void *, uint8_t *);
    uint8_t *self = static_cast<uint8_t *>(instance);
    uint32_t game = *reinterpret_cast<volatile uint32_t *>(0x801A5B44u);
    uint8_t *gameData = reinterpret_cast<uint8_t *>(game);
    uint8_t *manager = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(gameData + 0x2D880));
    if (manager == nullptr)
        return;

    const uint32_t selectedIndex = self[0x2C0];
    uint8_t *vtable = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(manager));
    const int16_t thisOffset = *reinterpret_cast<int16_t *>(vtable + 0x50);
    SelectTargetData select = reinterpret_cast<SelectTargetData>(
        *reinterpret_cast<uint32_t *>(vtable + 0x54));
    void *adjustedManager = manager + thisOffset;
    void *targetData = self + 0x158 + selectedIndex * 0x14u;
    const uint32_t result = select(adjustedManager, targetData, self + 0x2C1);
    self[0x2C0] = static_cast<uint8_t>(self[0x2C0] + result);
}

// Conditionally resolve target position and store its byte result in
// func_8004AFAC (DOL 0x8004B2F8-0x8004B320). The helper is an external dependency.
extern "C" void Func8004AFACTargetPositionHelperPath(void *instance,
                                                      void *position) {
    using ResolveTarget = uint32_t (*)(void *, void *);
    uint8_t *self = static_cast<uint8_t *>(instance);
    if ((self[0x2C1] & 1u) != 0) {
        const uint32_t result = reinterpret_cast<ResolveTarget>(0x8004A714u)(
            instance, position);
        self[0x2C2] = static_cast<uint8_t>(result);
    } else {
        self[0x2C2] = 0xFF;
    }
}

// Select the first environment box containing the query point in
// func_8004AFAC (DOL 0x8004B320-0x8004B41C). The returned local offset is
// the original stack temporary queryIndex * 14 used immediately afterward.
extern "C" uint32_t Func8004AFACEnvironmentBoxSelectionPath(
    void *instance, void *globalBase, void *position, uint32_t queryIndex) {
    uint8_t *self = static_cast<uint8_t *>(instance);
    uint8_t *globals = static_cast<uint8_t *>(globalBase);
    uint8_t *game = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(globals + 0x5B44));
    uint8_t *table = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<uint32_t *>(game + 0x4B8));
    const float *point = static_cast<const float *>(position);
    const uint32_t stackOffset = queryIndex * 14u;
    const uint32_t count = table[0x7CC];
    int32_t selected = -1;
    for (uint32_t index = 0; index < count; ++index) {
        uint8_t *box = table + index * 0x7Cu;
        const float minX = *reinterpret_cast<float *>(box + 0x00);
        const float minY = *reinterpret_cast<float *>(box + 0x04);
        const float minZ = *reinterpret_cast<float *>(box + 0x08);
        const float maxX = *reinterpret_cast<float *>(box + 0x0C);
        const float maxY = *reinterpret_cast<float *>(box + 0x10);
        const float maxZ = *reinterpret_cast<float *>(box + 0x14);
        if (point[0] > minX && point[0] < maxX &&
            point[1] > minY && point[1] < maxY &&
            point[2] > minZ && point[2] < maxZ) {
            selected = static_cast<int8_t>(index);
            break;
        }
    }

    uint32_t latch = 0;
    if (selected != -1) {
        const int32_t oldSelection = static_cast<int8_t>(self[0x138]);
        if (selected == oldSelection) {
            uint8_t *owner = reinterpret_cast<uint8_t *>(
                *reinterpret_cast<uint32_t *>(self + 0x64));
            const uint32_t state = owner[0x8740];
            latch = state >= 7 && state <= 8 ? 1u : 0u;
        }
    }
    self[0x138] = static_cast<uint8_t>(selected);
    *reinterpret_cast<uint32_t *>(self + 0x134) = latch;
    return stackOffset;
}

// Compute and store the distance from the selected target position to the
// owner position in func_8004AFAC (DOL 0x8004B448-0x8004B484).
extern "C" void Func8004AFACTargetDistancePath(void *instance,
                                                const void *ownerPosition,
                                                const void *targetPosition,
                                                void *scratchVector) {
    using VectorMagnitude = float (*)(const void *);
    uint8_t *self = static_cast<uint8_t *>(instance);
    const float *owner = static_cast<const float *>(ownerPosition);
    const float *target = static_cast<const float *>(targetPosition);
    float *delta = static_cast<float *>(scratchVector);
    delta[0] = target[0] - owner[0];
    delta[1] = target[1] - owner[1];
    delta[2] = target[2] - owner[2];
    const float distance = reinterpret_cast<VectorMagnitude>(0x800037C0u)(delta);
    *reinterpret_cast<float *>(self + 0x8C) = distance;
}

// Apply the selected-record and owner flags that gate a stack-local target
// value in func_8004AFAC (DOL 0x8004B41C-0x8004B448).
extern "C" uint32_t Func8004AFACTargetFlagGatePath(
    const void *recordFlags, uint32_t recordByteOffset,
    const void *ownerFlags, uint32_t priorTargetValue) {
    const uint16_t selectedFlags = *reinterpret_cast<const uint16_t *>(
        static_cast<const uint8_t *>(recordFlags) + recordByteOffset);
    const uint16_t stateFlags = *static_cast<const uint16_t *>(ownerFlags);
    if ((selectedFlags & 0x40u) != 0 || (stateFlags & 0x100u) != 0)
        return 0;
    return priorTargetValue;
}

// Retain the current target distance as the comparison baseline when there
// is one player, the selected player matches, or no selected player exists
// (DOL 0x8004B488-0x8004B4B8).
extern "C" void Func8004AFACDistanceBaselinePath(void *instance,
                                                  const void *ownerState,
                                                  uint32_t selectedPlayer) {
    uint8_t *self = static_cast<uint8_t *>(instance);
    const uint8_t *owner = static_cast<const uint8_t *>(ownerState);
    const uint8_t playerCount = owner[0xB392];
    const uint32_t playerId = *reinterpret_cast<const uint32_t *>(owner + 0xB394);
    if (playerCount <= 1 || playerId == selectedPlayer || playerId == 0)
        *reinterpret_cast<float *>(self + 0x90) =
            *reinterpret_cast<float *>(self + 0x8C);
}

// Compare the owner's position with another player's position when the
// distance-baseline path selects the multi-player case
// (DOL 0x8004B4B8-0x8004B4CC).
extern "C" void Func8004AFACOtherPlayerDistancePath(
    void *instance, const void *ownerState, const void *otherPlayer) {
    using DistanceBetweenPoints = float (*)(const void *, const void *);
    const uint8_t *owner = static_cast<const uint8_t *>(ownerState);
    const uint8_t *other = static_cast<const uint8_t *>(otherPlayer);
    const void *ownerPosition = owner + 0xB2F4;
    const void *otherPosition = other + 0xB2F4;
    const float distance = reinterpret_cast<DistanceBetweenPoints>(0x80004404u)(
        ownerPosition, otherPosition);
    *reinterpret_cast<float *>(static_cast<uint8_t *>(instance) + 0x90) = distance;
}

// Normalize the selected target vector's vertical component to the original
// constant, compute its magnitude, and store the result at instance+0x94
// (DOL 0x8004B4CC-0x8004B4E4).
extern "C" void Func8004AFACTargetRangeMetricPath(void *instance,
                                                  void *scratchVector) {
    using VectorMagnitude = float (*)(const void *);
    uint8_t *self = static_cast<uint8_t *>(instance);
    uint8_t *vector = static_cast<uint8_t *>(scratchVector);
    *reinterpret_cast<float *>(vector + 4) =
        *reinterpret_cast<const float *>(0x800F4AD0u);
    const float magnitude = reinterpret_cast<VectorMagnitude>(0x800037C0u)(vector);
    *reinterpret_cast<float *>(self + 0x94) = magnitude;
}

// Apply the two selection flags, increment the retry counter, and advance
// the signed-byte target step when retries are exhausted
// (DOL 0x8004B4E4-0x8004B568).
extern "C" void Func8004AFACTargetRetryStatePath(void *instance,
                                                 uint32_t selectionFlags) {
    uint8_t *self = static_cast<uint8_t *>(instance);
    if ((selectionFlags & 1u) != 0)
        *reinterpret_cast<float *>(self + 0x10) =
            *reinterpret_cast<const float *>(0x800F4AE8u);
    if ((selectionFlags & 0x10u) != 0)
        *reinterpret_cast<uint32_t *>(self + 0x2C) = 1;

    if (*reinterpret_cast<uint32_t *>(self + 0x2C) == 1) {
        const uint32_t retryCount = *reinterpret_cast<uint32_t *>(self + 0x30) + 1u;
        *reinterpret_cast<uint32_t *>(self + 0x30) = retryCount;
        if (static_cast<int32_t>(retryCount) > 2) {
            *reinterpret_cast<uint32_t *>(self + 0x2C) = 0;
            *reinterpret_cast<uint32_t *>(self + 0x30) = 0;
            const uint8_t oldStep = self[0x2EC];
            self[0x2EC] = static_cast<int8_t>(oldStep) > 0x5F
                               ? 0x64
                               : static_cast<uint8_t>(oldStep + 5u);
        }
    } else {
        *reinterpret_cast<uint32_t *>(self + 0x2C) = 0;
        *reinterpret_cast<uint32_t *>(self + 0x30) = 0;
    }
}

// Prepare the target-position query passed to func_8004AE64. The measured
// scalar is preserved as a path output; the helper call itself is outside
// this slice (DOL 0x8004B568-0x8004B59C).
extern "C" void Func8004AFACTargetQueryPreparePath(
    void *instance, const void *queryContext, const void *targetPosition,
    void *scratchBase, void *observedOutputs) {
    uint8_t *self = static_cast<uint8_t *>(instance);
    const uint8_t *owner = reinterpret_cast<const uint8_t *>(
        *reinterpret_cast<const uint32_t *>(self + 0x64));
    const uint8_t *context = static_cast<const uint8_t *>(queryContext);
    const float contextValue = *reinterpret_cast<const float *>(context - 0x5030);
    const float ownerValue = *reinterpret_cast<const float *>(owner + 0xAFD0);
    const float scalar = ownerValue + contextValue;

    const float *position = static_cast<const float *>(targetPosition);
    uint8_t *stack = static_cast<uint8_t *>(scratchBase);
    *reinterpret_cast<float *>(stack + 0x18) = position[0];
    *reinterpret_cast<float *>(stack + 0x1C) = position[1];
    *reinterpret_cast<float *>(stack + 0x20) = position[2];

    uint8_t *outputs = static_cast<uint8_t *>(observedOutputs);
    *reinterpret_cast<float *>(outputs + 0x00) = scalar;
    *reinterpret_cast<uint32_t *>(outputs + 0x04) = reinterpret_cast<uint32_t>(instance);
    *reinterpret_cast<uint32_t *>(outputs + 0x08) = reinterpret_cast<uint32_t>(stack + 0x28);
}

struct Func8004AFACPostQueryInput {
    uint32_t instance;
    uint32_t globalBase;
    uint32_t targetQueryResult;
    uint32_t stackGate;
    uint32_t initialRangeFlag;
};

struct Func8004AFACPostQueryOutput {
    float targetThreshold;
    uint32_t rangeFlag;
    uint32_t targetQueryResult;
};

// Recover the post-query threshold and range test from func_8004AFAC
// (0x8004B5A0-0x8004B6CC). The query helper is a separate dependency.
extern "C" void Func8004AFACPostQueryRangePath(
    const Func8004AFACPostQueryInput *input, uint32_t queryHelperResult,
    Func8004AFACPostQueryOutput *output) {
    (void)queryHelperResult;
    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    uint8_t *owner = reinterpret_cast<uint8_t *>(
        *reinterpret_cast<const uint32_t *>(self + 0x64));
    const float signedIndex = static_cast<float>(static_cast<int8_t>(self[0x2E1]));
    const float constant4AF8 = *reinterpret_cast<const float *>(0x800F4AF8u);
    const float constant4AFC = *reinterpret_cast<const float *>(0x800F4AFCu);
    const float constant4B00 = *reinterpret_cast<const float *>(0x800F4B00u);
    const float constant4B04 = *reinterpret_cast<const float *>(0x800F4B04u);
    const float constant4B08 = *reinterpret_cast<const float *>(0x800F4B08u);
    const float constant4AD0 = *reinterpret_cast<const float *>(0x800F4AD0u);

    float threshold = signedIndex;
    if (*reinterpret_cast<const uint32_t *>(owner + 0x87D8) != 0) {
        threshold = constant4AF8;
    } else if (*reinterpret_cast<const uint32_t *>(
                   reinterpret_cast<const uint8_t *>(input->globalBase) - 0x7828) != 0) {
        threshold = constant4AFC;
    } else {
        using CheckSpecialMode = uint32_t (*)(uint32_t);
        const uint32_t specialMode = reinterpret_cast<CheckSpecialMode>(0x800457A4u)(
            input->globalBase - 0x7890u);
        const float globalThreshold = *reinterpret_cast<const float *>(
            reinterpret_cast<const uint8_t *>(input->globalBase) - 0x7838);
        if (specialMode != 0 && globalThreshold > constant4B00) {
            threshold = constant4B04;
        } else {
            const float scanTimer = *reinterpret_cast<const float *>(self + 0x2F8);
            if (!(scanTimer < constant4B08))
                threshold = constant4AFC;
        }
    }

    const float horizontalTimer = *reinterpret_cast<const float *>(self + 0x150);
    if (input->stackGate == 0 || horizontalTimer > constant4AD0)
        threshold = constant4AD0;

    uint32_t rangeFlag = input->initialRangeFlag;
    const float currentRange = *reinterpret_cast<const float *>(self + 0x8C);
    if (!(currentRange > threshold)) {
        const uint32_t framesPerSecond =
            *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
        const uint32_t threeFrameRate = framesPerSecond * 3u;
        const float rangeLimit = static_cast<float>(threeFrameRate);
        const float attackRange = *reinterpret_cast<const float *>(self + 0x34);
        rangeFlag = attackRange < rangeLimit ? 1u : 0u;
    }

    output->targetThreshold = threshold;
    output->rangeFlag = rangeFlag;
    output->targetQueryResult = input->targetQueryResult;
}

// Decision gate immediately after the post-query range calculation in
// func_8004AFAC (DOL 0x8004B6CC-0x8004B734). The route values are original
// destination addresses; actor-state and the preceding CR4 comparison are
// inputs from the enclosing routine.
extern "C" uint32_t Func8004AFACPostQuerySelectRoute(
    const void *instance, int32_t range_flag, int32_t owner_state_gate,
    int32_t player_state_gate, int32_t cr4_equal) {
  const auto *bytes = static_cast<const uint8_t *>(instance);
  uint32_t owner = *reinterpret_cast<const uint32_t *>(bytes + 0x64);
  const auto *owner_bytes = reinterpret_cast<const uint8_t *>(owner);
  uint8_t actor_state = owner_bytes[0x87AE];
  uint8_t actor_mode = owner_bytes[0x87AF];

  constexpr uint32_t target_selection = 0x8004B734;
  constexpr uint32_t special_mode = 0x8004B8FC;
  constexpr uint32_t other_route = 0x8004B860;

  if (actor_state == 0x63 && owner_state_gate == 0 &&
      player_state_gate == 0 && range_flag == 0)
    return target_selection;
  if (cr4_equal != 0 && range_flag == 0 && actor_state != 0xC7)
    return target_selection;

  if (actor_mode != 7)
    return other_route;
  if (range_flag != 0)
    return special_mode;
  if (player_state_gate != 0)
    return other_route;
  return target_selection;
}

// Applies a valid target index selected by func_8004AB18 and prepares the
// target position for func_8004A1B4 (DOL 0x8004B73C-0x8004B7A4).
extern "C" void Func8004AFACSelectedTargetSetupPath(
    void *instance, int32_t selectedIndex, uint32_t selectorMode,
    uint32_t context, uint8_t *frame, uint32_t targetContext,
    uint32_t auxiliary, uint32_t *helperArguments) {
  auto *self = static_cast<uint8_t *>(instance);
  *reinterpret_cast<uint32_t *>(self + 8) = static_cast<uint32_t>(selectedIndex);
  if (selectedIndex == -1 || ((selectorMode ^ 1u) & 1u) == 0)
    return;

  const uint32_t gameGlobal =
      *reinterpret_cast<volatile const uint32_t *>(0x801A5B44u);
  const uint32_t table =
      *reinterpret_cast<const uint32_t *>(gameGlobal + 0x2D87Cu);
  const uint8_t *record = reinterpret_cast<const uint8_t *>(
      table + static_cast<uint32_t>(selectedIndex) * 0x1BB0u + 0x22ACu);
  for (uint32_t offset = 0; offset < 12; offset += 4)
    *reinterpret_cast<uint32_t *>(frame + 0x28 + offset) =
        *reinterpret_cast<const uint32_t *>(record + 0x1B6C + offset);
  *reinterpret_cast<uint16_t *>(self + 0x2D0) = 0;

  helperArguments[0] = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(instance));
  helperArguments[1] = context;
  helperArguments[2] = targetContext;
  helperArguments[3] = auxiliary;
}

// Fallback when func_8004AFAC has no stored target index. It copies the
// fallback position into the scratch Vec3 and target-data record
// (DOL 0x8004B820-0x8004B840).
extern "C" void Func8004AFACNoStoredTargetPath(
    void *instance, const uint32_t *fallbackPosition, uint8_t *targetData,
    uint8_t *frame) {
  const auto *self = static_cast<const uint8_t *>(instance);
  if (static_cast<int8_t>(self[0x2C2]) != -1)
    return;
  *reinterpret_cast<uint32_t *>(frame + 0x74) = 1;
  *reinterpret_cast<uint32_t *>(frame + 0x28) = fallbackPosition[0];
  *reinterpret_cast<uint32_t *>(targetData + 4) = fallbackPosition[1];
  *reinterpret_cast<uint32_t *>(targetData + 8) = fallbackPosition[2];
}

// Resolve the candidate position after the selected-target branch
// (DOL 0x8004B7A8-0x8004B860). The original either copies the fallback
// position supplied by the caller, or reads the selected record's Vec3 at
// +0x18. func_8004A664's predicate and global table lookup are supplied as
// explicit inputs here; this is a path draft, not a complete function.
extern "C" void Func8004AFACResolveCandidatePositionPath(
    void *instance, int32_t selectedIndex, const void *fallbackRecord,
    const void *selectedRecord, uint32_t predicateResult,
    void *stackPosition, uint32_t *stackFlag) {
  auto *self = static_cast<uint8_t *>(instance);
  const uint8_t *fallback = static_cast<const uint8_t *>(fallbackRecord);
  const uint8_t *selected = static_cast<const uint8_t *>(selectedRecord);
  uint8_t *destination = static_cast<uint8_t *>(stackPosition);
  if (selectedIndex == -1 || predicateResult != 0) {
    *stackFlag = 1;
    for (uint32_t offset = 0; offset != 12; offset += 4)
      *reinterpret_cast<uint32_t *>(destination + offset) =
          *reinterpret_cast<const uint32_t *>(fallback + offset);
  } else {
    // The selected table record contributes the point stored at +0x18.
    for (uint32_t offset = 0; offset != 12; offset += 4)
      *reinterpret_cast<uint32_t *>(destination + offset) =
          *reinterpret_cast<const uint32_t *>(selected + 0x18 + offset);
  }
  *reinterpret_cast<uint16_t *>(self + 0x2D0) = 0;
  *reinterpret_cast<float *>(self + 0x34) =
      *reinterpret_cast<const float *>(0x800F4AD0u);
}

// Shared target update after the source vector has been prepared. The helper
// is isolated as a dependency; this path records its call arguments and
// compares the returned Vec3 with the candidate Vec3 (DOL 0x8004B8FC-0x8004B94C).
extern "C" uint32_t Func8004AFACTargetUpdateComparePath(
    void *instance, uint32_t context, uint32_t targetData, uint32_t auxiliary,
    uint8_t *frame, uint32_t previousMatch, uint32_t *helperArguments) {
  auto *self = static_cast<uint8_t *>(instance);
  *reinterpret_cast<uint16_t *>(self + 0x2D0) = 0;
  helperArguments[0] = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(instance));
  helperArguments[1] = context;
  helperArguments[2] = targetData;
  helperArguments[3] = auxiliary;

  const auto *candidate = reinterpret_cast<const float *>(frame + 0x28);
  const auto *updated = reinterpret_cast<const float *>(frame + 0x38);
  if (candidate[0] == updated[0] && candidate[1] == updated[1] &&
      candidate[2] == updated[2])
    return 1;
  return previousMatch;
}

// Advances the target-distance refresh timer and stages horizontal displacement
// for the next selector phase (DOL 0x8004B94C-0x8004B9E8).
extern "C" uint32_t Func8004AFACTargetDistanceRefreshPath(
    void *instance, const float *ownerPosition, uint8_t *frame,
    uint32_t framesPerSecond, uint32_t previousFlags,
    uint32_t *resultFlags) {
  auto *self = static_cast<uint8_t *>(instance);
  const auto *target = reinterpret_cast<const float *>(frame + 0x38);
  *reinterpret_cast<float *>(frame + 8) = target[0] - ownerPosition[0];
  *reinterpret_cast<float *>(frame + 0x0C) = 0.0f;
  *reinterpret_cast<float *>(frame + 0x10) = target[2] - ownerPosition[2];

  float timer = *reinterpret_cast<float *>(self + 0x44);
  if (timer > 0.0f) {
    timer -= 1.0f / static_cast<float>(framesPerSecond);
    *reinterpret_cast<float *>(self + 0x44) = timer;
    if (timer <= 0.0f)
      previousFlags |= 2u;
    *resultFlags = previousFlags;
    return 0x8004BACC;
  }
  *resultFlags = previousFlags;
  return 0x8004B9E8;
}

// Chooses the refreshed target timer for the supported player categories
// (DOL 0x8004B9E8-0x8004BACC). rand() is supplied as a separate input.
extern "C" uint32_t Func8004AFACRefreshTimerRollPath(
    void *instance, int32_t category, int32_t randomValue,
    uint32_t *result) {
  auto *self = static_cast<uint8_t *>(instance);
  const float sentinel = *reinterpret_cast<const float *>(0x800F4AE8u);
  const float current = *reinterpret_cast<const float *>(self + 0x44);
  const int8_t selector = static_cast<int8_t>(self[0x2E4]);
  const int32_t threshold = static_cast<int32_t>(selector) + 25;
  const bool supported = category == 0x16 || category == 0x10 ||
                         category == 0x11 || category == 0x3B ||
                         category == 0x32 || category == 0x3A;
  result[0] = 0;
  if (current == sentinel || !supported) {
    result[1] = 0x8004BAD0;
    return 0x8004BAD0;
  }

  result[0] = 1;
  const int32_t roll = randomValue % 100;
  if (roll < threshold || category == 0x16) {
    const int32_t fifths = (threshold * 4) / 5;
    const float numerator = static_cast<float>(100 - fifths);
    *reinterpret_cast<float *>(self + 0x44) = numerator / 100.0f;
  } else {
    *reinterpret_cast<float *>(self + 0x44) = sentinel;
  }
  result[1] = 0x8004BACC;
  return 0x8004BACC;
}

// Resets the refresh timer, rolls the threshold byte, and clears the pending
// target delay when the frame path flag is unset (DOL 0x8004BCBC-0x8004BD20).
extern "C" uint32_t Func8004AFACCooldownResetRollPath(
    void *instance, const uint8_t *frame, int32_t randomValue,
    uint32_t *dependencyCalls) {
  auto *self = static_cast<uint8_t *>(instance);
  *reinterpret_cast<float *>(self + 0x44) = 0.0f;
  const int32_t threshold = static_cast<int8_t>(self[0x2EF]);
  const int32_t roll = randomValue % 100;
  *reinterpret_cast<uint32_t *>(self + 0x38) = roll < threshold ? 0u : 1u;
  if (*reinterpret_cast<const uint32_t *>(frame + 0x74) == 0)
    *reinterpret_cast<float *>(self + 0x10) =
        *reinterpret_cast<const float *>(0x800F4AE8u);
  dependencyCalls[0] = 1;
  return 0x8004BD20;
}

// Tests the stored target index and takes the no-target branch when it is -1
// (DOL 0x8004BD20-0x8004BD2C).
extern "C" uint32_t Func8004AFACStoredIndexBranchPath(void *instance) {
  const auto *self = static_cast<const uint8_t *>(instance);
  return *reinterpret_cast<const int32_t *>(self + 8) == -1
             ? 0x8004C418
             : 0x8004BD2C;
}

// Initializes the stored counter from the signed percentage byte at +0x2EE
// (DOL 0x8004BD78-0x8004BDA0).
extern "C" uint32_t Func8004AFACInitializeStoredCounterPath(void *instance) {
  auto *self = static_cast<uint8_t *>(instance);
  const int32_t percentage = static_cast<int8_t>(self[0x2EE]);
  *reinterpret_cast<int16_t *>(self + 0x18) =
      static_cast<int16_t>((100 - percentage) / 5);
  return 0x8004BDA0;
}

// Sends a nonzero counter back to the outer path; zero enters target handling
// (DOL 0x8004BDA0-0x8004BDAC).
extern "C" uint32_t Func8004AFACStoredCounterZeroGatePath(void *instance) {
  const auto *self = static_cast<const uint8_t *>(instance);
  return *reinterpret_cast<const int16_t *>(self + 0x18) == 0
             ? 0x8004BDAC
             : 0x8004C418;
}

// Prepares the internal continuation that calls func_8004D7F4 to reset AI
// delay timers. The continuation begins at 0x8004C2CC.
extern "C" uint32_t Func8004AFACPrepareD7F4DispatchPath(
    uint32_t *liveRegisters, uint32_t *callArguments) {
  liveRegisters[3] = liveRegisters[31];
  liveRegisters[9] = liveRegisters[28];
  liveRegisters[10] = liveRegisters[29] | 1u;
  for (uint32_t i = 3; i <= 10; ++i)
    callArguments[i - 3] = liveRegisters[i];
  return 0x8004C2CC;
}

