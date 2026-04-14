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
        
        let html = `
            <div class="question-box" style="text-align:center; border-left: 5px solid ${color};">
                <h1 style="font-size:4rem; color:${color}; margin-top: 10px; margin-bottom: 5px;">${Math.round(percentage)}%</h1>
                <h3 style="margin-top: 0; margin-bottom: 15px;">You scored ${result.score} out of ${result.total}</h3>
                <p style="color: #a0a0a0; margin-bottom: 25px;">Results have been saved to your analytics.</p>
                
                <a href="/" style="background:#bb86fc; padding:12px 30px; color:#121212; font-weight:bold; text-decoration:none; border-radius:30px; display:inline-block; transition:transform 0.2s; box-shadow: 0 4px 10px rgba(187, 134, 252, 0.3);">🏠 Return Home</a>
            </div>
            
            <h3 style="margin-top: 40px; margin-bottom: 20px; border-bottom: 1px solid #333; padding-bottom: 10px;">Exam Evaluation Breakdown</h3>
        `;
        
        // Render detailed feedback for every question
        if (result.details) {
            result.details.forEach((d, i) => {
                let boxColor = d.is_correct ? "#03dac6" : "#cf6679";
                let icon = d.is_correct ? "✅" : "❌";
                
                html += `
                <div class="question-box" style="border-left: 5px solid ${boxColor}; margin-bottom: 15px; background: rgba(30, 30, 30, 0.9);">
                    <p style="margin-bottom:12px; font-size:1.05rem;"><strong>Q${i + 1}:</strong> ${d.question}</p>
                    <p style="margin-bottom:6px;">${icon} <span style="color:#a0a0a0;">Your Answer:</span> <strong>${d.user}</strong></p>
                    ${!d.is_correct ? `<p>🎯 <span style="color:#a0a0a0;">Correct Answer:</span> <strong style="color:#03dac6;">${d.correct}</strong></p>` : ""}
                </div>`;
            });
        }

        container.innerHTML = html;
    }
});