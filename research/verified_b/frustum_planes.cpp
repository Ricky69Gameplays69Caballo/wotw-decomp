// Frustum plane extraction (0x800BC22C, func_800BC22C): the six clip planes of a row-major 4x4 matrix, plane k = column 3 +/-
// column 0..2 (left, right, bottom, top, near, far order of the original), optionally normalised (0x800BC160) afterwards.
#include <stdint.h>
extern "C" {

void func_800BC160(float *plane);       // normalise plane

void func_800BC22C(float *out, const float *m, int normalize) {
    int j;
    for (j = 0; j < 4; j++) out[0 + j] = m[j * 4 + 3] + m[j * 4 + 0];
    for (j = 0; j < 4; j++) out[4 + j] = m[j * 4 + 3] - m[j * 4 + 0];
    for (j = 0; j < 4; j++) out[8 + j] = m[j * 4 + 3] - m[j * 4 + 1];
    for (j = 0; j < 4; j++) out[12 + j] = m[j * 4 + 3] + m[j * 4 + 1];
    for (j = 0; j < 4; j++) out[16 + j] = m[j * 4 + 3] + m[j * 4 + 2];
    for (j = 0; j < 4; j++) out[20 + j] = m[j * 4 + 3] - m[j * 4 + 2];
    if (normalize) {
        float *p = out;
        do {
            func_800BC160(p);
            p += 4;
        } while (p <= out + 20);
    }
}
}
