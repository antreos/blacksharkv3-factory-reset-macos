#!/usr/bin/env python3
"""Factory-reset a Razer BlackShark V3 from macOS (or any OS with hidapi).

Setup:
    brew install hidapi
    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install hidapi

Usage:
    python3 blackshark_v3_reset.py            # probe only: reads battery level
    python3 blackshark_v3_reset.py --reset    # send the factory reset

The headset must be switched on and visible to macOS
"""
import argparse
import sys
import time

VENDOR_ID = 0x1532
PID_DONGLE = 0x057A   # 2.4 GHz dongle 
PID_WIRED = 0x0579    # headset connected via USB cable instead of dongle (-> untested)

HID_INTERFACE = 5         
HID_USAGE_PAGE = 0xFF14  
REPORT_ID = 0x02
REPORT_LEN = 64
TRANSACTION_ID = 0x60
ROUTE_TO_HEADSET = 0x80   # byte 9 when a dongle forwards to the headset

# Command descriptors are [command id, 0 = request, payload length].
CMD_GET_BATTERY = (0x21, 0x00, 0x00)     # "Get Battery Status"
CMD_FACTORY_RESET = (0xEF, 0x00, 0x01)   # "Factory Reset"

STATUS = {
    0: "new command",
    1: "busy",
    2: "successful",
    3: "failure",
    4: "no response (timeout)",
    5: "not supported",
}


def checksum(packet):
    """XOR of bytes 0..61, stored in byte 62."""
    value = 0
    for b in packet[:REPORT_LEN - 2]:
        value ^= b
    return value


def build_packet(cmd, data=b"", via_dongle=True):
    """Build one 64-byte request."""
    p = bytearray(REPORT_LEN)
    p[0] = REPORT_ID
    p[2] = TRANSACTION_ID
    p[6] = len(cmd) + len(data) + 1
    p[9] = ROUTE_TO_HEADSET if via_dongle else 0x00
    p[10:10 + len(cmd)] = bytes(cmd)
    p[10 + len(cmd):10 + len(cmd) + len(data)] = data
    p[REPORT_LEN - 2] = checksum(p)
    return bytes(p)


def parse_reply(packet, cmd):
    """Return a dict for the reply to `cmd`, or None if `packet` is something else."""
    if len(packet) != REPORT_LEN or packet[0] != REPORT_ID:
        return None
    if packet[2] != TRANSACTION_ID or packet[10] != cmd[0] or packet[11] != 0x01:
        return None
    status = packet[1]
    length = packet[12]
    return {
        "status": status,
        "status_text": STATUS.get(status, f"unknown ({status})"),
        "ok": status == 2,
        "data": list(packet[13:13 + length]),
        "checksum_ok": checksum(packet) == packet[REPORT_LEN - 2],
    }


def describe_event(packet):
    """Name the unsolicited reports we care about after a reset."""
    if len(packet) == REPORT_LEN and packet[0] == REPORT_ID and packet[11] == 0x02:
        if packet[10] == 0x20:
            return "headset " + ("connected" if packet[13] else "disconnected")
        return f"event 0x{packet[10]:02x}, data {list(packet[13:13 + packet[12]])}"
    return None


def find_device(hid):
    """Pick the HID path to talk to, plus whether it is the dongle."""
    for pid, via_dongle in ((PID_DONGLE, True), (PID_WIRED, False)):
        entries = hid.enumerate(VENDOR_ID, pid)
        if not entries:
            continue

        def rank(e):
            if e.get("usage_page") == HID_USAGE_PAGE:
                return 0
            if e.get("interface_number") == HID_INTERFACE:
                return 1
            return 2

        entries.sort(key=rank)
        seen, paths = set(), []
        for e in entries:
            if e["path"] not in seen:
                seen.add(e["path"])
                paths.append(e["path"])
        return paths, via_dongle, pid
    return [], None, None


def transact(dev, cmd, via_dongle, data=b"", tries=3):
    """Send `cmd` and wait for its reply (write, 30 ms, read)."""
    request = build_packet(cmd, data, via_dongle)
    for _ in range(tries):
        written = dev.write(request)
        if written < 0:
            raise OSError("HID write failed")
        time.sleep(0.03)
        deadline = time.time() + 1.0
        while time.time() < deadline:
            raw = bytes(dev.read(REPORT_LEN, 200))
            if not raw:
                continue
            reply = parse_reply(raw, cmd)
            if reply is None:
                continue          # an unrelated event report
            if reply["status"] in (1, 3):
                break             # busy / failure: resend
            return reply
    return None


def open_and_probe(hid, paths, via_dongle):
    """Open the first path that answers a harmless battery query."""
    last_error = None
    for path in paths:
        dev = hid.device()
        try:
            dev.open_path(path)
            dev.set_nonblocking(0)
            reply = transact(dev, CMD_GET_BATTERY, via_dongle)
            if reply and reply["ok"]:
                return dev, reply
            last_error = "no valid reply to the battery query"
        except OSError as exc:
            last_error = str(exc)
        dev.close()
    raise SystemExit(
        f"Found the device but could not talk to it ({last_error}).\n"
        "Check that the headset is on, \n"
        "device, and that your terminal has Input Monitoring permission\n"
        "(System Settings > Privacy & Security)."
    )


def main():
    ap = argparse.ArgumentParser(description="Razer BlackShark V3 factory reset")
    ap.add_argument("--reset", action="store_true", help="send the factory reset")
    ap.add_argument("--yes", action="store_true", help="skip the confirmation prompt")
    args = ap.parse_args()

    try:
        import hid
    except ImportError:
        raise SystemExit("Missing module: run  python3 -m pip install hidapi")

    paths, via_dongle, pid = find_device(hid)
    if not paths:
        raise SystemExit("No BlackShark V3 found (looked for 1532:057a and 1532:0579).")
    print(f"Found 1532:{pid:04x} ({'2.4 GHz dongle' if via_dongle else 'USB cable'})")

    dev, battery = open_and_probe(hid, paths, via_dongle)
    try:
        level = battery["data"][0] if battery["data"] else "?"
        print(f"Headset answers. Battery: {level}%")

        if not args.reset:
            print("Probe only. Run again with --reset to factory-reset the headset.")
            return 0

        if not args.yes:
            answer = input("This erases all custom settings stored on the headset. "
                           "Type RESET to continue: ")
            if answer.strip() != "RESET":
                print("Cancelled.")
                return 1

        reply = transact(dev, CMD_FACTORY_RESET, via_dongle)
        if reply is None:
            print("No reply to the factory reset command.")
            return 2
        print(f"Factory reset reply: {reply['status_text']}")
        if not reply["ok"]:
            return 2

        print("Watching for the headset to drop off and come back (25 s)...")
        deadline = time.time() + 25
        try:
            while time.time() < deadline:
                event = describe_event(bytes(dev.read(REPORT_LEN, 500)))
                if event:
                    print("  " + event)
        except OSError:
            print("  USB device went away (expected if it restarts on a cable).")
        return 0
    finally:
        dev.close()


if __name__ == "__main__":
    sys.exit(main())
