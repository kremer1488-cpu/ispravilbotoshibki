import telebot
from telebot import types
import sqlite3
import time
import threading
import random

# --- НАСТРОЙКИ ---
ADMIN_IDS = [8021206241, 5180469992]  # Сюда впиши твой ID и ID друга через запятую

SPECIAL_USER_ID = 5180469992
TOKEN = '8140004748:AAEpCGgt3ehdEJJi92or79vg5lnj5fpK4bs'
BOT_USERNAME = 'pythonone34_bot' 
bot = telebot.TeleBot(TOKEN, threaded=True, num_threads=50)
DB_FILE = 'empire_final_safe.db'

BIZ = {
    'coffee': {'name': '☕️ Кофейня', 'cost': 15000, 'inc': 7500},
    'car': {'name': '🚗 Автосалон', 'cost': 30000, 'inc': 15000},
    'hotel': {'name': '🏨 Отель', 'cost': 70000, 'inc': 35000},
    'oil': {'name': '🛢 Нефтевышка', 'cost': 1500000, 'inc': 750000},
    'it_corp': {'name': '💻 IT-Корпорация', 'cost': 500000000, 'inc': 250000000},
    'spaceport': {'name': '🚀 Космопорт', 'cost': 1000000000, 'inc': 500000000}
}

CARS = {
    'toyota': {'name': '🚙 Toyota Camry', 'cost': 3500000, 'img': 'AgACAgIAAxkBAAMlaZR61XLrfeHVt0LVqTb-QNDaj68AAv8Xaxs4-qhIvHbLntm-BaIBAAMCAAN5AAM6BA'},  # Убрал проблемные file_id
    'bmw': {'name': '🚀 BMW M5 F90', 'cost': 15000000, 'img': 'AgACAgIAAxkBAAMnaZR65Y3zShx66iQbZ8A4Spyx7IEAAxhrGzj6qEiVmfGEKNvl0wEAAwIAA3kAAzoE'},
    'lamb': {'name': '🏎 Lamborghini Urus', 'cost': 25000000, 'img': 'AgACAgIAAxkBAAMLaZRbge2wnG1h6ykr3lNuSEiCScsAAqwWaxs4-qhIL1d710uSP2gBAAMCAAN4AAM6BA'},
    'bugatti': {'name': '🛸 Bugatti Chiron', 'cost': 50000000, 'img': 'AgACAgIAAxkBAAMpaZR7HIWuqDPW6C6hQwmpVQeQv4UAAgIYaxs4-qhIxCrWHT3tiC0BAAMCAAN5AAM6BA'},
    'ferrari': {'name': '🐎 Ferrari F8', 'cost': 65000000, 'img': 'AgACAgIAAxkBAAMraZR7bOZa8bsVSGcZvoRA92kKKHEAAgYYaxs4-qhIyxOKi1GSs7cBAAMCAAN5AAM6BA'},
    'porsche': {'name': '🏁 Porsche 911', 'cost': 75000000, 'img': 'AgACAgIAAxkBAAM1aZR7z703rAw55jfA9mioyU6p7YQAAikYaxs4-qhI2jr4lLPJoSEBAAMCAAN5AAM6BA'},
    'priora': {'name': '🚜 Lada Priora', 'cost': 85000000, 'img': 'AgACAgIAAxkBAAMTaZRb3Gu3Yf9ePJqxbF0L4JTZSC0AArAWaxs4-qhI12BFJOxl4scBAAMCAAN5AAM6BA'},
    'tesla': {'name': '⚡️ Tesla Model Y', 'cost': 100000000, 'img': 'AgACAgIAAxkBAAMyaZR7uvsg_9kJ_zzTH4hxR93sHAcAAigYaxs4-qhIav7PxPyOPvsBAAMCAAN5AAM6BA'},
    'jaguar': {'name': '🏎 Jaguar XFR', 'cost': 115000000, 'img': 'AgACAgIAAxkBAAMxaZR7qLeH4mqcPbJ3yPX1NhskUkwAAiEYaxs4-qhIKQciy3N9U_EBAAMCAAN5AAM6BA'},
    'rolls': {'name': '💎 Rolls-Royce Spectre', 'cost': 200000000, 'img': 'AgACAgIAAxkBAAMvaZR7lAgzZQhikzXCFFUku3TAjPkAAgoYaxs4-qhIoazaUJFeK64BAAMCAAN5AAM6BA'},
    'koenigsegg': {'name': '🌌 Koenigsegg Jesko', 'cost': 350000000, 'img': 'AgACAgIAAxkBAAMtaZR7gL0F7Pu7yQoubW7mwFGrCO4AAgkYaxs4-qhIqQABE1_229EvAQADAgADeQADOgQ'},
    'cls': {'name': '👑 Mercedes CLS 63 AMG', 'cost': 5000000000, 'img': 'AgACAgIAAxkBAAMjaZR6oSI1oQiBCSB2i-7hayy-ww4AAv0Xaxs4-qhItrsIaz7gbCQBAAMCAAN5AAM6BA'}
}

# --- БАЗА ДАННЫХ ---
def get_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA journal_mode=WAL;')
    return conn

def init_db():
    conn = get_db()
    # Создаем таблицу users если её нет
    conn.execute('''CREATE TABLE IF NOT EXISTS users 
                 (id INTEGER PRIMARY KEY, name TEXT, username TEXT, balance REAL DEFAULT 1000.0, 
                  last_collect INTEGER, last_bonus INTEGER DEFAULT 0,
                  coffee INTEGER DEFAULT 0, car INTEGER DEFAULT 0, hotel INTEGER DEFAULT 0, oil INTEGER DEFAULT 0,
                  referrer_id INTEGER DEFAULT 0)''')
    
    # Добавляем новые колонки для бизнесов, если их нет
    try:
        conn.execute("ALTER TABLE users ADD COLUMN it_corp INTEGER DEFAULT 0")
    except:
        pass
    
    try:
        conn.execute("ALTER TABLE users ADD COLUMN spaceport INTEGER DEFAULT 0")
    except:
        pass
    
    # Добавляем колонки для машин, если их нет
    for car_id in CARS.keys():
        try: 
            conn.execute(f"ALTER TABLE users ADD COLUMN {car_id} INTEGER DEFAULT 0")
        except: 
            pass
    
    conn.execute('''CREATE TABLE IF NOT EXISTS promos (code TEXT PRIMARY KEY, prize INTEGER, uses INTEGER DEFAULT 1)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS used_promos (user_id INTEGER, code TEXT)''')
    conn.commit()
    conn.close()

init_db()

def get_user(uid):
    try:
        conn = get_db()
        # Проверяем существование пользователя
        user = conn.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
        conn.close()
        return user
    except Exception as e:
        print(f"Ошибка get_user: {e}")
        return None

def get_user_by_nick(nick):
    nick = nick.replace("@", "").lower()
    try:
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE LOWER(username) = ?", (nick,)).fetchone()
        conn.close()
        return user
    except Exception as e:
        print(f"Ошибка get_user_by_nick: {e}")
        return None

def collect_profit(uid):
    try:
        u = get_user(uid)
        if not u: 
            return 0
        
        now = int(time.time())
        
        # Безопасно получаем значения с проверкой на None
        coffee = u['coffee'] if u['coffee'] is not None else 0
        car = u['car'] if u['car'] is not None else 0
        hotel = u['hotel'] if u['hotel'] is not None else 0
        oil = u['oil'] if u['oil'] is not None else 0
        
        # Проверяем наличие новых колонок
        it_corp = 0
        spaceport = 0
        try:
            it_corp = u['it_corp'] if u['it_corp'] is not None else 0
            spaceport = u['spaceport'] if u['spaceport'] is not None else 0
        except:
            pass
        
        income = (coffee*8000 + car*15000 + hotel*35000 + oil*800000 + it_corp*250000000 + spaceport*500000000)
        
        # Защита от деления на ноль
        if income == 0:
            profit = 0
        else:
            profit = (income / 3600) * (now - u['last_collect'])
        
        new_bal = u['balance'] + profit
        
        conn = get_db()
        conn.execute("UPDATE users SET balance=?, last_collect=? WHERE id=?", (new_bal, now, uid))
        conn.commit()
        conn.close()
        
        return new_bal
    except Exception as e:
        print(f"Ошибка collect_profit для {uid}: {e}")
        return 0

@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    uname = message.from_user.first_name
    unick = message.from_user.username
    u = get_user(uid)

    if not u:
        ref_id = 0
        args = message.text.split()
        
        if len(args) > 1 and args[1].isdigit():
            ref_id = int(args[1])
            if ref_id != uid:
                try:
                    conn = get_db()
                    conn.execute("UPDATE users SET balance = balance + 100000 WHERE id = ?", (ref_id,))
                    conn.commit()
                    conn.close()
                except:
                    pass
        
        try:
            conn = get_db()
            conn.execute("INSERT INTO users (id, name, username, last_collect, last_bonus, referrer_id) VALUES (?, ?, ?, ?, ?, ?)", 
                         (uid, uname, unick, int(time.time()), 0, ref_id))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Ошибка при создании пользователя: {e}")
        
        u = get_user(uid)

    if uid == 5180469992:
        bot.send_message(uid, "Привет, Легенда! Вышло крупное обновление, переработанный автосалон и новые тачки, ну и по мелочи! Вам желательно удалить чат с ботом и снова нажать старт, ваши бизнесы, деньги и т.д. не пропадут. Ты стал персоналом проэкта, теперь ты можешь использовать 2 команды. /msg (текст) ---- отправляет сообщение всем пользователям, главное не спамь, ты можешь информировать пользователей о том, что появился новый промокод, потому что твоя вторая команда это /promo, используй команду в формате: /promo (название промокода) (сумма денег) (кол-во использований) главное всё через пробел все 4 элемента для создания промокода, с этим тоже не играйся, делай промокоды на небольшие суммы(примерно от 100,000 до 1,000,000)и не слишком часто, чтобы не сломать экономику бота👑")

    bot.send_message(uid, f"👑 Привет, {uname}! Вышло крупное обновление, переработанный автосалон и новые тачки! Ваши бизнесы и деньги не пропадут.", reply_markup=main_kb())


def main_kb():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)
    markup.add("📊 Профиль", "⚒ Работа", "🏢 Бизнес", "🏎 Автосалон", "🎰 Казино", "🎁 Бонус", "🏆 Топ", "🤝 Рефы", "💸 Перевод", "🎫 Промо", "📦 Кейс")
    return markup

@bot.message_handler(commands=['promo'])
def create_promo(message):
    if message.from_user.id not in ADMIN_IDS:
        print(f"Попытка доступа: {message.from_user.id}")
        return
    try:
        parts = message.text.split()
        if len(parts) < 4:
            bot.reply_to(message, "⚠️ Ошибка! Нужно: /promo КОД СУММА КОЛ-ВО")
            return
            
        c_code = parts[1]
        c_prize = int(parts[2])
        c_uses = int(parts[3])
        
        conn = get_db()
        conn.execute("INSERT INTO promos (code, prize, uses) VALUES (?, ?, ?)", (c_code, c_prize, c_uses))
        conn.commit()
        conn.close()
        
        bot.reply_to(message, f"✅ Промокод '{c_code}' на {c_prize}$ ({c_uses} шт) создан!")
        
    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['msg'])
def broadcast_msg(message):
    if message.from_user.id not in ADMIN_IDS:
        return

    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.reply_to(message, "⚠️ Ошибка! Нужно: /msg ТЕКСТ РАССЫЛКИ")
        return
    
    broadcast_text = parts[1]
    
    conn = get_db()
    users = conn.execute("SELECT id FROM users").fetchall()
    conn.close()

    count = 0
    err = 0
    bot.send_message(message.chat.id, f"🚀 Начинаю рассылку на {len(users)} пользователей...")

    for user in users:
        try:
            bot.send_message(user['id'], broadcast_text)
            count += 1
            time.sleep(0.01)
        except Exception:
            err += 1

    bot.send_message(message.chat.id, f"✅ Рассылка завершена!\n📥 Доставлено: {count}\n❌ Ошибок: {err} (заблокировали бота)")

# --- ВСПОМОГАТЕЛЬНАЯ ФУНКЦИЯ КЛАВИАТУРЫ ДЛЯ АВТОСАЛОНА ---
def get_shop_kb(index):
    markup = types.InlineKeyboardMarkup(row_width=3)
    car_ids = list(CARS.keys())
    car_id = car_ids[index]

    prev_idx = (index - 1) % len(car_ids)
    next_idx = (index + 1) % len(car_ids)

    btn_prev = types.InlineKeyboardButton("⬅️", callback_data=f"shop_nav_{prev_idx}")
    btn_buy = types.InlineKeyboardButton(f"💳 Купить", callback_data=f"shop_buy_{car_id}")
    btn_next = types.InlineKeyboardButton("➡️", callback_data=f"shop_nav_{next_idx}")

    markup.add(btn_prev, btn_buy, btn_next)
    return markup

# --- 1. ВХОД В АВТОСАЛОН (текстовый вариант, без фото) ---
@bot.message_handler(func=lambda message: message.text == "🏎 Автосалон")
def shop_start(message):
    try:
        car_ids = list(CARS.keys())
        first_car_id = car_ids[0]
        car = CARS[first_car_id]
        
        text = f"🏎 **АВТОСАЛОН**\n\n🚙 Модель: {car['name']}\n💰 Цена: {car['cost']:,}$\n\nИспользуйте кнопки для навигации:"
        
        # Отправляем текстовое сообщение вместо фото
        bot.send_message(
            message.chat.id, 
            text, 
            reply_markup=get_shop_kb(0), 
            parse_mode="Markdown"
        )
    except Exception as e:
        print(f"Ошибка в автосалоне: {e}")
        bot.send_message(message.chat.id, "❌ Ошибка при открытии автосалона. Проверь консоль!")

# --- 2. НАВИГАЦИЯ (Перелистывание) ---
@bot.callback_query_handler(func=lambda call: call.data.startswith('shop_nav_'))
def shop_navigation(call):
    index = int(call.data.split('_')[2])
    car_ids = list(CARS.keys())
    car_id = car_ids[index]
    car = CARS[car_id]
    
    text = f"🏎 **АВТОСАЛОН**\n\n🚙 Модель: {car['name']}\n💰 Цена: {car['cost']:,}$"

    try:
        # Редактируем текстовое сообщение
        bot.edit_message_text(
            text=text,
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            reply_markup=get_shop_kb(index),
            parse_mode="Markdown"
        )
    except Exception as e:
        bot.answer_callback_query(call.id, "Вы уже смотрите эту машину")

# --- 3. ПОКУПКА МАШИНЫ ---
@bot.callback_query_handler(func=lambda call: call.data.startswith('shop_buy_'))
def shop_purchase(call):
    car_id = call.data.split('_')[2]
    uid = call.from_user.id
    u = get_user(uid)
    car = CARS[car_id]

    if not u:
        bot.answer_callback_query(call.id, "❌ Сначала нажми /start", show_alert=True)
        return

    if u['balance'] < car['cost']:
        bot.answer_callback_query(call.id, f"❌ Недостаточно средств!\nНужно ещё {car['cost'] - u['balance']:,}$", show_alert=True)
        return

    conn = get_db()
    try:
        conn.execute(f"UPDATE users SET balance = balance - ?, {car_id} = {car_id} + 1 WHERE id = ?", (car['cost'], uid))
        conn.commit()
        bot.answer_callback_query(call.id, f"✅ Поздравляем! {car['name']} теперь в вашем гараже!", show_alert=True)
    except Exception as e:
        bot.answer_callback_query(call.id, f"❌ Ошибка при покупке: {e}", show_alert=True)
    finally:
        conn.close()

@bot.message_handler(content_types=['text'])
def handle_text(message):
    uid = message.chat.id
    
    # Сначала собираем профит
    try:
        bal = collect_profit(uid)
    except Exception as e:
        print(f"Ошибка при сборе профита: {e}")
        bal = 0
    
    u = get_user(uid)
    if not u: 
        bot.send_message(uid, "❌ Ошибка! Нажмите /start")
        return
    
    print(f"[{time.strftime('%H:%M:%S')}] {u['name']} (@{u['username']}): {message.text}")

    if message.text == "📊 Профиль":
        try:
            # Безопасно получаем значения
            coffee = u['coffee'] if u['coffee'] is not None else 0
            car = u['car'] if u['car'] is not None else 0
            hotel = u['hotel'] if u['hotel'] is not None else 0
            oil = u['oil'] if u['oil'] is not None else 0
            
            # Проверяем наличие новых колонок
            it_corp = 0
            spaceport = 0
            try:
                it_corp = u['it_corp'] if u['it_corp'] is not None else 0
                spaceport = u['spaceport'] if u['spaceport'] is not None else 0
            except:
                pass
            
            inc = (coffee*8000 + car*15000 + hotel*35000 + oil*800000 + it_corp*250000000 + spaceport*500000000)
            
            garage = []
            for cid, cinfo in CARS.items():
                try:
                    if u[cid] and u[cid] > 0:
                        garage.append(f"{cinfo['name']} ({u[cid]})")
                except:
                    pass
            
            garage_text = "\n🏎 Гараж: " + (", ".join(garage) if garage else "Пусто")
            
            bot.send_message(uid, f"👤 **{u['name']}**\n💰 Баланс: {int(bal):,} $\n📈 Доход: {int(inc):,} $/ч\n🆔 ID: `{uid}`{garage_text}", parse_mode="Markdown")
        except Exception as e:
            bot.send_message(uid, f"❌ Ошибка в профиле: {e}")

    elif message.text == "🤝 Рефы":
        ref_link = f"tg://resolve?domain={BOT_USERNAME}&start={uid}"
        conn = get_db()
        count = conn.execute("SELECT COUNT(*) as cnt FROM users WHERE referrer_id = ?", (uid,)).fetchone()['cnt']
        conn.close()
        bot.send_message(uid, f"🤝 **Реферальная система**\n\nПриглашено: {count} чел.\n💰 Бонус за друга: 100,000$\n🔗 Твоя ссылка:\n`{ref_link}`\nДавайте пропиарим бота вместе! 🙂", parse_mode="Markdown")

    elif message.text == "💸 Перевод":
        bot.send_message(uid, "Используй формат: `отправить @username или id сумма`", parse_mode="Markdown")

    elif message.text.lower().startswith("отправить"):
        try:
            p = message.text.split()
            t_raw = p[1]
            amt = int(p[2])
            target = get_user(int(t_raw)) if t_raw.isdigit() else get_user_by_nick(t_raw)
            if target and 0 < amt <= bal and target['id'] != uid:
                conn = get_db()
                conn.execute("UPDATE users SET balance=balance-? WHERE id=?", (amt, uid))
                conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (amt, target['id']))
                conn.commit()
                conn.close()
                bot.send_message(uid, f"✅ Отправлено {amt:,}$!")
                bot.send_message(target['id'], f"💰 Вам перевели {amt:,}$!")
            else:
                bot.send_message(uid, "❌ Ошибка")
        except:
            bot.send_message(uid, "⚠️ Формат: `отправить @user сумма`")

    elif message.text == "🏢 Бизнес":
        m = types.InlineKeyboardMarkup(row_width=1)
        for k, v in BIZ.items():
            m.add(types.InlineKeyboardButton(f"{v['name']} — {v['cost']:,}$", callback_data=f"buy_{k}"))
        bot.send_message(uid, "🏭 Магазин:", reply_markup=m)

    elif message.text == "🎰 Казино":
        m = types.InlineKeyboardMarkup(row_width=1)
        m.add(
            types.InlineKeyboardButton("🎰 1,000,000$ (x4)", callback_data="gam_1000000"),
            types.InlineKeyboardButton("🎰 10,000,000$ (x4)", callback_data="gam_10000000"),
            types.InlineKeyboardButton("🎰 СЛОТ СПЕЦ ДЛЯ ТИМАТИ (50,000,000$)", callback_data="gam_50000000"),
            types.InlineKeyboardButton("🎰 Своя ставка", callback_data="gam_custom")
        )
        bot.send_message(uid, "🎰 Удачи!", reply_markup=m)

    elif message.text == "📦 Кейс":
        m = types.InlineKeyboardMarkup()
        m.add(types.InlineKeyboardButton("📦 Открыть Кейс (300,000,000$)", callback_data="case_open"))
        bot.send_message(uid, "📦 **Автомобильный кейс**\n\nВнутри может быть любая машина — от Camry до CLS 63 AMG!", reply_markup=m, parse_mode="Markdown")

    elif message.text == "⚒ Работа":
        welding_phrases = ["👨‍🏭 Ты идеально заварил трубу!", "⚡️ Электрод не прилип! Красота.", "🔧 Ты исправил косяк другого сварщика.", "🦾 Смена прошла успешно.", "🔥 Ты сварил мощный каркас."]
        earn = random.randint(10, 50)
        conn = get_db()
        conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (earn, uid))
        conn.commit()
        conn.close()
        bot.send_message(uid, f"{random.choice(welding_phrases)}\n💰 Зарплата: +{earn}$")

    elif message.text == "🎁 Бонус":
        now = int(time.time())
        wait = 3 * 3600
        if now - u['last_bonus'] < wait:
            rem = wait - (now - u['last_bonus'])
            bot.send_message(uid, f"⏳ Бонус будет доступен через {rem//3600}ч. {(rem%3600)//60}мин.")
        else:
            priz = random.randint(10000, 20000)
            conn = get_db()
            conn.execute("UPDATE users SET balance=balance+?, last_bonus=? WHERE id=?", (priz, now, uid))
            conn.commit()
            conn.close()
            bot.send_message(uid, f"🎁 Бонус: +{priz}$")

    elif message.text == "🏆 Топ":
        conn = get_db()
        top = conn.execute("SELECT name, balance FROM users ORDER BY balance DESC LIMIT 10").fetchall()
        conn.close()
        res = "🏆 **Топ 10 богачей:**\n"
        for i, r in enumerate(top, 1):
            res += f"{i}. {r['name']} — {int(r['balance']):,}$ \n"
        bot.send_message(uid, res, parse_mode="Markdown")

    elif message.text == "🎫 Промо":
        msg = bot.send_message(uid, "Введите промокод:")
        bot.register_next_step_handler(msg, use_promo)

def use_promo(message):
    uid = message.chat.id
    code = message.text.strip()
    conn = get_db()
    used = conn.execute("SELECT * FROM used_promos WHERE user_id = ? AND code = ?", (uid, code)).fetchone()
    if used:
        conn.close()
        bot.send_message(uid, "❌ Вы уже активировали этот промокод!")
        return
    promo = conn.execute("SELECT * FROM promos WHERE code = ?", (code,)).fetchone()
    if promo and promo['uses'] > 0:
        conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (promo['prize'], uid))
        conn.execute("INSERT INTO used_promos (user_id, code) VALUES (?, ?)", (uid, code))
        if promo['uses'] <= 1:
            conn.execute("DELETE FROM promos WHERE code=?", (code,))
        else:
            conn.execute("UPDATE promos SET uses=uses-1 WHERE code=?", (code,))
        conn.commit()
        conn.close()
        bot.send_message(uid, f"✅ Успешно! +{promo['prize']:,}$")
    else:
        conn.close()
        bot.send_message(uid, "❌ Код не найден или закончился.")

def custom_bet(message):
    uid = message.chat.id
    try:
        bet = int(message.text)
        if bet < 100:
            bot.send_message(uid, "❌ Минимум 100$")
            return
        collect_profit(uid)
        u = get_user(uid)
        if u and u['balance'] >= bet:
            win = random.random() < 0.25
            p = (bet*3) if win else -bet
            conn = get_db()
            conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (p, uid))
            conn.commit()
            conn.close()
            bot.send_message(uid, f"{'🎉 КУШ ' + str(bet*4) if win else '💀 Минус ' + str(bet)} $")
        else:
            bot.send_message(uid, "❌ Мало денег!")
    except:
        bot.send_message(uid, "⚠️ Введите число!")

@bot.callback_query_handler(func=lambda c: True)
def handle_calls(c):
    uid = c.message.chat.id
    collect_profit(uid)
    u = get_user(uid)
    if not u:
        bot.answer_callback_query(c.id, "❌ Ошибка! Нажмите /start", show_alert=True)
        return
    
    # Исправляем: разделяем максимум на 2 части, чтобы корректно обрабатывать it_corp
    data_parts = c.data.split('_', 1)
    
    if data_parts[0] == 'buy':
        k = data_parts[1]  # Получаем полный ключ бизнеса (например 'it_corp')
        if u['balance'] >= BIZ[k]['cost']:
            conn = get_db()
            conn.execute(f"UPDATE users SET balance=balance-?, {k}={k}+1 WHERE id=?", (BIZ[k]['cost'], uid))
            conn.commit()
            conn.close()
            bot.answer_callback_query(c.id, "✅ Куплено")
        else:
            bot.answer_callback_query(c.id, "❌ Мало денег", show_alert=True)
    
    elif data_parts[0] == 'carbuy':
        k = data_parts[1]
        if u['balance'] >= CARS[k]['cost']:
            conn = get_db()
            conn.execute(f"UPDATE users SET balance=balance-?, {k}={k}+1 WHERE id=?", (CARS[k]['cost'], uid))
            conn.commit()
            conn.close()
            bot.answer_callback_query(c.id, f"✅ {CARS[k]['name']} куплена!", show_alert=True)
        else:
            bot.answer_callback_query(c.id, "❌ Не хватает денег!", show_alert=True)
    
    elif data_parts[0] == 'case' and data_parts[1] == 'open':
        price = 300000000
        if u['balance'] >= price:
            conn = get_db()
            conn.execute("UPDATE users SET balance=balance-? WHERE id=?", (price, uid))
            conn.commit()
            conn.close()
            
            msg = bot.send_message(uid, "📦 Крутим кейс...\n[⬜️⬜️⬜️⬜️⬜️⬜️⬜️]")
            time.sleep(1)
            bot.edit_message_text("📦 Крутим кейс...\n[🟩🟩⬜️⬜️⬜️⬜️⬜️]", uid, msg.message_id)
            time.sleep(1)
            bot.edit_message_text("📦 Крутим кейс...\n[🟩🟩🟩🟩⬜️⬜️⬜️]", uid, msg.message_id)
            
            win_k = random.choices(
                ['toyota', 'bmw', 'lamb', 'bugatti', 'ferrari', 'porsche', 'priora', 'tesla', 'jaguar', 'rolls', 'koenigsegg', 'cls'],
                weights=[22, 8, 8, 8, 8, 8, 8, 8, 8, 8, 5, 1]
            )[0]
            
            conn = get_db()
            conn.execute(f"UPDATE users SET {win_k}={win_k}+1 WHERE id=?", (uid,))
            conn.commit()
            conn.close()
            
            bot.edit_message_text(f"🎁 **ТВОЙ ПРИЗ:**\n{CARS[win_k]['name']}!", uid, msg.message_id, parse_mode="Markdown")
        else:
            bot.answer_callback_query(c.id, "❌ Мало денег!", show_alert=True)
    
    elif data_parts[0] == 'gam':
        if data_parts[1] == 'custom':
            bot.answer_callback_query(c.id)
            msg = bot.send_message(uid, "📝 Введите ставку:")
            bot.register_next_step_handler(msg, custom_bet)
        else:
            bet = int(data_parts[1])
            if u['balance'] >= bet:
                win = random.random() < 0.25
                p = (bet*3) if win else -bet
                conn = get_db()
                conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (p, uid))
                conn.commit()
                conn.close()
                bot.edit_message_text(f"{'🎉 КУШ ' + str(bet*4) if win else '💀 Минус ' + str(bet)} $", uid, c.message.id)
            else:
                bot.answer_callback_query(c.id, "❌ Мало денег", show_alert=True)

def bot_polling():
    while True:
        try:
            print("Бот запущен и ожидает сообщения...")
            bot.infinity_polling(none_stop=True, interval=0, timeout=20)
        except Exception as e:
            print(f"Ошибка подключения: {e}")
            print("Переподключение через 5 секунд...")
            time.sleep(5)
            continue

if __name__ == '__main__':
    print("Бот запущен...")
    threading.Thread(daemon=True).start()
    bot_polling()  # Используем новую функцию вместо bot.infinity_polling