#include <stdint.h>

// Verified for object tables whose entries are inactive (state 0) or in
// state 1. This is a bounded path candidate, not a reconstruction of the
// other states in func_80031FBC.
extern "C" void Func80031FBCInactiveAndState1Path(void *environment) {
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        uint8_t state = object[0x1BA4];
        if (state == 1) {
            uint8_t counter = static_cast<uint8_t>(object[0x1BAC] + 5);
            object[0x1BAC] = counter;
            if (counter > 0x7E) {
                object[0x1BAC] = 0x7F;
                object[0x1BA4] = 3;
                state = 3;
            }
        }
        if (state != 6)
            *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}


// State 2 has two threshold branches that invoke effects/other behavior. This
// path covers the counter increment only when its wrapped result is neither
// 0x14 nor 0x46, with every other object inactive.
extern "C" void Func80031FBCState2CounterPath(void *environment) {
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        if (object[0x1BA4] == 2)
            object[0x1BAD] = static_cast<uint8_t>(object[0x1BAD] + 1);
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}

// At the 0x46 counter threshold, the original emits arena-specific effects
// only for arenas 0, 1, and 8. This candidate covers the remaining arenas.
extern "C" void Func80031FBCState2Threshold70Path(void *environment) {
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44);
    uint8_t *match = *reinterpret_cast<uint8_t **>(game + 0x518);
    const uint8_t arena = match[0x5BD];
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        if (object[0x1BA4] == 2) {
            const uint8_t counter = static_cast<uint8_t>(object[0x1BAD] + 1);
            object[0x1BAD] = counter;
            if (counter == 0x46 && arena != 0 && arena != 1 && arena != 8)
                object[0x1BA4] = 3;
        }
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}

// The effect service itself remains an external dependency; its exact ABI
// arguments and placement in the state-2 threshold path are reconstructed.
extern "C" void Func80031FBCState2Threshold20Path(void *environment) {
    using CreateEffect = void (*)(void *, uint32_t, void *, float,
                                  uint32_t, void *, uint32_t, void *);
    CreateEffect create_effect = reinterpret_cast<CreateEffect>(0x8004DFCC);
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44);
    void *effect_context = *reinterpret_cast<void **>(game + 0x2D888);
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        if (object[0x1BA4] == 2) {
            const uint8_t counter = static_cast<uint8_t>(object[0x1BAD] + 1);
            object[0x1BAD] = counter;
            if (counter == 0x14) {
                uint8_t *subobject = *reinterpret_cast<uint8_t **>(object + 0x1B94);
                const uint32_t effect_variant =
                    *reinterpret_cast<uint32_t *>(subobject + 0x70) != 0 ? 7 : 5;
                create_effect(effect_context, 0x27, object + 0x1B6C, 0.0f,
                              0, nullptr, effect_variant, nullptr);
            }
        }
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}

// Complete state-2 counter-0x46 arena dispatch. CreateEffect's service body
// remains external; the three arena-specific argument sets are recovered.
extern "C" void Func80031FBCState2Threshold70AllArenasPath(void *environment) {
    using CreateEffect = void (*)(void *, uint32_t, void *, float,
                                  uint32_t, void *, uint32_t, void *);
    CreateEffect create_effect = reinterpret_cast<CreateEffect>(0x8004DFCC);
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44);
    uint8_t *match = *reinterpret_cast<uint8_t **>(game + 0x518);
    const uint8_t arena = match[0x5BD];
    void *effect_context = *reinterpret_cast<void **>(game + 0x2D888);
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        if (object[0x1BA4] == 2) {
            const uint8_t counter = static_cast<uint8_t>(object[0x1BAD] + 1);
            object[0x1BAD] = counter;
            if (counter == 0x46) {
                object[0x1BA4] = 3;
                const uint8_t *subobject = *reinterpret_cast<uint8_t **>(object + 0x1B94);
                uint32_t effect_type = 0;
                if (arena == 0 && subobject[0x85] == 7)
                    effect_type = 0x30;
                else if (arena == 8 && subobject[0x85] == 6)
                    effect_type = 0x32;
                else if (arena == 1 && subobject[0x85] == 8)
                    effect_type = 0x34;
                if (effect_type != 0)
                    create_effect(effect_context, effect_type, nullptr, 0.0f,
                                  0, nullptr, 0, object);
            }
        }
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}

// State-3 subtype 2 with an empty global object/target list: no scan winner is
// selected, so owner type 8 waits while other owners advance the timer.
extern "C" void Func80031FBCState3Subtype2EmptyListPath(void *environment) {
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44);
    const uint8_t entry_count = game[0x2D874];
    volatile uint32_t interval = *reinterpret_cast<volatile uint32_t *>(0x800FC960);
    volatile float increment = *reinterpret_cast<volatile float *>(0x800F37D8);
    const uint32_t threshold = interval * 10;
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        if (entry_count == 0 && object[0x1BA4] == 3 && object[0x1BA7] == 2) {
            const uint8_t *subobject = *reinterpret_cast<uint8_t **>(object + 0x1B94);
            if (subobject[0x7B] != 8) {
                const uint32_t timer = *reinterpret_cast<uint32_t *>(object + 0x1BA0) + 1;
                *reinterpret_cast<uint32_t *>(object + 0x1BA0) = timer;
                *reinterpret_cast<float *>(object + 0x1B7C) += increment;
                if (timer >= threshold) {
                    object[0x1BA4] = 9;
                    object[0x1BAD] = 0;
                }
            }
        }
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}

// Reconstruct the state-3/subtype-2 scan prefix through the winner-selection
// join. The magnitude helper remains an independently verified DOL dependency.
extern "C" void *Func80031FBCState3Subtype2SelectPlayerPath(void *environment,
                                                             uint32_t object_index) {
    using Magnitude = float (*)(float *);
    Magnitude magnitude = reinterpret_cast<Magnitude>(0x800037C0);
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44);
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC + object_index * 0x1BB0;
    uint8_t *selected = nullptr;
    uint8_t *subobject = *reinterpret_cast<uint8_t **>(object + 0x1B94);
    const uint32_t adjustment_word = static_cast<uint32_t>(subobject[0x7B]) - 5;
    volatile float special_adjustment = *reinterpret_cast<volatile float *>(0x800F37D0);
    for (uint32_t index = 0; index < game[0x2D874]; ++index) {
        uint8_t *player = game + 0x520 + index * 0xB400;
        uint8_t *player_fields = player + 0x10000;
        if (*reinterpret_cast<uint32_t *>(player_fields - 0x4C78) == 0 ||
            *reinterpret_cast<uint32_t *>(player_fields - 0x4C74) == 0)
            continue;
        float difference[3] = {
            *reinterpret_cast<float *>(player_fields - 0x4D00) -
                *reinterpret_cast<float *>(object + 0x1B6C),
            *reinterpret_cast<float *>(player_fields - 0x4CFC) -
                *reinterpret_cast<float *>(object + 0x1B70),
            *reinterpret_cast<float *>(player_fields - 0x4CF8) -
                *reinterpret_cast<float *>(object + 0x1B74),
        };
        const float distance = magnitude(difference);
        const float adjustment = adjustment_word <= 1
            ? special_adjustment : static_cast<float>(adjustment_word);
        const uint8_t character = *(player_fields - 0x4C7D);
        volatile float *radius = reinterpret_cast<volatile float *>(
            0x8017D478 + static_cast<uint32_t>(character) * 0xD8);
        const float limit = *radius + adjustment;
        if (distance <= limit) {
            selected = player;
            break;
        }
    }
    return selected;
}

// Reconstructs the selected-player dispatch for powerup, pickup, and mine
// objects. Callee bodies are external dependencies and are exercised at entry.
extern "C" void Func80031FBCState3Subtype2PostSelectionPath(void *environment,
                                                            uint32_t object_index) {
    using UpdateStat = void (*)(void *, uint32_t);
    using RandomNumber = int (*)(int, int);
    using PickupPowerup = void (*)(void *, float, uint8_t);
    using DestroyObject = void (*)(void *, uint32_t, uint32_t, uint32_t);
    using StandOnMine = void (*)(void *, float);
    using StartSound = void *(*)(void *, void *, uint32_t);
    using ReleaseSound = void (*)(void *);
    void *selected = Func80031FBCState3Subtype2SelectPlayerPath(environment, object_index);
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC + object_index * 0x1BB0;
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44);
    if (selected != nullptr) {
        uint8_t *subobject = *reinterpret_cast<uint8_t **>(object + 0x1B94);
        const uint8_t object_kind = subobject[0x7B];
        if (object_kind == 5) {
            UpdateStat update = reinterpret_cast<UpdateStat>(0x80047C9C);
            StartSound start_sound = reinterpret_cast<StartSound>(0x8007B844);
            ReleaseSound release_sound = reinterpret_cast<ReleaseSound>(0x8007C2F0);
            DestroyObject destroy = reinterpret_cast<DestroyObject>(0x80030E64);
            uint8_t sound_handle[0x20];
            update(static_cast<uint8_t *>(selected) + 0x87BC, 2);
            start_sound(sound_handle, *reinterpret_cast<void **>(game + 0x2D894), 14);
            release_sound(sound_handle);
            destroy(environment, object_index, 0x0C, 0);
        } else if (object_kind == 6) {
            RandomNumber random_number = reinterpret_cast<RandomNumber>(0x80004C18);
            PickupPowerup pickup = reinterpret_cast<PickupPowerup>(0x80043434);
            DestroyObject destroy = reinterpret_cast<DestroyObject>(0x80030E64);
            uint8_t choice = static_cast<uint8_t>(random_number(0, 2));
            if (choice == 0)
                choice = 1;
            pickup(selected, 10.0f, choice);
            destroy(environment, object_index, 0x0C, 0);
        } else if (object_kind == 8) {
            DestroyObject destroy = reinterpret_cast<DestroyObject>(0x80030E64);
            StandOnMine stand_on_mine = reinterpret_cast<StandOnMine>(0x80043C64);
            destroy(environment, object_index, 8, 0);
            stand_on_mine(selected, 10.0f);
        }
    }
    uint8_t *current = static_cast<uint8_t *>(environment) + 0x22AC;
    for (uint32_t index = 0; index < 50; ++index, current += 0x1BB0)
        *reinterpret_cast<uint32_t *>(current + 0x1120) = 0;
}

// Reconstruct the no-player-selected state-3/subtype-2 continuation. The
// original advances the timer unless the owning object is a mine, then enters
// state 9 when the wrapped ten-interval threshold is reached.
extern "C" void Func80031FBCState3Subtype2NoSelectionPath(void *environment,
                                                          uint32_t object_index) {
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC + object_index * 0x1BB0;
    uint8_t *subobject = *reinterpret_cast<uint8_t **>(object + 0x1B94);
    void *selected = Func80031FBCState3Subtype2SelectPlayerPath(environment, object_index);
    if (selected == nullptr && subobject[0x7B] != 8) {
        const uint32_t interval = *reinterpret_cast<volatile uint32_t *>(0x800FC960);
        const uint32_t timer = *reinterpret_cast<uint32_t *>(object + 0x1BA0) + 1;
        *reinterpret_cast<uint32_t *>(object + 0x1BA0) = timer;
        *reinterpret_cast<float *>(object + 0x1B7C) +=
            *reinterpret_cast<volatile float *>(0x800F37D8);
        if (timer >= interval * 10) {
            object[0x1BAD] = 0;
            object[0x1BA4] = 9;
        }
    }
    uint8_t *current = static_cast<uint8_t *>(environment) + 0x22AC;
    for (uint32_t index = 0; index < 50; ++index, current += 0x1BB0)
        *reinterpret_cast<uint32_t *>(current + 0x1120) = 0;
}

// State 3 subtype 1 advances its timer and object float, then transitions to
// state 9 once the timer reaches fifteen times the global interval.
extern "C" void Func80031FBCState3TimedTransitionPath(void *environment) {
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    volatile uint32_t interval = *reinterpret_cast<volatile uint32_t *>(0x800FC960);
    volatile float increment = *reinterpret_cast<volatile float *>(0x800F37C4);
    const uint32_t threshold = (interval << 4) - interval;
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        if (object[0x1BA4] == 3 && object[0x1BA7] == 1) {
            uint32_t timer = *reinterpret_cast<uint32_t *>(object + 0x1BA0) + 1;
            *reinterpret_cast<uint32_t *>(object + 0x1BA0) = timer;
            *reinterpret_cast<float *>(object + 0x1B7C) += increment;
            if (timer >= threshold) {
                object[0x1BA4] = 9;
                object[0x1BAC] = 0x7F;
                object[0x1BAD] = 0;
            }
        }
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}

// The original, separately verified bomb classifier is an explicit dependency.
extern "C" void *Func80031FBCState3BombCasePath(void *environment) {
    using BombClassifier = int (*)(void *, void *);
    BombClassifier is_bomb = reinterpret_cast<BombClassifier>(0x80031F18);
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    const uint32_t interval = *reinterpret_cast<volatile uint32_t *>(0x800FC960);
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        if (object[0x1BA4] == 3 && object[0x1BA7] == 0 &&
            is_bomb(environment, object) != 0) {
            *reinterpret_cast<uint32_t *>(object + 0x1BA0) = interval * 11;
        }
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
    return nullptr;
}
