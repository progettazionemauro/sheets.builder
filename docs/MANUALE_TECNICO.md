# DJUNGO SHEET BUILDER — MANUALE TECNICO

> Punto di ingresso ufficiale: [HANDOVER.md](../HANDOVER.md).
> Per conoscere lo stato corrente, i test conclusi e il prossimo intervento, consultare sempre HANDOVER.md.

## Stato corrente — 12/12/2026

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

**Requisito operativo:** il documento sorgente deve essere condiviso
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

## Sviluppi pianificati e limiti residui

F56 Personal resta separato alla baseline sperimentale M3 REV14: convergenza con F62 da progettare, non considerare le evoluzioni centrali già portate nel runtime personale. Conservare autonomia del proprietario, segreti locali, metadati generici e sorgente GAS autorevole. Verificare allineamento motore, launcher, import, preferenze, revisione schema e test prima del packaging. Residui: errore intermittente di risposta scrittura nel prototipo, avvio/chiusura e gestione segreti da consolidare.

F63 proposta: query visuali e viste salvate, definizioni JSON per applicazione con colonne, filtri e ordinamenti; URL `viewer.html?view=SLUG&mode=user` da implementare. Verificare paginazione remota e applicazione dei filtri all'intero dataset, validazione schema e persistenza delle definizioni. Nessun nuovo motore SQL previsto nella prima fase. F64 aggregazioni, F65 relazioni tra schede, F66 dashboard restano ipotesi future. Altri residui: conflitti multiutente, inserimenti simultanei, autorizzazioni reali, larghezze Viewer.
