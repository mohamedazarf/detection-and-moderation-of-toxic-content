import codecs
import re
import logging
import time
from random import randint
from typing import Any, Callable


def sleep(a : int, b : int) -> Any:
    return time.sleep(randint(a, b))


logger = logging.getLogger(__name__)


def datetime_to_str(datetimeobject : Any) -> str:
    '''Convert Datetime object to right string format'''

    str_formatted_date : str = datetimeobject.strftime("%Y-%m-%d %H:%M:%S")
    return str_formatted_date


def find_and_search(element : Any, selector : Any, pattern : Any,
                    cast: Callable[[str], Any] = str) -> Any:
    container = element.find(selector, first=True)
    match = container and pattern.search(container.html)
    return match and cast(match.groups()[0])


def parse_int(value: str) -> int:
    return int(''.join(filter(lambda c: c.isdigit(), value)))


def convert_numeric_abbr(s : Any) -> int:
    mapping = {'k': 1000, 'm': 1e6}
    s = s.replace(",", "")
    if s[-1].isalpha():
        return int(float(s[:-1]) * mapping[s[-1].lower()])
    return int(s)


def decode_css_url(url: str) -> str:
    url = re.sub(r'\\(..) ', r'\\x\g<1>', url)
    url, _ = codecs.unicode_escape_decode(url)
    url, _ = codecs.unicode_escape_decode(url)
    return url


month = (
    r"Jan(?:uary)?|"
    r"Feb(?:ruary)?|"
    r"Mar(?:ch)?|"
    r"Apr(?:il)?|"
    r"May|"
    r"Jun(?:e)?|"
    r"Jul(?:y)?|"
    r"Aug(?:ust)?|"
    r"Sep(?:tember)?|"
    r"Oct(?:ober)?|"
    r"Nov(?:ember)?|"
    r"Dec(?:ember)?"
)
day_of_week = r"Mon|" r"Tue|" r"Wed|" r"Thu|" r"Fri|" r"Sat|" r"Sun"
day_of_month = r"\d{1,2}"
specific_date_md = f"(?:{month}) {day_of_month}" + r"(?:,? \d{4})?"
specific_date_dm = f"{day_of_month} (?:{month})" + r"(?:,? \d{4})?"

date = f"{specific_date_md}|{specific_date_dm}|Today|Yesterday"

hour = r"\d{1,2}"
minute = r"\d{2}"
period = r"AM|PM|"

exact_time = f"(?:{date}) at {hour}:{minute} ?(?:{period})"
relative_time_years = r'\b\d{1,2} yr'
relative_time_months = r'\b\d{1,2} (?:mth|mo)'
relative_time_weeks = r'\b\d{1,2} wk'
relative_time_hours = r"\b\d{1,2} ?h(?:rs?)?"
relative_time_mins = r"\b\d{1,2} ?mins?"
relative_time = f"{relative_time_years}|{relative_time_months}|{relative_time_weeks}|{relative_time_hours}|{relative_time_mins}"

datetime_regex = re.compile(fr"({exact_time}|{relative_time})", re.IGNORECASE)
day_of_week_regex = re.compile(fr"({day_of_week})", re.IGNORECASE)


def clean_text(self, text: str) -> str:
        if text:
            return text.replace('\xa0', ' ').strip()
        return 'N/A'
        

def parse_date(self, date_str: str)-> str:
            # Expression régulière pour capturer la date et l'heure
            match = re.search(r"(\d{2})/(\d{2})/(\d{4}) à (\d+)h(\d+)", date_str)

            if match:
                jour, mois, annee, heure, minute = match.groups()
                
                # Reformater la date en AAAA/MM/JJ HH:MM
                resultat = f"{annee}/{mois}/{jour} {heure}:{minute}"
                return resultat