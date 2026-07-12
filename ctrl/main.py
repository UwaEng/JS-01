import logging
import os
from dataclasses import dataclass
import serial
from serial.tools import list_ports
import FreeSimpleGUI as sg
import typing
from time import sleep
import threading

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("JS-01 Ctrl")

# debug mode, adds a loop serial for debugging
DEBUGMODE = os.getenv("DEBUG") == "1"
if DEBUGMODE:
    logger.warning("debug mode is enabled")


# functions
def get_ports() -> typing.List[str]:
    ports = list_ports.comports()
    portdevs = [p.device for p in ports]
    if DEBUGMODE:
        portdevs.append("loop://")
    return portdevs


thread_stop: bool = False


def serial_read_thread() -> None:
    while lora_serial:
        if thread_stop:
            return
        try:
            if lora_serial.in_waiting > 0:
                dat = lora_serial.readline().decode("ascii", errors="replace").strip()
                window.write_event_value("-READTHRD-RECEIVE-", dat + "\n")
        except Exception as e:
            window.write_event_value("-READTHRD-ERROR-", e)
            logger.error(f"readthread: {e}")
            return
        sleep(0.01)


is_direct_mode: bool = False
team_id: int = 0
CHANNEL: int = 20
GROUP: int = 25


def sersend(ser: serial.Serial, msg: str):
    global is_direct_mode
    if is_direct_mode:
        global team_id
        if team_id <= 0 or team_id > 127:
            raise ValueError(f"team_id{team_id}无效, 必须在(0, 127]区间内")
        addr = team_id * 2
        msghead = bytes([GROUP, addr, CHANNEL])
        pack = msghead + bytes(msg, "ascii")

        ser.write(pack)
        logger.debug(f"sent direct {pack}")
    else:
        pack = bytes(msg, "ascii")
        ser.write(pack)
        logger.debug(f"sent {pack}")


MonColors = {
    "bg": "black",
    "other": "white",
    "error": "red",
    "copy": "green",
    "manualsent": "blue",
    "kbdsent": "grey",
    "innersent": "grey",
}


# defines for protocol


@dataclass
class mapitem:
    cmd: str
    desc: str


keymap: dict[str, mapitem] = {
    # Utils
    "p": mapitem("P", "Ping"),
    "q": mapitem("Smp0,mf0,ml0", "急停"),
    # Motors
    # TODO: test motor direction
    # propel
    "w": mapitem("Smp1,vp255", "前进"),
    "x": mapitem("Smp2,vp255", "后退"),
    "s": mapitem("Smp0", "停止推进"),
    # fin
    "a": mapitem("Smf2,vf255", "左转"),
    "d": mapitem("Smf1,vf255", "右转"),
    "e": mapitem("Smf0", "停止转向"),
    # float
    "j": mapitem("Sml1,vl{speed}", "下沉"),
    "k": mapitem("Sml2,vl{speed}", "上浮"),
    "l": mapitem("Sml0", "停止沉浮"),
    # Servos
    "i": mapitem("Ssg0", "抓取"),
    "o": mapitem("Ssg90", "释放"),
}
float_speed: int = 255
speed_delta = 32
speed_min = 96 - 1
speed_max = 255


def clamp(min_value, max_value, value):
    return max(min_value, min(max_value, value))


def interpret_kbdctrl(keypress: str) -> typing.Optional[str]:
    global float_speed
    opers = keymap.get(keypress)
    if opers:
        if "{speed}" in opers.cmd:
            return opers.cmd.format(speed=float_speed)
        return opers.cmd
    else:
        if keypress == "r":
            float_speed += speed_delta
            float_speed = clamp(speed_min, speed_max, float_speed)
            return f"inner: float speed + {speed_delta} = {float_speed}"
        elif keypress == "f":
            float_speed -= speed_delta
            float_speed = clamp(speed_min, speed_max, float_speed)
            return f"inner: float speed - {speed_delta} = {float_speed}"
        return None


# ui settings

THEME = "SystemDefaultForReal"
UIFONT = ("system-ui", 12)
UIFONTSMALL = ("system-ui", 11)
MONOFONT = ("monospace", 12)
MONOFONTSMALL = ("monospace", 11)

# layout

portlist = get_ports()
lora_serial = None
serial_thread = None

serial_setup_frame = sg.Frame(
    "串口",
    [
        [
            sg.Listbox(
                portlist,
                enable_events=True,
                font=UIFONT,
                size=(0, 3),
                expand_x=True,
                select_mode="single",
                tooltip="串口列表",
                key="-SELECT-PORT-",
            ),
        ],
        [
            sg.Button(
                "刷新",
                font=UIFONT,
                tooltip="刷新串口列表",
                key="-REFRESH-PORTS-",
            ),
            sg.Button(
                "开启",
                font=UIFONT,
                tooltip="开启当前选择的串口",
                key="-TOGGLE-SERIAL-",
            ),
        ],
        [
            sg.Check(
                "直连模式",
                font=UIFONT,
                tooltip="直接连接通讯模块",
                enable_events=True,
                key="-ENABLE-DIRECT-MODE-",
                default=False,
            ),
        ],
        [
            sg.Text("队伍号"),
            sg.Input(
                "0",
                font=UIFONT,
                tooltip="队伍编号, 与机器保持一致, 只在直连模式有效",
                size=(0, 1),
                expand_x=True,
                key="-TEAM-ID-",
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
                background_color=MonColors["bg"],
                size=(40, 23),
                expand_x=True,
                key="-MONITOR-DISPLAY-",
            )
        ],
        [
            sg.Input(
                font=MONOFONT,
                size=(30, 1),
                expand_x=True,
                tooltip="手动发送指令",
                key="-SEND-CMD-",
            ),
        ],
        [
            sg.Button(
                "清空",
                font=UIFONT,
                tooltip="清空监视器内容",
                key="-CLEAR-MONITOR-",
            ),
        ],
    ],
)

keymap_print = "\n".join(f"{k}: {v.desc}" for k, v in keymap.items())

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
                key="-ENABLE-KBDCTRL-",
            )
        ],
        [
            sg.Input(
                font=UIFONT,
                size=(12, 1),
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
window = sg.Window("JS-01 Ctrl", layout, finalize=True, return_keyboard_events=True)


def mypopup_err(msg: str) -> None:
    sg.popup_non_blocking(msg, title="错误", font=UIFONTSMALL, text_color="red")
    logger.warning(msg)


while True:
    event, values = window.read()
    logger.debug(f"window: {event}, {values}")
    if event == sg.WINDOW_CLOSED:
        break

    match event:
        # ==== Setup ====
        case "-REFRESH-PORTS-":
            # refresh ports
            portlist = get_ports()
            window["-SELECT-PORT-"].update(values=portlist)

        case "-TOGGLE-SERIAL-":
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
                    logger.info("serial closed")
                    window["-TOGGLE-SERIAL-"].update("开启")
                    lora_serial = None
                    if serial_thread and serial_thread.is_alive():
                        thread_stop = True
                        serial_thread.join()
                    serial_thread = None
                    logger.debug("joined thread")
            else:
                # is closed
                # try to open serial

                selected = values["-SELECT-PORT-"]  # note that this value is a list
                if len(selected) < 1:
                    mypopup_err("请选择一个串口")
                    continue
                port = selected[0]

                try:
                    if DEBUGMODE:
                        # loop serial for debugging
                        lora_serial = serial.serial_for_url("loop://")
                    else:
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
                    window["-TOGGLE-SERIAL-"].update("关闭")
                    logger.info(f"serial started: {lora_serial}")
                    if serial_thread and serial_thread.is_alive():
                        thread_stop = True
                        serial_thread.join()
                        logger.debug("joined existing thread")
                    serial_thread = threading.Thread(
                        target=serial_read_thread, daemon=True
                    )
                    serial_thread.start()
                    logger.debug("created new thread")

        case "-ENABLE-DIRECT-MODE-":
            is_direct_mode = values["-ENABLE-DIRECT-MODE-"]
            logger.debug("enabled direct mode")

        # ==== Monitor ====
        case "Return:36" | "\r" | "\n":  # HACK: shitty, use bind
            if window.find_element_with_focus().Key == "-SEND-CMD-":
                if is_direct_mode:
                    # get team id
                    raw = values["-TEAM-ID-"]
                    try:
                        val = int(raw)
                    except (ValueError, TypeError):
                        # conversion fail
                        mypopup_err(f"team_id: {raw}无法转换为整数")
                        continue
                    # check val
                    if val <= 0:
                        mypopup_err(f"team_id: {raw}不能小于或等于0")
                        continue
                    if val > 127:
                        mypopup_err(f"team_id: {raw}不能大于127")
                        continue
                    team_id = val
                    logger.debug(f"team_id set to {val}")

                # send cmd
                text = values["-SEND-CMD-"]
                dat = text.rstrip("\r\n") + "\n"
                if lora_serial and lora_serial.is_open:
                    try:
                        sersend(lora_serial, dat)
                    except Exception as e:
                        mypopup_err(f"发送命令失败: {e}")
                        continue
                    window["-MONITOR-DISPLAY-"].print(
                        "Sent: " + dat, colors=MonColors["manualsent"], end=""
                    )
                    logger.debug(f"manually sent: {dat}")
                    window["-SEND-CMD-"].update("")
                else:
                    mypopup_err("发送命令失败: 串口未选择或未开启")
                    continue

        case "-CLEAR-MONITOR-":
            window["-MONITOR-DISPLAY-"].update("")

        case "-READTHRD-RECEIVE-":
            rec = values["-READTHRD-RECEIVE-"]
            tcolor = MonColors["other"]
            match rec[0]:
                case "E":
                    tcolor = MonColors["error"]
                case "C":
                    tcolor = MonColors["copy"]
            window["-MONITOR-DISPLAY-"].print(rec, colors=tcolor, end="")
            logger.debug(f"received {rec}")

        case "-READTHRD-ERROR-":
            mypopup_err("串口读取失败")
            break

        # ==== Kbdctrl ====
        case "-KBDCTRL-":
            if values["-ENABLE-KBDCTRL-"]:
                # keyboard control
                keypress = values["-KBDCTRL-"]
                cmd = interpret_kbdctrl(keypress)
                if not cmd:
                    # mypopup_err(f"键控失败: 按键 {keypress} 无效")
                    window["-KBDCTRL-"].update("")
                    logger.warning(f"kbdctrl failed: key {keypress} invalid")
                    continue
                # inner
                if cmd.startswith("inner"):
                    window["-MONITOR-DISPLAY-"].print(
                        cmd, colors=MonColors["innersent"]
                    )
                    logger.debug(f"kbdctrl inner operation: {cmd}")
                    window["-KBDCTRL-"].update("")
                    continue
                if is_direct_mode:
                    # get team id
                    raw = values["-TEAM-ID-"]
                    try:
                        val = int(raw)
                    except (ValueError, TypeError):
                        # conversion fail
                        mypopup_err(f"team_id: {raw}无法转换为整数")
                        continue
                    # check val
                    if val <= 0:
                        mypopup_err(f"team_id: {raw}不能小于或等于0")
                        continue
                    if val > 127:
                        mypopup_err(f"team_id: {raw}不能大于127")
                        continue
                    team_id = val
                    logger.debug(f"team_id set to {val}")
                # send
                if lora_serial and lora_serial.is_open:
                    try:
                        sersend(lora_serial, cmd + "\n")
                    except Exception as e:
                        mypopup_err(f"Kbdctrl fail: {e}")
                        window["-KBDCTRL-"].update("")
                        continue
                    window["-MONITOR-DISPLAY-"].print(
                        "Kbdctrl sent: " + cmd, colors=MonColors["kbdsent"]
                    )
                    window["-KBDCTRL-"].update("")
                    logger.debug(f"kbdctrl sent: {cmd}")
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
    thread_stop = True
    serial_thread.join()
    logger.debug("serial read thread joined")
if lora_serial:
    lora_serial.close()
    logger.debug("serial closed")
window.close()
logger.debug("window closed")
