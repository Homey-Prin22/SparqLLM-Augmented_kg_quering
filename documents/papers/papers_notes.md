# Notes on papers read

## A BENCHMARK TO UNDERSTAND THE ROLE OF KNOWLEDGE GRAPHS ON LARGE LANGUAGE MODEL’S ACCURACY FOR QUESTION ANSWERING ON ENTERPRISE SQL DATABASES

Propone una soluzione zero-shot per rispondere a domande su database SQL/KG.
Non molto utile nel mio caso, tuttavia potrebbe essere utile in futuro, specialmente perché fornisce del codice utile.

- **Goal**: Reduce allucinations in LLMs, by integrating KGs
- **Method**:
  - **KG**: Extracted from SQL database
  - **LLM**: GPT-4
  - **Approach**: SPARQL Zero-shot Prompt :  
     Given the OWL model described in the following TTL file:
    INSERT OWL ontology
    Write a SPARQL query that answers the question. The data for your query is available in a SERVICE identified by mapped.  
     Do not explain the query. return just the query, so it can be run verbatim from your response.
    Here’s the question:
    "INSERT QUESTION"
- **Benchmarks**:  
   Correctness of the queries returned by the model

## Efficient One-Pass End-to-End Entity Linking for Questions

They fine-tune a pre-trained language model (BERT) to get the relevant entities and answer the question.

- **Goal**:
- **Method**:
- **Benchmarks**:

## Knowledge Graphs as Context Sources for LLM-Based Explanations of Learning Recommendations

Spiega in maniera molto approssimativa come integrare un KG in un LLM per fornire un percorso di apprendimento personalizzato.
Fornisce un idea generale, ma non è molto dettagliato, soprattutto per quanto riguarda gli aspetti pratici.

- **Goal**: Mitigate hallucinations in LLMs and enrich the explanations with factual knowledge
- **Method**:
  - **KG**: Extracted from Wikidata
  - **LLM**: GPT-4
  - **Approach**:  
     Don't go in depth about how to retrieve the knowledge from the KG.  
    Every step is supervised by a human expert, which we would avoid
    - **Structure of the query**:
      - **Body**: User question
      - **Context**:
        1.  The role that the model assumes when answering a user’s query,e.g., answering as a teacher.
        2.  Required definitions that are needed to understand the terminology, especially in the cases where the domain-specific meaning of a word differs from general meaning.
        3.  The information from semantically connected LOs in the KG, which is provided to the model in the form of “supporting content” in the query’s context.  
            The model’s role and terminology definitions are also influenced by a direct input from the domain experts, who can set the pedagogical and domain related guidelines for the model.
- **Evaluation**: - **ROUGE score**:

## Knowledge-Consistent Dialogue Generation with Knowledge Graphs

They propose a method to generate a dialogue that is consistent with the knowledge in a KG.
THey use different Neural Networks to get relevant entities from the KG and generate the response based on these information.

- **Goal**: Generate a dialogue that is consistent with the knowledge in a KG
- **Method**:

  - **Problem Definition** Define the probability of an answer given a question and a KG
  - **Get relevant entities**:
    1. Use GNN-based triplet embedding to rappresent all triplets in the KG in the same way as the question.
    2. Use a PLM for question embedding
    3. Define $p_\phi(Z|x)$ is an output distribution of the context-relevant subgraph retriever. to define the probability that the subgraph Z is relevant to the question x.

- **Benchmarks**:

## Knowledge-Augmented Language Model Prompting for Zero-Shot Knowledge Graph Question Answering

Spiega nel dettaglio come integrare un KG in un LLM per rispondere a domande, evitando allucinazioni.
Ottimo paper, da prendere in considerazione per idee future su come effettuare operazioni specifiche.
Da qui ho estratto diversi altri paper da leggere
Preso diverse idee da qui

- **Goal**: inject the knowledge from the external KG at inference phase
- **Method**:
  - **Entities extraction**:  
    Existing entity linking techniques (Scalable zero-shot entity linking,Efficient One-Pass End-to-End Entity Linking for Questions, Refined: Zero shot entity linking)
  - **Knowledge Verbalization**:  
    Concatenating the subject, relation, and object texts in the triple, which we observe works well in LM prompting.
    For instance, one triple (Lady Susan,written by, Jane Austen) is used as is: "(Lady Susan,written by, Jane Austen)"
  - **Knowledge Injection**: They are passed to the model as context
  - **Knowledge Filtering**:  
    For the verbalized triple and the question, they first embed them onto the representation space with off-the-shelf sentence embedding models for text retrieval (Song et al., 2020; Karpukhin et al., 2020; Xiong et al., 2021), and then calculate their similarities (MPNet)
  - **Approach**:
- **Evaluation**:

## Mitigating Large Language Model Hallucinations via Autonomous Knowledge Graph-Based Retrofitting

Spiega come utilizzare un KG per ridurre le allucinazioni di un LLM.
Fornisce una spiegazione molto dettagliata per integrare un KG in un LLM. Si focalizza sulla correzione delle risposte di un LLM basandosi su un KG.
KGR presents a LLMs-based framework to autonomously extract, validate and refine factual statements within the initial draft responses without any manual efforts.  
specifically, given an input query and a draft response generated by the LLM that entails the reasoning process of how LLM resolves this problem, KGR will request a LLM to extract factual claims in the reasoning process that require verifying by KGs. As shown in Figure 1, given the draft response “Fred´ eric Chopin’s father is Nicolas Chopin, he ´ was born on June 17, 1771.”, the claim extraction step will generate factual claims in it like “Fred´ eric Chopin’s father ´ is Nicolas Chopin” and “Nicolas Chopin was born on June 17, 1771”. Then, KGR will identify critical entities in the extracted claims, retrieve relevant factual triples from knowledge graph about the entities, and use a LLM-based fact selector to identify fact triples relevant to the draft response. Subsequently, the retrieved factual knowledge is utilized to compare with the previously extracted factual claims from the draft to verify their correctness. Finally, LLMs are asked to retrofit the draft in accordance with the outcomes of factual verification.

USELESS SINCE IS THE LLM THAT EXTRACTS THE CLAIMS AND ENTITIES AND QUERY FOR THE KG.
I took from here the idea of slicing the question in claims.

## Open Domain Question Answering with A Unified Knowledge Interface

USELESS SINCE THEY FINE-TUNE THE LLM TO EXTRACT INFORMATION FROM THE KG.

- **Goal**: Use the data-to-text method as a means for encoding structured knowledge for ODQA
- **Method**:
- **Approach**:
- **Evaluation**:

## ReFinED: An Efficient Zero-shot-capable Approach to End-to-End Entity Linking

- **Goal**:
- **Method**:
- **Approach**:
- **Evaluation**:

## RHO (ρ): Reducing Hallucination in Open-domain Dialogues with Knowledge Grounding

Spiega come utilizzare un KG per ridurre le allucinazioni in un dialogo.
Da rileggere bene per capire cos'è e come funziona RHO e tutto il sistema, in quanto è molto complesso.
Fornisce diverse linee guida su come integrare conoscenze strutturate in un LLM.
Tuttavia effettua fine tuning su un modello già pre-addestrato.

- **Goal**:
- **Method**:
- **Approach**:
- **Evaluation**:

## StructGPT: A General Framework for Large Language Model to Reason over Structured Data

CODICE: [github](https://github.com/RUCAIBox/StructGPT)

Articolo molto interessante che spiega come integrare un KG in un LLM per rispondere a domande.
Fornisce una spiegazione molto dettagliata, da rileggere in caso di necessità.
Preso diverse idee da qui

- **Goal**:
- **Method**:
- **Approach**:
- **Evaluation**:

## Open Domain Question Answering Using Early Fusion of Knowledge Bases and Text

Molto utile, offre un approccio simile a page rank per identificare le entità più rilevanti che potrebbero rispondere ad una domanda.
Da rileggere bene la parte su GRAFT-Nets, in quanto è molto interessante.

- **Goal**:
- **Method**:
- **Approach**:
- **Evaluation**:

## APPROXIMATE NEAREST-NEIGHBOR NEGATIVE CONTRASTIVE LEARNING FOR DENSE TEXT RETRIEVAL

Interesting paper that explains how to retrieve the most relevant documents for a given query.
It uses a negative contrastive learning to obtain the most relevant documents.
But it is quite complex to implement and understand. In addition it is related to text retrieval, not to KGs.
But it could be a good starting point to understand how to retrieve the most relevant entities from a KG. and can be adapted to kgs incase of need.

- **CODE**: [github](https://github.com/microsoft/ANCE)
- **Goal**: Obtain the most relevant documents for a given query
- **Method**:
  1. Represents the set of documents in a dense vector space. They use a pre-trained LLM to obtain the embeddings of the documents.
  2. Use a negative contrastive learning to obtain the most relevant documents. Specifically, they use an approximate nearest-neighbor search to find the most relevant documents.

## A review on the attention mechanism of deep learning

They explain the attention mechanism in deep learning, from a theoretical point of view. They also analyze the structure of the encoder-decoder and possible applications of this method. It's interesting and can be used in case of i will decide to use this method to extract the key-words

- **Goal**:
- **Method**:
- **Approach**:
- **Evaluation**:

## Dense Passage Retrieval for Open-Domain Question Answering !!!!!!!!!!!!!!!

Most interesting paper that explains how to retrieve the most relevant documents for a given query.

- **Goal**: Obtain the most relevant documents for a given query
- **Method**:
  1. Encode the documents and the question using a pre-trained LLM. 3 solutions:
  1. Use BERT and take the representation at the [CLS] token as the output, so d = 768
  1. Using FAISS library to encode the documents and the question in a dense vector space
  1. Training the encoders so that the dot-product similarity (Eq. (1)) becomes a good ranking function for retrieval is essentially a metric learning problem (Metric learning: A survey. Foundations and Trends in Machine Learning)
  1. Get the top-k most relevant documents using the dot-product similarity
  1. Sent the question and k document to the llm for answering

## DyKgChat: Benchmarking Dialogue Generation Grounding on Dynamic Knowledge Graphs

Quite interesting the multi-hop reasoning but it is not useful for me.
it perform fine tuning on the LLM to extract the entities and relations from the KG.

- **Goal**:
- **Method**:
- **Approach**:
- **Evaluation**:

## SPBERT: An Eﬃcient Pre-training BERT on SPARQL Queries for Question Answering over Knowledge Graphs

Interesting paper that finetune BERT for the task of generating SPARQL queries from a question.
It is useful for the dataset used, which is available on kaggle.
In addition, i can use the same metrics to evaluate my solutions.

## Translating Natural Language Queries to SPARQL

It isn't actually a paper, but a master thesis, but it is very interesting.
I got from here the idea of reformatting the question in a more formal, clear and structured way.
In order to facilitate the creation of the query.
It trains a model to translate a question in natural language to a SPARQL query.
It is very clear and specific, it explains in details the model creations and there are a lot of tools or information that could be useful for me.

## Leveraging small language models for Text2SPARQL

Very useful, firstly it is an actual paper( published on May 2024), secondly it performs the same task as me (SPARQL query generation).
It gives a lot of suggestions on the models to use, the dataset building and the evaluation metrics.
[CODE FOR FINE-TUNING LLM](https://github.com/AKSW/LMs4Text2SPARQL/tree/main)

## Experiments with text-to-SPARQL based on ChatGPT

This paper shows different approaches to retrieve the most relevant entities from a KG.
Some of them are very simply, others more interesting.
To review for ideas on SPARQL query generation.
