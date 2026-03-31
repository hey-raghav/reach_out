# reach-out

Automated job application email sender. Reads recipient data from an Excel sheet, picks a role-matched email template, attaches your resume, and tracks status — all from one command.

## Project structure

```
reach-out/
├── reach_out.py          # Main script
├── company_sheet.xlsx    # Recipient data (edit this)
├── Raghav_CV.pdf         # Your resume (rename to match RESUME_PATH)
├── .env                  # Credentials — never commit this
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Create a `.env` file

```env
EMAIL=yourname@gmail.com
APP_PASSWORD=xxxx xxxx xxxx xxxx
```

Generate your App Password at [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).  
2FA must be enabled on your Google account first.

### 3. Add your resume

Place your resume PDF in the project folder and make sure the filename matches `RESUME_PATH` in the script (default: `Raghav_CV.pdf`).

### 4. Fill in `company_sheet.xlsx`

| RecipientEmail | JobPosition | CompanyName | Status |
|---|---|---|---|
| hr@lucideus.com | Cybersecurity Analyst | Lucideus | |
| careers@tac.com | Junior Pentester | TAC Security | |

- **Status** — leave blank. Auto-filled with `Sent` or `Failed` after each run.
- Already-`Sent` rows are automatically skipped on re-runs.

## Usage

```bash
python reach_out.py
```

## Email templates

The script automatically selects a template based on `JobPosition`:

| Role keyword matched | Template used |
|---|---|
| `analyst` | Cybersecurity Analyst template |
| `pentester` / `pentest` | Junior Pentester template |
| anything else | Generic fallback template |

To add or edit templates, modify the `ROLE_TEMPLATES` dict in `reach_out.py`.

## Rate limiting

- Max **30 emails per run** (configurable via `MAX_EMAILS`)
- **90–100 second random delay** between sends to avoid spam flags
- Gmail's daily limit is ~500 emails; this script stays well within it

## Security

- Credentials are loaded from `.env` — never hardcoded
- Add `.env` to `.gitignore` before pushing to GitHub:

```
.env
Raghav_CV.pdf
company_sheet.xlsx
```

## Troubleshooting

**Authentication failed** — make sure you're using an App Password, not your regular Gmail password.

**Resume not found** — check that `RESUME_PATH` in the script matches your actual filename exactly.

**Excel column error** — column names must be exactly: `RecipientEmail`, `JobPosition`, `CompanyName`, `Status`.
