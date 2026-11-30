"""Demo: evaluate three sample outputs from a mock provider (offline)."""
from prompt_evaluator import MockProvider, evaluate

provider = MockProvider()
provider.add("What is photosynthesis?",
             "Photosynthesis is how plants convert sunlight, water and carbon "
             "dioxide into oxygen and glucose, powering nearly all life on Earth.")
provider.add("Summarise the water cycle in one sentence.",
             "Water evaporates, condenses into clouds, falls as precipitation "
             "and collects again in rivers, lakes and oceans.")
provider.add("Name three planets.", "Mars.")

SAMPLES = [
    ("What is photosynthesis?", ["photosynthesis", "plants", "sunlight", "glucose"]),
    ("Summarise the water cycle in one sentence.", ["water", "evaporates", "precipitation"]),
    ("Name three planets.", ["mars", "venus", "jupiter"]),
]

if __name__ == "__main__":
    for prompt, keywords in SAMPLES:
        result = evaluate(prompt, provider.generate(prompt),
                          expected_keywords=keywords, min_words=5)
        print(f"Prompt:  {prompt}")
        print(f"Output:  {result.output}")
        print(f"Keyword score: {result.keyword_score:.2f}  "
              f"Length OK: {result.length_ok}  Overall: {result.overall:.2f}")
        if result.notes:
            print("Notes:", "; ".join(result.notes))
        print()
