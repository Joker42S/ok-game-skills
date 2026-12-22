"""One CZN observation or one verified navigation input per invocation."""
import argparse
from datetime import datetime
import os
import json
import math
from pathlib import Path
import subprocess
import time
from types import SimpleNamespace

import cv2
import numpy as np
import psutil
import win32gui
import win32process
from ok.device.capture_methods.windows_graphics import _native
from ok.device.interaction_methods.post_message import PostMessageInteraction
from ok.util.win32_window import find_all_visible_windows, get_window_bounds

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "ssr-xcent.exe"
TITLE = "卡厄思梦境"
# Each navigation entry names its required screen and one point on a 720x405 grid.
ACTIONS = {
    "cafe-back": ("cafe", 31, 19),
    "policy-back": ("policy", 31, 19),
    "resort-back": ("resort", 31, 19),
    "team-back": ("team", 31, 19),
    "potential-home": ("potential", 647, 20),
    "menu": ("home", 691, 20),
    "daily": ("menu", 560, 94),
    "supply": ("menu", 571, 65),
    "close-menu": ("menu", 692, 20),
    "close-daily": ("daily", 677, 46),
    "supply-tasks": ("supply", 37, 106),
    "supply-home": ("supply", 646, 20),
    "city": ("home", 644, 214),
    "training-menu": ("home", 648, 145),
    "cafe": ("city", 320, 350),
    "policy": ("city", 158, 350),
    "resort": ("city", 158, 193),
    "city-home": ("city", 647, 20),
    "training": ("simulation", 105, 250),
    "potential": ("training", 78, 202),
    "void": ("potential", 521, 334),
}


# Static labels only. Reference crops stay on the local machine.
REGIONS = {
    "home": [[615, 97, 80, 62], [605, 204, 87, 15], [680, 13, 21, 17]],
    "menu": [[519, 54, 99, 23], [520, 83, 53, 23], [679, 7, 25, 26]],
    "daily": [[70, 32, 78, 26], [665, 33, 25, 26], [86, 252, 105, 39]],
    "supply": [[57, 7, 93, 24], [632, 8, 28, 26]],
    "city": [[56, 7, 64, 25], [137, 361, 213, 22], [145, 183, 55, 20]],
    "cafe": [[10, 8, 40, 20], [58, 8, 73, 22]],
    "policy": [[10, 8, 40, 21], [57, 6, 61, 26], [17, 215, 83, 24]],
    "resort": [[11, 43, 125, 26], [10, 185, 49, 34]],
    "simulation": [[55, 8, 42, 22], [76, 264, 60, 29], [240, 268, 69, 24]],
    "training": [[56, 7, 66, 23], [474, 89, 55, 24], [473, 170, 100, 23]],
    "potential": [[450, 321, 115, 26], [457, 93, 112, 22]],
    "team": [[53, 8, 72, 24], [487, 49, 108, 25]],
}


def learn(screen, source):
    path = (ROOT / source).resolve()
    if not path.is_relative_to((ROOT / "runs").resolve()) or path.parent.name != "evidence":
        raise ValueError("Use a reviewed capture from this package")
    frame = cv2.imread(str(path))
    if frame is None or frame.shape[:2] != (720, 1280):
        raise ValueError("Expected a 1280x720 observation")
    small = cv2.resize(frame, (720, 405))
    boxes = REGIONS[screen]
    samples = {str(i): small[y:y+h, x:x+w] for i, (x, y, w, h) in enumerate(boxes)}
    if any(sample.std() < 5 for sample in samples.values()):
        raise ValueError("Missing visual detail")
    directory = ROOT / "private/templates"
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / (screen + ".npz")).open("xb") as stream:
        np.savez_compressed(stream, boxes=boxes, **samples)


def game_window():
    candidates = [w for w in find_all_visible_windows() if w[2].lower() == CLIENT]
    if len(candidates) != 1 or candidates[0][1] != TITLE:
        raise RuntimeError("Expected one visible CZN window")
    hwnd, _, _, executable = candidates[0]
    path = Path(executable)
    if path.parent.name != "bin" or path.parents[1].name != "czn(2002460)":
        raise RuntimeError("Unexpected game installation")
    if win32gui.IsIconic(hwnd) or not win32gui.IsWindowEnabled(hwnd):
        raise RuntimeError("Game minimized or blocked")
    return hwnd, win32process.GetWindowThreadProcessId(hwnd)[1]


def integrity(pid):
    import win32api
    import win32security as security
    from contextlib import closing

    # PROCESS_QUERY_LIMITED_INFORMATION and TOKEN_QUERY only.
    with closing(win32api.OpenProcess(0x1000, False, pid)) as process:
        with closing(security.OpenProcessToken(process, 8)) as token:
            sid, _ = security.GetTokenInformation(token, security.TokenIntegrityLevel)
            return sid.GetSubAuthority(sid.GetSubAuthorityCount() - 1)


def preflight():
    import pywintypes
    _, pid = game_window()
    tool = integrity(os.getpid())
    try:
        game = integrity(pid)
    except (OSError, pywintypes.error):
        game = None
    print(json.dumps({"tool_integrity": tool, "game_integrity": game,
                      "lower": None if game is None else tool < game}))


def launch():
    if any(p.info["name"] == CLIENT for p in psutil.process_iter(["name"])):
        print("Client already running", game_window())
        return
    launcher = Path((ROOT / "private/launcher.txt").read_text(encoding="utf-8-sig").strip())
    if not launcher.is_absolute() or launcher.name != "launcher.exe" or not launcher.is_file():
        raise RuntimeError("Configure the local WeGame launcher first")
    if launcher.parent.name != "WeGameLauncher" or launcher.parents[1].name != "czn(2002460)":
        raise RuntimeError("Unexpected launcher")
    subprocess.Popen([str(launcher)], cwd=launcher.parent)
    for _ in range(45):
        if any(w[2] == CLIENT or (w[1] == "WeGame" and w[2] == "browser.exe")
               for w in find_all_visible_windows()):
            print("Launcher or client visible. Inspect target before proceeding.")
            return
        time.sleep(1)
    raise TimeoutError("No window verified. Check existing process before retrying.")


def capture(hwnd):
    session = _native.load_native().WGCSession()
    try:
        session.start(hwnd, False, False, False)
        session.request()
        raw = session.wait(3.0)
        if raw is None or raw.std() < 5:
            raise RuntimeError("No usable frame")
        height, width = raw.shape[:2]
        if not math.isclose(width / height, 16 / 9, abs_tol=.02):
            raise RuntimeError("Unsupported aspect ratio")
        return cv2.resize(raw, (1280, 720), interpolation=cv2.INTER_AREA)
    finally:
        session.close()


def recognize(frame):
    small = cv2.resize(frame, (720, 405))
    matches = []
    for file in (ROOT / "private/templates").glob("*.npz"):
        with np.load(file, allow_pickle=False) as data:
            scores = []
            for i, (x, y, width, height) in enumerate(data["boxes"]):
                crop = small[y:y+height, x:x+width]
                sample = data[str(i)]
                if cv2.absdiff(crop, sample).mean() > 25:
                    break
                scores.append(cv2.matchTemplate(crop, sample, cv2.TM_CCOEFF_NORMED).item())
            if len(scores) == len(data["boxes"]) >= 2 and min(scores) >= .9:
                matches.append(file.stem)
    return matches


class CheckedInput(PostMessageInteraction):
    # The library logs rejected messages. Propagate errors so callers stop immediately.
    def post(self, message, wParam=0, lParam=0, hwnd=None):
        win32gui.PostMessage(hwnd or self.hwnd, message, wParam, lParam)


def input_driver(hwnd, pid):
    if game_window() != (hwnd, pid):
        raise RuntimeError("Target changed")
    _, _, _, _, width, height, _ = get_window_bounds(hwnd)
    if not math.isclose(width / height, 16 / 9, abs_tol=.02):
        raise RuntimeError("Unexpected client size")
    window = SimpleNamespace(hwnd=hwnd, top_hwnd=None, visible_monitors=[],
                             get_top_window_cords=lambda x, y: (x, y))
    return CheckedInput(None, window), width, height


def navigate(action):
    expected, x, y = ACTIONS[action]
    hwnd, pid = game_window()
    for _ in range(2):
        if recognize(capture(hwnd)) != [expected]:
            raise RuntimeError("Unrecognized, ambiguous or wrong screen")
    driver, width, height = input_driver(hwnd, pid)
    driver.click(round(width*x/720), round(height*y/405), down_time=.08)
    print("Input sent. Verify the new screen independently.")


def evidence_path(output):
    path = (ROOT / output).resolve()
    if not path.is_relative_to((ROOT / "runs").resolve()) or path.parent.name != "evidence":
        raise ValueError("Use runs/<instance>/<day>/<run>/evidence/<stage>.png")
    if path.suffix != ".png":
        raise ValueError("Expected a PNG file")
    return path


def mask_profile(frame, screens):
    if "home" in screens or "menu" in screens:
        frame[:110, :310] = 0


def interact(source, points, after=None):
    """Agent-selected click or drag, bound to one recent observation."""
    path = evidence_path(source)
    if after:
        target = evidence_path(after)
        if target.parent != path.parent or target.exists() or target.with_suffix(".used").exists():
            raise ValueError("Use an unused output in the same evidence directory")
    if len(points) not in (2, 4):
        raise ValueError("Use one point or a start and end point")
    previous = cv2.imread(str(path))
    if previous is None or previous.shape[:2] != (720, 1280):
        raise ValueError("Invalid observation")
    hwnd, pid = game_window()
    current = capture(hwnd)
    if not 0 <= time.time() - path.stat().st_mtime <= 45:
        raise RuntimeError("Expired observation")
    screens = recognize(current)
    mask_profile(current, screens)
    if any(s in screens for s in ("home", "menu")):
        if any(x < 310 and y < 110 for x, y in zip(points[::2], points[1::2])):
            raise ValueError("Profile region excluded")
    delta = cv2.absdiff(previous, current)
    if delta.mean() > 14:
        raise RuntimeError("Screen changed")
    for x, y in zip(points[::2], points[1::2]):
        if not (0 <= x < 1280 and 0 <= y < 720):
            raise ValueError("Point outside capture")
        if delta[max(0,y-20):y+21, max(0,x-40):x+41].mean() > 10:
            raise RuntimeError("Control changed")
    driver, width, height = input_driver(hwnd, pid)
    scaled = [int(value*scale) for value, scale in zip(points, [width/1280, height/720]*2)]
    # A failed or interrupted input must also retire this observation.
    with path.with_suffix(".used").open("x") as marker:
        marker.write(str(time.time()))
    if len(points) == 2:
        driver.click(*scaled, down_time=.08)
    else:
        driver.swipe(*scaled, duration=520)
    print("Input sent. Verify the new screen independently.")
    if after:
        # Never repeat the input if capture or indexing fails.
        time.sleep(.8)
        observe(after, (hwnd, pid))


def observe(output, expected=None):
    target = evidence_path(output)
    hwnd, pid = game_window()
    if expected is not None and expected != (hwnd, pid):
        raise RuntimeError("Input sent but target changed before observation")
    frame = capture(hwnd)
    captured = datetime.now().astimezone().isoformat(timespec="milliseconds")
    if game_window() != (hwnd, pid):
        raise RuntimeError("Target changed during capture")
    target.parent.mkdir(parents=True, exist_ok=True)
    screens = recognize(frame)
    mask_profile(frame, screens)
    ok, encoded = cv2.imencode(".png", frame)
    if not ok:
        raise RuntimeError("PNG encoding failed")
    with target.open("xb") as stream:
        stream.write(encoded)
    event = {"time": captured, "pid": os.getpid(), "screens": screens,
             "path": "evidence/" + target.name}
    with (target.parent.parent / "captures.jsonl").open("a", encoding="utf8") as log:
        log.write(json.dumps(event) + "\n")
    print(json.dumps({**event, "path": str(target)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(required=True, dest="command")
    commands.add_parser("launch")
    commands.add_parser("preflight")
    commands.add_parser("observe").add_argument("output")
    commands.add_parser("navigate").add_argument("action", choices=ACTIONS)
    setup = commands.add_parser("learn")
    setup.add_argument("screen", choices=REGIONS)
    setup.add_argument("source")
    action = commands.add_parser("interact")
    action.add_argument("source")
    action.add_argument("--after", help="Capture one new frame after the input")
    action.add_argument("points", type=int, nargs="+")
    args = parser.parse_args()
    if args.command == "launch":
        launch()
    elif args.command == "preflight":
        preflight()
    elif args.command == "learn":
        learn(args.screen, args.source)
    elif args.command == "interact":
        interact(args.source, args.points, args.after)
    elif args.command == "observe":
        observe(args.output)
    else:
        navigate(args.action)
