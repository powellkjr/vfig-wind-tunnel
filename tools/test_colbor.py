"""Capture BLE observations while checking a COLBOR CF3 V2 and its remote."""

import argparse
import asyncio
from collections import Counter
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import platform
from time import monotonic


GUIDED_PHASES = (
    ("baseline", "Turn the COLBOR off and leave the remote idle."),
    ("unit-on", "Turn the COLBOR on and leave the remote idle."),
    ("remote-activity", "Keep the COLBOR on and have the factory remote ready."),
)


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def run_capture(args, output):
    started = monotonic()

    def record(event, **data):
        line = dict(event=event, utc=timestamp(), elapsed_s=round(monotonic() - started, 3), **data)
        output.write(json.dumps(line) + "\n")
        output.flush()

    try:
        bleak_version = version("bleak")
    except PackageNotFoundError:
        bleak_version = None
    phases = GUIDED_PHASES if args.guided else ((args.label, None),)
    record("start", phases=[label for label, _ in phases], scan_seconds=args.seconds,
           connect_address=args.connect, platform=platform.system(), bleak_version=bleak_version)
    label = None
    try:
        with asyncio.Runner() as runner:
            for label, prompt in phases:
                if prompt:
                    input(f"\n{prompt} Press Enter when ready. ")
                if not runner.run(capture(args.seconds, label, args.connect, record,
                                          remote_prompt=args.guided and label == "remote-activity")):
                    return 1
    except (EOFError, KeyboardInterrupt):
        record("interrupted", label=label)
        print("\nCapture stopped. The file contains observations collected so far.")
        return 130
    record("complete")
    return 0


async def capture(seconds, label, connect, emit, *, remote_prompt=False):
    def record(event, **data):
        emit(event, label=label, **data)

    devices = {}
    counts = Counter()

    def observed(device, advertisement):
        address = device.address.casefold()
        devices[address] = (device, advertisement)
        counts[address] += 1
        record("advertisement", address=device.address, device_name=device.name,
               local_name=advertisement.local_name, rssi_dbm=advertisement.rssi,
               tx_power_dbm=advertisement.tx_power, service_uuids=advertisement.service_uuids,
               manufacturer_data_hex={f"0x{key:04x}": value.hex()
                                      for key, value in advertisement.manufacturer_data.items()},
               service_data_hex={key: value.hex() for key, value in advertisement.service_data.items()})

    stage = "scan"
    try:
        from bleak import BleakClient, BleakScanner

        record("phase_start")
        async with BleakScanner(detection_callback=observed):
            print(f"Scan active for {seconds} seconds ({label}).", flush=True)
            if remote_prompt:
                print("Use the factory remote now. Choose a button that does not start fog.", flush=True)
            await asyncio.sleep(seconds)
        summary = []
        for address, (device, advertisement) in sorted(
            devices.items(), key=lambda item: item[1][1].rssi, reverse=True,
        ):
            entry = dict(address=device.address, name=advertisement.local_name or device.name,
                         last_rssi_dbm=advertisement.rssi, observations=counts[address])
            summary.append(entry)
            print(f"{entry['address']}  {entry['last_rssi_dbm']:>4} dBm  "
                  f"{entry['name'] or '(unnamed)'}  ({entry['observations']} observations)")
        record("scan_complete", devices=summary, observations=sum(counts.values()))
        print(f"Observed {len(summary)} BLE device(s).")
        if connect:
            stage = "connect"
            target = devices.get(connect.casefold())
            if target is None:
                raise ConnectionError(f"{connect} did not appear during this scan")
            await inspect_gatt(BleakClient, target[0], record)
    except Exception as exc:
        record("error", stage=stage, error_type=type(exc).__name__, message=str(exc))
        print(f"{stage} failed: {type(exc).__name__}: {exc}")
        return False
    return True


async def inspect_gatt(client_type, device, record):
    timeout = 12
    client = client_type(device, timeout=timeout)
    record("connect_attempt", address=device.address, timeout_s=timeout)
    try:
        await asyncio.wait_for(client.connect(), timeout)
        if not client.is_connected:
            raise ConnectionError("BLE connection was not established")
        record("connected", address=device.address)
        services = [
            {
                "uuid": service.uuid, "handle": service.handle, "description": service.description,
                "characteristics": [
                    {
                        "uuid": characteristic.uuid, "handle": characteristic.handle,
                        "description": characteristic.description,
                        "properties": list(characteristic.properties),
                        "descriptors": [{"uuid": descriptor.uuid, "handle": descriptor.handle}
                                        for descriptor in characteristic.descriptors],
                    }
                    for characteristic in service.characteristics
                ],
            }
            for service in client.services
        ]
        record("gatt_inventory", address=device.address, services=services)
        print(f"Connected to {device.address}. Captured {len(services)} GATT service(s).")
    finally:
        if client.is_connected:
            await asyncio.wait_for(client.disconnect(), timeout)
            record("disconnected", address=device.address)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--guided", action="store_true", help="Run all three COLBOR scans with prompts")
    mode.add_argument("--label", help="Label a single scan or connection test")
    parser.add_argument("--seconds", type=int, default=25, help="Duration of each scan (default: 25)")
    parser.add_argument("--connect", metavar="ADDRESS", help="Inspect services on this observed BLE address")
    parser.add_argument("--output", type=Path, required=True, help="New JSON Lines capture file")
    args = parser.parse_args()
    if args.seconds < 1:
        parser.error("--seconds must be positive")
    if args.guided and args.connect:
        parser.error("--connect requires a single scan with --label")
    try:
        with args.output.open("x", encoding="utf-8") as output:
            print(f"Capture file: {args.output.resolve()}", flush=True)
            return run_capture(args, output)
    except KeyboardInterrupt:
        return 130
    except OSError as exc:
        print(f"Capture file error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
