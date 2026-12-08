Fish Tales live PAC colour on Windows

This bridge takes the place of dmdext.exe server. It receives the same
ESP32 WebSocket messages, decodes the four shades and calls Freezy's
DmdDevice64.dll. The ESP32 firmware and URL stay as they are.

Use 64-bit Python 3.12 and a complete Freezy 2.5.1-r21 x64 folder.
Keep the DLL and its bundled dependencies together. Put your Fish Tales
PAC in altcolor\ft_l5 inside that folder. Use the actual PAC's ROM folder
name with --rom if it differs.

In that folder's DmdDevice.ini, enable colorize under [global] and the
virtual display under [virtualdmd]. Set vni.key under [global] only if
your PAC needs it. Use your existing key and keep it private. The bridge
does not include a PAC or key.

1. Copy this directory to Windows. Open PowerShell there.
2. Install the dependency into a local virtual environment.

   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt

3. Stop dmdext.exe server with Ctrl+C, freeing port 8765.
4. Run the bridge, substituting the path to your Freezy folder.

   .\.venv\Scripts\python.exe .\bridge.py --freezy-dir "C:\Path\To\dmdext-v2.5.1-SNAPSHOT-r21-x64"

   The default listener is ws://192.0.2.1:8765/dmd. If Windows
   Firewall prompts for access, allow it on the private network only.
   Keep the listener on the local network.

5. Wait for the TTGO to reconnect. The console reports when it submits
   the first frame. Look for a PAC load message in Freezy's log and
   check that known Fish Tales scenes show their expected colours.
   A frame count proves delivery to the DLL, not that the PAC matched.
6. Use Ctrl+C to stop the bridge. You can then restart your usual
   dmdext.exe server command on the same port.

The protocol and listener can be tested off Windows. Loading the exact
Windows DLL and matching the live frames to the PAC require a PC test.
