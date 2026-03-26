import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from dash import html
import dash.dash_table as dt


def plot_daily_avg_cf(df, x, y, property, title):
    """
    Plots the daily average values with 95% confidence intervals.

    Parameters:
        df (pd.DataFrame): DataFrame containing the data.
        x (str): Column name representing the datetime variable.
        y (str): Column name representing the variable to be averaged.
        property (str): Label for the y-axis (name of the property).
        title (str): Title of the plot.

    Returns:
        go.Figure: A Plotly figure showing the daily average values with confidence intervals.
    """  # Convert the timestamp to datetime and extract the date
    df[x] = pd.to_datetime(df[x])
    df["date"] = df[x].dt.date
    df[y] = df[y].astype(float)

    # Group by date to calculate daily statistics
    daily_stats = (
        df.groupby("date")
        .agg(
            avg_value=(y, "mean"),
            std_dev=(y, "std"),  # Standard deviation
            count=(y, "count"),  # Count of observations per day
        )
        .reset_index()
    )

    # Ensure confidence interval values are continuous by filling missing dates
    date_range = pd.date_range(
        start=daily_stats["date"].min(), end=daily_stats["date"].max()
    )
    daily_stats = daily_stats.set_index("date").reindex(date_range).reset_index()
    daily_stats.rename(columns={"index": "date"}, inplace=True)

    # Replace NaN values for avg_value, ci_upper, and ci_lower to avoid gaps
    daily_stats["avg_value"] = daily_stats["avg_value"].ffill().bfill()
    daily_stats["std_dev"] = daily_stats["std_dev"].ffill().bfill()
    daily_stats["count"] = daily_stats["count"].ffill().bfill()

    # Calculate confidence intervals (95% confidence interval)
    confidence_interval = 1.96 * (
        daily_stats["std_dev"] / np.sqrt(daily_stats["count"])
    )
    daily_stats["ci_upper"] = daily_stats["avg_value"] + confidence_interval
    daily_stats["ci_lower"] = daily_stats["avg_value"] - confidence_interval

    # Create the corrected Plotly figure
    fig = go.Figure()

    # Add the line for daily average
    fig.add_trace(
        go.Scatter(
            x=daily_stats["date"],
            y=daily_stats["avg_value"],
            mode="lines",
            name="Daily Average",
            line=dict(color="rgba(173, 216, 230, 5)"),
        )
    )

    # Add the filled confidence interval
    fig.add_trace(
        go.Scatter(
            x=pd.concat([daily_stats["date"], daily_stats["date"][::-1]]),
            y=pd.concat([daily_stats["ci_upper"], daily_stats["ci_lower"][::-1]]),
            fill="toself",
            fillcolor="rgba(173, 216, 235, 0.5)",  # Light blue
            line=dict(color="rgba(255,255,255,0)"),
            opacity=0.8,
            hoverinfo="skip",
            name="95% Confidence\nInterval",
            showlegend=True,
        )
    )

    # Customize layout
    fig.update_layout(
        width=1200,  # Set the width of the figure
        height=600,  # Set the height of the figure
        title={
            "text": title,  # Title text
            "x": 0.5,  # Center the title horizontally
            "xanchor": "center",  # Anchor the title's position to the center
        },
        xaxis_title="Date",
        yaxis_title=property,
        template="seaborn",
    )

    return fig


def plot_barchart_time(df, x, y, title, yaxis_title):
    """
    Plots a bar chart of the mean values over time.

    Parameters:
        df (pd.DataFrame): DataFrame containing the data.
        x (str): Column name representing the datetime variable.
        y (str): Column name representing the variable to be averaged.
        title (str): Title of the bar chart.
        yaxis_title (str): Label for the y-axis.

    Returns:
        go.Figure: A Plotly bar chart with dynamic time intervals (day, month, quarter, etc.).
    """
    df = df[[x, y]]
    df[y] = df[y].astype(float)

    data = [
        dict(
            x=df[x],
            autobinx=False,
            autobiny=True,
            marker=dict(color="rgba(173, 216, 230, 5)"),
            name=x,
            type="histogram",
            histfunc="avg",
            xbins=dict(
                end="2024-03-05 10:13:53.000",
                size="M1",
                start="2004-12-31 10:13:53.000",
            ),
        )
    ]

    layout = dict(
        title=dict(
            text=f"<b>{title}</b>",
            x=0.5,
            xanchor="center",  # White title text
        ),
        xaxis=dict(
            title="Time",
            type="date",
        ),
        yaxis=dict(
            title=yaxis_title,
            type="linear",
        ),
        updatemenus=[
            dict(
                x=0.1,
                y=1.15,
                yanchor="top",  # Removed xref and yref
                active=1,
                showactive=True,
                buttons=[
                    dict(
                        args=["xbins.size", "D1"],
                        label="Day",
                        method="restyle",
                    ),
                    dict(
                        args=["xbins.size", "M1"],
                        label="Month",
                        method="restyle",
                    ),
                    dict(
                        args=["xbins.size", "M3"],
                        label="Quarter",
                        method="restyle",
                    ),
                    dict(
                        args=["xbins.size", "M6"],
                        label="Half Year",
                        method="restyle",
                    ),
                    dict(
                        args=["xbins.size", "M12"],
                        label="Year",
                        method="restyle",
                    ),
                ],
            )
        ],
        font=dict(
            family="Arial, sans-serif",  # Font family
        ),
        margin=dict(l=50, r=50, t=50, b=50),  # Margins around the plot
        width=1200,  # Set the width of the figure
        height=600,  # Set the height of the figure
    )

    fig_dict = dict(data=data, layout=layout)
    figure = go.Figure(fig_dict)
    figure.update_layout(template="seaborn")
    return figure


def plot_barchart(df, x, y, title, xlabel, ylabel):
    """
    Plots a bar chart. It groups the data by x column and perform the mean value.

    Parameters:
        df (pd.DataFrame): DataFrame containing the data.
        x (str): Column name representing the categories.
        y (str): Column name representing the observation counts.
        title (str): Title of the bar chart.
        xlabel (str): Label for the x-axis.
        ylabel (str): Label for the y-axis.

    Returns:
        go.Figure: A Plotly bar chart showing observation counts.
    """
    df[y] = df[y].astype(float)
    df = df.groupby(x).agg(
            avg_value=(y, "mean"),
            std_dev=(y, "std"),  # Standard deviation
        ).reset_index()

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df[x],
            y=df["avg_value"],
            marker=dict(color="rgba(173, 216, 230, 5)"),
            error_y=dict(
                type="data",  # Error type
                array=df["std_dev"],  # Standard deviations
                visible=True,  # Show error bars
                color="red",  # Error bar color
            ),
        )
    )

    # Customize layout
    fig.update_layout(
        width=1200,  # Set the width of the figure
        height=600,  # Set the height of the figure
        title={
            "text": title,  # Title text
            "x": 0.5,  # Center the title horizontally
            "xanchor": "center",  # Anchor the title's position to the center
        },
        xaxis_title=xlabel,
        yaxis_title=ylabel,
        template="seaborn",
    )
    return fig


def plot_pie_chart(df, value, name, title):
    """
    Plots a pie chart showing the proportion of different categories.

    Parameters:
        df (pd.DataFrame): DataFrame containing the data.
        value (str): Column name representing the values for the pie slices.
        name (str): Column name representing the labels for the pie slices.
        title (str): Title of the pie chart.

    Returns:
        go.Figure: A Plotly pie chart.
    """
    fig = go.Figure()
    df[value] = df[value].astype(float)

    fig.add_trace(
        go.Pie(
            values=df[value],  # Column for pie slice values
            labels=df[name],  # Column for slice labels
            marker=dict(
                colors=px.colors.sequential.thermal
            ),  # Sequential color palette
            textinfo="percent",  # Show percentages and labels
            insidetextfont=dict(size=12),  # Adjust inside text font size
            outsidetextfont=dict(size=10),  # Adjust outside text font size
            hole=0.4,  # Optional: Convert to a donut chart for a compact layout
        )
    )

    # Customize layout
    fig.update_layout(
        width=800,  # Set the width of the figure
        height=600,  # Set the height of the figure
        title={
            "text": title,  # Title text
            "x": 0.5,  # Center the title horizontally
            "xanchor": "center",  # Anchor the title's position to the center
            "y": 0.95,  # Adjust vertical position of the title
        },
        template="seaborn",
        showlegend=True,
        legend=dict(
            font=dict(size=10),  # Reduce legend font size
            orientation="v",  # Vertical legend
            x=1.1,  # Move legend closer to the chart
            y=0.5,  # Center the legend vertically
            xanchor="left",
        ),
        margin=dict(t=50, b=50, l=50, r=50),  # Reduce margins to minimize empty space
    )

    return fig


def plot_pdf_cdf(df, x, property_name):
    """
    Plots the Probability Density Function (PDF) and Cumulative Distribution Function (CDF)
    for a specified property in a DataFrame.

    This function generates a Plotly figure containing two subplots:
    - The left subplot shows the Probability Density Function (PDF) as a histogram.
    - The right subplot shows the Cumulative Distribution Function (CDF) as a line plot.

    Parameters:
    ----------
    df (pd.DataFrame): DataFrame containing the data.
    x (str) : The column name in the DataFrame corresponding to the data for plotting.
    property_name (str) : A label for the x-axis, typically the name of the property being analyzed.

    Returns:
    -------
    go.Figure : A Plotly figure object with PDF (Probability Density Function) and CDF (Cumulative Distribution Function)

    """
    df = df[x]
    df = df.astype(float)
    # Calculate PDF
    pdf_fig = go.Histogram(
        x=df,
        histnorm="probability density",  # Normalize to approximate PDF
        nbinsx=15,
        name="PDF",
        marker=dict(
            color="rgba(173, 216, 230, 0.7)",  # Light blue bars
            line=dict(color="rgba(173, 216, 230, 1)", width=1.5),  # Border color
        ),
        opacity=0.75,
    )

    # Calculate CDF
    sorted_data = np.sort(df)
    cumulative_prob = np.arange(1, len(sorted_data) + 1) / len(sorted_data)

    cdf_fig = go.Scatter(
        x=sorted_data,
        y=cumulative_prob,
        mode="lines",
        name="CDF",
        line=dict(color="orange", width=2),
    )

    # Create Subplots
    fig = make_subplots(
        rows=1,
        cols=2,  # 1 row and 2 columns for two graphs
        subplot_titles=(
            "Probability Density Function",
            "Cumulative Distribution Function",
        ),
    )

    # Add PDF to the first subplot
    fig.add_trace(pdf_fig, row=1, col=1)

    # Add CDF to the second subplot
    fig.add_trace(cdf_fig, row=1, col=2)

    # Customize Layout
    fig.update_layout(
        width=1200,  # Set the width of the figure
        height=600,  # Set the height of the figure
        template="seaborn",
        showlegend=False,  # Disable legend if not needed
    )

    # Customize Axes
    fig.update_xaxes(title_text=property_name, row=1, col=1)  # X-axis for PDF
    fig.update_yaxes(title_text="Density", row=1, col=1)  # Y-axis for PDF

    fig.update_xaxes(title_text=property_name, row=1, col=2)  # X-axis for CDF
    fig.update_yaxes(
        title_text="Cumulative Probability", row=1, col=2
    )  # Y-axis for CDF

    # Show the plot
    return fig


def plot_violin_distribution(df, title, property_name):
    """
    Plots a violin distribution plot with an embedded box plot.

    Parameters:
        df (pd.DataFrame): DataFrame containing the data.
        title (str): Title of the plot.
        property_name (str): Label for the y-axis (name of the property).

    Returns:
        go.Figure: A Plotly violin plot.
    """
    # Create the violin plot with embedded box plot
    fig = go.Figure()
    df = df[property_name].astype(float)
    fig.add_trace(
        go.Violin(
            y=df,  # Data for the violin plot
            name=property_name,
            box=dict(visible=True),  # Show the box plot inside the violin
            points="all",  # Show all data points
            jitter=0.5,  # Add jitter to the points for better visibility
            pointpos=-2,  # Position of points relative to the violin
            meanline=dict(visible=True),  # Show the mean line
            side="both",
            marker=dict(
                color="rgba(173, 216, 230, 5)",
                line=dict(color="rgba(173, 216, 230, 5)", width=1),
            ),  # Colors
            line=dict(color="rgba(173, 216, 230, 5)"),  # Outline color of the violin
        )
    )

    # Customize layout
    fig.update_layout(
        width=800,  # Set the width of the figure
        height=600,  # Set the height of the figure
        title={
            "text": title,  # Title text
            "x": 0.5,  # Center the title horizontally
            "xanchor": "center",  # Anchor the title's position to the center
        },
        yaxis=dict(title=property_name),
        template="seaborn",
    )
    return fig


def plot_scatter(df, x, y, title, x_label, y_label):
    """
    Plots a scatter plot of two variables.

    Parameters:
        df (pd.DataFrame): DataFrame containing the data.
        x (str): Column name for the x-axis values.
        y (str): Column name for the y-axis values.
        title (str): Title of the scatter plot.
        x_label (str): Label for the x-axis.
        y_label (str): Label for the y-axis.

    Returns:
        go.Figure: A Plotly scatter plot.
    """
    df[y] = df[y].astype(float)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df[x],
            y=df[y],
            mode="markers",
        )
    )

    # Customize layout
    fig.update_layout(
        width=1200,  # Set the width of the figure
        height=600,  # Set the height of the figure
        title={
            "text": title,  # Title text
            "x": 0.5,  # Center the title horizontally
            "xanchor": "center",  # Anchor the title's position to the center
        },
        xaxis_title=x_label,
        yaxis_title=y_label,
        template="seaborn",  # Updated to a standard Plotly template for compatibility
    )
    return fig


def plot_heatmap(df, x, y, z, title, x_label, y_label, z_label):
    """
    Plots a heatmap to visualize data intensity.

    Parameters:
        df (pd.DataFrame): DataFrame containing the data.
        x (str): Column name for the x-axis.
        y (str): Column name for the y-axis.
        z (str): Column name for the intensity values (color scale).
        title (str): Title of the heatmap.
        x_label (str): Label for the x-axis.
        y_label (str): Label for the y-axis.
        z_label (str): Label for the color scale.

    Returns:
        go.Figure: A Plotly heatmap.
    """
    fig = go.Figure()
    fig.add_trace(
        go.Heatmap(
            x=df[x],
            y=df[y],
            z=df[z],
            colorscale="Blues",  # Popular color scale for heatmaps
            colorbar=dict(title=z_label),  # Add a colorbar title
        )
    )

    # Customize layout
    fig.update_layout(
        width=1200,  # Set the width of the figure
        height=600,  # Set the height of the figure
        title={
            "text": title,  # Title text
            "x": 0.5,  # Center the title horizontally
            "xanchor": "center",  # Anchor the title's position to the center
        },
        xaxis_title=x_label,
        yaxis_title=y_label,
        template="seaborn",
    )
    return fig


def plot_boxplot(df, x, y, title, x_label, y_label):
    """
    Plots a box plot to show data distribution and outliers.

    Parameters:
        df (pd.DataFrame): DataFrame containing the data.
        x (str): Column name for the categories on the x-axis.
        y (str): Column name for the values on the y-axis.
        title (str): Title of the box plot.
        x_label (str): Label for the x-axis.
        y_label (str): Label for the y-axis.

    Returns:
        go.Figure: A Plotly box plot.
    """
    df[y] = df[y].astype(float)

    fig = go.Figure()
    fig.add_trace(
        go.Box(
            x=df[x],
            y=df[y],
        )
    )

    # Customize layout
    fig.update_layout(
        width=1200,  # Set the width of the figure
        height=600,  # Set the height of the figure
        title={
            "text": title,  # Title text
            "x": 0.5,  # Center the title horizontally
            "xanchor": "center",  # Anchor the title's position to the center
        },
        xaxis_title=x_label,
        yaxis_title=y_label,
        template="seaborn",
    )
    return fig


def plot_table(df, title):
    """
    Generates a Dash layout containing a DataTable with customizable title.

    Parameters:
    ----------
    df (pd.DataFrame): DataFrame containing the data.
    title (str) : The title displayed above the DataTable.

    Returns:
    -------
    dash.html.Div : A Dash layout containing a title (as an H4 element) and a Dash DataTable.
    """
    layout = html.Div(
        [
            html.H4(title),  # Add a title above the table
            dt.DataTable(
                id="example-table",
                columns=[{"name": col, "id": col} for col in df.columns],
                data=df.to_dict("records"),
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
    )
    return layout
