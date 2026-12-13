"""Render both native berserk startups at one fixed character/camera scale."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
from native_pc import validate_native_build


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--native-exe', type=Path, required=True)
    p.add_argument('--assets', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    native, _, sha = validate_native_build(args.native_exe)
    frames_path = args.output.parent / 'player-berserk-frames'
    frames_path.mkdir(parents=True, exist_ok=True)
    frames, bounds, hashes = [], {}, {}
    first = {}
    for i in range(40):
        sheet = Image.new('RGB',(740,520),(23,39,64))
        draw = ImageDraw.Draw(sheet)
        draw.text((160,7),'Tom',fill='white')
        draw.text((530,7),'Jerry',fill='white')
        for character in range(2):
            png = frames_path / f'{character}-{i:02d}.png'
            subprocess.run([str(native),'--export-player-berserk',str(args.assets),f'{character},{i*.05+1e-8:.17g}',str(png)],
                           check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            hashes[png.name] = hashlib.sha256(png.read_bytes()).hexdigest()
            with Image.open(png) as source:
                source = source.convert('RGB')
                if character not in first:
                    first[character] = source.copy()
                difference = ImageChops.difference(source,first[character])
                # Live HUD portraits/meters legitimately change outside the
                # actor crop; the dedicated HUD verifier checks that overlay.
                ImageDraw.Draw(difference).rectangle((76,528,639,610),fill=(0,0,0))
                changed = difference.getbbox()
                if changed:
                    previous = bounds.get(character,changed)
                    bounds[character] = (min(previous[0],changed[0]),min(previous[1],changed[1]),
                                         max(previous[2],changed[2]),max(previous[3],changed[3]))
                crop = source.crop((500,155,685,400)).resize((370,490),Image.Resampling.NEAREST)
                sheet.paste(crop,(character*370,30))
        frames.append(sheet)
    # One shared palette avoids remapping stationary kitchen colors per frame.
    atlas = Image.new('RGB',(740*8,520*5))
    for i,frame in enumerate(frames):
        atlas.paste(frame,((i%8)*740,(i//8)*520))
    palette = atlas.quantize(colors=256)
    quantized = [frame.quantize(palette=palette,dither=Image.Dither.NONE) for frame in frames]
    quantized[0].save(args.output,save_all=True,append_images=quantized[1:],duration=50,loop=0,disposal=1,optimize=True)
    selected = Image.new('RGB',(740*3,520))
    for n,i in enumerate((6,21,34)):
        selected.paste(frames[i],(n*740,0))
        ImageDraw.Draw(selected).text((n*740+330,7),f'{i*.05:.2f}s',fill='white')
    selected.save(args.output.with_suffix('.png'))
    if any(b[0]<500 or b[1]<155 or b[2]>685 or b[3]>400 for b in bounds.values()):
        raise AssertionError(f'Motion outside the preview region: {bounds}')
    with Image.open(args.output) as animated:
        if animated.n_frames!=40 or animated.size!=(740,520):raise AssertionError('Incomplete berserk GIF')
        reference=animated.convert('RGB')
        for index in range(animated.n_frames):
            animated.seek(index)
            difference=ImageChops.difference(reference,animated.convert('RGB'))
            mask=ImageDraw.Draw(difference)
            for character,box in bounds.items():
                mask.rectangle((character*370+(box[0]-500)*2,30+(box[1]-155)*2,
                                character*370+(box[2]-500)*2,30+(box[3]-155)*2),fill=(0,0,0))
            if difference.getbbox():raise AssertionError('Stationary room/header flicker in encoded GIF')
    report = {'status':'passed','executable_sha256':sha,'native_frames':80,'seconds':2,
              'frames_per_second':20,'same_character_scale':True,'changed_pixel_bounds':bounds,
              'unchanged_environment_outside_actor_and_hud_regions':True,
              'live_hud_excluded_region':[76,528,640,611],
              'encoded_gif_background_stable':True,'contact_sheet_seconds':[.3,1.05,1.7],
              'native_png_sha256':hashes,'gif_size':[740,520],
              'gif_sha256':hashlib.sha256(args.output.read_bytes()).hexdigest(),
              'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    args.output.with_name('player-berserk-preview-verification.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'Native berserk preview: {args.output}; 80 native frames; motion bounds {bounds}')


if __name__ == '__main__':
    main()
