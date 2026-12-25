# DJUNGO SHEET BUILDER — MANUALE TECNICO

> Punto di ingresso ufficiale: [HANDOVER.md](../HANDOVER.md).
> Per conoscere lo stato corrente, i test conclusi e il prossimo intervento, consultare sempre HANDOVER.md.

## Stato corrente — 25/12/2026: F56.M5.5 REV03

Baseline funzionale Personal approvata dal proprietario. Sorgente effettivo da riconciliare prima del rilascio, senza credenziali e dati. Builder centrale separato; checkpoint dei documenti, non deploy Personal. Il backend resta Google Apps Script in entrambe le modalità; esclusa sostituzione con Sheets API/OAuth.

### Onboarding, utility e riconnessione

Il modello GAS e manifest sono in `google/onboarding/`; health riporta F56.M5.2-REV04 anche con evoluzioni del modello. Verificare hash e deployment /exec separatamente. Il menu include normalizzazione, collegamento, verifica e utility indipendente menu da valori unici. Normalizzazione con backup del documento in Drive se mutato; utility facoltativa con anteprima/conferma senza alterare le intestazioni. Acquisizione nativa, confronto schema e revisione locale conservano le proprietà tecniche del foglio. Riconnessione usa la chiave e l'identità di sorgente verificate (`personal_recovery.py`); non ricrea l'app. Bozze (`personal_draft.py`, wizard) distinte da app registrate, scelta esplicita tra ripresa/nuova configurazione. Le credenziali non sono parte della documentazione.

### Viste, interrogazione e catalogo

`personal_saved_views.py` valida nome, colonne e larghezze, filtri (uguaglianza/contiene, enum coerenti), protezione e default. I metadati persistono per app. `personal_saved_views.js` gestisce selezione, ordinamento colonne, anteprima dei filtri in modifica, salvataggio/annullamento. I filtri sono AND; la query remota opera prima della paginazione. `personal_catalog.py` genera il catalogo raggruppato, `personal_catalog_search.js` ricerca e visibilità dinamiche. Cambio schema e sessione vanno validati lato server; non applicare query arbitrarie direttamente come SQL o codice.

### Area riservata

`personal_view_access.py` usa hash password PBKDF2-HMAC-SHA256 (600000 iterazioni) con salt, codice di recupero distinto verificato tramite digest; sessione locale con scadenza 30 minuti. Definizioni private non elencate quando l'area è chiusa. Reset distruttivo con conferma testuale e doppia conferma rimuove le viste riservate; non modifica i record. La riservatezza è per le definizioni delle viste: non restringe i dati Google o la vista completa. Non confondere stato globale sblocco/chiusura e attributo private della singola vista. Non esportare hash, codici, cookie o dati delle configurazioni.

### Pubblicazioni interattive e iframe

`personal_publications.py`: listener separato su 127.0.0.1, porta dinamica, token casuale, verifica della registrazione e scope SHA-256 su definizione, metadati e sorgente; revoca, stato stale e privacy ricontrollati anche dopo la richiesta dati. GET/HEAD in sola lettura; non espone API amministrative. `/present/<slug>/<token>` rifiuta l'incorporazione, `/embed/<slug>/<token>` usa un'altra capability attivabile solo esplicitamente. Gli endpoint amministrativi del catalogo verificano sessione, origine e conferma.

`personal_publications_ui.js`: filtri f0, f1... e sort sono indici delle sole colonne esposte; server li traduce in intestazioni, compone con i filtri obbligatori e invoca GAS con sortField/sortDir prima della paginazione. Debounce 550 ms, AbortController e contatore di generazione limitano richieste e risposte obsolete. In caso di errore non presentare dati vecchi come risultati nuovi. Le risposte HTML sono no-store, nonce CSP per script e referrer-policy no-referrer. `personal_embedding_ui.js`: Ctrl+D/Ctrl+Alt+D e Esc; origine esatta HTTPS oppure HTTP loopback, senza percorso; CSP frame-ancestors limitata all'origine configurata. Cambio origine genera nuovo token; disattivazione revoca solo embedded. Il codice non autorizza ogni sito né crea un servizio Internet pubblico. Token URL = capability; CSP disciplina framing, non accesso diretto. Google Sites ha bloccato loopback nel collaudo reale; validare HTTPS Cloud e antenati intermedi senza abbassare protezioni.

### Distribuzione, test e perimetro futuro

133 test Python e 13 script Node PASS sulla copia ricostruita del 25/12 (GAS/DOM simulati). Test browser embedded automatico non disponibile. La versione installata e le singole versioni GAS remote richiedono verifica reale. Il manuale utente separato descrive soltanto i flussi disponibili e limiti. Per la prossima fase: staging Hetzner separato, parità funzionale, isolamento tenant, migrazione esplicita, sandbox demo temporanea; PWA Cloud e pacchetti Personal Windows/Linux/Android (Apple esclusa). Android richiede runtime/connettore compatibile, una PWA non porta automaticamente il processo Python locale. Riduzione/minificazione/offuscamento del GAS, non garanzia di segretezza all'editor/proprietario. Non sincronizzare runtime e credenziali nello staging Builder durante questo checkpoint documentale.

## Stato storico — 22/12/2026: F56.M5.3 REV02 / creazione e aggiornamento nativi

Personal M5 resta un'applicazione locale autonoma. Il Builder centrale mantiene il proprio ciclo Ubuntu → GitHub → Hetzner staging (ultimo checkpoint verificato dal proprietario `9cf0fc5`). La trisincronia corrente aggiorna i tre documenti e la correzione Review condivisa; non installa il runtime Personal su Hetzner. Consultare HANDOVER per evidenze e stato.

### Contratto nativo GAS

- `health`: versione backend e setup; `source`: spreadsheetId, spreadsheetName, sheetId, sheetName, headers. `schema`: stessa identità più fields, con header, type, options e metadati formula quando disponibili. Autenticazione via chiave applicativa; nessuna chiave nei documenti.
- La preparazione normalizza ID statici positivi univoci e convalide uniformi; in caso di ID commerciale non convertibile l'utente rinomina la colonna. Rilevamento/conversione di convalide da intervallo con conferma esplicita. Il tipo tecnico int, string, date, enum o computed proviene dai metadati, non da convenzioni per nomi di colonne (salvo ID tecnico). I decimali e i valori misti sono string per evitare coercizioni indesiderate. Limiti e regole non equivalgono a supporto di ogni formula possibile.
- Il wizard M5 distribuisce un modello GAS con manifest, non pubblica automaticamente il progetto. Proprietario e deployment app web sono indipendenti; l'editor è autorevole. Il modello REV04 permette creazione nativa e risoluzione di menu da intervallo in sola lettura. L'utility REV01 menu da valori univoci è separata e non ancora incorporata nel modello: riconciliare la copia effettiva con l'editor prima di pubblicare una nuova release.

### Registrazione, revisione e preferenze

- `personal_catalog.py`: registrazione locale per identità verificata, separazione delle credenziali, listener indipendente e adattamento di schema nativo a Builder State. Il ticket di creazione è invalidato da variazioni dei metadati. `personal_draft.py`: bozza locale recuperabile; nessun XLSX necessario per le app native.
- `personal_schema_update.py`: confronto schema attivo e schema GAS, riconciliazione dei campi, verifica di identità/header e ID. Nuove colonne e modifiche tecniche/enum sono ammesse; rimozioni e riordini bloccati. Le preferenze di presentazione compatibili si conservano per nome; le proprietà tecniche vengono dalla sorgente. I colori sono conservati per le opzioni ancora presenti.
- `POST /personal/schema/inspect` (sola lettura) e `POST /personal/schema/activate` (scrittura locale): verifica origin/sessione, conferma e fingerprint SHA-256 su configurazione corrente, sorgente e metadati; all'attivazione il server ricalcola la proposta sotto RLock. Se cambia la revisione, rifiuta. Il lock protegge lo stato locale, non impedisce modifiche concorrenti esterne di Google Sheets. Nessuna scrittura GAS in fase di aggiornamento.
- `/personal/source` REV02: confronta sia intestazioni sia metadati nativi; espone `native_structure_status` (current/changed/blocked/unavailable). Uno stato unavailable non è una conferma di allineamento. La Home mostra il comando solo quando c'è una differenza applicabile, oppure dettaglio/riprova quando appropriato. Nessun controllo duplicato; il Builder Online resta separato, in fondo alla Home.
- Le applicazioni impiantate via XLSX mantengono il proprio import legacy. Il nuovo flusso non richiede una nuova chiave, un nuovo deployment o una ricreazione dell'applicazione.

### Dato immutabile e presentazione indipendente

`computed` e `locked` descrivono il campo dal punto di vista tecnico e impediscono di renderlo scrivibile. `displayType` è una preferenza del Viewer (text/link/image/geo). Il Review disabilita la scelta solo nel caso tecnico protetto `locked && computed && type === "int"`, coerente con il generatore e la persistenza esistenti. Un campo calcolato di tipo computed può quindi essere mostrato su mappa senza comparire nel modulo di inserimento. Nessun hardcoding sul campo Posizione. Il parser geografico richiede un valore in formato supportato: la mappa effettiva resta da verificare su record reali.

### Collaudo e distribuzione

115 test Python e 9 script Node eseguiti sulla copia di riferimento Personal (22/12/2026), tutti PASS. Il nuovo test Review centrale esercita rendering e binding DOM simulati, non sostituisce il test browser dello staging. Collaudo positivo dell'utente sul flusso M5.3 REV02; non significa verifica esaustiva delle scritture CRUD o equivalenza GAS editor/deployment. Archiviare i sorgenti effettivi Personal senza profili/token, registri operativi o dati; verificare checksum. Per il Builder usare checkpoint/publish esistenti con file autorizzati e staging; non modificare produzione o GAS centrale.

## Stato storico — 20/12/2026: integrazione F56.M4 / Builder Online

Il Builder centrale resta sulla linea F61/F62; il raccordo Online è tracciato nei commit `c3de50e`, `9c7ff04`, `efc4f31`. La ricognizione del proprietario mostra quest'ultimo come HEAD locale e riferimento origin; Hetzner risultava allo stesso commit con servizio attivo nell'ultima verifica riportata. Il checkpoint 3+3 dei documenti è in corso. Consultare [HANDOVER](../HANDOVER.md) per evidenze e priorità.

Djungo Personal è un runtime separato; candidato F56.M4.3A REV06. Non confondere la condivisione di una parte dei generatori con l'identità delle release. Il progetto Personal locale non dispone ancora di repository Git. Le verifiche sul sorgente di riferimento e la prova grafica dell'utente non sostituiscono il collaudo di un pacchetto riproducibile.

### Architettura e contratto Personal

```text
Icona desktop / launcher -> server locale 127.0.0.1 -> frontend Personal
                                  |
                                  | HTTPS POST / JSON + token del proprietario
                                  v
                         GAS Web App /exec -> Google Sheet privato

Home Personal -> finestra Chrome dedicata -> Builder Online (Hetzner)
               <- ritorno gestito locale <-
```

Componenti Personal di riferimento: `personal_launcher.py`, `runtime.py`, `personal_runtime.py`, `gas_connector.py`, `personal_config.py`, `personal_preferences.py`, `personal_import.py`, `personal_import.html`, `personal_recent.py`, `personal_online.py`, `personal_browser.py`, `install_personal_shortcut.py`. Il codice comune del Builder è riusato nel runtime locale; il suo allineamento deve essere attestato file per file prima di aggiornare il riferimento di versione.

Il GAS Personal usa le Script Properties ACCESS_TOKEN, SPREADSHEET_ID, SHEET_NAME. Le operazioni supportate nella baseline di riferimento sono health, source, view, getById, insert, update, delete. GET di servizio dati non supportato; il token non deve essere trasmesso in URL o reso pubblico. La modalità source, autenticata e in sola lettura, restituisce spreadsheetId, spreadsheetName, sheetId, sheetName e headers. Un sheetId pari a zero è valido. Il nome o le intestazioni non sono un identificativo sufficiente. Il manifest Personal di riferimento usa lo scope spreadsheets ed esecuzione come proprietario; l'accesso applicativo dipende dal token, non dalla condivisione pubblica del foglio.

Se source restituisce MODE_NOT_ALLOWED, verificare sia codice nell'editor sia versione del deployment pubblicato e corrispondenza dell'endpoint del client. Un test interno doPost e una lettura via view non attestano che il deployment esponga source. Non rigenerare il token e non creare deployment inutili per diagnosticare un errore dello schema locale.

**Perimetro della riservatezza:** il requisito di condivisione pubblica del foglio descritto nel paragrafo 2.1 riguarda il percorso di esportazione via URL del Builder. Non è un requisito di Personal: l'utente può esportare manualmente un XLSX dal proprio foglio e utilizzare il backend autenticato. Il badge Personal/Privata descrive la modalità; non è garanzia assoluta di sicurezza, e il Builder Online non è password-protetto da questa implementazione.

### Evoluzione dello schema e persistenza

Nel Personal, il file schema.json è la base, non necessariamente lo schema attivo. `personal_preferences.py` conserva la configurazione per app/deployment/profilo locale; la chiave file deriva dall'endpoint e dallo schema base, non dal token. All'evoluzione, conserva la configurazione precedente e le preferenze compatibili. Il nuovo schema non è attivato dalla semplice lettura live di colonne.

`personal_import.py`: analisi XLSX, confronto additivo con lo schema corrente, verifica intestazioni e scheda, verifica degli identificativi della sorgente (quando già vincolati) e ID come prima colonna. Il fingerprint comprende hash del file, scheda scelta, configurazione corrente e metadati sorgente; l'attivazione ricalcola il piano e richiede il fingerprint corrispondente. Provenienza dell'XLSX attestata dall'utente, non garantita dall'hash o da intestazioni identiche. Il processo modifica la configurazione locale, non i record Google. Rimozioni, riordini e modifiche tecniche incompatibili non rientrano nell'attivazione additiva della M4.

`personal_recent.py`: la scelta nativa Zenity valida il file e ricorda il percorso nel profilo locale; ricarica legge i byte attuali, non una copia precedente. La scelta browser e il drag/drop non espongono il percorso originale al runtime: non inventare un percorso né sovrascrivere quello ricordato. Una sola barra XLSX, controllo estensione/dimensioni, rifiuto di drop multiplo e prevenzione della navigazione accidentale sono il riferimento REV06.

### Ciclo di vita della finestra Online e modifiche non salvate

`personal_online.py` avvia con subprocess.Popen un processo browser dedicato, in modalità app, con profilo temporaneo isolato. Non riusa né deve terminare le normali finestre Chrome. La capability di ritorno monouso è un nonce distinto dal token GAS, inviato nel fragment, conservato nel profilo dedicato e destinato all'endpoint locale di ritorno. Non inviare le credenziali Personal a Hetzner. Alla fine del processo, un watcher richiede il ripristino della Home tramite funzioni X11 e ripulisce il profilo; il focus è best effort. Il normale passaggio Alt+Tab non deve essere interpretato come uscita.

Le pagine ospitate docs/generate.html e docs/review.html espongono l'indicatore Online e, quando avviate da Personal, il collegamento di ritorno. La Home non richiede salvataggi; la review confronta JSON.stringify(builderState) con reviewBaseline e chiede conferma solo quando rileva modifiche pendenti. Il valore di baseline deve rappresentare lo stato caricato/salvato; confrontare riferimenti di oggetti JavaScript non sarebbe sufficiente. Il test hosted verifica il comportamento delle pagine ospitate, non tutte le pagine generate.

Personal REV05 corregge il dirty-state del CRUD, distinguendo dati ancora da salvare, operazioni riuscite e fallite; un UPDATE riuscito non deve produrre un falso avviso di uscita. Gli errori di socket dovuti a disconnessione mentre si invia una risposta sono gestiti senza ritentare automaticamente una scrittura. Verifiche effettive di chiusura, focus, accessibilità e regressioni IT/EN da completare. La patch corrispondente al generatore centrale non risulta nei commit acquisiti del Builder: verificarne lo stato separatamente.

### Distribuzione e onboarding

Il Builder continua a seguire Ubuntu -> GitHub -> Hetzner staging e l'aggiornamento dei tre documenti. Personal non viene installato su Hetzner con questo deploy. Prevedere un checkpoint sorgenti Personal senza segreti, test, checksum e successiva gestione versione/pacchetto dedicati; il percorso attuale via patch non è ancora una release riproducibile.

M5 (non implementata nel client): dal desktop l'utente deve poter creare una nuova applicazione, copiare GAS e manifest forniti dall'app, preparare ID statici, verificare/normalizzare convalide, inizializzare una chiave e pubblicare un endpoint, verificare e aprire l'app. I soli due valori da trasferire nel collegamento manuale sono chiave e URL /exec; l'ID del Google Sheet va rilevato dal Setup. Il convertitore storico non è stato acquisito e va valutato prima dell'integrazione; il pilot usa già convalide da intervallo. Il GAS M5 REV01 sperimentale non è un deployment collaudato. Il wizard deve essere guidato e tradotto; nessun Bash richiesto all'utente finale.

## Stato storico — 12/12/2026

Baseline funzionale: `425c7d324950819809a6f78cfa1e78f524c7dd7c` (12/12/2026, data di verifica). Ubuntu, GitHub e Hetzner allineati per i sorgenti versionati; servizio active, HTTP 200. Test cumulativi F61/F62: 21/21 (0,663 s); collaudo F62 dichiarato dall'utente: 7/7. F61 accettata con residui sul ridimensionamento delle colonne.

SHA256 `google/DjungoBackend.gs`: `983d1eeeb8e47b039ea4c183dfc894e208924be3d88403b8a3e1850ab63c0d88` verificato su Ubuntu e Hetzner; coincide con il riferimento dell'11/12/2026. Editor GAS autorevole, non ricontrollato direttamente il 12/12; equivalenza editor/deployment non attestata ex novo. Nessuna modifica GAS F61/F62.

Restano escluse le modifiche locali a `codice.gs`, registri, HTML generati, output e file non tracciati. Non usare reset/clean o git add indiscriminati.

Per le istruzioni operative: [Guida utente](DJUNGO_USER_GUIDE.md). I capitoli datati conservano le evidenze storiche; lo stato corrente e le priorità sono in HANDOVER.md.

## 1. Scopo

Djungo Sheet Builder genera applicazioni web a partire da dati e schemi di Google Sheets.

Il progetto integra Python/Flask, generatori HTML/JavaScript, Tabulator e Google Apps Script.

## 2. Architettura

### Ambiente locale
- Repository: ~/Scrivania/sheet-builder
- Branch di sviluppo: level-b-persistent-backend
- Server applicativo: Flask
- Generatori: generators/builder_generators.py

### Staging Hetzner
- Host: 65.21.176.227
- Directory: /opt/sheets.builder
- Dominio: https://builder.sgbh.org
- Reverse proxy: Nginx
- Server WSGI: Gunicorn su 127.0.0.1:8000
- Servizio systemd: sheets-builder

La produzione è separata e non deve essere modificata durante lo sviluppo.

### 2.1 Accessibilità dei Google Sheets sorgente e API esterne

Djungo privilegia gli endpoint nativi di esportazione di Google Sheets
senza dipendere dalle Google Drive API o Google Sheets API con OAuth.

**Requisito operativo del percorso Builder via URL (non Personal né XLSX locale):** il documento sorgente deve essere condiviso
con l'impostazione "Chiunque abbia il link — Visualizzatore",
con esportazione consentita.

**Avvertenza sulla riservatezza:** chiunque ottenga il collegamento
può accedere ai contenuti del documento. La mancata indicizzazione
nei motori di ricerca non costituisce una protezione.
Non utilizzare questa modalità per informazioni riservate o dati
personali che richiedono accesso controllato.

L'autorizzazione necessaria a Google Apps Script per il backend
CRUD persistente è prevista e rimane distinta dall'importazione
dei dati sorgente.

L'importazione XLSX senza HTML è disponibile da F59; l'arricchimento HTML resta facoltativo. Consultare F59 per i dettagli.

## 3. Componenti applicativi

### Builder
Acquisisce lo schema e le impostazioni dell'applicazione.

### Generatori
Producono i file HTML e JavaScript del frontend.

### Viewer
Visualizza i record mediante Tabulator e gestisce le interazioni con il pannello di dettaglio.

### Backend persistente Level B
Utilizza Google Apps Script per il motore CRUD condiviso.

I registri principali sono:
- data/apps_registry.json: routing applicazioni e credenziali di accesso al backend.
- data/persistent_apps.json: configurazioni persistenti di Spreadsheet, Sheet e schema.

Per il contratto dettagliato consultare:
[Backend persistente](../google/persistent/README.md).

## 4. Distribuzione

Il sistema storico di trisincronia utilizza publish.sh.

Il flusso previsto è:
Ubuntu locale -> GitHub -> Hetzner staging.

ATTENZIONE: la versione attuale di publish.sh non è approvata per l'esecuzione.
Deve essere adeguata al branch di sviluppo e alla protezione dei dati persistenti.

Non utilizzare generators/rollback_to_commit.sh senza revisione:
contiene operazioni Git potenzialmente distruttive.

## 5. Protezione dei dati

Durante il deploy distinguere:
- codice sorgente versionato;
- configurazioni operative;
- dati persistenti;
- sessioni runtime;
- backup.

Non includere password, token o API key nella documentazione.

## 6. Verifiche

Distinguere sempre:
- controlli statici del codice;
- verifiche HTTP;
- test funzionali nel browser;
- verifiche di persistenza.

Le evidenze dei test e i relativi commit sono registrati in HANDOVER.md.

## 7. Documentazione tecnica automatica

Lo script tools/project_state_dump.py genera PROJECT_STATE_DUMP.md.

ATTENZIONE: il generatore attuale non applica filtri sufficienti
per impedire l'inclusione di informazioni riservate.

Non rigenerare o pubblicare il dump senza una revisione preventiva.

## 8. Gestione delle modifiche

Ogni capitolo di sviluppo deve concludersi con:
1. Modifica del codice.
2. Verifiche pertinenti.
3. Registrazione delle decisioni e delle evidenze.
4. Aggiornamento di HANDOVER.md.
5. Aggiornamento del manuale se cambia l'architettura o una procedura.

## 9. Riferimenti

- [Handover operativo](../HANDOVER.md)
- [README generale](../README.md)
- [Backend persistente](../google/persistent/README.md)
- [Inventario tecnico](../PROJECT_STATE_DUMP.md)

## B34-01 — Ordinamento configurabile delle colonne

Nel Builder, la pagina `docs/review.html` consente di scegliere il criterio
Sorting per ciascun campo: `auto`, `string`, `number`, `date_it`, `datetime_it`.

La proprietà `sortType` è associata al campo nella configurazione del Builder.
Il generatore `generators/builder_generators.py` la acquisisce attraverso
`FieldDef.sort_type` e produce la configurazione JavaScript
`COLUMN_SORT_CONFIG` nel Viewer.

Il Viewer utilizza Tabulator e la funzione `getColumnSorter()` per scegliere
il comparatore. Il confronto delle intestazioni è case-insensitive, per
gestire differenze come `ID` e `id`.

Collaudo locale del 21/10/2026: verificato l'ordinamento numerico della
colonna ID nel Viewer reale, con valori a una e due cifre. Osservato il
mantenimento della selezione Sorting dopo la rigenerazione.

Limiti del collaudo: non ancora verificati sistematicamente tutti i tipi
Sorting e le intestazioni che differiscono per accenti o altri caratteri.
La verifica sul server Hetzner staging è ancora da eseguire.

Il deploy deve preservare `codice.gs`, `data/apps_registry.json` e gli
altri dati operativi esistenti. Non utilizzare `git reset --hard`.
Non intervenire sul server di produzione.


## Aggiornamento tecnico B34-01 — 21/10/2026

Commit d940c03 distribuito su Hetzner staging.

Il Viewer generato include HEADER_ALIASES e resolveFieldKey():
la risoluzione dinamica originalHeader → name viene utilizzata
per visibilità, etichette e configurazione dell'ordinamento.
La soluzione non dipende dai nomi specifici delle colonne SWOT.

Collaudo staging: caricamento di 12 record e ordinamento numerico ID
corretto, inclusi i valori a due cifre.

I precedenti riferimenti al deploy staging ancora da effettuare
sono superati da questo aggiornamento.

Restano aperti i test specifici dei comparatori date_it e datetime_it.
Il problema intermittente HTTP 404 di Apps Script non può considerarsi
definitivamente risolto sulla base di un solo collaudo positivo.

## B34 — Riconoscimento automatico delle immagini (27/10/2026)

Il modulo generators/builder_generators.py è stato aggiornato
per gestire automaticamente le anteprime delle immagini
associate a URL nei campi applicativi.

Le funzionalità introdotte comprendono:
- visualizzazione automatica delle immagini nel CRUD;
- generazione delle miniature nel Viewer;
- compatibilità con la configurazione di visualizzazione esistente.

Il generatore è stato verificato funzionalmente in locale.
La versione presente su Hetzner staging è identica a quella
locale, come confermato dal confronto SHA-256.

Il collaudo completo delle miniature nel Viewer pubblicato
rimane da completare.

## Trisincronia e distribuzione sicura — aggiornamento 30/10/2026

### Architettura e fonti autorevoli

Ubuntu locale è la fonte autorevole per codice Python,
HTML sorgente e documentazione.

Flusso: Ubuntu → GitHub → Hetzner staging.

Branch: level-b-persistent-backend.
Directory staging: /opt/sheets.builder.
Servizio: sheets-builder.
URL: https://builder.sgbh.org.

Il progetto Google Apps Script remoto costituisce
un'eccezione: i file GAS non vengono distribuiti
automaticamente.

### Pubblicazione controllata

Lo script publish.sh supporta:

- ./publish.sh --dry-run
- ./publish.sh --staging

La prima modalità esegue il preflight senza deployment.
La seconda, dopo i controlli, aggiorna staging mediante
merge fast-forward, riavvia il servizio se necessario
e verifica la disponibilità dell'applicazione.

Lo script richiede che il commit locale sia già
presente su GitHub: non esegue commit o push.

Commit comune collaudato: bae6a22.
Il deployment effettivo del 30/10/2026 ha aggiornato
soltanto publish.sh.
Verificati servizio attivo ed endpoint /generate.html
con risposta HTTP 200. Durante il deployment di bae6a22
è stato osservato un HTTP 502 transitorio dopo il riavvio;
la verifica successiva ha restituito HTTP 200.
È stata predisposta localmente una verifica HTTP
con tentativi ripetuti, ancora da distribuire.

Restano da collaudare i diversi casi di conflitto,
la gestione delle migrazioni e i test funzionali completi.

### Protezione dei dati

Non sovrascrivere:
- codice.gs e altri file GAS;
- data/apps_registry.json;
- data/persistent_apps.json;
- data/persistent_backend.json;
- docs/index.html;
- docs/viewer.html;
- output/;
- output_project/;
- workdir/.

Alcuni file operativi risultano già tracciati da Git.
Pertanto .gitignore non costituisce una protezione
sufficiente.

Non utilizzare git add . né git reset --hard.

### Processo di checkpoint

Il processo concordato è:

Implementazione → sintesi tecnica → verifica →
integrazione documentale → checkpoint → trisincronia.

La sintesi viene preparata durante la sessione
di sviluppo e verificata prima della pubblicazione.

checkpoint.sh è operativo nelle modalità --dry-run
e --run. Classifica i file, seleziona soltanto sorgenti
e documentazione autorizzati, controlla l'area di staging
Git, richiede conferma, crea il commit, esegue il push
e richiama publish.sh per la distribuzione.

Il commit bae6a22 ha introdotto il checkpoint.
Il collaudo in anteprima ha confermato la corretta
esclusione dei dati persistenti e degli output generati.

Le modifiche successive per il recupero di push e
deployment interrotti sono ancora in fase di collaudo.
Il recupero deve verificare i singoli commit e rifiutare
merge e percorsi non autorizzati.

La produzione Hetzner rimane esclusa.
La promozione staging → produzione richiederà una
procedura separata, con backup e approvazione.

## Ricerca sperimentale Google Sheets - 05/11/2026

### Obiettivo

Automatizzare il recupero dei metadati delle schede Google Sheets accessibili pubblicamente, senza OAuth e senza esportazioni manuali.

### Principio di manutenzione

Conservare nella documentazione tutto il codice Python consolidato durante gli esperimenti, insieme a:

- Selettori HTML ed endpoint utilizzati.
- Risultati delle verifiche.
- Limiti conosciuti.
- Data dell'ultima verifica.
- Test di regressione e metodi alternativi.

La struttura HTML di Google Sheets non costituisce un'API stabile. Google potrebbe modificarla in futuro.

### GS-01 - Recupero dei nomi delle schede

Codice verificato:

```python
import requests
from bs4 import BeautifulSoup

url = "https://docs.google.com/spreadsheets/d/1W9GWokNp6PSsPNCU35lMx2AAVeFvBqirw22ABT7_cUU/edit?gid=843771997"

response = requests.get(url, timeout=20)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

sheet_names = [
    element.get_text(" ", strip=True)
    for element in soup.select(".docs-sheet-tab-caption")
]

for name in sheet_names:
    print(name)
```

Risultato: individuati correttamente 11 nomi di schede.

Dipendenza HTML: classe CSS `.docs-sheet-tab-caption`.

### GS-02 - Ricerca degli identificativi gid

Codice verificato:

```python
import requests
import re

url = "https://docs.google.com/spreadsheets/d/1W9GWokNp6PSsPNCU35lMx2AAVeFvBqirw22ABT7_cUU/edit?gid=843771997"

html = requests.get(url, timeout=20).text

gids = sorted(set(
    re.findall(r'id="(\d+)-grid-container"', html)
))

print(gids)
```

Risultato: identificato soltanto il gid della scheda attiva, 843771997.

La mappatura completa tra nomi delle schede e relativi gid non è ancora disponibile.

### Prossime attività

1. Individuare tutti i gid e associarli ai nomi.
2. Esaminare i metadati JavaScript incorporati nella pagina.
3. Verificare il recupero automatico delle formattazioni.
4. Integrare il metodo nel backend Djungo.
5. Introdurre test di regressione e fallback.

Stato: ricerca sperimentale, nessuna modifica al codice applicativo.

## CHECKPOINT GS-125 — 16/11/2026

### Importazione Google Sheets

La sorgente può essere acquisita tramite URL pubblico di Google
Sheets e gli endpoint nativi di esportazione, senza OAuth.
Il codice interessato comprende `server.py`,
`generators/google_sheet_source.py` e `docs/generate.html`.
La precedente ricerca GS-01/GS-02 rimane documentazione storica.

### Backend persistente e Viewer

Il backend GAS condiviso implementa `meta`, `view`, `getById`,
`insert`, `update` e `delete`. Il routing persistente è gestito
dal proxy Flask mediante identificativi di applicazione e foglio.

La paginazione considera i record con ID valido, non le righe
fisiche. La ricerca e l'ordinamento globali sono eseguiti
dal backend prima della selezione della pagina.

Il Viewer Tabulator utilizza la paginazione remota quando
riconosce i metadati restituiti dal backend; il generatore
mantiene la compatibilità con il percorso legacy.

### Tipi di dato e rappresentazione

Google Sheets può interpretare celle formattate `h.mm` come
orari. Il backend utilizza `getValues()` per conservare i
valori tipizzati e `getDisplayValues()` per rappresentare
gli oggetti Date nelle risposte `view` e `getById`.

La ricerca confronta i valori visualizzati; l'ordinamento
utilizza i valori tipizzati. La correzione non modifica
il formato né il tipo originale delle celle.

### Aggiornamento e compatibilità

Nel backend persistente, `djungoUpdate_()` controlla formule
e convalide e ignora le celle ricevute con valori invariati.
Il frontend generato continua a poter inviare il modulo intero.
Il backend GAS legacy generato separatamente mantiene
il proprio contratto di aggiornamento.

Il confronto con il valore visualizzato non equivale a una
conversione tipizzata esplicita: tale funzionalità, se richiesta,
dovrà avere un contratto distinto.

### Collaudi e rilascio

- GAS v15: pubblicato sul deployment persistente esistente.
- GS-101, GS-112, GS-120: test JavaScript con simulazioni.
- GS-105 e GS-115: verifiche reali delle letture.
- GS-110: test CRUD reale.
- GS-122: verifica reale della preservazione della cella.
- Dataset di collaudo: 1571 record prima delle prove CRUD,
  32 pagine con dimensione 50.

La trisincronia Ubuntu → GitHub → Hetzner staging deve ancora
essere completata e verificata. La produzione è esclusa.

### GS-138 — Autorità del backend GAS e snapshot Git (16/11/2026)

La fonte autorevole del backend persistente condiviso è il progetto
Google Apps Script. Il comportamento effettivo dell'endpoint /exec
dipende dalla versione associata al deployment GAS attivo.

Il file google/DjungoBackend.gs è uno snapshot locale versionato
per documentazione, confronto e recupero. La sua presenza su Ubuntu,
GitHub o Hetzner non costituisce pubblicazione su Google Apps Script.

Il deployment Git/Hetzner aggiorna Djungo Builder (Flask, generatori,
interfaccia Builder e documentazione), ma non modifica il deployment
GAS né la sua versione pubblicata.

La corrispondenza esatta tra snapshot locale e versione GAS pubblicata
deve essere verificata separatamente; il collaudo funzionale non
dimostra da solo l'identità dei sorgenti.

Le applicazioni HTML generate e le configurazioni persistenti devono
essere gestite separatamente dai sorgenti universali del Builder.

## GS-178 — Filtraggio remoto universale Tabulator (17/11/2026)

### Architettura
Il Viewer utilizza Tabulator 6.4.0 con `paginationMode: "remote"`,
`sortMode: "remote"` e `filterMode: "remote"`.

Ogni colonna deriva dalle intestazioni effettive del foglio e presenta
`headerFilter: "input"`. Non esistono nomi di colonne codificati per
uno specifico database.

Il callback `ajaxRequestFunc` acquisisce i filtri da `params.filter`,
in alternativa `params.filters` o `DATA_TABLE.getFilters(true)`,
e li trasmette come `filters: JSON.stringify(filters)`.

Il proxy Flask inoltra i parametri al backend GAS persistente.
Non applica localmente il filtraggio.

### Contratto GAS
`djungoPersistentRequest_(p)` inoltra `p.filters` a
`djungoView_(sheet, limit, page, search, sortField, sortDir, filters)`.

Il parametro `filters` è un array JSON di oggetti contenenti:
- `field`: intestazione reale del foglio;
- `type`: operatore `like` oppure `=`;
- `value`: valore da cercare.

GAS valida la struttura, il limite di 100 filtri, l'esistenza delle
colonne e gli operatori ammessi. I filtri testuali sono confrontati
senza distinzione tra maiuscole e minuscole: `like` ricerca una
sottostringa, `=` richiede uguaglianza.

La ricerca globale verifica tutte le colonne; i filtri specifici
sono combinati tra loro con AND e con l'eventuale ricerca globale.

Il filtraggio avviene sull'intero insieme dei record con ID valido,
prima dell'ordinamento e della paginazione. I confronti testuali
utilizzano i valori visualizzati dal foglio; l'ordinamento conserva
la gestione dei valori grezzi, inclusi numeri e date.

La risposta continua a restituire `totalRows` e `totalPages`
calcolati sui record corrispondenti.

### Versioni e rilascio
- GAS persistente: deployment esistente, versione 16.
- Snapshot sorgenti Git: commit `7468f9e`.
- Hetzner staging: medesimo commit.
- Viewer HTML operativo aggiornato separatamente con GS-175.
- Backup: `/var/backups/djungo/GS175-20261116-221456`.

La pubblicazione Git/Hetzner non aggiorna il deployment GAS
né necessariamente gli HTML operativi già generati. Ogni livello
richiede una procedura di aggiornamento e rollback distinta.

### Layout e collaudo
La toolbar del Viewer utilizza `position: sticky; top: 0`.
L'iframe generato ha altezza di 720 px e Tabulator mantiene
un'altezza di 520 px. Il comportamento sticky nello scorrimento
della pagina esterna resta da verificare separatamente.

I test GS-162, GS-164 e GS-165 hanno verificato rispettivamente
la logica GAS, la generazione universale e il trasporto Flask.
Il collaudo browser dei filtri remoti è stato confermato dopo GS-175.

Le precedenti indicazioni relative a GAS v15 descrivono
checkpoint storici e sono superate da questo rilascio.

## F44-F48E — Internazionalizzazione e navigazione (25/11/2026)

### Architettura i18n

Il motore condiviso si trova in `docs/i18n/i18n.js`.
I dizionari sono `docs/i18n/en.json` e `docs/i18n/it.json`.

Flask espone questi asset tramite `/i18n/<filename>`.

L'inglese è la lingua predefinita, salvo browser italiano.
La scelta esplicita viene conservata nel localStorage
con chiave `DJUNGO_LANGUAGE`.

L'API JavaScript comprende:
- `DjungoI18n.t(key)` per recuperare un testo;
- `DjungoI18n.apply()` per applicare le traduzioni;
- `DjungoI18n.setLanguage(lang)` per cambiare lingua;
- `DjungoI18n.mountSelector(host)` per creare il selettore;
- `DjungoI18n.ready` per attendere i dizionari.

Gli elementi HTML utilizzano attributi `data-i18n`,
`data-i18n-placeholder` e `data-i18n-title`.

Non tradurre dati importati, intestazioni originali,
etichette personalizzate, valori enum o identificatori.

### Generate — F44-F46B

F44 introduce il motore e i dizionari condivisi.
F45 introduce il selettore lingua nella pagina Generate.
F46B collega esplicitamente 69 elementi statici ai dizionari.

Cambio lingua e persistenza sono stati collaudati nel browser.
Resta da completare la traduzione dei messaggi dinamici
JavaScript della pagina Generate.

### Review — F48B-F48C

F48B collega 30 elementi statici a 29 chiavi bilingui.
F48C aggiunge 47 chiavi per menu e messaggi dinamici.

Le traduzioni comprendono ordinamento, rappresentazione,
valori Sì/No, colori, notifiche e pulsanti dinamici.

I valori tecnici delle option restano invariati:
per esempio `auto`, `number`, `image`, `true` e `false`.

Il cambio lingua non deve ricostruire indiscriminatamente
la tabella dei campi né perdere modifiche non salvate.

Il collaudo del cambio lingua durante la modifica
di un'etichetta è stato superato nel browser.

### Navigazione Review — F48D

La Review utilizza una navigazione semplificata:
Home Djungo, Salva modifiche, Esci senza salvare.

Il percorso di importazione manuale conserva
il comando Genera applicazione.

La destinazione dipende dal contesto:
Preview o applicazione persistente.

La logica di uscita prevede una conferma in presenza
di modifiche alla configurazione non salvate.

### Navigazione CRUD/Preview — F48E

La barra Home Djungo è inserita nel template prodotto
da `generators/builder_generators.py`.

Il controllo delle modifiche confronta lo stato
iniziale del modulo con i valori correnti.
La sola selezione di un record non deve
essere considerata una modifica.

La navigazione verso la personalizzazione deve
rispettare lo stesso controllo.

La presenza del collegamento Home è stata verificata
nel browser nell'applicazione persistente `volcano_db`.
Resta da collaudare completamente il comportamento
delle conferme e delle uscite.

### Generazione dinamica delle applicazioni persistenti

La route Flask `/application/<slug>/<filename>`
recupera la configurazione mediante
`get_persistent_builder_state(slug)`.

La converte tramite `builder_state_to_runtime_data()`
e genera la risposta HTML utilizzando
`generate_index_html()` o `generate_viewer_html()`.

La risposta HTTP imposta `Cache-Control: no-store`.

Le applicazioni persistenti ricevono quindi
il template aggiornato al caricamento della pagina,
senza dover sovrascrivere manualmente gli HTML generati.

Il backend Google Apps Script pubblicato rimane
la fonte autorevole del codice GAS eseguito.

### Test residui e distribuzione

Completare il collaudo della navigazione Review
nei diversi percorsi e della protezione dei dati
non salvati nelle applicazioni CRUD.

Completare il multilingua di Preview, CRUD e Viewer.

Le modifiche locali F44-F48E non sono ancora
considerate distribuite su Hetzner staging.
Il rilascio richiede checkpoint Git, push e
deployment controllato sul solo staging.

Non modificare GAS remoto o produzione durante
la presente sincronizzazione.

## F49.3C.3 — GeoJSON / Photon / Leaflet (2026-12-03)

The geographic feature is metadata-driven (`displayType: geo`).
`docs/geo/position.js` distinguishes decimal geographic coordinates from
text addresses. `docs/geo/photon.js` adapts Photon GeoJSON candidates,
converting `[longitude, latitude]` to `{lat, lon}`.
`docs/geo/geocoder.js` handles validation, candidates, absence of results
and errors. `docs/geo/map_ui.js` implements the shared selection/map UI
for CRUD and Viewer. Modules are embedded by
`generators/builder_generators.py` in the generated application HTML.

For valid numeric coordinates, Leaflet opens without a Photon request.
For an address, Photon is requested only on explicit map opening.
Ambiguous candidates remain selectable rather than silently choosing
one; provider errors retain the external OpenStreetMap fallback.
Previewing a position does not rewrite the original Sheet field.

Local validation completed: 7 map UI tests, 8 Photon tests, 10 geocoder
tests; Python syntax and generated CRUD/Viewer HTML checked; GeoTest
CRUD and Viewer browser flows accepted. The existing map appearance and
candidate options are frozen for this release.

Release procedure: retain the original `checkpoint.sh` / `publish.sh`
automated Ubuntu -> GitHub -> Hetzner staging flow. The GAS editor is
authoritative; `google/DjungoBackend.gs` is a manually maintained Git
copy only. No GAS file should be changed by staging deployment.
Persistent data, generated artifacts and production are protected.
F52 Theme Studio is deferred. This note does not certify remote staging.

## F57 — Localizzazione applicazioni generate (IT/EN)

Data: 08/12/2026

La milestone F57 estende il sistema di internazionalizzazione
delle applicazioni generate da Djungo Sheet Builder.

Componenti interessati:
- generators/builder_generators.py
- docs/i18n/it.json
- docs/i18n/en.json

La localizzazione riguarda i testi del modulo CRUD, del Viewer,
della Preview e i relativi messaggi operativi.

La patch mantiene separati i dizionari linguistici e il generatore,
senza introdurre modifiche al protocollo GAS, al routing persistente
o ai dati applicativi.

Verifiche effettuate:
- applicazione della patch F57;
- generazione index.html e viewer.html;
- verifica della sintassi JavaScript;
- test automatici F57 superati.

Il collaudo funzionale nel browser rimane necessario prima
di considerare completata la verifica dell'interfaccia.

## F58 — Evoluzione additiva dello schema persistente
Data: 08/12/2026

F58 introduce il riconoscimento delle modifiche additive
durante la reimportazione di un Google Sheet già registrato.

Sono ammesse:
- aggiunta di valori alle enumerazioni;
- aggiunta di nuove colonne compatibili.

Restano bloccate:
- eliminazione o rinomina di campi;
- riordinamento dei campi preesistenti;
- rimozione o riordinamento dei valori enumerati;
- modifiche incompatibili ai tipi.

Le preferenze precedenti vengono preservate, inclusi
gli stili delle opzioni già esistenti.

L'endpoint ordinario di personalizzazione mantiene
i precedenti controlli strutturali.

File sorgente modificato: server.py.
Backend GAS e registri persistenti non modificati dalla patch.

Verifiche:
- DJUNGO_TEST_F58.py: tutti i test superati;
- py_compile server.py: OK;
- collaudo browser locale: OK;
- persistenza delle personalizzazioni cromatiche: OK.

## F59 — Importazione semplificata e convalide GAS

La pipeline pipeline/build_schema_from_input.py supporta già
l'importazione XLSX in assenza di HTML. L'arricchimento HTML
rimane facoltativo e riguarda principalmente metadati visivi.

L'endpoint /api/parse e la Home sono stati adattati per
consentire l'importazione XLSX-only. L'interfaccia F59.2
introduce la selezione delle schede del workbook e separa
le opzioni avanzate dalla procedura ordinaria.

Le enumerazioni sono vincoli strutturali: non dipendono
dalla presenza di colori o dal file HTML.

Nel backend google/DjungoBackend.gs, la funzione
djungoUpdate_ riconosce VALUE_IN_RANGE e VALUE_IN_LIST.
I valori estranei agli elenchi continuano a essere bloccati.
Restano attive la protezione delle formule e la validazione
preventiva delle modifiche.

La gestione delle applicazioni recenti è non distruttiva:
rimuovere una voce dalla Home non elimina l'applicazione
persistente né i dati del Google Sheet.

La sorgente autorevole GAS rimane l'editor Apps Script.
Il backend operativo è stato aggiornato e l'UPDATE
precedentemente bloccato è stato collaudato.

Il Personal Deployment F56 rimane separato.
Non sincronizzare registri operativi o file generati.

## F60 — Migrazione e revisione strutturale delle applicazioni

Il Builder distingue le modifiche additive compatibili F58
dalle modifiche strutturali che richiedono approvazione F60.

La generazione dell'anteprima utilizza
POST /api/preview/<session_id>/generate.

Quando una revisione strutturale richiede approvazione,
il backend restituisce HTTP 409 con
revision_approval_required e changes.

La UI mostra le differenze e richiede conferma esplicita.
La conferma invia approve_schema_revision=true.

Il backend conserva uno snapshot del registro precedente
in data/schema_revisions/ prima dell'aggiornamento.

I file di implementazione sono:
schema_revision_f60.py, f60_revision_core.py,
server.py e docs/review.html.

Il versionamento riguarda la configurazione Djungo,
non duplica né modifica fisicamente il Google Sheet.

Collaudo locale: 13 test unitari superati.
Collaudo integrato online: esito positivo riportato dal proprietario per la revisione SWOT del 10/12/2026; non equivale a verifica esaustiva di tutte le migrazioni.


## F61 — Usabilità e preferenze dei campi (12/12/2026)

metadati opzionali `inputMode`, `inputRows`, `helpText`, `columnWidth`, `wrapText`. Normalizzazione in `generators/field_preferences_f61.py`; generazione in `generators/builder_generators.py`; integrazione delle preferenze in review, server e core F60. REV02: `_uses_multiline` condiviso fra maschera e visualizzazione; `variableHeight`, pre-wrap e aggiornamento al ridimensionamento. REV03: chiave `DJUNGO_F61_WIDTHS:v2:` + slug codificato, browser-local, condivisa da preview e persistente con stesso slug e origine. Il valore salvato contiene `base` e `width`; si applica solo se la base corrisponde alla configurazione corrente. L'utente ha accettato margini residui sulle larghezze; non dichiarare persistenza perfetta. Nessuna scrittura dei metadati di larghezza su GAS.

## F62 — Navigazione e modalità utente (12/12/2026)

`_f62_navigation_style`, `_f62_navigation_js`, modalità tramite query string `mode=user` e `history.replaceState`. Navigazione relativa tra index.html e viewer.html, conservazione parametri app, remote, limit e modalità utente; niente hardcoding dello slug. Viewer incorporato senza barra di navigazione; shortcut Alt+Shift+D o Ctrl+Shift+D, limitazioni del browser possibili. Etichette IT Gestione dati e Consultazione; mantenimento dei termini tecnici nei sorgenti. Nessuna modifica al backend, alle API CRUD o allo schema. La modalità è presentazionale, non autorizzativa.

Dopo aggiornamenti al generatore rigenerare le applicazioni interessate. I 21 test cumulativi includono controlli strutturali e simulazione JavaScript; non sostituiscono il collaudo reale. La navigazione, la terminologia, la modalità semplificata, lo shortcut, la conservazione della modalità e l'assenza di regressioni F61 sono state accettate dal proprietario.

## Sviluppi pianificati e limiti residui (pianificazione storica al 12/12/2026)

Alla data di questo checkpoint storico, F56 Personal era alla baseline sperimentale M3 REV14: convergenza con F62 da progettare, non considerare le evoluzioni centrali già portate nel runtime personale. Conservare autonomia del proprietario, segreti locali, metadati generici e sorgente GAS autorevole. Verificare allineamento motore, launcher, import, preferenze, revisione schema e test prima del packaging. Residui: errore intermittente di risposta scrittura nel prototipo, avvio/chiusura e gestione segreti da consolidare.

F63 proposta: query visuali e viste salvate, definizioni JSON per applicazione con colonne, filtri e ordinamenti; URL `viewer.html?view=SLUG&mode=user` da implementare. Verificare paginazione remota e applicazione dei filtri all'intero dataset, validazione schema e persistenza delle definizioni. Nessun nuovo motore SQL previsto nella prima fase. F64 aggregazioni, F65 relazioni tra schede, F66 dashboard restano ipotesi future. Altri residui: conflitti multiutente, inserimenti simultanei, autorizzazioni reali, larghezze Viewer.
