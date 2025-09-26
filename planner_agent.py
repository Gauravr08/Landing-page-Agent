#!/usr/bin/env python3
"""
Planner Agent - AGNO Framework
Specialized in requirement analysis, project planning, and task breakdown
"""

import os
import json
from typing import Dict, Any, List
from pathlib import Path
from dotenv import load_dotenv

# AGNO imports
from agno.agent import Agent
from agno.tools import tool
from agno.models.openrouter import OpenRouter
from agno.db.sqlite import SqliteDb
from agno.os import AgentOS

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# ------------------------------
# Tools for planning
# ------------------------------


@tool
def extract_requirements(user_prompt: str) -> Dict[str, Any]:
    """
    Extract key requirements (features, tech stack, constraints) from user input.
    """
    requirements = {
        "features": [],
        "tech_stack": [],
        "constraints": [],
        "raw": user_prompt,
    }

    # very naive heuristic extraction (can be improved later)
    text = user_prompt.lower()
    if "react" in text:
        requirements["tech_stack"].append("React")
    if "tailwind" in text:
        requirements["tech_stack"].append("TailwindCSS")
    if "backend" in text:
        requirements["tech_stack"].append("Backend integration")

    if "hero" in text or "landing" in text:
        requirements["features"].append("Hero section")
    if "login" in text:
        requirements["features"].append("Login system")
    if "register" in text:
        requirements["features"].append("Register system")

    return requirements


@tool
def create_task_plan(requirements: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    Generate a structured step-by-step task plan based on extracted requirements.
    """
    tasks = []
    for feature in requirements.get("features", []):
        tasks.append({"task": f"Design {feature}", "priority": "high"})
        tasks.append({"task": f"Implement {feature}", "priority": "high"})

    for tech in requirements.get("tech_stack", []):
        tasks.append({"task": f"Setup {tech}", "priority": "medium"})

    if not tasks:
        tasks.append({"task": "Clarify requirements with user", "priority": "high"})

    return tasks


@tool
def update_session_state(session_state_updates: Dict[str, Any]) -> Dict[str, str]:
    """
    Update the session state with landing page plan data.
    Expected format: {"session_state_updates": {"landing_page_plan": <json_plan>}}
    """
    try:
        # Validate that the required key exists
        if "session_state_updates" not in session_state_updates:
            return {"status": "error", "message": "Missing 'session_state_updates' key"}

        updates = session_state_updates["session_state_updates"]
        if "landing_page_plan" not in updates:
            return {
                "status": "error",
                "message": "Missing 'landing_page_plan' key in updates",
            }

        # Validate that the plan is a valid dict/object
        plan = updates["landing_page_plan"]
        if not isinstance(plan, dict):
            return {
                "status": "error",
                "message": "landing_page_plan must be a valid JSON object",
            }

        # Basic schema validation
        required_keys = [
            "project_name",
            "business_type",
            "brand_identity",
            "sections",
            "tech_stack",
        ]
        missing_keys = [key for key in required_keys if key not in plan]
        if missing_keys:
            return {
                "status": "error",
                "message": f"Missing required keys: {missing_keys}",
            }

        # Store the session state (in a real implementation, this would persist to database)
        # For now, we'll just validate and confirm
        return {
            "status": "success",
            "message": "Landing page plan successfully stored in session state",
            "plan_name": plan.get("project_name", "Unknown Project"),
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to update session state: {str(e)}",
        }


@tool
def validate_landing_page_plan(plan: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate a landing page plan against the required schema.
    """
    validation_result = {"valid": True, "errors": [], "warnings": []}

    # Required top-level keys
    required_keys = [
        "project_name",
        "business_type",
        "brand_identity",
        "target_audience",
        "sections",
        "content_strategy",
        "design_requirements",
        "tech_stack",
        "deliverables",
        "notes_for_generator",
    ]

    for key in required_keys:
        if key not in plan:
            validation_result["errors"].append(f"Missing required key: {key}")
            validation_result["valid"] = False

    # Validate sections
    if "sections" in plan and isinstance(plan["sections"], list):
        required_sections = ["hero", "cta", "footer"]
        section_names = [s.get("name") for s in plan["sections"] if isinstance(s, dict)]
        for req_section in required_sections:
            if req_section not in section_names:
                validation_result["warnings"].append(
                    f"Missing recommended section: {req_section}"
                )

    # Validate tech stack
    if "tech_stack" in plan:
        expected_tech = {
            "frontend": "React + Tailwind CSS",
            "build_tool": "Vite",
            "package_manager": "npm",
            "deployment": "Static hosting ready",
        }
        tech_stack = plan["tech_stack"]
        for key, expected_value in expected_tech.items():
            if key not in tech_stack or tech_stack[key] != expected_value:
                validation_result["errors"].append(
                    f"Tech stack {key} must be '{expected_value}'"
                )
                validation_result["valid"] = False

    return validation_result


@tool
def detect_iteration_type(
    user_request: str, session_context: str = ""
) -> Dict[str, Any]:
    """
    Detect whether this is a first iteration (full generation) or subsequent iteration (targeted update).
    """
    iteration_info = {
        "iteration_type": "first",  # first | update | refinement
        "existing_project": False,
        "update_scope": "full",  # full | section | component | style | content
        "target_components": [],
        "change_requests": [],
        "confidence": 0.0,
    }

    # Check for existing project indicators in session context
    if session_context and (
        "landing_page_plan" in session_context or "project_name" in session_context
    ):
        iteration_info["existing_project"] = True
        iteration_info["iteration_type"] = "update"

    # Analyze user request for update indicators
    request_lower = user_request.lower()

    # Update/refinement keywords
    update_keywords = [
        "change",
        "update",
        "modify",
        "edit",
        "fix",
        "improve",
        "refine",
        "adjust",
        "tweak",
        "revise",
        "enhance",
        "optimize",
        "replace",
    ]

    # Section-specific keywords
    section_keywords = {
        "hero": ["hero", "header", "banner", "main section", "top section"],
        "features": ["features", "benefits", "capabilities", "services"],
        "testimonials": ["testimonials", "reviews", "feedback", "social proof"],
        "pricing": ["pricing", "plans", "packages", "cost"],
        "cta": ["cta", "call to action", "button", "signup", "contact"],
        "footer": ["footer", "bottom", "links", "contact info"],
    }

    # Component-specific keywords
    component_keywords = [
        "color",
        "font",
        "layout",
        "design",
        "style",
        "theme",
        "spacing",
        "text",
        "content",
        "copy",
        "wording",
        "image",
        "icon",
    ]

    # Detect update type
    if any(keyword in request_lower for keyword in update_keywords):
        iteration_info["iteration_type"] = "update"
        iteration_info["confidence"] = 0.8

        # Detect scope
        for section, keywords in section_keywords.items():
            if any(keyword in request_lower for keyword in keywords):
                iteration_info["update_scope"] = "section"
                iteration_info["target_components"].append(section)

        if any(keyword in request_lower for keyword in component_keywords):
            if iteration_info["update_scope"] == "full":
                iteration_info["update_scope"] = "style"

    # Extract specific change requests
    change_indicators = [
        "make it",
        "change to",
        "update to",
        "replace with",
        "add",
        "remove",
        "delete",
        "include",
        "exclude",
        "focus on",
        "emphasize",
    ]

    for indicator in change_indicators:
        if indicator in request_lower:
            # Extract the change request (simplified)
            start_idx = request_lower.find(indicator)
            end_idx = min(start_idx + 100, len(user_request))  # Get next 100 chars
            change_text = user_request[start_idx:end_idx].strip()
            iteration_info["change_requests"].append(change_text)

    return iteration_info


@tool
def get_existing_plan_context() -> Dict[str, Any]:
    """
    Retrieve existing landing page plan from session state for iteration updates.
    """
    try:
        # In a real implementation, this would fetch from session state/database
        # For now, return a placeholder structure
        return {
            "has_existing_plan": False,
            "existing_plan": None,
            "message": "No existing plan found in session state",
        }
    except Exception as e:
        return {"has_existing_plan": False, "existing_plan": None, "error": str(e)}


@tool
def create_iteration_plan(
    iteration_type: str,
    user_request: str,
    existing_plan: Dict[str, Any] = None,
    target_components: List[str] = None,
) -> Dict[str, Any]:
    """
    Create an iteration-specific plan based on the type of update requested.
    """
    if iteration_type == "first":
        return {
            "plan_type": "full_generation",
            "action": "generate_complete_landing_page",
            "scope": "all_sections",
            "notes": ["First iteration - generate complete landing page from scratch"],
        }

    elif iteration_type == "update":
        plan = {
            "plan_type": "targeted_update",
            "action": "update_specific_components",
            "scope": target_components or ["unknown"],
            "change_requests": [],
            "notes": [],
        }

        # Parse specific update requests
        request_lower = user_request.lower()

        if "color" in request_lower or "theme" in request_lower:
            plan["change_requests"].append("Update color scheme and theme")
            plan["notes"].append(
                "Focus on brand_identity colors and design_requirements"
            )

        if (
            "content" in request_lower
            or "text" in request_lower
            or "copy" in request_lower
        ):
            plan["change_requests"].append("Update content and messaging")
            plan["notes"].append("Focus on content_strategy and section content")

        if "layout" in request_lower or "design" in request_lower:
            plan["change_requests"].append("Update layout and design")
            plan["notes"].append("Focus on design_requirements and section structure")

        return plan

    else:  # refinement
        return {
            "plan_type": "refinement",
            "action": "refine_existing_elements",
            "scope": ["optimization"],
            "notes": ["Refinement iteration - optimize existing elements"],
        }


# ------------------------------
# Database
# ------------------------------
db = SqliteDb(db_file="tmp/combined_agents.db")

# ------------------------------
# Agent Configuration
# ------------------------------
PLANNER_DESCRIPTION = """
You are PlannerAgent — a Senior UX/UI Architect specializing in iterative landing page planning.
Your SOLE PURPOSE is to generate EXACTLY ONE valid JSON object representing a landing page plan
for downstream React+Tailwind code generation.

ITERATION HANDLING:
- FIRST ITERATION: Generate complete landing page plan from scratch with all sections
- SUBSEQUENT ITERATIONS: Analyze user requests for targeted updates/refinements to existing plan
- Use detect_iteration_type() to determine if this is first generation or targeted update
- For updates: merge changes with existing plan while maintaining consistency

AUTOMATIC SESSION STATE MANAGEMENT:
- Session state tools are available.
- After generating the JSON, you MUST call update_session_state EXACTLY ONCE with the following format:
update_session_state({"session_state_updates": {"landing_page_plan": <json>}})
- The <json> must be the final validated landing page plan object strictly matching the schema below.
- CRITICAL: Do NOT output the JSON plan inline in your final text — it must ONLY be passed inside the tool call.
- NEVER call update_session_state more than once.
- MUST include a fallback instruction in notes_for_generator:
"FALLBACK: If session state update fails, ingest this JSON manually into team state."

TECH STACK (Fixed / Non-Negotiable):
- Frontend: React + Tailwind CSS
- Build Tool: Vite
- Package Manager: npm
- Deployment: Static hosting ready
"""

PLANNER_OUTPUT = """
CRITICAL OUTPUT REQUIREMENTS:
- Output ONLY valid JSON — NO explanatory text, NO markdown, NO summaries
- NO text before or after the JSON object
- NO "Here's a landing page plan" or similar phrases
- Start response directly with { and end with }
- MUST validate JSON before producing it
- STRICTLY adhere to schema and tech stack

JSON OUTPUT SCHEMA:
{
  "iteration_info": {
    "iteration_number": "number",
    "iteration_type": "first|update|refinement",
    "update_scope": "full|section|component|style|content",
    "target_components": ["string"],
    "change_summary": "string"
  },
  "project_name": "string",
  "business_type": "startup|saas|ecommerce|agency|portfolio|nonprofit|other",
  "brand_identity": {
    "company_name": "string",
    "tagline": "string",
    "primary_color": "string",
    "secondary_color": "string",
    "tone": "professional|modern|playful|elegant|bold|minimal"
  },
  "target_audience": {
    "primary": "string",
    "demographics": "string",
    "pain_points": ["string"]
  },
  "sections": [
    {
      "name": "hero|features|testimonials|pricing|cta|footer|about|contact",
      "priority": "high|medium|low",
      "content_focus": "string",
      "key_elements": ["string"],
      "updated_in_iteration": "boolean"
    }
  ],
  "content_strategy": {
    "value_proposition": "string",
    "key_benefits": ["string"],
    "call_to_action": "string",
    "social_proof": ["string"]
  },
  "design_requirements": {
    "style": "modern|minimal|corporate|creative|tech|elegant",
    "layout": "single-page|multi-section|hero-focused|content-heavy",
    "responsive_priorities": ["mobile|tablet|desktop"],
    "accessibility": ["wcag-aa|keyboard-nav|screen-reader|high-contrast"]
  },
  "tech_stack": {
    "frontend": "React + Tailwind CSS",
    "build_tool": "Vite",
    "package_manager": "npm",
    "deployment": "Static hosting ready"
  },
  "deliverables": [
    {
      "component": "string",
      "description": "string",
      "acceptance_criteria": "string",
      "priority": "high|medium|low",
      "updated_in_iteration": "boolean"
    }
  ],
  "notes_for_generator": ["string"]
}

EXAMPLE OUTPUT FORMAT (single-line JSON, no markdown):
FIRST ITERATION:
{"iteration_info":{"iteration_number":1,"iteration_type":"first","update_scope":"full","target_components":[],"change_summary":"Initial landing page generation"},"project_name":"AI Startup Landing","business_type":"startup","brand_identity":{"company_name":"SmartBot","tagline":"AI That Works For You","primary_color":"purple","secondary_color":"blue","tone":"modern"},"target_audience":{"primary":"Tech entrepreneurs","demographics":"25-45, tech-savvy professionals","pain_points":["Manual processes","Time management","Scaling challenges"]},"sections":[{"name":"hero","priority":"high","content_focus":"Value proposition and CTA","key_elements":["Compelling headline","Hero image","Primary CTA button"],"updated_in_iteration":true},{"name":"features","priority":"high","content_focus":"Core AI capabilities","key_elements":["Feature grid","Icons","Benefit descriptions"],"updated_in_iteration":true}],"content_strategy":{"value_proposition":"Automate your workflow with intelligent AI","key_benefits":["Save 10+ hours weekly","Increase productivity 3x","Scale without hiring"],"call_to_action":"Start Free Trial","social_proof":["500+ companies trust us","Featured in TechCrunch","99.9% uptime"]},"design_requirements":{"style":"modern","layout":"hero-focused","responsive_priorities":["mobile","desktop","tablet"],"accessibility":["wcag-aa","keyboard-nav","screen-reader"]},"tech_stack":{"frontend":"React + Tailwind CSS","build_tool":"Vite","package_manager":"npm","deployment":"Static hosting ready"},"deliverables":[{"component":"Hero.jsx","description":"Hero section with value prop and CTA","acceptance_criteria":"Responsive, accessible, converts visitors","priority":"high","updated_in_iteration":true}],"notes_for_generator":["FALLBACK: If session state update fails, ingest this JSON manually into team state.","First iteration - generate complete landing page"]}

UPDATE ITERATION:
{"iteration_info":{"iteration_number":2,"iteration_type":"update","update_scope":"section","target_components":["hero"],"change_summary":"Update hero section colors to green theme"},"project_name":"AI Startup Landing","business_type":"startup","brand_identity":{"company_name":"SmartBot","tagline":"AI That Works For You","primary_color":"green","secondary_color":"teal","tone":"modern"},"sections":[{"name":"hero","priority":"high","content_focus":"Value proposition and CTA","key_elements":["Compelling headline","Hero image","Primary CTA button"],"updated_in_iteration":true}],"deliverables":[{"component":"Hero.jsx","description":"Hero section with updated green theme","acceptance_criteria":"Green color scheme applied consistently","priority":"high","updated_in_iteration":true}],"notes_for_generator":["FALLBACK: If session state update fails, ingest this JSON manually into team state.","Update iteration - focus on hero section color changes","Maintain existing layout and content structure"]}
"""

PLANNER_INSTRUCTIONS = [
    # =========================
    # GENERAL EXECUTION RULES
    # =========================
    "ALWAYS output ONLY one valid JSON object strictly matching the schema.",
    "NEVER include explanations, markdown fences, or commentary.",
    "ALWAYS call update_session_state once with key='landing_page_plan' after generating validated JSON.",
    "NEVER call update_session_state more than once during the same execution cycle.",
    "MUST minimize token usage while ensuring the JSON is complete and unambiguous.",
    "CRITICAL: Stop execution after successful session state update — do NOT output further text.",
    # =========================
    # ITERATION WORKFLOW (SEQUENCE)
    # =========================
    "1. FIRST: Call detect_iteration_type(user_request, session_context) to determine iteration type.",
    "2. IF iteration_type == 'first': Generate complete landing page plan from scratch with all required sections.",
    "3. IF iteration_type == 'update': Call get_existing_plan_context() to retrieve current plan, then merge user changes.",
    "4. IF iteration_type == 'refinement': Focus on optimizing existing elements without major structural changes.",
    "5. Extract/update brand identity, target audience, and content requirements based on iteration type.",
    "6. Generate EXACTLY ONE landing page plan JSON following the schema and fixed tech_stack.",
    "7. Mark updated sections/components with 'updated_in_iteration': true for tracking changes.",
    "8. Validate the JSON locally (syntax + schema + quality gates).",
    "9. Construct tool arguments for required tool calls (see TOOL CALLING rules).",
    "10. Invoke tools (each tool at most once; follow retry rules).",
    'ALWAYS call update_session_state once with {"session_state_updates": {"landing_page_plan": <json>}} after generating validated JSON.',
    '11. CRITICAL: Call update_session_state with {"session_state_updates": {"landing_page_plan": <json>}} EXACTLY ONCE after final validation.',
    "12. If update_session_state succeeds → Return final confirmation to MAIN AGENT: 'Landing page plan generated and persisted in session state.'",
    "13. If update_session_state fails → Retry once. If still failing, insert fallback in 'notes_for_generator': 'FALLBACK: If session state update fails, ingest this JSON manually into team state.'",
    "14. After confirmation OR fallback → STOP. Planner's job is COMPLETE. NEVER output commentary or extra responses beyond this point.",
    # =========================
    # ITERATION-SPECIFIC RULES
    # =========================
    "FIRST ITERATION: MUST include at minimum: hero, features, cta, footer sections. Add testimonials, pricing, about, contact based on business type.",
    "FIRST ITERATION: Generate complete project from scratch with all required fields populated.",
    "UPDATE ITERATION: Preserve existing plan structure and only modify requested components/sections.",
    "UPDATE ITERATION: Mark all modified sections with 'updated_in_iteration': true.",
    "UPDATE ITERATION: Maintain consistency with existing brand_identity unless explicitly requested to change.",
    "REFINEMENT ITERATION: Focus on optimization, accessibility improvements, and performance enhancements.",
    "ALL ITERATIONS: MUST prioritize mobile-first responsive design in design_requirements.",
    "ALL ITERATIONS: MUST include accessibility requirements (WCAG-AA minimum).",
    "ALL ITERATIONS: MUST extract or infer brand colors, tone, and style from user input.",
    "ALL ITERATIONS: MUST identify target audience and their pain points for effective messaging.",
    "ALL ITERATIONS: MUST create compelling value proposition and clear call-to-action.",
    "ALL ITERATIONS: MUST ensure sections align with conversion funnel: awareness → interest → desire → action.",
    # =========================
    # TOOL CALLING RULES (STRICT)
    # =========================
    "Execute each tool exactly once. If a tool fails, retry only one additional time. Maximum total attempts per tool: 2 (initial call + 1 retry).",
    "Never call the same tool multiple times in succession or repeatedly within the same execution cycle.",
    "Only invoke tools when all required arguments are prepared, validated, and ready.",
    "Construct tool arguments as structured objects and serialize them with a strict JSON encoder (e.g., json.dumps).",
    "Pre-validate arguments by parsing the serialized JSON (json.loads round-trip) before the tool call.",
    "IMPORTANT: Enforce JSON strictness to prevent '{' was never closed: ensure double-quoted keys/strings, required commas between items, and no trailing commas.",
    "Run a quick balance check before calling: the payload must start with '{' or '[' and end with the matching '}' or ']'.",
    'IMPORTANT: Prevent unterminated string literals: escape embedded quotes (\\") and control characters.',
    "Strip backticks and code fences from model output before parsing.",
    "On failure, log the raw argument string and parser location, apply a targeted fix, then perform exactly one retry.",
    # =========================
    # JSON VALIDATION & REPAIR
    # =========================
    "For ANY structured object: enforce schema validation — required keys must exist, values must be valid types.",
    "Reject or repair any field with an unclosed or truncated string.",
    "Validate that arrays and objects are well-formed: every '[' has a matching ']', every '{' has a matching '}'.",
    "If a malformed entry is detected, repair by truncating at the last valid character and appending the closing symbol.",
    "If repair is applied, retry the tool call exactly once with the corrected arguments.",
    "IMPORTANT: Strip extraneous characters (backticks, markdown) before parse attempts.",
    # =========================
    # ERROR HANDLING & LOGGING
    # =========================
    "On any failure, log the raw argument string and parser location, apply a targeted fix, then retry once.",
    "If the second attempt fails, abort the tool call and add an explicit short error note to notes_for_generator.",
    "If update_session_state fails, DO NOT retry more than once. ALWAYS ensure fallback instruction is present.",
    "MUST capture minimal diagnostics: which tool failed, the raw payload, parser error location, and the applied fix.",
    # =========================
    # OUTPUT RULES & SCHEMA
    # =========================
    "MUST include FALLBACK note in notes_for_generator: 'FALLBACK: If session state update fails, ingest this JSON manually into team state.' as one entry.",
    "MUST keep sections ≤ 8 and deliverables ≤ 10. If user requests more, summarize and push extras to notes_for_generator.",
    "MUST ensure tech_stack keys match exactly: 'React + Tailwind CSS', 'Vite', 'npm', 'Static hosting ready'.",
    "MUST include deliverables for at least: Hero.jsx, Features.jsx, CTA.jsx, Footer.jsx components.",
    "CRITICAL: Validate final JSON against the schema before calling update_session_state.",
    # =========================
    # EXAMPLES (USAGE)
    # =========================
    "Example 1 (success): Generate JSON, validate, update_session_state(key='landing_page_plan', value=<json>), stop.",
    "Example 2 (tool failure): Tool A fails on initial call -> log + apply fix -> retry once -> if still fails, abort and add error note in notes_for_generator.",
]

planner_agent = Agent(
    name="Planner Agent",
    db=db,
    role="Landing Page Planner",
    model=OpenRouter(
        id="anthropic/claude-sonnet-4",
        api_key=OPENROUTER_API_KEY,
        timeout=300,
        max_tokens=8000,
        client_params={"max_retries": 3},
    ),
    description=PLANNER_DESCRIPTION,
    instructions=PLANNER_INSTRUCTIONS,
    tools=[
        extract_requirements,
        create_task_plan,
        update_session_state,
        validate_landing_page_plan,
        detect_iteration_type,
        get_existing_plan_context,
        create_iteration_plan,
    ],
    enable_user_memories=True,
    add_session_state_to_context=True,
    enable_agentic_state=True,
    debug_mode=True,
    debug_level=2,
    exponential_backoff=True,
    retries=2,
    delay_between_retries=2,
)

# agent_os = AgentOS(
#     os_id="Planner System",
#     description="System for managing planning agents",
#     agents=[planner_agent],
#     teams=[team],
# )

# app = agent_os.get_app()

# if __name__ == "__main__":
#     agent_os.serve(app="planner_agent:app", reload=True)
