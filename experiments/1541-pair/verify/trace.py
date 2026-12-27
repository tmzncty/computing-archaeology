"""Build the three PRGs and sample a C64 and two true drives in VICE 3.9."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
import runpy
import subprocess
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
TEAM = ROOT.parent / "1541-team"
ROMS = runpy.run_path(TEAM / "verify/trace.py")["ROMS"]
BOOT = ["break C:a474", "g", "delete"]
STOPS = ["main", "ready", "launch", "after8", "local", "join", "done", "success"]


def emulate(tmp, options, lines):
    (tmp / "commands").write_text("\n".join(lines + ["quit", ""]))
    cmd = ["x64sc", "-console", "-nativemonitor", "-default", "-seed", "1541",
           "-model", "c64c", *options, "-warp", "+sound", "-pal"]
    for n in (8, 9):
        cmd.extend([f"-drive{n}type", "1541", f"-drive{n}truedrive", f"+virtualdev{n}",
                    f"+iecdevice{n}", f"-drive{n}idle", "0"])
    cmd.extend(["-limitcycles", "5000000", "-moncommands", "commands",
                "-monlog", "-monlogname", "log"])
    run = subprocess.run(cmd, cwd=tmp, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, timeout=45)
    if run.returncode:
        raise RuntimeError(run.stdout.decode(errors="replace")[-1800:])
    log = (tmp / "log").read_text(encoding="latin1")
    if "ERROR --" in log:
        raise RuntimeError(log[-1200:])
    return re.split(r"(?m)^\.C:", log.split("Stopwatch reset to 0.")[-1])[1:]


def memory(block):
    return {k: bytes.fromhex(v) for k, v in re.findall(
        r"(?m)^>([C89]:[0-9a-f]{4})  ((?:[0-9a-f]{2} ){1,3})", block)}


def two_addresses(options):
    # Clear STATUS. LISTEN 8, LISTEN 9, SECOND $6f. Stop before sending any data.
    code = "a9 00 85 90 a9 08 20 b1 ff a9 09 20 b1 ff a9 6f 20 93 ff ea"
    lines = [*BOOT, "> c100 " + code, "break C:c109", "break C:c10e",
             "break C:c113", "stopwatch reset"]
    for go in ("g C:c100", "g", "g"):
        lines.extend([go, "m C:0090 0090", "m 8:0085 8:0085", "m 9:0085 9:0085"])
    with TemporaryDirectory() as folder:
        blocks = emulate(Path(folder), options, lines)
    states = [memory(b) for b in blocks]
    if ([m["C:0090"][0] for m in states] != [0, 0, 0x80] or
            states[-1]["8:0085"][0] != 0x29 or states[-1]["9:0085"][0] != 0x28):
        raise RuntimeError(f"unexpected LISTEN control {states}")


def script(labels, end, mode, probe):
    word = end.to_bytes(2, "little").hex(" ")
    lines = [*BOOT, 'load "pair.prg" 0', f"> 002d {word} {word} {word}",
             "> 0277 52 55 4e 0d", "> 00c6 04"]
    lines += [f"break C:{labels[k]:04x}" for k in STOPS + ["failure"]]
    lines.append("stopwatch reset")
    events = []

    def sample(name, addr):
        events.append((name, addr))
        lines.extend(["g", "m C:c000 c000", "m 8:05c0 8:05c0", "m 9:05c0 9:05c0",
                      "m 8:0077 8:0078", "m 9:0077 9:0078", "m 8:007c 8:007c"])

    extra = len(STOPS) + 2
    for stop in STOPS:
        sample(stop, labels[stop])
        if stop == "done":
            ptr = labels["eight"]
            lines.append(f"m C:{ptr:04x} {ptr + 2:04x}")
        if not probe:
            continue
        if stop == "after8" and mode == 0:
            for event, pc in (("wait", 0xed5a), ("bits", 0xed66)):
                lines.append(f"break C:{pc:04x}")
                sample(event, pc)
                lines.append(f"delete {extra}")
                extra += 1
        if stop == "local":
            for count in (10, 20, 30):
                lines.append(f'break C:{labels["hit"]:04x} if @cpu:$c000 == ${count:02x}')
                sample("hit", labels["hit"])
                lines.append(f"delete {extra}")
                extra += 1
    last = 0x500 + labels["__DRIVE_SIZE__"] - 1
    for n in (8, 9):
        lines.append(f'bsave "unit{n}.bin" 0 {n}:0500 {n}:{last:04x}')
    return lines, events


def trial(options, mode, probe):
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        subprocess.run(["ca65", "-D", f"MODE={mode}", ROOT / "pair.s", "-o", "pair.o"],
                       cwd=tmp, check=True)
        subprocess.run(["ld65", "-C", TEAM / "team.cfg", "-Ln", "pair.lbl",
                        "-o", "pair.prg", "pair.o"], cwd=tmp, check=True)
        labels = {name[1:]: int(pc, 16) for _, pc, name in
                  map(str.split, (tmp / "pair.lbl").read_text().splitlines())}
        binary = (tmp / "pair.prg").read_bytes()
        base = int.from_bytes(binary[:2], "little") - 2
        lines, events = script(labels, base + len(binary), mode, probe)
        blocks = emulate(tmp, options, lines)
        offset = labels["__DRIVE_LOAD__"] - base
        code = binary[offset:offset + labels["__DRIVE_SIZE__"]]
        for unit in (8, 9):
            if (tmp / f"unit{unit}.bin").read_bytes() != code:
                raise RuntimeError(f"drive {unit} did not receive the assembled code")

    rows = []
    for (event, pc), block in zip(events, blocks, strict=True):
        line = block.partition("\n")[0]
        if int(line[:4], 16) != pc:
            raise RuntimeError(f"expected {event}, saw {line}")
        mem = memory(block)
        counts = [mem[k][0] for k in ("C:c000", "8:05c0", "9:05c0")]
        if event == "done":
            replies = mem[f'C:{labels["eight"]:04x}']
            if counts != [34, 20, 38] or replies != bytes([20, 38, 92]):
                raise RuntimeError(f"unexpected split {counts}, replies {replies.hex()}")
        rows.append((mode, event, int(line.split()[-1]), *counts,
                     mem["8:0077"].hex(), mem["9:0077"].hex(), mem["8:007c"][0]))
    return rows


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

    two_addresses(options)
    print("mode,event,cycles,c64,drive8,drive9,address8,address9,pending8")
    for mode in range(3):
        rows = trial(options, mode, True)
        if trial(options, mode, False) != [r for r in rows if r[1] in STOPS]:
            raise RuntimeError("extra probes changed the common observations")
        for row in rows:
            print(*row, sep=",")


if __name__ == "__main__":
    main()
