"""Offline C920 and wind tunnel instrument display."""
import argparse
import csv
from datetime import datetime
import json
import math
import os
from pathlib import Path
from queue import Empty, SimpleQueue
import signal
from statistics import mean
from threading import Event, Lock, Thread
import time

import cv2
import numpy as np

from equipment import Equipment
from pressure import AREA_RATIO, CHANNELS, PiSensors, density, speed

SIZE = (1280, 720)
VIDEO_FPS = 30
WINDOW = "Wind Tunnel"
KEYS = {"z": "zero", "r": "record", "d": "display", "f": "freeze",
        "m": "mode", "p": "probe", "q": "quit", "v": "rotate", "h": "mirror"}
CONTROLS = (
    ("AP2 off", ("gear", 0)), *((f"AP2 {gear}", ("gear", gear)) for gear in range(1, 5)),
    ("Laser off", ("laser", False)), ("Laser on", ("laser", True)),
    ("LED off", ("led", False)), ("LED on", ("led", True)),
    ("Mode", "mode"), ("Zero", "zero"), ("Record", "record"),
)


def load_orientation(path, defaults):
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(saved, dict) and all(type(saved.get(key)) is bool for key in ("rotate", "mirror")):
            return saved["rotate"], saved["mirror"]
    except FileNotFoundError:
        pass
    except (OSError, ValueError) as exc:
        print(f"Could not load camera orientation: {exc}", flush=True)
    return defaults.get("rotate", True), defaults.get("mirror", False)


def save_orientation(path, orientation):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    rotate, mirror = orientation
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump({"rotate": rotate, "mirror": mirror}, handle)
        handle.flush()
        os.fsync(handle.fileno())
    temporary.replace(path)


class Recorder:
    def __init__(self):
        self.lock = Lock()
        self.handles = []
        self.video = None
        self.error = None
        self.run = 0

    def start(self, parent, state, video):
        with self.lock:
            self.error = None
            folder = parent / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            try:
                folder.mkdir(parents=True)
                (folder / "setup.json").write_text(json.dumps(state, indent=2))
                self.samples = self.open_csv(folder / "sensors.csv", [
                    "time_s", "mode", "probe", "zero_status", "temperature_c",
                    "ambient_pa", "rh_pct", "density_kg_m3", "environment",
                    *(f"{name}_{field}" for name in CHANNELS
                      for field in ("raw_pa", "offset_pa", "corrected_pa", "filtered_pa", "status")),
                    "contraction_m_s", "pitot_m_s",
                ])
                if video:
                    self.video = cv2.VideoWriter(str(folder / "video.avi"),
                                                 cv2.VideoWriter_fourcc(*"MJPG"),
                                                 VIDEO_FPS, SIZE)
                    if not self.video.isOpened():
                        raise OSError("could not open video file")
                    self.frames = self.open_csv(folder / "frames.csv",
                                                ["index", "capture_time_s"])
                self.start_time = time.monotonic()
                self.index = 0
                self.run += 1
            except (OSError, cv2.error) as exc:
                self.error = f"Recording: {exc}"
                self._close()

    def open_csv(self, path, columns):
        handle = path.open("w", newline="", encoding="utf-8")
        self.handles.append(handle)
        writer = csv.writer(handle)
        writer.writerow(columns)
        return writer

    def _close(self):
        if self.video is not None:
            self.video.release()
            self.video = None
        for handle in self.handles:
            try:
                handle.close()
            except OSError as exc:
                self.error = f"Recording: {exc}"
        self.handles.clear()

    def stop(self):
        with self.lock:
            self._close()

    def log_sample(self, s):
        with self.lock:
            if not self.handles or s["time"] < self.start_time:
                return
            try:
                self.samples.writerow([
                    s["time"] - self.start_time, s["mode"], s["probe"], s["zero"],
                    *s["env"], s["rho"], s["environment"],
                    *(value for name in CHANNELS for value in s["pressures"][name]),
                    s["contraction_m_s"], s["pitot_m_s"],
                ])
            except OSError as exc:
                self.error = f"Recording: {exc}"
                self._close()

    def log_frame(self, timestamp, frame, state):
        with self.lock:
            if self.video is None or timestamp < self.start_time:
                return
            try:
                self.video.write(draw(frame, state, compact=False))
                self.frames.writerow([self.index, timestamp - self.start_time])
                self.index += 1
            except (OSError, cv2.error) as exc:
                self.error = f"Recording: {exc}"
                self._close()


def demo_sample(now, mode, probe, gear=None):
    if mode == "indoor" and gear is not None:
        v = 0 if gear == 0 else 2.5 * gear + 0.25 * math.sin(now)
    else:
        v = (3.5 if mode == "indoor" else 14) + 0.5 * math.sin(now)
    q = 0.6 * v * v
    return {
        "contraction": (q * (1 - AREA_RATIO**2), "ok"),
        "pitot": (q, "ok") if probe else (None, "off"),
        "gauge": (-2 * q, "ok"),
    }


def acquire_sensors(stop, shared, config, recorder):
    offsets = {}
    filtered = {}
    zero_samples = {}
    zero_until = 0.0
    zero_status = "Untared"
    previous = time.monotonic()
    backend = None
    retry = 0.0
    period = 1 / config["hz"]
    try:
        while not stop.is_set():
            started = time.monotonic()
            mode, probe = shared["settings"]
            if shared["zero"].is_set():
                shared["zero"].clear()
                zero_until = started + 2
                zero_samples = {name: [] for name in CHANNELS}
                zero_status = "Taring"
            if backend is None and not shared["demo"] and started >= retry:
                try:
                    backend = PiSensors(config)
                except (ImportError, OSError):
                    retry = started + 2
            env_measured = backend.environment(started) if backend else None
            env = env_measured or tuple(config["fallback_environment"])
            if shared["demo"]:
                equipment = shared.get("equipment")
                readings = demo_sample(started, mode, probe, equipment.demo_gear() if equipment else None)
            elif backend:
                readings = {name: backend.sample(name, probe) for name in CHANNELS}
            else:
                readings = {name: (None, "offline") for name in CHANNELS}

            if zero_status == "Taring":
                for name, (value, status) in readings.items():
                    if status == "ok":
                        zero_samples[name].append(value)
                if started >= zero_until:
                    accepted = {name: mean(values) for name, values in zero_samples.items()
                                if len(values) >= config["hz"] and
                                max(abs(x) for x in values) <= config["tare_limit_pa"] and
                                max(values) - min(values) <= config["tare_spread_pa"]}
                    offsets.update(accepted)
                    filtered.clear()
                    active = sum(status != "off" for _, status in readings.values())
                    zero_status = f"Tared {len(accepted)}/{active}" if accepted else "Tare rejected"
            alpha = 1 - math.exp(-(started - previous) / 0.30)
            previous = started
            pressures = {}
            for name, (value, status) in readings.items():
                offset = offsets.get(name, 0.0)
                corrected = None
                if status == "ok":
                    corrected = value - offset
                    filtered[name] = filtered.get(name, corrected) * (1 - alpha) + corrected * alpha
                else:
                    filtered.pop(name, None)
                pressures[name] = (value, offset, corrected, filtered.get(name), status)
            rho = density(*env)
            coefficient = config["contraction_coefficient"][mode]
            deadband = config["deadband_pa"]
            sample = {
                "time": started, "mode": mode, "probe": probe, "zero": zero_status,
                "env": env, "environment": "BME280" if env_measured else "preset",
                "rho": rho, "pressures": pressures,
                "calibrated": coefficient is not None,
                "contraction_m_s": speed(filtered.get("contraction"), rho, 1 - AREA_RATIO**2,
                                         coefficient or 1.0, deadband),
                "pitot_m_s": speed(filtered.get("pitot"), rho, deadband=deadband),
            }
            shared["sample"] = sample
            recorder.log_sample(sample)
            stop.wait(max(0, period - (time.monotonic() - started)))
    finally:
        if backend:
            backend.close()


def letterbox(frame, size=SIZE):
    width, height = size
    fh, fw = frame.shape[:2]
    scale = min(width / fw, height / fh)
    frame = cv2.resize(frame, (round(fw * scale), round(fh * scale)))
    fh, fw = frame.shape[:2]
    canvas = np.zeros((height, width, 3), np.uint8)
    x, y = (width - fw) // 2, (height - fh) // 2
    canvas[y:y + fh, x:x + fw] = frame
    return canvas


def camera_source(device, placeholder):
    if placeholder:
        while True:
            frame = np.full((720, 1280, 3), (30, 26, 23), np.uint8)
            text(frame, "Webcam view", 541, 360, scale=0.9)
            yield frame
    else:
        if device is None:
            c920 = sorted(Path("/dev/v4l/by-id").glob("*[Cc]920*-video-index0"))
            device = str(c920[0]) if c920 else 0
        camera = cv2.VideoCapture(device)
        try:
            if not camera.isOpened():
                return
            camera.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, SIZE[0])
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, SIZE[1])
            camera.set(cv2.CAP_PROP_FPS, VIDEO_FPS)
            while True:
                ok, frame = camera.read()
                if not ok:
                    return
                yield frame
        finally:
            camera.release()


def current_sample(shared, now):
    sample = shared.get("sample")
    if sample and sample["time"] <= now and now - sample["time"] <= 0.5:
        return sample
    return None


def acquire_camera(stop, shared, device, recorder, placeholder=False):
    while not stop.is_set():
        for frame in camera_source(device, placeholder):
            if stop.is_set():
                return
            timestamp = time.monotonic()
            shared["frame"] = timestamp, frame
            recorder.log_frame(timestamp, frame, {
                "sample": current_sample(shared, timestamp), "settings": shared["settings"],
                "demo": shared["demo"], "run": recorder.run, "recording": True,
                "orientation": (False, False) if placeholder else shared["orientation"],
            })
            if placeholder:
                stop.wait(1 / VIDEO_FPS)
        stop.wait(1)


def text(frame, label, x, y, scale=0.55, color=(221, 233, 239), weight=1):
    cv2.putText(frame, label, (x, y), cv2.FONT_HERSHEY_SIMPLEX,
                scale, color, weight, cv2.LINE_AA)


def fmt(value, unit, precision=1):
    return "--" if value is None else f"{value:.{precision}f} {unit}"


def control_at(x, y):
    index, offset = divmod(x - 16, 104)
    if 0 <= index < len(CONTROLS) and offset < 98 and 79 <= y < 121:
        return CONTROLS[index][1]
    return None


def draw_controls(canvas, equipment):
    cv2.rectangle(canvas, (0, 42), (1279, 127), (36, 30, 23), -1)
    fan, accessories = equipment.labels()
    text(canvas, fan, 20, 68)
    text(canvas, accessories, 900, 68)
    for index, (label, _) in enumerate(CONTROLS):
        x = 16 + index * 104
        cv2.rectangle(canvas, (x, 79), (x + 97, 120), (69, 57, 44), -1)
        text(canvas, label, x + 9, 105, scale=0.55)


def draw(frame, state, compact):
    sample = state["sample"]
    mode, probe = state["settings"]
    y = 610 if compact else 570
    canvas = np.zeros((SIZE[1], SIZE[0], 3), np.uint8)
    rotate, mirror = state.get("orientation", (False, False))
    if rotate or mirror:
        frame = cv2.flip(frame, 0 if rotate and mirror else -1 if rotate else 1)
    canvas[:y] = letterbox(frame, (SIZE[0], y))
    cv2.rectangle(canvas, (0, y), (1280, 720), (36, 30, 23), -1)
    cv2.line(canvas, (0, y), (1280, y), (215, 165, 66), 2)
    muted = (177, 165, 147)
    recording = "REC" if state["recording"] else "READY"
    header = f'{mode.upper()}   /   TEST {state["run"]:03d}   /   {recording}'
    if state["demo"]:
        header += "   /   MOCK SENSORS"
    if state.get("frozen"):
        header += "   /   DISPLAY FROZEN"
    text(canvas, header, 24, y + 26, color=(103, 147, 255) if state["recording"] else muted)
    if sample is None:
        text(canvas, "Sensor data unavailable", 24, y + 70, scale=0.82)
    else:
        contraction = sample["contraction_m_s"]
        pitot = sample["pitot_m_s"]
        text(canvas, "CONTRACTION AIRSPEED" + ("" if sample["calibrated"] else " (IDEAL)"),
             24, y + 52, scale=0.5, color=muted)
        text(canvas, fmt(contraction, "m/s") + "  /  " +
             fmt(None if contraction is None else contraction * 2.236936, "mph"),
             24, y + 86, scale=0.86, weight=2)
        text(canvas, "LOCAL PITOT AIRSPEED", 512, y + 52, scale=0.5, color=muted)
        text(canvas, fmt(pitot, "m/s") if probe else "Probe off",
             512, y + 86, scale=0.86, weight=2)
        temp = fmt(sample["env"][0], "C") + (" preset" if sample["environment"] == "preset" else "")
        text(canvas, "AIR TEMPERATURE", 930, y + 52, scale=0.5, color=muted)
        text(canvas, temp, 930, y + 86, scale=0.78, weight=2)
        if not compact:
            for name, label, x in zip(CHANNELS, ("Contraction dP", "Dynamic q", "Static gauge"), (24, 330, 612)):
                _, _, _, value, status = sample["pressures"][name]
                reading = fmt(value, "Pa", 2) if status == "ok" else status.upper()
                text(canvas, f"{label}  {reading}", x, y + 126, scale=0.56)
            text(canvas, sample["zero"], 930, y + 126, scale=0.56, color=muted)
    if state.get("error"):
        cv2.rectangle(canvas, (0, 0), (1280, 40), (40, 40, 115), -1)
        text(canvas, state["error"][:115], 24, 27)
    elif state.get("notice"):
        cv2.rectangle(canvas, (0, 0), (1280, 40), (36, 30, 23), -1)
        text(canvas, state["notice"], 24, 27)
    return canvas


def attach_buttons(config, actions):
    if not config:
        return []
    from gpiozero import Button

    buttons = []
    try:
        for action, pin in config.items():
            button = Button(pin, pull_up=True, bounce_time=0.08)
            button.when_pressed = lambda action=action: actions.put(action)
            buttons.append(button)
    except Exception:
        for button in buttons:
            button.close()
        raise
    return buttons


def main():
    folder = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=folder / "config.json")
    simulation = parser.add_mutually_exclusive_group()
    simulation.add_argument("--mock-sensors", action="store_true",
                            help="Use the live webcam with simulated instrument readings")
    simulation.add_argument("--demo", action="store_true",
                            help="Simulate the instruments and show a camera placeholder unless --camera is set")
    parser.add_argument("--camera", help="Device number or stable /dev/v4l/by-id/ path")
    parser.add_argument("--windowed", action="store_true")
    parser.add_argument("--camera-buttons", action="store_true",
                        help="Enable the configured GPIO rotate and mirror buttons")
    parser.add_argument("--equipment", choices=("simulate", "live"),
                        help="Show simulated controls or enable configured BLE and USB equipment")
    parser.add_argument("--inline-fan-off", action="store_true",
                        help="Confirm the manual inline fan is switched off for this indoor session")
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    if config["mode"] not in ("indoor", "outdoor") or not 1 <= config["hz"] <= 50:
        parser.error("Set mode to indoor or outdoor and hz to a value from 1 to 50")
    camera_arg = args.camera if args.camera is not None else config.get("camera_device")
    device = int(camera_arg) if str(camera_arg).isdecimal() else camera_arg
    mock_sensors = args.mock_sensors or args.demo
    placeholder = args.demo and device is None
    if args.demo and args.equipment == "live":
        parser.error("--demo supports simulated equipment only")
    equipment = None
    if args.equipment:
        try:
            equipment = Equipment(config.get("equipment", {}), args.equipment == "simulate",
                                  args.inline_fan_off)
        except (TypeError, ValueError) as exc:
            parser.error(f"Invalid equipment configuration: {exc}")
    actions = SimpleQueue()
    pins = dict(config.get("buttons", {})) if not mock_sensors else {}
    if args.camera_buttons:
        pins.update(config.get("camera_buttons", {"rotate": 5, "mirror": 6}))
    button_error = None
    try:
        buttons = attach_buttons(pins, actions)
    except Exception as exc:
        buttons = []
        button_error = "GPIO controls unavailable"
        print(f"{button_error}: {exc}", flush=True)
    config_home = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    orientation_path = config_home / "wind-tunnel" / "orientation.json"
    shared = {
        "settings": (config["mode"], config["probe"] or mock_sensors),
        "zero": Event(), "demo": mock_sensors,
        "equipment": equipment,
        "orientation": load_orientation(orientation_path, config.get("camera_orientation", {})),
    }
    stop = Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    recorder = Recorder()
    workers = [
        Thread(target=acquire_camera, args=(stop, shared, device, recorder, placeholder), daemon=True),
        Thread(target=acquire_sensors, args=(stop, shared, config, recorder), daemon=True),
    ]
    frozen = None
    compact = False
    notice = None
    notice_until = 0
    try:
        cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(WINDOW, *SIZE)
        if equipment:
            def click(event, x, y, *_):
                if event == cv2.EVENT_LBUTTONUP:
                    action = control_at(x, y)
                    if action is not None:
                        actions.put(action)

            cv2.setMouseCallback(WINDOW, click)
            equipment.start()
        if not args.windowed:
            cv2.setWindowProperty(WINDOW, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
        for worker in workers:
            worker.start()
        while not stop.is_set():
            now = time.monotonic()
            timestamp, frame = shared.get("frame", (0, None))
            camera_ready = frame is not None and now - timestamp <= 1.0
            if not camera_ready:
                frame = np.zeros((720, 1280, 3), np.uint8)
                text(frame, "Waiting for camera", 490, 355, scale=0.9)
            sample = current_sample(shared, now)
            state = {
                "settings": shared["settings"], "sample": sample,
                "demo": mock_sensors, "run": recorder.run, "recording": bool(recorder.handles),
                "error": recorder.error or button_error,
                "notice": notice if now < notice_until else None,
                "orientation": shared["orientation"] if camera_ready and not placeholder else (False, False),
            }
            if frozen is not None:
                frame, snapshot = frozen
                state.update(sample=snapshot["sample"], settings=snapshot["settings"], frozen=True)
            canvas = draw(frame, state, compact)
            if equipment:
                draw_controls(canvas, equipment)
            cv2.imshow(WINDOW, canvas)
            key = cv2.waitKey(20) & 0xFF
            action = KEYS.get(chr(key), "quit" if key == 27 else None)
            if action:
                actions.put(action)
            while not actions.empty():
                try:
                    action = actions.get_nowait()
                except Empty:
                    break
                mode, probe = shared["settings"]
                if action == "quit":
                    stop.set()
                    break
                if isinstance(action, tuple) and equipment:
                    target, value = action
                    message = (equipment.set_gear(value, mode) if target == "gear"
                               else equipment.set_usb(target, value))
                    if message:
                        notice = message
                        notice_until = time.monotonic() + 3
                elif action == "record":
                    if recorder.handles:
                        recorder.stop()
                    else:
                        recorder.start(folder / "runs", {"config": config, "mode": mode,
                                                         "probe": probe, "simulated": mock_sensors},
                                       config["record_video"])
                elif action == "zero":
                    shared["zero"].set()
                elif action == "display":
                    compact = not compact
                elif action == "freeze":
                    frozen = (frame, state.copy()) if frozen is None else None
                elif action == "mode":
                    next_mode = "outdoor" if mode == "indoor" else "indoor"
                    if next_mode == "outdoor" and equipment and not equipment.can_enter_outdoor():
                        notice = "AP2 must report OFF before switching to outdoor mode"
                        notice_until = time.monotonic() + 3
                    else:
                        if equipment and next_mode == "outdoor":
                            equipment.inline_fan_off = False
                        shared["settings"] = (next_mode, probe)
                elif action == "probe":
                    shared["settings"] = (mode, not probe)
                elif action in ("rotate", "mirror"):
                    rotate, mirror = shared["orientation"]
                    if action == "rotate":
                        rotate = not rotate
                        notice = "Rotation: 180 degrees" if rotate else "Rotation: 0 degrees"
                    else:
                        mirror = not mirror
                        notice = "Mirror: on" if mirror else "Mirror: off"
                    shared["orientation"] = (rotate, mirror)
                    notice_until = time.monotonic() + 2
                    try:
                        save_orientation(orientation_path, shared["orientation"])
                    except OSError as exc:
                        print(f"Could not save camera orientation: {exc}", flush=True)
                        notice += " (unsaved)"
            try:
                if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                    break
            except cv2.error:
                # Some HighGUI backends don't expose window visibility.
                pass
    finally:
        stop.set()
        cv2.destroyAllWindows()
        if equipment:
            equipment.close()
        recorder.stop()
        for button in buttons:
            button.close()
        for worker in workers:
            if worker.ident is not None:
                worker.join(1)


if __name__ == "__main__":
    main()
