class AppError(Exception):
    pass


class NotFoundError(AppError):
    def __init__(self, detail: str = "Resource not found") -> None:
        self.detail = detail
        super().__init__(detail)


class EmptyFileError(AppError):
    def __init__(self, detail: str = "File is empty") -> None:
        self.detail = detail
        super().__init__(detail)
