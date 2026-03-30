# financelook

**Financelook** ist eine Desktop-Anwendung zur Analyse von Finanzdaten, entwickelt mit Python und PySide6.  
Die Software ermöglicht die Visualisierung von Aktienkursen, die Anzeige von News und Research-Artikeln sowie die Verwaltung einer persönlichen Unternehmensliste.  

---

## Features

- **Aktien-Visualisierung:** Plotten von Aktienkursen über verschiedene Zeiträume (1 Woche bis 1 Jahr) mit Matplotlib.
- **Unternehmensliste:** Hinzufügen und Verwalten von Unternehmen über Ticker-Eingabe.
- **News & Research:** Anzeige von aktuellen Nachrichten zu ausgewählten Unternehmen.
- **Interaktive GUI:** Benutzerfreundliche Oberfläche mit Tabs für Graphen und Analyse, inklusive Suchfunktion.
- **Speicherung:** Unternehmen werden lokal in einer JSON-Datei gespeichert, um die Liste beim Neustart wiederherzustellen.
- **Dunkles Theme:** Dark-Mode für eine angenehme Darstellung.

---

## Installation

1. **Python 3.10+** installieren  
2. Repository klonen:
```bash
git clone https://github.com/Marcus-coding/financelook.git
cd financelook
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
# Abhängigkeiten installieren
pip install -r requirements.txt
# Anwendung starten
python main.py
```
## Verwendung

1. Starte die Anwendung mit `python main.py`
2. Füge Unternehmen über die Suchleiste hinzu (Ticker eingeben, z.B. "AAPL")
3. Wähle ein Unternehmen aus der linken Liste aus
4. Sieh dir Charts, News und Research in den Tabs an
5. Unternehmen werden automatisch in `companies.json` gespeichert
6. Drücke zuerst Rechtsklick, dann Linksklick auf das zu löschende Unternehmen um es aus dem Speicher zu entfernen