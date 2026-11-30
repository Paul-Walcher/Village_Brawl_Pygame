"""
Provides the functions to operate on groups inside the renderable card listviewer.
"""
from __future__ import annotations
from typing import Any, Type, Callable, override, TYPE_CHECKING

type listviewer_cardlist_element_t = tuple[Type[Renderable_CardInfo], int]
type listviewer_cardlist_t = list[listviewer_cardlist_element_t]

from cardgroup import Cardgroup
from constants import INFINITE

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer.renderable_card_listviewer import RenderableCardListviewer
    from cardgroup import cardlist_t, cardorder_t, group_t

def reload_current_group(rclv: RenderableCardListviewer, keep_current_state: bool = False) -> None:
    """
    Does all rerendering needed after
    changing the current group,
    or anything in the current group.
    """

    rclv.create_deckname_text()
    rclv.create_decksize_text()
    rclv.recalculate_main_list_positions(keep_current_state=keep_current_state)

    rclv.raise_prerender_flag()

def get_shown_group_decksize(rclv: RenderableCardListviewer) -> int:
    """
    Returns the number of cards in the currently shown group.
    """
    return sum(Cardgroup.cardlist(rclv.groups[rclv.shown_group]).values())

def add_group(
                rclv,
                groupname: str,
                cardlist: cardlist_t = None,
                is_mutable: bool = True,
                is_copylist: bool = False,
                is_renamable: bool = True,

                max_cards_selected: int = INFINITE,
                max_size: int = INFINITE

                ) -> bool:
    """
    This creates a mew group with the given variables.
    Returns True on success, False on failure.
    """

    if not groupname or groupname in list(rclv.groups.keys()):
        return False

    if len(rclv.groups) - 1 >= rclv.max_group_number:
        # create info
        rclv.fading_info_text_frame.set_info_text(rclv.MAX_GROUP_NUMBER_REACHED_INFO_TEXT)

    if cardlist is None:
        cardlist = {}

    group: group_t = Cardgroup.create_group(
        cardlist=cardlist,
        is_copylist=is_copylist,
        is_mutable=is_mutable,
        is_renamable=is_renamable,
        max_cards_selected=max_cards_selected,
        max_size=max_size
    )

    rclv.groups[groupname] = group

    return True
