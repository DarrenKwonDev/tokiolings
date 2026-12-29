from . import ch00, ch01, ch02, ch03, ch04, ch05, ch06, ch07, ch08, ch09, ch10, ch11, ch12, ch13, ch14

_MODULES = [ch00, ch01, ch02, ch03, ch04, ch05, ch06, ch07, ch08, ch09, ch10, ch11, ch12, ch13, ch14]

CHAPTERS = []
EXERCISES = []
for _module in _MODULES:
    _chapter = dict(_module.CHAPTER)
    CHAPTERS.append(_chapter)
    for _exercise in _module.EXERCISES:
        _exercise = dict(_exercise)
        _exercise["chapter"] = _chapter["code"]
        EXERCISES.append(_exercise)

__all__ = ["CHAPTERS", "EXERCISES"]
