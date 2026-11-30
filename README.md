# Navel – Interaktiver Deutschlernroboter

## 1. Projektbeschreibung

Dieses Projekt beschäftigt sich mit der Entwicklung eines KI-gestützten Lernroboters zur Unterstützung internationaler Studierender beim Deutschlernen.

Das Ziel ist es, durch spielerische Aktivitäten, natürliche Gespräche und visuelle Interaktionen das Erlernen der deutschen Sprache zu erleichtern.

Der aktuelle Software-Prototyp wird zunächst auf einem Computer getestet. Anschließend ist die Integration in den physischen Navel-Roboter vorgesehen.

## 2. Funktionen

| Lernaktivität | Beschreibung |
|---|---|
| Escape Room | Dynamisch generierte Geschichten und sprachliche Rätsel |
| Personalisiertes Deutschtraining | Individuelle Übungen für die Sprachniveaus A1 bis C1 |
| Mission Alltag | Realistische Kommunikationssituationen aus dem Alltag |
| Was siehst du? | Kamerabasierte Objekterkennung und Wortschatztraining |
| Freies Gespräch | Interaktive Gespräche mit grammatikalischem Feedback |

### Weitere Funktionen

- KI-gestützte Fragengenerierung und Antwortbewertung
- Anpassung an das Sprachniveau
- Speicherung von Lernfortschritten
- Sprachausgabe und Spracherkennung
- Animierte Gesichtsausdrücke
- Echtzeit-Objekterkennung
- Übersetzung erkannter Objekte ins Deutsche

## 3. Verwendete Technologien

| Technologie | Funktion |
|---|---|
| Python | Programmiersprache |
| Groq API | KI-Kommunikation |
| GPT-OSS 20B | Sprachmodell |
| SQLite | Speicherung von Lernfortschritten |
| Pygame | Grafische Robotersimulation |
| pyttsx3 | Sprachausgabe |
| SpeechRecognition | Spracherkennung |
| OpenCV | Kamerazugriff |
| YOLO11n | Objekterkennung |
| Pillow | Darstellung deutscher Objektbezeichnungen |

## 4. Softwarearchitektur

Das System basiert auf einer modularen Architektur.

- **ai/** – KI-Kommunikation, Fragengenerierung und Validierung
- **games/** – Interaktive Lernaktivitäten
- **learning/** – Personalisierung und Lernfortschritte
- **robot/** – Robotersimulation, Sprache und Gesichtsausdrücke
- **vision/** – Kamerazugriff und Objekterkennung
- **tests/** – Softwaretests
- **main.py** – Zentraler Einstiegspunkt

## 5. Installation

Voraussetzungen:

- Python
- Internetverbindung
- Groq API-Key
- Kamera und Mikrofon für entsprechende Funktionen

Eine virtuelle Python-Umgebung erstellen und aktivieren:

    python -m venv .venv
    .venv\Scripts\activate

Abhängigkeiten installieren:

    python -m pip install -r requirements.txt

Die Datei `.env.example` kopieren und in `.env` umbenennen. Anschließend den eigenen Groq API-Key eintragen:

    GROQ_API_KEY=your_api_key_here
    GROQ_MODEL=openai/gpt-oss-20b

## 6. Anwendung starten

    python main.py

Über das Hauptmenü können die verschiedenen Lernaktivitäten ausgewählt werden.

## 7. Datenschutz

API-Schlüssel werden lokal in einer `.env`-Datei gespeichert und nicht veröffentlicht.

Die Kamerabilder werden lokal verarbeitet. Für die KI-gestützte Verarbeitung werden erkannte Objektbezeichnungen und Texte an die Groq API übermittelt.

Bei der Nutzung der Google-Spracherkennung können Audiodaten zur Transkription an Google übermittelt werden.

## 8. Aktueller Entwicklungsstand

Die Anwendung befindet sich in der Prototypenphase. Die einzelnen Funktionen werden auf einem Computer entwickelt und getestet.

Die vollständige Integration in den physischen Navel-Roboter sowie die Evaluation mit internationalen Studierenden stehen noch aus.

KI-generierte Inhalte und die Objekterkennung können Fehler enthalten.

## 9. Geplante Weiterentwicklung

- Integration in den physischen Navel-Roboter
- Verbesserung der Mensch-Roboter-Interaktion
- Optimierung der KI-generierten Lernaktivitäten
- Evaluation der Benutzerfreundlichkeit
- Untersuchung des pädagogischen Mehrwerts

## 10. Projektkontext

Universitäres IT-Projekt – Deutschlernen durch spielerische Mensch-Roboter-Interaktion.

Zielgruppe: Internationale Studierende mit unterschiedlichen Deutschkenntnissen.