"""Check one USB hub port with a USB meter or a simple USB-powered LED."""

import argparse

from usb_power import USBPower


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("location")
    parser.add_argument("vid_pid")
    parser.add_argument("port", type=int)
    parser.add_argument("action", choices=("status", "on", "off"))
    args = parser.parse_args()
    hub = USBPower(args.location, args.vid_pid, {"led": args.port})
    state = hub.port_power("led", {"status": None, "on": True, "off": False}[args.action])
    print(f"Hub reports port power {'on' if state else 'off'}. Verify voltage at the port.")
