"""Read AP2 V2 status or explicitly exercise one fan setting."""

import argparse
import asyncio
from dataclasses import asdict
import json

from ap2 import AP2


async def diagnose(args):
    async with AP2(args.address, timeout=15, pair=args.pair) as ap2:
        status = await ap2.status()
        if args.gear is not None:
            status = await ap2.set_gear(args.gear)
        print(json.dumps(asdict(status), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("address")
    parser.add_argument("--pair", action="store_true", help="Bond once while AP2 is in pairing mode")
    parser.add_argument("--gear", type=int, choices=range(5))
    parser.add_argument("--inline-fan-off", action="store_true")
    args = parser.parse_args()
    if args.gear and not args.inline_fan_off:
        parser.error("Physically switch off the inline fan and pass --inline-fan-off before starting AP2")
    asyncio.run(diagnose(args))
