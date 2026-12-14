import requests
import time
import random
import os
import base64
import io
import json
import re
import textwrap
import unicodedata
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
GROUNDING = os.getenv("GROUNDING", "1") == "1"
USED_TOPICS_FILE = os.getenv("USED_TOPICS_FILE", "used_topics.json")
MAX_USED_TOPICS = 1000

GARBLE_RE = re.compile(r"[\u0300-\u036f\u1d00-\ud7ff\u200b-\u200f\ufeff\u00ad\u2060]")

OPEN_EXAMPLES = [
    "рукопись Войнича", "каменные шары Дикис", "линии Наска", "диск Феста", "ронгоронго",
    "линейное письмо А", "индская письменность", "тёмная материя", "тёмная энергия",
    "барионная асимметрия", "происхождение жизни", "сознание", "механизм анестезии",
    "почему лёд скользкий", "эффект Мпемба", "сонолюминесценция", "шаровая молния",
    "огни Гессдален", "таосский гул", "свет землетрясений", "магниторецепция животных",
    "зачем сон и сновидения", "почему мы зеваем", "высокотемпературная сверхпроводимость",
    "турбулентность", "стрела времени", "назначение стоунхенджа", "как строили пирамиды",
    "Брокенский призрак", "гало и солнечные столбы", "зелёный луч", "миражи",
]

SPARKS = [
    "океан и глубины", "космос и астрономия", "земля и климат", "физика и парадоксы", "химия и материалы",
    "биология и эволюция", "мозг и восприятие", "медицина и тело", "история и археология",
    "технологии и изобретения", "животные и поведение", "растения и грибы", "микромир и микроорганизмы",
    "геология и минералы", "атмосфера и погода", "звук и акустика", "свет и оптика",
    "симбиоз и паразитизм", "регенерация", "навигация и миграции", "биолюминесценция", "криптобиоз",
]

SUBJECTS = {
    "антикитера": ["антикитер", "древн компьютер", "шестерён"],
    "поющие дюны": ["дюн", "бархан", "поющ", "гудящ"],
    "осьминог/кровь": ["осьминог", "головоног", "три сердц", "голубая кровь"],
    "шары Коста-Рики": ["шары", "коста-рик", "дикис", "сферы"],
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
    "миражи": ["мирадж", "фата-моргана"],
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
    "индская письменность": ["инд", "харапп", "печати"],
    "сиамские кошки": ["сиамск", "кошк", "окрас", "пигмент"],
    "гул Земли": ["гул", "таосск", "низкочастотн"],
    "Брокенский призрак": ["брокен", "призрак", "тень на облак", "силуэт"],
}

def subject_of(theme, headline=""):
    t = (theme + " " + headline).lower()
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
# 0. ПРОМПТ
# =====================================================
def archive_prompt(status_target):
    examples = "; ".join(OPEN_EXAMPLES[:12])
    sparks = "; ".join(random.sample(SPARKS, 6))
    search_line = ("У тебя ЕСТЬ доступ к поиску: используй его, чтобы НАЙТИ и ПРОВЕРИТЬ реальную информацию САМ.\n"
                   if GROUNDING else
                   "Опирайся на свои надёжные знания; утверждай только проверенное.\n")
    return (
        "Ты — ведущий канала «Архив необъяснимого». " + search_line +
        f"СТАТУС ЭТОГО ПОСТА: {status_target}.\n"
        "Если статус 🔒: выбери РЕАЛЬНО существующий, документированный объект/явление, у которого до сих пор "
        "НЕТ научного объяснения (или оно активно оспаривается).\n"
        "Если статус 🔓: выбери реальное явление, механизм которого наука в целом поняла; дай ПРАВИЛЬНОЕ объяснение.\n"
        "Списки и примеры — ЛИШЬ примеры, НЕ ограничение. Выбирай ЛЮБУЮ тему в пределах тематики канала, "
        "в т.ч. редкую, вне списков. Каждый пост — НОВАЯ тема, не повторяй уже опубликованное и их перефразы.\n"
        f"Примеры открытых загадок (НЕ ограничение): {examples}.\n"
        f"Искры-области (НЕ ограничение): {sparks}.\n"
        "ПРАВДИВОСТЬ: НЕ выдумывай. БЕЗ имён людей/вузов/точных годов/точных цифр в тексте. "
        "НЕ преувеличивай. Не смешивай разные факты в один образ.\n"
        "ОРФОГРАФИЯ: проверь КАЖДОЕ слово — никаких опечаток, транслитераций и неологизмов. "
        "Пример: правильно 'Гул планеты', НЕ 'Гуд планеты'.\n"
        "ТЕКСТ: внутри абзаца НЕ делай переносов строк и НЕ разрывай слова (особенно дефисные: 'когда-нибудь', 'из-за'); "
        "абзацы разделяй только пустой строкой. Хук — одна цельная строка.\n"
        "ПОСТ: хук отдельной строкой; строка статуса отдельной строкой ('🔒 Настоящая загадка' или '🔓 Объяснено, но удивительно'); "
        "тело 400-600 симв, 2-3 абзаца через пустую строку, эмодзи в начале абзаца; финал вопрос + мягкий призыв подписаться; "
        "ЗАГОЛОВОК до 40 символов, естественная русская фраза без опечаток; "
        "ПРОМПТ на АНГЛИЙСКОМ: начни с 'Dark academic oil painting, chiaroscuro, dramatic candlelight, "
        "archival mystery, visible brushstrokes, canvas texture,' затем до 25 слов сцены, без текста.\n"
        "Формат строго (без markdown, без звёздочек и решёток):\n"
        "ТЕМА: [5-10 слов]\nЗАГОЛОВОК: [...]\nТЕКСТ: [хук + статус + тело + вопрос + призыв]\nПРОМПТ: [...]\n"
    )

PROOFREAD_PROMPT = """
Ты — корректор. Тема: {theme}
Заголовок: {headline}
Исправь ВСЕ опечатки и орфографические ошибки: каждое слово — реальное русское слово в правильной форме.
Сохрани смысл и длину до 40 символов. Если ошибок нет — верни БЕЗ изменений.
Верни ТОЛЬКО одну строку заголовка.
"""


# =====================================================
# 1. ОЧИСТКА + ФОРМАТИРОВАНИЕ
# =====================================================
LINE_SEPS = ("\u2028", "\u2029", "\u000b", "\u000c")
HYPHEN_VARIANTS = ("\u2010", "\u2011", "\u2012", "\u2013", "\u2014", "\u2015",
                   "\ufe58", "\ufe63", "\uff0d", "\u00ad")

def _clean(s):
    s = (s or "").replace("**", "").replace("*", "").replace("#", "").replace("`", "")
    for ls in LINE_SEPS:
        if ls:
            s = s.replace(ls, "\n")
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    for h in HYPHEN_VARIANTS:
        if h:
            s = s.replace(h, "-")
    s = unicodedata.normalize("NFKC", s)
    s = "".join(ch for ch in s
                if unicodedata.category(ch) not in ("Mn", "Cf", "Co")
                and not (0x1D00 <= ord(ch) <= 0x1D7F))
    return "\n".join(ln.strip() for ln in s.split("\n")).strip()


def format_post(text):
    for ls in LINE_SEPS:
        if ls:
            text = text.replace(ls, "\n")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    for h in HYPHEN_VARIANTS:
        if h:
            text = text.replace(h, "-")
    text = re.sub(r"\s*(🔓|🔒)\s*", r"\n\1 ", text)

    # страховка: сшиваем реальные дефисные разрывы через любые переносы
    text = re.sub(r"([а-яёa-z,;:])-\s*\n+\s*([а-яёa-z])", r"\1-\2", text, flags=re.I)
    text = re.sub(r"([а-яёa-z,;:])\s*\n+\s*-([а-яёa-z])", r"\1-\2", text, flags=re.I)

    paras = re.split(r"\n\s*\n", text)
    merged = [re.sub(r"\s*\n\s*", " ", p).strip() for p in paras]
    merged = [p for p in merged if p]

    out = []
    for p in merged:
        if out and (p.startswith("-")
                    or (p[:1].islower() and not out[-1].endswith((".", "!", "?", "…", ":")))):
            out[-1] = (out[-1] + p) if p.startswith("-") else (out[-1] + " " + p)
        else:
            out.append(p)
    text = "\n\n".join(out)

    # внутрисловные дефисы -> НЕразрывный U+2011 (ВК/ТГ не переносят по нему строку)
    text = re.sub(r"(?<=[а-яёa-z])-(?=[а-яёa-z])", "\u2011", text, flags=re.I)

    # эмодзи-якоря: класс ТОЛЬКО эмодзи (без дефиса внутри!)
    text = re.sub(r"(?<!\n)([\U0001F300-\U0001FAFF\u2600])", r"\n\1", text)

    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    blocks = []
    for ln in lines:
        if blocks and (blocks[-1].startswith("📌") or ln.startswith("-")):
            sep = "" if ln.startswith("-") else "\n"
            blocks[-1] = blocks[-1] + sep + ln
        else:
            blocks.append(ln)
    text = "\n\n".join(blocks)

    # финальная страховка: если дефис всё-таки оторвался — сшиваем и делаем неразрывным
    # ИСПРАВЛЕНО: "\\1\u2011" вместо r"\1\u2011"
    text = re.sub(r"([а-яёa-z,;:])\s*\n+\s*-(?=[а-яёa-z])", "\\1\u2011", text, flags=re.I)

    return text


# =====================================================
# 2. ИСТОРИЯ + ОТПЕЧАТКИ + ДЕДУП
# =====================================================
def _stem_tokens(s):
    return {w[:6] for w in re.findall(r"[а-яё]{4,}", (s or "").lower())}

def _fp_of(theme, headline, text=""):
    # ИСПРАВЛЕНО: не включаем текст в отпечаток, чтобы избежать ложных срабатываний
    return sorted(_stem_tokens(f"{theme} {headline}"))

def load_history():
    if os.path.exists(USED_TOPICS_FILE):
        try:
            with open(USED_TOPICS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            out = []
            if isinstance(data, list):
                for d in data:
                    if isinstance(d, dict):
                        if not d.get("fp"):
                            d["fp"] = _fp_of(d.get("theme", ""), d.get("headline", ""))
                        if not d.get("subject"):
                            d["subject"] = subject_of(d.get("theme", ""), d.get("headline", ""))
                        out.append(d)
                    elif isinstance(d, str):
                        out.append({"theme": d, "headline": "", "subject": subject_of(d),
                                    "fp": _fp_of(d, "")})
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

def _contain(a, b):
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0

def too_similar(theme, headline):
    if headline and headline.lower() in [d.get("headline", "").lower() for d in HISTORY]:
        return True
    nt = _stem_tokens(theme + " " + headline)
    nh = _stem_tokens(headline)
    nt_theme = _stem_tokens(theme)
    if not nt:
        return False
    for d in HISTORY:
        ot = set(d.get("fp") or [])
        # ИСПРАВЛЕНО: порог схожести поднят с 0.6 до 0.8
        if ot and _contain(nt, ot) >= 0.8:
            return True
        oh = _stem_tokens(d.get("headline", ""))
        # ИСПРАВЛЕНО: порог схожести заголовков поднят с 0.5 до 0.8
        if nh and oh and _contain(nh, oh) >= 0.8:
            return True
        ot2 = _stem_tokens(d.get("theme", ""))
        if ot2 and nt_theme:
            thr = 0.60 if min(len(nt_theme), len(ot2)) <= 3 else 0.35
            if len(nt_theme & ot2) / len(nt_theme | ot2) >= thr:
                return True
    return False


# =====================================================
# 3. GEMINI
# =====================================================
def _extract(response, marker, next_markers, clean=True):
    i = response.find(marker)
    if i == -1:
        return ""
    start = i + len(marker)
    ends = [response.find(m, start) for m in next_markers]
    ends = [e for e in ends if e != -1]
    end = min(ends) if ends else len(response)
    seg = response[start:end]
    return _clean(seg) if clean else seg.strip()

def _gemini_session():
    sess = requests.Session()
    sess.headers.update({"x-goog-api-key": GEMINI_API_KEY})
    if GEMINI_PROXY:
        sess.proxies = {"http": GEMINI_PROXY, "https": GEMINI_PROXY}
    return sess

def _gemini_call(model, prompt, sess, grounding, temp=0.4):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temp, "maxOutputTokens": 1500},
    }
    if grounding:
        body["tools"] = [{"google_search": {}}]
    r = sess.post(url, json=body, timeout=(15, 240))
    if grounding and r.status_code == 400:
        body.pop("tools", None)
        r = sess.post(url, json=body, timeout=(15, 240))
    return r

def _ask_once(prompt, grounding, temp=0.4):
    sess = _gemini_session()
    for model in GEMINI_MODELS:
        try:
            r = _gemini_call(model, prompt, sess, grounding, temp)
        except requests.exceptions.Timeout:
            print(f"    ⚠️ {model}: таймаут, след. модель...")
            continue
            
        if r.status_code == 404:
            print(f"    ⚠️ {model}: нет модели, пропускаю...")
            continue
            
        # ИСПРАВЛЕНО: при 429 не висим, а сразу идем к следующей модели
        if r.status_code == 429:
            print(f"    ⚠️ {model}: 429 (превышен лимит), пробую следующую...")
            continue
            
        if r.status_code == 503:
            print(f"    ⚠️ {model}: 503 (перегрузка), жду 10с...")
            time.sleep(10)
            continue
            
        if r.status_code != 200:
            print(f"    ❌ {model} HTTP {r.status_code}: {r.text[:200]}")
            continue
            
        data = r.json()
        cands = data.get("candidates") or []
        if not cands:
            print(f"    ⚠️ {model}: пустой ответ (возможно, блокировка)")
            continue
            
        parts = cands[0].get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
        if text:
            return text
            
    return ""

def ask_llm(prompt, grounding=None, temp=0.4):
    if grounding is None:
        grounding = GROUNDING
    if grounding:
        text = _ask_once(prompt, True, temp)
        if text and "ТЕМА:" in text:
            return text
        print("    ⚠️ Поиск вернул сломанный формат — повторяю БЕЗ поиска...")
    return _ask_once(prompt, False, temp)

def proofread_headline(theme, headline):
    cur = headline
    for _ in range(2):
        try:
            out = _clean(_ask_once(PROOFREAD_PROMPT.format(theme=theme, headline=cur), False, 0.2))
            out = out.split("\n")[0].strip().strip('"«»')
            if not out or len(out) > 45:
                break
            if out == cur:
                return cur
            cur = out
        except Exception as e:
            print(f"    ⚠️ Корректор не ответил: {e}")
            break
    return cur


# =====================================================
# 4. ГЕНЕРАЦИЯ ПОСТА
# =====================================================
def generate_post():
    print(f"\n[{time.strftime('%H:%M:%S')}] Архив, генерирую (в базе {len(HISTORY)} тем)")
    status_target = ("🔒 настоящая загадка (реально существует, но НЕ объяснено)"
                     if len(HISTORY) % 2 == 0 else
                     "🔓 объяснено, но удивительно (механизм наукой понят)")
    for attempt in range(1, 6):
        try:
            response = ask_llm(archive_prompt(status_target))
            raw_text = _extract(response, "ТЕКСТ:", ["ПРОМПТ:"], clean=False)
            
            # ИСПРАВЛЕНО: не отбрасываем текст из-за 1-2 невидимых символов, _clean() их вырежет.
            # Проверяем только на сильное "залипание" спецсимволов.
            if len(GARBLE_RE.findall(raw_text)) > 10:
                print(f"    ⚠️ Попытка {attempt}: сильное искажение символов, перегенерирую...")
                continue
                
            theme = _extract(response, "ТЕМА:", ["ЗАГОЛОВОК:", "ТЕКСТ:", "ПРОМПТ:"])
            headline = _extract(response, "ЗАГОЛОВОК:", ["ТЕКСТ:", "ПРОМПТ:"])
            text = _clean(raw_text)
            img_prompt = _extract(response, "ПРОМПТ:", [])
            if not theme or not text or not img_prompt:
                print(f"    ⚠️ Попытка {attempt}: неполный ответ. Сырой: {response[:300]!r}")
                continue
                
            headline = proofread_headline(theme, headline)
            norm = " ".join(theme.lower().split()).strip().rstrip(".,!?;:")
            subj = subject_of(theme, headline)
            
            if norm in USED_SET or too_similar(theme, headline) or (subj and subj in USED_SUBJECTS):
                print(f"    ⚠️ Попытка {attempt}: повтор/перефраз, повторяю...")
                continue
                
            fp = _fp_of(theme, headline, text)
            HISTORY.append({"theme": norm, "headline": headline, "subject": subj, "fp": fp})
            USED_SET.add(norm)
            if subj:
                USED_SUBJECTS.add(subj)
            save_history(HISTORY)
            print(f"✅ Пост готов! Тема: «{theme}» / Заголовок: «{headline}»")
            return headline, text, img_prompt
            
        except Exception as e:
            print(f"❌ Ошибка ИИ (попытка {attempt}): {e}")
            time.sleep(3 * attempt)
    return "", "", ""


# =====================================================
# 5. КАРТИНКИ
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
# 6. ЗАГОЛОВОК НА КАРТИНКУ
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
# 7. ВК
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
# 8. TELEGRAM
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
# 9. ПРОГОН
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
