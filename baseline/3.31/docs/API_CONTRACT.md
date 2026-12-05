# Kontrakt danych AML CleanTech

Docelowy przepływ danych:

`Manufacturer → MachineModel → MachineVariant → Assembly → Part`

## MachineModel
- manufacturerId
- modelCode
- modelName
- machineType (Walk-Behind, Ride-On, Stand-On, Compact/Upright, Autonomous, Sweeper, Single-Disc)
- technicalSpecifications
- sourceReference

## MachineVariant
- variantId
- modelId
- variantName
- serialNumberFrom / serialNumberTo (opcjonalne, jeśli producent publikuje zakres)
- productionYear (opcjonalnie)
- configurationNotes

## Part
- partNumber
- description
- category (OEM part, accessory, consumable, battery, charger, kit; status OEM tylko po potwierdzeniu)
- manufacturerReference
- sourceReference

## Compatibility
Każda relacja część–wariant musi mieć źródło, zakres numerów seryjnych lub wyraźny status weryfikacji. Nie wolno wnioskować o zgodności wyłącznie z podobieństwa nazwy modelu.

## Integracje
- Dostawcy: ceny i dostępność wyłącznie przez autoryzowane API.
- Dokumentacja: przechowywanie metadanych i odnośników; pliki tylko z prawem do dystrybucji.
- Offline: lokalna kopia zatwierdzonych danych i dokumentów z datą aktualizacji.
