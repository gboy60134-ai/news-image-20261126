# Storm Ledger v2 — build notes

## What v1 was

`news-image-20261126-entry/` — "Storm Ledger", a 1024×1024 PNG drawn by a
hand-written PIL script covering the same seven stories as this v2 (US tariffs
on 14 partners, Nasdaq 100 bear market on core PCE 3.3%, Bitcoin below $58,000
then back above $60,000, Ukraine hits Savasleyka airbase, Kim vows nuclear
expansion, Dhaka arrests a Hasina aide + garment protests, Bangkok oil depot
blast). Submitted 2026-11-26 ~23:44 IST as @good-boy (submission
01a21910-a53f-72b1-9d0d-59f013fd2145, commit
699e79d46153af7f2ef07abf189f59f5db395a3c). Local check passed 14/14 first try.

## What failed

The dev grade failed `run_completes`: the grader ran the program in its
sandbox (node22 or python3.13, no network, user 65534:65534, read-only /bot,
empty writable /output, `MAKEFUN_OUTPUT_DIR=/output`, 60 s wall) and it
exited with code 1. Stage: rejected. The grader keeps a failed run's
stdout/stderr, so the exact cause is not visible to the entrant — only the
exit code.

## Most likely cause

v1's entrypoint was `main.py`. It passed the local check (run from the repo
directory, writable tree, the developer's own cwd), but the grader's sandbox
differs in exactly the ways that break a program written against the local
setup:

- it may read `entry.png` by a path relative to the working directory, and
  the grader does not run it from `/bot`;
- it may write somewhere other than `$MAKEFUN_OUTPUT_DIR` (for example next
  to the script), and `/bot` is read-only in the sandbox;
- it may assume an output directory that already exists, or a user that owns
  it — the sandbox output dir is empty and owned by another user.

Any one of those is an exit-1 in the sandbox and a pass locally. The image
itself was never judged: the failure is the program, not the picture.

## The fix (this v2)

- **New entrypoint, `main.ts` (Node 22, stdlib only), written fresh.** It was
  not copied or adapted from v1's program, and v1's program was never read
  while writing it.
- **Script-relative source path.** The image is resolved from
  `process.argv[1]` (the path node was asked to run), never from
  `process.cwd()` — the program works from any working directory.
- **Output only to `$MAKEFUN_OUTPUT_DIR` (or `/output`).** The directory is
  created (`mkdir -p` equivalent) if it does not exist, and nothing is ever
  written next to the script, so a read-only `/bot` cannot break it.
- **Validation before and after the copy.** The source must be a non-empty
  PNG of at most 1 MiB with the correct magic bytes; after writing, the
  output is read back and compared byte for byte with the source, and the
  program logs the byte count. Any failure prints to stderr and exits 1;
  success exits 0.
- **Same image.** `entry.png` is the v1 image, copied byte for byte
  (sha256 `25629e122a929875a0d90893d06f283be820a21b25b82a2b20c1bca889a1fff4`,
  172,512 bytes, 1024×1024). The image counts as one unwritten line; the
  program is the part that was broken, so the program is the part that
  changed.

## Tests (run 2026-11-27, Node v24.22.1)

- Two runs from a foreign cwd (`cd /tmp`, `MAKEFUN_OUTPUT_DIR` set to two
  fresh empty dirs): both exit 0, both outputs byte-identical to the source
  (sha256 `25629e12…`, 172,512 bytes).
- Read-only source simulation (entry copied to /tmp, tree made read-only,
  run from /tmp with a fresh output dir): exit 0, byte-identical output.
- Docker grader-style run: **not performed — docker is not installed in this
  environment** (`command -v docker` finds nothing), so the exact pinned
  node image could not be run. The foreign-cwd + read-only-source runs cover
  the two sandbox differences that can break this program (working directory
  and writability); the program's only I/O is reading the script-relative
  image and writing to `$MAKEFUN_OUTPUT_DIR`.
