from aiogram import F, Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
import json
import asyncio
from find_template import get_best_match
from keyboards import keyboard_inline
import pyautogui


router = Router()
dispatcher = None
bot = None
session = None
current_best_match = None

class UserStates(StatesGroup):
    waiting_for_trigger = State()
    waiting_for_time = State()

async def get_config():
    with open('config.json', 'r') as file:
        config = json.load(file)
    return config


async def save_config(config : dict):
    with open('config.json', 'w') as file:
        json.dump(config, file, indent=2)


@router.message(Command('start'))
async def cmd_start(message : Message):
    config = await get_config()
    if config.get('ID', None) is None: #Если нет айди надо зайсейвить
        config['ID'] = message.from_user.id
        await save_config(config=config)
    await message.answer('Привет, это бот который ищет шаблон на экране и нажимает на него\nИспользуй команду /help чтобы узнать подробнее про команды')


@router.message(Command('help'))
async def cmd_help(message : Message):
    await message.answer(
'''
/start - Стартовая команда
/help - Список команд
/on - Включить поиск шаблона
/off - Выключить поиск шаблона
/autoclick - Переключает режим автоклика(если включен автоматически нажмет на шаблон когда найдет)
/status - Статус бота
/set_trigger - Установить тригер принимает значени от 0 до 1 чем больше тригер тем строже проверка(по умолчанию 0.75)
/set_time - Установить время между поиском шаблона принимает значения >= 0(по умолчанию 0.5)
/exit - Полностью выключить бота
'''
    )


@router.message(Command('on'))
async def cmd_on(message : Message):
    await message.answer('✅Бот ищет шаблон')
    config = await get_config()
    if config.get('STATUS') == False or config.get('STATUS') is None: #Функция не была запущена
        config['STATUS'] = True
        await save_config(config=config)
        best_match = await asyncio.to_thread(get_best_match)
        if best_match == 'Ошибка загрузки изображения': #Ошибка изображения
            await message.answer('❌Ошибка загрузки изображения')
            config['STATUS'] = False
            await save_config(config=config)
        elif best_match is not None: #Проверка что он вернул то что надо
            config['STATUS'] = False
            await save_config(config=config)
            global current_best_match
            current_best_match = best_match
            if config.get('AUTOCLICK', False):
                text = await press_templte()
                if text == 'Ошибка':
                    await message.answer(text=text)
                else:
                    await message.answer('✅Шаблон найден и автоматически нажат')
            else:
                await message.answer('Кнопка найдена', reply_markup=keyboard_inline)
        #Вернет None только если его выключили через кнопку


@router.message(Command('off'))
async def cmd_off(message : Message):
    await message.answer('❌Бот не ищет шаблон')
    config = await get_config()
    config['STATUS'] = False
    await save_config(config=config)


@router.message(Command('status'))
async def cmd_status(message : Message):
    config = await get_config()
    status = config.get('STATUS', False)
    autoclick = config.get('AUTOCLICK', False)
    trigger = config.get('TRIGGER', 0.75)
    time = config.get('TIME', 0.5)
    text = ''
    if status == True:
        text += '✅Бот ищет шаблон\n'
    else:
        text += '❌Бот не ищет шаблон\n'
    if autoclick == True:
        text += '✅Автоклик включен\n'
    else:
        text += '❌Автоклик выключен\n'
    text += f'🎯 Триггер: {trigger}\n'
    text += f'⏰ Время между поиском: {time}\n'
    await message.answer(text=text)


@router.message(Command('autoclick'))
async def cmd_autoclick(message : Message):
    config = await get_config()
    if config.get('AUTOCLICK', False):
        config['AUTOCLICK'] = False
        await message.answer('❌Автоклик выключен')
    else:
        config['AUTOCLICK'] = True
        await message.answer('✅Автоклик включен')
    await save_config(config=config)


@router.message(Command('set_trigger'))
async def cmd_set_trigger(message : Message, state : FSMContext):
    await message.answer('Введите тригер, число от 0 до 1\nПример: 0.75')
    await state.set_state(UserStates.waiting_for_trigger)


@router.message(UserStates.waiting_for_trigger)
async def get_trigger(message : Message, state : FSMContext):
    await state.clear() #Очищаем состояние
    config = await get_config()
    trigger = message.text
    try:
        trigger = float(trigger)
        if trigger < 0 or trigger > 1:
            await message.answer('❌Некорректный тригер, тригер принимает значени от 0 до 1 через точку\nПример: 0.75')
            return
        config['TRIGGER'] = trigger
        await save_config(config=config)
        await message.answer('✅Триггер успешно установлен')
    except ValueError:
        await message.answer('❌Некорректный тригер, тригер принимает значени от 0 до 1 через точку\nПример: 0.75')


@router.message(Command('set_time'))
async def cmd_set_time(message : Message, state : FSMContext):
    await message.answer('Введите время, число >= 0\nПример: 0.5')
    await state.set_state(UserStates.waiting_for_time)


@router.message(UserStates.waiting_for_time)
async def get_time(message : Message, state : FSMContext):
    await state.clear() #Очищаем состояние
    config = await get_config()
    time = message.text
    try:
        time = float(time)
        if time < 0:
            await message.answer('❌Некорректное время, время принимает значение >= 0\nПример: 0.5')
            return
        config['TIME'] = time
        await save_config(config=config)
        await message.answer('✅Время успешно установлено')
    except ValueError:
        await message.answer('❌Некорректное время, время принимает значение >= 0\nПример: 0.5')
    

@router.message(Command('exit'))
async def cmd_exit(message : Message):
    await message.answer('✅Бот выключен')
    await dispatcher.stop_polling()
    await bot.session.close()
    await session.close()


@router.callback_query(F.data == 'press')
async def callback_processing(callback : CallbackQuery):
    await callback.answer('')
    text = await press_templte()
    await callback.message.edit_text(text=text)


async def press_templte():
    if current_best_match is None:
        return 'Ошибка'
    else:
        x, y = current_best_match['location']
        x += current_best_match['width'] // 2
        y += current_best_match['height'] // 2
        pyautogui.moveTo(x, y)
        pyautogui.click()
        return '✅Кнопка нажата'