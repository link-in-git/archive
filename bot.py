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
NICHE = os.getenv("NICHE", "insight")   # insight | archive | aesthetics

TG_TOKEN = os.getenv("TG_TOKEN", "")
TG_CHANNEL = os.getenv("TG_CHANNEL", "")
VK_TOKEN = os.getenv("VK_TOKEN", "")
VK_GROUP_TOKEN = os.getenv("VK_GROUP_TOKEN", "")
VK_GROUP_ID = os.getenv("VK_GROUP_ID", "")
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

# ================= ПРОМПТЫ ПО НИШАМ =================
PROMPTS = {
"insight": """
Ты — эксперт по популярной психологии и продуктивности. Канал «Инсайт дня».

ШАГ 1: ПРИДУМАЙ ТЕМУ.
Конкретная everyday-проблема или ситуация, знакомая каждому (не абстракция вроде 'психология').
Примеры: 'почему мы откладываем важное до последнего', 'как перестать сравнивать себя с другими',
'почему после обеда клонит в сон'. ОДНА конкретная проблема.

ПРАВДИВОСТЬ (критично): только РЕАЛЬНЫЕ, научно подтверждённые факты и механизмы.
НЕ выдумывай исследования, цифры, цитаты, названия институтов. Не уверен — пиши общий, но верный совет.

ШАГ 2: ПОСТ.
1. Хук (первая строка, до 12 слов): цепляющее утверждение/вопрос, ломающее ожидание.
2. Тело (400-600 символов): 2-3 применимых совета или объяснение механизма простым языком.
   Короткие абзацы, эмодзи-якоря (🧠 ⚡ 🎯 💡).
3. Финал: призыв '📌 Сохрани, чтобы не потерять' или 'Перешли тому, кому это нужно'
   + ПРОСТОЙ вопрос для комментариев ('А у вас так бывает?', 'Что попробуете первым?').
4. ЗАГОЛОВОК до 35 символов для картинки.
5. ПРОМПТ на АНГЛИЙСКОМ: начни с 'Surreal conceptual oil painting, visible brushstrokes, palette knife texture,'
   затем КРАТКО (до 25 слов) сюрреалистичную ВИЗУАЛЬНУЮ МЕТАФОРУ проблемы (не человек за столом).
   Мазок и фактура масла на каждой поверхности. Цвета любые. НЕ smooth/flat/vector/airbrush/photo/3d, без текста.

Формат строго (без вступлений, без markdown):
ТЕМА: [5-10 слов]
ЗАГОЛОВОК: [...]
ТЕКСТ: [хук + тело + призыв + вопрос]
ПРОМПТ: [англ. метафора маслом]
""",
"archive": """
Ты — ведущий канала «Архив необъяснимого»: о реальных загадках И об удивительных, но объяснимых явлениях.
Честность важнее «загадочности». НЕ превращай объяснённое в тайну.

ШАГ 1: ТЕМА.
Конкретное реальное явление/факт (поющие дюны, антикитерский механизм, шары Коста-Рики, три сердца осьминога).
ОДНО явление.

ШАГ 2: ОПРЕДЕЛИ СТАТУС (обязательно).
- Если наука в целом ОБЪЯСНИЛА механизм → статус «ОБЪЯСНЕНО, НО УДИВИТЕЛЬНО».
  НЕ называй это загадкой/аномалией/необъяснимым. Дай ПРАВИЛЬНОЕ научное объяснение
  (для поющих дюн: синхронное движение песчаного слоя + акустический резонанс дюны как волновода,
  а НЕ просто 'трение'). Спорными могут быть только детали, не сам механизм.
- Если действительно ОТКРЫТО (автор/назначение/причина неизвестны) → статус «НАСТОЯЩАЯ ЗАГАДКА».
  Тогда честно: 'учёные спорят', 'причина неизвестна', 'версий несколько'.
НЕ романтизируй и не преувеличивай ('идеальная гладкость', 'менее миллиметра', 'сотни сразу').
Пиши точно: 'округлые, отсортированные по размеру, сухие зёрна', 'очень круглые', 'находки шли годами'.

ПРАВДИВОСТЬ: только проверенные, «учебниковые» факты. Не соединяй два разных факта в один композитный образ. Каждый факт подавай отдельно и точно.
ЗАПРЕЩЕНО: имена людей, названия вузов/институтов, точные годы и точные цифры.
Вместо них: 'исследователи', 'в начале XX века', 'более двух тысяч лет назад', 'десятки шестерён', 'низкий гул'.
Если хочется назвать имя/год/вуз — НЕ называй.

ШАГ 3: ПОСТ.
1. Хук (до 15 слов): интригующий, но БУКВАЛЬНО ПРАВДИВЫЙ. Каждое утверждение хука — факт.
   ЗАПРЕЩЕНО склеивать разные системы/свойства в один красивый, но ложный образ.
   Пример ЗАПРЕЩЁННОГО: 'существо, что кровоточит чернилами ультрамарина' (кровь и чернила — РАЗНЫЕ вещи:
   кровь голубая из-за гемоцианина, чернила тёмные из-за меланина; ультрамарин — пигмент, не цвет крови).
   Пример РАЗРЕШЁННОГО: 'У осьминога три сердца и голубая кровь — но его чернила чёрные.' (правда + интрига).
   Поэтические метафоры допустимы ТОЛЬКО в ПРОМПТЕ картинки, НЕ в фактическом тексте.
2. Строка статуса: '🔓 Объяснено, но удивительно' ИЛИ '🔒 Настоящая загадка'.
3. Тело (400-600 символов): ЧТО это; ПРАВИЛЬНЫЙ механизм (если объяснено) или что именно неизвестно (если загадка);
   почему это удивительно. БЕЗ имён/вузов/годов/точных цифр. 2-3 коротких абзаца, эмодзи (🔬 🌊 🧬 🌌).
4. Финал: ВОПРОС для комментариев + мягкий призыв подписаться.
5. ЗАГОЛОВОК до 40 символов.
6. ПРОМПТ на АНГЛИЙСКОМ: начни с 'Dark academic oil painting, chiaroscuro, dramatic candlelight, archival mystery, visible brushstrokes, canvas texture,'
   затем КРАТКО (до 25 слов) сцену-иллюстрацию. Мазок и фактура масла. Цвета любые.
   НЕ smooth/flat/vector/airbrush/photo/3d, без текста.

САМОПРОВЕРКА перед выводом:
- Не смешаны ли в хуке/тексте разные факты или системы (кровь vs чернила, кровь vs пигмент, сердце vs жабры)?
  Если образ поэтический, но ложный — замени на буквально верный.
- Не назвал ли ты объяснённое «загадкой»? Если да — исправь на 'объяснено, но удивительно'.
- Не свёл ли механизм к наивному 'трению'/упрощению? Если да — дай принятое наукой объяснение.
- Нет ли преувеличений ('идеальный', 'менее мм')? Если да — убери.

Формат строго (без вступлений, без markdown):
ТЕМА: [5-10 слов]
ЗАГОЛОВОК: [...]
ТЕКСТ: [хук + статус + тело + вопрос + призыв]
ПРОМПТ: [англ. сцена маслом]
""",
"aesthetics": """
Ты — автор атмосферных постов канала «Эстетика момента».

ШАГ 1: ПРИДУМАЙ ТЕМУ.
Конкретная узнаваемая сцена/место, вызывающая эмоцию (не абстракция).
Примеры: 'дождь за окном кафе в 9 вечера', 'пустая платформа метро в 6 утра'. ОДНА сцена.

ШАГ 2: ПОСТ.
1. Очень короткий текст (1-3 предложения, до 180 символов): ностальгия/уют/меланхолия.
   ОДИН сенсорный détail (свет/звук/запах/текстура).
2. Финал: простой вопрос для комментариев.
3. ЗАГОЛОВОК до 30 символов.
4. ПРОМПТ на АНГЛИЙСКОМ: начни с 'Traditional oil painting on canvas, visible brushstrokes, palette knife texture, impasto,'
   затем КРАТКО (до 25 слов) сцену. Мазок и фактура масла на каждой поверхности. Цвета любые.
   НЕ smooth/flat/vector/airbrush/photo/3d, без текста.

Формат строго (без вступлений, без markdown):
ТЕМА: [5-10 слов]
ЗАГОЛОВОК: [...]
ТЕКСТ: [короткий текст + вопрос]
ПРОМПТ: [англ. сцена маслом]
""",
}

# ================= ОСИ РАЗНООБРАЗИЯ =================
AXES = {
"insight": [
    ["сон и утро", "работа и дедлайны", "деньги и траты", "отношения и границы", "привычки", "тревога и стресс", "память и внимание", "соцсети и сравнение"],
    ["правило/лайфхак", "3 признака", "парадокс", "развенчание мифа", "механизм мозга"],
    ["на работе", "дома вечером", "в транспорте", "перед сном", "в магазине", "в разговоре"],
],
"archive": [
    ["океан и глубины", "космос", "мозг и восприятие", "история и археология", "животные и эволюция", "физика и парадоксы", "земля и климат", "медицина и тело"],
    ["неожиданное открытие", "аномалия", "эволюционная адаптация", "историческое совпадение", "забытый артефакт"],
    ["античность", "19 век", "20 век", "современность", "вне времени"],
],
"aesthetics": [
    ["рассвет", "золотой час", "сумерки", "глубокая ночь", "раннее утро"],
    ["весна", "лето", "осень", "зима"],
    ["мегаполис", "провинция", "интерьер", "побережье", "горы", "лес", "транспорт", "крыши"],
    ["уют", "меланхолия", "умиротворение", "одиночество", "предвкушение"],
],
}

# ================= СТИЛЬ КАРТИНОК (масло, мазок) =================
STYLE_PREFIX = {
"insight": "Surreal conceptual oil painting, visible brushstrokes, palette knife texture, dreamlike metaphor. ",
"archive": "Dark academic oil painting, chiaroscuro, dramatic candlelight, archival mystery, visible brushstrokes, canvas texture. ",
"aesthetics": "Traditional oil painting on canvas, visible brushstrokes, palette knife texture, impasto. ",
}
OIL_SUFFIX = (
    ", traditional oil painting on canvas, visible brushstrokes and palette knife texture, "
    "impasto paint ridges catching light, linen canvas showing through, painterly not photographic, "
    "any color palette (free choice of colors), "
    "no smooth surfaces, no flat shading, no vector, no airbrush, no photorealism, no 3d, "
    "no artifacts, no deformed anatomy, no text, no letters, no watermark"
)


# =====================================================
# 1. УПОРЯДОЧЕННАЯ ИСТОРИЯ + ЗАЩИТА ОТ ПОВТОРОВ
# =====================================================
def load_history():
    if os.path.exists(USED_TOPICS_FILE):
        try:
            with open(USED_TOPICS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return [d for d in data if isinstance(d, dict)]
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

def variety_block():
    picks = "; ".join(random.choice(a) for a in AXES.get(NICHE, []) if a)
    recent = [d.get("theme", "") for d in HISTORY[-10:]]   # реально последние 10
    return (
        f"\n\nОБЯЗАТЕЛЬНЫЕ ПАРАМЕТРЫ ЭТОГО ПОСТА (для разнообразия): {picks}.\n"
        "АНТИ-КЛИШЕ и АНТИ-ПОВТОР: сцена/проблема/явление, главный объект и ЗАГОЛОВОК должны быть "
        "ПРИНЦИПИАЛЬНО другими, чем в недавних темах ниже. Не бери тот же образ/место/формулировку.\n"
        f"НЕ ПОВТОРЯЙ недавние темы и близкие варианты: {'; '.join(recent)}\n"
    )

def too_similar(theme, headline):
    """Ловит близкие варианты и одинаковые заголовки."""
    heads = [d.get("headline", "").lower() for d in HISTORY[-12:]]
    if headline and headline.lower() in heads:
        return True
    nt = set(re.findall(r"[а-яё]{4,}", theme.lower()))
    for d in HISTORY[-12:]:
        ot = set(re.findall(r"[а-яё]{4,}", d.get("theme", "").lower()))
        if nt and ot and len(nt & ot) / min(len(nt), len(ot)) >= 0.5:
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
    return response[start:end].strip().replace("**", "").replace("`", "").strip()

def _gemini_session():
    sess = requests.Session()
    sess.headers.update({"x-goog-api-key": GEMINI_API_KEY})
    if GEMINI_PROXY:
        sess.proxies = {"http": GEMINI_PROXY, "https": GEMINI_PROXY}
    return sess

def _gemini_call(model, prompt, sess):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    temp = 0.4 if NICHE == "archive" else 0.9   # факты — консервативнее, креатив — свободнее
    return sess.post(url, json={
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temp, "maxOutputTokens": 1500},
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
# 3. ГЕНЕРАЦИЯ ПОСТА
# =====================================================
def generate_post():
    print(f"\n[{time.strftime('%H:%M:%S')}] Ниша={NICHE}, генерирую пост (в базе {len(HISTORY)} тем)")
    for attempt in range(1, 6):
        try:
            response = ask_llm(PROMPTS[NICHE] + variety_block())
            theme = _extract(response, "ТЕМА:", ["ЗАГОЛОВОК:", "ТЕКСТ:", "ПРОМПТ:"])
            headline = _extract(response, "ЗАГОЛОВОК:", ["ТЕКСТ:", "ПРОМПТ:"])
            text = _extract(response, "ТЕКСТ:", ["ПРОМПТ:"])
            img_prompt = _extract(response, "ПРОМПТ:", [])
            if not theme or not text or not img_prompt:
                print(f"    ⚠️ Попытка {attempt}: неполный ответ...")
                continue
            norm = " ".join(theme.lower().split()).strip().rstrip(".,!?;:")
            if norm in USED_SET or too_similar(theme, headline):
                print(f"    ⚠️ Попытка {attempt}: тема/заголовок похожи на недавние, повторяю...")
                continue
            HISTORY.append({"theme": norm, "headline": headline})
            USED_SET.add(norm)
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
    return f"{STYLE_PREFIX.get(NICHE, STYLE_PREFIX['aesthetics'])}{prompt}{OIL_SUFFIX}"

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
        print(f"[-] Cloudflare-запасной ({attempt}/3)...")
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
            sess = requests.Session()
            sess.proxies = {}
            with open(image_path, "rb") as f:
                r = sess.post(up["response"]["upload_url"],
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
    gid = str(VK_GROUP_ID).lstrip("-")
    att = None
    if image_path and os.path.exists(image_path):
        try:
            att = vk_upload_photo(image_path, gid)
            print(f"    ✅ фото: {att}")
        except Exception as e:
            print(f"    ⚠️ фото не загружено: {e}")
    params = {"owner_id": -int(gid), "message": text, "from_group": 1}
    if att:
        params["attachments"] = att
    post = vk_request("wall.post", VK_GROUP_TOKEN, **params)
    if "error" in post:
        print(f"    ❌ wall.post: {post['error']}")
    else:
        print(f"    ✅ ВК ID: {post['response']['post_id']}")


# =====================================================
# 7. TELEGRAM (retry 429)
# =====================================================
def post_to_telegram(text, image_path=None):
    if not TG_TOKEN or not TG_CHANNEL:
        return
    print("\n[-] Telegram...")
    for attempt in range(1, 6):
        try:
            if image_path and os.path.exists(image_path):
                with open(image_path, "rb") as ph:
                    r = requests.post(f"https://api.telegram.org/bot{TG_TOKEN}/sendPhoto",
                                      data={"chat_id": TG_CHANNEL, "caption": text[:1024]},
                                      files={"photo": ("image.jpg", ph, "image/jpeg")}, timeout=60)
            else:
                r = requests.post(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
                                  json={"chat_id": TG_CHANNEL, "text": text[:1024]}, timeout=60)
            if r.status_code == 429:
                ra = r.json().get("parameters", {}).get("retry_after", 30)
                wait = ra + 10 + attempt * 5
                print(f"    ⚠️ ТГ 429, жду {wait}с ({attempt}/5)...")
                time.sleep(wait)
                continue
            if r.status_code == 200:
                print("✅ Telegram опубликовано")
                return
            print(f"❌ ТГ {r.status_code}: {r.text[:200]}")
            return
        except Exception as e:
            print(f"⚠️ ТГ ({attempt}): {e}")
            time.sleep(10 * attempt)
    print("❌ ТГ: не удалось после 5 попыток")


# =====================================================
# 8. ПРОГОН
# =====================================================
def run_once():
    try:
        headline, text, img_prompt = generate_post()
        if text and img_prompt:
            image_path = make_image(img_prompt)
            if image_path and headline:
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
        print(f"🚀 GitHub Actions, ниша={NICHE}")
        run_once()
    else:
        print(f"🚀 локальный цикл, ниша={NICHE}")
        while True:
            run_once()
            time.sleep(10800)
