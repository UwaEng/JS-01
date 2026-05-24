import FreeSimpleGUI as sg
import typing
import layout
from serial.tools import list_ports

# helper functions


def get_ports() -> typing.List[str]:
    return [p.device for p in list_ports.comports()]


def myerrpop(msg: str):
    sg.popup_error(msg, font=layout.UIFONT)
