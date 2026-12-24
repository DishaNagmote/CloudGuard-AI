import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from cloudguard import APIGuard, MockCloud, Monitor  # noqa: E402


@pytest.fixture
def cloud():
    return MockCloud()


@pytest.fixture
def guard():
    return APIGuard(rate_limit=5)


@pytest.fixture
def monitor():
    return Monitor()
