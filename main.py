from aiogram import Bot, Dispatcher, types, executor
from constants import API_TOKEN, HELP_COMMAND, ALL_COMMANDS_COMMAND, ADMIN_LIST, TEXT_FOR_ADMIN_SEND_MESSAGE
from functions import (on_startup, send_words, get_words_for_test, send_words_for_test,
                       check_subscribe_user, change_words_for_admin, xlsx_users, xlsx_words,
                       count_subscribed_users_for_admin, txt_users_id, targeting)
from keyboards import (ikb_study_start, ikb_study_stop, ikb_admin, ikb_after_base, ikb_back, ikb_after_base_back,
                       ikb_after_users, ikb_after_requests, ikb_after_send, ikb_after_send_back, ikb_after_channel,
                       ikb_after_channel_back, ikb_check_sub, ikb_age, ikb_gender, ikb_after_hi_message,
                       ikb_after_hi_message_edit, ikb_after_hi_message_get)
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.utils.exceptions import BotBlocked
from aiogram.contrib.fsm_storage.memory import MemoryStorage

import asyncio
from sqlite import (create_profile, edit_flag, edit_number, edit_flag_of_start_work, edit_li_answers, edit_li_questions,
                    edit_corr_answers_on_test, edit_all_tests, get_flag, get_number, get_flag_of_start_work,
                    get_all_tests, get_li_answers, get_corr_answers_on_test, get_li_questions,
                    count_users_for_admin, get_all_users_id_for_admin, edit_channel_id, edit_db_changes,
                    create_pre_profile, get_channel_id, get_requests, edit_requests, check_channel_number,
                    get_all_pre_users_id_for_admin, get_channel_link, edit_channel_link, edit_channel,
                    delete_last_channel, get_channel_links, check_user, edit_age, edit_gender, edit_city,
                    get_admin_channel_number, edit_admin_channel_number, edit_channel_title,
                    get_hi_message, edit_hi_message, get_channel_title, get_users)
import warnings
import datetime as dt


bot = Bot(API_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)
warnings.filterwarnings("ignore", category=RuntimeWarning) # Ошибка вылезает тогда, когда в
# админ-панели нажать "пользователи" для просмотра пользователей бота и подписанных на него людей


class AllStates(StatesGroup):
    default = State()
    message_send_all = State()
    message_send_pre_users = State()
    message_send_users = State()
    message_send_target_get = State()
    message_send_target_send = State()
    base_change = State()
    channel_link_change = State()
    channel_id_change = State()
    city = State()
    hi_message = State()



@dp.message_handler(commands=['start'], state='*')
async def cmd_start(message: types.Message) -> None:
    if await check_user(message.from_user.id):
        if await check_subscribe_user(bot, message.from_user.id):
            await message.answer(text='Хотите начать обучение?', reply_markup=ikb_study_start)
        else:
            text = 'Чтобы продолжить работу, подпишитесь на:\n\n'
            links = await get_channel_links()
            for number in range(len(links)):
                text += f'{number + 1}. {links[number]}\n\n'
            await message.answer(text=text, reply_markup=ikb_check_sub)
        await message.delete()
    else:
        await message.answer(text='Привет, для начала укажите свой пол:', reply_markup=ikb_gender)
        await message.delete()
        await create_profile(user_id=message.from_user.id, user_name=message.from_user.username, flag='True',
                             flag_of_start_work='True', number=0, all_tests=0, corr_answers_on_test=0, li_questions='',
                             li_answers='', date=dt.datetime.now().strftime('%d.%m.%Y  %H:%M'), age='None',
                             gender='None', city='None')


@dp.message_handler(commands=['help'], state='*')
async def cmd_help(message: types.Message) -> None:
    await message.answer(text=HELP_COMMAND, parse_mode='HTML')
    await message.delete()


@dp.message_handler(commands=['commands'], state='*')
async def cmd_commands(message: types.Message) -> None:
    await message.answer(text=ALL_COMMANDS_COMMAND, parse_mode='HTML')
    await message.delete()


@dp.message_handler(commands=['stop'], state='*')
async def cmd_stop(message: types.Message) -> None:
    await message.answer(text='Вы точно хотите больше не получать слов?', reply_markup=ikb_study_stop)
    await message.delete()


@dp.message_handler(commands=['test'], state='*')
async def cmd_test(message: types.Message):
    #  со словами the, a, an могут быть проблемы!!!
    li_answers, li_questions = await get_words_for_test(await get_number(message.from_user.id))
    await edit_li_answers(message.from_user.id, '='.join(li_answers))
    await edit_li_questions(message.from_user.id, '='.join(li_questions))
    await send_words_for_test(message, message.from_user.id, li_answers.copy(), li_questions.copy())
    await message.delete()


@dp.message_handler(commands=['statistics'], state='*')
async def cmd_test(message: types.Message):
    if int(await get_all_tests(message.from_user.id)) != 0:
        corr_ans_to_all_ans = round(
            int(await get_corr_answers_on_test(message.from_user.id)) / int(await get_all_tests(message.from_user.id)),
            4)
        await message.answer(text=f'<b>Ваша статистика:</b>\n\n'
                                  f'<em>Всего изчуено слов:</em> {await get_number(message.from_user.id)}\n\n'
                                  f'<em>Всего пройденных в тестировании вопросов:</em> '
                                  f'{await get_all_tests(message.from_user.id)}\n\n'
                                  f'Правильность ответов: {corr_ans_to_all_ans * 100}%\n'
                                  f'{"■" * 2 * int(corr_ans_to_all_ans * 10)}'
                                  f'{"□" * (20 - 2 * int(corr_ans_to_all_ans * 10))}\n',
                             parse_mode='HTML')
    else:
        await message.answer(text=f'<b>Ваша статистика:</b>\n\n'
                                  f'<em>Всего изчуено слов:</em> {await get_number(message.from_user.id)}\n\n'
                                  f'<em>Всего пройденных в тестировании вопросов:</em> '
                                  f'{await get_all_tests(message.from_user.id)}\n\n',
                             parse_mode='HTML')
    await message.delete()


@dp.message_handler(commands=['panel'], state='*')
async def admin_panel(message: types.Message):
    await message.delete()
    if int(message.from_user.id) in ADMIN_LIST:
        await message.answer('Админ панель:',  reply_markup=ikb_admin)
    else:
        await message.answer('Нет доступа')


@dp.message_handler(state=AllStates.base_change)
async def admin_base_change(message: types.Message):
    await change_words_for_admin(message.text.split('\n'))
    await edit_db_changes(API_TOKEN)
    await message.answer('Изменения произведены!')
    await AllStates.default.set()


@dp.message_handler(state=AllStates.message_send_users, content_types=['text', 'photo'])
async def admin_message_send_users(message: types.Message):
    if len(message.photo) == 0:
        for user_id in await get_all_users_id_for_admin():
            await bot.send_message(int(user_id[0]), text=message.text)
    else:
        for user_id in await get_all_users_id_for_admin():
            await bot.send_photo(int(user_id[0]), photo=message.photo[0]['file_id'], caption=message.caption)
    await message.answer('Сообщение отправлено!')
    await AllStates.default.set()


@dp.message_handler(state=AllStates.message_send_pre_users, content_types=['text', 'photo'])
async def admin_message_send_pre_users(message: types.Message):
    if len(message.photo) == 0:
        for user_id in await get_all_pre_users_id_for_admin():
            await bot.send_message(int(user_id[0]), text=message.text)
    else:
        for user_id in await get_all_pre_users_id_for_admin():
            await bot.send_photo(int(user_id[0]), photo=message.photo[0]['file_id'], caption=message.caption)
    await message.answer('Сообщение отправлено!')
    await AllStates.default.set()


@dp.message_handler(state=AllStates.message_send_target_get)
async def admin_message_send_target_get(message: types.Message):
    await targeting(message.text)
    users = "\n".join((await get_users()).split('='))
    await message.answer(f'Те, кто попал под данные критерии:\n'
                         f'{users}')
    await message.answer('Теперь отправьте мне сообщение, которое нужно переслать всем этим пользователям', reply_markup=ikb_after_send_back)
    await AllStates.message_send_target_send.set()


@dp.message_handler(state=AllStates.message_send_target_send, content_types=['text', 'photo'])
async def admin_message_send_target_send(message: types.Message):
    li = (await get_users()).split('=')
    if len(message.photo) == 0:
        for user_id in li:
            await bot.send_message(int(user_id), text=message.text)
    else:
        for user_id in li:
            await bot.send_photo(int(user_id), photo=message.photo[0]['file_id'], caption=message.caption)
    await message.answer('Сообщение отправлено!')
    await AllStates.default.set()


@dp.message_handler(state=AllStates.message_send_all, content_types=['text', 'photo'])
async def admin_message_all(message: types.Message):
    li = list(set(await get_all_users_id_for_admin() + await get_all_pre_users_id_for_admin()))
    if len(message.photo) == 0:
        for user_id in li:
            await bot.send_message(int(user_id[0]), text=message.text)
    else:
        for user_id in li:
            await bot.send_photo(int(user_id[0]), photo=message.photo[0]['file_id'], caption=message.caption)
    await message.answer('Сообщение отправлено!')
    await AllStates.default.set()


@dp.message_handler(state=AllStates.channel_link_change)
async def admin_channel_link_change(message: types.Message):
    number, channel_link = tuple(message.text.strip().split())
    await edit_channel(number, '.', '.', '.')
    await edit_channel_link(number, channel_link)
    await message.answer('Теперь перешлите в этот чат любое сообщение из этого канала!')
    await edit_admin_channel_number(number)
    await AllStates.channel_id_change.set()


@dp.message_handler(state=AllStates.channel_id_change)
async def admin_channel_id_change(message: types.Message):
    channel_id, channel_name, number = message.forward_from_chat.id, message.forward_from_chat.title, await get_admin_channel_number()
    await edit_channel_id(number, channel_id)
    await edit_channel_title(number, channel_name)
    await message.answer(f'Отлично! Канал "{channel_name}" зарегистрирован.')
    await AllStates.default.set()


@dp.message_handler(state=AllStates.hi_message)
async def admin_channel_hi_message_edit(message: types.Message):
    await edit_hi_message(hi_message=message.text, number=await get_admin_channel_number())
    await AllStates.default.set()
    await message.answer('Изменения произведены!')


@dp.message_handler(state=AllStates.city)
async def msg_city(message: types.Message):
    await edit_city(message.from_user.id, (''.join(message.text.strip().split())).lower().capitalize())
    text = 'Чтобы продолжить работу, подпишитесь на:\n\n'
    links = await get_channel_links()
    for number in range(len(links)):
        text += f'{number + 1}. {links[number]}\n\n'
    await message.answer(text=text, reply_markup=ikb_check_sub)


@dp.message_handler(state='*')
async def msg_handler(message: types.Message):
    await message.answer(text='Чтобы увидеть список команд бота, нажмите <b>/commands</b>',
                         parse_mode='HTML')
    print(message)


@dp.callback_query_handler(lambda callback_query: callback_query.data.startswith('gender'), state='*')
async def cb_gender(callback: types.CallbackQuery) -> None:
    await edit_gender(callback.from_user.id, callback.data.split('_')[1])
    await callback.message.edit_text(text='Теперь укажите свой возраст:', reply_markup=ikb_age)


@dp.callback_query_handler(lambda callback_query: callback_query.data.startswith('age'), state='*')
async def cb_age(callback: types.CallbackQuery) -> None:
    await edit_age(callback.from_user.id, callback.data.split('_')[1])
    await callback.message.edit_text(text='Отлично! Теперь напишите мне в чат свой город')
    await AllStates.city.set()


@dp.callback_query_handler(lambda callback_query: callback_query.data.startswith('admin_after_base'),
                           state='*')
async def cb_admin_after_base(callback: types.CallbackQuery) -> None:
    await callback.answer()
    if callback.data.startswith('admin_after_base_words'):
        await xlsx_words()
        await callback.message.edit_text(text='Лучше открывать на ПК')
        await bot.send_document(chat_id=callback.message.chat.id, document=open("Слова.xlsx", 'rb'))
    elif callback.data.startswith('admin_after_base_change'):
        await callback.message.edit_text(text='Чтобы что-либо изменить - напишите в формате:\n\n'
                                              '"Номер: слово [транскрипция] - перевод"\n\n'
                                              'Например, изменение слова под номером 123 на новое (старое пропадает):\n'
                                              '123: character [ ˈkær.ək.tə r] - персонаж / характер\n\n'
                                              'Например, добавление нового слова в список слов (номер слова больше '
                                              'последнего номера в списке):\n'
                                              '1234: ring [ rɪŋ ] - кольцо\n',
                                         reply_markup=ikb_after_base_back)
        await AllStates.base_change.set()
    elif callback.data.startswith('admin_after_base_back'):
        await callback.message.edit_text(text='Что именно нужно сделать?', reply_markup=ikb_after_base)
        await AllStates.default.set()


@dp.callback_query_handler(lambda callback_query: callback_query.data.startswith('admin_after_requests'), state='*')
async def cb_admin_after_requests(callback: types.CallbackQuery) -> None:
    state = callback.data.split('_')[-1]
    await edit_requests(api_token=API_TOKEN, changing=state)
    word = 'принимает' if state == 'accept' else 'отклоняет'
    if word != 'принимает':
        word = 'игнорирует' if state == 'nothing' else 'отклоняет'
    await callback.message.edit_text(f'Успешно! Теперь бот {word} все заявки на вступление в канал.')


@dp.callback_query_handler(lambda callback_query: callback_query.data.startswith('admin_after_channel'), state='*')
async def cb_admin_after_channel(callback: types.CallbackQuery) -> None:
    if callback.data.startswith('admin_after_channel_get'):
        text = 'Все каналы:\n\n'
        for number in range(1, 10000):
            if await check_channel_number(number):
                text += f'{number} {await get_channel_title(number)} {await get_channel_link(number)}\n\n'
        await callback.message.edit_text(text=text, reply_markup=ikb_after_channel_back)
    elif callback.data.startswith('admin_after_channel_edit'):
        await callback.message.edit_text(text='Напишите номер канала, который хотите изменить'
                                              ' (если добавляете канал, то следующий за последним существующим каналом '
                                              'номер) и сслылку на канал без сторонних знаков в формате:\n'
                                              'Номер ссылка\n\n'
                                              'Например:\n'
                                              '1 https://t.me/+5BWleT4H0GNiMTYy', reply_markup=ikb_after_channel_back)
        await AllStates.channel_link_change.set()
    elif callback.data.startswith('admin_after_channel_delete'):
        await delete_last_channel()
        await callback.message.edit_text(text='Последний канал успешно удалён!', reply_markup=ikb_after_channel_back)
    elif callback.data.startswith('admin_after_channel_back'):
        await callback.message.edit_text(text='Что именно нужно сделать?', reply_markup=ikb_after_channel)
        await AllStates.default.set()


@dp.callback_query_handler(lambda callback_query: callback_query.data.startswith('admin_after_hi_message_number'), state='*')
async def cb_admin_after_send(callback: types.CallbackQuery) -> None:
    if callback.data.startswith('admin_after_hi_message_number_edit'):
        await edit_admin_channel_number(callback.data.split('_')[-1])
        await callback.message.edit_text('Отправьте сообщение, которое должно стать приветственным для этого канала')
        await AllStates.hi_message.set()
    elif callback.data.startswith('admin_after_hi_message_number_get'):
        await callback.message.edit_text(text=f'Приветственное сообщение для канала "{await get_channel_title(callback.data.split("_")[-1])}":\n\n{await get_hi_message(callback.data.split("_")[-1])}')


@dp.callback_query_handler(lambda callback_query: callback_query.data.startswith('admin_after_hi_message'), state='*')
async def cb_admin_after_send(callback: types.CallbackQuery) -> None:
    if callback.data.startswith('admin_after_hi_message_get'):
        await callback.message.edit_text(text='Приветственное сообщение какого канала нужно показать?', reply_markup=await ikb_after_hi_message_get())
    elif callback.data.startswith('admin_after_hi_message_edit'):
        await callback.message.edit_text(text='Приветственное сообщение какого канала нужно изменить?', reply_markup=await ikb_after_hi_message_edit())


@dp.callback_query_handler(lambda callback_query: callback_query.data.startswith('admin_after_send'), state='*')
async def cb_admin_after_send(callback: types.CallbackQuery) -> None:
    if callback.data.startswith('admin_after_send_all'):
        await callback.message.edit_text('Отправьте сообщение, которое нужно переслать всем пользователям',
                                       reply_markup=ikb_after_send_back)
        await AllStates.message_send_all.set()
    elif callback.data.startswith('admin_after_send_pre_users'):
        await callback.message.edit_text('Отправьте сообщение, которое нужно переслать пользователям, подавшим заявку на вступление в канал',
                                         reply_markup=ikb_after_send_back)
        await AllStates.message_send_pre_users.set()
    elif callback.data.startswith('admin_after_send_users'):
        await callback.message.edit_text('Отправьте сообщение, которое нужно переслать пользователям бота',
                                         reply_markup=ikb_after_send_back)
        await AllStates.message_send_users.set()
    elif callback.data.startswith('admin_after_send_target'):
        await callback.message.edit_text(text=TEXT_FOR_ADMIN_SEND_MESSAGE, reply_markup=ikb_after_send_back)
        await AllStates.message_send_target_get.set()
    elif callback.data.startswith('admin_after_send_back'):
        await callback.message.edit_text(text='Кому нужно отправить сообщение?', reply_markup=ikb_after_send)
        await AllStates.default.set()


@dp.callback_query_handler(lambda callback_query: callback_query.data.startswith('admin'), state='*')
async def cb_admin(callback: types.CallbackQuery) -> None:
    await callback.answer()
    if callback.data.startswith('admin_users'):
        await callback.message.edit_text(text=f'На данный момент в боте пользователей: {await count_users_for_admin()}\n'
                                           f'Из них подписчиков: {await count_subscribed_users_for_admin(bot)}',
                                        reply_markup=ikb_after_users)
    elif callback.data.startswith('admin_after_users'):
        await xlsx_users(bot)
        await callback.message.edit_text(text='Таблица со всеми пользователями бота:')
        await bot.send_document(chat_id=callback.message.chat.id, document=open("Пользователи.xlsx", 'rb'))
    elif callback.data.startswith('admin_after_id_users'):
        await txt_users_id()
        await callback.message.edit_text(text='ID всех пользователей:')
        await bot.send_document(chat_id=callback.message.chat.id, document=open("users_id.txt", 'rb'))
    elif callback.data.startswith('admin_base'):
        await callback.message.edit_text(text='Что именно нужно сделать?', reply_markup=ikb_after_base)
    elif callback.data.startswith('admin_channel'):
        await callback.message.edit_text(text='Что именно нужно сделать?', reply_markup=ikb_after_channel)
    elif callback.data.startswith('admin_requests'):
        await callback.message.edit_text(text='Какое действие должен выполнять бот с поступающими на вступление в канал заявками?', reply_markup=ikb_after_requests)
    elif callback.data.startswith('admin_send'):
        await callback.message.edit_text(text='Кому нужно отправить сообщение?', reply_markup=ikb_after_send)
    elif callback.data.startswith('admin_hi_message'):
        await callback.message.edit_text(text='Что именно нужно сделать?', reply_markup=ikb_after_hi_message)
    elif callback.data.startswith('admin_back'):
        await callback.message.edit_text(text='Админ панель', reply_markup=ikb_admin)
        await AllStates.default.set()


@dp.callback_query_handler(lambda callback_query: callback_query.data.startswith('answer'), state='*')
async def cb_test(callback: types.CallbackQuery) -> None:
    if callback.data.startswith('answer_correct_'):
        await callback.answer('Ответ верный!')
        await edit_corr_answers_on_test(callback.from_user.id,
                                        int(await get_corr_answers_on_test(callback.from_user.id)) + 1)
        await edit_all_tests(callback.from_user.id,
                                        int(await get_all_tests(callback.from_user.id)) + 1)
        addition_to_answer_emoji = '✅✅✅✅✅'
        await callback.message.edit_text(
            text=f'Ответ: {callback.data.split("_")[2].capitalize()}\nВаш ответ: {callback.data.split("_")[3].capitalize()}\n{addition_to_answer_emoji}')
        await send_words_for_test(callback.message, callback.from_user.id, list(await get_li_answers(callback.from_user.id)), list(await get_li_questions(callback.from_user.id)))
    elif callback.data.startswith('answer_wrong_'):
        await callback.answer('Ответ неверный!')
        await edit_all_tests(callback.from_user.id,
                             await get_all_tests(callback.from_user.id) + 1)
        addition_to_answer_emoji = '❌❌❌❌❌'
        await callback.message.edit_text(
            text=f'Ответ: {callback.data.split("_")[2].capitalize()}\nВаш ответ: {callback.data.split("_")[3].capitalize()}\n{addition_to_answer_emoji}')
        await send_words_for_test(callback.message, callback.from_user.id, list(await get_li_answers(callback.from_user.id)), list(await get_li_questions(callback.from_user.id)))
    elif callback.data.startswith('answer_stop'):
        await edit_li_answers(callback.from_user.id, '')
        await edit_li_questions(callback.from_user.id, '')
        await callback.answer('Тестирование остановлено!')
        await callback.message.edit_text('Если хотите снова протестировать свои знания - нажмите /test')


@dp.callback_query_handler(state='*')
async def cb_handler(callback: types.CallbackQuery) -> None:
    if callback.data == 'study' and await get_flag_of_start_work(callback.from_user.id) == 'True':
            await edit_flag_of_start_work(callback.from_user.id, 'False')
            await callback.answer('Вы начали процесс изучения языка', show_alert=True)
            await callback.message.edit_text(text='Обучение начато!')
            while await get_flag(callback.from_user.id) == 'True':
                await send_words(callback.message, bot, await get_number(callback.from_user.id))
                await edit_number(callback.from_user.id, int(await get_number(callback.from_user.id)) + 5)
                await asyncio.sleep(86400)
            await edit_flag(callback.from_user.id, 'True')
    elif callback.data == 'study' and await get_flag_of_start_work(callback.from_user.id) == 'False':
        await callback.answer('Обучение уже идёт!', show_alert=True)
        await callback.message.edit_text(text='Обучение уже идёт!')
    elif (callback.data == 'stop_yes' or callback.data == 'stop_no') and await get_flag_of_start_work(
            callback.from_user.id) == 'True':
        await callback.answer()
        await callback.message.edit_text(text='Вы ещё не начали учиться!', reply_markup=ikb_study_start)
    elif callback.data == 'stop_yes' and await get_flag_of_start_work(callback.from_user.id) == 'False':
        await edit_flag(callback.from_user.id, 'False')
        await callback.answer('Обучение остановлено!')
        await edit_flag_of_start_work(callback.from_user.id, 'True')
        await callback.message.edit_text(text='Вы всегда можете возобновить работу бота!', reply_markup=ikb_study_start)
    elif callback.data == 'stop_no' and await get_flag_of_start_work(callback.from_user.id) == 'False':
        await callback.answer('Остановка обучения отменена!')
        await callback.message.edit_text(text='Вы сделали правильный выбор!')
    elif callback.data == 'check':
        if await check_subscribe_user(bot, callback.from_user.id):
            await callback.message.edit_text(text='Теперь Вы можете начать обучение!', reply_markup=ikb_study_start)
        else:
            text = 'Нет, Вы не подписались. Для продолжения работы бота нужно подписаться на:'
            links = await get_channel_links()
            for number in range(len(links)):
                text += f'{number + 1}. {links[number]}\n\n'
            await callback.message.edit_text(text=text, reply_markup=ikb_check_sub)


@dp.chat_join_request_handler()
async def join_request(update: types.ChatJoinRequest):
    channel_id = update.chat.id
    number = ''
    for num in range(1, 10000):
        if str(await get_channel_id(num)) == str(channel_id):
            number = num
            break
    await bot.send_message(chat_id=update.from_user.id, text=await get_hi_message(number))
    await create_pre_profile(user_id=update.from_user.id, user_name=update.from_user.username, date=dt.datetime.now().strftime('%d.%m.%Y  %H:%M'))
    change = await get_requests(API_TOKEN)
    if change == 'accept':
        await update.approve()
    elif change == 'decline':
        await update.decline()


@dp.errors_handler(exception=BotBlocked)
async def error_bot_blocked(update: types.update, exception: BotBlocked) -> bool:
    print('Never say never because we are blocked')
    return True


if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True, on_startup=on_startup)