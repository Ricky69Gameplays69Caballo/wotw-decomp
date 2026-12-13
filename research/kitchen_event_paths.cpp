#include <stdint.h>

// Advances the kitchen water-surface animation and reverses direction at
// either end of its eight-step sequence (DOL 0x8006EDB4-0x8006EE38).
extern "C" uint32_t ProcessKitchenWaterAnimationPath(void *event) {
  auto *state = static_cast<uint8_t *>(event);
  const uint8_t phase = static_cast<uint8_t>(state[0xD1] + 1u);
  state[0xD1] = phase;
  if (phase == 0) {
    *reinterpret_cast<uint16_t *>(state + 0xC8) = 8;
  } else if (phase == 0xF0) {
    *reinterpret_cast<uint16_t *>(state + 0xC8) = 7;
  }

  uint16_t frame = *reinterpret_cast<uint16_t *>(state + 0xC8);
  if (frame != 8) {
    uint32_t &reverse = *reinterpret_cast<uint32_t *>(state + 0xCC);
    if (reverse != 0) {
      frame = static_cast<uint16_t>(frame + 1u);
      *reinterpret_cast<uint16_t *>(state + 0xC8) = frame;
      if (frame == 8)
        reverse = 0;
    } else {
      frame = static_cast<uint16_t>(frame - 1u);
      *reinterpret_cast<uint16_t *>(state + 0xC8) = frame;
      if (frame == 0)
        reverse = 1;
    }
  }
  return 0x8006EE38;
}

// Advances the Kitchen effect phase and selects the 30-tick effect branch.
// The effect creation call at 0x8006F00C is outside this path.
extern "C" uint32_t ProcessKitchenPeriodicEffectGatePath(
    void *event, uint32_t exhaustedLoopResult) {
  auto *state = static_cast<uint8_t *>(event);
  uint8_t phase = static_cast<uint8_t>(state[0xD0] + 1u);
  *reinterpret_cast<uint16_t *>(state + 0xD8) = static_cast<uint16_t>(
      *reinterpret_cast<uint16_t *>(state + 0xD8) + 0x30u);
  if (phase == 0x3C)
    phase = static_cast<uint8_t>(exhaustedLoopResult);
  state[0xD0] = phase;
  return phase % 30 == 0 ? 0x8006F00C : 0x8006F040;
}
