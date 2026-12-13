#include "types.h"

extern "C" {
void SHK_Pause__Fv(void);
void SHK_Unpause__Fv(void);
void Pause__6CAudio(void *audio);
void Unpause__6CAudio(void *audio);
void fadeToBlack__5CFade(void *fade);
void fadeFromBlack__5CFade(void *fade);
void PostEvent__13CEventManagerUiUiUi(void *manager, u32 event,
                                      u32 argument0, u32 argument1);
void StopMusic__6CAudio(void *audio);
void StartSting__6CAudioUc(void *audio, u8 sting);
void SAVE_UpdateProgression__FUc(u8 level);
void StopBouncingText__4COSDb(void *osd, u8 enabled);
void StopEvent__6CAudioPv(void *audio, void *event);
void StopAudioDueToAnimation__11CPlayerAnim(void *player);

static inline volatile u8 *app_state(void) {
    return reinterpret_cast<volatile u8 *>(0x80194BB8u);
}

static inline volatile u32 *app_word(u32 address) {
    return reinterpret_cast<volatile u32 *>(address);
}

static inline u8 *game_global(void) {
    return reinterpret_cast<u8 *>(*app_word(0x801A5B44u));
}

static inline u8 *match_data(u8 *game) {
    return reinterpret_cast<u8 *>(*reinterpret_cast<volatile u32 *>(game + 0x518));
}

static inline u8 player_count(u8 *game) {
    return *reinterpret_cast<volatile u8 *>(game + 0x2D875);
}

static inline void *event_manager(u8 *game) {
    return reinterpret_cast<void *>(*reinterpret_cast<volatile u32 *>(game + 0x2D884));
}

static inline void *fade_object(u8 *game) {
    return reinterpret_cast<void *>(*reinterpret_cast<volatile u32 *>(game + 0x2D890));
}

static inline void *audio_object(u8 *game) {
    return reinterpret_cast<void *>(*reinterpret_cast<volatile u32 *>(game + 0x2D894));
}

static inline void *osd_object(u8 *game) {
    return reinterpret_cast<void *>(*reinterpret_cast<volatile u32 *>(game + 0x2D88C));
}

void APP_HandleEvents__FUiUiUi(u32 event, u32 argument0, u32 argument1) {
    u8 *const game = game_global();
    volatile u8 *const state = app_state();

    switch (event) {
    case 0x100: {
        *reinterpret_cast<volatile u8 *>(game + 0x2C8) = 0;
        *reinterpret_cast<volatile u32 *>(game + 0x2B4) = 0;
        const u8 players = player_count(game);
        for (u32 i = 0; i < players; ++i)
            *reinterpret_cast<volatile u8 *>(game + 0x2C4 + i) = 0;

        u8 *const match = match_data(game);
        if (*reinterpret_cast<volatile u32 *>(match + 0x5D0) != 0 &&
            *reinterpret_cast<volatile u32 *>(game + 0x2D8A0) != 1)
            break;

        for (u32 i = 0; i < players; ++i)
            *reinterpret_cast<volatile u8 *>(game + 0x2C0 + i) = 0;
        if (*reinterpret_cast<volatile u32 *>(game + 0x2D8A0) == 1)
            *reinterpret_cast<volatile u32 *>(game + 0x2D8A0) = 0;
        break;
    }

    case 0x101: {
        const u8 transition = state[2];
        if (transition == 1) {
            void *const scene = reinterpret_cast<void *>(
                *reinterpret_cast<volatile u32 *>(game + 0x2D880));
            if (scene != 0) {
                u8 *const vtable = reinterpret_cast<u8 *>(
                    *reinterpret_cast<volatile u32 *>(scene));
                const s16 method_offset = *reinterpret_cast<volatile s16 *>(vtable + 0x48);
                typedef void (*SceneMethod)(void *);
                const u32 method_address = reinterpret_cast<u32>(scene) + method_offset;
                reinterpret_cast<SceneMethod>(method_address)(
                    reinterpret_cast<void *>(method_address));
            }

            state[2] = 0;
            fadeFromBlack__5CFade(fade_object(game));
            PostEvent__13CEventManagerUiUiUi(
                event_manager(game), 0x105, *app_word(0x80194BACu),
                *app_word(0x80194BB0u));
            StopMusic__6CAudio(audio_object(game));

            u8 *const match = match_data(game);
            if (*reinterpret_cast<volatile u8 *>(match + 0x5BE) == 0 &&
                *app_word(0x80194BB0u) == 0 &&
                *reinterpret_cast<volatile u8 *>(match + 0x5BF) != 0)
                StartSting__6CAudioUc(audio_object(game), 2);
            else
                StartSting__6CAudioUc(audio_object(game), 1);
            break;
        }

        if (transition == 2) {
            *reinterpret_cast<volatile u32 *>(
                reinterpret_cast<u8 *>(fade_object(game)) + 0x14) = 1;
            state[2] = 0;
            if (*app_word(0x80194BB4u) != 0) {
                PostEvent__13CEventManagerUiUiUi(event_manager(game), 0x100, 0, 0);
                state[0] = 6;
                break;
            }

            if (*reinterpret_cast<volatile u32 *>(game + 0x2B4) != 0 ||
                *reinterpret_cast<volatile u32 *>(game + 0x2D8A8) != 0) {
                state[0] = 8;
                u8 *const match = match_data(game);
                if (*reinterpret_cast<volatile u8 *>(match + 0x5BE) == 0 &&
                    *reinterpret_cast<volatile u32 *>(match + 0x5C4) == 0 &&
                    *reinterpret_cast<volatile u32 *>(game + 0x2BC) == 0)
                    state[4] = transition;
                else
                    state[4] = 1;
            } else {
                state[0] = 6;
            }
            break;
        }

        if (transition == 3 || transition == 4) {
            state[2] = 0;
            *reinterpret_cast<volatile u32 *>(
                reinterpret_cast<u8 *>(fade_object(game)) + 0x14) = 1;
            state[0] = 8;
            state[4] = transition == 3 ? 0 : 1;
        }
        break;
    }

    case 0x102:
        if (argument1 == 0)
            *reinterpret_cast<volatile u32 *>(match_data(game) + 0x5D0) = 0;
        fadeToBlack__5CFade(fade_object(game));
        state[2] = argument0 != 0 ? 4 : 3;
        break;

    case 0x103:
        *reinterpret_cast<volatile u32 *>(game + 0x2B8) = 0;
        *reinterpret_cast<volatile u32 *>(game + 0x2B0) = 0;
        break;

    case 0x107:
        *reinterpret_cast<volatile u32 *>(game + 0x2D8AC) = 1;
        SHK_Pause__Fv();
        Pause__6CAudio(audio_object(game));
        break;

    case 0x108:
        *reinterpret_cast<volatile u32 *>(game + 0x2D8AC) = 0;
        SHK_Unpause__Fv();
        Unpause__6CAudio(audio_object(game));
        break;

    case 0x400: {
        if (*reinterpret_cast<volatile u32 *>(game + 0x2B0) != 0)
            break;
        *reinterpret_cast<volatile u32 *>(game + 0x2B0) = 1;
        *app_word(0x80194BACu) = argument0;
        *app_word(0x80194BB0u) = argument1;

        if (argument0 == 0) {
            *reinterpret_cast<volatile u8 *>(game + 0x2C4 + argument1) += 1;
            *reinterpret_cast<volatile u8 *>(game + 0x2C8) += 1;
            u8 *const match = match_data(game);
            if (*reinterpret_cast<volatile u32 *>(match + 0x5D0) != 0) {
                const u32 player = *app_word(0x80194BB0u);
                *reinterpret_cast<volatile u8 *>(game + 0x2C0 + player) += 1;
                *reinterpret_cast<volatile u8 *>(game + 0x2CB) =
                    *reinterpret_cast<volatile u8 *>(0x80194BB3u);
            }

            if (*reinterpret_cast<volatile u8 *>(match + 0x5BE) != 0) {
                *reinterpret_cast<volatile u32 *>(game + 0x2B4) = 1;
            } else {
                bool reached_limit =
                    *reinterpret_cast<volatile u8 *>(game + 0x2C8) ==
                    *reinterpret_cast<volatile u8 *>(0x801A5C14u);
                if (!reached_limit) {
                    const u32 player = *app_word(0x80194BB0u);
                    const u8 half_limit =
                        *reinterpret_cast<volatile u8 *>(0x801A5C14u) >> 1;
                    reached_limit =
                        *reinterpret_cast<volatile u8 *>(game + 0x2C4 + player) ==
                        static_cast<u8>(half_limit + 1);
                }

                if (reached_limit) {
                    *reinterpret_cast<volatile u32 *>(game + 0x2B4) = 1;
                    if (*app_word(0x80194BB0u) == 0) {
                        *reinterpret_cast<volatile u32 *>(game + 0x2BC) = argument0;
                        SAVE_UpdateProgression__FUc(
                            *reinterpret_cast<volatile u8 *>(match + 0x56B));
                    } else {
                        *reinterpret_cast<volatile u32 *>(game + 0x2BC) = 1;
                    }
                }
            }
        }

        PostEvent__13CEventManagerUiUiUi(
            event_manager(game), 0x104, *app_word(0x80194BACu),
            *app_word(0x80194BB0u));
        fadeToBlack__5CFade(fade_object(game));
        state[2] = 1;
        break;
    }

    case 0x401: {
        const u32 last_player = static_cast<u32>(player_count(game)) - 1;
        if (argument0 == last_player)
            PostEvent__13CEventManagerUiUiUi(event_manager(game), 0x103, 0, 0);
        break;
    }

    case 0x402:
        if (state[2] == 2)
            break;
        fadeToBlack__5CFade(fade_object(game));
        state[2] = 2;
        *app_word(0x80194BB4u) = argument0 == 0 ? 0 : 1;
        StopMusic__6CAudio(audio_object(game));
        StopBouncingText__4COSDb(osd_object(game), 0);
        for (u32 player_index = 0; player_index < 4; ++player_index) {
            u8 *const player = game + player_index * 0xB400 + 0xE5C;
            if (*reinterpret_cast<volatile u32 *>(player + 0x7E24) != 0) {
                StopEvent__6CAudioPv(audio_object(game), player + 0x7E0C);
                *reinterpret_cast<volatile u32 *>(player + 0x7E24) = 0;
            }
            StopAudioDueToAnimation__11CPlayerAnim(player);
        }
        break;

    default:
        break;
    }
}
}
