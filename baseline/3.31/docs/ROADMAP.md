## ALFA 3.0 – identyfikacja kodów
- [x] Rozpoznawanie kodów QR i kreskowych ze zdjęcia przez ML Kit.
- [x] Przekazanie odczytanej wartości do wyszukiwarki katalogu bez automatycznego przypisywania rekordu.
- [ ] Rozpoznawanie kodów z obrazu na żywo z podglądem aparatu.
- [ ] Mapowanie numerów producenta do lokalnych rekordów na podstawie zweryfikowanych źródeł.
- [ ] Historia napraw i karta serwisowa maszyny z rejestrem wykonanych czynności.

## ALFA 2.8 – PDF i nawigacja po schematach
- Import dokumentów PDF i obrazów JPG/PNG.
- Nawigacja po stronach PDF przez natywny PdfRenderer.
- Zoom do 5× i przesuwanie gestem wielodotykowym.
- Znaczniki części zachowują współrzędne względem strony/obrazu.

# Roadmap AML CleanTech by GAEL

## ALFA 2.7 – lokalne schematy graficzne
- Dodawanie obrazu rysunku do konkretnej maszyny i zespołu.
- Umieszczanie oznaczeń pozycji przez dotknięcie rysunku.
- Powiązanie znacznika z istniejącą relacją kompatybilności i kartą części.
- Dane schematów przechowywane lokalnie; źródło dokumentu jawnie opisywane.

## Kolejne kierunki
- Obsługa wielostronicowych dokumentów PDF i powiększania/ przesuwania rysunku.
- Import/eksport paczek schematów wraz z plikami, z kontrolą praw do dokumentacji.
- Weryfikacja położenia znaczników i zgodności z numerami pozycji OEM.
- Integracja katalogów producentów wyłącznie przez legalne źródła/API.

# Roadmap — AML CleanTech by GAEL

## ALFA 2.6 — zrealizowane w źródłach
- Pole numeru pozycji na schemacie w relacji część–maszyna (oddzielone od numeru OEM).
- Wyświetlanie pozycji na karcie maszyny i w macierzy relacji oraz wyszukiwanie po numerze pozycji.
- Zachowanie pola w kopii JSON i zgodność importu starszych kopii.
- Migracja Room 7→8; istniejące relacje otrzymują pustą pozycję.

## Kolejny etap
- Własne lub licencjonowane obrazy schematów, punkty pozycji na grafice i przypięcie ich do relacji części.
- Dopiero po dodaniu obrazu źródłowego i jawnego przypisania punktów można udostępnić interaktywny rysunek; sama pozycja tekstowa nie udaje schematu graficznego OEM.


## ALFA 2.5 — zrealizowane w źródłach
- Filtrowanie relacji części według zespołu technicznego bezpośrednio z karty maszyny.
- Licznik pozycji dla wybranego zespołu oraz szybkie przejście do karty części.
- Rozróżnienie typu/kategorii pozycji i ostrożna prezentacja statusu weryfikacji.
- Bez migracji Room i bez nowych zależności.

## ALFA 2.4 — zrealizowane w źródłach
- Filtr katalogu według rodzaju rekordu i jawne oznaczenie nieokreślonych wpisów.
- Wymóg źródła dla statusu „Potwierdzona”; automatyczne cofnięcie do „Do weryfikacji” bez źródła.
- Walidacja odwróconego zakresu seryjnego wyłącznie dla granic numerycznych.
- Room schema 7 bez migracji i nowych zależności.


## ALFA 2.2 — zrealizowane w źródłach
- Rozszerzone typy ujęć referencyjnych dla podzespołów.
- Widoczne liczniki kompletności referencji dla nowych kategorii.
- Bez migracji bazy i bez nowych bibliotek.

- [x] ALFA 0.1 — podstawowa aplikacja i katalog startowy.
- [x] ALFA 0.2 — rozszerzone karty maszyn Numatic i przypisania części.
- [x] ALFA 0.3 — szczegóły części, filtry i grupowanie według zespołów.
- [x] ALFA 0.4 — lokalna baza Room/SQLite, seed danych i obserwacja Flow.
- [x] ALFA 0.5 — rozszerzenie katalogu producentów, modeli i grup produktowych.
- [x] ALFA 0.6 — panel zarządzania: dodawanie, edycja i usuwanie maszyn oraz części.
- [x] ALFA 0.7 — import/eksport CSV/JSON, kopia zapasowa katalogu i scalanie bez nadpisywania.
- [x] ALFA 0.8 — warianty, zakresy numerów seryjnych i źródło potwierdzenia kompatybilności (pola opisowe).
- [ ] BETA — dokumenty i schematy OEM z legalnych źródeł, indeks offline i synchronizacja.
- [ ] RELEASE — integracje dostawców, ceny/stany, koszyk i zamówienia, podpisany APK.

## Zasady danych
- Wpisy demonstracyjne, referencyjne i ręczne muszą być wyraźnie odróżnione od potwierdzonych danych OEM.
- Nie wolno generować cen, stanów magazynowych, kompatybilności ani źródeł bez potwierdzenia.
- Dokumentację producenta udostępniać wyłącznie z odpowiednimi prawami.

## ALFA 0.7 – import i eksport
- [x] Ekran zarządzania dostępny z nawigacji.
- [x] Formularz dodawania i edycji maszyn.
- [x] Formularz dodawania i edycji części.
- [x] Usuwanie z potwierdzeniem.
- [x] Zapis zmian w lokalnej bazie Room.
- [x] Pełna kopia zapasowa JSON i scalający import kopii.
- [x] Import/eksport CSV maszyn i części.
- [x] Walidacja plików i pomijanie duplikatów.

## ALFA 0.8 – warianty i identyfikacja
- [x] Zakresy numerów seryjnych jako pola tekstowe przy maszynach i częściach.
- [x] Wariant i źródło potwierdzenia jako pola przy części.
- [x] Warianty i zakresy seryjne na poziomie relacji kompatybilności.
- [x] Historia zdjęciowych identyfikacji i źródła weryfikacji relacji.
- [ ] Pełna historia zmian rekordów katalogowych i walidacja przedziałów numerów seryjnych według producenta.


## ALFA 0.8 – zrealizowane
- Pola wariantu i zakresów numerów seryjnych dla maszyn i części.
- Pole źródła potwierdzenia kompatybilności części.
- Migracja Room 2→3 oraz rozszerzenie JSON/CSV.
- Wyświetlanie zakresów w szczegółach kart.

## Kolejne etapy
- Powiązania części z wieloma wariantami i maszynami zamiast pola tekstowego.
- Walidacja przedziałów numerów seryjnych zgodna z regułami danego producenta.
- Rejestr źródeł OEM i dokumentów z kontrolą praw do dystrybucji.
- Testy instrumentacyjne migracji na urządzeniu i automatyczny build APK.


## ALFA 0.9 – wykonane i domknięte
- Relacyjna macierz kompatybilności części z maszynami (wiele-do-wielu).
- Ograniczenia wariantu i numerów seryjnych na poziomie relacji.
- Przypisanie do zespołu technicznego oraz status/źródło weryfikacji.
- Kopia JSON obejmująca relacje; import sprawdza, czy powiązane maszyny i części istnieją.
- Edycja i usuwanie relacji, filtrowanie macierzy, podpowiedzi wyboru maszyn i części.
- Szybkie etykiety najczęstszych zespołów technicznych.

## Rozszerzenia relacji kompatybilności (domknięte w ALFA 1.1)
- Edycja istniejących relacji i wyświetlanie powiązań bezpośrednio na kartach maszyny i części.
- Wyszukiwanie relacji oraz podpowiedzi wyboru maszyny/części.
- Słownik najczęstszych zespołów technicznych i filtrowanie katalogu części według zespołu.
- Walidacja referencji przy imporcie relacji z kopii JSON.


## ALFA 1.0 – identyfikacja wizualna
- [x] Aparat telefonu i wybór zdjęcia z galerii.
- [x] OCR tabliczki znamionowej i dopasowanie oznaczenia do katalogu.
- [x] Etykiety obrazu i orientacyjne grupy urządzeń.
- [x] Ręczne porównanie z katalogiem.
- [ ] Dedykowany model wizji komputerowej trenowany na zdjęciach konkretnych maszyn i wariantów.
- [ ] Korekta perspektywy, kadrowanie tabliczki i podgląd jakości zdjęcia.
- [x] Zapis historii identyfikacji i przypięcie zdjęć referencyjnych do rekordu maszyny.


## ALFA 1.1 – baza zdjęć referencyjnych i historia identyfikacji
- [x] Zapisywanie zdjęć referencyjnych i przypisywanie ich do modelu maszyny.
- [x] Ręczne zapisywanie skanów w historii wraz z OCR i etykietami ML Kit.
- [x] Wstępne porównanie zestawów etykiet pomiędzy zdjęciem a bazą referencyjną.
- [x] Usuwanie zapisanych zdjęć i wpisów historii.
- [x] Prywatne pliki aplikacji; brak automatycznego wysyłania zdjęć i brak dołączania ich do kopii katalogu.
- [x] Migracja Room 4→5.
- [ ] Dedykowany model wizualny / embeddingi uczone na zweryfikowanym zbiorze maszyn; wymaga oznaczonych zdjęć i walidacji.
- [ ] Kadrowanie tabliczki i korekta perspektywy przed OCR.


## ALFA 1.2 – wykonane
- Wielowidokowe zdjęcia referencyjne z etykietami kąta.
- Porównanie etykiet z uwzględnieniem kąta zdjęcia.
- Migracja Room 5→6.

## Następny etap – ALFA 1.3
- Lokalny wektorowy opis obrazu (embedding) i porównywanie podobieństwa wizualnego, jeśli zostanie dobrany i zweryfikowany model działający na urządzeniu.
- Zestaw danych referencyjnych z kontrolą źródła i praw do fotografii.
- Rozpoznawanie fragmentów maszyny (panel, głowica, belka ssąca) dopiero po zebraniu odpowiednio oznaczonych przykładów.


## ALFA 1.3 – porównywanie obrazu (wdrożone)
- Dodano perceptual difference hash (dHash) 64-bit dla zdjęcia analizowanego i zdjęć referencyjnych.
- Wskaźnik łączny łączy dHash i Jaccarda etykiet ML Kit, pokazując składowe oddzielnie.
- Porównanie respektuje kąt zdjęcia; stare rekordy bez hasha zachowują zgodność wsteczną.
- Ograniczenia: dHash nie jest odporny na zmianę perspektywy, kadru, obrotu i warunków oświetlenia; nie zastępuje wytrenowanego modelu klasyfikacji maszyn.

## Następny etap – ALFA 1.4 (plan)
- Narzędzia do ręcznego oznaczania obszarów zdjęcia (tabliczka, panel, głowica, ssawa) i przypisywania ich do referencji.
- Kontrola jakości zdjęcia: rozdzielczość, ostrość i prześwietlenie przed OCR.
- Zestaw testowy oznaczonych fotografii dla oceny skuteczności; brak deklaracji skuteczności bez testów na danych.
- Docelowy model embeddingów/klasyfikacji dopiero po zebraniu legalnego, zróżnicowanego zbioru zdjęć i walidacji.


## ALFA 1.4 – kadrowanie i jakość fotografii (wdrożone)
- Ręczny prostokątny kadr z regulacją położenia i rozmiaru.
- OCR i dHash działają na wybranym fragmencie; etykiety obrazu nadal analizują pełną fotografię.
- Heurystyczna kontrola rozdzielczości, ostrości i jasności.
- Opis obszaru zdjęcia zapisywany w notatce referencji/historii.
- Brak migracji bazy danych; Room pozostaje w wersji 7.

## Dalsze prace po ALFA 1.5
- Korekcja perspektywy tabliczki znamionowej.
- Automatyczne wykrywanie krawędzi tabliczki i podpowiedź obszaru kadrowania.
- Testy jakości na zestawie fotografii z różnych modeli telefonów.
- Eksport metadanych zbioru zdjęć referencyjnych z zachowaniem prywatności i praw do fotografii.
- Model embeddingów dopiero po zebraniu legalnego, oznaczonego zbioru i walidacji.


## ALFA 1.5 – interaktywne kadrowanie (wdrożone)
- Ramka na podglądzie zdjęcia: przesuwanie całego kadru oraz zmiana rozmiaru przez narożniki.
- Suwaki kadrowania zachowane jako alternatywna precyzyjna regulacja.
- OCR i dHash analizują kadr; ML Kit Image Labeling nadal analizuje pełną fotografię.
- Do dalszych prac: automatyczne wykrywanie krawędzi tabliczki, korekcja perspektywy i walidacja na rzeczywistych zdjęciach.


## ALFA 1.6 – OCR i propozycja kadru (wdrożone)
- Lokalna poprawa kontrastu kopii dla OCR oraz ręcznie akceptowana propozycja kadru z bloków tekstu ML Kit.
- Korekcja perspektywy i właściwy detektor tabliczki pozostają do późniejszego etapu.


## ALFA 1.8 – ręczna korekcja perspektywy (wdrożone w źródłach)
- Ręczne cztery punkty tabliczki i podgląd prostowania.
- Walidacja wypukłości, powierzchni, granic i długości krawędzi.
- Przekazanie wyprostowanej kopii do OCR i dHash bez modyfikowania oryginału.
- Room schema 7 bez migracji i bez nowych zależności.

## Następny etap – ALFA 1.9 (proponowany)
- Testy na rzeczywistych zdjęciach tabliczek z różnych telefonów i kątów.
- Opcjonalna automatyczna propozycja narożników dopiero po ocenie jakości detekcji na oznaczonym zbiorze.
- Lepsza obsługa odblasków i nierównego oświetlenia bez deklarowania poprawności odczytu bez testów.
- Powiązanie rozpoznanego rekordu z kartą maszyny i listą części nadal wymaga potwierdzenia wariantu, numeru seryjnego oraz źródła kompatybilności.


## ALFA 1.9 – propozycja narożników z OCR
- [x] Wstępny prostokąt narożników wyprowadzany z obwiedni tekstu ML Kit OCR.
- [x] Przejście do ręcznego trybu korekcji perspektywy z wstępnie ustawionymi punktami.
- [x] Jawne ostrzeżenie, że obwiednia tekstu nie jest wykryciem krawędzi tabliczki.
- [ ] Walidacja na rzeczywistych zdjęciach różnych tabliczek i urządzeń.
- [ ] Testy urządzeniowe i kompilacja APK w Android SDK/Gradle.


## ALFA 2.0 – ostrożniejsze dopasowanie OCR (źródła zaktualizowane)
- [x] Wymagaj pełnych sekwencji oznaczeń modelu zamiast dopasowania dowolnego fragmentu.
- [x] Podnieś pozycję kandydata, gdy OCR zawiera również pełną nazwę producenta.
- [x] Nie przypisuj historii do modelu na podstawie samego rankingu OCR; niepotwierdzony skan pozostaje `UNASSIGNED`.
- [ ] Zweryfikuj dopasowania na rzeczywistym, oznaczonym zbiorze tabliczek różnych producentów i modeli.
- [ ] Wykonaj testy urządzeniowe i build APK w środowisku Android SDK/Gradle.


## ALFA 2.1 – profil wielowidokowy
- [x] Preferowanie referencji o dokładnie tym samym rodzaju ujęcia.
- [x] Użycie widoku ogólnego wyłącznie jako fallbacku, gdy brak referencji dokładnego ujęcia.
- [x] Licznik pokrycia zdjęciami dla poszczególnych ujęć.
- [ ] Zbuduj oznaczony zestaw zdjęć dla konkretnych modeli i zweryfikuj jakość porównania na rzeczywistych danych.
- [ ] Testy urządzeniowe i build APK w środowisku Android SDK/Gradle.


## ALFA 2.3.0 – katalog części według zespołów
- Filtr zespołu agreguje etykiety z pozycji części i jawnych relacji kompatybilności.
- Karta wyniku ujawnia etykietę zespołu oraz stan weryfikacji relacji, jeśli istnieje.
- Brak relacji nie oznacza niekompatybilności; przed zamówieniem wymagane jest potwierdzenie w dokumentacji.
- Room 7 pozostaje bez zmian.

## ALFA 2.9.0 – wykonane
- Eksport/import ZIP schematów, plików źródłowych i oznaczeń części.
- Walidacja ścieżek archiwum oraz scalanie bez nadpisywania istniejących rekordów.

## Kolejny etap
- Testy instrumentacyjne eksportu/importu na urządzeniu, w tym PDF wielostronicowy i duże obrazy.
- Raport brakujących plików źródłowych oraz podsumowanie pominiętych powiązań przy odtwarzaniu.
- Opcjonalne szyfrowanie kopii przed eksportem poza urządzenie.


## ALFA 3.1.0 – wdrożone w kodzie
- Lokalna karta serwisowa przypisana do konkretnej maszyny.
- Historia przeglądów, napraw, diagnostyki i wymiany części.
- Pola: motogodziny/przebieg, koszt, wykonawca i kolejny termin.
- Raport PDF do udostępnienia.
- Room 9→10.

## Kolejne prace
- Przypomnienia o terminach serwisowych z wykorzystaniem powiadomień Android.
- Powiązanie wpisów serwisowych z rekordami części i potwierdzonymi relacjami kompatybilności.
- Eksport/import historii serwisowej w kopii zapasowej danych.
- Testy migracji na kopii bazy z wersji 3.0 i testy PDF na urządzeniach.

## ALFA 3.1.0 – wdrożone w kodzie
- Lokalna karta serwisowa przypisana do konkretnej maszyny.
- Historia przeglądów, napraw, diagnostyki i wymiany części.
- Pola: motogodziny/przebieg, koszt, wykonawca i kolejny termin.
- Raport PDF do udostępnienia.
- Kopia JSON obejmuje wpisy serwisowe.
- Room 9→10.

## Kolejne prace
- Przypomnienia o terminach serwisowych z wykorzystaniem powiadomień Android.
- Powiązanie wpisów serwisowych z rekordami części i potwierdzonymi relacjami kompatybilności.
- Testy migracji na kopii bazy z wersji 3.0 i testy PDF na urządzeniach.


## ALFA 3.2.0 – wdrożone w kodzie
- Status eksploatacyjny maszyny i lokalny rejestr usterek.
- Harmonogram przeglądów według daty i motogodzin oraz alerty in-app.
- Licznik motogodzin wymaga ręcznego uzupełniania; aplikacja nie odczytuje go automatycznie z maszyny.
- Kopia JSON schema 4 obejmuje statusy i harmonogramy.
- Powiadomienia systemowe w tle pozostają osobnym zadaniem do wdrożenia.


## ALFA 3.3.0 – wdrożone w kodzie
- Przypomnienia WorkManager dla przeglądów zaległych i przypadających w ciągu 14 dni.
- Waluty ISO 4217 przy kosztach i zestawienia oddzielne per waluta.
- Rejestr awarii z priorytetem, statusem, rozwiązaniem, częściami i osobą odpowiedzialną.
- Room 12 / migracja 11→12 oraz JSON schema 5.
- Do potwierdzenia w środowisku Android: pełna kompilacja Gradle, test na urządzeniu i zachowanie uprawnień powiadomień.
