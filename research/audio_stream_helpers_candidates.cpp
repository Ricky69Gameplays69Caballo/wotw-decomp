// Recovered string/payload forwarding helpers in the audio command reader.
// The original internal calling convention keeps the reader context in r31;
// these two short entry shims adapt that convention to explicit-context C.
using u8 = unsigned char;
using u16 = unsigned short;
using u32 = unsigned int;

extern "C" u32 audio_copy_payload_impl(u8 *destination, const u8 *payload,
                                         u32 length, u8 *context);
extern "C" u32 audio_copy_payload_abi(u8 *destination, const u8 *payload,
                                       u32 length, void *context);

// Readable reconstruction of func_8007D2FC's unsupported-mode early-return
// path. The containing 2,112-byte reader is still assembly-backed.
extern "C" __attribute__((section(".text.audio_reader_unsupported_mode")))
u32 audio_reader_unsupported_mode_impl(u32 mode) {
    volatile u32 *const reader = reinterpret_cast<volatile u32 *>(0x801E4B20u);
    reader[0x6CC / 4] = mode;
    reader[0x6D0 / 4] = 0;
    return 1;
}

extern "C" __attribute__((naked, section(".text.audio_reader_unsupported_mode")))
u32 AudioReaderUnsupportedModePath(u32) {
    __asm__ volatile(
        "mflr 0\n"
        "stw 0, 4(1)\n"
        "stwu 1, -16(1)\n"
        "stw 31, 8(1)\n"
        "bl audio_reader_unsupported_mode_impl\n"
        "lis 31, 0x801e\n"
        "ori 31, 31, 0x4b20\n"
        "addi 1, 1, 16\n"
        "lwz 0, 4(1)\n"
        "mtlr 0\n"
        "blr\n");
}

// Mode 2/3 setup path from func_8007D2FC. Hardware, cache, and configured
// callbacks remain external dependencies; the differential fixture captures
// those calls while comparing reader and DSP-code state.
extern "C" __attribute__((section(".text.audio_reader_supported_mode")))
void AudioReaderSupportedModeSetupPath(u32 mode) {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    *reinterpret_cast<volatile u32 *>(reader + 0x6CC) = mode;
    *reinterpret_cast<volatile u32 *>(reader + 0x6D0) = 0;

    const u8 *const configuration = reinterpret_cast<const u8 *>(
        mode == 2 ? 0x80183A50u : 0x80183A6Cu);
    audio_copy_payload_impl(reader + 0x694, configuration, 0x1C, reader);
    *reinterpret_cast<volatile u32 *>(reader + 0x6BC) = 0;
    *reinterpret_cast<volatile u32 *>(reader + 0x6B0) = 0;

    using SetupCallback = void (*)(u32, u32);
    const SetupCallback registerException = *reinterpret_cast<SetupCallback *>(reader + 0x694);
    registerException(reinterpret_cast<u32>(reader + 0x6B0), 0x8007D1A8u);
    const SetupCallback configureReader = *reinterpret_cast<SetupCallback *>(reader + 0x6A8);
    configureReader(reinterpret_cast<u32>(reader + 0x6B0), 0x8007D1A8u);

    u32 dspFlags = 0x00041040u;
    u32 taskFlags = 0x00001440u;
    if (*reinterpret_cast<volatile u32 *>(0x80183A3Cu) != 0) {
        dspFlags |= 4;
        taskFlags |= 4;
    }
    if (*reinterpret_cast<volatile u32 *>(0x80183A38u) != 0) {
        dspFlags |= 8;
        taskFlags |= 8;
    }
    if (*reinterpret_cast<volatile u32 *>(0x80183A40u) != 0) {
        dspFlags |= 0x20;
        taskFlags |= 0x20;
    }
    reinterpret_cast<void (*)(u32, u32)>(0x8007E87Cu)(dspFlags, taskFlags);

    *reinterpret_cast<volatile u32 *>(reader + 0x688) = 0;
    *reinterpret_cast<volatile u32 *>(reader + 0x68C) = 0;
    *reinterpret_cast<volatile u32 *>(reader + 0x690) = 0;

    const volatile u32 *const taskWords = reinterpret_cast<volatile u32 *>(0x80183AA4u);
    const volatile u32 *const dspWords = reinterpret_cast<volatile u32 *>(0x80088400u);
    u32 index = 0;
    u32 pollArgument = 0;
    u32 pollValue = 0;
    while (true) {
        const u32 expected = taskWords[index];
        if (expected == 0xFFFFFFFFu) {
            *reinterpret_cast<volatile u32 *>(0x8008840Cu) = 1;
            pollArgument = 0x80088400u;
            pollValue = 0xFFFFFFFFu;
            break;
        }
        if (dspWords[index] != expected) {
            pollArgument = reinterpret_cast<u32>(taskWords + index);
            pollValue = expected;
            break;
        }
        ++index;
    }

    reinterpret_cast<void (*)(u32, u32)>(0x8007F390u)(pollArgument, pollValue);
    using RangeOperation = void (*)(const void *, u32);
    const RangeOperation flush = reinterpret_cast<RangeOperation>(0x80089D20u);
    const RangeOperation invalidate = reinterpret_cast<RangeOperation>(0x80089DD8u);
    flush(reinterpret_cast<const void *>(0x80090C8Cu), 0x100);
    flush(reinterpret_cast<const void *>(0x80090C1Cu), 0x100);
    flush(reinterpret_cast<const void *>(0x8007F480u), 0x100);
    flush(reinterpret_cast<const void *>(0x80088400u), 0x100);
    invalidate(reinterpret_cast<const void *>(0x80090C8Cu), 0x100);
    invalidate(reinterpret_cast<const void *>(0x80090C1Cu), 0x100);
    invalidate(reinterpret_cast<const void *>(0x8007F480u), 0x100);
    invalidate(reinterpret_cast<const void *>(0x80088400u), 0x100);
}

// Bounded count/read/dispatch paths: empty handlers, read-status failures, and
// invalid opcode diagnostics. Callback/error services remain explicit inputs.
extern "C" __attribute__((section(".text.audio_reader_command_dispatch_path")))
void AudioReaderCommandReadDispatchPath() {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    *reinterpret_cast<volatile u32 *>(reader + 0x6B4) = 0;

    using ReadCount = u32 (*)();
    const ReadCount readCount = *reinterpret_cast<ReadCount *>(reader + 0x69C);
    u32 count;
    do {
        count = readCount();
    } while (count == 0);

    *reinterpret_cast<volatile u32 *>(reader + 0x6B4) = count;
    if (count > 0x8008u)
        count = 0x8008u;
    *reinterpret_cast<volatile u32 *>(reader + 0x6B8) = count;

    using ReadCommand = u32 (*)(u8 *);
    const ReadCommand readCommand = *reinterpret_cast<ReadCommand *>(reader + 0x6A0);
    const u32 readStatus = readCommand(reader + 0x700);
    const u32 diagnosticMode = *reinterpret_cast<volatile u32 *>(reader + 0x6D0);
    if (readStatus != 0) {
        const char *const message = reinterpret_cast<const char *>(0x80183B2Cu);
        if (diagnosticMode == 0)
            reinterpret_cast<void (*)(const char *, u32)>(0x8008A9B4u)(message,
                                                                        diagnosticMode);
        else
            reinterpret_cast<void (*)(const char *)>(0x8007DE68u)(message);
        return;
    }

    volatile u32 *const remaining = reinterpret_cast<volatile u32 *>(reader + 0x6B4);
    *remaining -= *reinterpret_cast<volatile u32 *>(reader + 0x6B8);
    const u32 opcode = reader[0x700];
    if (opcode >= 0x14) {
        const char *const message = reinterpret_cast<const char *>(0x80183B45u);
        if (diagnosticMode == 0)
            reinterpret_cast<void (*)(const char *, u32)>(0x8008A9B4u)(message,
                                                                        diagnosticMode);
        else
            reinterpret_cast<void (*)(const char *)>(0x8007DE68u)(message);
        return;
    }

    *reinterpret_cast<volatile u32 *>(0x80183A4Cu) = 1;
    const volatile u32 *const handlers = reinterpret_cast<volatile u32 *>(0x80183AC0u);
    reinterpret_cast<void (*)()>(handlers[opcode])();
}

static u32 audio_read_little_u16(const u8 *bytes) {
    return static_cast<u32>(bytes[0]) |
           (static_cast<u32>(bytes[1]) << 8);
}

static u32 audio_read_little_u32(const u8 *bytes) {
    return static_cast<u32>(bytes[0]) |
           (static_cast<u32>(bytes[1]) << 8) |
           (static_cast<u32>(bytes[2]) << 16) |
           (static_cast<u32>(bytes[3]) << 24);
}

// Table opcode 1: copy the staged payload at +0x708 to the reader-relative
// destination and submit only the eight-byte command header.
extern "C" __attribute__((section(".text.audio_reader_payload_handlers")))
void AudioReaderOpcode1CopySendPath() {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    const u32 sourceOffset = audio_read_little_u32(reader + 0x704);
    const u32 payloadLength = audio_read_little_u16(reader + 0x702);
    audio_copy_payload_impl(reader + sourceOffset, reader + 0x708,
                            payloadLength, reader);

    using SubmitCommand = void (*)(u8 *, u32);
    const SubmitCommand submit = *reinterpret_cast<SubmitCommand *>(reader + 0x6A4);
    submit(reader + 0x700, 8);
}

// Table opcode 2: copy the reader-relative source into the +0x708 staging
// area, then submit the header and payload as one length-delimited command.
extern "C" __attribute__((section(".text.audio_reader_payload_handlers")))
void AudioReaderOpcode2CopySendPath() {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    const u32 sourceOffset = audio_read_little_u32(reader + 0x704);
    const u32 payloadLength = audio_read_little_u16(reader + 0x702);
    audio_copy_payload_impl(reader + 0x708, reader + sourceOffset,
                            payloadLength, reader);

    using SubmitCommand = u32 (*)(u8 *, u32);
    const SubmitCommand submit = *reinterpret_cast<SubmitCommand *>(reader + 0x6A4);
    (void)submit(reader + 0x700, payloadLength + 8);
}

// Opcode 6 submits the pending header and a fixed status response, then clears
// the reader completion flag. Both callback return values are ignored.
extern "C" __attribute__((section(".text.audio_reader_opcode6_path")))
void AudioReaderOpcode6DoubleSubmitPath() {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    using SubmitCommand = u32 (*)(u8 *, u32);
    const SubmitCommand submit = *reinterpret_cast<SubmitCommand *>(reader + 0x6A4);
    (void)submit(reader + 0x700, 8);
    (void)submit(reinterpret_cast<u8 *>(0x80183B10u), 8);
    *reinterpret_cast<volatile u32 *>(reader + 0x6BC) = 0;
}

// Prefix of the opcode-5 restore entry, ending before saved CR/LR/GPR loads.
extern "C" __attribute__((section(".text.audio_reader_restore_preamble_path")))
void AudioReaderRestorePreamblePath() {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    const u32 mode = *reinterpret_cast<volatile u32 *>(reader + 0x6CC);
    if (mode == 3)
        *reinterpret_cast<volatile u32 *>(0xCC003000u) = 0x1000u;
    *reinterpret_cast<volatile u32 *>(reader + 0x6BC) = 0;
    reinterpret_cast<void (*)()>(0x8007DECCu)();
    reinterpret_cast<void (*)()>(0x8007DF10u)();
}

// Opcode 8 serializes the reader completion word and saved offset into the
// fixed four-byte payload, then submits the 12-byte command.
extern "C" __attribute__((section(".text.audio_reader_opcode8_status_path")))
void AudioReaderOpcode8StatusPath() {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    *reinterpret_cast<volatile u32 *>(reader + 0x708) =
        *reinterpret_cast<volatile u32 *>(reader + 0x6BC);
    const u32 savedOffset = *reinterpret_cast<volatile u32 *>(reader + 0x6D4);
    reader[0x704] = static_cast<u8>(savedOffset);
    reader[0x705] = static_cast<u8>(savedOffset >> 8);
    reader[0x706] = static_cast<u8>(savedOffset >> 16);
    reader[0x707] = static_cast<u8>(savedOffset >> 24);
    reader[0x702] = 4;
    reader[0x703] = 0;
    using SubmitCommand = u32 (*)(u8 *, u32);
    const SubmitCommand submit = *reinterpret_cast<SubmitCommand *>(reader + 0x6A4);
    (void)submit(reader + 0x700, 12);
}

static void audio_write_little_u32(u8 *destination, u32 value) {
    destination[0] = static_cast<u8>(value);
    destination[1] = static_cast<u8>(value >> 8);
    destination[2] = static_cast<u8>(value >> 16);
    destination[3] = static_cast<u8>(value >> 24);
}

// Opcode 11 serializes four words from each linked record and caps traversal
// at 64 records.
extern "C" __attribute__((section(".text.audio_reader_opcode11_record_path")))
void AudioReaderOpcode11RecordPath() {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    u8 *output = reader + 0x70C;
    u32 recordCount = 0;
    u32 node = *reinterpret_cast<volatile u32 *>(0x800030C8u);
    while (node != 0 && recordCount < 64) {
        audio_write_little_u32(output, node);
        output += 4;
        audio_write_little_u32(output, *reinterpret_cast<volatile u32 *>(node));
        output += 4;
        audio_write_little_u32(output, *reinterpret_cast<volatile u32 *>(node + 0x14));
        output += 4;
        audio_write_little_u32(output, *reinterpret_cast<volatile u32 *>(node + 0x18));
        output += 4;
        node = *reinterpret_cast<volatile u32 *>(node + 4);
        ++recordCount;
    }
    audio_write_little_u32(reader + 0x708, recordCount);
    const u32 payloadLength = static_cast<u32>(output - (reader + 0x708));
    reader[0x702] = static_cast<u8>(payloadLength);
    reader[0x703] = static_cast<u8>(payloadLength >> 8);
    reader[0x704] = 0;
    reader[0x705] = 0;
    using SubmitCommand = u32 (*)(u8 *, u32);
    const SubmitCommand submit = *reinterpret_cast<SubmitCommand *>(reader + 0x6A4);
    (void)submit(reader + 0x700, payloadLength + 8);
}

// Opcode 12 serializes fixed record fields followed by two pointer lists.
// Top-level traversal is capped at 64 records; both sublists follow their
// original next-pointer fields until null.
extern "C" __attribute__((section(".text.audio_reader_opcode12_records_path")))
void AudioReaderOpcode12RecordsPath() {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    u8 *output = reader + 0x70C;
    u32 recordCount = 0;
    u32 node = *reinterpret_cast<volatile u32 *>(0x800000DCu);
    while (node != 0 && recordCount < 64) {
        audio_write_little_u32(output, node);
        output += 4;
        const u32 fields[] = {0x2C8, 0x2CC, 0x2D0, 0x2D4, 0x2D8, 0x2F0};
        for (u32 i = 0; i < 6; ++i) {
            audio_write_little_u32(output,
                *reinterpret_cast<volatile u32 *>(node + fields[i]));
            output += 4;
        }
        u8 *const firstCount = output;
        output += 4;
        u8 *const secondCount = output;
        output += 4;
        u32 firstNodes = *reinterpret_cast<volatile u32 *>(node + 0x2E8);
        u32 firstItems = 0;
        while (firstNodes != 0) {
            audio_write_little_u32(output, firstNodes);
            output += 4;
            ++firstItems;
            firstNodes = *reinterpret_cast<volatile u32 *>(firstNodes + 0x2E0);
        }
        audio_write_little_u32(firstCount, firstItems);
        u32 secondNodes = *reinterpret_cast<volatile u32 *>(node + 0x2F4);
        u32 secondItems = 0;
        while (secondNodes != 0) {
            audio_write_little_u32(output, secondNodes);
            output += 4;
            ++secondItems;
            secondNodes = *reinterpret_cast<volatile u32 *>(secondNodes + 0x10);
        }
        audio_write_little_u32(secondCount, secondItems);
        node = *reinterpret_cast<volatile u32 *>(node + 0x2FC);
        ++recordCount;
    }
    audio_write_little_u32(reader + 0x708, recordCount);
    const u32 payloadLength = static_cast<u32>(output - (reader + 0x708));
    reader[0x702] = static_cast<u8>(payloadLength);
    reader[0x703] = static_cast<u8>(payloadLength >> 8);
    using SubmitCommand = u32 (*)(u8 *, u32);
    const SubmitCommand submit = *reinterpret_cast<SubmitCommand *>(reader + 0x6A4);
    (void)submit(reader + 0x700, payloadLength + 8);
}

// Opcode 14 records the requested offset, disables the MSR bit changed by the
// original rlwinm mask, and stops audio/DSP activity before restore entry.
extern "C" __attribute__((section(".text.audio_reader_opcode14_stop_path")))
void AudioReaderOpcode14StopPath() {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    const u32 savedOffset = audio_read_little_u32(reader + 0x704);
    *reinterpret_cast<volatile u32 *>(reader + 0x370) = savedOffset;
    u32 msr;
    __asm__ volatile("mfmsr %0" : "=r"(msr));
    msr &= ~0x00008000u;
    __asm__ volatile("mtmsr %0" : : "r"(msr) : "memory");
    *reinterpret_cast<volatile u32 *>(0xCC003004u) = 0;
    *reinterpret_cast<volatile u16 *>(0xCC002002u) = 0;
}

// Restore the non-GPR execution state saved in the audio reader's OSContext.
// The explicit mtspr instructions preserve the GameCube-specific SPR mapping.
extern "C" __attribute__((section(".text.func_8007DECC")))
void func_8007DECC() {
    volatile u32 *const reader = reinterpret_cast<volatile u32 *>(0x801E4B20u);
    u32 value = reader[0x390 / 4];
    __asm__ volatile("mtspr 0x398, %0" : : "r"(value) : "memory");
    value = reader[0x388 / 4];
    __asm__ volatile("mtspr 0x3f1, %0" : : "r"(value) : "memory");
    value = reader[0x380 / 4];
    __asm__ volatile("mtspr 0x3f0, %0" : : "r"(value) : "memory");
    value = reader[0x450 / 4];
    __asm__ volatile("mtspr 0x3f5, %0" : : "r"(value) : "memory");
    value = reader[0x350 / 4];
    __asm__ volatile("mtctr %0" : : "r"(value) : "memory");
    value = reader[0x348 / 4];
    __asm__ volatile("mtxer %0" : : "r"(value) : "memory");
    value = reader[0x370 / 4];
    __asm__ volatile("mtspr 0x1a, %0" : : "r"(value) : "memory");
    value = reader[0x378 / 4];
    __asm__ volatile("mtspr 0x1b, %0" : : "r"(value) : "memory");
}

// Bounded low-level reconstruction of func_8007DF10's FPU/paired-single
// context restore. The caller-dependent object/global synchronization tail
// begins at 0x8007E08C and is outside this path candidate.
extern "C" __attribute__((naked, section(".text.audio_reader_float_restore_path")))
void AudioReaderFloatRestorePath() {
    __asm__ volatile(
        "mfmsr 5\n"
        "ori 5, 5, 0x900\n"
        "xori 5, 5, 0x900\n"
        "ori 5, 5, 0x2000\n"
        "mtmsr 5\n"
        "isync\n"
        "lfd 0, 0x200(31)\n"
        "mtfsf 0xff, 0\n"
        "mfspr 5, 0x398\n"
        "isync\n"
        "rlwinm. 5, 5, 3, 31, 31\n"
        "beq 1f\n"
        "li 5, 0\n"
        "mtspr 0x390, 5\n"
        "isync\n"
        ".long 0xE01F0248\n"
        ".long 0xE03F0250\n"
        ".long 0xE05F0258\n"
        ".long 0xE07F0260\n"
        ".long 0xE09F0268\n"
        ".long 0xE0BF0270\n"
        ".long 0xE0DF0278\n"
        ".long 0xE0FF0280\n"
        ".long 0xE11F0288\n"
        ".long 0xE13F0290\n"
        ".long 0xE15F0298\n"
        ".long 0xE17F02A0\n"
        ".long 0xE19F02A8\n"
        ".long 0xE1BF02B0\n"
        ".long 0xE1DF02B8\n"
        ".long 0xE1FF02C0\n"
        ".long 0xE21F02C8\n"
        ".long 0xE23F02D0\n"
        ".long 0xE25F02D8\n"
        ".long 0xE27F02E0\n"
        ".long 0xE29F02E8\n"
        ".long 0xE2BF02F0\n"
        ".long 0xE2DF02F8\n"
        ".long 0xE2FF0300\n"
        ".long 0xE31F0308\n"
        ".long 0xE33F0310\n"
        ".long 0xE35F0318\n"
        ".long 0xE37F0320\n"
        ".long 0xE39F0328\n"
        ".long 0xE3BF0330\n"
        ".long 0xE3DF0338\n"
        ".long 0xE3FF0340\n"
        "lwz 5, 0x208(31)\n"
        "mtspr 0x390, 5\n"
        "lwz 5, 0x210(31)\n"
        "mtspr 0x391, 5\n"
        "lwz 5, 0x218(31)\n"
        "mtspr 0x392, 5\n"
        "lwz 5, 0x220(31)\n"
        "mtspr 0x393, 5\n"
        "lwz 5, 0x228(31)\n"
        "mtspr 0x394, 5\n"
        "lwz 5, 0x230(31)\n"
        "mtspr 0x395, 5\n"
        "lwz 5, 0x238(31)\n"
        "mtspr 0x396, 5\n"
        "lwz 5, 0x240(31)\n"
        "mtspr 0x397, 5\n"
        "1:\n"
        "lfd 0, 0x100(31)\n"
        "lfd 1, 0x108(31)\n"
        "lfd 2, 0x110(31)\n"
        "lfd 3, 0x118(31)\n"
        "lfd 4, 0x120(31)\n"
        "lfd 5, 0x128(31)\n"
        "lfd 6, 0x130(31)\n"
        "lfd 7, 0x138(31)\n"
        "lfd 8, 0x140(31)\n"
        "lfd 9, 0x148(31)\n"
        "lfd 10, 0x150(31)\n"
        "lfd 11, 0x158(31)\n"
        "lfd 12, 0x160(31)\n"
        "lfd 13, 0x168(31)\n"
        "lfd 14, 0x170(31)\n"
        "lfd 15, 0x178(31)\n"
        "lfd 16, 0x180(31)\n"
        "lfd 17, 0x188(31)\n"
        "lfd 18, 0x190(31)\n"
        "lfd 19, 0x198(31)\n"
        "lfd 20, 0x1a0(31)\n"
        "lfd 21, 0x1a8(31)\n"
        "lfd 22, 0x1b0(31)\n"
        "lfd 23, 0x1b8(31)\n"
        "lfd 24, 0x1c0(31)\n"
        "lfd 25, 0x1c8(31)\n"
        "lfd 26, 0x1d0(31)\n"
        "lfd 27, 0x1d8(31)\n"
        "lfd 28, 0x1e0(31)\n"
        "lfd 29, 0x1e8(31)\n"
        "lfd 30, 0x1f0(31)\n"
        "lfd 31, 0x1f8(31)\n"
        "blr\n");
}

// The global synchronization/callback tail of func_8007DF10, entered at
// 0x8007E08C with r31 still holding the reader context.
extern "C" __attribute__((naked, section(".text.audio_reader_float_sync_tail_path")))
void AudioReaderFloatSyncTailPath() {
    __asm__ volatile(
        "lis 5, -32768\n"
        "lwz 3, 0xd4(5)\n"
        "lwz 30, 0xd8(5)\n"
        "cmpw 3, 30\n"
        "beq 1f\n"
        "mflr 29\n"
        ".long 0x4AFAE6F5\n"
        "cmpwi 30, 0\n"
        "beq 2f\n"
        "mr 3, 30\n"
        "lhz 30, 0x1a2(3)\n"
        "ori 4, 30, 1\n"
        "sth 4, 0x1a2(3)\n"
        ".long 0x4AFAE5B1\n"
        "sth 30, 0x1a2(3)\n"
        "2:\n"
        "mtlr 29\n"
        "1:\n"
        "blr\n");
}

// Saves scalar floating-point state and the HID2-gated paired-single state.
// The verifier models the Gekko psq_st instruction for Unicorn.
extern "C" __attribute__((naked, section(".text.audio_reader_float_context_save_path")))
void AudioReaderFloatContextSavePath() {
    __asm__ volatile(
        "mr 5, 3\n"
        "lhz 3, 0x1a2(5)\n"
        "ori 3, 3, 1\n"
        "sth 3, 0x1a2(5)\n"
        "stfd 0, 0x90(5)\n"
        "stfd 1, 0x98(5)\n"
        "stfd 2, 0xa0(5)\n"
        "stfd 3, 0xa8(5)\n"
        "stfd 4, 0xb0(5)\n"
        "stfd 5, 0xb8(5)\n"
        "stfd 6, 0xc0(5)\n"
        "stfd 7, 0xc8(5)\n"
        "stfd 8, 0xd0(5)\n"
        "stfd 9, 0xd8(5)\n"
        "stfd 10, 0xe0(5)\n"
        "stfd 11, 0xe8(5)\n"
        "stfd 12, 0xf0(5)\n"
        "stfd 13, 0xf8(5)\n"
        "stfd 14, 0x100(5)\n"
        "stfd 15, 0x108(5)\n"
        "stfd 16, 0x110(5)\n"
        "stfd 17, 0x118(5)\n"
        "stfd 18, 0x120(5)\n"
        "stfd 19, 0x128(5)\n"
        "stfd 20, 0x130(5)\n"
        "stfd 21, 0x138(5)\n"
        "stfd 22, 0x140(5)\n"
        "stfd 23, 0x148(5)\n"
        "stfd 24, 0x150(5)\n"
        "stfd 25, 0x158(5)\n"
        "stfd 26, 0x160(5)\n"
        "stfd 27, 0x168(5)\n"
        "stfd 28, 0x170(5)\n"
        "stfd 29, 0x178(5)\n"
        "stfd 30, 0x180(5)\n"
        "stfd 31, 0x188(5)\n"
        "mffs 0\n"
        "stfd 0, 0x190(5)\n"
        "lfd 0, 0x90(5)\n"
        "mfspr 3, 0x398\n"
        "isync\n"
        "rlwinm. 3, 3, 3, 31, 31\n"
        "beq 1f\n"
        ".long 0xF00501C8\n" ".long 0xF02501D0\n" ".long 0xF04501D8\n" ".long 0xF06501E0\n"
        ".long 0xF08501E8\n" ".long 0xF0A501F0\n" ".long 0xF0C501F8\n" ".long 0xF0E50200\n"
        ".long 0xF1050208\n" ".long 0xF1250210\n" ".long 0xF1450218\n" ".long 0xF1650220\n"
        ".long 0xF1850228\n" ".long 0xF1A50230\n" ".long 0xF1C50238\n" ".long 0xF1E50240\n"
        ".long 0xF2050248\n" ".long 0xF2250250\n" ".long 0xF2450258\n" ".long 0xF2650260\n"
        ".long 0xF2850268\n" ".long 0xF2A50270\n" ".long 0xF2C50278\n" ".long 0xF2E50280\n"
        ".long 0xF3050288\n" ".long 0xF3250290\n" ".long 0xF3450298\n" ".long 0xF36502A0\n"
        ".long 0xF38502A8\n" ".long 0xF3A502B0\n" ".long 0xF3C502B8\n" ".long 0xF3E502C0\n"
        "1:\n"
        "blr\n");
}

// Restores the saved object state. Gekko psq_l effects are modeled in the
// differential verifier; the following lfd sequence restores scalar FPRs.
extern "C" __attribute__((naked, section(".text.audio_reader_float_context_restore_path")))
void AudioReaderFloatContextRestorePath() {
    __asm__ volatile(
        "mr 4, 3\n"
        "lhz 5, 0x1a2(4)\n"
        "clrlwi. 5, 5, 31\n"
        "beq 1f\n"
        "lfd 0, 0x190(4)\n"
        "mtfsf 0xff, 0\n"
        "mfspr 5, 0x398\n"
        "isync\n"
        "rlwinm. 5, 5, 3, 31, 31\n"
        "beq 2f\n"
        ".long 0xE00401C8\n" ".long 0xE02401D0\n" ".long 0xE04401D8\n" ".long 0xE06401E0\n"
        ".long 0xE08401E8\n" ".long 0xE0A401F0\n" ".long 0xE0C401F8\n" ".long 0xE0E40200\n"
        ".long 0xE1040208\n" ".long 0xE1240210\n" ".long 0xE1440218\n" ".long 0xE1640220\n"
        ".long 0xE1840228\n" ".long 0xE1A40230\n" ".long 0xE1C40238\n" ".long 0xE1E40240\n"
        ".long 0xE2040248\n" ".long 0xE2240250\n" ".long 0xE2440258\n" ".long 0xE2640260\n"
        ".long 0xE2840268\n" ".long 0xE2A40270\n" ".long 0xE2C40278\n" ".long 0xE2E40280\n"
        ".long 0xE3040288\n" ".long 0xE3240290\n" ".long 0xE3440298\n" ".long 0xE36402A0\n"
        ".long 0xE38402A8\n" ".long 0xE3A402B0\n" ".long 0xE3C402B8\n" ".long 0xE3E402C0\n"
        "2:\n"
        "lfd 0, 0x90(4)\n" "lfd 1, 0x98(4)\n" "lfd 2, 0xa0(4)\n" "lfd 3, 0xa8(4)\n"
        "lfd 4, 0xb0(4)\n" "lfd 5, 0xb8(4)\n" "lfd 6, 0xc0(4)\n" "lfd 7, 0xc8(4)\n"
        "lfd 8, 0xd0(4)\n" "lfd 9, 0xd8(4)\n" "lfd 10, 0xe0(4)\n" "lfd 11, 0xe8(4)\n"
        "lfd 12, 0xf0(4)\n" "lfd 13, 0xf8(4)\n" "lfd 14, 0x100(4)\n" "lfd 15, 0x108(4)\n"
        "lfd 16, 0x110(4)\n" "lfd 17, 0x118(4)\n" "lfd 18, 0x120(4)\n" "lfd 19, 0x128(4)\n"
        "lfd 20, 0x130(4)\n" "lfd 21, 0x138(4)\n" "lfd 22, 0x140(4)\n" "lfd 23, 0x148(4)\n"
        "lfd 24, 0x150(4)\n" "lfd 25, 0x158(4)\n" "lfd 26, 0x160(4)\n" "lfd 27, 0x168(4)\n"
        "lfd 28, 0x170(4)\n" "lfd 29, 0x178(4)\n" "lfd 30, 0x180(4)\n" "lfd 31, 0x188(4)\n"
        "1:\n"
        "blr\n");
}

static bool audio_address_in_aram_window(u32 address) {
    return address >= 0xE0000000u && address <= 0xE0003FFFu;
}

// Opcode 3 copies staged data to an external destination, maintains both
// data-cache directions, then submits the fixed-size command header.
extern "C" __attribute__((section(".text.audio_reader_aram_cache_paths")))
void AudioReaderOpcode3CopyFlushPath() {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    const u32 destination = audio_read_little_u32(reader + 0x704);
    const u32 length = audio_read_little_u16(reader + 0x702);
    const u32 flags = *reinterpret_cast<volatile u32 *>(reader + 0x390);
    if ((flags & 0x10000000u) == 0 &&
        audio_address_in_aram_window(reinterpret_cast<u32>(reader + 0x708))) {
        *reinterpret_cast<u16 *>(reader + 0x702) = 0;
    } else {
        audio_copy_payload_impl(reinterpret_cast<u8 *>(destination), reader + 0x708,
                                length, reader);
        using RangeOperation = void (*)(const void *, u32);
        reinterpret_cast<RangeOperation>(0x80089D20u)(
            reinterpret_cast<const void *>(destination), length);
        reinterpret_cast<RangeOperation>(0x80089DD8u)(
            reinterpret_cast<const void *>(destination), length);
    }
    using SubmitCommand = void (*)(u8 *, u32);
    reinterpret_cast<SubmitCommand>(*reinterpret_cast<u32 *>(reader + 0x6A4))(
        reader + 0x700, 8);
}

// Opcode 4 caps the payload, copies an external source into staging, and
// includes the payload in the submitted command except for the ARAM fast path.
extern "C" __attribute__((section(".text.audio_reader_aram_cache_paths")))
void AudioReaderOpcode4CopySubmitPath() {
    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    u32 length = audio_read_little_u16(reader + 0x702);
    if (length > 0x8000u) {
        length = 0x8000u;
        *reinterpret_cast<u32 *>(reader + 0x702) =
            ((length & 0xFFu) << 24) | ((length & 0xFF00u) << 8);
    }
    const u32 source = audio_read_little_u32(reader + 0x704);
    const u32 flags = *reinterpret_cast<volatile u32 *>(reader + 0x390);
    bool skipCopy = false;
    if ((flags & 0x10000000u) == 0 && audio_address_in_aram_window(source)) {
        *reinterpret_cast<u16 *>(reader + 0x702) = 0;
        length = 0;
        skipCopy = true;
    }
    if (!skipCopy) {
        const u32 copied = audio_copy_payload_abi(
            reader + 0x708, reinterpret_cast<const u8 *>(source), length, reader);
        if (copied != 1) {
            for (u32 remaining = length; remaining != 0; --remaining)
                reader[0x708u + remaining - 1u] = 0xAAu;
        }
        if ((flags & 0x10000000u) != 0 && !audio_address_in_aram_window(source))
            reinterpret_cast<void (*)(const void *, u32)>(0x80089D20u)(
                reinterpret_cast<const void *>(source), length);
    }
    using SubmitCommand = u32 (*)(u8 *, u32);
    (void)reinterpret_cast<SubmitCommand>(*reinterpret_cast<u32 *>(reader + 0x6A4))(
        reader + 0x700, length + 8);
}

extern "C" u32 audio_copy_payload_impl(u8 *destination, const u8 *payload,
                                        u32 length, u8 *context) {
    *reinterpret_cast<volatile u32 *>(context + 0x6EC) = 1;
    const u32 dstAddress = reinterpret_cast<u32>(destination);
    const u32 srcAddress = reinterpret_cast<u32>(payload);
    if (((dstAddress | srcAddress | length) & 3u) == 0) {
        u32 copied = 0;
        do {
            *reinterpret_cast<volatile u32 *>(destination + copied) =
                *reinterpret_cast<const volatile u32 *>(payload + copied);
            copied += 4;
        } while (copied < length);
    } else {
        u32 copied = 0;
        do {
            destination[copied] = payload[copied];
            ++copied;
        } while (copied < length);
    }
    *reinterpret_cast<volatile u32 *>(context + 0x6EC) = 0;
    return 1;
}

extern "C" u32 audio_copy_failed_ctx(void *context) {
    *reinterpret_cast<volatile u32 *>(static_cast<u8 *>(context) + 0x6EC) = 0;
    return 0;
}

// OS exception callback used by the audio stream. `context` is a Dolphin
// OSContext; r3 is only forwarded to the secondary callback when the global
// exception mode requests it.
extern "C" __attribute__((section(".text.func_8007D1A8")))
void func_8007D1A8(u32 callbackArgument, u8 *context) {
    volatile u32 *const exceptionGate = reinterpret_cast<volatile u32 *>(0x80183A30u);
    if (*exceptionGate != 0)
        return;

    volatile u32 *const secondaryGate = reinterpret_cast<volatile u32 *>(0x80183CF0u);
    if (*secondaryGate != 0) {
        reinterpret_cast<void (*)(u32)>(0x80080674u)(*secondaryGate);
        return;
    }

    u8 *const reader = reinterpret_cast<u8 *>(0x801E4B20u);
    const u32 mode = *reinterpret_cast<volatile u32 *>(reader + 0x6CC);
    if (mode != 2 && mode != 3) {
        using ExceptionCallback = u32 (*)(u32);
        const ExceptionCallback callback =
            *reinterpret_cast<ExceptionCallback *>(reader + 0x69C);
        if (callback(mode) == 0)
            return;
    }

    *reinterpret_cast<volatile u32 *>(context + 0x19C) |= 0x400u;
    *reinterpret_cast<volatile u32 *>(reader + 0x6BC) = 1;

    u32 savedPc = *reinterpret_cast<volatile u32 *>(context + 0x198);
    if (savedPc >= 0x8008B060u && savedPc <= 0x8008B06Cu) {
        savedPc = 0x8008B060u;
        *reinterpret_cast<volatile u32 *>(context + 0x198) = savedPc;
    }

    const u32 instruction = *reinterpret_cast<volatile u32 *>(savedPc);
    if ((instruction & 0xFC1FFFFFu) == 0x7C0000A6u) {
        const u32 rotated = (instruction << 14) | (instruction >> 18);
        *reinterpret_cast<volatile u32 *>(reader + 0x6C4) = rotated & 0xF8u;
        *reinterpret_cast<volatile u32 *>(reader + 0x6C0) = savedPc;
    }
    (void)callbackArgument;
}

extern "C" void audio_encode_payload_ctx(void *context, const u8 *payload,
                                           u32 length) {
    u8 *const self = static_cast<u8 *>(context);
    audio_copy_payload_impl(self + 0x708, payload, length, self);

    u8 *const command = self + 0x700;
    command[0] = 0x0D;
    const u16 length16 = static_cast<u16>(length);
    command[2] = static_cast<u8>(length16);
    command[3] = static_cast<u8>(length16 >> 8);

    using SendCommand = void (*)(u8 *, u32);
    const SendCommand send = *reinterpret_cast<SendCommand *>(self + 0x6A4);
    send(command, length + 8u);
}

extern "C" void audio_encode_cstring_ctx(void *context, const u8 *text) {
    u32 length = 0;
    while (text[length] != 0)
        ++length;
    audio_encode_payload_ctx(context, text, length);
}

extern "C" __attribute__((naked, section(".text.func_8007DE68")))
void func_8007DE68() {
    __asm__ volatile(
        "mr 4, 3\n"
        "mr 3, 31\n"
        "b audio_encode_cstring_ctx\n");
}

extern "C" __attribute__((naked, section(".text.func_8007DE8C")))
void func_8007DE8C() {
    __asm__ volatile(
        "mr 6, 5\n"
        "mr 5, 4\n"
        "mr 4, 31\n"
        "mr 3, 31\n"
        "mr 4, 5\n"
        "mr 5, 6\n"
        "b audio_encode_payload_ctx\n");
}

// The context is held in r31 by the containing reader's internal ABI.
extern "C" __attribute__((naked, section(".text.func_8007D120")))
void func_8007D120() {
    __asm__ volatile(
        "mr 6, 31\n"
        "b audio_copy_payload_abi\n");
}

extern "C" __attribute__((naked, section(".text.func_8007D198")))
void func_8007D198() {
    __asm__ volatile(
        "mr 3, 31\n"
        "b audio_copy_failed_ctx\n");
}
