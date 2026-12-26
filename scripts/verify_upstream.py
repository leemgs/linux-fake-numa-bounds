#!/usr/bin/env python3
"""Verify that every kernel-source claim in the letter is anchored in the
verbatim upstream files stored under ``upstream/``.

The files were downloaded on 2026-12-26 from the torvalds/linux tags
v3.3-rc2, v6.12 and v7.4 (see ``upstream/commit_metadata.json`` for the tag
and commit hashes).  This script checks a list of literal source strings (the
"anchors") and writes ``data/derived/upstream_anchors.json`` with PASS/FAIL
and the SHA-256 of every file, so a reviewer can re-run the check offline:

    python3 scripts/verify_upstream.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UP = ROOT / "upstream"
OUT = ROOT / "data" / "derived" / "upstream_anchors.json"

ANCHORS: list[tuple[str, str, str]] = [
    # ---- Linux v3.3-rc2 (archived study kernel) --------------------------
    ("v3.3-rc2", "arch/x86/mm/numa_emulation.c",
     "u64 dma32_end = PFN_PHYS(MAX_DMA32_PFN);",
     "v3.3-rc2 anchor is the constant 4 GiB (PFN_PHYS(MAX_DMA32_PFN))"),
    ("v3.3-rc2", "arch/x86/mm/numa_emulation.c",
     "size = PFN_PHYS((unsigned long)(size >> PAGE_SHIFT) / nr_nodes);",
     "division in page units"),
    ("v3.3-rc2", "arch/x86/mm/numa_emulation.c",
     "big = ((size & ~FAKE_NODE_MIN_HASH_MASK) * nr_nodes) /",
     "big-node remainder formula"),
    ("v3.3-rc2", "arch/x86/mm/numa_emulation.c",
     "while (end - start - mem_hole_size(start, end) < size) {",
     "extend a node in 32 MiB steps until non-reserved bytes reach size"),
    ("v3.3-rc2", "arch/x86/mm/numa_emulation.c",
     "if (end < dma32_end && dma32_end - end -",
     "4 GiB snap branch"),
    ("v3.3-rc2", "arch/x86/mm/numa_emulation.c",
     "if (limit - end - mem_hole_size(end, limit) < size)",
     "leftover absorption"),
    ("v3.3-rc2", "arch/x86/mm/numa_emulation.c",
     "ret = emu_setup_memblk(ei, pi, nid++ % nr_nodes,",
     "interleaved node ids mod N"),
    ("v3.3-rc2", "arch/x86/mm/numa_emulation.c",
     "if (physi >= numa_dist_cnt || physj >= numa_dist_cnt)",
     "distance transform without a physical distance table"),
    ("v3.3-rc2", "arch/x86/mm/numa_emulation.c",
     "for (i = 0; i < ARRAY_SIZE(__apicid_to_node); i++) {",
     "__apicid_to_node rewritten to the first emulated node"),
    ("v3.3-rc2", "arch/x86/mm/numa_emulation.c",
     "physnid = emu_nid_to_phys[nid];",
     "numa_add_cpu(): CPU added to every emulated node of its physical node"),
    ("v3.3-rc2", "arch/x86/mm/numa.c",
     "numa_add_memblk(0, 0, PFN_PHYS(max_pfn));",
     "v3.3-rc2 dummy_numa_init() physical block is [0, max_pfn)"),
    ("v3.3-rc2", "arch/x86/include/asm/numa.h",
     "#define FAKE_NODE_MIN_SIZE\t((u64)32 << 20)",
     "32 MiB split granularity"),
    ("v3.3-rc2", "arch/x86/include/asm/dma.h",
     "#define MAX_DMA32_PFN ((4UL * 1024 * 1024 * 1024) >> PAGE_SHIFT)",
     "MAX_DMA32_PFN is a PFN encoding the 4 GiB boundary"),
    ("v3.3-rc2", "arch/x86/include/asm/mmzone_32.h",
     "#define MAX_NR_PAGES 16777216",
     "physnode_map section arithmetic"),
    ("v3.3-rc2", "arch/x86/include/asm/mmzone_32.h",
     "#define MAX_SECTIONS 1024",
     "physnode_map section arithmetic"),
    ("v3.3-rc2", "arch/x86/include/asm/mmzone_32.h",
     "#define PAGES_PER_SECTION (MAX_NR_PAGES/MAX_SECTIONS)",
     "64 MiB sections"),
    ("v3.3-rc2", "arch/x86/Kconfig",
     "config ZONE_DMA32",
     "ZONE_DMA32 is default X86_64"),
    ("v3.3-rc2", "arch/x86/Kconfig",
     "config NUMA_EMU",
     "v3.3 NUMA_EMU depends on NUMA (x86 only)"),
    ("v3.3-rc2", "Documentation/x86/x86_64/fake-numa-for-cpusets",
     "Using numa=fake and CPUSets for Resource Management",
     "v3.3-rc2 documentation file (no .txt extension)"),
    ("v3.3-rc2", "mm/vmstat.c",
     "__inc_zone_state(z, NUMA_MISS);",
     "numa_miss/numa_foreign updated in pairs"),
    ("v3.3-rc2", "mm/vmstat.c",
     "__inc_zone_state(preferred_zone, NUMA_FOREIGN);",
     "numa_foreign counterpart"),
    ("v3.3-rc2", "mm/vmstat.c",
     "s8 __percpu *p = pcp->vm_stat_diff + item;",
     "SMP zone counters are per-CPU s8 differentials (explains the 7-event gap)"),

    # ---- Linux v6.12 (generic numa_emulation path) -----------------------
    ("v6.12", "mm/numa_emulation.c",
     "u64 dma32_end = numa_emu_dma_end();",
     "v6.12/v7.4 anchor is the arch hook numa_emu_dma_end()"),
    ("v6.12", "mm/numa_emulation.c",
     "if (end < dma32_end && dma32_end - end -",
     "same snap branch"),
    ("v6.12", "mm/numa_emulation.c",
     "if (get_option(&emu_cmdline, &dist) == 2)",
     "explicit distance list numa=fake=N:d1,d2,... (since v3.5)"),
    ("v6.12", "mm/numa_emulation.c",
     "size = PFN_PHYS((unsigned long)(size >> PAGE_SHIFT) / nr_nodes);",
     "same splitter body as v3.3-rc2"),
    ("v6.12", "mm/numa_emulation.c",
     "if (strchr(emu_cmdline, 'U')) {",
     "uniform mode numa=fake=<N>U is ALREADY in v6.12 (not added in v7.4)"),
    ("v6.12", "mm/numa_emulation.c",
     "min_size = uniform_size(max_addr, addr, 0, nr_nodes);",
     "uniform split sizes nodes by physical capacity and ignores holes (hole = 0)"),
    ("v6.12", "mm/numa_emulation.c",
     "\t\t\t\t\t&& !uniform)",
     "uniform split skips the absorb branch"),
    ("v6.12", "Documentation/admin-guide/kernel-parameters.txt",
     "numa=fake=<N>U",
     "numa=fake=<N>U (no space) documented for ARM64/RISCV/X86 already in v6.12"),
    ("v6.12", "drivers/base/arch_numa.c",
     "return memblock_start_of_DRAM() + SZ_4G;",
     "generic arch hook: DRAM base + 4 GiB"),
    ("v6.12", "drivers/base/arch_numa.c",
     "ret = numa_add_memblk(0, start, end + 1);",
     "arch_numa dummy_numa_init spans [start_of_DRAM, end_of_DRAM)"),
    ("v6.12", "arch/x86/mm/numa.c",
     "return PFN_PHYS(MAX_DMA32_PFN);",
     "x86 hook stays at absolute 4 GiB"),
    ("v6.12", "mm/Kconfig",
     "config NUMA_EMU",
     "NUMA_EMU moved under mm/Kconfig"),
    ("v6.12", "mm/Kconfig",
     "depends on NUMA_MEMBLKS",
     "v6.12 NUMA_EMU depends on NUMA_MEMBLKS"),
    ("v6.12", "mm/numa_memblks.c",
     "numa_emulation(&numa_meminfo, numa_distance_cnt);",
     "generic numa_init() calls numa_emulation()"),
    ("v6.12", "mm/mm_init.c",
     "for_each_mem_pfn_range(i, nid, &start_pfn, &end_pfn, NULL)",
     "absent_pages_in_range() counts memblock.memory (present) holes only"),
    ("v6.12", "mm/cma.c",
     "if (page_zone(pfn_to_page(pfn)) != zone)",
     "CMA activation requires the whole area in one zone"),
    ("v6.12", "mm/cma.c",
     "pr_err(\"CMA area %s could not be activated\\n\", cma->name);",
     "CMA error message"),
    ("v6.12", "mm/cma.c",
     "cma->count = 0;",
     "failed CMA area is disabled and its pages are freed"),
    ("v6.12", "mm/cma.c",
     "addr = memblock_alloc_range_nid(size, alignment, SZ_4G,",
     "default cma= bottom-up allocation starts at absolute 4 GiB"),
    ("v6.12", "Documentation/admin-guide/kernel-parameters.txt",
     "numa=fake=<N>",
     "numa=fake documented for ARM64, RISCV, X86"),
    ("v6.12", "Documentation/admin-guide/kernel-parameters.txt",
     "cma=nn[MG]@[start[MG][-end[MG]]]",
     "cma= boot parameter documented"),
    ("v6.12", "arch/x86/kernel/setup.c",
     "dma_contiguous_reserve(max_pfn_mapped << PAGE_SHIFT);",
     "x86 default CMA limit is the mapped top (> 4 GiB): bottom-up allocation starts at absolute 4 GiB"),
    ("v6.12", "arch/arm64/mm/init.c",
     "max_zone_phys(DMA_BIT_MASK(32));",
     "arm64 ZONE_DMA32 limit = min(4 GiB, end_of_DRAM) -- absolute, not DRAM-relative"),
    ("v6.12", "arch/arm64/mm/init.c",
     "if (memblock_start_of_DRAM() < U32_MAX)",
     "max_zone_phys() clamps the zone limit to absolute 4 GiB when DRAM starts below 4 GiB"),
    ("v6.12", "arch/arm64/mm/init.c",
     "dma_contiguous_reserve(arm64_dma_phys_limit);",
     "arm64 default CMA is placed below the DMA limit (<= 4 GiB absolute), not bottom-up from 4 GiB"),
    ("v6.12", "kernel/dma/contiguous.c",
     "ret = cma_declare_contiguous(base, size, limit, 0, 0, fixed,",
     "dma_contiguous_reserve_area() passes the arch limit to cma_declare_contiguous()"),

    # ---- Linux v7.4 (current mainline at study time) ---------------------
    ("v7.4", "mm/numa_emulation.c",
     "ret = fix_pxm_node_maps(max_emu_nid);",
     "v7.4 remaps pxm/node maps for later physical-node hotplug (63db8170bf34, v6.14)"),
    ("v7.4", "mm/numa_emulation.c",
     "nr_created = ret - nid;",
     "v7.4 fixes the uniform-split under-allocation check (3a3fc1dfd6a9)"),
    ("v7.4", "mm/numa_emulation.c",
     "if (get_option(&emu_cmdline, &dist) == 2)",
     "distance list retained"),
    ("v7.4", "mm/arch_numa.c",
     "return memblock_start_of_DRAM() + SZ_4G;",
     "arch_numa moved to mm/arch_numa.c in v7.4"),
    ("v7.4", "arch/x86/mm/numa.c",
     "return PFN_PHYS(MAX_DMA32_PFN);",
     "x86 hook unchanged"),
    ("v7.4", "mm/Kconfig",
     "depends on X86 || GENERIC_ARCH_NUMA",
     "v7.4 NUMA_EMU reachable on x86 or GENERIC_ARCH_NUMA (arm64/RISC-V)"),
    ("v7.4", "mm/numa_memblks.c",
     "numa_emulation(&numa_meminfo, numa_distance_cnt);",
     "generic numa_init() still calls numa_emulation()"),
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    results = []
    files = {}
    failures = 0
    for ver, rel, needle, claim in ANCHORS:
        path = UP / ver / rel
        ok = path.exists() and needle in path.read_text(errors="replace")
        if not ok:
            failures += 1
        results.append(
            {
                "version": ver,
                "file": rel,
                "needle": needle,
                "claim": claim,
                "pass": ok,
            }
        )
        if path.exists():
            files[f"{ver}/{rel}"] = {"sha256": sha256(path), "bytes": path.stat().st_size}
    # also hash every file under upstream/ (including files not in ANCHORS)
    all_files = sorted(p for p in UP.rglob("*") if p.is_file())
    hashes = {str(p.relative_to(UP)): sha256(p) for p in all_files}

    out = {
        "checked": "2026-12-26",
        "anchors_total": len(ANCHORS),
        "anchors_failed": failures,
        "all_pass": failures == 0,
        "anchors": results,
        "upstream_files_sha256": hashes,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n")

    for r in results:
        print(("PASS" if r["pass"] else "FAIL"), f"{r['version']}/{r['file']}", "|", r["claim"])
    print(f"\n{len(ANCHORS) - failures}/{len(ANCHORS)} anchors pass; {len(hashes)} upstream files hashed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
