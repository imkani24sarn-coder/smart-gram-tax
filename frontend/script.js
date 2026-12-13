
// ==========================================
// SMART GRAM TAX - MAIN JAVASCRIPT
// ==========================================

const voiceButton = document.getElementById("voiceButton");
const searchButton = document.getElementById("searchButton");
const message = document.getElementById("message");
const languageSelect = document.getElementById("languageSelect");

// Language-based messages
function getMessage(english, kannada, hindi) {

    const language = languageSelect.value;

    if (language === "kn-IN") {
        return kannada;
    } else if (language === "hi-IN") {
        return hindi;
    } else {
        return english;
    }
}

// ==========================================
// MAIN VOICE ASSISTANT
// ==========================================

const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

console.log("Speech Recognition:", SpeechRecognition);

let recognition;

if (SpeechRecognition) {

    recognition = new SpeechRecognition();

    recognition.continuous = false;
    recognition.interimResults = false;

    voiceButton.addEventListener("click", function () {

        const propertyId =
            document.getElementById("propertyId").value.trim();

        if (propertyId === "") {

            message.textContent = getMessage(
                "Please enter your Property ID first.",
                "ದಯವಿಟ್ಟು ಮೊದಲು ನಿಮ್ಮ ಆಸ್ತಿ ID ನಮೂದಿಸಿ.",
                "कृपया पहले अपना प्रॉपर्टी ID दर्ज करें।"
            );

            return;
        }

        message.textContent = getMessage(
            "Listening... Speak now.",
            "ಕೇಳಲಾಗುತ್ತಿದೆ... ಈಗ ಮಾತನಾಡಿ.",
            "सुन रहा है... अब बोलिए।"
        );

        try {

            recognition.lang = languageSelect.value;
            recognition.start();

        } catch (error) {

            message.textContent = getMessage(
                "Please try clicking the microphone again.",
                "ದಯವಿಟ್ಟು ಮೈಕ್ರೋಫೋನ್ ಬಟನ್ ಅನ್ನು ಮತ್ತೆ ಒತ್ತಿ.",
                "कृपया माइक्रोफोन बटन फिर से दबाएं।"
            );
        }
    });

    recognition.onresult = async function (event) {

        const spokenText = event.results[0][0].transcript;

        message.textContent =
            getMessage(
                "Your question: ",
                "ನಿಮ್ಮ ಪ್ರಶ್ನೆ: ",
                "आपका सवाल: "
            ) + spokenText;

        try {

            const response = await fetch("/voice-question", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({

                    question: spokenText,

                    language: languageSelect.value,

                    property_id:
                        document.getElementById("propertyId").value.trim()
                })
            });

            const data = await response.json();

            if (!response.ok) {

                message.textContent = data.message;
                return;
            }

            // Payment Website Link
            const paymentLink =
                document.getElementById("paymentLink");

            if (
                spokenText.toLowerCase().includes("pay") ||
                spokenText.toLowerCase().includes("payment") ||
                spokenText.includes("ಪಾವತಿ") ||
                spokenText.includes("भुगतान") ||
                spokenText.includes("जमा")
            ) {

                paymentLink.style.display = "block";

            } else {

                paymentLink.style.display = "none";
            }

            // Display answers in three languages
            document.getElementById("kannadaAnswer").textContent =
                data.kannada;

            document.getElementById("englishAnswer").textContent =
                data.english;

            document.getElementById("hindiAnswer").textContent =
                data.hindi;

            // Speak answer in selected language
            
// Speak answer in selected language

function continueVoiceConversation() {

    message.textContent = getMessage(
        "You can ask another question now.",
        "ಈಗ ನೀವು ಮತ್ತೊಂದು ಪ್ರಶ್ನೆಯನ್ನು ಕೇಳಬಹುದು.",
        "अब आप एक और सवाल पूछ सकते हैं।"
    );

    setTimeout(() => {

        try {

            recognition.start();

            message.textContent = getMessage(
                "Listening... Ask your next question.",
                "ಕೇಳಲಾಗುತ್ತಿದೆ... ನಿಮ್ಮ ಮುಂದಿನ ಪ್ರಶ್ನೆಯನ್ನು ಕೇಳಿ.",
                "सुन रहा है... अपना अगला सवाल पूछें।"
            );

        } catch (error) {

            message.textContent = getMessage(
                "Click the microphone to continue.",
                "ಮುಂದುವರಿಸಲು ಮೈಕ್ರೋಫೋನ್ ಒತ್ತಿ.",
                "जारी रखने के लिए माइक्रोफोन दबाएं।"
            );
        }

    }, 1000);
}


async function speakAnswer() {

    // KANNADA: Use Sarvam AI
    if (languageSelect.value === "kn-IN") {

        try {

            const speechResponse = await fetch("/kannada-speech", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    text: data.answer
                })
            });

            if (!speechResponse.ok) {
                throw new Error("Kannada speech generation failed.");
            }

            const audioBlob = await speechResponse.blob();
            const audioUrl = URL.createObjectURL(audioBlob);
            const audio = new Audio(audioUrl);

            audio.onended = function () {
                URL.revokeObjectURL(audioUrl);
                continueVoiceConversation();
            };

            audio.onerror = function () {
                URL.revokeObjectURL(audioUrl);
                message.textContent = "Unable to play Kannada audio.";
            };

            await audio.play();

        } catch (error) {

            message.textContent =
                "Unable to play Kannada voice. Please try again.";

        }

    } else {

        // ENGLISH AND HINDI: Use browser voice
        const speech = new SpeechSynthesisUtterance(data.answer);

        speech.lang = languageSelect.value;
        speech.rate = 0.9;
        speech.pitch = 1;

        const voices = window.speechSynthesis.getVoices();

        let selectedVoice;

        if (languageSelect.value === "hi-IN") {

            selectedVoice = voices.find(v => v.lang === "hi-IN");

        } else {

            selectedVoice = voices.find(v => v.lang === "en-IN");
        }

        if (selectedVoice) {
            speech.voice = selectedVoice;
        }

        speech.onend = function () {
            continueVoiceConversation();
        };

        window.speechSynthesis.cancel();
        window.speechSynthesis.speak(speech);
    }
}

speakAnswer();

} catch (error) {

    message.textContent = getMessage(
        "Unable to get an answer. Please try again.",
        "ಉತ್ತರ ಪಡೆಯಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
        "उत्तर नहीं मिल पाया। कृपया फिर से प्रयास करें।"
    );
}
};

recognition.onerror = function (event) {

    message.textContent = getMessage(
        "Voice error: " + event.error + ". Please try again.",
        "ಧ್ವನಿ ದೋಷ: " + event.error + ". ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
        "आवाज़ में त्रुटि: " + event.error + "। फिर से प्रयास करें।"
    );
};

} else {

    voiceButton.addEventListener("click", function () {

        message.textContent = getMessage(
            "Speech recognition is not supported in this browser.",
            "ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಧ್ವನಿ ಗುರುತಿಸುವಿಕೆ ಲಭ್ಯವಿಲ್ಲ.",
            "इस ब्राउज़र में आवाज़ पहचानने की सुविधा उपलब्ध नहीं है।"
        );

    });
}



// ==========================================
// PROPERTY TAX SEARCH
// ==========================================

searchButton.addEventListener("click", async function () {

    const propertyId =
        document.getElementById("propertyId").value.trim();

    if (propertyId === "") {

        message.textContent = getMessage(
            "Please enter your Property ID first.",
            "ದಯವಿಟ್ಟು ಮೊದಲು ನಿಮ್ಮ ಆಸ್ತಿ ID ನಮೂದಿಸಿ.",
            "कृपया पहले अपना प्रॉपर्टी ID दर्ज करें।"
        );

        return;
    }

    message.textContent = getMessage(
        "Fetching tax details...",
        "ತೆರಿಗೆ ವಿವರಗಳನ್ನು ಪಡೆಯಲಾಗುತ್ತಿದೆ...",
        "टैक्स की जानकारी प्राप्त की जा रही है..."
    );

    try {

        const response = await fetch(
            `/property/${encodeURIComponent(propertyId)}`
        );

        const data = await response.json();

        if (!response.ok) {

            message.textContent = data.message;
            return;
        }

      
const annualTax = Number(data.annual_tax) || 0;
const amountPaid = Number(data.amount_paid) || 0;
const pendingAmount = Math.max(0, annualTax - amountPaid);

const formatAmount = amount =>
    amount.toLocaleString("en-IN");

document.getElementById("taxDetails").innerHTML = `
    <div class="tax-result-header">
        <h3>🏠 Your House Tax Details</h3>
        <p>Here is your property information.</p>
    </div>

    <div class="property-info">
        <p><strong>Property ID:</strong> ${data.property_id}</p>
        <p><strong>Owner Name:</strong> ${data.owner_name}</p>
        <p><strong>Village:</strong> ${data.village}</p>
    </div>

    <h4 class="tax-section-heading">💰 Payment Information</h4>

    <div class="tax-amount-grid">

        <div class="tax-amount-card">
            <span>Annual Tax</span>
            <strong>₹${formatAmount(annualTax)}</strong>
        </div>

        <div class="tax-amount-card">
            <span>Amount Paid</span>
            <strong>₹${formatAmount(amountPaid)}</strong>
        </div>

        <div class="tax-amount-card pending-card">
            <span>Pending Amount</span>
            <strong>₹${formatAmount(pendingAmount)}</strong>
        </div>

    </div>

    <div class="tax-extra-info">
        <p><strong>Due Date:</strong> ${data.due_date}</p>
        <p><strong>Payment Status:</strong> ${data.payment_status}</p>
    </div>
`;


        message.textContent = getMessage(
            "Tax details fetched successfully!",
            "ತೆರಿಗೆ ವಿವರಗಳನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಪಡೆಯಲಾಗಿದೆ!",
            "टैक्स की जानकारी सफलतापूर्वक प्राप्त हुई!"
        );

    } catch (error) {

        message.textContent = getMessage(
            "Unable to connect to the server. Please try again.",
            "ಸರ್ವರ್‌ಗೆ ಸಂಪರ್ಕಿಸಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
            "सर्वर से कनेक्ट नहीं हो पा रहा है। कृपया फिर से प्रयास करें।"
        );
    }
});


// ==========================================
// SIDEBAR PAGE NAVIGATION
// ==========================================

const menuButtons = document.querySelectorAll(".menu-button");
const pages = document.querySelectorAll(".page-section");

menuButtons.forEach(button => {

    button.addEventListener("click", function () {

        menuButtons.forEach(item => {
            item.classList.remove("active");
        });

        this.classList.add("active");

        pages.forEach(page => {
            page.classList.remove("active-page");
        });

        const selectedPage = document.getElementById(
            this.getAttribute("data-page")
        );

        if (selectedPage) {
            selectedPage.classList.add("active-page");
        }

    });

});


// ==========================================
// VOICE COMPLAINT ASSISTANT
// ==========================================

const complaintText = document.getElementById("complaintText");

const recordComplaintButton =
    document.getElementById("recordComplaintButton");

const generateComplaintButton =
    document.getElementById("generateComplaintButton");

const complaintResult =
    document.getElementById("complaintResult");

const copyComplaintButton =
    document.getElementById("copyComplaintButton");

const copyMessage =
    document.getElementById("copyMessage");


// RECORD COMPLAINT USING MICROPHONE

if (recordComplaintButton) {

    recordComplaintButton.addEventListener("click", function () {

        const ComplaintRecognition =
            window.SpeechRecognition || window.webkitSpeechRecognition;

        if (!ComplaintRecognition) {

            complaintResult.textContent =
                "Voice recording is not supported. Please type your complaint.";

            return;
        }

        const complaintRecognition = new ComplaintRecognition();

        complaintRecognition.lang = languageSelect.value;
        complaintRecognition.continuous = false;
        complaintRecognition.interimResults = false;

        complaintResult.textContent =
            "Listening... Please speak your complaint.";

        try {

            complaintRecognition.start();

        } catch (error) {

            complaintResult.textContent =
                "Please try clicking the microphone again.";

        }

        complaintRecognition.onresult = function (event) {

            const spokenComplaint =
                event.results[0][0].transcript;

            complaintText.value = spokenComplaint;

            complaintResult.textContent =
                "Complaint recorded successfully! Click Generate Complaint.";

        };

        complaintRecognition.onerror = function () {

            complaintResult.textContent =
                "Unable to record. Please try again or type your complaint.";

        };

    });

}


// GENERATE ENGLISH COMPLAINT WITH SECURE BACKEND TRANSLATION


// ==========================================
// GENERATE AND VERIFY ENGLISH COMPLAINT
// ==========================================

// ==========================================
// GENERATE ENGLISH COMPLAINT
// ==========================================

if (generateComplaintButton) {

    generateComplaintButton.addEventListener("click", async function () {

        const complaint = complaintText.value.trim();

        if (complaint === "") {

            complaintResult.textContent =
                "Please enter or record your complaint first.";

            return;
        }

        const selectedLanguage = languageSelect.value;

        let sourceLanguage = "en";

        if (selectedLanguage === "kn-IN") {
            sourceLanguage = "kn";
        } else if (selectedLanguage === "hi-IN") {
            sourceLanguage = "hi";
        }

        complaintResult.textContent =
            "Generating your complaint...";

        copyComplaintButton.style.display = "none";
        copyMessage.textContent = "";

        try {

            let englishComplaint = complaint;

            // Translate through secure Flask backend
            if (sourceLanguage !== "en") {

                const response = await fetch("/translate-complaint", {

                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        text: complaint,
                        language: sourceLanguage
                    })
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.error || "Translation failed."
                    );
                }

                englishComplaint = data.translated_text;

            }

            // Generate formal English complaint
            const formattedComplaint = `
To,
The Panchayat Development Officer,
Gram Panchayat.

Subject: Request for Assistance Regarding House Tax

Respected Sir/Madam,

I would like to bring to your attention the following issue regarding house tax:

${englishComplaint}

I kindly request you to look into this matter and provide the necessary assistance.

Thank you.

Yours faithfully,
Resident
            `;

            complaintResult.textContent =
                formattedComplaint.trim();

            copyComplaintButton.style.display = "block";

        } catch (error) {

            complaintResult.textContent =
                "Unable to translate your complaint. " + error.message;

            console.error("Translation error:", error);

        }

    });

}


// ==========================================
// COPY GENERATED COMPLAINT
// ==========================================

if (copyComplaintButton) {

    copyComplaintButton.addEventListener("click", async function () {

        const complaint = complaintResult.textContent.trim();

        if (!complaint) {

            copyMessage.textContent =
                "Please generate a complaint first.";

            return;
        }

        try {

            await navigator.clipboard.writeText(complaint);

            copyMessage.textContent =
                "Complaint copied successfully!";

        } catch (error) {

            copyMessage.textContent =
                "Unable to copy. Please select and copy manually.";

        }

    });

}
