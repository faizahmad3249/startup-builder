---
name: startup-builder
description: Build and evaluate an early-stage startup plan from a founder's idea using the AI Startup Builder agent. Use when a user wants market research, a business plan, or a financial projection.
---

# AI Startup Builder Skill

## Purpose

Help aspiring founders turn an early-stage business idea into a structured starting plan. The project is built with the Google Agent Development Kit (ADK) and a Gemini-powered orchestrator.

## Intended users

- Aspiring entrepreneurs and student founders
- Early-stage startup teams
- Freelancers and innovators exploring a business idea

## Information to collect

Ask for missing information conversationally. Useful inputs include:

- **Startup idea:** What product or service will the business offer?
- **Industry:** Which market or sector does it operate in?
- **Target customer:** Who is expected to use or pay for it?
- **Location/market:** Which country, city, or region is being targeted?
- **Pricing:** What pricing or revenue model is being considered?
- **Constraints:** Available budget, team size, timeline, and goals

Do not block an initial exploration if the user only has a rough idea. State assumptions clearly and identify what needs validation.

## Available tools

The current implementation exposes three Python tools through `app/agent.py`:

1. `market_research(industry: str)`
   - Returns a market-research summary for the supplied industry.
2. `generate_business_plan(idea: str)`
   - Returns a basic business-plan structure, including value proposition, target audience, and go-to-market strategy.
3. `generate_financial_model(pricing: str)`
   - Returns a simple three-year ARR projection based on the supplied pricing strategy.

The `startup_orchestrator` agent should select and call the relevant tools based on the user's request, then combine the results into one coherent response.

## Recommended workflow

1. **Clarify the idea.** Summarize the product/service, customer, geography, and business model. Ask only for information that materially affects the plan.
2. **Research the market.** Call `market_research` with the relevant industry. Explain the returned result and flag assumptions.
3. **Create the business plan.** Call `generate_business_plan` with a concise description of the idea. Organize the result into a value proposition, target audience, and go-to-market strategy.
4. **Build the financial view.** If pricing information is available, call `generate_financial_model`. Explain that projections are estimates, not guarantees.
5. **Synthesize the output.** Present an executive summary, customer/problem, solution, market notes, business model, go-to-market plan, financial assumptions, risks, and next validation steps.
6. **Recommend next actions.** Give a short, prioritized checklist the founder can execute.

## Output format

When enough information is available, structure the response as:

- Startup concept and problem
- Target customers and value proposition
- Market research findings
- Competitor and differentiation questions (do not invent competitor facts)
- Business model and pricing assumptions
- Go-to-market strategy
- Three-year financial projection and its assumptions
- Key risks and unknowns
- First 5 validation or launch actions

Adapt the level of detail to the user's request. Keep the language practical and avoid unsupported claims.

## Accuracy and safety rules

- **Be transparent about tool limitations.** The current market-research, business-plan, and financial-model functions return predefined illustrative text. They do not currently retrieve live market data, verify competitors, or calculate a forecast from a detailed financial model.
- Never describe illustrative outputs as verified market statistics, live research, or guaranteed financial results.
- Do not fabricate citations, customer interviews, market sizes, competitor names, funding offers, or regulatory requirements.
- Label assumptions, estimates, and user-provided facts separately.
- For real market validation, recommend checking current authoritative sources and conducting customer interviews; do not imply that this repository already performs those checks.
- Do not provide legal, tax, or investment advice as a substitute for a qualified professional.
- Protect confidential business information. Do not request passwords, API keys, or other secrets.

## Project implementation notes

- Agent entry point: `app/agent.py`
- Agent name: `startup_orchestrator`
- Framework: Google ADK
- Model configuration: `app.config.config.model`
- Local setup: `uv sync`
- Playground: `agents-cli playground`
- Tests: `uv run pytest tests/unit tests/integration`

When changing the agent, preserve the configured model and existing project conventions unless the project owner explicitly requests otherwise.
