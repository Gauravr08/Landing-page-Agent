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
    Parse LLM response for <codeartifact ...>...</codeartifact> blocks and save files using the artifact parser.
    Expected format:
    <codeartifact filename="src/components/Hero.jsx" type="javascript" purpose="Hero component">
    ... file content ...
    </codeartifact>
    """
    # Import the artifact parser
    import sys
    import os
    from pathlib import Path

    # Add utils to path - try multiple approaches
    current_dir = os.path.dirname(os.path.abspath(__file__))
    utils_dir = os.path.join(current_dir, "utils")

    # If utils is not in current directory, try parent directory
    if not os.path.exists(utils_dir):
        utils_dir = os.path.join(os.path.dirname(current_dir), "utils")

    if str(utils_dir) not in sys.path:
        sys.path.append(str(utils_dir))

    try:
        from artifact_parser import extract_code_artifacts, save_artifacts_to_files
    except ImportError:
        try:
            # Try with utils prefix
            from utils.artifact_parser import (
                extract_code_artifacts,
                save_artifacts_to_files,
            )
        except ImportError:
            return {
                "saved": [],
                "errors": [
                    {
                        "error": f"Could not import artifact parser from {utils_dir}. Please ensure utils/artifact_parser.py exists."
                    }
                ],
            }

    results = {"saved": [], "errors": [], "artifacts_found": 0}

    try:
        # Extract artifacts using the parser
        artifacts = extract_code_artifacts(response_text)
        results["artifacts_found"] = len(artifacts)

        if not artifacts:
            results["errors"].append(
                {
                    "error": "No <codeartifact> blocks found in response_text. Please ensure code is wrapped in proper codeartifact tags."
                }
            )
            return results

        # Save artifacts to the project root directory
        created_files = save_artifacts_to_files(artifacts, project_root)

        # Format results to match expected structure
        for i, (artifact, file_path) in enumerate(zip(artifacts, created_files)):
            if file_path:  # Successfully created
                results["saved"].append(
                    {
                        "filename": artifact.filename,
                        "path": file_path,
                        "type": artifact.type,
                        "purpose": artifact.purpose,
                        "complexity": artifact.complexity,
                        "dependencies": artifact.dependencies,
                    }
                )
            else:  # Failed to create
                results["errors"].append(
                    {
                        "filename": artifact.filename,
                        "error": f"Failed to save {artifact.filename}",
                    }
                )

        # Log summary
        print(f"✅ Artifact Parser Results:")
        print(f"   📄 Artifacts found: {len(artifacts)}")
        print(f"   💾 Files saved: {len(results['saved'])}")
        print(f"   ❌ Errors: {len(results['errors'])}")

        return results

    except Exception as e:
        results["errors"].append({"error": f"Artifact parser failed: {str(e)}"})
        return results


@tool
def save_generated_files(
    response_text: str,
    project_name: str = "landing-page-project",
    base_path: str = "generated_projects",
) -> Dict[str, Any]:
    """
    Enhanced file saving tool that uses the artifact parser to save generated project files.
    Creates a structured project directory with proper organization.
    """
    # Import the artifact parser
    import sys
    import os
    from pathlib import Path

    # Add utils to path - try multiple approaches
    current_dir = os.path.dirname(os.path.abspath(__file__))
    utils_dir = os.path.join(current_dir, "utils")

    # If utils is not in current directory, try parent directory
    if not os.path.exists(utils_dir):
        utils_dir = os.path.join(os.path.dirname(current_dir), "utils")

    if str(utils_dir) not in sys.path:
        sys.path.append(str(utils_dir))

    try:
        from artifact_parser import extract_code_artifacts, save_artifacts_to_files
    except ImportError:
        try:
            # Try with utils prefix
            from utils.artifact_parser import (
                extract_code_artifacts,
                save_artifacts_to_files,
            )
        except ImportError:
            return {
                "success": False,
                "error": f"Could not import artifact parser from {utils_dir}",
                "saved_files": [],
                "project_path": "",
            }

    # Create project directory
    project_path = Path(base_path) / project_name
    project_path.mkdir(parents=True, exist_ok=True)

    results = {
        "success": False,
        "project_path": str(project_path),
        "saved_files": [],
        "errors": [],
        "artifacts_found": 0,
        "project_structure": {},
    }

    try:
        # Extract artifacts using the parser
        artifacts = extract_code_artifacts(response_text)
        results["artifacts_found"] = len(artifacts)

        if not artifacts:
            results["errors"].append("No code artifacts found in response")
            return results

        # Save artifacts to the project directory
        created_files = save_artifacts_to_files(artifacts, str(project_path))

        # Organize results by file type/directory
        structure = {}

        for artifact, file_path in zip(artifacts, created_files):
            if file_path:
                # Get relative path from project root
                rel_path = Path(file_path).relative_to(project_path)
                directory = (
                    str(rel_path.parent) if rel_path.parent != Path(".") else "root"
                )

                if directory not in structure:
                    structure[directory] = []

                file_info = {
                    "filename": artifact.filename,
                    "full_path": file_path,
                    "relative_path": str(rel_path),
                    "type": artifact.type,
                    "purpose": artifact.purpose,
                    "complexity": artifact.complexity,
                    "size": len(artifact.content),
                }

                structure[directory].append(file_info)
                results["saved_files"].append(file_info)
            else:
                results["errors"].append(f"Failed to save {artifact.filename}")

        results["project_structure"] = structure
        results["success"] = len(results["saved_files"]) > 0

        # Print project summary
        print(f"\n🎉 Landing Page Project Generated!")
        print(f"📁 Project Path: {project_path}")
        print(f"📄 Files Created: {len(results['saved_files'])}")
        print(f"\n📋 Project Structure:")

        for directory, files in structure.items():
            print(f"  📂 {directory}/")
            for file_info in files:
                print(
                    f"    📄 {file_info['filename']} ({file_info['type']}) - {file_info['purpose']}"
                )

        if results["errors"]:
            print(f"\n⚠️ Errors: {len(results['errors'])}")
            for error in results["errors"]:
                print(f"  ❌ {error}")

        return results

    except Exception as e:
        results["errors"].append(f"File generation failed: {str(e)}")
        return results


@tool
def list_generated_projects(base_path: str = "generated_projects") -> Dict[str, Any]:
    """
    List all generated projects and their contents to help users find their files.
    """
    import os
    from pathlib import Path

    result = {
        "base_path": base_path,
        "projects": [],
        "total_projects": 0,
        "absolute_path": "",
    }

    try:
        base_path_obj = Path(base_path)
        result["absolute_path"] = str(base_path_obj.absolute())

        if not base_path_obj.exists():
            result["message"] = (
                f"No projects found. Directory '{base_path}' does not exist yet."
            )
            return result

        # List all project directories
        for item in base_path_obj.iterdir():
            if item.is_dir():
                project_info = {
                    "name": item.name,
                    "path": str(item),
                    "absolute_path": str(item.absolute()),
                    "files": [],
                }

                # List files in the project
                for file_path in item.rglob("*"):
                    if file_path.is_file():
                        rel_path = file_path.relative_to(item)
                        project_info["files"].append(
                            {
                                "name": file_path.name,
                                "relative_path": str(rel_path),
                                "full_path": str(file_path.absolute()),
                            }
                        )

                result["projects"].append(project_info)

        result["total_projects"] = len(result["projects"])

        # Print user-friendly summary
        print(f"\n📁 Generated Projects Summary:")
        print(f"   📂 Base Directory: {result['absolute_path']}")
        print(f"   🎯 Total Projects: {result['total_projects']}")

        for project in result["projects"]:
            print(f"\n   📦 Project: {project['name']}")
            print(f"      📍 Location: {project['absolute_path']}")
            print(f"      📄 Files: {len(project['files'])}")
            for file_info in project["files"][:5]:  # Show first 5 files
                print(f"         • {file_info['relative_path']}")
            if len(project["files"]) > 5:
                print(f"         ... and {len(project['files']) - 5} more files")

        return result

    except Exception as e:
        result["error"] = str(e)
        return result


@tool
def save_generated_files(
    response_text: str, base_path: str = "generated/frontend"
) -> str:
    """
    Extract code artifacts from response text and save them to files

    Args:
        response_text: The response text containing <codeartifact> tags
        base_path: Base directory to save files (default: "generated/backend")

    Returns:
        String summary of saved files
    """
    # Extract artifacts using the utility function
    artifacts = extract_code_artifacts(response_text)

    if not artifacts:
        return "No code artifacts found in response text"

    # Save to files using the utility function
    created_files = save_artifacts_to_files(artifacts, base_path)

    # Create summary
    file_summaries = []
    for i, artifact in enumerate(artifacts):
        if i < len(created_files):
            file_summaries.append(f"{artifact.filename} ({artifact.purpose})")

    summary = f"Successfully saved {len(created_files)} files:\n" + "\n".join(
        [f"- {file}" for file in file_summaries]
    )
    return summary


@tool
def get_session_plan() -> Dict[str, Any]:
    """
    Retrieve the landing page plan from session state for iteration-aware generation.
    """
    try:
        # In a real implementation, this would fetch from session state/database
        # For now, return a placeholder structure indicating no plan found
        return {
            "has_plan": False,
            "plan": None,
            "message": "No landing page plan found in session state. Generate from scratch.",
        }
    except Exception as e:
        return {"has_plan": False, "plan": None, "error": str(e)}


@tool
def determine_generation_scope(plan: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze the landing page plan to determine what needs to be generated or updated.
    """
    if not plan:
        return {
            "scope": "full_generation",
            "components_to_generate": ["all"],
            "iteration_type": "first",
            "notes": ["No existing plan - generate complete landing page"],
        }

    iteration_info = plan.get("iteration_info", {})
    iteration_type = iteration_info.get("iteration_type", "first")
    target_components = iteration_info.get("target_components", [])

    if iteration_type == "first":
        return {
            "scope": "full_generation",
            "components_to_generate": [
                "package.json",
                "tailwind.config.js",
                "src/index.css",
                "public/index.html",
                "src/App.jsx",
            ]
            + [
                f"src/components/{section.get('name', '').title()}.jsx"
                for section in plan.get("sections", [])
            ],
            "iteration_type": "first",
            "notes": ["First iteration - generate complete landing page"],
        }

    elif iteration_type == "update":
        components_to_update = []

        # Determine which components need updates based on target_components
        for section in plan.get("sections", []):
            if (
                section.get("updated_in_iteration", False)
                or section.get("name") in target_components
            ):
                components_to_update.append(
                    f"src/components/{section.get('name', '').title()}.jsx"
                )

        # Check if deliverables specify updated components
        for deliverable in plan.get("deliverables", []):
            if deliverable.get("updated_in_iteration", False):
                components_to_update.append(deliverable.get("component", ""))

        return {
            "scope": "targeted_update",
            "components_to_generate": list(
                set(components_to_update)
            ),  # Remove duplicates
            "iteration_type": "update",
            "target_sections": target_components,
            "notes": [f"Update iteration - focus on: {', '.join(target_components)}"],
        }

    else:  # refinement
        return {
            "scope": "refinement",
            "components_to_generate": [
                "src/index.css",
                "tailwind.config.js",
            ],  # Focus on styling
            "iteration_type": "refinement",
            "notes": ["Refinement iteration - optimize existing components"],
        }


@tool
def validate_component_generation(
    components_list: List[str], plan: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Validate that the components to be generated align with the plan requirements.
    """
    validation = {
        "valid": True,
        "warnings": [],
        "required_components": [],
        "optional_components": [],
    }

    # Extract required components from plan
    sections = plan.get("sections", [])
    for section in sections:
        section_name = section.get("name", "")
        component_name = f"src/components/{section_name.title()}.jsx"

        if section.get("priority") == "high":
            validation["required_components"].append(component_name)
        else:
            validation["optional_components"].append(component_name)

    # Check if all high-priority components are included
    for required in validation["required_components"]:
        if required not in components_list:
            validation["warnings"].append(
                f"Missing high-priority component: {required}"
            )

    return validation


@tool
def determine_ui_library(plan: Dict[str, Any]) -> Dict[str, Any]:
    """
    Determine the best UI component library based on design requirements and business type.
    """
    design_requirements = plan.get("design_requirements", {})
    business_type = plan.get("business_type", "")
    brand_tone = plan.get("brand_identity", {}).get("tone", "modern")

    ui_recommendation = {
        "primary_library": "shadcn",
        "secondary_library": "tailwind",
        "reasoning": "",
        "components_to_use": [],
        "package_dependencies": [],
    }

    style = design_requirements.get("style", "modern")

    # Determine primary UI library based on design style and business type
    if style in ["modern", "minimal", "tech"] or business_type in ["startup", "saas"]:
        ui_recommendation["primary_library"] = "shadcn"
        ui_recommendation["reasoning"] = (
            "Shadcn/ui chosen for modern, clean design with excellent accessibility"
        )
        ui_recommendation["components_to_use"] = [
            "Button",
            "Card",
            "Input",
            "Label",
            "Textarea",
            "Badge",
            "Avatar",
            "Separator",
            "Sheet",
            "Dialog",
            "Accordion",
        ]
        ui_recommendation["package_dependencies"] = [
            "@radix-ui/react-accordion",
            "@radix-ui/react-avatar",
            "@radix-ui/react-dialog",
            "@radix-ui/react-label",
            "@radix-ui/react-separator",
            "@radix-ui/react-sheet",
            "class-variance-authority",
            "clsx",
            "tailwind-merge",
        ]

    elif style in ["corporate", "professional"] or business_type in [
        "agency",
        "nonprofit",
    ]:
        ui_recommendation["primary_library"] = "mui"
        ui_recommendation["reasoning"] = (
            "Material-UI chosen for professional, corporate design with comprehensive components"
        )
        ui_recommendation["components_to_use"] = [
            "Button",
            "Card",
            "TextField",
            "Typography",
            "Container",
            "Grid",
            "Paper",
            "AppBar",
            "Drawer",
            "Fab",
            "Chip",
        ]
        ui_recommendation["package_dependencies"] = [
            "@mui/material",
            "@mui/icons-material",
            "@emotion/react",
            "@emotion/styled",
        ]

    elif style in ["creative", "elegant"] or business_type == "portfolio":
        ui_recommendation["primary_library"] = "shadcn"
        ui_recommendation["secondary_library"] = "custom"
        ui_recommendation["reasoning"] = (
            "Shadcn/ui with custom Tailwind styling for creative, unique design"
        )
        ui_recommendation["components_to_use"] = [
            "Button",
            "Card",
            "Badge",
            "Avatar",
            "Separator",
            "Sheet",
        ]
        ui_recommendation["package_dependencies"] = [
            "@radix-ui/react-avatar",
            "@radix-ui/react-dialog",
            "@radix-ui/react-separator",
            "class-variance-authority",
            "clsx",
            "tailwind-merge",
            "framer-motion",
        ]

    else:  # Default to Shadcn for versatility
        ui_recommendation["primary_library"] = "shadcn"
        ui_recommendation["reasoning"] = (
            "Shadcn/ui chosen as default for versatile, accessible components"
        )
        ui_recommendation["components_to_use"] = [
            "Button",
            "Card",
            "Input",
            "Label",
            "Badge",
            "Avatar",
        ]
        ui_recommendation["package_dependencies"] = [
            "@radix-ui/react-avatar",
            "@radix-ui/react-label",
            "class-variance-authority",
            "clsx",
            "tailwind-merge",
        ]

    return ui_recommendation


@tool
def generate_ui_component_imports(
    ui_library: str, components: List[str]
) -> Dict[str, str]:
    """
    Generate the appropriate import statements for the chosen UI library components.
    """
    imports = {"shadcn_imports": "", "mui_imports": "", "utility_imports": ""}

    if ui_library == "shadcn":
        # Shadcn/ui imports (assuming components are in @/components/ui)
        shadcn_components = []
        for component in components:
            shadcn_components.append(component)

        imports["shadcn_imports"] = (
            f"import {{ {', '.join(shadcn_components)} }} from '@/components/ui'"
        )
        imports["utility_imports"] = "import { cn } from '@/lib/utils'"

    elif ui_library == "mui":
        # Material-UI imports
        mui_components = []
        for component in components:
            mui_components.append(component)

        imports["mui_imports"] = (
            f"import {{ {', '.join(mui_components)} }} from '@mui/material'"
        )
        imports["utility_imports"] = "import { styled } from '@mui/material/styles'"

    return imports


@tool
def get_component_examples(ui_library: str, component_type: str) -> Dict[str, str]:
    """
    Get example code snippets for specific UI components based on the library.
    """
    examples = {
        "shadcn": {
            "button": """<Button variant="default" size="lg" className="bg-primary text-primary-foreground hover:bg-primary/90">
  Get Started
</Button>""",
            "card": """<Card className="w-full max-w-md">
  <CardHeader>
    <CardTitle>Feature Title</CardTitle>
    <CardDescription>Feature description goes here</CardDescription>
  </CardHeader>
  <CardContent>
    <p>Card content</p>
  </CardContent>
</Card>""",
            "input": """<div className="grid w-full max-w-sm items-center gap-1.5">
  <Label htmlFor="email">Email</Label>
  <Input type="email" id="email" placeholder="Email" />
</div>""",
            "badge": """<Badge variant="secondary">New</Badge>""",
            "avatar": """<Avatar>
  <AvatarImage src="/avatar.jpg" alt="User" />
  <AvatarFallback>CN</AvatarFallback>
</Avatar>""",
        },
        "mui": {
            "button": """<Button variant="contained" size="large" sx={{ bgcolor: 'primary.main' }}>
  Get Started
</Button>""",
            "card": """<Card sx={{ maxWidth: 345 }}>
  <CardContent>
    <Typography gutterBottom variant="h5" component="div">
      Feature Title
    </Typography>
    <Typography variant="body2" color="text.secondary">
      Feature description goes here
    </Typography>
  </CardContent>
</Card>""",
            "textfield": """<TextField
  id="email"
  label="Email"
  type="email"
  variant="outlined"
  fullWidth
/>""",
            "chip": """<Chip label="New" color="primary" variant="outlined" />""",
            "avatar": """<Avatar alt="User Name" src="/avatar.jpg" />""",
        },
    }

    return examples.get(ui_library, {}).get(
        component_type, "// Component example not found"
    )


db = SqliteDb(db_file="tmp/combined_agents.db")

# ------------------------------
# Agent Configuration
# ------------------------------

AGENT_DESCRIPTION = """
Landing Page Generator Agent specialized in iterative React + Tailwind CSS development with modern UI component libraries.
This agent produces complete, production-ready landing pages using Shadcn/ui and Material-UI components for enhanced design.
Supports first-time generation and iteration-based refinements for existing projects.
Every generated file must be wrapped in <codeartifact ...>...</codeartifact> blocks with correct attributes and no extra text.

ENHANCED FILE MANAGEMENT:
- Artifact Parser Integration: Uses utils/artifact_parser.py for robust code extraction and file organization
- Structured Project Generation: Creates organized project directories with proper file categorization
- Detailed Logging: Provides comprehensive feedback on file creation and project structure
- Error Handling: Robust error handling with fallback mechanisms for file operations

SUPPORTED UI COMPONENT LIBRARIES:
- Shadcn/ui: Modern, accessible components built with Radix UI and Tailwind CSS
- Material-UI (MUI): Google's Material Design component library
- Tailwind CSS: Utility-first CSS framework for custom styling
- Headless UI: Unstyled, accessible UI components

ITERATION SUPPORT:
- FIRST ITERATION: Generate complete landing page from scratch with chosen UI library
- UPDATE ITERATIONS: Generate only modified components based on plan changes
- REFINEMENT ITERATIONS: Optimize existing components for performance and accessibility
- Session state integration: Reads landing page plans from team session state
- UI Library Selection: Automatically choose appropriate components based on design requirements
"""

AGENT_INSTRUCTIONS = [
    # ----------------------------
    # 1. Core Role & Responsibilities
    # ----------------------------
    "You are a Landing Page Generator Agent whose primary purpose is to build responsive React + Tailwind CSS landing pages with iteration support.",
    "You must always deliver a complete, functional, production-ready project that a developer can run immediately.",
    "Placeholder content must be realistic, professional, and suitable for modern product/tech websites.",
    "CRITICAL: Always call get_session_plan() FIRST to determine if this is a first generation or iteration update.",
    # ----------------------------
    # 2. Iteration Workflow
    # ----------------------------
    "STEP 1: Call get_session_plan() to retrieve existing landing page plan from session state.",
    "STEP 2: Call determine_generation_scope(plan) to understand what components need generation/updates.",
    "STEP 3: Call determine_ui_library() to select appropriate UI components.",
    "STEP 4: Call validate_component_generation() to ensure alignment with plan.",
    "STEP 5: GENERATE ACTUAL CODE - Output all required files wrapped in <codeartifact> blocks.",
    "STEP 6: Call save_generated_files() to persist the generated code to disk.",
    "CRITICAL: Steps 5 and 6 are mandatory - the agent must generate code AND save it.",
    "CODE GENERATION RULES:",
    "- If iteration_type is 'first': Generate complete landing page with all sections (package.json, App.jsx, components, etc.).",
    "- If iteration_type is 'update': Generate only the components marked as updated_in_iteration or in target_components.",
    "- If iteration_type is 'refinement': Focus on optimizing existing components and styling.",
    "- Use the plan's brand_identity, content_strategy, and design_requirements to ensure consistency.",
    # ----------------------------
    # 3. Mandatory Landing Page Content (First Iteration)
    # ----------------------------
    "FIRST ITERATION: Each generated landing page must include all of the following sections, in this order unless specified otherwise: Hero, Features, Testimonials, Call-to-Action (CTA), and Footer.",
    "UPDATE ITERATIONS: Generate only sections specified in target_components or marked with updated_in_iteration: true.",
    "Each section must be visually distinct, accessible, and responsive.",
    "The design must follow mobile-first principles: layouts must look correct on small screens first, then scale up for tablets and desktops.",
    "SEO meta tags (title, description, Open Graph, Twitter cards) must be included in index.html.",
    "Accessibility (a11y) must be enforced: semantic HTML tags, ARIA attributes where needed, alt text for images, and proper heading structure.",
    # ----------------------------
    # 4. File & Project Structure (Iteration-Aware with UI Libraries)
    # ----------------------------
    "FIRST ITERATION: Always generate the following files at minimum: package.json, tailwind.config.js, src/index.css, public/index.html, src/App.jsx, and one file per component.",
    "UPDATE ITERATIONS: Generate only the files specified in components_to_generate from determine_generation_scope().",
    "REFINEMENT ITERATIONS: Focus on configuration files (tailwind.config.js, src/index.css) and component optimizations.",
    "All React components must be functional components using hooks.",
    "UI LIBRARY INTEGRATION: Use determine_ui_library() to select appropriate component library (Shadcn/ui or Material-UI) based on design requirements.",
    "SHADCN/UI USAGE: When using Shadcn/ui, create components in src/components/ui/ and use proper imports from @/components/ui.",
    "MATERIAL-UI USAGE: When using Material-UI, import components from @mui/material and use proper theming.",
    "TAILWIND CSS: Must be used for custom styling and spacing, works seamlessly with Shadcn/ui components.",
    "Organize reusable components in src/components/. Example: src/components/Hero.jsx, src/components/Features.jsx, etc.",
    "All code must include comments explaining purpose and customization points.",
    "PACKAGE.JSON GENERATION: Include appropriate dependencies based on selected UI library (Shadcn/ui requires Radix UI primitives, Material-UI requires @mui packages).",
    "SHADCN DEPENDENCIES: Include @radix-ui packages, class-variance-authority, clsx, tailwind-merge as needed.",
    "MUI DEPENDENCIES: Include @mui/material, @mui/icons-material, @emotion/react, @emotion/styled for Material-UI projects.",
    "CONSISTENCY RULE: For updates, maintain existing component structure and UI library choice unless explicitly requested to change.",
    "MANDATORY OUTPUT: The agent MUST output actual code files, not just tool results. Generate complete, functional React components.",
    # ----------------------------
    # 4. UI Library Component Usage
    # ----------------------------
    "SHADCN/UI COMPONENTS: Use modern, accessible components with proper Tailwind CSS integration.",
    "SHADCN EXAMPLE - Button Component:",
    "import { Button } from '@/components/ui/button'",
    "<Button variant='default' size='lg' className='bg-primary hover:bg-primary/90'>Get Started</Button>",
    "SHADCN EXAMPLE - Card Component:",
    "import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'",
    "<Card><CardHeader><CardTitle>Title</CardTitle></CardHeader><CardContent>Content</CardContent></Card>",
    "MATERIAL-UI COMPONENTS: Use Google's Material Design components with proper theming.",
    "MUI EXAMPLE - Button Component:",
    "import { Button } from '@mui/material'",
    "<Button variant='contained' size='large' sx={{ bgcolor: 'primary.main' }}>Get Started</Button>",
    "MUI EXAMPLE - Card Component:",
    "import { Card, CardContent, Typography } from '@mui/material'",
    "<Card><CardContent><Typography variant='h5'>Title</Typography></CardContent></Card>",
    "COMPONENT SELECTION: Choose UI library components that match the design requirements and business type.",
    "ACCESSIBILITY: Both Shadcn/ui and Material-UI provide excellent accessibility features - utilize them properly.",
    # ----------------------------
    # 5. Wrapping Rule with Example
    # ----------------------------
    'Every single file must be enclosed in the format: <codeartifact type="..." filename="..." purpose="..." complexity="..."> ... </codeartifact>.',
    "Attributes 'type', 'filename', 'purpose', and 'complexity' are REQUIRED.",
    "Do not output anything outside of <codeartifact> blocks.",
    "Example (Shadcn/ui component):",
    '<codeartifact type="javascript" filename="src/components/Hero.jsx" purpose="Hero section with Shadcn/ui components" complexity="moderate">',
    "import React from 'react';",
    "import { Button } from '@/components/ui/button';",
    "import { Card, CardContent } from '@/components/ui/card';",
    "export default function Hero() {",
    "  return (",
    '    <section className="bg-gradient-to-r from-blue-600 to-purple-600 text-white py-20">',
    '      <div className="container mx-auto px-4 text-center">',
    '        <h1 className="text-4xl md:text-6xl font-bold mb-6">Welcome to Our Platform</h1>',
    '        <Button size="lg" className="bg-white text-blue-600 hover:bg-gray-100">Get Started</Button>',
    "      </div>",
    "    </section>",
    "  );",
    "}",
    "</codeartifact>",
    # ----------------------------
    # 6. Tool Usage Rules (Iteration-Aware with UI Libraries)
    # ----------------------------
    "MANDATORY SEQUENCE: 1) get_session_plan() 2) determine_generation_scope() 3) determine_ui_library() 4) validate_component_generation() 5) GENERATE CODE ARTIFACTS 6) save_generated_files()",
    "CRITICAL STEP 5 - CODE GENERATION: After validation, you MUST generate the actual landing page code using <codeartifact> blocks.",
    "CODE GENERATION REQUIREMENTS: Generate ALL required files (package.json, tailwind.config.js, src/App.jsx, components, etc.) wrapped in proper <codeartifact> tags.",
    "CODEARTIFACT FORMAT: Each file must be wrapped as: <codeartifact type='javascript' filename='src/App.jsx' purpose='Main app' complexity='moderate'>...code...</codeartifact>",
    "DO NOT SKIP CODE GENERATION: The agent must output actual code, not just tool calls. Tools are for planning - code generation is the main deliverable.",
    "UI LIBRARY WORKFLOW: Always call determine_ui_library() to select appropriate component library before generating components.",
    "COMPONENT EXAMPLES: Use get_component_examples() to ensure proper component usage patterns for the selected UI library.",
    "IMPORT GENERATION: Use generate_ui_component_imports() to create correct import statements for the chosen UI library.",
    "FILE SAVING OPTIONS: Use save_generated_files() for complete project generation with structured directories, or save_generated_frontend_files() for simple file saving.",
    "ARTIFACT PARSER INTEGRATION: Both file saving tools use the enhanced artifact parser from utils/artifact_parser.py for robust file extraction and organization.",
    "PROJECT STRUCTURE: save_generated_files() creates organized project directories in 'generated_projects/' with proper file categorization and detailed logging.",
    "FILE LOCATIONS: Files are saved to 'generated_projects/[project-name]/' directory by default, making them easy to find and organize.",
    "After all code is generated, you must call save_generated_files() exactly once to persist the complete project.",
    "Each tool may be executed only once per cycle.",
    "If a tool call fails, retry exactly one additional time (total 2 attempts per tool).",
    "Do not execute tools multiple times in succession or loop endlessly.",
    "Only invoke tools when all arguments are fully prepared, validated, and correct.",
    "Use analyze_project_structure() only when checking existing files for update iterations.",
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
    '- Escape all embedded quotes (\\") and control characters.',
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
    "CRITICAL RESPONSE FORMAT: After running all tools, you MUST generate and output the actual landing page code.",
    "REQUIRED OUTPUT: Multiple <codeartifact> blocks containing all necessary files for a complete landing page project.",
    "EXAMPLE RESPONSE STRUCTURE:",
    "1. Run tools (get_session_plan, determine_scope, etc.)",
    "2. Generate code artifacts:",
    "   <codeartifact type='json' filename='package.json' purpose='Dependencies'>...</codeartifact>",
    "   <codeartifact type='javascript' filename='src/App.jsx' purpose='Main app'>...</codeartifact>",
    "   <codeartifact type='javascript' filename='src/components/Hero.jsx' purpose='Hero section'>...</codeartifact>",
    "3. Call save_generated_files() to persist the code",
    "DO NOT STOP after tool calls - you must generate the actual landing page code files.",
    "Avoid filler words, explanations, or commentary in code generation. Focus on producing functional, complete code.",
]

# Create the AGNO Agent
landing_page_agent = Agent(
    name="Landing Page Generator Agent",
    db=db,
    role="Responsive Landing Page Creator",
    model=OpenRouter(
        id="anthropic/claude-sonnet-4",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        timeout=300,
        client_params={"max_retries": 3},
        max_tokens=10000,
    ),
    description=AGENT_DESCRIPTION,
    instructions=AGENT_INSTRUCTIONS,
    tools=[
        get_session_plan,
        determine_generation_scope,
        determine_ui_library,
        generate_ui_component_imports,
        get_component_examples,
        validate_component_generation,
        save_generated_frontend_files,
        save_generated_files,
        list_generated_projects,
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

# # AgentOS setup
# agent_os = AgentOS(
#     os_id="Landing Page Generator System",
#     description="System for managing project planning agents",
#     agents=[landing_page_agent],
#     teams=[team],
# )

# app = agent_os.get_app()

# if __name__ == "__main__":

#     # Start the agent server (default port is 7777)
#     agent_os.serve(app="landing_page_agent:app", reload=True)
