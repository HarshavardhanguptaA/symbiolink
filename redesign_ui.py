import os
import re

css_content = """@import "tailwindcss";

@theme {
  --color-background: #FFFFFF;
  --color-surface: #F5F5F3;
  --color-surface-hover: #EEEEEC;
  --color-surface-raised: #FFFFFF;
  --color-border: #D8D8D8;
  --color-foreground: #111111;
  --color-secondary: #5F5F5F;
  --color-muted: #858585;
  
  --color-brand: #2457FF;
  --color-brand-light: #EEF2FF;
  --color-accent: #2457FF;
  --color-accent-hover: #1D4ED8;
  
  --color-warning: #9A6500;
  --color-warning-bg: #FFF8E6;
  --color-danger: #B42318;
  --color-danger-bg: #FFF1F1;
  --color-success: #176B45;
  --color-success-bg: #E8F5EE;

  --color-dark: #0B0B0B;
  --color-dark-surface: #141414;
  --color-dark-secondary: #1B1B1B;
  --color-dark-border: #2A2A2A;
  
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

with open('frontend/src/index.css', 'w', encoding='utf-8') as f:
    f.write(css_content)

def process_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Global geometry
    content = re.sub(r'\brounded-2xl\b', 'rounded-sm', content)
    content = re.sub(r'\brounded-xl\b', 'rounded-sm', content)
    content = re.sub(r'\brounded-lg\b', 'rounded-sm', content)
    content = re.sub(r'\brounded-md\b', 'rounded-sm', content)
    
    # Pill shapes specific for segmented controls
    content = re.sub(r'\brounded-l-lg\b', 'rounded-l-sm', content)
    content = re.sub(r'\brounded-r-lg\b', 'rounded-r-sm', content)
    content = re.sub(r'\brounded-l-md\b', 'rounded-l-sm', content)
    content = re.sub(r'\brounded-r-md\b', 'rounded-r-sm', content)
    content = re.sub(r'\brounded-l-full\b', 'rounded-l-sm', content)
    content = re.sub(r'\brounded-r-full\b', 'rounded-r-sm', content)
    content = re.sub(r'\brounded-full px-\d+ py-\d+\b', 'rounded-sm px-3 py-1', content)
    content = re.sub(r'\brounded-full\b(?=.*\b(px-|py-|text-xs|text-sm))', 'rounded-sm', content)
    # Be careful not to replace avatars w-8 h-8 rounded-full
    
    # 2. Shadows
    content = re.sub(r'\bshadow-sm\b', '', content)
    content = re.sub(r'\bshadow-md\b', '', content)
    content = re.sub(r'\bshadow-lg\b', '', content)
    content = re.sub(r'\bshadow\b', '', content)

    # 3. Sidebar specific updates (if file is Sidebar.tsx)
    if 'Sidebar.tsx' in filepath:
        content = content.replace('bg-background', 'bg-dark')
        content = content.replace('border-border', 'border-dark-border')
        content = content.replace('text-foreground tracking-tight', 'text-white tracking-tight')
        content = content.replace('text-muted', 'text-[#858585]')
        content = content.replace('text-secondary hover:bg-surface hover:text-foreground', 'text-[#858585] hover:bg-dark-surface hover:text-white')
        content = content.replace('bg-brand-light text-brand', 'bg-brand text-white')
        content = content.replace('text-foreground truncate', 'text-white truncate')
        content = content.replace('bg-surface', 'bg-dark-surface')

    # 4. RecommendationView specific updates
    if 'RecommendationView.tsx' in filepath:
        # Make header block black
        content = content.replace('<div className="space-y-6 max-w-5xl animate-in fade-in duration-500 pb-12">', 
                                  '<div className="space-y-6 animate-in fade-in duration-500 pb-12">')
        
        content = content.replace('<div className="flex items-center gap-4">',
                                  '<div className="bg-dark text-white p-8 -mx-8 -mt-8 mb-8 border-b border-dark-border"><div className="flex items-center gap-4 max-w-5xl mx-auto">')
        
        content = content.replace('text-foreground tracking-tight', 'text-white tracking-tight')
        content = content.replace('text-secondary text-sm font-medium', 'text-gray-400 text-sm font-medium')
        content = content.replace('hover:text-foreground', 'hover:text-white')
        
        # Close the div we opened
        content = content.replace('</div>\n\n      {error ? (', '</div></div>\n\n      <div className="max-w-5xl mx-auto space-y-6">{error ? (')
        content = content.replace('      )}\n    </div>', '      )}\n    </div></div>')
        
        # Make the network matching block high contrast
        content = content.replace('bg-brand-light border border-brand/30', 'bg-white border-2 border-brand')
    
    # 5. Opportunities styling updates
    if 'Opportunities.tsx' in filepath:
        content = content.replace('bg-brand/10 text-brand', 'bg-brand text-white border border-brand')
        content = content.replace('bg-warning/10 text-warning', 'bg-white text-foreground border border-border')
        content = content.replace('className="absolute top-0 left-0 w-1 h-full bg-brand"></div>', 'className="absolute top-0 left-0 w-1 h-full bg-brand"></div>')
        # Dashboard cards styling
        content = content.replace('bg-white border border-border p-4 rounded-sm', 'bg-white border border-border p-6 rounded-none')
        content = content.replace('text-2xl', 'text-3xl')

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

for root, dirs, files in os.walk('frontend/src'):
    for file in files:
        if file.endswith('.tsx'):
            process_file(os.path.join(root, file))

print("Redesign applied.")
