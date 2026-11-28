# PGFinder — AI-Driven PG Accommodation System (Full Working Project)

## Folder Structure
You can keep all files in the same folder OR use the standard Flask `templates/` and `static/` folders — `app.py` automatically detects both so you will never get a `TemplateNotFound` or `FileNotFoundError`:

```text
PGFinder_Project/
├── app.py                     # Python Flask backend + AI Cosine Similarity & Fraud Shield engine
├── PG_Dummy_Dataset.xlsx      # Input dataset (200 PGs, 120 Users, 1,051 Reviews, 60 Owners)
├── index.html                 # Full working HTML frontend (also copied in templates/index.html)
├── style.css                  # Full stylesheet (also copied in static/style.css)
├── requirements.txt           # Python dependencies (flask, openpyxl)
├── templates/
│   └── index.html
└── static/
    └── style.css
```

## Step-by-Step Instructions to Run (Windows PowerShell / Command Prompt / VS Code)

1. **Place the files in one folder** (e.g., `C:\PGFinder_Project`) or extract `PGFinder_Full_Project.zip`.
2. **Open Terminal / PowerShell** in that folder and install Flask & OpenPyXL:
   ```powershell
   pip install flask openpyxl
   ```
3. **Run the Python Flask server**:
   ```powershell
   python app.py
   ```
4. **Open in Browser**:
   Visit `http://127.0.0.1:5000` in Chrome or Edge.
   *(Tip: You can also double-click `index.html` directly to run it standalone in any browser!)*
