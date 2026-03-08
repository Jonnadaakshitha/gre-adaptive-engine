from __future__ import annotations
import logging
from collections import Counter
from openai import AsyncOpenAI
from app.config import get_settings
from app.models.schemas import UserSessionDB

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self) -> None:
        settings = get_settings()
        self._client = AsyncOpenAI(
            api_key=settings.groq_api_key,
            base_url="https://api.groq.com/openai/v1",
        )
        self._model = settings.openai_model

    async def generate_study_plan(self, session: UserSessionDB) -> str:
        meta = self._build_metadata(session)
        prompt = self._build_prompt(meta)
        response = await self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": "You are an expert GRE tutor. Generate concise, actionable 3-step study plans based on adaptive test data."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=800,
        )
        return response.choices[0].message.content or "Study plan unavailable."

    def _build_metadata(self, session: UserSessionDB) -> dict:
        responses = session.responses
        total = len(responses)
        correct = sum(1 for r in responses if r.is_correct)
        accuracy = round(correct / total, 4) if total else 0.0
        topic_totals: Counter = Counter()
        topic_correct: Counter = Counter()
        for r in responses:
            topic_totals[r.topic] += 1
            if r.is_correct:
                topic_correct[r.topic] += 1
        topic_accuracy = {t: round(topic_correct[t] / topic_totals[t], 2) for t in topic_totals}
        weakest_topics = sorted(topic_accuracy, key=lambda t: topic_accuracy[t])[:3]
        return {
            "theta_initial": responses[0].theta_before if responses else session.theta,
            "theta_final": session.theta,
            "total_questions": total,
            "overall_accuracy": accuracy,
            "topic_accuracy": topic_accuracy,
            "weakest_topics": weakest_topics,
        }

    def _build_prompt(self, meta: dict) -> str:
        topic_lines = "\n".join(f"  - {t}: {a*100:.0f}% accuracy" for t, a in meta["topic_accuracy"].items())
        return f"""
A student completed a 10-question adaptive GRE diagnostic test.

Ability estimate: {meta['theta_initial']:.3f} to {meta['theta_final']:.3f}
Overall accuracy: {meta['overall_accuracy']*100:.1f}%
Topic breakdown:
{topic_lines}
Weakest topics: {', '.join(meta['weakest_topics']) or 'None'}

Provide a personalised 3-step study plan. For each step: name the skill, explain why it is a priority, and give 2-3 concrete actions.
""".strip()
