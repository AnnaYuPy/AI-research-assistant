import os
import re
import streamlit as st
import google.generativeai as genai

from dotenv import load_dotenv
from pypdf import PdfReader
from docx import Document

# =====================================
# Загрузка .env
# =====================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# =====================================
# Gemini AI
# =====================================

genai.configure(api_key=api_key)

model = genai.GenerativeModel(
    "models/gemini-2.0-flash-lite"
)

# =====================================
# Настройки страницы
# =====================================

st.set_page_config(
    page_title="AI-помощник исследователя",
    layout="wide"
)

# =====================================
# Session State
# =====================================

if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False

if "summary" not in st.session_state:
    st.session_state.summary = ""

if "findings" not in st.session_state:
    st.session_state.findings = ""

if "methods" not in st.session_state:
    st.session_state.methods = ""

if "limitations" not in st.session_state:
    st.session_state.limitations = ""

if "keywords" not in st.session_state:
    st.session_state.keywords = ""

if "future_work" not in st.session_state:
    st.session_state.future_work = ""

if "literature_review" not in st.session_state:
    st.session_state.literature_review = ""

# =====================================
# Заголовок
# =====================================

st.title("AI-помощник исследователя")

st.markdown("""
Платформа для AI-анализа научных статей
""")

# =====================================
# Upload PDF
# =====================================

uploaded_file = st.file_uploader(
    "Загрузите PDF статьи",
    type="pdf"
)

# =====================================
# Ввод текста
# =====================================

article_text = st.text_area(
    "Или вставьте текст статьи вручную",
    height=250
)

# =====================================
# Извлечение текста PDF
# =====================================

pdf_text = ""

if uploaded_file is not None:

    pdf_reader = PdfReader(uploaded_file)

    for page in pdf_reader.pages:

        extracted = page.extract_text()

        if extracted:
            pdf_text += extracted

    st.success("PDF успешно загружен")

# =====================================
# Финальный текст
# =====================================

final_text = pdf_text if pdf_text else article_text

# =====================================
# Анализ статьи
# =====================================

if st.button("Анализировать статью"):

    if not final_text.strip():

        st.warning(
            "Пожалуйста, загрузите PDF или вставьте текст."
        )

    else:

        # Ограничиваем размер текста
        short_text = final_text[:12000]

        prompt = f"""
Ты профессиональный научный AI-ассистент.

Проанализируй научную статью.

Ответ дай СТРОГО на русском языке в формате:

КРАТКОЕ СОДЕРЖАНИЕ:
...

ОСНОВНЫЕ РЕЗУЛЬТАТЫ:
...

МЕТОДЫ:
...

ОГРАНИЧЕНИЯ:
...

КЛЮЧЕВЫЕ СЛОВА:
...

ПЕРСПЕКТИВЫ ИССЛЕДОВАНИЯ:
...

Статья:
{short_text}
"""

        with st.spinner(
            "ИИ анализирует статью..."
        ):

            try:

                response = model.generate_content(
                    prompt
                )

                result = response.text

            except Exception as e:

                st.error(
                    "Превышен лимит Gemini API. Подождите 1–2 минуты и попробуйте снова."
                )

                st.stop()

        # =====================================
        # Парсинг секций
        # =====================================

        def extract_section(title):

            pattern = rf"{title}:(.*?)(?=КРАТКОЕ СОДЕРЖАНИЕ:|ОСНОВНЫЕ РЕЗУЛЬТАТЫ:|МЕТОДЫ:|ОГРАНИЧЕНИЯ:|КЛЮЧЕВЫЕ СЛОВА:|ПЕРСПЕКТИВЫ ИССЛЕДОВАНИЯ:|$)"

            match = re.search(
                pattern,
                result,
                re.DOTALL
            )

            if match:
                return match.group(1).strip()

            return "Не найдено"

        # =====================================
        # Сохраняем результаты
        # =====================================

        st.session_state.summary = extract_section(
            "КРАТКОЕ СОДЕРЖАНИЕ"
        )

        st.session_state.findings = extract_section(
            "ОСНОВНЫЕ РЕЗУЛЬТАТЫ"
        )

        st.session_state.methods = extract_section(
            "МЕТОДЫ"
        )

        st.session_state.limitations = extract_section(
            "ОГРАНИЧЕНИЯ"
        )

        st.session_state.keywords = extract_section(
            "КЛЮЧЕВЫЕ СЛОВА"
        )

        st.session_state.future_work = extract_section(
            "ПЕРСПЕКТИВЫ ИССЛЕДОВАНИЯ"
        )

        st.session_state.analysis_done = True

# =====================================
# Вывод анализа
# =====================================

if st.session_state.analysis_done:

    st.success("Анализ завершён")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Краткое содержание")
        st.info(st.session_state.summary)

        st.subheader("Использованные методы")
        st.info(st.session_state.methods)

        st.subheader("Ограничения исследования")
        st.warning(st.session_state.limitations)

    with col2:

        st.subheader("Основные результаты")
        st.success(st.session_state.findings)

        st.subheader("Ключевые слова")
        st.info(st.session_state.keywords)

        st.subheader("Перспективы исследований")
        st.success(st.session_state.future_work)

    # =====================================
    # DOCX отчёт
    # =====================================

    doc = Document()

    doc.add_heading(
        'Отчёт AI Research Assistant',
        level=1
    )

    doc.add_heading(
        'Краткое содержание',
        level=2
    )

    doc.add_paragraph(
        st.session_state.summary
    )

    doc.add_heading(
        'Основные результаты',
        level=2
    )

    doc.add_paragraph(
        st.session_state.findings
    )

    doc.add_heading(
        'Методы',
        level=2
    )

    doc.add_paragraph(
        st.session_state.methods
    )

    doc.add_heading(
        'Ограничения',
        level=2
    )

    doc.add_paragraph(
        st.session_state.limitations
    )

    output_file = "research_report.docx"

    doc.save(output_file)

    with open(output_file, "rb") as file:

        st.download_button(
            label="Скачать DOCX отчёт",
            data=file,
            file_name="research_report.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )

    # =====================================
    # Literature Review
    # =====================================

    st.divider()

    st.subheader(
        "AI Literature Review"
    )

    if st.button(
        "Сгенерировать literature review"
    ):

        review_prompt = f"""
Ты научный эксперт.

На основе анализа статьи:

Краткое содержание:
{st.session_state.summary}

Методы:
{st.session_state.methods}

Основные результаты:
{st.session_state.findings}

Определи:

1. Research gaps
2. Сильные стороны исследования
3. Слабые стороны исследования
4. Перспективные направления
5. Практические применения

Ответ дай на русском языке.
"""

        with st.spinner(
            "ИИ формирует literature review..."
        ):

            try:

                review_response = model.generate_content(
                    review_prompt
                )

                st.session_state.literature_review = (
                    review_response.text
                )

            except Exception as e:

                st.error(
                    "Лимит Gemini API временно превышен."
                )

    if st.session_state.literature_review:

        st.write(
            st.session_state.literature_review
        )

    # =====================================
    # Чат
    # =====================================

    st.divider()

    st.subheader(
        "Чат с AI по статье"
    )

    user_question = st.text_input(
        "Введите вопрос"
    )

    if st.button("Отправить вопрос"):

        if user_question.strip():

            chat_prompt = f"""
Ты научный AI-ассистент.

Вот анализ статьи:

Краткое содержание:
{st.session_state.summary}

Методы:
{st.session_state.methods}

Основные результаты:
{st.session_state.findings}

Ограничения:
{st.session_state.limitations}

Ответь на вопрос пользователя:

{user_question}

Ответ дай подробно на русском языке.
"""

            with st.spinner(
                "ИИ формирует ответ..."
            ):

                try:

                    chat_response = model.generate_content(
                        chat_prompt
                    )

                    st.info(chat_response.text)

                except Exception as e:

                    st.error(
                        "Лимит Gemini API временно превышен."
                    )