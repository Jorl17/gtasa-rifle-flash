"""Build the mod folder of App Recipes Rifle Flash.

    python -I build.py <game folder> <output folder>

We take muzzle_texture4 from cuntgun.txd in models/gta3.img of the game, which no mod changes.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archives import TEXTURE_DICTIONARY, chunks, image_files, read_image_file, textures

VERSION = '1.0.0'
MOD = 'App Recipes Rifle Flash'
WEAPON, TEXTURE, ARCHIVE = 'cuntgun', 'muzzle_texture4', 'ar_rifleflash'


def one_texture(original, name):
    """Return an archive with only this texture, with the header of the original one."""
    kind, start, _ = next(chunks(original))
    assert kind == TEXTURE_DICTIONARY
    version = original[8:12]
    header = original[start:start + 12] + struct.pack('<H', 1) + original[start + 14:start + 16]
    body = header + textures(original)[name] + struct.pack('<II', 3, 0) + version
    return struct.pack('<II', TEXTURE_DICTIONARY, len(body)) + version + body


def main():
    game, out = sys.argv[1], os.path.join(sys.argv[2], MOD)
    image = os.path.join(game, 'models', 'gta3.img')
    archive = one_texture(read_image_file(image, image_files(image)[WEAPON + '.txd']), TEXTURE)
    files = {
        f'models/gta3.img/{ARCHIVE}.txd': archive,
        f'data/maps/{ARCHIVE}.ide': f'txdp\r\n{WEAPON}, {ARCHIVE}\r\nend\r\n'.encode(),
        f'{ARCHIVE}.txt': f'IDE DATA\\MAPS\\{ARCHIVE}.ide\r\n'.encode(),
        'App Recipes build.txt': f'''{MOD} {VERSION}
Author: App Recipes. Texture by Rockstar Games.
Gives the muzzle flash of the country rifle its texture again. The rifle model of RoSA Project Evolved
uses {TEXTURE}, and its texture archive does not have it, so the flash has no picture.
{ARCHIVE}.txd has this one texture from the game, and {ARCHIVE}.ide makes it the parent of {WEAPON}.txd.
No file of another mod is changed or copied. Remove this folder to undo it.
'''.replace('\n', '\r\n').encode(),
    }
    for name, data in files.items():
        path = os.path.join(out, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(data)
        print(len(data), name)


main()
