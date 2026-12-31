import unittest
from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import selectinload

from app.models import Base, Dossier, PipelineRun, Script, Setting, Source, Topic
from app.schemas.agent import ScriptDraft, ScriptReviewResult
from app.schemas.research import DossierRead
from app.schemas.scripts import ScriptRead
from app.schemas.settings import SettingRead


class PydanticSchemaTests(unittest.TestCase):
    def test_rejects_banned_script_cliche(self) -> None:
        with self.assertRaisesRegex(ValueError, "Banned generic phrasing"):
            ScriptDraft(
                title="A banking incident",
                hook="This attack began before the bank knew it had a problem.",
                body=(
                    "This is a game-changer. The timeline shows what happened. " * 12
                    + "[VISUAL: bank lobby] [TEXT: 02:13 IST]"
                ),
            )

    def test_failed_review_requires_actionable_feedback(self) -> None:
        with self.assertRaisesRegex(ValueError, "rewrite instructions"):
            ScriptReviewResult(
                hook_strength=6,
                clarity=7,
                human_feel=6,
                citation_accuracy=8,
                overall_score=6.8,
                passed=False,
            )


class DatabaseSchemaTests(unittest.IsolatedAsyncioTestCase):
    async def test_core_tables_and_response_serialization(self) -> None:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

        now = datetime.now(UTC)
        topic_id = uuid4()
        setting_id = uuid4()
        async with async_sessionmaker(engine, expire_on_commit=False)() as session:
            setting = Setting(
                id=setting_id,
                language="hinglish",
                niches=["cybersecurity"],
                blocked_keywords=[],
                email_recipients=["prabhatpaswan028@gmail.com"],
                brand_voice={},
            )
            run = PipelineRun(
                status="completed", trigger="manual", window_start=now, window_end=now
            )
            topic = Topic(
                id=topic_id,
                run=run,
                rank=1,
                niche="cybersecurity",
                title="A verified banking security incident",
                summary="A grounded summary with enough detail for an editorial test.",
                primary_url="https://example.com/advisory",
                trend_score=9.1,
                virality_score=9,
                enterprise_relevance_score=10,
                freshness_score=9.5,
                source_count=1,
                metadata_={},
            )
            session.add_all([setting, topic])
            await session.flush()

            source = Source(
                topic_id=topic_id,
                url="https://example.com/advisory",
                title="Primary advisory",
                fetched_at=now,
                metadata_={},
            )
            dossier = Dossier(
                topic_id=topic_id,
                status="ready",
                what_happened="A documented security incident affected a fictional bank.",
                why_now="The advisory was published during the research window.",
                technical_breakdown="The test dossier explains the incident without unsupported claims.",
                future_impact="The incident demonstrates why banking controls need continuous review.",
            )
            session.add_all([source, dossier])
            await session.flush()
            script = Script(
                topic_id=topic_id,
                dossier_id=dossier.id,
                title="The 02:13 banking incident",
                hook="The alerts started before the bank knew it was under attack.",
                body="[VISUAL: Bank lobby]\n[TEXT: 02:13 IST]\nThe documentary body.",
                language="hinglish",
                word_count=13,
                estimated_duration_seconds=52,
            )
            session.add(script)
            await session.commit()

            stored_setting = await session.get(Setting, setting_id)
            stored_topic = (
                await session.execute(
                    select(Topic)
                    .where(Topic.id == topic_id)
                    .options(selectinload(Topic.sources))
                )
            ).scalar_one()
            stored_dossier = (
                await session.execute(
                    select(Dossier)
                    .where(Dossier.id == dossier.id)
                    .options(selectinload(Dossier.citations))
                )
            ).scalar_one()
            stored_script = (
                await session.execute(
                    select(Script)
                    .where(Script.id == script.id)
                    .options(selectinload(Script.reviews))
                )
            ).scalar_one()
            assert stored_setting and stored_topic and stored_dossier and stored_script
            self.assertEqual(SettingRead.model_validate(stored_setting).id, setting_id)
            self.assertEqual(
                DossierRead.model_validate(stored_dossier).topic_id, topic_id
            )
            self.assertEqual(ScriptRead.model_validate(stored_script).word_count, 13)

        await engine.dispose()


if __name__ == "__main__":
    unittest.main()
