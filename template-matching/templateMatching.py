from utils import *
import json
from pymilvus import model
import logging


def load_configs(config_path):
    """
    Load the configuration settings from a JSON file.

    This function reads the 'config.json' file to extract important settings such as:
    - Database URL
    - Database port
    - Collection name
    - Embedding model name
    Args:
        config_path (str): The path to the configuration file.
    Returns:
        tuple: A tuple containing the database URL (str), database port (int),
               collection name (str), and model name (str).
    """
    config = json.load(open(config_path))

    db_url = config["db_url"]
    db_port = config["db_port"]
    collection_name = config["collection_name"]
    model_name = config["embedding_model"]

    return db_url, db_port, collection_name, model_name


def get_collection_model(db_url, db_port, collection_name, model_name):
    """
    Connect to Milvus and retrieve the collection along with the embedding model.

    This function:
    - Connects to a Milvus instance using the given `db_url` and `db_port`.
    - Loads the specified collection from Milvus.
    - Initializes a sentence embedding model based on the `model_name`.

    Args:
        db_url (str): The URL of the Milvus database.
        db_port (int): The port to access the Milvus database.
        collection_name (str): The name of the Milvus collection.
        model_name (str): The name of the embedding model to use (e.g., 'all-MiniLM-L6-v2').

    Returns:
        tuple: A tuple containing:
            - collection (Collection): The loaded Milvus collection object.
            - sentence_transformer (SentenceTransformerEmbeddingFunction):
              The embedding model initialized for text encoding.
    """
    # Establish connection to Milvus database
    connect_to_milvus(db_url, db_port)

    # Initialize sentence transformer model
    sentence_transformer = model.dense.SentenceTransformerEmbeddingFunction(
        model_name=model_name,  # Specify the embedding model to use
        device="cpu",  # Specify device, can be 'cpu' or 'cuda:0'
    )

    # Load the collection from Milvus
    collection = Collection(collection_name)
    collection.load()

    return collection, sentence_transformer


def search(collection, sentence_transformer, query, top_k, metric_type="IP"):
    """
    Perform a vector search on the Milvus collection using an encoded query.

    This function:
    - Encodes the query text using the sentence transformer model.
    - Executes a search on the Milvus collection based on the query's embedding.
    - Retrieves the top K similar entries from the collection.

    Args:
        collection (Collection): The Milvus collection where the search will be performed.
        sentence_transformer (SentenceTransformerEmbeddingFunction):
            The sentence transformer model used to encode the query.
        query (str): The input query text to be searched.
        top_k (int): The number of top results to return from the search.
        metric_type (str): The distance metric used for the search (default: "IP" for inner product).

    Returns:
        list: A list of SPARQL templates containing the top K most similar queries from the collection.
    """
    # Encode the query using the sentence transformer model
    query_embedding = sentence_transformer.encode_queries([query])
    logging.info(f"Query embedding dimension: {len(query_embedding)}")
    # Define search parameters including metric type and nprobe
    search_params = {
        "metric_type": metric_type,
        "params": {"nprobe": 16},
    }

    search_params = {"metric_type": "IP", "params": {}}
    # Single vector search
    res = collection.search(
        # Replace with your query vector
        data=query_embedding,
        anns_field="embeddings", 
        param={},
        output_fields=["entity","class","id","query"],
        limit=top_k,  # Max. number of search results to return
        search_params=search_params,  # Search parameters
    )

    sparql_templates = []
    for hits in res:
        logging.info(len(hits))
        for hit in hits:
            sparql_templates.append(hit.query)
            logging.info(f"ID: {hit.id}, Similarity: {hit.distance}, Query: {hit.entity.get("query")}")
    return sparql_templates


def get_templates(query, top_k, metric_type, config_path):
    """
    A high-level function to load configurations, set up the collection and model, and perform a search.

    This function:
    - Loads configuration details (database URL, port, collection name, model name) from `config.json`.
    - Initializes the Milvus collection and sentence transformer model.
    - Performs a search for the given query, returning the top K results.

    Args:
        query (str): The input query text to search in the collection.
        top_k (int): The number of top search results to return.
        metric_type (str): The distance metric for search, e.g., "IP" (Inner Product) or "L2".
        config_path (str): The path to the configuration file.

    Returns:
        list: A list of search results containing the top K most similar entities from the collection.
    """
    # Setting up logging to track events and potential errors
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )

    # Load configuration settings
    db_url, db_port, collection_name, model_name = load_configs(config_path)

    # Get collection and sentence transformer model
    collection, sentence_transformer = get_collection_model(
        db_url, db_port, collection_name, model_name
    )

    # Perform the search and retrieve the results
    results = search(collection, sentence_transformer, query, top_k, metric_type)
    return results
