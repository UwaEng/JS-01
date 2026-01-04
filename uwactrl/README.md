# UwaCtrl

A simple GUI for controlling the bot, basically a serial monitor with extra features (e.g. keyboard control, which makes controlling the bot movements like a game).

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

- `cx_Freeze`

Running `python setup.py build` should be ok.

(Note: if you wanna use `PyInstaller`, it's probably fine, use `pyinstaller uwactrl.py -Fw`)
