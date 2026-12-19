# blacksharkv3-factory-reset-macos
This unofficial, independent python script enables you to do a factory reset on a Razer Blackshark V3 as the synapse software has no support on MacOS. For me this also fixed on MacOS that the "Blackshark V3 - Game" Device had no sound output, after reset sound worked again on both. 

Setup:
    ``brew install hidapi`` then
    
    python3 -m venv .venv
    
    source .venv/bin/activate
    
    python3 -m pip install hidapi
    

Usage:
```
python3 blackshark_v3_reset.py            # probe only: reads battery level
python3 blackshark_v3_reset.py --reset    # send the factory reset
```

The headset must be switched on and visible to macOS

Please read this: 
## Disclaimer

This is an unofficial, independent project. It is not affiliated with,
endorsed by, or supported by Razer Inc. "Razer" and "BlackShark" are
trademarks of their owner and are used here only to identify the hardware
this tool talks to.

**Use at your own risk.** This tool sends a low-level factory reset command
to your headset, which erases the custom settings stored on the device. The
command was worked out by examining how the official software communicates
with the headset, not from any documentation. It may be incomplete or wrong
for your device, firmware version or connection type. Sending undocumented
commands to hardware can cause malfunction, data loss or permanent damage,
and may affect your manufacturer's warranty.

**No warranty.** This software comes with no warranty of any kind, whether
express or implied. That includes any implied warranty that it is of
merchantable quality, fit for a particular purpose, or free of infringement.

**No liability.** To the fullest extent permitted by applicable law, the
author and contributors accept no liability for any claim, damage or loss
arising from using or being unable to use this software. That includes
damaged or unusable hardware, lost settings or data, and any direct,
indirect, incidental or consequential damage.

**What has been tested.** Only this: Razer Blackshark V3, firmware
1.4.0.0, connected through the 2.4 GHz USB dongle (USB ID 1532:057a), on
macOS 27.3, using the Python script. The the USB-cable
mode (USB ID 1532:0579) have not been tested on real hardware. Other models,
firmware versions and operating systems are untested.

**No support.** This project is shared for interoperability and personal
use. There is no obligation to maintain it, fix problems or answer
questions. It contains no Razer software or firmware.

By using this software you accept these terms. If you do not agree, do not
use it.
