import asyncio
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

from ap2 import AP2, RX, TX, ReplyStream, encode, parse_status
from equipment import Equipment
from usb_power import USBPower


class AP2Tests(unittest.TestCase):
    def test_reference_frames(self):
        self.assertEqual(encode("M99", 0).hex(), "f045736001004d39390a62f7")
        self.assertEqual(encode("M9039 A0", 0).hex(), "f045736001004d393033392041300a56f7")
        self.assertEqual(encode("M9039 A4", 0).hex(), "f045736001004d393033392041340a5af7")

    def test_fragmented_and_corrupt_replies(self):
        status = "M9033 V40.212.003.4528.01 B01 A1 D0 H0 I0 J54 K0 L0 S0"
        packet = encode(status, 5)
        corrupt = packet[:-2] + bytes([packet[-2] ^ 1, packet[-1]])
        stream = ReplyStream()
        self.assertEqual(list(stream.feed(b"junk" + corrupt + packet[:12])), [])
        replies = list(stream.feed(packet[12:] + encode("M99 V1 B01", 6)))
        self.assertEqual(replies, [status, "M99 V1 B01"])
        self.assertEqual(parse_status(replies[0]).filters, {"carbon": 54})
        self.assertEqual(parse_status(replies[0]).gear, 1)

    def test_command_requires_reported_gear(self):
        class FakeAP2(AP2):
            async def _request(self, command, matches):
                reply = "M9039 A2 D0" if command.startswith("M9039") else "M9033 V1 A1 D0"
                assert matches(reply)
                return reply

        with self.assertRaisesRegex(RuntimeError, "reported gear 1"):
            asyncio.run(FakeAP2("test").set_gear(2))

    def test_explicit_pairing_and_gatt_handshake(self):
        events = []

        class Client:
            def __init__(self, device, timeout):
                self.rx = SimpleNamespace(properties=["write-without-response"])
                self.services = SimpleNamespace(get_characteristic={RX: self.rx}.get)

            async def connect(self):
                events.append("connect")

            async def pair(self):
                events.append("pair")
                return True

            async def start_notify(self, uuid, callback):
                self.callback = callback
                events.append(uuid)

            async def write_gatt_char(self, characteristic, packet, response):
                assert characteristic == self.rx and response is False
                reply = "M99 V1 B01" if packet == encode("M99", 0) else "M9033 V1 A0 D0"
                self.callback(TX, encode(reply, 0))

            async def disconnect(self):
                events.append("disconnect")

        async def diagnose():
            async with AP2("test", pair=True) as ap2:
                return await ap2.status()

        bleak = SimpleNamespace(
            BleakClient=Client, BleakScanner=SimpleNamespace(find_device_by_address=AsyncMock(return_value="test")),
        )
        with patch.dict("sys.modules", {"bleak": bleak}):
            self.assertEqual(asyncio.run(diagnose()).gear, 0)
        self.assertEqual(events, ["connect", "pair", TX, "disconnect"])


class USBTests(unittest.TestCase):
    @patch("usb_power.subprocess.run")
    def test_setting_uses_exact_hub_and_new_report(self, run):
        hub = USBPower("1-2.3", "2109:2822", {"laser": 1, "led": 2})
        old = "Current status for hub 1-2.3 [2109:2822 USB hub]\n  Port 2: 0100 power\n"
        new = "New status for hub 1-2.3 [2109:2822 USB hub]\n  Port 2: 0000 off\n"
        run.return_value = SimpleNamespace(stdout=old + new)
        self.assertFalse(hub.port_power("led", False))
        self.assertEqual(run.call_args.args[0], [
            "uhubctl", "-e", "-l", "1-2.3", "-n", "2109:2822", "-p", "2", "-a", "off",
        ])
        run.return_value.stdout = old
        with self.assertRaises(RuntimeError):
            hub.port_power("led", False)

    def test_rejects_duplicate_ports_and_root_hub(self):
        with self.assertRaises(ValueError):
            USBPower("1-2.3", "2109:2822", {"laser": 1, "led": 1})
        with self.assertRaises(ValueError):
            USBPower("1", "1d6b:0002", {"led": 1})


class EquipmentTests(unittest.TestCase):
    def test_simulated_mode_guard_and_independent_ports(self):
        equipment = Equipment({}, simulated=True, inline_fan_off=False)
        self.assertIsNotNone(equipment.set_gear(1, "outdoor"))
        self.assertEqual(equipment.demo_gear(), 0)
        self.assertIsNone(equipment.set_gear(4, "indoor"))
        self.assertFalse(equipment.can_enter_outdoor())
        self.assertIsNone(equipment.set_gear(0, "indoor"))
        self.assertTrue(equipment.can_enter_outdoor())
        equipment.set_usb("laser", True)
        equipment.set_usb("led", True)
        equipment.set_usb("laser", False)
        self.assertEqual(equipment.usb, {"laser": False, "led": True})

    def test_live_laser_requires_startup_off_report(self):
        equipment = Equipment(
            {"usb": {"location": "1-2", "vid_pid": "2109:2822", "ports": {"laser": 1}}},
            simulated=False, inline_fan_off=False,
        )
        self.assertIsNotNone(equipment.set_usb("laser", True))
        self.assertTrue(equipment.usb_commands.empty())
        equipment.usb["laser"] = False
        self.assertIsNone(equipment.set_usb("laser", True))
        self.assertEqual(equipment.usb_commands.get_nowait(), ("laser", True))
