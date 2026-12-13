#include "types.h"

extern "C" {
u32 func_800B1AA8(u32 size);
void func_800B1B50(void *cursor, const char *message);
u32 func_800B1BE0(void *outIndex, void *outKind, void *outputRecord,
                  const void *inputRecord, u32 flags);
void *memset(void *destination, int value, u32 size);

// Parse the selected renderer-object entry and build its deferred PSR record.
u32 func_800B1C78(void *cursor) {
    u8 *state = static_cast<u8 *>(cursor);
    u32 returnValue = reinterpret_cast<u32>(cursor);
    u32 entryIndex = *(volatile u32 *)(state + 0x0C);
    u8 *object = reinterpret_cast<u8 *>(*(volatile u32 *)(state + 0x10));
    u8 *entries = reinterpret_cast<u8 *>(*(volatile u32 *)(object + 0x20));
    u8 *entry = reinterpret_cast<u8 *>(*(volatile u32 *)(entries + entryIndex * 0x18));
    u8 *entrySlot = entries + entryIndex * 0x18;
    u32 flags = *(volatile u32 *)(state + 0x18);

    u8 *node = reinterpret_cast<u8 *>(*(volatile u32 *)(entrySlot + 4));
    if (node == 0) {
        u8 *commands = reinterpret_cast<u8 *>(*(volatile u32 *)(entry + 0x0C));
        u32 commandCount = 0;
        while (*(volatile u32 *)(commands + commandCount * 8) != 0xFFu)
            ++commandCount;

        u32 allocationSize = commandCount * 0x10u + 0x10u;
        node = reinterpret_cast<u8 *>(func_800B1AA8(allocationSize));
        if (node == 0)
            return 0;

        returnValue = reinterpret_cast<u32>(memset(node, 0, allocationSize));
        *(volatile u32 *)(entrySlot + 4) = reinterpret_cast<u32>(node);

        u8 *tail = reinterpret_cast<u8 *>(*(volatile u32 *)0x80188658);
        if (tail != 0)
            *(volatile u32 *)tail = reinterpret_cast<u32>(node);
        *(volatile u32 *)(node + 0) = 0;
        *(volatile u32 *)(node + 8) = commandCount;
        *(volatile u32 *)(node + 0x0C) = reinterpret_cast<u32>(node + 0x10);
        *(volatile u32 *)(node + 4) = reinterpret_cast<u32>(entrySlot);
        *(volatile u32 *)0x80188658 = reinterpret_cast<u32>(node);
    }

    u8 *outputRecords = reinterpret_cast<u8 *>(*(volatile u32 *)(node + 0x0C));
    u8 *commands = reinterpret_cast<u8 *>(*(volatile u32 *)(entry + 0x0C));
    u8 *inputRecords = reinterpret_cast<u8 *>(*(volatile u32 *)(entry + 8));

    for (u32 commandIndex = 0; ; commandIndex = (commandIndex + 1) & 0xFFu) {
        u32 command = *(volatile u32 *)(commands + commandIndex * 8);
        if (command == 0xFFu)
            break;

        u8 *output = outputRecords + commandIndex * 0x10;
        const u8 *input = inputRecords + commandIndex * 8;
        if (command == 0x0Bu && (flags & 2u) != 0) {
            u32 result = func_800B1BE0(state + 0x28, state + 0x30, output, input, flags);
            returnValue = result;
            *(volatile u32 *)(state + 0x2C) = result;
            if (result != 0 && *(volatile u32 *)(state + 0x30) == 4)
                continue;
            func_800B1B50(cursor, reinterpret_cast<const char *>(0x800F7A98));
            return 0;
        }
        if (command == 0x0Du && (flags & 4u) != 0) {
            u32 result = func_800B1BE0(state + 0x34, state + 0x3C, output, input, flags);
            returnValue = result;
            *(volatile u32 *)(state + 0x38) = result;
            if (*(volatile u32 *)(state + 0x3C) == 4)
                continue;
            func_800B1B50(cursor, reinterpret_cast<const char *>(0x800F7AC0));
            return 0;
        }
        if (command == 9u && (flags & 1u) != 0) {
            u32 result = func_800B1BE0(state + 0x1C, state + 0x24, output, input, flags);
            returnValue = result;
            *(volatile u32 *)(state + 0x20) = result;
            if (result != 0 && *(volatile u32 *)(state + 0x24) == 6)
                continue;
            func_800B1B50(cursor, reinterpret_cast<const char *>(0x800F7AE8));
            return 0;
        }
    }
    return returnValue;
}
}
