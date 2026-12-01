"""
This file provides constants for use
in renderable_card_listviewer.
"""

EMPTY_CHAR = "\u200b"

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
