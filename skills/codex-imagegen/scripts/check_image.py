"""Check expected still images inside the current workspace using ffmpeg."""
import argparse
import subprocess
import sys
from pathlib import Path


def decode(path):
    codec = {'.png': 'png', '.webp': 'webp', '.jpg': 'mjpeg', '.jpeg': 'mjpeg'}.get(path.suffix.lower())
    if not codec:
        raise ValueError('expected PNG, JPEG or WebP')
    # Force the expected decoder and a single file input. Never interpret a path as a playlist.
    with path.open('rb') as image:
        result = subprocess.run(
            ['ffmpeg', '-v', 'error', '-xerror', '-f', 'image2pipe', '-c:v', codec, '-i', 'pipe:0',
             '-frames:v', '1', '-pix_fmt', 'rgba', '-c:v', 'pam', '-f', 'image2pipe', 'pipe:1'],
            stdin=image, capture_output=True)
    if result.returncode or not result.stdout:
        raise ValueError(result.stderr.decode(errors='replace').strip() or 'no decoded frame')
    header, _, pixels = result.stdout.partition(b'ENDHDR\n')
    fields = dict(line.split() for line in header.decode('ascii').splitlines()[1:])
    width, height = int(fields['WIDTH']), int(fields['HEIGHT'])
    if len(pixels) != width * height * 4:
        raise ValueError('incomplete RGBA frame')
    return f'{width}x{height}', pixels[3::4]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size', metavar='WIDTHxHEIGHT')
    parser.add_argument('--transparent', action='store_true', help='require visible and nonopaque pixels')
    parser.add_argument('paths', type=Path, nargs='+')
    args = parser.parse_args()
    failed = False
    seen = set()
    for path in args.paths:
        try:
            target = path.resolve(strict=True)
            if not target.is_relative_to(Path.cwd()) or not target.is_file():
                raise ValueError('expected a regular file inside the workspace')
            identity = target.stat()
            if (identity.st_dev, identity.st_ino) in seen:
                raise ValueError('duplicate destination')
            seen.add((identity.st_dev, identity.st_ino))
            size, alpha = decode(path)
            if args.size and size != args.size:
                raise ValueError(f'expected {args.size}, got {size}')
            if args.transparent and (min(alpha) == 255 or max(alpha) == 0):
                raise ValueError('fully opaque or invisible')
            print(f'{path}: {size}')
        except (OSError, ValueError, RuntimeError) as error:
            print(f'{path}: {error}', file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
