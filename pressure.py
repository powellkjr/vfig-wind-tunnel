"""Raspberry Pi pressure acquisition. A single worker owns the I2C bus."""
import math
import time

CHANNELS = ("contraction", "pitot", "gauge")
AREA_RATIO = 10464.2998 / 41921.5798


def crc8(word):
    crc = 0xFF
    for byte in word:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ (0x31 if crc & 0x80 else 0)) & 0xFF
    return crc


def decode_sdp(data):
    if len(data) != 9 or any(crc8(data[i:i + 2]) != data[i + 2] for i in (0, 3, 6)):
        raise ValueError("SDP810 CRC")
    scale = int.from_bytes(data[6:8], "big")
    if not scale:
        raise ValueError("SDP810 scale factor")
    return int.from_bytes(data[:2], "big", signed=True) / scale


def decode_dlhr(data, limit):
    if len(data) != 7 or data[0] != 0x40:
        raise ValueError("DLHR status")
    counts = int.from_bytes(data[1:4], "big") & ~0x3F  # NAV8, 18 bits.
    return (counts / 2**24 - 0.5) / 0.4 * limit


def density(temp_c, ambient_pa, rh_pct):
    kelvin = temp_c + 273.15
    vapor = rh_pct / 100 * 611.2 * math.exp(17.62 * temp_c / (243.12 + temp_c))
    return (ambient_pa - vapor) / (287.05 * kelvin) + vapor / (461.5 * kelvin)


def speed(dp, rho, divisor=1.0, coefficient=1.0, deadband=0.2):
    if dp is None or dp < -deadband:
        return None
    if dp <= deadband:
        return 0.0
    return coefficient * math.sqrt(2 * dp / (rho * divisor))


class PiSensors:
    def __init__(self, config):
        from smbus2 import SMBus, i2c_msg

        self.bus = SMBus(config.get("bus", 1))
        self.msg = i2c_msg
        self.specs = config["channels"]
        self.mux = int(config.get("mux", "0x70"), 0)
        self.started = set()
        self.retry = {}
        self.bme_address = config.get("bme280")
        self.calibration = None
        self.next_env = 0.0
        self.env = None

    def write(self, address, data):
        self.bus.i2c_rdwr(self.msg.write(address, data))

    def read(self, address, length):
        msg = self.msg.read(address, length)
        self.bus.i2c_rdwr(msg)
        return bytes(msg)

    def sample(self, name, probe):
        spec = self.specs.get(name)
        if spec is None or (name == "pitot" and not probe):
            return None, "off"
        now = time.monotonic()
        if now < self.retry.get(name, 0):
            return None, "offline"
        address = int(spec["address"], 0)
        try:
            self.write(self.mux, [1 << spec["mux_channel"]])
            if spec["type"] == "sdp810":
                if name not in self.started:
                    try:
                        self.write(address, [0x3F, 0xF9])
                    except OSError:
                        pass  # An idle sensor need not acknowledge STOP.
                    time.sleep(0.001)
                    self.write(address, [0x36, 0x15])
                    self.started.add(name)
                    time.sleep(0.022)
                value = decode_sdp(self.read(address, 9))
            else:
                self.write(address, [0xAA])
                deadline = time.monotonic() + 0.012
                while self.read(address, 1)[0] & 0x20:
                    if time.monotonic() >= deadline:
                        raise ValueError("DLHR conversion timeout")
                    time.sleep(0.001)
                value = decode_dlhr(self.read(address, 7), spec["range_pa"])
        except (OSError, ValueError):
            self.started.discard(name)
            self.retry[name] = now + 1
            return None, "offline"
        if abs(value) >= spec["range_pa"]:
            return value, "range"
        return value, "ok"

    def environment(self, now):
        if self.bme_address is None or now < self.next_env:
            return self.env
        self.next_env = now + 1
        try:
            import bme280

            self.write(self.mux, [0])
            address = int(self.bme_address, 0)
            if self.calibration is None:
                if self.bus.read_byte_data(address, 0xD0) != 0x60:
                    raise ValueError("BME280 chip ID")
                self.calibration = bme280.load_calibration_params(self.bus, address)
            result = bme280.sample(self.bus, address, self.calibration)
            self.env = (result.temperature, result.pressure * 100, result.humidity)
        except (OSError, ImportError, ValueError, ArithmeticError):
            self.calibration = None
            self.env = None
        return self.env

    def close(self):
        try:
            self.write(self.mux, [0])
        except OSError:
            pass
        self.bus.close()
