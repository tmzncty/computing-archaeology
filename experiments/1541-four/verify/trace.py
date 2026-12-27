"""Repeat the PAL C64 benchmark with zero to four true drives in VICE 3.9."""

import argparse
import csv
from hashlib import sha256
from pathlib import Path
import re
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
TEAM = ROOT.parent / "1541-team"
ROMS = runpy.run_path(TEAM / "verify/trace.py")["ROMS"]
board = runpy.run_path(ROOT / "board.py")


def build(tmp, n):
    subprocess.run(["ca65", "-D", f"DRIVES={n}", ROOT / "four.s", "-o", "four.o"],
                   cwd=tmp, check=True)
    subprocess.run(["ld65", "-C", TEAM / "team.cfg", "-Ln", "four.lbl",
                    "-o", "four.prg", "four.o"], cwd=tmp, check=True)
    return {name[1:]: int(pc, 16) for _, pc, name in
            map(str.split, (tmp / "four.lbl").read_text().splitlines())}


def monitor(labels, n, end, detailed):
    word = end.to_bytes(2, "little").hex(" ")
    lines = ["break C:a474", "g", "delete", 'load "four.prg" 0',
             f"> 002d {word} {word} {word}", "> 0277 52 55 4e 0d", "> 00c6 04"]
    stops = ["main", "done", "success"]
    if detailed:
        stops = (["main", "install", "launch", "local"] +
                 ["job_end"] * (45 // (n + 1)) + ["join"] +
                 ["added"] * n + ["done", "success"])
    for name in dict.fromkeys(stops + ["failure"]):
        lines.append(f"break C:{labels[name]:04x}")
    lines.append("stopwatch reset")
    for name in stops:
        lines += ["g", "m C:c000 c001", "m C:c025 c025"]
        for unit in range(8, 8 + n):
            for addr, size in [(0x77, 2), (0x5d0, 2), (0x5f5, 1)]:
                lines.append(f"m {unit}:{addr:04x} {unit}:{addr+size-1:04x}")
        if name == "done":
            for ptr in [labels["total"]] + [labels["replies"] + 2*i for i in range(n)]:
                lines.append(f"m C:{ptr:04x} {ptr+1:04x}")
    for unit in range(8, 8 + n):
        last = labels["__DRIVE_RUN__"] + labels["__DRIVE_SIZE__"] - 1
        lines.append(f'bsave "unit{unit}" 0 {unit}:0500 {unit}:{last:04x}')
    return "\n".join(lines + ["quit", ""]), stops


def emulate(tmp, options, n):
    cmd = ["x64sc", "-console", "-nativemonitor", "-default", "-seed", "1541",
           "-model", "c64c", *options, "-warp", "+sound", "-pal"]
    for u in range(8, 12):
        cmd.extend([f"-drive{u}type", "1541" if u < 8+n else "0",
                    f"-drive{u}truedrive", f"+virtualdev{u}", f"+iecdevice{u}",
                    f"-drive{u}idle", "0"])
    cmd.extend(["-limitcycles", "30000000", "-moncommands", "commands",
                "-monlog", "-monlogname", "log"])
    run = subprocess.run(cmd, cwd=tmp, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, timeout=60)
    log = (tmp / "log").read_text(encoding="latin1") if (tmp / "log").exists() else ""
    if run.returncode or "ERROR --" in log:
        raise RuntimeError(log[-1000:] + run.stdout.decode(errors="replace")[-1800:])
    return re.split(r"(?m)^\.C:", log.split("Stopwatch reset to 0.")[-1])[1:]


def observations(n, labels, stops, blocks):
    expected = board["totals"](n)
    host_jobs = board["JOBS"][n::n+1]
    host_total = 0
    host_index = 0
    rows = []
    for event, block in zip(stops, blocks, strict=True):
        line = block.partition("\n")[0]
        if int(line[:4], 16) != labels[event]:
            raise RuntimeError(f"expected {event}, saw {line}")
        mem = {k: int.from_bytes(bytes.fromhex(v), "little") for k, v in re.findall(
            r"(?m)^>((?:C|8|9|10|11):[0-9a-f]{4})  ((?:[0-9a-f]{2} ){1,2})", block)}
        counts = [mem[f"{u}:05d0"] for u in range(8, 8+n)]
        jobs = [mem[f"{u}:05f5"] for u in range(8, 8+n)]
        if event in ("main", "launch", "done"):
            for u in range(8, 8+n):
                listen = 0x28 if event == "launch" else 0x20 + u
                if mem[f"{u}:0077"] != (0x40 + u) * 256 + listen:
                    raise RuntimeError(f"unexpected addresses for unit {u} at {event}")
        if event == "job_end":
            if mem["C:c025"] != host_index + 1:
                raise RuntimeError("unexpected host job number")
            host_total += board["solutions"](*host_jobs[host_index])
            host_index += 1
            if mem["C:c000"] != host_total:
                raise RuntimeError("host prefix count differs from the coordinate solver")
        if event == "done":
            replies = [mem[f'C:{labels["replies"] + i*2:04x}'] for i in range(n)]
            if (tuple(counts + [mem["C:c000"]]) != expected or replies != counts or
                    mem[f'C:{labels["total"]:04x}'] != sum(expected) or
                    jobs + [mem["C:c025"]] != [len(board["JOBS"][i::n+1]) for i in range(n+1)]):
                raise RuntimeError(f"incorrect partition or transfer for {n} drives")
        # Keep all boundaries and the nine progress samples in the four-drive run.
        if event != "job_end" or n == 4:
            scores = [mem["C:c000"], *counts] + [""] * (4-n)
            if event in ("main", "install", "launch", "local"):
                scores = [""] * 5  # counters may still hold power-on RAM
            rows.append((n, event, int(line.split()[-1]), *scores))
    return rows


def trial(options, n, detailed):
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        labels = build(tmp, n)
        prg = (tmp / "four.prg").read_bytes()
        base = int.from_bytes(prg[:2], "little") - 2
        commands, stops = monitor(labels, n, base + len(prg), detailed)
        (tmp / "commands").write_text(commands)
        blocks = emulate(tmp, options, n)
        start = labels["__DRIVE_LOAD__"] - base
        code = prg[start:start + labels["__DRIVE_SIZE__"]]
        for unit in range(8, 8+n):
            if (tmp / f"unit{unit}").read_bytes() != code:
                raise RuntimeError(f"code mismatch on unit {unit}")
    return observations(n, labels, stops, blocks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom_dir", type=Path)
    parser.add_argument("--data-dir", type=Path)
    args = parser.parse_args()
    options = ["-directory", args.data_dir.resolve()] if args.data_dir else []
    for flag, (name, digest) in ROMS.items():
        path = args.rom_dir.resolve() / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"unexpected ROM {path}")
        options.extend(["-" + flag, path])

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["drives", "event", "cycles", "c64", "unit8", "unit9", "unit10", "unit11"])
    for n in range(5):
        rows = trial(options, n, True)
        if trial(options, n, False) != [r for r in rows if r[1] in ("main", "done", "success")]:
            raise RuntimeError(f"extra stops changed the observations for {n} drives")
        writer.writerows(rows)


if __name__ == "__main__":
    main()
