using u8 = unsigned char;
using u32 = unsigned int;

extern "C" u32 audio_copy_payload_impl(u8 *destination, const u8 *payload,
                                         u32 length, u8 *context);

// Separate translation unit preserves the copy routine's real result contract
// for callers, including the exception-driven failure return used by opcode 4.
extern "C" __attribute__((noinline))
u32 audio_copy_payload_abi(u8 *destination, const u8 *payload,
                           u32 length, void *context) {
    return audio_copy_payload_impl(destination, payload, length,
                                   static_cast<u8 *>(context));
}
