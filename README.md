# Tutoring & Session Manager

A full-stack desktop web application built with **Python**, **Streamlit**, **SQLite**, and **FPDF2** to manage student rosters, log tutoring sessions, track unpaid balances, and generate itemized monthly PDF invoices.

## Features
- **Session Logging:** Record tutoring dates, lesson durations, hourly rates, and session notes per student.
- **Student Roster Management:** Add new students, view active rosters, and remove inactive students with cascading database cleanup.
- **Automated PDF Invoicing:** Preview unpaid monthly totals, generate itemized PDF invoices, download directly from the browser, and mark billing periods as paid.
- **Destructive-Action Safeguards:** Confirmation checkboxes and disabled-button locks prevent accidental deletion of monthly logs or student profiles.

## Project Architecture
- `UI.py` — Multi-tab Streamlit dashboard and state management (`st.session_state`).
- `database.py` — SQLite relational schema (`Students` and `Lessons` with foreign key constraints) and parameterized CRUD operations.
- `invoice.py` — Automated PDF invoice layout and calculation engine using `fpdf2`.

## Local Setup & Usage
1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/tutoring-manager.git](https://github.com/akshaysamudrala6/tutoring_manager.git)
   cd tutoring-manager
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Initialize the SQLite database:**
   ```bash
   python database.py
   ```
4. **Launch the application:**
   ```bash
   streamlit run UI.py
   ```