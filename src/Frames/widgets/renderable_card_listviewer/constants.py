"""
This file provides constants for use
in renderable_card_listviewer.
"""

from __future__ import annotations
from typing import Type, Any, Callable

EMPTY_CHAR = "\u200b"
EC_LEN: int = len(EMPTY_CHAR)

# full cardlist name key
FULL_CARDLIST_NAME: str = f"{EMPTY_CHAR}Full Cardlist{EMPTY_CHAR}"
# for selected cards amount
SELECTED_CARDS_AMOUNT_KEY: str = f"{EMPTY_CHAR}Selected Cards Amount{EMPTY_CHAR}"
# Limits keep browsing through a large collection from retaining every
# scaled surface indefinitely.
CARD_IMAGE_CACHE_LIMIT: int = 256
SHADOW_CACHE_LIMIT: int = 64
# subframe focus group
SUBFRAME_FOCUS_GROUP: str = f"{EMPTY_CHAR}Subframe Focus Group{EMPTY_CHAR}"
#the key for the group used for displaying the search
SEARCH_GROUP_KEY: str = f"{EMPTY_CHAR}SEARCH{EMPTY_CHAR}"

IS_MISSING_KEYNAME: Callable[[str], bool] = lambda kname: kname.startswith(f"{EMPTY_CHAR}missing_") and kname.endswith(f"{EMPTY_CHAR}")
MISSING_KEYNAME: Callable[[str], str] = lambda kname: f"{EMPTY_CHAR}missing_{kname}{EMPTY_CHAR}"
MISSING_KEYNAME_TO_PATH: Callable[[str], str] = lambda mkname: mkname[EC_LEN + len("missing_"): -1 + 1 - EC_LEN]

#searching constants
ALL_CHARS_GROUP: str = r"(\w+)"
ALL_COMPARATORS_GROUP: str = r"(==|!=|<=|>=|=|<|>)"
SEARCH_TAG_PATTERN: str = rf"^\s*@\s*{ALL_CHARS_GROUP}\s*,?"
SEARCH_TAG_ATTRIBUTE_PATTERN: str = rf"^\s*@\s*{ALL_CHARS_GROUP}\.{ALL_CHARS_GROUP}\s*{ALL_COMPARATORS_GROUP}\s*\"?{ALL_CHARS_GROUP}\"?\s*,?"
REMOVE_WHITESPACE_PATTERN: str = r"^\s*"
SEARCH_WITH_FULL_CARDLIST_FLAGS: list[str] = [r"-f\s+", r"--full_cardlist\s+"]
SEARCH_IGNORE_CASE_FLAGS: list[str] = [r"-i\s+", r"--ignore_case\s+"]
SEARCH_WITH_DESCRIPTION_FLAGS: list[str] = [r"-d\s+", r"--description\s+"]
