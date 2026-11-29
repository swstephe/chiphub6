class TaskError(Exception):
    status = 502


class TaskTimeout(TaskError):
    status = 504
