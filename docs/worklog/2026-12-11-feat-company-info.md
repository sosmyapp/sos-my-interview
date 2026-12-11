---
title: "feat: add company information to a job posting"
date: 2026-12-11
branch: feat/company-info
request-source: Claude Code chat, 2026-12-11
---

## Request

A posting took only its posting text plus the application documents (résumé, cover letter). A user wanted to add a company information PDF to a posting and found no place for it. Let a posting take company information, from a file or pasted text.

## Changes

- **Backend**: `company_info` is a third posting document next to `resume` and `cover_letter`. It is stored in the new `company_info_text` and `company_info_filename` columns of `job_postings`, which are added to existing databases at startup. It is uploaded and removed through the existing `PUT`/`DELETE /api/postings/{id}/documents/{kind}` endpoints, so PDF/.txt/.md extraction and the 20,000-character limit are the same as for the other documents.
- **Prompts**: the company information is sent as a `<company_info>` block right after `<job_posting>`:
  - for tailored questions, the motivation and fit questions use it (products, customers, direction, values);
  - for follow-ups and feedback, it comes through `candidate_background`; feedback's relevance criterion also checks whether an answer shows an accurate understanding of the company.
- **Frontend**: the posting page has a separate optional "Company information" card between the posting text and "Your application". It uses the existing `DocumentEditor` (upload or paste). New texts are in every language file.
- Alternatives rejected:
  - Appending it to the posting text: that text is limited to 20,000 characters, is re-fetched from a link and edited as one text, and mixing it in blurs the role's requirements for the model.
  - Putting it inside "Your application": that card is for what the user sent to the company.
- Out of scope: OCR for image-only PDFs (such as pitch decks), whose text cannot be extracted; the existing error asks the user to paste the text instead. Only one company document per posting; it is not shared between postings.

## Verification

- `cd backend && uv run pytest`: 158 passed. New tests cover saving, using, and removing company information, its place in the model context, and its place in the tailored-question prompt.
- `cd frontend && npm test` passed (i18n files have every key), and `npm run build` passed.
- Checked by hand against a temporary data folder: a posting was created and an `.md` file was uploaded as company information. The API returned the extracted text and filename.
