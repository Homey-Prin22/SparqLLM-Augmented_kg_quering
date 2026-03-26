"""_summary_ = "This module contains helper functions for the LLM KG Integration pipeline."
Functions:
    - load_config(config_file: str) -> dict
    - read_file(file_path: str)-> str
    - connect_to_milvus(host: str, port: str) -> None
    - get_templates(
        question: str,
        search_params: dict,
        collection: Collection,
        sentence_transformer: model.dense.SentenceTransformerEmbeddingFunction,
    ) -> List[str]
    - generate_query(
        question: str,
        templates: List[str],
        ontology: str,
        client: InferenceClient,
        llm_model: str,
    ) -> str
    - fix_query(
        templates: List[str],
        question: str,
        query: str,
        client: InferenceClient,
        llm_model: str,
        exception: Exception,
    ) -> str
    - execute_query(
        query: str,
        sparql_wrapper: SPARQLWrapper,
        prefixes: str,
        templates: List[str],
        question: str,
        ontology: str,
        client: InferenceClient,
        llm_model: str,
        count: int = 0,
    ) -> Tuple[bool, Union[str, None], int]
"""

import json
import logging
from huggingface_hub import InferenceClient
from SPARQLWrapper import SPARQLWrapper, JSON
from huggingface_hub import InferenceClient
from pymilvus import connections, Collection, model
from typing import List, Union, Tuple
import pandas as pd


def load_config(config_file: str) -> dict:
    """
    Loads a JSON configuration file.

    Args:
        config_file (str): The path to the JSON configuration file.

    Returns:
        dict: A dictionary containing the configuration settings.
    """
    try:
        with open(config_file, "r") as file:
            config = json.load(file)
            return config
    except FileNotFoundError:
        logging.error(f"Error: The file {config_file} was not found.")
    except json.JSONDecodeError as e:
        logging.error(f"Error: Failed to decode JSON from {config_file}: {e}")
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")


# ------------------------------------------------------------------------


def read_file(file_path: str):
    # Read the Turtle file
    with open(file_path, "r") as file:
        file_content = file.read()
    return file_content


# ------------------------------------------------------------------------


def connect_to_milvus(host: str, port: str) -> None:
    """
    Connect to a Milvus instance using the specified host and port.

    This function establishes a connection to Milvus using the provided host
    and port. If the connection is successful, a log message is created. If it fails,
    an error is logged and the exception is raised.

    Args:
        host (str): The host address of the Milvus server.
        port (str): The port number to connect to the Milvus server.

    Logs:
        - Info log on successful connection.
        - Error log if the connection fails.

    Raises:
        Exception: If the connection to Milvus fails.
    """
    try:
        connections.connect(host=host, port=port)
        logging.info("Connected to Milvus.")
    except Exception as e:
        logging.error(f"Failed to connect to Milvus: {e}")
        raise


# ------------------------------------------------------------------------


def get_templates(
    question: str,
    search_params: dict,
    collection: Collection,
    sentence_transformer: model.dense.SentenceTransformerEmbeddingFunction,
) -> List[str]:
    """
    Retrieve templates matching a question using sentence embeddings.

    Args:
        question (str): The natural language question for which templates are retrieved.
        search_params (dict): Parameters for the search operation.
        collection (Collection): The Milvus collection to search.
        sentence_transformer (model.dense.SentenceTransformerEmbeddingFunction): Transformer model to generate embeddings.

    Returns:
        List[str]: A list of template queries matching the question.
    """
    logging.info("Retrieving templates...")
    embedding = sentence_transformer.encode_queries([question])

    res = collection.search(
        data=embedding,
        anns_field="embeddings",
        param=search_params,
        output_fields=["query"],
        limit=2,
    )
    templates = []
    if res:
        for hits in res:
            for hit in hits:
                templates.append(hit.entity.get("query"))
    else:
        logging.error(f"No hits found for query: {question}")
    return templates


# ------------------------------------------------------------------------


def generate_query(
    question: str,
    templates: List[str],
    ontology: str,
    client: InferenceClient,
    llm_model: str,
) -> str:
    """
    Generate a SPARQL query for a knowledge graph using an LLM.

    Args:
        question (str): The question to be converted into a SPARQL query.
        templates (List[str]): List of SPARQL templates.
        ontology (str): Knowledge graph ontology description.
        client (OpenAIAPI): The OpenAI client for query generation.
        llm_model (str): Model ID of the large language model.

    Returns:
        str: Generated SPARQL query as a string.
    """
    str_templates = "\n".join(
        [
            f"Template {i+1}: ```sparql{template}```"
            for i, template in enumerate(templates)
        ]
    )
    logging.info("Generating query using : %s", llm_model)
    prompt = (
        f"Context: You are a database administrator working with a knowledge graph. with the following ontology:\n ```ttl {ontology}```\n"
        f"Your task is to generate SPARQL queries to retrieve data from the knowledge graph.\n"
        "The queries to generate should be :\n"
        "- The main entity should be declared using the 'a' predicate. for example if the question is 'What is the name of the sensors', in the WHERE clause, the first statement should be '?sensor a sosa:Sensor'\n"
        "- Without prefixes, because they will be added automatically\n"
        "- Pay attention to the select clause, it should contain just the variables defined in the question\n"
        "- Pay attention to the where clause, it's a critical aspect that could throws error. Insert there just the necessary declarations, nothing else\n"
        "- Contains only entities and properties defined in the ontology\n"
        "- Be sure that the entity, properties and relations used in the query, are contained in the ontology\n"
        f"Can you generate the SPARQL query to retrieve data from a knowledge graph "
        f"that answers this question '{question}'?\n"
        f"Use the following templates in generating the final query: {str_templates}\n"
    )
    messages = [{"role": "user", "content": prompt}]
    stream = client.chat.completions.create(
        model=llm_model,
        messages=messages,
        max_tokens=500,
        stream=False,
        seed=20,
    )
    response = stream.choices[0].message.content
    query = "SELECT " + response.split("sparql")[-1].split("```")[0].split("SELECT")[
        -1
    ].replace("\n", " ").replace("\t", " ")
    return query


# ------------------------------------------------------------------------


def fix_query(
    templates: List[str],
    question: str,
    ontology: str,
    query: str,
    client: InferenceClient,
    llm_model: str,
    exception: Exception,
) -> str:
    """
    Fix a SPARQL query based on exception feedback using an LLM.

    Args:
        templates (List[str]): List of SPARQL templates.
        question (str): Question that the query should answer.
        ontology (str): Ontology description of the knowledge graph.
        query (str): The SPARQL query to fix.
        client (InferenceClient): The OpenAI client for query generation.
        llm_model (str): Model ID of the large language model.
        exception (Exception): Exception message from a failed query execution.

    Returns:
        str: Fixed SPARQL query as a string.
    """
    str_templates = "\n".join(
        [
            f"Template {i+1}: ```sparql{template}```"
            for i, template in enumerate(templates)
        ]
    )
    prompt = (
        f"Context: You are a database administrator working with a knowledge graph. with the following ontology:\n ```ttl {ontology}```\n"
        f"Your task is to fix the provided SPARQL query\n"
        "The queries to generate should be :\n"
        "- The main entity should be declared using the 'a' predicate. for example if the question is 'What is the name of the sensors', in the WHERE clause, the first statement should be '?sensor a sosa:Sensor'\n"
        "- Without prefixes, because they will be added automatically\n"
        "- As simple as possible, they will be used for real-time applications\n"
        "- Contains only entities and properties defined in the ontology\n"
        "- Be sure that the entity, properties and relations used in the query, are contained in the ontology\n"
        "Here the query to fix:\n"
        f"```sparql {query}```\n"
        f"It returns the following exception: {exception}\n"
        f"It should retrieve data from a knowledge graph answering the question '{question}'.\n"
        f"Use the following templates in the generation of the final query: {str_templates}\n"
    )
    messages = [{"role": "user", "content": prompt}]
    stream = client.chat.completions.create(
        model=llm_model,
        messages=messages,
        max_tokens=500,
        stream=False,
        temperature=1.5,
    )
    response = stream.choices[0].message.content
    query = "SELECT " + response.split("sparql")[-1].split("```")[0].split("SELECT")[
        -1
    ].replace("\n", " ").replace("\t", " ")
    return query


# ------------------------------------------------------------------------


def execute_query(
    query: str,
    sparql_wrapper: SPARQLWrapper,
    prefixes: str,
    templates: List[str],
    question: str,
    ontology: str,
    client: InferenceClient,
    llm_model: str,
    count: int = 0,
) -> Tuple[bool, Union[str, None], int]:
    """
    Execute a SPARQL query and retry if it fails.

    Args:
        query (str): The SPARQL query to execute.
        sparql_wrapper (SPARQLWrapper): SPARQLWrapper instance for query execution.
        prefixes (str): Prefixes to prepend to the query.
        templates (List[str]): List of SPARQL templates.
        question (str): The question the query should answer.
        ontology (str): Ontology description of the knowledge graph.
        client (InferenceClient): OpenAI client for query generation.
        llm_model (str): Model ID of the large language model.
        count (int, optional): Recursion counter for retries. Defaults to 0.

    Returns:

"""
    try:
        logging.info("Executing query...")
        query = prefixes + query+"limit 10000"
        sparql_wrapper.setQuery(query)
        sparql_wrapper.setReturnFormat(JSON)
        results = sparql_wrapper.query().convert()
        logging.info(f"Query: \n {query.replace('\n', ' ')}")
    except Exception as e:
        logging.error(f"Error executing query: {e}")
        if count < 5:
            query = fix_query(
                templates, question, ontology, query, client, llm_model, e
            )
            logging.info(f"Fixing query for the {count + 1} time")
            return execute_query(
                query,
                sparql_wrapper,
                prefixes,
                templates,
                question,
                ontology,
                client,
                llm_model,
                count + 1,
            )
        else:
            logging.error(f"Failed to execute query: {e}")
            return pd.DataFrame()
    results = results["results"]["bindings"]
    result_dict = []
    for element in results:
        tmp_dict = {}
        for key in element.keys():
            tmp_dict[key] = element[key]["value"]
        result_dict.append(tmp_dict)

    df = pd.DataFrame(result_dict)
    df = df.drop_duplicates()
    return df


# ------------------------------------------------------------------------


def question_answer(
    question: str,
    search_params: dict,
    collection: Collection,
    sentence_transformer: model.dense.SentenceTransformerEmbeddingFunction,
    ontology: str,
    client: InferenceClient,
    llm_model: str,
    sparql: SPARQLWrapper,
    prefixes: str,
) -> Tuple[bool, Union[str, None], int]:
    """
    Perform question answering by generating a SPARQL query and executing it.

    This function retrieves relevant templates based on the question, generates a SPARQL
    query using those templates, and executes the query on a knowledge graph. It returns
    whether the query was successfully executed, the number of entities retrieved (if any),
    and the number of retries performed (if applicable).

    Args:
        question (str): The natural language question to be answered.
        search_params (dict): Parameters for searching templates in the collection.
        collection (Collection): The Milvus collection to search for templates.
        sentence_transformer (model.dense.SentenceTransformerEmbeddingFunction): Transformer model for embedding generation.
        ontology (str): Ontology description of the knowledge graph.
        client (InferenceClient): OpenAI client for generating the SPARQL query.
        llm_model (str): Model ID of the large language model to use.
        sparql (SPARQLWrapper): SPARQLWrapper instance to execute the SPARQL query.
        prefixes (str): Prefixes to be prepended to the generated SPARQL query.

    Returns:
        Tuple[bool, Union[str, None], int]:
            - bool: Indicates if the query was successfully executed.
            - Union[str, None]: The number of entities retrieved, or None if the execution failed.
            - int: The number of retries performed during execution.
    """
    logging.info(f"\nQuestion: {question}\n")
    templates = get_templates(question, search_params, collection, sentence_transformer)
    query = generate_query(question, templates, ontology, client, llm_model)
    result = execute_query(
        query, sparql, prefixes, templates, question, ontology, client, llm_model
    )
    return result, query
