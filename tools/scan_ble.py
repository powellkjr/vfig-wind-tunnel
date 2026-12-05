"""List BLE advertisements for AP2 and smoke remote identification."""

import argparse
import asyncio


async def scan(seconds):
    from bleak import BleakScanner

    for device, advertisement in (await BleakScanner.discover(
        timeout=seconds, return_adv=True
    )).values():
        print(device.address, advertisement.rssi, advertisement.local_name or device.name or "(unnamed)",
              *advertisement.service_uuids)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, default=12)
    asyncio.run(scan(parser.parse_args().seconds))
