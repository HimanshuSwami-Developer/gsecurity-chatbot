import os
import re

from bs4 import BeautifulSoup

KB_FOLDER = "kb"


def clean_text(text):

    # REMOVE URLS
    text = re.sub(
        r'https?:\/\/\S+',
        '',
        text
    )

    # REMOVE MARKDOWN LINKS
    text = re.sub(
        r'\[([^\]]+)\]\((.*?)\)',
        r'\1',
        text
    )

    # REMOVE SPECIAL SYMBOLS
    text = text.replace("#", "")
    text = text.replace("*", "")
    text = text.replace("+", "")

    # REMOVE MULTIPLE SPACES
    text = re.sub(
        r'\s+',
        ' ',
        text
    )

    return text.strip()


def is_question(line):

    question_words = [

        "what",
        "why",
        "how",
        "when",
        "where",
        "can",
        "do",
        "does",
        "is",
        "are",
        "will"

    ]

    line_lower = line.lower()

    # QUESTION MARK
    if line.endswith("?"):
        return True

    # QUESTION WORDS
    for word in question_words:

        if line_lower.startswith(word + " "):
            return True

    return False


def extract_faqs():

    faqs = []

    files = os.listdir(KB_FOLDER)

    for file in files:

        if "faq" not in file.lower():

            continue

        path = os.path.join(
            KB_FOLDER,
            file
        )

        try:

            with open(
                path,
                "r",
                encoding="utf-8"
            ) as f:

                html = f.read()

                soup = BeautifulSoup(
                    html,
                    "html.parser"
                )

                # REMOVE JUNK TAGS
                for tag in soup([
                    "script",
                    "style",
                    "noscript",
                    "header",
                    "footer",
                    "nav"
                ]):

                    tag.decompose()

                text = soup.get_text(" ")

                text = clean_text(text)

                # START ONLY FROM FAQ SECTION
                faq_start = text.lower().find(
                    "frequently asked questions"
                )

                if faq_start != -1:

                    text = text[faq_start:]

                # SPLIT QUESTIONS
                pattern = r'([A-Z][^?]{10,120}\?)'

                matches = list(
                    re.finditer(pattern, text)
                )

                for i in range(len(matches)):

                    question = matches[i].group(1).strip()

                    start = matches[i].end()

                    if i + 1 < len(matches):

                        end = matches[i + 1].start()

                    else:

                        end = start + 500

                    answer = text[start:end]

                    answer = clean_text(answer)

                    # REMOVE BAD ANSWERS
                    if (

                        len(answer) < 30

                        or

                        "home" in answer.lower()

                        or

                        "buy now" in answer.lower()

                    ):

                        continue

                    # LIMIT
                    answer = answer[:350]

                    faqs.append({

                        "question": question,

                        "answer": answer

                    })

        except Exception as e:

            print("FAQ ERROR:", e)

    # REMOVE DUPLICATES
    unique = []

    seen = set()

    for faq in faqs:

        if faq["question"] not in seen:

            seen.add(faq["question"])

            unique.append(faq)

    return unique[:10]