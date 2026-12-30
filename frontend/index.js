const API_URL =
    window.location.protocol === "file:" || window.location.port === "5500"
        ? "http://127.0.0.1:8000/predict"
        : "/predict";

const form = document.getElementById("predict-form");
const name = document.getElementById("name");
const predict_btn = document.getElementById("predict-btn");
const prediction_result = document.getElementById("prediction-result");

const company = document.getElementById("company");
const company_hint = document.getElementById("company-hint");
const year = document.getElementById("year");
const kms_driven = document.getElementById("kms_driven");
const fuel_type = document.getElementById("fuel_type");

const DEFAULT_COMPANY_HINT = "Auto-selected when a car model is chosen.";

const KNOWN_CAR_COMPANY_MAP = new Map(
    Array.from(document.querySelectorAll("#car-name-suggestions option"))
        .map((opt) => opt.value.trim())
        .filter(Boolean)
        .map((carName) => [carName.toLowerCase(), carName.split(/\s+/)[0]])
);

const VALID_COMPANY_BY_LOWER = new Map(
    Array.from(company.options)
        .filter((opt) => opt.value)
        .map((opt) => [opt.value.toLowerCase(), opt.value])
);

let lockedCompany = "";

function inferCompanyFromCarName(rawName) {
    const normalized = rawName.trim().replace(/\s+/g, " ").toLowerCase();
    if (!normalized) {
        return "";
    }

    if (KNOWN_CAR_COMPANY_MAP.has(normalized)) {
        const brand = KNOWN_CAR_COMPANY_MAP.get(normalized);
        return VALID_COMPANY_BY_LOWER.get(brand.toLowerCase()) || "";
    }

    const words = normalized.split(" ");
    const truncated3 = words.slice(0, 3).join(" ");
    if (KNOWN_CAR_COMPANY_MAP.has(truncated3)) {
        const brand = KNOWN_CAR_COMPANY_MAP.get(truncated3);
        return VALID_COMPANY_BY_LOWER.get(brand.toLowerCase()) || "";
    }

    return VALID_COMPANY_BY_LOWER.get(words[0]) || "";
}

function syncCompanySelection() {
    const matchedCompany = inferCompanyFromCarName(name.value);

    if (matchedCompany) {
        lockedCompany = matchedCompany;
        company.value = matchedCompany;
        for (const opt of Array.from(company.options)) {
            opt.disabled = opt.value !== matchedCompany;
        }
        company.classList.add("is-auto-locked");
        company.setAttribute("aria-readonly", "true");
        if (company_hint) {
            company_hint.textContent = `Locked to ${matchedCompany} for this car model.`;
        }
        return;
    }

    if (lockedCompany) {
        company.value = "";
        lockedCompany = "";
    }

    for (const opt of Array.from(company.options)) {
        opt.disabled = opt.value === "";
    }
    company.classList.remove("is-auto-locked");
    company.removeAttribute("aria-readonly");
    if (company_hint) {
        company_hint.textContent = DEFAULT_COMPANY_HINT;
    }
}

name.addEventListener("input", syncCompanySelection);
name.addEventListener("change", syncCompanySelection);
company.addEventListener("change", () => {
    if (lockedCompany && company.value !== lockedCompany) {
        company.value = lockedCompany;
    }
});

syncCompanySelection();

form.addEventListener("submit", async function (event) {

    event.preventDefault();
    syncCompanySelection();

    const carData = {
        name: name.value.trim(),
        company: company.value,
        year: Number(year.value),
        kms_driven: Number(kms_driven.value),
        fuel_type: fuel_type.value
    };

    console.log(carData);

    try {
        const response = await fetch(API_URL, {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(carData)
        });

        let result = null;
        try {
            result = await response.json();
        } catch {
            result = null;
        }

        console.log("Backend response:", result);

        if (!response.ok || !result || typeof result.prediction !== "number") {
            const message = result && Array.isArray(result.detail)
                ? result.detail.map((err) => err.msg).join(", ")
                : (result && result.detail) || `Server error (${response.status})`;
            prediction_result.textContent = message;
            return;
        }

        const price = result.prediction;

        console.log("Predicted price:", price);

        prediction_result.textContent =
            "₹" + price.toLocaleString("en-IN");
    } catch (error) {
        console.error("Prediction request failed:", error);
        prediction_result.textContent = "Unable to connect to server. Please try again.";
    }

});
