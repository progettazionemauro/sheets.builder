# Djungo Personal — Manuale utente
**Riferimento funzionale:** F56.M5.5 REV03, 25/12/2026. Runtime Linux collaudato dal proprietario; installer finali Linux, Windows e Android non ancora distribuiti.

## 1. Preparare il foglio e creare l'applicazione
1. Apri Djungo Personal, scegli **Crea una nuova applicazione personale**. Se appare una bozza, scegli esplicitamente se riprenderla o iniziare da zero.
2. In Google Sheets prepara una sola tabella rettangolare: intestazioni univoche, un record per riga. Non inserire righe di titolo o celle unite; riserva la prima colonna a ID tecnici positivi, statici, univoci. Non convertire silenziosamente gli identificativi commerciali: rinomina l'intestazione originale secondo le istruzioni.
3. Nella procedura guidata copia il codice GAS, apri Estensioni → Apps Script e incollalo solo in un progetto nuovo privo di altro codice operativo. Se trovi codice già utilizzato da un'altra app, fermati. Apri Impostazioni progetto, abilita la visibilità di appsscript.json, torna all'editor, incolla il manifest fornito e salva.
4. Torna a Google Sheets, ricarica la pagina, usa Djungo → 1. Normalizza la scheda. Leggi il riepilogo prima di confermare. Se vengono apportate modifiche, una copia del documento viene creata in Google Drive: cercala con il nome indicato nel messaggio finale (contiene _DJUNGO_BACKUP_). Non è una nuova scheda nello stesso documento.
5. Se desideri creare un menu a tendina da testi già presenti, seleziona la colonna e usa la utility separata **Crea menu a tendina da valori**. Conferma l'elenco di opzioni uniche. Una lista autonoma non segue automaticamente le eventuali modifiche dell'intervallo originario.
6. Genera e copia la chiave personale; nel foglio scegli Djungo → 2. Collega a Djungo Personal e incollala. La chiave autentica le richieste al servizio GAS: non condividerla.
7. Se non esiste un deployment compatibile, dall'editor Apps Script scegli Nuovo deployment → Applicazione web, descrizione ad esempio «Djungo Personal – nome della scheda», esecuzione come proprietario, accesso Chiunque. Autorizza solo il progetto di cui conosci il codice. Il foglio Google deve rimanere privato: il servizio verifica la chiave. Copia l'URL /exec, non l'ID del deployment.
8. Incolla l'URL in Djungo, verifica il collegamento e crea l'applicazione. Non occorre esportare XLSX nel percorso nativo. Se appare la richiesta del browser di salvare la password, chiudila: Djungo conserva la chiave nella configurazione locale.

## 2. Utilizzare e aggiornare
- **Gestione dati:** inserisci, consulta, modifica ed elimina record. I campi calcolati e l'ID tecnico non sono scrivibili dall'app.
- **Personalizza:** configura etichette, tipi di visualizzazione, menu, colori, visibilità, ordinamento e altre preferenze disponibili. Un campo calcolato può essere visualizzato come posizione geografica senza diventare modificabile.
- **Consulta e viste:** crea una vista, scegli colonne e ordine, applica filtri sulle righe e salva. La tabella mostra una anteprima dinamica. Annulla non salva la bozza. Più filtri sono combinati in AND.
- **Aggiornamento:** modifica colonne, formule o menu direttamente nel foglio; in Home usa il controllo/aggiornamento struttura dell'app interessata, verifica il confronto e attiva le modifiche supportate. Non serve un nuovo deployment quando cambia solo il foglio. Se una modifica strutturale non è compatibile, non forzarla. Il deployment serve quando cambia il codice GAS, non quando cambiano i dati.
- **Ripristino collegamento:** usa il comando dell'app esistente, non crearne una duplicata. Recupera la chiave corretta da Apps Script → Impostazioni progetto → Proprietà script e verifica l'URL /exec del servizio corretto. Non rigenerare la chiave senza motivo: la sostituzione rende obsoleta la precedente.

## 3. Catalogo e riservatezza
Apri il catalogo «Le mie viste» dalla Home. Ricerca per nome, documento o scheda; filtra per visibilità. La password unica dell'area riservata permette di accedere alle definizioni nascoste; la sessione dura al massimo 30 minuti. Chiudi l'area riservata quando termini. Per proteggere una singola vista usa l'impostazione di visibilità della vista, non il comando di chiusura dell'area.

Conserva separatamente il codice di recupero mostrato dopo la configurazione. Se dimentichi la password, usa il codice; se entrambi sono perduti, la procedura di ripristino distruttivo richiede conferma esplicita e rimuove le viste riservate, non i record di Google Sheets. Non usare dati reali per provare il reset.

La riservatezza delle viste protegge la loro definizione e l'accesso tramite catalogo, non rende segreti i dati accessibili dalla Gestione dati, dalla vista completa o dal foglio Google.

## 4. Presentazioni
Dal catalogo, per una vista non riservata, scegli Pubblica vista, poi Apri presentazione o Copia link. La pagina è in sola lettura, con filtri dinamici per colonna e ordinamento su tutti i record della vista. I filtri aggiuntivi restringono la vista senza annullare quelli salvati. Revoca pubblicazione disabilita il collegamento. Una modifica o restrizione della vista richiede una nuova pubblicazione.

**Limite locale:** l'indirizzo 127.0.0.1 funziona sul computer su cui è aperto Djungo; la porta può cambiare dopo il riavvio.

Per l'incorporazione in un altro sito compatibile, nel catalogo usa Ctrl+D (in alternativa Ctrl+Alt+D), autorizza l'origine del sito (protocollo, dominio ed eventuale porta, senza percorso) e copia il codice HTML. Esc nasconde il pannello. Disattiva incorporazione revoca il collegamento embedded, lasciando indipendente la presentazione normale. L'autorizzazione limita l'incorporazione, non sostituisce un'autenticazione. I link sono da trattare come credenziali di sola lettura.

Google Sites ha bloccato la connessione da una pagina pubblica verso il servizio locale del proprietario. Non disattivare le protezioni del browser. Il collaudo di questo caso è rinviato alla futura versione Cloud con endpoint HTTPS stabile.

## 5. Distribuzione e supporto
La versione corrente è una baseline di sviluppo Linux, non un installer multipiattaforma. Le modalità finali Personal (Windows, Linux, Android) e Cloud (Hetzner/PWA) saranno sviluppate e collaudate separatamente. Per problemi, fornire la versione, il messaggio di errore e i passaggi riproducibili, oscurando token, password, URL di pubblicazioni, codici di recupero e dati riservati.
