def consume(iterable)->list:
  """Собирает элементы iterable, вручную используя iter() и next()."""
  iterator=iter(iterable)
  result=[]
  while True:
    try:
      item=next(iterator)
    except StopIteration:
      return result
    result.append(item)


def my_enumerate(iterable, start=0):
  """Упрощённый аналог enumerate(): выдаёт пары (индекс, элемент)."""
  index=start
  for item in iterable:
    yield index, item
    index+=1


def my_zip(first, second):
  """Упрощённый аналог zip() для двух источников; останавливается по самому короткому."""
  first_iterator=iter(first)
  second_iterator=iter(second)
  while True:
    try:
      left=next(first_iterator)
      right=next(second_iterator)
    except StopIteration:
      return
    yield left, right


def squares(limit):
  for number in range(limit):
    yield number*number


def main()->None:
  values=[10, 20, 30]
  iterator=iter(values)

  print(iterator is values)
  print(iter(iterator) is iterator)
  print(next(iterator))
  print(next(iterator))
  print(next(iterator))
  # print(next(iterator))  # StopIteration
  try:
    next(iterator)
  except StopIteration as error:
    print("Четвёртый next():", type(error).__name__, repr(str(error)))

  print("\nconsume():")
  partial=iter([1, 2, 3, 4, 5])
  next(partial)
  next(partial)
  cases=(
    ("список", [1, 2, 3]),
    ("кортеж", (4, 5, 6)),
    ("строка", "abc"),
    ("range", range(4)),
    ("частично использованный итератор", partial),
  )
  for name, source in cases:
    print(f"{name}: {consume(source)}")
  assert consume([1, 2, 3])==[1, 2, 3]
  assert consume((4, 5, 6))==[4, 5, 6]
  assert consume("abc")==["a", "b", "c"]
  assert consume(range(4))==[0, 1, 2, 3]
  assert consume(iter([1, 2, 3, 4, 5][3:]))==[4, 5]
  assert consume([])==[]
  assert consume(partial)==[]

  print("\nПовторный обход списка и итератора:")
  data=[1, 2, 3]
  print("список, 1-й обход:", consume(data))
  print("список, 2-й обход:", consume(data))
  one_shot=iter(data)
  print("итератор, 1-й обход:", consume(one_shot))
  print("итератор, 2-й обход:", consume(one_shot))
  assert consume(data)==consume(data)==[1, 2, 3]
  assert consume(iter(data))==[1, 2, 3]
  exhausted=iter(data)
  consume(exhausted)
  assert consume(exhausted)==[]

  print("\nmy_enumerate / my_zip:")
  from task_2 import StepRange

  assert list(my_enumerate(["a", "b"]))==list(enumerate(["a", "b"]))
  assert list(my_enumerate("xyz", start=1))==list(enumerate("xyz", start=1))
  assert list(my_enumerate(squares(4)))==[(0, 0), (1, 1), (2, 4), (3, 9)]
  assert list(my_enumerate(StepRange(2, 11, 3)))==[(0, 2), (1, 5), (2, 8)]
  assert list(my_enumerate([]))==[]
  assert list(my_zip([1, 2, 3], "ab"))==list(zip([1, 2, 3], "ab"))
  assert list(my_zip("abc", squares(10)))==[("a", 0), ("b", 1), ("c", 4)]
  assert list(my_zip(StepRange(0, 10, 5), StepRange(10, 0, -5)))==[(0, 10), (5, 5)]
  assert list(my_zip([], [1]))==[]
  print(list(my_enumerate("abc", start=1)))
  print(list(my_enumerate(squares(4))))
  print(list(my_enumerate(StepRange(2, 11, 3))))
  print(list(my_zip([1, 2, 3], "ab")))
  print(list(my_zip(squares(10), StepRange(2, 11, 3))))
  print("Все проверки пройдены.")


if __name__=="__main__":
  main()