# Proposta Integrazione tra Large Language Models (LLMs) e Knowledge Graphs

## Rappresentazione Knowledge Graph e domanda utente

L'idea è di rappresentare tutte le triplette (head, relation, tail) di un Knowledge Graph (KG), ed anche la domanda effettuata dall'utente, in una forma vettoriale. Una volta rappresentati in forma vettoriale, è possibile calcolare la similarità tra le triplette e la domanda utente, trovando così quelle più rilevanti per rispondere alla domanda. Per fare ciò si possono utilizzare diversi approcci, tra cui:

1. **Pre-trained LLM**: Utilizzo di un LLM pre-addestrato per rappresentare in forma vettoriale le triplette e la domanda. Ad esempio, come fatto in [Dense Passage Retrieval for Open-Domain Question Answering](https://arxiv.org/abs/2004.04906), utilizzando il modello BERT e prendendo la rappresentazione dal token CLS.
2. **Encoder**: Addestramento di un encoder in modo che la similarità diventi una buona funzione di ranking per il recupero delle informazioni, essenzialmente un problema di metric learning. L'obiettivo è creare uno spazio vettoriale tale che coppie rilevanti di domande e passaggi abbiano una distanza minore (ovvero, una similarità maggiore) rispetto a quelle irrilevanti, imparando una funzione di embedding migliore.

3. **Pre-trained Sentence Transformers models**: Utilizzo di modelli pre-addestrati per trovare la rappresentazione vettoriale ottimale che massimizza specifici indici di similarità tra le frasi di input. Ad esempio, i modelli disponibili su [sentence-transformers](https://www.sbert.net/docs/sentence_transformer/pretrained_models.html).

## Identificazione delle entità e relazioni più rilevanti

Una volta rappresentate le triplette e la domanda in forma vettoriale, si può calcolare la similarità tra le triplette e la domanda utente. Per fare ciò si possono utilizzare diversi metodi, tra cui:

1. **Dot-product**: Calcolare il prodotto scalare tra la rappresentazione della domanda e la rappresentazione delle triplette.
2. **Cosine similarity**: Calcolare la similarità coseno tra la rappresentazione della domanda e la rappresentazione delle triplette.
3. **Euclidean distance**: Calcolare la distanza euclidea tra la rappresentazione della domanda e la rappresentazione delle triplette.

## Passaggio delle informazioni al LLM

Una volta identificate le N triplette più rilevanti, queste possono essere passate al LLM per ottenere la risposta alla domanda. È stato dimostrato che è sufficiente passarle al LLM in forma testuale e come contesto della domanda.

## Possibili miglioramenti

Dato che potrebbe essere dispendioso ottenere la rappresentazione vettoriale di tutte le triplette del KG e calcolare ogni volta la similarità tra la domanda e tutte le triplette, si potrebbe prima estrarre un sottografo del KG che contiene solo le entità e le relazioni più rilevanti per la domanda. Una possibile soluzione consiste nell'estrarre le parole chiave dalla domanda. Una volta ottenute le parole chiave, si possono effettuare diverse query al KG per ottenere tutte le possibili entità e relazioni che potrebbero essere rilevanti. Infine, si trasforma il sottografo e la domanda in forma vettoriale e si calcola la similarità tra la domanda ed ogni passaggio , in modo da ottenere le N triplette più rilevanti per la domanda.
