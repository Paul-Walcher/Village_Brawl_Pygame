"""
This class handles
the searching functionality of
RenderableCardListviewer
"""

from __future__ import annotations
from typing import Any, Type, Callable, override, TYPE_CHECKING

import pygame
import re

from constants import (
                        point_t,
                        Colors,
                        )
import graphics
from cardgroup import Cardgroup

from templates.renderable_cardinfo import Renderable_CardInfo
from templates.playset_entity import PlaysetEntity
from templates.tag_template import Tag_Template

from Frames.widgets.text_input import TextInput

from Frames.widgets.renderable_card_listviewer.constants import *
from Frames.widgets.renderable_card_listviewer.states import *

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer.renderable_card_listviewer import RenderableCardListviewer
    from cardgroup import (
                            cardlist_t,
                            cardorder_t,
                            group_t
                            )
    from graphics import (
                            page_t,
                            colored_page_t,
                            surface_with_position_t,
                            rendered_surface_position_tuples_t
                            )



def initialize_searching(rclv: RenderableCardListviewer) -> None:
    """
    Initializes

    the searching functionality.
    """

    rclv.searching_active = True
    rclv.state = SEARCHING_TEXTINPUT_FOCUSED
    rclv.main_list_view_state = SHOW_SEARCH

    rclv.searched_group = rclv.shown_group
    rclv.missing_cards_from_full_cardlist_indices = set()

    rclv.create_searching_widgets()

    rclv.create_searchgroup(searchstring="")
    rclv.shown_group = SEARCH_GROUP_KEY
    rclv.reload_current_group(keep_current_state=False)

    rclv.clear_pygame_events()
    rclv.searching_text_input.focus()

def create_searchgroup(
                        rclv: RenderableCardListviewer,
                        searchstring: str = ""
                        ) -> None:
    """
    Creates the searchgroup based on the searchstring and the full cardlist included.

    If full_cardlist_included == True, full cardlist cards will be added to the group.
    """

    full_cardlist_included = False

    scardlist: cardlist_t = Cardgroup.cardlist(rclv.groups[rclv.searched_group])
    scardorder: cardorder_t = Cardgroup.cardorder(rclv.groups[rclv.searched_group])

    if full_cardlist_included:

        fcardlist: cardlist_t = Cardgroup.cardlist(rclv.groups[FULL_CARDLIST_NAME])
        fcardorder: cardorder_t = Cardgroup.cardorder(rclv.groups[FULL_CARDLIST_NAME])

        scardlist, scardorder = Cardgroup.merge_cardlists(
                                                            scardlist, scardorder,
                                                            fcardlist, fcardorder
                                                            )

    #now we narrow it down using searching, only if the searchstring exists
    if searchstring:
        scardlist, scardorder = rclv.search_cards(
                                                    cardlist=scardlist,
                                                    searchstring=searchstring
                                                    )

    sgroup: group_t = Cardgroup.create_group(
                                                cardlist=scardlist,
                                                cardorder=scardorder,
                                                is_copylist=False,
                                                is_mutable=False,
                                                is_renamable=False,
                                                is_deleteable=True
                                                )

    rclv.groups[SEARCH_GROUP_KEY] = sgroup

def search_cards(
                    rclv: RenderableCardListviewer,
                    cardlist: cardlist_t,
                    searchstring: str = ""
                    ) -> tuple[cardlist_t, cardorder_t]:
    """
    This function searches in the given cardlist,
    then returns the cardlist and cardorder.
    """

    new_cardlist: cardlist_t = {}

    if not searchstring:
        return (Cardgroup.copy_cardlist(cardlist), Cardgroup.cardorder_from_cardlist(cardlist))

    #searching by name
    for (ple, amount) in cardlist.items():

        cinfo: Renderable_CardInfo = ple.info()
        try:
            res = re.search(searchstring, graphics.page_to_str(cinfo.name))
            if res:
                new_cardlist[ple] = amount
        except re.PatternError:
            pass

    return (new_cardlist, Cardgroup.cardorder_from_cardlist(new_cardlist))
