from enum import Enum


class QuestionCategory(str, Enum):
    TECHNICAL = "technical"
    BEHAVIORAL = "behavioral"
    SITUATIONAL = "situational"
    RESUME_BASED = "resume_based"
    CODING_DISCUSSION = "coding_discussion"
    COMPANY_SPECIFIC = "company_specific"
    ROLE_SPECIFIC = "role_specific"
    FOLLOW_UP = "follow_up"


class DifficultyLevel(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class InterviewRound(str, Enum):
    SCREENING = "screening"
    TECHNICAL_1 = "technical_1"
    TECHNICAL_2 = "technical_2"
    MANAGERIAL = "managerial"
    HR = "hr"
    BAR_RAISER = "bar_raiser"


class InterviewStatus(str, Enum):
    CREATED = "created"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"
