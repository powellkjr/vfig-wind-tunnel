"""Control port power on an explicitly identified external USB hub."""

import re
import subprocess


class USBPower:
    def __init__(self, location, vid_pid, ports):
        if not isinstance(location, str) or not re.fullmatch(r"[1-9]\d*-[1-9]\d*(?:\.[1-9]\d*)*", location):
            raise ValueError("Set the external USB hub location from uhubctl output")
        if not isinstance(vid_pid, str) or not re.fullmatch(r"[\da-fA-F]{4}:[\da-fA-F]{4}", vid_pid):
            raise ValueError("Set the external hub VID:PID from uhubctl output")
        if not ports or set(ports) - {"laser", "led"} or any(
            type(port) is not int or port not in range(1, 15) for port in ports.values()
        ) or len(set(ports.values())) != len(ports):
            raise ValueError("Assign distinct USB port numbers (1–14) to laser and/or led")
        self.location = location
        self.vid_pid = vid_pid
        self.ports = dict(ports)

    def port_power(self, device, on=None):
        port = self.ports[device]
        command = ["uhubctl", "-e", "-l", self.location, "-n", self.vid_pid, "-p", str(port)]
        if on is not None:
            command += ["-a", "on" if on else "off"]
        result = subprocess.run(command, capture_output=True, text=True, timeout=12, check=True)
        section = "Current" if on is None else "New"
        output = re.search(
            rf"^{section} status for hub {re.escape(self.location)} \[{re.escape(self.vid_pid)}\b[^\n]*\n"
            rf"\s*Port\s+{port}:\s+[0-9a-f]+ ([^\n]*)",
            result.stdout, re.MULTILINE | re.IGNORECASE,
        )
        if output is None:
            raise RuntimeError("uhubctl did not report the expected hub and port")
        power = output[1].split()
        if power and power[0] == "off":
            reported = False
        elif "power" in power:
            reported = True
        else:
            raise RuntimeError("uhubctl did not report port power")
        if on is not None and on != reported:
            raise RuntimeError("Hub reported a different port power state")
        return reported
