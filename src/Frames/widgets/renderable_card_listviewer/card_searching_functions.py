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
from bisect import bisect_left, bisect_right

from templates.renderable_cardinfo import Renderable_CardInfo
from templates.playset_entity import PlaysetEntity
from templates.tag_template import Tag_Template

from Frames.widgets.fading_info_text_frame import (
                                                    FadingInfoTextSeverity,
                                                    FadingInfoText,
                                                    FadingInfoTextFrame
                                                    )
from Frames.widgets.text_input import TextInput

from Frames.widgets.renderable_card_listviewer.constants import *
from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.renderable_card_listviewer.sorting_functions import SortingFunctions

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
    Initializes the searching functionality.
    """

    rclv.create_searching_widgets()

    rclv.searching_active = True
    rclv.state = MAIN_LIST_FOCUSED
    rclv.main_list_view_state = SHOW_SEARCH
