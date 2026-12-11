---
title: "feat: write questions to ask the interviewer for a posting"
date: 2026-12-11
branch: feat/questions-to-ask
request-source: Claude Code chat, 2026-12-11
---

## Request

Interviews end with "Do you have any questions for us?". Besides the questions the interviewer asks, give the user questions they can ask the interviewer, based on the company information and their own documents.

## Changes

This branch builds on `feat/company-info` and needs its company information.

- **Tidying** (`refactor:`): `_background_sections(posting, resume)` builds the prompt section, and `candidate_background` uses it. A posting's context can now be built without a question.
- **Backend**:
  - `app/questions_to_ask.py` writes five questions, each with a one-sentence reason.
  - It uses the posting, its company information, the résumé (the posting's own or the common one), and the cover letter.
  - The questions are in English. The reasons are in the feedback language.
  - The prompt asks for at least two questions based on something specific in the company information, and at least one based on the candidate's documents. It also asks the model not to state experience the documents do not show, not to repeat what the posting already answers, and not to ask about salary or benefits.
  - With an English level set, the questions are worded so the user can say them aloud (`saying_guide` in `levels.py`).
- **API**: `POST /api/postings/{id}/questions-to-ask` writes the questions and replaces the old ones. They are kept as JSON in the new `job_postings.questions_to_ask` column and returned as `Posting.questions_to_ask` (empty until written). A model failure returns 502 and keeps the old questions.
- **Frontend**: a "Questions to ask" card below the posting's questions, with a write/rewrite button and the list. New texts are in every language file.
- Decisions:
  - Questions are written only when the user asks, not when a posting is added. This adds no model call to adding a posting, and the user can add company information first.
  - Practicing these questions aloud at the end of a mock interview is left for later.

## Verification

- `cd backend && uv run pytest`: 162 passed. New tests:
  - questions are written from the posting with its company information and résumé, and are kept;
  - a model failure returns 502 and keeps the old questions;
  - reasons are asked for in the feedback language;
  - with a level set, the questions are worded for that level.
- `cd frontend && npm test` and `npm run build` passed.
- Checked by hand with a real model against a temporary data folder that holds a sample posting and company information. After the prompt change, the questions named the company's planned expansion, its stated value, and its way of communicating, and the reasons came in Korean.
