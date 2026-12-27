"""Run a BASIC PRG against a hardware-level 1541 in VICE 3.9."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
ROMS = {
    "basic": ("basic-901226-01.bin", "89878cea0a268734696de11c4bae593eaaa506465d2029d619c0e0cbccdfa62d"),
    "kernal": ("kernal-901227-03.bin", "83c60d47047d7beab8e5b7bf6f67f80daa088b7a6a27de0d7e016f6484042721"),
    "chargen": ("chargen-901225-01.bin", "fd0d53b8480e86163ac98998976c72cc58d5dd8eb824ed7b829774e74213b420"),
    "dos1541": ("dos1541-325302-01+901229-05.bin", "d1d45afb46fd4e2b48d93ca367b889d75654a3b7acf73044e51f6d880c09369e"),
}


def build(tmp, mask):
    subprocess.run(["ca65", "-D", f"DRIVE_MASK={mask}", ROOT / "team.s",
                    "-o", "team.o"], cwd=tmp, check=True)
    subprocess.run(["ld65", "-C", ROOT / "team.cfg", "-Ln", "team.lbl",
                    "-o", "team.prg", "team.o"], cwd=tmp, check=True)
    return {name[1:]: int(address, 16) for _, address, name in
            map(str.split, (tmp / "team.lbl").read_text().splitlines())}


def script(labels, end, mask, probe):
    # The monitor loads the PRG into RAM. BASIC sees RUN in its keyboard queue.
    word = end.to_bytes(2, "little").hex(" ")
    lines = ["break C:a474", "g", "delete", 'load "team.prg" 0',
             f"> 002d {word} {word} {word}", "> 0277 52 55 4e 0d", "> 00c6 04"]
    stops = ["solo_start", "solo_end"] * 3 + ["upload"]
    stops += ["launch", "flush", "local", "join", "done"] * 3 + ["success"]
    points = list(dict.fromkeys(stops + ["failure"]))
    lines += [f"break C:{labels[k]:04x}" for k in points]
    lines.append("stopwatch reset")
    events = []

    def sample(name, address):
        events.append((name, address))
        lines.extend(["g", "m C:c000 c000", "m 8:05c0 8:05c0",
                      "m 8:007c 8:007c", "m C:0095 0095", "m 8:0200 8:0201"])
        if name == "done":
            lines.extend([f'm C:{labels["solo"]:04x} {labels["solo"] + 3:04x}',
                          "m C:0090 0090"])

    extra = len(points) + 1
    for name in stops:
        sample(name, labels[name])
        if not probe:
            continue
        if name == "local" and mask == 15:
            for count in (10, 23, 37):
                lines.append(f'break C:{labels["hit"]:04x} if @cpu:$c000 == ${count:02x}')
                sample("hit", labels["hit"])
                lines.append(f"delete {extra}")
                extra += 1
            probe = False
        if name == "join" and mask == 31:
            for kind, addr in [("wait", 0xed5a), ("bits", 0xed66)]:
                lines.append(f"break C:{addr:04x}")
                sample(kind, addr)
                lines.append(f"delete {extra}")
                extra += 1
            probe = False
    return "\n".join(lines + ["quit", ""]), events


def parse(log, events, labels, expected):
    text = log.split("Stopwatch reset to 0.")[-1]
    blocks = re.split(r"(?m)^\.C:", text)[1:]
    if len(blocks) != len(events):
        raise RuntimeError(f"missed a checkpoint\n{log[-700:]}")
    rows = []
    for (name, pc), block in zip(events, blocks):
        line = block.split("\n", 1)[0]
        if int(line[:4], 16) != pc:
            raise RuntimeError(f"expected {name}, got {line}")
        mem = {k: bytes.fromhex(v) for k, v in re.findall(
            r"(?m)^>([C8]:[0-9a-f]{4})  ((?:[0-9a-f]{2} ){1,4})", block)}
        host, drive = mem["C:c000"][0], mem["8:05c0"][0]
        if name == "done":
            result = mem[f'C:{labels["solo"]:04x}']
            if (result != bytes([92, expected, 92, 13]) or mem["C:0090"] != b"\x40"
                    or host != 92 - expected or drive != expected):
                raise RuntimeError(f"bad result {result.hex()} at {line}")
        if name == "flush" and mem["C:0095"] != b"3":
            raise RuntimeError("missing buffered byte")
        if name == "local" and mem["8:0200"] != b"U3":
            raise RuntimeError("unexpected drive command")
        rows.append((name, int(line.split()[-1]), host, drive, mem["8:007c"][0]))
    return rows


def run(options, mask, expected, probe):
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        labels = build(tmp, mask)
        binary = (tmp / "team.prg").read_bytes()
        end = int.from_bytes(binary[:2], "little") + len(binary) - 2
        commands, events = script(labels, end, mask, probe)
        (tmp / "commands").write_text(commands)
        command = ["x64sc", "-console", "-nativemonitor", "-default", "-seed", "1541", "-model", "c64c", *options,
                   "-warp", "+sound", "-pal", "-drive8type", "1541", "-drive8truedrive",
                   "+virtualdev8", "+iecdevice8", "-drive8idle", "0", "-limitcycles",
                   "8000000", "-moncommands", "commands", "-monlog", "-monlogname", "log"]
        result = subprocess.run(command, cwd=tmp, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=45)
        if result.returncode:
            raise RuntimeError(result.stdout.decode(errors="replace")[-2000:])
        return parse((tmp / "log").read_text(encoding="latin1"), events, labels, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom_dir", type=Path)
    parser.add_argument("--data-dir", type=Path, help="optional VICE system data directory")
    args = parser.parse_args()
    options = ["-directory", args.data_dir.resolve()] if args.data_dir else []
    for flag, (name, digest) in ROMS.items():
        path = args.rom_dir.resolve() / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"unexpected ROM {path}")
        options.extend(["-" + flag, path])

    print("mask,event,cycles,c64,drive,pending")
    for mask, expected in [(15, 46), (31, 64), (60, 68)]:
        rows = run(options, mask, expected, True)
        if mask != 60:
            plain = run(options, mask, expected, False)
            if plain != [r for r in rows if r[0] not in ("hit", "wait", "bits")]:
                raise RuntimeError("extra probes changed the main observations")
        for row in rows:
            print(f"{mask:02x}", *row, sep=",")


if __name__ == "__main__":
    main()
