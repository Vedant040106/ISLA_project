# 🎓 ISLA (Intelligent Student Learning Assistant)

> **A full-stack adaptive learning tutor powered by a Multi-Agent AI Architecture.**

ISLA is designed to solve the problem of static, one-size-fits-all education by providing a personalized, sentiment-aware, and infinitely scalable learning experience akin to a digital mentor.

---

## 📖 Table of Contents
- [The Problem](#-the-problem)
- [The Solution](#-the-solution)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Tech Stack](#-tech-stack)
- [Database Schema](#-database-schema)
- [Results](#-results)
- [Installation](#-installation)

---

## 🚩 The Problem
Traditional digital learning platforms suffer from critical limitations:
1.  **Static Content:** Students memorize question patterns rather than understanding concepts.
2.  **One-Size-Fits-All:** High performers get bored, while beginners get overwhelmed and disengage.
3.  **Lack of Emotional Intelligence:** Existing platforms cannot detect when a student is frustrated, losing confidence, or confused.
4.  **No Weak Topic Identification:** Scores are provided without actionable insights on where to improve.

## 💡 The Solution
ISLA introduces an **Adaptive Difficulty Engine** and **Emotion-Aware AI** to create a dynamic learning path.
* **Dynamic Content:** Uses Generative AI (**Google Gemini 2.0 Flash**) to create fresh, non-repetitive questions contextualized to the student's level.
* **Emotional Layer:** Uses NLP to detect sentiment (e.g., "I'm confused") and responds like a mentor—simplifying explanations or offering motivation.
* **Analytics:** A smart dashboard visualizes weak areas, XP progression, and study consistency.

---

## 🌟 Key Features

### 1. Infinite Content Generation
ISLA leverages **Google Gemini 2.0 Flash** to generate topic-specific MCQs and coding challenges (Python, Java, DSA, DBMS) in real-time. It never runs out of questions.

### 2. Real-Time Difficulty Adaptation
The **Adaptive Difficulty Engine** analyzes accuracy, response time, and streaks to automatically adjust the challenge level from **Beginner → Intermediate → Advanced**.

### 3. Sentiment-Aware Learning
The **Emotion Agent** detects user frustration or confusion via NLP. It adjusts the learning flow by providing hints, simplifying questions (ELI5 mode), or offering encouragement to prevent burnout.

### 4. Smart Analytics Dashboard
Powered by **Chart.js**, the dashboard visualizes:
* Weak Areas (Pie Charts)
* Difficulty Trends
* Study Consistency & Streaks
* XP Progression

---

## 🏗 System Architecture

ISLA utilizes a **Multi-Agent Architecture** where independent agents coordinate to handle specific tasks.

![System Architecture](static/images/generated-image.jpg)

### The Agent Squad:
1.  **Orchestrator:** The central brain that routes user input to the correct agent.
2.  **Quiz Agent ("The Creator"):** Generates unique questions dynamically using LLMs.
3.  **Evaluation Agent ("The Grader"):** Validates answers, provides detailed reasoning, and awards XP.
4.  **Adaptive Difficulty Engine:** Adjusts the challenge level based on performance metrics.
5.  **Emotion Agent:** Analyzes student sentiment using TextBlob/NLP.
6.  **Recommendation Agent:** Curates resources (YouTube, Flashcards) for weak topics.
7.  **Memory Agent:** Manages long-term data (Streaks, XP, History) in SQLite.

---

## 🛠 Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python, Flask |
| **AI Model** | Google Gemini 2.0 Flash |
| **Database** | SQLite |
| **Frontend** | HTML, CSS, JavaScript |
| **NLP** | TextBlob |
| **Visualization** | Chart.js |

---

## 🗄 Database Schema
The database uses a relational schema centered around the **User**. Key relationships include:
* **Quiz_History:** Tracks every attempt and connects to **Question_Attempt**.
* **Learning_Profile:** Stores difficulty preferences and weak topics.
* **Emotion_Log:** Records sentiment over time.
* **Flashcards:** Generated automatically from incorrect answers.

---

## 📊 Results
* **Improved Learning Speed:** Smoother transitions between difficulty levels led to faster comprehension.
* **Reduced Dropouts:** Emotional support kept low-confidence learners engaged.
* **Educational Sustainability:** The system requires no manual updates to question banks as content is generated on the fly.

---

## ⚙️ Installation

1.  **Clone the repository**
    ```bash
    git clone [https://github.com/yourusername/isla-project.git](https://github.com/yourusername/isla-project.git)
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
    * Open `agents/llm_service.py`
    * Paste your Google Gemini API Key in the `API_KEY` variable.

5.  **Run the Application**
    ```bash
    python app.py
    ```
    Visit `http://127.0.0.1:5000` in your browser.