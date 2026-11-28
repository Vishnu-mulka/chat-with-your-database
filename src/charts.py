import plotly.express as px


def auto_chart(df):
    """Make a simple chart when the result has 2 columns and the 2nd is numeric."""
    if df is None or len(df.columns) != 2 or len(df) < 2:
        return None
    x, y = df.columns
    if not str(df[y].dtype).startswith(("int", "float")):
        return None
    if "month" in x.lower() or "date" in x.lower() or "year" in x.lower():
        return px.line(df, x=x, y=y, markers=True)
    return px.bar(df, x=x, y=y)
