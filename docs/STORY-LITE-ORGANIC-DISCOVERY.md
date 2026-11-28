# Story Lite – Organic Discovery, lokale Prüfung 28.11.2026

Ausgangsbasis LAB 0.9.7. Entwicklungsbranch `develop/story-lite-organic-discovery`.
Keine Veröffentlichung oder produktive Installation. V4.1, Modellparameter,
Langzeitgedächtnis, Benutzeroberflächen und C64-Client bleiben unverändert.

## Reproduzierte Ursachen und gezielte Korrekturen

Die echte Gemma-Reproduktion bestätigte: Der Leerlauf-Worker bereitete eine Szene
vor, doch gewöhnliches Gespräch gab sie nicht frei. Die Freigabe verlangte zwei
Wörter aus der dem Benutzer noch unbekannten Szene. Nach erzwungener Freigabe
fehlte die Story-Antwort im normalen Verlauf; „open it“ wurde normal beantwortet.

- Vorbereitete Entdeckungen dürfen jetzt auch in ausgewählte entspannte
  Gesprächsmomente eintreten. Aufgaben, Erinnerungsfragen und erkennbare
  Belastung lösen diesen neuen Einstieg nicht aus. Das Gate ist deterministisch;
  es benötigt keinen Klassifikationsaufruf. Die bisherigen seltenen Standardwerte
  (90 Sekunden, 10 %, 72 Stunden Mindestabstand) sind unverändert.
- Der unmittelbare öffentliche Story-Verlauf wird aus dem bestehenden
  Story-Archiv genutzt und nach Neustart wiedererkannt. Kurze Handlungen und
  Beobachtungsfragen können daran anschließen. Ein normales Gespräch beendet
  diese unmittelbare Zuordnung. Natürliche ausdrückliche Fortsetzungswünsche und
  Pause-/Abbruchbefehle werden wieder an den vorhandenen Director weitergegeben.
- Fiktion wird dafür nicht ins reale Memory kopiert. Der vollständige Zustand
  und die verborgene Wahrheit bleiben in der bestehenden Story-Datenbank.
- Der Director erhält die letzten vier öffentlichen Einstiege als begrenzte
  Vermeidungshinweise zusätzlich zur vorhandenen DNA-Neuheitsauswahl. Es gibt
  keine vorgefertigte Handlung oder Auflösung.
- Fehlgeschlagene Leerlaufvalidierung entfernt einen neu angelegten, noch
  unsichtbaren Weltentwurf. Öffentliche Startzustände werden ebenfalls auf
  gesperrte Geheimnisphrasen geprüft.
- Ein realer Test fand einen Kontextbudgetfehler bei großem öffentlichen JSON.
  Die Dialogübergabe bevorzugt jetzt vollständige jüngste Dialogrunden vor
  redundantem Zustand; der Director behält den vollständigen Zustand. Kleine
  Episoden liefern begrenzte vollständige Beobachtungen statt abgeschnittener
  Texte. Das Kontextfenster bleibt bei 8192.
- Die Sprechprompt-Anweisungen verlangen GIZMO als neugierigen Mitentdecker und
  kennzeichnen einen neuen Einstieg als eigene Vorstellung, nicht als bereits
  vom Benutzer erzählte Erinnerung. Ein realer Zuschreibungsfehler wurde so im
  letzten Lauf vermieden. Das Persönlichkeitsprofil selbst wurde nicht editiert.

## Nachweise mit echtem Gemma 4 12B

Nur getrennte synthetische Datenbanken, das vorhandene Modell und das bereits
veröffentlichte V4.1-Profil. Keine produktiven Daten oder Geschichten geöffnet.
Für die zeitlich begrenzte QA wurden nur Ereignischance und Wartezeit erhöht bzw.
verkürzt; dies ist kein Nachweis der Häufigkeit bei mehrtägiger echter Nutzung.

47 technische Integrationsprüfungen bestanden, darunter tatsächlicher
Leerlauf-Worker, Einstieg ohne Story-Befehl, ein Dialogaufruf bei Freigabe und
bekannten Beobachtungen, eine gespeicherte Handlungskonsequenz, konstante
verborgene Wahrheit, Neustart, Rückkehr zu synthetischen Personenfakten,
Unterbrechung einer real gestarteten HTTP-Generierung sowie ein separater
synthetischer Origin-Einstieg. Die gespeicherten Geheimnisphrasen waren nicht in
den erfassten Dialogprompts enthalten. Dies ist kein allgemeiner Beweis gegen
semantisches Erraten oder Paraphrasieren von Geheimnissen.

| Fall, letzter Lauf | Erster sichtbarer Inhalt | Gesamtdauer |
|---|---:|---:|
| Normales warmes Gespräch | 0,40 s | 1,10 s |
| Spontane vorbereitete Entdeckung | 1,46 s | 2,07 s |
| Bekannte Beobachtung | 0,80 s | 1,34 s |
| Tatsächliche Handlung mit Director-Konsequenz | 5,57 s | 5,57 s |
| Anschlussfrage | 0,72 s | 0,95 s |
| Rückkehr zur realen Unterhaltung | 0,95 s | 1,75 s |
| Gespräch unterbricht laufende Vorbereitung | 1,50 s | 1,50 s |
| Separater vorbereiteter Origin-Einstieg | 1,55 s | 1,87 s |

Gemessen am Streaming-Callback, keine vorgeschobenen Wartefloskeln. Die
Hintergrundunterbrechung selbst dauerte 0,00042 Sekunden. Erste Dialoge nach
vollständigem Ollama-Neustart benötigten etwa 7–8 Sekunden. Neue Handlungen
verwenden weiterhin zusätzlich den bestehenden Director; diese Latenz wird
nicht durch erfundene Sofortkonsequenzen verdeckt.

108 lokale Regressionstests und 1000 bestehende DNA-Auswahlprüfungen bestanden.
Ein anfänglicher kompletter Sandbox-Testlauf hing bei Windows-Prozessprüfungen;
erst der erfolgreiche Lauf mit lokalen Rechten und isolierten Testpfaden zählt.
Alle vorherigen Testberichte sind erhalten.

## Qualitative Einordnung und Grenzen

Im letzten synthetischen Verlauf entstand aus gewöhnlicher Unterhaltung ein
neues Mysterium mit einem untersuchbaren Gegenstand und einer konkreten
Materialbeobachtung. Handlung und anschließende Fragen blieben am selben Faden;
die Wahrheit blieb gespeichert. Zwei unabhängig vorbereitete Einstiege hatten
verschiedene DNA und Texte (Wortmengenüberschneidung 0,10). Das belegt keine
dauerhaft garantierte Motivvielfalt. Für die zweite Vorbereitung wurde ein
Episodenabschluss ausschließlich im Test simuliert; es wurde kein vollständig
durchgespieltes Ende behauptet.

**Offener Qualitätspunkt:** Bei der Sichtprüfung ergänzte Gemma vereinzelt
unbelegte sinnliche Eigenschaften. Die vorhandene Validierung schützt feste
Sperrbegriffe und den gespeicherten Zustand, beweist aber nicht die vollständige
inhaltliche Deckung jedes natürlich formulierten Satzes mit den Beobachtungen.
Daher technische Abnahme bestanden, keine uneingeschränkte kreative Freigabe.
Keine weitere Reparaturschleife oder neue Validierungsarchitektur begonnen.

Der Langzeitverlauf des Herkunftsmysteriums ist durch den Kurztest nicht
abgenommen. Es bleibt bei einem aktiven bzw. pausierten Abenteuer zur Zeit;
vorhandene Handlungen werden weder automatisch beendet noch überschrieben.

## Lokale Artefakte

- `D:\GIZMO64.local-test\organic-discovery\baseline-summary.json`
- `D:\GIZMO64.local-test\organic-discovery\acceptance-bounded-context\summary.json`
- Dort zusätzlich öffentliche synthetische Dialoge und getrennte Testdatenbanken.
- `D:\GIZMO64.local-test\organic-discovery\unit-regression-final.log`
- Reproduzierbarer Test: `gizmo_lab/organic_discovery_qa.py --output <Testordner>`.

Generierte Wahrheiten und Auflösungen sind nicht Bestandteil dieses Berichts
oder des Repositorys. Die produktive Geschichte entsteht weiter erst bei der
tatsächlichen Benutzung. Keine neuen Modelle, Downloads oder Fremdsysteme.

## Freigabe LAB 0.9.8

Der Benutzer hat Organic Discovery anschließend zur produktiven Erprobung
freigegeben. Kreative Ausschmückungen innerhalb der Fiktion sind erwünscht,
solange sie keine etablierten Fakten verändern, keine falschen handlungsrelevanten
Hinweise erzeugen und keine realen Wahrnehmungen vortäuschen. Die obige
qualitative Einschränkung bleibt als historischer Testbefund erhalten; sie
bedeutet kein generelles Verbot fiktionaler Ausschmückungen. Für die Auslieferung
wurden keine weiteren Optimierungen oder Promptänderungen vorgenommen.

LAB 0.9.7 bleibt als lokaler Release und Git-Tag zur Rückkehr erhalten.
