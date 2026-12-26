# Visual transcriptions of archived screenshots

These transcriptions were read from the archived images (the images themselves
are not committed to this repository; they remain in the author's study folder
`03-study/study-numa-on-embedded-arm/numa-screenshot/`).

## 1. `numa-64bit-success-node-4.jpg`

- SHA-256: `deeeb44cb3ce8a661b9bbf35e3a9aa40a3a7a834fd9205d11252a6234fdfb8ed`
- Shows a CentOS 6 console (root prompt `[root@localhost /]#`) after a
  64-bit boot, running `dmesg | grep Faking`:

```
Faking a node at 0000000000000000-000000022f800000
Faking node 0 at 0000000000000000-0000000080000000 (2048MB)
Faking node 1 at 0000000080000000-0000000130000000 (2816MB)
Faking node 2 at 0000000130000000-00000001b0000000 (2048MB)
Faking node 3 at 00000001b0000000-000000022f800000 (2040MB)
```

Reading notes: the last line's printed size was checked at high zoom; the
span 0x1b0000000–0x22f800000 equals 2040 MiB, consistent with the printed
value. The config snapshot dated 2012-02-09
(`config-3.3.rc2-64bit-numa-emulator-20120209`) is the matching 64-bit
configuration.

The photo also shows the CentOS boot messages ending at `[root@localhost /]#`
(login prompt) — i.e. the machine booted normally.

## 2. `numa-32bit-failure-node-4-jarong.jpg`

- Shows a console stopped at:

```
Probing EDD (edd=off to disable)... ok
Decompressing Linux... Parsing ELF... done.
Booting the kernel.
```

- With a sticky note reading (handwriting):
  `2012.3.5 23:52 / 작업용 / Linux 3.2.9 - Binary Mem / sparse model /
  numa=fake=4 -> Fail / Intel Q9400 4G`

## 3. `numa-32bit-failure-node-4.jpg`

- Shows a Samsung SyncMaster monitor stopped at
  `Probing EDD (edd=off to disable)... ok`.

## 4. `numa-emulation-node2-8G.png` (actual content)

- A macOS Terminal capture (`invain@dev:~`) showing the tail of a per-node
  zone listing (`Node 0, zone DMA/Normal/HighMem`, `Node 1, zone HighMem`,
  numeric columns). No totals are legible enough to quote; it is not used
  for any number in the manuscript.

## 5. `numa-processor-1.png` … `numa-processor-4.png` (Meld `.config` diff)

- Four screenshots of a Meld diff between `/opt/linux-lkml-compile/.config`
  and `/opt/config-file-linux-3/config-3.3.rc2-32bit-numa-emulator-20120223`.
- They show the `.config` changes needed to enable 32-bit NUMA emulation on
  Linux 3.3.0-rc2 (e.g. `CONFIG_NUMA=y`, `CONFIG_NUMA_EMU=y`,
  `CONFIG_NODES_SHIFT=4`, `CONFIG_DISCONTIGMEM_MANUAL=y`,
  `CONFIG_HIGHMEM64G=y`, `CONFIG_X86_PAE=y`).

## 6. `numa-menuconfig-linux-3.3.0-rc4.png`

- `make menuconfig` screen (`Linux/i386 3.3.0-rc4 Kernel Configuration`,
  Processor type and features) showing:
  - `[*] Numa Memory Allocation and Scheduler Support`
  - `[*] NUMA emulation`
  - `(4) Maximum NUMA Nodes (as a power of 2)`
  - `Memory model (Sparse Memory)` in the menu; `[*] Allow for memory
    hot-add`, `[*] Allow for memory compaction`, `-*- Page migration`,
    `[*] Enable KSM for page merging`, `[ ] Transparent Hugepage Support`.

## 7. Text transcriptions kept as-is

`evidence/notes/numa-32bit-test-config-summary-20120223.txt` contains the
32-bit 4-node session (dmesg Faking lines, `numactl --hardware`, `numastat`,
`/proc/meminfo`, `uname -a`); SHA-256:
`7d42040f5c7f36c7476965705436e040974c26c9bdbb5b294824cf8444f0fbc7`.
The supplied text file itself is copied verbatim under `evidence/notes/`.
