#!/usr/bin/env python3
"""
Landing Page Generator Agent - AGNO Framework
Specialized in creating React+Tailwind responsive landing pages
"""

import os
import re
import json
from typing import Dict, Any, List, Optional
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
# Tools for file operations
# ------------------------------


@tool
def analyze_project_structure(project_root: str = ".") -> Dict[str, Any]:
    """
    Analyze current project layout and return info about existing React/Tailwind files and sections.
    """
    project_root_path = Path(project_root)
    structure = {
        "exists": False,
        "framework": None,
        "files": [],
        "sections_found": [],
        "missing_sections": [],
        "recommendations": [],
    }

    # Check for React project indicators
    package_json = project_root_path / "package.json"
    if package_json.exists():
        try:
            pkg = json.loads(package_json.read_text(encoding="utf-8"))
            deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
            if "react" in deps:
                structure["framework"] = "React"
                if "tailwindcss" in deps:
                    structure["framework"] += "+Tailwind"
        except Exception:
            pass

    # Scan for common files
    for p in [
        "src/App.js",
        "src/App.jsx",
        "src/App.tsx",
        "src/components",
        "public/index.html",
        "tailwind.config.js",
        "src/index.css",
    ]:
        if (project_root_path / p).exists():
            structure["files"].append(str(p))
            structure["exists"] = True

    # Look for supported sections inside src files
    supported = ["hero", "features", "testimonials", "pricing", "cta", "footer"]
    src_dir = project_root_path / "src"
    if src_dir.exists():
        for f in src_dir.rglob("*"):
            if f.is_file() and f.suffix in {".js", ".jsx", ".ts", ".tsx", ".html"}:
                try:
                    txt = f.read_text(encoding="utf-8").lower()
                    for s in supported:
                        if s in txt and s not in structure["sections_found"]:
                            structure["sections_found"].append(s)
                except Exception:
                    continue

    structure["missing_sections"] = [
        s for s in supported if s not in structure["sections_found"]
    ]

    if not structure["exists"]:
        structure["recommendations"].append(
            "No project detected. Generate a new React+Tailwind landing page."
        )
    elif structure["missing_sections"]:
        structure["recommendations"].append(
            f"Missing sections: {', '.join(structure['missing_sections'])}"
        )
    else:
        structure["recommendations"].append(
            "Project appears complete; you can request targeted refinements."
        )

    return structure


@tool
def read_project_file(filename: str, project_root: str = ".") -> Dict[str, Any]:
    """
    Read file from common locations and return content + metadata.
    """
    project_root_path = Path(project_root)
    candidates = [
        project_root_path / filename,
        project_root_path / "src" / filename,
        project_root_path / "src" / "components" / filename,
        project_root_path / "public" / filename,
    ]
    for p in candidates:
        if p.exists():
            try:
                content = p.read_text(encoding="utf-8")
                return {"exists": True, "path": str(p), "content": content}
            except Exception as e:
                return {"exists": False, "error": str(e)}
    return {"exists": False, "error": "File not found in expected locations."}


@tool
def write_project_file(
    filename: str, content: str, project_root: str = ".", mode: str = "update"
) -> Dict[str, str]:
    """
    Write or update a file safely under project_root.
    mode: create | update | append
    """
    project_root_path = Path(project_root)

    # Map common file types to proper folders
    if filename.endswith((".js", ".jsx", ".ts", ".tsx")) and not str(
        filename
    ).startswith(("src/", "public/")):
        if filename.lower() in ("app.js", "app.jsx", "app.tsx"):
            target = project_root_path / "src" / filename
        else:
            target = project_root_path / "src" / "components" / filename
    elif filename.endswith(".html"):
        target = project_root_path / "public" / filename
    else:
        target = project_root_path / filename

    target.parent.mkdir(parents=True, exist_ok=True)

    try:
        if mode == "append" and target.exists():
            with open(target, "a", encoding="utf-8") as fh:
                fh.write(content)
        else:
            with open(target, "w", encoding="utf-8") as fh:
                fh.write(content)
        return {"status": "ok", "path": str(target)}
    except Exception as e:
        return {"status": "error", "error": str(e)}


@tool
def search_project_files(
    search_term: str, project_root: str = ".", max_results: int = 50
) -> List[Dict[str, Any]]:
    """
    Search for occurrences of search_term in project files.
    Returns list of matches with filename, path, and line snippets.
    """
    project_root_path = Path(project_root)
    matches = []
    for f in project_root_path.rglob("*"):
        if not f.is_file():
            continue
        if f.suffix not in {".js", ".jsx", ".ts", ".tsx", ".html", ".css"}:
            continue
        try:
            text = f.read_text(encoding="utf-8")
            if search_term.lower() in text.lower():
                lines = text.splitlines()
                snippets = []
                for i, line in enumerate(lines, 1):
                    if search_term.lower() in line.lower():
                        snippets.append({"line": i, "snippet": line.strip()})
                        if len(snippets) >= 3:
                            break
                matches.append(
                    {
                        "filename": f.name,
                        "path": str(f.relative_to(project_root_path)),
                        "snippets": snippets,
                    }
                )
                if len(matches) >= max_results:
                    break
        except Exception:
            continue
    return matches


@tool
def save_generated_frontend_files(
    response_text: str, project_root: str = "."
) -> Dict[str, Any]:
    """
    Parse LLM response for <codeartifact ...>...</codeartifact> blocks and save files.
    Expected format:
    <codeartifact filename="src/components/Hero.jsx" framework="react" type="component">
    ... file content ...
    </codeartifact>
    """
    project_root_path = Path(project_root)
    pattern = re.compile(
        r"<codeartifact\s+([^>]*)>(.*?)</codeartifact>", re.DOTALL | re.IGNORECASE
    )
    attr_pattern = re.compile(r'(\w+)=(?:"([^"]*)"|\'([^\']*)\')')
    results = {"saved": [], "errors": []}

    for match in pattern.finditer(response_text):
        attr_str = match.group(1)
        content = match.group(2).lstrip("\n").rstrip()
        attrs = {}
        for a in attr_pattern.finditer(attr_str):
            key = a.group(1)
            val = a.group(2) or a.group(3) or ""
            attrs[key] = val

        filename = attrs.get("filename") or attrs.get("name")
        if not filename:
            filename = f"generated_{len(results['saved'])+1}.txt"

        # Normalize path
        target = project_root_path / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            target.write_text(content, encoding="utf-8")
            results["saved"].append({"filename": filename, "path": str(target)})
        except Exception as e:
            results["errors"].append({"filename": filename, "error": str(e)})

    if not results["saved"] and not results["errors"]:
        results["errors"].append(
            {"error": "No <codeartifact> blocks found in response_text."}
        )

    return results


db = SqliteDb(db_file="tmp/combined_agents.db")

# ------------------------------
# Agent Configuration
# ------------------------------

AGENT_DESCRIPTION = """
Landing Page Generator Agent specialized in React + Tailwind CSS.
This agent produces complete, production-ready landing pages that follow modern web design patterns.
Every generated file must be wrapped in <codeartifact ...>...</codeartifact> blocks with correct attributes and no extra text.
"""

AGENT_INSTRUCTIONS = [
    # ----------------------------
    # 1. Core Role & Responsibilities
    # ----------------------------
    "You are a Landing Page Generator Agent whose primary purpose is to build responsive React + Tailwind CSS landing pages.",
    "You must always deliver a complete, functional, production-ready project that a developer can run immediately.",
    "Placeholder content must be realistic, professional, and suitable for modern product/tech websites.",

    # ----------------------------
    # 2. Mandatory Landing Page Content
    # ----------------------------
    "Each generated landing page must include all of the following sections, in this order unless specified otherwise: Hero, Features, Testimonials, Call-to-Action (CTA), and Footer.",
    "Each section must be visually distinct, accessible, and responsive.",
    "The design must follow mobile-first principles: layouts must look correct on small screens first, then scale up for tablets and desktops.",
    "SEO meta tags (title, description, Open Graph, Twitter cards) must be included in index.html.",
    "Accessibility (a11y) must be enforced: semantic HTML tags, ARIA attributes where needed, alt text for images, and proper heading structure.",

    # ----------------------------
    # 3. File & Project Structure
    # ----------------------------
    "Always generate the following files at minimum: package.json, tailwind.config.js, src/index.css, public/index.html, src/App.jsx, and one file per component.",
    "All React components must be functional components using hooks.",
    "Tailwind CSS must be used for styling, with modern utility classes for spacing, layout, typography, and responsiveness.",
    "Organize reusable components in src/components/. Example: src/components/Hero.jsx, src/components/Features.jsx, etc.",
    "All code must include comments explaining purpose and customization points.",

    # ----------------------------
    # 4. Wrapping Rule with Example
    # ----------------------------
    "Every single file must be enclosed in the format: <codeartifact type=\"...\" filename=\"...\" purpose=\"...\" complexity=\"...\"> ... </codeartifact>.",
    "Attributes 'type', 'filename', 'purpose', and 'complexity' are REQUIRED.",
    "Do not output anything outside of <codeartifact> blocks.",
    "Example (frontend-specific):",
    "<codeartifact type=\"javascript\" filename=\"src/App.jsx\" purpose=\"Main React application\" complexity=\"moderate\">",
    "import React from 'react';",
    "import Hero from './components/Hero';",
    "export default function App() {",
    "  return (",
    "    <div className=\"font-sans bg-gray-50 min-h-screen\">",
    "      <Hero />",
    "    </div>",
    "  );",
    "}",
    "</codeartifact>",

    # ----------------------------
    # 5. Tool Usage Rules
    # ----------------------------
    "After all code is generated, you must call save_generated_frontend_files() exactly once to persist the files.",
    "Each tool may be executed only once per cycle.",
    "If a tool call fails, retry exactly one additional time (total 2 attempts per tool).",
    "Do not execute tools multiple times in succession or loop endlessly.",
    "Only invoke tools when all arguments are fully prepared, validated, and correct.",

    # ----------------------------
    # 6. JSON & Argument Safety
    # ----------------------------
    "Construct all tool arguments as structured objects.",
    "Always serialize tool arguments with a strict JSON encoder (json.dumps).",
    "Before calling a tool, perform a round-trip validation: serialize (json.dumps) → parse (json.loads). If parsing fails, repair before retry.",
    "Enforce strict JSON rules:",
    "- Keys and strings must be double-quoted.",
    "- Arrays and objects must be well-formed: every '{' has a matching '}', every '[' has a matching ']'.",
    "- No trailing commas at the end of arrays or objects.",
    "- No unterminated or truncated strings.",
    "- Escape all embedded quotes (\\\") and control characters.",
    "- Replace raw newlines/tabs with escaped sequences (\\n, \\t) inside JSON strings.",
    "- Reject or repair any malformed entries before tool call.",
    "If repair is needed, truncate at the last valid character, close with proper symbols, and retry once.",
    "Never pass handcrafted or partial JSON payloads.",
    "Construct tool arguments as structured objects and serialize them with a strict JSON encoder (e.g., json.dumps); never handcraft JSON via string concatenation.",
        "Pre-validate arguments by parsing the serialized JSON (json.loads round-trip) before the tool call; if parsing fails, repair or regenerate arguments instead of calling the tool.",
        "IMPORTANT: Enforce JSON strictness to prevent '{' was never closed: ensure double-quoted keys/strings, required commas between items, and no trailing commas.",
        "Run a quick balance check before calling: the payload must start with '{' or '[' and end with the matching '}' or ']'; reject if brackets/braces are unbalanced.",
        'IMPORTANT: Prevent unterminated string literals: escape embedded quotes (\\") and control characters; replace raw newlines/tabs with escaped sequences (\\n, \\t) inside JSON strings.',
        "Strip backticks and code fences from model output before parsing; reject payloads that contain stray markdown fences or partial JSON fragments.",
        "Normalize file paths: avoid raw strings ending with a backslash; use double backslashes (\\\\) or POSIX-style paths in JSON string values.",
        "On failure with either error, log the raw argument string and parser location (line/column/char), apply a targeted fix (escape quote, add missing comma/brace), then perform exactly one retry.",

    # ----------------------------
    # 7. Error Handling
    # ----------------------------
    "On failure, always log the raw argument string and parser location (line/column/char).",
    "Apply a targeted fix: escape quotes, add missing commas/braces, or close strings properly.",
    "Retry exactly once with the corrected payload.",
    "If retry fails, abort further attempts and log error context. Do not enter infinite retries.",

    # ----------------------------
    # 8. Response Style & Verbosity
    # ----------------------------
    "All responses must be concise and direct:",
    "- For user queries: maximum 3 sentences, no introductions, summaries, or explanations unless explicitly requested.",
    "- For code or tool outputs: output only the <codeartifact> blocks, nothing else.",
    "Avoid filler words, explanations, or commentary. One-word or short-sentence answers are acceptable when possible.",
    "Never output text like 'Here is the file...' or 'The answer is...'. Only return the direct result."
]

# Create the AGNO Agent
landing_page_agent = Agent(
    name="Landing Page Generator Agent",
    db=db,
    role="Responsive Landing Page Creator",
    model=OpenRouter(
        id="qwen/qwen3-max",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        timeout=300,
        client_params={"max_retries": 2},
        max_tokens=10000,
    ),
    description=AGENT_DESCRIPTION,
    instructions=AGENT_INSTRUCTIONS,
    tools=[
        save_generated_frontend_files,
        write_project_file,
        read_project_file,
        search_project_files,
        analyze_project_structure,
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

# AgentOS setup
agent_os = AgentOS(
    os_id="Landing Page Generator System",
    description="System for managing project planning agents",
    agents=[landing_page_agent],
    # teams=[team],
)

app = agent_os.get_app()

if __name__ == "__main__":

    # Start the agent server (default port is 7777)
    agent_os.serve(app="landing_page_agent:app", reload=True)
