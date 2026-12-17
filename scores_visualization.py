import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import requests

SAMPLE_SCORES = [
    {"student": "Aarav", "score": 88},
    {"student": "Diya", "score": 94},
    {"student": "Rohan", "score": 76},
    {"student": "Meera", "score": 82},
    {"student": "Kabir", "score": 69},
    {"student": "Ananya", "score": 91},
    {"student": "Vikram", "score": 79},
    {"student": "Sneha", "score": 85},
]


class _ScoresHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/scores":
            body = json.dumps({"results": SAMPLE_SCORES}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


def start_mock_api():
    server = HTTPServer(("127.0.0.1", 0), _ScoresHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{port}/api/scores"


def fetch_scores(api_url):
    resp = requests.get(api_url, timeout=10)
    resp.raise_for_status()
    return resp.json()["results"]


def plot_scores(records, output_path="student_scores_chart.png"):
    names = [r["student"] for r in records]
    scores = [r["score"] for r in records]
    avg_score = sum(scores) / len(scores)

    print(f"Fetched {len(records)} student records.")
    print(f"Average Score: {avg_score:.2f}")

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(names, scores, color="#3b82f6", edgecolor="#1e3a8a", width=0.6)
    ax.axhline(avg_score, color="#ef4444", linestyle="--", linewidth=1.8, label=f"Average ({avg_score:.2f})")

    for bar, score in zip(bars, scores):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.2,
            str(score),
            ha="center",
            va="bottom",
            fontsize=9,
        )

    ax.set_title("Student Test Scores", fontsize=13, fontweight="bold")
    ax.set_xlabel("Student")
    ax.set_ylabel("Score (out of 100)")
    ax.set_ylim(0, 108)
    ax.legend()
    ax.grid(axis="y", linestyle=":", alpha=0.6)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close(fig)
    print(f"Chart saved to {output_path}")


if __name__ == "__main__":
    server, url = start_mock_api()
    try:
        data = fetch_scores(url)
        plot_scores(data)
    finally:
        server.shutdown()
