/**
 * Exam Mode Controller
 * Handles the timer, question rendering, and auto-grading logic.
 */

document.addEventListener("DOMContentLoaded", () => {
    // 1. STATE MANAGEMENT
    // Get the topic from the URL (e.g., /exam?topic=Python)
    const topic = new URLSearchParams(window.location.search).get("topic") || "General";
    
    // DOM Elements
    const container = document.getElementById("exam-content");
    const timeDisplay = document.getElementById("time-display");
    
    // Exam State
    let questions = [];
    let timeLeft = 600; // 10 Minutes in seconds
    let timerInterval;

    // --- INITIALIZATION ---
    initExam();

    /**
     * Fetches a full batch of questions from the AI to start the exam.
     */
    async function initExam() {
        try {
            // API CALL: Request 5-10 questions at once
            const res = await fetch("/api/exam/generate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ topic: topic })
            });
            questions = await res.json();
            
            // ROBUSTNESS: Ensure we actually got data before starting the timer
            if(questions.length > 0) {
                renderExam();
                startTimer();
            } else {
                container.innerHTML = "<h3>⚠️ Error generating exam. Please try again.</h3>";
            }
        } catch (e) {
            console.error(e);
            container.innerHTML = "<h3>⚠️ Connection Error.</h3>";
        }
    }

    /**
     * Renders the questions into the DOM as a single form.
     */
    function renderExam() {
        let html = `<h2 style="margin-bottom:20px;">📝 ${topic} Final Exam</h2>`;
        
        questions.forEach((q, index) => {
            html += `
            <div class="question-box">
                <p><strong>Q${index + 1}:</strong> ${q.question}</p>
                <div class="options-group">`;
                
            q.options.forEach(opt => {
                // SECURITY: Escape quotes to prevent HTML injection in value attributes
                const safeOpt = opt.replace(/"/g, "&quot;");
                html += `
                <label class="radio-option">
                    <input type="radio" name="q${index}" value="${safeOpt}">
                    <span>${opt}</span>
                </label>`;
            });

            html += `</div></div>`;
        });

        html += `<button class="submit-btn" onclick="submitExam()">✅ Submit Exam</button>`;
        container.innerHTML = html;
    }

    /**
     * Handles the countdown logic and auto-submission.
     */
    function startTimer() {
        timerInterval = setInterval(() => {
            timeLeft--;
            
            // Format time as MM:SS
            let m = Math.floor(timeLeft / 60);
            let s = timeLeft % 60;
            if (s < 10) s = "0" + s;
            
            timeDisplay.innerText = `${m}:${s}`;
            
            // EDGE CASE: Time runs out
            if (timeLeft <= 0) {
                clearInterval(timerInterval);
                alert("⏰ Time's Up! Submitting automatically.");
                submitExam(); // Force submit
            }
        }, 1000);
    }

    /**
     * Collects answers, stops the timer, and sends data to backend for grading.
     */
    window.submitExam = async function() {
        clearInterval(timerInterval); // Stop the clock
        
        // 1. AGGREGATE ANSWERS
        const answers = [];
        questions.forEach((q, index) => {
            // Find the selected radio button for this question
            const selected = document.querySelector(`input[name="q${index}"]:checked`);
            answers.push({
                q: q.question,
                correct: q.correct,
                user: selected ? selected.value : "No Answer"
            });
        });

        // 2. SHOW LOADING STATE
        container.innerHTML = "<h2>📊 Grading...</h2>";
        
        // 3. SEND TO EVALUATION AGENT (via Backend)
        const res = await fetch("/api/exam/submit", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ topic: topic, answers: answers })
        });
        const result = await res.json();
        
        // 4. DISPLAY REPORT CARD
        let percentage = (result.score / result.total) * 100;
        let color = percentage >= 70 ? "#03dac6" : "#cf6679"; // Teal for Pass, Red for Fail
        
        container.innerHTML = `
            <div class="question-box" style="text-align:center; border-color: ${color};">
                <h1 style="font-size:3rem; color:${color};">${Math.round(percentage)}%</h1>
                <h3>You scored ${result.score} out of ${result.total}</h3>
                <p>Results have been saved to your analytics.</p>
                <br>
                <a href="/" style="background:#3b82f6; padding:10px 20px; color:white; text-decoration:none; border-radius:5px;">🏠 Return Home</a>
            </div>
        `;
    }
});