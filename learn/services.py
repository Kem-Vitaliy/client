from . import repository


def status():
    return {"status": "ok", "courses": repository.courses().count()}
