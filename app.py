from flask import Flask, render_template, request, jsonify, session
from flask_session import Session
import os
import json
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from datetime import datetime
from werkzeug.utils import secure_filename
from dotenv import load_dotenv


load_dotenv()

app = Flask(__name__)
app.secret_key = "supersecretkey"
app.config["SESSION_TYPE"] = "filesystem"
app.config["UPLOAD_FOLDER"] = "static/uploads"
Session(app)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


model = load_model("wheat_disease_model.h5")
with open("class_names.json") as f:
    class_names = json.load(f)
with open('solutions.json', 'r', encoding='utf-8') as f:
    solutions = json.load(f)

@app.route("/")
def index():
    history = session.get("history", [])
    return render_template("index.html", history=history)

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message").lower().strip()
    lang = request.json.get("lang", "english")

    faqs_en = {
        "how to upload image": "Go to the 'Upload Image' section and select your wheat image to detect disease.",
        "which diseases are detected": "The model detects 15 different wheat diseases such as leaf rust, stem rust, and powdery mildew.",
        "what should i do after detection": "You will get a solution along with the result in both English and Urdu.",
        "is this real time": "Yes, the detection happens instantly after uploading the image.",
        "who developed this": "This was developed as a Final Year Project by Mohsan Ali under supervision of Ayesha Yasin.",
        "can i use mobile image": "Yes, you can upload clear wheat images taken from a mobile camera.",
        "what happens if image is not wheat": "It may show incorrect results. Make sure to upload clear wheat leaf images only.",
        "how many images were used": "The model was trained on 14,000 images.",
        "which algorithm is used": "We used a Convolutional Neural Network (CNN) for image classification.",
        "is internet required": "No, the app runs locally and does not require internet once it's set up."
    }

    faqs_ur = {
        "تصویر کیسے اپلوڈ کریں": "اپلوڈ سیکشن میں جائیں اور گندم کے پتے کی تصویر منتخب کریں۔",
        "کون سی بیماریاں پتہ چلتی ہیں": "یہ ماڈل 15 مختلف گندم کی بیماریوں جیسے لیف رسٹ، سٹیم رسٹ، اور پاؤڈری ملیو کو پہچانتا ہے۔",
        "نتیجہ آنے کے بعد کیا کریں": "نتیجے کے ساتھ اردو اور انگریزی دونوں میں حل فراہم کیا جاتا ہے۔",
        "کیا یہ حقیقی وقت میں ہے": "جی ہاں، تصویر اپلوڈ کرتے ہی نتیجہ آ جاتا ہے۔",
        "یہ پروجیکٹ کس نے بنایا": "یہ فائنل ایئر پروجیکٹ محسن علی نے مس عائشہ یاسین کی نگرانی میں بنایا۔",
        "کیا موبائل سے تصویر چلے گی": "جی ہاں، موبائل سے لی گئی واضح تصویر اپلوڈ کی جا سکتی ہے۔",
        "اگر گندم کی تصویر نہ ہو تو": "غلط نتیجہ آ سکتا ہے۔ صرف گندم کے پتے کی واضح تصویر اپلوڈ کریں۔",
        "کتنی تصاویر سے ٹرین کیا گیا": "ماڈل کو 14,000 تصاویر پر ٹرین کیا گیا۔",
        "کون سا الگورتھم استعمال کیا": "ہم نے تصویر کی شناخت کے لیے CNN استعمال کیا۔",
        "کیا انٹرنیٹ چاہیے": "نہیں، یہ ایپ مقامی طور پر کام کرتی ہے۔"
    }

    reply = "Sorry, I don't understand." if lang == "english" else "معاف کریں، میں سمجھ نہیں پایا۔"
    faqs = faqs_en if lang == "english" else faqs_ur

    for question, answer in faqs.items():
        if question in user_message:
            reply = answer
            break

    return jsonify({'reply': reply})

@app.route("/predict", methods=["POST"])
def predict():
    if "image" not in request.files or request.files["image"].filename == "":
        return "No file uploaded", 400

    file = request.files["image"]
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    img = image.load_img(filepath, target_size=(224, 224))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0) / 255.0

    prediction = model.predict(img_array)
    confidence = np.max(prediction)
    class_index = np.argmax(prediction)

    if confidence < 0.75:
        class_label = "Unknown or unrelated image"
        solution = ("N/A", "یہ تصویر گندم کی بیماری سے متعلق نہیں لگتی۔ برائے مہربانی گندم کا پتہ اپلوڈ کریں۔")
    else:
        class_label = class_names[class_index]
        solution = solutions.get(class_label, ("No solution available.", "کوئی حل دستیاب نہیں۔"))


    prediction_data = {
        "image": filepath,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "result": class_label,
        "solution": solution
    }

    history = session.get("history", [])
    history.insert(0, prediction_data)
    session["history"] = history[:10]

    return render_template(
    "index.html",
    prediction=class_label,
    solution=solution,
    image_path=filepath,
    history=session["history"],
    confidence=round(float(confidence), 2)  
)

@app.route("/history")
def get_history():
    return jsonify(session.get("history", []))

if __name__ == "__main__":
    app.run(debug=True)
