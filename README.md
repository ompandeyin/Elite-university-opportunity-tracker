# 🎓 Elite University Opportunity Tracker

A FastAPI-based academic data tracker that extracts and displays structured information from elite universities including fees, admissions, deadlines, programs, financial aid, and overview content.

---

## 🚀 Tech Stack

- **FastAPI** – Backend API framework
- **SQLite** – Lightweight database
- **Jinja2** – Template rendering
- **TailwindCSS** – UI styling
- **httpx + BeautifulSoup** – Web scraping
- **AsyncIO** – Asynchronous execution
- **Tenacity** – Retry handling

---

## 📌 Features

- Live scraping with retry mechanism
- Polite async rate limiting
- Hash-based duplicate prevention
- Clean dashboard UI
- University-specific data viewer
- Manual scrape trigger
- JSON API endpoint
- Fallback demo mode if scraping fails

---

## 🖥️ Project Structure

```
elite-university-opportunity-tracker/
│
├── app/
│   ├── main.py
│   ├── scraper.py
│   ├── db.py
│   ├── settings.py
│   ├── sources.py
│   └── templates/
│       ├── base.html
│       ├── dashboard.html
│       ├── university.html
│       └── run.html
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

## ⚙️ How to Run Locally

### 1️⃣ Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/elite-university-opportunity-tracker.git
cd elite-university-opportunity-tracker
```

### 2️⃣ Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Run Server

```bash
uvicorn app.main:app --reload
```

### 5️⃣ Open in Browser

```
http://127.0.0.1:8000
```

---

## 📡 API Endpoint

```
GET /api/latest
```

Returns the latest extracted records in JSON format.

---

## 🧠 How It Works

1. Fetches official university pages asynchronously  
2. Applies retry logic with exponential backoff  
3. Extracts structured data heuristically  
4. Stores data in SQLite database  
5. Displays results in a clean UI dashboard  

---

## ⚠️ Disclaimer

This project is an academic prototype built for educational purposes.  
Extracted data should always be verified from official university websites.


---

## 👨‍💻 Developer

## 👨‍🎓 Author
**Om Pandey**  
Computer Science Student  
Lovely Professional University, Punjab