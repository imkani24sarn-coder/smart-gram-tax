
import os
import requests
import sqlite3
import base64
from pathlib import Path

from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_PATH = Path(__file__).parent.parent / "database" / "smart_gram_tax.db"
FRONTEND_PATH = Path(__file__).parent.parent / "frontend"


# HOME PAGE
@app.route("/")
def home():
    return send_from_directory(FRONTEND_PATH, "index.html")


# CSS FILE
@app.route("/style.css")
def style():
    return send_from_directory(FRONTEND_PATH, "style.css")


# JAVASCRIPT FILE
@app.route("/script.js")
def script():
    return send_from_directory(FRONTEND_PATH, "script.js")


# PROPERTY DETAILS
@app.route("/property/<property_id>")
def get_property(property_id):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM properties WHERE property_id = ?",
        (property_id,)
    )

    property_data = cursor.fetchone()
    connection.close()

    if property_data is None:
        return jsonify({"message": "Property not found"}), 404

    return jsonify(dict(property_data))


# SECURE COMPLAINT TRANSLATION
@app.route("/translate-complaint", methods=["POST"])
def translate_complaint():

    data = request.get_json() or {}

    complaint = str(data.get("text", "")).strip()
    source_language = str(data.get("language", "")).lower()

    if not complaint:
        return jsonify({"error": "Please enter your complaint."}), 400

    if len(complaint) > 2000:
        return jsonify({
            "error": "Complaint is too long. Please keep it under 2000 characters."
        }), 400

    if source_language.startswith("kn"):
        source_language = "kn"
    elif source_language.startswith("hi"):
        source_language = "hi"
    elif source_language.startswith("en"):
        source_language = "en"
    else:
        return jsonify({"error": "Unsupported complaint language."}), 400

    api_key = os.getenv("INDIA_API_KEY")

    if not api_key:
        return jsonify({
            "error": "Translation API key is not configured on the server."
        }), 500

    try:
        response = requests.post(
            "https://api.dharun.dev/v1/translate",
            params={
                "from": source_language,
                "to": "en"
            },
            json={
                "text": complaint
            },
            headers={
                "Authorization": f"Bearer {api_key}"
            },
            timeout=60
        )

        if not response.ok:
            return jsonify({
                "error": "Translation service returned an error. Please try again."
            }), 502

        result = response.json()
        translated_text = result.get("data", {}).get("translation", "")

        if not translated_text:
            return jsonify({
                "error": "Could not translate the complaint. Please try again."
            }), 502

        return jsonify({
            "translated_text": translated_text
        })

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "Translation is taking too long. Please try again."
        }), 504

    except requests.exceptions.RequestException:
        return jsonify({
            "error": "Could not connect to the translation service."
        }), 502

    except ValueError:
        return jsonify({
            "error": "Invalid response from the translation service."
        }), 502


# KANNADA TEXT-TO-SPEECH
@app.route("/kannada-speech", methods=["POST"])
def kannada_speech():

    data = request.get_json() or {}
    text = str(data.get("text", "")).strip()

    if not text:
        return jsonify({"error": "No text was provided."}), 400

    if len(text) > 2500:
        return jsonify({"error": "Text is too long."}), 400

    api_key = os.getenv("SARVAM_API_KEY")

    if not api_key:
        return jsonify({"error": "Sarvam API key is not configured."}), 500

    try:
        response = requests.post(
            "https://api.sarvam.ai/text-to-speech",
            headers={
                "api-subscription-key": api_key,
                "Content-Type": "application/json"
            },
            json={
                "text": text,
                "language_code": "kn-IN",
                "model": "bulbul:v4-flash",
                "speaker": "chaitra_kn_conversation",
                "pace": 0.9,
                "speech_sample_rate": 22050
            },
            timeout=60
        )

        if not response.ok:
            return jsonify({
                "error": "Kannada speech service returned an error. Please try again."
            }), 502

        result = response.json()
        audios = result.get("audios", [])

        if not audios:
            return jsonify({"error": "No audio was generated."}), 502

        audio_bytes = base64.b64decode(audios[0])

        return Response(audio_bytes, mimetype="audio/wav")

    except requests.exceptions.Timeout:
        return jsonify({"error": "Kannada speech request timed out."}), 504

    except requests.exceptions.RequestException:
        return jsonify({"error": "Unable to connect to Kannada speech service."}), 502

    except Exception:
        return jsonify({
            "error": "Something went wrong while generating Kannada audio."
        }), 500


# VOICE ASSISTANT
@app.route("/voice-question", methods=["POST"])
def voice_question():

    data = request.get_json() or {}

    question = str(data.get("question", "")).strip()
    language = data.get("language", "kn-IN")
    property_id = str(data.get("property_id") or "").strip()

    if not question:
        return jsonify({"answer": "Please ask your question."}), 400

    if not property_id:
        return jsonify({
            "answer": "Please enter your Property ID first.",
            "kannada": "ದಯವಿಟ್ಟು ಮೊದಲು ನಿಮ್ಮ ಆಸ್ತಿ ಗುರುತಿನ ಸಂಖ್ಯೆಯನ್ನು ನಮೂದಿಸಿ.",
            "english": "Please enter your Property ID first.",
            "hindi": "कृपया पहले अपनी प्रॉपर्टी आईडी दर्ज करें।"
        }), 400

    # GET PROPERTY DETAILS
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM properties WHERE property_id = ?",
        (property_id,)
    )

    property_data = cursor.fetchone()
    connection.close()

    if property_data is None:
        return jsonify({
            "answer": "Property ID not found. Please check your ID.",
            "kannada": "ಆಸ್ತಿ ಗುರುತಿನ ಸಂಖ್ಯೆ ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ಪರಿಶೀಲಿಸಿ.",
            "english": "Property ID not found. Please check your ID.",
            "hindi": "प्रॉपर्टी आईडी नहीं मिली। कृपया जाँच करें।"
        }), 404

    # TAX CALCULATIONS
    question_lower = " ".join(question.lower().split())

    annual = property_data["annual_tax"]
    paid = property_data["amount_paid"]
    pending = annual - paid
    due_date = property_data["due_date"]

    kannada = "ಕ್ಷಮಿಸಿ, ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಅರ್ಥಮಾಡಿಕೊಳ್ಳಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೊಮ್ಮೆ ಪ್ರಯತ್ನಿಸಿ."
    english = "Sorry, I could not understand your question. Please try again."
    hindi = "क्षमा करें, मैं आपका प्रश्न समझ नहीं पाया। कृपया दोबारा प्रयास करें।"

    # QUESTION KEYWORDS

    history_words = [
        "payment history",
        "show my payments",
        "previous payment",
        "previous payments",
        "how much have i paid",
        "how much did i pay",
        "ಪಾವತಿ ಇತಿಹಾಸ",
        "ಹಿಂದಿನ ಪಾವತಿ",
        "ಭುಗतान इतिहास",
        "भुगतान इतिहास",
        "पिछला भुगतान"
    ]

    status_words = [
        "status",
        "payment status",
        "have i paid",
        "fully paid",
        "paid or not",
        "is my tax paid",
        "payment complete",
        "tax paid","ನನ್ನ ಟ್ಯಾಕ್ಸ್ ಪೂರ್ತಿ ಕಟ್ಟಿದೆ ನಾ",
"ಟ್ಯಾಕ್ಸ್ ಪೂರ್ತಿ ಕಟ್ಟಿದೆನಾ",
"ಪೂರ್ತಿ ಕಟ್ಟಿದೆನಾ","मेरा टैक्स भर गया है क्या",
"टैक्स भर गया है क्या",
"मेरा टैक्स भरा है क्या",

        # Kannada script
        "ಪಾವತಿ ಸ್ಥಿತಿ",
        "ತೆರಿಗೆ ಪಾವತಿಯಾಗಿದೆಯೇ",
        "ತೆರಿಗೆ ಕಟ್ಟಿದ್ದೇನಾ",
        "ಪೂರ್ಣವಾಗಿ ಪಾವತಿಸಿದ್ದೇನಾ",
        "ತೆರಿಗೆ ಪಾವತಿಸಿದ್ದೇನಾ",
        "ಪೂರ್ಣ ತೆರಿಗೆ",
        "ಪೂರ್ಣವಾಗಿ ಕಟ್ಟಿದ್ದೇನಾ",
        "ನನ್ನ ಟ್ಯಾಕ್ಸ್ ಕಟ್ಟಿದ್ದೇನಾ",
        "ನನ್ನ ಮನೆ ತೆರಿಗೆ ಕಟ್ಟಿದ್ದೇನಾ",

        # Kannada written using English letters
        "nanna tax poorthi kattidena",
        "nanna mane tax kattidena",
        "nanna payment status",
        "tax kattidena",
        "poorthi kattidena",
        "kattidena",
        "kattiddena",
        "kattidini",
        "tax paid aagideya",

        # Hindi
        "भुगतान स्थिति",
        "क्या मैंने टैक्स भरा है"
    ]

    annual_words = [
    # ENGLISH
    "annual tax",
    "annual",
    "yearly tax",
    "yearly",
    "total tax",
    "house tax amount",
    "how much is my house tax",
    "how much tax do i pay",
    "what is my annual tax",
    "what is my yearly tax",
    "tell me my house tax",
    "tell my annual tax",
    "how much should i pay every year",
    "my house tax amount",
    "tax amount",
    "yearly house tax",

    # KANNADA
    "ವಾರ್ಷಿಕ ತೆರಿಗೆ",
    "ವರ್ಷದ ತೆರಿಗೆ",
    "ವಾರ್ಷಿಕ",
    "ಮನೆ ತೆರಿಗೆ",
    "ಮನೆ ಟ್ಯಾಕ್ಸ್",
    "ತೆರಿಗೆ ಎಷ್ಟು",
    "ಟ್ಯಾಕ್ಸ್ ಎಷ್ಟು",
    "ನನ್ನ ಮನೆ ತೆರಿಗೆ ಎಷ್ಟು",
    "ನನ್ನ ವಾರ್ಷಿಕ ತೆರಿಗೆ ಎಷ್ಟು",
    "ವರ್ಷಕ್ಕೆ ಎಷ್ಟು ತೆರಿಗೆ",
    "ನನ್ನ ಮನೆಯ ಟ್ಯಾಕ್ಸ್ ಎಷ್ಟು",
    "ಪ್ರತಿ ವರ್ಷ ಎಷ್ಟು ಕಟ್ಟಬೇಕು",
    "ಒಟ್ಟು ತೆರಿಗೆ ಎಷ್ಟು",
    "ನನ್ನೇ ಮನೆ ದಾರಿಗೆ ಎಷ್ಟು",

    # HINDI
    "वार्षिक टैक्स",
    "सालाना टैक्स",
    "सालाना घर का टैक्स कितना है",
    "सालाना टैक्स कितना है",
    "घर का सालाना टैक्स",
    "मेरा घर का टैक्स कितना है",
    "मेरे घर का टैक्स कितना है",
    "घर का टैक्स कितना है",
    "मेरा सालाना टैक्स कितना है",
    "मेरे घर का वार्षिक टैक्स कितना है",
    "हर साल कितना टैक्स देना है",
    "मुझे कितना टैक्स देना होगा",
    "कुल घर का टैक्स कितना है",
    "मेरा घर का टैक्स बताइए",
]

    pending_words = [
        "pending",
        "remaining",
        "balance",
        "how much is left",
        "ಬಾಕಿ",
        "ಉಳಿದ",
        "ಎಷ್ಟು ಬಾಕಿ",
        "ಇನ್ನೂ ಎಷ್ಟು",
        "ಪಾವತಿಸಬೇಕು",
        "ಬಾಕಿ ಎಷ್ಟು",
        "बाकी",
        "बकाया",
        "कितना बाकी"
    ]

    due_date_words = [
        "due date",
        "last date",
        "deadline",
        "pay by",
        "ಯಾವಾಗ",
        "ಕೊನೆಯ ದಿನಾಂಕ",
        "अंतिम तारीख",
        "कब जमा",
        "टैक्स कब भरना है",
"टैक्स कब जमा करना है",
"घर का टैक्स कब भरना है",
    ]

    payment_words = [
        "where to pay",
        "where can i pay",
        "how to pay",
        "how can i pay",
        "payment method",
        "payment options",
        "pay my tax",
        "ಎಲ್ಲಿ ಪಾವತಿ",
        "ತೆರಿಗೆ ಎಲ್ಲಿ ಕಟ್ಟಬೇಕು",
        "ಪಾವತಿಸುವುದು ಹೇಗೆ",
        "ಪಾವತಿ ಮಾಡುವುದು ಹೇಗೆ",
        "ಹೇಗೆ ಪಾವತಿ",
        "ತೆರಿಗೆ ಹೇಗೆ ಕಟ್ಟಬೇಕು",
        "elli pay",
        "hege pay",
        "tax hege kattodu",
        "कहाँ भुगतान",
        "कैसे जमा करें","टैक्स कहां जमा करना है",
"टैक्स कहाँ जमा करना है",
"टैक्स कहां भरना है",
    ]

    # 1. PAYMENT HISTORY
    if any(word in question_lower for word in history_words):

        connection = sqlite3.connect(DB_PATH)
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()

        cursor.execute("""
            SELECT amount, payment_date, payment_mode
            FROM payment_history
            WHERE property_id = ?
            ORDER BY payment_date DESC
        """, (property_id,))

        payments = cursor.fetchall()
        connection.close()

        if payments:

            total_paid = sum(payment["amount"] for payment in payments)
            history_lines = []

            for payment in payments:
                history_lines.append(
                    f"₹{payment['amount']} on {payment['payment_date']} "
                    f"({payment['payment_mode']})"
                )

            history_text = "; ".join(history_lines)

            kannada = (
                f"ನಿಮ್ಮ ಹಿಂದಿನ ಪಾವತಿ ವಿವರಗಳು: {history_text}. "
                f"ಒಟ್ಟು ಪಾವತಿ ₹{total_paid}."
            )

            english = (
                f"Your payment history: {history_text}. "
                f"Total recorded payments: ₹{total_paid}."
            )

            hindi = (
                f"आपका भुगतान इतिहास: {history_text}। "
                f"कुल दर्ज भुगतान ₹{total_paid}।"
            )

        else:
            kannada = "ನಿಮ್ಮ ಆಸ್ತಿಗೆ ಯಾವುದೇ ಪಾವತಿ ದಾಖಲೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ."
            english = "No payment history records were found for your property."
            hindi = "आपकी प्रॉपर्टी के लिए कोई भुगतान रिकॉर्ड नहीं मिला।"

    # 2. PAYMENT STATUS
    # Checked before payment guidance to avoid keyword overlap.
    elif any(word in question_lower for word in status_words):

        if pending <= 0:
            kannada = "ನಿಮ್ಮ ಮನೆ ತೆರಿಗೆಯನ್ನು ಸಂಪೂರ್ಣವಾಗಿ ಪಾವತಿಸಲಾಗಿದೆ."
            english = "Your house tax has been fully paid."
            hindi = "आपके घर का टैक्स पूरी तरह जमा हो चुका है।"

        elif paid > 0:
            kannada = (
                f"ನಿಮ್ಮ ಮನೆ ತೆರಿಗೆಯನ್ನು ಭಾಗಶಃ ಪಾವತಿಸಲಾಗಿದೆ. "
                f"ಇನ್ನೂ ₹{pending} ಬಾಕಿ ಇದೆ."
            )
            english = (
                f"Your house tax is partially paid. "
                f"Pending amount: ₹{pending}."
            )
            hindi = (
                f"आपके घर का टैक्स आंशिक रूप से जमा हुआ है। "
                f"बाकी राशि ₹{pending} है।"
            )

        else:
            kannada = (
                f"ನಿಮ್ಮ ಮನೆ ತೆರಿಗೆ ಇನ್ನೂ ಪಾವತಿಯಾಗಿಲ್ಲ. "
                f"ಬಾಕಿ ಮೊತ್ತ ₹{pending}."
            )
            english = (
                f"Your house tax has not been paid yet. "
                f"Pending amount: ₹{pending}."
            )
            hindi = (
                f"आपके घर का टैक्स अभी जमा नहीं हुआ है। "
                f"बाकी राशि ₹{pending} है।"
            )

    # 3. DUE DATE
    elif any(word in question_lower for word in due_date_words):

        kannada = f"ನಿಮ್ಮ ಮನೆ ತೆರಿಗೆ ಪಾವತಿಯ ಕೊನೆಯ ದಿನಾಂಕ {due_date}."
        english = f"Your house tax payment due date is {due_date}."
        hindi = f"आपके घर के टैक्स भुगतान की अंतिम तारीख {due_date} है।"

    # 4. ANNUAL TAX
    elif any(word in question_lower for word in annual_words):

        amount = int(annual) if float(annual).is_integer() else annual

        kannada = f"ನಿಮ್ಮ ವಾರ್ಷಿಕ ಮನೆ ತೆರಿಗೆ ₹{amount}."
        english = f"Your annual house tax is ₹{amount}."
        hindi = f"आपका वार्षिक घर टैक्स ₹{amount} है।"

    # 5. PENDING TAX
    elif any(word in question_lower for word in pending_words):

        pending_amount = (
            int(pending) if float(pending).is_integer() else pending
        )

        kannada = f"ನೀವು ಇನ್ನೂ ₹{pending_amount} ಮನೆ ತೆರಿಗೆ ಪಾವತಿಸಬೇಕಾಗಿದೆ."
        english = f"Your pending house tax amount is ₹{pending_amount}."
        hindi = f"आपका बाकी घर टैक्स ₹{pending_amount} है।"

    # 6. PAYMENT GUIDANCE
    elif any(word in question_lower for word in payment_words):

        kannada = (
            "ನೀವು ನಿಮ್ಮ ಮನೆ ತೆರಿಗೆಯನ್ನು ಎರಡು ರೀತಿಯಲ್ಲಿ ಪಾವತಿಸಬಹುದು. "
            "ಮೊದಲನೆಯದು, ಕರ್ನಾಟಕ ಸರ್ಕಾರದ ಅಧಿಕೃತ ಬಾಪೂಜಿ ಸೇವಾ ಕೇಂದ್ರ "
            "ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿ ಆನ್‌ಲೈನ್ ಪಾವತಿ ಸೌಲಭ್ಯ ಲಭ್ಯವಿದೆಯೇ ಎಂದು ಪರಿಶೀಲಿಸಿ. "
            "ಎರಡನೆಯದು, ನಿಮ್ಮ ಗ್ರಾಮ ಪಂಚಾಯಿತಿ ಕಚೇರಿಗೆ ಭೇಟಿ ನೀಡಿ "
            "ತೆರಿಗೆ ಪಾವತಿಸಬಹುದು ಅಥವಾ ಪಾವತಿ ವಿಧಾನಗಳನ್ನು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಬಹುದು. "
            "ಪಾವತಿಸುವ ಮೊದಲು ನಿಮ್ಮ ಆಸ್ತಿ ವಿವರಗಳು ಮತ್ತು ಬಾಕಿ ಮೊತ್ತವನ್ನು ಪರಿಶೀಲಿಸಿ."
        )

        english = (
            "You can pay your house tax in two ways. "
            "First, check whether online payment is available through "
            "the official Karnataka Bapuji Seva Kendra website. "
            "Second, visit your local Gram Panchayat office to pay "
            "or confirm the accepted payment methods. "
            "Check your property details and pending amount before paying."
        )

        hindi = (
            "आप अपने घर का टैक्स दो तरीकों से जमा कर सकते हैं। "
            "पहला, कर्नाटक सरकार की आधिकारिक बापूजी सेवा केंद्र "
            "वेबसाइट पर ऑनलाइन भुगतान की सुविधा उपलब्ध है या नहीं, "
            "यह जाँचें। दूसरा, अपने ग्राम पंचायत कार्यालय जाकर "
            "टैक्स जमा करने या उपलब्ध भुगतान तरीकों की पुष्टि करें। "
            "भुगतान से पहले अपनी संपत्ति का विवरण और बकाया राशि जाँच लें।"
        )

    # SELECT LANGUAGE
    if language == "en-IN":
        answer = english
    elif language == "hi-IN":
        answer = hindi
    else:
        answer = kannada

    return jsonify({
        "question": question,
        "answer": answer,
        "kannada": kannada,
        "english": english,
        "hindi": hindi
    })


if __name__ == "__main__":
    app.run(debug=True)
