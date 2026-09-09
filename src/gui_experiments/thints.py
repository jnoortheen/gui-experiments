from typing import TypedDict


class App(TypedDict, total=False):
    framework: str
    version: str
    released: str
    binary_size: str
    rss: str
    uss: str
    peak: str
    notes: str


class Built(TypedDict):
    run_cmd: list[str]
    size: str
