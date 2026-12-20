# Fastest Run-Length Encoder

![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg) ![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/yuniasandria/rle-interleave-b1180/rank.svg) ![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/yuniasandria/rle-interleave-b1180/reward.svg)

Entry for the [Fastest Run-Length Encoder bounty](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58).

## Task

Each input file holds one string of lowercase letters `a`-`z`
(1 to 900,000 characters, optionally terminated by a newline).
The output is its run-length encoding with no separators: every maximal
run becomes the letter followed by its decimal length, and a run of
length 1 is written with an explicit `1`. For example `aaabbc` becomes
`a3b2c1`, and `abc` becomes `a1b1c1`.

## Approach

Most hidden cases are dominated by short runs, so the encoder avoids
per-run Python work for the common case:

1. Build the length-1 encoding of every position in one shot. A
   `bytearray` of twice the input size receives the letters on even
   indices and the byte `1` on odd indices via slice assignment, both
   at C speed.
2. In that interleaved buffer, a genuine run of length `L >= 2` shows
   up as the two-byte unit `(letter, "1")` repeated `L` times. A single
   compiled regular expression finds those repetitions and a small
   callback replaces each with the letter plus its decimal length.
3. Letters that occur once already carry the correct `1` and are never
   touched, so random or near-random inputs cost little more than the
   two slice assignments and one regex scan.

For large inputs dominated by long runs, a cheap probe of the head,
middle and tail windows detects that shape first; those inputs skip the
doubled buffer and collapse each run directly in the original bytes
with one regex substitution, since per-run callbacks are rare there.
Short-run inputs always take the interleave path, where callbacks only
fire for runs of length at least 2.

Run lengths below 1025 are served from a precomputed table of decimal
byte strings; longer runs format their length on demand, which covers
digit boundaries such as 9/10, 99/100 and 999/1000 exactly.

## Interface

`main.py` runs under Python 3.13 with only the standard library
(`os`, `re`). It reads every `<id>.in` file from
`MAKEFUN_INPUT_DIR` (falling back to `/input`) and writes the matching
`<id>.out` file to `MAKEFUN_OUTPUT_DIR` (falling back to `/output`).
Trailing CR/LF line endings are stripped before encoding.

## Validation

The encoder was fuzz-checked against a naive per-character reference
over random alphabets of several sizes, structured short/long run
mixtures, halving runs, exact digit-boundary lengths, and CRLF-terminated
inputs, and benchmarked against an `itertools.groupby` baseline on
synthetic cases shaped like the hidden set.
