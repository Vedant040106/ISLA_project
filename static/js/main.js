/**
 * ISLA Frontend Controller
 * Handles user interaction, API communication, and dynamic UI rendering.
 */

document.addEventListener("DOMContentLoaded", () => {
    // --- DOM Elements ---
    const chatWindow = document.getElementById("chat-window");
    const userInput = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");

    // --- Initialization ---
    window.activeQuestionId = null;
    window.isProcessing = false;
    
    // Show topic selection buttons immediately on load to guide the user.
    setTimeout(showTopicSelector, 500); 

    // --- Event Listeners ---
    userInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") sendMessage();
    });

    sendBtn.addEventListener("click", () => sendMessage());

    // --- Live Typing Emotion Detection (Debounced) ---
    let typingTimer;
    userInput.addEventListener("input", () => {
        clearTimeout(typingTimer);
        const text = userInput.value.trim();
        
        // Wait 500ms after user stops typing to analyze sentiment
        if (text.length > 0) {
            typingTimer = setTimeout(() => analyzeLiveTyping(text), 500);
        } else {
            // Reset if empty
            updateMoodTracker("neutral");
        }
    });

    /**
     * Sends the current draft text to the backend for fast sentiment analysis.
     */
    async function analyzeLiveTyping(text) {
        try {
            const response = await fetch("/api/sentiment", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ text: text })
            });
            const data = await response.json();
            updateMoodTracker(data.mood);
        } catch (e) {
            console.error("Live typing analysis failed", e);
        }
    }

    /* ==========================================================================
       CORE LOGIC
       ========================================================================== */

    /**
     * Captures user input or button commands and sends them to the Flask backend.
     * @param {string|null} overrideText - Text to display in chat (optional)
     * @param {string|null} overrideIntent - Specific intent for the Orchestrator (optional)
     */
    window.sendMessage = async function(overrideText = null, overrideIntent = null) {
        if (window.isProcessing) return; // Prevent spamming
        
        const text = overrideText || userInput.value.trim();
        if (!text && !overrideText) return;

        // Display user message (unless it's a hidden system command)
        if (!overrideText) {
            appendMessage("user", text);
            userInput.value = "";
        }
        
        // Lock UI
        window.isProcessing = true;
        sendBtn.disabled = true;
        sendBtn.style.opacity = "0.5";
        userInput.disabled = true;

        // --- Intent Detection & State Routing ---
        let intent = overrideIntent || "chat";
        let requestBody = { message: text, intent: intent };
        
        // If a quiz question is pending, intercept the user's chat text as their answer
        if (window.activeQuestionId && !overrideIntent) {
            requestBody.intent = "submit_answer";
            requestBody.answer = text;
            requestBody.question_id = window.activeQuestionId;
            
            // Immediately clear state so normal chat resumes after answering
            window.activeQuestionId = null; 
        } else {
            // Simple client-side heuristics for normal chat
            if (text.toLowerCase().includes("quiz")) requestBody.intent = "start_quiz";
            if (text.toLowerCase().includes("flashcard")) requestBody.intent = "flashcards";
            if (text.toLowerCase().includes("study") || text.toLowerCase().includes("recommend")) requestBody.intent = "recommendation";
        }

        try {
            // API CALL
            const response = await fetch("/api/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(requestBody)
            });
            const data = await response.json();
            handleResponse(data);
        } catch (error) {
            console.error("Error:", error);
            appendMessage("bot", "⚠️ Connection Error. Is the backend running?");
        } finally {
            // Unlock UI
            window.isProcessing = false;
            sendBtn.disabled = false;
            sendBtn.style.opacity = "1";
            userInput.disabled = false;
            userInput.focus();
        }
    }

    /**
     * Routes the backend response to the correct UI renderer based on payload type.
     * @param {object} data - JSON response from the Orchestrator
     */
    function handleResponse(data) {
        const payload = data.payload;

        // --- SIDEBAR UPDATES (Real-time State) ---
        // 1. Emotion Tracker
        if (payload.current_mood) {
            updateMoodTracker(payload.current_mood);
        }
        
        // 2. Topic & Exam Link
        if (payload.current_topic) {
            const topicEl = document.getElementById("current-topic-display");
            if (topicEl) topicEl.innerText = payload.current_topic;

            // Dynamically update the Mock Exam link to match the current study topic
            const examLink = document.getElementById("exam-link");
            if (examLink) {
                examLink.href = `/exam?topic=${encodeURIComponent(payload.current_topic)}`;
            }
        }

        // --- CONTENT RENDERING ---
        switch (payload.type) {
            case "chat":
                appendMessage("bot", payload.text);
                // Suggest next actions to keep the flow going
                setTimeout(renderQuickActions, 500);
                break;
            case "quiz_question":
                renderQuiz(payload);
                break;
            case "quiz_result":
                renderResult(payload.result);
                break;
            case "recommendation":
                renderRecommendations(payload);
                break;
            case "flashcards":
                renderFlashcards(payload);
                break;
            default:
                console.warn("Unknown payload type:", payload.type);
        }
    }

    /* ==========================================================================
       UI RENDERERS
       ========================================================================== */

    /**
     * Adds a chat bubble to the UI.
     * Applies Markdown formatting, Syntax Highlighting, and Math rendering.
     */
    function appendMessage(sender, text) {
        const div = document.createElement("div");
        div.classList.add("message", sender);
        
        // Convert Markdown/Code to HTML
        div.innerHTML = formatMessage(text); 
        
        chatWindow.appendChild(div);
        chatWindow.scrollTop = chatWindow.scrollHeight;

        // Trigger External Libraries for Pro-Mode Visuals
        if (window.Prism) window.Prism.highlightAll(); // Code Highlighting
        if (window.MathJax) window.MathJax.typesetPromise(); // MathJax Rendering
    }

    /**
     * Renders an Open-Ended Quiz Question.
     */
    function renderQuiz(data) {
        const div = document.createElement("div");
        div.classList.add("message", "bot", "quiz-card");
        
        // Notify the app state that the next typed text is a quiz answer
        window.activeQuestionId = data.question_id;
        
        // Format the UI for open-ended question
        let html = `<strong>📝 Quiz: ${data.topic}</strong><br><small>${data.difficulty}</small><br><br>${data.question}<br><br>`;
        html += `<em style="color:var(--accent); font-size:0.85em;">(Type your answer directly into the chat box below and press Send)</em>`;

        div.innerHTML = html;
        chatWindow.appendChild(div);
        chatWindow.scrollTop = chatWindow.scrollHeight;
        
        // Auto-focus input box for convenience
        document.getElementById("user-input").focus();
    }

    /**
     * Renders the Quiz Result (Success/Failure) and XP gain.
     */
    function renderResult(result) {
        const div = document.createElement("div");
        div.classList.add("message", "bot");
        // Color coding: Teal for correct, Red for incorrect
        div.style.border = result.correct ? "2px solid #03dac6" : "2px solid #cf6679";
        
        div.innerHTML = `
            <strong>${result.message}</strong><br>
            <em>${result.explanation}</em><br>
            <br>
            <button onclick="sendMessage('start quiz', 'start_quiz')" style="background:#333; font-size:0.8rem; color:white; padding:8px 15px; border:none; border-radius:5px; cursor:pointer;">➡️ Next Question</button>
        `;
        chatWindow.appendChild(div);
        chatWindow.scrollTop = chatWindow.scrollHeight;

        // If user failed, show recommendations immediately
        if (result.recommendation) {
            renderRecommendations(result.recommendation);
        }
    }

    /**
     * Renders YouTube video recommendations.
     */
    function renderRecommendations(data) {
        const div = document.createElement("div");
        div.classList.add("message", "bot");
        div.style.borderLeft = "4px solid #bb86fc"; 
        
        let html = `<strong>📚 ${data.message}</strong><br><ul style="margin-top:5px; padding-left:20px;">`;
        
        data.resources.forEach(res => {
            html += `<li style="margin-bottom:5px;"><a href="${res.link}" target="_blank" style="color:#bb86fc; text-decoration:none;">▶ ${res.title}</a></li>`;
        });
        
        html += `</ul>`;
        div.innerHTML = html;
        chatWindow.appendChild(div);
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    /**
     * Renders 3D Flip Cards for study.
     */
    function renderFlashcards(data) {
        const div = document.createElement("div");
        div.classList.add("message", "bot");
        
        let html = `<strong>🃏 ${data.message}</strong><br><div class="flashcard-container">`;
        
        data.cards.forEach((card) => {
            html += `
            <div class="flashcard" onclick="this.classList.toggle('flipped')">
                <div class="flashcard-inner">
                    <div class="flashcard-front">
                        ${card.front}
                    </div>
                    <div class="flashcard-back">
                        ${card.back}
                    </div>
                </div>
            </div>`;
        });
        
        html += `</div>`;
        div.innerHTML = html;
        chatWindow.appendChild(div);
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    /**
     * Renders Quick Action buttons (Chips) for easy navigation.
     */
    function renderQuickActions() {
        // Prevent duplicate action bars
        const existing = document.querySelector(".quick-actions");
        if(existing) existing.remove();

        const div = document.createElement("div");
        div.classList.add("quick-actions");
        div.style.display = "flex";
        div.style.gap = "10px";
        div.style.marginTop = "10px";
        div.style.marginLeft = "10px";

        const actions = [
            { text: "📝 Start Quiz", cmd: "start quiz", color: "#3700b3" },
            { text: "🃏 Flashcards", cmd: "generate flashcards", color: "#018786" },
            { text: "📖 Summarize", cmd: "summarize this topic", color: "#b00020" }
        ];

        let html = "";
        actions.forEach(act => {
            html += `<button class="topic-chip" onclick="sendMessage('${act.cmd}')" style="border-color:${act.color}; color:${act.color}; margin-right:10px;">${act.text}</button>`;
        });

        div.innerHTML = html;
        document.getElementById("chat-window").appendChild(div);
        document.getElementById("chat-window").scrollTop = document.getElementById("chat-window").scrollHeight;
    }

    /* ==========================================================================
       HELPER FUNCTIONS
       ========================================================================== */

    /**
     * Converts plain text with Markdown/Code blocks into HTML.
     */
    function formatMessage(text) {
        // 1. Handle Code Blocks (```python ... ```)
        let codeBlocks = [];
        // Replace blocks with a placeholder to protect them from <br> conversion
        text = text.replace(/```(\w+)?\n([\s\S]*?)```/g, (match, lang, code) => {
            const language = lang || 'plaintext';
            codeBlocks.push(`<pre class="language-${language}"><code class="language-${language}">${code}</code></pre>`);
            return `__CODE_BLOCK_${codeBlocks.length - 1}__`;
        });

        // 2. Handle Bold text (**text**)
        text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        
        // 3. Convert Newlines to <br> for regular text
        text = text.replace(/\n/g, '<br>');

        // 4. Restore Code Blocks
        text = text.replace(/__CODE_BLOCK_(\d+)__/g, (match, index) => {
            return codeBlocks[index];
        });

        return text;
    }

    /**
     * Submits an answer to the backend for evaluation.
     */
    window.submitAnswer = async function(q_id, answer) {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ 
                intent: "submit_answer", 
                question_id: q_id, 
                answer: answer 
            })
        });
        const data = await response.json();
        
        if (data.payload.type === "quiz_result") {
            handleResponse(data);
        }
    }

    /**
     * Sets the global study topic.
     */
    window.setTopic = async function(topic) {
        const topicMsg = document.querySelector(".topic-selector");
        if(topicMsg) topicMsg.style.display = 'none';

        const response = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ intent: "set_topic", topic: topic })
        });
        const data = await response.json();
        
        handleResponse(data);
        // Auto-start a quiz for the new topic
        setTimeout(() => sendMessage("start quiz", "start_quiz"), 1000);
    }

    /**
     * Renders the initial topic selection grid.
     */
    function showTopicSelector() {
        const div = document.createElement("div");
        div.classList.add("message", "bot", "topic-selector");
        
        const topics = ["Python", "Java", "Web Development", "Data Structures", "Machine Learning", "C++"];
        
        let html = `<strong>🎓 Select a Topic to Start:</strong><br><div style="display:flex; flex-wrap:wrap; gap:10px; margin-top:15px;">`;
        
        topics.forEach(topic => {
            html += `<button class="topic-chip" onclick="setTopic('${topic}')">${topic}</button>`;
        });
        html += `</div>`;
        
        div.innerHTML = html;
        chatWindow.appendChild(div);
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    /**
     * Updates the Sidebar Emotion Indicator based on AI analysis.
     */
    function updateMoodTracker(mood) {
        const dot = document.getElementById("mood-dot");
        const text = document.getElementById("mood-text");
        
        if (!dot || !text) return;
        
        // Ensure pulse animation is active
        if (!dot.classList.contains("pulse-active")) {
            dot.classList.add("pulse-active");
        }

        if (mood === "positive") {
            dot.style.backgroundColor = "#03dac6";
            dot.style.boxShadow = "0 0 10px #03dac6";
            text.innerText = "Confident / Positive";
        } else if (mood === "negative") {
            dot.style.backgroundColor = "#cf6679";
            dot.style.boxShadow = "0 0 10px #cf6679";
            text.innerText = "Frustrated / Confused";
        } else {
            dot.style.backgroundColor = "#bb86fc";
            dot.style.boxShadow = "0 0 5px #bb86fc";
            text.innerText = "Focused / Neutral";
        }
    }
});