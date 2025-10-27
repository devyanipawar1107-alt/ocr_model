from flask import Flask, request, render_template
import os, re
from PIL import Image
import pytesseract

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Configure Tesseract path (Windows only)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def extract_details(text: str) -> dict:
    dob = re.findall(r"\d{2}[-/]\d{2}[-/]\d{4}", text)
    aadhaar = re.findall(r"\d{4}\s\d{4}\s\d{4}", text)
    pan = re.findall(r"[A-Z]{5}[0-9]{4}[A-Z]", text)
    ifsc = re.findall(r"[A-Z]{4}0\d{6}", text)

    return {
        "DOB": dob[0] if dob else None,
        "Aadhaar": aadhaar[0] if aadhaar else None,
        "PAN": pan[0] if pan else None,
        "IFSC": ifsc[0] if ifsc else None
    }

@app.route("/", methods=["GET", "POST"])
def home():
    results, extracted_text = None, None

    if request.method == "POST":
        if "image" not in request.files or request.files["image"].filename == "":
            return "No file uploaded", 400

        file = request.files["image"]
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        # OCR
        img = Image.open(filepath).convert("RGB")
        extracted_text = pytesseract.image_to_string(img)

        # Extract details
        results = extract_details(extracted_text)

    return render_template("index.html", results=results, text=extracted_text)

if __name__ == "__main__":
    app.run(debug=True, port=50001)