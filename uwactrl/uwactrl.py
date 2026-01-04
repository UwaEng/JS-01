import serial
from serial.tools import list_ports
import FreeSimpleGUI as sg
import typing
from time import sleep
import threading
from dataclasses import dataclass

# functions


def get_ports() -> typing.List[str]:
    ports = list_ports.comports()
    return [p.device for p in ports]


def serial_read_thread() -> None:
    while lora_serial:
        try:
            if lora_serial.in_waiting > 0:
                dat = lora_serial.readline().decode("ascii", errors="replace").strip()
                window.write_event_value("-READTHRD-RECEIVE-", dat + "\n")
        except Exception as e:
            window.write_event_value("-READTHRD-ERROR-", e)
    sleep(0.05)


@dataclass
class MonColors:
    bg = "black"
    other = "white"
    error = "red"
    copy = "green"
    manualsent = "blue"
    kbdsent = "grey"


# defines for protocol
"""
To make modifications easier, define numbers (SNums) for set command here
mot:
    LU  RU
    LD  RD
(L, R = left, right; U, D = up, down)
"""


@dataclass
class Snums:
    # motors
    motLU: str = "m2"
    motRU: str = "m1"
    motLD: str = "m3"
    motRD: str = "m0"


def interpret_kbdctrl(keypress: str) -> typing.Optional[str]:
    keymap = {
        # motors (RU, RD, LU, LD)
        "q": (1, 1, 0, 1),
        "w": (1, 1, 1, 1),
        "e": (0, 1, 1, 1),
        "a": (1, 1, 0, 0),
        "s": (0, 0, 0, 0),
        "d": (0, 0, 1, 1),
    }
    opers = keymap.get(keypress)
    if opers:
        return f"S{Snums.motRU}{opers[0]},{Snums.motRD}{opers[1]},{Snums.motLU}{opers[2]},{Snums.motLD}{opers[3]}"
    else:
        return None


# ui settings

THEME = "SystemDefaultForReal"
UIFONT = ("Arial", 12)
UIFONTSMALL = ("Arial", 11)
MONOFONT = ("Courier New", 13)

# layout

portlist = get_ports()
lora_serial = None
serial_thread = None
enable_kbdctrl: bool = False

serial_setup_frame = sg.Frame(
    "Serial Setup",
    [
        [
            sg.Combo(
                portlist,
                enable_events=True,
                font=UIFONT,
                size=(15, 1),
                expand_x=True,
                key="-SELECTPORT-",
            ),
        ],
        [
            sg.Button(
                "Refresh",
                font=UIFONT,
                tooltip="refresh ports list",
                key="-REFRESHPORTS-",
            ),
            sg.Button(
                "Open",
                font=UIFONT,
                tooltip="open current port as serial",
                key="-TOGGLESERIAL-",
            ),
        ],
    ],
)
monitor_frame = sg.Frame(
    "Monitor",
    [
        [
            sg.Multiline(
                autoscroll=True,
                autoscroll_only_at_bottom=True,
                font=MONOFONT,
                disabled=True,
                no_scrollbar=False,
                background_color=MonColors.bg,
                size=(35, 20),
                expand_x=True,
                key="-MONITORDISPLAY-",
            )
        ],
        [
            sg.Input(
                font=MONOFONT,
                size=(30, 1),
                expand_x=True,
                tooltip="send commands manually",
                key="-SENDCMD-",
            ),
        ],
        [
            sg.Button(
                "Clear",
                font=UIFONT,
                tooltip="clear monitor",
                key="-CLEARMONITOR-",
            ),
        ],
    ],
)

controller_frame = sg.Frame(
    "Controller",
    [
        [
            sg.Check(
                "Enable",
                font=UIFONT,
                default=False,
                enable_events=True,
                tooltip="enable kbdctrl",
                key="-ENABLEKBDCTRL-",
            )
        ],
        [
            sg.Input(
                font=UIFONT,
                size=(15, 1),
                expand_x=True,
                enable_events=True,
                tooltip="press kbdctrl keys here",
                key="-KBDCTRL-",
            )
        ],
        [
            sg.Text("Use WAD and QE\nas directional controls.", font=UIFONTSMALL),
        ],
        [
            sg.Text("Press S to stop movement.", font=UIFONTSMALL),
        ],
    ],
)

layout = [
    [
        sg.Column([[serial_setup_frame], [controller_frame]], vertical_alignment="top"),
        sg.VerticalSeparator(),
        sg.Column([[monitor_frame]], vertical_alignment="top"),
    ]
]

# setup

sg.theme(THEME)
window = sg.Window("UwaCtrl", layout, finalize=True, return_keyboard_events=True)


def mypopup_err(msg: str) -> None:
    sg.popup_ok(msg, title="Error", font=UIFONTSMALL, text_color="red")


while True:
    event, values = window.read()
    if event == sg.WINDOW_CLOSED:
        break

    match event:
        case "-REFRESHPORTS-":
            # refresh ports
            portlist = get_ports()
            window["-SELECTPORT-"].update(values=portlist)
        case "-TOGGLESERIAL-":
            if lora_serial and lora_serial.is_open:
                # is opened
                # try to close serial
                if lora_serial:
                    try:
                        lora_serial.close()
                    except serial.SerialException as e:
                        # fail
                        mypopup_err(f"Close port fail: {e}")
                        continue
                if not lora_serial.is_open:
                    # success
                    window["-TOGGLESERIAL-"].update("Open")
                    lora_serial = None
                    if serial_thread and serial_thread.is_alive():
                        serial_thread.join(timeout=1)
                    serial_thread = None
            else:
                # is closed
                # try to open serial
                if not values["-SELECTPORT-"]:
                    mypopup_err("Open port fail: port not selected")
                    continue
                try:
                    lora_serial = serial.Serial(
                        port=values["-SELECTPORT-"],
                        baudrate=9600,
                        bytesize=serial.EIGHTBITS,
                        parity=serial.PARITY_NONE,
                        stopbits=serial.STOPBITS_ONE,
                        timeout=1,
                    )
                except serial.SerialException as e:
                    # fail
                    lora_serial = None
                    mypopup_err(f"Serial open fail: {e}")
                    continue
                if lora_serial and lora_serial.is_open:
                    # success
                    window["-TOGGLESERIAL-"].update("Close")
                    if serial_thread and serial_thread.is_alive():
                        serial_thread.join(timeout=1)
                    serial_thread = threading.Thread(
                        target=serial_read_thread, daemon=True
                    )
                    serial_thread.start()
        case "Return:36" | "\r" | "\n":
            if window.find_element_with_focus().Key == "-SENDCMD-":
                # send cmd
                text = values["-SENDCMD-"]
                dat = text.rstrip("\r\n") + "\n"
                if lora_serial and lora_serial.is_open:
                    try:
                        lora_serial.write(bytes(dat, "ascii"))
                    except Exception as e:
                        mypopup_err(f"Send command fail: {e}")
                        continue
                    window["-MONITORDISPLAY-"].print(
                        "Sent: " + dat, colors=MonColors.manualsent, end=""
                    )
                    window["-SENDCMD-"].update("")
                else:
                    mypopup_err("Send command fail: port not selected or not open")
                    continue
        case "-CLEARMONITOR-":
            window["-MONITORDISPLAY-"].update("")
        case "-READTHRD-RECEIVE-":
            rec = values["-READTHRD-RECEIVE-"]
            tcolor = MonColors.other
            match rec[0]:
                case "E":
                    tcolor = MonColors.error
                case "C":
                    tcolor = MonColors.copy
            window["-MONITORDISPLAY-"].print(rec, colors=tcolor, end="")
        case "-ENABLEKBDCTRL-":
            enable_kbdctrl = values["-ENABLEKBDCTRL-"]
        case "-KBDCTRL-":
            # yeah i know this code is shitty but whatever
            if enable_kbdctrl:
                # keyboard control
                keypress = values["-KBDCTRL-"]
                cmd = interpret_kbdctrl(keypress)
                if not cmd:
                    mypopup_err(
                        f"Kbdctrl fail: key press {keypress} cannot be interpreted"
                    )
                    window["-KBDCTRL-"].update("")
                    continue
                # send
                if lora_serial and lora_serial.is_open:
                    try:
                        lora_serial.write(bytes(cmd + "\n", "ascii"))
                    except Exception as e:
                        mypopup_err(f"Kbdctrl fail: {e}")
                        window["-KBDCTRL-"].update("")
                        continue
                    window["-MONITORDISPLAY-"].print(
                        "Kbdctrl sent: " + cmd, colors=MonColors.kbdsent
                    )
                    window["-SENDCMD-"].update("")
                else:
                    mypopup_err("Kbdctrl fail: Port not selected or not open")
                    window["-KBDCTRL-"].update("")
                    continue
            else:
                mypopup_err("Kbdctrl fail: Kbdctrl not enabled")
                window["-KBDCTRL-"].update("")
                continue
            window["-KBDCTRL-"].update("")

# cleanup
if serial_thread and serial_thread.is_alive():
    serial_thread.join(timeout=0.5)
if lora_serial:
    lora_serial.close()
window.close()
