# Thesis Project Management

## Table of Contents

1. [TODO](#todo)
2. [DONE](#done)
3. [NOTES](#notes)
   1. [Creazione del Knowledge Graph](#creazione-del-knowledge-graph)
   2. [Generazione Query SPARQL](#generazione-query-sparql)
4. [SOLUTIONS](#solutions)
   1. [Data Preprocessing](#data-preprocessing)
   2. [Knowledge Graph Creation](#knowledge-graph-creation)
   3. [Query Generation](#query-generation)
   4. [Solution 4: Fine-Tuning](#solution-4-fine-tuning)
5. [RESOURCES](#resources)

# TODO

- ottimizzare retirvier facendo l'embedding della descrizione della query e non della query stessa
- provare con modelli multimodali (descrizione + query)
- generare 50-100 coppie di domanda-query per il dataset di validazione-test
- creare uno script per testare la soluzione. QUando sono sicuro che funziona sentire il prof per effettuare i test in laboratorio.
- Sentire Marco per la creazione del dataset di validazione 
## 1. Creare templates di query per il dataset di validazione e metterle in un database vettoriale

I template sono stati creati, bisogna valutare che siano effettivamente utili, tramite test successivi.
Eventualmente modificarli.

## 2. Prendere le domande utente ed ottenere la rappresentazione vettoriale, tramite LLMs

Per effettuare ciò devo informarmi su che modello, di sentence embedding, utilizzare ed anche scegliere le metriche di similarità da utilizzare.
Già tutto pronto, basta capire qual'è il modello migliore da utilizzare, o in caso di più modelli capire come scegliere il migliore.
Una possibile soluzione è quella di modificare il dataset, introducendo un'ulteriore colonna contenente il template corretto. E scegliere il migliore modello come quello, la cui rappresentazione vettoriale della domanda utente massimizza l'indice di similarità con il template corretto.
Quindi ora devo:

- Fare ricerche per capire qual'è il modello o i modelli migliori da utilizzare
- Se ottengo un solo modello da utilizzare, devo implementare il codice per ottenere la rappresentazione vettoriale delle domande utente e caricarlo nel database vettoriale
- Se ottengo più modelli da utilizzare:
  - modificare il dataset, introducendo un'ulteriore colonna contenente il template corretto
  - implementare il codice per ottenere la rappresentazione vettoriale delle domande utente e caricarlo nel database vettoriale
  - implementare il codice per calcolare l'indice di similarità tra la rappresentazione vettoriale delle domande utente e il template corretto
  - implementare il codice per scegliere il modello migliore, definito come quello la cui rappresentazione vettoriale della domanda utente massimizza l'indice di similarità con il template corretto

## 3. Ottenere le entità più rilevanti per la domanda utente, tramite LLMs e ER detection (Ulteriore complicazione della fase 2)

## 3. Applicare metriche di similarità tra le domande utente e le query generiche per ottenere le query più simili


# DONE

## 1. Creare flusso di creazione del knowledge graph partedo dal CSV.

Aspetti da considerare:

- guardare mail prof per creare file mapping
- Il flusso deve essere indipendente dal tipo di ontologia utilizzata. Nel senso che deve essere possibile cambiare ontologia senza dover cambiare il flusso.
- Il flusso deve essere il più automatizzato possibile. - Il flusso deve essere solido e robusto.

## 5. sistemare il KG in modo che sia concorde con SemIoE

[LINK](https://ieeexplore.ieee.org/document/10663360)
Effettuato, il KG è stato creato in accordo con l'ontologia SemIoE.
La descriIone dettagliata è reperibile a questo [Dcoumento](../kg-creation/ontology-description.md)

# NOTES

## Creazione del Knowledge Graph

Per quanto riguarda la traduzione tra un dataset e un grafo RDF, esistono varie soluzioni:

- usare un file di mapping in un linguaggio come RML (o R2RML per db relazionali): puoi ottenere un grafo materializzato (il file RDF) o un grafo virtuale (diversi triplestore supportano questo linguaggio);
- usare strumenti di allineamento come OpenRefine o simili, in cui allinei i singoli valori di una colonna a istanze di una classe di riferimento
- usare strumenti custom: ti definisci la traduzione a mano con regole tue.

Per la gestione dei dati la cosa più semplice è quella di usare una libreria (ad esempio rdflib per Python) per caricare un grafo RDF da file e gestirlo tutto in RAM. Opzionalmente alcune librerie consentono di salvare su disco.
Naturalmente, questa soluzione è limitata a casi piccoli che non hanno richieste particolari sui tempi di accesso (essenzialmente perché rdflib non spicca in velocità), per cui per casi più realistici è meglio usare un triplestore (es: GraphDB, OpenVirtuoso, StarDog, ecc..) che sono ottimizzati per il query answering. Ce ne sono moltissimi, tra opzioni commerciali e libere. In questo caso, l'aggiunta di triple e la loro lettura saranno query SPARQL.

## GENERAZIONE QUERY SPARQL

L'idea iniziale è di sfruttare il LLM e l'ontology per creare la query SPAQL da passare al KG. In seguito, bisogna fare il parsing della risposta del KG e passarla al LLM per la generazione del testo.
Considerando che l'operazione più delicata e complessa è la generazione della query SPARQL, si potrebbe utilizzare un LLM più complesso e performante, come GPT-4, LLAMA, etc. Inoltre questa operazione potrebbe essere svolta sfruttando dei servizi cloud, come OpenAI, per sfruttare la potenza di calcolo e la quantità di dati a disposizione, dato che in questa fase non vengono pubblicati dati sensibili o proprietari, ma serve solo l'ontologia.
Tuttavia, nonostante l'utilizzo di modelli complessi, come CHAT-GPT 4, LLAMA, BERT, etc. Sembra che nessuno di questi è in grado di generare query SPARQL direttamente eseguibili, presentano tutte diversi errori sia di sintassi che di semantica.
Per ovviare a questo problema, sono state pensate due soluzioni:

- Anziché generare la query SPARQL in un singolo passaggio, si potrebbe applicare un approccio iterativo in cui si potrebbe generare la query SPARQL in più passaggi.Da definire l'approccio iterativo:

  - Si potrebbe chiedere di generare la query al primo tentativo, e, in caso di errore, chiedere di correggere la query, e ripetere il processo fino a quando non si ottiene una query corretta.
  - Oppure si potrebbe chiedere di generare la query in più passaggi, in cui ad ogni passaggio si chiede di generare una parte della query, e si va avanti fino a quando non si ottiene la query completa(Quindi prima si chiede di definire i prefissi, poi la SELECT, poi il WHERE, etc.).

- Altra soluzione, molto più complessa consiste nell' effettuare fine-tuning di un modello pre-addestrato, come GPT-4, LLAMA, etc. per generare query SPARQL. Questo approccio richiede una grande quantità di dati etichettati, e una grande potenza di calcolo, ma potrebbe essere la soluzione più performante e precisa.

# SOLUTIONS :

## DATA PREPROCESSING

Prima di caricare i dati nel triplestore, è necessario eseguire un preprocessing dei dati, in modo da garantire la correttezza e la completezza del grafo RDF. In particolare, è necessario eseguire i seguenti passaggi:

1. **Normalizzazzione delle date:**  
   Tutte le date sono state convertite nel formato ISO 8601, in modo da garantire la correttezza e la compatibilità con gli standard.
2. **Normalizzazzione delle unità di misura:**
   Dato che le misurazioni senza unità di misura hanno nel campo 'Unit' il valore 'Nan', si è scelto di sostituire questo valore con 'Dimensionless', in modo da garantire la correttezza e la completezza del grafo RDF e non confondere i valori senza unità di misura con i valori mancanti.
3. **Formattazzione della colonna 'Quality':**
   Dato che tutte le misurazioni contengono nel campo 'quality' il valore 'Qualità della misura:', si è scelto di rimuovere questo valore, in quanto ridondante e non significativo, mantenendo solo il valore della qualità della misura.

## KNOWLEDGE GRAPH CREATION

Per la generazione del knowledge graph partendo da un dataset CSV, si è scelto di utilizzare il linguaggio RML, in quanto permette di definire un mapping tra un dataset e un grafo RDF in maniera semplice e intuitiva. Inoltre, RML permette di creare un grafo materializzato, che può essere salvato su disco, o un grafo virtuale, che può essere interrogato tramite query SPARQL.

Per ottenere ciò, sono stati seguiti i seguenti passaggi:

1. Definizione dell'ontologia:
   Prima di creare il file RML, è stato necessario definire un ontologia, ossia la struttura logica del grafo. Per motivi di compatibilità è stato scelto di utilizzare la struttura di Semantic Sensor Network (SSN), in quanto è una ontologia ben strutturata e supportata da molti strumenti, ed è ideale per rappresentare i dati provenienti da sensori. L'ontologia SSN è stata definita in un file OWL utilizzando il linguaggio Turtle, in cui sono state definite le classi, le proprietà e le relazioni tra le classi, in particolare quelle personalizzate per il progetto. Per completezza sono stati definiti i valori limite per ogni misura, in modo da identificare i valori anomali. Queste thresholds sono state definite come i limiti dell'intervallo di confidenza del 95% per ogni misura.

2. Creazione del file RML:
   Il file RML è stato creato in accordo con l'ontologia, in modo da mappare i campi del dataset CSV alle classi e alle proprietà dell'ontologia. In particolare, sono state definite le triple map, che mappano le righe del dataset alle istanze delle classi dell'ontologia, e le logical source, che definiscono il dataset di partenza. Inoltre, sono state definite le predicate object map, che mappano i campi del dataset alle proprietà delle classi dell'ontologia. Per completezza, sono state definite le reference map, che permettono di mappare le relazioni tra le istanze delle classi.

3. Generazione del grafo RDF:
   Per generare il grafo RDF è stato utilizzato il tool RMLMapper, che permette di eseguire il mapping definito nel file RML e di generare un grafo RDF in formato Turtle. Il grafo RDF è stato salvato su disco in un file con estensione .ttl, in modo da poter essere interrogato tramite query SPARQL.
   Dato che il tool è scritto in Java, ed ha molte limitazioni, si è resa necessaria la definizione di funzioni (Python) di supporto, in modo da automatizzare il processo di generazione del grafo RDF. Da notare la necessità di dividere il file CSV in diversi file più piccoli, in quanto il tool non ha una gestione efficiente della memoria, e tende a riempire la memoria heap con file di grandi dimensioni.

4. Caricamento del grafo RDF in un triplestore:
   Per interrogare il grafo RDF è stato necessario caricarlo in un triplestore, in particolare è stato scelto di utilizzare GraphDB, in quanto è un triplestore open source, ben supportato e performante. Il grafo RDF è stato caricato in GraphDB tramite una funzione Python che utilizza le API REST del triplestore. Una volta caricato il grafo, è stato possibile interrogarlo tramite query SPARQL, in particolare sono state eseguite query per verificare la correttezza del grafo e per estrarre informazioni specifiche.

Per semplicità è stata creata una 'libreria' Python che permette di eseguire tutti i passaggi. In modo da facilitare il caricamento di nuovi dataset all'interno del triplestore.

## QUERY GENERATION

Per la valutazione delle varie soluzioni si potrebbe utilizzare il seguente [dataset di validazione](https://www.kaggle.com/datasets/thedevastator/unlock-smarter-querying-with-lc-quad-2-0)

### SOLUTION 1: ONE-SHOT GENERATION

In questa soluzione, si chiede direttamente al modello di generare la soluzione completa in un solo passaggio, passandogli come input la domanda dell'utente e l'ontologia. Sono stati testati diversi modelli, nello specifico:

- 'gemma-2b-it'
- 'Chat-GPT-4o'
- 'bert-uncased'

**Risultati :**  
Nessuno di questi modelli è stato in grado di generare direttamente una query SPARQL corretta ed eseguibile. In particolare, i modelli hanno presentato diversi errori sia logici che di semantica.

### SOLUTION 2: ITERATIVE QUERY CORRECTION

## TODO!!!!!!!!!!!

Dato che i modelli non sono in grado di generare la query in un solo passaggio, si è pensato di adottare un approccio iterativo, in cui si chiede al modello di generare la query in più passaggi. In particolare, si chiede al modello di generare la query, la si esegue, ed in caso di errore, si chiede al modello di correggere la query. Questo processo viene ripetuto fino a quando non si ottiene una query corretta ed eseguibile.

**Risultati :**

### SOLUTION 3: MULTI-STEP QUERY GENERATION

Un altra soluzione consiste nel chiedere di generare la query in più passaggi, in cui ad ogni passaggio si chiede di generare una parte della query, e si va avanti fino a quando non si ottiene la query completa. In particolare, si chiede al modello di generare i prefissi, la SELECT, il WHERE, etc.

**Risultati :**

### SOLUTION 4: IMPROVE THE QUESTION

TO Apply as support for the other solutions, where the model is able to generate a syntactically correct query, but it doesn't returns the expected results.

Another observation is that the models are not able to generate the correct query because the question is not well posed, it could be unclear or ambiguous. In this case, we can employ a model to improve the question, in such a way that it is written in a more formal and technical way, so that it is clear and unambiguous.
La domanda utente potrebbe essere trasformata in uno pseudo-grafo come fatto in [Questo articolo](documents/papers/steps/query-generation/TransformingNaturalLanguageQuerytoSPARQLforSemanticInformation-IJETT-V41P263.pdf) e passato al modello per la generazione della query SPARQL.

### SOLUTION 5: FINE-TUNING

Un'altra soluzione, molto più complessa, consiste nell'effettuare fine-tuning di un modello pre-addestrato, come GPT-4, LLAMA, etc. per generare query SPARQL. Questo approccio richiede una grande quantità di dati etichettati, e una grande potenza di calcolo, ma potrebbe essere la soluzione più performante e precisa.

# RESOURCES
