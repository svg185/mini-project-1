from flask import Flask, redirect, render_template, request, url_for

from gemini_api import GeminiAPIError, gemini_search
from search_api import SearchAPIError, fetch_search_results
from search_provider import build_lucky_url

app = Flask(__name__)


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/search")
def search():
    query = request.args.get("q", "").strip()
    mode = request.args.get("mode", "search")

    if not query:
        return redirect(url_for("home"))

    if mode == "lucky":
        return redirect(build_lucky_url(query), code=302)

    ai_answer = None
    ai_points = []
    error = None

    try:
        gemini_output = gemini_search(query=query)
        ai_answer = gemini_output.answer
        ai_points = gemini_output.points
    except GeminiAPIError as exc:
        error = str(exc)

    results = []
    try:
        results = fetch_search_results(query=query, max_results=10)
    except SearchAPIError as exc:
        if not error:
            error = str(exc)

    return render_template(
        "results.html",
        query=query,
        results=results,
        ai_answer=ai_answer,
        ai_points=ai_points,
        error=error,
    )


@app.get("/api/gemini-search")
def gemini_search_api():
    query = request.args.get("q", "").strip()
    if not query:
        return {"error": "Missing query parameter q."}, 400

    try:
        result = gemini_search(query=query)
    except GeminiAPIError as exc:
        return {"error": str(exc)}, 502

    return {
        "query": query,
        "answer": result.answer,
        "points": result.points,
    }


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(debug=True)
