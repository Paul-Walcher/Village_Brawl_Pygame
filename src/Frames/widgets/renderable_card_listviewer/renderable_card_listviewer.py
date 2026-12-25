from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING
from bisect import bisect_left, bisect_right
from collections import OrderedDict
from itertools import islice

import pygame

import random
from constants import (
    fequal,
    INFINITE,
    PLAYSETS_FOLDER,
    Colors,
    Fonts,
    Fontsizes,
    KeyAlternatives,
    R_ID,
    color_t,
    point_t,
    id_t,
    MENU_BUTTON_UNFOCUSED_IMAGE,
    MENU_BUTTON_FOCUSED_IMAGE
)

from pprint import pprint

import constants
import graphics
from graphics import page_t, colored_page_t, surface_with_position_t, rendered_surface_position_tuples_t
from clock import Clock
from event_queue_manager import Event
from copy import deepcopy
from context_data import ContextData
from templates.renderable_cardinfo import Renderable_CardInfo
from templates.playset_entity import PlaysetEntity
from templates.tag_template import Tag_Template

from cardgroup import Cardgroup, group_t, group_dict_t, cardlist_t, cardorder_t

# widgets
from Frames.frame import Frame
from Frames.frame_enums import FrameEnums
from Frames.widgets.label import Label
from Frames.widgets.text_input import TextInput
from Frames.widgets.dropdown_menu import DropdownMenu
from Frames.widgets.popup import Popup
from Frames.widgets.expandable_dropdown_menu import ExpandableDropdownMenu, option_trace_t, expandable_dropdown_options_t, tuple_dropdown_mapping_t
from Frames.widgets.scrollable_dropdown_menu import (
    ScrollableDropdownMenu,
    scrollable_tuple_options_t,
    scrollable_dropdown_options_t,
    scrollable_option_trace_t,
    scrollable_option_trace_element_t
)
from Frames.widgets.fading_info_text_frame import (
                                                    FadingInfoTextSeverity,
                                                    FadingInfoText,
                                                    FadingInfoTextFrame
                                                    )

from Frames.cardinfo_frames.cardinfo_frame import CardinfoFrame
from Frames.cardinfo_frames.explorer_info_frame import ExplorerInfoFrame
from Frames.cardinfo_frames.cardinfo_to_info_frame import map_cardinfo_to_info_frame

if TYPE_CHECKING:
    from modules import Modules

#importing from submodules
from Frames.widgets.renderable_card_listviewer.featurestate import FeatureState
from Frames.widgets.renderable_card_listviewer.constants import *
from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.renderable_card_listviewer.menu.menu_options import MENU_OPTIONS
from Frames.widgets.renderable_card_listviewer.sorting_functions import SortingFunctions
from Frames.widgets.renderable_card_listviewer.focused_text_input_frame import FocusedTextInputFrame
from Frames.widgets.renderable_card_listviewer.palette import Palette
from Frames.widgets.renderable_card_listviewer.menu.menu_palette import MenuPalette
from Frames.widgets.renderable_card_listviewer.fading_info_text_palette import FadingInfoTextPalette
from Frames.widgets.renderable_card_listviewer.rendering import (
                                                                    renderable_card_listviewer_rerender,
                                                                    renderable_card_listviewer_prerender,
                                                                    renderable_card_listviewer_recalculate_main_list_positions,
                                                                    renderable_card_listviewer_render_list_with_yscroll,
                                                                    renderable_card_listviewer_render_individual_card,
                                                                    renderable_card_listviewer_render_full_image,
                                                                    renderable_card_listviewer_create_deckname_text,
                                                                    renderable_card_listviewer_create_decksize_text,
                                                                    renderable_card_listviewer_create_main_list_state_info_panel,
                                                                    renderable_card_listviewer_render_main_list_state_info_panel,
                                                                    renderable_card_listviewer_get_main_list_state_info_panel_page,
                                                                    renderable_card_listviewer_get_card_subtext,
                                                                    renderable_card_listviewer_prerender_full_image
                                                                    )
from Frames.widgets.renderable_card_listviewer import rendering
from Frames.widgets.renderable_card_listviewer import group_functions
from Frames.widgets.renderable_card_listviewer.menu import dropdown_functions
from Frames.widgets.renderable_card_listviewer import tick_function
from Frames.widgets.renderable_card_listviewer import keypress_functions
from Frames.widgets.renderable_card_listviewer import animation_functions
from Frames.widgets.renderable_card_listviewer import card_moving_functions
from Frames.widgets.renderable_card_listviewer import card_selection_functions
from Frames.widgets.renderable_card_listviewer import card_importing_functions
from Frames.widgets.renderable_card_listviewer import card_searching_functions
from Frames.widgets.renderable_card_listviewer import card_amount_managing_functions
from Frames.widgets.renderable_card_listviewer import mouse_events

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer.group_functions\
    import (
            listviewer_cardlist_element_t,
            listviewer_cardlist_t
            )

    from Frames.widgets.renderable_card_listviewer.sorting_functions\
    import cardlist_sorting_function_t
    from templates.type_enums import (card_enum_t, type_enum_t, identifier_t)

# TODO
#
# 1.) Create detection and state for long enter pressed | DONE
# 2.) Create Card animation when card clicked | DONE
# --------------------------------------------------------------
# 5.) Create card amount increase/decrease when card selected via long enter pressed
# 6.) Create search menu


# types
# (class reference, amount)


class RenderableCardListviewer(Frame):


    # ==================================
    # INFO TEXTS
    # ==================================

    STANDARD_INFO_TEXT_FADING_DURATION: float = 5000#ms

    RENAMING_NOT_POSSIBLE_INFO_TEXT: FadingInfoText = FadingInfoText(
                                                                        severity=FadingInfoTextSeverity.WARNING,
                                                                        page=["Renaming for this group is disabled"],
                                                                        fading_duration=STANDARD_INFO_TEXT_FADING_DURATION
                                                                        )
    DECKNAME_ALREADY_EXISTS_INFO_TEXT: FadingInfoText = FadingInfoText(
                                                                        severity=FadingInfoTextSeverity.ERROR,
                                                                        page=["The chosen Group name already exists"],
                                                                        fading_duration=STANDARD_INFO_TEXT_FADING_DURATION
                                                                        )
    MAX_GROUP_NUMBER_REACHED_INFO_TEXT: FadingInfoText = FadingInfoText(
                                                                        severity=FadingInfoTextSeverity.ERROR,
                                                                        page=[
                                                                                "Maximum number of groups reached.",
                                                                                "Group creation failed."
                                                                                ],
                                                                        fading_duration=STANDARD_INFO_TEXT_FADING_DURATION
                                                                        )
    GROUP_UNDELETABLE_INFO_TEXT: FadingInfoText = FadingInfoText(
                                                                        severity=FadingInfoTextSeverity.WARNING,
                                                                        page=[
                                                                                "This group cannot",
                                                                                "be deleted"
                                                                                ],
                                                                        fading_duration=STANDARD_INFO_TEXT_FADING_DURATION
                                                                        )
    FULL_CARDLIST_UNEDITABLE_INFO_TEXT: FadingInfoText = FadingInfoText(
                                                                            severity=FadingInfoTextSeverity.WARNING,
                                                                            page=[
                                                                                    "The Full Cardlist",
                                                                                    "cannot be edited"
                                                                                    ],
                                                                            fading_duration=STANDARD_INFO_TEXT_FADING_DURATION
                                                                            )


    def GET_CURRENT_ROW_SHOWN_INFO_TEXT(self, current_row: int, max_row: int) -> FadingInfoText:
        """
        Returns the fading_info_text for displaying the current row.
        """
        return FadingInfoText(
                                severity=FadingInfoTextSeverity.CUSTOM,
                                page=[
                                        f"{" "*15}Row {current_row}/{max_row}{" "*15}"
                                        ],
                                fading_duration=1000,
                                custom_color=Colors.YELLOW
                                )

    def GET_MAX_SELECTED_CARDS_REACHED_INFO_TEXT(self, currently_selected: int, max_selected: int) -> FadingInfoText:
        """
        Returns the fading_info_text for the max selection reached error
        """
        return FadingInfoText(
                                severity=FadingInfoTextSeverity.WARNING,
                                page=[
                                        "Selecting this card would overstep",
                                        "the maximum amount of cards selectable.",
                                        f"{currently_selected}/{max_selected} currently selected."
                                        ],
                                fading_duration=STANDARD_INFO_TEXT_FADING_DURATION
                                )


    main_list_state_to_background_color_mapping: dict[id_t, color_r] = {
        MainListState.INFO_STATE: Colors.YELLOW,
        MainListState.SELECTION_STATE: Colors.ORANGE,
        MainListState.EDITING_STATE: Colors.GREEN
    }


    # ==================================
    # SUBFRAMES
    # ==================================

    # subframes

    # ==================================
    # INIT
    # ==================================

    def __init__(
        self,
        frame_dim: pygame.Rect,  # frame dimension, into which it is rendered into
        data: Any,
        # a dictionary of {RenderableCard(Class): amount}
        full_cardlist: cardlist_t,
        # must include at least one group. is {name: {"cardlist": {renderable_card: amount}, "mutable": (False/True), "is_copylist": (False/True)}}
        groups: group_dict_t,
        modules: Modules,  # reference to the loaded modules.
        special_info_frames: dict[Type[Renderable_CardInfo],
                                  dict[tuple[str], Type[Frame]]] = None,
        # a dictionary like: {cardclass: (list_of_groups_this_info_frame_will_be_used, instantiated frame)}
        # for the card as key, when it is clicked the frame given as value[1] will be used in all groups in value[0] instead of the normal infopage
        focus_group: str = "",
        has_focus: bool = True,
        parent_frame: Frame = None,

        # group features
        group_feature_state: FeatureState = None,
        #palette
        palette: Palette = None,

        # the name of the first shown group, must be the name of a group or None
        shown_group: str = None,

        # either showing with amount or not
        main_list_view_state: id_t = None,
        initial_main_list_state: id_t = None,

        # the maximum of picked up cards shown while moving.
        max_moving_cards_shown: int = 10,

        # delay between inputs
        key_delay: float = 200  # ms
    ):

        self.group_deletion_popup: Popup = None
        """
        The group deletion popup. Is shown before group deletion for confirmation.
        """
        self.group_importing_popup: Popup = None
        """
        Confirmation for group importing.
        """

        # variables pre init
        Frame.__init__(
            self,
            frame_enum=FrameEnums.RENDERABLE_CARDLIST_VIEWER_WIDGET,
            data=data,
            frame_dim=frame_dim,
            parent_frame=parent_frame,
            focus_group=focus_group,
            has_focus=has_focus
        )

        # ==================================
        # INIT DATA
        # ==================================

        # deepcopying, to avoid altering the references
        self.full_cardlist: cardlist_t = Cardgroup.copy_cardlist(cardlist=full_cardlist)
        """
        The full cardlist. In the form of: Class Type Reference: amount.
        Should contain all cards available.
        """
        self.groups: dict[str, group_t] = Cardgroup.get_groups_from_group_dict(groups)
        """
        A deepcopy of the given groups.
        """
        self.modules: Modules = modules
        """
        Reference to the given loaded modules class.
        """
        self.max_group_number: int = Cardgroup.max_group_number(group_dict=groups)
        """
        The maximum number of groups.
        """
        self.special_info_frames: dict[Type[Renderable_CardInfo], dict[tuple[str], Type[Frame]]] = (
            special_info_frames if special_info_frames is not None else {})
        """
        Special info frames are info frames that will be used instead of standard CardinfoFrame.

        The structure is:

        Cardclass (that gets another frame): { (tuple of groups this frame will be used for):  Frame class reference}
        """
        self.shown_group: str = shown_group
        """
        The initially shown group. Gets set later on if it is None.
        """
        self.group_to_delete: str = None
        """
        The reference to the group to delete.
        If currently no such deletion process is
        active, this is None.
        """
        self.sorting_function: cardlist_sorting_function_t = SortingFunctions.no_order
        """
        The sorting function used for sorting self.cardlist.
        Sorts by name descending on default.
        """
        self.inner_area: pygame.Rect = None
        """
        The inner area is the frame inside the without the border.
        """
        self.popup_frame_dim: pygame.Rect = None
        """
        Frame dimension for any popup.
        """
        self.wheel_pressed_xscroll_full_speed_distance: int = None
        """
        The distance from the initial wheelpress to reach full
        scrollspeed.
        """
        self.wheel_pressed_yscroll_full_speed_distance: int = None
        """
        The distance from the initial wheelpress to reach full
        scrollspeed.
        """
        self.wheel_pressed_initial_pos: point_t = None
        """
        Position where the wheel was initially pressed.
        """

        # ==================================
        # MENU LABEL
        # ==================================

        self.menu_label_surface: pygame.Surface = None
        """
        The surface onto which the menu background will be rendered.
        """
        self.menu_label_highlighted_surface: pygame.Surface = None
        """
        The surface for the menu label onto which all
        menu elements will be rendered.
        """
        self.menu_label_frame: pygame.Rect = None
        """
        The frame used for rendering the menu.
        """
        self.menu_button_frame: pygame.Rect = None
        """
        Frame for rendering the menu button.
        Relative to self.inner_menu_label_frame.
        """
        self.deckname_frame: pygame.Rect = None
        """
        Frame for rendering the deckname.
        Relative to self.inner_menu_label_frame.
        """
        self.decksize_frame: pygame.Rect = None
        """
        Frame for rendering the decksize text.
        Relative to self.inner_menu_label_frame.
        """
        self.inner_menu_label_frame: pygame.Rect = None
        """
        The menu frame after applying self.palette.menu_palette.menu_label_inner_hmargin and self.palette.menu_palette.menu_label_inner_vmargin-
        """
        self.menu_label_height: int = -1
        """
        Actual height of the menu label.
        """

        # ==================================
        # MENU BUTTON
        # ==================================

        self.menu_button_unfocused_image_rendered: pygame.Surface = None
        """
        The rendered image of the unfocused menu button.
        """
        self.menu_button_unfocused_image_rendered_pos: point_t = None
        """
        Position if the unfocused menu button image,
        relative to self.inner_menu_label_frame
        """
        self.menu_button_focused_image_rendered: pygame.Surface = None
        """
        The rendered image of the focused menu button.
        """
        self.menu_button_focused_image_rendered_pos: point_t = None
        """
        Position if the focused menu button image,
        relative to self.inner_menu_label_frame
        """
        self.menu_button_focused_image_rendered_copy: pygame.Surface = None
        """
        Copy of the original unselected menu button surface for animation purposes.
        """
        self.menu_button_focused_image_rendered_pos_copy: point_t = None
        """
        Copy of the original unselected menu button position for animation purposes.
        """
        self.menu_button_frame_copy: pygame.Rect = None
        """
        Copy of the original selected menu button surface for animation purposes.
        """

        # ==================================
        # DECKNAME
        # ==================================

        self.deckname_rendered_and_positions: surface_with_position_t = None
        """
        The deckname surface and position relative to self.inner_menu_label_frame.
        """
        self.deckname_rendered_and_positions_copy: rendered_surface_position_tuples_t = None
        """
        Copy of the rendered deckname and its position,
        since the original is being swapped out during the animation.
        """

        # ==================================
        # DECKSIZE
        # ==================================

        self.decksize_rendered_and_positions: surface_with_position_t = None
        """
        The decksize surface and position relative to self.inner_menu_label_frame.
        """

        # ==================================
        # DROPOWN MENU
        # ==================================

        self.dropdown_menu: ScrollableDropdownMenu = None
        """
        The dropdown menu for the menu bar.
        """
        self.dropdown_menu_frame: pygame.Rect = None
        """
        The frame for the dropdown menu, relative to self.frame.
        """
        self.dropdown_menu_tuple_options_dict: scrollable_tuple_options_t = None
        """
        The dropdown menu options as the tuple dictionary.
        """
        self.dropdown_menu_tuple_dropdownkey_dict: tuple_dropdown_mapping_t = None
        """
        The mapping from tuples to dropdown keys.
        """
        self.dropdown_menu_options_dict: scrollable_dropdown_options_t = None
        """
        The real dropdown menu created from self.dropdown_menu_tuple_options_dict.
        """

        #==================================
        # MAIN LIST
        #==================================

        self.main_list_frame: pygame.Rect = None
        """
        The frame where the cards will be displayed.
        Not directly, but after applying margins.
        """
        self.inner_main_list_frame: pygame.Rect = None
        """
        The actual frame where the cards will be displayed.
        Gets created after applying self.palette.main_list_hmargin and
        self.palette.main_list_vmargin to self.main_list_frame.
        """
        self.cardlist_frame: pygame.Rect = None
        """
        The frame of the main list, where the card previews are shown.
        """
        self.main_list_hseparator_width: int = -1
        """
        The actual width that will be distributed among the
        separator space. Calculated as main_list_separator_h_percentage * self.inner_main_list_frame.width
        """
        self.main_list_hseparator_size: int = -1
        """
        Actual width of the separator between 2 individual card previews.
        """
        self.main_list_vseparator_height: int = -1
        """
        The actual height that will be distributed among the
        separator space. Calculated as main_list_separator_v_percentage * self.inner_main_list_frame.height
        """
        self.main_list_vseparator_size: int = -1
        """
        Actual height of the separator between 2 individual card previews.
        """
        self.main_list_view_state: id_t = (main_list_view_state if main_list_view_state is not None else SHOW_EACH_CARD)
        """
        The way the cards are portayed.
        """
        self.main_list_cwdith: int = -1
        """
        Actual width of a card preview in the main list.
        """
        self.main_list_cheight: int = -1
        """
        Actual height of a card preview in the main list.
        """

        # ==================================
        # FULL IMAGE
        # ==================================

        self.full_image_surface: pygame.Surface = None
        """
        The surface, which will be shown when a images full image is required.
        """

        # ==================================
        # CARDINFO
        # ==================================

        self.cardinfo_frame: CardinfoFrame = None
        """
        If this frame is not None, it means this frame
        has the focus and is overlayed on top of the main list.
        """

        # ==================================
        # MAIN LIST STATE INFO PANEL
        # ==================================

        self.main_list_state_info_panel_frame: pygame.Rect = None
        """
        The panel that shows the main list state.
        """
        self.main_list_state_info_panel_inner_frame: pygame.Rect = None
        """
        Panel after applying info panel margins
        """
        self.main_list_state_info_panel_surface: pygame.Surface = None
        """
        The surface for the info panel.
        """
        self.main_list_state_info_panel: Label = None
        """
        The actual label for the info panel.
        """

        # ==================================
        # CARD PREVIEW
        # ==================================


        self.subtext_width: int = -1
        """
        Actual width of the portion designated to the subtext
        of a card preview.
        """
        self.subtext_height: int = -1
        """
        Actual height of the portion designated to the subtext
        of a card preview.
        """
        self.cardimage_width: int = -1
        """
        Actual width of the portion designated to the image
        of a card preview.
        """
        self.cardimage_height: int = -1
        """
        Actual height of the portion designated to the image
        of a card preview.
        """

        # ==================================
        # BORDER
        # ==================================

        self.border_width: int = -1
        """
        The actual border width.
        """
        self.border_height: int = -1
        """
        The actual border height.
        """
        self.border_outline_width: int = -1
        """
        Actual width of the border outline.
        """
        self.border_outline_height: int = -1
        """
        Actual height of the border outline.
        """
        self.used_border_outline_size: int = -1
        """
        The actual size of the outline,
        as a minimum margin of self.border_width, self.border_height
        """
        self.inner_border_corners: list[point_t] = []
        """
        List of the position of the inner border corners,
        in clockwise direction.
        """
        self.border_lines: list[pygame.Rect] = []
        """
        The rectangles to draw the border.
        """

        # ==================================
        # FADING INFO TEXT FRAME
        # ==================================

        self.fading_info_text_frame_dim: pygame.Rect = None
        """
        Frame where the info text frame will be rendered.
        """
        self.fading_info_text_frame: FadingInfoTextFrame = None
        """
        The fading info text frame.
        """

        # ==================================
        # GROUP IMPORT
        # ==================================

        self.group_import_tuple: tuple[str, str] = None
        """
        This specifies: (group_to_import_into, group_to_import_from)
        """

        # ==================================
        # CARD MOVING
        # ==================================

        self.moving_indices: OrderedDict[int, bool] = None
        """
        If the index is not inside this dict, it means it is not moving.
        If it is, and the entry is true, it means the index of the card is currently moving.
        """
        self.rendered_moving_indices: list[int] = None
        """
        The actual rendered indices.
        Gets recalculated only when picking up cards.
        """
        self.max_moving_cards_shown: int = max_moving_cards_shown
        """
        Maximum amount of picked up cards shown while moving cards.
        """
        self.rendered_moving_cards_width_offset: int = None
        """
        The width offset for showing each moving card.
        """
        self.rendered_moving_cards_height_offset: int = None
        """
        The height offset for showing each moving card.
        """
        self.card_moving_active: bool = False
        """
        If cards are currently being moved.
        """

        # ==================================
        # INTERNAL VARIABLES
        # ==================================

        self.selected_card_index: int = 0
        """
        The index of the currently selected card.
        Used to index the card information in self.main_list_cards_dict
        """
        self.selection_state_selected_indices: dict[str, dict[int, bool]] = {}
        """
        The selected indices during the selection state.
        If a selected index is selected its value is True, if its not
        its False or not inside the dict.
        There is also the number of cards selected key.

        For each group one selection dict might exist,
        they are created lazily.
        """
        self.selected_cards_to_amount: dict[str, dict[Type[PlaysetEntity], int]] = {}
        """
        Maps the group to the selected playset entity types and their amount.
        """
        self._state: id_t = NOTHING_FOCUSED
        """
        The state of this frame.
        Protected variable.
        self.state will be used as the state variable,
        and changing self._state will change self.prev_state
        """
        self.prev_state: id_t = None
        """
        The previous state, saved.
        """
        self._main_list_state: id_t = initial_main_list_state
        """
        The main list action state. Starts out as selection state.
        """
        self.main_list_yscroll: int = 0
        """
        Saves the amount scrolled on the current main list.
        """
        self.main_list_yscroll_copy: int = 0
        """
        Temporary copy of the yscroll, used for animations.
        """
        self.card_render_cache: OrderedDict[tuple[str, int, int],
                                            tuple[pygame.Surface, point_t]] = OrderedDict()
        """
        Cache of card images after smooth scaling.
        Key: (image_path, base_width, base_height).
        Cached positions are relative to the image's target rectangle.
        Animated size changes are applied to the cached surface, not cached
        as separate image variants.
        """
        self.text_render_cache: dict[tuple[str, int, int],
                                     rendered_surface_position_tuples_t] = {}
        """
        Cache of rendered amount labels.
        Key: (text, base_text_width, base_text_height).
        """
        self.shadow_render_cache: OrderedDict[tuple[tuple[int, int],
                                                    tuple[int, int, int, int]], pygame.Surface] = OrderedDict()
        """
        Cache of card shadow surfaces.
        Key: (surface_size, RGBA_color).
        """
        self._base_text_render_size: tuple[int, int] = (0, 0)
        """
        Standard (unanimated) dimensions used to render amount labels.
        """
        self._last_render_signature: tuple[Any, ...] | None = None
        """
        Visual state from the last prerender. Used to avoid rerendering
        an unchanged widget on every tick.
        """
        self.main_list_cards_dict: dict[int,
                                        tuple[int, pygame.Rect, pygame.Rect, int]] = {}
        """
        The dictionary for accessing the cards and their
        data by their id.
        Structured as:

        id: (self.main_list_cards_index, rectangle_for_card_image, rectangle_for_text_surfaces, y-position)

        The rectangles are relative to self.frame_dim
        """
        self.main_list_cards_rects: dict[int,
                                         list[tuple[int, int, pygame.Rect, pygame.Rect]]] = {}
        """
        The dictionary for accessing rows of cards ids and their rects.
        Structured as:

        y_position: [(self.main_list_cards_index, card_id, image rect, text rect), ...]

        image and text rect are relative to self.frame_dim.
        """
        self.main_list_row_positions: tuple[int, ...] = ()
        """
        Sorted row y-positions, allowing visible rows to be located with bisect.
        """
        self.rendered_card_previews: list[tuple[int, int,
                                       int, pygame.Rect, pygame.Rect]] = []
        """
        Saving the rendered rows for later access.
        Structured as:
        [(y_position, card_id, self.main_list_cards_index, image_rect, text_rect), ...]

        image and text rect are relative to self.frame_dim.
        """
        self.main_list_cards: listviewer_cardlist_t = []
        """
        The list of the currently loaded cards of the group, loaded as [(cardclass, amount)],
        """
        self.n_cards_shown: int = 0
        """
        The number of individual card previews currently inside the main list.
        """
        self.focused_text_input_subframe: FocusedTextInputFrame = None
        """
        Reference to the FocusedTextInputFrame if any kind of textinput
        is required.
        """
        self.fastscroll_enabled: bool = False
        """
        If fastscroll is enabled self.palette.fastscroll_duration will be used instead
        of self.rowscroll_duration.
        """

        # ==================================
        # SEARCHING VARIABLES
        # ==================================

        self.playset_entity_to_cinfo: dict[ Type[PlaysetEntity], Renderable_CardInfo ] = {}
        """
        Maps the playset entities of all groups to their infos.
        """
        self.tag_to_playset_entities: dict[ Type[Tag_Template], set[Type[PlaysetEntity]] ] = {}
        """
        Maps for each tag all its playset entities.
        """
        self.identifier_to_playset_entity: dict[ identifier_t, Type[PlaysetEntity] ] = {}
        """
        Maps the identifier to the playset entity.
        """
        self.tag_enum_to_tag: dict[str, Type[Tag_Template]] = {}
        """
        Maps the enums to the tags
        """
        self.main_list_cards_search_copy: list[tuple[Type[PlaysetEntity], int]] = None
        """
        A copy of the main list cards used for searching.
        """
        self.searching_text_input: TextInput = None
        """
        Textinput used for searching.
        """
        self.searching_text_input_frame_dim: pygame.Rect = None
        """
        The frame dim for the text input shown whilst searching.
        """
        self.searching_description_text: rendered_surface_position_tuples_t = None
        """
        The text with the description text for searching.
        """
        self.searching_description_text_frame_dim: pygame.Rect = None
        """
        Frame dimension used for the description text whilst searching.
        """
        self.searching_active: bool = False
        """
        If searching is active or not.
        """
        self.missing_cards_from_full_cardlist_indices: set[int] = None
        """
        The list of indices that are missing but present in the
        full cardlist and need to be grayed out
        whilst searching.
        """
        self.searched_group: str = None
        """
        Reference to the group being searched.
        """
        self.card_selection_during_searching: dict[Type[PlaysetEntity], int] = None
        """
        Is used to save the selection state during searching.

        Maps the playset entity to the amount of them selected.
        """

        # ==================================
        # CARD AMOUNT MANAGEMENT
        # ==================================

        self.amount_managed_card: Type[PlaysetEntity] = None
        """
        The card that is being managed.
        """
        self.amount_managed_card_current_amount: int = None
        """
        The current amount of the managed card.
        """
        self.amount_managed_card_max_amount: int = None
        """
        The maximum amount the managed card can take on.
        """
        self.amount_managed_background_surface: pygame.Surface = None
        """
        The surface used for displaying the background.
        """
        self.amount_managed_final_popup: Popup = None
        """
        The final popup to confirm the change.
        """

        #widgets
        self.amount_managed_card_preview_rect: pygame.Rect = None
        """
        The preview rect for the amount managed card.
        """
        self.amount_managed_card_preview_surface: pygame.Surface = None
        """
        The surface of the managed card.
        """
        self.amount_managed_menu_bar_surface: pygame.Surface = None
        """
        The surface for the menu bar during amount managing.
        """
        self.amount_managed_card_preview_pos: point_t = None
        """
        Position of the rendered card preview.
        """
        self.amount_managed_menu_bar_rect: pygame.Rect = None
        """
        The rectangle for the menu bar of the amount managed.
        """
        self.amount_managed_menu_bar_text_rect: pygame.Rect = None
        """
        The rectangle after applying the margins.
        """
        self.amount_managed_menu_bar_pos: point_t = None
        """
        The position of the menu bar during amount managing.
        """
        self.amount_managed_menu_bar_width: int = None
        """
        The width of the amount managed menu bar.
        """
        self.amount_managed_menu_bar_height: int = None
        """
        The height of the amount managed menu bar.
        """
        self.amount_managed_lt_rect: pygame.Rect = None
        """
        The left rectangle for the decrease sign.
        """
        self.amount_managed_text_rect: pygame.Rect = None
        """
        The rectangle for the actual text.
        """
        self.amount_managed_gt_rect: pygame.Rect = None
        """
        The right rectangle for the increase sign.
        """
        self.amount_managed_lt_rendered: rendered_surface_position_tuples_t = None
        """
        The rendered text for the lt sign.
        """
        self.amount_managed_text_rendered: rendered_surface_position_tuples_t = None
        """
        The rendered middle text. e.g. 6/7 6 of 7 cards.
        """
        self.amount_managed_gt_rendered: rendered_surface_position_tuples_t = None
        """
        The rendered text for the gt sign.
        """

        #for the final popup
        self.amount_managed_final_popup: Popup = None
        """
        The final amount managing confirmation popup.
        """

        # ==================================
        # TIME CONTROL
        # ==================================

        self.intro_delay: float = 100  # ms
        """
        The intro delay.
        """
        self.intro_delay_clock: Clock = Clock()
        """
        The intro delay clock.
        """
        self.key_delay: float = key_delay
        """
        The delay between picking up key press events.
        """
        self.key_clock: Clock = Clock()
        """
        The clock for enforcing the delay between key press detection.
        """
        self.rowscrolling_clock: Clock = Clock()
        """
        The clock for the rowscrolling animation.
        """
        self.rowscroll_copy: float = None
        """
        A copy of the original self.rowscroll_duration,
        when it needs to be swapped out for an animation.
        """
        self.deckname_selected_animation_clock: Clock = Clock()
        """
        Clock for the select animation of the deck name in the menu bar.
        """
        self.menu_button_selected_animation_clock: Clock = Clock()
        """
        The clock for the menu button selection animation.
        """
        self.enter_clock: Clock = Clock()
        """
        The clock for determining if an enter press is
        a long enter press.
        """
        self.enter_pressed_on_card_percentage: float = 0
        """
        The percentage of time passed until the enter press becomes a
        long enter press.
        """
        self.card_snapback_clock: Clock = Clock()
        """
        The clock for the snapback animation.
        """
        self.cards_dict_before_enter: tuple[int,
                                            pygame.Rect, pygame.Rect, int] = None
        """
        Saving the entry of the selected card in self.main_list_cards_dict,
        for restoring after any animation involving this card.
        """
        self.cards_rects_before_enter: list[tuple[int,
                                                  int, pygame.Rect, pygame.Rect]] = None
        """
        Saving the entry of the selected card in self.main_list_cards_rects,
        for restoring after any animation involving this card.
        """
        self.cards_rects_before_enter_index: int = -1
        """
        The saved main list index before any selection process.
        """
        self.currently_moving_cards_indices: list[int] = []
        """
        List of the currently moving cards, for rendering.
        """
        self.group_feature_state: FeatureState = group_feature_state
        """
        The group feature state. Defines what can and cannot be done using this widget.
        E.g. Group creation, Group Deletion, ...
        """
        self.palette: Palette = palette
        """
        The palette, containing visual and behavioural
        information about the renderable_card_listviewer.
        """


        # ==================================
        # FINAL ADJUSTMENTS
        # ==================================

        # creating a general feature state if no one was given
        if self.group_feature_state is None:
            self.group_feature_state = FeatureState()
        if self.palette is None:
            self.palette = Palette()

        full_cardlist_group: cardlist_t = Cardgroup.create_group(
            cardlist=self.full_cardlist,
            is_copylist=True,
            is_mutable=False,
            is_renamable=False,
            is_deleteable=False
        )
        # adding the full cardlist to the group
        self.groups[FULL_CARDLIST_NAME] = full_cardlist_group

        # setting the shown group
        self.shown_group = (
            shown_group if shown_group is not None else list(self.groups.keys())[0])

        if self._main_list_state is None:
            self._main_list_state = MainListState.INFO_STATE

        # rerendering
        self.rerender()

    # ==================================
    # PROPERTIES
    # ==================================

    @property
    def state(self) -> id_t:
        """
        For getting self._state via self.state.
        """
        return self._state

    @state.setter
    def state(self, new_state: id_t) -> None:
        """
        Sets the new state, updates self.prev_state.
        """
        self.prev_state = self._state
        self._state = new_state

    @property
    def main_list_state(self) -> id_t:
        return self._main_list_state

    @main_list_state.setter
    def main_list_state(self, new_state: id_t) -> None:
        """
        Sets the new state, then changes all visual objects
        tied to the main list state.
        """

        if self._main_list_state != new_state:
            self._change_main_list_state(new_state)

            if self.main_list_state_info_panel_frame is not None:
                if self.group_feature_state.main_list_state_info_panel_shown:
                    self.main_list_state_info_panel = Label(
                        frame_dim=graphics.position_relative(
                            anchor_rect=self.main_list_state_info_panel_frame,
                            make_relative_rect=self.main_list_state_info_panel_inner_frame
                        ),
                        font=self.palette.font,
                        label_page=self.get_main_list_state_info_panel_page(),
                        background_color=self.palette.main_list_state_info_panel_background_color
                    )

    # ==================================
    # MAIN LIST STATE CHANGING
    # ==================================

    def _change_main_list_state(self, new_state: id_t) -> None:
        """
        Changes the main list state, and performs any
        finalizing optimizations.
        """

        # finalization
        if self.main_list_state == MainListState.INFO_STATE:
            pass
        elif self.main_list_state == MainListState.SELECTION_STATE:
            pass

        # setting the new state
        self._main_list_state = new_state

        self.state = MAIN_LIST_FOCUSED
        self.create_dropdown_menu()

        self.raise_prerender_flag()

    # ==================================
    # ON FOCUS CHANGES
    # ==================================

    @override
    def on_focus_gained(self, lost_focus_frame: Frame) -> None:
        """
        @override on_focus_gained.
        """
        try:
            # state change
            if lost_focus_frame is self.group_deletion_popup:
                self.state = MAIN_LIST_FOCUSED

            elif self.searching_active:

                if lost_focus_frame is self.searching_text_input:
                    self.state = NOTHING_FOCUSED
                    self.selected_card_index = -1

                    self.key_clock.start()
                    self.raise_prerender_flag()

        except AttributeError as ae:
            pass

    @override
    def on_focus_lost(self, gained_focus_frame: Frame) -> None:
        """
        @override on_focus_lost
        """
        pass

    # ==================================
    # EVENT BINDING
    # ==================================

    @override
    def bind_events(self) -> None:
        """
        @overwrite: Frame.bind_events
        """

        if self.is_focused():
            if (type(self.data) == ContextData):
                if (self.data.mouse_enabled):
                    self.add_pygame_event_callback(etype=pygame.MOUSEMOTION, data=None, putback=False, func=self.mouse_motion)
                    self.add_pygame_event_callback(etype=pygame.MOUSEWHEEL, data=None, putback=False, func=self.mouse_wheel)
                    self.add_pygame_event_callback(etype=pygame.MOUSEBUTTONDOWN, data=None, putback=False, func=self.mouse_button_down)
                    self.add_pygame_event_callback(etype=pygame.MOUSEBUTTONUP, data=None, putback=False, func=self.mouse_button_up)

    # ==================================
    # VALIDITY CHECKS
    # ==================================

    def _check_validity(self) -> None:
        """
        Checks the validity of the own variables.
        """
        if len(self.groups) == 0:
            raise RuntimeError("You need at least one group")
        if len(self.groups) - 1 > self.max_group_number:  # -1 for full_cardlist
            raise RuntimeError("Too many groups. Adjust your max_group_size")
        if self.palette.cards_per_line <= 0 or self.palette.cards_per_column <= 0:
            raise RuntimeError(
                "cards_per_line and cards_per_column have to be greater than 0")

        # checking the group and full cardlists consistency.
        # if the group has a cardclass where the amount is greater than the full cardlist
        # and is no copylist, its invalid.

        for (groupname, group) in self.groups.items():

            # checking if it is copylist
            is_copylist: bool = Cardgroup.is_copylist(group=group)
            if is_copylist:
                # skip copylists
                continue

            # otherwise, check amounts
            cardlist: cardlist_t = Cardgroup.cardlist(group=group)
            for (cardclass, amount) in cardlist.items():

                # a group has more of this card than allowed: error
                if amount > self.full_cardlist[cardclass]:
                    raise RuntimeError(
                        f"ERROR:    Group {groupname} has more copies of {str(cardclass)} than the full cardlist.\n"
                        f"          {groupname}: {str(amount)} > full_cardlist: {str(self.full_cardlist[cardclass])}"
                    )

        # no error, groups were valid

    # ==================================
    # MOUSE_EVENTS
    # ==================================

    def mouse_motion(self, event: pygame.event.Event, data: Any) -> None:
        """
        Uses mouse_events.mouse_motion
        """
        mouse_events.mouse_motion(self, event, data)

    def mouse_wheel(self, event: pygame.event.Event, data: Any) -> None:
        """
        Uses mouse_events.mouse_wheel
        """
        mouse_events.mouse_wheel(self, event, data)

    def mouse_button_down(self, event: pygame.event.Event, data: Any) -> None:
        """
        Uses mouse_events.mouse_button_down
        """
        mouse_events.mouse_button_down(self, event, data)

    def mouse_button_up(self, event: pygame.event.Event, data: Any) -> None:
        """
        Uses mouse_events.mouse_button_up
        """
        mouse_events.mouse_button_up(self, event, data)

    # ==================================
    # RENDERING
    # ==================================

    @override
    def rerender(self):
        """
        Uses renderable_card_listviewer_rerender.
        """
        renderable_card_listviewer_rerender(self)

    @override
    def prerender(self) -> None:
        """
        Uses renderable_card_listviewer_prerender
        """
        renderable_card_listviewer_prerender(self)

    def create_deckname_text(self) -> None:
        """
        Uses renderable_card_listviewer_create_deckname_text
        """
        renderable_card_listviewer_create_deckname_text(self)

    def create_decksize_text(self) -> None:
        """
        Uses renderable_card_listviewer_create_decksize_text
        """
        renderable_card_listviewer_create_decksize_text(self)

    def create_main_list_state_info_panel(self) -> None:
        """
        Uses renderable_card_listviewer_create_main_list_state_info_panel
        """
        renderable_card_listviewer_create_main_list_state_info_panel(self)

    def render_main_list_state_info_panel(self, screen: pygame.Surface, x: int, y: int):
        """
        Uses renderable_card_listviewer_render_main_list_state_info_panel
        """
        renderable_card_listviewer_render_main_list_state_info_panel(self, screen=screen, x=x, y=y)


    def get_main_list_state_info_panel_page(self) -> colored_page_t:
        """
        Uses renderable_card_listviewer_get_main_list_state_info_panel_page
        """
        return renderable_card_listviewer_get_main_list_state_info_panel_page(self)

    def recalculate_main_list_positions(self, keep_current_state: bool = False):
        """
        Uses renderable_card_listviewer_recalculate_main_list_positions.
        """
        renderable_card_listviewer_recalculate_main_list_positions(self, keep_current_state)

    def render_list_with_yscroll(self) -> None:
        """
        Renders only visible card rows and reuses cached image, text, and
        Uses renderable_card_listviewer_render_list_with_yscroll.
        """
        renderable_card_listviewer_render_list_with_yscroll(self)


    def render_individual_card(
                                self,
                                cy: int,
                                id_index: int,
                                main_list_cards_idx: int,
                                img_rect: pygame.Rect,
                                text_rect: pygame.Rect
                                ) -> None:
        """
        Uses renderable_card_listviewer_render_individual_card.
        """
        renderable_card_listviewer_render_individual_card(
                                                            self,
                                                            cy=cy,
                                                            id_index=id_index,
                                                            main_list_cards_idx=main_list_cards_idx,
                                                            img_rect=img_rect,
                                                            text_rect=text_rect
                                                            )


    def prerender_full_image(self, custom_rect: pygame.Rect = None) -> tuple[pygame.Surface, point_t]:
        """
        Uses renderable_card_listviewer_prerender_full_image
        """
        return renderable_card_listviewer_prerender_full_image(self, custom_rect=custom_rect)

    def render_full_image(self, cinfo: Renderable_CardInfo, custom_rect: pygame.Rect = None) -> tuple[pygame.Surface, point_t]:
        """
        Uses renderable_card_listviewer_render_full_image
        """
        return renderable_card_listviewer_render_full_image(self, cinfo=cinfo, custom_rect=custom_rect)

    def create_popup_menu(
                            self,
                            text_page: page_t,
                            option_pages: list[page_t]
                            ) -> Popup:
        """
        Uses rendering.create_popup_menu(rclv, text_page, option_pages)

        Creates and returns a popup menu with the given messages.
        """
        return rendering.create_popup_menu(self, text_page=text_page, option_pages=option_pages)

    def get_card_subtext(
                        self,
                        y_position: int,
                        id_index: int,
                        main_list_index: int,
                        img_rect: pygame.Rect,
                        text_rect: pygame.Rect
                        ) -> str:
        """
        Uses renderable_card_listviewer_get_card_subtext
        """
        return renderable_card_listviewer_get_card_subtext(
                                                            self,
                                                            y_position=y_position,
                                                            id_index=id_index,
                                                            main_list_index=main_list_index,
                                                            img_rect=img_rect,
                                                            text_rect=text_rect
                                                            )

    # ==================================
    # GROUP ACTIONS
    # ==================================

    def reload_current_group(self, keep_current_state: bool = False) -> None:
        """
        Uses group_functions.reload_current_group
        """
        group_functions.reload_current_group(self, keep_current_state=keep_current_state)

    def get_shown_group_decksize(self) -> int:
        """
        Uses group_functions.get_shown_group_decksize
        """
        return group_functions.get_shown_group_decksize(self)

    def add_group(
                    self,
                    groupname: str,
                    cardlist: cardlist_t = None,
                    is_mutable: bool = True,
                    is_copylist: bool = False,
                    is_renamable: bool = True,

                    max_cards_selected: int = INFINITE,
                    max_size: int = INFINITE

                    ) -> bool:
        """
        Uses group_functions.add_group

        This creates a mew group with the given variables.
        Returns True on success, False on failure.
        """
        return group_functions.add_group(
                                            self,
                                            groupname=groupname,
                                            cardlist=cardlist,
                                            is_mutable=is_mutable,
                                            is_copylist=is_copylist,
                                            is_renamable=is_renamable,
                                            max_cards_selected=max_cards_selected,
                                            max_size=max_size
                                            )

    # ==================================
    # INFO TEXT ACTIONS
    # ==================================

    # for getting the info text flag
    def info_text_active(self) -> bool:
        """
        If the info text is currently active or not.
        """
        return self.fading_info_text_frame.info_text_active()


    # ==================================
    # DROPDOWN MENU ACTIONS
    # ==================================

    def create_dropdown_menu_dict(self) -> scrollable_tuple_options_t:
        """
        Uses dropdown_functions.create_dropdown_menu_dict

        Creates the tuple options for the own dropdown menu.
        """
        return dropdown_functions.create_dropdown_menu_dict(self)


    def handle_dropdown_menu_selection(self, event: pygame.event.Event) -> None:
        """
        Uses dropdown_functions.handle_dropdown_menu_selection

        Handles actions taken when a event
        from the own dropdown menu is received.
        """
        dropdown_functions.handle_dropdown_menu_selection(self, event=event)


    def create_dropdown_menu(self) -> None:
        """
        Uses dropdown_functions.create_dropdown_menu

        Creates the own dropdown menu.
        """
        dropdown_functions.create_dropdown_menu(self)

    def reload_dropdown_menu_with_progress(self) -> None:
        """
        Uses dropdown_functions.reload_dropdown_menu_with_progress

        Reloads the dropdown menu whilst keeping the
        selection state the same.
        """
        dropdown_functions.reload_dropdown_menu_with_progress(self)

    # ==================================
    # TICK FUNCTIONS AND ANIMATION HANDLING
    # ==================================

    def _get_render_signature(self) -> tuple[Any, ...]:
        """Return the state values that can change the rendered widget."""
        return (
            self.state,
            self.prev_state,
            self.selected_card_index,
            self.main_list_yscroll,
            self.shown_group,
            self.main_list_view_state,
            self.is_focused(),
            self.info_text_active(),
            self.focused_text_input_subframe is not None
        )

    def _needs_continuous_prerender(self) -> bool:
        """Return True while a visual animation or timed effect is running."""
        animated_states = (
            MOVING_ONE_ROW_UP,
            MOVING_ONE_ROW_DOWN,
            MOVING_ALL_ROWS_UP,
            DECKNAME_SELECTED_ANIMATION,
            MENU_BUTTON_SELECTED_ANIMATION,
            CARD_SNAPBACK_ANIMATION,
            GROUP_DELETION_POPUP_SHOWN,
            GROUP_IMPORTING_POPUP_SHOWN,
            CARDINFO_SLIDING_IN,
            CARDINFO_SLIDING_OUT,
            SEARCHING_TEXTINPUT_FOCUSED
        )

        return (
            self.state in animated_states
            or (
                self.state == ENTER_PRESSED
                and self.prev_state == MAIN_LIST_FOCUSED
            )
            or (
                self.state == MOUSE_ENTER_PRESSED
                and self.prev_state == MAIN_LIST_FOCUSED
            )
            or self.state == DROPDOWN_MENU_ACTIVE
            or self.info_text_active()
            or self.focused_text_input_subframe is not None
        )

    @override
    def tick(self) -> Frame:
        """
        Uses tick_function.tick()

        @override tick
        """
        return tick_function.tick(self)


    """
    INTERACTION FUNCTIONS
    """

    def left_pressed(self) -> None:
        """
        Uses keypress_functions.left_pressed
        """
        keypress_functions.left_pressed(self)

    def right_pressed(self) -> None:
        """
        Uses keypress_functions.right_pressed
        """
        keypress_functions.right_pressed(self)


    def up_pressed(self) -> None:
        """
        Uses keypress_functions.up_pressed
        """
        keypress_functions.up_pressed(self)

    def down_pressed(self) -> None:
        """
        Uses keypress_functions.down_pressed
        """
        keypress_functions.down_pressed(self)

    def enter_pressed(self) -> None:
        """
        Uses keypress_functions.enter_pressed
        """
        keypress_functions.enter_pressed(self)

    def long_enter_pressed(self) -> None:
        """
        Uses keypress_functions.long_enter_pressed
        """
        keypress_functions.long_enter_pressed(self)

    def back_pressed(self) -> None:
        """
        Uses keypress_functions.back_pressed
        """
        keypress_functions.back_pressed(self)

    def escape_pressed(self) -> None:
        """
        Uses keypress_functions.escape_pressed
        """
        keypress_functions.escape_pressed(self)

    # animation functions

    def initialize_move_one_row_up(self) -> None:
        """
        Uses animation_functions.initialize_move_one_row_up
        """
        animation_functions.initialize_move_one_row_up(self)

    def move_one_row_up(self) -> None:
        """
        Uses animation_functions.move_one_row_up
        """
        animation_functions.move_one_row_up(self)

    def finalize_move_one_row_up(self) -> None:
        """
        Uses animation_functions.initialize_move_one_row_up
        """
        animation_functions.finalize_move_one_row_up(self)

    def initialize_move_one_row_down(self) -> None:
        """
        Uses animation_functions.initialize_move_one_row_down
        """
        animation_functions.initialize_move_one_row_down(self)

    def move_one_row_down(self) -> None:
        """
        Uses animation_functions.move_one_row_down
        """
        animation_functions.move_one_row_down(self)

    def finalize_move_one_row_down(self) -> None:
        """
        Uses animation_functions.finalize_move_one_row_down
        """
        animation_functions.finalize_move_one_row_down(self)

    def initialize_move_all_rows_up(self) -> None:
        """
        Uses animation_functions.initialize_move_all_rows_up
        """
        animation_functions.initialize_move_all_rows_up(self)

    def move_all_rows_up(self) -> None:
        """
        Uses animation_functions.move_all_rows_up
        """
        animation_functions.move_all_rows_up(self)

    def finalize_move_all_rows_up(self) -> None:
        """
        Uses animation_functions.finalize_move_all_rows_up
        """
        animation_functions.finalize_move_all_rows_up(self)

    def initialize_deckname_selected_animation(self) -> None:
        """
        Uses animation_functions.initialize_deckname_selected_animation
        """
        animation_functions.initialize_deckname_selected_animation(self)

    def deckname_selected_animation(self) -> None:
        """
        Uses animation_functions.deckname_selected_animation
        """
        animation_functions.deckname_selected_animation(self)

    def finalize_deckname_selected_animation(self) -> None:
        """
        Uses animation_functions.finalize_deckname_selected_animation
        """
        animation_functions.finalize_deckname_selected_animation(self)

    def initialize_menu_button_selected_animation(self) -> None:
        """
        Uses animation_functions.initialize_menu_button_selected_animation
        """
        animation_functions.initialize_menu_button_selected_animation(self)

    def menu_button_selected_animation(self) -> None:
        """
        Uses animation_functions.menu_button_selected_animation
        """
        animation_functions.menu_button_selected_animation(self)

    def finalize_menu_button_selected_animation(self) -> None:
        """
        Uses animation_functions.finalize_menu_button_selected_animation
        """
        animation_functions.finalize_menu_button_selected_animation(self)

    def initialize_deck_renaming_frame(self) -> None:
        """
        Uses animation_functions.initialize_deck_renaming_frame
        """
        animation_functions.initialize_deck_renaming_frame(self)

    def initialize_deck_creation_frame(self) -> None:
        """
        Uses animation_functions.initialize_deck_creation_frame
        """
        animation_functions.initialize_deck_creation_frame(self)

    def finalize_deck_creation_frame(self) -> None:
        """
        Uses animation_functions.finalize_deck_creation_frame
        """
        animation_functions.finalize_deck_creation_frame(self)

    def card_pressed_animation(self) -> None:
        """
        Uses animation_functions.card_pressed_animation
        """
        animation_functions.card_pressed_animation(self)

    def initialize_card_snapback_animation(self) -> None:
        """
        Uses animation_functions.initialize_card_snapback_animation
        """
        animation_functions.initialize_card_snapback_animation(self)

    def card_snapback_animation(self) -> None:
        """
        Uses animation_functions.card_snapback_animation
        """
        animation_functions.card_snapback_animation(self)

    def finalize_card_snapback_animation(self) -> None:
        """
        Uses animation_functions.finalize_card_snapback_animation
        """
        animation_functions.finalize_card_snapback_animation(self)

    # ==================================
    # CARD MOVING
    # ==================================

    def initialize_card_moving(self) -> None:
        """
        Uses card_moving_functions.initialize_card_moving

        Initializes card movement.
        """
        card_moving_functions.initialize_card_moving(self)

    def add_current_card_to_moving_cards(self) -> None:
        """
        Uses card_moving_functions.add_current_card_to_moving_cards.

        Adds the current card to the moving cards.
        """
        card_moving_functions.add_current_card_to_moving_cards(self)

    def remove_last_added_card_with_same_cardclass_from_moving_cards(self, cardclass: Type[PlaysetEntity]) -> None:
        """
        Uses card_moving_functions.remove_last_added_card_with_same_cardclass_from_moving_cards

        Removes the last card that was added that has the same cardclass
        as the class given.
        If no card has the same class, this method does nothing.
        """
        card_moving_functions.remove_last_added_card_with_same_cardclass_from_moving_cards(self, cardclass=cardclass)

    def dump_moving_cards(self, n_cards: int) -> None:
        """
        Uses card_moving_functions.dump_moving_cards.

        dumps the first selected n_cards moving cards onto the current card position.
        Starts with the first selected card.
        """
        card_moving_functions.dump_moving_cards(self, n_cards=n_cards)

    def finalize_moving_cards(self) -> None:
        """
        Uses card_moving_functions.finalize_moving_cards.

        Finalizes the moving state.
        """
        card_moving_functions.finalize_moving_cards(self)

    # ==================================
    # CARDINFO FRAME
    # ==================================

    def initialize_cardinfo_frame(self) -> None:
        """
        Uses animation_functions.initialize_cardinfo_frame

        Initializes the cardinfo frame by sliding in.
        """
        animation_functions.initialize_cardinfo_frame(self)

    # ==================================
    # CARD SELECTION
    # ==================================

    def card_selection_triggered(self, select_all: bool = False) -> None:
        """
        Uses card_selection_functions.card_selection_triggered

        When a card is supposed to be selected during
        cardselection state.

        If select all all cards of the same cardclass
        inside the group will be selected if the
        current card is not selected, otherwise unselected.
        """
        card_selection_functions.card_selection_triggered(self, select_all=select_all)

    def get_selected_cards(self) -> dict[str, dict[Type[Renderable_CardInfo], int]]:
        """
        Uses card_selection_functions.get_selected_cards

        Returns a dictionary like:

        {
            groupname: {
                        cardclass: amount
                            }
        },

        which is the selected cards, grouped by groupname and mapped to
        the amount of the same class selected.
        """
        return card_selection_functions.get_selected_cards(self)

    # ==================================
    # GROUP IMPORTING
    # ==================================

    def initialize_group_importing(self) -> None:
        """
        Uses card_importing_functions.initialize_group_importing

        Initializes group importing.
        Creates the popup, then changes the state.
        """
        card_importing_functions.initialize_group_importing(self)


    def trigger_group_importing(self) -> None:
        """
        Uses card_importing_functions.trigger_group_importing

        Actually handles the group importing.
        This directly changes the group in self.groups.
        """
        card_importing_functions.trigger_group_importing(self)


    # ==================================
    # GROUP SEARCHING
    # ==================================

    def initialize_searching(self) -> None:
        """
        Uses card_searching_functions.initialize_searching.

        This initializes the searching functionality.
        """
        card_searching_functions.initialize_searching(self)

    def create_searching_widgets(self) -> None:
        """
        Uses rendering.create_searching_widgets

        This creates the textinput as well as the text shown for
        searching.
        """
        rendering.create_searching_widgets(self)

    def create_searchgroup(
                            self,
                            searchstring: str = ""
                            ) -> None:
        """
        Uses card_searching_functions.create_searchgroup
        """

        card_searching_functions.create_searchgroup(self, searchstring=searchstring)

    def search_cards(
                        self,
                        cardlist: cardlist_t,
                        searchstring: str = ""
                        ) -> tuple[cardlist_t, cardorder_t]:
        """
        Uses card_searching_functions.search_cards

        Returns the cards in the searchgroup that fall under the pattern
        of searchstring.
        """
        return card_searching_functions.search_cards(self, cardlist=cardlist, searchstring=searchstring)

    def try_add_card_from_full_cardlist_in_search(self) -> None:
        """
        Uses card_searching_functions.try_add_card_from_full_cardlist_in_search

        Tries to add the currently selected card to the search group,
        if it is a card from the full cardlist not currently in the
        group searched.
        """
        card_searching_functions.try_add_card_from_full_cardlist_in_search(self)

    def finalize_card_searching(self) -> None:
        """
        Uses card_searching_functions.finalize_card_searching

        Deinitializes the card search.
        """
        card_searching_functions.finalize_card_searching(self)

    # ==================================
    # CARD AMOUNT MANAGING
    # ==================================

    def initialize_managing_card_amount(self) -> None:
        """
        Uses card_amount_managing_function.initialize_managing_card_amount

        Initializes the managing card amount pipeline.
        """
        card_amount_managing_functions.initialize_managing_card_amount(self)

    def render_managing_card_amount_text_surface(self) -> None:
        """
        Uses card_amount_managing_functions.render_managing_card_amount_text_surface

        Reprints the text after a change.
        """
        card_amount_managing_functions.render_managing_card_amount_text_surface(self)

    def finalize_managing_card_amount(self, change_card_amount: bool = False) -> None:
        """
        Uses card_amount_managing_function.finalize_managing_card_amount

        IDeinitializes the managing card amount pipeline.
        If change_card_amount == True, the amount in the shown group will be changed.
        """
        card_amount_managing_functions.finalize_managing_card_amount(self, change_card_amount=change_card_amount)

    # ==================================
    # GROUP DELETION
    # ==================================

    def initialize_group_deletion(self, group_to_delete: str) -> None:
        """
        Uses group_functions.initialize_group_deletion

        Initializes group deletion.
        Creates the popup, then changes the state.
        """
        group_functions.initialize_group_deletion(self, group_to_delete=group_to_delete)

    def delete_group(self, group_to_delete: str) -> None:
        """
        Uses group_functions.delete_group.

        Deletes the current group.
        """
        group_functions.delete_group(self, group_to_delete=group_to_delete)

    # ==================================
    # EXTERNAL USER ACTIONS
    # ==================================

    def save_current_group_state(self) -> None:
        """
        Uses group_functions.save_current_group_state

        Saves the current group state into self.groups.
        Be aware that self.groups is only a deepcopy of the given
        groups in __init__.
        """
        group_functions.save_current_group_state(self)


    def increase_selected_card_amount(self, amount: int) -> bool:
        """
        Uses group_functions.increase_selected_card_amount

        Increases the selected card amount by amount.
        Returns True if possible (if the amount stays equal or below
        the cardamount listed for the cardclass in the full cardlist)
        """
        return group_functions.increase_selected_card_amount(self, amount=amount)


    def decrease_selected_card_amount(self, amount: int) -> bool:
        """
        Uses group_functions.decrease_selected_card_amount

        Decreases the selected card amount by amount.
        Returns True if possible (if the amount stays above or equal to 0)
        else False.
        """
        return group_functions.decrease_selected_card_amount(self, amount=amount)

    def get_card_with_amount(self, index: int) -> tuple[Type[Renderable_CardInfo], int]:
        """
        Uses group_functions.get_card_with_amount

        Returns the cardclass with amount at the given index.
        """
        return group_functions.get_card_with_amount(self, index=index)

    def get_selected_card_with_amount(self) -> tuple[Type[Renderable_CardInfo], int]:
        """
        Uses group_functions.get_selected_card_with_amount

        Uses card_selection_functions.get_selected_card_with_amount
        Returns the currently selected cardclass with amount.
        """
        return group_functions.get_selected_card_with_amount(self)

    def cardorder_from_main_list_cards(self) -> cardorder_t:
        """
        Uses group_functions.cardorder_from_main_list_cards

        Returns a cardorder constructed from self.main_list_cards.
        """
        return group_functions.cardorder_from_main_list_cards(self)
