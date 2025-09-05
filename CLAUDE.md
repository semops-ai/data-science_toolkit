### 🔄 Project Awareness & Context
- **Always read `PLANNING.md`** at the start of a new conversation to understand the project's architecture, goals, style, and constraints.

### 🐳 Container Setup (Critical for Rebuilds)
**Container Strategy**: Optimized model persistence to avoid re-downloading large ML packages

**Key Files:**
- `.devcontainer/devcontainer.json` - Dev container configuration with bind mounts
- `requirements-core.txt` - Essential packages (~500MB, fast build)
- `requirements-heavy.txt` - Optional ML packages (~6-8GB, install on-demand)
- `scripts/install-heavy-packages.sh` - On-demand heavy package installer

**Container Naming & Ports:**
- Container name: `datasci-toolkit-dev` (prevents random names like "hardcore_cohen")
- Jupyter port: 8888 (explicitly mapped in runArgs)
- Hostname: `datasci-dev`

**Storage Strategy:**
- **Models/Cache**: `${localWorkspaceFolder}/models/` and `.cache/` - PERSIST across rebuilds
- **Data**: `${localWorkspaceFolder}/data/` - Use workspace (dev) or external drive (compose)
- **Environment**: Use `.env` file with `DATA_DRIVE_PATH` for Docker Compose

**Build Optimization:**
- Base image: ~3GB (core packages only)
- Heavy packages: Install when needed with `/workspace/scripts/install-heavy-packages.sh`
- Cache cleanup: `--no-cache-dir`, apt cleanup in Dockerfile

**Common Issues:**
- Random container names → Check `runArgs` in devcontainer.json
- Port binding issues → Verify `-p=8888:8888` in runArgs
- Large rebuild times → Use core requirements first, heavy packages on-demand
- Drive path issues → Use `${localWorkspaceFolder}` not hardcoded paths
- Claude extension disabled → Ensure `"anthropic.claude-dev"` is in devcontainer.json extensions list

### 🧱 Code Structure & Modularity
- **Never create a file longer than 500 lines of code.** If a file approaches this limit, refactor by splitting it into modules or helper files.
- **Organize code into clearly separated modules**, grouped by feature or responsibility.
  For agents this looks like:
    - `agent.py` - Main agent definition and execution logic 
    - `tools.py` - Tool functions used by the agent 
    - `prompts.py` - System prompts
- **Use clear, consistent imports** (prefer relative imports within packages).
- **Use clear, consistent imports** (prefer relative imports within packages).
- **Use python_dotenv and load_env()** for environment variables.

Follow Python style guides.
Use "meaningful variable names
Utilize list comprehensions and generators.
Add error handling, commenting, and documentation.
Lean towards Object-Oriented Programming (OOP), decorators, debugging, and error handling.
Create unit tests.


### 🧪 Testing & Reliability
- **Always create Pytest unit tests for new features** (functions, classes, routes, etc).
- **After updating any logic**, check whether existing unit tests need to be updated. If so, do it.
- **Tests should live in a `/tests` folder** mirroring the main app structure.
  - Include at least:
    - 1 test for expected use
    - 1 edge case
    - 1 failure case


### 📎 Style & Conventions
- **Use Python** as the primary language.
- **Follow PEP8**, use type hints, and format with `black`.
- **Use `pydantic` for data validation**.
- Use `FastAPI` for APIs and `SQLAlchemy` or `SQLModel` for ORM if applicable.
- Write **docstrings for every function** using the Google style:
  ```python
  def example():
      """
      Brief summary.

      Args:
          param1 (type): Description.

      Returns:
          type: Description.
      """
  ```

### 📚 Documentation & Explainability
- **Update `README.md`** when new features are added, dependencies change, or setup steps are modified.
- **Comment non-obvious code** and ensure everything is understandable to a mid-level developer.
- When writing complex logic, **add an inline `# Reason:` comment** explaining the why, not just the what.

### 🧠 AI Behavior Rules
- **Never assume missing context. Ask questions if uncertain.**
- **Never hallucinate libraries or functions** – only use known, verified Python packages.
- **Always confirm file paths and module names** exist before referencing them in code or tests.
