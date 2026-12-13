// Dolphin PAD: ClampCircle (0x80098D84). Applies the dead zone (min) to a stick position and scales it back onto
// the circle of the given radius when it lies outside, using MSL's inline sqrtf (frsqrte plus three Newton steps).
#include <stdint.h>

static inline double frsqrte(double x) {
    double r;
    __asm__("frsqrte %0, %1" : "=f"(r) : "f"(x));
    return r;
}

static inline float msl_sqrtf(float x) {
    static const double _half = .5, _three = 3.0;
    if (x > 0.0f) {
        double guess = frsqrte((double)x);
        for (int i = 0; i < 3; i++) {
            double h = _half * guess;
            double gg = guess * guess;
            double t = gg * x;
            double d = _three - t;
            guess = h * d;
        }
        return (float)(x * guess);
    }
    return x;
}

extern "C" void func_80098D84(int8_t *px, int8_t *py, int8_t radius, int8_t min) {
    int x = *px, y = *py;
    if (-min < x && x < min)
        x = 0;
    else if (x > 0)
        x -= min;
    else
        x += min;
    if (-min < y && y < min)
        y = 0;
    else if (y > 0)
        y -= min;
    else
        y += min;
    int squared = x * x + y * y;
    if (radius * radius < squared) {
        int length = (int)msl_sqrtf((float)squared);
        x = (x * radius) / length;
        y = (y * radius) / length;
    }
    *px = (int8_t)x;
    *py = (int8_t)y;
}
