# OSC Simulator

A simple, modern desktop application for sending Open Sound Control (OSC) messages.

![Screenshot](screenshot.png)

## Features

- Send OSC messages to any IP and port
- Supports multiple data types: String, Integer, Float, Boolean, Bang
- Real-time message log with color-coded status
- Clean, dark-themed modern UI
- Keyboard shortcut (Enter) to send

## Download

Grab the latest `.exe` from the [Releases](../../releases) page — no installation or Python required.

## Running from source

```bash
pip install python-osc customtkinter
python osc_sender.py
```

## Building the exe

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "OSC_Simulator" --icon=osc_icon.ico --add-data "osc_icon.ico;." osc_sender.py
```

The exe will be in the `dist/` folder.

## Credits

**gz.oscsimulator**

## License

MIT
