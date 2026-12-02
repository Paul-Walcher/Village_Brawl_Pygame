"""
This class handles
the searching functionality of
RenderableCardListviewer
"""

from __future__ import annotations
from typing import Any, Type, Callable, override, TYPE_CHECKING

import pygame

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

    rclv.missing_cards_from_full_cardlist_indices = set()
    rclv.searched_group = rclv.shown_group

    rclv.create_searching_widgets()

    rclv.create_searchgroup(searchstring="", full_cardlist_included=True)
    rclv.shown_group = SEARCH_GROUP_KEY
    rclv.reload_current_group(keep_current_state=False)

    rclv.clear_pygame_events()
    rclv.searching_text_input.focus()

def create_searchgroup(
                        rclv: RenderableCardListviewer,
                        searchstring: str = "",
                        full_cardlist_included: bool = False
                        ) -> None:
    """
    Creates the searchgroup based on the searchstring and the full cardlist included.

    If full_cardlist_included == True, full cardlist cards will be added to the group.
    """

    scardlist: cardlist_t = Cardgroup.cardlist(rclv.groups[rclv.shown_group])
    scardorder: cardorder_t = Cardgroup.cardorder(rclv.groups[rclv.shown_group])

    if full_cardlist_included:

        fcardlist: cardlist_t = Cardgroup.cardlist(rclv.groups[FULL_CARDLIST_NAME])
        fcardorder: cardorder_t = Cardgroup.cardorder(rclv.groups[FULL_CARDLIST_NAME])

        scardlist, scardorder = Cardgroup.merge_cardlists(
                                                            scardlist, scardorder,
                                                            fcardlist, fcardorder
                                                            )

    #now we narrow it down using searching, only if the searchstring exists
    if searchstring:
        pass

    sgroup: group_t = Cardgroup.create_group(
                                                cardlist=scardlist,
                                                cardorder=scardorder,
                                                is_copylist=False,
                                                is_mutable=False,
                                                is_renamable=False,
                                                is_deleteable=True
                                                )

    rclv.groups[SEARCH_GROUP_KEY] = sgroup
