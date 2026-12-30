# ResumeIQ

ResumeIQ is a locally hosted Streamlit mini project for job seekers. Upload a PDF or DOCX resume, paste up to five job descriptions, and compare their match scores, evidence and skill gaps.

![ResumeIQ upload screen on localhost](docs/localhost.png)

## Run in VS Code

1. Open this project folder in VS Code and choose **Terminal → New Terminal**.
2. Run `uv sync` to install the packages. The project uses Python 3.11.
3. Open `.env`. If it is missing, run `cp .env.example .env`. Paste your [Groq API key](https://console.groq.com/keys) after `GROQ_API_KEY=` and save. Leave `GROQ_MODEL` on `openai/gpt-oss-120b` unless you need a different model.
4. Run the app and open [localhost:8501](http://localhost:8501).

```bash
uv run streamlit run app.py --server.address=127.0.0.1
```

Use **Ctrl+C** in the terminal to stop the app. Restart after editing `.env`. Keep your key in `.env`, which Git ignores.

## Follow the code

| File | What it does |
|---|---|
| `engine.py` | Keeps the original document readers and Groq → JSON → Pydantic flow. `read_resume()` accepts an upload, `parse_resume()` extracts resume fields, and `parse_job_description()` replaces the hardcoded JD. `final_score()` requests one match per requirement and checks quoted evidence against the resume text. |
| `scoring.py` | Uses Python to award 1 point for a match, 0.5 for a partial match, and 0 when evidence is missing. |
| `app.py` | Replaces the terminal loop with upload, JD inputs and a results page. Streamlit session state keeps reports available while switching jobs and reuses the parsed resume. |

The four score weights are required skills (50%), preferred skills (20%), experience (15%) and education (15%). If only required skills and education apply, the total is divided by their combined weight of 65. An alternatives group such as “Python or Java” counts as one requirement. Identical match statuses produce the same Python score.

## Try it

Save a small Word document with the line “Built a Python script that exports reports from PostgreSQL.” Upload it, then paste “Junior Developer. Requires Python or Java. Docker preferred.” Click **Analyze** and inspect the quoted evidence and any gaps. Change the number of job descriptions to two to try the comparison table.

```bash
uv run pytest
```

The automated tests simulate Groq responses and exercise document parsing, error handling, score calculation and a two-job comparison through the Streamlit app.

## Limits and privacy

- The app runs locally and sends resume and JD text to Groq on analysis. Uploads are kept in Streamlit session memory. The engine removes common contact formats and omits the parsed candidate name from the matching request where possible.
- Text-selectable PDFs and DOCX files up to 5 MB are supported. Image-only PDFs need OCR before upload.
- AI extraction and match interpretation can vary. The quote check verifies that the excerpt appears in the resume. Review the interpretation against the source. The number is a JD Match Score for personal resume review.

## Resume bullet

> Adapted a Python resume-parsing tutorial into a local Streamlit app using Groq and Pydantic, adding evidence-backed skill-gap reports, weighted scoring, and multi-job comparison.

## Attribution

This local project adapts the code supplied from Padho with Pratyush. The linked repository does not display a license at its root. Verify permission before publishing the adapted source. [Tutorial](https://www.youtube.com/watch?v=9Ojj6tTYI9c) · [Upstream repository](https://github.com/perryvegehan/padho_with_pratyush_Ai_Enginner)
