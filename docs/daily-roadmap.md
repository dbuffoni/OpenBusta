# Roadmap operativa quotidiana

Obiettivo: ogni sessione di sviluppo produce una capacità funzionale significativa, indipendente e revisionabile, non un semplice ritocco. Non misurare il progresso in righe o numero di PR. Leggere AGENTS.md e la roadmap corrente, verificare main, CI e PR aperte; evitare duplicazioni e dipendenze non integrate. Se bloccati, riportare motivo ed evidenza e non dichiarare sviluppo completato.

## Criteri di consegna
- Una capacità end-to-end con criteri di accettazione espliciti, codice, integrazione e casi sintetici positivi e negativi.
- Suite completa e generatore del portale eseguiti; verificare CI effettiva, distinguendo esiti pendenti da superati.
- Aggiornare diario, roadmap e catalogo test nella stessa PR. Revisione umana prima del merge.
- Se il primo incremento è troppo piccolo e la base lo consente, estenderlo con un secondo incremento coerente; mai sacrificare sicurezza o correttezza.
- Nessun dato reale, segreto o regola normativa non approvata. Non cambiare appuntamento quotidiano.

## Prossime sessioni (sequenza adattabile alla CI e alla revisione)
| Sessione | Capacità attesa | Accettazione minima |
|---|---|---|
| 1 | Unità e precisione contabile | Algebra dimensionale, funzioni di riproporzionamento/scaglioni, rifiuto incompatibilità, integrazione grafo |
| 2 | Precedenze sintetiche esplicite | Selezione riproducibile, conflitti, deroghe e cicli rifiutati, tracce; nessuna gerarchia normativa presunta |
| 3 | Snapshot dei cataloghi | Manifest versionato e hash, serializzazione deterministica, riproduzione storica e rifiuto riferimenti incompatibili |
| 4 | AP-004 fonti e agenti | Source Registry chiuso, Agent Registry e assegnazioni autorizzate, archivio evidenze sintetico |
| 5 | AP-004 attività persistenti | Coda con stati, recupero, priorità, messaggi tracciati, limiti e simulazione senza LLM esterno |
| 6 | AP-004 proposte e staging | Revisioni immutabili, pacchetti e validazione tecnica, isolamento dal corpus attivo |
| 7 | AP-004 approvazioni e release | Approvazione umana simulata, manifest e attivazione atomica, rollback controllato |
| 8 | AP-004 copertura | Mappa multidimensionale delle lacune, bootstrap sintetico, scenari incompleti segnalati |

Le sessioni sono obiettivi ordinati, non garanzie di durata o date; suddividere solo quando necessario per revisione e qualità. Non dichiarare copertura normativa sulla base di test sintetici.
