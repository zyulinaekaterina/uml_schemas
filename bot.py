import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.enums import ParseMode
from dotenv import load_dotenv

from states import SchemeProcessing
from keyboards import get_diagram_type_keyboard, get_approval_keyboard, get_export_format_keyboard

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
API_URL = os.getenv("API_URL", "http://localhost:8000")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# --- МОК-ФУНКЦИИ ---
async def mock_upload_to_backend(photo_file_id):
    await asyncio.sleep(2)
    return True


async def mock_process_pipeline(progress_callback):
    steps = ["Загрузка на сервер...", "Предобработка изображения...", "Распознавание фигур...", "Построение графа...",
             "Готово!"]
    for i, step in enumerate(steps):
        await progress_callback(i + 1, len(steps), step)
        await asyncio.sleep(1)
    return "path/to/processed_image.jpg"


async def mock_export_file(format_type):
    await asyncio.sleep(1)
    return f"schema_export.{format_type}"


# --- ХЕНДЛЕРЫ ---

@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👋 Привет! Я бот для оцифровки блок-схем.\n"
        "Отправь мне фотографию рукописной схемы, чтобы начать."
    )
    await state.set_state(SchemeProcessing.waiting_for_photo)


@dp.message(SchemeProcessing.waiting_for_photo, F.photo)
async def handle_photo(message: types.Message, state: FSMContext):
    photo = message.photo[-1]

    # ✅ Сохраняем file_id
    await state.update_data(photo_id=photo.file_id)

    await message.answer("✅ Фото успешно загружено!")

    await message.answer(
        "Выберите тип UML-схемы:",
        reply_markup=get_diagram_type_keyboard()
    )
    await state.set_state(SchemeProcessing.waiting_for_type)


@dp.callback_query(SchemeProcessing.waiting_for_type, F.data == "type_class")
async def handle_type_selection(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text("Выбрано: Диаграмма классов. Начинаю обработку...")
    await state.set_state(SchemeProcessing.processing)

    await run_processing_pipeline(callback.message, state)


async def run_processing_pipeline(message: types.Message, state: FSMContext):
    total_steps = 5
    progress_message = await message.answer("⏳ Обработка: 0%")

    async def update_progress(current, total, step_name):
        percent = int((current / total) * 100)
        bar = "▰" * (percent // 10) + "▱" * (10 - (percent // 10))
        text = f"⏳ Обработка: {percent}%\n[{bar}]\n\n🔍 {step_name}"
        await progress_message.edit_text(text)

    await mock_process_pipeline(update_progress)

    # ✅ Достаём photo_id из state
    data = await state.get_data()
    photo_id = data.get("photo_id")

    await progress_message.delete()

    await message.answer_photo(
        photo=photo_id,
        caption="🎨 Обработка завершена!\nПроверьте корректность распознавания.",
        reply_markup=get_approval_keyboard()
    )
    await state.set_state(SchemeProcessing.waiting_for_approval)


@dp.callback_query(SchemeProcessing.waiting_for_approval, F.data == "approve")
async def handle_approval(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_caption(caption="✅ Обработка одобрена!")

    await callback.message.answer(
        "Выберите формат экспорта:",
        reply_markup=get_export_format_keyboard()
    )
    await state.set_state(SchemeProcessing.waiting_for_export)


@dp.callback_query(SchemeProcessing.waiting_for_approval, F.data == "reject")
async def handle_rejection(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_caption(caption="❌ Обработка отклонена.")
    await callback.message.answer("Попробуйте сделать фото более четким и отправьте снова.")
    await state.clear()
    await state.set_state(SchemeProcessing.waiting_for_photo)


@dp.callback_query(SchemeProcessing.waiting_for_export, F.data.startswith("export_"))
async def handle_export(callback: types.CallbackQuery, state: FSMContext):
    format_type = callback.data.split("_")[1]
    await callback.message.edit_text(f"Генерирую файл {format_type}...")

    file_name = await mock_export_file(format_type)

    await callback.message.answer(
        f"🎉 Готово!\nВаш файл: `{file_name}`\n\n(В реальной версии здесь будет ссылка на скачивание)",
        parse_mode=ParseMode.MARKDOWN
    )
    await state.clear()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())