// COL_DoesSphereIntersectPlane (0x80006124, full 0x114 bytes including the epilogue the inventory size missed):
// sphere +4 radius, +8 centre; triangle starts with its plane (a, b, c, d). Rejects when the centre is farther
// than the radius from the plane, otherwise tests the closest point on the triangle (0x80004E78) against r^2.
#include <stdint.h>

struct Vec3 {
    float x, y, z;
};
struct Sphere {
    uint32_t pad;
    float radius;
    Vec3 centre;
};
struct Plane {
    float a, b, c, d;
};

extern "C" {
void func_80004E78(void *tri, Vec3 *point, Vec3 *out);

uint32_t func_80006124(Sphere *sphere, Plane *tri) {
    Plane p = *tri;
    uint32_t hit = 0;
    float dist = p.c * sphere->centre.z + (p.a * sphere->centre.x + p.b * sphere->centre.y) + p.d;
    float r = sphere->radius;
    if (dist < *(volatile float *)0x800EEC98u) {
        if (!(-dist <= r))
            return hit;
    } else if (!(dist <= r)) {
        return hit;
    }
    Vec3 closest;
    func_80004E78(tri, &sphere->centre, &closest);
    float dy = closest.y - sphere->centre.y;
    float dx = closest.x - sphere->centre.x;
    float dz = closest.z - sphere->centre.z;
    float sq = dz * dz + (dx * dx + dy * dy);
    if (sq < sphere->radius * sphere->radius)
        hit = 1;
    return hit;
}
}
