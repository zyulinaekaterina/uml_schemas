from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_diagram_type_keyboard():
    builder = InlineKeyboardBuilder()
    # Пока только один тип, как в задании
    builder.button(text="📐 Диаграмма классов", callback_data="type_class")
    builder.adjust(1)
    return builder.as_markup()

def get_approval_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Одобрить", callback_data="approve")
    builder.button(text="❌ Отклонить", callback_data="reject")
    builder.adjust(2)
    return builder.as_markup()

def get_export_format_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="📄 PlantUML (.puml)", callback_data="export_puml")
    builder.button(text="📄 Draw.io (.xml)", callback_data="export_xml")
    builder.adjust(1)
    return builder.as_markup()