#include <stdint.h>

static uint16_t FrontendRecordMapValue(uint32_t valueBits,
                                       const uint8_t *tableRoot,
                                       uint32_t sentinel) {
  if (valueBits >= 0x80000000u) {
    if (valueBits <= 0xFFFFFC78u)
      return 0;
    const int64_t signedIndex = static_cast<int64_t>(valueBits) - 0x100000000LL;
    return *reinterpret_cast<const uint16_t *>(
        tableRoot + 0x710 + signedIndex * 2);
  }
  if (valueBits >= 60u)
    return static_cast<uint16_t>(sentinel - 0x9Cu);
  return *reinterpret_cast<const uint16_t *>(tableRoot + 0x710 + valueBits * 2);
}

// Computes the first three cached widget samples for frontend mode 0.
// The record's prior/current sample values are 32-bit fixed-point integers;
// the lookup table converts the supported range into cached halfwords.
// (DOL 0x800CEE18-0x800CEED0).
extern "C" uint32_t FrontendWidgetMode0BaseSamplesPath(
    void *record, const uint8_t *tableRoot, uint32_t sentinel) {
  auto *entry = static_cast<uint8_t *>(record);
  const uint32_t base = *reinterpret_cast<uint32_t *>(entry + 0x1C);
  const uint32_t offset = *reinterpret_cast<uint32_t *>(entry + 0x28);
  const uint32_t step = *reinterpret_cast<uint32_t *>(entry + 0x2C) - 30u;
  const uint32_t third = base + step;
  *reinterpret_cast<uint16_t *>(entry + 0x3E) =
      FrontendRecordMapValue(base + offset,
          tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x42) =
      FrontendRecordMapValue(base + offset,
          tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x46) =
      FrontendRecordMapValue(third, tableRoot, sentinel);
  return 0x800CEED0;
}

// Computes the next three cached samples in mode 0. The low record flag
// chooses whether the interpolation base at +0x1C participates in these
// values (DOL 0x800CEED0-0x800CF068).
extern "C" uint32_t FrontendWidgetMode0AdditionalSamplesPath(
    void *record, const uint8_t *tableRoot, uint32_t sentinel) {
  auto *entry = static_cast<uint8_t *>(record);
  const uint32_t flags = *reinterpret_cast<uint32_t *>(entry + 4);
  const uint32_t axis = *reinterpret_cast<uint32_t *>(entry + 0x0C);
  const uint32_t firstOffset = *reinterpret_cast<uint32_t *>(entry + 0x28);
  const uint32_t steppedOffset =
      *reinterpret_cast<uint32_t *>(entry + 0x2C) - 30u;
  uint32_t first = axis + firstOffset;
  uint32_t second = first;
  uint32_t third = axis + steppedOffset;
  if ((flags & 1u) == 0) {
    const uint32_t base = *reinterpret_cast<uint32_t *>(entry + 0x1C);
    first += base;
    second += base;
    third += base;
  }
  *reinterpret_cast<uint16_t *>(entry + 0x4A) =
      FrontendRecordMapValue(first, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x4E) =
      FrontendRecordMapValue(second, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x52) =
      FrontendRecordMapValue(third, tableRoot, sentinel);
  return 0x800CF068;
}

// Handles the flag-selected next sample triplet. Bit 1 set computes the three
// cached samples and joins at 0x800CF9A4; clear branches to 0x800CF130.
extern "C" uint32_t FrontendWidgetMode0FlaggedSamplesPath(
    void *record, const uint8_t *tableRoot, uint32_t sentinel) {
  auto *entry = static_cast<uint8_t *>(record);
  const uint32_t flags = *reinterpret_cast<uint32_t *>(entry + 4);
  if ((flags & 2u) != 0) {
    const uint32_t axis = *reinterpret_cast<uint32_t *>(entry + 0x10);
    const uint32_t offset = *reinterpret_cast<uint32_t *>(entry + 0x28);
    const uint32_t steppedOffset =
        *reinterpret_cast<uint32_t *>(entry + 0x2C) - 30u;
    *reinterpret_cast<uint16_t *>(entry + 0x56) =
        FrontendRecordMapValue(axis + offset, tableRoot, sentinel);
    *reinterpret_cast<uint16_t *>(entry + 0x5A) =
        FrontendRecordMapValue(axis + offset, tableRoot, sentinel);
    *reinterpret_cast<uint16_t *>(entry + 0x5E) =
        FrontendRecordMapValue(axis + steppedOffset, tableRoot, sentinel);
    return 0x800CF9A4;
  }
  return 0x800CF130;
}

// Handles the bit-1-clear sample triplet reached at 0x800CF130. This arm adds
// the record base at +0x1C before mapping the three cached halfwords.
extern "C" uint32_t FrontendWidgetMode0UnflaggedSamplesPath(
    void *record, const uint8_t *tableRoot, uint32_t sentinel) {
  auto *entry = static_cast<uint8_t *>(record);
  const uint32_t base = *reinterpret_cast<uint32_t *>(entry + 0x1C);
  const uint32_t axis = *reinterpret_cast<uint32_t *>(entry + 0x10);
  const uint32_t offset = *reinterpret_cast<uint32_t *>(entry + 0x28);
  const uint32_t steppedOffset =
      *reinterpret_cast<uint32_t *>(entry + 0x2C) - 30u;
  *reinterpret_cast<uint16_t *>(entry + 0x56) =
      FrontendRecordMapValue(base + axis + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x5A) =
      FrontendRecordMapValue(base + axis + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x5E) =
      FrontendRecordMapValue(base + axis + steppedOffset,
                             tableRoot, sentinel);
  return 0x800CF9A4;
}

// Computes the first cached triplet in the next frontend interpolation mode.
// Its X and Y origins come from separate record words at +0x20 and +0x24.
// (DOL 0x800CF204-0x800CF2CC).
extern "C" uint32_t FrontendWidgetMode1BaseSamplesPath(
    void *record, const uint8_t *tableRoot, uint32_t sentinel) {
  auto *entry = static_cast<uint8_t *>(record);
  const uint32_t base = *reinterpret_cast<uint32_t *>(entry + 0x1C);
  const uint32_t offset = *reinterpret_cast<uint32_t *>(entry + 0x28);
  const uint32_t x = *reinterpret_cast<uint32_t *>(entry + 0x20);
  const uint32_t y = *reinterpret_cast<uint32_t *>(entry + 0x24);
  const uint32_t steppedOffset =
      *reinterpret_cast<uint32_t *>(entry + 0x2C) - 30u;
  *reinterpret_cast<uint16_t *>(entry + 0x3E) =
      FrontendRecordMapValue(base + x + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x42) =
      FrontendRecordMapValue(base + y + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x46) =
      FrontendRecordMapValue(base + steppedOffset, tableRoot, sentinel);
  return 0x800CF2CC;
}

// Handles mode 1's bit-0-selected additional sample triplet. The clear arm
// reaches the alternate formulas at 0x800CF3A4 without writing here.
extern "C" uint32_t FrontendWidgetMode1FlaggedSamplesPath(
    void *record, const uint8_t *tableRoot, uint32_t sentinel) {
  auto *entry = static_cast<uint8_t *>(record);
  const uint32_t flags = *reinterpret_cast<uint32_t *>(entry + 4);
  if ((flags & 1u) == 0)
    return 0x800CF3A4;

  const uint32_t x = *reinterpret_cast<uint32_t *>(entry + 0x20);
  const uint32_t y = *reinterpret_cast<uint32_t *>(entry + 0x24);
  const uint32_t axis = *reinterpret_cast<uint32_t *>(entry + 0x0C);
  const uint32_t offset = *reinterpret_cast<uint32_t *>(entry + 0x28);
  const uint32_t steppedOffset =
      *reinterpret_cast<uint32_t *>(entry + 0x2C) - 30u;
  *reinterpret_cast<uint16_t *>(entry + 0x4A) =
      FrontendRecordMapValue(axis + x + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x4E) =
      FrontendRecordMapValue(axis + y + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x52) =
      FrontendRecordMapValue(axis + steppedOffset, tableRoot, sentinel);
  return 0x800CF484;
}

// Handles mode 1's clear-bit alternate triplet from 0x800CF3A4 to its join.
extern "C" uint32_t FrontendWidgetMode1UnflaggedSamplesPath(
    void *record, const uint8_t *tableRoot, uint32_t sentinel) {
  auto *entry = static_cast<uint8_t *>(record);
  const uint32_t base = *reinterpret_cast<uint32_t *>(entry + 0x1C);
  const uint32_t x = *reinterpret_cast<uint32_t *>(entry + 0x20);
  const uint32_t y = *reinterpret_cast<uint32_t *>(entry + 0x24);
  const uint32_t axis = *reinterpret_cast<uint32_t *>(entry + 0x0C);
  const uint32_t offset = *reinterpret_cast<uint32_t *>(entry + 0x28);
  const uint32_t steppedOffset =
      *reinterpret_cast<uint32_t *>(entry + 0x2C) - 30u;
  *reinterpret_cast<uint16_t *>(entry + 0x4A) =
      FrontendRecordMapValue(base + axis + x + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x4E) =
      FrontendRecordMapValue(base + axis + y + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x52) =
      FrontendRecordMapValue(base + axis + steppedOffset,
                             tableRoot, sentinel);
  return 0x800CF484;
}

// Handles mode 1's second flag-selected sample triplet. Bit 1 set uses the
// +0x10 axis directly; clear continues at the base-adjusted formulas.
extern "C" uint32_t FrontendWidgetMode1FlaggedFinalSamplesPath(
    void *record, const uint8_t *tableRoot, uint32_t sentinel) {
  auto *entry = static_cast<uint8_t *>(record);
  const uint32_t flags = *reinterpret_cast<uint32_t *>(entry + 4);
  if ((flags & 2u) == 0)
    return 0x800CF55C;

  const uint32_t x = *reinterpret_cast<uint32_t *>(entry + 0x20);
  const uint32_t y = *reinterpret_cast<uint32_t *>(entry + 0x24);
  const uint32_t axis = *reinterpret_cast<uint32_t *>(entry + 0x10);
  const uint32_t offset = *reinterpret_cast<uint32_t *>(entry + 0x28);
  const uint32_t steppedOffset =
      *reinterpret_cast<uint32_t *>(entry + 0x2C) - 30u;
  *reinterpret_cast<uint16_t *>(entry + 0x56) =
      FrontendRecordMapValue(axis + x + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x5A) =
      FrontendRecordMapValue(axis + y + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x5E) =
      FrontendRecordMapValue(axis + steppedOffset, tableRoot, sentinel);
  return 0x800CF9A4;
}

// Handles the second mode-1 sample triplet when flag bit 1 is clear.
extern "C" uint32_t FrontendWidgetMode1UnflaggedFinalSamplesPath(
    void *record, const uint8_t *tableRoot, uint32_t sentinel) {
  auto *entry = static_cast<uint8_t *>(record);
  const uint32_t base = *reinterpret_cast<uint32_t *>(entry + 0x1C);
  const uint32_t x = *reinterpret_cast<uint32_t *>(entry + 0x20);
  const uint32_t y = *reinterpret_cast<uint32_t *>(entry + 0x24);
  const uint32_t axis = *reinterpret_cast<uint32_t *>(entry + 0x10);
  const uint32_t offset = *reinterpret_cast<uint32_t *>(entry + 0x28);
  const uint32_t steppedOffset =
      *reinterpret_cast<uint32_t *>(entry + 0x2C) - 30u;
  *reinterpret_cast<uint16_t *>(entry + 0x56) =
      FrontendRecordMapValue(base + axis + x + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x5A) =
      FrontendRecordMapValue(base + axis + y + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x5E) =
      FrontendRecordMapValue(base + axis + steppedOffset,
                             tableRoot, sentinel);
  return 0x800CF9A4;
}

// Computes mode 3's four base samples and two flag-selected triplets using
// the mode-3 record origins and offsets. (DOL 0x800CF640-0x800CF9A4.)
extern "C" uint32_t FrontendWidgetMode3SamplesPath(
    void *record, const uint8_t *tableRoot, uint32_t sentinel) {
  auto *entry = static_cast<uint8_t *>(record);
  const uint32_t flags = *reinterpret_cast<uint32_t *>(entry + 4);
  const uint32_t base = *reinterpret_cast<uint32_t *>(entry + 0x1C);
  const uint32_t axis = *reinterpret_cast<uint32_t *>(entry + 0x0C);
  const uint32_t x = *reinterpret_cast<uint32_t *>(entry + 0x20);
  const uint32_t y = *reinterpret_cast<uint32_t *>(entry + 0x24);
  const uint32_t offset = *reinterpret_cast<uint32_t *>(entry + 0x28);
  const uint32_t stepOffset = *reinterpret_cast<uint32_t *>(entry + 0x2C);
  const uint32_t xStep = *reinterpret_cast<uint32_t *>(entry + 0x30);
  const uint32_t yStep = *reinterpret_cast<uint32_t *>(entry + 0x34);
  *reinterpret_cast<uint16_t *>(entry + 0x3E) =
      FrontendRecordMapValue(base + x + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x42) =
      FrontendRecordMapValue(base + y + offset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x56) =
      FrontendRecordMapValue(base + xStep + stepOffset, tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x5A) =
      FrontendRecordMapValue(base + yStep + stepOffset, tableRoot, sentinel);
  const uint32_t tripletBase = (flags & 1u) != 0 ? 0u : base;
  *reinterpret_cast<uint16_t *>(entry + 0x4A) =
      FrontendRecordMapValue(tripletBase + axis + x + offset,
                             tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x4E) =
      FrontendRecordMapValue(tripletBase + axis + y + offset,
                             tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x52) =
      FrontendRecordMapValue(tripletBase + axis + xStep + stepOffset,
                             tableRoot, sentinel);
  *reinterpret_cast<uint16_t *>(entry + 0x5E) =
      FrontendRecordMapValue(tripletBase + axis + yStep + stepOffset,
                             tableRoot, sentinel);
  return 0x800CF9A4;
}

// Commits a changed cached sample into the consumer record and computes its
// signed per-frame delta. The path also normalizes the callback's state bits.
// (DOL 0x800CF9A4-0x800CFA00).
extern "C" uint32_t FrontendWidgetCommitPendingSamplePath(
    void *record, void *destination, uint32_t hasPendingSample,
    uint32_t *capturedLocals) {
  auto *entry = static_cast<uint8_t *>(record);
  auto *output = static_cast<uint8_t *>(destination);
  uint32_t flags = *reinterpret_cast<uint32_t *>(entry + 4);
  flags = (flags & ~0x40000000u) | 0x80000000u;
  *reinterpret_cast<uint32_t *>(entry + 4) = flags;

  int32_t perFrameDelta = 0;
  uint32_t outgoingR7 = hasPendingSample;
  if (hasPendingSample != 0) {
    const int32_t previous = *reinterpret_cast<uint16_t *>(entry + 0x38);
    const int32_t current = *reinterpret_cast<uint16_t *>(entry + 0x3A);
    perFrameDelta = (current - previous) / 160;
    *reinterpret_cast<uint16_t *>(output + 0x19C) =
        static_cast<uint16_t>(previous);
    *reinterpret_cast<int16_t *>(output + 0x19E) =
        static_cast<int16_t>(perFrameDelta);
    outgoingR7 = *reinterpret_cast<uint32_t *>(output + 0x1C) | 0x200u;
    *reinterpret_cast<uint32_t *>(output + 0x1C) = outgoingR7;
  }
  capturedLocals[0] = 1;
  capturedLocals[1] = outgoingR7;
  return 0x800CFA00;
}

// Converts the nine cached sample pairs into consumer values and event bits.
// A clear snapshot flag bypasses all consumer writes (DOL 0x800CFA00-0x800CFCA0).
extern "C" uint32_t FrontendWidgetConvertSamplePairsPath(
    const void *record, void *destination, uint32_t hasSnapshot,
    uint32_t initialEventBits, uint32_t *capturedEventBits) {
  if (hasSnapshot != 0) {
    const auto *entry = static_cast<const uint8_t *>(record);
    auto *output = static_cast<uint8_t *>(destination);
    static const uint8_t currentOffsets[9] = {
        0x3C, 0x40, 0x48, 0x4C, 0x54, 0x58, 0x5C, 0x44, 0x50};
    static const uint8_t nextOffsets[9] = {
        0x3E, 0x42, 0x4A, 0x4E, 0x56, 0x5A, 0x5E, 0x46, 0x52};
    static const uint32_t valueBits[9] = {
        0x0001, 0x0002, 0x0010, 0x0020, 0x0200,
        0x0400, 0x1000, 0x0004, 0x0080};
    static const uint32_t deltaBits[9] = {
        0x0008, 0x0008, 0x0040, 0x0040, 0x0800,
        0x0800, 0x2000, 0x0008, 0x0100};

    for (uint32_t i = 0; i < 9; ++i) {
      const uint32_t current =
          *reinterpret_cast<const uint16_t *>(entry + currentOffsets[i]);
      const uint32_t next =
          *reinterpret_cast<const uint16_t *>(entry + nextOffsets[i]);
      const int32_t delta =
          (static_cast<int32_t>(next) - static_cast<int32_t>(current)) / 160;
      *reinterpret_cast<uint16_t *>(output + 0x14A + i * 4) =
          static_cast<uint16_t>(current);
      *reinterpret_cast<int16_t *>(output + 0x14C + i * 4) =
          static_cast<int16_t>(delta);
      if (current != 0)
        initialEventBits |= valueBits[i];
      if (delta != 0)
        initialEventBits |= deltaBits[i];
    }
    *reinterpret_cast<uint16_t *>(output + 0x144) =
        static_cast<uint16_t>(initialEventBits);
    *reinterpret_cast<uint32_t *>(output + 0x1C) |= 0x12u;
  }
  capturedEventBits[0] = initialEventBits;
  return 0x800CFCA0;
}

// Advances the callback-record cursor and follows the PPC counted-loop edge.
// A nonzero CTR returns to the per-record body; zero falls through. This
// models only the two-instruction edge, not the 64-record caller loop.
// (DOL 0x800CFCA0-0x800CFCA8).
extern "C" uint32_t FrontendWidgetRecordLoopBackEdgePath(
    uint32_t recordAddress, uint32_t countRegister,
    uint32_t *capturedRecordAddress, uint32_t *capturedCountRegister) {
  const uint32_t nextRecordAddress = recordAddress + 0x60u;
  const uint32_t nextCount = countRegister - 1u;
  capturedRecordAddress[0] = nextRecordAddress;
  capturedCountRegister[0] = nextCount;
  return nextCount != 0 ? 0x800CECDC : 0x800CFCA8;
}

// Moves the global stream-volume selector one step toward its target and
// records the two stereo volume writes made through the Dolphin AI API.
// (DOL 0x800CFCA8-0x800CFD10; call effects are represented by captured args.)
extern "C" uint32_t FrontendWidgetStreamVolumeRampPath(
    int32_t target, int32_t current, const uint8_t *volumeTable,
    uint32_t *capturedCalls) {
  uint32_t callCount = 0;
  bool changed = false;
  if (target > current) {
    current = static_cast<int32_t>(static_cast<uint32_t>(current) + 1u);
    changed = true;
  } else if (target < current) {
    current = static_cast<int32_t>(static_cast<uint32_t>(current) - 1u);
    changed = true;
  }
  capturedCalls[0] = static_cast<uint32_t>(current);
  if (changed) {
    const uint8_t volume = volumeTable[static_cast<uint32_t>(current) + 0xB8Cu];
    capturedCalls[1] = 2;
    capturedCalls[2] = volume;
    capturedCalls[3] = volume;
    callCount = 2;
  } else {
    capturedCalls[1] = 0;
    capturedCalls[2] = 0;
    capturedCalls[3] = 0;
  }
  return 0x800CFD10;
}

// Selects the per-record sample-processing continuation by its enabled flag
// and signed global mode. (DOL 0x800CEDF0 through the selected join.)
extern "C" uint32_t FrontendWidgetModeDispatchPath(
    uint32_t recordFlags, int32_t mode, uint32_t initialR6,
    uint32_t *capturedRegisters) {
  const uint32_t testedFlag = recordFlags & 0x40000000u;
  capturedRegisters[0] = testedFlag;
  if (testedFlag == 0) {
    capturedRegisters[1] = initialR6;
    return 0x800CF9C0;
  }
  capturedRegisters[1] = static_cast<uint32_t>(mode);
  if (mode == 3)
    return 0x800CF640;
  if (mode >= 3 || mode < 0)
    return 0x800CF9A4;
  if (mode == 0)
    return 0x800CEE18;
  return 0x800CF204;
}

// Initializes per-record work flags and skips inactive slots in the 64-entry
// callback table. (DOL 0x800CECDC-0x800CECF0.)
extern "C" uint32_t FrontendWidgetRecordActiveGatePath(
    uint32_t recordAddress, uint32_t activePointer, uint32_t counter,
    uint32_t *capturedRegisters) {
  capturedRegisters[0] = recordAddress;
  capturedRegisters[1] = activePointer;
  capturedRegisters[2] = 0;
  capturedRegisters[3] = 0;
  capturedRegisters[4] = counter;
  return activePointer == 0 ? 0x800CFCA0 : 0x800CECF0;
}

// Builds the stack frame and initial register state for the 64-slot callback
// loop. Store effects are returned as address/value pairs for differential
// checking. (DOL 0x800CECA8-0x800CECDC.)
extern "C" uint32_t FrontendWidgetLoopEntryPath(
    uint32_t stackPointer, uint32_t linkRegister, uint32_t savedR31,
    uint32_t *capturedState) {
  const uint32_t newStack = stackPointer - 0xC0u;
  capturedState[0] = newStack;
  capturedState[1] = 0x66666667u;
  capturedState[2] = 0x00010000u;
  capturedState[3] = 0x80243580u;
  capturedState[4] = 0x8018E3D0u;
  capturedState[5] = 64;
  capturedState[6] = stackPointer + 4u;
  capturedState[7] = linkRegister;
  capturedState[8] = newStack + 0xBCu;
  capturedState[9] = savedR31;
  return 0x800CECDC;
}

// Composes the complete counted loop for the all-inactive case: all 64 slot
// pointers are null, so each iteration takes the skip edge before the common
// post-loop volume ramp. (DOL path 0x800CECA8-0x800CFD24.)
extern "C" uint32_t FrontendWidgetAllInactive64SlotPath(
    const void *recordTable, int32_t target, int32_t current,
    const uint8_t *streamTable, uint32_t *capturedEffects) {
  const auto *cursor = static_cast<const uint8_t *>(recordTable);
  for (uint32_t i = 0; i < 64; ++i, cursor += 0x60) {
    if (*reinterpret_cast<const uint32_t *>(cursor) != 0)
      return 0x800CECF0;
  }
  bool changed = false;
  if (target > current) {
    current = static_cast<int32_t>(static_cast<uint32_t>(current) + 1u);
    changed = true;
  } else if (target < current) {
    current = static_cast<int32_t>(static_cast<uint32_t>(current) - 1u);
    changed = true;
  }
  capturedEffects[0] = static_cast<uint32_t>(current);
  capturedEffects[1] = changed ? 2u : 0u;
  const uint8_t volume = changed
      ? streamTable[static_cast<uint32_t>(current) + 0xB8Cu] : 0;
  capturedEffects[2] = volume;
  capturedEffects[3] = volume;
  return 0x800CFD24;
}

// Updates one frontend callback record's pending flags and cached values.
// The enclosing 64-record loop and following mode dispatch are outside this
// path (DOL 0x800CECDC-0x800CEDEC).
extern "C" uint32_t FrontendWidgetRecordStatePath(
    void *record, const uint8_t *tableRoot, uint32_t sentinel,
    uint32_t *capturedFlags) {
  auto *entry = static_cast<uint8_t *>(record);
  uint32_t &flags = *reinterpret_cast<uint32_t *>(entry + 4);
  uint32_t pending = 0;
  uint32_t snapshot = 0;

  if ((flags & 0x20000000u) != 0) {
    *reinterpret_cast<uint16_t *>(entry + 0x38) =
        *reinterpret_cast<uint16_t *>(entry + 0x3A);
    pending = 1;
    flags &= ~0x20000000u;
  }
  if ((flags & 0x10000000u) != 0) {
    if ((flags & 4u) != 0) {
      *reinterpret_cast<uint16_t *>(entry + 0x3A) = 0;
    } else {
      const int32_t value = *reinterpret_cast<int32_t *>(entry + 8);
      uint16_t mapped = 0;
      if (value > -904) {
        mapped = value >= 60
                     ? static_cast<uint16_t>(sentinel - 0x9Cu)
                     : *reinterpret_cast<const uint16_t *>(
                           tableRoot + 0x710 + value * 2);
      }
      *reinterpret_cast<uint16_t *>(entry + 0x3A) = mapped;
    }
    pending = 1;
    flags = (flags & ~0x10000000u) | 0x20000000u;
  }
  if ((flags & 0x80000000u) != 0) {
    for (uint32_t i = 0; i < 9; ++i)
      *reinterpret_cast<uint16_t *>(entry + 0x3C + i * 4) =
          *reinterpret_cast<uint16_t *>(entry + 0x3E + i * 4);
    snapshot = 1;
    flags &= ~0x80000000u;
  }
  capturedFlags[0] = pending;
  capturedFlags[1] = snapshot;
  return 0x800CEDEC;
}

// Composes the checked per-record paths for one active mode-0 callback among
// 63 inactive slots, including the complete loop and post-loop ramp. It is
// intentionally scoped to one active mode-0 record.
extern "C" uint32_t FrontendWidgetOneMode0ActiveRecordPath(
    void *recordTable, const uint8_t *lookupTable, int32_t mode,
    uint32_t sentinel, int32_t volumeTarget, int32_t volumeCurrent,
    const uint8_t *streamTable, uint32_t *capturedEffects) {
  auto *cursor = static_cast<uint8_t *>(recordTable);
  for (uint32_t i = 0; i < 64; ++i, cursor += 0x60) {
    if (*reinterpret_cast<uint32_t *>(cursor) == 0)
      continue;
    uint32_t state[2] = {};
    FrontendWidgetRecordStatePath(cursor, lookupTable, sentinel, state);
    const uint32_t flags = *reinterpret_cast<uint32_t *>(cursor + 4);
    uint32_t dispatch[2] = {};
    const uint32_t route = FrontendWidgetModeDispatchPath(
        flags, mode, 0, dispatch);
    if (route == 0x800CEE18) {
      FrontendWidgetMode0BaseSamplesPath(cursor, lookupTable, sentinel);
      FrontendWidgetMode0AdditionalSamplesPath(cursor, lookupTable, sentinel);
      if (FrontendWidgetMode0FlaggedSamplesPath(
              cursor, lookupTable, sentinel) == 0x800CF130)
        FrontendWidgetMode0UnflaggedSamplesPath(cursor, lookupTable, sentinel);
      auto *destination = *reinterpret_cast<void **>(cursor);
      uint32_t locals[2] = {};
      FrontendWidgetCommitPendingSamplePath(
          cursor, destination, state[0], locals);
      uint32_t eventBits = 0;
      FrontendWidgetConvertSamplePairsPath(
          cursor, destination, 1, 0, &eventBits);
    } else {
      return 0x800CEDEC;
    }
  }
  uint32_t ramp[4] = {};
  FrontendWidgetStreamVolumeRampPath(
      volumeTarget, volumeCurrent, streamTable, ramp);
  for (uint32_t i = 0; i < 4; ++i)
    capturedEffects[i] = ramp[i];
  return 0x800CFD24;
}

// Composes the checked per-record paths for one active mode-1 callback among
// 63 inactive slots, including both mode-1 flag-selected sample branches.
extern "C" uint32_t FrontendWidgetOneMode1ActiveRecordPath(
    void *recordTable, const uint8_t *lookupTable, int32_t mode,
    uint32_t sentinel, int32_t volumeTarget, int32_t volumeCurrent,
    const uint8_t *streamTable, uint32_t *capturedEffects) {
  auto *cursor = static_cast<uint8_t *>(recordTable);
  for (uint32_t i = 0; i < 64; ++i, cursor += 0x60) {
    if (*reinterpret_cast<uint32_t *>(cursor) == 0)
      continue;
    uint32_t state[2] = {};
    FrontendWidgetRecordStatePath(cursor, lookupTable, sentinel, state);
    const uint32_t flags = *reinterpret_cast<uint32_t *>(cursor + 4);
    uint32_t dispatch[2] = {};
    const uint32_t route = FrontendWidgetModeDispatchPath(
        flags, mode, 0, dispatch);
    if (route == 0x800CF204) {
      FrontendWidgetMode1BaseSamplesPath(cursor, lookupTable, sentinel);
      if (FrontendWidgetMode1FlaggedSamplesPath(
              cursor, lookupTable, sentinel) == 0x800CF3A4)
        FrontendWidgetMode1UnflaggedSamplesPath(cursor, lookupTable, sentinel);
      if (FrontendWidgetMode1FlaggedFinalSamplesPath(
              cursor, lookupTable, sentinel) == 0x800CF55C)
        FrontendWidgetMode1UnflaggedFinalSamplesPath(
            cursor, lookupTable, sentinel);
      auto *destination = *reinterpret_cast<void **>(cursor);
      uint32_t locals[2] = {};
      FrontendWidgetCommitPendingSamplePath(
          cursor, destination, state[0], locals);
      uint32_t eventBits = 0;
      FrontendWidgetConvertSamplePairsPath(
          cursor, destination, 1, 0, &eventBits);
    } else {
      return 0x800CEDEC;
    }
  }
  uint32_t ramp[4] = {};
  FrontendWidgetStreamVolumeRampPath(
      volumeTarget, volumeCurrent, streamTable, ramp);
  for (uint32_t i = 0; i < 4; ++i)
    capturedEffects[i] = ramp[i];
  return 0x800CFD24;
}

// Composes one active mode-3 record among 63 inactive slots, including its
// mode-specific event bit and the shared loop tail/volume ramp.
extern "C" uint32_t FrontendWidgetOneMode3ActiveRecordPath(
    void *recordTable, const uint8_t *lookupTable, int32_t mode,
    uint32_t sentinel, int32_t volumeTarget, int32_t volumeCurrent,
    const uint8_t *streamTable, uint32_t *capturedEffects) {
  auto *cursor = static_cast<uint8_t *>(recordTable);
  for (uint32_t i = 0; i < 64; ++i, cursor += 0x60) {
    if (*reinterpret_cast<uint32_t *>(cursor) == 0)
      continue;
    uint32_t state[2] = {};
    FrontendWidgetRecordStatePath(cursor, lookupTable, sentinel, state);
    const uint32_t flags = *reinterpret_cast<uint32_t *>(cursor + 4);
    uint32_t dispatch[2] = {};
    const uint32_t route = FrontendWidgetModeDispatchPath(
        flags, mode, 0, dispatch);
    if (route == 0x800CF640) {
      FrontendWidgetMode3SamplesPath(cursor, lookupTable, sentinel);
      auto *destination = *reinterpret_cast<void **>(cursor);
      uint32_t locals[2] = {};
      FrontendWidgetCommitPendingSamplePath(
          cursor, destination, state[0], locals);
      uint32_t eventBits = 0x4000u;
      FrontendWidgetConvertSamplePairsPath(
          cursor, destination, 1, eventBits, &eventBits);
    } else {
      return 0x800CEDEC;
    }
  }
  uint32_t ramp[4] = {};
  FrontendWidgetStreamVolumeRampPath(
      volumeTarget, volumeCurrent, streamTable, ramp);
  for (uint32_t i = 0; i < 4; ++i)
    capturedEffects[i] = ramp[i];
  return 0x800CFD24;
}
