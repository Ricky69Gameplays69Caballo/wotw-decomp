"""Build a separate test oracle from a pinned, unmodified Dolphin decoder.

GPL source and its test executable are cached under ignored tools/local. They
are not linked into the native port. Minimal dependency shims supply types and
byte swapping; the actual pixel decoder, lookup helpers and blend stay upstream.
"""
import hashlib
import subprocess
import urllib.request
from pathlib import Path

from ppc_harness import ROOT

REVISION = "2c54ee94c1bed2b958478e302307be4d056321a5"
UPSTREAM = "https://github.com/dolphin-emu/dolphin/tree/" + REVISION
FILES = {
    "TextureDecoder_Generic.cpp": "8f4630151f3c28f0408a1ce0351080fec50bd85f3b0503f08580a636650dac92",
    "TextureDecoder_Util.h": "49f30c4eaa4a2b59788dee9d1847b02b378e1a0dd5845ad918bb5bea1ada24a9",
    "LookUpTables.h": "b5167b2c5202a8641e5bbb10e232f5d0d3ef177e395d4c84f6e29aaef3cc26ea",
}


def build_oracle(zig):
    base = ROOT / "tools/local/texture-reference"
    source = base / "source"
    for name, expected in FILES.items():
        path = source / "VideoCommon" / name
        if not path.exists():
            url = f"https://raw.githubusercontent.com/dolphin-emu/dolphin/{REVISION}/Source/Core/VideoCommon/{name}"
            data = urllib.request.urlopen(url, timeout=30).read()
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError(f"Downloaded reference hash mismatch: {name}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Cached upstream reference was modified: {path}")
    shims = {
        "Common/CommonTypes.h": "#pragma once\n#include <cstdint>\n#include <cstring>\nusing u8=uint8_t; using u16=uint16_t; using u32=uint32_t;\n",
        "Common/CPUDetect.h": "#pragma once\n",
        "Common/Swap.h": "#pragma once\n#include <cstdint>\nnamespace Common { inline uint16_t swap16(uint16_t v) { return (v<<8)|(v>>8); } }\n",
        "VideoCommon/VideoConfig.h": "#pragma once\n",
        "VideoCommon/TextureDecoder.h": """#pragma once
#include "Common/CommonTypes.h"
enum class TextureFormat { I4=0,I8=1,IA4=2,IA8=3,RGB565=4,RGB5A3=5,RGBA8=6,C4=8,C8=9,C14X2=10,CMPR=14,XFB=15 };
enum class TLUTFormat { IA8=0,RGB565=1,RGB5A3=2 };
void TexDecoder_DecodeXFB(u8*, const u8*, int, int, int);
void _TexDecoder_DecodeImpl(u32*,const u8*,int,int,TextureFormat,const u8*,TLUTFormat);
""",
        "oracle_main.cpp": """#include <cstdio>
#include <cstdlib>
#include <vector>
#include <io.h>
#include <fcntl.h>
#include "VideoCommon/TextureDecoder.h"
void TexDecoder_DecodeXFB(u8*,const u8*,int,int,int) { std::abort(); }
int main() {
 _setmode(_fileno(stdin),_O_BINARY); _setmode(_fileno(stdout),_O_BINARY);
 u32 h[5];
 while (std::fread(h,1,sizeof(h),stdin)==sizeof(h)) {
  if (!h[0]||!h[1]||h[0]>1024||h[1]>1024||h[3]>8*1024*1024||h[4]>512) return 2;
  std::vector<u8> input(h[3]), palette(h[4]); std::vector<u32> output(h[0]*h[1]);
  if(std::fread(input.data(),1,input.size(),stdin)!=input.size()||std::fread(palette.data(),1,palette.size(),stdin)!=palette.size())return 3;
  // Existing requests default to RGB5A3. Optional upper bits select a TLUT
  // enum plus one for the level file's two independent IA8 GX objects.
  auto paletteFormat=static_cast<TLUTFormat>((h[2]>>16)?(h[2]>>16)-1:2);
  _TexDecoder_DecodeImpl(output.data(),input.data(),h[0],h[1],(TextureFormat)(h[2]&0xffff),palette.data(),paletteFormat);
  if(std::fwrite(output.data(),4,output.size(),stdout)!=output.size()||std::fflush(stdout))return 4;
 }
 return std::feof(stdin)?0:5;
}
""",
    }
    for name, data in shims.items():
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    executable = base / "texture_oracle.exe"
    command = [str(zig.resolve(strict=True)), "c++", "-target", "x86-windows-gnu", "-O2", "-std=c++17",
               "-I", str(source), str(source / "oracle_main.cpp"),
               str(source / "VideoCommon/TextureDecoder_Generic.cpp"), "-o", str(executable)]
    subprocess.run(command, check=True)
    return executable, {"repository": UPSTREAM, "revision": REVISION, "upstream_sha256": FILES,
                        "compile_command": command, "executable_sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
                        "scope": "Independent Dolphin generic decoder oracle, not linked into the native port"}
