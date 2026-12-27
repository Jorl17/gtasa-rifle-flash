# App Recipes Rifle Flash 1.0.0

Gives the muzzle flash of the country rifle (`cuntgun`) its texture.

The rifle model of [RoSA Project Evolved](https://www.patreon.com/jessica_natalia) has a flash part that uses the texture `muzzle_texture4`, but the texture archive of
[RoSA](https://www.patreon.com/jessica_natalia) for this rifle does not contain it. The other gun models of [RoSA](https://www.patreon.com/jessica_natalia) have no flash part.

## Files

`build.py` writes the folder `App Recipes Rifle Flash`, which goes into `modloader`:

| File | Content |
|---|---|
| `models/gta3.img/ar_rifleflash.txd` | only `muzzle_texture4`, with the bytes from `cuntgun.txd` in `models/gta3.img` of the game |
| `data/maps/ar_rifleflash.ide` | one `txdp` line, which makes this archive the parent of `cuntgun` |
| `ar_rifleflash.txt` | the line with which [Mod Loader](https://github.com/thelink2012/modloader) loads the .ide |
| `App Recipes build.txt` | name, version, author and description |

It needs no priority in `modloader.ini`, and it changes no file of another mod. The texture is by Rockstar Games.

When the game looks for a texture, it goes from the archive of the model to the parent, so a texture in the archive of the
rifle always comes first. If [RoSA](https://www.patreon.com/jessica_natalia) adds the flash texture in a later version, this part does nothing and can be removed.

An archive can have one parent. When another mod gives `cuntgun` a parent, one of the two lines is lost, and the test says so.

## Build and test

    python -I build.py <game folder> out
    python -I test_rifle_flash.py <game folder> "out/App Recipes Rifle Flash"

Run the test before this part is installed, because it also checks that the texture is missing without it.
