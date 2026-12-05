"""Equipment state shared by the monitor and independent I/O workers."""

import asyncio
from queue import Empty, Queue
from subprocess import SubprocessError
from threading import Event, Lock, Thread
from time import monotonic

from ap2 import AP2, AP2Status
from usb_power import USBPower


class Equipment:
    def __init__(self, config, simulated, inline_fan_off):
        self.simulated = simulated
        self.inline_fan_off = inline_fan_off
        self.address = config.get("ap2_address")
        self.hub = USBPower(**config["usb"]) if not simulated and config.get("usb") else None
        self.lock = Lock()
        self.stop = Event()
        self.fan_commands = Queue()
        self.usb_commands = Queue()
        self.pending = set()
        self.fan = None
        self.fan_message = "disabled"
        self.usb = {device: None for device in ("laser", "led")}
        self.usb_errors = {}
        self.workers = []
        if simulated:
            self.fan = AP2Status(0, 0, "simulated", {"carbon": 83, "HEPA": 94})
            self.usb = {"laser": False, "led": False}
        elif self.address:
            self.fan_message = "connecting"
            self.workers.append(Thread(target=self._run_ap2, daemon=True))
        if self.hub:
            self.workers.append(Thread(target=self._run_usb, daemon=True))

    def start(self):
        for worker in self.workers:
            worker.start()

    def close(self):
        self.stop.set()
        for worker in self.workers:
            if worker.ident is not None:
                worker.join()

    def can_enter_outdoor(self):
        with self.lock:
            if not self.simulated and not self.address:
                return True
            return self.fan is not None and self.fan.gear == 0 and "fan" not in self.pending

    def set_gear(self, gear, mode):
        with self.lock:
            if gear and mode != "indoor":
                return "AP2 start requires indoor mode"
            if gear and not (self.simulated or self.inline_fan_off):
                return "Switch the inline fan off before enabling AP2 control"
            if self.fan is None:
                return "AP2 unavailable. Use its front-panel controls"
            if "fan" in self.pending:
                return "AP2 command pending"
            if self.simulated:
                self.fan = AP2Status(gear, self.fan.mode, self.fan.firmware, self.fan.filters)
            else:
                self.pending.add("fan")
                self.fan_commands.put(gear)
        return None

    def set_usb(self, device, on):
        with self.lock:
            if self.simulated:
                self.usb[device] = on
            elif not self.hub or device not in self.hub.ports:
                return f"{device.upper()} port is disabled"
            elif device in self.pending:
                return f"{device.upper()} command pending"
            elif device == "laser" and on and self.usb[device] is not False:
                return "Laser USB must report off before enabling power"
            else:
                self.pending.add(device)
                self.usb_commands.put((device, on))
        return None

    def demo_gear(self):
        with self.lock:
            return self.fan.gear if self.simulated else None

    def labels(self):
        with self.lock:
            fan = f"AP2 {self.fan_message}"
            if self.fan:
                gear = str(self.fan.gear) if self.fan.gear else "OFF"
                filters = " ".join(f"{name} {life}%" for name, life in self.fan.filters.items())
                fan = f"AP2 reported {gear}" + (f" | {filters}" if filters else "")
            if "fan" in self.pending:
                fan = "AP2 command pending"
            accessories = []
            for device, state in self.usb.items():
                if device in self.pending:
                    status = "pending"
                elif device in self.usb_errors:
                    status = "error"
                elif state is None:
                    status = "unknown" if self.hub and device in self.hub.ports else "disabled"
                else:
                    status = "on" if state else "off"
                accessories.append(f"{device.upper()} USB {status}")
            if self.simulated:
                fan = "SIM EQUIPMENT | " + fan
            return fan, "   ".join(accessories)

    def _run_ap2(self):
        asyncio.run(self._poll_ap2())

    async def _poll_ap2(self):
        loop = asyncio.get_running_loop()
        while not self.stop.is_set():
            try:
                async with AP2(self.address) as ap2:
                    due = 0
                    while not self.stop.is_set():
                        if not ap2.client.is_connected:
                            raise ConnectionError("BLE disconnected")
                        try:
                            gear = self.fan_commands.get_nowait()
                        except Empty:
                            gear = None
                        if gear is not None or loop.time() >= due:
                            status = await (ap2.status() if gear is None else ap2.set_gear(gear))
                            with self.lock:
                                self.fan = status
                                if gear is not None:
                                    self.pending.discard("fan")
                            due = loop.time() + 10
                        await asyncio.sleep(0.1)
            except Exception as exc:
                with self.lock:
                    self.fan = None
                    self.fan_message = "unavailable"
                    self.pending.discard("fan")
                    # A failed connection must never replay a speed request.
                    while not self.fan_commands.empty():
                        self.fan_commands.get_nowait()
                print(f"AP2 unavailable: {type(exc).__name__}: {exc}", flush=True)
                for _ in range(30):
                    if self.stop.is_set():
                        break
                    await asyncio.sleep(0.1)

    def _apply_usb(self, device, on):
        try:
            reported = self.hub.port_power(device, on)
            with self.lock:
                self.usb[device] = reported
                self.usb_errors.pop(device, None)
        except (OSError, RuntimeError, SubprocessError) as exc:
            with self.lock:
                self.usb[device] = None
                self.usb_errors[device] = str(exc)
            print(f"{device} USB: {type(exc).__name__}: {exc}", flush=True)

    def _run_usb(self):
        try:
            for device in self.hub.ports:
                self._apply_usb(device, False if device == "laser" else None)
            next_check = monotonic() + 5
            while not self.stop.is_set():
                try:
                    device, on = self.usb_commands.get(timeout=0.2)
                except Empty:
                    if monotonic() >= next_check:
                        for device in self.hub.ports:
                            if self.stop.is_set():
                                break
                            self._apply_usb(device, None)
                        next_check = monotonic() + 5
                    continue
                if not self.stop.is_set():
                    self._apply_usb(device, on)
                with self.lock:
                    self.pending.discard(device)
        finally:
            for device in self.hub.ports:
                self._apply_usb(device, False)
