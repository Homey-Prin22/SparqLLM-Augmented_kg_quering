# Container Configuration

This repository provides Docker configurations for setting up a GraphDB server and an ETL pipeline that transforms CSV data into RDF format and loads it into GraphDB.

## GraphDB

This container hosts a GraphDB server.

**To import data into the database:**

1. Copy the `.ttl` file into the `preload/import` directory.
2. Modify the `preload/graphdb-repo.ttl` file with your repository configurations.

**Once these steps are completed, run the following commands inside the `preload` directory:**

```bash
docker-compose build
docker-compose up
```

The preload tool will now preload the data into the `graphdb-data` directory. This directory is mounted in the GraphDB container to ensure data is stored persistently.

**To start only the GraphDB container, execute the following command in the `graphdb-docker` directory:**

```bash
docker-compose build
docker-compose up -d
```

For more detailed information, please refer to the [README.md](./graphdb-docker/README.md) file.

Note that, once the container is running, you can access the database through web GUI at the URL [http://localhost:7200/](http://localhost:7200/)

## ETL Pipeline

This container hosts the ETL pipeline (defined [here](./etl-pipeline/code-files/pipeline.py) ) that transforms CSV data into RDF format and loads it into GraphDB.

The `code-files` directory contains the Python program and all necessary files for running the service.  
**If the folders are not present, create them manually. Otherwise an error will be thrown**  
**In the `input-files` directory, provide the required data as follows:**

- **`chunk`**: Should remain empty. This is a temporary directory used by the program to store temporary data.
- **`csv`**: Place the CSV file that you want to transform into RDF here.
- **`mapper`**: Include the RML file that defines the transformation rules.
- **`rdf`**: Contains the files that will be loaded into the GraphDB database. This directory should be empty or contain the RDFS ontology defining entities and their relationships.

Additionally, modify the `config.json` file with your service configurations. Specifically, update the `dataset_path` field with the path to the CSV file you wish to transform.

For more detailed information, please refer to the [README.md](./etl-pipeline/code-files/README.md) file.    
**`Actually the folder csv is empty, you have to put the csv file in it and add the file name in the config.json file`**   
## Starting the ETL and GraphDB Containers

Since the ETL and GraphDB containers are interconnected, a `docker-compose.yml` file has been created in the main directory. This file allows you to start both containers with a single command and establishes a network between them, enabling inter-container communication.

**To build the containers, run the following command in the main directory:**

```bash
docker-compose build
```

## Executing the ETL Pipeline

To generate the graph and upload it to the database, execute the following command in the main directory:

```bash
docker-compose up
```

After the script completes, you can verify that the data has been successfully loaded into GraphDB by accessing the GraphDB Workbench, available at this link [http://localhost:7200/](http://localhost:7200/), or querying the database.


**Note:** If you encounter any issues during the process, check the logs for error messages and ensure that all configuration files are correctly set up.
