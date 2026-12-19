# blacksharkv3-factory-reset-macos
This python script enables you to do a factory reset on a Razer Blackshark V3 as the synapse software has no support on MacOS. For me this also fixed on MacOS that the "Blackshark V3 - Game" Device had no sound output, after reset sound worked again on both. 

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
