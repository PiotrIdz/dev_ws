"""Pakiet do przeliczenia wyników. Odczyt wyłącznie z wybranej wersji Git."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import subprocess
import tarfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'Dane_do_recenzji/'
INCLUDE = ('camera_projection.csv', 'praca', 'src/rws_1', 'src/rws_control',
           'output/pdf/Praca_robocza.pdf')
EXCLUDE = {'praca/Do_zlozenia.md', 'praca/Recenzja.md'}


def write(z, name, data):
    info = ZipInfo(PREFIX + name, date_time=(1980, 1, 1, 0, 0, 0))
    info.external_attr = 0o100644 << 16
    z.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=6)


def make(dest, revision):
    tree = subprocess.check_output(
        ['git', 'rev-parse', '--verify', '--end-of-options', revision + '^{tree}'],
        cwd=ROOT, text=True).strip()
    sums = {}
    with ZipFile(dest, 'x') as out:
        def add(name, data):
            write(out, name, data)
            sums[name] = sha256(data).hexdigest()

        with subprocess.Popen(['git', 'archive', '--format=tar', tree, '--', *INCLUDE],
                              cwd=ROOT, stdout=subprocess.PIPE) as git:
            with tarfile.open(fileobj=git.stdout, mode='r|') as src:
                for file in src:
                    if not file.isfile() or file.name in EXCLUDE:
                        continue
                    data = src.extractfile(file).read()
                    add(file.name, data)
                    if file.name == 'praca/Odtworzenie.md':
                        add('Odtworzenie.md', data)
            if git.wait():
                raise RuntimeError('Błąd odczytu plików z Git')
        for path in ('Odtworzenie.md', 'praca/Praca.md', 'output/pdf/Praca_robocza.pdf',
                     'praca/dyskusja/przyklad.py', 'praca/dyskusja/sprawdzenie_oceny.py'):
            if path not in sums:
                raise ValueError(f'Brak pliku {path} w wybranej wersji')
        add('WERSJA.txt', f'PiotrIdz/dev_ws\nGit tree {tree}\n'.encode())
        manifest = ''.join(f'{sums[p]}  {p}\n' for p in sorted(sums))
        write(out, 'SHA256SUMS', manifest.encode())
    with ZipFile(dest) as z:
        if len(z.namelist()) != len(sums) + 1 or z.read(PREFIX+'SHA256SUMS') != manifest.encode():
            raise ValueError('Niepełny spis plików')
        for name, digest in sums.items():
            if sha256(z.read(PREFIX+name)).hexdigest() != digest:
                raise ValueError(f'Błąd odczytu {name}')
    print(f'{dest}  {len(sums)} sprawdzonych plików oraz SHA256SUMS')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('plik', type=Path, help='Ścieżka do nowego pliku ZIP')
    parser.add_argument('--wersja', default='HEAD', help='Rewizja Git, domyślnie HEAD')
    args = parser.parse_args()
    make(args.plik, args.wersja)
