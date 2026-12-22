# OpenBusta — Proposte architetturali

Registro delle proposte tecniche da discutere e verificare prima dell'implementazione.

**Convenzione:** ogni proposta ha un identificativo stabile (AP-nnn), uno stato (Proposta, Accettata, Respinta, Superata), contesto, scelta, alternative, conseguenze e criteri di verifica. Una proposta non costituisce una funzionalità implementata né un'approvazione normativa. Le decisioni accettate e le relative modifiche sono tracciate mediante pull request revisionate. Le nuove proposte si aggiungono al registro; eventuali sostituzioni mantengono lo storico.

## AP-001 — Interprete dichiarativo delle espressioni

- **Data:** 2026-12-22
- **Stato:** Proposta, da revisionare
- **Contesto:** il prototipo valuta una singola regola JSON con la sola operazione `multiply`, validazione mediante JSON Schema e parametri bitemporali. Occorre ampliare la capacità espressiva senza incorporare la normativa nel codice Python.
- **Proposta:** rappresentare le formule in un albero di espressioni (AST) JSON, con nodi tipizzati e un insieme esplicito di operatori ammessi. Un interprete Python valuta ricorsivamente i nodi, senza eseguire codice arbitrario. Separare riferimenti ai dati di ingresso, costanti, parametri versionati e risultati di altre regole.
- **Operatori candidati:** aritmetica, confronti, logica, condizioni, minimo/massimo, scaglioni, aggregazioni e arrotondamenti espliciti. Definirne semantica, tipi, unità, precisione, comportamento ai confini e gestione degli errori prima dell'uso.
- **Alternative:** continuare ad aggiungere formule specifiche nel codice (semplice inizialmente, ma scarso riuso); valutare un linguaggio o motore esterno (riduce parte dell'implementazione, ma richiede verifica della semantica, tracciabilità e integrazione); eseguire Python arbitrario da JSON (non raccomandato per sicurezza e controllabilità).
- **Conseguenze:** maggiore espressività e riuso; necessità di versionare il linguaggio, migrare le regole esistenti senza regressioni, limitare profondità e complessità delle espressioni, definire precisione e arrotondamenti. Conservare il modello bitemporale e la tracciabilità di regole e parametri. Rifiutare nodi sconosciuti, tipi incompatibili, input mancanti e risultati non definiti.
- **Verifica proposta:** test sintetici per ogni operatore, espressioni annidate e condizionali, scaglioni e confini, errori numerici e arrotondamenti, compatibilità con il calcolo attuale, riproducibilità e tracciabilità. Nessun uso reale prima di revisione professionale.

**Esempio puramente illustrativo:** un importo fittizio è calcolato moltiplicando un'aliquota per la quota di base sopra una soglia, limitata da un massimale. L'AST compone sottrazione, massimo con zero, minimo con massimale e moltiplicazione. La sintassi definitiva e le semantiche degli operatori restano da definire; non è una formula normativa.

## AP-002 — Orchestrazione delle regole mediante dipendenze esplicite

- **Data:** 2026-12-22
- **Stato:** Proposta, da revisionare
- **Contesto:** il motore attuale valuta una regola per chiamata; un cedolino richiede risultati intermedi e molte regole correlate.
- **Proposta:** separare l'orchestratore dall'interprete AP-001. L'orchestratore seleziona le regole applicabili, con dipendenze esplicite tra risultati e ingressi, costruisce un grafo orientato aciclico e determina un ordine di valutazione deterministico. Passa i risultati intermedi alle regole successive e conserva la traccia dell'intero calcolo. Separare dipendenze computazionali da precedenza normativa, conflitti, deroghe e scelta delle versioni.
- **Esempio illustrativo:** componenti retributive → imponibili → contributi e trattenute → riepilogo. La sequenza concreta dipenderà dalle regole e dalle fonti validate.
- **Alternative:** una sequenza fissa programmata in Python (semplice ma rigida); un motore di inferenza generalista (da valutare se emergono esigenze non coperte dal grafo).
- **Conseguenze:** necessità di identificativi stabili degli ingressi e risultati, versionamento, rilevazione di dipendenze mancanti o cicli, trattamento esplicito di conflitti e deroghe senza scelte arbitrarie. Eventuali dipendenze circolari reali richiederanno una proposta separata. Il grafo non determina da solo quale norma prevale.
- **Verifica proposta:** ordinamento indipendente dall'ordine dei file, catene e rami, risultati intermedi condivisi, cicli, dipendenze mancanti e ambiguità, riproducibilità a parità di dati e versioni e tracciabilità completa.

## AP-003 — Portale funzionale delle regole e simulatore

- **Data:** 2026-12-22
- **Stato:** Proposta; separazione dei portali e inserimento in roadmap concordati con Daniele; disegno tecnico da revisionare.
- **Contesto:** il portale di avanzamento esistente serve a monitorare roadmap, decisioni, copertura e test. Non deve diventare l'interfaccia operativa per esplorare e applicare le regole.
- **Proposta:** realizzare in futuro un portale dedicato, distinto dal portale di avanzamento, che consenta a consulenti del lavoro e sviluppatori di navigare le regole, ricercarle, consultarne condizioni, fonti, versioni, decorrenza e conoscenza, e seguire i collegamenti a parametri e regole dipendenti. Offrire viste funzionale in italiano, matematica, grafica (albero delle espressioni/dipendenze) e tecnica (JSON originale), generate a partire dagli stessi artefatti versionati.
- **Simulatore:** inserimento di fatti e date di validità/conoscenza in scenari sintetici, esecuzione di una regola o di un insieme tramite il medesimo motore deterministico (senza duplicare la logica nel frontend), esposizione delle regole applicate, dei dati utilizzati, delle versioni dei parametri, dei passaggi intermedi, degli errori e del risultato. Il simulatore non è un cedolino reale né certifica conformità normativa.
- **Alternative:** ampliare il portale di monitoraggio esistente (escluso per preservarne semplicità e scopo); duplicare formule e spiegazioni in un frontend separato (da evitare perché può divergere dal motore).
- **Conseguenze:** il portale di avanzamento resta leggero; il nuovo portale è un deliverable autonomo nella roadmap. Lo sviluppo dell'interfaccia dedicata è deliberatamente posticipato: prima consolidare il linguaggio, il backend e i contratti di integrazione, con test e tracce riproducibili; iniziare il frontend soltanto quando il backend è sufficientemente stabile. L'architettura di distribuzione e le interfacce restano da definire; solo dati sintetici e nessuna interpretazione automatica della legge presentata come validata.
- **Verifica proposta:** confronto delle viste con gli artefatti originali; navigazione tra versioni, fonti e riferimenti; parità esatta dei risultati con il motore; esposizione di input, date e traccia del calcolo; gestione leggibile di regole non applicabili o riferimenti ambigui; verifica di comprensibilità con consulenti del lavoro.

## Sequenza di lavoro proposta

1. Definire e validare la semantica della prima versione dell'AST, conservando compatibilità e comportamento fail-closed.
2. Implementare e collaudare un insieme minimo di operatori con casi sintetici.
3. Prototipare il grafo di dipendenze su poche regole sintetiche.
4. Definire selezione normativa, conflitti e deroghe con revisione professionale prima di estendere il perimetro.
5. Presentare nel portale di avanzamento stato, prove e limiti di ogni proposta, senza ampliarne lo scopo.
6. Consolidare il backend: stabilizzare contratti di integrazione, rappresentazione e tracciabilità delle regole e dei risultati, packaging e test di regressione.
7. Solo dopo tale consolidamento, pianificare e sviluppare il portale funzionale separato (AP-003).
