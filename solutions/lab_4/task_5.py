from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Iterator
from datetime import datetime, timedelta

from task_4 import Course, Student, Submission


class CourseEvent(ABC):
  """Базовое событие курса: время создания и общий интерфейс."""

  def __init__(self, created_at: datetime | None=None)->None:
    self._created_at=created_at or datetime.now()

  @property
  def created_at(self)->datetime:
    return self._created_at

  @property
  @abstractmethod
  def student_id(self)->str:
    """Идентификатор студента, к которому относится событие."""

  @abstractmethod
  def describe(self)->str:
    """Короткое текстовое описание события."""

  def __repr__(self)->str:
    return f"{type(self).__name__}(student_id={self.student_id!r}, created_at={self._created_at:%Y-%m-%d %H:%M})"


class SubmissionEvent(CourseEvent):
  """Сдача лабораторной работы; данные работы хранятся в объекте Submission."""

  def __init__(self, submission: Submission, created_at: datetime | None=None)->None:
    super().__init__(created_at)
    self._submission=submission

  @property
  def student_id(self)->str:
    return self._submission.student_id

  @property
  def laboratory_id(self)->str:
    return self._submission.laboratory_id

  @property
  def attempt(self)->int:
    return self._submission.attempt

  @property
  def score(self)->float:
    return self._submission.score

  def describe(self)->str:
    return f"сдача {self.laboratory_id}, попытка {self.attempt}, результат {self.score:.1f}"


class AttendanceEvent(CourseEvent):
  """Посещение занятия."""

  def __init__(self, student_id: str, lesson: str, present: bool=True, created_at: datetime | None=None)->None:
    super().__init__(created_at)
    self._student_id=student_id
    self._lesson=lesson
    self._present=present

  @property
  def student_id(self)->str:
    return self._student_id

  @property
  def lesson(self)->str:
    return self._lesson

  @property
  def present(self)->bool:
    return self._present

  def describe(self)->str:
    return f"{'присутствовал' if self._present else 'отсутствовал'} на занятии «{self._lesson}»"


class CommentEvent(CourseEvent):
  """Текстовая обратная связь."""

  def __init__(self, student_id: str, text: str, author: str, created_at: datetime | None=None)->None:
    super().__init__(created_at)
    self._student_id=student_id
    self._text=text
    self._author=author

  @property
  def student_id(self)->str:
    return self._student_id

  @property
  def text(self)->str:
    return self._text

  def describe(self)->str:
    return f"комментарий от {self._author}: {self._text}"


class DeadlineEvent(CourseEvent):
  """Срок сдачи работы для студента."""

  def __init__(self, student_id: str, laboratory_id: str, due: datetime, created_at: datetime | None=None)->None:
    super().__init__(created_at)
    self._student_id=student_id
    self._laboratory_id=laboratory_id
    self._due=due

  @property
  def student_id(self)->str:
    return self._student_id

  def describe(self)->str:
    return f"срок сдачи {self._laboratory_id}: {self._due:%Y-%m-%d}"


class CourseJournal:
  """Журнал событий в порядке добавления."""

  def __init__(self, events: Iterable[CourseEvent]=())->None:
    self._events: list[CourseEvent]=[]
    for event in events:
      self.add(event)

  def add(self, event: CourseEvent)->None:
    if not isinstance(event, CourseEvent):
      raise TypeError("журнал принимает только CourseEvent")
    self._events.append(event)

  def __len__(self)->int:
    return len(self._events)

  def __iter__(self)->Iterator[CourseEvent]:
    return iter(self._events)

  def __getitem__(self, index: int | slice)->'CourseEvent | CourseJournal':
    if isinstance(index, slice):
      return CourseJournal(self._events[index])
    return self._events[index]

  def __str__(self)->str:
    return f"Журнал курса: {len(self)} событий"

  def __repr__(self)->str:
    kinds=sorted({type(event).__name__ for event in self._events})
    return f"CourseJournal(events={len(self)}, types={kinds})"

  def events_for_student(self, student_id: str)->Iterator[CourseEvent]:
    """События одного студента."""
    for event in self._events:
      if event.student_id==student_id:
        yield event

  def events_by_type(self, event_type: type[CourseEvent])->Iterator[CourseEvent]:
    """События заданного типа, включая его наследников."""
    for event in self._events:
      if isinstance(event, event_type):
        yield event

  def summary(self)->dict:
    """Агрегированные данные; внутренний список не раскрывается."""
    by_type: dict[str, int]={}
    students: set[str]=set()
    for event in self._events:
      name=type(event).__name__
      by_type[name]=by_type.get(name, 0)+1
      students.add(event.student_id)
    return {"total": len(self._events), "by_type": by_type, "students": tuple(sorted(students))}


def render_timeline(events: Iterable[CourseEvent])->str:
  """Формирует временную шкалу, вызывая describe() у каждого события."""
  ordered=sorted(events, key=lambda event: event.created_at)
  lines=[f"{event.created_at:%Y-%m-%d %H:%M} | {event.student_id} | {event.describe()}" for event in ordered]
  return "\n".join(lines)


class ScoreView:
  """Лениво обходит результаты только событий сдачи; поддерживает повторный обход."""

  def __init__(self, journal: CourseJournal)->None:
    self._journal=journal

  def __iter__(self)->Iterator[float]:
    for event in self._journal:
      if isinstance(event, SubmissionEvent):
        yield event.score


class FilteredJournalView:
  """Лениво предоставляет события журнала, подходящие под предикат."""

  def __init__(self, journal: CourseJournal, predicate: Callable[[CourseEvent], bool])->None:
    self._journal=journal
    self._predicate=predicate

  def __iter__(self)->Iterator[CourseEvent]:
    for event in self._journal:
      if self._predicate(event):
        yield event


def score_statistics(scores: Iterable[float])->dict:
  count=0
  total=0.0
  best=None
  for score in scores:
    count+=1
    total+=score
    if best is None or score>best:
      best=score
  return {"count": count, "mean": total/count if count else 0.0, "best": best}


def is_submission(event: CourseEvent)->bool:
  return isinstance(event, SubmissionEvent)


def build_demo()->tuple[CourseJournal, Course]:
  course=Course()
  course.add_student(Student.from_full_name("s1", "Анна Иванова"))
  course.add_student(Student.from_full_name("s2", "Борис Петров"))
  course.add_student(Student.from_full_name("s3", "Вера Смирнова"))
  base=datetime(2026, 3, 2, 10, 0)

  def at(minutes: int)->datetime:
    return base+timedelta(minutes=minutes)

  journal=CourseJournal()
  journal.add(AttendanceEvent("s1", "Лекция 1", True, at(0)))
  journal.add(AttendanceEvent("s2", "Лекция 1", True, at(1)))
  journal.add(AttendanceEvent("s3", "Лекция 1", False, at(2)))
  journal.add(SubmissionEvent(course.submit("s1", "lab_01", 60.0), at(30)))
  journal.add(CommentEvent("s1", "исправьте обработку пустых строк", "преподаватель", at(45)))
  journal.add(SubmissionEvent(course.submit("s1", "lab_01", 85.0), at(90)))
  journal.add(SubmissionEvent(course.submit("s2", "lab_01", 90.0), at(95)))
  journal.add(SubmissionEvent(course.submit("s3", "lab_01", 70.0), at(100)))
  journal.add(AttendanceEvent("s2", "Лекция 2", True, at(1440)))
  journal.add(CommentEvent("s2", "отличная работа", "преподаватель", at(1450)))
  journal.add(SubmissionEvent(course.submit("s2", "lab_02", 75.0), at(1500)))
  journal.add(AttendanceEvent("s1", "Лекция 2", True, at(1441)))
  return journal, course


def main()->None:
  print("Абстрактный класс:")
  try:
    CourseEvent()
  except TypeError as error:
    print(" ", error)

  journal, course=build_demo()
  print("\nЖурнал:")
  print(str(journal))
  print(repr(journal))
  assert len(journal)==12
  assert len(course)==3

  print("\nСобытия студента s1:")
  for event in journal.events_for_student("s1"):
    print(" ", repr(event))
  assert len(list(journal.events_for_student("s1")))==5

  print("\nСобытия типа SubmissionEvent:")
  for event in journal.events_by_type(SubmissionEvent):
    print(" ", event.describe())
  assert len(list(journal.events_by_type(SubmissionEvent)))==5
  assert len(list(journal.events_by_type(CommentEvent)))==2

  print("\nИндекс и срез:")
  print(" ", repr(journal[0]))
  print(" ", repr(journal[-1]))
  piece=journal[3:6]
  print(" ", repr(piece), len(piece))
  assert isinstance(piece, CourseJournal) and len(piece)==3
  assert journal[1:2][0] is journal[1]

  print("\nЛента времени (срез [:6]):")
  print(render_timeline(journal[:6]))
  assert render_timeline(journal).count("\n")==11

  print("\nsummary():")
  summary=journal.summary()
  print(" ", summary)
  assert summary["total"]==12
  assert summary["by_type"]["SubmissionEvent"]==5
  assert summary["students"]==("s1", "s2", "s3")
  summary["by_type"].clear()
  assert journal.summary()["by_type"]["SubmissionEvent"]==5

  print("\nScoreView:")
  scores=ScoreView(journal)
  print("  первый обход:", list(scores))
  print("  повторный обход:", list(scores))
  stats=score_statistics(scores)
  print("  статистика:", stats)
  assert list(scores)==list(scores)==[60.0, 85.0, 90.0, 70.0, 75.0]
  assert stats=={"count": 5, "mean": 76.0, "best": 90.0}
  assert [item.attempt for item in journal.events_for_student("s1") if isinstance(item, SubmissionEvent)]==[1, 2]

  print("\nDeadlineEvent без изменения render_timeline():")
  journal.add(DeadlineEvent("s3", "lab_02", datetime(2026, 3, 20), datetime(2026, 3, 2, 12, 0)))
  last_lines=render_timeline(journal).splitlines()
  print(" ", [line for line in last_lines if "срок" in line][0])
  assert any("срок сдачи lab_02" in line for line in last_lines)

  print("\nFilteredJournalView:")
  by_function=FilteredJournalView(journal, is_submission)
  by_lambda=FilteredJournalView(journal, lambda event: event.student_id=="s2")
  print("  именованная функция:", [event.describe() for event in by_function][:2], "...")
  print("  lambda, 1-й обход:", len(list(by_lambda)))
  print("  lambda, 2-й обход:", len(list(by_lambda)))
  assert len(list(by_function))==5
  assert len(list(by_lambda))==len(list(by_lambda))==5
  journal.add(AttendanceEvent("s2", "Лекция 3", True, datetime(2026, 3, 9, 10, 0)))
  print("  после добавления события, обход:", len(list(by_lambda)))
  assert len(list(by_lambda))==6
  print("Все проверки пройдены.")


if __name__=="__main__":
  main()