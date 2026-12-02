#!/usr/bin/env python3
"""Entry point for the Hill Cipher Cryptanalysis application (GUI by default, CLI when subcommands are passed)."""
import sys
from hill.cli import main as cli_main
from hill.gui import launch_gui

if __name__ == "__main__":
    if len(sys.argv) == 1 or "--gui" in sys.argv:
        launch_gui()
    else:
        cli_main()