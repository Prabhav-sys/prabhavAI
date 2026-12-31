from enum import Enum


class ContentLanguage(str, Enum):
    ENGLISH = "english"
    HINDI = "hindi"
    HINGLISH = "hinglish"


class Niche(str, Enum):
    AI_AGENTS = "ai_agents"
    CYBERSECURITY = "cybersecurity"
    SOFTWARE_ENGINEERING = "software_engineering"
    DATA_SCIENCE = "data_science"


class PipelineStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class RunTrigger(str, Enum):
    SCHEDULED = "scheduled"
    MANUAL = "manual"


class TopicStatus(str, Enum):
    NEW = "new"
    SCRIPTED = "scripted"
    DISMISSED = "dismissed"


class DossierStatus(str, Enum):
    RESEARCHING = "researching"
    READY = "ready"
    NEEDS_REVIEW = "needs_review"


class ScriptStatus(str, Enum):
    DRAFT = "draft"
    IN_REVIEW = "in_review"
    APPROVED = "approved"


class SourceType(str, Enum):
    ADVISORY = "advisory"
    NEWS = "news"
    BLOG = "blog"
    PAPER = "paper"
    COMMUNITY = "community"
    RSS = "rss"
    OTHER = "other"


class DeliveryStatus(str, Enum):
    QUEUED = "queued"
    SENT = "sent"
    FAILED = "failed"


class ChatRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
