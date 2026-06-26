# LeadSphere - Automated Lead Management & Email Tracking System

LeadSphere is a professional, full-stack lead management system that automatically captures client inquiries, uses AI (OpenAI API with a local rule-based keyword fallback) to categorize requirements, triggers email notifications, and tracks email open and link-click behaviors in real-time.

---

## Key Features

1. **Responsive Lead Capture**: A dynamic React form with inline and server-side validation, XSS prevention, and double-submit protection.
2. **AI Categorization**: Automatically reads client requirements to classify them into `AI Automation`, `Web Development`, `Business Software`, `Data Analytics`, or `General Inquiry`. Falls back to a local keyword matcher if OpenAI keys are absent.
3. **Email Automation & Tracking**: Dispatches styled confirmation emails asynchronously via Background Tasks. Employs:
   - A **1x1 transparent tracking pixel** to record email open receipts.
   - **Trackable links** to measure click-through rates.
4. **Local Testing Email Sandbox**: If SMTP credentials are not configured, the system writes outgoing emails to the `backend/sent_emails/` folder as `.html` files. Open these files in any browser to verify tracking pixel fires and click redirects.
5. **Real-time Analytics Control Center**: High-fidelity dashboard visualizing total leads, open rates, click-through rates, category distribution (Bar Chart), engagement funnels (Pie Chart), and daily volumes (Line Chart). Automatically polls updates in the background.

---

## Folder Structure

```text
Lead_Management/
├── backend/
│   ├── database/
│   │   ├── connection.py        # SQLAlchemy engine and SQLite session manager
│   ├── models/
│   │   ├── lead.py              # Lead database model
│   │   └── tracking.py          # Email tracking database model
│   ├── schemas/
│   │   ├── lead.py              # Pydantic validation for Lead inputs/outputs
│   │   ├── tracking.py          # Pydantic schemas for tracking metrics
│   │   └── dashboard.py         # Pydantic schema for analytics statistics
│   ├── routes/
│   │   ├── leads.py             # Route controller for POST/GET /api/leads
│   │   ├── tracking.py          # Route controller for tracking pixel & link clicks
│   │   └── dashboard.py         # Route controller for dashboard metrics (/api/stats)
│   ├── services/
│   │   ├── email_service.py     # HTML generator, SMTP delivery, and local HTML fallback
│   │   └── ai_service.py        # OpenAI API classifier + keyword fallback module
│   ├── utils/
│   │   └── security.py          # In-memory IP rate limiting and XSS sanitization
│   ├── main.py                  # FastAPI application setup and DB initialization
│   ├── .env                     # Local configuration parameters (git-ignored)
│   ├── .env.example             # Configuration variables blueprint
│   └── requirements.txt         # Backend Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── LeadForm.jsx     # Lead registration form component
│   │   │   ├── Dashboard.jsx    # Dashboard container and state manager
│   │   │   ├── StatsCards.jsx   # KPI cards rendering
│   │   │   ├── Charts.jsx       # ChartJS visualizations (Line, Bar, Pie)
│   │   │   ├── LeadTable.jsx    # Searchable list of captured leads
│   │   │   └── ActivityFeed.jsx # Interactive vertical timeline of events
│   │   ├── App.jsx              # Tab navigation routing
│   │   ├── index.css            # Tailwind directives and custom animations
│   │   └── main.jsx             # React mounting script
│   ├── index.html               # Main HTML entrypoint (includes Google Fonts link)
│   ├── tailwind.config.js       # Tailwind configuration file
│   └── package.json             # Frontend Node.js dependencies
│
└── README.md                    # System documentation
```

---

## Technologies Used

* **Frontend**: React (Vite), Tailwind CSS, Axios, Lucide Icons, Chart.js, React-ChartJS-2.
* **Backend**: FastAPI (Python), Uvicorn.
* **Database & ORM**: SQLite, SQLAlchemy.
* **Validation**: Pydantic v2.
* **AI Engine**: OpenAI API (`gpt-4o-mini`) + keyword-based regex classifier fallback.

---

## Setup & Local Running Instructions

### 1. Backend Setup

1. Navigate to the `backend/` folder:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment parameters in `.env` (copy of `.env.example`). Keep SMTP password and OpenAI credentials blank to use default fallback engines.
5. Launch the backend server:
   ```bash
   uvicorn main:app --reload
   ```
   The backend will initialize `lead_tracker.db` automatically and listen on `http://localhost:8000`.

### 2. Frontend Setup

1. Open a new terminal and navigate to the `frontend/` folder:
   ```bash
   cd frontend
   ```
2. Install npm packages:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   Open the browser at the provided address (typically `http://localhost:5173`).

---

## Environment Variables Configuration

Create a `.env` file inside the `backend/` folder:

```ini
# Server Configs
PORT=8000
BACKEND_URL=http://localhost:8000
FRONTEND_URL=http://localhost:5173

# Database configuration (Defaults to local SQLite)
DATABASE_URL=sqlite:///./lead_tracker.db

# SMTP Server Configurations (Omit credentials to enable Local HTML Emails sandbox)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=
SMTP_PASSWORD=
SMTP_FROM_EMAIL=noreply@example.com

# Redirection Configuration for email click tracker
REDIRECT_URL=https://example.com

# OpenAI API Key (Omit/leave empty to run local keyword categorization)
OPENAI_API_KEY=
```

---

## How the Tracking Works

1. **Email Open Tracker**:
   - Outgoing HTML emails contain an invisible tracking pixel:
     ```html
     <img src="http://localhost:8000/api/open/{tracking_token}" width="1" height="1">
     ```
   - When the recipient opens the email client, the browser requests the image.
   - The backend catches the request, updates the lead's email tracking status (`email_opened = True`, `opened_at = datetime.utcnow`), and returns a 1x1 transparent GIF buffer.
   
2. **Link Click Tracker**:
   - Outgoing HTML emails contain a tracked button link:
     ```html
     http://localhost:8000/api/click/{tracking_token}
     ```
   - Clicking this redirects the user through the API.
   - The backend records the click event (`link_clicked = True`, `clicked_at = datetime.utcnow`) and responds with an HTTP Redirect redirecting the browser to the configured `REDIRECT_URL` (e.g. `https://example.com`).

*Note: In order to prevent duplicate counts, only the first open and first click events are recorded. Subsequent requests will return the pixel or perform the redirection but will not update database timestamps.*

---

## Database Schemas

### `leads` Table
* `id` (INTEGER, Primary Key, Indexed)
* `full_name` (VARCHAR, Non-nullable)
* `email` (VARCHAR, Non-nullable, Indexed)
* `phone` (VARCHAR, Non-nullable)
* `company` (VARCHAR, Nullable)
* `requirement` (TEXT, Non-nullable)
* `category` (VARCHAR, Nullable) - classified requirement category
* `created_at` (DATETIME) - UTC timestamp of submission

### `email_tracking` Table
* `id` (INTEGER, Primary Key, Indexed)
* `lead_id` (INTEGER, Foreign Key referencing `leads.id`, cascades on delete)
* `email_sent` (BOOLEAN) - True if email was successfully dispatched/compiled
* `email_opened` (BOOLEAN) - True if open pixel loaded
* `opened_at` (DATETIME, Nullable) - timestamp of initial open
* `link_clicked` (BOOLEAN) - True if tracked link was clicked
* `clicked_at` (DATETIME, Nullable) - timestamp of initial click
* `tracking_token` (VARCHAR, Unique, Indexed) - secure token for URL query routing

---

## API Endpoints Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| **POST** | `/api/leads` | Sanitizes input, checks rate limiting/duplicates, categorizes lead, saves details, generates unique tracking token, and dispatches automated email background task. |
| **GET** | `/api/leads` | Returns list of all captured lead profiles, sorted by created date descending. |
| **GET** | `/api/dashboard` | Compiles real-time metrics, engagement rates, category distributions, recent leads, daily timeline arrays, and activity timelines. |
| **GET** | `/api/stats` | Alias of `/api/dashboard` returning equivalent metrics payloads. |
| **GET** | `/api/open/{token}` | Registers open receipt (pixel tracking payload). |
| **GET** | `/api/click/{token}`| Registers link clicked and returns 307 Redirect to target website. |

---

## AI Categorization Logic

When a lead is submitted, the backend analyzes the `requirement` parameter:
* **With OpenAI Key**: The system calls `gpt-4o-mini` with a prompt instructing it to respond with exactly one category.
* **Without OpenAI Key**: The system passes the requirement to a fallback classifier matching target tokens:
  - `ai`, `bot`, `chatbot`, `automation` $\rightarrow$ **AI Automation**
  - `dashboard`, `analytics`, `data`, `report` $\rightarrow$ **Data Analytics**
  - `website`, `web`, `site`, `ecommerce` $\rightarrow$ **Web Development**
  - `crm`, `erp`, `saas`, `software`, `billing` $\rightarrow$ **Business Software**
  - Default $\rightarrow$ **General Inquiry**

---

## Future Improvements

1. **User Authentication**: Implement JWT token authentication to secure dashboard endpoints.
2. **Custom Templates**: Implement a visual editor for email design and personalized auto-responders.
3. **Advanced Analytics**: Track device user-agents, IP geo-location, and average email reading time.

---

## Production Deployment Guide

To deploy LeadSphere live to production, push this project to a **GitHub repository** and connect it to cloud platforms:

### 1. Production Database (PostgreSQL)
Cloud hosting platforms have *ephemeral disks* (wiped during restarts/re-deployments), so SQLite database files will be reset.
* Provision a **PostgreSQL** database (e.g., Render Database, Railway Postgres, or Neon DB).
* Copy the external Database connection string (e.g., `postgresql://username:password@hostname/dbname`).

### 2. Deploy the Backend (FastAPI on Render or Railway)
* Create a **Web Service** on Render or Railway and link it to your GitHub repository.
* **Root Directory**: `backend` (or leave blank if deploying the whole repository and adjust build paths).
* **Build Command**: `pip install -r backend/requirements.txt`
* **Start Command**: `python -m uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
* Set these **Environment Variables** in your hosting control panel:
  * `DATABASE_URL`: Your PostgreSQL connection string.
  * `BACKEND_URL`: Your live backend API URL (e.g. `https://leadsphere-api.onrender.com`).
  * `FRONTEND_URL`: Your live frontend dashboard URL (e.g. `https://leadsphere.vercel.app`).
  * `SMTP_HOST`: `smtp.gmail.com` (or your mail server).
  * `SMTP_PORT`: `587`
  * `SMTP_USERNAME`: your-email@gmail.com
  * `SMTP_PASSWORD`: your-google-app-password
  * `SMTP_FROM_EMAIL`: your-email@gmail.com
  * `OPENAI_API_KEY`: (Optional) OpenAI API Key.

### 3. Deploy the Frontend (React on Vercel, Netlify, or Render Static)
* Create a **Static Site** on Vercel, Netlify, or Render and link it to your GitHub repository.
* **Root Directory**: `frontend`
* **Build Command**: `npm run build`
* **Output Directory**: `dist`
* Set this **Environment Variable** in the static site configuration panel:
  * `VITE_API_URL`: Your live backend API URL (e.g. `https://leadsphere-api.onrender.com`).

