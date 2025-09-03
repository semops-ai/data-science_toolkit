
# Python
Python for data science (NumPy, Pandas, Matplotlib, Seaborn, scikit-learn), Object-Oriented Programming (OOP), decorators, debugging, and error handling.


Problem Solving: ML is not about memorizing algorithms, but "understanding data and patterns" and "breaking down complex problems."
Confidence: Develop strategies to "break down [new big problems] into manageable problems."

Pandas: Python's "primary data manipulation library," essential for handling tabular data (DataFrames). It's "Excel spreadsheets on steroids." Mastering Pandas means excelling in most data analysis positions, as "exploratory data analysis and data preparation are about 60 to 80% of a data scientist job."

Find any data you're interested in, import it, clean it, analyze it (plots, correlations, hypotheses), and present the results. This builds your portfolio.

# D

## Dockerized Jupyter Environment with Pandas Cheat Sheet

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

# Portable and use with Ike
You can bring the following with you to any client:
- A Dockerized profiling environment (Postgres, Jupyter, profiling libraries)
- A VS Code Dev Container with db drivers and AI tools
Scripts to:
- Profile any SQL DB
- Extract schema
- Parse SQL
- Suggest joins and relationships

## Use with Ike 
provide the schema, etc. - local supabase

# Local Supabase
ocker Compose (Recommended for Local Dev / Simple Hosting)

Supabase provides a self-hosted docker-compose stack.

Setup in 3 Steps:

## Resources
	•	Official Self-Hosting Guide:
https://supabase.com/docs/guides/self-hosting
	•	GitHub Docker Templates:
https://github.com/supabase/supabase/tree/master/docker
	•	Community Tooling:
	•	supabase/gotrue (auth)
	•	supabase/realtime
	•	postgrest/postgrest
	•	supabase/studio

# Notebooks

# Container for GitHub Template
Steps to Publish Your Dev Container as a GitHub Template

🔁 1. What You Need

To publish this project, you’ll need:
	•	A GitHub account
	•	Git installed locally
	•	This zip file extracted into a folder, e.g. my-dev-env/

     GitHub Codespaces Config

What it is:
GitHub Codespaces is a cloud-hosted version of VS Code with Dev Containers built in. You can use it to spin up your dev container in seconds from any browser — no install required.

What it enables:
	•	Your exact environment (Docker + Dev Container) runs in the cloud
	•	Anyone can click “Open in Codespaces” and get:
	•	Same Python packages
	•	Same extensions
	•	Same files + notebooks
	•	No need to install Docker, Python, Jupyter, etc. locally

# Local Supabase
Docker Compose (Recommended for Local Dev / Simple Hosting)

Supabase provides a self-hosted docker-compose stack.

Setup in 3 Steps:

## Resources
	•	Official Self-Hosting Guide:
https://supabase.com/docs/guides/self-hosting
	•	GitHub Docker Templates:
https://github.com/supabase/supabase/tree/master/docker
	•	Community Tooling:
	•	supabase/gotrue (auth)
	•	supabase/realtime
	•	postgrest/postgrest
	•	supabase/studio

# Synthetic Data
Open Source Libraries:

SDV (Synthetic Data Vault): A powerful Python library specifically designed for generating synthetic tabular, relational, and time-series data. It includes various models (including GAN-based like CTGAN, CopulaGAN, and statistical models). It's excellent for capturing complex relationships within and between tables. SDV offers functionalities for modeling and sampling.

Faker: (Less relevant for complex scenarios/relationships, but worth mentioning for simple mock data generation). Primarily for generating realistic-looking individual data points (names, addresses, simple numbers) but doesn't learn complex interdependencies or temporal patterns from existing data. Not suitable for simulating growth scenarios driven by underlying dynamics.
# Math
Essential Math for Machine Learning:
"You don't need to be a math genius... but you need to really understand the Core Concepts."
Basic Statistics and Probability: "The most important Branch." Khan Academy course recommended (approx. 50-100 hours).
Linear Algebra Fundamentals: Focus on operations with "vectors and matrices" and their meaning. Quicker than statistics (1-2 weeks). Khan Academy course recommended.
Calculus: Understand "what derivatives are conceptually and how they help in optimization problems." Focus on tools and basic rules of differentiation (1-2 weeks). Khan Academy course recommended.
Pro Tip: "Need working knowledge not a math PhD focus on intuition over proofs."


Scikit-learn (sklearn):
"The number one machine learning library in the world for basic machine learning algorithms."

ML Developer Stack Libraries:
NumPy, Pandas, Matplotlib for data manipulation and visualization.
Machine learning frameworks: PyTorch, TensorFlow, JAX.
