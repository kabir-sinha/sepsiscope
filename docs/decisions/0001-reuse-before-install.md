# 0001 — Minimal toolchain: uv and libomp

**Date:** 2026-10-10 · **Status:** Accepted

## Context
The project should run on a standard Python 3.13 and Node installation without duplicate
runtimes.

## Decision
Python 3.13, Node 26 (which satisfies Vite 8's `^20.19.0 || >=22.12.0`), npm and git are
used as installed. uv and, on macOS, the OpenMP runtime libomp are the only additions.

## Alternatives
- A uv-managed Python download: not needed when Python 3.13 is installed (ADR 0002).
- An older Node line: not needed; Node 26 already satisfies Vite's `engines`.

## Consequences
After a change of the installed Python 3.13, `uv sync` rebuilds `.venv`.

## Sources
[uv](https://docs.astral.sh/uv/) ·
[libomp](https://openmp.llvm.org/) ·
[Vite on npm (engines)](https://www.npmjs.com/package/vite)
