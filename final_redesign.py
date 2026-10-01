import os
import re

def update_css():
    filepath = 'frontend/src/index.css'
    css_content = """@import "tailwindcss";

@theme {
  --color-background: #FFFFFF;
  --color-surface: #FFFFFF;
  --color-surface-hover: #FFFFFF;
  --color-surface-raised: #FFFFFF;
  --color-border: #000000;
  --color-foreground: #000000;
  --color-secondary: #000000;
  --color-muted: #000000;
  
  --color-brand: #008F5A;
  --color-brand-light: #E8F7EF;
  --color-accent: #008F5A;
  --color-accent-hover: #006B43;
  
  --color-warning: #000000;
  --color-warning-bg: #FFFFFF;
  --color-danger: #000000;
  --color-danger-bg: #FFFFFF;
  --color-success: #008F5A;
  --color-success-bg: #E8F7EF;

  --color-dark: #000000;
  --color-dark-surface: #000000;
  --color-dark-secondary: #000000;
  --color-dark-border: #FFFFFF;
  
  --font-sans: 'Inter', system-ui, -apple-system, sans-serif;
}

body {
  background-color: var(--color-background);
  color: var(--color-foreground);
  font-family: var(--font-sans);
  -webkit-font-smoothing: antialiased;
  margin: 0;
  overflow-x: hidden;
}

.card-hover {
  transition: all 0.2s ease-in-out;
}
.card-hover:hover {
  border-color: var(--color-brand);
}

::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
::-webkit-scrollbar-track {
  background: var(--color-background);
}
::-webkit-scrollbar-thumb {
  background: var(--color-border);
  border-radius: 2px;
}
::-webkit-scrollbar-thumb:hover {
  background: var(--color-muted);
}

.react-flow__node {
  border-radius: 2px !important;
}
.react-flow__pane {
  background-color: var(--color-background);
}
.react-flow__controls {
  box-shadow: none !important;
}
.react-flow__controls-button {
  background-color: var(--color-background) !important;
  border-bottom: 1px solid var(--color-border) !important;
  fill: var(--color-foreground) !important;
  border-radius: 2px !important;
}
"""
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(css_content)

def update_tsx():
    for root, dirs, files in os.walk('frontend/src'):
        for file in files:
            if file.endswith('.tsx'):
                filepath = os.path.join(root, file)
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Global cleanup
                content = content.replace('text-gray-400', 'text-foreground font-normal')
                content = content.replace('bg-gray-100', 'bg-white border border-border')
                content = content.replace('text-[#858585]', 'text-white font-normal')
                content = content.replace('hover:bg-dark-surface', 'hover:bg-dark hover:border hover:border-white')

                if 'Opportunities.tsx' in filepath:
                    content = content.replace("cand.materialMatch==='PASS'?'bg-success text-white border border-success':'bg-warning text-white border border-warning'", 
                                              "cand.materialMatch==='PASS'?'bg-white text-brand border border-brand':'bg-white text-foreground border border-border'")
                    content = content.replace("cand.quantityMatch==='PASS'?'bg-success text-white border border-success':cand.quantityMatch==='PARTIAL'?'bg-warning text-white border border-warning':'bg-danger text-white border border-danger'",
                                              "cand.quantityMatch==='PASS'?'bg-white text-brand border border-brand':'bg-white text-foreground border border-border'")
                
                if 'RecommendationView.tsx' in filepath:
                    # Update status labels
                    content = content.replace('bg-success text-white', 'bg-white text-brand border border-brand')
                    content = content.replace('bg-warning text-white', 'bg-white text-foreground border border-border')
                    content = content.replace('bg-danger text-white', 'bg-white text-foreground border border-border')

                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)

if __name__ == '__main__':
    update_css()
    update_tsx()
    print("Final Green/Black/White redesign applied.")
