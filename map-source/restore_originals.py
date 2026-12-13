"""Restore original GSHHG source datasets from transport-sized parts."""
from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parent
SOURCES = {
    "gshhs_i.dat": (9, "ad5e6fcb424b9d6bf86c396d4d982ddf0392fcb9d568b3716e3434f04a733e5d"),
    "gshhsmeta_i.dat": (6, "7fded55ecd6c2467a93ed9900410524539588193b9e48141e97fa46aa5da9aa4"),
}

def main():
    for name, (count, expected) in SOURCES.items():
        data = b"".join((ROOT / "original-parts" / f"{name}.part{i:02}").read_bytes() for i in range(count))
        actual = hashlib.sha256(data).hexdigest()
        if actual != expected:
            raise ValueError(f"Checksum mismatch for {name}: {actual}")
        (ROOT / name).write_bytes(data)
        print(f"Verified and restored {name} ({len(data)} bytes)")

if __name__ == "__main__":
    main()
