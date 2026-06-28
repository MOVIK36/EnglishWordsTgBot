import sqlite3 as sq
from constants import API_TOKEN
import asyncio  #  для проверки может понадобиться


async def db_start():
    global db, cur

    db = sq.connect('english_users.db') # DATABASE!!!
    cur = db.cursor()

    cur.execute("CREATE TABLE IF NOT EXISTS profile(user_id TEXT PRIMARY KEY, user_name TEXT, flag TEXT, "
                "flag_of_start_work TEXT, number TEXT, all_tests TEXT, corr_answers_on_test TEXT, li_answers TEXT, "
                "li_questions TEXT, gender TEXT, age TEXT, city TEXT, date TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS pre_profile(user_id TEXT PRIMARY KEY, user_name TEXT, date TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS admin(api_token TEXT PRIMARY KEY, db_changes TEXT, requests TEXT, channel_number TEXT, users TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS channels(number TEXT PRIMARY KEY, channel_id TEXT, channel_link TEXT, channel_title TEXT, hi_message TEXT)")

    # Помещение в admin данных, которые уже известны
    flag = cur.execute('SELECT 1 FROM admin WHERE api_token == "{key}"'.format(
        key=API_TOKEN)).fetchone()
    if not flag:
        cur.execute("INSERT INTO admin VALUES(?, ?, ?, ?, ?)",
                    (API_TOKEN, 'No', 'nothing', '0', 'None'))
    db.commit()


"""
PROFILE
"""


async def create_profile(user_id, user_name, flag, flag_of_start_work, number, all_tests, corr_answers_on_test, li_questions, li_answers, gender, age, city, date):
    user = cur.execute('SELECT 1 FROM profile WHERE user_id == "{key}"'.format(key=user_id)).fetchone()
    if not user:
        cur.execute("INSERT INTO profile VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (user_id, user_name, flag, flag_of_start_work, int(number), int(all_tests), int(corr_answers_on_test), li_answers, li_questions, gender, age, city, date))
        db.commit()


async def check_user(user_id) -> bool:  # Если пользователь есть в бд, то возвращает True
    user = cur.execute('SELECT 1 FROM profile WHERE user_id == "{key}"'.format(key=user_id)).fetchone()
    if not user:
        return False
    return True


async def delete_user(user_id):
    db = sq.connect('english_users.db') # DATABASE!!!
    cur = db.cursor()
    cur.execute('DELETE FROM profile WHERE user_id = ?', (str(user_id),))
    db.commit()


async def count_users_for_admin():
    result = cur.execute('SELECT COUNT(*) FROM profile').fetchone()
    return result[0]


async def get_all_users_id_for_admin() -> list:
    num = int(await count_users_for_admin())
    return cur.execute('SELECT user_id FROM profile').fetchmany(num)


async def get_all_users_name_for_admin() -> list:
    num = int(await count_users_for_admin())
    return cur.execute('SELECT user_name FROM profile').fetchmany(num)


async def edit_flag(user_id, flag):
    cur.execute('UPDATE profile SET flag = ? WHERE user_id = ?', (flag, user_id))
    db.commit()


async def edit_flag_of_start_work(user_id, flag_of_start_work):
    cur.execute('UPDATE profile SET flag_of_start_work = ? WHERE user_id = ?', (flag_of_start_work, user_id))
    db.commit()


async def edit_gender(user_id, gender):
    cur.execute('UPDATE profile SET gender = ? WHERE user_id = ?', (gender, user_id))
    db.commit()


async def edit_age(user_id, age):
    cur.execute('UPDATE profile SET age = ? WHERE user_id = ?', (age, user_id))
    db.commit()


async def edit_city(user_id, city):
    cur.execute('UPDATE profile SET city = ? WHERE user_id = ?', (city, user_id))
    db.commit()


async def edit_number(user_id, number):
    cur.execute('UPDATE profile SET number = ? WHERE user_id = ?', (int(number), user_id))
    db.commit()


async def edit_all_tests(user_id, all_tests):
    cur.execute('UPDATE profile SET all_tests = ? WHERE user_id = ?', (int(all_tests), user_id))
    db.commit()


async def edit_corr_answers_on_test(user_id, corr_answers_on_test):
    cur.execute('UPDATE profile SET corr_answers_on_test = ? WHERE user_id = ?', (int(corr_answers_on_test), user_id))
    db.commit()


async def edit_li_answers(user_id, li_answers):
    cur.execute('UPDATE profile SET li_answers = ? WHERE user_id = ?', (li_answers, user_id))
    db.commit()


async def edit_li_questions(user_id, li_questions):
    cur.execute('UPDATE profile SET li_questions = ? WHERE user_id = ?', (li_questions, user_id))
    db.commit()


async def get_flag(user_id) -> tuple:
    return [el for el in cur.execute('SELECT flag FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]


async def get_user_name(user_id) -> tuple:
    return [el for el in cur.execute('SELECT user_name FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]


async def get_flag_of_start_work(user_id) -> str:
    return [el for el in cur.execute('SELECT flag_of_start_work FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]


async def get_gender(user_id) -> str:
    return [el for el in cur.execute('SELECT gender FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]


async def get_age(user_id) -> str:
    return [el for el in cur.execute('SELECT age FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]


async def get_city(user_id) -> str:
    return [el for el in cur.execute('SELECT city FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]


async def get_number(user_id) -> int:
    return int([el for el in cur.execute('SELECT number FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0])


async def get_all_tests(user_id) -> int:
    return int([el for el in cur.execute('SELECT all_tests FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0])


async def get_corr_answers_on_test(user_id) -> int:
    return int([el for el in cur.execute('SELECT corr_answers_on_test FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0])


async def get_li_answers(user_id) -> list:
    return ([el for el in cur.execute('SELECT li_answers FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]).split('=')


async def get_li_questions(user_id) -> list:
    return ([el for el in cur.execute('SELECT li_questions FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]).split('=')


async def get_user_info_for_xlsx(user_id) -> list:
    gender = [el for el in cur.execute('SELECT gender FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]
    age = [el for el in cur.execute('SELECT age FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]
    city = [el for el in cur.execute('SELECT city FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]
    date = [el for el in cur.execute('SELECT date FROM profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]
    return [gender, age, city, date]


"""
PRE_PROFILE
"""


async def create_pre_profile(user_id, user_name, date) -> None:
    user = cur.execute('SELECT 1 FROM pre_profile WHERE user_id == "{key}"'.format(key=user_id)).fetchone()
    if not user:
        cur.execute("INSERT INTO pre_profile VALUES(?, ?, ?)", (user_id, user_name, date))
        db.commit()


async def delete_pre_user(user_id) -> None:
    db = sq.connect('english_users.db') # DATABASE!!!
    cur = db.cursor()
    cur.execute('DELETE FROM pre_profile WHERE user_id = ?', (str(user_id),))
    db.commit()


async def get_pre_user_name(user_id) -> str:
    return [el for el in cur.execute('SELECT user_name FROM pre_profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]


async def get_pre_user_date(user_id) -> str:
    return [el for el in cur.execute('SELECT date FROM pre_profile WHERE user_id == "{key}"'.format(key=user_id))][0][0]


async def count_pre_users_for_admin() -> str:
    result = cur.execute('SELECT COUNT(*) FROM pre_profile').fetchone()
    return result[0]


async def get_all_pre_users_id_for_admin() -> list:
    num = int(await count_pre_users_for_admin())
    return cur.execute('SELECT user_id FROM pre_profile').fetchmany(num)


"""
ADMIN
"""


# async def get_chat_to_check(api_token):
#     return [el for el in cur.execute('SELECT chat_id FROM admin WHERE api_token == "{key}"'.format(key=api_token))][0][0]
#
#
# async def get_link(api_token):
#     return [el for el in cur.execute('SELECT link FROM admin WHERE api_token == "{key}"'.format(key=api_token))][0][0]


async def get_requests(api_token) -> str:
    return [el for el in cur.execute('SELECT requests FROM admin WHERE api_token == "{key}"'.format(key=api_token))][0][0]


async def get_users() -> str:
    return [el for el in cur.execute('SELECT users FROM admin WHERE api_token == "{key}"'.format(key=API_TOKEN))][0][0]



async def get_admin_channel_number() -> str:
    return [el for el in cur.execute('SELECT channel_number FROM admin WHERE api_token == "{key}"'.format(key=API_TOKEN))][0][0]


# async def edit_chat_to_check(api_token, new_chat_id):
#     cur.execute('UPDATE admin SET chat_id = ? WHERE api_token = ?', (new_chat_id, api_token))
#     db.commit()
#
#
# async def edit_link(api_token, new_link):
#     cur.execute('UPDATE admin SET link = ? WHERE api_token = ?', (new_link, api_token))
#     db.commit()


async def edit_db_changes(api_token) -> None:
    cur.execute('UPDATE admin SET db_changes = ? WHERE api_token = ?', ('yes', api_token))
    db.commit()


async def edit_users(users) -> None:
    cur.execute('UPDATE admin SET users = ? WHERE api_token = ?', (users, API_TOKEN))
    db.commit()


async def edit_requests(api_token, changing) -> None:
    cur.execute('UPDATE admin SET requests = ? WHERE api_token = ?', (changing, api_token))
    db.commit()


async def edit_admin_channel_number(channel_number) -> None:
    cur.execute('UPDATE admin SET channel_number = ? WHERE api_token = ?', (channel_number, API_TOKEN))
    db.commit()


"""
CHANNELS
"""


async def check_channel_number(number) -> bool:  # Если такого номера нет, то возвращает False
    flag = cur.execute('SELECT 1 FROM channels WHERE number == "{key}"'.format(key=number)).fetchone()
    db.commit()
    if not flag:
        return False
    return True


async def get_channel_link(number) -> str:
    return [el for el in cur.execute('SELECT channel_link FROM channels WHERE number == "{key}"'.format(key=number))][0][0]


async def get_channel_title(number) -> str:
    return [el for el in cur.execute('SELECT channel_title FROM channels WHERE number == "{key}"'.format(key=number))][0][0]


async def get_channel_links() -> list:
    li = []
    for number in range(1, 10000):
        if await check_channel_number(number):
            li.append(await get_channel_link(number))
        else:
            return li


async def get_channel_id(number) -> str:
    return [el for el in cur.execute('SELECT channel_id FROM channels WHERE number == "{key}"'.format(key=number))][0][0]


async def get_hi_message(number) -> str:
    return [el for el in cur.execute('SELECT hi_message FROM channels WHERE number == "{key}"'.format(key=number))][0][0]


async def get_channel(number) -> list:
    return [await get_channel_id(number), await get_channel_link(number)]


async def get_channels() -> list:
    li = []
    for number in range(1, 10000):
        if await check_channel_number(number):
            li.append(await get_channel(number))
        else:
            return li


async def edit_channel_link(number, channel_link) -> None:
    cur.execute('UPDATE channels SET channel_link = ? WHERE number = ?', (channel_link, number))
    db.commit()


async def edit_channel_title(number, channel_link) -> None:
    cur.execute('UPDATE channels SET channel_title = ? WHERE number = ?', (channel_link, number))
    db.commit()


async def edit_channel_id(number, channel_id) -> None:
    cur.execute('UPDATE channels SET channel_id = ? WHERE number = ?', (channel_id, number))
    db.commit()


async def edit_hi_message(number, hi_message) -> None:
    cur.execute('UPDATE channels SET hi_message = ? WHERE number = ?', (hi_message, number))
    db.commit()


async def edit_channel(number, channel_id, channel_link, channel_title) -> None:
    flag = cur.execute('SELECT 1 FROM channels WHERE number == "{key}"'.format(key=number)).fetchone()
    if not flag:
        cur.execute("INSERT INTO channels VALUES(?, ?, ?, ?, ?)", (number, channel_id, channel_link, channel_title, 'Заявка на вступление в канал отправлена!\nСкоро она будет одобрена, и Вы сможете пользоваться всем функционалом бота.'))
    else:
        await edit_channel_id(number, channel_id)
        await edit_channel_link(number, channel_link)
        await edit_channel_title(number, channel_title)
    db.commit()


async def delete_last_channel() -> None:
    for number in range(1, 10000):
        if await check_channel_number(number):
            continue
        else:
            cur.execute('DELETE FROM channels WHERE number = ?', (number - 1,))
            db.commit()


# async def main():
#     db = sq.connect('english_users.db') # DATABASE!!!
#     cur = db.cursor()
#     # cur.execute('DROP TABLE admin') # Для удаления таблицы
#     # cur.execute('DELETE FROM profile WHERE user_id = ?', (str('6759083667'),)) # Для удаления строки в таблице
#     db.commit()
#
#     #  !!!ЭТОТ КОД ДЛЯ ПРОВЕРКИ РАБОТЫ!!!
#
# asyncio.run(main())