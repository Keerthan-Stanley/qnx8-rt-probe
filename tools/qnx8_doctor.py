#!/usr/bin/env python3
import argparse
import pathlib
import struct
import subprocess
import sys

DEFAULT_ENV = r"E:\qnx\qnxsdp-env.bat"
QNX_SYMBOLS = [b"ChannelCreate", b"ClockCycles", b"ChannelDestroy", b"_syspage_ptr"]

def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, shell=True)

def parse_elf(path):
    data = path.read_bytes()
    if len(data) < 64 or data[:4] != b"\x7fELF":
        return {"elf": False}
    is64 = data[4] == 2
    little = data[5] == 1
    endian = "<" if little else ">"
    e_type, e_machine = struct.unpack_from(endian + "HH", data, 16)
    return {
        "elf": True,
        "is64": is64,
        "little_endian": little,
        "e_type": e_type,
        "e_machine": e_machine,
        "is_x86_64": is64 and e_machine == 62,
        "has_qnx_strings": any(s in data for s in [b"QNX", b"Neutrino"]),
        "symbols_found": [s.decode() for s in QNX_SYMBOLS if s in data],
    }

def main():
    ap = argparse.ArgumentParser(description="QNX 8.0 host build doctor")
    ap.add_argument("--env", default=DEFAULT_ENV, help="Path to qnxsdp-env.bat")
    ap.add_argument("--source", default=r"src\qnx_rt_probe.c")
    ap.add_argument("--out", default=r"build\qnx_rt_probe")
    args = ap.parse_args()

    root = pathlib.Path(__file__).resolve().parent.parent
    source = (root / args.source).resolve()
    out = (root / args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    if not pathlib.Path(args.env).exists():
        print(f"FAIL: env script not found: {args.env}")
        return 2
    if not source.exists():
        print(f"FAIL: source not found: {source}")
        return 2

    env = pathlib.Path(args.env)
    r = run(f'call "{env}" && qcc -V', cwd=root)
    print("== QCC VERSION ==")
    print((r.stdout or r.stderr).strip())
    if r.returncode != 0:
        print("FAIL: qcc not available")
        return 3

    r = run(f'call "{env}" && qcc -Vgcc_ntox86_64 -o "{out}" "{source}"', cwd=root)
    print("== BUILD ==")
    print((r.stdout or r.stderr).strip() or "(no output)")
    if r.returncode != 0 or not out.exists():
        print("FAIL: build failed")
        return 4

    info = parse_elf(out)
    print("== ELF CHECK ==")
    for k, v in info.items():
        print(f"{k}: {v}")

    if not info.get("is_x86_64"):
        print("FAIL: output is not an x86-64 ELF")
        return 5
    if not info.get("symbols_found"):
        print("WARN: no QNX symbols found (binary may be stripped)")

    print("PASS: build and static checks succeeded.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
