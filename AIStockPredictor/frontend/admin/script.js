
const baseUrlInput = document.getElementById("baseUrl");
const methodInput = document.getElementById("method");
const endpointInput = document.getElementById("endpoint");
const requestBodyInput = document.getElementById("requestBody");

const sendButton = document.getElementById("sendRequest");
const checkButton = document.getElementById("checkServer");

const serverStatus = document.getElementById("serverStatus");
const responseStatus = document.getElementById("responseStatus");
const responseTime = document.getElementById("responseTime");
const responseContent = document.getElementById("responseContent");

// Default server address
baseUrlInput.value = window.location.origin;


// Display server connection status
function setServerStatus(online, message) {
    serverStatus.textContent = message;
    serverStatus.className = online
        ? "status online"
        : "status offline";
}


// Check whether the API server is available
async function checkServer() {
    const baseUrl = baseUrlInput.value.trim().replace(/\/+$/, "");

    setServerStatus(false, "Checking...");

    try {
        const response = await fetch(`${baseUrl}/openapi.json`);

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        setServerStatus(true, "Online");

    } catch (error) {
        setServerStatus(false, "Offline");
        console.error("Server connection error:", error);
    }
}


// Send API request
async function sendRequest() {
    const baseUrl = baseUrlInput.value.trim().replace(/\/+$/, "");
    const endpoint = endpointInput.value.trim();
    const method = methodInput.value;

    if (!baseUrl || !endpoint) {
        alert("Enter server address and endpoint.");
        return;
    }

    const url = `${baseUrl}/${endpoint.replace(/^\/+/, "")}`;

    const options = {
        method: method,
        headers: {}
    };

    // Add JSON body for methods that support it
    if (["POST", "PUT", "PATCH"].includes(method)) {
        const body = requestBodyInput.value.trim();

        if (body) {
            try {
                JSON.parse(body);
            } catch {
                alert("Invalid JSON request body.");
                return;
            }

            options.headers["Content-Type"] = "application/json";
            options.body = body;
        }
    }

    responseContent.textContent = "Sending request...";
    responseStatus.textContent = "-";
    responseTime.textContent = "-";

    const startTime = performance.now();

    try {
        const response = await fetch(url, options);

        const endTime = performance.now();
        const elapsed = Math.round(endTime - startTime);

        responseStatus.textContent =
            `${response.status} ${response.statusText}`;

        responseStatus.className =
            response.ok ? "success" : "error";

        responseTime.textContent = `${elapsed} ms`;

        const contentType =
            response.headers.get("content-type") || "";

        // Handle image responses
        if (contentType.includes("image/")) {
            const blob = await response.blob();
            const imageUrl = URL.createObjectURL(blob);

            responseContent.replaceChildren();

            const image = document.createElement("img");
            image.src = imageUrl;
            image.alt = "API response image";

            responseContent.appendChild(image);

            return;
        }

        // Handle JSON and text responses
        const responseText = await response.text();

        try {
            const data = JSON.parse(responseText);

            responseContent.textContent =
                JSON.stringify(data, null, 4);

        } catch {
            responseContent.textContent =
                responseText || "(Empty response)";
        }

        if (response.ok) {
            setServerStatus(true, "Online");
        }

    } catch (error) {
        responseStatus.textContent = "Connection Error";
        responseStatus.className = "error";

        responseContent.textContent =
            `Request failed:\n${error.message}\n\n` +
            "Check the server address and connection.";

        setServerStatus(false, "Offline");

        console.error(error);
    }
}


// Quick endpoint buttons
document.querySelectorAll(".preset").forEach(button => {
    button.addEventListener("click", () => {
        methodInput.value = button.dataset.method;
        endpointInput.value = button.dataset.path;

        requestBodyInput.value = "";
    });
});


sendButton.addEventListener("click", sendRequest);
checkButton.addEventListener("click", checkServer);


// Initial server check
checkServer();
