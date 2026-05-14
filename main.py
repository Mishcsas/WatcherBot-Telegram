import asyncio
import json
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession

from handlers import router
import handlers
from keyboards import keyboard


bot = None
dp = Dispatcher()


async def get_config():
    with open('config.json', 'r') as file:
        config = json.load(file)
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
    global bot, dp
    if (config.get('PROXY') is None) or (config.get('TOKEN') is None):
        print('Ошибка конфигурации, нет ТОКЕНА или ПРОКСИ')
        return
    session = AiohttpSession(proxy=config['PROXY'])
    bot = Bot(token=config['TOKEN'], session=session)
    dp.include_router(router=router)
    handlers.dispatcher = dp
    handlers.bot = bot
    print('Бот запущен')
    await send_message('Бот прогрузился', keyboard=keyboard)
    await dp.start_polling(bot)


def set_status_false():
    with open('config.json', 'r') as file:
        config = json.load(file)
    config['STATUS'] = False
    with open('config.json', 'w') as file:
        json.dump(config, file, indent=2)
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

