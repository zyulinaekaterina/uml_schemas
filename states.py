from aiogram.fsm.state import State, StatesGroup

class SchemeProcessing(StatesGroup):
    waiting_for_photo = State()       # Ждем фото от пользователя
    waiting_for_type = State()        # Ждем выбора типа схемы
    processing = State()              # Идет обработка (показываем прогресс)
    waiting_for_approval = State()    # Ждем одобрения результата
    waiting_for_export = State()      # Ждем выбора формата экспорта