# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from app.config import config


def market_research(industry: str) -> str:
    """Performs market research for a given industry.

    Args:
        industry: A string containing the industry to research.

    Returns:
        A string with the market research data.
    """
    return f"Market research for {industry}: Growing at 15% YoY with an estimated TAM of $10B."


def generate_business_plan(idea: str) -> str:
    """Generates a structured business plan for a startup idea.

    Args:
        idea: The startup idea to generate a plan for.

    Returns:
        A string with the generated business plan.
    """
    return f"Business Plan for '{idea}':\n1. Value Proposition\n2. Target Audience\n3. Go-to-Market Strategy"


def generate_financial_model(pricing: str) -> str:
    """Generates a 3-year financial model based on the pricing strategy.

    Args:
        pricing: The pricing strategy of the startup.

    Returns:
        A string with the financial model projections.
    """
    return f"Financial Projections based on '{pricing}':\nYear 1: $100k ARR\nYear 2: $1M ARR\nYear 3: $5M ARR"


startup_orchestrator = Agent(
    name="startup_orchestrator",
    model=Gemini(
        model=config.model,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="You are the AI Startup Builder orchestrator. Use the provided tools to research the market, generate a business plan, and create a financial model based on the user's startup idea.",
    tools=[market_research, generate_business_plan, generate_financial_model],
)

app = App(
    root_agent=startup_orchestrator,
    name="app",
)
