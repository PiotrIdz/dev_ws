"""Dobór warunków pilotażu z ruchów jednoosiowych bez sprzężenia wizyjnego."""
import csv
from pathlib import Path

import numpy as np


def main():
    directory = Path(__file__).resolve().parent / 'pomiar_02'
    data = np.genfromtxt(directory / 'stany.csv', delimiter=',', names=True)
    if np.any(np.diff(data['sim_ns']) < 0):
        raise ValueError('Cofnięcie czasu symulacji')
    with (directory / 'polecenia.csv').open() as stream:
        commands = [c for c in csv.DictReader(stream) if float(c['angle_rad']) > 0]
    if len(commands) != 12:
        raise ValueError('Oczekiwano 12 ruchów od zera')
    stamps, first = np.unique(data['sim_ns'], return_index=True)
    print('wiek [ms] | zakres i mediana zmiany kąta [mrad] | liczba powyżej 3,61 mrad')
    for age in (50, 100, 200, 300, 400):
        differences = []
        for c in commands:
            t = (stamps - int(c['last_state_ns'])) / 1e9
            q = data[c['axis'] + '_pos_rad'][first]
            if t[0] > 1.8 - age/1000 or t[-1] < 1.8:
                raise ValueError('Brak próbek do interpolacji')
            before, after = np.interp([1.8 - age/1000, 1.8], t, q)
            differences.append(abs(after - before)*1000)
        low, med, high = np.percentile(differences, [0, 50, 100])
        print(f'{age:3} | {low:.3f} – {high:.3f}, mediana {med:.3f} | '
              f'{np.count_nonzero(np.array(differences) > 3.61)}/12')


if __name__ == '__main__':
    main()
