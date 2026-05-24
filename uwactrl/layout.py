import FreeSimpleGUI as sg
import func

# theme & layout

THEME = "Dark"
UIFONT = ("Arial", 12)
UIFONTSMALL = ("Arial", 11)
MONOFONT = ("Courier New", 13)

sg.theme(THEME)

monColors = {
    "bg": "black",
    "error": "red",
    "copy": "green",
    "manualsent": "blue",
    "kbdsent": "grey",
    "other": "white",
}

serial_setup_frame = sg.Frame(
    "Serial Setup",
    [
        [
            sg.Listbox(
                func.get_ports(),
                enable_events=True,
                font=UIFONT,
                size=(16, 3),
                tooltip="select from ports",
                key="-SELECTPORT-",
            )
        ],
        [
            sg.Button(
                "Refresh",
                font=UIFONT,
                tooltip="refresh ports list",
                key="-REFRESHPORTS-",
            ),
            sg.Button(
                "Open", font=UIFONT, tooltip="open selected port", key="-TOGGLESERIAL-"
            ),
        ],
    ],
)

kbdctrl_frame = sg.Frame(
    "KbdCtrl",
    [
        [
            sg.Checkbox(
                "Enable",
                font=UIFONT,
                default=False,
                enable_events=True,
                tooltip="enable keyboard control",
                key="-ENABLEKBDCTRL-",
            )
        ],
        [
            sg.Input(
                tooltip="focus here for kbdctrl",
                size=(16, 1),
                font=MONOFONT,
                enable_events=True,
                key="-KBDCTRL-",
            )
        ],
        [
            sg.Button(
                "Help",
                expand_x=True,
                font=UIFONT,
                tooltip="show current kbdctrl settings",
                key="-KBDCTRLSHOWHELP-",
            )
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
                background_color=monColors["bg"],
                size=(36, 20),
                key="-MONITOR-",
            )
        ],
        [
            sg.Input(
                font=MONOFONT,
                size=(30, 1),
                tooltip="send commands manually, enter to send",
                key="-SENDCMD-",
            ),
            sg.Button(
                "Clear",
                expand_x=True,
                font=UIFONT,
                tooltip="clear monitor",
                key="-CLEARMON-",
            ),
        ],
    ],
)

layout = [
    [
        sg.Column(
            [[serial_setup_frame], [kbdctrl_frame]],
            vertical_alignment="top",
            background_color=sg.theme_background_color(),  # damn sg api, doesn't apply the theme automatically
        ),
        # sg.VerticalSeparator(),
        sg.Column(
            [[monitor_frame]],
            vertical_alignment="top",
            background_color=sg.theme_background_color(),
        ),
    ]
]
