class UniversityError(Exception):
    pass


class UniversityNotFoundError(UniversityError):
    pass


class InvalidCursorError(UniversityError):
    pass


class ProgramNotFoundError(UniversityError):
    pass


class ProgramsNotFoundError(UniversityError):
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


class InvalidSubjectError(UniversityError):
    pass


class InvalidAltGroupError(UniversityError):
    pass


class DeadlineNotFoundError(UniversityError):
    pass


class DeadlineExistsError(UniversityError):
    pass


class ScholarshipNotFoundError(UniversityError):
    pass


class MediaNotFoundError(UniversityError):
    pass


class UnsupportedMediaTypeError(UniversityError):
    pass


class MediaTooLargeError(UniversityError):
    pass


class GalleryOrderError(UniversityError):
    pass


class AdmissionStatNotFoundError(UniversityError):
    pass


class AdmissionStatExistsError(UniversityError):
    pass


class InvalidCountError(UniversityError):
    pass


class OtherRequirementNotFoundError(UniversityError):
    pass


class OtherRequirementExistsError(UniversityError):
    pass


class InvalidAmountError(UniversityError):
    pass
