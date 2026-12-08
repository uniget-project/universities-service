from enum import StrEnum


class UniversityStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"


class Degree(StrEnum):
    BACHELOR = "bachelor"
    MASTER = "master"
    DOCTORATE = "doctorate"
