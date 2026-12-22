"""Plan prób weryfikacyjnych, znak a oznacza stronę startu."""
import random


def plan(blok):
    warunki = [(a, w, 15) for a in (.2, -.2) for w in (0, 200)]
    random.Random(1200 + blok).shuffle(warunki)
    return warunki
