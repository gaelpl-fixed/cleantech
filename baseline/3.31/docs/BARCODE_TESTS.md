# ALFA 3.0 – scenariusze kontroli skanowania kodów

Testy do wykonania na urządzeniu Android po zbudowaniu APK. Nie są deklaracją, że testy zostały już wykonane.

1. Zdjęcie z kodem QR zawierającym tekst: sprawdź format i surową wartość.
2. Zdjęcie z kodem EAN-13: sprawdź zachowanie zer wiodących i pełną długość odczytu.
3. Zdjęcie z kodem Code 128 z numerem katalogowym: wybierz „Szukaj w katalogu” i sprawdź wyniki części.
4. Kod bez odpowiadającego rekordu: aplikacja ma pokazać brak wyniku, bez tworzenia fikcyjnej części.
5. Zdjęcie bez kodu: OCR i analiza obrazu powinny nadal działać.
6. Nieostre, obrócone i częściowo zasłonięte etykiety: brak odczytu nie może blokować ręcznego wyszukiwania.
7. Sprawdź, że skanowanie kodu nie przypisuje automatycznie maszyny ani nie potwierdza kompatybilności.
8. Sprawdź pracę offline po pobraniu modelu ML Kit; zachowanie pobrania modelu zależy od konfiguracji urządzenia i biblioteki.
