#!/usr/bin/env python3
"""Build the article's six charts using Python's standard library.

Run without arguments to validate all four languages without changing articles.
Use --write after translations are present; --lang ru can limit the selection.
An opening marker is upgraded to a pair on first use. Existing pairs are replaced.
"""

import argparse
from decimal import Decimal
from html import escape
import json
import math
from pathlib import Path
import re
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "scripts/data/austria-university-budget.json").read_text())
IDS = ("macro", "social", "pension", "pyramid", "expenses", "teaching")
COLORS = ("#f59e0b", "#8b5cf6", "#ec4899", "#3b82f6", "#fbbf24", "#a78bfa", "#f472b6", "#60a5fa", "#71717a")

# The key order below also fixes table and legend order across translations.
TEXT = {
    "ru": {
        "scroll": "График можно прокрутить влево и вправо.",
        "titles": ["Австрия: бюджет под давлением", "На что идут социальные выплаты", "Сколько платит один работник", "Возрастная структура Австрии", "Расходы Университета Клагенфурта", "Преподавательский ресурс по областям"],
        "source": "Источник", "values": "Все значения и определения", "metric": "Показатель", "value": "Значение", "share": "Доля", "total": "Всего", "bn": "млрд €", "mn": "млн €", "eur": "€", "gdp": "% ВВП", "forecast": "Прогноз на 2026 год", "growth": "Реальный рост ВВП", "deficit": "Дефицит", "debt": "Государственный долг", "hover": "Наведите курсор, нажмите или выберите элемент клавишей Tab.",
        "social": ["Старость", "Здоровье", "Семья и дети", "Инвалидность", "Безработица", "Потеря кормильца", "Жильё и социальное исключение"],
        "social_note": "2025, предварительные данные ESSOSS. Только социальные пособия и услуги; государственные и частные программы. Общие расходы социальной защиты с управлением и прочими расходами: 171,8 млрд €, или 33,4% ВВП.",
        "male": "Мужчины", "female": "Женщины", "age": "Возраст", "people": "человек", "pyramid_note": "На 01.01.2026, фактический учёт жителей. Длина полосы: доля всего населения. Верхняя группа: 85 лет и старше.",
        "expenses": ["Персонал", "Материалы и услуги", "Амортизация", "Прочие операционные расходы"], "expenses_note": "2025, аудированная отчётность, PDF с. 19-20. Четыре основные статьи операционных расходов. Значения в таблице приведены точно в евро.",
        "teaching": ["Гуманитарные науки и искусства", "Экономика, управление и право", "Социальные науки, журналистика и информация", "Информатика и ИКТ", "Инженерные направления", "Педагогика", "Естественные науки, математика и статистика", "Услуги", "Неизвестная область"],
        "field": "Учебная область", "active": "Активные обучения", "graduates": "Дипломы", "fte": "FTE", "teaching_note": "Wissensbilanz 2025, учебный год 2024/25, печатные с. 64-67, 74-76, 85-88. FTE профессоров и приравненных категорий распределены по экзаменам: это не весь штат и не расходы. Активные обучения учитывают программы, а не уникальных студентов. Области не равны факультетам.",
        "rounding": "Доли FTE рассчитаны от всех 137,46 FTE, включая услуги (0,85 FTE) и неизвестную область (1,35 FTE). Общий итог университета: 971 диплом; в таблице показаны семь основных областей. Сохранено округление источника.",
        "ratio": "Работников на одного пенсионера", "payment": "Взнос одного работника", "fixed": "Условная пенсия: 1 000 €", "model": "Условная модель", "model_note": "Не статистика Австрии. Фиксированная условная пенсия 1 000 € разделена между 2-4 работниками: взнос = 1 000 € / число работников. Зарплаты и доплаты бюджета не моделируются.", "principle": "Распределительный принцип: Pensionsversicherung, FAQ", "workers": "Работники", "pensioner": "Пенсионер",
    },
    "en": {
        "scroll": "Scroll the chart left and right to see every value.",
        "titles": ["Austria: a budget under pressure", "Where social benefits go", "What each worker contributes", "Austria's age structure", "University of Klagenfurt expenditure", "Teaching resources by field"],
        "source": "Source", "values": "All values and definitions", "metric": "Indicator", "value": "Value", "share": "Share", "total": "Total", "bn": "bn €", "mn": "m €", "eur": "€", "gdp": "% of GDP", "forecast": "2026 forecast", "growth": "Real GDP growth", "deficit": "Deficit", "debt": "Government debt", "hover": "Hover, tap or select a mark with the Tab key.",
        "social": ["Old age", "Health care", "Family and children", "Disability", "Unemployment", "Survivors", "Housing and social exclusion"],
        "social_note": "2025 preliminary ESSPROS data. Social benefits and services only; public and private schemes. Total social protection expenditure, including administration and other spending: €171.8bn, or 33.4% of GDP.",
        "male": "Men", "female": "Women", "age": "Age", "people": "people", "pyramid_note": "Actual resident population on 1 January 2026. Bar length: share of the entire population. The oldest group covers ages 85 and over.",
        "expenses": ["Personnel", "Materials and services", "Depreciation", "Other operating expenditure"], "expenses_note": "2025 audited accounts, PDF pp. 19-20. Four main operating expense categories. The table gives exact amounts in euros.",
        "teaching": ["Arts and humanities", "Business, administration and law", "Social sciences, journalism and information", "Computing and ICT", "Engineering", "Education", "Natural sciences, mathematics and statistics", "Services", "Unknown field"],
        "field": "Field of study", "active": "Active programme enrolments", "graduates": "Degrees", "fte": "FTE", "teaching_note": "Wissensbilanz 2025; academic year 2024/25; printed pp. 64-67, 74-76, 85-88. FTE of professors and equivalent categories allocated by examinations: neither total staff nor expenditure. Active studies count programme enrolments, not unique students. Fields are not faculties.",
        "rounding": "FTE shares use all 137.46 FTE, including services (0.85 FTE) and the unknown field (1.35 FTE). The university reports 971 degrees overall; the table shows seven main fields. Source rounding is preserved.",
        "ratio": "Workers per pensioner", "payment": "Contribution per worker", "fixed": "Illustrative pension: €1,000", "model": "Illustrative model", "model_note": "Not Austrian statistics. A fixed illustrative €1,000 pension is shared by 2-4 workers: contribution = €1,000 / number of workers. Wages and budget transfers are not modelled.", "principle": "Pay-as-you-go principle: Pensionsversicherung FAQ", "workers": "Workers", "pensioner": "Pensioner",
    },
    "de": {
        "scroll": "Die Grafik lässt sich nach links und rechts scrollen.",
        "titles": ["Österreich: Budget unter Druck", "Wofür Sozialleistungen ausgegeben werden", "Was eine Arbeitskraft beiträgt", "Österreichs Altersstruktur", "Ausgaben der Universität Klagenfurt", "Lehrressourcen nach Bildungsfeldern"],
        "source": "Quelle", "values": "Alle Werte und Definitionen", "metric": "Kennzahl", "value": "Wert", "share": "Anteil", "total": "Insgesamt", "bn": "Mrd. €", "mn": "Mio. €", "eur": "€", "gdp": "% des BIP", "forecast": "Prognose für 2026", "growth": "Reales BIP-Wachstum", "deficit": "Defizit", "debt": "Staatsschulden", "hover": "Mit Maus, Antippen oder Tab-Taste einen Wert auswählen.",
        "social": ["Alter", "Gesundheitsversorgung", "Familie und Kinder", "Invalidität", "Arbeitslosigkeit", "Hinterbliebene", "Wohnen und soziale Ausgrenzung"],
        "social_note": "2025, vorläufige ESSOSS-Daten. Nur Sozialleistungen; öffentliche und private Systeme. Sozialschutzausgaben einschließlich Verwaltung und sonstiger Ausgaben: 171,8 Mrd. €, entsprechend 33,4% des BIP.",
        "male": "Männer", "female": "Frauen", "age": "Alter", "people": "Personen", "pyramid_note": "Tatsächlicher Bevölkerungsstand am 01.01.2026. Balkenlänge: Anteil an der Gesamtbevölkerung. Oberste Altersgruppe: 85 Jahre und älter.",
        "expenses": ["Personal", "Material und bezogene Leistungen", "Abschreibungen", "Sonstige betriebliche Aufwendungen"], "expenses_note": "2025, geprüfter Rechnungsabschluss, PDF S. 19-20. Vier Hauptpositionen der betrieblichen Aufwendungen. Die Tabelle enthält die exakten Eurobeträge.",
        "teaching": ["Geisteswissenschaften und Künste", "Wirtschaft, Verwaltung und Recht", "Sozialwissenschaften, Journalismus und Information", "Informatik und IKT", "Ingenieurwesen", "Pädagogik", "Naturwissenschaften, Mathematik und Statistik", "Dienstleistungen", "Unbekanntes Bildungsfeld"],
        "field": "Bildungsfeld", "active": "Prüfungsaktive Studien", "graduates": "Abschlüsse", "fte": "VZÄ", "teaching_note": "Wissensbilanz 2025, Studienjahr 2024/25, gedruckte S. 64-67, 74-76, 85-88. VZÄ der Professorinnen und Professoren sowie gleichgestellter Kategorien, nach Prüfungen zugeordnet: weder Gesamtpersonal noch Ausgaben. Prüfungsaktive Studien sind keine eindeutigen Personenzahlen. Bildungsfelder sind keine Fakultäten.",
        "rounding": "VZÄ-Anteile beziehen sich auf alle 137,46 VZÄ einschließlich Dienstleistungen (0,85 VZÄ) und unbekanntem Bildungsfeld (1,35 VZÄ). Die Universität meldet insgesamt 971 Abschlüsse; die Tabelle zeigt sieben Hauptfelder. Die Rundung der Quelle bleibt erhalten.",
        "ratio": "Arbeitskräfte je Pensionistin oder Pensionist", "payment": "Beitrag je Arbeitskraft", "fixed": "Modellpension: 1.000 €", "model": "Vereinfachtes Modell", "model_note": "Keine österreichische Statistik. Eine feste Modellpension von 1.000 € wird auf 2-4 Arbeitskräfte verteilt: Beitrag = 1.000 € / Anzahl der Arbeitskräfte. Löhne und Budgetzuschüsse werden nicht modelliert.", "principle": "Umlageverfahren: Pensionsversicherung, FAQ", "workers": "Arbeitskräfte", "pensioner": "Pensionistin / Pensionist",
    },
    "uk": {
        "scroll": "Графік можна прокрутити ліворуч і праворуч.",
        "titles": ["Австрія: бюджет під тиском", "На що йдуть соціальні виплати", "Скільки сплачує один працівник", "Вікова структура Австрії", "Витрати Клагенфуртського університету", "Викладацький ресурс за напрямами"],
        "source": "Джерело", "values": "Усі значення та визначення", "metric": "Показник", "value": "Значення", "share": "Частка", "total": "Усього", "bn": "млрд €", "mn": "млн €", "eur": "€", "gdp": "% ВВП", "forecast": "Прогноз на 2026 рік", "growth": "Реальне зростання ВВП", "deficit": "Дефіцит", "debt": "Державний борг", "hover": "Наведіть курсор, торкніться або виберіть елемент клавішею Tab.",
        "social": ["Старість", "Охорона здоров’я", "Сім’я та діти", "Інвалідність", "Безробіття", "Втрата годувальника", "Житло та соціальне виключення"],
        "social_note": "2025, попередні дані ESSOSS. Лише соціальні допомоги та послуги; державні й приватні програми. Усі витрати на соціальний захист з управлінням та іншими витратами: 171,8 млрд €, або 33,4% ВВП.",
        "male": "Чоловіки", "female": "Жінки", "age": "Вік", "people": "осіб", "pyramid_note": "На 01.01.2026, фактичний облік мешканців. Довжина смуги: частка всього населення. Верхня група: 85 років і старше.",
        "expenses": ["Персонал", "Матеріали та послуги", "Амортизація", "Інші операційні витрати"], "expenses_note": "2025, аудована звітність, PDF с. 19-20. Чотири основні статті операційних витрат. У таблиці наведено точні суми в євро.",
        "teaching": ["Гуманітарні науки та мистецтво", "Економіка, управління та право", "Соціальні науки, журналістика та інформація", "Інформатика та ІКТ", "Інженерні напрями", "Педагогіка", "Природничі науки, математика та статистика", "Послуги", "Невідомий напрям"],
        "field": "Навчальний напрям", "active": "Активні навчання", "graduates": "Дипломи", "fte": "FTE", "teaching_note": "Wissensbilanz 2025, навчальний рік 2024/25, друковані с. 64-67, 74-76, 85-88. FTE професорів і прирівняних категорій розподілено за іспитами: це не весь штат і не витрати. Активні навчання враховують програми, а не унікальних студентів. Напрями не дорівнюють факультетам.",
        "rounding": "Частки FTE розраховано від усіх 137,46 FTE, включно з послугами (0,85 FTE) та невідомим напрямом (1,35 FTE). Загальний підсумок університету: 971 диплом; таблиця показує сім основних напрямів. Збережено округлення джерела.",
        "ratio": "Працівників на одного пенсіонера", "payment": "Внесок одного працівника", "fixed": "Умовна пенсія: 1 000 €", "model": "Умовна модель", "model_note": "Не статистика Австрії. Фіксовану умовну пенсію 1 000 € розподілено між 2-4 працівниками: внесок = 1 000 € / кількість працівників. Зарплати та бюджетні доплати не моделюються.", "principle": "Розподільний принцип: Pensionsversicherung, FAQ", "workers": "Працівники", "pensioner": "Пенсіонер",
    },
}


def number(value, lang, places=0):
    result = f"{float(value):,.{places}f}"
    if lang == "de":
        return result.translate(str.maketrans({",": ".", ".": ","}))
    if lang in ("ru", "uk"):
        return result.translate(str.maketrans({",": " ", ".": ","}))
    return result


def label(x, y, value, size=16, anchor="start", **attrs):
    extra = " ".join(f'{key.replace("_", "-")}="{escape(str(val), quote=True)}"' for key, val in attrs.items())
    return f'<text x="{x}" y="{y}" fill="currentColor" font-size="{size}" text-anchor="{anchor}" {extra}>{escape(str(value))}</text>'


def point(tooltip):
    safe = escape(tooltip, quote=True)
    return f'data-chart-point="" data-tooltip="{safe}" tabindex="0" role="img" aria-label="{safe}"'


def svg(body, width, height, title):
    return f'<div style="max-width:100%;overflow-x:auto"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="group" aria-label="{escape(title, quote=True)}" style="font-family:inherit;width:100%;min-width:620px"><title>{escape(title)}</title>{body}</svg></div>'


def table(headers, rows, summary, opened=False):
    cells = lambda row, tag: "".join(f'<{tag}>{escape(str(v))}</{tag}>' for v in row)
    body = "".join(f'<tr>{cells(row, "td")}</tr>' for row in rows)
    return f'<details{" open" if opened else ""}><summary>{escape(summary)}</summary><div style="max-width:100%;overflow-x:auto"><table style="min-width:480px"><thead><tr>{cells(headers, "th")}</tr></thead><tbody>{body}</tbody></table></div></details>'


def figure(lang, key, body, note, source, source_name, rows, headers, attrs="", opened=False):
    text = TEXT[lang]
    title = text["titles"][IDS.index(key)]
    caption = f'{escape(note)} {escape(text["source"])}: <a href="{escape(source, quote=True)}">{escape(source_name)}</a>.'
    return f'<figure data-interactive-chart {attrs}><strong style="display:block;margin-bottom:1rem">{escape(title)}</strong><p class="chart-mobile-hint">{escape(text["scroll"])}</p>{body}<figcaption>{caption}</figcaption><p style="font-size:0.8em;opacity:.7">{escape(text["hover"])}</p>{table(headers, rows, text["values"], opened)}</figure>'


def macro(lang):
    t = TEXT[lang]
    data = DATA["macro"]
    forecast = next(row for row in data["data"] if row["year"] == 2026)
    stats = [(t["deficit"], data["year2026DeficitBillionEur"], t["bn"]), (t["deficit"], -forecast["balanceGdp"], t["gdp"]), (t["debt"], data["year2026GrossDebtBillionEur"], t["bn"]), (t["debt"], forecast["grossDebtGdp"], t["gdp"])]
    body, rows = "", []
    for i, (name, value, unit) in enumerate(stats):
        x, y = 12 + i % 2 * 370, 10 + i // 2 * 130
        formatted = f'{number(value, lang, 1)} {unit}'
        tip = f'{name}: {formatted}. {t["forecast"]}.'
        body += f'<g {point(tip)}><rect x="{x}" y="{y}" width="350" height="114" rx="12" fill="currentColor" opacity=".055"/><rect x="{x}" y="{y}" width="5" height="114" rx="2" fill="{COLORS[i]}"/>{label(x+20,y+28,name,17)}{label(x+20,y+70,number(value,lang,1),35,font_weight=700)}{label(x+20,y+97,unit,15)}</g>'
        rows.append([name, formatted])
    body += label(22, 292, f'{t["growth"]}: {number(forecast["realGdpGrowth"],lang,1)}%', 17)
    rows.append([t["growth"], f'{number(forecast["realGdpGrowth"],lang,1)}%'])
    chart = figure(lang, "macro", svg(body, 750, 315, t["titles"][0]), t["forecast"] + ".", data["source"], "BMF, 14.10.2026", rows, [t["metric"], t["value"]])
    nominal_source = f' <a href="{escape(data["nominalDeficitSource"],quote=True)}">BMF, 02.10.2026</a>.'
    return chart.replace("</figcaption>",nominal_source+"</figcaption>")


def social(lang):
    t, data = TEXT[lang], DATA["socialBenefits"]
    order = ("old_age", "sickness_healthcare", "family_children", "disability", "unemployment", "survivors", "housing_social_exclusion")
    values = {row["key"]: row for row in data["data"]}
    circumference, offset, body, rows = 2 * math.pi * 95, 0, "", []
    for i, key in enumerate(order):
        row, name = values[key], t["social"][i]
        value, share = row["millionEur"], row["percent"]
        length = value / data["totalMillionEur"] * circumference
        tip = f'{name}: {number(value,lang)} {t["mn"]}; {number(share,lang,1)}%. 2025.'
        body += f'<circle cx="150" cy="170" r="95" fill="none" stroke="{COLORS[i]}" stroke-width="45" stroke-dasharray="{max(0,length-2):.5f} {circumference:.5f}" stroke-dashoffset="{-offset:.5f}" transform="rotate(-90 150 170)" {point(tip)}/>'
        offset += length
        y = 47 + i * 40
        body += f'<g {point(tip)}><rect x="300" y="{y-15}" width="12" height="12" rx="2" fill="{COLORS[i]}"/>{label(324,y,name,16)}{label(740,y,number(share,lang,1)+"%",16,"end",font_weight=700)}</g>'
        rows.append([name, f'{number(value,lang)} {t["mn"]}', number(share,lang,1)+"%"])
    body += label(150, 169, number(data["totalMillionEur"]/1000,lang,1), 30, "middle",font_weight=700) + label(150, 195, t["bn"], 16, "middle")
    return figure(lang, "social", svg(body, 760, 340, t["titles"][1]), t["social_note"], data["source"], "Statistik Austria / ESSOSS", rows, [t["metric"], t["value"], t["share"]])


def pension(lang):
    t = TEXT[lang]
    body = label(28, 34, t["fixed"], 23, font_weight=700)
    body += label(28, 73, t["payment"], 17)
    body += '<rect x="28" y="92" width="400" height="34" rx="7" fill="currentColor" opacity=".09"/><rect x="28" y="92" width="200" height="34" rx="7" fill="#f59e0b" data-pension-bar="" data-max-width="400"/>'
    for i, ratio in enumerate((4, 3, 2)):
        tip = f'{t["ratio"]}: {ratio}:1; {t["payment"]}: {number(1000/ratio,lang,2)} €.'
        body += f'<g {point(tip)}><circle cx="{484+i*100}" cy="105" r="19" fill="{COLORS[i+1]}"/>{label(484+i*100,111,str(ratio)+":1",13,"middle",font_weight=700)}</g>'
    controls = f'<label style="display:block">{escape(t["ratio"])}: <output data-pension-ratio>4:1</output><input type="range" min="2" max="4" step="0.1" value="4" aria-label="{escape(t["ratio"],quote=True)}" /></label><p>{escape(t["payment"])}: <output data-pension-payment>250 €</output></p>'
    rows = [[str(ratio)+":1", f'{number(1000/ratio,lang,2)} €'] for ratio in (4,3,2)]
    return figure(lang, "pension", svg(body,740,150,t["titles"][2])+controls, t["model_note"], DATA["pensionFundingSource"], t["principle"], rows, [t["ratio"],t["payment"]], 'data-pension-slider data-pension-total="1000"')


def pyramid(lang):
    t, data = TEXT[lang], DATA["pyramid"]
    body = label(175, 25, t["male"], 18, "middle") + label(565,25,t["female"],18,"middle")
    for tick in (0,1,2,3,4):
        for direction in (-1,1):
            x = (340 if direction < 0 else 400) + direction*tick*73
            body += f'<line x1="{x}" x2="{x}" y1="47" y2="572" stroke="currentColor" opacity=".12"/>'
            if tick:
                body += label(x,599,str(tick)+"%",13,"middle")
    rows = []
    for i,row in enumerate(reversed(data["data"])):
        y = 49+i*29
        for sex,color,direction in (("male",COLORS[3],-1),("female",COLORS[2],1)):
            width = row[sex+"PercentTotal"]*73
            x = 340-width if direction < 0 else 400
            name = t[sex]
            tip = f'{row["age"]}, {name}: {number(row[sex],lang)} {t["people"]} ({number(row[sex+"PercentTotal"],lang,2)}%). 01.01.2026.'
            body += f'<rect x="{x:.3f}" y="{y}" width="{width:.3f}" height="23" rx="3" fill="{color}" {point(tip)}/>'
        body += f'<rect x="344" y="{y}" width="52" height="23" rx="3" fill="currentColor" opacity=".03"/>' + label(370,y+16,row["age"],13,"middle")
        rows.append([row["age"],number(row["male"],lang),number(row["female"],lang)])
    return figure(lang,"pyramid",svg(body,740,620,t["titles"][3]),t["pyramid_note"],data["source"],"Statistik Austria",rows,[t["age"],t["male"],t["female"]])


def expenses(lang):
    t, data = TEXT[lang], DATA["expenses"]
    total = Decimal(data["totalEur"])
    body, rows = "", []
    for i,row in enumerate(data["data"]):
        value, name = Decimal(row["eur"]), t["expenses"][i]
        share, y = float(value/total*100), 35+i*85
        tip = f'{name}: {number(value,lang,2)} €; {number(share,lang,1)}%. 2025.'
        body += label(18,y,name,17) + label(724,y,f'{number(value/1000000,lang,2)} {t["mn"]}',18,"end",font_weight=700)
        body += f'<rect x="18" y="{y+15}" width="706" height="25" rx="5" fill="currentColor" opacity=".065"/><rect x="18" y="{y+15}" width="{float(value)/85000000*706:.4f}" height="25" rx="5" fill="{COLORS[i]}" {point(tip)}/>'
        rows.append([name,f'{number(value,lang,2)} €',number(share,lang,1)+"%"])
    rows.append([t["total"],f'{number(total,lang,2)} €',"100%"])
    return figure(lang,"expenses",svg(body,740,350,t["titles"][4]),t["expenses_note"],data["source"],"Universität Klagenfurt",rows,[t["metric"],t["value"],t["share"]])


def teaching(lang):
    t, data = TEXT[lang], DATA["teaching"]
    body, rows = "", []
    for i,row in enumerate(data["data"]):
        value, name = float(row["fte"]), t["teaching"][i]
        share, y = value/float(data["totalFte"])*100, 28+i*65
        tip = f'{name}: {number(value,lang,2)} {t["fte"]} ({number(share,lang,1)}%). 2024/25.'
        body += label(14,y,name,16) + label(726,y,number(value,lang,2)+" "+t["fte"],16,"end",font_weight=700)
        body += f'<rect x="14" y="{y+10}" width="712" height="20" rx="4" fill="currentColor" opacity=".06"/><rect x="14" y="{y+10}" width="{value/32*712:.4f}" height="20" rx="4" fill="{COLORS[i]}" {point(tip)}/>'
        if row["active"] is not None:
            rows.append([name,number(value,lang,2),number(share,lang,1)+"%",number(row["active"],lang),number(row["graduations"],lang)])
    note = t["teaching_note"] + " " + t["rounding"]
    return figure(lang,"teaching",svg(body,740,600,t["titles"][5]),note,data["source"],"Universität Klagenfurt",rows,[t["field"],t["fte"],t["share"],t["active"],t["graduates"]],opened=True)


def render(lang):
    return {key: globals()[key](lang) for key in IDS}


def replace_charts(content, charts):
    """Validate every marker first, then replace pairs or initialise empty ones."""
    tokens = list(re.finditer(r'<!--\s*(/?)chart:([\w-]+)\s*-->',content))
    known = {key: [] for key in IDS}
    for token in tokens:
        if token[2] not in known:
            raise ValueError(f"Unknown chart marker: {token[2]}")
        known[token[2]].append(token)
    edits = []
    for key, markers in known.items():
        if len(markers) not in (1,2) or markers[0][1] or len(markers)==2 and not markers[1][1]:
            raise ValueError(f"Expected one opening marker and optional matching closing marker: {key}")
        start = markers[0].start()
        end = markers[-1].end()
        if len(markers)==2 and any(start < token.start() < end and token[2]!=key for token in tokens):
            raise ValueError(f"Nested or mismatched chart markers: {key}")
        block = f'<!-- chart:{key} -->\n\n{charts[key]}\n\n<!-- /chart:{key} -->'
        edits.append((start,end,block))
    for start,end,block in sorted(edits,reverse=True):
        content = content[:start]+block+content[end:]
    return content


def validate():
    social_data, pyramid_data, aau = DATA["socialBenefits"], DATA["pyramid"], DATA["teaching"]
    assert len(social_data["data"])==7
    assert sum(row["millionEur"] for row in social_data["data"])==social_data["totalMillionEur"]==167667
    assert math.isclose(sum(row["percent"] for row in social_data["data"]),100)
    assert len(pyramid_data["data"])==18 and pyramid_data["data"][-1]["age"]=="85+"
    for sex in ("male","female"):
        assert sum(row[sex] for row in pyramid_data["data"])==pyramid_data[sex+"Total"]
    assert pyramid_data["maleTotal"]+pyramid_data["femaleTotal"]==pyramid_data["total"]==9215956
    assert sum(row["male"]+row["female"] for row in pyramid_data["data"][13:])==pyramid_data["age65Plus"]==1906165
    assert len(DATA["expenses"]["data"])==4
    assert sum(Decimal(row["eur"]) for row in DATA["expenses"]["data"])==Decimal(DATA["expenses"]["totalEur"])==Decimal("101955680.17")
    assert len(aau["data"])==9
    assert sum(Decimal(row["fte"]) for row in aau["data"])==Decimal(aau["totalFte"])==Decimal("137.46")
    assert sum(row["active"] or 0 for row in aau["data"])==aau["totalActive"]==5383
    assert all(row["graduations"] is None or isinstance(row["graduations"],int) and row["graduations"]>=0 for row in aau["data"])
    for lang in TEXT:
        charts = render(lang)
        original = "\n\n".join(f'paragraph {key}\n<!-- chart:{key} -->' for key in IDS)
        updated = replace_charts(original,charts)
        assert replace_charts(updated,charts)==updated
        assert all(f'paragraph {key}' in updated for key in IDS)
        for key,html in charts.items():
            assert html.count("<figure ")==1 and "<details" in html
            tree = ElementTree.fromstring(re.search(r'<svg.*?</svg>',html).group())
            points = [node for node in tree.iter() if "data-chart-point" in node.attrib]
            assert points and all(node.get("tabindex")=="0" and node.get("role")=="img" and node.get("aria-label")==node.get("data-tooltip") for node in points)
        for malformed in (original+"\n<!-- chart:macro -->", original.replace("<!-- chart:macro -->","<!-- /chart:macro -->")):
            try:
                replace_charts(malformed,charts)
            except ValueError:
                pass
            else:
                raise AssertionError("Invalid markers were accepted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="Update article marker sections (default: validate only)")
    parser.add_argument("--lang",choices=tuple(TEXT),action="append",help="Only process this language; may be repeated")
    args = parser.parse_args()
    validate()
    pending = []
    for lang in args.lang or TEXT:
        path = ROOT / "src/content/blog" / lang / "austria-university-budget.md"
        if not path.exists():
            if args.write:
                raise SystemExit(f"Article missing: {path}; use --lang to select existing translations")
            print(f"{lang}: charts validated; article not present")
            continue
        original = path.read_text()
        updated = replace_charts(original,render(lang))
        pending.append((path,original,updated))
    # No article is written until every selected file has passed validation.
    for path,original,updated in pending:
        if args.write and original!=updated:
            path.write_text(updated)
        print(f'{path.parent.name}: {"written" if args.write and original!=updated else "unchanged" if original==updated else "ready (dry run)"}')
    print("Validated 6 charts × 4 languages; source totals and marker idempotence passed.")


if __name__=="__main__":
    main()
