from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Submission:
  """Одна попытка сдачи лабораторной работы. Неизменяема после создания."""

  student_id: str
  laboratory_id: str
  attempt: int
  score: float
  comment: str=""

  def __post_init__(self)->None:
    if not self.student_id.strip():
      raise ValueError("student_id не может быть пустым")
    if not self.laboratory_id.strip():
      raise ValueError("laboratory_id не может быть пустым")
    if self.attempt<1:
      raise ValueError("attempt должен быть положительным")
    if not 0<=self.score<=100:
      raise ValueError("score должен быть в диапазоне от 0 до 100")


class Student:
  """Студент и его работы. Внутренний список доступен только через копии."""

  def __init__(self, student_id: str, name: str)->None:
    if not self.is_valid_id(student_id):
      raise ValueError(f"некорректный идентификатор: {student_id!r}")
    if not name.strip():
      raise ValueError("имя не может быть пустым")
    self._student_id=student_id
    self._name=name
    self._submissions: list[Submission]=[]

  @staticmethod
  def is_valid_id(student_id: str)->bool:
    """Идентификатор — непустая строка без пробельных символов."""
    return isinstance(student_id, str) and student_id!="" and not any(char.isspace() for char in student_id)

  @classmethod
  def from_full_name(cls, student_id: str, full_name: str)->'Student':
    """Создаёт студента, нормализуя пробелы в полном имени."""
    return cls(student_id, " ".join(full_name.split()))

  @property
  def student_id(self)->str:
    return self._student_id

  @property
  def name(self)->str:
    return self._name

  @property
  def submissions(self)->tuple[Submission, ...]:
    """Копия списка работ: изменить внутренний список снаружи нельзя."""
    return tuple(self._submissions)

  @property
  def average_score(self)->float:
    """Среднее по всем попыткам; 0.0, если попыток нет."""
    if not self._submissions:
      return 0.0
    return sum(item.score for item in self._submissions)/len(self._submissions)

  def add_submission(self, submission: Submission)->None:
    """Добавляет попытку своего студента; повтор (работа, попытка) отклоняется."""
    if submission.student_id!=self._student_id:
      raise ValueError("работа принадлежит другому студенту")
    for item in self._submissions:
      if item.laboratory_id==submission.laboratory_id and item.attempt==submission.attempt:
        raise ValueError("такая попытка уже зарегистрирована")
    self._submissions.append(submission)

  def attempts_for(self, laboratory_id: str)->int:
    return sum(1 for item in self._submissions if item.laboratory_id==laboratory_id)

  def best_score(self, laboratory_id: str)->float | None:
    """Лучший результат по работе или None, если попыток не было."""
    scores=[item.score for item in self._submissions if item.laboratory_id==laboratory_id]
    return max(scores) if scores else None

  def sorted_submissions(self)->list[Submission]:
    """Новый список, упорядоченный по номеру попытки и результату."""
    return sorted(self._submissions, key=lambda item: (item.attempt, item.score))

  def __len__(self)->int:
    return len(self._submissions)

  def __iter__(self)->Iterator[Submission]:
    return iter(tuple(self._submissions))

  def __str__(self)->str:
    return f"{self._name} ({self._student_id}): попыток {len(self)}, средний балл {self.average_score:.1f}"

  def __repr__(self)->str:
    return f"Student(student_id={self._student_id!r}, name={self._name!r}, attempts={len(self)})"


class Course:
  """Курс: хранит студентов по идентификатору."""

  def __init__(self)->None:
    self._students: dict[str, Student]={}

  def add_student(self, student: Student)->None:
    if student.student_id in self._students:
      raise ValueError(f"студент {student.student_id!r} уже зарегистрирован")
    self._students[student.student_id]=student

  def get_student(self, student_id: str)->Student:
    if student_id not in self._students:
      raise KeyError(f"студент {student_id!r} не найден")
    return self._students[student_id]

  def submit(self, student_id: str, laboratory_id: str, score: float, comment: str="")->Submission:
    """Регистрирует новую попытку; номер попытки вычисляется автоматически."""
    student=self.get_student(student_id)
    attempt=student.attempts_for(laboratory_id)+1
    submission=Submission(student_id, laboratory_id, attempt, score, comment)
    student.add_submission(submission)
    return submission

  def top_students(self, limit: int=3)->list[Student]:
    """Студенты с попытками по убыванию среднего балла, затем по имени."""
    active=[student for student in self._students.values() if len(student)>0]
    ranked=sorted(active, key=lambda student: (-student.average_score, student.name))
    return ranked[:limit]

  def __contains__(self, student_id: object)->bool:
    return student_id in self._students

  def __len__(self)->int:
    return len(self._students)

  def __iter__(self)->Iterator[Student]:
    return iter(tuple(self._students.values()))


def expect_error(error_type: type[Exception], function, *args)->str:
  try:
    function(*args)
  except error_type as error:
    return str(error)
  raise AssertionError("ожидалось исключение")


def main()->None:
  print("Submission:")
  first=Submission("s1", "lab_01", 1, 70.0)
  twin=Submission("s1", "lab_01", 1, 70.0)
  assert first==twin and first is not twin
  assert first!=Submission("s1", "lab_01", 2, 70.0)
  print(first)
  invalid=(
    ("", "lab_01", 1, 50),
    ("s1", " ", 1, 50),
    ("s1", "lab_01", 0, 50),
    ("s1", "lab_01", 1, 101),
    ("s1", "lab_01", 1, -0.5),
  )
  for args in invalid:
    print(f"  {args} -> {expect_error(ValueError, Submission, *args)}")
  try:
    first.score=99
  except AttributeError:
    print("  изменение полей замороженного объекта запрещено")

  print("\nStudent:")
  anna=Student.from_full_name("s1", "  Анна   Иванова ")
  assert anna.name=="Анна Иванова"
  assert Student.is_valid_id("s1")
  assert not Student.is_valid_id("")
  assert not Student.is_valid_id("s 1")
  assert not Student.is_valid_id("s\t1")
  anna.add_submission(Submission("s1", "lab_01", 1, 60.0))
  anna.add_submission(Submission("s1", "lab_01", 2, 85.0))
  anna.add_submission(Submission("s1", "lab_02", 1, 90.0))
  print(str(anna))
  print(repr(anna))
  assert len(anna)==3
  assert anna.average_score==(60+85+90)/3
  assert anna.best_score("lab_01")==85.0
  assert anna.best_score("lab_09") is None
  assert Student("s9", "Пустой").average_score==0.0
  snapshot=anna.submissions
  assert isinstance(snapshot, tuple)
  assert not hasattr(snapshot, "append")
  assert [item.attempt for item in anna]==[1, 2, 1]
  order=[(item.attempt, item.score) for item in anna.sorted_submissions()]
  print("отсортированные (попытка, результат):", order)
  assert order==[(1, 60.0), (1, 90.0), (2, 85.0)]
  assert [item.score for item in anna]==[60.0, 85.0, 90.0]
  print("  дубликат:", expect_error(ValueError, anna.add_submission, Submission("s1", "lab_01", 2, 10.0)))
  print("  чужая работа:", expect_error(ValueError, anna.add_submission, Submission("s2", "lab_01", 3, 10.0)))
  print("  некорректный id:", expect_error(ValueError, Student, "a b", "Имя"))

  print("\nCourse:")
  course=Course()
  course.add_student(anna)
  course.add_student(Student.from_full_name("s2", "Борис Петров"))
  course.add_student(Student("s3", "Вера Смирнова"))
  assert len(course)==3
  assert "s2" in course and "s7" not in course
  assert [student.student_id for student in course]==["s1", "s2", "s3"]
  assert course.submit("s2", "lab_01", 95.0).attempt==1
  assert course.submit("s2", "lab_01", 100.0).attempt==2
  course.submit("s3", "lab_01", 70.0)
  print("  повторная регистрация:", expect_error(ValueError, course.add_student, Student("s1", "Дубль")))
  print("  неизвестный студент:", expect_error(KeyError, course.get_student, "s7"))
  top=course.top_students(2)
  print("top_students(2):", [student.name for student in top])
  assert [student.student_id for student in course.top_students()]==["s2", "s1", "s3"]
  assert [student.student_id for student in top]==["s2", "s1"]
  assert len(Course().top_students())==0

  print("\nСтандартные функции и операторы:")
  print("len(course) =", len(course))
  print("len(anna) =", len(anna))
  print("'s2' in course =", "s2" in course)
  print("'s7' in course =", "s7" in course)
  print("iter(course):", [student.name for student in iter(course)])
  iterator=iter(anna)
  print("next(iter(anna)) =", next(iterator))
  print("Все проверки пройдены.")


if __name__=="__main__":
  main()