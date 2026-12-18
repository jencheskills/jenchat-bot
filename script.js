// ==========================================
// JENCHATBOT - FRONTEND CHAT CONTROLLER
// Communicates with the Flask backend API.
// ==========================================


// 1. SELECT PAGE ELEMENTS

const chatMessages = document.getElementById("chatMessages");
const userInput = document.getElementById("userInput");

let isSending = false;


// 2. GET CURRENT DISPLAY TIME

function getCurrentTime() {
    return new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit"
    });
}


// 3. DISPLAY A CHAT MESSAGE

function addMessage(message, type) {
    const messageElement = document.createElement("div");

    messageElement.className =
        `message ${type === "user" ? "user-message" : "bot-message"}`;

    const content = document.createElement("div");
    content.className = "message-content";

    const name = document.createElement("div");
    name.className = "message-name";
    name.textContent = type === "user" ? "You" : "JenChatBot";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";

    // textContent safely displays text without interpreting HTML.
    bubble.textContent = message;

    const time = document.createElement("span");
    time.className = "message-time";
    time.textContent = getCurrentTime();

    if (type === "bot") {
        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "J";
        messageElement.appendChild(avatar);
    }

    content.append(name, bubble, time);
    messageElement.appendChild(content);
    chatMessages.appendChild(messageElement);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// 4. SHOW AND REMOVE TYPING INDICATOR

function showTypingIndicator() {
    const typing = document.createElement("div");

    typing.className = "message bot-message";
    typing.id = "typingIndicator";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = "J";

    const content = document.createElement("div");
    content.className = "message-content";

    const name = document.createElement("div");
    name.className = "message-name";
    name.textContent = "JenChatBot";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.textContent = "Typing...";

    content.append(name, bubble);
    typing.append(avatar, content);
    chatMessages.appendChild(typing);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeTypingIndicator() {
    document.getElementById("typingIndicator")?.remove();
}


// 5. SEND MESSAGE TO FLASK

async function sendMessage() {
    const message = userInput.value.trim();

    if (!message || isSending) {
        userInput.focus();
        return;
    }

    if (message.length > 500) {
        addMessage("Please keep your message under 500 characters.", "bot");
        return;
    }

    addMessage(message, "user");
    userInput.value = "";

    isSending = true;
    userInput.disabled = true;
    showTypingIndicator();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "The server could not process your message.");
        }

        addMessage(data.reply, "bot");

    } catch (error) {
        addMessage(
            `Sorry, I couldn't connect to JenChatBot.\n${error.message}\nPlease check that the Flask server is running.`,
            "bot"
        );

    } finally {
        removeTypingIndicator();
        isSending = false;
        userInput.disabled = false;
        userInput.focus();
    }
}


// 6. QUICK MESSAGE BUTTONS

function quickMessage(message) {
    if (isSending) return;

    userInput.value = message;
    sendMessage();
}


// 7. CLEAR CHAT

function clearChat() {
    if (isSending) return;

    chatMessages.innerHTML = "";

    addMessage(
        "Hello again! 👋 Welcome back to JenChatBot. How can I help you today?",
        "bot"
    );
}


// 8. ENTER KEY SUPPORT

userInput.addEventListener("keydown", function (event) {
    if (event.key === "Enter") {
        event.preventDefault();
        sendMessage();
    }
});


// 9. INITIALIZE APPLICATION

console.log("JenChatBot frontend successfully initialized.");
