export const ru = {
  pageTitle: "Планировщик Ганта",
  ganttTitle: "Диаграмма Ганта",
  uploadExcel: "Загрузить Excel",
  exportExcel: "Экспорт в Excel",
  loadingPlan: "Загрузка плана...",
  retry: "Повторить",
  chatTitle: "AI-чат",
  chatEmpty:
    "Опишите изменения плана на естественном языке, например: добавьте задачу, измените исполнителя или перенесите срок.",
  chatPlaceholder: "Введите сообщение...",
  chatPlaceholderDisabled: "Сначала загрузите план...",
  send: "Отправить",
  sending: "Отправка…",
  columnTask: "Задача",
  columnStart: "Начало",
  columnDuration: "Дн.",
  taskDetails: {
    title: "Детали задачи",
    close: "Закрыть",
    name: "Название",
    description: "Описание",
    assignee: "Исполнитель",
    duration: "Длительность",
    startDate: "Дата начала",
    endDate: "Дата окончания",
    predecessors: "Предшественники",
    notSpecified: "Не указано",
    notAssigned: "Не указан",
    dateNotCalculated: "Не рассчитана",
    noPredecessors: "Нет",
  },
  errors: {
    loadSeed: "Не удалось загрузить план",
    importExcel: "Не удалось импортировать Excel",
    exportExcel: "Не удалось экспортировать Excel",
    sendMessage: "Не удалось отправить сообщение",
    network: "Не удалось связаться с сервером. Проверьте подключение к сети.",
    httpStatus: (status: number) => `Запрос завершился с ошибкой (код ${status})`,
  },
} as const;

export function formatDurationDays(count: number): string {
  const mod10 = count % 10;
  const mod100 = count % 100;
  if (mod100 >= 11 && mod100 <= 14) {
    return `${count} дней`;
  }
  if (mod10 === 1) {
    return `${count} день`;
  }
  if (mod10 >= 2 && mod10 <= 4) {
    return `${count} дня`;
  }
  return `${count} дней`;
}

export function formatTaskCount(count: number): string {
  const mod10 = count % 10;
  const mod100 = count % 100;
  if (mod100 >= 11 && mod100 <= 14) {
    return `${count} задач в текущем плане`;
  }
  if (mod10 === 1) {
    return `${count} задача в текущем плане`;
  }
  if (mod10 >= 2 && mod10 <= 4) {
    return `${count} задачи в текущем плане`;
  }
  return `${count} задач в текущем плане`;
}

export const ruLocale = {
  calendar: {
    monthFull: [
      "Январь",
      "Февраль",
      "Март",
      "Апрель",
      "Май",
      "Июнь",
      "Июль",
      "Август",
      "Сентябрь",
      "Октябрь",
      "Ноябрь",
      "Декабрь",
    ],
    monthShort: [
      "Янв",
      "Фев",
      "Мар",
      "Апр",
      "Май",
      "Июн",
      "Июл",
      "Авг",
      "Сен",
      "Окт",
      "Ноя",
      "Дек",
    ],
    dayFull: [
      "Воскресенье",
      "Понедельник",
      "Вторник",
      "Среда",
      "Четверг",
      "Пятница",
      "Суббота",
    ],
    dayShort: ["Вс", "Пн", "Вт", "Ср", "Чт", "Пт", "Сб"],
    hours: "Часы",
    minutes: "Минуты",
    done: "Готово",
    clear: "Очистить",
    today: "Сегодня",
    am: ["", ""],
    pm: ["", ""],
    weekStart: 1,
    clockFormat: 24,
  },
  core: {
    ok: "ОК",
    cancel: "Отмена",
    select: "Выбрать",
    "No data": "Нет данных",
  },
  formats: {
    dateFormat: "%d.%m.%Y",
    timeFormat: "%H:%i",
  },
  lang: "ru-RU",
  gantt: {
    "Task name": "Задача",
    "Start date": "Начало",
    "Add task": "Добавить задачу",
    Duration: "Длительность",
    Task: "Задача",
    Milestone: "Веха",
    "Summary task": "Сводная задача",
    Resources: "Ресурсы",
    WBS: "ИСР",
    Hours: "Часы",
    Save: "Сохранить",
    Delete: "Удалить",
    Name: "Название",
    Description: "Описание",
    "Select type": "Выберите тип",
    Type: "Тип",
    "End date": "Окончание",
    Progress: "Прогресс",
    Predecessors: "Предшественники",
    Successors: "Последователи",
    "Add task name": "Введите название задачи",
    "Add description": "Введите описание",
    "Select link type": "Выберите тип связи",
    "End-to-start": "Окончание — начало",
    "Start-to-start": "Начало — начало",
    "End-to-end": "Окончание — окончание",
    "Start-to-end": "Начало — окончание",
    "No links": "Нет связей",
    "No assignments": "Нет назначений",
    "No segments": "Нет сегментов",
    "Add resource": "Добавить ресурс",
    Resource: "Ресурс",
    General: "Общее",
    Links: "Связи",
    Lag: "Запаздывание",
    Segments: "Сегменты",
    Ungrouped: "Без группы",
    Unassigned: "Не назначено",
    Add: "Добавить",
    "Child task": "Подзадача",
    "Task above": "Задача выше",
    "Task below": "Задача ниже",
    "Convert to": "Преобразовать в",
    Edit: "Редактировать",
    Cut: "Вырезать",
    Copy: "Копировать",
    Paste: "Вставить",
    Move: "Переместить",
    Up: "Вверх",
    Down: "Вниз",
    Indent: "Увеличить отступ",
    Outdent: "Уменьшить отступ",
    "Split task": "Разделить задачу",
    Segment: "Сегмент",
    "New task": "Новая задача",
    "Move up": "Переместить вверх",
    "Move down": "Переместить вниз",
    Undo: "Отменить",
    Redo: "Повторить",
    Week: "Неделя",
    Q: "Квартал",
  },
};
