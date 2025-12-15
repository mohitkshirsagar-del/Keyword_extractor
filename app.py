from io import BytesIO
from flask import Flask, request, render_template, send_file
import pandas as pd

app = Flask(__name__)

def find_lines_by_keyword(text, keyword):
    kw = keyword.strip()
    if not kw:
        return []
    lines = text.splitlines()
    return [l for l in lines if kw.lower() in l.lower()]

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/search", methods=["POST"])
def search():
    f = request.files.get("file")
    keywords_text = request.form.get("keywords", "")
    if not f or not keywords_text.strip():
        return "Provide a text file and at least one keyword", 400

    raw = f.read()
    try:
        text = raw.decode("utf-8")
    except:
        text = raw.decode("latin-1", errors="ignore")

    # keywords can be comma or newline separated
    kws = [k.strip() for k in
           sum([part.split(",") for part in keywords_text.splitlines()], [])
           if k.strip()]

    results = {}
    for k in kws:
        results[k] = find_lines_by_keyword(text, k)

    # make equal-length columns by padding with empty strings
    max_len = max((len(v) for v in results.values()), default=0)
    for k, v in results.items():
        results[k] = v + [""] * (max_len - len(v))

    df = pd.DataFrame(results)

    bio = BytesIO()
    with pd.ExcelWriter(bio, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)
    bio.seek(0)

    return send_file(
        bio,
        as_attachment=True,
        download_name="keyword_matches.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

if __name__ == "__main__":
    app.run(debug=True)
