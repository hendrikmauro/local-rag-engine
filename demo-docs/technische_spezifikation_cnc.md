# Technische Spezifikation — DMG MORI NMV 5000

**Dokumentenstatus:** Freigegeben  
**Version:** 3.1  
**Freigabedatum:** 12.03.2026  
**Verantwortlich:** Stefan Kowalski, Produktionsleiter  
**Standort:** Müller Maschinenbau GmbH, Fertigungshalle 2, Hamburg-Billbrook  
**Seriennummer:** NMV5000-DE-2019-00447

---

## 1. Maschinenidentifikation

| Merkmal | Wert |
|---|---|
| Hersteller | DMG Mori SE, Pfronten |
| Typ | NMV 5000 DCG |
| Baujahr | 2019 |
| Inbetriebnahme | 14.08.2019 |
| Wartungsvertrag | WV-2024-0019 (gültig 01.01.2026 – 31.12.2027) |
| Steuerung | Heidenhain TNC 640 (Software-Stand 2024.2) |
| Maschinennummer | NMV5000-DE-2019-00447 |

## 2. Bearbeitungskonzept

Die DMG MORI NMV 5000 ist ein **vertikales 5-Achs-Bearbeitungszentrum** mit **DCG®-Technologie** (Driven at the Center of Gravity), das simultane 5-Achs-Bearbeitungen mit hoher Oberflächenqualität und geringen Schwingungen ermöglicht.

| Parameter | Spezifikation |
|---|---|
| X-Achse | 1.020 mm |
| Y-Achse | 760 mm |
| Z-Achse | 560 mm |
| Tischdurchmesser | ø 500 mm |
| Max. Werkstückgewicht | 250 kg |
| Max. Werkstückhöhe | 450 mm |

### 2.1 Simultane 5-Achs-Bearbeitung

- Schwenkrundtisch mit direktem Antrieb
- Schwenkbereich: −120° bis +120° (A-Achse)
- Drehbereich: 360° kontinuierlich (C-Achse)
- DCG®-Antriebskonzept zur Reduktion von Maschinenschwingungen

## 3. Spindel und Antriebe

| Merkmal | Spezifikation |
|---|---|
| Spindeltyp | High-Speed-Hybrid-Spindel |
| Max. Drehzahl | 20.000 min⁻¹ (RPM) |
| Nennleistung | 35 kW |
| Max. Drehmoment | 180 Nm |
| Kühlung | Flüssigkeitsgekühlte Innenkühlung |
| Werkzeugaufnahme | HSK-A63 |

### 3.1 Werkzeugwechsler

- Kettenspeicher mit 40 Werkzeugplätzen
- Optionale Erweiterung auf 120 Plätze
- Werkzeug-zu-Werkzeug-Zeit: 1,3 s
- Chip-to-Chip-Zeit: 3,8 s

## 4. Toleranzen und Genauigkeit

| Parameter | Werkstückspezifikation |
|---|---|
| Positioniergenauigkeit (VDI/DGQ 3441) | ±0,005 mm |
| Wiederholgenauigkeit | ±0,003 mm |
| Standardbearbeitungstoleranz | ±0,005 mm |
| Sonderprogrammierung (z. B. A350 Wing Bracket) | ±0,010 mm (siehe Projekthandbuch A350-Los 3) |

### 4.1 Mess- und Prüfsystem

- Werkzeugvermessung: Laser BLUM NT-HR-SH
- Werkstückvermessung: Taster Heidenhain TS 460
- Temperaturkompensation über 4 Maschinensensoren
- Quadratische Linearführung mit integriertem Messsystem

## 5. Steuerung und Bedienoberfläche

- **Heidenhain TNC 640** mit Touchscreen-Bedienkonsole
- Steuerungscode nach DIN 66025/ISO 6983
- 3D-Graphiksimulation in Echtzeit
- Schnittstellen: USB 3.0, Ethernet, OPC UA
- CELOS®-App-Integration für Service und Dokumentation

## 6. Bearbeitbare Materialien

Die NMV 5000 ist für folgende Materialgruppen freigegeben:

| Material | Anwendungshinweis |
|---|---|
| Aluminium (AlMg4,5Mn, EN AW-5083) | Serienbauteile, Gehäuse |
| Titan (Ti-6Al-4V, AMS 4911) | Luftfahrtkomponenten, medizinische Bauteile |
| Inconel 718 | Turbinenkomponenten, korrosionsbeständige Teile |
| C-Stähle | Werkzeug- und Vorrichtungsbau |
| Edelstähle (1.4301, 1.4404) | Maschinenbauteile |

**Hinweis:** Bearbeitung von Titan erfordert spezielle Kühlmittelparameter und Werkzeugbeschichtungen, um die Wärmeentwicklung und Werkzeugverschleiß zu minimieren.

## 7. Wartungs- und Instandhaltungsanforderungen

| Wartungsmaßnahme | Intervall | Verantwortlich |
|---|---|---|
| Schmieröl-Kontrolle Hauptspindel | täglich | Maschinenbediener |
| Kühlmittelkonzentration prüfen | wöchentlich | Bedienpersonal |
| Schmierung aller Achsantriebe | alle 500 Maschinenstunden | DMG Mori Service |
| Kalibrierung Werkzeugvermessung und Achsen | quartalsweise | DMG Mori Service |
| NOT-AUS- und Sicherheitsprüfung | quartalsweise | DMG Mori Service |
| Spindel-Vibrationstest | halbjährlich | Interne Qualität |

(1) Die Wartungsintervalle richten sich nach dem Servicevertrag WV-2024-0019 und der Herstellervorgabe.

(2) Bei Vibrationen, ungewöhnlichem Laufgeräusch oder wiederkehrenden Fehlermeldungen ist der Servicepartner unverzüglich zu informieren (siehe Protokoll vom 18.07.2026).

## 8. Sicherheit

### 8.1 Anwendbare Normen

- EN ISO 10218-1: Robotik und Werkzeugmaschinen — Sicherheitsanforderungen
- EN ISO 13849-1: Sicherheitstechnische Bauteile (Not-Aus, Schutztüren)
- EN ISO 16089: Werkzeugmaschinen — Sicherheit
- DGUV Vorschrift 1 (Unfallverhütungsvorschrift)

### 8.2 NOT-AUS-Kategorien

| Kategorie | Auslöser | Reaktion |
|---|---|---|
| Not-Aus I | NOT-AUS-Taster, Schutztüröffnung während Bearbeitung | Sofortiger Spindel- und Achsstopp, Kühlmittel aus |
| Not-Aus II | Überschreitung Software-Endschalter | Programmstop, Meldung an Bediener |
| Not-Aus III | Notabschaltung über Haupttrennschalter | Kompletter Stopp aller energiegeführten Systeme |

## 9. Umweltbedingungen

| Bedingung | Wert |
|---|---|
| Betriebstemperatur | 18 °C – 24 °C |
| Relative Luftfeuchtigkeit | 40 % – 70 % |
| Erschütterungsfreiheit | Vibrationsklasse II |
| Stromversorgung | 400 V / 50 Hz / 3-phasig |
| Schutzart | IP 54 (Maschinenraum) |

## 10. Betriebsstatistik (Stand 30.06.2026)

| Kennzahl | Wert |
|---|---|
| Laufzeit seit Inbetriebnahme | 14.230 h |
| Laufzeit im Jahr 2026 | 1.840 h |
| Letzte Wartung | 14.04.2026 (KW 16) |
| Nächste Wartung | 13.07.2026 (KW 28) — verschoben auf 18.07.2026 |
| Letzter Serviceeinsatz | 18.07.2026 (Spindelvibrationen) |
| Verfügbarkeit (laufendes Jahr) | 97,3 % |

## 11. Dokumentenverweise

- Servicevertrag WV-2024-0019
- Rechnung RE-2026-0456 (DMG Mori, 15.07.2026)
- Meeting-Protokoll 22.07.2026 — TOP 2: CNC-Anlage NMV 5000
- Projekthandbuch A350 Wing Bracket — Los 3
