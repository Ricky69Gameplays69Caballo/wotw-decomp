// Double to text (0x80082F68, func_80082F68) into the static buffer at 0x801ED420: "Inf" / "-Inf" / "NaN" for
// non-finite values, otherwise prec fraction digits in fixed ('f') or exponent (any other fmt character, used as the
// exponent letter) notation. The integer part is produced with floor / fmod, the fraction digit by digit until the residue
// is within the growing error bound, then rounded (carry through 0x80082E44). trim strips trailing zeros and a bare point;
// a negative sign goes to *signp when given, else into the buffer.
#include <stdint.h>
extern "C" {

double func_80085E38(double x);               // floor
double func_80085FAC(double x, double y);     // fmod
int func_80082E44(char *s, int n);            // round the digit string at its last digit, 0 on carry out of the first
void func_80082EEC(int v, char *out, int base);   // itoa

#define BUF ((char *)0x801ED420u)
#define K(a) (*(const double *)(a))

char *func_80082F68(int prec, int fmt, int trim, char *signp, double v) {
    union { double d; uint32_t w[2]; } u;
    char *s;
    int n = 0, e, p = prec, last;
    int d;

    u.d = v;
    if (((u.w[0] >> 20) & 0x7FF) == 0x7FF) {
        if ((u.w[0] & 0xFFFFF) == 0 && u.w[1] == 0) {
            if ((u.w[0] >> 20) & 0x800) {
                *(uint32_t *)BUF = *(const uint32_t *)0x800F6DA8u;
                BUF[4] = *(const char *)0x800F6DACu;
            } else {
                *(uint32_t *)BUF = *(const uint32_t *)0x800F6DB0u;
            }
        } else {
            *(uint32_t *)BUF = *(const uint32_t *)0x800F6DB4u;
        }
        return BUF;
    }
    if (v < K(0x800F6DB8u)) {
        if (signp) {
            *signp = '-';
            s = BUF;
        } else {
            BUF[0] = '-';
            s = BUF + 1;
        }
        v = -v;
    } else {
        s = BUF;
    }
    if (v >= K(0x800F6DC0u)) {
        double ip = func_80085E38(v);
        int i, j;
        v = v - ip;
        while (n <= 0xA2) {
            int k = (int)func_80085FAC(ip, K(0x800F6DC8u));
            s[n++] = k + '0';
            ip = (ip - (double)k) / K(0x800F6DC8u);
            if (!(ip >= K(0x800F6DC0u))) break;
        }
        for (i = 0, j = n - 1; i < j; i++, j--) {
            char c = s[j];
            s[j] = s[i];
            s[i] = c;
        }
    }
    e = n;
    if (n == 0) {
        if (fmt == 'f') {
            s[0] = '0';
            n = 1;
        } else {
            if (v != K(0x800F6DB8u)) {
                v = v * K(0x800F6DC8u);
                if (v < K(0x800F6DC0u)) {
                    do {
                        v = v * K(0x800F6DC8u);
                        e--;
                    } while (v < K(0x800F6DC0u) && e > -0x3FD);
                }
                e--;
            }
            if (v >= K(0x800F6DC0u)) {
                p = prec + 1;
                v = v / K(0x800F6DC8u);
            }
        }
    }
    if (e < 0) last = p;
    else if (fmt != 'f') last = p + 1;
    else last = p + (e < 1 ? 1 : e);

    {
        double eps = K(0x800F6DD8u);
        for (;;) {
            v = v * K(0x800F6DC8u);
            d = (int)v;
            eps = eps * K(0x800F6DC8u);
            v = v - (double)d;
            if (n >= last || !(v >= eps) || !(v <= K(0x800F6DC0u) - eps)) break;
            s[n++] = d + '0';
        }
    }
    if (v >= K(0x800F6DE0u)) d++;
    s[n++] = d + '0';
    while (n <= last) s[n++] = '0';
    if (!func_80082E44(s, last + 1)) {
        s[0] = '1';
        last = last + 1;
        e++;
    }
    if (prec != 0) {
        int k = 1, j;
        if (fmt == 'f' && e > 0) k = e;
        for (j = last; j > k; j--) s[j] = s[j - 1];
        s[k] = '.';
    } else {
        last--;
    }
    if (trim) {
        while (last != 0 && s[last] == '0') last--;
        if (s[last] == '.') last--;
    }
    if (fmt != 'f') {
        s[++last] = fmt;
        if (e >= 0) {
            s[++last] = '+';
            if (e != 0) e--;
            if (e <= 9) s[++last] = '0';
        } else {
            s[++last] = '-';
            if (e > -10) s[++last] = '0';
            e = -e;
        }
        func_80082EEC(e, s + last + 1, 10);
    } else {
        s[last + 1] = 0;
    }
    return BUF;
}
}
