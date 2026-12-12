# CleverSum

Sum one column of unsigned decimal integers in a delimited file. The result must fit in a 64-bit unsigned integer.

## Try it

Install [CleverLang 0.2.3](https://github.com/cleverlang/cleverlang/releases/tag/v0.2.3) and Clang. Run from the project root. Set `CLEVER` to the compiler executable if it is outside your PATH.

```sh
sh build.sh
printf 'coffee,small,3\ntea,large,7\n' > orders.csv
./out/cleversum orders.csv
# 10

printf 'item|500\nitem|15\n' > counts.txt
./out/cleversum counts.txt 2 '|' 1
# 515

python3 test.py
```

## Input contract

```
cleversum FILE [COLUMN [SEPARATOR [JOBS]]]
```

* The defaults select column 3, comma separation and 16 jobs. Column numbers begin at 1. Use 1 to 256 jobs. Files smaller than 1 MiB run serially.
* Supply a stable, mappable file under the working directory. Standard input and pipes are unsupported.
* Each LF ends a record. The final LF is optional. The separator must be a single byte other than LF. Quotation marks have no special meaning.
* Empty or missing fields contribute zero. A trailing CR in the selected field is stripped. Every remaining byte in that field must be an ASCII decimal digit. Omit headers, signs, whitespace and decimal points.
* Success prints the exact sum followed by a newline. Exit status 1 indicates a usage or file mapping error. Status 2 indicates an invalid field or a field or sum above 18,446,744,073,709,551,615.

## How it works

CleverSum compares 64 bytes at once to identify separator and newline positions. It walks those positions with a trailing-zero count and parses digits only in the selected field. Parallel jobs partition at record boundaries. Workers accumulate checked partial sums and combine them into one result.

For benchmarking, compare the same unsigned column sum on the same input. This tool implements one compiled reduction. It has no AWK expression evaluator or quoted CSV parser.

## Registry install

With [clever-pkg](https://github.com/cleverlang/clever-pkg) and CleverLang 0.2.3 installed, run `clever-pkg install cleversum`.

## Release measurements

| Task | CleverSum | bawk 0.1.1 | Blood time / Clever time |
|---|---:|---:|---:|
| Sum column 3 | 12.887 ms | 84.615 ms | 6.566× |

Apple M5 Max, macOS arm64, CleverLang 0.2.3, default repository build. Median of 16 alternating warm runs per executable. Wall time includes startup and output to the null device. Both commands use their own default scheduling unless labeled. Ratios above 1 favor Clever. Small differences can vary across runs.

[Inputs, commands and raw results](BENCHMARKS.md)

## License

[Apache 2.0 with LLVM Exceptions](LICENSE). See [NOTICE](NOTICE) for attribution.
