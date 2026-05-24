import threading
import FreeSimpleGUI as sg
import serial
import layout
import func
from func import myerrpop
import logging
import time

# global vars

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("uwactrl")
FAKESERIAL = True  # fake serial for debug purposes, outputs to logger debug level, choosing any port will do

# serial
portlist = func.get_ports()  # list of available ports
ser = None  # serial.Serial


def serial_read_thread_func():
    while ser:
        try:
            if ser.in_waiting > 0:
                dat = ser.readline().decode("ascii", errors="replace").strip()
                window.write_event_value("-READTHRD-RECEIVE-", dat + "\n")
        except Exception as e:
            window.write_event_value("-READTHRD-ERROR-", e)
    time.sleep(0.05)


def getColor(dat: str) -> str:
    color = layout.monColors["other"]
    match dat[0]:
        case "E":
            color = layout.monColors["error"]
        case "C":
            color = layout.monColors["copy"]
    return color


ser_read_thread = threading.Thread(target=serial_read_thread_func, daemon=True)

START_GAP = 0.2
INACTIVITY_STOP = 0.51  # still used for inactivity fallback
GRACE_MS = 50  # milliseconds to wait after release before stopping


# the ending char for commands
CMD_ENDCHAR = "\n"

# normal bindings that sends command when pressed
normal_binds = {"p": ["P"]}

# special long press bindings that can send start and stop commands
long_binds = {
    # key: (start_cmds, stop_cmds)
    "w": (["Smp1", "Svp255"], ["Smp0"]),  # forward
    "s": (["Smp2", "Svp255"], ["Smp0"]),  # back
    "a": (["Smf1", "Svf255"], ["Smf0"]),  # left
    "d": (["Smf2", "Svf255"], ["Smf0"]),  # right
}

# store if long binds are started, dict[bool]
lbind_is_started = {}
for key in long_binds:
    lbind_is_started[key] = False

# store long press last press time, dict[float|int]
lbind_last_press_time = {}
for key in long_binds:
    lbind_last_press_time[key] = 0.0

# long press timers, dict[threading.Timer]
lbind_stop_timer = {}
for key in long_binds:
    lbind_stop_timer[key] = None

assert (
    set(long_binds.keys())
    == set(lbind_is_started.keys())
    == set(lbind_last_press_time.keys())
    == set(lbind_stop_timer.keys())
)

state_lock = threading.Lock()


def cancel_stop_timer(key: str):
    global lbind_stop_timer
    timer = lbind_stop_timer[key]
    if timer and timer.is_alive():
        lbind_stop_timer[key].cancel()
    lbind_is_started[key] = None


def schedule_stop(key: str):
    # called after key release
    global lbind_is_started, lbind_stop_timer

    def delayed_stop():
        global lbind_is_started, lbind_stop_timer
        with state_lock:
            if lbind_is_started[key]:
                # Only stop if no new press arrived during grace period
                lbind_is_started[key] = False
                logger.info(f"key {key} stopped")
                if ser and ser.is_open:
                    for _, cmd in long_binds[key]:
                        ser.write(bytes(cmd, "ascii"))
                window["-MONITOR-"].print(  # type: ignore
                    "Kbctrl Sent: " + "stop" + "\n",
                    colors=layout.monColors["manualsent"],
                    end="",
                )
        lbind_stop_timer[key] = None

    cancel_stop_timer(key)
    stop_timer = threading.Timer(GRACE_MS / 1000.0, delayed_stop)
    stop_timer.daemon = True
    stop_timer.start()
    lbind_stop_timer[key] = stop_timer


# setup window

window = sg.Window("uwactrl", layout=layout.layout, finalize=True)

window["-SENDCMD-"].bind("<Return>", "send")  # type: ignore
for key in normal_binds:
    window["-KBDCTRL-"].bind(f"<KeyPress-{key}>", f"{key}-nbind")  # type: ignore
for key in long_binds:
    window["-KBDCTRL-"].bind(f"<KeyPress-{key}>", f"{key}-press")  # type: ignore
    window["-KBDCTRL-"].bind(f"<KeyRelease-{key}>", f"{key}-release")  # type: ignore

while True:
    event, values = window.read()  # type: ignore

    match event:
        case sg.WIN_CLOSED | "Exit":
            break
        # === serial setup ===
        case "-REFRESHPORTS-":
            window["-SELECTPORT-"].update(values=func.get_ports())  # type: ignore

        case "-TOGGLESERIAL-":
            if (ser is None) or (not ser.is_open):
                # open serial
                if (ser is not None) and (ser.is_open):
                    myerrpop("serial is already open")
                    continue

                selected = values["-SELECTPORT-"]  # note that this value is a list
                if len(selected) < 1:
                    myerrpop("please select a port")
                    continue
                port = selected[0]

                try:
                    if FAKESERIAL:
                        ser = serial.serial_for_url("loop://", baudrate=9600)
                    else:
                        ser = serial.Serial(
                            port=port,
                            baudrate=9600,
                            bytesize=serial.EIGHTBITS,
                            parity=serial.PARITY_NONE,
                            stopbits=serial.STOPBITS_ONE,
                            timeout=1,
                        )
                    ser_read_thread.start()
                except serial.SerialException as e:
                    myerrpop(f"failed to open serial on port {port}, baud {9600}: {e}")
                    continue
                logger.info(f"started serial on port {ser.port}, baud {ser.baudrate}")

                window["-TOGGLESERIAL-"].update("Close")  # type: ignore
            else:
                # close serial
                if ser is not None:
                    if not ser.is_open:
                        myerrpop("serial is not open")
                        continue
                    ser.close()
                    ser = None
                else:
                    logger.warning("closed serial when serial is None")
                window["-TOGGLESERIAL-"].update("Open")  # type: ignore
                ser_read_thread.join(timeout=0.5)

        # === monitor ===
        case "-SENDCMD-send":
            if (ser is None) or not ser.is_open:
                myerrpop("serial not created")
                continue
            text = values["-SENDCMD-"]
            dat = text.rstrip("\r\n") + CMD_ENDCHAR
            try:
                ser.write(bytes(dat, "ascii"))
            except Exception as e:
                myerrpop(f"failed to send command: {e}")
                continue
            window["-MONITOR-"].print(  # type: ignore
                "Sent: " + dat, colors=layout.monColors["manualsent"], end=""
            )
            window["-SENDCMD-"].update("")  # type: ignore

        case "-CLEARMON-":
            window["-MONITOR-"].update("")  # type: ignore
        case "-READTHRD-RECEIVE-":
            rec = values["-READTHRD-RECEIVE-"]
            window["-MONITOR-"].print(rec, colors=getColor(rec), end="")  # type: ignore
        case "-READTHRD-ERROR-":
            err = values["-READTHRD-ERROR-"]
            logger.error(err)

    # === kbdctrl ===
    if event == "-KBDCTRL-":
        window["-KBDCTRL-"].update("")  # type: ignore
    if not ser or (ser and not ser.is_open):
        myerrpop("serial not open")
    match event.split("-")[1:]:
        case ["KBDCTRL", key, "nbind"]:
            window["-KBDCTRL-"].update("")  # type: ignore
            pass
        case ["KBDCTRL", key, "press"]:
            window["-KBDCTRL-"].update("")  # type: ignore
            if not values["-ENABLEKBDCTRL-"]:
                continue
            now = time.monotonic()
            with state_lock:
                if not lbind_is_started[key]:
                    if (now - lbind_last_press_time[key]) >= START_GAP:
                        lbind_is_started[key] = True
                        cmds = long_binds[key]

                        for cmd in cmds[0]:
                            try:
                                ser.write(bytes(cmd, "ascii"))  # type: ignore
                            except serial.SerialException as e:
                                myerrpop(f"failed to write to serial: {e}")
                                continue
                            window["-MONITOR-"].print(  # type: ignore
                                "Kbctrl Sent: " + cmd + "\n",
                                colors=layout.monColors["manualsent"],
                                end="",
                            )
                        logger.info(f"key {key} started")
                    last_press_time = now
                else:
                    # Already started: reset timers and cancel any pending stop
                    last_press_time = now
                    cancel_stop_timer(key)  # you pressed again – don't stop
        case ["KBDCTRL", key, "release"]:
            if lbind_is_started[key]:
                schedule_stop(key)  # start grace period countdown


# cleanup & exit
# close serial
if (ser is not None) and ser.is_open:
    ser.close()
