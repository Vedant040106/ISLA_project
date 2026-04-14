# 🎓 ISLA (Intelligent Student Learning Assistant)

> **A full-stack adaptive learning tutor powered by a Resilient Multi-Agent AI Architecture.**

ISLA is designed to solve the problem of static, one-size-fits-all education by providing a personalized, sentiment-aware, and infinitely scalable learning experience akin to a digital mentor. 

---

## 📖 Table of Contents
- [The Problem](#-the-problem)
- [The Solution](#-the-solution)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Tech Stack](#-tech-stack)
- [Results](#-results)
- [Installation](#-installation)

---

## 🚩 The Problem
Traditional digital learning platforms suffer from critical limitations:
1.  **Static Content:** Students memorize question patterns rather than understanding concepts.
2.  **Rigid Evaluation:** Platforms rely on simple Multiple-Choice testing, neglecting deep conceptual understanding.
3.  **Lack of Emotional Intelligence:** Existing platforms cannot detect when a student is frustrated, losing confidence, or confused.
4.  **No Resilience:** Cloud-dependent AI applications crash entirely when API quotas are hit.

## 💡 The Solution
ISLA introduces an **Adaptive Difficulty Engine** and **Emotion-Aware AI** to create a dynamic learning path.
* **Dynamic Content:** Uses Generative AI (**Google Gemini 2.0 Flash**) to create fresh, open-ended questions contextualized to the student's level.
* **Emotional Layer:** Uses local NLP to perform lightweight, 0-latency live-typing sentiment detection to track student frustration.
* **Resilience:** Features an **Auto-Offline Simulator** that intercepts Google API crashes (400, 429) and seamlessly continues providing high-quality offline mocks without crashing the UI.

---

## 🌟 Key Features

### 1. Open-Ended Interactive Quizzes
Instead of rigid ABC buttons, ISLA features custom "Open-Ended" questions. Students type their conceptual answers naturally, and the **Evaluation Agent** utilizes the LLM to contextually evaluate and grade typo-tolerant responses.

### 2. Auto-Offline API Resilience
API limits shouldn't break the application. ISLA includes a bulletproof **Offline Mock Emulator**. If the Google API key expires or hits a rate limit, the backend silently transitions to a highly-realistic local cache, allowing developers to present and test the UI without errors.

### 3. Live Sentiment-Aware Learning
The **Emotion Agent** acts as an ambient observer. As the student types their draft answer natively in the input bar, local NLP (`TextBlob`) debounces the text and updates the glowing "Mood Indicator" (Focused, Frustrated, Confident) in the sidebar—costing zero API credits.

### 4. Detailed Exam Evaluation Mode
The Mock Exam `/exam` mode allows students to test multiple topics. Upon submission, it renders a gorgeous, detailed **Evaluation Report** breaking down their exact correct and incorrect answers line by line.

### 5. Smart Analytics Dashboard
Powered by **Chart.js**, the `/dashboard` visualizes:
* Weak Areas (Premium Themed Doughnut Charts)
* Top Level Metrics (Current Level, XP Earned, Streaks)
* Study Consistency & Activity Tracking

---

## 🏗 System Architecture

ISLA utilizes a **Multi-Agent Architecture** where independent agents coordinate to handle specific tasks.

![System Architecture](static/images/generated-image.jpg)

### The Agent Squad:
1.  **Orchestrator:** The central brain that routes user input to the correct agent.
2.  **Quiz Agent ("The Creator"):** Generates unique questions dynamically using LLMs.
3.  **Evaluation Agent ("The Grader"):** Validates contextual answers, provides detailed reasoning, and awards XP.
4.  **Emotion Agent:** Analyzes student sentiment instantly using TextBlob.
5.  **Recommendation Agent:** Curates resources (YouTube) for failing topics.
6.  **Memory Agent:** Manages long-term data (Streaks, XP, History) in SQLite.

---

## 🛠 Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python, Flask, python-dotenv |
| **AI Model** | Google Gemini (genai / flash-lite-latest) |
| **Database** | SQLite |
| **Frontend** | HTML, Vanilla CSS, Vanilla JS |
| **NLP** | TextBlob |
| **Visualization** | Chart.js |

---

## ⚙️ Installation

1.  **Clone the repository**
    ```bash
    git clone https://github.com/yourusername/isla-project.git
    cd isla-project
    ```

2.  **Create Virtual Environment**
    ```bash
    python -m venv venv
    # Windows:
    venv\Scripts\activate
    # Mac/Linux:
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure API Key**
    Create a `.env` file in the root directory and add your Google Studio Gemini API Key:
    ```env
    GEMINI_API_KEY=AIzaSy...yourkeyhere...
    ```

5.  **Initialize the Environment**
    If running for the first time, ensure `TextBlob` corporas are downloaded:
    ```bash
    python -m textblob.download_corpora
    ```

6.  **Run the Application**
    ```bash
    python app.py
    ```
    Visit `http://127.0.0.1:5000` in your web browser.