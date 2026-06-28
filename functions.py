from constants import WORDS, WORDS_FOR_TEST
from random import sample, choice
from sqlite import (db_start, edit_li_answers, edit_li_questions, get_all_users_name_for_admin, get_number,
                    get_all_users_id_for_admin, get_channel_id, check_channel_number, get_user_info_for_xlsx,
                    get_age, get_city, get_gender, edit_users)
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


async def on_startup(_) -> None:
    print('Бот начал работу!')
    await db_start()


async def send_words(message, bot, n) -> None:
    answer, count = '', 1
    for i in range(n, n + 5, 1):
        answer += f"{count}. <b>{WORDS[i + 1][0].strip()}</b> {WORDS[i + 1][1].strip()} -- <em>{WORDS[i + 1][2].strip()}</em>\n\n"
        count += 1
    await bot.send_message(chat_id=message.chat.id, text=answer, parse_mode='HTML')


async def get_words_for_test(n) -> tuple:
    count, li_answers = 0, []
    for el in WORDS.values():
        if count == n:
            break
        count += 1
        li_answers.append(list(el)[0].strip())
    li_answers = sample(li_answers, k=n)
    li_questions = [WORDS_FOR_TEST[el] for el in li_answers]
    return li_answers, li_questions


async def send_words_for_test(message, user_id, li_answers, li_questions) -> None:
    if len(li_answers) >= 5 and len(li_questions) >= 5:
        ans, que = li_answers.pop(0), li_questions.pop(0)
        n, li, regulator, ikb_test = choice(range(5)), [], 0, InlineKeyboardMarkup()
        li = list(sample(li_answers, k=4))
        for j in range(5):
            if j == n:
                regulator = 1
                ikb_test.add(InlineKeyboardButton(ans.capitalize(), callback_data=f'answer_correct_{ans}_{ans}'))
            else:
                ikb_test.add(InlineKeyboardButton(li[j - regulator].capitalize(), callback_data=f'answer_wrong_{ans}_{li[j - regulator]}'))
        ikb_test.add(InlineKeyboardButton(text='Остановить тестирование', callback_data=f'answer_stop'))
        await edit_li_answers(user_id, '='.join(li_answers))
        await edit_li_questions(user_id, '='.join(li_questions))
        await message.answer(text=f'Как будет "{que.capitalize()}" на английском языке?', reply_markup=ikb_test)
    elif len(li_answers) == 0 and len(li_questions) == 0:
        return
    elif len(li_answers) < 5 and len(li_questions) < 5:
        await message.answer(text='Тестирование завершено, слова закончились. Если хотите повторить - нажмите /test')


async def send_all_words_for_admin(callback) -> None:
    res = ''
    for i in range(1, len(WORDS) + 1):
        res += f'{i}: {tuple(WORDS[i])}\n'
        if i % 50 == 0:
            await callback.message.answer(text=res)
            res = ''
    if res != '':
        await callback.message.answer(text=res)


async def change_words_for_admin(li):
    for i in range(len(li)):
        all_word = li[i]
        WORDS[int(all_word[:all_word.index(':')])] = (
            [''.join(all_word[all_word.index(':') + 2:all_word.index('[')]),
             ''.join(all_word[all_word.index('['):all_word.index(']') + 1]), ''.join(all_word[all_word.index(']') + 2:])])


async def check_sub_channel(chat_member) -> bool:
    if chat_member['status'] != 'left':
        return True  # Если человек подписан на канал
    return False


async def check_subscribe_user(bot, user_id) -> bool:
    flag = False
    for number in range(1, 1000):
        if await check_channel_number(number):
            if await check_sub_channel(await bot.get_chat_member(chat_id=await get_channel_id(number), user_id=int(user_id))):  # chat_id - id канала, проверка подписки на который производится
                flag = True
            else:
                flag = False
                break
        else:
            break
    return flag


async def count_subscribed_users_for_admin(bot) -> int:
    sub_users = 0
    for sql_user_id in await get_all_users_id_for_admin():  # sql_user_id -> tuple
        if await check_subscribe_user(bot, sql_user_id[0]):
            sub_users += 1
    return sub_users


async def xlsx_users(bot):  # data в формате [(x, y), (x, y)]
    import xlsxwriter
    names_book = xlsxwriter.Workbook('Пользователи.xlsx')
    names_sheet = names_book.add_worksheet()
    li = await get_all_users_name_for_admin()
    li_id = await get_all_users_id_for_admin()
    for i in range(len(li)):
        if check_subscribe_user(bot, int(li_id[i][0])):
            li[i] = tuple([li[i][0], 'subscribed', await get_number(int(li_id[i][0]))]) + tuple(await get_user_info_for_xlsx(int(li_id[i][0])))
        else:
            li[i] = tuple([li[i][0], 'unsubscribed', await get_number(int(li_id[i][0]))]) + tuple(await get_user_info_for_xlsx(int(li_id[i][0])))
    names_sheet.write(0, 0, 'Пользователь (Тег)')
    names_sheet.write(0, 1, 'Наличие подписки')
    names_sheet.write(0, 2, 'Кол-во изученных слов')
    names_sheet.write(0, 3, 'Пол')
    names_sheet.write(0, 4, 'Возраст')
    names_sheet.write(0, 5, 'Город')
    names_sheet.write(0, 6, 'Дата регистрации')
    for row, (name, sub, num, gender, age, city, date) in enumerate(li):
        names_sheet.write(row + 1, 0, name)
        names_sheet.write(row + 1, 1, sub)
        names_sheet.write(row + 1, 2, num)
        names_sheet.write(row + 1, 3, gender)
        names_sheet.write(row + 1, 4, age)
        names_sheet.write(row + 1, 5, city)
        names_sheet.write(row + 1, 6, date)
    names_book.close()


async def xlsx_words():  # data в формате [(x, y), (x, y)]
    import xlsxwriter
    namesbook = xlsxwriter.Workbook('Слова.xlsx')
    namessheet = namesbook.add_worksheet()
    namessheet.write(0, 0, 'Слово')
    namessheet.write(0, 1, 'Транскрипция')
    namessheet.write(0, 2, 'Перевод')
    for row, (word, transcription, translate) in enumerate(WORDS.values()):
        namessheet.write(row + 1, 0, word)
        namessheet.write(row + 1, 1, transcription)
        namessheet.write(row + 1, 2, translate)
    namesbook.close()


async def txt_users_id():
    li = await get_all_users_id_for_admin()
    file = open('users_id.txt', 'w+')
    for i in range(len(li)):
        file.write(f'{li[i][0]}\n')
    file.close()


async def targeting(message) -> None:
    gender, city, age = 'all', 'all', 'all'
    message = message.split('\n')
    for i in range(len(message)):
        message[i] = message[i].split()
    for el in message:
        if el[0][0] == '1':
            if el[1].lower() == 'муж':
                gender = 'male'
            elif el[1].lower() == 'жен':
                gender = 'female'
        elif el[0][0] == '2':
            city = []
            for elem in el[1:]:
                city.append(elem.lower().capitalize())
        elif el[0][0] == '3':
            age = []
            for elem in el[1:]:
                age.append(elem.lower().capitalize())
    users = []
    for user_id in await get_all_users_id_for_admin():
        user_id = user_id[0]
        if gender != 'all':
            if (await get_gender(user_id)) != gender:
                continue
        if city != 'all':
            if (await get_city(user_id)) not in city:
                continue
        if age != 'all':
            if (await get_age(user_id)) not in age:
                continue
        users.append(str(user_id))
    await edit_users('='.join(users))

