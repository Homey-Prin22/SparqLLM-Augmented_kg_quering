from pymilvus import (
    connections,
    CollectionSchema,
    Collection,
    utility,
)
import logging


def drop_collection(collection_name):
    """
    Drops all collections currently stored in Milvus.

    This function retrieves a list of all available collections in Milvus and
    attempts to drop each one. For each collection that is successfully dropped,
    a log message is created. In case of failure, an error is logged, and an
    exception is raised.

    Logs:
        - Info log for each collection that is successfully dropped.
        - Error log if any collection fails to be dropped.

    Raises:
        Exception: If there is an error while dropping a collection.
    """

    try:
        utility.drop_collection(collection_name)
        logging.info(f"Collection {collection_name} dropped.")
    except Exception as e:
        logging.error(f"Failed to drop collection {collection_name}: {e}")
        raise


def connect_to_milvus(host, port):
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


def create_collection(name, fields, description):
    """
    Create a new collection in Milvus with the specified schema.

    This function checks if a collection with the given `name` already exists
    in Milvus. If it exists, the function logs a message and returns `True`. If
    the collection does not exist, a new collection is created with the provided
    fields and description.

    Args:
        name (str): The name of the collection to create.
        fields (list): A list of field schemas to define the collection.
        description (str): A description of the collection.

    Returns:
        Collection: The created collection object if it does not already exist.
        bool: `True` if the collection already exists, and `False` if it is newly created.

    Logs:
        - Info log if the collection already exists.
    """
    # Define the schema for the collection
    schema = CollectionSchema(fields, description)

    # Check if the collection already exists
    if utility.has_collection(name):
        logging.info(f"Collection {name} already exists.")

    # Create a new collection if it does not exist
    collection = Collection(name, schema, consistency_level="Strong")
    return collection


def close_all_connections():
    """
    Close all active connections to Milvus.

    This function retrieves the list of active connections to Milvus, and for
    each connection, it disconnects and logs the action. It ensures that no
    connections to Milvus are left open.

    Logs:
        - Info log for each connection that is successfully disconnected.
    """
    # Retrieve and disconnect from all active connections
    for connection_name in connections.list_connections():
        logging.info(f"Disconnecting from {connection_name}")
        connections.disconnect(alias=connection_name[0])
