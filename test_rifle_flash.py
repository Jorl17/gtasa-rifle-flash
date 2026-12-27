"""Check that every texture of the country rifle is found, the way the game looks for it.

    python -I test_rifle_flash.py <game folder> <mod folder of this part>

First without this part, where the flash must have no texture, and then with it. We read the files of the game folder and
write nothing. Mod Loader uses a loose file before one in an .img, and the higher priority among loose files.
"""
import configparser
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archives import image_files, read_image_file, textures, used_textures

WEAPON, FLASH = 'cuntgun', 'muzzle_texture4'
failed = 0


def check(ok, what):
    global failed
    print('ok    ' if ok else 'FAILED', what)
    failed += not ok


class Game:
    def __init__(self, game, extra_mods=()):
        loader = os.path.join(game, 'modloader')
        settings = configparser.ConfigParser(strict=False, allow_no_value=True, inline_comment_prefixes=(';',), delimiters=('=',))
        settings.read(os.path.join(loader, 'modloader.ini'), encoding='utf-8-sig')
        priorities = {k.lower(): int(v) for k, v in settings['Profiles.Default.Priority'].items() if v}
        mods = [d for d in glob.glob(os.path.join(glob.escape(loader), '*')) if os.path.isdir(d) and not d.endswith('.data')]
        mods = [d for d in mods if os.path.basename(d) not in {os.path.basename(m) for m in extra_mods}] + list(extra_mods)
        mods.sort(key=lambda d: priorities.get(os.path.basename(d).lower(), 50))
        self.game, self.loose, self.lists, self.images = game, {}, [], {}
        for mod in mods:
            for folder, _, names in os.walk(mod):
                for name in names:
                    path = os.path.join(folder, name)
                    if name.lower().endswith(('.dff', '.txd')):
                        self.loose[name.lower()] = path
                    elif name.lower().endswith('.img'):
                        self.images[name.lower()] = path
                    elif name.lower().endswith('.ide'):
                        self.lists.append(path)
        for name in ('gta3.img', 'gta_int.img'):
            self.images.setdefault(name, os.path.join(game, 'models', name))
        self.lists += glob.glob(os.path.join(glob.escape(game), 'data', '**', '*.ide'), recursive=True)
        self.contents = {path: image_files(path) for path in self.images.values()}

    def find(self, name):
        """Return where the game gets a model or an archive from, and its content."""
        if name in self.loose:
            with open(self.loose[name], 'rb') as f:
                return self.loose[name], f.read()
        for path, files in self.contents.items():
            if name in files:
                return path, read_image_file(path, files[name])
        return None, None

    def parents(self, archive):
        """Return every parent that a txdp section gives an archive, with the .ide file."""
        found = []
        for path in self.lists:
            section = None
            with open(path, encoding='latin1') as f:
                for line in f:
                    words = re.split(r'[\s,]+', line.split('#')[0].strip().lower())
                    if words == ['']:
                        continue
                    if words == ['end']:
                        section = None
                    elif section is None:
                        section = words[0]
                    elif section == 'txdp' and words[0] == archive:
                        found.append((words[1], path))
        return found

    def missing(self, model, archive):
        """Follow the archive and its parents, and return the textures of the model that are in none of them."""
        where, data = self.find(model + '.dff')
        print('       model:', os.path.relpath(where, self.game))
        wanted, seen = used_textures(data), []
        while archive and wanted:
            assert archive not in seen, 'the parents go round in a circle'
            seen.append(archive)
            where, data = self.find(archive + '.txd')
            if data is None:
                print('       archive does not exist:', archive)
                break
            print('       archive:', where, sorted(textures(data)))
            wanted -= set(textures(data))
            parents = self.parents(archive)
            archive = parents[-1][0] if parents else None
        return wanted


def main():
    game, part = sys.argv[1], os.path.abspath(sys.argv[2])
    name = 'ar_rifleflash'
    now, new = Game(game, ()), None
    for path in list(now.loose.values()) + now.lists:
        if name in path.lower():
            sys.exit('this part is already installed, so the check without it is not possible')
    check(now.missing(WEAPON, WEAPON) == {FLASH}, 'without this part, only the texture of the flash is missing')
    check(now.parents(WEAPON) == [], 'the archive of the rifle has no parent yet')
    check(now.find(name + '.txd') == (None, None), 'no mod and no file of the game has an archive with our name')
    new = Game(game, (part,))
    check(new.missing(WEAPON, WEAPON) == set(), 'with this part, every texture is found')
    check([p for p, _ in new.parents(WEAPON)] == [name] and not new.parents(name), 'our archive is the only parent and has none itself')
    original = os.path.join(game, 'models', 'gta3.img')
    stock = textures(read_image_file(original, image_files(original)[WEAPON + '.txd']))
    ours = textures(new.find(name + '.txd')[1])
    check(ours == {FLASH: stock[FLASH]}, 'our archive has only that texture, with the bytes of the game')
    with open(os.path.join(part, name + '.txt')) as f:
        lines = f.read().split('\n')
    check(lines[0].lower() == f'ide data\\maps\\{name}.ide' and os.path.exists(os.path.join(part, 'data', 'maps', name + '.ide')), 'Mod Loader finds the .ide through the text file')
    with open(os.path.join(part, 'App Recipes build.txt')) as f:
        check(not re.search(r'(?im)^\s*(IDE|IPL|IMG|COLFILE)\s', f.read()), 'the description has no line that Mod Loader would run')
    # The same thing in a mod that already works: a parent from one mod for an archive that is in an .img of another mod.
    child, parent = 'country_gene', 'properf_country'
    check(parent in [p for p, _ in now.parents(child)], f'an installed mod uses the same kind of line: {child}, {parent}')
    print('       archive:', os.path.relpath(now.find(child + '.txd')[0], game), '| parent:', os.path.relpath(now.find(parent + '.txd')[0], game))
    print(failed, 'failed')
    sys.exit(failed != 0)


main()
