# Landing Page Generator Agent - AGNO Framework

A specialized AGNO framework agent that uses OpenRouter + Claude 3.5 Sonnet to generate React + Tailwind CSS responsive landing pages through natural language prompts.

## 🚀 Features

- **AI-Powered Generation**: Uses Claude 3.5 Sonnet via OpenRouter for intelligent code generation
- **Natural Language Interface**: Describe your landing page in plain English
- **Complete Project Generation**: Creates full React + Tailwind projects from scratch
- **Iterative Refinement**: Update specific sections without affecting others
- **Responsive Design**: Mobile-first approach with Tailwind CSS
- **SEO Optimized**: Includes meta tags and semantic HTML
- **Production Ready**: Follows React and Tailwind best practices

## 📋 Requirements

- Python 3.8+
- AGNO framework (`pip install agno`)
- OpenRouter API key
- Node.js and npm (for running generated React projects)

## 🛠 Installation

1. **Install AGNO framework:**
```bash
pip install agno
```

2. **Set up OpenRouter API key:**
Create a `.env` file in your project directory:
```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

3. **Run the agent:**
```bash
python run_agent.py
```

## 🎯 Usage

### Interactive CLI

The agent provides an interactive CLI with these commands:

1. **generate** - Generate new landing page with natural language
2. **refine** - Refine existing file or section  
3. **analyze** - Analyze current project structure
4. **read** - Read a project file
5. **search** - Search project files
6. **workflow** - Run complete workflow (analyze + generate)
7. **help** - Show command menu
8. **exit** - Exit the agent

### Example Usage

**Generate a new landing page:**
```
Command: 1 (generate)
Description: "SaaS product for project management, modern blue theme, pricing table"
```

**Refine existing component:**
```
Command: 2 (refine)
Filename: Hero.jsx
Changes: "Make it dark mode with animations"
```

## 🤖 How It Works

### AGNO Framework Integration

The agent uses the AGNO framework with these components:

- **Model**: Claude 3.5 Sonnet via OpenRouter API
- **Tools**: File operations, project analysis, code artifact parsing
- **Instructions**: Specialized prompts for landing page generation
- **Workflow**: Analyze → Generate → Save → Refine

### Code Generation Process

1. **Analysis**: Agent analyzes existing project structure
2. **Prompt Creation**: Builds context-aware prompts for the LLM
3. **Generation**: Claude generates React + Tailwind code
4. **Parsing**: Extracts `<codeartifact>` blocks from response
5. **Saving**: Automatically saves files to proper project structure

### Generated Project Structure

```
your-project/
├── package.json              # Dependencies and scripts
├── tailwind.config.js        # Tailwind configuration
├── public/
│   └── index.html           # SEO-optimized HTML template
└── src/
    ├── index.css            # Tailwind imports + custom styles
    ├── App.jsx              # Main app component
    └── components/
        ├── Hero.jsx         # Hero section
        ├── Features.jsx     # Features grid
        ├── Testimonials.jsx # Customer testimonials
        ├── CTA.jsx          # Call-to-action
        └── Footer.jsx       # Footer
```

## 🎨 Landing Page Sections

### Mandatory Sections
- **Hero**: Main headline, subheadline, CTA buttons
- **Features**: Product benefits grid with icons
- **Testimonials**: Customer reviews carousel
- **CTA**: Email signup form with trust indicators
- **Footer**: Links, social media, company info

### Optional Sections
- **Pricing**: Pricing tiers (when requested)
- **About**: Company information
- **Contact**: Contact form and details

## 🔧 Agent Tools

The AGNO agent includes these specialized tools:

- `analyze_project_structure()` - Scans existing React/Tailwind projects
- `save_generated_frontend_files()` - Parses and saves `<codeartifact>` blocks
- `write_project_file()` - Updates specific files/sections
- `read_project_file()` - Reads existing file content
- `search_project_files()` - Searches for content across files

## 📝 Code Artifacts Format

The agent generates code wrapped in special tags:

```xml
<codeartifact filename="src/components/Hero.jsx" type="component" framework="React+Tailwind" purpose="Hero section with main headline and CTA">
import React from 'react';

const Hero = () => {
  return (
    <section className="bg-gradient-to-br from-blue-50 to-white py-20">
      {/* Component code */}
    </section>
  );
};

export default Hero;
</codeartifact>
```

## 🚀 Running Generated Projects

After generation:

```bash
# Install dependencies
npm install

# Start development server
npm start

# Build for production
npm run build
```

## 🔄 Workflow Examples

### Complete New Project
```
User: "Create a landing page for an AI writing tool, modern design, dark theme"
Agent: Analyzes → Generates complete React+Tailwind project → Saves all files
```

### Iterative Refinement
```
User: "Make the hero section more engaging with animations"
Agent: Reads Hero.jsx → Generates updated version → Saves changes
```

## 🎯 Customization

### Prompt Engineering
The agent uses sophisticated prompts that include:
- User requirements analysis
- Project context awareness
- Best practices enforcement
- Code quality guidelines

### Styling Customization
- Tailwind configuration with custom colors
- Responsive breakpoints
- Custom component classes
- Animation utilities

## 🔐 Environment Variables

Required in `.env` file:
```env
OPENROUTER_API_KEY=your_api_key_here
```

Optional configuration:
```env
AGNO_LOG_LEVEL=INFO
PROJECT_ROOT=.
```

## 🤝 Contributing

This agent follows AGNO framework patterns:

1. **Tools**: Add new `@tool` decorated functions
2. **Instructions**: Update agent instructions for new capabilities  
3. **Prompts**: Enhance prompt generation for better results
4. **Workflow**: Extend the workflow functions

## 📄 License

This agent is provided for educational and development purposes.

---

**Transform your ideas into beautiful landing pages with AI! 🎉**