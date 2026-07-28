#! /usr/bin/python

"""
@author Deepta Adhikary <deeptoadhikary[at]gmail[dot]com>
@date 2026-07-28
@python-version 3.14

Extract data from `awesome-directory-of-bangladeshi-software-companies`
README and save as JSON.
"""

import json
import re
from dataclasses import asdict, dataclass

path_to_awesome_readme = "README.md"
output_path = "data/awesome-bd-companies.json"


@dataclass
class RawRowData:
    id: str
    company: str
    role: str
    salary: str
    technology: str
    website: str
    linkedin: str
    location: str


@dataclass
class RowData:
    id: int
    company: str
    role: str | None
    min_salary: int
    max_salary: int
    technology: list[str]
    website: str | None
    linkedin: str | None
    location: str | None


synonyms = {
    "node.js": ["node", "node js", "expressjs", "express.js"],
    "react": ["reactjs", "react.js", "react js"],
    "mobile-dev": ["android", "ios"],
    "vue.js": ["vue"],
    "next.js": ["next", "nextjs", "next js"],
    "dot net": [".net"],
    "java ee": ["java j2ee", "j2ee", "java ee framework"],
    "postgresql": ["postgres"],
}


pattern = re.compile(r"(?=\|([^|]+)\|)")


def clean_symbols_from_line(line: str) -> str:
    line = line.replace("—", "-").replace("–", "-").replace("৳", "")
    return line


def consolidate_synonyms(technology: str) -> str:
    for canonical_name, other_names in synonyms.items():
        if technology in other_names:
            return canonical_name

    return technology


def parse_data_from_raw(rowObj: RawRowData) -> RowData:
    id = int(rowObj.id)
    company = rowObj.company
    role = None if rowObj.role == "-" else rowObj.role
    salary = rowObj.salary.replace(",", "")
    min_salary = 0 if salary == "-" else int(salary.split("-")[0])
    max_salary = 0 if salary == "-" else int(salary.split("-")[-1])
    technology = (
        []
        if rowObj.technology == "-"
        else [
            consolidate_synonyms(t.strip().lower())
            for t in re.split(r"[,/\(\)]", rowObj.technology)
            if len(t) > 0
        ]
    )
    website = (
        None
        if rowObj.website == "-"
        else rowObj.website[rowObj.website.index("<") + 1 : rowObj.website.index(">")]
    )
    linkedin = (
        None
        if rowObj.linkedin == "-"
        else rowObj.linkedin[
            rowObj.linkedin.index("<") + 1 : rowObj.linkedin.index(">")
        ]
    )
    location = None if rowObj.location == "-" else rowObj.location

    validatedRowObj = RowData(
        id,
        company,
        role,
        min_salary,
        max_salary,
        technology,
        website,
        linkedin,
        location,
    )

    return validatedRowObj


def parse_data(readme_path: str) -> list[RowData]:
    parsedData: list[RowData] = []

    with open(readme_path, "r") as f:
        for line in f:
            line = clean_symbols_from_line(line)
            row = [m.group(1).strip() for m in re.finditer(pattern, line)]

            if len(row) == 0:
                continue

            rowObj = RawRowData(*row)

            if not rowObj.id.isnumeric():
                continue

            validatedRowObj = parse_data_from_raw(rowObj)
            parsedData.append(validatedRowObj)

        return parsedData


def save_as_json(data: list[RowData], output_path: str):
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump([asdict(row) for row in data], f, indent=4)


def main():
    data = parse_data(path_to_awesome_readme)
    save_as_json(data, output_path)


if __name__ == "__main__":
    main()
