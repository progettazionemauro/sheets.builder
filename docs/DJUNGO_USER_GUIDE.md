# Djungo Sheet Builder — Guida utente

Baseline F62 · 12 dicembre 2026 · commit `425c7d3`

## 1. Che cosa fa Djungo

Djungo trasforma una scheda Google Sheets in un'interfaccia di gestione e consultazione dei dati. Il foglio rimane la fonte dei dati; l'applicazione ne facilita l'utilizzo. Non è necessario conoscere linguaggi di programmazione per usare un'applicazione già configurata.

## 2. Creare e personalizzare un'applicazione

Il costruttore accede a https://builder.sgbh.org/ e avvia il percorso di generazione. Dalla F59 l'importazione può partire dal file XLSX senza richiedere un file HTML. Seguire la selezione della scheda e verificare la corrispondenza con la sorgente Google Sheets configurata. Il file importato serve alla rilevazione della struttura; non sostituisce automaticamente la sorgente dati operativa.

Nella pagina Personalizza controllare i campi rilevati, i nomi mostrati, i tipi di dato, le opzioni delle enumerazioni, i colori, la visibilità e gli ordinamenti. Mantenere un identificativo univoco `id` per ogni record: non deve essere modificato manualmente attraverso la maschera. Verificare l'anteprima, quindi generare l'applicazione. Le modifiche al generatore richiedono la rigenerazione delle applicazioni esistenti.

### Campi geografici e applicazioni recenti

Per un campo geografico configurato, aprire la mappa: le coordinate decimali valide sono visualizzate direttamente, mentre un indirizzo testuale viene cercato solo su richiesta. Se compaiono più risultati, scegliere quello pertinente; in caso di errore è disponibile la ricerca OpenStreetMap. La visualizzazione non riscrive il valore originale. Dalla Home è possibile riaprire le applicazioni recenti; rimuovere una voce dalle recenti non elimina l’applicazione persistente o i dati.

## 3. Gestione dati

Aprire `https://builder.sgbh.org/application/SLUG/index.html`, sostituendo SLUG con l'identificativo effettivo dell'applicazione.

Utilizzare i campi della maschera per inserire un nuovo record. Per modificare o eliminare un record esistente, identificare e caricare il record corretto prima di eseguire l'operazione. Controllare l'esito prima di ripetere una richiesta: un errore di rete non dimostra necessariamente che una scrittura sia fallita. Aggiornare la consultazione per verificare il dato effettivamente registrato.

I campi con valori predefiniti presentano le opzioni configurate. I campi geografici, immagini e collegamenti dipendono dalla configurazione dell'applicazione; non tutti i campi supportano ogni modalità di visualizzazione. Non alterare la struttura del foglio durante operazioni di modifica dei record.

## 4. Consultazione

Aprire `https://builder.sgbh.org/application/SLUG/viewer.html` oppure scegliere **Consultazione** dalla pagina Gestione dati. Usare filtri e ordinamento delle colonne per individuare i record. Il pulsante **Gestione dati** consente di tornare alla maschera. Nel riquadro di consultazione incorporato il collegamento di ritorno non è necessario.

Filtri e ordinamenti non modificano i valori del foglio. In presenza di paginazione, non dare per scontato che tutti i record siano caricati nel browser. Le viste nominate e salvate (F63) non sono ancora disponibili.

## 5. Personalizzazioni dei campi

In Personalizza, aprire le opzioni di usabilità del campo. Per un campo testuale ordinario modificabile è possibile scegliere una riga singola oppure il testo multilinea, impostando l'altezza iniziale da 2 a 30 righe (valore predefinito 5). Il testo multilinea comporta automaticamente il ritorno a capo nella consultazione. Per gli altri campi compatibili si può impostare separatamente il ritorno a capo. Le istruzioni del campo sono configurabili mediante testo di aiuto.

La larghezza predefinita della colonna è configurabile (60–1200 pixel). Nella consultazione trascinare il bordo della colonna per ridimensionarla. Il pulsante di ripristino riporta alle larghezze predefinite. Il sistema tenta di conservare le larghezze nel browser per applicazione; il proprietario ha accettato la funzionalità con margini residui di miglioramento. Non considerarla una preferenza sincronizzata tra dispositivi. La cancellazione dei dati del browser o una nuova larghezza predefinita può invalidare la preferenza locale.

## 6. Modalità utente semplificata

Per distribuire un'applicazione senza mostrare gli strumenti del costruttore, aggiungere `?mode=user` all'indirizzo. Esempio SWOT collaudato dal proprietario:

- Gestione dati: https://builder.sgbh.org/application/copia-di-swot-modus-rev-1/index.html?mode=user
- Consultazione: https://builder.sgbh.org/application/copia-di-swot-modus-rev-1/viewer.html?mode=user

La navigazione tra le due pagine conserva la modalità. Per riattivare o nascondere le funzioni complete premere **Alt + Shift + D** (alternativa Ctrl + Shift + D, che può essere intercettata dal browser). Il cambio non richiede la rigenerazione. Si possono aprire due schede browser in modalità differenti.

La modalità utente nasconde gli strumenti del costruttore, ma NON modifica le autorizzazioni. Il collegamento alla sola consultazione non garantisce un accesso in sola lettura. Non distribuire dati riservati basandosi sulla sola visibilità grafica.

## 7. Evoluzione dei dati

Se aggiungi colonne, rientra in Personalizza e verifica la struttura rilevata e le preferenze conservate. Per rimozioni, riordini e altre modifiche strutturali, esamina la revisione proposta prima di approvarla. Il versionamento della configurazione non è un backup dei valori fisicamente rimossi da Google Sheets. Non eliminare colonne contenenti dati da conservare senza una strategia di recupero.

## 8. Utilizzo contemporaneo

La consultazione da più finestre è normalmente indipendente. Per applicazioni associate a schede differenti verificare che la sorgente sia corretta. Aggiornare la pagina per vedere modifiche effettuate altrove. Evitare di modificare contemporaneamente lo stesso record: l'ultima scrittura potrebbe sovrascrivere la precedente. La gestione dei conflitti e degli inserimenti simultanei non è ancora collaudata sistematicamente. Anche le modifiche dirette al foglio possono interferire con quelle dell'applicazione.

## 9. Risoluzione dei problemi

- Nuovi pulsanti assenti: rigenerare l'applicazione dopo l'aggiornamento del Builder; ricaricare la pagina.
- Dati non aggiornati: aggiornare la consultazione e controllare il foglio associato.
- Colonne troppo strette: ridimensionare o ripristinare le larghezze; se necessario impostare i valori in Personalizza.
- Home e Personalizza assenti: controllare `mode=user` e usare lo shortcut per tornare alla modalità completa.
- Valori o struttura inattesi: verificare la scheda sorgente e le configurazioni prima di scrivere.

Guida operativa testuale basata sulle funzionalità discusse e collaudate fino a F62. Non è un manuale illustrato verificato schermata per schermata; F56 Personal e F63 sono esclusi dalle funzionalità disponibili di questa release.
