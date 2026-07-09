# 3DS Packaging Studio

`3DS Packaging Studio` is a Windows desktop UI for common Nintendo 3DS homebrew packaging tasks. It wraps community command-line tools so you can build `CXI` and `CIA` outputs, generate `SMDH` and `BNR` assets, resize images, and keep your last-used paths in one place.

## Status

This project is suitable for GitHub as a public beta.

What is ready now:

- `3DSX -> CXI/CIA` packaging with `cxitool` + optional `makerom`
- `ELF + RSF + SMDH + BNR -> CXI/CIA` packaging with `makerom`
- `PNG/JPG -> SMDH`
- `PNG + WAV -> BNR`
- image resizing for common 3DS asset sizes
- `Title ID` parsing from RSF/settings files
- random `Title ID` generation
- session persistence
- bilingual UI: Turkish and English

What you should still add before your first public release page:

- 2 or 3 screenshots of the UI
- a short release note such as `v0.1.0-beta`
- your GitHub repository URL in this README
- optional sample project files or demo media

## Suggested Name

Recommended project name: `3DS Packaging Studio`

Why this one:

- it is clear
- it is searchable
- it tells people exactly what the tool does

## Requirements

- Windows
- Python 3.10 or newer
- `Pillow`
- the external tools listed below

Install Python dependency:

```powershell
py -m pip install -r requirements.txt
```

Run the app:

```powershell
py app.py
```

Or:

```powershell
.\launch_cix_builder.cmd
```

Build a standalone `.exe`:

```powershell
.\build_exe.cmd
```

The packaged executable will be created at `dist\3DS-Packaging-Studio.exe`.
For GitHub, the recommended flow is to attach that `.exe` to the repository's Releases page instead of committing `dist/` into the repo itself.

## Features

- build `CXI` or `CIA` from `3DSX` projects
- build `CXI` or `CIA` from `ELF + RSF + SMDH + BNR`
- read `Title ID` from RSF/settings files
- generate random `Title ID` values
- resize source images for icon and banner use
- generate `SMDH` files from an image
- generate `BNR` files from an image and WAV audio
- preview icon and banner source images
- save and restore the last-used session
- switch the UI between Turkish and English

## External Tools

This repository does not bundle external 3DS packaging tools. You need to install them yourself.

### makerom

Used for:

- `ELF + RSF + SMDH + BNR -> CXI/CIA`
- final `CIA` packaging when needed

Owner / source:

- `3DSGuy / Project_CTR`

Links:

- Repository: [Project_CTR](https://github.com/3DSGuy/Project_CTR)
- Documentation: [makerom README](https://github.com/3DSGuy/Project_CTR/blob/master/makerom/README.md)

### smdhtool

Used for:

- generating `SMDH` icon metadata files

Owner / source:

- `devkitPro / 3dstools`

Links:

- Repository: [devkitPro/3dstools](https://github.com/devkitPro/3dstools)
- Releases: [3dstools releases](https://github.com/devkitPro/3dstools/releases)

### bannertool

Used for:

- generating `BNR` banner files from image + audio

Owner / source:

- `Epicpkmn11`

Links:

- Repository: [Epicpkmn11/bannertool](https://github.com/Epicpkmn11/bannertool)
- Releases: [bannertool releases](https://github.com/Epicpkmn11/bannertool/releases)

### cxitool

Used for:

- `3DSX -> CXI`

Notes:

- the original distribution history is less clean than the other tools
- source and release references are community-tracked

Commonly credited authors:

- `fincs`
- `zoogie`

Reference links:

- Reference page: [GameBrew - CxiTool 3DS](https://www.gamebrew.org/wiki/CxiTool_3DS)
- Reference thread: [GBAtemp - cxitool](https://gbatemp.net/threads/cxitool-convert-3dsx-to-cia-directly.440385/)

### devkitPro toolchain

Recommended when you are already building 3DS homebrew projects from source.

Links:

- Getting started: [devkitPro Getting Started](https://devkitpro.org/wiki/Getting_Started)
- Installer releases: [devkitPro installer releases](https://github.com/devkitPro/installer/releases)

## Tool Discovery

The app tries to detect tools from:

- your system `PATH`
- `C:\devkitPro\tools\bin`
- `C:\Program Files\3DS Tools`
- `C:\Program Files (x86)\HackingToolkit9DS`
- `C:\3ds`

You can also set every tool path manually from the UI.

## Supported Workflows

### `3DSX` mode

Use this when you have:

- a `.3dsx`
- optional settings/RSF file compatible with `cxitool`
- optional `.bnr`

Important:

- `Process Name` must be 8 characters or fewer
- some `RSF` files are written for `makerom`, not for `cxitool`

### `ELF` mode

Use this when you have:

- an `.elf`
- a makerom-compatible `.rsf`
- an `.smdh`
- optional `.bnr`

This is the better path for projects that already use `makerom` in their build system.

## Files You Should Not Commit

Already covered by `.gitignore`:

- `session.json`
- `__pycache__/`
- generated `*.cia`
- generated `*.cxi`
- generated `*.cix`
- generated `*.smdh`
- generated `*.bnr`
- generated preview or resize images

## License

This repository uses the `MIT` license for the UI code in this project.

External tools keep their own licenses and are not redistributed here.
