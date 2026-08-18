# Autonomous Research Agent

A local research assistant that searches the web with DuckDuckGo, uses an Ollama-hosted Llama 3 model to summarize results, and iteratively refines the research goal.

## Features

- Web search through DuckDuckGo
- Local Llama 3 inference through Ollama
- Reflection loop that improves the research goal for up to three iterations
- Terminal and Streamlit interfaces
- Downloadable research results from the Streamlit interface

## Requirements

- Python 3.9 or newer
- Ollama
- The Ollama `llama3` model
- Internet access for DuckDuckGo searches

## Local Setup

### 1. Clone or open the project

Open a terminal in the project directory:

```powershell
cd path\to\atonomous__research_agent
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```bat
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Python dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Install and prepare Ollama

Install Ollama from [ollama.com](https://ollama.com/download), then download the model used by this project:

```powershell
ollama pull llama3
```

Make sure Ollama is running before starting the agent. You can verify the model is available with:

```powershell
ollama list
```

## Run the Project

### Streamlit web app

```powershell
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

Enter a research goal, choose the maximum number of iterations, and select **Start Research**.

### Terminal interface

```powershell
python agent.py
```

When prompted, enter a research goal such as:

```text
What are the latest developments in quantum computing?
```

## How It Works

1. The agent sends the research goal to the local Llama 3 model.
2. The search tool retrieves relevant DuckDuckGo results.
3. The agent produces a research result.
4. A reflection step evaluates the result and creates an improved goal.
5. The loop repeats until the result is complete or the iteration limit is reached.

## Configuration

The default model and agent settings are defined in `agent.py`:

- Ollama model: `llama3`
- Temperature: `0.3`
- Terminal iteration limit: `3`
- Search results per query: `5`

The Streamlit interface lets you select between one and five iterations.

## Troubleshooting

- **Ollama connection error:** Start the Ollama application or run `ollama serve`, then retry.
- **Model not found:** Run `ollama pull llama3` and confirm it appears in `ollama list`.
- **Search failures:** Check that the machine has internet access; DuckDuckGo queries are not served locally.
- **PowerShell cannot activate the environment:** Run PowerShell as your user and allow local scripts with `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate the environment again.
