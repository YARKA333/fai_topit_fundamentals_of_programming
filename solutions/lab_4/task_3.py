import tracemalloc
from collections import deque
from collections.abc import Iterable, Iterator


def read_measurements(lines: Iterable[str])->Iterator[float]:
  """Преобразует непустые строки в вещественные числа."""
  for line in lines:
    text=line.strip()
    if text:
      yield float(text)


def filter_range(values: Iterable[float], minimum: float, maximum: float)->Iterator[float]:
  """Пропускает только значения из закрытого диапазона [minimum, maximum]."""
  if minimum>maximum:
    raise ValueError("minimum не может быть больше maximum")
  for value in values:
    if minimum<=value<=maximum:
      yield value


def moving_average(values: Iterable[float], window_size: int)->Iterator[float]:
  """Выдаёт скользящее среднее; окно хранит не более window_size элементов."""
  if window_size<1:
    raise ValueError("window_size должен быть положительным")
  window: deque[float]=deque(maxlen=window_size)
  s=0
  for value in values:
    if len(window)==window_size:
      s-=window.popleft()
    window.append(value)
    s+=value
    if len(window)==window_size:
      yield s/window_size


def take(n: int, iterable: Iterable)->Iterator:
  """Выдаёт первые n элементов."""
  if n<0:
    raise ValueError("n не может быть отрицательным")
  if n==0:
    return
  count=0
  for item in iterable:
    yield item
    count+=1
    if count==n:
      return


def drop(n: int, iterable: Iterable)->Iterator:
  """Пропускает первые n элементов и выдаёт остальные."""
  if n<0:
    raise ValueError("n не может быть отрицательным")
  skipped=0
  for item in iterable:
    if skipped<n:
      skipped+=1
      continue
    yield item


def batch(iterable: Iterable, size: int)->Iterator[tuple]:
  """Группирует элементы в кортежи длиной size; последний пакет может быть короче."""
  if size<1:
    raise ValueError("size должен быть положительным")
  buffer=[]
  for item in iterable:
    buffer.append(item)
    if len(buffer)==size:
      yield tuple(buffer)
      buffer=[]
  if buffer:
    yield tuple(buffer)


def build_pipeline(lines: Iterable[str], minimum: float=0.0, maximum: float=50.0, window_size: int=3)->Iterator[float]:
  """Строки -> числа -> фильтрация диапазона -> скользящее среднее."""
  numbers=read_measurements(lines)
  inside=filter_range(numbers, minimum, maximum)
  return moving_average(inside, window_size)


def synthetic_lines(count: int)->Iterator[str]:
  """Ленивый источник строк: каждая десятая строка пуста, каждая двадцатая — выброс."""
  for index in range(count):
    if index%10==9:
      yield ""
    elif index%20==7:
      yield "1000.0"
    else:
      yield f"{index%37}.5"


def lazy_peak(count: int)->tuple[int, float]:
  produced=0
  total=0.0
  for value in build_pipeline(synthetic_lines(count), 0.0, 50.0, 5):
    produced+=1
    total+=value
  return produced, total


def eager_peak(count: int)->tuple[int, float]:
  lines=list(synthetic_lines(count))
  numbers=[float(line) for line in lines if line.strip()]
  inside=[value for value in numbers if 0.0<=value<=50.0]
  averages=[]
  for position in range(len(inside)-4):
    averages.append(sum(inside[position:position+5])/5)
  return len(averages), sum(averages)


def measure(function, count: int)->tuple[int, float, int]:
  tracemalloc.start()
  produced, total=function(count)
  peak=tracemalloc.get_traced_memory()[1]
  tracemalloc.stop()
  return produced, total, peak


def main()->None:
  raw_lines=["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]
  snapshot=list(raw_lines)

  print("Конвейер:")
  pipeline=build_pipeline(raw_lines)
  first=next(pipeline)
  second=next(pipeline)
  rest=list(pipeline)
  print("первые два через next():", round(first, 4), round(second, 4))
  print("остальные в списке:", [round(value, 4) for value in rest])
  print("повторный обход исчерпанного:", list(pipeline))
  assert raw_lines==snapshot
  assert [round(value, 4) for value in (first, second)]==[11.3333, 12.3333]
  assert [round(value, 4) for value in rest]==[11.3333]
  assert list(pipeline)==[]
  try:
    next(pipeline)
  except StopIteration:
    print("next() у исчерпанного генератора: StopIteration")

  fresh=build_pipeline(raw_lines)
  assert [round(value, 4) for value in fresh]==[11.3333, 12.3333, 11.3333]
  print("новый конвейер:", [round(value, 4) for value in build_pipeline(raw_lines)])

  print("\nЭтапы по отдельности:")
  print("числа:", list(read_measurements(raw_lines)))
  print("после фильтра [0, 50]:", list(filter_range(read_measurements(raw_lines), 0, 50)))

  print("\nЛенивость: ничего не вычисляется до первого next():")
  probe=read_measurements(iter(["1.5", "abc"]))
  print("создан генератор, ошибок нет; next ->", next(probe))

  for bad in (0, -2):
    try:
      next(moving_average([1.0, 2.0], bad))
    except ValueError as error:
      print(f"moving_average(window_size={bad}):", error)
  assert list(moving_average([1.0, 2.0, 3.0], 1))==[1.0, 2.0, 3.0]
  assert list(moving_average([1.0, 2.0], 3))==[]
  assert list(filter_range([1, 5, 10], 5, 10))==[5, 10]

  print("\nВключения:")
  even_squares=[number*number for number in range(1, 21) if number%2==0]
  lengths={len(text) for text in ["abc", "", "de", "xyz", "", "q"] if text}
  square_map={number: number*number for number in range(1, 11)}
  total=sum(number*number for number in range(1, 1_000_001))
  print("квадраты чётных:", even_squares)
  print("длины непустых строк:", sorted(lengths))
  print("число: квадрат:", square_map)
  print("сумма квадратов 1..10**6:", total)
  assert even_squares==[4, 16, 36, 64, 100, 144, 196, 256, 324, 400]
  assert lengths=={1, 2, 3}
  assert square_map[10]==100 and len(square_map)==10
  assert total==333333833333500000

  print("\ntake / drop / batch:")
  assert list(take(3, range(100)))==[0, 1, 2]
  assert list(take(0, range(5)))==[]
  assert list(take(10, range(3)))==[0, 1, 2]
  assert list(drop(2, "abcde"))==["c", "d", "e"]
  assert list(drop(10, range(3)))==[]
  assert list(batch(range(7), 3))==[(0, 1, 2), (3, 4, 5), (6,)]
  assert list(batch([], 3))==[]
  infinite=(number for number in iter(int, 1))
  assert list(take(3, drop(2, infinite)))==[0, 0, 0]
  print("take(3, range(100)):", list(take(3, range(100))))
  print("drop(2, 'abcde'):", list(drop(2, "abcde")))
  print("batch(range(7), 3):", list(batch(range(7), 3)))
  packets=batch(drop(1, build_pipeline(synthetic_lines(200), 0.0, 50.0, 5)), 4)
  for number, packet in enumerate(take(3, packets), start=1):
    print(f"пакет {number}:", [round(value, 2) for value in packet])

  print("\ntracemalloc, 100 000 строк:")
  lazy_count, lazy_total, lazy_peak_bytes=measure(lazy_peak, 100_000)
  eager_count, eager_total, eager_peak_bytes=measure(eager_peak, 100_000)
  print(f"ленивый: значений {lazy_count}, пик {lazy_peak_bytes/1024:.1f} КиБ")
  print(f"со списками: значений {eager_count}, пик {eager_peak_bytes/1024:.1f} КиБ")
  print(f"отношение пиков: {eager_peak_bytes/lazy_peak_bytes:.0f}")
  assert lazy_count==eager_count
  assert abs(lazy_total-eager_total)<1e-6*max(1.0, abs(eager_total))
  assert eager_peak_bytes>20*lazy_peak_bytes
  print("Все проверки пройдены.")


if __name__=="__main__":
  main()