# ALFA 2.0 – protokół testów dopasowania OCR

Testy ręczne przed uznaniem jakości dopasowania za zweryfikowaną:

1. Pełne oznaczenie modelu jako osobny token lub sekwencja (np. `NUC 244NX`) powinno umieścić odpowiedni wpis wśród kandydatów.
2. Fragment krótszego oznaczenia występujący wyłącznie wewnątrz dłuższego numeru seryjnego nie powinien tworzyć dopasowania.
3. Pełne oznaczenie modelu wraz z nazwą producenta powinno być wyżej niż to samo oznaczenie bez producenta.
4. Warianty rozdzielone ukośnikiem w nazwie rodziny są sprawdzane jako osobne pełne aliasy.
5. Brak pełnego oznaczenia pozostawia listę kandydatów pustą; nie wolno dopowiadać modelu.
6. Zapis historii dla niepotwierdzonego wyniku musi użyć `UNASSIGNED`, nawet gdy istnieją kandydaci.
7. Dopiero jawny wybór użytkownika może otworzyć kartę maszyny; kandydat OCR nie jest potwierdzeniem kompatybilności części.

Każdy test należy powtórzyć dla OCR z błędami, tekstu z odstępami, łącznikami, ukośnikami, literami i cyframi o podobnym kształcie oraz tabliczek w różnych językach. Wyniki i zdjęcia testowe powinny być przechowywane z poszanowaniem praw i prywatności.

Ten dokument jest protokołem testowym, a nie raportem z wykonanych testów.
