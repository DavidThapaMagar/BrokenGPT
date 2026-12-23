const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const chatBox = document.getElementById("chat-box");
const conversation = [];
const statusBar = document.getElementById("status");
const errorOverlay = document.getElementById("error-overlay");
const restartButton = document.getElementById("restart-button");

restartButton.addEventListener("click", function() {
    window.location.reload();
});


function addMessage(text, type) {
    const message = document.createElement("div");

    message.classList.add("message", type + "-message");
    message.textContent = text;

    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;
    
}

chatForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const text = userInput.value.trim();

    if (text === "") {
        return;
    }

    addMessage(text, "user");
    conversation.push({
        role: "user",
        content: text
    });
    userInput.value = "";

    const sendButton = chatForm.querySelector("button");
    sendButton.disabled = true;
    userInput.disabled = true;

    statusBar.textContent = "Processing your questionable argument...";
    statusBar.classList.add("processing");

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                messages: conversation
            })
        });

        const data = await response.json();

        if (response.status === 429 && data.session_limit) {
            conversation.pop();
            errorOverlay.classList.remove("hidden");
            return;
        }

        if (!response.ok) {
            throw new Error(data.error || "Server request failed");
        }

        conversation.push({
            role: "assistant",
            content: data.reply
        });

        addMessage(data.reply, "contra");

    } catch (error) {
        console.error(error);
        
        conversation.pop();
        
        addMessage("Something went wrong. Try again.", "contra");
    } finally {
        sendButton.disabled = false;
        userInput.disabled = false;
    
        // ADD THESE TWO LINES
        statusBar.textContent = "System ready";
        statusBar.classList.remove("processing");
    
        userInput.focus();
    }
});

