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


class TuitionCategory(StrEnum):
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
