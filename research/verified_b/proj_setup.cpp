// Projection setup (0x800B8524, func_800B8524): mode 0 = perspective (also keeps the inverse), 1 = orthographic-style
// projection scaled by the field value, 2 = rebuild from the last stored parameters. Builds the 4x4 projection at 0x801F7B4C,
// copies it, and publishes the GX projection parameter block at 0x80188850.
#include <stdint.h>
extern "C" {

int func_800B4B68(void);                         // widescreen / 16:9 output active
float func_800811DC(float x);                    // tanf
float func_800ACA90(float x);                    // angle conversion helper
void func_800B7B1C(float *m);                    // matrix identity
int func_800B6E08(void);                         // mirrored view
void func_800B7438(float *dst, const float *src);   // matrix copy
void func_800B75B4(float *out, const float *m);  // matrix inverse
void func_800BC040(void);                        // apply projection

#define K(addr) (*(float *)(addr))
#define gFov (*(float *)0x80188840u)
#define gNear (*(float *)0x80188844u)
#define gFar (*(float *)0x80188848u)
#define gAspectFlag (*(int32_t *)0x8018884Cu)
#define gProj ((float *)0x80188850u)
#define gProjType (*(int32_t *)0x80188850u)
#define gPerspective (*(int32_t *)0x801887F8u)
#define P ((float *)0x801F7B4Cu)

void func_800B8524(int mode, int aspectFlag, float near, float far, float fov) {
    float aspect, t, sx, sy, one, depth, a;

    if (mode != 2) {
        gFov = fov;
        gNear = near;
        gFar = far;
        gAspectFlag = aspectFlag;
    } else {
        fov = gFov;
        near = gNear;
        far = gFar;
        aspectFlag = gAspectFlag;
    }
    if (func_800B4B68()) aspect = aspectFlag ? K(0x800F805Cu) : K(0x800F8060u);
    else aspect = aspectFlag ? K(0x800F805Cu) : K(0x800F8064u);

    t = func_800811DC(K(0x800F8068u) / fov);
    t = func_800ACA90((t + t) * K(0x800F806Cu));
    one = K(0x800F8070u);
    sx = one / t;
    sy = one / (t / aspect);
    func_800B7B1C(P);
    gProjType = 0;
    depth = far - near;
    a = near / depth;
    if (mode == 1) {
        a = one / depth;
        gProjType = mode;
    }
    P[0] = sx;
    P[5] = sy;
    P[11] = K(0x800F8074u);
    P[14] = -a * far;
    P[15] = K(0x800F8078u);
    P[10] = -a;
    if (mode == 1) {
        float s = K(0x800F807Cu);
        if (func_800B4B68()) s = s * K(0x800F8080u);
        s = (K(0x800F8084u) / fov) * s;
        gPerspective = 0;
        P[5] = P[5] * s;
        P[0] = P[0] * s;
    } else {
        if (func_800B6E08() == 1) P[0] = -P[0];
        gPerspective = 1;
    }
    func_800B7438((float *)0x801F7BD0u, P);
    if (mode == 0) func_800B75B4((float *)0x801F7B8Cu, P);
    gProj[6] = P[14];
    gProj[1] = P[0];
    gProj[3] = P[5];
    gProj[4] = K(0x800F8078u);
    gProj[5] = P[10];
    gProj[2] = K(0x800F8078u);
    func_800BC040();
}
}
