from cx_Freeze import setup, Executable

setup(
    name="UwaCtrl",
    description="Uwabot GUI controller",
    executables=[Executable("uwactrl.py", base="gui")],
)
