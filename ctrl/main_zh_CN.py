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

keymap: dict[str, str] = {
    # utils
    "p": "P",  # ping
    "q": "Smp0,mf0,ml0",  # emergency stop
    # motors
    # TODO: test motor direction
    # propel
    "w": "Smp1,vp255",  # forward
    "x": "Smp2,vp255",  # backward
    "s": "Smp0",  # stop
    # fin
    "a": "Smf2,vf255",  # left
    "d": "Smf1,vf255",  # right
    "e": "Smf0",  # stop
    # float
    "j": "Sml1,vl255",  # float
    "k": "Sml2,vl255",  # sink
    "l": "Sml0",  # stop
}


def interpret_kbdctrl(keypress: str) -> typing.Optional[str]:
    opers = keymap.get(keypress)
    if opers:
        return opers
    else:
        return None


# ui settings

THEME = "SystemDefaultForReal"
UIFONT = ("Arial", 12)
UIFONTSMALL = ("Arial", 11)
MONOFONT = ("monospace", 13)
MONOFONTSMALL = ("monospace", 11)

# layout

portlist = get_ports()
lora_serial = None
serial_thread = None
enable_kbdctrl: bool = False

serial_setup_frame = sg.Frame(
    "串口",
    [
        [
            sg.Listbox(
                portlist,
                enable_events=True,
                font=UIFONT,
                size=(15, 3),
                expand_x=True,
                select_mode="single",
                tooltip="串口列表",
                key="-SELECTPORT-",
            ),
        ],
        [
            sg.Button(
                "刷新",
                font=UIFONT,
                tooltip="刷新串口列表",
                key="-REFRESHPORTS-",
            ),
            sg.Button(
                "开启",
                font=UIFONT,
                tooltip="开启当前选择的串口",
                key="-TOGGLESERIAL-",
            ),
        ],
    ],
)
monitor_frame = sg.Frame(
    "监视器",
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
                tooltip="手动发送指令",
                key="-SENDCMD-",
            ),
        ],
        [
            sg.Button(
                "清空",
                font=UIFONT,
                tooltip="清空监视器内容",
                key="-CLEARMONITOR-",
            ),
        ],
    ],
)

keymap_print = "\n".join(f"{k}: {v}" for k, v in keymap.items())

controller_frame = sg.Frame(
    "键控",
    [
        [
            sg.Check(
                "开启",
                font=UIFONT,
                default=False,
                enable_events=True,
                tooltip="开启键控",
                key="-ENABLEKBDCTRL-",
            )
        ],
        [
            sg.Input(
                font=UIFONT,
                size=(15, 1),
                expand_x=True,
                enable_events=True,
                tooltip="此处输入",
                key="-KBDCTRL-",
            )
        ],
        [sg.Text(f"{keymap_print}", font=MONOFONTSMALL)],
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
    sg.popup_ok(msg, title="错误", font=UIFONTSMALL, text_color="red")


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
                        mypopup_err(f"关闭串口失败: {e}")
                        continue
                if not lora_serial.is_open:
                    # success
                    window["-TOGGLESERIAL-"].update("开启")
                    lora_serial = None
                    if serial_thread and serial_thread.is_alive():
                        serial_thread.join(timeout=1)
                    serial_thread = None
            else:
                # is closed
                # try to open serial

                selected = values["-SELECTPORT-"]  # note that this value is a list
                if len(selected) < 1:
                    mypopup_err("请选择一个串口")
                    continue
                port = selected[0]

                try:
                    lora_serial = serial.Serial(
                        port=port,
                        baudrate=9600,
                        bytesize=serial.EIGHTBITS,
                        parity=serial.PARITY_NONE,
                        stopbits=serial.STOPBITS_ONE,
                        timeout=1,
                    )
                except serial.SerialException as e:
                    # fail
                    lora_serial = None
                    mypopup_err(f"串口开启失败: {e}")
                    continue
                if lora_serial and lora_serial.is_open:
                    # success
                    window["-TOGGLESERIAL-"].update("关闭")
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
                        mypopup_err(f"发送命令失败: {e}")
                        continue
                    window["-MONITORDISPLAY-"].print(
                        "Sent: " + dat, colors=MonColors.manualsent, end=""
                    )
                    window["-SENDCMD-"].update("")
                else:
                    mypopup_err("发送命令失败: 串口未选择或未开启")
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
                    mypopup_err(f"键控失败: 按键 {keypress} 无效")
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
                    mypopup_err("键控失败: 串口未选择或未开启")
                    window["-KBDCTRL-"].update("")
                    continue
            else:
                mypopup_err("键控失败: 键控未开启")
                window["-KBDCTRL-"].update("")
                continue
            window["-KBDCTRL-"].update("")

# cleanup
if serial_thread and serial_thread.is_alive():
    serial_thread.join(timeout=0.5)
if lora_serial:
    lora_serial.close()
window.close()
