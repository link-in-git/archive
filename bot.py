import requests
import time
import random
import os
import base64
import io
import json
import re
import textwrap
from PIL import Image, ImageDraw, ImageFont

# ================= НАСТРОЙКИ =================
TG_TOKEN = os.getenv("TG_TOKEN", "")
TG_CHANNEL = os.getenv("TG_CHANNEL", "")
TG_CHANNEL_URL = os.getenv("TG_CHANNEL_URL", "")

VK_TOKEN = os.getenv("VK_TOKEN", "")
VK_GROUP_TOKEN = os.getenv("VK_GROUP_TOKEN", "")
VK_GROUP_ID = os.getenv("VK_GROUP_ID", "")
VK_GROUP_URL = os.getenv("VK_GROUP_URL", "")
VK_API_VERSION = "5.199"

CF_ACCOUNT_ID = os.getenv("CF_ACCOUNT_ID", "")
CF_API_TOKEN = os.getenv("CF_API_TOKEN", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_PROXY = os.getenv("GEMINI_PROXY", "")
GEMINI_MODELS = [
    "gemini-flash-latest", "gemini-flash-lite-latest",
    "gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash",
]
GEMINI_IMAGE_MODEL = os.getenv("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
IMAGE_ENGINE = os.getenv("IMAGE_ENGINE", "gemini")
USED_TOPICS_FILE = os.getenv("USED_TOPICS_FILE", "used_topics.json")
MAX_USED_TOPICS = 1000

# ================= БАНК НАСТОЯЩИХ (НЕОБЪЯСНЁННЫХ) ЗАГАДОК =================
OPEN_BANK = [
    {"topic": "рукопись Войнича", "known": "реальный иллюстрированный кодекс, существующий физически, с неизвестной письменностью", "unknown": "язык и смысл не расшифрованы до сих пор"},
    {"topic": "каменные шары Дикис", "known": "реальные обработанные каменные шары в Коста-Рике", "unknown": "назначение и смысл неизвестны"},
    {"topic": "линии Наска", "known": "реальные гигантские геоглифы в пустыне", "unknown": "полное назначение и зачем их делали — спорно"},
    {"topic": "диск Феста", "known": "реальный глиняный диск со знаками", "unknown": "письменность и назначение не расшифрованы"},
    {"topic": "ронгоронго", "known": "реальные дощечки с письменностью острова Пасхи", "unknown": "не расшифрована"},
    {"topic": "линейное письмо А", "known": "реальная минойская письменность на табличках", "unknown": "не расшифрована"},
    {"topic": "индская письменность", "known": "реальные печати со знаками хараппской культуры", "unknown": "не расшифрована"},
    {"topic": "тёмная материя", "known": "её гравитационное влияние наблюдается реально", "unknown": "природа и частица неизвестны"},
    {"topic": "тёмная энергия", "known": "ускоренное расширение Вселенной наблюдается реально", "unknown": "природа неизвестна"},
    {"topic": "барионная асимметрия", "known": "Вселенная состоит из материи, а не поровну из материи и антиматерии", "unknown": "почему перевес материи — не объяснено"},
    {"topic": "происхождение жизни", "known": "жизнь реально существует", "unknown": "как неживое стало живым — не объяснено"},
    {"topic": "сознание", "known": "активность мозга реально коррелирует с опытом", "unknown": "как возникает субъективный опыт — не объяснено"},
    {"topic": "механизм анестезии", "known": "анестетики реально работают клинически", "unknown": "точный механизм выключения сознания не понятен"},
    {"topic": "почему лёд скользкий", "known": "лёд реально скользкий", "unknown": "полный механизм поверхностного слоя спорен"},
    {"topic": "эффект Мпемба", "known": "горячая вода иногда замерзает быстрее холодной", "unknown": "устойчивый механизм и воспроизводимость спорны"},
    {"topic": "сонолюминесценция", "known": "пузырьки реально вспыхивают под звуком", "unknown": "точный механизм свечения спорен"},
    {"topic": "шаровая молния", "known": "документированные наблюдения и лабораторные воспроизведения", "unknown": "полный природный механизм не понятен"},
    {"topic": "огни Гессдален", "known": "повторяющиеся огни реально наблюдаются в долине", "unknown": "причина не объяснена"},
    {"topic": "таосский гул", "known": "часть людей реально слышит низкий гул", "unknown": "источник не найден"},
    {"topic": "свет землетрясений", "known": "документированные свечения перед/во время толчков", "unknown": "механизм спорен"},
    {"topic": "магниторецепция животных", "known": "животные реально ориентируются по полю Земли", "unknown": "точный рецепторный механизм не понятен"},
    {"topic": "зачем сон и сновидения", "known": "сон реален и универсален у животных", "unknown": "полная функция и зачем сновидения — спорно"},
    {"topic": "почему мы зеваем", "known": "зевота реальна и заразна", "unknown": "функция спорна"},
    {"topic": "высокотемпературная сверхпроводимость", "known": "материалы реально сверхпроводят при относительно высоких температурах", "unknown": "механизм не объяснён"},
    {"topic": "турбулентность", "known": "реальное повсеместное поведение жидкостей и газов", "unknown": "полная предсказательная теория отсутствует"},
    {"topic": "стрела времени", "known": "энтропия реально растёт", "unknown": "почему начальное состояние было низкоэнтропийным — не объяснено"},
    {"topic": "назначение стоунхенджа", "known": "реальный монумент, ориентированный по солнцестояниям", "unknown": "полная социальная функция спорна"},
    {"topic": "как строили пирамиды", "known": "реальные сооружения существуют", "unknown": "точная логистика и методы строительства спорны"},
]

# ================= ПРОМПТ РЕЖИМА "ОБЪЯСНЕНО" =================
PROMPT_EXPLAINED = """
Ты — ведущий канала «Архив необъяснимого». ЭТОТ пост — режим «ОБЪЯСНЕНО, НО УДИВИТЕЛЬНО»:
реальное явление, механизм которого наука в целом ПОНЯЛА. НЕ называй его загадкой/аномалией/необъяснимым.

ШАГ 1: НАЙДИ ТЕМУ САМ, ВО ВСЕЙ ШИРОТЕ ТЕМАТИКИ.
Списки в коде — лишь искры, НЕ ограничение. Выбирай ЛЮБОЕ реальное явление, в т.ч. редкое.
Каждый пост — новое явление/область. ОДНО явление на пост.

ПРАВДИВОСТЬ: только проверенные факты.
ЗАПРЕЩЕНО: имена людей, вузы, точные годы и цифры. Вместо: 'исследователи', 'в начале XX века', 'десятки шестерён'.
Не соединяй разные факты в композитный образ (кровь ≠ чернила). Метафоры — только в ПРОМПТЕ картинки.
Термины точные: бронза корродирует (не ржавеет); древний вычислитель — не часы.
НЕ преувеличивай ('идеальный', 'менее миллиметра', 'сотни сразу').

ШАГ 2: ПОСТ.
1. Хук (до 15 слов): интригующий, но БУКВАЛЬНО ПРАВДИВЫЙ. Отдельная строка.
2. Строка статуса ОТДЕЛЬНОЙ строкой: '🔓 Объяснено, но удивительно'.
3. Тело (400-600 симв): ЧТО это; ПРАВИЛЬНЫЙ научный механизм; почему удивительно.
   2-3 абзаца через пустую строку, эмодзи в начале абзаца.
4. Финал: ВОПРОС + мягкий призыв подписаться (отдельный абзац).
5. ЗАГОЛОВОК до 40 символов.
6. ПРОМПТ на АНГЛИЙСКОМ: начни с 'Dark academic oil painting, chiaroscuro, dramatic candlelight, archival mystery, visible brushstrokes, canvas texture,'
   затем до 25 слов сцены. Мазок и фактура масла. Цвета любые. Без текста.

САМОПРОВЕРКА: не назвал объяснённое загадкой? не упростил механизм? не смешал системы? нет имён/годов/цифр/преувеличений? исправь.

Формат строго (без вступлений, без markdown, без звёздочек и решёток):
ТЕМА: [5-10 слов]
ЗАГОЛОВОК: [...]
ТЕКСТ: [хук + статус + тело + вопрос + призыв]
ПРОМПТ: [англ. сцена маслом]
"""

def archive_open_prompt(entry):
    return (
        "Ты — ведущий канала «Архив необъяснимого». Это пост о РЕАЛЬНОЙ, документально существующей загадке, "
        "у которой ДО СИХ ПОР НЕТ научного объяснения (или оно активно оспаривается). НЕ выдумывай.\n"
        f"ТЕМА: {entry['topic']}\n"
        f"ЧТО ИЗВЕСТНО (существует/документировано): {entry['known']}\n"
        f"ЧТО НЕОБЪЯСНЕНО: {entry['unknown']}\n"
        "Напиши пост СТРОГО по этим данным. Строка статуса: '🔒 Настоящая загадка'. "
        "Опиши: что реально существует/наблюдается, и что именно остаётся необъяснённым. "
        "Подчеркни: объяснения нет, но явление реально. НЕ называй объяснённым. "
        "БЕЗ имён людей/вузов/точных годов/точных цифр. НЕ преувеличивай. "
        "2-3 абзаца через пустую строку, эмодзи в начале абзаца. Финал: вопрос + мягкий призыв подписаться.\n"
        "ЗАГОЛОВОК до 40 символов.\n"
        "ПРОМПТ на АНГЛИЙСКОМ: начни с 'Dark academic oil painting, chiaroscuro, dramatic candlelight, archival mystery, visible brushstrokes, canvas texture,' "
        "затем до 25 слов сцены. Без текста.\n"
        "Формат строго:\nТЕМА: [...]\nЗАГОЛОВОК: [...]\nТЕКСТ: [статус + тело + вопрос + призыв]\nПРОМПТ: [...]\n"
    )

# ================= ИСКРЫ ДЛЯ РЕЖИМА "ОБЪЯСНЕНО" =================
SPARKS = [
    "океан и глубины", "космос и астрономия", "земля и климат", "физика и парадоксы", "химия и материалы",
    "биология и эволюция", "мозг и восприятие", "медицина и тело", "история и археология",
    "технологии и изобретения", "животные и поведение", "растения и грибы", "микромир и микроорганизмы",
    "геология и минералы", "атмосфера и погода", "звук и акустика", "свет и оптика",
    "симбиоз и паразитизм", "регенерация", "навигация и миграции", "биолюминесценция", "криптобиоз",
]

# ================= SUBJECTS (фильтр повторов) =================
SUBJECTS = {
    "антикитера": ["антикитер", "древн компьютер", "шестерён"],
    "поющие дюны": ["дюн", "бархан", "поющ", "гудящ"],
    "осьминог/кровь": ["осьминог", "головоног", "три сердц", "голубая кровь"],
    "шары Коста-Рики": ["шары", "коста-рик", "дикис"],
    "рукопись Войнича": ["войнич"],
    "бермудский треугольник": ["бермуд"],
    "стоунхендж": ["стоунхендж"],
    "пирамиды/сфинкс": ["пирамид", "сфинкс"],
    "терракотовая армия": ["терракот"],
    "свитки Мёртвого моря": ["мёртвое море", "кумран"],
    "нан мадол": ["нан мадол", "нан-мадол"],
    "линии Наска": ["наска", "геоглиф"],
    "моаи": ["моаи", "пасхи"],
    "биолюминесценция": ["биолюмин", "светящ"],
    "криптобиоз/тихоходки": ["криптобиоз", "тихоходк"],
    "регенерация": ["регенер", "аксолотл", "планари"],
    "бессмертие медузы": ["медуз", "бессмерт"],
    "миграции": ["миграц", "перелёт"],
    "навигация животных": ["навиг", "голуб", "черепах", "магнит"],
    "эхолокация": ["эхолок", "летуч мыщ", "дельфин"],
    "мимикрия": ["мимикр", "маскировк", "подражан"],
    "симбиоз": ["симбиоз", "лишайник", "коралл"],
    "паразитизм": ["паразит", "токсоплазм", "кордицепс"],
    "экстремофилы": ["экстремофил", "кипяток", "кислот"],
    "гидротермальные источники": ["гидротерм", "чёрн курильщ"],
    "шаровая молния": ["шаров молн"],
    "спрайты/эльфы": ["спрайт", "эльф", "молн ввыс"],
    "зелёный луч": ["зелён луч"],
    "миражи": ["мираж", "фата-моргана"],
    "гало": ["гало", "солнечн столб"],
    "полярное сияние": ["сияни", "аврора"],
    "болотные огни": ["болотн огн", "блуждающ огн"],
    "движущиеся камни": ["движущ камн", "долина смерт"],
    "красные дожди": ["красн дожд", "кровав дожд"],
    "рыбные дожди": ["рыбн дожд", "дожд из рыб"],
    "огни землетрясений": ["огн землетряс", "сейсм огн"],
    "вулканические молнии": ["вулкан молн", "пепел молн"],
    "базальтовые колонны": ["базальт", "колонн"],
    "кристаллы Найка": ["найк", "гигантск кристалл", "пещер кристалл"],
    "подземные реки/сеноты": ["сенот", "подземн рек"],
    "голубые дыры": ["голуб дыр"],
    "бриниклы": ["бриникл", "ледян палец"],
    "метановые пузыри во льду": ["метан", "пузыр во льд"],
    "вечная мерзлота": ["мерзлот", "пермафрост"],
    "кембрийский взрыв": ["кембрий", "эдиакар"],
    "латимерия": ["латимер", "жив ископаем"],
    "гинкго/вельвичия": ["гинкго", "вельвич"],
    "янтарные включения": ["янтар", "инклюз"],
    "багдадская батарея": ["багдад", "батаре"],
    "диск Феста": ["фест", "диск фест"],
    "rongorongo": ["ронгоронго", "пасхи письмен"],
}

def subject_of(theme):
    t = theme.lower()
    for subj, kws in SUBJECTS.items():
        if any(k in t for k in kws):
            return subj
    return None

STYLE_PREFIX = "Dark academic oil painting, chiaroscuro, dramatic candlelight, archival mystery, visible brushstrokes, canvas texture. "
OIL_SUFFIX = (
    ", traditional oil painting on canvas, visible brushstrokes and palette knife texture, "
    "impasto paint ridges catching light, linen canvas showing through, painterly not photographic, "
    "any color palette (free choice of colors), "
    "no smooth surfaces, no flat shading, no vector, no airbrush, no photorealism, no 3d, "
    "no artifacts, no deformed anatomy, no text, no letters, no watermark"
)


# =====================================================
# 0. ОЧИСТКА + ФОРМАТИРОВАНИЕ
# =====================================================
def _clean(s):
    s = (s or "").replace("**", "").replace("*", "").replace("#", "").replace("`", "")
    return "\n".join(ln.strip() for ln in s.split("\n")).strip()

def format_post(text):
    text = re.sub(r"\s*(🔓|)\s*", r"\n\1 ", text)
    text = re.sub(r"(?<!\n)([\U0001F300-\U0001FAFF\u2600-\u27BF])", r"\n\1", text)
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    blocks = []
    for ln in lines:
        if blocks and blocks[-1].startswith("📌"):
            blocks[-1] = blocks[-1] + "\n" + ln
        else:
            blocks.append(ln)
    return "\n\n".join(blocks)


# =====================================================
# 1. ИСТОРИЯ + ДЕДУП
# =====================================================
def load_history():
    if os.path.exists(USED_TOPICS_FILE):
        try:
            with open(USED_TOPICS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            out = []
            if isinstance(data, list):
                for d in data:
                    if isinstance(d, dict):
                        out.append(d)
                    elif isinstance(d, str):
                        out.append({"theme": d, "headline": "", "subject": subject_of(d)})
            return out
        except Exception:
            pass
    return []

def save_history(lst):
    try:
        with open(USED_TOPICS_FILE, "w", encoding="utf-8") as f:
            json.dump(lst[-MAX_USED_TOPICS:], f, ensure_ascii=False)
    except Exception:
        pass

HISTORY = load_history()
USED_SET = {d.get("theme", "") for d in HISTORY}
USED_SUBJECTS = {d.get("subject") for d in HISTORY if d.get("subject")}

def variety_block():
    spark = random.choice(SPARKS)
    recent = [d.get("theme", "") for d in HISTORY[-10:]]
    return (
        f"\n\nСЛУЧАЙНАЯ ИСКРА (НЕ ограничение, можно игнорировать): {spark}.\n"
        "СВОБОДА ТЕМ: списки — НЕ рамка; придумывай любую тему вне их; чем неожиданнее и шире охват, тем лучше.\n"
        "Единственное правило — не повторять уже опубликованное.\n"
        f"НЕ ПОВТОРЯЙ недавние темы и близкие варианты: {'; '.join(recent)}\n"
    )

def _stem_tokens(s):
    return {w[:6] for w in re.findall(r"[а-яё]{4,}", (s or "").lower())}

def too_similar(theme, headline):
    if headline and headline.lower() in [d.get("headline", "").lower() for d in HISTORY]:
        return True
    nt = _stem_tokens(theme)
    if not nt:
        return False
    for d in HISTORY:
        ot = _stem_tokens(d.get("theme", ""))
        if ot and len(nt & ot) / len(nt | ot) >= 0.30:
            return True
        oh = _stem_tokens(d.get("headline", ""))
        if oh and len(nt & oh) / len(nt | oh) >= 0.40:
            return True
    return False


# =====================================================
# 2. GEMINI (текст)
# =====================================================
def _extract(response, marker, next_markers):
    i = response.find(marker)
    if i == -1:
        return ""
    start = i + len(marker)
    ends = [response.find(m, start) for m in next_markers]
    ends = [e for e in ends if e != -1]
    end = min(ends) if ends else len(response)
    return _clean(response[start:end])

def _gemini_session():
    sess = requests.Session()
    sess.headers.update({"x-goog-api-key": GEMINI_API_KEY})
    if GEMINI_PROXY:
        sess.proxies = {"http": GEMINI_PROXY, "https": GEMINI_PROXY}
    return sess

def _gemini_call(model, prompt, sess):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    return sess.post(url, json={
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 1500},
    }, timeout=(15, 240))

def ask_llm(prompt):
    sess = _gemini_session()
    for model in GEMINI_MODELS:
        for attempt in range(1, 3):
            try:
                r = _gemini_call(model, prompt, sess)
            except requests.exceptions.Timeout:
                print(f"    ⚠️ {model}: таймаут, след. модель...")
                break
            if r.status_code == 404:
                print(f"    ⚠️ {model}: нет модели, пропускаю...")
                break
            if r.status_code in (429, 503):
                print(f"    ⚠️ {model}: {r.status_code}, жду 25с...")
                time.sleep(25)
                continue
            if r.status_code != 200:
                print(f"    ❌ {model} HTTP {r.status_code}: {r.text[:200]}")
                break
            data = r.json()
            cands = data.get("candidates") or []
            if not cands:
                break
            parts = cands[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts).strip()
            if text:
                return text
            break
    raise RuntimeError("Ни одна модель Gemini не ответила")


# =====================================================
# 3. ГЕНЕРАЦИЯ ПОСТА (чередование 🔒 / 🔓)
# =====================================================
def generate_post():
    print(f"\n[{time.strftime('%H:%M:%S')}] Архив, генерирую (в базе {len(HISTORY)} тем)")
    for attempt in range(1, 6):
        try:
            entry = None
            unused_open = [e for e in OPEN_BANK if e["topic"].lower() not in USED_SET]
            if (len(HISTORY) % 2 == 0) and unused_open:
                entry = random.choice(unused_open)                 # 🔒 настоящая загадка
                prompt = archive_open_prompt(entry)
                print("    Режим: 🔒 настоящая загадка")
            else:                                                  # 🔓 объяснено
                prompt = PROMPT_EXPLAINED + variety_block()
                print("    Режим: 🔓 объяснено, но удивительно")
            response = ask_llm(prompt)
            theme = entry["topic"] if entry else _extract(response, "ТЕМА:", ["ЗАГОЛОВОК:", "ТЕКСТ:", "ПРОМПТ:"])
            headline = _extract(response, "ЗАГОЛОВОК:", ["ТЕКСТ:", "ПРОМПТ:"])
            text = _extract(response, "ТЕКСТ:", ["ПРОМПТ:"])
            img_prompt = _extract(response, "ПРОМПТ:", [])
            if not theme or not text or not img_prompt:
                print(f"    ⚠️ Попытка {attempt}: неполный ответ...")
                continue
            norm = " ".join(theme.lower().split()).strip().rstrip(".,!?;:")
            subj = subject_of(theme)
            if norm in USED_SET or too_similar(theme, headline) or (subj and subj in USED_SUBJECTS):
                print(f"    ⚠️ Попытка {attempt}: тема/subject уже были, повторяю...")
                continue
            HISTORY.append({"theme": norm, "headline": headline, "subject": subj})
            USED_SET.add(norm)
            if subj:
                USED_SUBJECTS.add(subj)
            save_history(HISTORY)
            print(f"✅ Пост готов! Тема: «{theme}»")
            return headline, text, img_prompt
        except Exception as e:
            print(f"❌ Ошибка ИИ (попытка {attempt}): {e}")
            time.sleep(3 * attempt)
    return "", "", ""


# =====================================================
# 4. КАРТИНКИ
# =====================================================
def _final_prompt(prompt):
    return f"{STYLE_PREFIX}{prompt}{OIL_SUFFIX}"

def generate_image_gemini(prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_IMAGE_MODEL}:generateContent"
    sess = _gemini_session()
    for attempt in range(1, 5):
        try:
            r = sess.post(url, json={"contents": [{"parts": [{"text": _final_prompt(prompt)}]}]},
                          timeout=(15, 240))
            if r.status_code in (429, 503):
                print(f"    ⚠️ Gemini-image {r.status_code}, жду 30с ({attempt}/4)...")
                time.sleep(30)
                continue
            if r.status_code == 404:
                return None
            if r.status_code != 200:
                print(f"    ⚠️ Gemini-image HTTP {r.status_code}: {r.text[:200]}")
                time.sleep(3 * attempt)
                continue
            for cand in r.json().get("candidates", []):
                for part in cand.get("content", {}).get("parts", []):
                    inline = part.get("inlineData") or part.get("inline_data")
                    if inline and inline.get("data"):
                        img = Image.open(io.BytesIO(base64.b64decode(inline["data"]))).convert("RGB")
                        img.save("temp_post.jpg", format="JPEG", quality=92, optimize=False, progressive=False)
                        print(f"✅ Gemini-картинка ({os.path.getsize('temp_post.jpg')} байт)")
                        return "temp_post.jpg"
            time.sleep(3 * attempt)
        except Exception as e:
            print(f"    ⚠️ Gemini-image: {e}")
            time.sleep(3 * attempt)
    return None

def generate_image_cloudflare(prompt):
    url = (f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT_ID}"
           f"/ai/run/@cf/black-forest-labs/flux-1-schnell")
    sess = requests.Session()
    sess.headers.update({"Authorization": f"Bearer {CF_API_TOKEN}"})
    sess.proxies = {}
    for attempt in range(1, 4):
        print(f"[-] Cloudflare-картинка ({attempt}/3)...")
        try:
            r = sess.post(url, json={"prompt": _final_prompt(prompt)}, timeout=(10, 180))
            if r.status_code != 200:
                print(f"⚠️ Cloudflare HTTP {r.status_code}: {r.text[:150]}")
                time.sleep(2 * attempt)
                continue
            ct = r.headers.get("Content-Type", "")
            img_bytes = None
            if "json" in ct:
                res = r.json().get("result", {})
                b64 = res.get("image") if isinstance(res, dict) else res
                if b64:
                    img_bytes = base64.b64decode(b64)
            elif "image" in ct:
                img_bytes = r.content
            if not img_bytes:
                time.sleep(2 * attempt)
                continue
            img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
            img.save("temp_post.jpg", format="JPEG", quality=92, optimize=False, progressive=False)
            print(f"✅ Cloudflare-картинка ({os.path.getsize('temp_post.jpg')} байт)")
            return "temp_post.jpg"
        except Exception as e:
            print(f"⚠️ Cloudflare: {e}")
            time.sleep(3 * attempt)
    return None

def make_image(prompt):
    if IMAGE_ENGINE == "gemini":
        img = generate_image_gemini(prompt)
        if img:
            return img
        print("    ⚠️ Gemini не смог, аварийно Cloudflare...")
    return generate_image_cloudflare(prompt)


# =====================================================
# 5. ЗАГОЛОВОК НА КАРТИНКУ
# =====================================================
def add_text_to_image(image_path, headline):
    if not headline or not os.path.exists(image_path):
        return image_path
    try:
        img = Image.open(image_path).convert("RGBA")
        w, h = img.size
        font = None
        for path in ["C:\\Windows\\Fonts\\arialbd.ttf", "C:\\Windows\\Fonts\\arial.ttf",
                     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                     "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
            try:
                font = ImageFont.truetype(path, 48)
                break
            except Exception:
                continue
        if font is None:
            font = ImageFont.load_default()
        lines = textwrap.wrap(headline, width=22) or [headline]
        lh, pad = 58, 28
        box = len(lines) * lh + pad * 2
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(overlay).rectangle([(0, h - box), (w, h)], fill=(0, 0, 0, 170))
        img = Image.alpha_composite(img, overlay)
        d = ImageDraw.Draw(img)
        y = h - box + pad
        for ln in lines:
            bb = d.textbbox((0, 0), ln, font=font)
            d.text(((w - (bb[2] - bb[0])) / 2, y), ln, font=font, fill="white")
            y += lh
        img.convert("RGB").save(image_path, format="JPEG", quality=95)
        print(f"✅ Заголовок '{headline}' наложен")
        return image_path
    except Exception as e:
        print(f"⚠️ Наложение текста: {e}")
        return image_path


# =====================================================
# 6. ВК
# =====================================================
def vk_request(method, token, **params):
    params.update({"access_token": token, "v": VK_API_VERSION})
    return requests.post(f"https://api.vk.com/method/{method}", data=params, timeout=60).json()

def vk_upload_photo(image_path, gid):
    last = None
    for t in range(1, 4):
        try:
            up = vk_request("photos.getWallUploadServer", VK_TOKEN, group_id=gid)
            if "error" in up:
                raise RuntimeError(f"getWallUploadServer: {up['error']}")
            upload_url = up["response"]["upload_url"]
            sess = requests.Session()
            sess.proxies = {}
            with open(image_path, "rb") as f:
                r = sess.post(upload_url,
                              files={"file1": ("upload.jpg", f, "image/jpeg")}, timeout=120)
            try:
                ud = r.json()
            except Exception:
                raise RuntimeError(f"upload не JSON ({r.status_code}): {r.text[:200]!r}")
            if "error" in ud:
                raise RuntimeError(f"upload: {ud['error']}")
            if not ud.get("photo"):
                raise RuntimeError(f"пустой photo: {ud}")
            save = vk_request("photos.saveWallPhoto", VK_TOKEN, group_id=gid, **ud)
            if "error" in save:
                raise RuntimeError(f"saveWallPhoto: {save['error']}")
            ph = save["response"][0]
            if ph["owner_id"] > 0:
                print(f"    ⚠️ фото на личной стене (owner={ph['owner_id']}) — добавьте владельца токена в руководители!")
            return f"photo{ph['owner_id']}_{ph['id']}"
        except Exception as e:
            last = e
            print(f"    ⚠️ загрузка {t}/3: {e}")
            time.sleep(2 * t)
    raise RuntimeError(f"фото не загружено: {last}")

def post_to_vk(text, image_path=None):
    print("\n[-] ВК...")
    if not VK_GROUP_TOKEN or not VK_GROUP_ID:
        print("⚠️ пропуск ВК")
        return
    if not image_path or not os.path.exists(image_path):
        print("🚫 Нет фото — ВК НЕ публикуем")
        return
    gid = str(VK_GROUP_ID).lstrip("-")
    owner_id = -int(gid)
    print("    [1/2] Загружаю фото...")
    try:
        att = vk_upload_photo(image_path, gid)
        print(f"    ✅ Фото: {att}")
    except Exception as e:
        print(f"    🚫 Фото не загружено: {e} — ВК НЕ публикуем")
        return
    if TG_CHANNEL_URL:
        text = f"{text}\n\n🔵 Посты каждый день и в Telegram:\n{TG_CHANNEL_URL}"
    print("    [2/2] Публикую пост...")
    params = {"owner_id": owner_id, "message": text, "from_group": 1, "attachments": att}
    post = vk_request("wall.post", VK_GROUP_TOKEN, **params)
    if "error" in post:
        print(f"    ❌ wall.post: {post['error']}")
    else:
        print(f"    ✅ ВК опубликован. ID: {post['response']['post_id']}")


# =====================================================
# 7. TELEGRAM
# =====================================================
def _tg_request(method, data=None, files=None):
    for attempt in range(1, 6):
        try:
            r = requests.post(f"https://api.telegram.org/bot{TG_TOKEN}/{method}",
                              data=data, files=files, timeout=60)
            if r.status_code == 429:
                ra = r.json().get("parameters", {}).get("retry_after", 30)
                time.sleep(ra + 10 + attempt * 5)
                continue
            return r
        except Exception as e:
            print(f"⚠️ ТГ ({attempt}): {e}")
            time.sleep(10 * attempt)
    return None

def post_to_telegram(text, image_path=None):
    if not TG_TOKEN or not TG_CHANNEL:
        return
    print("\n[-] Telegram...")
    if not image_path or not os.path.exists(image_path):
        print("🚫 Нет фото — Telegram НЕ публикуем")
        return
    link = f"\n\n🔵 Посты каждый день и в ВК:\n{VK_GROUP_URL}" if VK_GROUP_URL else ""
    full = text + link
    if len(full) <= 1024:
        caption, extra = full, None
    else:
        caption, extra = text.split("\n")[0][:200], full
    with open(image_path, "rb") as ph:
        r = _tg_request("sendPhoto",
                        data={"chat_id": TG_CHANNEL, "caption": caption},
                        files={"photo": ("image.jpg", ph, "image/jpeg")})
    if r is not None and r.status_code == 200:
        print("✅ Telegram: фото")
        if extra:
            r2 = _tg_request("sendMessage", data={"chat_id": TG_CHANNEL, "text": extra})
            if r2 is not None and r2.status_code == 200:
                print("✅ Telegram: полный текст")
            else:
                print(f"❌ ТГ текст: {r2.text[:200] if r2 is not None else 'нет ответа'}")
    else:
        print(f"❌ ТГ: {r.text[:200] if r is not None else 'нет ответа'}")


# =====================================================
# 8. ПРОГОН
# =====================================================
def run_once():
    try:
        headline, text, img_prompt = generate_post()
        text = format_post(_clean(text))
        if not text or not img_prompt:
            print("⚠️ Нет текста/промпта — пропускаю прогон")
            return
        image_path = make_image(img_prompt)
        if not image_path:
            print("🚫 Фото не получено — пост НЕ публикуется")
            return
        if headline:
            image_path = add_text_to_image(image_path, headline)
        post_to_vk(text, image_path)
        post_to_telegram(text, image_path)
        if image_path and os.path.exists(image_path):
            os.remove(image_path)
            print("🗑️ временный файл удалён")
    except Exception as e:
        print(f"💥 {e}")
        import traceback; traceback.print_exc()

if __name__ == "__main__":
    if os.getenv("RUN_ONCE") == "1":
        print("🚀 GitHub Actions: Архив необъяснимого")
        run_once()
    else:
        print("🚀 локальный цикл: Архив необъяснимого")
        while True:
            run_once()
            time.sleep(10800)
