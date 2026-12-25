from app.core.exceptions import NotFoundError, PermissionDeniedError


class PostNotFound(NotFoundError):
    detail = "Post not found"


class NotPostAuthor(PermissionDeniedError):
    detail = "You can only change your own posts"
