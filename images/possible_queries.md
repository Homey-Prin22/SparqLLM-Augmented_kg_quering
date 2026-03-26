# Below is a list of queries that highlight the importance of using a knowledge graph

1. group the observable properties and show the name and the minimum value observed, different from 0.
    ```sparql
        PREFIX sosa: <http://www.w3.org/ns/sosa/>
        PREFIX foaf: <http://xmlns.com/foaf/0.1/>
        SELECT ?propertyName (MIN(?value) AS ?minValue) 
                WHERE { 
                    ?sensor a sosa:Sensor.
                    ?sensor sosa:madeObservation ?observation. 
                    ?observation sosa:hasResult ?result. 
                    ?result sosa:hasSimpleResult ?value. 
                    ?sensor sosa:observes ?property. 
                    ?property foaf:name ?propertyName. 
                } 
                GROUP BY ?propertyName 
                HAVING (?minValue != 0)
    ```

2. List the smart objects that observes the property 'PowerFactor'
    ```sparql
        PREFIX semioe: <http://w3id.org/semioe#>
        PREFIX ioeT: <urn:ioeThesis/>
        PREFIX sosa: <http://www.w3.org/ns/sosa/>
        PREFIX foaf: <http://xmlns.com/foaf/0.1/>
        SELECT distinct ?name
                WHERE { 
                    ?smartObject a semioe:SmartObject.
                    ?smartObject ioeT:includes ?platform.
                    ?platform sosa:hosts ?sensor.
                    ?sensor sosa:observes ?property.
                    ?property foaf:name "PowerFactor".
                    ?smartObject foaf:name ?name.
                }
    ```
3. List all observations made by sensors on the 'ActivePower' property, including the timestamp and the observed value.
    ```sparql
        PREFIX sosa: <http://www.w3.org/ns/sosa/>
        PREFIX foaf: <http://xmlns.com/foaf/0.1/>
        SELECT ?sensorName ?timestamp ?value
                WHERE {
                    ?sensor a sosa:Sensor.
                    ?sensor foaf:name ?sensorName.
                    ?sensor sosa:observes ?property.
                    ?property foaf:name "ActivePower".
                    ?sensor sosa:madeObservation ?observation.
                    ?observation sosa:resultTime ?timestamp.
                    ?observation sosa:hasResult ?result.
                    ?result sosa:hasSimpleResult ?value.
                }
    ```
4. Identify all platforms with sensors that observe multiple properties and list each observed property.
    ```sparql
        PREFIX ioeT: <urn:ioeThesis/>
        PREFIX foaf: <http://xmlns.com/foaf/0.1/>
        PREFIX sosa: <http://www.w3.org/ns/sosa/>
        SELECT ?platform (GROUP_CONCAT(?propertyName; SEPARATOR=", ") AS ?observedProperties)
        WHERE {
            ?platform a sosa:Platform.
            ?platform foaf:name ?platformName.
            ?platform sosa:hosts ?sensor.
            ?sensor sosa:observes ?property.
            ?property foaf:name ?propertyName.
        }
        GROUP BY ?platform
        HAVING (COUNT(DISTINCT ?property) > 1)
    ```

5. For each smart object, count the number of unique properties observed by the sensors hosted on the platform.

    ```sparql
        PREFIX semioe: <http://w3id.org/semioe#>
        PREFIX foaf: <http://xmlns.com/foaf/0.1/>
        PREFIX ioeT: <urn:ioeThesis/>
        PREFIX sosa: <http://www.w3.org/ns/sosa/>
        SELECT ?smartObjectName (COUNT(DISTINCT ?propertyName) AS ?propertyCount)
        WHERE {
            ?smartObject a semioe:SmartObject.
            ?smartObject foaf:name ?smartObjectName.
            ?smartObject ioeT:includes ?platform.
            ?platform sosa:hosts ?sensor.
            ?sensor sosa:observes ?property.
            ?property foaf:name ?propertyName.
        }
        GROUP BY ?smartObjectName
    ```