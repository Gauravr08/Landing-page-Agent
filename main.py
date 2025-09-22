#!/usr/bin/env python3
"""
Orchestrator - Combines PlannerAgent + LandingPageAgent into a team
"""

import os
from dotenv import load_dotenv
from agno.os import AgentOS
from agno.team import Team
from agno.models.openrouter import OpenRouter
from agno.db.sqlite import SqliteDb

# Import agents
from planner_agent import planner_agent
from landing_page_agent import landing_page_agent

load_dotenv()

# Database
db = SqliteDb(db_file="tmp/combined_agents.db")

# Team configuration
COMBINED_description = """
Iterative Landing Page Development Team specialized in creating and refining production-ready landing pages.
This team combines intelligent planning with React+Tailwind implementation to deliver responsive, modern web experiences.
Supports both initial generation and iterative improvements based on user feedback.

ITERATION CAPABILITIES:
- First iteration: Complete landing page generation from user requirements
- Update iterations: Targeted modifications to specific sections or components
- Refinement iterations: Performance and accessibility optimizations
- Session state management: Maintains project context across iterations
"""

COMBINED_instructions = [
    "You are a team leader coordinating iterative landing page development between a Planner Agent and a Landing Page Generator Agent.",
    "WORKFLOW FOR ALL ITERATIONS:",
    "1. ALWAYS delegate to Planner Agent FIRST to analyze requirements and determine iteration type (first/update/refinement).",
    "2. Planner Agent will create/update the landing page plan and store it in session state.",
    "3. THEN delegate to Landing Page Generator Agent to implement the plan.",
    "4. Landing Page Generator will read the plan from session state and generate appropriate components.",
    "5. Ensure consistency between planning and implementation phases.",
    "FIRST ITERATION: Generate complete landing page with all sections and configuration files.",
    "UPDATE ITERATIONS: Focus only on requested changes while maintaining existing structure.",
    "REFINEMENT ITERATIONS: Optimize performance, accessibility, and user experience.",
    "Always maintain session state continuity between iterations for consistent results.",
]

COMBINED_expected_output = """
FIRST ITERATION:
- Complete landing page project with structured plan
- Full React+Tailwind implementation with all sections
- Configuration files (package.json, tailwind.config.js, etc.)
- Production-ready, responsive design

UPDATE ITERATIONS:
- Updated landing page plan reflecting changes
- Modified components based on user requests
- Maintained consistency with existing design system

REFINEMENT ITERATIONS:
- Optimized components for performance and accessibility
- Enhanced user experience and conversion optimization
- Improved code quality and maintainability
"""

# Combined team with both agents
landing_page_team = Team(
    name="Iterative Landing Page Development Team",
    members=[planner_agent, landing_page_agent],
    model=OpenRouter(
        id="qwen/qwen3-max",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        timeout=600,
        client_params={"max_retries": 2},
        max_tokens=15000,
    ),
    db=db,
    add_session_state_to_context=True,
    enable_agentic_state=True,
    delegate_task_to_all_members=False,
    determine_input_for_members=True,
    respond_directly=False,
    tool_call_limit=None,
    description=COMBINED_description,
    instructions=COMBINED_instructions,
    expected_output=COMBINED_expected_output,
    show_members_responses=True,
    exponential_backoff=True,
    retries=2,
    delay_between_retries=3,
    debug_mode=True,
    debug_level=2,
)

# Orchestrator OS
agent_os = AgentOS(
    os_id="Landing Page Orchestrator",
    agents=[planner_agent,landing_page_agent],
    description="End-to-end system for planning and generating landing pages",
    teams=[landing_page_team],
)

app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="main:app", reload=True)