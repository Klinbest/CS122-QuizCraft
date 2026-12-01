"""Create the score history graph with Matplotlib."""

import base64
from io import BytesIO

from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator


def score_graph(results):
    if not results:
        return None

    # Database history is newest first. Plot the last 30 in time order.
    recent = list(reversed(results[:30]))
    attempts = list(range(len(results) - len(recent) + 1, len(results) + 1))
    scores = [result.percentage() for result in recent]

    figure = Figure(figsize=(7, 3), layout="tight")
    ax = figure.subplots()
    ax.plot(attempts, scores, marker="o", color="#4f46e5")
    ax.set_xlabel("Quiz attempt")
    ax.set_ylabel("Score (%)")
    ax.set_ylim(0, 105)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=8))
    ax.grid(axis="y", alpha=0.25)

    # Return the image to Flask without creating a file on disk.
    image = BytesIO()
    figure.savefig(image, format="png", dpi=120)
    return base64.b64encode(image.getvalue()).decode("ascii")
