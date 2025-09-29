# src/api.py
import os
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
from .parser import extract_text
from .model import rank_resumes
from flask import Flask, request, jsonify
from flask_cors import CORS  # <- import

app = Flask(__name__)
CORS(app, origins="*")  # <-- allow all origins

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "..", "uploads")
ALLOWED_EXT = {".pdf", ".txt"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    ext = os.path.splitext(filename)[1].lower()
    return ext in ALLOWED_EXT

@app.route("/rank", methods=["POST"])
def rank_endpoint():
    """
    Expects:
      - form field 'jd' (job description text)
      - file fields 'resumes' (one or multiple) - PDF or TXT
    Returns JSON: { results: [ { filename, score }, ... ] }
    """
    if "jd" not in request.form:
        return jsonify({"error":"Missing 'jd' form field (job description)."}), 400
    jd = request.form["jd"].strip()
    if not jd:
        return jsonify({"error":"Empty job description."}), 400

    files = request.files.getlist("resumes")
    if not files or len(files) == 0:
        return jsonify({"error":"Upload at least one resume file (pdf/txt)."}), 400
    if len(files) > 5:
        return jsonify({"error":"Please upload up to 5 resumes."}), 400

    saved_paths = []
    filenames = []
    for f in files:
        if f and allowed_file(f.filename):
            fn = secure_filename(f.filename)
            save_path = os.path.join(UPLOAD_FOLDER, fn)
            f.save(save_path)
            saved_paths.append(save_path)
            filenames.append(fn)
        else:
            return jsonify({"error":f"Unsupported file: {f.filename}"}), 400

    # extract text
    texts = [extract_text(p) for p in saved_paths]
    # rank
    ranked = rank_resumes(jd, texts, top_k=3)
    results = []
    for idx, score in ranked:
        results.append({"filename": filenames[idx], "score": round(score, 4)})

    return jsonify({"results": results})

if __name__ == "__main__":
    # run as: python -m src.api  (from project root)
    app.run(host="0.0.0.0", port=5000, debug=True)
