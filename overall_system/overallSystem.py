from huggingface_hub import InferenceClient

from nl_to_sparql import *
import dash.dash_table as dt

import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
import logging
import plotly.graph_objects as go
import time


def graph_or_table(
    question: str,
    query: str,
    client: InferenceClient,
    llm_model: str,
    query_result: pd.DataFrame,
):
    logging.info("Asking LLM to choose if table or graph is better")
    prompt = (
        "You are a data scientist tasked with deciding the optimal way to present data for a given question and SPARQL query.\n"
        f"The user question is: '{question}'.\n"
        "The SPARQL query retrieves the data to answer this question:\n"
        f"```sparql\n{query}\n```\n"
        "The data retrieved from the query has the following structure (df.info()):\n"
        f"```output\n{query_result.info()}\n```\n"
        "And the following description (df.describe()):\n"
        f"```output\n{query_result.describe()}\n```\n"
        "Your task is to determine whether the data should be visualized as a table or as a graph, based on the structure and purpose of the data.\n\n"
        "Guidelines:\n"
        "1. Use a **table** if the data is best understood as a list or structured rows of information, such as:\n"
        "   - Primarily text-based attributes or categorical variables.\n"
        "   - Data where relationships, trends, or comparisons are not the focus.\n"
        "2. Use a **graph** if the data involves numerical or temporal trends, comparisons, or relationships, such as:\n"
        "   - Time series data or numerical measurements.\n"
        "   - Grouped, aggregated, or summarized data where patterns or trends are important.\n"
        "   - Relationships or hierarchies among entities that can be visualized.\n\n"
        "Important considerations:\n"
        "- If the question involves comparing values, trends, or relationships, prefer a graph.\n"
        "- If the data contains mostly textual or non-numerical information, prefer a table.\n"
        "- If uncertain, prioritize clarity for the user and choose the format that most effectively answers the question.\n\n"
        "Provide your answer in the following format (do not add extra text or explanations):\n"
        "```output\n"
        "Table\n"
        "```\n"
        "or\n"
        "```output\n"
        "Graph\n"
        "```"
    )

    messages = [{"role": "user", "content": prompt}]
    stream = client.chat.completions.create(
        model=llm_model,
        messages=messages,
        max_tokens=500,
        stream=False,
        temperature=0.5,
        top_p=0.5,
    )

    response = stream.choices[0].message.content
    # logging.info(response)
    llm_output = (
        response.split("output")[-1]
        .split("```")[0]
        .replace("\n", " ")
        .replace("\t", " ")
        .replace("'", '"')
        .replace(" ", "")
        .replace("[", "")
        .replace("]", "")
        .replace('"', "")
    )
    logging.info(llm_output)
    return llm_output


def select_graphs(
    question: str,
    query: str,
    client: InferenceClient,
    llm_model: str,
    query_result: pd.DataFrame,
):
    logging.info("Asking LLM to choose graphs")

    prompt = (
        "You are a data scientist tasked with selecting the most appropriate Plotly graph(s) to visualize data based on a user question and SPARQL query.\n\n"
        f"The user's question is: '{question}'.\n\n"
        "The SPARQL query retrieves the data to answer this question:\n"
        f"```sparql\n{query}\n```\n\n"
        "The data retrieved from the query has the following structure and statistics:\n"
        "DataFrame Info (df.info()):\n"
        f"```output\n{query_result.info()}\n```\n"
        "DataFrame Description (df.describe()):\n"
        f"```output\n{query_result.describe()}\n```\n\n"
        "The available Plotly graph types are:\n"
        "1. `go.Scatter`: For visualizing relationships between two numerical variables.\n"
        "2. `go.Box`: For showing distributions and detecting outliers in numerical data.\n"
        "3. `go.Bar`: For comparing values across different categories.\n"
        "4. `go.Pie`: For representing proportions of a whole, typically with categorical data.\n"
        "5. `go.Violin`: For visualizing distributions and variability of a numerical variable grouped by categories.\n\n"
        "Guidelines for selection:\n"
        "1. **Match Graphs to Data:**\n"
        "   - Use `go.Scatter` if there are two numerical variables to compare or a trend to identify.\n"
        "   - Use `go.Box` or `go.Violin` if you want to analyze distributions.\n"
        "   - Use `go.Bar` for categorical comparisons, especially if numerical data is grouped by categories.\n"
        "   - Use `go.Pie` for proportions or percentage breakdowns.\n"
        "   - Default to a table if the data is purely textual or lacks numerical variables.\n"
        "2. **Select Multiple Graphs When Needed:** You can combine complementary graphs to better represent the data.\n"
        "3. **Ensure Clarity:** Select graphs that clearly and effectively answer the user's question.\n\n"
        "Provide your answer as a Python list containing the names of the selected graph types (e.g., `['go.Scatter', 'go.Bar']`).\n"
        "The format should be:\n"
        "```python\n"
        "[graph1, graph2, graph3]\n"
        "```\n"
        "Do not include extra text or explanations in your output."
    )

    messages = [{"role": "user", "content": prompt}]
    stream = client.chat.completions.create(
        model=llm_model,
        messages=messages,
        max_tokens=500,
        stream=False,
        temperature=0.5,
        top_p=0.5,
    )

    response = stream.choices[0].message.content
    # logging.info(response)
    llm_output = (
        response.split("python")[-1]
        .split("```")[0]
        .replace("\n", " ")
        .replace("\t", " ")
        .replace("'", '"')
        .replace(" ", "")
    )
    logging.info(llm_output)
    llm_output = (
        llm_output.replace("[", "").replace("]", "").replace('"', "").split(",")
    )
    return llm_output


def get_code(
    graph: str,
    question: str,
    query: str,
    client: InferenceClient,
    llm_model: str,
    query_result: pd.DataFrame,
) -> str:

    logging.info(f"Asking LLM to write the python code for the graph:{graph}")

    prompt = (
        "You are a data scientist tasked with generating Python code to create a chart using Plotly's graph objects module (`plotly.graph_objects`).\n"
        f"The user's question is: '{question}'.\n"
        "The data is retrieved using the following SPARQL query:\n"
        f"```sparql\n{query}\n```\n"
        "The structure and summary statistics of the DataFrame returned by the query are provided below:\n\n"
        "DataFrame Info:\n"
        f"{query_result.info()}\n\n"
        "DataFrame Description:\n"
        f"{query_result.describe()}\n\n"
        "As you can see, all columns are Object type, so ypu have also to convert them to the proper type."
        "The DataFrame containing the query results is always referred to as `df` in the code. Ensure that all column selections and operations explicitly reference `df`.\n\n"
        "Your task is to generate Python code that:\n"
        "1. Imports the necessary modules.\n"
        "convert the df['y'] column to float, because it may be in string format and so, the resulted graph may not have sense"
        f"2. Uses the specified Plotly graph object function to create the chart. The function to use is: {graph}.\n"
        "3. Selects the most appropriate columns from `df` for the function's arguments based on their data types:\n"
        "   - For example, numerical columns are typically used for y-axes, and categorical columns for x-axes.\n"
        "4. Saves the chart in the variable `plotly_chart`.\n\n"
        "Guidelines:\n"
        "- Ensure that the variable names in the code match the column names in `df`.\n"
        "- Ensure that the numerical variable are converted to float type"
        "- Ensure that the variables are of the proper type, like datetime must be of the datetime format"
        "- Use meaningful and intuitive mappings for the chart's arguments (e.g., x and y).\n"
        "- Do not add additional layout or figure configurations beyond what is required for the chart function.\n"
        "- Do not include any explanations or extra text in your output.\n"
        "- Use only `df` as the DataFrame variable, and do not attempt to redefine or create new variables for the data.\n\n"
        f"Provide only the Python code to create the chart using the {graph} function, without any additional context or commentary.\n"
        "The Python code should follow this format:\n"
        "```python\n"
        "import plotly.graph_objects as go\n"
        "# Your code here\n"
        "df['y']=df['y'].astype(float)\n"
        f"plotly_chart = go.{graph}(...)\n"
        "```\n"
    )


    messages = [{"role": "user", "content": prompt}]
    stream = client.chat.completions.create(
        model=llm_model,
        messages=messages,
        max_tokens=500,
        stream=False,
        temperature=1,
    )

    llm_output = (
        stream.choices[0].message.content.split("```python\n")[-1].split("```")[0]
    )
    logging.info(llm_output)

    return llm_output


def refine_code_with_llm(code: str, error: str, client, llm, retry_count: int):
    logging.info(f"Refining code with LLM (Attempt {retry_count})")

    prompt = (
        "You are a data visualization expert tasked with refining Python code to generate a Plotly chart. "
        "The previous code failed to execute due to the following error:\n"
        f"Error: {error}\n\n"
        "Below is the code that caused the error:\n"
        f"```python\n{code}\n```\n"
        "Your task is to fix the code while adhering to the following guidelines:\n"
        "1. The chart must use the DataFrame `df` as its data source. Do not introduce any dummy or unrelated data.\n"
        "2. Ensure all column names and variable references match those in `df`.\n"
        "3. Focus solely on fixing the specific issue that caused the error.\n"
        "4. Do not alter the chart type or structure unless necessary to resolve the error.\n"
        "5. Avoid introducing additional configurations or features unrelated to the chart's core functionality.\n\n"
        f"This is retry attempt number: {retry_count}.\n\n"
        "Provide the corrected Python code in the following format without any additional text or explanations:\n"
        "```python\n"
        "import plotly.graph_objects as go\n"
        "df['y']=df['y'].astype(float)\n"
        "# Corrected code here\n"
        "{fixed_code_here}\n"
        "```\n"
    )

    # Call the LLM to generate a refined version of the code
    response = client.chat.completions.create(
        model=llm,  # Replace with your model
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
        temperature=0.2,
    )

    # Extract the fixed code from the response
    refined_code = (
        response.choices[0].message.content.split("```python\n")[-1].split("```")[0]
    )
    return refined_code


def execute_generated_code_with_refinement(code: str, df, client, llm):

    logging.info("Executing the generated ")
    execution_context = {
        "df": df,
        "go": go,
        "plotly_chart": None,
    }

    for retry in range(5):
        try:
            # Execute the code in the restricted context
            exec(code, execution_context)

            # Retrieve the generated chart
            plotly_chart = execution_context.get("plotly_chart")
            if plotly_chart is None:
                raise ValueError("The code did not generate a 'plotly_chart' variable.")
            logging.info("Code executed successfully.")
            return plotly_chart

        except Exception as e:
            error_message = str(e)
            logging.error(
                f"Error during code execution (Attempt {retry + 1}): {error_message}"
            )

            # Refine the code using the LLM
            code = refine_code_with_llm(code, error_message, client, llm, retry + 1)

    logging.error("Exceeded maximum retry attempts. Returning None.")
    return None


def get_graph_info(
    graph: str,
    question: str,
    query: str,
    client: InferenceClient,
    llm_model: str,
    query_result: pd.DataFrame,
) -> str:

    logging.info(f"Asking LLM to define title and labels of the graph:{graph}")

    prompt = (
        "You are a data visualization expert tasked with defining the title and axis labels for a Plotly chart. "
        "The following information is provided to guide you in creating meaningful labels:\n"
        f"1. **Chart Type**: The type of chart to be generated is `{graph}`.\n"
        f"2. **User Question**: '{question}' — this is the natural language question posed by the user that the data visualization must address.\n"
        "3. **SPARQL Query**: The query used to retrieve the data is:\n"
        "```sparql\n"
        f"{query}\n"
        "```\n"
        "4. **Data Structure**: The DataFrame containing the query results has the following structure and summary statistics:\n"
        " - DataFrame Info:\n"
        f"{query_result.info()}\n"
        " - DataFrame Description:\n"
        f"{query_result.describe()}\n"
        "Provide the result in the following format:\n"
        "```json\n"
        "{\n"
        '  "title": "Chart Title",\n'
        '  "x_axis_label": "X Axis Label",\n'
        '  "y_axis_label": "Y Axis Label"\n'
        "}\n"
        "```\n"
        "You must respect this output structure, and do not add anything more or less."
    )

    messages = [{"role": "user", "content": prompt}]
    stream = client.chat.completions.create(
        model=llm_model,
        messages=messages,
        max_tokens=500,
        stream=False,
        temperature=1,
    )

    # Extract the JSON string from the response
    llm_output = (
        stream.choices[0].message.content.split("```json\n")[-1].split("```")[0].strip()
    )
    try:
        labels = json.loads(llm_output)
        logging.info(f"Parsed Labels: {labels}")
    except json.JSONDecodeError as e:
        logging.error(f"Failed to parse JSON: {e}")
        labels = {}

    return labels


def generate_graphs(
    graphs: List[str],
    question: str,
    query: str,
    client: InferenceClient,
    llm_model: str,
    query_result: pd.DataFrame,
):
    plotly_graphs = []
    for graph in graphs:
        code = get_code(graph, question, query, client, llm_model, query_result)
        plotly_graph = execute_generated_code_with_refinement(
            code, query_result, client, llm_model
        )
        figure = go.Figure()
        figure.add_trace(plotly_graph)
        graph_info = get_graph_info(
            graph, question, query, client, llm_model, query_result
        )
        figure.update_layout(
            width=1200,  # Set the width of the figure
            height=600,  # Set the height of the figure
            title={
                "text": graph_info["title"],  # Title text
                "x": 0.5,  # Center the title horizontally
                "xanchor": "center",  # Anchor the title's position to the center
            },
            xaxis_title=graph_info["x_axis_label"],
            yaxis_title=graph_info["y_axis_label"],
            template="seaborn",
        )
        plotly_graphs.append(figure)
    return plotly_graphs


def generate_dashboard(plotly_graphs, question, query_results):
    app = dash.Dash(__name__, external_stylesheets=[dbc.themes.PULSE])

    elements = [
        html.H1("Report", style={"textAlign": "center"}),
        html.H2(f"Question: {question}", style={"textAlign": "center"}),
        dt.DataTable(
            id="example-table",
            columns=[{"name": col, "id": col} for col in query_results.columns],
            data=query_results.to_dict("records"),
            filter_action="native",  # Enables filtering
            sort_action="native",  # Enables sorting
            page_action="none",  # Disables default pagination
            style_table={
                "height": "400px",
                "overflowY": "auto",
            },  # Adds vertical scroll
            style_cell={"textAlign": "left"},
        ),
    ]

    for figure in plotly_graphs:
        if figure is not html.Div:

            figure.update_layout(
                width=1200,  # Set the width of the figure
                height=600,  # Set the height of the figure
                template="seaborn",
            )
            elements.append(dcc.Graph(figure=figure, style={"align": "center"}))
    app.layout = elements
    return app


def get_dashboard(
    question: str,
    client: InferenceClient,
    llm_model: str,
    search_params: dict,
    collection: Collection,
    sentence_transformer,
    ontology,
    sparql,
    prefixes,
):
    try:
        # Step 1: Process the question to generate the SPARQL query and its result
        query_result, query = question_answer(
            question,
            search_params,
            collection,
            sentence_transformer,
            ontology,
            client,
            llm_model,
            sparql,
            prefixes,
        )
        table_graph = graph_or_table(question, query, client, llm_model, query_result)

        plotly_graphs = []

        if table_graph == "Table" or len(query_result) == 0:
            # If a table is required or there is no data, skip graph generation
            logging.info(
                "The data is not numerical, so only a table will be generated."
            )
        elif table_graph == "Graph":
            # Step 3: Select and generate graphs
            selected_graphs = select_graphs(
                question, query, client, llm_model, query_result
            )
            plotly_graphs = generate_graphs(
                selected_graphs, question, query, client, llm_model, query_result
            )

        else:
            # Invalid decision from the LLM
            logging.warning("The LLM output is not valid.")

    except Exception as e:
        # Handle unexpected errors
        logging.error(f"Error in get_dashboard: {str(e)}")
        raise e

    # Return the dashboard and the monitor
    return generate_dashboard(plotly_graphs, question, query_result)
