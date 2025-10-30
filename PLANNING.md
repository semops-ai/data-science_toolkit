# Capabilities I Need

I want to use this toolkit to:
- analyze, manipulate, and transform datasets according to the baseline set of requirements for any data science effort
- have tools and methods readily available to quickly understand whole new datasets through distribution, entity understanding, relationships
- Compare datasets to a reference architecture and have path to align with tookit
- Data model for multiple purposes and do system design, such as DDD or PMT
- create schemas and databases for a variety of purposes and search methods, including Vector for RAG, Graph, relational, etc.
- use ML models for use-cases like forecasting, classification, etc.
- clean datasets and add synthetic values when necessary
- Generate synthetic data to model systems, products, scenarios, design, forecasting. Create for testing, modeling, building.
- create pipelines to ingest, transform, with automation and observability - **NOTE: I am not looking to build a robust and production-level data engineering system, but I would likely need to be able to move data to and from storage and have scripts to identify diffs and transform data on a scheduled basis, keeping in mind that I will be building agentic systems.
- create structured data and aggregations for analytics and be able to ingest analytics from external sources (Google Analytics, LinkedIn, ad platforms, etc.)
- other outputs a typical "data science" function would be asked to do

For more detail on some of these use-cases, see: [docs](docs)

## Containerized Template

I would like to the toolkit to be in a dev container/docker container so that I can have different versions and keep environments clean and easily moved to different machines, etc.

### Container Setup & Rebuilding Strategy

**IMPORTANT for AI Assistants**: Before working on container configuration or troubleshooting build issues, always check `SETUP_GUIDE.md` and `SETUP_SUMMARY.md` for the current container setup strategy. This project uses an optimized rebuild approach where:

- Large ML packages and models are preserved on the host filesystem via bind mounts
- First build downloads packages once (~15 minutes)  
- Subsequent rebuilds for code changes are fast (2-3 minutes)
- Storage paths are configurable via `.env` for cross-platform compatibility

The container strategy is based on persistent model storage patterns (similar to ComfyUI template) to avoid re-downloading multi-GB ML packages during development iterations.

## Built-In Testing Validation
I am still learning a lot of this stuff, so when this toolkit is built, I would like to have some built-in test-data and scripts/code that can "Fire off" a work-flow of the new tools and capabilities we create so that I have the ability to use and understand the tools, libraries, models, etc.

## Local/ Open Source When Possible
I plan on using this in a local environment with my own GPU, but there will be models and other resources such as LLMs where I will need API endpoints, so we will have a hybrid set-up. I will add to the .env file as we develop. As you will see below, I already plan on using a local self-host of Supabase.


# Environment and Tools

## Current Environment

Review my current environment to see what other extensions may be useful. Extensions I have that should be useful are:

- Python, Pylance, Python Debugger, Python Environments
- Jupyter
- Mermaid

## Tools, Packages, I need to add
The following describes the set of tools/libraries, etc. that I need as well as details on my current environment and tools I already have. 
My research has revealed that these are the basic set of Python libraries I will need 
Python for data science, but I am not sure of everything I will need, so please suggest more:
- NumPy
- Pandas
- Matplotlib
- Seaborn
- scikit-learn
- sqlalchemy
- psycopg2-binary
- ydata-profiling
- duckdb
- sqlparse

I have the Mermaid VS Code extension and wish to use this as my diagramming, ERD tool. The toolkit should create .mmd files where appropriate.

## Database

I know that I will need database and SQL tools, and I'm looking for best fit. Based on my other projects, my 

https://supabase.com/docs/guides/self-hosting/docker. If there are other SQL tools or libraries I should have, please let me know, and if I should be using postgres without the Supabase features or some other lightweight database formats, please let me know and build that in.
