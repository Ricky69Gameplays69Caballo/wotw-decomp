#include <stdint.h>

// Save the five active frontend argument registers for the following widget
// callbacks (DOL 0x800BBEE4, 60 bytes).
extern "C" void func_800BBEE4(uint32_t first, uint32_t second, uint32_t third,
                             uint32_t fourth, uint32_t fifth) {
  *reinterpret_cast<volatile uint32_t *>(0x801F932Cu) = first;
  *reinterpret_cast<volatile uint32_t *>(0x801F9330u) = second;
  *reinterpret_cast<volatile uint32_t *>(0x801F9334u) = third;
  *reinterpret_cast<volatile uint32_t *>(0x801F933Cu) = fourth;
  *reinterpret_cast<volatile uint32_t *>(0x801F9338u) = fifth;
}
