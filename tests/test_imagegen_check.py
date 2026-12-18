import base64
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / 'skills/codex-imagegen/scripts/check_image.py'


def pixels(a, b):
    def chunk(name, data):
        return struct.pack('>I', len(data)) + name + data + struct.pack('>I', zlib.crc32(name + data))

    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', 2, 1, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes([0, 127, 127, 127, a, 255, 255, 255, b])))
            + chunk(b'IEND', b''))


class ImageTest(unittest.TestCase):
    def check(self, *args):
        return subprocess.run([sys.executable, SCRIPT, '--transparent', *args], cwd=self.root,
                              capture_output=True, text=True)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.asset = self.root / 'asset.png'
        self.asset.write_bytes(pixels(255, 0))

    def test_decode(self):
        result = self.check('--size', '2x1', 'asset.png')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('2x1', result.stdout)
        self.assertNotEqual(self.check('--size', '1x2', 'asset.png').returncode, 0)
        for invalid in [pixels(255, 255), pixels(0, 0), b'not a png']:
            self.asset.write_bytes(invalid)
            self.assertNotEqual(self.check('asset.png').returncode, 0)

    def test_jpeg_and_webp(self):
        # Lossless WebP of the same two pixels. Some ffmpeg builds only decode WebP.
        webp = self.root / 'asset.webp'
        webp.write_bytes(base64.b64decode('UklGRh4AAABXRUJQVlA4TBIAAAAvAQAAEA8wf/M3f/Mf8MiI/gc='))
        result = self.check('--size', '2x1', webp)
        self.assertEqual(result.returncode, 0, result.stderr)
        jpeg = self.root / 'asset.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-i', self.asset, '-frames:v', '1', jpeg], check=True)
        result = subprocess.run([sys.executable, SCRIPT, '--size', '2x1', jpeg], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('fully opaque', self.check(jpeg).stderr)

    def test_outside_workspace(self):
        with tempfile.TemporaryDirectory() as other:
            output = Path(other) / 'outside.png'
            output.write_bytes(pixels(255, 0))
            (self.root / 'asset-v2.png').symlink_to(output)
            result = self.check('asset-v2.png')
            self.assertEqual(result.returncode, 1)
            self.assertIn('inside the workspace', result.stderr)

    def test_batch(self):
        (self.root / 'copy.png').symlink_to('asset.png')
        result = self.check('missing.png', 'asset.png', 'copy.png')
        self.assertEqual(result.returncode, 1)
        self.assertIn('asset.png', result.stdout)
        self.assertIn('missing.png', result.stderr)
        self.assertIn('copy.png', result.stderr)
        self.assertEqual(self.asset.read_bytes(), pixels(255, 0))
