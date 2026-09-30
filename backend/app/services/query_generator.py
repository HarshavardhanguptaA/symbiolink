import re

def generate_queries(industry: str, process: str, material: str, waste_type: str) -> dict:
    """
    Generate exactly 5 scientific-literature queries using deterministic templates.
    """
    def normalize(text: str) -> str:
        if not text:
            return ""
        # Remove punctuation, convert to lowercase, normalize whitespace
        text = re.sub(r'[^\w\s]', ' ', text)
        text = text.lower()
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    material_norm = normalize(material)
    process_norm = normalize(process)
    waste_type_norm = normalize(waste_type)

    queries = [
        f"{material_norm} {process_norm} {waste_type_norm} recycling",
        f"{material_norm} {process_norm} regrind mechanical properties",
        f"post-industrial {material_norm} scrap reprocessing",
        f"recycled {material_norm} {process_norm} tensile impact properties",
        f"{material_norm} regrind virgin resin blending {process_norm}"
    ]

    # Clean up any potential double spaces from empty variables
    queries = [re.sub(r'\s+', ' ', q).strip() for q in queries]

    return {
        "queries": queries
    }
