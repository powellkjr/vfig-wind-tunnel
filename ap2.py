"""Async BLE protocol for the xTool SafetyPro AP2 V2."""

import asyncio
from dataclasses import dataclass
import re


PREFIX = bytes.fromhex("45 73 60 01")
RX = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"
TX = "6e400003-b5a3-f393-e0a9-e50e24dcca9e"
FILTERS = dict(zip("HIJKLS", ("pre", "medium", "carbon", "cloth", "formaldehyde", "HEPA")))


def encode(command, sequence):
    body = PREFIX + bytes([sequence]) + command.encode("ascii") + b"\n"
    return b"\xf0" + body + bytes([sum(body) & 127, 247])


class ReplyStream:
    def __init__(self):
        self.buffer = b""

    def feed(self, chunk):
        self.buffer += bytes(chunk)
        while self.buffer:
            end = self.buffer.find(b"\xf7")
            start = self.buffer.rfind(b"\xf0", 0, end + 1 if end >= 0 else len(self.buffer))
            if end < 0:
                self.buffer = self.buffer[start:] if start >= 0 and len(self.buffer) - start <= 512 else b""
                break
            frame, self.buffer = self.buffer[start:end + 1], self.buffer[end + 1:]
            body = frame[1:-2]
            if (start >= 0 and body.startswith(PREFIX) and body.endswith(b"\n")
                    and len(body) > 6 and (sum(body) & 127) == frame[-2]):
                try:
                    yield body[5:-1].decode("ascii")
                except UnicodeDecodeError:
                    continue


@dataclass(frozen=True)
class AP2Status:
    gear: int
    mode: int
    firmware: str
    filters: dict


def parse_status(reply):
    code, *fields = reply.split()
    values = {field[0]: field[1:] for field in fields}
    if code != "M9033" or values.get("A") not in ("0", "1", "2", "3", "4"):
        raise ValueError(f"Invalid AP2 status: {reply}")
    filters = {}
    for key, name in FILTERS.items():
        value = values.get(key, "")
        if re.fullmatch(r"[0-9]{1,3}", value) and 1 <= int(value) <= 100:
            filters[name] = int(value)
    return AP2Status(int(values["A"]), int(values["D"]), values["V"], filters)


class AP2:
    def __init__(self, address, timeout=8, pair=False):
        self.address = address
        self.timeout = timeout
        self.pair = pair
        self.client = None

    async def __aenter__(self):
        from bleak import BleakClient, BleakScanner

        device = await BleakScanner.find_device_by_address(self.address, timeout=self.timeout)
        if device is None:
            raise ConnectionError(f"AP2 {self.address} is not advertising")
        self.client = BleakClient(device, timeout=self.timeout)
        self.sequence = 0
        self.next_write = 0
        self.stream = ReplyStream()
        self.replies = asyncio.Queue()
        try:
            await asyncio.wait_for(self.client.connect(), self.timeout)
            if self.pair:
                paired = await asyncio.wait_for(self.client.pair(), self.timeout)
                if paired is False:
                    raise ConnectionError("AP2 pairing did not complete")
            await asyncio.wait_for(self.client.start_notify(TX, self._receive), self.timeout)
            await self._request("M99", lambda reply: reply.startswith("M99 V"))
        except BaseException:
            await self.__aexit__(None, None, None)
            raise
        return self

    async def __aexit__(self, *_):
        if self.client is not None:
            try:
                await asyncio.wait_for(self.client.disconnect(), self.timeout)
            finally:
                self.client = None

    def _receive(self, _, data):
        for reply in self.stream.feed(data):
            self.replies.put_nowait(reply)

    async def _request(self, command, matches):
        loop = asyncio.get_running_loop()
        await asyncio.sleep(max(0, self.next_write - loop.time()))
        while not self.replies.empty():
            self.replies.get_nowait()
        packet = encode(command, self.sequence)
        self.sequence = self.sequence % 126 + 1
        characteristic = self.client.services.get_characteristic(RX)
        if characteristic is None:
            raise ConnectionError("AP2 command characteristic is missing")
        await asyncio.wait_for(self.client.write_gatt_char(
            characteristic, packet, response="write" in characteristic.properties), self.timeout)
        self.next_write = loop.time() + 0.3
        deadline = loop.time() + self.timeout
        while True:
            reply = await asyncio.wait_for(self.replies.get(), max(0, deadline - loop.time()))
            if matches(reply):
                return reply

    async def status(self):
        return parse_status(await self._request("M9033", lambda reply: reply.startswith("M9033 ")))

    async def set_gear(self, gear):
        if type(gear) is not int or gear not in range(5):
            raise ValueError("AP2 gear must be 0–4")
        await self._request(f"M9039 A{gear}", lambda reply: reply.startswith("M9039 "))
        status = await self.status()
        if status.gear != gear:
            raise RuntimeError(f"AP2 reported gear {status.gear} after requesting {gear}")
        return status
