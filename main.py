import asyncio
import json
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession

from handlers import router
import handlers
from keyboards import keyboard


bot = None
dp = Dispatcher()
session = None


async def get_config():
    try:
        with open('config.json', 'r') as file:
            config = json.load(file)
    except Exception as e:
        return None
    return config


async def save_config(config : dict):
    with open('config.json', 'w') as file:
        json.dump(config, file, indent=2)


async def send_message(text : str, keyboard = None):
    config = await get_config()
    if (config.get('ID') is None or bot is None): #Айди нет или бот не инициализирован
        return
    await bot.send_message(chat_id=config['ID'], text=text, reply_markup=keyboard)


async def main():
    config = await get_config()
    if config is None:
        print('Ошибка: Не удалось загрузить config.json проверьте его наличие')
        return
    global bot, dp, session
    if (config.get('PROXY') is None) or (config.get('TOKEN') is None):
        print('Ошибка: нет ТОКЕНА или ПРОКСИ')
        return
    try: #Обработка ошибок токена и прокси
        session = AiohttpSession(proxy=config['PROXY'])
        bot = Bot(token=config['TOKEN'], session=session)
        me = await bot.get_me()
        print('Бот запущен')
    except Exception as e:
        if 'Unauthorized' in str(e) or '401' in str(e):
            print('Ошибка: Неправильный токен бота')
        else:
            print('Ошибка: Прокси неотвечает попробуйте снова или используйте другой прокси')
        if session:
            await session.close()
        return
    dp.include_router(router=router)
    handlers.dispatcher = dp
    handlers.bot = bot
    handlers.session = session
    await send_message('Бот прогрузился', keyboard=keyboard)
    await dp.start_polling(bot)


def set_status_false():
    try:
        with open('config.json', 'r') as file:
            config = json.load(file)
        config['STATUS'] = False
        with open('config.json', 'w') as file:
            json.dump(config, file, indent=2)
    except Exception as e:
        pass
    finally:
        print('Бот выключен')


if __name__ == '__main__':
    loop = asyncio.new_event_loop() #Создаем свой цикл
    asyncio.set_event_loop(loop=loop)
    try:
        loop.run_until_complete(main()) #Запускаем мейн
    except KeyboardInterrupt:
        pass
    finally:
        set_status_false()
        for task in asyncio.all_tasks(loop): #Отменить все задачи
            task.cancel()
        try: #Завершение асинхроных генераторов
            loop.run_until_complete(loop.shutdown_asyncgens())
        except:
            pass
        loop.close()

