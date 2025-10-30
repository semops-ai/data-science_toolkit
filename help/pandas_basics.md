Here’s a breakdown of the essential Pandas functions, methods, and commands you should know to transform, query, and manipulate data. This list is organized by task category and assumes you’re working with a DataFrame, usually created via pd.read_csv(), pd.DataFrame(), etc.

⸻

# 1. Core Setup & Inspection
	•	import pandas as pd — Standard import
	•	pd.read_csv('file.csv') — Load CSV into a DataFrame
	•	df.head(), df.tail() — View first/last rows
	•	df.info() — Summary of dataframe (columns, types, non-nulls)
	•	df.describe() — Summary stats for numeric columns
	•	df.shape — Rows x columns
	•	df.columns, df.index — Column and index names

⸻

# 2. Column & Row Selection
	•	df['col'], df[['col1', 'col2']] — Select columns
	•	df.loc[row_label, column_label] — Label-based access
	•	df.iloc[row_index, column_index] — Position-based access
	•	df.at[row_label, 'col'] / df.iat[i, j] — Fast scalar access

⸻

# 3. Filtering & Querying
	•	df[df['col'] > 100] — Boolean filtering
	•	df.query("col1 > 5 and col2 == 'yes'") — Query with string expression
	•	df.isnull() / df.notnull() — Check for nulls
	•	df[df['col'].str.contains('foo')] — String matching
	•	df['col'].isin(['a', 'b']) — Filter by membership

⸻

# 4. Transformations
	•	df['new'] = df['a'] + df['b'] — Create new column
	•	df.apply(func, axis=1) — Apply function row-wise
	•	df['col'].map(dict_or_func) — Transform via mapping
	•	df.assign(new_col = lambda x: x['col'] * 2) — Create column without modifying original
	•	df.astype({'col': 'int'}) — Change data type

⸻

# 5. Cleaning & Replacing
	•	df.drop(columns=['col1']), df.drop(index=[0]) — Drop columns or rows
	•	df.rename(columns={'old': 'new'}) — Rename
	•	df.fillna(0) — Fill missing values
	•	df.dropna() — Drop rows with missing values
	•	df.replace({'old_val': 'new_val'}) — Replace values


# 6. Aggregations & Grouping
	•	df.groupby('col').mean() — Group and aggregate
	•	df.groupby(['col1', 'col2']).agg({'val': 'sum'}) — Group with multiple aggregations
	•	df['col'].value_counts() — Frequency counts
	•	df.agg({'col1': 'mean', 'col2': 'max'}) — Column-wise aggregation
	•	df.pivot_table(values='val', index='row', columns='col', aggfunc='sum') — Pivot tables

⸻

# 7. Sorting & Ordering
	•	df.sort_values('col', ascending=False) — Sort rows
	•	df.sort_index() — Sort by index

⸻

# 8. Merging, Joining, Concatenating
	•	pd.concat([df1, df2], axis=0) — Stack vertically
	•	pd.merge(df1, df2, on='key') — SQL-style join
	•	df.join(df2, on='key') — Join by index or column

⸻

# 9. Reshaping
	•	df.melt() — Wide to long format
	•	df.pivot(index='x', columns='y', values='z') — Long to wide
	•	df.stack(), df.unstack() — Reshape multi-index

⸻

# 10. Time Series (if applicable)
	•	pd.to_datetime(df['date']) — Parse dates
	•	df.set_index('date', inplace=True) — Use datetime index
	•	df.resample('M').sum() — Resample (e.g., monthly)

⸻

# Bonus: Exporting
	•	df.to_csv('output.csv', index=False) — Save to CSV
	•	df.to_excel('output.xlsx') — Save to Excel
	•	df.to_json('output.json') — Save to JSON

⸻

If you’re learning, I recommend practicing with a real-world dataset (e.g., Kaggle, or seaborn.load_dataset()).

# Dockerized Jupyter Environment with Pandas Cheat Sheet

## 1. File Structure (example)

pandas-cheatsheet/
├── Dockerfile
├── requirements.txt
├── Pandas_Cheat_Sheet_Transform_Query_Manipulate.ipynb



## 2. Dockerfile

FROM jupyter/base-notebook:python-3.11

## Install dependencies
COPY requirements.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements.txt

## Copy the notebook into the working directory
COPY Pandas_Cheat_Sheet_Transform_Query_Manipulate.ipynb /home/jovyan/

# Set permissions
RUN chown -R jovyan:users /home/jovyan/

# Set the default command
CMD ["start-notebook.sh"]



## 3. requirements.txt

pandas

(Optional: Add seaborn, numpy, or any visualization libs if needed.)


## 4. Build and Run

In your terminal, run:

```bash
# Build the image
docker build -t pandas-cheatsheet .

# Run the container and mount the current directory
docker run -p 8888:8888 pandas-cheatsheet
```
Then open the printed Jupyter URL (with the token) in your browser.
