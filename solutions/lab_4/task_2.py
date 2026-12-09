import sys
import time


class StepRangeIterator:
  """Итератор по значениям StepRange: хранит только текущее состояние обхода."""

  __slots__=("_current", "_stop", "_step")

  def __init__(self, start: int, stop: int, step: int)->None:
    self._current=start
    self._stop=stop
    self._step=step

  @property
  def position(self)->int:
    """Значение, которое будет выдано следующим вызовом next()."""
    return self._current

  def __iter__(self)->'StepRangeIterator':
    return self

  def __next__(self)->int:
    if (self._step>0 and self._current>=self._stop) or (self._step<0 and self._current<=self._stop):
      raise StopIteration
    value=self._current
    self._current+=self._step
    return value


class StepRange:
  """Итерируемая последовательность целых чисел с ненулевым шагом."""

  __slots__=("_start", "_stop", "_step")

  def __init__(self, start: int, stop: int, step: int=1)->None:
    if step==0:
      raise ValueError("step не может быть равен нулю")
    self._start=start
    self._stop=stop
    self._step=step

  @property
  def start(self)->int:
    return self._start

  @property
  def stop(self)->int:
    return self._stop

  @property
  def step(self)->int:
    return self._step

  def __iter__(self)->StepRangeIterator:
    """Шаг диапазона."""
    return StepRangeIterator(self._start, self._stop, self._step)

  def __len__(self)->int:
    if self._step>0:
      if self._start>=self._stop:
        return 0
      return (self._stop-self._start+self._step-1)//self._step
    if self._start<=self._stop:
      return 0
    return (self._start-self._stop-self._step-1)//(-self._step)

  def __contains__(self, value: object)->bool:
    if not isinstance(value, int):
      return False
    if self._step>0:
      inside=self._start<=value<self._stop
    else:
      inside=self._stop<value<=self._start
    return inside and (value-self._start)%self._step==0

  def __repr__(self)->str:
    return f"StepRange({self._start}, {self._stop}, {self._step})"


def scan_contains(source: StepRange, value: int)->tuple[bool, int]:
  """Проверка принадлежности полным обходом. Возвращает (найдено, число шагов)."""
  steps=0
  for item in source:
    steps+=1
    if item==value:
      return True, steps
  return False, steps


def check_cases()->None:
  assert list(StepRange(2, 11, 3))==[2, 5, 8]
  assert list(StepRange(0, 5, 1))==[0, 1, 2, 3, 4]
  assert list(StepRange(5, 0, -1))==[5, 4, 3, 2, 1]
  assert list(StepRange(0, 0, 1))==[]
  assert list(StepRange(0, 5, -1))==[]
  try:
    StepRange(0, 5, 0)
  except ValueError as error:
    assert "нулю" in str(error)
  else:
    raise AssertionError("нулевой шаг должен отклоняться")

  numbers=StepRange(0, 4)
  assert list(numbers)==list(numbers)==[0, 1, 2, 3]

  first=iter(numbers)
  second=iter(numbers)
  assert first is not second
  assert [next(first), next(second), next(first), next(first), next(second)]==[0, 0, 1, 2, 1]
  assert iter(first) is first

  for start in range(-6, 7):
    for stop in range(-6, 7):
      for step in (-4, -3, -2, -1, 1, 2, 3, 4):
        mine=StepRange(start, stop, step)
        reference=range(start, stop, step)
        assert list(mine)==list(reference)
        assert len(mine)==len(reference)
        for value in range(-8, 9):
          assert (value in mine)==(value in reference)
  assert 2.0 not in StepRange(0, 10, 2)
  assert "2" not in StepRange(0, 10, 2)


def main()->None:
  check_cases()
  print("Все проверки пройдены.")

  numbers=StepRange(2, 11, 3)
  print(repr(numbers), list(numbers), len(numbers))
  for args in ((0, 5, 1), (5, 0, -1), (0, 0, 1), (0, 5, -1)):
    print(args, list(StepRange(*args)))

  print("\nДва независимых итератора StepRange(0, 5, 1):")
  source=StepRange(0, 5, 1)
  first=iter(source)
  second=iter(source)
  print(f"{'шаг':<4}{'вызов':<12}{'значение':<10}{'first.position':<16}second.position")
  print(f"{0:<4}{'-':<12}{'-':<10}{first.position:<16}{second.position}")
  calls=("first", "second", "first", "first", "second", "second")
  for number, name in enumerate(calls, start=1):
    value=next(first if name=="first" else second)
    print(f"{number:<4}{'next('+name+')':<12}{value:<10}{first.position:<16}{second.position}")

  print("\nПамять:")
  small=StepRange(0, 10)
  large=StepRange(0, 10**9)
  print("sys.getsizeof(StepRange(0, 10)) =", sys.getsizeof(small))
  print("sys.getsizeof(StepRange(0, 10**9)) =", sys.getsizeof(large))
  print("sys.getsizeof(list из 10**6 чисел) =", sys.getsizeof(list(range(10**6))))

  print("\nПроверка принадлежности в StepRange(0, 3_000_000, 3):")
  big=StepRange(0, 3_000_000, 3)
  target=2_999_997
  started=time.perf_counter()
  fast=target in big
  fast_time=time.perf_counter()-started
  started=time.perf_counter()
  found, steps=scan_contains(big, target)
  scan_time=time.perf_counter()-started
  assert fast and found
  print(f"__contains__: не более 3 проверок, {fast_time*1e6:.1f} мкс")
  print(f"полный обход: {steps} шагов, {scan_time*1e3:.1f} мс")
  print("число элементов:", len(big))


if __name__=="__main__":
  main()