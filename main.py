import os
import re

# A run of length L >= 2 appears in the interleaved buffer as the
# two-byte unit (letter, "1") repeated L times.
_REPEAT = re.compile(rb"(?P<c>.)1(?:(?P=c)1)+")
_RUN = re.compile(rb"(.)\1*")
_NUM = [str(i).encode() for i in range(1025)]


def _collapse(match):
    length = len(match[0]) >> 1
    if length < 1025:
        return match[1] + _NUM[length]
    return match[1] + str(length).encode()


def _collapse_run(match):
    length = len(match[0])
    if length < 1025:
        return match[1] + _NUM[length]
    return match[1] + str(length).encode()


def encode(data):
    data = data.rstrip(b"\r\n")
    size = len(data)
    if size == 0:
        return b""
    if size >= 24576:
        # Probe head/middle/tail windows: when runs are long on average,
        # collapsing runs directly in the original bytes beats building
        # the doubled interleaved buffer.  Short-run inputs (the costly
        # case for per-run callbacks) keep the interleave path below.
        mid = size >> 1
        runs = (
            len(_RUN.findall(data[:512]))
            + len(_RUN.findall(data[mid - 256 : mid + 256]))
            + len(_RUN.findall(data[-512:]))
        )
        if runs * 8 < 1536:
            return _RUN.sub(_collapse_run, data)
    # Start from the length-1 encoding of every position: letter, "1",
    # letter, "1", ...  Both slice assignments run at C speed, so inputs
    # dominated by short runs need almost no per-run Python work.
    buf = bytearray(size + size)
    buf[0::2] = data
    buf[1::2] = b"1" * size
    # Only genuine runs (length >= 2) are wrong in that buffer; collapse
    # each repeated unit into letter + decimal length.  Single letters
    # already carry their correct "1" and pass through untouched.
    return _REPEAT.sub(_collapse, bytes(buf))


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    for name in os.listdir(in_dir):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
            fh.write(encode(data))


if __name__ == "__main__":
    main()
