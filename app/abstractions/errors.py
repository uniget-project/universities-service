class UniversityError(Exception):
    pass


class UniversityNotFoundError(UniversityError):
    pass


class InvalidCursorError(UniversityError):
    pass
