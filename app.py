from flask import Flask, request, jsonify, render_template
import pandas as pd
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

app = Flask(__name__)

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = None
try:
    models = genai.list_models()
    for m in models:
        if "generateContent" in m.supported_generation_methods:
            model = genai.GenerativeModel(m.name)
            print("✅ Using Gemini Model:", m.name)
            break

    if model is None:
        print("❌ No Gemini model supports generateContent")

except Exception as e:
    print("❌ Gemini Init Error:", e)

DATA_FILE = "hc.csv"

def load_csv():
    if not os.path.exists(DATA_FILE):
        print("⚠️ CSV file not found")
        return pd.DataFrame()

    df = pd.read_csv(DATA_FILE, sep=None, engine="python")
    df.columns = df.columns.str.lower().str.strip()
    print("✅ Loaded Columns:", df.columns.tolist())
    return df

df = load_csv()


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/services")
def services():
    return render_template("services.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/chat", methods=["POST"])
def chat():
    global df
    data = request.get_json()
    msg = data.get("message", "").lower().strip()

    # ✅ 1st Priority → CSV Answer
    if not df.empty:
        question_col = df.columns[0]
        answer_col = df.columns[1]

        for _, row in df.iterrows():
            q = str(row[question_col]).lower()
            a = str(row[answer_col])

            if q in msg:
                return jsonify({"reply": a})

    # ✅ 2nd Priority → Gemini AI 
    try:
        if model:
            ai_response = model.generate_content(msg)
            return jsonify({"reply": ai_response.text})
        else:
            return jsonify({"reply": "⚠️ Gemini AI available नाही."})

    except Exception as e:
        print("❌ Gemini Runtime Error:", e)
        return jsonify({"reply": "⚠️ AI service temporarily unavailable."})

@app.route("/upload", methods=["POST"])
def upload():
    global df
    file = request.files["file"]
    file.save(DATA_FILE)
    df = load_csv()
    return "✅ Dataset Uploaded Successfully"


if __name__ == "__main__":
    app.run(debug=True)

