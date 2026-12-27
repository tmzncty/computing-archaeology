"""Replay five Life trials on a PAL C64 in VICE and inspect every generation."""

import argparse
import csv
from hashlib import sha256
from pathlib import Path
import runpy
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
life = runpy.run_path(ROOT / "life.py")
vice = runpy.run_path(ROOT.parent / "1541-mandelbrot/verify/trace.py")
MODES = ("solo", "full", "edges", "cut")
UNITS = range(8, 12)


def build(tmp, mode, demo, steps):
    subprocess.run(["ca65", "-D", f"MODE={mode}", "-D", f"DEMO={int(demo)}",
                    "-D", f"STEPS={steps}", ROOT / "life.s", "-o", "life.o"],
                   cwd=tmp, check=True)
    subprocess.run(["ld65", "-C", ROOT.parent / "1541-team/team.cfg",
                    "-Ln", "life.lbl", "-o", "life.prg", "life.o"], cwd=tmp, check=True)
    return {name[1:]: int(pc, 16) for _, pc, name in
            map(str.split, (tmp / "life.lbl").read_text().splitlines())}


def monitor(labels, size, mode, steps, detailed, capture):
    end = (0x7ff + size).to_bytes(2, "little").hex(" ")
    commands = ["break C:a474", "g", "delete", 'load "life.prg" 0',
                f"> 002d {end} {end} {end}", "> 0277 52 55 4e 0d", "> 00c6 04"]
    stops = ["main"]
    if detailed:
        cycle = ["round", "local", "join", "commit"] if mode else ["round", "commit"]
        stops += cycle * steps + (["finish"] if mode else [])
    stops += ["done", "ready"]
    for label in dict.fromkeys(stops + ["failure"]):
        commands.append(f"break C:{labels[label]:04x}")
    commands.append("stopwatch reset")
    t = 0
    for label in stops:
        commands.append("g")
        if label not in ("commit", "ready"):
            continue
        # At commit the new board exists but the old one is still displayed.
        if label == "ready":
            t = steps
            commands.append('bsave "colors" 0 C:d800 C:dbe7')
        if capture:
            commands.append(f'screenshot "frame{t:02d}.png" 2')
        commands += [f'bsave "board{t}" 0 C:c105 C:c181', f'bsave "screen{t}" 0 C:0400 C:07e7']
        if label == "commit":
            commands.append(f'bsave "next{t}" 0 C:c200 C:c27c')
        if mode:
            for u in UNITS:
                commands.append(f'bsave "addr{t}-{u}" 0 {u}:0077 {u}:0078')
                if label == "commit":
                    commands += [f'bsave "strip{t}-{u}" 0 {u}:0384 {u}:03a6',
                                 f'bsave "cmd{t}-{u}" 0 {u}:0200 {u}:0205']
        t += 1
    return "\n".join(commands + ["quit", ""]), stops


def check_memory(tmp, mode, demo, steps, detailed):
    def check(name, expected):
        if (tmp / name).read_bytes() != expected:
            raise RuntimeError(f"{MODES[mode]} mismatch in {name}")

    board = life["demo" if demo else "initial"]()
    colors = bytes(c & 15 for c in (tmp / "colors").read_bytes())
    if colors != b"".join(bytes([c]) * 200 for c in (3, 13, 7, 10, 4)):
        raise RuntimeError("wrong strip colors")
    for t in range(steps + 1):
        old = life["pack"](board)
        if detailed or t == steps:
            check(f"board{t}", old)
            check(f"screen{t}", bytes(160 if (x, y) in board else 32
                                      for y in range(25) for x in range(40)))
        if t == steps:
            break
        board = life["step"](board, isolated=mode == 3)
        if not detailed:
            continue
        new = life["pack"](board)
        check(f"next{t}", new)
        if mode:
            for u in UNITS:
                start = (u - 7) * 25
                above = old[start-5:start]
                below = (old + old[:5])[start+25:start+30]
                if mode == 3:
                    above = below = bytes(5)
                check(f"strip{t}-{u}", above + new[start:start+25] + below)
                check(f"addr{t}-{u}", bytes([0x28, 0x40 + u]))
                check(f"cmd{t}-{u}", b"M-R\x89\x03\x19")
    if mode:
        for u in UNITS:
            check(f"addr{steps}-{u}", bytes([0x20 + u, 0x40 + u]))
    return sha256(old).hexdigest()


def trial(options, mode, demo, steps, detailed, frames):
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        labels = build(tmp, mode, demo, steps)
        capture = detailed and frames and mode in (2, 3)
        commands, stops = monitor(labels, (tmp / "life.prg").stat().st_size, mode, steps,
                                  detailed, capture)
        (tmp / "commands").write_text(commands)
        blocks = vice["emulate"](tmp, options, mode)
        times = {}
        for name, block in zip(stops, blocks, strict=True):
            line = block.partition("\n")[0]
            if int(line[:4], 16) != labels[name]:
                raise RuntimeError(f"expected {name}, saw {line}")
            times.setdefault(name, []).append(int(line.split()[-1]))
        digest = check_memory(tmp, mode, demo, steps, detailed)
        if capture:
            directory = frames / ("diamonds" if demo else MODES[mode])
            directory.mkdir(exist_ok=True, parents=True)
            for t in range(steps + 1):
                name = f"frame{t:02d}.png"
                copyfile(tmp / name, directory / name)
    return times, digest


def summarize(times):
    def span(start, stop):
        return sum(b - a for a, b in zip(start, stop, strict=True))

    start = times["round"]
    finish = times.get("finish", times["done"])
    local = times.get("local", start)
    join = times.get("join", times["commit"])
    phases = [start[0] - times["main"][0], span(start, local), span(local, join),
              span(join, times["commit"]), span(times["commit"], start[1:] + finish),
              times["done"][0] - finish[0]]
    total = times["done"][0] - times["main"][0]
    if sum(phases) != total:
        raise RuntimeError("missing time in trace")
    return [*phases, total]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom_dir", type=Path)
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--frames", type=Path)
    args = parser.parse_args()
    options = ["-directory", args.data_dir.resolve()] if args.data_dir else []
    for flag, (file, digest) in vice["ROMS"].items():
        path = args.rom_dir.resolve() / file
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"unexpected ROM {path}")
        options.extend(["-" + flag, path])

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["seed", "mode", "steps", "setup", "dispatch", "local", "collect",
                     "display", "cleanup", "total", "packed_sha256"])
    for demo, steps, modes in [(True, 64, (0, 1, 2)), (False, 24, (2, 3))]:
        for mode in modes:
            times, digest = trial(options, mode, demo, steps, True, args.frames)
            repeat, final = trial(options, mode, demo, steps, False, None)
            if final != digest or any(times[k] != repeat[k] for k in repeat):
                raise RuntimeError("intermediate stops changed the result")
            writer.writerow(["diamonds" if demo else "gliders", MODES[mode], steps,
                             *summarize(times), digest])
            sys.stdout.flush()


if __name__ == "__main__":
    main()
