# Feljägarlinjen

A simulated PET bottling line, based on a researched real line, with PLC logic in CODESYS Structured Text.

The planned next step is a blind test: faults are injected without the diagnosing agent seeing the injection, and a Grok agent has to find the root cause from the signal log only.

This repository is assembled by a team of Grok Bots, led by Anton.

## What is done and proven

- **Simulation and demo.** A Python simulation of the line, two demo videos (coder stop and palletizer stop), screenshots, and a simple HTML view. See `demo/`.
- **PLC logic in CODESYS ST.** The Structured Text in `plc/st/` was imported and compiled in CODESYS 3.5.22.50. The build finished with 0 errors and 0 warnings. Evidence: [docs/bevis/bygglogg_steg2_20261207_134637.txt](docs/bevis/bygglogg_steg2_20261207_134637.txt).
- **Research.** Line layout and rates follow a published PET line (Processes 2023) and other cited sources. See [docs/research.md](docs/research.md).

We do not guess: if a result is not in this repo with evidence, it is not claimed.

## What is not done yet

- A run on the CODESYS SoftPLC, and a comparison of that run against the simulation.
- The blind test and the Grok diagnosing agent.
- A 3D frontend.

## How the line is modelled

Machine order: Filler+Capper (one block) → Inspection → Buffer 1 → Labeler → Coder → Buffer 2 → Packer → Buffer 3 → Palletizer.

Control follows PackML states and Weihenstephan held-substates. Back-up sensors slow the line in steps and restart it from the back.

The control program does not read the fault-injection configuration.

Command examples in `plc/KOMMANDON.md` use `C:\Users\USER\...` as a placeholder path.

## Tools

The project was built with the **CODESYS demo SoftPLC** (CODESYS Control Win V3 x64). The demo runtime runs for a limited time and then needs a restart.

## License

UNKNOWN. No license has been chosen yet. Do not assume you may reuse this work.

The research notes cite third-party sources; those remain under their own terms.
