# ALFA 3.8 – wyszukiwanie wizualne Google Cloud Vision

## Co robi moduł

Moduł używa funkcji `WEB_DETECTION` z Google Cloud Vision. Po świadomym zatwierdzeniu przez użytkownika wysyła pomniejszoną kopię zdjęcia (JPEG, maksymalny wymiar 1600 px) do `images:annotate`. Odczytuje etykiety najlepszej hipotezy, encje sieciowe, podobne obrazy i strony zawierające dopasowane zdjęcia. Wyniki są prezentowane jako tropy do dalszej weryfikacji, a nie pewna identyfikacja konkretnego modelu.

To podejście jest funkcjonalnie zbliżone do wyszukiwania wizualnego Google Lens, ale nie korzysta z prywatnego API aplikacji Google Lens i nie gwarantuje identycznych wyników.

## Konfiguracja

1. Utwórz lub wybierz projekt w Google Cloud Console.
2. Włącz rozliczenia projektu i usługę Cloud Vision API.
3. Utwórz klucz API. Ogranicz go co najmniej do Cloud Vision API i ustaw limity/quota oraz alerty kosztowe. Google zaleca ograniczenia API i aplikacji; nie używaj nieograniczonego klucza.
4. W aplikacji otwórz `Skanuj`, wybierz zdjęcie, rozwiń sekcję `AI – wyszukiwanie wizualne w internecie`, wklej klucz, zaznacz zgodę na wysłanie zdjęcia i naciśnij `Szukaj podobnych maszyn w internecie`.

Dokumentacja Google: https://cloud.google.com/vision/docs/detecting-web oraz https://cloud.google.com/vision/docs/setup.

## Prywatność i bezpieczeństwo

- Funkcja jest wyłączona, dopóki użytkownik nie wklei klucza, nie zaznaczy zgody i nie uruchomi wyszukiwania.
- Do Google przesyłana jest pomniejszona kopia zdjęcia; OCR i lokalna analiza nadal działają na urządzeniu.
- Zgoda jest resetowana po wybraniu nowego zdjęcia.
- Klucz jest trzymany tylko w stanie ekranu i nie jest zapisywany w plikach aplikacji ani repozytorium. Po opuszczeniu ekranu należy wkleić go ponownie.
- Klucz API używany bezpośrednio w aplikacji mobilnej nie jest tajemnicą nie do odzyskania. W docelowym wdrożeniu produkcyjnym zalecany jest pośredniczący backend z kluczem przechowywanym po stronie serwera.
- Google Cloud Vision wymaga konfiguracji projektu, włączenia API i rozliczeń. Użytkownik odpowiada za wykorzystanie i koszty projektu.
- Wyniki obrazów i stron pochodzą z zewnętrznych serwisów. Sprawdź źródło, prawa do obrazu i dokładność przed zapisaniem go jako referencji.

## Interpretacja

`bestGuessLabels`, `webEntities`, podobne obrazy i strony to sygnały wyszukiwania. Aplikacja porównuje tekst tych wyników z katalogiem i wyświetla kandydatów, ale liczba `sygnał / 100` nie jest procentowym prawdopodobieństwem rozpoznania. Model trzeba potwierdzić na tabliczce znamionowej lub w dokumentacji producenta.
