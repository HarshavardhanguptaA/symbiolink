import os

def update_css():
    filepath = 'frontend/src/index.css'
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    content = content.replace('--color-brand: #2457FF;', '--color-brand: #B56A2A;')
    content = content.replace('--color-brand-light: #EEF2FF;', '--color-brand-light: #F7EDE3;')
    content = content.replace('--color-accent: #2457FF;', '--color-accent: #B56A2A;')
    content = content.replace('--color-accent-hover: #1D4ED8;', '--color-accent-hover: #7F471C;')
    content = content.replace('--color-secondary: #5F5F5F;', '--color-secondary: #606060;')
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

def update_opportunities():
    filepath = 'frontend/src/pages/Opportunities.tsx'
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Make PASS status tags green instead of brand
    content = content.replace("cand.materialMatch==='PASS'?'bg-brand text-white border border-brand':'bg-white text-foreground border border-border'", 
                              "cand.materialMatch==='PASS'?'bg-success text-white border border-success':'bg-warning text-white border border-warning'")
    
    content = content.replace("cand.quantityMatch==='PASS'?'bg-brand text-white border border-brand':'bg-white text-foreground border border-border'",
                              "cand.quantityMatch==='PASS'?'bg-success text-white border border-success':cand.quantityMatch==='PARTIAL'?'bg-warning text-white border border-warning':'bg-danger text-white border border-danger'")

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

def update_recommendation():
    filepath = 'frontend/src/pages/RecommendationView.tsx'
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Update PASS labels to success
    content = content.replace('bg-brand text-white text-[10px] uppercase font-bold px-2 py-1 rounded-sm">Material: PASS', 'bg-success text-white text-[10px] uppercase font-bold px-2 py-1 rounded-sm">Material: PASS')
    content = content.replace('bg-brand text-white text-[10px] uppercase font-bold px-2 py-1 rounded-sm">Quantity: PASS', 'bg-success text-white text-[10px] uppercase font-bold px-2 py-1 rounded-sm">Quantity: PASS')
    content = content.replace('bg-brand text-white text-[10px] uppercase font-bold px-2 py-1 rounded-sm">Contamination: PASS', 'bg-success text-white text-[10px] uppercase font-bold px-2 py-1 rounded-sm">Contamination: PASS')
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == '__main__':
    update_css()
    update_opportunities()
    update_recommendation()
    print("Copper visual system applied.")
