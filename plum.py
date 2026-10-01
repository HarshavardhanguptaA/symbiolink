import os
import re

def update_css():
    filepath = 'frontend/src/index.css'
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Backgrounds & Surfaces
    content = re.sub(r'--color-background:\s*#[0-9A-Fa-f]+;', '--color-background: #FFFFFF;', content)
    content = re.sub(r'--color-surface:\s*#[0-9A-Fa-f]+;', '--color-surface: #F4F3F0;', content)
    content = re.sub(r'--color-surface-hover:\s*#[0-9A-Fa-f]+;', '--color-surface-hover: #E7E5DF;', content)
    
    # Text
    content = re.sub(r'--color-foreground:\s*#[0-9A-Fa-f]+;', '--color-foreground: #181818;', content)
    content = re.sub(r'--color-secondary:\s*#[0-9A-Fa-f]+;', '--color-secondary: #686866;', content)
    
    # Borders
    content = re.sub(r'--color-border:\s*#[0-9A-Fa-f]+;', '--color-border: #D9D8D3;', content)
    
    # Brand
    content = re.sub(r'--color-brand:\s*#[0-9A-Fa-f]+;', '--color-brand: #5B4654;', content)
    content = re.sub(r'--color-brand-light:\s*#[0-9A-Fa-f]+;', '--color-brand-light: #F1EAEE;', content)
    content = re.sub(r'--color-accent:\s*#[0-9A-Fa-f]+;', '--color-accent: #5B4654;', content)
    content = re.sub(r'--color-accent-hover:\s*#[0-9A-Fa-f]+;', '--color-accent-hover: #43323E;', content)
    
    # Semantic
    content = re.sub(r'--color-success:\s*#[0-9A-Fa-f]+;', '--color-success: #2F6B4F;', content)
    content = re.sub(r'--color-warning:\s*#[0-9A-Fa-f]+;', '--color-warning: #9A6A22;', content)
    content = re.sub(r'--color-danger:\s*#[0-9A-Fa-f]+;', '--color-danger: #A13D3D;', content)
    
    # Dark
    content = re.sub(r'--color-dark:\s*#[0-9A-Fa-f]+;', '--color-dark: #101110;', content)
    content = re.sub(r'--color-dark-surface:\s*#[0-9A-Fa-f]+;', '--color-dark-surface: #181918;', content)
    content = re.sub(r'--color-dark-border:\s*#[0-9A-Fa-f]+;', '--color-dark-border: #2C2D2B;', content)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)


def fix_data_colors():
    # Remove text-brand from ordinary numbers
    for root, dirs, files in os.walk('frontend/src'):
        for file in files:
            if file.endswith('.tsx'):
                filepath = os.path.join(root, file)
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Replace text-brand on typical data outputs (not buttons or links)
                if 'Opportunities.tsx' in filepath:
                    content = content.replace('text-2xl font-bold text-brand', 'text-3xl font-bold text-foreground') # Dashboard metrics
                    content = content.replace('text-sm font-bold text-brand', 'text-sm font-bold text-foreground') # waste quantities
                
                if 'RecommendationView.tsx' in filepath:
                    content = content.replace('text-sm font-bold text-brand', 'text-sm font-bold text-foreground')
                    content = content.replace('text-[11px] font-bold text-brand uppercase', 'text-[11px] font-bold text-foreground uppercase')
                    content = content.replace('text-xs font-bold text-brand', 'text-xs font-bold text-foreground')
                    content = content.replace('text-[10px] font-bold text-brand tracking-widest', 'text-[10px] font-bold text-foreground tracking-widest')
                    
                if content != open(filepath, 'r', encoding='utf-8').read():
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(content)

if __name__ == '__main__':
    update_css()
    fix_data_colors()
    print("Plum editorial redesign applied.")
