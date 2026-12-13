typedef unsigned int u32;

extern "C" int sprintf(char *destination, const char *format, ...);

static volatile u32 *const s_frames_per_second = (volatile u32 *)0x800FC960;
static volatile u32 *const s_round_tick_counter = (volatile u32 *)0x801740E0;

// 0x80029FFC: format remaining whole seconds and report whether time has expired.
extern "C" int TIME_GetCountdownTimeString__FPci(char *destination, int seconds) {
    if (seconds == -1) {
        sprintf(destination, (const char *)0x800F26E4, 0);
        return 0;
    }
    u32 frames = (u32)seconds * *s_frames_per_second;
    u32 elapsed = *s_round_tick_counter;
    int expired = elapsed > frames;
    if (expired)
        frames = 0;
    else
        frames -= elapsed;
    u32 display_seconds = frames / *s_frames_per_second;
    sprintf(destination, (const char *)0x800F26D0, display_seconds);
    return expired;
}
