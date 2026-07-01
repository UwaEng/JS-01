# UwaCtrl

A simple GUI for controlling the bot, basically a serial monitor with extra features (e.g. keyboard control, which makes controlling the bot movements like a game).

Considering developing into a general use project.

## Dependencies

Environment:

- `Python >= 3.10` (since `match` statements are used)

Libs (via pip):

- `pyserial`
- `FreeSimpleGUI`

## Usage

It's a simple single-file structure, just run with `python uwactrl.py` or whatever.

## Packaging

Needs extra dependency:

- `PyInstaller`

Run `pyinstaller uwactrl.py -Fw` (`-F` for single-file, `-w` for windowed i.e. hide cmd prompt).
