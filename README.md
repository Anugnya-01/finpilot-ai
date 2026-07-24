# 💰 Financial Goal Planner

An AI-powered financial goal planning app built with **Streamlit**, **Supabase**, and the **Groq API**. Users can set financial goals, get instant SIP/inflation/emergency-fund calculations, view interactive charts, receive AI-generated advice, and track saved plans over time.

---

## ✨ Features

- Email/password authentication (Supabase Auth) with Row Level Security so each user only sees their own data
- Goal calculator: required monthly SIP, inflation-adjusted goal, emergency fund, savings rate, goal achievement probability, and a 0–100 financial health score
- Interactive Plotly charts: SIP growth, inflation comparison, income allocation, return-scenario comparison, and a goal-progress gauge
- AI financial advisor powered by Groq (Llama 3.3) — realistic, actionable advice under 250 words
- Goal History with search, sort, view, and delete
- Editable saved plans
- Profile page with password change

---

## 🧱 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Auth | Supabase Auth |
| Database | Supabase PostgreSQL |
| AI | Groq API (Llama 3.3) |
| Charts | Plotly |
| Data | Pandas |

---

## 📁 Project Structure

```
financial_goal_planner/
├── app.py                 # Entry point / router
├── auth.py                 # Session state + auth helpers
├── database.py              # Supabase client + CRUD
├── calculator.py            # Financial formulas
├── ai_advisor.py             # Groq API integration
├── charts.py                # Plotly chart builders
├── components.py             # Shared CSS + sidebar
├── utils.py                 # Validation & formatting helpers
├── requirements.txt
├── .env.example
├── README.md
└── pages/
    ├── login.py
    ├── register.py
    ├── dashboard.py
    ├── history.py
    ├── view_plan.py
    └── profile.py
```

---

## 🚀 Installation

1. **Clone the project and enter the folder**

   ```bash
   cd financial_goal_planner
   ```

2. **Create a virtual environment (recommended)**

   ```bash
   python -m venv venv
   source venv/bin/activate      # macOS/Linux
   venv\Scripts\activate         # Windows
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

---

## 🗄️ Supabase Setup

1. Create a free project at [supabase.com](https://supabase.com).
2. Go to **Project Settings → API** and copy your **Project URL** and **anon public key**.
3. Open the **SQL Editor** in your Supabase dashboard and run the following (also available in `database.py` as `SETUP_SQL`):

   ```sql
   create table if not exists financial_plans (
       id uuid primary key default gen_random_uuid(),
       user_id uuid not null references auth.users(id) on delete cascade,
       goal_name text not null,
       goal_amount numeric not null,
       years numeric not null,
       current_savings numeric default 0,
       monthly_income numeric not null,
       monthly_expenses numeric default 0,
       expected_return numeric not null,
       monthly_sip numeric,
       inflation_adjusted_goal numeric,
       emergency_fund numeric,
       financial_health_score numeric,
       ai_advice text,
       created_at timestamptz default now()
   );

   alter table financial_plans enable row level security;

   create policy "Users can view their own plans"
       on financial_plans for select
       using (auth.uid() = user_id);

   create policy "Users can insert their own plans"
       on financial_plans for insert
       with check (auth.uid() = user_id);

   create policy "Users can update their own plans"
       on financial_plans for update
       using (auth.uid() = user_id);

   create policy "Users can delete their own plans"
       on financial_plans for delete
       using (auth.uid() = user_id);
   ```

4. (Optional) In **Authentication → Settings**, disable "Confirm email" while developing locally to skip email verification.

---

## 🤖 Groq API Setup

1. Create a free account at [console.groq.com](https://console.groq.com).
2. Generate an API key under **API Keys**.
3. Copy the key into your `.env` file (see below).

---

## 🔐 Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

```
SUPABASE_URL=https://your-project-ref.supabase.co
SUPABASE_KEY=your-supabase-anon-public-key
GROQ_API_KEY=your-groq-api-key
GROQ_MODEL=llama-3.3-70b-versatile
```

**Never commit your `.env` file.** It's excluded from version control by default — make sure your `.gitignore` includes it.

---

## ▶️ Running Locally

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`. You'll land on the Login page — register a new account, then log in to access the Dashboard.

---

## ☁️ Deployment to Streamlit Cloud

1. Push this project to a GitHub repository (make sure `.env` is **not** committed).
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Select your repository, branch, and set the main file path to `app.py`.
4. Under **Advanced settings → Secrets**, add your environment variables in TOML format:

   ```toml
   SUPABASE_URL = "https://your-project-ref.supabase.co"
   SUPABASE_KEY = "your-supabase-anon-public-key"
   GROQ_API_KEY = "your-groq-api-key"
   GROQ_MODEL = "llama-3.3-70b-versatile"
   ```

5. Click **Deploy**. Streamlit Cloud will install `requirements.txt` and launch the app.

> Note: Streamlit Cloud injects secrets as environment variables, so `os.getenv(...)` calls in this project work unchanged — no code modification needed.

---

## 🛡️ Security Notes

- API keys and database credentials are never hardcoded — they're loaded from `.env` / deployment secrets.
- Row Level Security ensures each user can only read, update, or delete their own `financial_plans` rows.
- All user inputs are validated (required fields, non-negative numbers, realistic percentages) before being processed or sent to any API.

---

## 📄 License

This project is provided as-is for educational and portfolio purposes.
