"""Writes the questions the candidate can ask the interviewer at the end of an interview."""

from pydantic import BaseModel, Field

from .levels import saying_guide
from .llm import complete, parse_json_reply
from .settings import feedback_language

QUESTION_COUNT = 5


class QuestionToAsk(BaseModel):
    question: str = Field(min_length=1)
    # Why the question is worth asking, in the feedback language.
    reason: str = ""


class QuestionsToAsk(BaseModel):
    questions: list[QuestionToAsk] = Field(min_length=1, max_length=QUESTION_COUNT)


SYSTEM_PROMPT = """\
Interviews in English usually end with "Do you have any questions for us?". Write the {count}
questions this candidate could ask the interviewer at the end of a first-round interview for
the job posting below, so they come prepared.

Good questions show genuine interest and that the candidate did their homework:
- if company information is given, base at least two questions on something specific in
  it, such as a product, a customer group, a plan, or a stated value, and name it;
- if a résumé or cover letter is given, base at least one question on the candidate's own
  experience: how it would be used here, or what the role needs that they want to grow into.
  Never state experience the documents do not show; without them, leave the candidate's
  background out of the questions;
- ask about the team and how it works, what success in the first months looks like, the
  biggest challenges of the role, and how the interviewer sees the company's direction.
Do not ask what the posting or the company information already answers, and do not ask
about salary, benefits, holidays, or remote work in a first-round interview. Each question
asks one thing and fits in one or two spoken sentences.

{level}For each question, give the reason in one short sentence written in {language}: what the
question shows the interviewer, or what the candidate learns from the answer. Write the
questions themselves in English.

Reply with a single JSON object matching this schema, and nothing else:
{schema}"""


def generate_questions_to_ask(background: str) -> list[QuestionToAsk]:
    """Return questions to ask the interviewer, from the posting and the candidate's documents.

    `background` is the prompt section with the posting, company information, résumé, and
    cover letter. Raises LLMError when the model fails.
    """
    system = SYSTEM_PROMPT.format(
        count=QUESTION_COUNT,
        level=saying_guide(),
        language=feedback_language(),
        schema=QuestionsToAsk.model_json_schema(),
    )
    reply = complete(system, background, max_tokens=4000, response_format={"type": "json_object"}, timeout=60)
    questions = parse_json_reply(reply, QuestionsToAsk).questions
    return [q for q in questions if q.question.strip()]
