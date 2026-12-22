const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const chatArea = document.getElementById("chatArea");
const sendButton = document.getElementById("sendButton");
const welcome = document.getElementById("welcome");

function getCSRFToken() {
    const input = document.querySelector(
        '[name="csrfmiddlewaretoken"]'
    );

    return input ? input.value : "";
}

function addMessage(role, content, extraClass = "") {
    const message = document.createElement("div");
    message.className = `message ${role} ${extraClass}`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = role === "user" ? "D" : "N";

    const body = document.createElement("div");
    body.className = "message-content";

    // textContent prevents model output from becoming executable HTML.
    body.textContent = content;

    message.appendChild(avatar);
    message.appendChild(body);

    chatArea.appendChild(message);
    chatArea.scrollTop = chatArea.scrollHeight;

    return message;
}

async function sendMessage(text) {
    if (!text.trim()) return;

    if (welcome) {
        welcome.remove();
    }

    addMessage("user", text);

    messageInput.value = "";
    sendButton.disabled = true;

    const loading = addMessage(
        "assistant",
        "Nova is thinking...",
        "typing"
    );

    try {
        const response = await fetch("/api/chat/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCSRFToken()
            },
            body: JSON.stringify({
                message: text
            })
        });

        const data = await response.json();

        loading.remove();

        if (!response.ok) {
            throw new Error(data.error || "Request failed.");
        }

        addMessage("assistant", data.response);

    } catch (error) {
        loading.remove();

        addMessage(
            "assistant",
            error.message,
            "error"
        );

    } finally {
        sendButton.disabled = false;
        messageInput.focus();
    }
}


chatForm.addEventListener("submit", function(event) {
    event.preventDefault();

    sendMessage(messageInput.value);
});


messageInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        chatForm.requestSubmit();
    }
});


messageInput.addEventListener("input", function() {
    this.style.height = "auto";

    this.style.height =
        Math.min(this.scrollHeight, 150) + "px";
});


document.querySelectorAll(".suggestion").forEach(button => {
    button.addEventListener("click", function() {
        const prompt = this.dataset.prompt;

        sendMessage(prompt);
    });
});


document.getElementById("newChat").addEventListener("click", function() {
    chatArea.innerHTML = `
        <div class="welcome" id="welcome">
            <div class="welcome-icon">N</div>
            <h1>Good to see you.</h1>
            <p>I'm Nova. What would you like to work on today?</p>
        </div>
    `;
});