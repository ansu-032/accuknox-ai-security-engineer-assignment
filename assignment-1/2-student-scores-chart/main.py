"""Fetch student test scores from an API, compute the average, and plot a bar chart."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import threading
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import requests

SAMPLE_SCORES = [
    {"student": "Jajati", "score": 85},
    {"student": "Akash", "score": 92},
    {"student": "Ambrish", "score": 78},
    {"student": "Bibek", "score": 95},
    {"student": "Baishnavi", "score": 80},
    {"student": "Archana", "score": 88},
]

CHART_PATH = Path(__file__).resolve().parent / "student_scores.png"


class _MockScoresHandler(BaseHTTPRequestHandler):
    """Minimal local API handler serving student test scores as JSON."""

    def do_GET(self) -> None:
        if self.path != "/scores":
            self.send_error(404, "Not Found")
            return
        payload = json.dumps({"scores": SAMPLE_SCORES}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args: object) -> None:
        pass


def start_mock_api() -> tuple[HTTPServer, str]:
    """Start a local mock API server on an ephemeral port."""
    server = HTTPServer(("127.0.0.1", 0), _MockScoresHandler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{port}/scores"


def fetch_scores(api_url: str) -> list[tuple[str, float]]:
    """Fetch (student, score) pairs from the REST API."""
    response = requests.get(api_url, timeout=15)
    response.raise_for_status()
    return [(item["student"], float(item["score"])) for item in response.json()["scores"]]


def create_bar_chart(
    records: list[tuple[str, float]], average: float, output_path: Path
) -> None:
    """Save a bar chart of student scores with a dashed average reference line."""
    students = [name for name, _ in records]
    scores = [score for _, score in records]

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(students, scores, color="#4C72B0", edgecolor="#2F4B7C")
    ax.axhline(
        average,
        color="#DD8452",
        linestyle="--",
        linewidth=1.5,
        label=f"Average ({average:.2f})",
    )

    ax.bar_label(bars, fmt="%.0f", padding=3)
    ax.set_title("Student Test Scores")
    ax.set_xlabel("Student")
    ax.set_ylabel("Score")
    ax.set_ylim(0, max(105, max(scores) + 10))
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def main() -> None:
    server, api_url = start_mock_api()
    try:
        records = fetch_scores(api_url)
    finally:
        server.shutdown()
        server.server_close()

    if not records:
        raise ValueError("No student score records returned by the API.")

    average = sum(score for _, score in records) / len(records)

    print(f"Student Test Scores ({len(records)} records):")
    print("-" * 40)
    for student, score in records:
        print(f"  {student:<12} {score:.1f}")
    print("-" * 40)
    print(f"Average Score: {average:.2f}")

    create_bar_chart(records, average, CHART_PATH)
    print(f"Bar chart saved to: {CHART_PATH}")


if __name__ == "__main__":
    main()
