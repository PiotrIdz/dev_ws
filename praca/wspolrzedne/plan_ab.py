"""Warunki porównania zapisane przed rejestracją."""
from random import Random


def plan_ab(blok):
    wyniki = [(wersja, wiek) for wersja in ('A', 'B') for wiek in (0, 200)]
    Random(1600 + blok).shuffle(wyniki)
    return wyniki
