"""Publish the Make.fun news-image-20261206 v2 entry image.

This is the FULL-DAY v2 edition of Sunday 6 December 2026 (it supersedes
the partial-day v1): lead = Israel kills Hamas military chief Nafez Sabih;
second story = Verstappen wins the Abu Dhabi GP finale.

The entry image is committed in this repository as ``entry.png``. This
program copies it unchanged into the directory named by the
``MAKEFUN_OUTPUT_DIR`` environment variable (``/output`` when the variable
is unset), then re-reads the copy and checks it byte-for-byte against the
source (length and SHA-256) before reporting success. The program is
fully deterministic: the same committed image always produces the same
output bytes, with no network access, no timestamps and no randomness.

Running the program twice, into two different output directories, must
produce two files identical to each other and to the committed image.
"""

import hashlib
import os
import sys

# A PNG file always starts with these eight bytes.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def abort(message):
    """Print an error message to stderr and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def read_source(path):
    """Read the committed image and confirm it really is a PNG."""
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        abort(f"cannot read {path}: {exc}")
    if len(data) < len(PNG_MAGIC) or data[: len(PNG_MAGIC)] != PNG_MAGIC:
        abort(f"{path} does not start with the PNG signature")
    return data


def write_copy(path, data):
    """Write the bytes out, then re-read and verify them."""
    try:
        with open(path, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        abort(f"cannot write {path}: {exc}")
    try:
        with open(path, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        abort(f"cannot re-read {path} for verification: {exc}")
    if len(written) != len(data):
        abort(
            f"verification failed: {path} has {len(written)} bytes, "
            f"expected {len(data)}"
        )
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        abort(f"verification failed: SHA-256 mismatch for {path}")
    return written


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    data = read_source(source)
    digest = hashlib.sha256(data).hexdigest()

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        abort(f"cannot create output directory {out_dir}: {exc}")

    destination = os.path.join(out_dir, "entry.png")
    write_copy(destination, data)
    print(f"published {destination} ({len(data)} bytes, sha256 {digest})")


if __name__ == "__main__":
    main()
