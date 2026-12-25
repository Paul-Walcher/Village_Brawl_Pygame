"""
This file provides constant defintions of palettes or
feature states of the renderable_card_listviewer class.
"""
from __future__ import annotations
from typing import Any, Callable, Type, TYPE_CHECKING

import pygame

from Frames.widgets.renderable_card_listviewer import FeatureState

if TYPE_CHECKING:
    pass

class CustomFeatureStates:

    view_only_feature_state: FeatureState = FeatureState(
                                                            group_selection_enabled = True,
                                                            group_creation_enabled = False,
                                                            group_deletion_enabled = False,
                                                            group_importing_enabled = False,
                                                            group_searching_enabled = True,
                                                            group_editing_enabled = False,
                                                            card_moving_enabled = False,
                                                            main_list_state_info_panel_shown = False,
                                                            selection_main_list_state_enabled = False,
                                                            search_while_typing = True,
                                                            mouse_wheel_scrolling_enabled = True
                                                            )
