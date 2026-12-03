import pytest


def pytest_addoption(parser):
    parser.addoption("--norma", action="store_true",
                     help="also run the tests on Norma's syllabify task (downloads it from the Hub)")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--norma"):
        return
    skip = pytest.mark.skip(reason="needs --norma")
    for item in items:
        if "norma" in item.keywords:
            item.add_marker(skip)
