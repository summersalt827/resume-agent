# Resume Templates

Place LaTeX/Markdown/HTML resume templates here.
Each template is a self-contained directory with a README.md.

## Template Registry (templates/registry.json)

Each template entry:
```json
{
  "name": "fintech",
  "label": "Fintech / Payments",
  "format": "latex",
  "path": "fintech/template.tex",
  "description": "Clean fintech resume with AUM metrics emphasis, KYC/AML keywords, regulatory compliance section"
}
```

## How to add a template
1. Create a subdirectory (e.g., `ai/`)
2. Add the template file(s) + fonts if needed
3. Register in `registry.json`
4. Use `/add-template` or the CLI menu to activate

## Available formats
- LaTeX (.tex): Best for PDF output, ATS-friendly
- Markdown (.md): For AI-driven customization, converts to PDF via HTML
- HTML (.html): Direct PDF via Chrome headless
