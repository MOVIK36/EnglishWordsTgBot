from aiogram.types import ReplyKeyboardMarkup, ReplyKeyboardRemove, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from sqlite import get_channel_title, check_channel_number


ikb_study_start = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Начать обучение!', callback_data='study')]])
ikb_study_stop = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Да', callback_data='stop_yes'), InlineKeyboardButton(text='Нет', callback_data='stop_no')]])
ikb_check_sub = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Я подписан(а). Проверить!', callback_data='check')]])
ikb_gender = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Мужской', callback_data='gender_male')],
    [InlineKeyboardButton(text='Женский', callback_data='gender_female')]])
ikb_age = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='0-18', callback_data='age_0-18')],
    [InlineKeyboardButton(text='19-35', callback_data='age_19-35')],
    [InlineKeyboardButton(text='36-55', callback_data='age_36-55')],
    [InlineKeyboardButton(text='56+', callback_data='age_56+')]])
ikb_admin = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='База слов', callback_data='admin_base')],
    [InlineKeyboardButton(text='Пользователи', callback_data='admin_users')],
    [InlineKeyboardButton(text='Приветственное сообщение', callback_data='admin_hi_message')],
    [InlineKeyboardButton(text='Канал для проверки подписок', callback_data='admin_channel')],
    [InlineKeyboardButton(text='Действие с заявками на вступление', callback_data='admin_requests')],
    [InlineKeyboardButton(text='Отправить сообщение всем пользователям', callback_data='admin_send')]])

ikb_after_base = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Показать все слова', callback_data='admin_after_base_words')],
    [InlineKeyboardButton(text='Изменить/добавить слова', callback_data='admin_after_base_change')],
    [InlineKeyboardButton(text='Назад', callback_data='admin_back')]])
ikb_after_users = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Информацияя о пользователях xlsx', callback_data='admin_after_users')],
    [InlineKeyboardButton(text='ID пользователей txt', callback_data='admin_after_id_users')],
    [InlineKeyboardButton(text='Назад', callback_data='admin_back')]])
ikb_after_requests = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Принимать все заявки', callback_data='admin_after_requests_accept')],
    [InlineKeyboardButton(text='Отклонять все заявки', callback_data='admin_after_requests_decline')],
    [InlineKeyboardButton(text='Игнорировать все заявки', callback_data='admin_after_requests_nothing')],
    [InlineKeyboardButton(text='Назад', callback_data='admin_back')]])
ikb_after_send = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Всем', callback_data='admin_after_send_all')],
    [InlineKeyboardButton(text='Только пользователям бота', callback_data='admin_after_send_pre_users')],
    [InlineKeyboardButton(text='Только подавшим заявку на вступление', callback_data='admin_after_send_users')],
    [InlineKeyboardButton(text='По своим критериям', callback_data='admin_after_send_target')],
    [InlineKeyboardButton(text='Назад', callback_data='admin_back')]])
ikb_after_channel = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Получить текущие каналы', callback_data='admin_after_channel_get')],
    [InlineKeyboardButton(text='Изменить/добавить канал', callback_data='admin_after_channel_edit')],
    [InlineKeyboardButton(text='Удалить последний канал', callback_data='admin_after_channel_delete')],
    [InlineKeyboardButton(text='Назад', callback_data='admin_back')]])
ikb_after_hi_message = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Показать приветственное сообщение', callback_data='admin_after_hi_message_get')],
    [InlineKeyboardButton(text='Изменить приветственное сообщение', callback_data='admin_after_hi_message_edit')],
    [InlineKeyboardButton(text='Назад', callback_data='admin_back')]])


ikb_back = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Назад', callback_data='admin_back')]])
ikb_after_base_back = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Назад', callback_data='admin_after_base_back')]])
ikb_after_send_back = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Назад', callback_data='admin_after_send_back')]])
ikb_after_channel_back = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Назад', callback_data='admin_after_channel_back')]])


async def ikb_after_hi_message_edit():
    ikb = InlineKeyboardMarkup()
    for number in range(1, 10000):
        if await check_channel_number(number):
            ikb.add(InlineKeyboardButton(text=await get_channel_title(number), callback_data=f'admin_after_hi_message_number_edit_{number}'))
        else:
            return ikb


async def ikb_after_hi_message_get():
    ikb = InlineKeyboardMarkup()
    for number in range(1, 10000):
        if await check_channel_number(number):
            ikb.add(InlineKeyboardButton(text=await get_channel_title(number), callback_data=f'admin_after_hi_message_number_get_{number}'))
        else:
            return ikb