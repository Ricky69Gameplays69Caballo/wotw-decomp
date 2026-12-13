"""Build the standalone gameplay/environment ELF, separately from the engine bundle.

The combined original-source build defines WOTW_ENGINE_MODULE and resolves five
lighting symbols in engine_candidates.cpp. The older gameplay verifier uses its
own renderer service doubles, so it needs the standalone player definitions.
Never reuse the combined-build player object for that standalone verifier.
"""
import os
import subprocess
from ppc_harness import ROOT, load_default_tools


def build_player_verification():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, directory in (("ZIG_GLOBAL_CACHE_DIR", "player-verification-zig-global-cache"),
                           ("ZIG_LOCAL_CACHE_DIR", "player-verification-zig-local-cache")):
        path = ROOT / "build" / directory
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    objects = []
    for name in ("player_candidates", "environment_candidates", "environment_batch08_candidates"):
        source = ROOT / "research" / (name + ".cpp")
        if not source.exists():
            continue
        obj = out / (name + ".o")
        subprocess.run([
            str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
            "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
            "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
            "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
            "-c", str(source), "-o", str(obj),
        ], cwd=ROOT, env=env, check=True)
        objects.append(obj)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/player.ld"),
        *map(str, objects), "-o", str(out / "player_candidates.elf"),
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    build_player_verification()
