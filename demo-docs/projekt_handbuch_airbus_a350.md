# Projekthandbuch

**Projektbezeichnung:** A350 Wing Bracket Prototypen — Los 3  
**Projektnummer:** INT-2026-083  
**Auftraggeber:** Airbus Operations GmbH, Kreetslag 10, 21129 Hamburg  
**Auftragnehmer:** Müller Maschinenbau GmbH, Billbrookdeich 62, 22113 Hamburg  
**Projektleiter:** Stefan Kowalski, Produktionsleiter  
**Protokollantin:** Sabine Löwe, Qualitätsmanagement  
**Gültig ab:** 15.04.2026  
**Geheimschutzstufe:** Extern vertraulich / Intern offen

---

## 1. Projektziel und Umfang

Im Rahmen des Entwicklungsprogramms für den Airbus A350 XWB werden 250 Prototypen eines **Wing Bracket-Bauteils** (Tragflägel-Klammer) in Titan gefertigt. Das Bauteil verbindet Flügelstruktur und Fahrwerksgehäuse in der Testphase der nächsten A350-Variante.

| Parameter | Wert |
|---|---|
| Bestellmenge | 250 Stück |
| Zielliefertermin | 30.09.2026 |
| Losgröße pro Charge | 50 Stück |
| Anzahl Chargen | 5 |
| Fertigung | 5-Achs-CNC-Bearbeitung, vollständig auf NMV 5000 |

## 2. Materialvorgaben

### 2.1 Werkstoff

| Eigenschaft | Vorgabe |
|---|---|
| Werkstoff | Titan Ti-6Al-4V (Grade 5) |
| Lieferform | Platten, warmgewalzt |
| Ausgangsabmessung | 80 mm × 120 mm × 25 mm |
| Anforderung | AMS 4911, EN 10204 3.1 |
| Lieferant | Titanium Solutions GmbH, Bremen |
| Angebot | Vom 15.07.2026, 500 kg, 38.500 € |
| Liefertermin (geplant) | 15.08.2026 |

### 2.2 Materialzertifikate

Für jede Charge ist ein vollständiger Materialnachweis erforderlich:
- Schmelzanalyse (Chemische Zusammensetzung)
- Mechanische Eigenschaften (Zugfestigkeit, Dehnung, Härte)
- Wärmebehandlungsnachweis
- Dichtheitsprüfung
- EN 10204 3.1-Zertifikat des Herstellers

## 3. Fertigungs- und Toleranzvorgaben

| Parameter | Standardwert | Projektvorgabe |
|---|---|---|
| Allgemeintoleranz | ±0,05 mm | ±0,01 mm |
| Bohrungsdurchmesser | H7 | H6 |
| Oberflächenrauheit | Ra 3,2 | Ra 1,6 |
| Kantenbruch | max. 0,2 mm | max. 0,1 mm |
| Positionsgenauigkeit | ±0,005 mm | ±0,005 mm |

(1) Die engeren Toleranzen gegenüber dem Standard erfordern erweiterte Prüfaufwände und 100 %-Prüfung in der ersten Charge.

(2) Alle Werkzeuge werden vor Serienbeginn vermessen und in der Werkzeugdatenbank der NMV 5000 hinterlegt.

## 4. Maschinen- und Ressourcenplanung

| Ressource | Einsatz |
|---|---|
| DMG MORI NMV 5000 (Seriennummer NMV5000-DE-2019-00447) | Hauptfertigung |
| Heidenhain TNC 640 | Programmierung und Steuerung |
| Programmnummer | A350-WB-LOT3-V2.4.nc |
| Werkzeuge | 12 spezielle VHM-Fräser, 6 Bohrer, 3 Gewindebohrer |
| Spannvorrichtung | Hydraulische Spannplatte HP-A350-03 |
| Prüfmittel | CMM Zeiss Contura G2, Taster, Rauheitsmessgerät |

### 4.1 Kapazitätsplanung

- Bearbeitungszeit pro Stück: 42 Minuten
- Rüstzeit pro Charge: 90 Minuten
- Reine Fertigungszeit gesamt: ca. 183 Stunden
- Eingeplant mit 20 % Puffer wegen Titan-Werkzeugverschleiß

## 5. Qualitätsmanagement und Prüfung

### 5.1 Zertifizierungsgrundlage

- EN 9100:2018 (Luft- und Raumfahrt — Qualitätsmanagementsysteme)
- Airbus-Standards: ABS2121, AIPS02-01-003
- Prüfberichte nach EN 9102 (First Article Inspection, FAI)

### 5.2 Prüfmethoden

| Prüfung | Umfang | Akzeptanzkriterium |
|---|---|---|
| Erstmusterprüfung (FAI) | Charge 1, alle 50 Stück | 100 % i.O. |
| Dimensionsprüfung | Jede Charge, AQL 1,0 | Keine Abweichung > ±0,01 mm |
| Oberflächenprüfung | Jede Charge, 10 % Stichprobe | Ra ≤ 1,6 µm |
| Rissprüfung (FPI) | Charge 1 + 3 + 5 | Keine Anzeigen |
| Dokumentationsprüfung | Jede Charge | Vollständige Chargenrückverfolgbarkeit |

## 6. Chargenrückverfolgbarkeit

(1) Jedes Bauteil erhält eine eindeutige Chargennummer nach dem Schema:
**A350-L3-XX-YYYY**
- XX = Chargennummer (01–05)
- YYYY = laufende Seriennummer (0001–0250)

(2) Rückverfolgbarkeit umfasst:
- Material-Chargennummer des Zulieferers
- Werkzeugstandzeit bei Fertigung
- Maschinenlaufzeit und Operator
- Prüfberichtsnummer
- Verpackungs- und Versanddatum

## 7. Risikomanagement

| Risiko | Eintrittswahrscheinlichkeit | Auswirkung | Gegenmaßnahme |
|---|---|---|---|
| Termindruck durch enge Lieferfrist | Hoch | Hoch | Wochenmeetings, Lieferantenüberwachung |
| Unsicherheit in der Titan-Lieferkette | Mittel | Hoch | Frühbestellung, alternativer Lieferant geprüft |
| Werkzeugverschleiß bei Titan | Hoch | Mittel | Erfahrene Titan-Werkzeuge, 20 % Puffer |
| EN 9100-Audit im November 2026 | Hoch | Mittel | Projektdokumentation dient als Auditbeispiel |
| Spindelvibrationen NMV 5000 | Niedrig | Hoch | Service am 18.07.2026 durchgeführt |

### 7.1 Aktuelles Risikoprofil (Stand 27.07.2026)

Die geplante Titan-Lieferung vom 15.08.2026 ist nach Rückmeldung des Lieferanten um ca. 5 Werktage gefährdet. Der aktuelle Puffer von 3 Wochen schmilzt damit auf etwa 10 Tage. Eine proaktive Kommunikation mit Airbus wurde am 27.07.2026 durch den Geschäftsführer eingeleitet.

## 8. Kommunikation und Berichtswesen

| Bericht | Verantwortlich | Rhythmus |
|---|---|---|
| Produktionsmeeting | Stefan Kowalski | Wöchentlich, dienstags 10:00 Uhr |
| Statusbericht an Airbus | Projektleiter | Monatlich |
| Qualitätsbericht | Sabine Löwe | Pro Charge |
| Risikomeldung | Kowalski / Müller | Bei Abweichungen sofort |

## 9. Meilensteine

| Meilenstein | Geplantes Datum | Status |
|---|---|---|
| Freigabe NC-Programm | 22.04.2026 | Abgeschlossen |
| Erstmusterprüfung Charge 1 | 25.08.2026 | In Vorbereitung |
| Fertigstellung Charge 3 | 15.09.2026 | Offen |
| Abschluss Fertigung | 25.09.2026 | Offen |
| Lieferung an Airbus | 30.09.2026 | Offen |

## 10. Dokumentenverweise

- Angebot Titanium Solutions GmbH, 15.07.2026
- Technische Spezifikation DMG MORI NMV 5000
- Meeting-Protokoll 22.07.2026, TOP 1: A350-Projekt
- E-Mail-Verlauf Kowalski → Müller, 26.07.2026
- E-Mail-Verlauf Müller → Airbus, 27.07.2026
