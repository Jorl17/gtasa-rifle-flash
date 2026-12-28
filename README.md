# Rifle Flash

Repairs the muzzle flash of the country rifle when you use [RoSA Project Evolved](https://www.patreon.com/jessica_natalia). The picture for the flash is missing in that mod, and this small part adds the picture from the original game.

This is one part of [my custom GTA San Andreas mod set](https://github.com/Jorl17/gtasa-mods), the way in which I play the game.

## What you need

- GTA San Andreas **1.0 US** (`gta_sa.exe`). If you have the Steam or the Rockstar version, downgrade it to 1.0 US first.
- [Mod Loader](https://github.com/thelink2012/modloader).
- [RoSA Project Evolved](https://www.patreon.com/jessica_natalia), December 2026.
- [Python 3](https://www.python.org). A script takes the picture from your own copy of the game. It belongs to Rockstar Games, so it is not in this repository.

## Install

1. Install everything under "What you need", and download this repository.
2. Run this command in the folder of this repository:

       python -I build.py <game folder> out

3. Close the game and copy the folder `App Recipes Rifle Flash` from `out` into `modloader`.
4. Start the game and shoot with the country rifle.

To remove it, delete the folder in `modloader`. Saves do not depend on it.

I normally install my whole game with [App Recipes](https://github.com/Jorl17/app-recipes), my personal installer. You do not need it here.

## How it works

**The problem.** The rifle model of [RoSA](https://www.patreon.com/jessica_natalia) (`cuntgun`) has a part for the flash that uses the texture `muzzle_texture4`. The texture archive of [RoSA](https://www.patreon.com/jessica_natalia) for this rifle does not contain it.

**The fix.** We write a new texture archive with only this texture, copied from `models/gta3.img` of the game, and make it the parent of the archive of the rifle. A texture is looked up in the archive of the model first, and then in the parent of that archive. So if a later version of [RoSA](https://www.patreon.com/jessica_natalia) contains the texture, that one is used, and you can remove this part.

An archive can have only one parent. When another mod also sets a parent for `cuntgun`, one of the two is lost.

The new folder contains `models/gta3.img/ar_rifleflash.txd` with the texture, `data/maps/ar_rifleflash.ide` with the line for the parent, and `ar_rifleflash.txt`, with which [Mod Loader](https://github.com/thelink2012/modloader) loads that line.

## Tests

The test looks for every texture of the rifle in the same way as the game, first without this part and then with it. It needs the game with [RoSA](https://www.patreon.com/jessica_natalia) installed. Run it before you copy the folder into `modloader`, because it also checks that the texture is missing without it:

    python -I test_rifle_flash.py <game folder> "out/App Recipes Rifle Flash"

## Licence

GNU General Public License, version 3, see [LICENSE](LICENSE). GTA San Andreas belongs to Rockstar Games, and the other mods belong to their authors. This project has no connection to them.
