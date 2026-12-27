"""Read the archives of GTA San Andreas: .img, .txd and .dff."""
import struct

TEXTURE_DICTIONARY, TEXTURE, MATERIAL, STRING, STRUCT = 0x16, 0x15, 0x07, 0x02, 0x01
CONTAINERS = {0x03, 0x06, 0x07, 0x08, 0x0F, 0x10, 0x1A}


def chunks(data, start=0, end=None):
    """Yield the type, start and end of the content of each chunk."""
    end = len(data) if end is None else end
    while start + 12 <= end:
        kind, size, _ = struct.unpack_from('<III', data, start)
        if kind == 0 and size == 0:
            return
        yield kind, start + 12, min(start + 12 + size, end)
        start += 12 + size


def text(data):
    return data.split(b'\0')[0].decode('latin1')


def image_files(path):
    """Return the lower-case name, place and size of each file in an .img. The first one with a name counts, as in the game."""
    files = {}
    with open(path, 'rb') as f:
        magic, count = struct.unpack('<4sI', f.read(8))
        assert magic == b'VER2', path
        for _ in range(count):
            place, size, size2, name = struct.unpack('<IHH24s', f.read(32))
            files.setdefault(text(name).lower(), (place * 2048, (size or size2) * 2048))
    return files


def read_image_file(path, entry):
    with open(path, 'rb') as f:
        f.seek(entry[0])
        return f.read(entry[1])


def textures(data):
    """Return the unchanged chunk of each texture in a .txd, by its lower-case name."""
    found = {}
    for kind, start, end in chunks(data):
        if kind == TEXTURE_DICTIONARY:
            for kind2, start2, end2 in chunks(data, start, end):
                if kind2 == TEXTURE:
                    found[text(data[start2 + 20:start2 + 52]).lower()] = data[start2 - 12:end2]
    return found


def used_textures(data):
    """Return the lower-case names of the textures that the materials of a .dff use."""
    names = set()

    def look(start, end):
        for kind, s, e in chunks(data, start, end):
            if kind == 0x06:
                names.add(next(text(data[s2:e2]) for k2, s2, e2 in chunks(data, s, e) if k2 == STRING).lower())
            elif kind in CONTAINERS:
                look(s, e)
    look(0, len(data))
    return names
