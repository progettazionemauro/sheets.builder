# DJUNGO SHEET BUILDER — HANDOVER OPERATIVO

## REGOLA FONDAMENTALE

QUESTO È L'UNICO PUNTO DI INGRESSO DEL PROGETTO.

Prima di riprendere qualsiasi attività su Djungo:
1. Leggere questo documento.
2. Consultare i documenti collegati solo quando necessario.
3. Non ripetere verifiche già documentate, salvo modifiche che ne invalidino i risultati.
4. Al termine di ogni capitolo aggiornare stato, decisioni, test e prossimo passo.

## CHECKPOINT CORRENTE — F56.M5.5 REV03 / PERSONAL — 25/12/2026

**Stato:** chiusura funzionale Personal approvata dal proprietario; consolidamento documentale e versione dei sorgenti da verificare sulla macchina del proprietario. Non è un rilascio commerciale né un deployment Cloud. Riferimento: [Manuale utente Personal](docs/DJUNGO_PERSONAL_USER_GUIDE.md).

### 1. Baseline e perimetro 3+3

- Personal: `~/Scrivania/djungo-test/djungo-f56-m5`, riferimento comune `686e244bb31f634c42a93255a7497e23985c71a9`, patch successive fino a M5.5 REV03. Archiviare i sorgenti effettivi con manifest SHA-256 e confronto rispetto alla copia di riferimento. Non includere profili, sessioni, chiavi, registro app, dati operativi o repository .git; eventuali divergenze vanno riconciliate esplicitamente. I piccoli fixture sintetici del test sono sorgenti di collaudo.
- Builder: `~/Scrivania/sheet-builder`, branch `level-b-persistent-backend`, GitHub `progettazionemauro/sheets.builder`, staging `/opt/sheets.builder` / builder.sgbh.org. Aggiornare README, HANDOVER, MANUALE_TECNICO più il nuovo manuale utente Personal, verificare diff e dry-run del checkpoint esistente. Non attestare HEAD, push, HTTP o staging nuovi prima dell'output effettivo. Non toccare produzione. Non trasferire adesso il runtime Personal su staging.
- GAS rimane il backend deliberatamente canonico per Personal e Cloud; esclusa la sostituzione con Sheets API/OAuth. Editor, modello distribuito e deployment /exec sono distinti; nessun aggiornamento automatico. Il modello di riferimento `google/onboarding/DjungoPersonal.gs` dichiara `F56.M5.2-REV04`, SHA256 `0030c1e2c219ccddaf8f92f0dd28cbaf2df6c065c9923a0dd4f2b8840e632571`; manifest `fcfcaf2fe657dbf886cfc4633492d5f183977f04a4b1f8c8d48b87faa146d5ee`. La revisione dichiarata da health non identifica byte per byte modifiche successive. Il modello ora integra l'utility separata Crea menu a tendina da valori; la copia di ogni utente può differire. Non copiare proprietà script o dati.

### 2. Funzionalità consolidate dopo M5.3

- M5.4 REV01–03: viste salvate per app, colonne selezionabili e riordinabili, larghezze, filtri AND sulle righe, vista predefinita e anteprima dinamica senza salvataggio implicito. Catalogo trasversale raggruppato per app/documento/scheda, apertura, ricerca e rimozione. Il foglio rimane sorgente; viste e preferenze sono locali.
- M5.4 REV04–09: guida onboarding più chiara (manifest, copia in Drive, descrizione deployment, chiave e avviso del browser), utility menu indipendente, ripristino collegamento già esistente, stato struttura senza aggiornamento ciclico, home orientata alla nuova applicazione, scelta esplicita nuova configurazione/bozza, reset credenziali di bozza, guide/formule con collegamento configurabile. Gli aggiornamenti nativi compatibili non richiedono XLSX o deployment.
- M5.4 REV10–15: catalogo con eliminazione vista, password dell'area riservata, indicazione visibilità singola distinta dallo stato della sessione, ricerca dinamica, recupero con codice, reset distruttivo delle sole viste riservate con conferma esplicita, menu visibilità coerente con lo stato effettivo. Password unica locale; sessione fino a 30 minuti. Non è controllo di accesso per record o dati del foglio.
- M5.5 REV01: pubblicazione autonoma in sola lettura tramite listener loopback separato dalle API di amministrazione, token URL di pubblicazione revocabile, scope legato alla vista/configurazione. Non espone token GAS. Modifica o restrizione della vista invalida la pubblicazione.
- M5.5 REV02: filtri dinamici per colonna e ordinamento via GAS prima della paginazione su tutto il perimetro pubblicato, debounce 550 ms, protezione dalle risposte obsolete, filtri del visitatore aggiuntivi rispetto a quelli obbligatori.
- M5.5 REV03: iframe nascosto nel catalogo (Ctrl+D; Ctrl+Alt+D alternativa; Esc chiude). Endpoint embed distinto, capability separata, autorizzazione di una origine esatta per pubblicazione; disattivazione indipendente. Pannello normale invariato. Collegamento locale non stabile dopo riavvio; l'utente ha verificato che Google Sites rifiuta l'accesso da sito pubblico a loopback. Non rimuovere le protezioni del browser. Requisito Cloud: endpoint HTTPS stabile, collaudo degli iframe intermedi di Google Sites e autorizzazioni adeguate. La CSP non è autenticazione dei visitatori.

### 3. Evidenze e decisioni aperte

- Regressione 25/12 sulla copia ricostruita: 133 test Python PASS e 13 script JavaScript PASS; test con GAS simulato e DOM simulato. Non sono test sul PC del proprietario, né audit di sicurezza, né verifica di deploy pubblicati. Il test browser automatico embedded non era eseguibile nell'ambiente; blocco Google Sites su loopback osservato dal proprietario. L'utente ha accettato il comportamento Personal e chiuso la fase funzionale. Conservare separatamente il risultato del collaudo reale e delle verifiche di release.
- Prossimo: checkpoint Personal con sorgenti riproducibili, trisincronia documentale del Builder, poi integrazione su ambiente Hetzner separato con parità completa di funzionalità, gestione multiutente e isolamento, migrazione volontaria Personal → Cloud, demo isolata con CRUD e viste temporanee. Distribuzione Personal Windows/Linux/Android (Apple esclusa), Cloud installabile PWA; packaging Android da progettare. Ridurre, minificare e offuscare GAS senza promettere segretezza al proprietario/editor. Nessun nuovo motore OAuth.
- Conservare un solo patrimonio funzionale, non duplicare motori. Nessun hardcoding per foglio/colonna/progetto. Non includere chiavi, URL capability, codici recupero o dati reali nei documenti, GitHub o staging. Le prove distruttive usano dati sintetici.

## CHECKPOINT STORICO — F56.M5.3 REV02 / PERSONAL NATIVO — 22/12/2026

**Stato:** checkpoint di consolidamento, non rilascio del prodotto finale. L'utente ha giudicato ottimale la REV02 dopo il collaudo grafico. Restano affinamenti e un ciclo CRUD completo su dati di prova. Non modificare la produzione.

### 1. Trisincronia 3+3 e perimetro

- Ultimo allineamento Builder documentato dal proprietario: branch `level-b-persistent-backend`, commit `9cf0fc553acb802021e32046734d28211af6a7d2`; `checkpoint.sh --run` ha riportato GitHub e staging allineati, servizio active e precedente verifica HTTP 200. I tre documenti sincronizzati sono README.md, HANDOVER.md e docs/MANUALE_TECNICO.md.
- Questo checkpoint propone solo i tre documenti e la correzione condivisa di `docs/review.html` con il test `tests/test_djungo_computed_review.js`. Il resto dei generatori e il GAS centrale non vengono modificati. La correzione dirty-state CRUD per il generatore centrale, già aperta nel checkpoint M4, non viene implicitamente distribuita.
- Eseguire `git apply --check`, il test Node, `./checkpoint.sh --dry-run` e, dopo controllo dei file autorizzati, `./checkpoint.sh --run`. Verificare esito e HEAD effettivi Ubuntu/GitHub/Hetzner. Non attestare la nuova sincronizzazione finché non è disponibile l'output.
- Personal è separato dal repository Builder e resta in `~/Scrivania/djungo-test/djungo-f56-m5`; il riferimento iniziale della copia comune è `686e244bb31f634c42a93255a7497e23985c71a9`, con successive patch Personal. Non attribuire a Personal l'HEAD del Builder. Archiviare i sorgenti effettivi sul computer del proprietario, senza profili, dati o segreti, con checksum e test. Nessun deploy Personal su Hetzner.

### 2. Evoluzione Personal M5

- M5.1: nuova applicazione dal launcher desktop, wizard multilingue, GAS/manifest forniti dall'app, autorizzazioni Google, normalizzazione ID, chiave e URL /exec. Se esiste già un campo ID commerciale non normalizzabile, chiedere di rinominarlo senza perdere i valori. Normalizzazione con verifica delle convalide e conversione facoltativa dei menu da intervallo in liste autonome; niente sovrascrittura silenziosa e conferma esplicita.
- M5.2: bozze recuperabili, catalogo di più applicazioni indipendenti e configurazioni isolate. REV04 acquisisce `schema` autenticato dal GAS, senza passaggio XLSX; ticket di creazione vincolato a identità e metadati, riacquisiti prima della registrazione. Il percorso legacy XLSX rimane per le applicazioni che lo usavano.
- M5.3 REV01: aggiornamento nativo da Google Sheets per applicazioni create da GAS. Analisi di colonne, tipi, formule e opzioni enum; aggiunte e variazioni tecniche supportate senza ricreare l'app. Rimozioni/riordini bloccati. Conferma e fingerprint di revisione ricalcolata prima dell'attivazione locale. Conservazione delle personalizzazioni compatibili (stesso tipo per ordinamento/visualizzazione, colori delle opzioni ancora presenti, etichette e visibilità compatibili). Nessuna scrittura sul foglio.
- M5.3 REV02: controllo automatico della struttura sulla Home e al ritorno del focus, inclusi aggiornamenti dei menu con intestazioni identiche; un solo comando contestuale, assente quando allineato. Stato di errore distinto da assenza di modifiche. Builder Online in fondo. Il campo calcolato può essere visualizzato come posizione geografica, link, immagine o testo nella consultazione, ma resta non scrivibile; ID tecnico resta protetto. Correzione della stessa selezione nel Review centrale da sincronizzare con questo checkpoint.
- Pilot effettivo: documento Places, scheda Strange Places. ID commerciali conservati tramite rinomina (id_geo); ID tecnico numerico separato. Creazione senza XLSX riuscita; dopo nuova formula Posizione (da Latitudine/Longitudine) e menu a tendina su Nome internazionale, Nazione, Continente, rilevamento 15 colonne contro 14 attive, quindi passaggio al flusso di aggiornamento nativo. Il proprietario ha accettato positivamente la REV02. Non dedurre da questo l'esito di tutti i test CRUD, la precisione della mappa o la corrispondenza byte per byte del GAS pubblicato.

### 3. GAS autorevole, codice distribuito e utility

- Il modello integrato è `google/onboarding/DjungoPersonal.gs` con manifest `google/onboarding/appsscript.json` in Personal. Health previsto: `setupRevision=F56.M5.2-REV04`; SHA256 del modello di riferimento `7b291f1adad89e69a70a0c10c85d2e716c98ea4e26ae2814f0db1dbfc9d8394c`. Questo hash non attesta il sorgente nell'editor né la versione pubblicata. Il proprietario ha completato il nuovo deployment M5.2 per consentire schema; nessun ulteriore deployment richiesto da M5.3.
- Utility indipendente `DjungoMenuDaValori.gs` REV01, funzione `djungoCreaMenuDaValori`, provata con successo dal proprietario. Ricava opzioni uniche da dati testuali, anteprima e conferma, non sovrascrive convalide, rifiuta formule e ID, ricontrolla prima di applicare. Da mantenere separata dalla normalizzazione; non ancora inclusa nel modello GAS integrato. Recuperare copia effettiva dell'editor e voce menu eventualmente aggiunta, confrontare con il modello, quindi integrare in un checkpoint dedicato. Non sovrascrivere a priori il GAS attivo e non esportare proprietà script o token.

### 4. Evidenze e prossimi passi

- Verifiche sulla copia di riferimento il 22/12/2026: 115 test Python PASS; 9 script Node PASS (test_m4_crud_dirty, test_m4_home_ui, test_m4_source_gas, test_m52_native_gas, test_m53_computed_review, test_m53_native_ui, test_m5_normalization, test_m5_onboarding_ui, test_m5_source_ids). Sono simulazioni/locali, non un collaudo completo del deployment reale.
- Verificare il nuovo HEAD di staging, integrità dei documenti e HTTP; archiviare il tree Personal effettivo e riconciliare il GAS autorevole dell'editor e il deployment. Conservare il risultato del collaudo in questo checkpoint senza duplicare i segreti.
- Residui: utility nel menu GAS generico; robustezza/formule e ID per inserimenti massivi, CRUD su record di prova, rimozioni/riordini, installer e semplificazione UX Online, verifica traduzioni, ProjectOps e capitoli Builder successivi. Non condizionare il rilascio delle correzioni già accettate a questi affinamenti; non dichiararli già implementati.
- Parallelo didattico permanente: esempi sul codice effettivo e domanda di comprensione direttamente in fondo alla risposta, con opzione «Non rispondo, proseguiamo». Nessun invio automatico a una nuova chat.

## CHECKPOINT STORICO — F56.M4 / RACCORDO BUILDER ONLINE — 20/12/2026

**Stato:** consolidamento documentale in corso, non rilascio del prodotto finale. La F56.M4 è il candidato da archiviare prima della M5. Non modificare la produzione.

### 1. Ambienti e trisincronia 3+3

- Builder Ubuntu: `~/Scrivania/sheet-builder`, branch `level-b-persistent-backend`. Ricognizione del proprietario: HEAD `efc4f31`, coincidente con il riferimento locale `origin/level-b-persistent-backend`.
- GitHub: `progettazionemauro/sheets.builder`. Ultimo push del commit `efc4f31` riuscito. L'allineamento effettivo del remoto va verificato di nuovo al termine del checkpoint.
- Hetzner staging: `/opt/sheets.builder` (builder.sgbh.org), ultimo pull riportato "Already up to date", servizio `sheets-builder.service` active e HEAD `efc4f31`. Non attestare un nuovo test HTTP o un nuovo rilascio senza acquisirne l'output.
- Documenti 3+3: README.md, HANDOVER.md, docs/MANUALE_TECNICO.md. I tre documenti sono stati acquisiti nello ZIP del 20/12/2026 e verificati per integrità; SHA256 `5786a28f8b580a70e7caf05e319dd54edbaa2e896e8731bf9b138741a7c07010`. Questo è il riferimento di ingresso, non l'hash dei documenti aggiornati.
- Personal Ubuntu: `~/Scrivania/djungo-test/djungo-f56-m4`; non è un repository Git sulla macchina del proprietario (ricognizione 20/12). Sviluppo separato tramite patch; candidata F56.M4.3A REV06. Non attribuire a Personal l'HEAD del Builder. Il tree effettivo di rilascio Personal deve ancora essere inventariato e archiviato, senza credenziali o dati.
- GAS è indipendente dai due client. Editor del progetto collegato e deployment sono entità distinte; verificare il contratto effettivamente pubblicato, senza aggiornamenti preventivi.

### 2. Raccordo Builder Online — modifiche tracciate

- `c3de50e`: indicatore Online su generate/review ospitati.
- `9c7ff04`: ritorno esplicito a Personal nelle due pagine.
- `efc4f31`: ritorno dalla Home senza avviso di salvataggio; nella review, conferma solo se lo stato serializzato è diverso dal riferimento caricato/salvato.
- Test `tests/test_djungo_online_return.js`: PASS riportato dal proprietario, rieseguito sul sorgente di riferimento durante il consolidamento.
- La correzione dirty-state CRUD per il generatore centrale (patch separata REV01) non compare nel log Builder acquisito: verificare applicazione e test prima di sostenere che sia distribuita. Niente applicazione implicita nel checkpoint documentale.

### 3. F56.M4 Personal — risultato e decisioni

- Il runtime locale usa un endpoint GAS /exec e token applicativo, con configurazioni isolate. Il launcher desktop deve utilizzare il profilo previsto; il vecchio profilo M3 e il profilo M4 possono riferirsi a sorgenti differenti. La diagnosi del 19/12 ha mostrato proprio intestazioni differenti (3 contro 4 campi).
- Il backend Personal F56.M2 REV03 di partenza è stato esteso con la modalità autenticata `source`, che restituisce identità documento/scheda e intestazioni reali. Il primo deployment non aggiornato rispondeva MODE_NOT_ALLOWED; la verifica interna riuscita non bastava. Dopo il riallineamento del deployment, il connettore HTTPS `source()` ha restituito la scheda Dati con quattro intestazioni e il nome del documento atteso. Il token non va riportato nei log o nei manuali.
- La lettura corretta di quattro colonne non aggiorna automaticamente lo schema locale. La M4 distingue sorgente effettiva, schema di base, schema persistente e schema in uso. L'analisi XLSX non muta l'app né Google Sheets. L'attivazione additiva richiede verifica della sorgente, intestazioni coincidenti, ID nella prima colonna, conferma e fingerprint di revisione ricalcolata. La corrispondenza delle intestazioni non certifica la provenienza del file XLSX: resta una conferma del proprietario.
- Evidenza utente: successiva maschera CRUD con campi Stato e Religione, oltre ai precedenti campi. Non equivale a prova esaustiva di scrittura di enum, formule o contatori ID.
- Personal mantiene preferenze per profilo/app/deployment, Home locale con identità della sorgente, navigazione verso le proprie pagine di gestione/consultazione e personalizzazione avanzata da Data View. Larghezze persistenti riportate dall'utente, con residui di usabilità.
- Launcher desktop e gestione finestra Online dedicata (REV02–04): modalità privata chiaramente distinta dalla modalità Online, ritorno esplicito dalla Home/review ospitata, ripristino finestra Personal a chiusura del processo gestito (best effort X11), senza chiudere il normale browser dell'utente. Non usare indiscriminatamente kill su Chrome.
- REV05–06: correzione dello stato di modifiche pendenti dopo operazioni CRUD riuscite; una sola barra XLSX con scelta file, drag/drop e ricarica ultimo file ove disponibile. Il selettore nativo Zenity può ricordare il percorso; browser/drop no. Il proprietario ha espresso giudizio grafico positivo sulla REV06 prima di avviare il test ex novo. Le conferme di uscita e il ciclo completo ritorno/chiusura IT/EN restano da verificare sistematicamente.
- Riesecuzione durante questo checkpoint sulla copia di riferimento REV06: 32 test Python (home, import, preferences, online, shortcut) PASS, più test_m4_home_ui.js e test_m4_crud_dirty.js PASS. Sono test locali con simulazioni; non sono stati eseguiti sul computer del proprietario né su GAS reale.
- Nessuna protezione con password del Builder aggiunta. Non mascherare la modalità Online come privata e non proteggere indiscriminatamente gli endpoint delle applicazioni già pubblicate. Accessi e perimetro di protezione da progettare separatamente.

### 4. Prossimo intervento

1. Applicare una patch solo documentale nei tre file; commit selettivo e push, poi fast-forward su Hetzner staging e verifica di HEAD, stato servizio, HTTP e corrispondenza dei tre documenti. Non includere altri file eventualmente modificati; niente reset/clean.
2. Consolidare Personal M4 come baseline separata: inventario effettivo dei sorgenti, test, archivio riproducibile con checksum e decisione sul repository dedicato. Prima di inizializzarlo/pubblicarlo, predisporre esclusioni e controllo di segreti, profili, dati, esportazioni XLSX e artefatti. Non accorpare automaticamente al repository Builder.
3. Solo dopo aprire M5 in ambiente distinto. Collaudo ex novo su foglio sintetico Registro manutenzioni nell'account di prova Anzalo: nessun comando Bash per l'utente finale. Dall'icona Personal, percorso guidato multilingue che distribuisce codice GAS/manifest nell'app, copia negli appunti, normalizza gli ID, verifica le convalide, guida autorizzazione e deployment, scambia soltanto chiave applicativa e URL /exec, verifica e attiva. Le denominazioni e l'ordine dei passi vanno collaudati con un nuovo utente.
4. M5 GAS REV01 è solo una proposta sperimentale, con sintassi e mock locali verificati; non installata né pubblicata. Il convertitore storico delle convalide non è incluso nello ZIP dei sorgenti ricevuto. Recuperarlo e verificarne la direzione prima di riutilizzarlo: non trasformare alla cieca le convalide da intervallo del foglio pilota; il motore Personal di riferimento non gestisce in UPDATE le liste statiche. Evitare duplicazione di componenti già collaudati.
5. Restano aperti: collaudo desktop/ritorno/uscita, convalide e formule CRUD, rimozioni/riordini dello schema, gestione più applicazioni per utente, installer e onboarding completo, verifica traduzioni e ProjectOps. F63 e sviluppi successivi del Builder restano pianificazioni distinte.

**Vincoli permanenti:** niente hardcoding applicativo, token esclusivamente del proprietario (mai documentare credenziali o endpoint individuali), record di prova per test distruttivi, nessuna scrittura di dati in fase di analisi/importazione, GAS autorevole nell'editor. Se una chiave è stata esposta, prevedere rotazione concordata prima di un rilascio effettivo, senza riportarla nei documenti. Separare risultati osservati, test simulati e verifiche ancora da fare.

## CHECKPOINT STORICO F62 — 12/12/2026

Baseline funzionale: `425c7d324950819809a6f78cfa1e78f524c7dd7c` (12/12/2026, data di verifica). Ubuntu, GitHub e Hetzner allineati per i sorgenti versionati; servizio active, HTTP 200. Test cumulativi F61/F62: 21/21 (0,663 s); collaudo F62 dichiarato dall'utente: 7/7. F61 accettata con residui sul ridimensionamento delle colonne.

SHA256 `google/DjungoBackend.gs`: `983d1eeeb8e47b039ea4c183dfc894e208924be3d88403b8a3e1850ab63c0d88` verificato su Ubuntu e Hetzner; coincide con il riferimento dell'11/12/2026. Editor GAS autorevole, non ricontrollato direttamente il 12/12; equivalenza editor/deployment non attestata ex novo. Nessuna modifica GAS F61/F62.

Restano escluse le modifiche locali a `codice.gs`, registri, HTML generati, output e file non tracciati. Non usare reset/clean o git add indiscriminati.

Priorità: installare e versionare la documentazione integrata, aggiornare ProjectOps, verificare i manuali online; solo dopo aprire F63. F56 Personal resta separato. Le sezioni datate successive sono storiche.

## INDICE DOCUMENTALE

- HANDOVER.md — fonte autorevole dello stato operativo e delle decisioni.
- README.md — presentazione generale del progetto.
- docs/MANUALE_TECNICO.md — manuale tecnico integrato.
- docs/DJUNGO_USER_GUIDE.md — guida operativa unica per gli utenti.
- PROJECT_STATE_DUMP.md — inventario tecnico generato da tools/project_state_dump.py.
- google/persistent/README.md — architettura del backend persistente Level B.

ATTENZIONE: PROJECT_STATE_DUMP.md può contenere informazioni riservate.
Non rigenerarlo o pubblicarlo senza verificare i filtri per i segreti.

## AMBIENTI

Repository locale: ~/Scrivania/sheet-builder
Branch di sviluppo: level-b-persistent-backend
Repository GitHub: progettazionemauro/sheets.builder

Hetzner STAGING:
- Host: 65.21.176.227
- Directory: /opt/sheets.builder
- Dominio: https://builder.sgbh.org
- Nginx -> Gunicorn: 127.0.0.1:8000
- Servizio: sheets-builder

PRODUZIONE: 157.180.16.0
NON MODIFICARE LA PRODUZIONE.

## STATO DELLO SVILUPPO — riferimento storico B34

B34-03 — COMPLETATO
Pannello dettaglio record del Viewer.
Verificati sullo staging caricamento record, Update e Delete.
Commit di riferimento: 1492bda.

B34-01 — IMPLEMENTATO E COLLAUDATO SU STAGING
Ordinamento configurabile per singola colonna nella Customization.
Tipi previsti: numerico, alfabetico, data italiana e data estesa.
Distinguere ordinamento iniziale dei record e ordinamento Tabulator.
La scelta deve essere persistente.

## TRISINCRONIA

Strumento storico: publish.sh.
Flusso originale: Ubuntu -> GitHub -> Hetzner.

NON ESEGUIRE publish.sh NELLA VERSIONE ATTUALE:
- usa il branch main;
- esegue git add .;
- esegue git reset --hard sul server;
- reinstalla sempre le dipendenze.

Obiettivo: deploy sicuro sul solo staging, branch esplicito,
protezione dei dati persistenti, verifiche essenziali automatiche.

NON ESEGUIRE generators/rollback_to_commit.sh:
contiene reset distruttivi e force push su main.

## DATI DA PROTEGGERE

- codice.gs
- data/apps_registry.json
- data/persistent_apps.json
- backup esistenti
- sessioni e dati runtime

Verificare sempre lo stato Git prima di distribuire.

## STATO LOCALE AL 21/10/2026

Branch: level-b-persistent-backend, allineato a origin.

File modificati preesistenti:
- codice.gs
- data/apps_registry.json
- docs/index.html
- docs/viewer.html

Sono inoltre presenti backup locali non tracciati.
Non eliminarli né includerli automaticamente nei commit.

## METODO DI LAVORO

- Un comando terminale alla volta.
- Preferire verifiche mirate e non ripetitive.
- Non confondere test statici, HTTP e funzionali nel browser.
- Documentare le decisioni progettuali.
- Aggiornare questo handover alla chiusura di ogni capitolo.

## PROSSIMO PASSO OPERATIVO — storico, ottobre 2026

1. Predisporre docs/MANUALE_TECNICO.md.
2. Adeguare publish.sh alla trisincronia sicura dello staging.
3. B34-01 implementato; completare i test specifici date_it e datetime_it.

## PRIORITÀ COLLAUDO FINALE — 21/10/2026

Obiettivo: arrivare rapidamente al collaudo integrato di Djungo.

Funzionalità ancora da completare con priorità:
- B34-01: completato su staging; test specifici date_it e datetime_it ancora aperti.
- Anchor link: collegamenti cliccabili nel Viewer e nel dettaglio.
- Immagini: visualizzazione corretta nel Viewer e nel dettaglio.

B34-03: già collaudato, non ripetere senza motivo tecnico.

La documentazione e la trisincronia sono attività di supporto:
non devono ritardare inutilmente il collaudo finale.

STATO LOCALE: presenti modifiche operative in codice.gs,
data/apps_registry.json, docs/index.html e docs/viewer.html.
Non eseguire git reset --hard, git add . o deploy distruttivi.

## B34-01 — Sorting configurabile (21/10/2026)

Stato: implementato e collaudato funzionalmente in locale; sincronizzazione staging ancora da completare.

La pagina docs/review.html permette di configurare il criterio di ordinamento per ogni campo: Automatico, Testo, Numero, Data italiana e Data/ora.

La configurazione viene conservata nella proprietà sortType di builder_state.fields e trasferita al generatore tramite FieldDef.sort_type.

Il Viewer Tabulator utilizza getColumnSorter() per applicare il comparatore configurato. L'ordinamento numerico è disponibile per qualsiasi colonna, non soltanto per ID.

Durante il collaudo SWOT_B34_EXPANSION_TEST è stata corretta la differenza fra il nome normalizzato id e l'intestazione originale ID restituita dal Google Sheet, utilizzando un confronto case-insensitive.

Esito: ordinamento numerico ID funzionante nel Viewer reale. Osservata anche la conservazione della selezione Sorting dopo la rigenerazione.

Da completare prima della chiusura definitiva: verifica degli altri tipi di ordinamento, aggiornamento del manuale tecnico, commit selettivo, sincronizzazione GitHub e Hetzner staging, verifica funzionale sul server.

Proteggere codice.gs, data/apps_registry.json e gli altri dati operativi. Non utilizzare git add . o git reset --hard. Non intervenire sulla produzione.


## Aggiornamento B34-01 — Hetzner staging, 21/10/2026

Commit generatore: d940c03, sincronizzato Ubuntu → GitHub → Hetzner staging.

Collaudo applicazione SWOT: 12 record caricati correttamente.
Ordinamento numerico ID verificato: 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 17.
La mappatura dinamica HEADER_ALIASES / resolveFieldKey collega
le intestazioni originali del foglio ai nomi interni dei campi,
senza hardcoding di specifiche colonne.

Durante il collaudo mostrato non sono comparsi errori HTTP 404 o JSON.
Non è tuttavia dimostrata la risoluzione definitiva dell'eventuale
problema intermittente Apps Script.

Restano da collaudare specificamente date_it e datetime_it.
Prossima attività funzionale: link cliccabili e immagini nel Viewer.
Produzione non modificata.

## AGGIORNAMENTO 27/10/2026 — IMMAGINI E TRISINCRONIA

### B34 — Anteprime automatiche delle immagini

Il generatore generators/builder_generators.py riconosce e
visualizza automaticamente immagini associate a URL.

Funzionalità implementate:
- anteprima automatica delle immagini nei form CRUD;
- miniature delle immagini nel Viewer;
- mantenimento della configurazione di visualizzazione esistente.

Verifica SHA-256 del generatore:
59d7440ec3495441bd7448e07e541551e4c30bdcfb460f244bd8aac6974fe9fe

Sincronizzazione Ubuntu, GitHub e Hetzner staging completata
con il commit c86f6ae del 27/10/2026.

### Trisincronia Ubuntu → GitHub → Hetzner staging

Branch operativo: level-b-persistent-backend.
Ultimo commit comune verificato: bae6a22.

Lo script publish.sh supporta:

./publish.sh --dry-run
./publish.sh --staging

Il primo comando esegue i controlli preliminari senza deployment.
Il secondo aggiorna Hetzner staging mediante fast-forward,
previa verifica dei percorsi protetti e dei conflitti locali.

Il 30/10/2026 è stato verificato il deployment del commit
a204ac9, con aggiornamento del solo publish.sh.

Verifiche effettuate:
- commit identico su Ubuntu, GitHub e Hetzner staging;
- servizio sheets-builder attivo;
- endpoint https://builder.sgbh.org/generate.html: HTTP 200;
- nessun intervento sulla produzione.

La procedura è stata collaudata sia senza aggiornamenti
sia con un commit effettivo da distribuire.
Restano da testare separatamente i casi di conflitto.

### Vincoli di sicurezza

Ubuntu è la fonte autorevole del codice Python, HTML sorgente
e della documentazione.

Non sovrascrivere database, registri e artefatti generati,
in particolare:
- codice.gs;
- data/apps_registry.json;
- data/persistent_apps.json;
- data/persistent_backend.json;
- docs/index.html;
- docs/viewer.html;
- output/current/;
- workdir/;
- output_project/.

Non utilizzare git add . o git reset --hard.

Google Apps Script segue una procedura separata:
il progetto GAS remoto rimane la fonte autorevole.
L'automazione tramite clasp è rinviata.

La produzione Hetzner è esclusa dalla trisincronia.

### Processo documentale e checkpoint — aggiornamento 30/10/2026

Metodo concordato:
implementazione → sintesi tecnica → verifica →
integrazione del manuale → checkpoint → trisincronia.

checkpoint.sh è stato implementato e versionato nel commit
bae6a22. Supporta --dry-run per classificare le modifiche
e --run per il checkpoint operativo, con selezione esplicita
dei file autorizzati, verifica documentale, conferma
dell'utente, commit, push e richiamo di publish.sh.

Il collaudo --dry-run ha classificato correttamente
2 sorgenti, 0 documenti, 0 GAS e 20 file esclusi.

Sono in fase di completamento e collaudo:
- ripresa di push e deployment interrotti;
- verifica di ogni commit locale non pubblicato;
- esclusione dei commit di merge dal recupero automatico;
- controllo HTTP con tentativi ripetuti dopo il riavvio.

Queste ultime modifiche sono ancora locali e non
devono essere considerate già distribuite.

La sintesi tecnica e l'integrazione documentale vengono
preparate durante la sessione di sviluppo, non generate
automaticamente da uno script Bash.

### Prossime attività

1. Completare il collaudo del recupero dei checkpoint interrotti.
2. Verificare i casi di conflitto e la protezione dei dati.
3. Pubblicare le modifiche approvate sul solo staging.
4. Riprendere i test funzionali CRUD, Viewer e persistenza.
5. Progettare separatamente la promozione staging → produzione,
   con backup e approvazione esplicita.

## Decisione architetturale — importazione Google Sheets (05/11/2026)

I Google Sheets sorgente devono essere condivisi in lettura tramite
link, con esportazione consentita. Djungo utilizzerà gli endpoint
nativi di esportazione senza introdurre Google Drive/Sheets API
con OAuth. Le autorizzazioni GAS necessarie al backend CRUD
rimangono ammesse.

Da sviluppare: importazione XLSX automatica, identificazione
della scheda e verifica del recupero degli stili HTML.

## CHECKPOINT GS-125 — 16/11/2026

### Stato funzionale consolidato

- Branch: `level-b-persistent-backend`.
- Commit di partenza: `f6a6e4f`.
- Importazione Google Sheets mediante URL pubblico ed export XLSX,
  senza OAuth Google Drive/Sheets; scoperta delle schede collaudata.
- Backend persistente GAS condiviso, deployment esistente aggiornato
  alla versione 15.
- Viewer: paginazione remota, ricerca e ordinamento globali collaudati.
- Valori Date: rappresentazione mediante `getDisplayValues()`
  nelle risposte `view` e `getById`; valori tipizzati conservati
  per l'ordinamento.
- UPDATE persistente: evita di riscrivere celle invariate.
- GS-110: CREATE, READ, UPDATE e DELETE reali superati.
- GS-122: aggiornamento reale con conservazione di valore e
  formato di una cella originariamente interpretata come orario.
- ID stabili indipendenti dalle posizioni fisiche; sono ammesse lacune.

### Stato della distribuzione

Il sorgente locale contiene modifiche non ancora sincronizzate
con GitHub e Hetzner staging. Il deployment GAS versione 15
è già pubblicato ed è distinto dal deployment Flask su staging.

### Prossime operazioni obbligatorie

1. Verifica e selezione esplicita dei file da versionare.
2. Controlli sintattici e funzionali dei generatori.
3. Commit locale e sincronizzazione GitHub.
4. Deployment sul solo Hetzner staging, con backup e rollback.
5. Verifica di commit, file e risposte HTTP sui tre ambienti.
6. Nessun intervento sulla produzione senza autorizzazione separata.

Escludere dal commit backup, anteprime `_gs*_preview`, dati
temporanei e configurazioni contenenti eventuali credenziali.

## CHECKPOINT GS-178 — 17/11/2026 — Filtri remoti universali

### Stato consolidato
- Backend persistente Google Apps Script: deployment esistente aggiornato alla versione 16; URL `/exec` invariato.
- Branch: `level-b-persistent-backend`.
- Commit sorgenti: `7468f9e` — `Viewer: remote column filters and sticky search toolbar`.
- Commit sincronizzato tra Ubuntu, GitHub e Hetzner staging.
- Viewer operativo staging aggiornato con GS-175.
- Backup Viewer staging: `/var/backups/djungo/GS175-20261116-221456`.
- Produzione non modificata.

### Funzionalità collaudate
- Filtri testuali sotto le intestazioni Tabulator.
- Filtraggio remoto sull'intero Google Sheet, indipendente dalla pagina corrente.
- Ricerca globale conservata.
- Compatibilità con paginazione e ordinamento remoti.
- Collaudo positivo nel browser comunicato dall'utente dopo GS-175.

### Distinzione tra sorgenti e artefatti
`generators/builder_generators.py` è il sorgente versionato del Viewer.
`docs/index.html` e `docs/viewer.html` operativi sono artefatti generati
e protetti. Il deployment Git non li rigenera automaticamente.

Il backend GAS pubblicato è la fonte autorevole del codice eseguito.
`google/DjungoBackend.gs` è lo snapshot versionato, non un meccanismo
di pubblicazione automatica GAS.

### Attività residue
- Verificare separatamente il comportamento della barra sticky durante
  lo scorrimento dell'intera pagina contenente l'iframe.
- Consolidare la procedura ripetibile di aggiornamento degli HTML operativi.
- Conservare la separazione staging/produzione e il rollback GAS v15.

## CHECKPOINT F44-F48E — 25/11/2026

### Internazionalizzazione Djungo

F44: motore i18n.js e dizionari en.json e it.json
implementati e verificati.

F45-F46B: selettore lingua e traduzioni statiche
Generate implementati e collaudati nel browser.

F48B-F48C: traduzioni statiche e dinamiche Review
implementate; verificato il cambio lingua senza
perdita delle modifiche non salvate nella tabella.

La preferenza lingua è conservata nel localStorage.
Dati, intestazioni originali ed etichette personalizzate
non devono essere tradotti.

Restano da completare i messaggi dinamici di Generate
e il multilingua integrato di Preview, CRUD e Viewer.

### Navigazione

F48D: nuova navigazione Review implementata:
Home Djungo, Salva modifiche, Esci senza salvare.
Il percorso manuale mantiene Genera applicazione.

F48E.A: Home Djungo inserita nel generatore CRUD/Preview.
Patch applicata, controlli Python e JavaScript superati.

Il pulsante Home è stato visualizzato correttamente
nell'applicazione persistente volcano_db.

Da completare: collaudo funzionale delle conferme
per modifiche CRUD non salvate e dei restanti
percorsi di navigazione Review.

### Architettura applicazioni persistenti

La route Flask /application/<slug>/<filename>
recupera lo stato persistente e genera dinamicamente
index.html o viewer.html tramite builder_generators.py.

Pertanto le modifiche al generatore sono disponibili
anche nelle applicazioni persistenti esistenti al
successivo caricamento della pagina.

Non è necessario rigenerare manualmente volcano_db.

### Google Apps Script

Il progetto GAS effettivamente pubblicato rimane
la fonte autorevole del backend.

Gli snapshot locali non devono essere considerati
automaticamente allineati al codice pubblicato.

Nessuna modifica GAS è prevista nella presente
sincronizzazione.

### Stato della distribuzione

Branch locale: level-b-persistent-backend.

Le modifiche F44-F48E sono presenti localmente.
Non sono ancora dichiarate sincronizzate con
GitHub e Hetzner staging.

Produzione esclusa da ogni intervento.

Proteggere registri persistenti, file generati,
backup, sessioni e dati runtime.

### Prossimo passo operativo

Completare la documentazione 3+3:
HANDOVER, MANUALE_TECNICO e README.

Eseguire commit selettivo delle modifiche approvate,
sincronizzazione GitHub e deployment controllato
sul solo Hetzner staging.

Verificare commit e funzionamento remoto.

Non utilizzare git add . o git reset --hard.

## Release candidate 2026-12-03 — F49/F50/F51B

- GeoTest personalization accepted in the persistent application.
- F49.3C.3: Photon integrated in CRUD and Viewer; user selects among
  ambiguous matches, Leaflet displays the chosen location and OSM remains
  the fallback. Numeric coordinates never call Photon.
- Unit tests: map UI 7/7, Photon 8/8, Geocoder 10/10; both generated
  HTML pages contain the geographic modules.
- F50 recent applications on Home approved; F51B colors approved.
  Preserve current candidate-selection UI without cosmetic changes.
- F52 Theme Studio postponed; exclude it from the release.
- `checkpoint.sh --dry-run` recognizes 14 sources including
  `docs/geo/{position,geocoder,photon,map_ui}.js`, the two i18n JSON
  files and the three Geo test scripts.
- The Google Apps Script editor is the sole source of truth.
  `google/DjungoBackend.gs` is the manually aligned Git-tracked copy;
  it is unchanged in the current Git working tree (1,554 lines).
- Do not use the historical dated GAS snapshots for this release.
- No Git checkpoint, push or Hetzner deployment has yet been reported
  as completed for the present release candidate.
- Preserve the automated checkpoint -> GitHub -> Hetzner staging flow.
  Before `--run`, verify staging protection, secrets and the full diff.
  `publish.sh` must reject all modifications under `google/*` on Hetzner.
  Do not touch production or persistent runtime data.

## F57 — Completamento localizzazione IT/EN

Data: 08/12/2026

- Estesa la localizzazione italiano/inglese nelle pagine CRUD e Viewer generate.
- Corrette etichette, notifiche operative e messaggi precedentemente in inglese.
- Conservato il sistema di internazionalizzazione esistente.
- Sorgenti aggiornati: generators/builder_generators.py,
  docs/i18n/it.json e docs/i18n/en.json.
- Verificati generazione HTML e sintassi JavaScript: F57 TESTS OK.
- Nessuna modifica al backend GAS o ai registri operativi.
- Collaudo funzionale IT/EN nel browser ancora da completare.

## F58 — Evoluzione controllata dello schema
Data: 08/12/2026

- Consentite estensioni additive delle enumerazioni e dei campi.
- Conservate le personalizzazioni e i colori delle opzioni precedenti.
- Mantenuti i blocchi per eliminazioni, rinominazioni,
  riordinamenti e modifiche incompatibili.
- Modificato esclusivamente server.py.
- Nessuna modifica al backend GAS o ai registri operativi.
- Test automatici F58 superati.
- Collaudo locale confermato su SWOT: anni 2028–2029,
  nuove colonne U–X, salvataggio e colori persistenti.

## F59 — Importazione XLSX e compatibilità enum (09/12/2026)

Baseline precedente: F58, commit 1903879.

- Importazione XLSX-only: HTML non più obbligatorio.
- Pipeline XLSX esistente conservata.
- Enumerazioni ricavate dalle convalide del workbook.
- Selezione delle schede XLSX tramite interfaccia F59.2.
- Semplificazione della Home e delle opzioni avanzate.
- Gestione delle applicazioni recenti con rimozione non distruttiva.
- Correzione GAS UPDATE per VALUE_IN_LIST e VALUE_IN_RANGE.
- Protezioni delle formule e dei valori non validi conservate.
- GAS operativo aggiornato e UPDATE collaudato dall'utente.
- F56 Personal non modificato; handover di raccordo trasmesso.

Da confermare prima del rilascio: collaudo grafico completo del
menu schede XLSX e verifica del perimetro di pubblicazione.

File sorgenti interessati: server.py, docs/generate.html,
docs/i18n/it.json, docs/i18n/en.json, google/DjungoBackend.gs.

Esclusi dal rilascio: registri operativi, dati, HTML generati,
backup, codice.gs e prototipi F56.

## F60 — Versionamento controllato degli schemi (10/12/2026)

Implementazione locale successiva al commit F59 3cdd62d.

- F60.1: schema_revision_f60.py, confronto strutturale.
- F60.2: f60_revision_core.py e integrazione server.py.
- F60.3: conferma esplicita nella UI docs/review.html.
- Modifiche additive: conservazione del percorso F58.
- Modifiche strutturali: risposta HTTP 409, riepilogo, approvazione.
- Prima della sostituzione viene archiviato il registro precedente.
- Identità Google Sheet e slug applicativo conservati.
- Nessuna modifica automatica ai dati Google o ai GAS.
- Collaudo locale: 13 test unitari superati.
- Collaudo online Hetzner: esito positivo riportato per SWOT il 10/12/2026.

La trisincronia non deve includere registri operativi,
file generati, backup o modifiche locali GAS.


## F61 — Esito e residui

metadati opzionali `inputMode`, `inputRows`, `helpText`, `columnWidth`, `wrapText`. Normalizzazione in `generators/field_preferences_f61.py`; generazione in `generators/builder_generators.py`; integrazione delle preferenze in review, server e core F60. REV02: `_uses_multiline` condiviso fra maschera e visualizzazione; `variableHeight`, pre-wrap e aggiornamento al ridimensionamento. REV03: chiave `DJUNGO_F61_WIDTHS:v2:` + slug codificato, browser-local, condivisa da preview e persistente con stesso slug e origine. Il valore salvato contiene `base` e `width`; si applica solo se la base corrisponde alla configurazione corrente. L'utente ha accettato margini residui sulle larghezze; non dichiarare persistenza perfetta. Nessuna scrittura dei metadati di larghezza su GAS.

## F62 — Esito e distribuzione

`_f62_navigation_style`, `_f62_navigation_js`, modalità tramite query string `mode=user` e `history.replaceState`. Navigazione relativa tra index.html e viewer.html, conservazione parametri app, remote, limit e modalità utente; niente hardcoding dello slug. Viewer incorporato senza barra di navigazione; shortcut Alt+Shift+D o Ctrl+Shift+D, limitazioni del browser possibili. Etichette IT Gestione dati e Consultazione; mantenimento dei termini tecnici nei sorgenti. Nessuna modifica al backend, alle API CRUD o allo schema. La modalità è presentazionale, non autorizzativa.

Commit F62: `91c4706`, `1a2cdf3`, `425c7d3`. Tutti i sette criteri UAT dichiarati PASS.

## Prossimo intervento e vincoli (pianificazione storica al 12/12/2026)

Alla data di questo checkpoint storico, F56 Personal era alla baseline sperimentale M3 REV14: convergenza con F62 da progettare, non considerare le evoluzioni centrali già portate nel runtime personale. Conservare autonomia del proprietario, segreti locali, metadati generici e sorgente GAS autorevole. Verificare allineamento motore, launcher, import, preferenze, revisione schema e test prima del packaging. Residui: errore intermittente di risposta scrittura nel prototipo, avvio/chiusura e gestione segreti da consolidare.

F63 proposta: query visuali e viste salvate, definizioni JSON per applicazione con colonne, filtri e ordinamenti; URL `viewer.html?view=SLUG&mode=user` da implementare. Verificare paginazione remota e applicazione dei filtri all'intero dataset, validazione schema e persistenza delle definizioni. Nessun nuovo motore SQL previsto nella prima fase. F64 aggregazioni, F65 relazioni tra schede, F66 dashboard restano ipotesi future. Altri residui: conflitti multiutente, inserimenti simultanei, autorizzazioni reali, larghezze Viewer.

ProjectOps non ancora aggiornato: acquisire configurazione e script effettivi, generare manuali HTML, aggiornare release distinguendo commit funzionale, commit documentale, deployment e data verifica. Conservare Basic Auth e non pubblicare segreti.
