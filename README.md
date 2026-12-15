# qnx8-rt-probe

A Windows host tool that cross-compiles a small C probe for QNX 8.0 (x86-64)
and checks the resulting ELF for QNX Neutrino symbols.

- QNX SDP: 8.0 (build 141)
- Target: x86-64 (QNX Neutrino)
- Toolchain: qcc -Vgcc_ntox86_64 (gcc 12.2.0)
- Host: Windows 11

## What it does

`tools/qnx8_doctor.py` loads the QNX SDP 8.0 environment, compiles
`src/qnx_rt_probe.c` with `qcc -Vgcc_ntox86_64`, and inspects the ELF:
64-bit little-endian, `e_machine=62` (x86-64), and QNX API symbols
(`ChannelCreate`, `ClockCycles`, `ChannelDestroy`, `_syspage_ptr`).

## Build and run

    call "E:\qnx\qnxsdp-env.bat"
    python tools\qnx8_doctor.py

Or:

    scripts\build_and_check.bat

Expected final line:

    PASS: build and static checks succeeded.

## QNX-specific evidence

- `src/qnx_rt_probe.c` includes `<sys/neutrino.h>` and `<sys/syspage.h>`.
- Calls QNX Neutrino APIs: `ChannelCreate`, `ClockCycles`, `ChannelDestroy`;
  reads `_syspage_ptr->num_cpu`.
- `tools/qnx8_doctor.py` invokes QNX 8.0 `qcc` and parses the target ELF.

## Known limitations

Built for QNX 8.0, not yet executed on a QNX target.
