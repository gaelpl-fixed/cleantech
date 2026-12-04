# ALFA 3.10 – ranking wyników wyszukiwania wizualnego

Wersja 3.10 rozszerza analizę odpowiedzi Google Cloud Vision Web Detection o ranking kandydatów z katalogu aplikacji.

## Sygnały rankingu

- **Wzmianka o modelu – 65 pkt:** pełna nazwa modelu po normalizacji; obsługiwane są warianty ze spacjami, kropkami, łącznikami i bez separatorów.
- **Wzmianka o marce – 20 pkt:** warianty zapisu producenta (np. Kärcher/Karcher, Nilfisk Advance, Numatic International).
- **Domena producenta – 15 pkt:** host strony wynikowej pasujący do znanej domeny producenta.

Wynik jest ograniczony do 100 punktów i opisuje wyłącznie siłę tekstowych tropów w wynikach wyszukiwania. Nie jest prawdopodobieństwem ani potwierdzeniem identyfikacji. Wyniki zawierające tylko markę są słabsze od dopasowań modelu. Użytkownik nadal musi potwierdzić model na tabliczce znamionowej lub w dokumentacji.

## Zakres domen

Wstępna lista domen obejmuje producentów TASKI/Diversey, Kärcher, Nilfisk, Numatic, Hako, Tennant, Fimap, Comac i IPC. Lista jest wskazówką rankingową, a nie mechanizmem weryfikacji autentyczności strony.

## Prywatność

Moduł korzysta z istniejącego mechanizmu Google Vision z ALFA 3.8. Zdjęcie jest wysyłane dopiero po ręcznym zaznaczeniu zgody i uruchomieniu wyszukiwania. Nowe punkty rankingu wykorzystują wyłącznie teksty, tytuły i adresy URL zwrócone przez usługę; nie wysyłają dodatkowych danych.
