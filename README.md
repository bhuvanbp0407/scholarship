# 🎓 ScholarFind — Modern Scholarship Finder Assistant

> Discover scholarships matched to your education, category, age, and eligibility criteria — all in one place.

**ScholarFind** is a modern, responsive, full-stack web application designed to help students discover and apply for financial aid grants they are strictly or conditionally eligible for. Built with a **Python Flask** backend and a sleek, startup-grade frontend UI.

---

## 🌟 Key Features

### 1. ⚡ Smart Eligibility & Matching Algorithm
- **Weighted Scoring Model (0–100%)**:
  - Education Level Match: **+25 points**
  - Category Match: **+20 points**
  - Family Income Match: **+20 points**
  - Academic Performance (% / CGPA): **+15 points**
  - Age Eligibility: **+10 points**
  - State/Domicile Match: **+10 points**
- **Strict Exclusions & Qualifiers**: Enforces gender-specific (e.g. Women in STEM), disability-specific (Divyangjan), and minority quotas.
- **"Eligible Because" Breakdown**: Clear bullet points explaining why each scholarship was recommended.
- **AI-Style Recommendation Engine**: Curates top 3 high-affinity recommendations with customized rationale.
- **Relaxed Matching Fallback**: If strict criteria yields no exact match, intelligently suggests near matches with guidance on how to qualify.

### 2. 📝 Interactive 3-Step Finder Wizard
- **Step 1 — Personal Details**: Name, Age, Gender, Email, State, City (Phone number is private and never exposed).
- **Step 2 — Academic Details**: Level (10th, 12th, Diploma, UG, PG, PhD), Stream, Year, Percentage/CGPA, Institution Type.
- **Step 3 — Eligibility Criteria**: Category (General, OBC, SC, ST, EWS), Annual Family Income brackets, Disability, Minority status, and Accuracy Declaration.
- **Animated Loading Scanner**: Progressively validates education, category, income, and academic requirements with interactive visual checks.

### 3. 🎯 Discovery & Filter Experience
- **Live Keyword Search**: Instant searching across scholarship titles, providers, and descriptions.
- **Dynamic Filters**: By Category, Education Level, Stream, State, Gender, and Deadline Urgency.
- **Sorting Options**: Best Match Score, Highest Amount, Nearest Deadline, Minimum Percentage.

### 4. 🏆 Hackathon-Winning Standout Features
- **Side-by-Side Comparison Tool**: Compare 2 to 4 scholarships across financial aid amount, deadlines, income ceilings, minimum marks, and required documents.
- **Application Deadlines Tracker**: Visual status board grouping schemes by urgency:
  - 🔴 **Closing Soon** (Next 7 Days)
  - 🟡 **Closing This Month** (Next 30 Days)
  - 🟢 **Plenty of Time** (Open Opportunities)
- **Student Dashboard**: Track bookmarked scholarships, manage live application statuses (*Applied, In Review, Shortlisted, Awarded*), and view profile summary.
- **Print / PDF Report Generator**: One-click print-ready export of your personalized scholarship match report.
- **Comprehensive Dataset**: 26 realistic, verified Indian and international scholarships (NSP Central Sector, AICTE Pragati, Reliance Foundation, Tata Trusts, HDFC Parivartan, Adobe Women in Tech, INSPIRE SHE, Google APAC, LIC Golden Jubilee, etc.).

---

## 🏗️ Architecture & Project Structure

```text
scholarship-finder/
├── app.py                      # Flask application server & REST routes
├── requirements.txt            # Python dependencies
├── scholarships.db             # SQLite database for bookmarks & application tracking
│
├── engine/
│   ├── __init__.py
│   └── matcher.py             # Weighted scoring & recommendation engine
│
├── data/
│   └── scholarships.json      # Structured dataset of 26 realistic scholarships
│
├── templates/
│   └── index.html             # Single-page application UI with multi-view layout
│
├── static/
│   ├── css/
│   │   └── style.css          # Glassmorphism, animations, print-ready CSS
│   └── js/
│       ├── api.js             # REST API client layer
│       ├── components.js      # Card renderers, modal templates, compare matrix
│       └── app.js             # State manager, form wizard, filters, toast notifications
│
├── tests/
│   └── test_backend.py        # 12 automated unit and integration tests
│
└── README.md                  # Project overview and run guide
```

---

## 🚀 Getting Started Locally

### 1. Prerequisites
- Python 3.8+ installed on your system.

### 2. Run the Application
Navigate to the project folder and start the Flask server:

```bash
cd scholarship-finder
python app.py
```

Open your browser at:
```text
http://127.0.0.1:5000
```

### 3. Run Automated Tests
```bash
python -m unittest tests/test_backend.py
```

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/stats` | Platform statistics (aid corpus, students, count) |
| `GET` | `/api/scholarships` | Search & filter all scholarships |
| `GET` | `/api/scholarships/<id>` | Full scholarship details & document checklist |
| `POST` | `/api/match-scholarships` | Evaluates student profile & returns weighted matches |
| `GET` | `/api/deadlines` | Returns schemes grouped by deadline urgency |
| `POST` | `/api/compare` | Compares 2–4 scholarships side-by-side |
| `GET` / `POST` | `/api/saved-scholarships` | Retrieve or toggle saved bookmarks |
| `GET` / `POST` | `/api/applied-scholarships` | Track application status in student dashboard |

---

## 🔒 Data Privacy & Integrity
- Phone numbers and personal contact information are strictly kept private in the client session and are **never** displayed publicly on cards or shared.
- Validations are executed on both client and server layers.
- Direct links lead to verified official government or corporate foundation portals.
