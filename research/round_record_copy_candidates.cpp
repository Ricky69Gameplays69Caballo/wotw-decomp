typedef unsigned int u32;

static volatile u32 *const s_round_template = (volatile u32 *)0x80173F60;
static volatile u32 *const s_round_snapshot = (volatile u32 *)0x801A5B48;

// 0x80029E1C: restore the saved round/player record when the caller requests
// the all-record sentinel. The copied record spans 0xD0 bytes.
extern "C" void func_80029E1C(u32 restore, u32 slot) {
    if (slot != 0xFFFFu || restore == 0)
        return;

    for (u32 word = 0; word < 0xD0 / sizeof(u32); ++word)
        s_round_snapshot[word] = s_round_template[word];
}
