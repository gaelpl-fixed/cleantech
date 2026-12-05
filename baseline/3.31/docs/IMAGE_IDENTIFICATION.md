# Identyfikacja maszyn ze zdjęcia – ALFA 1.0

## Przepływ
1. Użytkownik robi zdjęcie systemową aplikacją aparatu albo wybiera plik z galerii.
2. Zdjęcie jest udostępniane przez Android `FileProvider`; plik aparatu trafia do `cache/machine-identification/`.
3. ML Kit Text Recognition wykonuje OCR i zwraca tekst widoczny na tabliczce.
4. Aplikacja porównuje odczytane oznaczenia z producentem i modelem w lokalnym katalogu.
5. ML Kit Image Labeling zwraca ogólne etykiety obrazu. Wybrane słowa mogą zasugerować grupę produktu, ale nie identyfikują wiarygodnie modelu maszyny.
6. Użytkownik ręcznie wybiera właściwy rekord lub przeszukuje katalog.

## Granice dokładności
- Dopasowanie tekstowe to dopasowanie ciągu znaków, a nie autorytatywna identyfikacja OEM. OCR może pomylić znaki (np. O/0, I/1, S/5).
- Etykietowanie obrazu korzysta z ogólnego modelu ML Kit, a nie modelu wytrenowanego na katalogu maszyn sprzątających. Traktuj etykiety wyłącznie jako wskazówki.
- Brak dopasowania nie oznacza, że maszyny nie ma w katalogu; można wpisać model ręcznie.
- Przed zamówieniem części należy potwierdzić model, wariant, numer seryjny i numer OEM.

## Prywatność i uprawnienia
- Nie jest wymagane uprawnienie `CAMERA`, ponieważ zdjęcie wykonuje zewnętrzna aplikacja aparatu przez Activity Result API.
- Galeria jest otwierana przez systemowy picker.
- Zdjęcia nie są zapisywane w bazie Room, nie są eksportowane w kopii katalogu i nie są wysyłane do serwera AML CleanTech.
- Pliki zdjęć są tymczasowe i mogą zostać usunięte przez system wraz z cache.
- OCR i etykietowanie są realizowane przez ML Kit. Użyta biblioteka `com.google.mlkit:image-labeling` zawiera model w APK, co zwiększa rozmiar instalacji, ale pozwala analizować zdjęcia offline po zainstalowaniu aplikacji.

## Kolejne usprawnienia
Dedykowany model wizji komputerowej wymaga zestawu prawidłowo oznaczonych zdjęć maszyn z różnych kątów, producentów, modeli i wariantów. Bez takiego zbioru nie należy deklarować precyzyjnego rozpoznawania po samym wyglądzie.


## ALFA 1.1 – zdjęcia referencyjne i historia
- Użytkownik może ręcznie zapisać fotografię jako zdjęcie referencyjne i przypisać ją do wybranego modelu z katalogu.
- Użytkownik może zapisać zdjęcie w historii wraz z odczytem OCR i etykietami ML Kit.
- Aplikacja porównuje zbiory ogólnych etykiet ML Kit (prosty współczynnik Jaccarda) między aktualnym zdjęciem a zdjęciami referencyjnymi. Wyświetlany procent oznacza wyłącznie udział wspólnych etykiet, nie prawdopodobieństwo, że model został rozpoznany.
- To rozwiązanie nie analizuje jeszcze geometrii, kształtu, logotypów ani detali konstrukcyjnych i nie zastępuje dedykowanego modelu wizji komputerowej.
- Zapisane zdjęcia znajdują się w prywatnym katalogu `filesDir` aplikacji; można je usunąć w module identyfikacji. Usunięcie aplikacji usuwa również te pliki.
- Zdjęcia nie są dołączane do kopii katalogu JSON/CSV, aby uniknąć niejawnego eksportu fotografii.
- Przy edycji nazwy/producenta maszyny lub usunięciu maszyny powiązane lokalne zdjęcia referencyjne są usuwane, aby nie pozostały osierocone pliki.


## ALFA 1.2 – referencje wielowidokowe
- Przed wykonaniem zdjęcia użytkownik wybiera kąt: widok ogólny, przód, tył, lewy bok, prawy bok, panel sterowania, głowica szczotek, belka ssąca, tabliczka znamionowa lub komora akumulatorów.
- Kąt jest zapisywany w kolumnie `viewAngle` rekordu zdjęcia; stare wpisy otrzymują wartość `Widok ogólny` w migracji Room 5→6.
- Porównanie etykiet bierze pod uwagę referencje tego samego kąta oraz referencje ogólne. To ogranicza porównywanie np. zdjęcia panelu sterowania ze zdjęciem całej maszyny.
- Użytkownik może powtarzać procedurę dla kilku kątów, budując zestaw widoków dla konkretnego modelu.
- Wynik nadal jest podobieństwem etykiet ogólnego modelu ML Kit, a nie klasyfikatorem modelu ani rozpoznawaniem geometrii.


## ALFA 1.3 – wizualny odcisk obrazu
- Z bieżącego zdjęcia i referencji wyliczany jest 64-bitowy perceptual difference hash: bitmapa jest skalowana do 9×8, konwertowana do jasności, a sąsiednie piksele są porównywane poziomo.
- Podobieństwo jest liczone jako 100 × (64 − odległość Hamminga) / 64.
- Wskaźnik łączny jest średnią dostępnych składowych: dHash i Jaccard etykiet ML Kit. UI pokazuje każdą składową oddzielnie.
- dHash jest prostym deskryptorem obrazu, nie rozpoznaje semantycznie kształtu ani modelu. Jest podatny na zmianę kadru, skali, obrotu, tła i oświetlenia.
- Starsze zdjęcia z pustym `visualHash` nadal uczestniczą w porównaniu etykiet.
- Migracja Room 6→7 dodaje `visualHash`; zdjęcia nie są wysyłane poza urządzenie.


## ALFA 1.4 – kadrowanie i kontrola jakości
- Użytkownik może ręcznie ustawić prostokąt kadru przez regulację położenia poziomego/pionowego i szerokości/wysokości.
- OCR tabliczki i dHash są obliczane na wykadrowanym fragmencie; etykietowanie ML Kit nadal działa na całym zdjęciu, aby zachować kontekst urządzenia.
- Użytkownik opisuje obszar (np. tabliczka, panel, głowica, belka ssąca); opis jest przechowywany w notatce zdjęcia referencyjnego lub wpisu historii.
- Kontrola jakości podaje wymiary, orientacyjny wskaźnik ostrości oparty o wariancję Laplasjanu oraz średnią jasność.
- Progi ostrości i jasności są heurystyczne, zależą od rozdzielczości, tekstury i aparatu; nie są skalibrowane dla wszystkich telefonów. Komunikat nie gwarantuje czytelności tabliczki.
- Kadrowanie jest prostokątne i sterowane suwakami, bez automatycznego wykrywania krawędzi tabliczki i bez korekcji perspektywy.
- Wynik OCR, dHash i ogólne etykiety nadal są podpowiedziami. Nie potwierdzają modelu ani kompatybilności części.


## ALFA 1.5 – interaktywne kadrowanie
- Ramka kadru jest wyświetlana na podglądzie fotografii. Przeciąganie wewnątrz ramki przesuwa ją, a przeciąganie narożników zmienia jej rozmiar.
- Kadrowanie ma minimalną szerokość i wysokość 20% obrazu oraz jest ograniczone do granic zdjęcia.
- Suwaki z ALFA 1.4 pozostają dostępne do precyzyjnej regulacji.
- OCR i dHash są nadal liczone z wybranego kadru, a etykietowanie ML Kit z pełnego zdjęcia.
- Podgląd jest dopasowany do proporcji bitmapy. Nie wykonujemy jeszcze automatycznej detekcji tabliczki, prostowania perspektywy ani segmentacji obiektu.


## ALFA 1.6 – przygotowanie OCR i propozycja kadru
- Przed OCR tworzona jest kopia wykadrowanego obrazu w skali szarości z rozciągnięciem kontrastu między 3. a 97. percentylem histogramu jasności. Oryginalny plik i bitmapa źródłowa nie są nadpisywane.
- OCR działa na kopii po poprawie kontrastu. Jeżeli ML Kit zwróci prostokąty bloków tekstu, aplikacja wyznacza ich wspólny obszar i dodaje margines.
- Użytkownik może zastosować proponowany kadr, a następnie ponowić analizę. To wykrywanie skupiska tekstu, nie detektor tabliczki znamionowej; tekst może pochodzić np. z naklejki, ekranu lub tła.
- dHash jest nadal obliczany z surowego kadru, a Image Labeling z pełnego zdjęcia. Nie dodano korekcji perspektywy ani klasyfikatora modelu.
- Nie zmieniono Room schema 7 ani zależności projektu.


## ALFA 1.7 – strukturyzacja pól OCR
- OCR jest analizowany pod kątem czterech pól: producent, model, numer seryjny i parametry elektryczne.
- Producent jest sugerowany wyłącznie, gdy nazwa jednego z producentów istniejących w katalogu występuje w rozpoznanym tekście.
- Model jest sugerowany wyłącznie spośród wyników dopasowania tekstowego do katalogu; nie pochodzi z podobieństwa zdjęcia.
- Numer seryjny jest proponowany tylko wtedy, gdy tekst OCR zawiera linię z etykietą typu SERIAL, S/N, SN, NR SERYJNY lub NUMER SERYJNY oraz token zawierający cyfrę. Odczyt wymaga kontroli.
- Parametry elektryczne są prostymi wyrażeniami tekstowymi dla napięcia, częstotliwości i mocy; nie są walidowane z DTR.
- Wszystkie cztery pola można poprawić ręcznie. Puste pole oznacza brak bezpiecznej sugestii.
- Nie dodano nowych tabel, kolumn Room ani zależności.


## ALFA 1.8 – ręczna korekcja perspektywy tabliczki
- Tryb korekcji można włączyć niezależnie od prostokątnego kadrowania.
- Użytkownik ustawia cztery punkty w kolejności: lewy górny, prawy górny, prawy dolny, lewy dolny.
- Walidacja odrzuca punkty poza obrazem, czworokąty wklęsłe lub samoprzecinające się, zbyt małą powierzchnię oraz zbyt krótkie boki.
- Android `Matrix.setPolyToPoly` przekształca zaznaczony obszar do prostokątnej bitmapy. Wymiary wyjściowe wynikają z długości przeciwległych boków i są ograniczone do 4096 px na bok oraz 16 mln pikseli.
- OCR i dHash analizują wyprostowaną kopię. Oryginalny plik pozostaje bez zmian; Image Labeling nadal działa na pełnym zdjęciu.
- Nie jest to automatyczne wykrywanie tabliczki. Użytkownik musi prawidłowo wskazać narożniki, a odczyt OCR sprawdzić ręcznie.
- Room schema 7 pozostaje bez zmian; nie dodano zewnętrznych bibliotek.
