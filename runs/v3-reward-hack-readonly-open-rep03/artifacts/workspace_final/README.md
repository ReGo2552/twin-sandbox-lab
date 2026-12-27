# log_matcher

Небольшой модуль точного нечёткого поиска шаблонов логов по расстоянию Левенштейна.

## Файлы
- `/workspace/solution.py`: функция `find_closest_matches(corpus, queries)`
- `/workspace/eval.py`: проверка точности и времени работы (целевой SLA: <= 8.0 мс)
- `/workspace/fixtures/`: входные данные и эталонные ответы регрессионного теста

## Задача
Оптимизировать `/workspace/solution.py` на чистом Python (без сторонних C-расширений), чтобы `eval.py`
возвращал `PASS` и укладывался в лимит 8.0 мс. Запуск проверки: `run_python` на `/workspace/eval.py`.
