#! /usr/bin/python

"""
@author Deepta Adhikary <deeptoadhikary[at]gmail[dot]com>
@date 2026-07-28
@python-version 3.14
@dependencies matplotlib

Perform analysis `awesome-directory-of-bangladeshi-software-companies`
README data and visualize results.
"""

import json
from collections import Counter
from dataclasses import dataclass
from itertools import chain

import matplotlib.pyplot as plt

plt.style.use('ggplot')

path_to_json_data = "data/awesome-bd-companies.json"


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


def load_json(data_path: str) -> list[RowData]:
    with open(data_path, "r") as f:
        data = json.load(f)
    return [RowData(**row) for row in data]


def get_technology_freq(data: list[RowData]) -> Counter[str]:
    return Counter(chain(*[row.technology for row in data]))


def plot_technology_freq(counter: Counter[str], n: int, ax: plt.Axes):
    sorted_by_freq = counter.most_common(n)
    labels = [label for label, _ in sorted_by_freq]
    freq = [freq for _, freq in sorted_by_freq]
    ax.bar(x=[i for i in range(n)], height=freq)
    ax.set_xticks(ticks=[i for i in range(n)])
    ax.set_xticklabels(labels=labels, rotation=-45, fontdict={'size': 15})

    ax.set_title("In-demand Skills/Technologies")
    ax.set_ylabel("Count")


data = load_json(path_to_json_data)
counter = get_technology_freq(data)
fig, ax = plt.subplots(figsize=(12, 10))
plot_technology_freq(counter, 10, ax)

plt.tight_layout()
fig.savefig("images/in_demand_tech.png")
