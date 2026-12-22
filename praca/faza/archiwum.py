"""Kompresja bezstratna dzienników po zakończeniu symulacji."""
import gzip
from pathlib import Path
import sys


def pack(path, block):
    for name in ('poza','stany','obrazy'):
        raw = path / f'{name}_{block}.csv'
        data = raw.read_bytes()
        packed = raw.with_suffix('.csv.gz')
        packed.write_bytes(gzip.compress(data, compresslevel=6, mtime=0))
        if gzip.decompress(packed.read_bytes()) != data:
            raise ValueError(f'Niepoprawne archiwum {packed}')


if __name__ == '__main__':
    pack(Path(sys.argv[1]), int(sys.argv[2]))
