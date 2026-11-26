# MAILMIND AI

**The art of professional communication.**

MAILMIND AI is an AI-powered professional communication assistant built with **Python**, **Streamlit**, and the official **Google Gen AI SDK (`google-genai`)**. It generates tailored, human-sounding professional emails and concise LinkedIn outreach messages strictly validated to 300 characters or fewer.

---

## Features

- **Light Royal Editorial Interface**: Pearl Ivory (`#F8F5EF`), Royal Blue (`#233B68`), and Champagne Gold (`#D6B879`) styling with serif editorial headings and responsive desktop/mobile layouts.
- **Interactive Dashboard**: Quick access to both studios, real-time session generation count, and recent session history.
- **Professional Email Studio**:
  - 11 categories: *Job Application, Internship Application, Referral Request, Meeting Request, Follow-up Email, Thank You Email, Leave Request, Permission Request, Complaint Email, Collaboration Request, General Professional Email*.
  - 5 tones: *Formal, Professional, Friendly, Persuasive, Respectful*.
  - 3 lengths: *Short, Standard, Detailed*.
  - Generates a crisp subject line and complete email body with *Copy Subject*, *Copy Complete Email*, *Regenerate*, *Save to History*, and *Clear Form* actions (plus a selectable text backup view).
- **LinkedIn Message Studio**:
  - 8 categories: *Connection Request, Internship Inquiry, Job Inquiry, Referral Request, Networking Message, Thank You Message, Follow-up Message, Collaboration Request*.
  - **Strict Python-side 300-character validation**: If Gemini returns more than 300 characters, the app automatically asks Gemini to condense the message, re-validates, and never displays an over-limit draft.
  - Live character counter, 300-character progress indicator, *Copy Message*, *Regenerate*, and *Clear* actions.
- **Session Generation History**: View, filter, copy, and clear drafts generated during the active session without losing data across Streamlit reruns.

---

## Project Structure

```text
mailmind-ai/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── utils/
│   ├── __init__.py
│   ├── gemini.py
│   ├── prompts.py
│   └── helpers.py
├── components/
│   ├── __init__.py
│   ├── dashboard.py
│   ├── email_generator.py
│   ├── linkedin_generator.py
│   └── history.py
├── assets/
│   └── logo.png
├── tests/
│   └── test_mailmind.py
└── .streamlit/
    └── config.toml
```

---

## 1. How to Run Locally

1. **Ensure Python 3.11+ is installed**:

   ```bash
   python --version
   ```

2. **Create and activate a virtual environment**:

   - **Windows (PowerShell)**:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux**:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Streamlit app** (after configuring your API key below):

   ```bash
   streamlit run app.py
   ```

   Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 2. How to Configure the Gemini API Key

1. Create a free or paid Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey).
2. MAILMIND AI resolves `GEMINI_API_KEY` in the following priority order:
   - **First**: Streamlit Secrets (`st.secrets["GEMINI_API_KEY"]`)
   - **Second**: Environment variables loaded via `python-dotenv` (`.env`)
3. For local development using `.env`:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and replace the placeholder with your real key:

   ```env
   GEMINI_API_KEY=your_real_gemini_api_key
   ```

   *(Optional)* Set `GEMINI_MODEL=gemini-2.5-flash` (default) if you want to override the model.

4. *(Alternative local setup)* You can create `.streamlit/secrets.toml` locally (already excluded in `.gitignore`) with:

   ```toml
   GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
   ```

> **Security Note**: Never commit `.env` or `.streamlit/secrets.toml` to GitHub. Both files are listed in `.gitignore`.

---

## 3. How to Create a GitHub Repository

1. Sign in to [GitHub](https://github.com).
2. Click **+** (top right) → **New repository**.
3. Name the repository `mailmind-ai`, choose **Public** or **Private**, and click **Create repository** (leave "Initialize with README" unchecked since your project already has one).

---

## 4. How to Push the Project to GitHub

From inside the `mailmind-ai/` folder:

```bash
git init
git status
```

Verify that `.env` and `.streamlit/secrets.toml` do **not** appear in `git status`, then commit and push:

```bash
git add .
git commit -m "Initial commit: MAILMIND AI Streamlit application"
git branch -M main
git remote add origin https://github.com/<your-username>/mailmind-ai.git
git push -u origin main
```

---

## 5. How to Deploy Through Streamlit Community Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with your GitHub account.
2. Click **Create app** (or **New app**).
3. Select your GitHub repository (`<your-username>/mailmind-ai`), branch `main`, and set the main file path to:
   ```text
   app.py
   ```
4. Before clicking **Deploy**, open **Advanced settings...** to configure Streamlit Secrets (see Step 6).

---

## 6. How to Configure Streamlit Secrets

In your Streamlit Community Cloud app settings (**App settings → Secrets** or **Advanced settings → Secrets** during creation), paste:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Replace `YOUR_GEMINI_API_KEY` with your real Google AI Studio key, save, and deploy (or reboot the app if already running).

---

## 7. How to Test the Deployed Application

1. Open your deployed `https://<your-app>.streamlit.app` URL.
2. Verify the **Dashboard** shows `Ready` under AI Engine Status.
3. Open **Email Studio**, enter a recipient, role, organization, and purpose, and click **Generate Email**.
   - Test **Copy Subject**, **Copy Complete Email**, **Regenerate**, **Save to History**, and **Clear Form**.
4. Open **LinkedIn Studio**, enter outreach details, and click **Generate LinkedIn Message**.
   - Confirm the character counter stays at **≤ 300 characters** and test **Copy Message**, **Regenerate**, and **Clear**.
5. Open **History** and verify saved drafts persist across page switches and can be filtered, copied, and cleared.

---

## Running Automated Tests

To run the unit and Streamlit UI test suite locally:

```bash
pytest -v
```
