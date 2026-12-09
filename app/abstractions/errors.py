class UniversityError(Exception):
    pass


class UniversityNotFoundError(UniversityError):
    pass


class InvalidCursorError(UniversityError):
    pass


class ProgramNotFoundError(UniversityError):
    pass


class TuitionNotFoundError(UniversityError):
    pass


class TuitionExistsError(UniversityError):
    pass


class ExamRequirementNotFoundError(UniversityError):
    pass


class ExamRequirementExistsError(UniversityError):
    pass


class InvalidScoreError(UniversityError):
    pass


class DeadlineNotFoundError(UniversityError):
    pass


class DeadlineExistsError(UniversityError):
    pass


class ScholarshipNotFoundError(UniversityError):
    pass
