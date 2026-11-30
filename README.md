# llm-prompt-evaluator

A small Python library and CLI-style demo for evaluating LLM outputs
**without an API key** — everything runs offline against a mock provider.
Built in November 2026 as a portfolio project.

## What it does

- **Relevance:** `keyword_overlap_score` — what fraction of the expected
  keywords appear in the output.
- **Length checks:** `length_check` — word-count bounds with a clear message.
- **Format checks:** `format_check` — required opening text, required
  phrases, banned phrases.
- **Rubric scoring:** `rubric_score` — weighted criteria, each a callable
  returning 0.0–1.0.
- **Mock provider:** `MockProvider` maps prompts to canned responses, so
  evaluations run fully offline.
- **`evaluate()`** runs all of the above on one (prompt, output) pair and
  returns an `Evaluation` with an overall score.

## Usage

```python
from prompt_evaluator import MockProvider, evaluate

provider = MockProvider()
provider.add("What is photosynthesis?",
             "Photosynthesis is how plants convert sunlight, water and "
             "carbon dioxide into oxygen and glucose.")

result = evaluate("What is photosynthesis?",
                  provider.generate("What is photosynthesis?"),
                  expected_keywords=["photosynthesis", "plants", "sunlight"])
print(result.keyword_score, result.overall)
```

Run the demo:

```bash
python demo.py
```

## Tests

```bash
pip install -r requirements.txt
python -m pytest tests/ -v
```

7 tests, all offline.
