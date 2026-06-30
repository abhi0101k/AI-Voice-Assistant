const API_URL = "http://127.0.0.1:5000/listen";

const listenButton = document.getElementById("listenButton");
const statusText = document.getElementById("statusText");
const responseText = document.getElementById("text");
const transcriptText = document.getElementById("transcript");
const connectionStatus = document.getElementById("connectionStatus");
const historyList = document.getElementById("historyList");
const historyCount = document.getElementById("historyCount");
const voiceOrb = document.getElementById("voiceOrb");

let historyItems = [];

async function startListening() {
    setListeningState(true, "Listening...");

    try {
        const response = await fetch(API_URL);
        const data = await response.json();
        handleAssistantResponse(data);
    } catch (error) {
        setErrorState("Backend is not reachable. Start Flask and try again.");
    } finally {
        setListeningState(false);
    }
}

function fillCommand(command) {
    transcriptText.textContent = command;
    responseText.textContent = "Say this command after tapping Start Listening.";
    addHistory(command, "Quick command selected");
}

function handleAssistantResponse(data) {
    const spoken = data.query || "No speech detected";
    const reply = data.response || "Command completed.";

    transcriptText.textContent = spoken;
    responseText.textContent = reply;
    connectionStatus.textContent = data.status === "error" ? "Try again" : "Completed";
    connectionStatus.classList.toggle("error", data.status === "error");
    addHistory(spoken, reply);

    if (data.action && data.action.type === "open_url" && data.action.url) {
        statusText.textContent = reply;
        speakThenNavigate(reply, data.action.url);
    }
}

function speakThenNavigate(message, url) {
    let didNavigate = false;

    const navigate = () => {
        if (didNavigate) return;
        didNavigate = true;
        window.location.href = url;
    };

    if (!("speechSynthesis" in window)) {
        setTimeout(navigate, 500);
        return;
    }

    const utterance = new SpeechSynthesisUtterance(message);
    utterance.rate = 1;
    utterance.pitch = 1;
    utterance.onend = navigate;
    utterance.onerror = navigate;

    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
    setTimeout(navigate, 1800);
}

function setListeningState(isListening, message) {
    listenButton.disabled = isListening;
    listenButton.textContent = isListening ? "Listening..." : "Start Listening";
    voiceOrb.classList.toggle("listening", isListening);

    if (isListening) {
        connectionStatus.textContent = "Active";
        connectionStatus.classList.remove("error");
    }

    if (message) {
        statusText.textContent = message;
    } else if (!isListening) {
        statusText.textContent = "Tap listen and say a command.";
    }
}

function setErrorState(message) {
    responseText.textContent = message;
    connectionStatus.textContent = "Offline";
    connectionStatus.classList.add("error");
}

function addHistory(command, response) {
    if (!command) return;

    historyItems.unshift({ command, response });
    historyItems = historyItems.slice(0, 6);

    historyList.innerHTML = historyItems
        .map(item => `
            <li>
                <strong>${escapeHtml(item.command)}</strong>
                <span>${escapeHtml(item.response)}</span>
            </li>
        `)
        .join("");

    historyCount.textContent = historyItems.length;
}

function clearHistory() {
    historyItems = [];
    historyList.innerHTML = "";
    historyCount.textContent = "0";
    transcriptText.textContent = "Nothing yet.";
    responseText.textContent = "Waiting for a command.";
}

function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        "\"": "&quot;",
        "'": "&#039;"
    }[char]));
}
