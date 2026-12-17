# Blueprint Diagram Artifacts

Read this reference only when creating a standalone technical diagram. Use it for architecture diagrams, system diagrams, flowcharts, or technical specification sheets intended for review, sharing, or presentation.

## Delivery Contract

- Create one complete, self-contained HTML document per diagram. Use `<!DOCTYPE html>`, `lang="zh-CN"`, inline `<style>`, and no external CDN, scripts, images, or fonts.
- Write the artifact to `diagrams/<meaningful-name>.html` relative to the technical solution output. The HTML file content must contain only HTML, not Markdown fences or commentary.
- Use Chinese labels where appropriate. Put implementation paths, event names, and field identifiers in monospace.

## Blueprint Style

- Make diagrams precise, objective, and dense with meaningful information. Do not create landing pages or decorative illustrations.
- Use a light gray outer background (`#f8fafc`), white canvas (`#ffffff`), slate border (`#cbd5e1`), dark text (`#0f172a`), and muted secondary text (`#64748b`). Use black or one semantic accent color only when meaning requires it.
- Use only system UI fonts and a system monospace stack. Do not use gradients, shadows, blur, glass effects, rounded buttons, or ornamental graphics.
- Wrap the diagram in a bordered `.diagram-canvas` with padding. Add a header containing a title and uppercase subtitle, separated by a solid bottom border.
- Align elements with CSS Grid or Flexbox. Use 1px or 2px solid outlines, thin straight or orthogonal connectors, and dashed connectors only for abstract or indirect relationships.
- Use simple stroke-only inline SVG icons only when they convey information not already clear from labels. Keep labels concise and avoid overlapping text.

## Diagram Selection

- Use an architecture diagram for system boundaries, components, stores, and external dependencies.
- Use a flowchart for a decision or business process.
- Use a sequence diagram layout for time-ordered interactions, retries, and failure paths.
- Use a state diagram layout for lifecycle or state transitions.
- Use a specification-sheet layout for capacity, interface, or deployment topology summaries.

## Required HTML Skeleton

Use this structure and add diagram-specific CSS and markup inside the canvas:

```html
<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>[Diagram Title]</title>
    <style>
      :root {
        --c-bg: #f8fafc;
        --c-canvas: #ffffff;
        --c-border: #cbd5e1;
        --c-text-main: #0f172a;
        --c-text-sub: #64748b;
        --font-ui: system-ui, -apple-system, 'Segoe UI', sans-serif;
        --font-mono: 'SF Mono', Monaco, Consolas, monospace;
      }
      * { box-sizing: border-box; margin: 0; padding: 0; }
      body { background: var(--c-bg); color: var(--c-text-main); font-family: var(--font-ui); padding: 40px; }
      .diagram-canvas { background: var(--c-canvas); border: 2px solid var(--c-border); margin: 0 auto; max-width: 1200px; padding: 32px; }
      .diagram-header { border-bottom: 1px solid var(--c-border); margin-bottom: 24px; padding-bottom: 16px; }
      .diagram-title { font-size: 24px; font-weight: 600; }
      .diagram-subtitle { color: var(--c-text-sub); font-size: 12px; letter-spacing: 0.5px; margin-top: 4px; text-transform: uppercase; }
      .node { background: var(--c-canvas); border: 1px solid var(--c-border); padding: 12px 16px; }
      .mono { font-family: var(--font-mono); font-size: 13px; }
    </style>
  </head>
  <body>
    <main class="diagram-canvas">
      <header class="diagram-header">
        <h1 class="diagram-title">[Title]</h1>
        <p class="diagram-subtitle">[SUBTITLE]</p>
      </header>
      <!-- Diagram content -->
    </main>
  </body>
</html>
```
