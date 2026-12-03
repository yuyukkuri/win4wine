"""Prepare the Wine logo for the Win4Wine settings applet."""
from io import BytesIO
from pathlib import Path
import struct
import sys


def wine_logo(winecfg, destination):
    from PIL import BmpImagePlugin, Image

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'greeter'))
    from xpres import Resources

    # Wine's programs/winecfg/winecfg.rc assigns IDI_LOGO (102) to logo.ico.
    # The 16-colour frame is the artwork used by the completed Win2k applet.
    resources = Resources(winecfg)
    group = resources.find(14, 102)
    if not group:
        raise ValueError(f'Wine logo resource is missing in {winecfg}')
    frame_id = next((entry[-1] for entry in struct.iter_unpack('<BBBBHHIH', group[6:]) if entry[5] == 4), None)
    dib = resources.find(3, frame_id) if frame_id is not None else None
    if not dib:
        raise ValueError(f'Wine logo has no 16-colour frame in {winecfg}')

    # The DIB header counts both the image and its mask in its height.
    height = struct.unpack_from('<i', dib, 8)[0] // 2
    bitmap = dib[:8] + struct.pack('<i', height) + dib[12:]
    artwork = BmpImagePlugin.DibImageFile(BytesIO(bitmap)).convert('RGBA')
    frames = []
    for size in (16, 20, 24, 32, 48, 64, 128, 256):
        width = round(artwork.width * size / artwork.height)
        frame = Image.new('RGBA', (size, size))
        frame.paste(artwork.resize((width, size), Image.Resampling.LANCZOS), ((size - width) // 2, 0))
        frames.append(frame)
    frames[-1].save(destination, format='ICO', bitmap_format='bmp',
                    sizes=[frame.size for frame in frames], append_images=frames[:-1])


if __name__ == '__main__':
    wine_logo(Path(sys.argv[2]), Path(sys.argv[1]) / 'win4wine-settings.ico')
