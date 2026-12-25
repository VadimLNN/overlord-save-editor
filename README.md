# Overlord: Raising Hell — редактор сохранений

[English version](#overlord-raising-hell--save-editor)

![Python](https://img.shields.io/badge/Python-3-blue)
![Dependencies](https://img.shields.io/badge/dependencies-none-green)
![Status](https://img.shields.io/badge/status-experimental-orange)

Консольный редактор сохранений **Overlord: Raising Hell** на Python. Позволяет увеличить запас прихвостней и количество золота без гринда, трейнеров, внедрения DLL и Cheat Engine.

## Зачем нужен редактор

Простая подмена счётчиков душ может приводить к вылетам при призыве прихвостней, сборе душ и ковке экипировки. Редактор вместо этого дублирует существующие записи прихвостней и пересчитывает таблицы индексов и смещений.

Сохранение с **999 прихвостнями каждого цвета** успешно проверено в игре, включая ковку, на Linux через Steam Proton.

## Возможности

- Независимое увеличение запасов бурых, красных, зелёных и синих прихвостней.
- Установка общего целевого количества для всех цветов.
- Изменение золота с указанием текущего баланса.
- Просмотр количества прихвостней без изменения файла.
- Проверка поддерживаемой бинарной структуры до и после редактирования.
- Запись результата в отдельный файл без перезаписи оригинала.
- Отсутствие сторонних зависимостей Python.

## Требования

Python 3, сохранение `slot1.osg.tzf` поддерживаемого формата, Linux или Windows. Игровые тесты проводились на Linux с Proton.

Установка Python на Arch Linux:

```bash
sudo pacman -S python
```

Скачайте `overlord_save.py` из репозитория и откройте терминал в каталоге со скриптом.

## Где найти сохранения

### Linux / Steam Proton

Стандартный путь для Raising Hell (App ID 12710):

```text
~/.local/share/Steam/steamapps/compatdata/12710/pfx/drive_c/users/steamuser/Documents/Overlord/
```

Внутри находится каталог профиля, например `Save - Player - Expansion`. Путь к библиотеке Steam и имя профиля могут отличаться. Поиск файла:

```bash
find ~/.local/share/Steam/steamapps/compatdata -iname 'slot1.osg.tzf'
```

### Windows

```text
%USERPROFILE%\Documents\Overlord\
```

Найдите каталог своего профиля и файл `slot1.osg.tzf`. Изменять `SaveInfo.osi.tzf` не требуется.

## Быстрый старт

1. Отзовите всех активных прихвостней, сохранитесь и полностью закройте игру.
2. Создайте резервную копию всего каталога профиля.
3. Скопируйте `slot1.osg.tzf` в каталог со скриптом.
4. Посмотрите текущее количество прихвостней:

```bash
python overlord_save.py slot1.osg.tzf --info
```

5. Установите по 999 прихвостней каждого цвета:

```bash
python overlord_save.py slot1.osg.tzf --all 999
```

6. Скрипт создаст `modified_slot1.osg.tzf`. Скопируйте его в каталог профиля под именем `slot1.osg.tzf`, предварительно сохранив оригинал.
7. Запустите игру, проверьте призыв, сбор душ, ковку и повторное сохранение.

В Windows при необходимости используйте `py` вместо `python`.

## Примеры использования

### Отдельные цвета

```bash
python overlord_save.py slot1.osg.tzf --brown 999 --red 800 --green 700 --blue 600
```

Неуказанные цвета остаются без изменений. Значения задают **итоговое количество**, а не прибавку. Уменьшение не поддерживается.

### Миллион золота

Если текущий баланс составляет 15 398:

```bash
python overlord_save.py slot1.osg.tzf --current-gold 15398 --gold 1000000
```

Указывайте фактический баланс. Редактор требует ровно два совпадающих 32-битных значения вне секции прихвостней, иначе отказывается от изменения. Это эвристика, а не полностью расшифрованная структура золота.

### Золото и прихвостни одновременно

```bash
python overlord_save.py slot1.osg.tzf --all 999 --current-gold 15398 --gold 1000000
```

### Собственное имя выходного файла

```bash
python overlord_save.py slot1.osg.tzf --all 999 -o edited.osg.tzf
```

Выходной файл не должен существовать. Скрипт не перезаписывает оригинал.

## Аргументы командной строки

| Аргумент | Назначение |
| --- | --- |
| `save` | Путь к исходному сохранению |
| `--info` | Показать количество прихвостней и выйти |
| `--all N` | Целевое количество каждого цвета |
| `--brown N` | Количество бурых |
| `--red N` | Количество красных |
| `--green N` | Количество зелёных |
| `--blue N` | Количество синих |
| `--current-gold N` | Текущий баланс золота |
| `--gold N` | Желаемый баланс золота |
| `-o`, `--output PATH` | Путь к выходному файлу |
| `-h`, `--help` | Справка |

Аргументы отдельных цветов имеют приоритет над `--all`.

## Как это работает

Контейнер `.osg.tzf` состоит из четырёхбайтового размера распакованных данных в формате little-endian и сжатого zlib содержимого OSG.

Редактор распаковывает данные, проверяет известные таблицы секций и записей, группирует записи по цветам, дублирует последнюю существующую запись нужного цвета, пересчитывает индексы и смещения, обновляет счётчики и при необходимости золото. Затем данные сжимаются и повторно проверяются.

Изменяется запас прихвостней, а не максимальный размер активной орды.

## Совместимость и ограничения

- Формат восстановлен методом обратной разработки; поддерживаются не все сохранения.
- Только увеличение количества, до 10 000 каждого цвета. Этот предел не гарантирует стабильность игры.
- Для увеличения запаса цвета необходима хотя бы одна существующая запись этого цвета.
- Перед редактированием рекомендуется отозвать всю орду.
- Поиск золота эвристический и может быть неоднозначным.
- Проверка структуры не гарантирует загрузку любого изменённого сохранения.
- Другие издания и версии игры не проверены.

## Результаты тестирования

| Сценарий | Статус |
| --- | --- |
| 999 прихвостней каждого цвета | Проверено в игре |
| Ковка после структурной модификации | Проверено в игре |
| Изменение золота | Проверено в игре |
| 10 000 каждого цвета | Не проверено в игре |
| Windows | Не проверено в игре |

## Устранение ошибок

| Ошибка | Решение |
| --- | --- |
| `Invalid OSG container` | Используйте исходный `.osg.tzf`, а не метаданные или распакованный файл. |
| `Record counts/layout mismatch` | Используйте чистое сохранение поддерживаемого формата; не обходите проверки. |
| `Cannot clone a color with zero existing records` | Получите хотя бы одного прихвостня нужного цвета обычным способом. |
| `Only increases up to 10000 per color are supported` | Укажите количество не меньше текущего и не больше 10 000. |
| `Expected exactly two gold fields` | Проверьте текущий баланс или исключите изменение золота. |
| Выходной файл существует | Выберите другое имя. |
| Игра вылетает или не загружает сейв | Восстановите резервную копию. |

## Отказ от ответственности

Неофициальный инструмент для локальных сохранений одиночной игры. Используйте на свой риск и всегда храните неизменённую резервную копию. Проект не связан с разработчиками или издателями игры.

---

# Overlord: Raising Hell — Save Editor

![Python](https://img.shields.io/badge/Python-3-blue)
![Dependencies](https://img.shields.io/badge/dependencies-none-green)
![Status](https://img.shields.io/badge/status-experimental-orange)

A lightweight command-line save editor for **Overlord: Raising Hell (2007)**, written in Python. Increase your minion reserves and gold without grinding, trainers, DLL injection or Cheat Engine.

## Why this editor exists

Simply changing life force counters can cause crashes when summoning minions, collecting life force or forging equipment. This editor instead duplicates existing minion records and rebuilds the associated index and offset tables.

A modified save containing **999 minions of each color** has been tested successfully in-game, including forging equipment, on Linux with Steam Proton.

## Features

- Increase brown, red, green and blue minion reserves independently.
- Set a common target for all four colors.
- Modify gold using the current in-game balance.
- Inspect minion counts without modifying a save.
- Validate the supported binary layout before and after editing.
- Write a separate output file without overwriting the original.
- No third-party Python packages required.

## Requirements

- Python 3.
- An existing `slot1.osg.tzf` save with a supported layout.
- Linux or Windows (the script is platform-independent; in-game testing was performed on Linux/Proton).

On Arch Linux, install Python if necessary:

```bash
sudo pacman -S python
```

Download `overlord_save.py` from this repository and open a terminal in its directory.

## Locate your save

### Linux / Steam Proton

The usual Steam prefix for Raising Hell (App ID 12710) is:

```text
~/.local/share/Steam/steamapps/compatdata/12710/pfx/drive_c/users/steamuser/Documents/Overlord/
```

The save is inside a profile directory such as `Save - Player - Expansion`. Steam library locations and profile names may differ. To locate it:

```bash
find ~/.local/share/Steam/steamapps/compatdata -iname 'slot1.osg.tzf'
```

### Windows

Look in your Documents folder:

```text
%USERPROFILE%\Documents\Overlord\
```

Find your profile directory and `slot1.osg.tzf` inside it. The editor does not require changes to `SaveInfo.osi.tzf`.

## Quick start

1. Recall all active minions, save the game and close it completely.
2. Copy your entire save profile directory somewhere safe.
3. Copy `slot1.osg.tzf` into the directory containing the script.
4. Inspect the save:

```bash
python overlord_save.py slot1.osg.tzf --info
```

5. Set all four minion reserves to 999:

```bash
python overlord_save.py slot1.osg.tzf --all 999
```

6. The editor creates `modified_slot1.osg.tzf`. Copy it into your game profile directory, replacing `slot1.osg.tzf` only after backing up the original.
7. Launch the game and check summoning, collecting life force, forging and saving again.

On Windows, use `py` instead of `python` if necessary.

## Usage examples

### Set individual minion counts

```bash
python overlord_save.py slot1.osg.tzf --brown 999 --red 800 --green 700 --blue 600
```

Unspecified colors retain their current counts. Values are **target totals**, not amounts to add. Targets must not be lower than existing counts.

### Set gold to 1,000,000

If your current in-game balance is 15,398:

```bash
python overlord_save.py slot1.osg.tzf --current-gold 15398 --gold 1000000
```

Use your actual current balance, not the example value. The editor requires exactly two matching 32-bit values outside the minion section; otherwise it refuses the edit. This is a heuristic, not a fully decoded gold schema.

### Modify gold and minions together

```bash
python overlord_save.py slot1.osg.tzf --all 999 --current-gold 15398 --gold 1000000
```

### Specify an output file

```bash
python overlord_save.py slot1.osg.tzf --all 999 -o edited.osg.tzf
```

The output must not already exist. The original is never overwritten by the script.

## Command-line reference

| Argument | Description |
| --- | --- |
| `save` | Path to the input save (required) |
| `--info` | Print current minion counts and exit |
| `--all N` | Set a target count for all four colors |
| `--brown N` | Set brown minion target |
| `--red N` | Set red minion target |
| `--green N` | Set green minion target |
| `--blue N` | Set blue minion target |
| `--current-gold N` | Current gold balance, required for gold editing |
| `--gold N` | Desired gold balance |
| `-o`, `--output PATH` | Custom output path |
| `-h`, `--help` | Show help |

Individual color arguments override `--all` for their respective colors.

## How it works

The supported `.osg.tzf` container consists of a four-byte little-endian uncompressed length followed by a zlib-compressed OSG payload.

The editor decompresses the payload, validates the recognized section and record tables, groups minion records by color, duplicates the last existing record of each color as needed, rebuilds indices and offsets, updates the counters and optionally patches gold. It then compresses the result and parses it again for structural validation.

This changes reserve counts, not the maximum number of simultaneously active minions.

## Compatibility and limitations

- Experimental reverse-engineered format; not every save layout is supported.
- Only increasing minion counts is supported, up to 10,000 per color. The upper limit is not an in-game stability guarantee.
- A color must already have at least one existing record before it can be increased.
- Recall all active minions before editing to reduce the risk of inconsistent state.
- Gold detection is based on matching values and may be ambiguous.
- Structural validation does not guarantee that the game will accept every modified save.
- Original Overlord, other editions and other game versions have not been verified.

## Testing status

| Scenario | Status |
| --- | --- |
| 999 minions of each color | In-game tested |
| Forging with structurally modified minion reserves | In-game tested |
| Gold modification | In-game tested |
| 10,000 minions of each color | Not tested in-game |
| Windows | Not tested in-game |

## Troubleshooting

| Error / symptom | Suggested action |
| --- | --- |
| `Invalid OSG container` | Check that the input is the original `.osg.tzf` file, not metadata or an unpacked payload. |
| `Record counts/layout mismatch` | Use a clean, supported save; do not bypass validation. |
| `Cannot clone a color with zero existing records` | Obtain at least one minion of that color normally. |
| `Only increases up to 10000 per color are supported` | Choose targets at least equal to current counts and no greater than 10,000. |
| `Expected exactly two gold fields` | Verify your current gold balance; omit gold editing if the match remains ambiguous. |
| Output file already exists | Choose another output path. |
| Game crashes or refuses to load | Restore your original backup. |

## Disclaimer

Unofficial community tool for modifying local single-player saves. Use at your own risk and always keep an unmodified backup. Not affiliated with the game's developers or publishers.
