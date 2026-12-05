# AML CleanTech by GAEL — ALFA 3.3.0

## ALFA 3.3.0 – przypomnienia, koszty i rejestr awarii
- Powiadomienia serwisowe w tle przez WorkManager: sprawdzenie przy pierwszym uruchomieniu i cyklicznie co 24 godziny.
- Przypomnienia obejmują przeglądy zaległe oraz terminy w ciągu 14 dni; wymagają zezwolenia na powiadomienia na Androidzie 13+.
- Koszty serwisowe zapisują walutę ISO 4217 i są sumowane oddzielnie dla każdej waluty, bez kursów wymiany.
- Rejestr awarii przechowuje priorytet, status, diagnozę, rozwiązanie, części i osobę odpowiedzialną.
- Kopia JSON schema 5 obejmuje awarie, waluty i dotychczasowe dane.
- Room schema 12, migracja 11→12; versionCode 34, versionName 3.3.0-alpha.

## ALFA 3.2.0 – harmonogram i stan techniczny (poprzednia wersja)
- Status maszyny: sprawna, wymaga przeglądu, wyłączona z eksploatacji.
- Harmonogram według daty i motogodzin; licznik motogodzin aktualizowany ręcznie przez użytkownika.
- Alerty są widoczne w karcie serwisowej podczas korzystania z aplikacji; wersja nie uruchamia powiadomień w tle.
- Rejestr usterek/uwag eksploatacyjnych oraz kopia JSON schema 4.
- Room schema 11, migracja 10→11.
- `versionCode = 33`, `versionName = 3.2.0-alpha`.

## ALFA 3.1.0 – karta serwisowa
- Nowa karta „Serwis” przypisana do wybranej maszyny.
- Historia przeglądów, napraw, wymian części, diagnostyki i konserwacji.
- Zapis opisu prac, numerów części, motogodzin/przebiegu, kosztu, wykonawcy i terminu kolejnego przeglądu.
- Generowanie raportu PDF i udostępnianie go z poziomu Androida.
- Kopia JSON obejmuje wpisy serwisowe; import pomija istniejące identyfikatory.
- Room schema 10, migracja 9→10 zachowuje dotychczasowe dane.
- `versionCode = 32`, `versionName = 3.1.0-alpha`.

## ALFA 3.0 – skanowanie kodów
- Rozpoznawanie kodów QR i kodów kreskowych z obrazu wybranego z galerii lub wykonanego aparatem (ML Kit Barcode Scanning).
- Wyniki prezentują typ kodu i odczytaną wartość; przycisk „Szukaj w katalogu” przekazuje wartość do wyszukiwarki.
- Kod nie jest automatycznie traktowany jako numer OEM, identyfikator maszyny ani dowód kompatybilności.
- Skanowanie kodów dodano w ALFA 3.0; aktualna baza Room ma schema 10.

## Zmiany w ALFA 2.8
- Import własnych schematów jako JPG, PNG lub PDF.
- Obsługa wielostronicowych PDF z przełączaniem stron.
- Powiększanie do 5×, przesuwanie widoku dwoma palcami i reset powiększenia.
- Znaczniki części są rysowane razem ze schematem, a ich pozycje są zapisywane proporcjonalnie do strony/obrazu.
- Renderowanie PDF wykorzystuje natywne `android.graphics.pdf.PdfRenderer`; bez nowej zależności zewnętrznej.
- Room schema 9 pozostaje bez zmian; brak nowej migracji.


Aplikacja Android w Kotlinie i Jetpack Compose. Katalog maszyn czyszczących i części serwisowych z lokalną bazą Room (SQLite).

## Zmiany w ALFA 2.7

- Dodano moduł „Schematy” dla własnych lub legalnie pozyskanych rysunków technicznych w formacie obrazu.
- Schemat można przypisać do maszyny, nazwać, opisać zespołem i podać źródło dokumentu.
- Dotknięcie rysunku umieszcza znacznik pozycji powiązany z istniejącą relacją część–maszyna; współrzędne są przechowywane proporcjonalnie do obrazu.
- Lista znaczników pokazuje powiązaną część, a usunięcie schematu usuwa również jego znaczniki i lokalny plik.
- Dodano migrację Room 8 → 9 i dwie tabele: `technical_diagrams`, `diagram_markers`.
- Schematy są przechowywane lokalnie; nie są automatycznie pobierane od producentów ani dołączane do eksportu katalogu.
- Moduł przyjmuje obrazy JPG/PNG; pliki PDF należy wcześniej wyeksportować do obrazu.

## Zmiany w ALFA 2.6
- Dodano pole „Pozycja na schemacie” do relacji część–maszyna (np. 12 lub 12A), niezależne od numeru katalogowego OEM.
- Pozycja schematu jest widoczna na karcie maszyny i w macierzy kompatybilności; można ją również znaleźć przez wyszukiwarkę relacji.
- Numer pozycji jest przenoszony w kopii zapasowej JSON; starsze kopie bez tego pola nadal importują się z pustą wartością.
- Dodano migrację Room 7→8, która zachowuje dotychczasowe relacje i ustawia pustą pozycję dla istniejących rekordów. Wersja `2.6.0-alpha` (versionCode 27).
- To identyfikator pozycji wpisany na podstawie legalnie dostępnego rysunku; aplikacja nie dołącza ani nie generuje schematów OEM.

## Zmiany w ALFA 2.5
- Na karcie konkretnej maszyny dodano wybór zespołu technicznego na podstawie istniejących relacji kompatybilności.
- Lista relacji jest filtrowana według wybranego zespołu, a interfejs pokazuje liczbę pozycji w aktualnym widoku.
- Karty relacji pokazują rodzaj i kategorię powiązanej pozycji katalogowej oraz bezpiecznie normalizują status „Potwierdzona” bez źródła do „Do weryfikacji”.
- Zachowano Room schema 7, istniejące dane i zależności. Wersja `2.5.0-alpha` (versionCode 26).

## Zmiany w ALFA 2.4
- Dodano filtr katalogu według rodzaju rekordu, aby rozdzielać części, akcesoria, materiały eksploatacyjne i wpisy o innym charakterze.
- Karty wyników pokazują jawny rodzaj rekordu; puste pole jest oznaczane jako „Nieokreślony”, bez dopowiadania klasyfikacji.
- Status kompatybilności zawierający „Potwierdzona” wymaga źródła. Bez źródła zapis jest bezpiecznie obniżany do „Do weryfikacji”.
- Walidacja odwróconego zakresu seryjnego porównuje liczbowo wyłącznie pola składające się z cyfr; nie zakłada kolejności dla formatów alfanumerycznych producentów.
- Zachowano Room schema 7 i dotychczasowe zależności. Wersja `2.4.0-alpha` (versionCode 25).

## Zmiany w ALFA 2.3
- Filtr zespołu technicznego obejmuje zarówno zespół przypisany bezpośrednio do pozycji części, jak i zespoły z relacji kompatybilności.
- Lista zespołów nie pomija pozycji katalogowych, które nie mają jeszcze jawnej relacji z maszyną.
- Karty części pokazują przypisany zespół oraz status pierwszej znalezionej relacji; brak relacji jest jawnie oznaczony i nie jest traktowany jako niezgodność.
- Zachowano bazę Room schema 7, bez migracji i nowych zależności. Wersja `2.3.0-alpha` (versionCode 24).

## Zmiany w ALFA 2.2
- Rozszerzono klasyfikację zdjęć referencyjnych o ujęcia konkretnych zespołów: napęd, silnik szczotki, silnik ssący, układ jezdny, zbiorniki, filtracja, instalacja elektryczna, ładowarka oraz osłony.
- Nowe wartości korzystają z istniejącego pola `viewAngle` w tabeli `machine_image_references`; nie dodano kolumn ani migracji Room.
- Liczniki pokrycia katalogu pokazują również nowe kategorie, dzięki czemu łatwiej wskazać brakujące fotografie podzespołów.
- Rozszerzenie jest wstecznie zgodne: starsze fotografie zachowują dotychczasowe etykiety, a porównywanie nadal wymaga zgodności typu ujęcia lub zapasowego widoku ogólnego.
- Fotografie pozostają lokalne; nie są eksportowane w kopii JSON/CSV. Obraz podzespołu nie potwierdza samodzielnie numeru OEM ani kompatybilności.
- Zachowano Room schema 7 i dotychczasowe zależności. Wersja `2.2.0-alpha` (versionCode 23).

## Zmiany w ALFA 2.1
- Porównywanie fotografii referencyjnych preferuje dokładnie ten sam typ ujęcia (np. panel sterowania, belka ssąca, głowica szczotek).
- Widok ogólny jest używany jako zapasowy tylko wtedy, gdy dla wybranego ujęcia nie ma żadnych referencji.
- Ekran identyfikacji pokazuje liczbę zapisanych referencji dla poszczególnych ujęć, ułatwiając uzupełnianie brakujących fotografii.
- Wskaźniki podobieństwa nadal nie są prawdopodobieństwem identyfikacji ani potwierdzeniem kompatybilności.
- Zachowano Room schema 7 i dotychczasowe zależności. Wersja `2.1.0-alpha` (versionCode 22).

## Zmiany w ALFA 2.0
- Dopasowanie modelu z OCR wymaga pełnej sekwencji tokenów, a nie przypadkowego fragmentu tekstu lub numeru seryjnego.
- Kandydaci z OCR są sortowani wyżej, gdy tekst zawiera również pełną nazwę producenta.
- Zapis historii nie przypisuje automatycznie pierwszego kandydata OCR do konkretnej maszyny; niepotwierdzony skan pozostaje `UNASSIGNED`.
- Interfejs wyraźnie informuje, że kandydat wymaga ręcznego potwierdzenia.
- Zachowano bazę Room 7 i dotychczasowe zależności. Wersja aplikacji: `2.0.0-alpha` (versionCode 21).

## Zmiany w ALFA 1.9
- Dodano wstępną propozycję czterech narożników na podstawie granic tekstu wykrytych przez ML Kit OCR.
- Propozycja jest prostokątna i służy wyłącznie jako punkt startowy; nie jest automatycznym wykryciem fizycznej krawędzi tabliczki.
- Użytkownik musi ręcznie sprawdzić i skorygować każdy narożnik przed uruchomieniem korekcji perspektywy.
- Zachowano oryginalną fotografię, dotychczasową walidację czworokąta i schemat Room 7.
- Bez nowych zależności. Wersja aplikacji: `1.9.0-alpha` (versionCode 20).

## Zmiany w ALFA 1.8
- Dodano przełączany tryb ręcznego zaznaczania czterech narożników tabliczki znamionowej.
- Zaznaczenie jest walidowane: punkty muszą leżeć w obrazie, tworzyć wypukły czworokąt o odpowiedniej powierzchni i długości boków.
- Dodano lokalne prostowanie perspektywy przez transformację obrazu do prostokątnego bitmapu; OCR i dHash analizują wyprostowaną kopię.
- Oryginalna fotografia nie jest modyfikowana. ML Kit Image Labeling nadal analizuje pełne zdjęcie.
- W trybie perspektywy podgląd pokazuje wyprostowany fragment; w trybie standardowym pozostaje dotychczasowe prostokątne kadrowanie.
- Nie dodano zależności ani migracji Room; baza pozostaje w wersji 7.
- Wersja aplikacji: `1.8.0-alpha` (versionCode 19).
- Ograniczenie: zaznaczenie jest ręczne; aplikacja nie wykrywa automatycznie krawędzi tabliczki. OCR nadal wymaga ręcznej kontroli.

## Historia zmian – ALFA 1.6 i wcześniejsze
- OCR otrzymuje kopię kadru w skali szarości z automatycznym rozciągnięciem kontrastu (percentyle histogramu); oryginalna fotografia nie jest modyfikowana.
- Prostokąty bloków tekstu zwrócone przez ML Kit służą do wyznaczenia propozycji ciasniejszego kadru z marginesem.
- Proponowany obszar można zaakceptować ręcznie i ponowić analizę; wykrycie tekstu nie oznacza wykrycia tabliczki znamionowej.
- dHash jest liczony z surowego kadru, a etykiety ML Kit z pełnego zdjęcia.
- Room pozostaje w wersji 7; brak nowych zależności.
- Wersja aplikacji: `1.6.0-alpha` (versionCode 17).

## Zmiany w ALFA 1.5
- Interaktywna ramka kadrowania na podglądzie zdjęcia: przeciąganie wnętrza przesuwa kadr, a narożniki zmieniają jego położenie i rozmiar.
- Zachowano suwaki jako precyzyjną alternatywę oraz dotychczasowe OCR na kadrze, dHash na kadrze i etykietowanie ML Kit na pełnym zdjęciu.
- Wersja aplikacji: `1.5.0-alpha` (versionCode 16).
- Kadrowanie pozostaje prostokątne; automatyczne wykrywanie tabliczki i korekcja perspektywy nie są jeszcze wdrożone.

## Zmiany w ALFA 1.4
- Dodano ręczne kadrowanie obszaru analizy z regulacją położenia i rozmiaru prostokąta.
- OCR oraz dHash wykorzystują wybrany fragment obrazu; etykietowanie ML Kit nadal analizuje pełną fotografię.
- Dodano orientacyjną kontrolę rozdzielczości, ostrości (wariancja Laplasjanu) i jasności.
- Metryki jakości są heurystyczne i nie stanowią certyfikowanej oceny; użytkownik otrzymuje wskazówki przed ponownym wykonaniem zdjęcia.
- Rodzaj oznaczonego fragmentu jest zapisywany w notatce zdjęcia referencyjnego lub historii.
- Nie zmieniono schematu Room: baza pozostaje w wersji 7.
- Wersja aplikacji: `1.4.0-alpha` (versionCode 15).

## Zmiany w ALFA 1.3
- Dodano lokalny perceptual difference hash (64 bity) do porównywania zdjęcia ze zdjęciami referencyjnymi.
- Wyniki prezentują osobno podobieństwo wizualnego odcisku obrazu i podobieństwo etykiet ML Kit; wskaźnik łączny jest średnią dostępnych wyników.
- Porównanie respektuje kąt ujęcia (ten sam kąt lub „Widok ogólny”).
- Zdjęcia referencyjne i historia przechowują odcisk obrazu w Room; stare rekordy otrzymują pusty odcisk i nadal działają przez porównanie etykiet.
- Migracja Room 6→7 dodaje `visualHash` i indeks typu zdjęcia/kąta.
- Wersja aplikacji: `1.3.0-alpha` (versionCode 14).

**Ograniczenie:** perceptual hash jest prostym odciskiem jasności obrazu. Jest wrażliwy na kadr, obrót, skalę, oświetlenie i tło; nie rozpoznaje marki ani modelu i nie jest modelem uczonym. Wynik nie jest prawdopodobieństwem identyfikacji. Zestawienie kilku ujęć oraz potwierdzenie tabliczki pozostają konieczne.

## Zmiany w ALFA 1.1
- Identyfikacja zdjęciowa: aparat lub galeria, OCR tabliczki znamionowej i ogólne etykiety wizualne ML Kit.
- Dodano prywatną bazę zdjęć referencyjnych przypisywanych do konkretnego modelu maszyny.
- Dodano ręczny zapis skanów do historii wraz z OCR i etykietami ML Kit.
- Porównywanie zapisanych i bieżących zestawów etykiet daje wskaźnik zgodności etykiet, nie pewność identyfikacji modelu.
- Dodano usuwanie zdjęć i historii; pliki są przechowywane w prywatnym katalogu aplikacji.
- Zdjęcia nie są eksportowane w kopii JSON/CSV i nie są wysyłane do serwera AML CleanTech.
- Ulepszono macierz kompatybilności ALFA 0.9: edycja relacji, filtrowanie, podpowiedzi maszyn/części i etykiety zespołów.
- Import kopii JSON sprawdza istnienie powiązanych maszyn i części przed zapisaniem relacji.
- Migracja Room 4→5 dodaje tabelę zdjęć; dotychczasowe rekordy pozostają zachowane.
- Wersja aplikacji: `1.1.0-alpha` (versionCode 12).

## Zmiany w ALFA 0.9
- Dodano tabelę `compatibility` do relacyjnego łączenia części z konkretnymi maszynami.
- Powiązanie przechowuje wariant, zakres numerów seryjnych, zespół techniczny, status weryfikacji, źródło i uwagi.
- Dodano panel „Kompatybilność” w zarządzaniu katalogiem: dodawanie, aktualizowanie i usuwanie relacji.
- Usunięcie maszyny lub części usuwa jej powiązania, aby nie pozostawiać osieroconych rekordów.
- Kopia JSON w wersji schematu 2 obejmuje także relacje; import nadal obsługuje kopie schematu 1.
- Migracja Room 3→4 tworzy nową tabelę i indeksy bez modyfikowania istniejących rekordów.
- Wersja aplikacji: `0.9.0-alpha` (versionCode 10).

## Zmiany w ALFA 0.8
- Dodano pola zakresu numerów seryjnych „od/do” do kart maszyn.
- Dodano do części pola wariantu maszyny, zakresu numerów seryjnych „od/do” oraz źródła potwierdzenia kompatybilności.
- Szczegóły maszyny i części pokazują zapisane ograniczenia wariantu/serii.
- Wyszukiwanie uwzględnia wariant i zakres numerów seryjnych.
- Migracja Room 2→3 dodaje nowe pola z pustymi wartościami domyślnymi i indeksy, zachowując istniejące rekordy.
- JSON i CSV przenoszą nowe pola; starsze kopie JSON/CSV nadal można importować, brakujące pola pozostają puste.
- Wersja aplikacji: `0.8.0-alpha` (versionCode 9).

## Zmiany w ALFA 0.7
- Nowa zakładka „Dane”: eksport i scalający import kopii JSON oraz osobny eksport/import CSV maszyn i części.
- Kopia JSON zawiera wersję schematu, znacznik czasu oraz wszystkie pola maszyn i części.
- Import scala katalogi i używa konfliktów IGNORE: istniejące rekordy nie są nadpisywane.
- CSV obsługuje pola w cudzysłowach, przecinki, cudzysłowy i wielowierszowe wartości.
- Import waliduje format kopii i wymagane kolumny CSV; wynik pokazuje liczbę dodanych rekordów.
- Pliki wybierane są przez systemowy selektor dokumentów Androida; aplikacja nie wymaga szerokich uprawnień do pamięci.

## Zmiany w ALFA 0.6
- Panel „Zarządzaj” umożliwia dodawanie, edycję i usuwanie maszyn oraz części.
- Zmiany są zapisywane lokalnie w bazie Room; usuwanie wymaga potwierdzenia.
- Ręcznie dodane wpisy są oznaczane jako wymagające weryfikacji.
- Wdrożona lokalna baza Room / SQLite: osobne tabele `machines` i `parts`.
- Uzupełnianie brakujących rekordów katalogowych przy uruchomieniu bez nadpisywania wpisów użytkownika.
- Katalog maszyn i części jest odczytywany z bazy danych przez `Flow`; zmiany danych są obserwowane przez interfejs.
- Baza działa lokalnie i nie wymaga połączenia z internetem po zainstalowaniu aplikacji.
- Indeksy bazy dla producenta, modelu, typu konstrukcji, grupy produktowej, numeru części, kategorii i zespołu. Migracja Room 1→2 zachowuje lokalną bazę użytkownika.
- Zachowane wyszukiwanie, filtrowanie, szczegóły maszyn i części oraz przypisania Numatic NUC 244NX, TT4045, TT4055 i TBL4055.
- Wersja aplikacji w tym etapie: `0.6.0-alpha` (versionCode 7).

## Struktura danych

**Maszyny:** identyfikator, producent, model, typ konstrukcji, grupa produktowa, opis, wariant, zakres numerów seryjnych od/do, parametry oraz status weryfikacji.

**Części:** identyfikator, producent, model, numer katalogowy, nazwa, status, kategoria, kompatybilność, wariant maszyny, zakres numerów seryjnych od/do, źródło potwierdzenia, zespół i typ rekordu.

Baza: `aml_cleantech_catalog.db`. Tabele: `machines`, `parts`, `compatibility`, `machine_image_references`.

Szczegóły formatu plików i wymaganych nagłówków opisuje `docs/DATA_TRANSFER.md`.

## Katalog i jakość danych
Producenci: Kärcher, Hako, Nilfisk, Tennant, TASKI, COMAC, Fimap, IPC, RCM, Dulevo, Numatic, Viper oraz „Inny producent”.

Typy konstrukcji: Walk-Behind, Ride-On, Stand-On, Compact/Upright, Autonomous, Manual/Push. Grupy produktowe: szorowarki, polerki/jednotarczowe, zamiatarki, maszyny kombinowane, odkurzacze, ekstraktory, myjki ciśnieniowe, parownice i urządzenia specjalistyczne.

Wpisy katalogowe i referencyjne nie potwierdzają automatycznie kompatybilności. Przed zakupem należy zweryfikować numer części, wariant i numer seryjny w dokumentacji producenta. Ceny, stany magazynowe, dokumenty OEM i schematy rozstrzelone nie są jeszcze zintegrowane.

## Budowanie APK lokalnie
Wymagane: JDK 17, Gradle 8.9+ oraz Android SDK Platform 35.

```bash
gradle assembleDebug
```

APK powinien powstać w `app/build/outputs/apk/debug/app-debug.apk`.

## Automatyczne budowanie przez GitHub Actions
Workflow znajduje się w `.github/workflows/build-apk.yml`. Prześlij cały katalog projektu do repozytorium GitHub, następnie:
1. Otwórz zakładkę **Actions**.
2. Wybierz **Build AML CleanTech APK**.
3. Kliknij **Run workflow** albo wypchnij commit do `main` / `master`.
4. Po udanym zadaniu pobierz artefakt `AML-CleanTech-by-GAEL-ALFA-1.8-debug`.
5. Rozpakuj artefakt — zawiera `app-debug.apk`.

Workflow tworzy APK debug do testów. Publikacja w Google Play wymaga osobnego, podpisanego builda release.


## Katalog grup produktowych – ALFA 0.6

Katalog urządzeń obejmuje szorowarki, polerki/maszyny jednotarczowe, zamiatarki, maszyny kombinowane, odkurzacze, ekstraktory do wykładzin, myjki ciśnieniowe, parownice i urządzenia autonomiczne. Grupę produktu filtruje się niezależnie od konstrukcji (Walk-Behind, Ride-On, Stand-On, Compact/Upright, Autonomous). Przegląd pokrycia producentów i źródła: `docs/PRODUCT_COVERAGE.md`.

## Ograniczenia ALFA 1.1 – identyfikacja ze zdjęcia
- OCR działa najlepiej na ostrych, dobrze oświetlonych zdjęciach tabliczki ustawionej możliwie prostopadle do aparatu; odbicia, zabrudzenia, mały druk i zużycie mogą zniekształcać odczyt.
- Dopasowanie katalogowe wymaga, aby oznaczenie modelu wystąpiło w odczytanym tekście. Nie jest to weryfikacja producenta.
- Analiza wyglądu korzysta z ogólnego modelu etykietowania obrazu. Może rozpoznać ogólną kategorię, ale nie jest wytrenowana specjalnie na maszynach czyszczących i nie potwierdza marki/modelu.
- Użyta zależność `com.google.mlkit:image-labeling` dołącza model do aplikacji, zwiększając rozmiar APK; etykietowanie nie wymaga pobierania modelu przy pierwszym uruchomieniu. OCR i ręczne wyszukiwanie są niezależnymi ścieżkami.
- Zdjęcia trafiają do pamięci cache aplikacji; nie są dołączane do kopii katalogu. Android może usunąć cache.
- Wynik rozpoznawania wymaga ręcznego potwierdzenia. Przed doborem części sprawdź oryginalną tabliczkę, wariant i numer seryjny.

## Ograniczenia ALFA 0.9
- Powiązania wprowadzane ręcznie mają domyślny status „Do weryfikacji”; zapis nie jest potwierdzeniem OEM.
- Wybór maszyny wymaga dokładnego wpisania producenta i modelu; część jest wyszukiwana po numerze katalogowym.
- Relacje są przechowywane lokalnie; nie ma jeszcze synchronizacji z serwerem ani zewnętrznej walidacji źródeł.

## Ograniczenia ALFA 0.7
- Import jest scalający i nie aktualizuje istniejących rekordów; aktualizację trzeba wykonać ręcznie w panelu Zarządzaj.
- Import CSV wymaga nagłówków `brand,model` dla maszyn lub `brand,number` dla części.
- Kopia zapasowa obejmuje dane katalogowe, nie obejmuje plików dokumentacji OEM ani ustawień aplikacji.
- Warianty i zakresy numerów seryjnych są przechowywane jako pola opisowe; aplikacja nie wylicza automatycznie zgodności na podstawie zakresu. Weryfikacja pozostaje odpowiedzialnością użytkownika.
- Ceny, stany magazynowe, zamówienia i dokumentacja OEM nie są aktywne.


## Zmiany ALFA 0.8 – warianty i numery seryjne

Tabela `machines`: `serialNumberFrom`, `serialNumberTo` opisują zakres urządzenia/wariantu, jeśli został potwierdzony. Tabela `parts`: `variant`, `serialNumberFrom`, `serialNumberTo`, `verificationSource` pozwalają zawęzić przypisanie części i zachować ślad źródła. Puste pola oznaczają brak danych, a nie pełną kompatybilność. Migracja Room 2→3 dodaje kolumny z pustymi wartościami domyślnymi. Zakresy są tekstowe, ponieważ formaty numerów seryjnych różnią się między producentami i modelami. Aplikacja nie porównuje ich automatycznie ani nie deklaruje zgodności bez potwierdzonego źródła.


## ALFA 1.1 – zdjęcia referencyjne i historia identyfikacji
Moduł „Skanuj” umożliwia zapisanie zdjęcia jako referencji do konkretnego modelu lub dodanie skanu do historii wraz z tekstem OCR i etykietami ML Kit. Przy kolejnym skanie porównywane są zbiory etykiet. Wynik procentowy jest wyłącznie podobieństwem etykiet, nie prawdopodobieństwem identyfikacji. Nie jest to jeszcze dedykowany system rozpoznawania kształtu konkretnego modelu.

Zdjęcia są przechowywane w prywatnych plikach aplikacji i nie trafiają do kopii JSON/CSV. Wersja ALFA 1.3 używa Room schema 7 (migracje 4→5, 5→6 i 6→7). Zarządzanie kompatybilnością ALFA 0.9 obejmuje edycję, filtrowanie i podpowiedzi wyboru rekordów.

## ALFA 1.3 – porównywanie wizualne
Aktualne zdjęcie jest skalowane do 9×8 pikseli w skali szarości. Porównanie sąsiednich pikseli tworzy 64-bitowy perceptual difference hash. Odległość Hamminga jest przeliczana na wskaźnik podobieństwa. Wskaźnik ten jest łączony ze współczynnikiem Jaccarda etykiet ML Kit, jeśli oba są dostępne. W aplikacji wyświetlane są składowe i wskaźnik łączny. Metoda nie jest klasyfikatorem obiektów: podobne tło lub oświetlenie mogą podnieść wynik, a inne ujęcie tej samej maszyny może go obniżyć. Nie używać wyniku jako potwierdzenia modelu lub doboru części.


## ALFA 1.7.0 – strukturyzacja odczytu tabliczki
Odczyt OCR jest dodatkowo rozbijany na ostrożne sugestie producenta, modelu, numeru seryjnego i parametrów elektrycznych. Pola można edytować ręcznie. Producent musi wystąpić w tekście OCR jako nazwa producenta znana katalogowi; model pochodzi wyłącznie z dopasowania tekstowego do katalogu; numer seryjny jest proponowany tylko z wiersza zawierającego etykietę seryjną. To nadal podpowiedzi, nie autorytatywna identyfikacja.


## Budowanie APK przez GitHub Actions

1. Utwórz puste repozytorium na GitHubie.
2. Rozpakuj zawartość tego archiwum bezpośrednio do katalogu głównego repozytorium (pliki `settings.gradle.kts`, `build.gradle.kts`, katalog `app/` i katalog `.github/` muszą być na najwyższym poziomie).
3. Wgraj i zatwierdź pliki na gałęzi `main` lub `master`.
4. Otwórz kartę **Actions** w repozytorium i wybierz workflow **Build AML CleanTech APK**. Możesz uruchomić go ręcznie przez **Run workflow**; uruchamia się też po pushu.
5. Po zakończeniu zadania otwórz jego podsumowanie i pobierz artefakt `AML-CleanTech-by-GAEL-ALFA-2.8-debug`. Wewnątrz znajduje się `app-debug.apk`.

Workflow buduje wariant debug. To APK instalacyjne do testów; nie jest podpisanym wydaniem produkcyjnym. Pierwsze uruchomienie może potrwać kilka minut, ponieważ GitHub pobiera Gradle, Android SDK i zależności.

## ALFA 2.9.0 – kopie schematów
Moduł „Import, eksport i kopie zapasowe” udostępnia osobną kopię ZIP schematów technicznych. Archiwum zawiera manifest JSON, pliki źródłowe PDF/obrazów oraz oznaczenia części. Import jest scalający i nie nadpisuje istniejących identyfikatorów; rekordy wymagające nieistniejącej maszyny lub relacji kompatybilności są pomijane. Zalecane jest zachowanie osobnej kopii katalogu JSON oraz archiwum ZIP schematów.


## ALFA 3.1.0 – karta serwisowa

- Nowa tabela `service_records` i migracja Room 10→10 bez usuwania danych katalogowych.
- Rejestr czynności serwisowych przypisanych do maszyny: przegląd, naprawa, wymiana części, diagnostyka, konserwacja i inne.
- Pola wpisu: opis prac, numery części, motogodziny/przebieg, koszt, wykonawca oraz termin następnego przeglądu.
- Historia serwisowa filtrowana według wybranej maszyny; możliwość usuwania wpisów.
- Generowanie i udostępnianie raportu PDF z historii wybranej maszyny.
- Dane serwisowe są przechowywane lokalnie; nie są automatycznie synchronizowane z serwisem producenta.


## ALFA 3.1.0 – karta serwisowa

- Nowa tabela `service_records` i migracja Room 9→10 bez usuwania danych katalogowych.
- Rejestr czynności serwisowych przypisanych do maszyny: przegląd, naprawa, wymiana części, diagnostyka, konserwacja i inne.
- Pola wpisu: opis prac, numery części, motogodziny/przebieg, koszt, wykonawca oraz termin następnego przeglądu.
- Historia serwisowa filtrowana według wybranej maszyny; możliwość usuwania wpisów.
- Generowanie i udostępnianie raportu PDF z historii wybranej maszyny.
- Kopia JSON katalogu obejmuje również wpisy serwisowe; import pomija istniejące identyfikatory.
- Dane serwisowe są przechowywane lokalnie; nie są automatycznie synchronizowane z serwisem producenta.
