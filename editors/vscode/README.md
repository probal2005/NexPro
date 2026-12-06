<p align="center">
  <img src="https://raw.githubusercontent.com/probal2005/NexPro/v13.0.0/web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# NexPro for VS Code

NexPro syntax highlighting for `.pa` files, plus a command to check the active
file and its project using the installed NexPro CLI.

## Install

1. Install the NexPro CLI with Python 3.11 or later. See the
   [CLI installation guide](https://github.com/probal2005/NexPro/blob/main/docs/HELP.md).
2. Download `nexpro-13.0.0.vsix` from the
   [NexPro 13.0.0 release](https://github.com/probal2005/NexPro/releases/tag/v13.0.0).
3. Run `code --install-extension nexpro-13.0.0.vsix`, or choose
   **Extensions → … → Install from VSIX…**.

Open a `.pa` file and select **NexPro: Check Syntax** from the Command Palette.
The command saves the file and runs `nexpro check --json --project`. Open the
**Problems** panel for syntax, import, export, and static type diagnostics
from the entry file and native test files. Import and export diagnostics
include hints where available. Use the NexPro 13.0 CLI or a newer build.

Trusted workspaces also check on save. Set `nexpro.checkOnSave` to `false`
to use only the manual command. If VS Code cannot find the CLI, set
`nexpro.executablePath` in User Settings to the executable in your Python
environment. Paths containing spaces are passed directly to the executable.

Use **NexPro: Run with Trace** with CLI 1.9 or later to see executed
source locations and function names in the integrated terminal.


## Debug a program

Set a breakpoint in a `.pa` file and use **Run and Debug → NexPro**. The
debugger supports Continue, Step In, and viewing the current local and
global variables. To supply input, add an `input` string to the launch
configuration with one line for each `input()` call.
