# Landing Page Generator Agent - AGNO Playground Usage

## Setup

1. Make sure you have your `OPENROUTER_API_KEY` in your `.env` file
2. Import the agent in the AGNO playground:

```python
from landing_page_agent import landing_page_agent
```

## Example Prompts

### Basic Landing Page Generation
```
Create a landing page for my AI startup called "SmartBot" by "AI Innovations Inc". 
Use a modern design with a purple color scheme. Include hero, features, testimonials, CTA, and footer sections.
```

### SaaS Product Landing Page
```
Generate a professional landing page for a project management SaaS called "TaskFlow" by "ProductiveCorp". 
Use blue as the primary color, include pricing information, and make it conversion-focused.
```

### E-commerce Landing Page
```
Create a landing page for an online store called "EcoShop" selling sustainable products. 
Use green colors, emphasize environmental benefits, and include customer testimonials.
```

### Agency Landing Page
```
Build a landing page for a digital marketing agency called "GrowthLab". 
Use a bold, creative design with orange accents. Focus on showcasing services and case studies.
```

## What the Agent Generates

The agent will automatically create:

- `package.json` - Project dependencies and scripts
- `tailwind.config.js` - Tailwind CSS configuration
- `public/index.html` - SEO-optimized HTML template
- `src/index.css` - Main CSS with Tailwind imports
- `src/App.jsx` - Main React app component
- `src/components/Hero.jsx` - Hero section
- `src/components/Features.jsx` - Features grid
- `src/components/Testimonials.jsx` - Customer testimonials
- `src/components/CTA.jsx` - Call-to-action section
- `src/components/Footer.jsx` - Footer with links

## Features

✅ **Responsive Design** - Mobile-first approach  
✅ **SEO Optimized** - Meta tags and semantic HTML  
✅ **Modern Stack** - React + Tailwind CSS  
✅ **Production Ready** - Clean, maintainable code  
✅ **Customizable** - Clear comments for easy modifications  
✅ **Accessible** - WCAG compliant components  

## Running the Generated Project

After generation, you can run:

```bash
npm install
npm start
```

The agent automatically saves all files using the `save_generated_frontend_files()` tool, so your landing page is ready to use immediately!