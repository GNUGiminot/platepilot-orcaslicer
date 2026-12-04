# PlatePilot for OrcaSlicer

[Русская версия ниже](#platepilot-для-orcaslicer)

PlatePilot is an [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) plugin for people who download models as bundles: ZIP archives from Printables, Thingiverse or Patreon, or folders of STL files. It turns your download folders into a model library. You pick the parts you want, PlatePilot spreads them over as many plates as needed, and the project opens in **Prepare** with every plate ready.

![PlatePilot: a model folder, a part that lies better turned, and the 3D preview](docs/screenshot-light.png)

## Features

- **Browse the library.** Use cards with thumbnails or a list, browse the folder tree, search sources and parts by name, and reveal originals in the file manager. Assign sources to multiple categories and filter by category without moving files. Refresh scans each watched folder tree in one operation and skips online-only placeholders. Full refresh retries skipped folders.

- **Library sorting.** Choose Newest first, By name (Part 2 before Part 10) or Recently opened. The order and opening history are saved between sessions; sorting works with all library filters.

- **Favorites.** Star frequently used archives, model folders and individual files. The Favorites filter works with name search, type and watched-folder filters; stars are saved between OrcaSlicer sessions.

- **Model library.** Watches folders, finds ZIP archives and unpacked folders with STL, STEP, 3MF, OBJ, AMF and PLY files, marks what is new since the last check (files you drop or paste included) and lists the newest first. Each folder shows a short summary: how many sources, how many are new, when it was checked. Search, filter by type or by folder, hide sources you don't need (the files stay on disk). Model files lying in the watched folder itself, as browsers save downloads, are listed one by one, each its own source.
- **Drag and drop, or Add files.** Drop ZIP, STL, STEP, 3MF, OBJ, AMF or PLY files or a whole folder onto PlatePilot, paste them with Ctrl+V, or pick them with **Add files**. They are copied into PlatePilot's own folder and opened right away. Any file name works, and Orca does not ask for permission.
- **A tidy list.** Archives that were never opened are judged by their names. Model downloads are listed up front; programs, drivers and archives with unclear names wait in a collapsed group at the bottom, and search still finds them.
- **STL, 3MF, OBJ and PLY parts** can be previewed, laid out and sent to Prepare. Each 3MF object is a part. OBJ and PLY conversion keeps the geometry. STEP and AMF use Orca’s original-file importer.
- **Parts longer than the bed side** are turned diagonally when that makes them fit, in both arrange modes.
- **Basket: parts from several sources together.** Press **To basket** in any archive or folder, then lay out the basket's parts as one set: two archives with one model each on a single plate, with as many copies of a part as you need. The project is named after the sources.
- **Parts lying the wrong way.** Downloaded parts sometimes lie upside down or on a narrow edge, which means more supports. PlatePilot checks every part of a source and marks the ones that would print with clearly less overhang on another side. **Turn** lays such a part down properly, **Turn all suggested** does it for all of them; nothing is turned without you. In Orca auto-arrange you can instead let Orca's own Auto orient turn every part.
- **3D preview on your bed.** A shaded preview of any STL on the bed of the printer selected in Orca, drawn with the graphics card (WebGL): parts of up to 250 000 facets are shown in full and turn smoothly. Without WebGL, or with it turned off in the settings, a simpler 2D preview of up to 30 000 facets is used.
- **Two ways to arrange:**
  - **PlatePilot layout:** packs parts by their footprint (MaxRects, six orderings, 90° rotation) with an even gap, and shows each plate with its fill percentage before you send it.
  - **Smart layout (beta):** the same number of plates, but the parts of each plate form a group in the middle of the bed, away from its edges and evenly spaced; small parts and parts tall for their footprint get the places nearest the centre, and the plates are filled about evenly.
  - **Plates:** leave it on auto for as few plates as the parts fit on, or set a number to spread them evenly over that many plates.
  - Click a plate to see it up close, with every part numbered and listed with its size. **3D** shows the plate in the 3D preview, parts turned and placed as in the project; after Calculate the first plate shows there by itself, and **‹ Plate 1 of N ›** steps through the rest.
  - **Orca auto-arrange:** hands the parts to Orca's own arrange, which uses the real part outlines and your active printer and process profiles.
- **One click to Prepare.** The project opens in the window you already have: one object per part, each on its own plate, with your current printer, process and filament profiles.
- **Ten languages:** English, Russian, German, French, Spanish, Portuguese (Brazil), Italian, Turkish, Japanese and Simplified Chinese. Follows Orca's language, or pick one in the settings. Light and dark follow Orca, or pick one of seven themes in the settings: Parchment, Terracotta, Sage, Blueprint, Dusk, Workshop (dark), Night shift (dark).

![Russian UI, Workshop theme: the basket with parts from two sources and its plates in 3D](docs/screenshot-dark-ru.png)

## Requirements

- OrcaSlicer **2.5.0** or newer. Plugins are new in 2.5 and the plugin API may still change.
- Windows has full support. On macOS and Linux everything except two features works:

| Feature | Windows | macOS / Linux |
|---|---|---|
| Library, preview, PlatePilot layout | ✅ | ✅ |
| Choose a folder in the system dialog | ✅ | paste the path instead |
| Open the project in the current Orca window | ✅ | the 3MF is saved; open it with **File > Open Project** |
| Orca auto-arrange | ✅ | not tested yet |

## Install

**From GitHub:** download `platepilot-<version>-py3-none-any.whl` from [Releases](https://github.com/GNUGiminot/platepilot-orcaslicer/releases), then in OrcaSlicer choose **Plugins > Install local plugin** and select the file.

**From Orca Cloud:** find **PlatePilot** in the Plugin Hub and subscribe.

## Use

1. Open the **PlatePilot** tab and drop a ZIP or STL files onto it. Or click **Settings** and add a folder to watch: click **Choose folder…** or paste a folder path. Paths in quotes, as Windows Explorer's "Copy as path" makes them, are fine.
2. The folders are checked when PlatePilot opens and when you come back to the tab. **Refresh** checks them right away. Nothing runs in the background.
3. Open a source and click a part for the interactive preview. Use **Selected to Prepare** to calculate and open the layout for the selected parts in one step.
4. Tick the parts you want and pick a mode:
   - **PlatePilot layout:** set the gap, click **Calculate**, check the plates, then click **Open in Prepare**.
   - **Orca auto-arrange:** click **Arrange in Orca**. Tick **Turn parts (Orca auto-orient)** to let Orca lay every part down first.
5. To lay out parts from several archives together, tick them in each source and press **To basket**, then open **Basket** above the list and lay it out as usual.
6. A part marked "lies better turned" lies upside down or on an edge: click **Turn** next to it, or **Turn all suggested** above the list. **Undo turn** puts it back.
7. If Prepare already has models, Orca asks what to do with the file. Choose **Open as project** to keep the plates. **Import geometry** adds the parts to your current project without the plates.

Slice again before printing, and check Orca's warnings for parts outside a plate.

### Downloads sorted for you: Model Download Sorter

[Model Download Sorter](https://github.com/GNUGiminot/model-download-sorter) is a companion extension for Chrome and Yandex Browser. Models you download from MakerWorld, Printables, Thingiverse and other sites go to `Downloads/3D Models/<site>/<model>/` instead of the general downloads folder. Watch `3D Models` in PlatePilot, and every new download shows up as a source of its own, marked new, without the rest of your downloads around it.

## Support the author

PlatePilot is free. If it saves you time, the **Support** button at the top (a printed heart) opens a small menu: **50 / 100 / 250 / 500 ⭐** open the Telegram Stars payment window at once, in PlatePilot's language; **Custom amount…** opens the author's donation bot [@GiminotDonateBot](https://t.me/GiminotDonateBot?start=p_platepilot), which asks for the amount. It is voluntary and unlocks nothing: PlatePilot works the same with or without it. Ko-fi is coming later.

**Thumbnails.** Use **Load thumbnails** beside the library's refresh controls to check the library and generate missing covers one at a time. Stop the batch or uncheck **Thumbnails** to pause or disable thumbnail work. The setting is saved. The index detects changed sources, and the cache reuses valid covers on subsequent runs. After a successful grouped copy in the current session, new covers from that folder can also load as they appear. Very deeply nested sources that require a separate permission can be opened individually. PlatePilot shortens private cache names when Windows needs it and keeps original file names and paths in the library.

## Permissions and privacy

PlatePilot works only with local files. It does not use the network. The **Support** menu only asks your system to open a Telegram link in the browser; the links are fixed in PlatePilot's code.

- Orca remembers permission to scan each watched folder tree. The scan lists model names and metadata. The index reuses unchanged directory listings and rescans the folder tree once when a directory changes. Full refresh rebuilds the index and retries declined access.
- On the first model or thumbnail from that folder, Orca may separately ask to copy selected files into PlatePilot’s cache. This permission covers later models in the same watched folder. Orca labels the copy operation as read/write. PlatePilot only writes the copies.
- Files dropped or pasted into PlatePilot are already in its data folder. **Delete** removes only the imported copy.
- It writes projects only to its own plugin data folder.
- **Orca auto-arrange** starts Orca's command-line mode (`orca-slicer --arrange 1 --export-3mf`, with `--orient 1` when you ask for auto-orient). Orca asks for permission before it runs.

## How it works

Notes for developers, from reading OrcaSlicer 2.5's source:

- Orca assigns objects to plates by position when it loads a 3MF. PlatePilot places each part inside its own plate cell of Orca's plate grid. The grid uses a gap of 1/5 of the plate size, and columns from `compute_colum_count()`.
- A 3MF without `Metadata/project_settings.config` is loaded as geometry only, and its plates are dropped. PlatePilot writes the active full configuration, with the real profile names, into the project.
- `orca-slicer --single-instance file.3mf` is rejected in 2.5 (`Invalid option`). The plugin runs inside Orca, so on Windows it sends the same `WM_COPYDATA` message to its own main window that a second Orca instance would send. If Orca gains a `Plater.open_project()` plugin API, PlatePilot uses that instead.

## Development

```bash
python -m unittest discover -s tests   # tests (no OrcaSlicer needed)
python build_wheel.py                  # writes dist/*.whl
```

The plugin is the single file `platepilot.py`. Every user-facing string lives in its `STRINGS` table in English and Russian, and in `EXTRA_STRINGS` for the other languages. To add a language, add its table to `EXTRA_STRINGS` and its code to `LANGUAGES`; the tests check that it has every key with the same placeholders.

Publishing a GitHub release builds the wheel and uploads it to Orca Cloud through `.github/workflows/publish-orcacloud.yml`. The upload runs only after the repository is connected to the plugin in Orca Cloud and the repository variable `ORCACLOUD_PUBLISH` is set to `true`.

## License

[MIT](LICENSE) © 2026 GNUGiminot

---

# PlatePilot для OrcaSlicer

PlatePilot — плагин для [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) для тех, кто скачивает модели наборами: ZIP-архивами с Printables, Thingiverse и Patreon или папками STL. Плагин превращает папки загрузок в библиотеку моделей. Вы выбираете нужные детали, PlatePilot раскладывает их на столько столов, сколько нужно, и проект открывается во вкладке **«Подготовка»** со всеми столами.

## Возможности

- **Сортировка библиотеки.** Выбирайте «Сначала новые», «По названию» (Part 2 перед Part 10) или «Недавно открытые». Порядок и история открытий сохраняются между запусками; сортировка работает вместе со всеми фильтрами библиотеки.

- **Категории и просмотр.** Назначайте источникам несколько категорий и фильтруйте по ним. Для навигации есть дерево папок, плитки с миниатюрами, поиск по деталям и открытие исходной папки. Отмеченные детали можно собрать в проект кнопкой **«Выбранное в Подготовку»**.

- **Избранное.** Отмечайте звёздочкой часто используемые архивы, папки моделей и отдельные файлы. Фильтр «Избранное» работает вместе с поиском, типом источника и выбором папки; отметки сохраняются после перезапуска OrcaSlicer.

- **Библиотека моделей.** Следит за папками, находит ZIP-архивы и распакованные папки с STL, STEP, 3MF, OBJ, AMF и PLY отмечает новое с прошлой проверки (включая перетащенные и вставленные файлы) и показывает самые свежие первыми. У каждой папки — короткая сводка: сколько источников, сколько новых, когда проверялась. Поиск, фильтр по типу и по папке, скрытие ненужных источников (файлы остаются на диске). Файлы моделей, лежащие прямо в отслеживаемой папке (так браузер сохраняет загрузки), показываются по одному, каждый своим источником.
- **Перетаскивание и «Добавить файлы».** Перетащите на PlatePilot файлы ZIP, STL, STEP, 3MF или целую папку, вставьте их через Ctrl+V или выберите кнопкой **«Добавить файлы»**. Они копируются в собственную папку PlatePilot и сразу открываются. Имена файлов могут быть любыми, Orca не спрашивает разрешения.
- **Аккуратный список.** Архивы, которые ещё не открывались, оцениваются по названию. Загрузки моделей идут в начале списка, а программы, драйверы и архивы с непонятными названиями свёрнуты в группу внизу; поиск находит и их.
- **Детали STL и 3MF** показываются, раскладываются и отправляются в «Подготовку»; каждый объект 3MF — отдельная деталь. **STEP** открывается в Orca одной кнопкой: Orca преобразует его сама.
- **Детали длиннее стороны стола** поворачиваются по диагонали, если так они помещаются, в обоих режимах раскладки.
- **Корзина: детали из разных источников вместе.** Нажмите **«В корзину»** в любом архиве или папке и раскладывайте детали корзины одним набором: две модели из двух архивов на одном столе, нужное число копий каждой. Проект называется по источникам.
- **Детали, которые лежат неудачно.** Скачанные детали иногда лежат вверх ногами или на узком ребре, а это лишние поддержки. PlatePilot проверяет каждую деталь источника и отмечает те, у которых на другой стороне заметно меньше нависаний. **«Повернуть»** кладёт такую деталь правильно, **«Повернуть все предложенные»** — сразу все; без вас ничего не поворачивается. В режиме авторасстановки Orca можно вместо этого включить её собственный автоповорот для всех деталей.
- **3D-просмотр на вашем столе.** Затенённый предпросмотр любой STL на столе принтера, выбранного в Orca.
- **Два способа раскладки:**
  - **Раскладка PlatePilot:** укладывает детали по габаритам (MaxRects, шесть порядков, поворот на 90°) с равным зазором и показывает каждый стол с процентом заполнения.
  - **Умная раскладка (бета):** столько же столов, но детали каждого стола собраны в центре, подальше от краёв, с ровными зазорами; мелкие и высокие детали — ближе к середине, столы загружены поровну.
  - **Столов:** «авто» — как можно меньше столов, или задайте число, и детали разойдутся по столам поровну.
  - По щелчку на стол он открывается крупно: каждая деталь с номером, рядом список с размерами. Кнопка **«3D»** показывает стол в 3D-просмотре: детали повёрнуты и расставлены, как в проекте; после расчёта первый стол появляется там сам, а **«‹ Стол 1 из N ›»** листает остальные.
  - **Авторасстановка Orca:** передаёт детали встроенной авторасстановке Orca, которая учитывает настоящие контуры деталей и ваши активные профили принтера и процесса.
- **Один клик до «Подготовки».** Проект открывается в уже открытом окне Orca: каждая деталь отдельным объектом на своём столе, с текущими профилями принтера, процесса и материала.
- **Десять языков:** русский, английский, немецкий, французский, испанский, португальский (Бразилия), итальянский, турецкий, японский и упрощённый китайский. Язык берётся из Orca или выбирается в настройках. Светлая и тёмная тема — как в Orca, или одна из семи тем в настройках: Пергамент, Терракота, Шалфей, Чертёж, Сумерки, Мастерская (тёмная), Ночная смена (тёмная).

## Требования

- OrcaSlicer **2.5.0** или новее. Плагины появились в 2.5, их API ещё может меняться.
- Windows поддерживается полностью. На macOS и Linux работает всё, кроме двух функций: выбор папки через системный диалог (вставьте путь вручную) и открытие проекта в текущем окне (3MF сохраняется, откройте его через **«Файл → Открыть проект»**). Авторасстановка Orca на macOS и Linux пока не проверялась.

## Установка

**С GitHub:** скачайте `platepilot-<версия>-py3-none-any.whl` в разделе [Releases](https://github.com/GNUGiminot/platepilot-orcaslicer/releases), затем в OrcaSlicer выберите **Plugins → Install local plugin** и укажите файл.

**Из Orca Cloud:** найдите **PlatePilot** в Plugin Hub и подпишитесь.

## Как пользоваться

1. Откройте вкладку **PlatePilot** и перетащите на неё ZIP или STL. Либо нажмите **«Настройки»** и добавьте папку для отслеживания: **«Выбрать папку…»** или вставьте путь. Путь в кавычках, как из «Копировать как путь» в Проводнике, тоже подойдёт.
2. Папки проверяются при открытии PlatePilot и при возврате на вкладку, **«Обновить»** проверяет их сразу. В фоне ничего не работает.
3. Выберите архив или папку, щёлкните деталь для предпросмотра.
4. Отметьте нужные детали и выберите режим:
   - **Раскладка PlatePilot:** задайте зазор, нажмите **«Рассчитать»**, проверьте столы и нажмите **«В «Подготовку»»**.
   - **Авторасстановка Orca:** нажмите **«Расставить в Orca»**. Отметьте **«Поворачивать детали (автоповорот Orca)»**, чтобы Orca сначала уложила каждую деталь.
5. Чтобы разложить детали из нескольких архивов вместе, отметьте их в каждом источнике и нажмите **«В корзину»**, затем откройте **«Корзина»** над списком и раскладывайте как обычно.
6. Деталь с пометкой «лучше повернуть» лежит вверх ногами или на ребре: нажмите **«Повернуть»** рядом с ней или **«Повернуть все предложенные»** над списком. **«Вернуть»** кладёт её как было.
7. Если в «Подготовке» уже есть модели, Orca спросит, что сделать с файлом. Выберите **«Открыть как проект»**, чтобы сохранить столы. **«Импорт геометрии»** добавит детали в текущий проект без столов.

Перед печатью нарежьте проект заново и проверьте предупреждения Orca о деталях за границами стола.

### Загрузки по полочкам: Model Download Sorter

[Сортировщик 3D-моделей (Model Download Sorter)](https://github.com/GNUGiminot/model-download-sorter) — расширение-компаньон для Chrome и Яндекс Браузера. Модели, скачанные с MakerWorld, Printables, Thingiverse и других сайтов, попадают не в общую папку загрузок, а в `Загрузки/3D Models/<сайт>/<модель>/`. Добавьте `3D Models` в PlatePilot, и каждая новая загрузка появится отдельным источником с пометкой «новое», без остальных файлов из загрузок вокруг.

## Поддержать автора

PlatePilot бесплатный. Если он экономит вам время, кнопка **«Поддержать»** вверху (напечатанное сердце) откроет маленькое меню: **50 / 100 / 250 / 500 ⭐** сразу открывают окно оплаты звёздами Telegram на языке PlatePilot, **«Своя сумма…»** открывает бота автора для пожертвований [@GiminotDonateBot](https://t.me/GiminotDonateBot?start=p_platepilot), он спросит сумму. Это добровольно и ничего не открывает: PlatePilot работает одинаково с поддержкой и без неё. Ko-fi появится позже.

## Доступ и приватность

PlatePilot работает только с локальными файлами и не обращается к сети. Меню «Поддержать» только просит систему открыть ссылку Telegram в браузере; ссылки зашиты в коде PlatePilot.

- Orca запоминает разрешение на просмотр каждой отслеживаемой папки. При сканировании PlatePilot читает список файлов и их свойства. Индекс сохраняет списки неизменённых папок. Если дерево изменилось, PlatePilot обновляет его за один проход. «Полная проверка» пересоздаёт индекс и повторяет запросы, в которых ранее отказали.
- При первой загрузке модели или миниатюры Orca может отдельно спросить разрешение на копирование выбранных файлов в кэш. Оно действует для следующих моделей из той же отслеживаемой папки. Orca называет копирование «чтение/запись». PlatePilot записывает только копии.
- Файлы, добавленные перетаскиванием или вставкой, уже находятся в папке данных PlatePilot. **«Удалить»** удаляет только добавленную копию.

Проекты PlatePilot пишет только в свою папку данных. Режим «Авторасстановка Orca» запускает Orca в режиме командной строки, Orca спросит разрешение.

## Лицензия

[MIT](LICENSE) © 2026 GNUGiminot
