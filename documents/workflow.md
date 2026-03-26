# Project workflow

## To define :

### How to customize the KG for the

### Possible idea ( KGs Prompting)

1. Given a question, i pass to the LLM the representation of the KG as context and i ask to it to give the entities and the relations that are more relevant to the question.
2. I query the KG with the entities and the relations that the LLM gave me.
3. I pass the results to the LLM and i ask to it to give me the answer to the question.

### Alternative idea

Retrieval-Augmented Knowledge Fusion cited in that paper [link](https://ieeexplore.ieee.org/stamp/stamp.jsp?tp=&arnumber=10387715)

### Papers to read

- Motiva scelta del KG rispetto ad altri tipi di database, che offre prestazioni migliori
  J. Sequeda, D. Allemang, B. Jacob, A Benchmark to
  Understand the Role of Knowledge Graphs on Large
  Language Model’s Accuracy for Question Answering
  on Enterprise SQL Databases, 2023. ArXiv:2311.07509
  [cs].

### Get facts from the KG

### how to pass the knowledge graph to the LLM

### Filtraggio delle informazioni

- Jimmy Lin, Rodrigo Nogueira, and Andrew Yates. 2021.
  Pretrained Transformers for Text Ranking: BERT and
  Beyond. Synthesis Lectures on Human Language
  Technologies. Morgan & Claypool Publishers.

### Interpretazione dei risultati

- Barlas Oguz, Xilun Chen, Vladimir Karpukhin,
  Stan Peshterliev, Dmytro Okhonko, Michael Sejr
  Schlichtkrull, Sonal Gupta, Yashar Mehdad, and
  Scott Yih. 2022. Unik-qa: Unified representations
  of structured and unstructured knowledge for open-
  domain question answering. In Findings of the As-
  sociation for Computational Linguistics: NAACL.
  Association for Computational Linguistics.

### How to evaluate the resultsFiltraggio delle informazioni

- Rouge-N
- Rouge-L

### How to improve the performance
