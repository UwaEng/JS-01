import serial
from serial.tools import list_ports
import FreeSimpleGUI as sg
import typing
from time import sleep
import threading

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


# ui settings

THEME = "SystemDefaultForReal"
UIFONT = ("Arial", 12)
UIFONTSMALL = ("Arial", 11)
MONOFONT = ("Courier New", 12)

# layout

portlist = get_ports()
lora_serial = None
serial_thread = threading.Thread(target=serial_read_thread, daemon=True)
serial_setup_frame = sg.Frame(
    "Serial Setup",
    [
        [
            sg.Combo(
                portlist,
                enable_events=True,
                font=UIFONT,
                expand_x=True,
                key="-SELECTPORT-",
            ),
        ],
        [
            sg.Button("Refresh", font=UIFONT, key="-REFRESHPORTS-"),
            sg.Button("Open", font=UIFONT, key="-TOGGLESERIAL-"),
        ],
    ],
)
monitor_frame = sg.Frame(
    "Monitor",
    [
        [
            sg.Multiline(
                autoscroll=True,
                font=MONOFONT,
                disabled=True,
                no_scrollbar=False,
                size=(30, 20),
                key="-MONITORDISPLAY-",
            )
        ],
        [
            sg.Multiline(
                font=MONOFONT,
                no_scrollbar=True,
                size=(30, 1),
                expand_x=True,
                key="-SENDCMD-",
            )
        ],
    ],
)

controller_frame = sg.Frame("Controller", [])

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
                        sg.popup_ok(
                            f"Serial close fail: {e}", title="Error", font=UIFONTSMALL
                        )
                        continue
                if not lora_serial.is_open:
                    # success
                    window["-TOGGLESERIAL-"].update("Open")
                    lora_serial = None
                    serial_thread.join(timeout=1)
            else:
                # is closed
                # try to open serial
                if not values["-SELECTPORT-"]:
                    sg.popup_ok("Port not selected", title="Error", font=UIFONTSMALL)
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
                    sg.popup_ok(
                        f"Serial open fail: {e}", title="Error", font=UIFONTSMALL
                    )
                    continue
                if lora_serial and lora_serial.is_open:
                    # success
                    window["-TOGGLESERIAL-"].update("Close")
                    serial_thread.start()
        case "Return:36":
            if window.find_element_with_focus().Key == "-SENDCMD-":
                # send cmd
                text = values["-SENDCMD-"]
                dat = text.rstrip("\r\n") + "\n"
                if lora_serial and lora_serial.is_open:
                    try:
                        lora_serial.write(bytes(dat, "ascii"))
                    except Exception as e:
                        sg.popup_ok(
                            f"Send command fail: {e}",
                            title="Error",
                            font=UIFONTSMALL,
                        )
                else:
                    sg.popup_ok("Port not selected or not open")
                window["-SENDCMD-"].update("")
        case "-READTHRD-RECEIVE-":
            window["-MONITORDISPLAY-"].print(values[event])

# cleanup
serial_thread.join(timeout=1)
if lora_serial:
    lora_serial.close()
window.close()
