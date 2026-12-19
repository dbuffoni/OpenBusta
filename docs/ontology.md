# Ontologia iniziale (proposta)

- Worker: identificativo pseudonimo, rapporto di lavoro.
- Employer: identificativo, settore, territorio.
- Employment: collega Worker ed Employer, CCNL, livello, periodo.
- CCNL: identificativo CNEL e versione.
- Rule: identificativo stabile, versione, fonte, ambito, corpo, eccezioni, test e stato.
- Parameter: valore tipizzato, unità, fonte e versione (registro separato futuro).
- Source: URI, ancoraggio, testo e revisore.
- Evaluation: input, regola/versione, due istanti, risultato e traccia.

## Livelli
0 legge; 1 regionale/comunale; 2 CCNL nazionale; 3 territoriale/bilaterale; 4 aziendale; 5 individuale. Il livello non determina automaticamente la prevalenza: servono relazioni esplicite e revisione.

Intervalli semiaperti [from,to), validità giuridica distinta dal tempo di registrazione. Il prototipo usa istanti ISO 8601 con offset. Nessuna interpretazione automatica delle norme ambigue.

## Limiti
Schema preliminare, non LegalRuleML completo. Nessun dato personale reale, nessuna regola normativa approvata. Database, DSL definitiva, unità, registro parametri e grafo delle dipendenze rimangono da progettare.
