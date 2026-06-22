from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup

keyboard_inline = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text='Нажать на кнопку', callback_data='press')]
    ]
)

keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='/on'), KeyboardButton(text='/off')],
        [KeyboardButton(text='/status'), KeyboardButton(text='/autoclick')],
        [KeyboardButton(text='/set_trigger'), KeyboardButton(text='/set_time')],
        [KeyboardButton(text='/exit')]
    ],
    resize_keyboard=True,
    is_persistent=True
)