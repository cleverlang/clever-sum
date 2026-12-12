# CleverSum benchmarks

| Task | CleverSum | bawk 0.1.1 | Blood time / Clever time |
|---|---:|---:|---:|
| Sum column 3 | 12.887 ms | 84.615 ms | 6.566× |

Apple M5 Max, macOS arm64, CleverLang 0.2.3, default repository build. Median of 16 alternating warm runs per executable. Wall time includes startup and output to the null device. Both commands use their own default scheduling unless labeled. Ratios above 1 favor Clever. Small differences can vary across runs.

The input has 4,571,186 generated comma-delimited records without quotes. Both commands sum the third column and produce identical bytes. CleverSum has a compiled integer reduction. The comparison includes the cost of running an AWK program.

Build the default executable as described in the README. Install bawk 0.1.1 on PATH and run the following from the checkout with Python 3. The harness checks output before timing and writes a fresh results file.

```sh
python3 benchmark.py ./out/cleversum bawk
```

[Recorded samples in milliseconds](benchmarks/samples.json). In each pair of arrays the first belongs to CleverSum and the second to bawk 0.1.1.
