typedef unsigned int u32;

extern "C" void func_8001FD74(void *scene);
extern "C" void func_8001FE7C(void *scene, u32 player);
extern "C" void func_80020130(void *scene, u32 player);
extern "C" u32 func_80020978(void *scene, u32 player);
extern "C" void func_8001FB50(void *scene);
extern "C" void func_8001FC18(void *scene);

// 0x8001FACC: prepare the four player slots and stop at the first completed
// slot; if none completes, run both scene-wide fallback setup steps.
extern "C" u32 func_8001FACC(void *scene) {
    func_8001FD74(scene);
    for (u32 player = 0; player < 4; ++player) {
        func_8001FE7C(scene, player);
        func_80020130(scene, player);
        if (func_80020978(scene, player) == 4)
            return 4;
    }
    func_8001FB50(scene);
    func_8001FC18(scene);
    return 11;
}
