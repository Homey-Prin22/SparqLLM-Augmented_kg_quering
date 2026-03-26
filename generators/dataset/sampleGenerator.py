import itertools
import pandas as pd
import numpy as np
from SPARQLWrapper import SPARQLWrapper, JSON
import random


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


def build_question_select(properties: list, class_name: str) -> str:
    """
    Creates a natural language question based on the selected properties and class name.

    Args:
        properties (list): A list of property names to include in the question.
        class_name (str): The name of the class being queried.

    Returns:
        str: A natural language question string.
    """
    question = ""
    if len(properties) == 1:
        question = f"return the properties {properties[0]} of the entity {class_name}"
    else:
        props = ", ".join(properties)
        question = f"return the properties {props} of the entity {class_name}"

    return question


def build_select_samples(properties: dict, class_name) -> pd.DataFrame:
    """
    Generates a DataFrame of SPARQL queries and corresponding natural language questions
    for all combinations of properties with GROUP BY, filters, and aggregation functions.

    Args:
        properties (dict): A dictionary mapping property names to tuples containing
                            the SELECT part and the WHERE part of the query.
        class_name (str): The name of the class being queried.

    Returns:
        pd.DataFrame: A DataFrame with columns "question", "query", and "class".
    """
    all_queries = pd.DataFrame(columns=["Query", "Question", "Class", "Entity"])

    property_names = list(properties.keys())
    # Generate all combinations of properties (pairs, triples, etc.)
    for r in range(
        1, np.min([16, len(property_names) + 1])
    ):  # From combinations of 2 up to all properties
        combinations = itertools.combinations(property_names, r)
        for comb in combinations:
            query = build_sparql_query_select(comb, properties)
            question = build_question_select(comb, class_name)
            new_row = {"Query": query,"Question":question, "Class": 1, "Entity": class_name}
            all_queries.loc[len(all_queries)] = new_row

    return all_queries
# ---------------------------------------- EXACT VALUES ----------------------------------------
def build_sparql_query_exact(properties, properties_dict, var, value):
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
    exactProp = str(properties_dict[var][1]).replace(
        properties_dict[var][0], f'"{value}"'
    )
    where_clause += exactProp
    where_clause += " }"

    return select_clause + " " + where_clause


def build_question_exact(properties: list, class_name: str, var, value) -> str:

    props = ", ".join(properties)
    return f"show me the {props}, of each {class_name} that have the value '{value}' for the property {var}."


def build_exact_samples(query_dict: dict, class_name) -> pd.DataFrame:
    properties = query_dict["select"]
    values = query_dict["value"]
    all_queries = pd.DataFrame(columns=["Question", "Query", "Class", "Entity"])

    property_names = list(properties.keys())
    # Generate all combinations of properties (pairs, triples, etc.)
    for r in range(2, np.min([4, len(property_names) + 1])):
        combinations = itertools.combinations(property_names, r)
        for comb in combinations:
            for var in values.keys():
                for value in values[var]:
                    query = build_sparql_query_exact(comb, properties, var, value)
                    question=build_question_exact(comb, class_name, var, value)
                    new_row = {"Query": query, "Class": 2, "Entity": class_name, "Question": question}
                    all_queries.loc[len(all_queries)] = new_row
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


def build_question_groupby(properties: list, class_name: str, agg_ops) -> str:

    question = ""
    if len(agg_ops) == 1:
        if str(agg_ops[0][1]) == "count":
            question = f"group the {class_name}s by the properties '{properties[0]}' and show the number of elements"
        else:
            question = f"group the {class_name}s by the properties '{properties[0]}' and show the {agg_ops[0][1]} of {agg_ops[0][0]}"
    else:
        ops = ""
        for op in agg_ops:
            if op[1]=="count":
                ops+=f" the number of elements,"
            else:
                ops += f" the {op[1]} of {op[0]}, "                

        question = f"group the {class_name}s by the properties {properties[0]} and show {ops}"

    return question


# Function to build all possible combinations of GROUP BY queries with aggregation
def build_groupby_samples(
    properties_dict: dict,
    class_name: str,
    agg_properties_dict: dict,
    agg_ops: dict,
    agg_prop_mapping,
) -> pd.DataFrame:
    all_queries = pd.DataFrame(columns=["Question", "Query", "Class","Entity"])

    properties = list(properties_dict.keys())
    # Generate all combinations of properties for GROUP BY (from pairs to all properties)
    for r in range(1, np.min([6, len(properties) + 1])):
        group_combinations = itertools.combinations(properties, r)

        # Loop over each group combination
        for group_props in group_combinations:
            # Loop over each property for aggregation (from `agg_properties_dict`)
            for agg_op in agg_properties_dict.keys():
                # Build the SPARQL query with GROUP BY and aggregation
                for agg_prop in agg_properties_dict[agg_op]:
                    # Build the corresponding question in natural language
                    question = build_question_groupby(
                        group_props, class_name, [(agg_prop, agg_op)]
                    )
                    query = build_sparql_query_groupby(
                    group_props,
                    [(agg_prop, agg_op)],
                    properties_dict,
                    agg_ops,
                    agg_prop_mapping,
                )
                # Append the query and question to the DataFrame
                new_row = {"Query": query,"Question":question, "Class": 3,"Entity":class_name}
                all_queries = pd.concat(
                    [all_queries, pd.DataFrame([new_row])], ignore_index=True
                )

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


def build_question_filter(properties,filter_prop,filter_op, values,class_name) -> str:

    props = ", ".join(properties)
    return f"return the properties {props}, of the entity {class_name} and filter the {class_name}s that have {filter_prop} {filter_op} {str(values)}"


# Function to build all possible combinations of GROUP BY queries with aggregation
def build_filter_samples(
    properties_dict: dict,
    class_name: str,
    filter_values:dict,
    filter_map:dict
):
    all_queries = pd.DataFrame(columns=["Query","Question", "Class", "Entity"])
    properties = list(properties_dict.keys())
        # Generate all combinations of properties for GROUP BY (from pairs to all properties)
    for r in range(1, np.min([5, len(properties) + 1])):
        filter_combinations = itertools.combinations(properties, r)
        # Loop over each group combination
        for props in filter_combinations:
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
                        question=build_question_filter(props,filter_prop,filter_op,values,class_name)
                        # Append the query and question to the DataFrame
                        new_row = {"Query": query,"Question":question, "Class": 4,"Entity":class_name}
                        all_queries = pd.concat(
                            [all_queries, pd.DataFrame([new_row])], ignore_index=True
                        )
    return all_queries
