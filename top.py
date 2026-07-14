import telebot
from telebot import types
import time

# ============================================================
# НАСТРОЙКИ
# ============================================================

BOT_TOKEN = "8967986641:AAEhA0RoE-T3iazZHQ6RM6P0roP3EA3KlhM"

# ID канала спонсора (узнай через @getmyid_bot)
# Если спонсора нет — None
SPONSOR_ID = None

# Ссылка на канал спонсора
# Если спонсора нет — None
SPONSOR_LINK = None

# Название спонсора
# Если спонсора нет — None
SPONSOR_NAME = None

# ID твоего канала с нарезками (узнай через @getmyid_bot)
MY_CHANNEL_ID = -1004464116790

# ============================================================
# КОНЕЦ НАСТРОЕК
# ============================================================

bot = telebot.TeleBot(BOT_TOKEN)

# Здесь храним заявки которые ждут одобрения
# Формат {user_id: chat_id}
pending = {}


# ============================================================
# ПРОВЕРКА ПОДПИСКИ НА СПОНСОРА
# ============================================================
def is_subscribed(user_id):
    if SPONSOR_ID is None:
        return True
    try:
        member = bot.get_chat_member(SPONSOR_ID, user_id)
        print(f"[ПРОВЕРКА] Пользователь {user_id} — статус: {member.status}")
        return member.status in ['member', 'administrator', 'creator']
    except Exception as e:
        print(f"[ОШИБКА] {e}")
        return False


# ============================================================
# КОМАНДА /start — приветствие и кнопки
# ============================================================
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    name = message.from_user.first_name
    print(f"[СТАРТ] {name} ID: {user_id}")

    markup = types.InlineKeyboardMarkup()

    if SPONSOR_ID is not None:
        # Кнопка 1 — перейти подписаться на спонсора
        markup.add(types.InlineKeyboardButton(
            text="📢 Подписаться на спонсора",
            url=SPONSOR_LINK
        ))
        # Кнопка 2 — проверить подписку
        markup.add(types.InlineKeyboardButton(
            text="✅ Проверить подписку",
            callback_data="check"
        ))

        bot.send_message(
            user_id,
            f"👋 Приветствуем, {name}!\n\n"
            f"🎬 Для перехода в канал с названиями фильмов и сериалов нужно подписаться на нашего партнера.\n\n"
            f"📌 Для доступа подпишись на *{SPONSOR_NAME}*\n"
            f"После подписки нажми *«Проверить подписку»*",
            reply_markup=markup,
            parse_mode="Markdown"
        )
    else:
        # Если спонсора нет — сразу кнопка проверки
        markup.add(types.InlineKeyboardButton(
            text="✅ Получить доступ",
            callback_data="check"
        ))
        bot.send_message(
            user_id,
            f"👋 Привет, {name}!\n\n"
            f"🎬 Нажми кнопку ниже чтобы получить доступ к каналу!",
            reply_markup=markup
        )


# ============================================================
# КНОПКА "ПРОВЕРИТЬ ПОДПИСКУ"
# Если подписан — одобряем заявку которая висит в pending
# Если не подписан — просим подписаться
# ============================================================
@bot.callback_query_handler(func=lambda call: call.data == "check")
def check(call):
    user_id = call.from_user.id
    print(f"[КНОПКА] Пользователь {user_id} нажал проверить")

    if is_subscribed(user_id):
        # Подписан — проверяем есть ли его заявка в pending
        if user_id in pending:
            chat_id = pending[user_id]
            try:
                # Одобряем заявку
                bot.approve_chat_join_request(chat_id, user_id)
                del pending[user_id]
                print(f"[ОДОБРЕНО] Заявка {user_id} одобрена")

                bot.edit_message_text(
                    "✅ Подписка подтверждена!\n\n"
                    "🎬 Заявка одобрена — добро пожаловать в канал!\n"
                    "Приятного просмотра!",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id
                )
            except Exception as e:
                print(f"[ОШИБКА ОДОБРЕНИЯ] {e}")
                bot.answer_callback_query(
                    call.id,
                    "⚠️ Ошибка при одобрении. Попробуй подать заявку снова.",
                    show_alert=True
                )
        else:
            # Подписан но заявки нет — просим подать заявку
            bot.edit_message_text(
                "✅ Подписка подтверждена!\n\n"
                "Теперь подай заявку на вступление по ссылке канала — "
                "после этого нажми кнопку ещё раз и тебя пустят! 👇",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id
            )
            print(f"[ИНФО] Пользователь {user_id} подписан но заявки нет")
    else:
        # Не подписан — показываем предупреждение
        bot.answer_callback_query(
            call.id,
            f"❌ Ты не подписан на {SPONSOR_NAME}!\n\n"
            f"Подпишись и нажми кнопку снова.",
            show_alert=True
        )
        print(f"[НЕ ПОДПИСАН] Пользователь {user_id}")


# ============================================================
# ОБРАБОТЧИК ЗАЯВОК НА ВСТУПЛЕНИЕ В КАНАЛ
# Когда человек подаёт заявку — сохраняем в pending
# Если подписан — одобряем сразу
# Если нет — сохраняем заявку и просим подписаться
# ============================================================
@bot.chat_join_request_handler()
def handle_join_request(request):
    user_id = request.from_user.id
    chat_id = request.chat.id
    name = request.from_user.first_name
    print(f"[ЗАЯВКА] {name} ID: {user_id}")

    if is_subscribed(user_id):
        # Подписан — одобряем сразу
        try:
            bot.approve_chat_join_request(chat_id, user_id)
            print(f"[ОДОБРЕНО СРАЗУ] {user_id}")
            try:
                bot.send_message(
                    user_id,
                    "✅ Заявка одобрена!\n\n"
                    "🎬 Добро пожаловать в канал! Приятного просмотра!"
                )
            except:
                pass
        except Exception as e:
            print(f"[ОШИБКА] {e}")
    else:
        # Не подписан — сохраняем заявку и просим подписаться
        pending[user_id] = chat_id
        print(f"[ОЖИДАНИЕ] Заявка {user_id} сохранена — ждём подписку")

        markup = types.InlineKeyboardMarkup()

        if SPONSOR_ID is not None:
            markup.add(types.InlineKeyboardButton(
                text="📢 Подписаться на спонсора",
                url=SPONSOR_LINK
            ))

        # Кнопка проверки подписки
        markup.add(types.InlineKeyboardButton(
            text="✅ Проверить подписку",
            callback_data="check"
        ))

        try:
            bot.send_message(
                user_id,
                f"👋 Привет!\n\n"
                f"❌ Заявка пока не одобрена.\n\n"
                f"📌 Подпишись на *{SPONSOR_NAME}* и нажми "
                f"*«Проверить подписку»* — тебя сразу пустят!",
                reply_markup=markup,
                parse_mode="Markdown"
            )
        except Exception as e:
            print(f"[ИНФО] Не смог написать {user_id}: {e}")


# ============================================================
# ЗАПУСК — автоматически перезапускается если упал
# ============================================================
print("=" * 40)
print("БОТ ЗАПУЩЕН И РАБОТАЕТ")
print("=" * 40)

while True:
    try:
        bot.delete_webhook(drop_pending_updates=True)
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
    except Exception as e:
        print(f"[ПЕРЕЗАПУСК] {e}")
        time.sleep(5)