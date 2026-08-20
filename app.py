"""
Scholarship Finder Assistant - Flask Application Server
Provides RESTful APIs and UI rendering for scholarship discovery,
eligibility scoring, comparisons, deadline tracking, multi-account management,
and student dashboards.
"""

import os
import json
import sqlite3
import uuid
from datetime import datetime, date
from flask import Flask, request, jsonify, render_template

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "scholarships.json")
DB_FILE = os.path.join(BASE_DIR, "scholarships.db")

app = Flask(__name__, static_folder="static", template_folder="templates")

def load_scholarships_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS user_profiles (
            user_id TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL,
            gender TEXT DEFAULT 'All',
            age INTEGER DEFAULT 19,
            education_level TEXT DEFAULT 'Undergraduate',
            course TEXT DEFAULT 'Engineering',
            current_year TEXT DEFAULT '1st Year',
            percentage REAL DEFAULT 80.0,
            institution_type TEXT DEFAULT 'Government',
            category TEXT DEFAULT 'General',
            family_income TEXT DEFAULT '₹1–2.5 Lakh',
            disability TEXT DEFAULT 'No',
            minority TEXT DEFAULT 'No',
            state TEXT DEFAULT '',
            city TEXT DEFAULT '',
            is_guest BOOLEAN DEFAULT 0,
            avatar_color TEXT DEFAULT '#4f46e5',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS saved_scholarships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_session TEXT NOT NULL,
            scholarship_id TEXT NOT NULL,
            saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_session, scholarship_id)
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS applied_scholarships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_session TEXT NOT NULL,
            scholarship_id TEXT NOT NULL,
            status TEXT DEFAULT 'Applied',
            application_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            notes TEXT,
            UNIQUE(user_session, scholarship_id)
        )
    ''')
    
    conn.commit()
    conn.close()

init_db()

@app.route("/")
def index():
    """Render main landing & application page."""
    return render_template("index.html")

# ================= USER / MULTI-ACCOUNT APIS =================

@app.route("/api/users", methods=["GET", "POST"])
def manage_users():
    """List all accounts or create a new student account."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    if request.method == "POST":
        data = request.get_json() or {}
        full_name = data.get("full_name", "").strip()
        email = data.get("email", "").strip()
        
        if not full_name:
            conn.close()
            return jsonify({"status": "error", "message": "Full name is required to create a profile"}), 400
            
        user_id = data.get("user_id") or f"usr_{uuid.uuid4().hex[:8]}"
        is_guest = 1 if data.get("is_guest") else 0
        
        avatar_colors = ["#4f46e5", "#059669", "#d97706", "#dc2626", "#7c3aed", "#0891b2"]
        import random
        avatar_color = data.get("avatar_color") or random.choice(avatar_colors)
        
        c.execute('''
            INSERT INTO user_profiles (
                user_id, full_name, email, gender, age, education_level, course,
                current_year, percentage, institution_type, category, family_income,
                disability, minority, state, city, is_guest, avatar_color
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                full_name = excluded.full_name,
                email = excluded.email,
                gender = excluded.gender,
                age = excluded.age,
                education_level = excluded.education_level,
                course = excluded.course,
                current_year = excluded.current_year,
                percentage = excluded.percentage,
                institution_type = excluded.institution_type,
                category = excluded.category,
                family_income = excluded.family_income,
                disability = excluded.disability,
                minority = excluded.minority,
                state = excluded.state,
                city = excluded.city,
                is_guest = excluded.is_guest
        ''', (
            user_id,
            full_name,
            email,
            data.get("gender", "All"),
            int(data.get("age", 19)) if str(data.get("age", "")).isdigit() else 19,
            data.get("education_level", "Undergraduate"),
            data.get("course", "Engineering"),
            data.get("current_year", "1st Year"),
            float(data.get("percentage", 80.0)) if str(data.get("percentage", "")).replace(".", "").isdigit() else 80.0,
            data.get("institution_type", "Government"),
            data.get("category", "General"),
            data.get("family_income", "₹1–2.5 Lakh"),
            data.get("disability", "No"),
            data.get("minority", "No"),
            data.get("state", ""),
            data.get("city", ""),
            is_guest,
            avatar_color
        ))
        conn.commit()
        
        c.execute("SELECT * FROM user_profiles WHERE user_id = ?", (user_id,))
        created_user = dict(c.fetchone())
        conn.close()
        
        return jsonify({
            "status": "success",
            "message": "Account profile created successfully",
            "user": created_user
        }), 201

    c.execute("SELECT * FROM user_profiles ORDER BY created_at DESC")
    rows = c.fetchall()
    users = [dict(r) for r in rows]
    conn.close()
    
    return jsonify({
        "status": "success",
        "total_accounts": len(users),
        "users": users
    })

@app.route("/api/users/<user_id>", methods=["GET", "PUT", "DELETE"])
def user_detail(user_id):
    """Retrieve, update, or delete a single student profile."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    if request.method == "DELETE":
        c.execute("DELETE FROM user_profiles WHERE user_id = ?", (user_id,))
        c.execute("DELETE FROM saved_scholarships WHERE user_session = ?", (user_id,))
        c.execute("DELETE FROM applied_scholarships WHERE user_session = ?", (user_id,))
        conn.commit()
        conn.close()
        return jsonify({"status": "success", "message": "Account removed successfully"})
        
    c.execute("SELECT * FROM user_profiles WHERE user_id = ?", (user_id,))
    row = c.fetchone()
    
    if not row:
        conn.close()
        return jsonify({"status": "error", "message": "User profile not found"}), 404
        
    user_data = dict(row)
    
    c.execute("SELECT COUNT(*) FROM saved_scholarships WHERE user_session = ?", (user_id,))
    saved_count = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM applied_scholarships WHERE user_session = ?", (user_id,))
    applied_count = c.fetchone()[0]
    
    conn.close()
    
    user_data["saved_count"] = saved_count
    user_data["applied_count"] = applied_count
    
    return jsonify({
        "status": "success",
        "user": user_data
    })

# ================= PLATFORM & SCHOLARSHIP APIS =================

@app.route("/api/stats", methods=["GET"])
def get_stats():
    """Return platform statistics for the hero and counter sections."""
    scholarships = load_scholarships_data()
    
    from engine.matcher import calculate_deadline_urgency
    closing_soon_count = 0
    ref_date = date(2026, 8, 20)
    for s in scholarships:
        u = calculate_deadline_urgency(s.get("deadline", "2026-12-31"), ref_date)
        if u["urgency_level"] in ["closing_soon", "closing_month"]:
            closing_soon_count += 1

    return jsonify({
        "status": "success",
        "total_scholarships": len(scholarships),
        "government_portals": ["NSP", "SSP", "MahaDBT", "AICTE", "DST", "SVMCM", "MYSY"],
        "total_portals_count": "15+ Central & State Portals",
        "students_supported": "10,000+",
        "success_rate": "98%",
        "active_deadlines": closing_soon_count,
        "categories_covered": ["General", "OBC", "SC", "ST", "EWS", "Women in STEM", "Divyangjan", "Minorities"]
    })

@app.route("/api/scholarships", methods=["GET"])
def get_scholarships():
    """Get all scholarships with optional filtering, search, and sorting."""
    from engine.matcher import calculate_deadline_urgency
    scholarships = load_scholarships_data()
    ref_date = date(2026, 8, 20)
    
    search_query = request.args.get("q", "").strip().lower()
    education = request.args.get("education", "").strip()
    category = request.args.get("category", "").strip()
    state = request.args.get("state", "").strip()
    gender = request.args.get("gender", "").strip()
    course = request.args.get("course", "").strip()
    portal = request.args.get("portal", "").strip()
    urgency = request.args.get("urgency", "").strip()
    min_amount = request.args.get("min_amount", type=float)
    sort_by = request.args.get("sort_by", "featured")
    
    filtered = []
    for s in scholarships:
        s_with_urgency = {
            **s,
            "urgency": calculate_deadline_urgency(s.get("deadline", "2026-12-31"), ref_date)
        }
        
        if search_query:
            text_corpus = f"{s.get('name', '')} {s.get('provider', '')} {s.get('portal_type', '')} {s.get('description', '')} {' '.join(s.get('tags', []))}".lower()
            if search_query not in text_corpus:
                continue
                
        if portal and portal != "All":
            s_portal = s.get("portal_type", "")
            if portal.lower() not in s_portal.lower() and not any(portal.lower() in t.lower() for t in s.get("tags", [])):
                continue

        if education and education != "All":
            s_edus = [e.lower() for e in s.get("education_levels", ["All"])]
            if "all" not in s_edus and not any(education.lower() in e or e in education.lower() for e in s_edus):
                continue
                
        if category and category != "All":
            s_cats = s.get("categories", ["All"])
            if "All" not in s_cats and category not in s_cats:
                continue
                
        if gender and gender != "All":
            s_gender = s.get("gender", "All")
            if s_gender != "All" and s_gender.lower() != gender.lower():
                continue
                
        if course and course != "All":
            s_courses = [c.lower() for c in s.get("courses", ["All"])]
            if "all" not in s_courses and not any(course.lower() in c or c in course.lower() for c in s_courses):
                continue

        if state and state != "All":
            s_states = s.get("states", ["All"])
            if "All" not in s_states and state not in s_states:
                continue
                
        if min_amount and s.get("amount", 0) < min_amount:
            continue
            
        if urgency and urgency != "All":
            if s_with_urgency["urgency"]["urgency_level"] != urgency:
                continue
                
        filtered.append(s_with_urgency)

    if sort_by == "amount_high":
        filtered.sort(key=lambda x: x.get("amount", 0), reverse=True)
    elif sort_by == "amount_low":
        filtered.sort(key=lambda x: x.get("amount", 0))
    elif sort_by == "deadline":
        filtered.sort(key=lambda x: x["urgency"]["days_left"])
    elif sort_by == "min_percentage":
        filtered.sort(key=lambda x: x.get("min_percentage", 0))
    else:
        filtered.sort(key=lambda x: (x.get("is_featured", False), x.get("amount", 0)), reverse=True)

    return jsonify({
        "status": "success",
        "total": len(filtered),
        "scholarships": filtered
    })

@app.route("/api/scholarships/<scholarship_id>", methods=["GET"])
def get_scholarship_detail(scholarship_id):
    """Get single scholarship full details."""
    from engine.matcher import calculate_deadline_urgency
    scholarships = load_scholarships_data()
    scholarship = next((s for s in scholarships if s["id"] == scholarship_id), None)
    
    if not scholarship:
        return jsonify({"status": "error", "message": "Scholarship not found"}), 404
        
    ref_date = date(2026, 8, 20)
    scholarship["urgency"] = calculate_deadline_urgency(scholarship.get("deadline", "2026-12-31"), ref_date)
    
    return jsonify({
        "status": "success",
        "scholarship": scholarship
    })

@app.route("/api/match-scholarships", methods=["POST"])
def match_scholarships():
    """
    Receives student profile data, performs eligibility scoring,
    and returns matched scholarships, score breakdowns, and top recommendations.
    """
    from engine.matcher import match_all_scholarships
    data = request.get_json() or {}
    
    full_name = data.get("full_name", "").strip()
    if not full_name:
        return jsonify({"status": "error", "message": "Full Name is required"}), 400

    scholarships = load_scholarships_data()
    result = match_all_scholarships(data, scholarships)
    
    return jsonify({
        "status": "success",
        "data": result
    })

@app.route("/api/deadlines", methods=["GET"])
def get_deadlines():
    """Return scholarships grouped by deadline urgency."""
    from engine.matcher import calculate_deadline_urgency
    scholarships = load_scholarships_data()
    ref_date = date(2026, 8, 20)
    
    closing_soon = []
    closing_month = []
    plenty_time = []
    
    for s in scholarships:
        u = calculate_deadline_urgency(s.get("deadline", "2026-12-31"), ref_date)
        item = {**s, "urgency": u}
        
        if u["urgency_level"] == "closing_soon":
            closing_soon.append(item)
        elif u["urgency_level"] == "closing_month":
            closing_month.append(item)
        else:
            plenty_time.append(item)
            
    closing_soon.sort(key=lambda x: x["urgency"]["days_left"])
    closing_month.sort(key=lambda x: x["urgency"]["days_left"])
    plenty_time.sort(key=lambda x: x["urgency"]["days_left"])
    
    return jsonify({
        "status": "success",
        "deadlines": {
            "closing_soon": closing_soon,
            "closing_month": closing_month,
            "plenty_time": plenty_time
        },
        "counts": {
            "closing_soon": len(closing_soon),
            "closing_month": len(closing_month),
            "plenty_time": len(plenty_time),
            "total": len(scholarships)
        }
    })

@app.route("/api/compare", methods=["POST"])
def compare_scholarships():
    """Compare 2 to 4 scholarships side-by-side."""
    from engine.matcher import calculate_deadline_urgency
    data = request.get_json() or {}
    ids = data.get("scholarship_ids", [])
    
    if not isinstance(ids, list) or len(ids) < 2 or len(ids) > 4:
        return jsonify({"status": "error", "message": "Please select 2 to 4 scholarships to compare"}), 400
        
    scholarships = load_scholarships_data()
    selected = [s for s in scholarships if s["id"] in ids]
    
    ref_date = date(2026, 8, 20)
    for s in selected:
        s["urgency"] = calculate_deadline_urgency(s.get("deadline", "2026-12-31"), ref_date)
        
    return jsonify({
        "status": "success",
        "scholarships": selected
    })

@app.route("/api/saved-scholarships", methods=["GET", "POST"])
def manage_saved():
    """Get or save bookmarked scholarships scoped by user session/account."""
    from engine.matcher import calculate_deadline_urgency
    user_session = request.headers.get("X-Session-ID") or request.args.get("session_id", "default_guest")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    if request.method == "POST":
        data = request.get_json() or {}
        scholarship_id = data.get("scholarship_id")
        if not scholarship_id:
            conn.close()
            return jsonify({"status": "error", "message": "scholarship_id is required"}), 400
            
        try:
            c.execute("INSERT INTO saved_scholarships (user_session, scholarship_id) VALUES (?, ?)", (user_session, scholarship_id))
            conn.commit()
            action = "saved"
        except sqlite3.IntegrityError:
            c.execute("DELETE FROM saved_scholarships WHERE user_session = ? AND scholarship_id = ?", (user_session, scholarship_id))
            conn.commit()
            action = "removed"
            
        conn.close()
        return jsonify({"status": "success", "action": action, "scholarship_id": scholarship_id})
        
    c.execute("SELECT scholarship_id, saved_at FROM saved_scholarships WHERE user_session = ?", (user_session,))
    saved_rows = c.fetchall()
    conn.close()
    
    saved_ids = [r[0] for r in saved_rows]
    all_scholarships = load_scholarships_data()
    ref_date = date(2026, 8, 20)
    
    saved_scholarships = []
    for s in all_scholarships:
        if s["id"] in saved_ids:
            s_item = {**s, "urgency": calculate_deadline_urgency(s.get("deadline", "2026-12-31"), ref_date)}
            saved_scholarships.append(s_item)
            
    return jsonify({
        "status": "success",
        "saved_ids": saved_ids,
        "scholarships": saved_scholarships
    })

@app.route("/api/applied-scholarships", methods=["GET", "POST"])
def manage_applied():
    """Track and manage applications scoped by user session/account."""
    user_session = request.headers.get("X-Session-ID") or request.args.get("session_id", "default_guest")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    if request.method == "POST":
        data = request.get_json() or {}
        scholarship_id = data.get("scholarship_id")
        status = data.get("status", "Applied")
        notes = data.get("notes", "")
        
        if not scholarship_id:
            conn.close()
            return jsonify({"status": "error", "message": "scholarship_id is required"}), 400
            
        c.execute('''
            INSERT INTO applied_scholarships (user_session, scholarship_id, status, notes)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_session, scholarship_id) DO UPDATE SET
            status = excluded.status,
            notes = excluded.notes
        ''', (user_session, scholarship_id, status, notes))
        conn.commit()
        conn.close()
        return jsonify({"status": "success", "message": "Application status recorded", "status_value": status})
        
    c.execute("SELECT scholarship_id, status, application_date, notes FROM applied_scholarships WHERE user_session = ?", (user_session,))
    rows = c.fetchall()
    conn.close()
    
    all_scholarships = {s["id"]: s for s in load_scholarships_data()}
    applied_list = []
    for r in rows:
        sch_id, status_val, app_date, notes_val = r
        sch = all_scholarships.get(sch_id, {})
        applied_list.append({
            "scholarship_id": sch_id,
            "scholarship_name": sch.get("name", "Unknown Scholarship"),
            "provider": sch.get("provider", "Unknown Provider"),
            "amount_display": sch.get("amount_display", ""),
            "status": status_val,
            "application_date": app_date,
            "notes": notes_val,
            "application_url": sch.get("application_url", "#")
        })
        
    return jsonify({
        "status": "success",
        "applied_scholarships": applied_list
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting Scholarship Finder Assistant on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=True)
