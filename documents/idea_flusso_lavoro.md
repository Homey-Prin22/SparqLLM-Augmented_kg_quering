# Integrazione tra Large Language Models (LLMs) e Knowledge Graphs

## Processo di integrazione dei Knowledge Graphs nei Large Language Models durante la fase di inferenza:

### Schema generico del processo, comune a tutte le soluzioni:

1.  **Input :** Domanda dell'utente
2.  **Divisione domanda in claims :** Divido la domanda in claims, ovvero frasi. e.g. "Quando è nato il padre di Manzoni?" -> [1."Chi è il padre di Manzoni?", 2."Quando è nato il padre di Manzoni?"]
3.  **Estrazione delle entità e delle relazioni :** Passo ogni claim, si estraggono le entità e le relazioni più rilevanti per la domanda.
4.  **Generazione query :** Per ogni claim, si genera una query da passare al KG, con le entità e relazioni ottenute.
5.  **Query al KG :** Si eseguono le query al KG con le entità e le relazioni ottenute per ottenere i fatti.
6.  **Filtraggio delle informazioni :** Applico un filtro sulle informazioni ottenute dal KG per ottenere solo i fatti più rilevanti per fornire una risposta.
7.  **Passaggio delle informazioni al LLM :** Passo i fatti ottenuti dal KG al LLM come contesto per ottenere la risposta.
8.  **Output :** il LLM fornisce la risposta alla domanda dell'utente.

### Possibili soluzioni

#### Soluzione 1:

Consiste in un approccio molto semplice, in cui effettuo una serie di one-shot question answering, per ottenere gli argomenti della query da passare al KG.
Nello specifico, si divide la domanda in claims, si passa ogni claim al LLM per estrarre entità e relazioni per la query.
Poi, effettuo la query al KG e passo i risultati al LLM, come contesto, per ottenere la risposta.
Approccio molto semplice, ma che da buoni risultati.
Vorrei comunque un metodo che mi permetta di controllare meglio il processo di estrazione degli argomenti, e la pertinenza delle informazioni ottenute dal KG.
Approccio seguito in [Mitigating Large Language Model Hallucinations via Autonomous Knowledge Graph-Based Retrofitting](documents/papers/read/general/Mitigating%20Large%20Language%20Model%20Hallucinations.pdf).

#### Soluzione 2:

Consiste nell'effettuare sempre qualche domanda one-shot al LLM per ottenere le entità e le relazioni più rilevanti per la domanda, sempre dividendo la domanda in claims.
Poi, basandosi su queste informazioni, applicare un Topic Sensitive Page rank sul KG che assegna ad ogni nodo un punteggio di rilevanza rispetto alla domanda.
Basandosi su questo indice, estraggo solo le n-triple più rilevanti per la domanda, e le passo al LLM come contesto per la risposta.
Questo approccio ha anche del codice già pronto, che potrei utilizzare per velocizzare il processo.
Approccio parzialmente seguito in [Open Domain Question Answering Using Early Fusion of Knowledge Bases and Text](documents/papers/read/1_get_KG_Info/Open%20domain%20question%20answering%20using%20early%20fusion%20of%20knowledge%20bases%20and%20text.pdf).

#### Soluzione 3: ???

0. **Rappresentazione vettoriale KG:????**
   Rappresentare il KG in forma vettoriale, per poter effettuare operazioni di similarità tra le entità.
1. **Input :**
   Domanda dell'utente
2. **Divisione domanda in claims :**
   Estraggo le parole chiave dall'input tramite meccanismo di attenzione(Keyword analysis).
3. **Estrazione delle entita e relazioni :**
   Calcolo la similarità tra le parole chiave e le entità/relazioni del KG, per estrarre le entità/relazioni più rilevanti per la domanda, e.g. Cosine Similarity, Jaccard Similarity, etc.

#### Soluzione 4:

in accordo con [Knowledge-Augmented Language Model Prompting for Zero-Shot Knowledge Graph Question Answering](documents/papers/steps/3.%20information%20filtering/Knowledge-Augmented%20Language%20Model%20Prompting.pdf)

1. **Claims Extraction**:
   Divido la domanda in claims.
2. **Entities extraction**:
   Existing entity linking techniques (Scalable zero-shot entity linking,Efficient One-Pass End-to-End Entity Linking for Questions, Refined: Zero shot entity linking)
3. **Knowledge Verbalization**:
   Concatenating the subject, relation, and object texts in the triple, which we observe works well in LM prompting.
   For instance, one triple (Lady Susan,written by, Jane Austen) is used as is: "(Lady Susan,written by, Jane Austen)"
4. **Knowledge Injection**:
   They are passed to the model as context
5. **Knowledge Filtering**:
   For the verbalized triple and the question, they first embed them onto the representation space with off-the-shelf sentence embedding models for text retrieval (Song et al., 2020; Karpukhin et al., 2020; Xiong et al., 2021), and then calculate their similarities (MPNet)

#### Soluzione 5:
 Da affinare in accordo con Dense Passage Retrieval for Open-Domain Question Answering
1. **Input :**
   Domanda dell'utente
2. **Divisione domanda in claims :**
   Estraggo le parole chiave dall'input tramite meccanismo di attenzione(Keyword analysis).
3. **Estrazione delle entita e relazioni :**
   Utilizzo le parole chiave per effettuare una query al KG, e ottenere un subgraph potenzialmente rilevante per la domanda.
4. **Identificazione entità più rilevanti :**
   Utilizzo un indice di similarità tra le entità del subgraph e le parole chiave per identificare le entità più rilevanti per la domanda.
5. **Knowledge injection :**
   Passo le entità più rilevanti al LLM come contesto per ottenere la risposta.
