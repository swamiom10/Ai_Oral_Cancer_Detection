const imageInput = document.getElementById("imageInput");
const checkBtn = document.getElementById("checkBtn");
const preview = document.getElementById("preview");
const resultDiv = document.getElementById("result");
const suggestionsDiv = document.getElementById("suggestions");

/* API ENDPOINT
   Local Docker stack (docker compose up) -> API on port 5000.
   Anywhere else -> the hosted API. */

const LOCAL_HOSTS = ["localhost", "127.0.0.1"];

const API_URL = LOCAL_HOSTS.includes(window.location.hostname)
    ? "http://localhost:5000/predict"
    : "https://oral-cancer-ai-0g8i.onrender.com/predict";

/* RISK LEVEL FROM MODEL LABEL
   Order matters: "NON CANCER" contains the word "CANCER", so negatives are
   checked first. "LUEKOPLAKIA" is the spelling used in the Roboflow dataset. */

function getRiskLevel(label){

    if(label.includes("NON") || label.includes("BENIGN")){
        return "low";
    }

    if(label.includes("LEUKOPLAKIA") || label.includes("LUEKOPLAKIA")){
        return "moderate";
    }

    if(label.includes("CANCER") || label.includes("MALIGNANT")){
        return "high";
    }

    return "uncertain";
}

/* IMAGE PREVIEW */

imageInput.addEventListener("change", function(){

    const file = this.files[0];

    if(file){

        const reader = new FileReader();

        reader.onload = function(e){

            preview.innerHTML = `
                <img src="${e.target.result}">
            `;
        };

        reader.readAsDataURL(file);

        checkBtn.disabled = false;
    }
});

/* AI PREDICTION */

checkBtn.addEventListener("click", function(){

    const file = imageInput.files[0];

    const formData = new FormData();

    formData.append("file", file);

    resultDiv.style.display = "block";

    resultDiv.innerHTML = "Analyzing image using AI model...";

    suggestionsDiv.style.display = "none";

    fetch(API_URL,{

        method:"POST",
        body:formData

    })

    .then(res => res.json().catch(() => ({})).then(data => {

        if(!res.ok){
            throw new Error(data.error || "Prediction failed.");
        }

        return data;
    }))

    .then(data => {

        const label = (data.label || "Unknown").toUpperCase();

        const confidence = data.confidence || 0;

        resultDiv.innerHTML = `
            <h3>Prediction Result</h3>

            <p><b>Prediction:</b> ${label}</p>

            <p><b>Confidence:</b> ${confidence}%</p>
        `;

        const risk = getRiskLevel(label);

        let suggestionHTML;

        if(risk === "high"){

            suggestionHTML = `
                <h3 style="color:#c62828;">⚠️ High Risk Detected</h3>

                <ul>
                    <li>Consult an ENT specialist immediately.</li>
                    <li>Avoid tobacco and smoking.</li>
                    <li>Schedule oral screening tests.</li>
                </ul>
            `;
        }

        else if(risk === "moderate"){

            suggestionHTML = `
                <h3 style="color:#e65100;">🟠 Needs Medical Check-up</h3>

                <ul>
                    <li>Leukoplakia patches can be a precancerous sign.</li>
                    <li>Book an examination with a dentist or ENT specialist.</li>
                    <li>Avoid tobacco and smoking.</li>
                </ul>
            `;
        }

        else if(risk === "low"){

            suggestionHTML = `
                <h3 style="color:#2e7d32;">🟢 Low Risk</h3>

                <ul>
                    <li>Maintain oral hygiene.</li>
                    <li>Monitor symptoms regularly.</li>
                    <li>Consult doctor if symptoms persist.</li>
                </ul>
            `;
        }

        else{

            suggestionHTML = `
                <h3 style="color:#ff8f00;">🟡 Uncertain Result</h3>

                <ul>
                    <li>Upload a clearer image.</li>
                    <li>Consult a healthcare professional.</li>
                </ul>
            `;
        }

        suggestionsDiv.innerHTML = suggestionHTML;

        suggestionsDiv.style.display = "block";

    })

    .catch(error => {

        resultDiv.textContent = error.message && error.message !== "Failed to fetch"
            ? error.message
            : "Error while predicting image. Please try again.";

        console.error(error);

    });

});