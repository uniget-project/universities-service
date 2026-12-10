from enum import StrEnum


class UniversityStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"


class Degree(StrEnum):
    BACHELOR = "bachelor"
    MASTER = "master"
    DOCTORATE = "doctorate"


class StudyField(StrEnum):
    COMPUTER_SCIENCE = "computer_science"
    ENGINEERING = "engineering"
    ARCHITECTURE = "architecture"
    NATURAL_SCIENCES = "natural_sciences"
    MEDICINE = "medicine"
    AGRICULTURE = "agriculture"
    BUSINESS = "business"
    ECONOMICS = "economics"
    LAW = "law"
    SOCIAL_SCIENCES = "social_sciences"
    HUMANITIES = "humanities"
    EDUCATION = "education"
    ARTS = "arts"
    MEDIA = "media"
    HOSPITALITY = "hospitality"


class Citizenship(StrEnum):
    DOMESTIC = "domestic"
    CIS = "cis"
    INTERNATIONAL = "international"


class Currency(StrEnum):
    KZT = "KZT"
    RUB = "RUB"
    KGS = "KGS"
    UZS = "UZS"
    BYN = "BYN"
    USD = "USD"
    EUR = "EUR"


class Exam(StrEnum):
    UNT = "unt"
    EGE = "ege"
    ORT = "ort"
    CT = "ct"
    DTM = "dtm"
    INTERNAL = "internal"
    IELTS = "ielts"
    TOEFL = "toefl"
    DUOLINGO = "duolingo"
    SAT = "sat"
    ACT = "act"
    GRE = "gre"
    GMAT = "gmat"
    GPA = "gpa"


class Subject(StrEnum):
    MATH = "math"
    MATH_LITERACY = "math_literacy"
    READING_LITERACY = "reading_literacy"
    KAZAKHSTAN_HISTORY = "kazakhstan_history"
    WORLD_HISTORY = "world_history"
    HISTORY = "history"
    RUSSIAN = "russian"
    KAZAKH = "kazakh"
    ENGLISH = "english"
    FOREIGN_LANGUAGE = "foreign_language"
    LITERATURE = "literature"
    PHYSICS = "physics"
    CHEMISTRY = "chemistry"
    BIOLOGY = "biology"
    GEOGRAPHY = "geography"
    INFORMATICS = "informatics"
    SOCIAL_STUDIES = "social_studies"
    LAW = "law"
    CREATIVE = "creative"


class DeadlineKind(StrEnum):
    APPLICATION_OPEN = "application_open"
    APPLICATION_CLOSE = "application_close"
    DOCUMENTS = "documents"
    ENTRANCE_EXAM = "entrance_exam"
    RESULTS = "results"
    ENROLLMENT = "enrollment"


class ScholarshipKind(StrEnum):
    STATE = "state"
    UNIVERSITY = "university"
    PRIVATE = "private"


class MediaKind(StrEnum):
    LOGO = "logo"
    GALLERY = "gallery"


class RequirementKind(StrEnum):
    ID_DOCUMENT = "id_document"
    SCHOOL_CERTIFICATE = "school_certificate"
    DIPLOMA = "diploma"
    TRANSCRIPT = "transcript"
    TRANSLATION = "translation"
    NOSTRIFICATION = "nostrification"
    MOTIVATION_LETTER = "motivation_letter"
    RECOMMENDATION_LETTER = "recommendation_letter"
    CV = "cv"
    PHOTO = "photo"
    PORTFOLIO = "portfolio"
    INTERVIEW = "interview"
    MEDICAL_CERTIFICATE = "medical_certificate"
    APPLICATION_FEE = "application_fee"
    OTHER = "other"


class Chance(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    UNKNOWN = "unknown"


class GroupStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"
    MISSING = "missing"


class Verdict(StrEnum):
    ELIGIBLE = "eligible"
    NOT_ELIGIBLE = "not_eligible"
    INCOMPLETE = "incomplete"
