
const API_URL = "";


// HTML elements

const companySelect = document.getElementById("companySelect");

const companyName = document.getElementById("companyName");
const tickerElement = document.getElementById("ticker");
const recordCount = document.getElementById("recordCount");

const chartContainer = document.getElementById("chartContainer");
const chartButtons = document.querySelectorAll(".chart-button");

const predictionTable = document.getElementById("predictionTable");

const accuracyButton = document.getElementById("accuracyButton");
const accuracyResult = document.getElementById("accuracyResult");


// Current application state

let currentTicker = "AAPL";
let currentChart = "history";


// -----------------------------
// API requests
// -----------------------------

async function apiRequest(endpoint) {

    const response = await fetch(`${API_URL}${endpoint}`, {

        headers: {
            "Authorization": "Bearer sk_demo_client_123456789"
        }

    });

    if (!response.ok) {

        const error = await response.json();

        throw new Error(
            error.detail || "Something went wrong"
        );
    }

    return response;
}


// -----------------------------
// Load companies
// -----------------------------

async function loadCompanies() {

    try {

        const response = await apiRequest("/companies");
        const companies = await response.json();

        companySelect.innerHTML = "";

        for (const [ticker, company] of Object.entries(companies)) {

            const option = document.createElement("option");

            option.value = ticker;
            option.textContent = `${company.name} (${ticker})`;

            companySelect.appendChild(option);
        }

        currentTicker = companySelect.value;

        await selectCompany();

    } catch (error) {

        showError(error.message);
    }
}


// -----------------------------
// Select company
// -----------------------------

async function selectCompany() {

    currentTicker = companySelect.value;

    const selectedOption =
        companySelect.options[companySelect.selectedIndex];

    companyName.textContent =
        selectedOption.textContent.split(" (")[0];

    tickerElement.textContent = currentTicker;

    recordCount.textContent = "--";

    predictionTable.innerHTML = `
        <tr>
            <td colspan="2" class="empty-message">
                No predictions available
            </td>
        </tr>
    `;

    accuracyResult.textContent =
        "Accuracy results will appear here.";

    await loadHistory();
    await loadChart(currentChart);
}


// -----------------------------
// Load historical data
// -----------------------------

async function loadHistory() {

    try {

        const response = await apiRequest(
            `/stocks/${currentTicker}/history`
        );

        const data = await response.json();

        recordCount.textContent = data.records;

    } catch (error) {

        showError(error.message);
    }
}


// -----------------------------
// Load chart
// -----------------------------

async function loadChart(chartType) {

    currentChart = chartType;

    chartButtons.forEach(button => {

        button.classList.toggle(
            "active",
            button.dataset.chart === chartType
        );

    });

    const endpoint =
        `/stocks/${currentTicker}/chart/${chartType}`;

    chartContainer.innerHTML = `
        <p>Loading chart...</p>
    `;

    // Clear previous prediction data
    if (chartType === "history") {

        predictionTable.innerHTML = `
            <tr>
                <td colspan="2" class="empty-message">
                    Select Prediction or Combined to view forecasts
                </td>
            </tr>
        `;

    }

    try {

        const response = await apiRequest(endpoint);

        const imageBlob = await response.blob();

        const imageUrl = URL.createObjectURL(imageBlob);

        chartContainer.innerHTML = "";

        const image = document.createElement("img");

        image.src = imageUrl;
        image.alt = `${currentTicker} stock chart`;

        image.style.width = "100%";
        image.style.height = "auto";
        image.style.display = "block";

        chartContainer.appendChild(image);

        // Automatically generate predictions
        if (chartType === "prediction" || chartType === "combined") {

            await generatePrediction();

        }

    } catch (error) {

        chartContainer.innerHTML = `
            <div class="chart-placeholder">
                <h3>Unable to load chart</h3>
                <p>${error.message}</p>
            </div>
        `;

    }
}


// -----------------------------
// Generate prediction
// -----------------------------

async function generatePrediction() {

    predictionTable.innerHTML = `
        <tr>
            <td colspan="2" class="empty-message">
                Generating prediction...
            </td>
        </tr>
    `;

    try {

        const response = await apiRequest(
            `/stocks/${currentTicker}/prediction`
        );

        const data = await response.json();

        predictionTable.innerHTML = "";

        data.predictions.forEach(prediction => {

            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${prediction.day}</td>
                <td>$${Number(prediction.price).toFixed(2)}</td>
            `;

            predictionTable.appendChild(row);

        });

    } catch (error) {

        predictionTable.innerHTML = `
            <tr>
                <td colspan="2" class="empty-message">
                    ${error.message}
                </td>
            </tr>
        `;

    }
}


// -----------------------------
// Test model accuracy
// -----------------------------

async function testAccuracy() {

    accuracyButton.disabled = true;
    accuracyButton.textContent = "Testing...";

    accuracyResult.textContent =
        "Evaluating model accuracy...";

    try {

        const response = await apiRequest(
            `/stocks/${currentTicker}/accuracy`
        );

        const data = await response.json();

        accuracyResult.textContent =
            JSON.stringify(data.accuracy, null, 2);

    } catch (error) {

        accuracyResult.textContent =
            `Error: ${error.message}`;
    }

    accuracyButton.disabled = false;
    accuracyButton.textContent = "Test accuracy";
}


// -----------------------------
// Error handling
// -----------------------------

function showError(message) {

    console.error("API Error:", message);

}


// -----------------------------
// Event listeners
// -----------------------------

companySelect.addEventListener("change", selectCompany);


chartButtons.forEach(button => {

    button.addEventListener("click", () => {

        loadChart(button.dataset.chart);

    });

});


accuracyButton.addEventListener(
    "click",
    testAccuracy
);


// -----------------------------
// Initialize application
// -----------------------------

loadCompanies();
