# AI Startup Builder

An intelligent agent built using the Google ADK (Agent Development Kit). This agent acts as a startup orchestrator capable of autonomously researching markets, generating business plans, and creating financial models for new startup ideas.

## Features
- **Market Research**: Simulates fetching the latest market trends and TAM for a given industry.
- **Business Plan Generation**: Generates structured value propositions and go-to-market strategies.
- **Financial Modeling**: Creates 3-year ARR projections based on pricing strategies.
- **Built with ADK**: Uses the standard Google ADK Agent structure with local tools.

and then push the initial version to a GitHub repository.

**Prerequisite**

To perform the tasks in this section, there are a few prerequisites:

- Git
- Antigravity CLI
- Python 3 environment
- Setup `gh` ([GitHub CLI tool](https://cli.github.com/)).
- Familiarity with Git basics and a bit of programming knowledge

We will assume that you have launched Antigravity CLI in a **specific folder of your choice**. In our case, we have launched Antigravity CLI from the initial home folder : `agy-cli-projects` and another folder `bq-releases-notes` inside of that.

Start with an initial prompt. Think of it as a specification for your application. Feel free to modify it as you see fit. Keep in mind that throughout the session with Antigravity CLI, it will ask you for permissions to create the files, etc. Do give the required permissions.

```text
Please build a web application for me using Python Flask and plain vanilla HTML, JS, CSS.

A simple refresh button with a spinner is good enough, anytime I'd like to refresh the data.

I would also like the ability to take any specific update, select it and then Tweet about it.
```

## Setup & Running
1. Make sure you have `agents-cli` installed: `uv tool install google-agents-cli`
2. Install project dependencies:
   ```bash
   uv sync
   ```
3. Run the playground to interact with the agent:
   ```bash
   agents-cli playground
   ```
   *(On Windows, you can use: `uv run adk web app --host 127.0.0.1 --port 18081 --reload_agents`)*

## Testing
Run unit and integration tests:
```bash
uv run pytest tests/unit tests/integration
```
