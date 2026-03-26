import itertools
import pandas as pd
import random
from SPARQLWrapper import SPARQLWrapper, JSON

# ---------------------------------------- EXECUTE THE GENERATED QUERY ----------------------------------------

def executeQueries(data:pd.DataFrame,endpoint:str,prefixes:str):
    # Initialize the SPARQLWrapper with the endpoint
    sparql = SPARQLWrapper(endpoint)
    
    for query in data["Query"]:
        try:
            query=prefixes+query
            query+="limit 5"
            # Set the query and the return format (JSON in this case)
            sparql.setQuery(query)
            sparql.setReturnFormat(JSON)

            # Execute the query and store the results
            results = sparql.query().convert()

            # Check if the results are empty
            if len(results["results"]["bindings"]) == 0:
                print(f"ERROR: EMPTY RESULT for query:\n{query}\n")
            else:
                print("All queries are executed successfully!")


        except Exception as e:
            # Catch and print any exceptions that occur during query execution
            print(
                f"ERROR: An exception occurred while executing the query:\n{query}\nException: {e}"
            )

# ---------------------------------------- SELECT ----------------------------------------
# Function to build a SPARQL query from a combination of properties
def build_sparql_query_select(properties, properties_dict):

    duplicates = [
        "?sensor a sosa:Sensor.",
        "?observation a sosa:Observation.",
        "?platform a sosa:Platform.",
        "?observableProperty a sosa:ObservableProperty.",
        "?smartObject a ioe:SmartObject.",
        "?result a sosa:Result.",
        "?observation sosa:observedProperty ?observableProperty.",
        "?observation sosa:hasResult ?result.",
        "?observation sosa:madeBySensor ?sensor.",
        "?sensor sosa:madeObservation ?observation.",
        "?sensor sosa:isHostedBy ?platform.",
        "?platform semioe:includedIn ?smartObject.",
        "?observableProperty sosa:isObservedBy ?sensor.",
        "?result sosa:isResultOf ?observation.",
        "?observation sosa:resultTime ?dateTime.",
    ]
    select_clause = "SELECT "
    where_clause = ""

    if len(properties) == 1:
        select_clause += " distinct"

    # Build the query with the selected properties
    for prop in properties:
        select_clause += properties_dict[prop][0] + " "
        where_clause += properties_dict[prop][1]

    # Remove duplicate clauses and ensure each duplicate appears only once
    for duplicate in duplicates:
        count = where_clause.count(duplicate)
        if count > 1:
            # Remove all occurrences of the duplicate
            where_clause = where_clause.replace(duplicate, "")
            # Add the duplicate back only once, at the beginning
            where_clause = duplicate + where_clause

    # Construct the WHERE clause
    where_clause = "WHERE { " + where_clause + " }"

    return select_clause + " " + where_clause


def build_select_templates(properties: dict, class_name) -> pd.DataFrame:

    all_queries = pd.DataFrame(columns=["Query", "Class", "Entity"])

    property_names = list(properties.keys())
    
    n_props = len(property_names)-5 if len(property_names) > 5 else 2
    combinations = itertools.combinations(property_names, n_props)
    combinations= random.sample(list(combinations), 15)

    # Generate all combinations of properties (pairs, triples, etc.)
    for comb in combinations:
        query = build_sparql_query_select(comb, properties)
        new_row = {"Query": query, "Class": 1, "Entity": class_name}
        all_queries.loc[len(all_queries)] = new_row

    return all_queries


# ---------------------------------------- EXACT VALUES ----------------------------------------


# Function to build a SPARQL query from a combination of properties
def build_sparql_templates_exact(properties, properties_dict, var, value):
    select_clause = "SELECT "
    where_clause = ""
    duplicates = [
        "?sensor a sosa:Sensor.",
        "?observation a sosa:Observation.",
        "?platform a sosa:Platform.",
        "?observableProperty a sosa:ObservableProperty.",
        "?smartObject a ioe:SmartObject.",
        "?result a sosa:Result.",
        "?observation sosa:observedProperty ?observableProperty.",
        "?observation sosa:hasResult ?result.",
        "?observation sosa:madeBySensor ?sensor.",
        "?sensor sosa:madeObservation ?observation.",
        "?sensor sosa:isHostedBy ?platform.",
        "?platform semioe:includedIn ?smartObject.",
        "?observableProperty sosa:isObservedBy ?sensor.",
        "?result sosa:isResultOf ?observation.",
        "?observation sosa:resultTime ?dateTime.",
    ]

    # Build the query with the selected properties
    for prop in properties:
        select_clause += properties_dict[prop][0] + " "
        where_clause += properties_dict[prop][1] + " "

    # Remove duplicate clauses and ensure each duplicate appears only once
    for duplicate in duplicates:
        count = where_clause.count(duplicate)
        if count > 1:
            # Remove all occurrences of the duplicate
            where_clause = where_clause.replace(duplicate, "")
            # Add the duplicate back only once, at the beginning
            where_clause = duplicate + where_clause
            
    # Construct the WHERE clause
    where_clause = "WHERE { " + where_clause
    exactProp = str(properties_dict[var][1]).replace(properties_dict[var][0],f"\"{value}\"")
    where_clause += exactProp
    where_clause += " }"

    return select_clause + " " + where_clause


def build_exact_templates(query_dict: dict, class_name) -> pd.DataFrame:
    properties = query_dict["select"]
    values = query_dict["value"]
    all_queries = pd.DataFrame(columns=["Query", "Class", "Entity"])

    property_names = list(properties.keys())

    n_props = len(property_names) - 5 if len(property_names) > 5 else 2
    combinations = itertools.combinations(property_names, n_props)
    combinations = random.sample(list(combinations), 15)

    # Build queries from the sampled combinations
    for comb in combinations:
        for var in values.keys():
            for value in values[var]:
                query = build_sparql_templates_exact(comb, properties, var, value)
                new_row = {"Query": query, "Class": 2, "Entity": class_name}
                all_queries.loc[len(all_queries)] = new_row
    all_queries=all_queries.sample(15)
    return all_queries

# ---------------------------------------- GROUPBY ----------------------------------------


# Function to build a SPARQL query from a combination of properties
def build_sparql_query_groupby(
    group_props, agg_ops, properties_dict, agg_dict, agg_prop_mapping
):
    duplicates = [
        "?sensor a sosa:Sensor.",
        "?observation a sosa:Observation.",
        "?platform a sosa:Platform.",
        "?observableProperty a sosa:ObservableProperty.",
        "?smartObject a ioe:SmartObject.",
        "?result a sosa:Result.",
        "?observation sosa:observedProperty ?observableProperty.",
        "?observation sosa:hasResult ?result.",
        "?observation sosa:madeBySensor ?sensor.",
        "?sensor sosa:madeObservation ?observation.",
        "?sensor sosa:isHostedBy ?platform.",
        "?platform semioe:includedIn ?smartObject.",
        "?observableProperty sosa:isObservedBy ?sensor.",
        "?result sosa:isResultOf ?observation.",
        "?observation sosa:resultTime ?dateTime.",
    ]

    select_clause = "SELECT "
    where_clause = ""
    groupby_clause = ""

    # Build the query clauses without the aggregation operations
    for prop in group_props:
        select_clause += properties_dict[prop][0] + " "
        groupby_clause += properties_dict[prop][0] + " "
        where_clause += properties_dict[prop][1] + " "


    # Add the aggregation operations
    for agg_prop, agg_op in agg_ops:
        if agg_dict[agg_op] == "COUNT":
            select_clause += f"({agg_dict[agg_op]}(*) AS ?count) "
        else:
            select_clause += f"({agg_dict[agg_op]}({agg_prop_mapping[agg_prop][0]}) AS ?{agg_dict[agg_op]}_{ agg_prop_mapping[agg_prop][0].replace("?","")}) "
            where_clause += (agg_prop_mapping[agg_prop][1])

        # Remove duplicate clauses and ensure each duplicate appears only once
    for duplicate in duplicates:
        count = where_clause.count(duplicate)
        if count > 1:
            # Remove all occurrences of the duplicate
            where_clause = where_clause.replace(duplicate, "")
            # Add the duplicate back only once, at the beginning
            where_clause = duplicate + where_clause

    # Construct the WHERE clause
    where_clause = "WHERE { " + where_clause + " }"

    # Construct the GROUP BY clause
    groupby_clause = "GROUP BY " + groupby_clause

    return select_clause + " " + where_clause + " " + groupby_clause



# Function to build all possible combinations of GROUP BY queries with aggregation
def build_groupby_samples(
    properties_dict: dict,
    class_name: str,
    agg_properties_dict: dict,
    agg_ops: dict,
    agg_prop_mapping,
) -> pd.DataFrame:
    all_queries = pd.DataFrame(columns=["Query", "Class","Entity"])

    properties = list(properties_dict.keys())
    # Generate all combinations of properties for GROUP BY (from pairs to all properties)
    n_props = 2
    group_combinations = itertools.combinations(properties, n_props)
    group_combinations=random.sample(list(group_combinations), 15)
    # Loop over each group combination
    for group_props in group_combinations:
        # Loop over each property for aggregation (from `agg_properties_dict`)
        for agg_op in agg_properties_dict.keys():
            # Build the SPARQL query with GROUP BY and aggregation
            for agg_prop in agg_properties_dict[agg_op]:
                query = build_sparql_query_groupby(
                    group_props,
                    [(agg_prop, agg_op)],
                    properties_dict,
                    agg_ops,
                    agg_prop_mapping,
                )
                # Append the query and question to the DataFrame
                new_row = {"Query": query, "Class": 3,"Entity":class_name}
                all_queries = pd.concat(
                    [all_queries, pd.DataFrame([new_row])], ignore_index=True
                )

    all_queries=all_queries.sample(15)
    return all_queries


# ---------------------------------------- FILTERS ----------------------------------------


# Function to build a SPARQL query from a combination of properties
def build_sparql_query_filter(
    select_props, filter_prop, properties_dict, filter_op, values,filter_op_map
):
    duplicates = [
        "?sensor a sosa:Sensor.",
        "?observation a sosa:Observation.",
        "?platform a sosa:Platform.",
        "?observableProperty a sosa:ObservableProperty.",
        "?smartObject a ioe:SmartObject.",
        "?result a sosa:Result.",
        "?observation sosa:observedProperty ?observableProperty.",
        "?observation sosa:hasResult ?result.",
        "?observation sosa:madeBySensor ?sensor.",
        "?sensor sosa:madeObservation ?observation.",
        "?sensor sosa:isHostedBy ?platform.",
        "?platform semioe:includedIn ?smartObject.",
        "?observableProperty sosa:isObservedBy ?sensor.",
        "?result sosa:isResultOf ?observation.",
        "?observation sosa:resultTime ?dateTime.",
    ]

    select_clause = "SELECT "
    where_clause = ""
    filter_clause = ""
    # Build the query clauses without the aggregation operations
    for prop in select_props:
        select_clause += properties_dict[prop][0] + " "
        where_clause += properties_dict[prop][1] + " "

    where_clause += properties_dict[filter_prop][1] + " "
    notIn=random.randint(0,1)

    if filter_op == "IN":
        values_str += "FILTER(" + values.join(" , ") + ")"
        select_clause += properties_dict[filter_prop][0] + " "
        filter_clause = f"FILTER({properties_dict[filter_prop][0]} {"NOT" if notIn else "" } IN {values_str})"
    else:
        if properties_dict[filter_prop][0] == "?resultTime":
            filter_clause = "FILTER(" + properties_dict[filter_prop][0] + filter_op_map[filter_op] + str(values) + ")"
        elif isinstance(values, str):
            filter_clause = 'FILTER(' + properties_dict[filter_prop][0] + filter_op_map[filter_op] + '"' + str(values) + '")'
        elif isinstance(values, int):
            filter_clause = "FILTER(" + properties_dict[filter_prop][0] + filter_op_map[filter_op] + str(values) + ")"

    # Remove duplicate clauses and ensure each duplicate appears only once
    for duplicate in duplicates:
        count = where_clause.count(duplicate)
        if count > 1:
            # Remove all occurrences of the duplicate
            where_clause = where_clause.replace(duplicate, "")
            # Add the duplicate back only once, at the beginning
            where_clause = duplicate + where_clause

    # Construct the WHERE clause
    where_clause = "WHERE { " + where_clause +filter_clause+ " }"

    return select_clause + " " + where_clause


# Function to build all possible combinations of GROUP BY queries with aggregation
def build_filter_templates(
    properties_dict: dict,
    class_name: str,
    filter_values:dict,
    filter_map:dict
):
    all_queries = pd.DataFrame(columns=["Query", "Class", "Entity"])
    properties = list(properties_dict.keys())
        # Generate all combinations of properties for GROUP BY (from pairs to all properties)
    n_props = 2
    select_combinations = itertools.combinations(properties, n_props)
    select_combinations=random.sample(list(select_combinations), 15)
    # Loop over each group combination
    for props in select_combinations:
        # Loop over each property for aggregation (from `agg_properties_dict`)
        for filter_op in filter_values.keys():
            # Build the SPARQL query with GROUP BY and aggregation
            for filter_prop in filter_values[filter_op]:
                for values in filter_values[filter_op][filter_prop]:
                    query = build_sparql_query_filter(
                        props,
                        filter_prop,
                        properties_dict,
                        filter_op,
                        values,
                        filter_map
                    )
                    # Append the query and question to the DataFrame
                    new_row = {"Query": query, "Class": 4,"Entity":class_name}
                    all_queries = pd.concat(
                        [all_queries, pd.DataFrame([new_row])], ignore_index=True
                    )

    all_queries = all_queries.sample(15)
    return all_queries
