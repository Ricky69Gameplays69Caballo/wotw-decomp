"""Check original music associations/block arithmetic and independent PCM decode.

Hardware lifecycle testing is zero gain only. No system audio settings change.
"""
import argparse
import hashlib
import json
import os
import re
import struct
import subprocess
import tempfile
import urllib.request
import zlib
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_LR, UC_PPC_REG_PC
from dol import Dol
from ppc_harness import PowerPCMachine
from native_pc import ROOT, validate_native_build
from export_game_audio import source_tables, inspect_header, hash_file, MUSIC, crc_file

COMMIT='7c520e8f9b078dfde2f84f1b5bcbad0c6c415806'
REFERENCE='https://raw.githubusercontent.com/vgmstream/vgmstream/'+COMMIT+'/src/coding/ngc_dsp_decoder.c'
REFERENCE_SHA='4b8f82b923b8619843414ce9aec606ec0ec84cd8439aa73e05f1e593d53c1624'


def run(executable,*args,expected=0):
    p=subprocess.run([str(executable),*map(str,args)],capture_output=True,text=True,
                     creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=90)
    if p.returncode!=expected:
        raise AssertionError(f'{args}: exit {p.returncode}, expected {expected}\n{p.stdout}\n{p.stderr}')
    return p.stdout


def build_oracle(zig):
    directory=ROOT/'build/research/audio'
    directory.mkdir(parents=True,exist_ok=True)
    source=directory/'ngc_dsp_decoder.c'
    if not source.exists():
        with urllib.request.urlopen(REFERENCE,timeout=30) as response:
            source.write_bytes(response.read())
    if hash_file(source)!=REFERENCE_SHA:
        raise AssertionError('Pinned independent DSP decoder source hash changed')
    full=source.read_text(encoding='utf-8')
    start=full.index('void decode_ngc_dsp(')
    at=full.index('{',start)
    depth=1
    end=at+1
    while depth:
        depth += (full[end]=='{')-(full[end]=='}')
        end+=1
    function=full[start:end]
    # The complete pinned original decode function is compiled unchanged.
    # The shim supplies memory/stream wrappers and signed-nibble/clamp helpers.
    shim=r'''
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <io.h>
#include <fcntl.h>
typedef int16_t sample_t;
struct STREAMFILE {std::vector<uint8_t> bytes;};
struct VGMSTREAMCHANNEL {int16_t adpcm_coef[16];int32_t adpcm_history1_16,adpcm_history2_16;long offset;STREAMFILE* streamfile;};
static void read_streamfile(uint8_t* dest,long offset,size_t size,STREAMFILE* source){std::memset(dest,0,size);if(offset>=0 && size_t(offset)<source->bytes.size()){std::memcpy(dest,source->bytes.data()+offset,std::min(size,source->bytes.size()-size_t(offset)));}}
static int get_low_nibble_signed(uint8_t v){int n=v&15;return n>=8?n-16:n;}
static int get_high_nibble_signed(uint8_t v){int n=v>>4;return n>=8?n-16:n;}
static int16_t clamp16(int32_t v){return int16_t(std::max(-32768,std::min(32767,v)));}
#define VGM_ASSERT_ONCE(condition,...) ((void)0)
'''
    host=r'''
int main(){_setmode(_fileno(stdin),_O_BINARY);_setmode(_fileno(stdout),_O_BINARY);
    for(;;){uint32_t h[4];size_t size=std::fread(h,1,sizeof(h),stdin);if(!size && std::feof(stdin)){return 0;}if(size!=sizeof(h) || h[0]>16384 || h[1]>28672){return 1;}
        VGMSTREAMCHANNEL channel={};STREAMFILE input;channel.streamfile=&input;channel.adpcm_history1_16=int32_t(h[2]);channel.adpcm_history2_16=int32_t(h[3]);
        if(std::fread(channel.adpcm_coef,1,32,stdin)!=32){return 2;}input.bytes.resize(h[0]);if(std::fread(input.bytes.data(),1,h[0],stdin)!=h[0]){return 3;}
        std::vector<sample_t> output(h[1]);for(unsigned at=0;at<h[1];at+=14){decode_ngc_dsp(&channel,output.data()+at,1,at,std::min(14U,h[1]-at));}
        int32_t tail[]={channel.adpcm_history1_16,channel.adpcm_history2_16};if(std::fwrite(output.data(),2,output.size(),stdout)!=output.size() || std::fwrite(tail,1,sizeof(tail),stdout)!=sizeof(tail) || std::fflush(stdout)){return 4;}
    }
}
'''
    cpp=directory/'dsp_oracle.cpp'
    cpp.write_text(shim+function+'\n'+host,encoding='utf-8')
    executable=directory/'dsp_oracle.exe'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(ROOT/'build/zig-global-cache'),
             ZIG_LOCAL_CACHE_DIR=str(directory/'oracle-cache'))
    subprocess.run([str(zig),'c++','-target','x86-windows-gnu','-O2','-std=c++11','-fwrapv',str(cpp),'-o',str(executable)],env=env,check=True)
    return executable,dict(url=REFERENCE,commit=COMMIT,source_sha256=REFERENCE_SHA,
                          function_sha256=hashlib.sha256(function.encode()).hexdigest())


def valid_bytes(block):
    # Literal translation of the bounded original 0x800C2244 body. When the
    # block is entirely zero the input DVD byte count remains the return value.
    for at in range(0x7ff8,0,-8):
        if block[at] and block[at+1]:
            return at+8
    return 0x8000


def original_checks(dol,assets):
    machine=PowerPCMachine(dol,{'select':(0x8007aee0,None),'block':(0x800c2244,'gpr')})
    cpu=machine.cpu
    # Execute original selection prefix, stopping immediately before sprintf.
    # File/driver operations are outside these source-association checks.
    cpu.mem_write(0x8007af44,bytes.fromhex('4e800020'))
    cpu.mem_write(0x801a5b44,struct.pack('>I',0x81000000))
    cpu.mem_write(0x81000518,struct.pack('>I',0x81100000))
    _,mapping,paths=source_tables()
    for context in range(-1,13):
        cpu.mem_write(0x811005bd,bytes([max(0,context)]))
        machine.call('select',0x81200000,int(context<0))
        pointer=cpu.reg_read(UC_PPC_REG_0+4)
        path=bytes(cpu.mem_read(pointer,40)).split(b'\0',1)[0].decode()
        if path!=paths[0 if context<0 else mapping[context]]:
            raise AssertionError('Original executed music context association differs')
    buffer=0x81300000
    cpu.mem_write(0x80204970+0xd0,struct.pack('>I',1))
    cpu.mem_write(0x80204970+0xbc,struct.pack('>I',buffer))
    cases=[]
    for name in MUSIC:
        raw=(assets/f'AUDMUSIC/HMFILES/{name}.gmb').read_bytes()
        offsets={0,(len(raw)//0x10000)*0x8000,len(raw)-0x8000}
        for at in offsets:
            cases.append(raw[at:at+0x8000])
    cases+=[bytes(0x8000)]
    for at in (8,16,0x3ff8,0x5fe0,0x7ff8):
        b=bytearray(0x8000);b[at:at+8]=b'\x17\x01abcdef';cases.append(bytes(b))
    for b in cases:
        cpu.mem_write(buffer,b)
        if machine.call('block',0x8000)!=valid_bytes(b):
            raise AssertionError('Original executed padded-block scan differs')
    # Check actual original split/alignment arithmetic with only platform
    # cache/transfer/allocation helper calls intercepted.
    transfers=[]
    machine.functions['split']=(0x800c1fe0,None);machine.symbols['split']=0x800c1fe0
    # DCFlushRange address is resolved directly from this DOL's original bl.
    instruction=struct.unpack('>I',dol.read(0x800c2038,4))[0]
    delta=instruction&0x03fffffc
    if delta&0x02000000:delta-=0x04000000
    flush=(0x800c2038+delta)&0xffffffff
    # ARQPostRequest is likewise original branch target at 0x800C207C.
    instruction=struct.unpack('>I',dol.read(0x800c207c,4))[0]
    delta=instruction&0x03fffffc
    if delta&0x02000000:delta-=0x04000000
    transfer=(0x800c207c+delta)&0xffffffff
    def skipped(uc,address,size,user):
        if address==transfer:
            transfers.append(tuple(uc.reg_read(UC_PPC_REG_0+n) for n in (7,8,9)))
        if address==0x800c0d88:
            uc.reg_write(UC_PPC_REG_0+3,0)
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    hooks=[cpu.hook_add(UC_HOOK_CODE,skipped,begin=address,end=address)
           for address in (flush,transfer,0x800c0de8,0x800c0d88)]
    for n in (0x5fe0,0x5ff0,0x7f60,0x7ff8,0x8000):
        cpu.mem_write(0x80204970+0xe4,struct.pack('>I',n))
        cpu.mem_write(0x80204970+0xd0,struct.pack('>I',1))
        cpu.mem_write(0x80204970+0xbc,struct.pack('>I',buffer))
        cpu.mem_write(0x80204970+0xc0,struct.pack('>I',buffer+0x8000))
        cpu.mem_write(0x80204970+0xc4,struct.pack('>I',0x81400000))
        cpu.mem_write(0x80204970+0xc8,struct.pack('>I',0x81408000))
        transfers.clear();machine.call('split')
        half=((n>>1)+31)&~31
        if len(transfers)!=2 or transfers[0][0]!=buffer or transfers[0][2]!=half or transfers[1][0]!=buffer+half or transfers[1][2]!=half:
            raise AssertionError(f'Original split differs: {n:x}, {transfers}')
    for hook in hooks:cpu.hook_del(hook)
    return dict(context_associations=14,padded_block_scans=len(cases),stereo_split_cases=5)


def period_cues(cues):
    for n in range(1,len(cues)+1):
        if len(cues)%n==0 and all(cues[i]==cues[i%n] for i in range(len(cues))):
            return cues[:n]
    raise AssertionError('Missing music period')


def exact_read(pipe,size):
    data=bytearray()
    while len(data)<size:
        part=pipe.read(size-len(data))
        if not part:raise AssertionError('Independent decoder ended unexpectedly')
        data.extend(part)
    return bytes(data)


def oracle_tracks(oracle,assets,report):
    p=subprocess.Popen([str(oracle)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                       creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    results=[]
    try:
        for track in report['tracks']:
            name=track['name'];header=(assets/f'AUDMUSIC/HMFILES/{name}.gmh').read_bytes()
            body=(assets/f'AUDMUSIC/HMFILES/{name}.gmb').read_bytes()
            if hashlib.sha256(header).hexdigest()!=track['header_sha256'] or hashlib.sha256(body).hexdigest()!=track['bank_sha256']:
                raise AssertionError(f'Original music source differs from export provenance: {name}')
            parsed=inspect_header(assets/f'AUDMUSIC/HMFILES/{name}.gmh',len(body))
            cues=period_cues(parsed['cues']);at=24+cues[0][0]*200+8
            coefficients=[struct.unpack_from('>16h',header,at+ch*96+28) for ch in range(2)]
            histories=[struct.unpack_from('>2h',header,at+ch*96+64) for ch in range(2)]
            path=ROOT/track['output'];samples=0;blocks=0;clamps=0
            if path.stat().st_size!=track['output_bytes'] or hash_file(path)!=track['output_sha256'] or crc_file(path)!=track['output_crc32']:
                raise AssertionError(f'Portable music differs from source-bound export report: {name}')
            pcm_crc=0
            with path.open('rb') as crc_source:
                crc_source.seek(48)
                for piece in iter(lambda:crc_source.read(1024*1024),b''):pcm_crc=zlib.crc32(piece,pcm_crc)
            with path.open('rb') as output:
                h=output.read(48)
                if h[:4]!=b'WGA1' or struct.unpack_from('>11I',h,4)[-1]!=pcm_crc:
                    raise AssertionError('Invalid exported PCM header')
                if struct.unpack_from('>4I',h,28)!=(len(header),zlib.crc32(header),len(body),zlib.crc32(body)):
                    raise AssertionError('Portable music original-container CRCs differ')
                if struct.unpack_from('>5I',h,8)!=(track['metadata']['rate'],2,track['metadata']['frames'],track['metadata']['loop_start'],track['metadata']['loop_end']):
                    raise AssertionError('Portable music metadata differs from export report')
                for cycle in range(2):
                    for stream,start,end in cues:
                        for offset in range(start,end,0x8000):
                            block=body[offset:offset+0x8000];valid=valid_bytes(block);size=valid//2;right=(size+31)&~31
                            frames=(size//8)*14+max(0,(size%8-1)*2)
                            channels=[]
                            for ch,data in enumerate((block[:size],block[right:right+size])):
                                request=struct.pack('<4I16h',len(data),frames,*(h&0xffffffff for h in histories[ch]),*coefficients[ch])
                                p.stdin.write(request+data);p.stdin.flush()
                                decoded=exact_read(p.stdout,frames*2+8)
                                channels.append(decoded[:-8]);histories[ch]=struct.unpack('<2i',decoded[-8:])
                                clamps+=sum(data[n]>>4>7 for n in range(0,len(data),8))
                            # Interleave independent mono reference output.
                            stereo=bytearray(frames*4)
                            stereo[0::4]=channels[0][0::2];stereo[1::4]=channels[0][1::2]
                            stereo[2::4]=channels[1][0::2];stereo[3::4]=channels[1][1::2]
                            if output.read(len(stereo))!=stereo:
                                raise AssertionError(f'Independent DSP PCM differs: {name}, cycle {cycle}, source block {offset:x}')
                            samples+=frames*2;blocks+=1
                    if not cycle and samples//2!=track['metadata']['loop_start']:
                        raise AssertionError('Portable intro boundary differs from original cue period')
                if output.read(1) or samples//2!=track['metadata']['frames'] or clamps!=track['metadata']['clamped_predictors']:
                    raise AssertionError('Portable music size or malformed-frame report differs')
            results.append(dict(track=name,stereo_blocks=blocks,pcm_samples=samples,clamped_predictors=clamps))
            print(f'Independent DSP PCM matched: {name}, {samples} samples',flush=True)
    finally:
        p.stdin.close();p.stdout.close();p.stderr.close();p.terminate();p.wait()
    return results


def fixture(root):
    dest=root/'AUDMUSIC/PC';dest.mkdir(parents=True)
    pcm=struct.pack('<10h',100,-100,200,-200,300,-300,400,-400,500,-500)
    wga=struct.pack('>4s11I',b'WGA1',48+len(pcm),48000,2,5,2,5,236,1,32768,2,zlib.crc32(pcm))+pcm
    index=struct.pack('>4s2I20sI13I13I',b'WGI1',144,13,bytes.fromhex(source_tables()[0].sha1),0,*([0]*13),*([zlib.crc32(wga)]*13))
    index+=struct.pack('>I',zlib.crc32(index))
    (dest/'music_00.wga').write_bytes(wga);(dest/'music_index.bin').write_bytes(index)
    return dest,index,wga


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--native-exe',type=Path);group.add_argument('--module-exe',type=Path)
    parser.add_argument('--zig',type=Path,required=True)
    args=parser.parse_args()
    if args.native_exe:
        native,_,executable_sha=validate_native_build(args.native_exe);kind='native_build';path=ROOT/'build/pc/game-audio-verification.json'
    else:
        native=args.module_exe.resolve(strict=True);executable_sha=hash_file(native);kind='isolated_module';path=ROOT/'build/research/audio/verification.json'
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text('{"status":"running"}\n',encoding='utf-8')
    report=json.loads((ROOT/'build/research/game-audio-export.json').read_text(encoding='utf-8'))
    if report['status']!='exported':raise AssertionError('Original music has not been exported')
    for source,expected in report['source_sha256'].items():
        if hash_file(ROOT/source)!=expected:raise AssertionError(f'Music export is stale: {source}')
    assets=ROOT/'game/assets/files';dol,_,_=source_tables();original=original_checks(dol,assets)
    index=(assets/'AUDMUSIC/PC/music_index.bin').read_bytes()
    if hash_file(assets/'AUDMUSIC/PC/music_index.bin')!=report['index_sha256'] or len(index)!=144 or zlib.crc32(index[:140])!=struct.unpack_from('>I',index,140)[0]:
        raise AssertionError('Portable music index differs from original-source export report')
    if struct.unpack_from('>I13I',index,32)!=(0,*source_tables()[1]) or tuple(struct.unpack_from('>13I',index,88))!=tuple(t['output_crc32'] for t in report['tracks']):
        raise AssertionError('Portable music index associations or file CRCs differ from original data')
    oracle,reference=build_oracle(args.zig.resolve(strict=True));samples=oracle_tracks(oracle,assets,report)
    text=run(native,'--game-audio-test',assets)
    match=re.search(r'Game audio checks passed: (\d+);',text)
    if not match or int(match[1])<25:raise AssertionError('Native offline audio checks did not complete')
    rejected=[]
    with tempfile.TemporaryDirectory(prefix='wotw-audio-') as temporary:
        root=Path(temporary);dest,index,wga=fixture(root)
        run(native,'--game-audio-test',root)
        for label,b in (('truncated index',index[:-1]),('index magic',b'NOPE'+index[4:]),('index CRC',index[:-1]+bytes([index[-1]^1]))):
            (dest/'music_index.bin').write_bytes(b);run(native,'--game-audio-test',root,expected=62);rejected.append(label)
        (dest/'music_index.bin').write_bytes(index)
        for offset,value,label in ((32,13,'invalid frontend track'),(36,13,'invalid arena track'),(12,0,'wrong source DOL')):
            bad=bytearray(index);struct.pack_into('>I',bad,offset,value);struct.pack_into('>I',bad,140,zlib.crc32(bad[:140]))
            (dest/'music_index.bin').write_bytes(bad);run(native,'--game-audio-test',root,expected=62);rejected.append(label)
        (dest/'music_index.bin').write_bytes(index)
        for label,b in (('truncated PCM',wga[:-1]),('PCM corruption',wga[:-1]+bytes([wga[-1]^1]))):
            (dest/'music_00.wga').write_bytes(b);run(native,'--game-audio-test',root,expected=62);rejected.append(label)
        (dest/'music_00.wga').write_bytes(wga)
        for offset,value,label in ((8,0,'zero sample rate'),(12,1,'wrong channel count'),(16,6,'wrong frame count'),(20,5,'empty loop'),(24,6,'loop exceeds PCM')):
            bad=bytearray(wga);struct.pack_into('>I',bad,offset,value)
            bound=bytearray(index);struct.pack_into('>I',bound,88,zlib.crc32(bad));struct.pack_into('>I',bound,140,zlib.crc32(bound[:140]))
            (dest/'music_00.wga').write_bytes(bad);(dest/'music_index.bin').write_bytes(bound)
            run(native,'--game-audio-test',root,expected=62);rejected.append(label)
        for arguments in (('--game-audio-test',),('--game-audio-test',assets,'extra'),('--game-audio-device-test',),('--decode-game-music',),('--decode-game-music','a','b','c','d')):
            run(native,*arguments,expected=25);rejected.append('CLI '+arguments[0])
    # Only zero-gain PCM is submitted during actual driver lifecycle coverage.
    device=run(native,'--game-audio-device-test',assets).strip()
    bridge=None
    sources=['port/game_audio.h','port/game_audio.cpp','tools/export_game_audio.py','tools/verify_game_audio.py']
    if kind=='native_build':
        image=ROOT/'build/research/audio/quick-music-routing.png'
        text=run(native,'--quick-music-routing-test',assets,image)
        matched=re.search(r'Quick Game music routing checks passed: (\d+);',text)
        if not matched or int(matched[1])<53 or not image.is_file():
            raise AssertionError('Zero-gain frontend/arena music routing did not complete')
        raw=image.read_bytes()
        if raw[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack_from('>2I',raw,16)!=(1280,656):
            raise AssertionError('Music bridge screenshot is invalid')
        bridge=dict(checks=int(matched[1]),output_sha256=hash_file(image),pcm_gain=0,
                    scope='Actual Quick Game menu/all13 arena transitions, pause/resume and return to selection; no audible playback')
        sources+=['port/frontend.cpp','port/core_host.cpp','port/quick_screen.cpp','port/kitchen_map.cpp']
        if validate_native_build(native)[2]!=executable_sha:
            raise AssertionError('Native executable changed during music verification')
    result=dict(status='passed',kind=kind,executable_sha256=executable_sha,original_ppc_checks=original,
                independent_reference=reference,decoded_tracks=samples,native_checks=int(match[1]),
                rejected_cases=rejected,silent_device_lifecycle=device,
                integrated_routing=bridge,
                export_report_sha256=hash_file(ROOT/'build/research/game-audio-export.json'),
                source_sha256={name:hash_file(ROOT/name) for name in sources},
                scope='All normal menu/arena music: executed original context choice, original padded-block scanner and stereo split arithmetic, every exported PCM sample compared with pinned unmodified vgmstream DSP function, deterministic portable loop/gain/pause/stop, source CRC bindings and zero-gain driver lifecycle. Windows stream is PC code. Island malformed source predictors use vgmstream clamp-to-7; exact console behavior for malformed frames, original mixer resampling/beat transitions/fades, effects, stings and commentary remain unclaimed.')
    path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(f'Game music verified: {sum(t["pcm_samples"] for t in samples)} independent samples, {match[1]} native checks; zero-gain hardware lifecycle only.')
    print(path)


if __name__=='__main__':main()
