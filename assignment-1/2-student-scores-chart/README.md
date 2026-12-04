# Task 1.2 – Student Scores Processing & Visualization

Fetches student test score records from a REST API, computes the average score, and visualizes the results as a bar chart saved to `student_scores.png`.

## How It Works

1. Starts a lightweight local HTTP mock API (`GET /scores`) on an ephemeral localhost port serving JSON student score records (`student`, `score`).
2. Fetches the JSON payload via `requests.get()` and shuts down the mock server cleanly.
3. Computes the mean test score across all students and prints each score along with the average to the terminal.
4. Generates a `matplotlib` bar chart (`student_scores.png`) showing each student's score, bar value labels, and a dashed horizontal line marking the average score.

## Files

- `main.py` — Local mock API server, score fetching, average calculation, and chart generation.
- `student_scores.png` — Generated bar chart output.

## How to Run

Install dependencies from `../requirements.txt` (`requests`, `matplotlib`), then run:

```bash
python3 main.py
```
