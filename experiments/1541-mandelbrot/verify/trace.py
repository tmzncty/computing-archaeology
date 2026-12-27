"""Rebuild the picture in VICE and compare every byte with the Python model."""

import argparse
import csv
from hashlib import sha256
from pathlib import Path
import re
import runpy
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
ROMS = runpy.run_path(ROOT.parent / "1541-team/verify/trace.py")["ROMS"]
model = runpy.run_path(ROOT / "mandel.py")
UNITS = range(8, 12)


def build(tmp, batch):
    flags = ["-D", f"BATCH={batch}"] if batch else ["-D", "SOLO=1"]
    subprocess.run(["ca65", *flags, ROOT / "mandel.s", "-o", "m.o"], cwd=tmp, check=True)
    subprocess.run(["ld65", "-C", ROOT / "mandel.cfg", "-Ln", "m.lbl",
                    "-o", "m.prg", "m.o"], cwd=tmp, check=True)
    return {name[1:]: int(pc, 16) for _, pc, name in
            map(str.split, (tmp / "m.lbl").read_text().splitlines())}


def monitor(labels, size, batch, detailed):
    word = (0x7ff + size).to_bytes(2, "little").hex(" ")
    lines = ["break C:a474", "g", "delete", 'load "m.prg" 0',
             f"> 002d {word} {word} {word}", "> 0277 52 55 4e 0d", "> 00c6 04"]
    stops = ["main"]
    if detailed and batch:
        stops += ["launch", "local"] + ["paint", "sample"] * 10 + ["join"]
        stops += (["incoming"] * (10 // batch) + ["fetched"]) * 4
    elif detailed:
        stops += ["local"] * 5
    stops += ["done", "ready"]
    for event in dict.fromkeys(stops + ["failure"]):
        lines.append(f"break C:{labels[event]:04x}")
    lines.append("stopwatch reset")
    frame = 0
    reply = 0
    for event in stops:
        lines.append("g")
        if event in ("paint", "incoming", "ready") and detailed and batch == 5:
            lines.append(f'screenshot "frame{frame:02d}.png" 2')
            frame += 1
        if event == "join":
            lines.append('bsave "host" 0 C:c000 C:c1ff')
        if batch and event in ("main", "launch", "local", "sample", "done"):
            lines.append("m C:c217 c217")
            for u in UNITS:
                lines += [f"m {u}:06f7 {u}:06f7", f"m {u}:0077 {u}:0078"]
                if event in ("launch", "local"):
                    last = 0x500 + labels["__DRIVE_SIZE__"] - 1
                    lines.append(f'bsave "{event}{u}" 0 {u}:0500 {u}:{last:04x}')
        if event == "incoming":
            lines.append(f'bsave "reply{reply}" 0 C:c000 C:{0xbfff+40*batch:04x}')
            reply += 1
    lines += ['bsave "bitmap" 0 C:2000 C:3f3f', 'bsave "screen" 0 C:0400 C:07e7',
              'bsave "colors" 0 C:d800 C:dbe7']
    if batch:
        for u in UNITS:
            lines.append(f'bsave "unit{u}" 0 {u}:0300 {u}:04ff')
    return "\n".join(lines + ["quit", ""]), stops


def emulate(tmp, options, batch):
    cmd = ["x64sc", "-console", "-nativemonitor", "-default", "-seed", "1541",
           "-model", "c64c", *options, "-warp", "+sound", "-pal"]
    for u in UNITS:
        cmd.extend([f"-drive{u}type", "1541" if batch else "0", f"-drive{u}truedrive",
                    f"+virtualdev{u}", f"+iecdevice{u}", f"-drive{u}idle", "0"])
    cmd += ["-limitcycles", "120000000", "-moncommands", "commands",
            "-monlog", "-monlogname", "log"]
    run = subprocess.run(cmd, cwd=tmp, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, timeout=180)
    log = (tmp / "log").read_text(encoding="latin1") if (tmp / "log").exists() else ""
    if run.returncode or "ERROR --" in log:
        raise RuntimeError(log[-1000:] + run.stdout.decode(errors="replace")[-1800:])
    return re.split(r"(?m)^\.C:", log.split("Stopwatch reset to 0.")[-1])[1:]


def observations(batch, labels, stops, blocks):
    rows = []
    samples = []
    for event, block in zip(stops, blocks, strict=True):
        line = block.partition("\n")[0]
        if int(line[:4], 16) != labels[event]:
            raise RuntimeError(f"expected {event}, saw {line}")
        if event in ("paint", "incoming"):
            continue
        counts = [""] * 5
        if batch and event in ("main", "launch", "local", "sample", "done"):
            mem = {k: bytes.fromhex(v) for k, v in re.findall(
                r"(?m)^>((?:C|8|9|10|11):[0-9a-f]{4})  ((?:[0-9a-f]{2} ){1,2})", block)}
            for u in UNITS:
                listen = 0x28 if event in ("launch", "local") else 0x20 + u
                if mem[f"{u}:0077"] != bytes([listen, 0x40 + u]):
                    raise RuntimeError(f"address mismatch for drive {u} at {event}")
            if event in ("sample", "done"):
                counts = [mem["C:c217"][0]] + [mem[f"{u}:06f7"][0] for u in UNITS]
                if event == "sample":
                    samples.append(counts)
                elif counts != [10] * 5:
                    raise RuntimeError(f"incomplete rows at done {counts}")
        rows.append((batch, event, int(line.split()[-1]), *counts))
    if samples:
        if [s[0] for s in samples] != list(range(1, 11)):
            raise RuntimeError("unexpected local progress")
        for column in zip(*samples):
            if not (0 < column[0] < column[3] <= column[-1] <= 10 and
                    sorted(column) == list(column)):
                raise RuntimeError(f"missing overlap or invalid progress {column}")
    return rows


def verify(tmp, batch, labels, prg, detailed):
    def check(name, expected):
        if (tmp / name).read_bytes() != expected:
            raise RuntimeError(f"unexpected {name} for batch {batch}")

    def check_pages(name, w):
        pages = (tmp / name).read_bytes()
        if pages[:200] + pages[256:456] != model["worker"](w):
            raise RuntimeError(f"incorrect worker {w} in {name}")

    check("bitmap", model["bitmap"]())
    check("screen", bytes([0x6e]) * 1000)
    if bytes(c & 15 for c in (tmp / "colors").read_bytes()) != bytes([3]) * 1000:
        raise RuntimeError("incorrect color RAM")
    if not batch:
        return
    for u in UNITS:
        check_pages(f"unit{u}", u - 7)
    if detailed:
        start = labels["__DRIVE_LOAD__"] - 0x7ff
        check_pages("host", 0)
        for u in UNITS:
            code = prg[start:start + labels["__DRIVE_SIZE__"]]
            before = (tmp / f"launch{u}").read_bytes()
            check(f"local{u}", code)
            if before[:-19] != code[:-19] or before[-19:] != bytes(19):
                raise RuntimeError(f"unexpected last write in flight on unit {u}")
        expected = b"".join(model["worker"](w) for w in range(1, 5))
        for i in range(40 // batch):
            check(f"reply{i}", expected[40*batch*i:40*batch*(i+1)])


def trial(options, batch, detailed, frames):
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        labels = build(tmp, batch)
        prg = (tmp / "m.prg").read_bytes()
        commands, stops = monitor(labels, len(prg), batch, detailed)
        (tmp / "commands").write_text(commands)
        blocks = emulate(tmp, options, batch)
        rows = observations(batch, labels, stops, blocks)
        verify(tmp, batch, labels, prg, detailed)
        if frames and detailed and batch == 5:
            frames.mkdir(parents=True, exist_ok=True)
            for i in range(19):
                name = f"frame{i:02d}.png"
                copyfile(tmp / name, frames / name)
        return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom_dir", type=Path)
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--frames", type=Path)
    args = parser.parse_args()
    options = ["-directory", args.data_dir.resolve()] if args.data_dir else []
    for flag, (name, digest) in ROMS.items():
        path = args.rom_dir.resolve() / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"unexpected ROM {path}")
        options.extend(["-" + flag, path])

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["rows_per_read", "event", "cycles", "c64", "unit8", "unit9", "unit10", "unit11"])
    for batch in (0, 1, 5):
        rows = trial(options, batch, True, args.frames)
        if trial(options, batch, False, None) != [r for r in rows if r[1] in ("main", "done", "ready")]:
            raise RuntimeError(f"intermediate stops changed the timing for batch {batch}")
        writer.writerows(rows)


if __name__ == "__main__":
    main()
