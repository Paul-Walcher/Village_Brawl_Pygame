"""
This class handles
rerender, as well as prerender.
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

from pprint import pprint

from templates.renderable_cardinfo import Renderable_CardInfo
from templates.playset_entity import PlaysetEntity
from templates.tag_template import Tag_Template

from Frames.widgets.popup import Popup
from Frames.widgets.fading_info_text_frame import (
                                                    FadingInfoTextSeverity,
                                                    FadingInfoText,
                                                    FadingInfoTextFrame
                                                    )
from Frames.widgets.label import Label
from Frames.widgets.text_input import TextInput

from Frames.widgets.renderable_card_listviewer.constants import *
from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.renderable_card_listviewer.sorting_functions import SortingFunctions
from Frames.widgets.renderable_card_listviewer.fading_info_text_palette import FadingInfoTextPalette

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer.renderable_card_listviewer import RenderableCardListviewer
    from cardgroup import (
                            cardlist_t,
                            cardorder_t,
                            group_t
                            )

def _reconstruct_selected_indices(rclv: RenderableCardListviewer, cardorder: cardorder_t) -> None:
    """
    Reconstruct the selected indices after reloading the group,
    since the cards positions may have changed.
    """

    cadict: dict[Type[PlaysetEntity], int] = rclv.selected_cards_to_amount[rclv.shown_group].copy()

    max_selected_cards: int = sum(cadict.values())
    idx: int = 0
    selected_cards: int = 0

    new_selected_cards: dict[Any, Any] = {}

    for ret in cardorder:

        ctype, amount = ret

        if (ctype in cadict):

            scards: int = min(cadict[ctype], amount)

            new_selected_cards.update({idx + i: True for i in range(scards)})
            cadict[ctype] -= scards

            selected_cards += scards

            if (selected_cards >= max_selected_cards):
                break

        idx += amount

    new_selected_cards[SELECTED_CARDS_AMOUNT_KEY] = selected_cards

    rclv.selection_state_selected_indices[rclv.shown_group] = new_selected_cards

def renderable_card_listviewer_rerender(rclv: RenderableCardListviewer) -> None:
    """
    Rerendering
    """

    """
    VALIDITY CHECK
    """
    rclv._check_validity()

    rclv.main_list_state = MainListState.INFO_STATE
    # resetting selection indices
    rclv.selection_state_selected_indices = {}

    rclv.searching_active = False
    rclv.missing_cards_from_full_cardlist_indices = None
    #now we fill the mappings for the search
    rclv.playset_entity_to_cinfo = {}
    rclv.tag_to_playset_entities = {}
    rclv.identifier_to_playset_entity = {}
    rclv.tag_enum_to_tag = {}

    for groupname in rclv.groups:

        gclist: cardlist_t = Cardgroup.cardlist(rclv.groups[groupname])

        for ple in gclist.keys():

            cinfo: Renderable_CardInfo = ple.info()

            rclv.identifier_to_playset_entity[cinfo.identifier()] = ple

            if ple not in rclv.playset_entity_to_cinfo:
                rclv.playset_entity_to_cinfo[ple] = cinfo

            for tag in rclv.playset_entity_to_cinfo[ple].tags:

                ttype: Type[Tag_Template] = type(tag)

                if ttype not in rclv.tag_to_playset_entities:
                    rclv.tag_to_playset_entities[ttype] = set()

                rclv.tag_to_playset_entities[ttype].add(ple)
                rclv.tag_enum_to_tag[tag.own_enum] = ttype


    #=====================
    # MOUSE SCROLL SPEED
    #=====================

    rclv.wheel_pressed_xscroll_full_speed_distance = int(rclv.width * rclv.palette.wheel_pressed_xscroll_full_speed_percentage)
    rclv.wheel_pressed_yscroll_full_speed_distance = int(rclv.height * rclv.palette.wheel_pressed_yscroll_full_speed_percentage)

    """
    INFO TEXT
    """

    iheight: int = int(rclv.height * rclv.palette.fading_info_text_palette.info_text_vlen_p)

    rclv.fading_info_text_frame_dim = pygame.Rect(
                                                    0,
                                                    rclv.height - iheight,
                                                    int(rclv.width *
                                                        rclv.palette.fading_info_text_palette.info_text_hlen_p),
                                                    iheight
                                                    )

    rclv.fading_info_text_frame = FadingInfoTextFrame(
                                                        frame_dim=rclv.fading_info_text_frame_dim,
                                                        parent_frame=rclv,
                                                        focus_group=rclv.focus_group,
                                                        has_focus=False,

                                                        font=rclv.palette.font,
                                                        background_color=rclv.palette.fading_info_text_palette.background_color,

                                                        safe_color=rclv.palette.fading_info_text_palette.safe_color,
                                                        warning_color=rclv.palette.fading_info_text_palette.warning_color,
                                                        error_color=rclv.palette.fading_info_text_palette.error_color,

                                                        info_text_hmargin=rclv.palette.fading_info_text_palette.info_text_hmargin,
                                                        info_text_vmargin=rclv.palette.fading_info_text_palette.info_text_vmargin,

                                                        outline_size_p=rclv.palette.fading_info_text_palette.outline_size_p,
                                                        outline_color=rclv.palette.fading_info_text_palette.outline_color
                                                        )

    """
    FULL FRAME + BORDER FRAME
    """
    #getting the card managing amount preview rect
    rclv.amount_managed_card_preview_rect = graphics.apply_margins(
                                                                    rclv.frame_dim,
                                                                    rclv.palette.full_card_managing_size_percentage,
                                                                    rclv.palette.full_card_managing_size_percentage
                                                                    )
    rclv.amount_managed_menu_bar_width = int(rclv.palette.card_amount_menu_bar_width_p * rclv.width)
    rclv.amount_managed_menu_bar_height = int(rclv.palette.card_amount_menu_bar_height_p * rclv.height)

    rclv.amount_managed_menu_bar_pos = (
                                            (rclv.width // 2 - (rclv.amount_managed_menu_bar_width // 2)),
                                            rclv.amount_managed_card_preview_rect.y\
                                            + rclv.amount_managed_card_preview_rect.height
                                        )

    rclv.amount_managed_menu_bar_rect = pygame.Rect(
                                                    0, 0,
                                                    rclv.amount_managed_menu_bar_width,
                                                    rclv.amount_managed_menu_bar_height
                                                    )

    rclv.amount_managed_menu_bar_text_rect = graphics.apply_margins(
                                                                    rclv.amount_managed_menu_bar_rect,
                                                                    rclv.palette.card_amount_menu_bar_text_hmargin,
                                                                    rclv.palette.card_amount_menu_bar_text_vmargin
                                                                    )

    rclv.amount_managed_lt_rect,\
    _s1,\
    rclv.amount_managed_text_rect,\
    _s2,\
    rclv.amount_managed_gt_rect = graphics.split_rect_horizontally(
                                                                    rclv.amount_managed_menu_bar_text_rect,
                                                                    rclv.palette.card_amount_menu_bar_lt_amount_gt_split
                                                                    )

    # resetting card index
    rclv.selected_card_index = 0
    # creating the full image surface
    rclv.full_image_surface = pygame.Surface(
        (rclv.width, rclv.height), pygame.SRCALPHA)
    # getting border width and height
    rclv.border_width = int(rclv.palette.border_frame_margin * rclv.width)
    rclv.border_height = int(rclv.palette.border_frame_margin * rclv.height)
    # the inner area is the frame inside without the border
    rclv.inner_area = pygame.Rect(
        rclv.border_width,
        rclv.border_height,
        rclv.width - 2*rclv.border_width,
        rclv.height - 2*rclv.border_height

    )
    relative_inner_frame_dim = graphics.position_relative(
        anchor_rect=rclv.frame_dim, make_relative_rect=rclv.inner_area)
    # popup frame
    rclv.popup_frame_dim = graphics.apply_margins(
        relative_inner_frame_dim, rclv.palette.popup_hmargin, rclv.palette.popup_vmargin)
    # calculating actual border outline sizes
    rclv.border_outline_width = int(
        rclv.border_width * rclv.palette.border_frame_outline_margin)
    rclv.border_outline_height = int(
        rclv.border_height * rclv.palette.border_frame_outline_margin)
    # selecting
    rclv.used_border_outline_size = min(
        rclv.border_outline_width, rclv.border_outline_height)
    # the inner border corners
    rclv.inner_border_corners = [
        (rclv.border_width-rclv.used_border_outline_size,
         rclv.border_height - rclv.used_border_outline_size),
        (rclv.width - rclv.border_width,
         rclv.border_height - rclv.used_border_outline_size),
        (rclv.width - rclv.border_width, rclv.height -
         rclv.border_height + rclv.used_border_outline_size),
        (rclv.border_width - rclv.used_border_outline_size,
         rclv.height - rclv.border_height)
    ]
    # (rect, color)
    rclv.border_lines = [
        (pygame.Rect(0, 0, rclv.width, rclv.border_height), rclv.palette.border_frame_color),
        (pygame.Rect(rclv.width - rclv.border_width, 0,
                     rclv.border_width, rclv.height), rclv.palette.border_frame_color),
        (pygame.Rect(0, 0, rclv.border_width,
                     rclv.height), rclv.palette.border_frame_color),
        (pygame.Rect(0, rclv.height - rclv.border_height,
                     rclv.width, rclv.border_height), rclv.palette.border_frame_color),

        # outer outline
        (pygame.Rect(
            0, 0, rclv.width, rclv.border_outline_height), rclv.palette.border_frame_outline_color),
        (pygame.Rect(rclv.width - rclv.border_outline_width, 0,
                     rclv.border_outline_width, rclv.height), rclv.palette.border_frame_outline_color),
        (pygame.Rect(0, 0, rclv.border_outline_width,
                     rclv.height), rclv.palette.border_frame_outline_color),
        (pygame.Rect(0, rclv.height - rclv.border_outline_height, rclv.width,
                     rclv.border_outline_height), rclv.palette.border_frame_outline_color)

        # inner outline will be calculated
    ]

    # helper function, connects the inner border corners
    def rs(p1: point_t, p2: point_t) -> pygame.Rect:
        """
        This inner function calculates
        the rectangles for the inner outline.
        """

        x: int = p1[0]
        y: int = p1[1]
        # x and y of the first point

        w: int = p2[0] - p1[0]
        if w == 0:
            w = rclv.used_border_outline_size

        h: int = p2[1] - p1[1]
        if h == 0:
            h = rclv.used_border_outline_size

        if w < 0 or h < 0:

            x = p2[0]
            y = p2[1]

            w = p1[0] - p2[0]
            if w == 0:
                w = rclv.used_border_outline_size

            h = p1[1] - p2[1]
            if h == 0:
                h = rclv.used_border_outline_size

        # x, y are the top left, w and h the width
        # if any of the width or height are the same,
        # they are on top of each other and need to be
        # expanded by the used border outline size

        return pygame.Rect(x, y, w, h)

    # creating the render rectangles
    for i in range(len(rclv.inner_border_corners)+1):
        # wrap around by one to connect the last point with the first

        i1: int = i % len(rclv.inner_border_corners)
        i2: int = (i+1) % len(rclv.inner_border_corners)
        # indices
        p1: point_t = None  # the first point
        p2: point_t = None  # the second point
        p1, p2 = rclv.inner_border_corners[i1], rclv.inner_border_corners[i2]
        # constructing and adding a rect to the border lines.
        rclv.border_lines.append(
            (rs(p1, p2), rclv.palette.border_frame_outline_color))

    """
    MENU LABEL AND INNER MENU LABEL
    """
    rclv.menu_label_height = int(
        rclv.inner_area.height * rclv.palette.menu_palette.menu_label_vmargin)
    rclv.menu_label_surface = pygame.Surface(
        (rclv.inner_area.width, rclv.menu_label_height), pygame.SRCALPHA)
    rclv.menu_label_highlighted_surface = rclv.menu_label_surface.copy()
    rclv.menu_label_highlighted_surface.fill(
        (*rclv.palette.menu_palette.menu_label_highlighted_color, rclv.palette.menu_palette.menu_label_highlighted_alpha))
    rclv.menu_label_surface_pos = (rclv.inner_area.x, rclv.inner_area.y)
    # calculating menu label dimensions
    rclv.menu_label_frame = rclv.inner_area.copy()
    rclv.menu_label_frame.height = rclv.menu_label_height
    # inner menu label is the label after applying the margins
    rclv.inner_menu_label_frame = rclv.menu_label_frame.copy()
    rclv.inner_menu_label_frame = graphics.apply_margins(
        rclv.inner_menu_label_frame, rclv.palette.menu_palette.menu_label_inner_hmargin, rclv.palette.menu_palette.menu_label_inner_vmargin)

    """
    -----------------------------------------
    SEARCHING WIDGETS
    -----------------------------------------
    """

    searching_split_percentages: list[float] = [0.2, 0.1, 0.7]
    #the percentages for the searching widgets.
    inner_menu_rect: pygame.Rect = graphics.position_relative(rclv.menu_label_frame, rclv.inner_menu_label_frame)

    rclv.searching_description_text_frame_dim,\
    searching_distance,\
    rclv.searching_text_input_frame_dim = graphics.split_rect_horizontally(inner_menu_rect, percentages=searching_split_percentages)

    """
    -----------------------------------------
    MENU LABEL WIDGETS
    -----------------------------------------
    """

    # now calculating the menu options
    rclv.menu_button_frame, \
        rclv.deckname_frame, \
        rclv.decksize_frame = graphics.split_rect_horizontally(
            pygame.Rect(
                rclv.inner_menu_label_frame.x - rclv.menu_label_frame.x,
                rclv.inner_menu_label_frame.y - rclv.menu_label_frame.y,
                rclv.inner_menu_label_frame.width,
                rclv.inner_menu_label_frame.height
            ),

            [
                rclv.palette.menu_palette.menu_label_menu_button_hmargin,
                1.0 -
                (rclv.palette.menu_palette.menu_label_menu_button_hmargin +
                 rclv.palette.menu_palette.menu_label_decksize_text_hmargin),
                rclv.palette.menu_palette.menu_label_decksize_text_hmargin
            ]
        )
    # now rendering the menu items
    # rendering the menu button
    rclv.menu_button_unfocused_image_rendered, \
        rclv.menu_button_unfocused_image_rendered_pos = graphics.img_load_and_position_smoothscale(
            rclv.palette.menu_palette.menu_button_unfocused_image, rclv.menu_button_frame)
    rclv.menu_button_focused_image_rendered, \
        rclv.menu_button_focused_image_rendered_pos = graphics.img_load_and_position_smoothscale(
            rclv.palette.menu_palette.menu_button_focused_image, rclv.menu_button_frame)

    """
    -----------------------------------------
    CARD POSITION CALCULATIONS
    -----------------------------------------
    """

    # getting the inner area for the cardlist
    rclv.main_list_frame = relative_inner_frame_dim.copy()

    rclv.main_list_frame.y += rclv.menu_label_frame.height
    rclv.main_list_frame.height -= rclv.menu_label_frame.height

    # getting the inner main list
    rclv.inner_main_list_frame = graphics.apply_margins(
        rclv.main_list_frame, rclv.palette.main_list_hmargin, rclv.palette.main_list_vmargin)

    """
    -----------------------------------------
    MAIN LIST STATE INFO PANEL
    -----------------------------------------
    """

    rclv.create_main_list_state_info_panel()

    rclv.create_dropdown_menu()
    # now getting the card positions
    rclv.recalculate_main_list_positions()

    rclv.key_clock.start()
    rclv.intro_delay_clock.start()
    # prerendering
    rclv.raise_prerender_flag()


#=============================
# PRERENDER
#=============================

def renderable_card_listviewer_prerender(rclv: RenderableCardListviewer) -> None:
    """
    Prerendering.
    """

    rclv.surface.fill(rclv.palette.main_list_color)

    if (rclv.state == MANAGING_CARD_AMOUNT):

        rclv.surface.blit(rclv.amount_managed_background_surface, (0, 0))
        rclv.surface.blit(rclv.amount_managed_menu_bar_surface, rclv.amount_managed_menu_bar_pos)
        return

    if (rclv.state == MANAGING_CARD_AMOUNT_FINAL_POPUP_SHOWN):

        rclv.surface.blit(rclv.amount_managed_background_surface, (0, 0))
        rclv.amount_managed_final_popup.render(rclv.surface)
        return

    rclv.menu_label_surface.fill(rclv.palette.menu_palette.menu_label_color)
    # rendering visible cards
    rclv.render_list_with_yscroll()

    for rect, color in rclv.border_lines:
        pygame.draw.rect(rclv.surface, color, rect)

    if not rclv.searching_active:
        if rclv.state == MENU_BUTTON_FOCUSED:
            rclv.menu_label_highlighted_surface = pygame.Surface(
                (rclv.menu_button_frame.width, rclv.menu_button_frame.height), pygame.SRCALPHA)
            rclv.menu_label_highlighted_surface.fill(
                (*rclv.palette.menu_palette.menu_label_highlighted_color, rclv.palette.menu_palette.menu_label_highlighted_alpha))
            rclv.menu_label_surface.blit(
                rclv.menu_label_highlighted_surface, (rclv.menu_button_frame.x, rclv.menu_button_frame.y))
        elif rclv.state == MENU_DECKNAME_FOCUSED:
            rclv.menu_label_highlighted_surface = pygame.Surface(
                (rclv.deckname_frame.width, rclv.deckname_frame.height), pygame.SRCALPHA)
            rclv.menu_label_highlighted_surface.fill(
                (*rclv.palette.menu_palette.menu_label_highlighted_color, rclv.palette.menu_palette.menu_label_highlighted_alpha))
            rclv.menu_label_surface.blit(
                rclv.menu_label_highlighted_surface, (rclv.deckname_frame.x, rclv.deckname_frame.y))
        elif rclv.state == MENU_DECKSIZE_FOCUSED:
            rclv.menu_label_highlighted_surface = pygame.Surface(
                (rclv.decksize_frame.width, rclv.decksize_frame.height), pygame.SRCALPHA)
            rclv.menu_label_highlighted_surface.fill(
                (*rclv.palette.menu_palette.menu_label_highlighted_color, rclv.palette.menu_palette.menu_label_highlighted_alpha))
            rclv.menu_label_surface.blit(
                rclv.menu_label_highlighted_surface, (rclv.decksize_frame.x, rclv.decksize_frame.y))
        # widgets
        # button
        button_img = (rclv.menu_button_focused_image_rendered if rclv.state in

                      [MENU_BUTTON_FOCUSED,
                       MENU_BUTTON_SELECTED_ANIMATION]

                      else rclv.menu_button_unfocused_image_rendered)

        button_pos = (rclv.menu_button_focused_image_rendered_pos if rclv.state in

                      [MENU_BUTTON_FOCUSED,
                       MENU_BUTTON_SELECTED_ANIMATION]

                      else rclv.menu_button_unfocused_image_rendered_pos)

        rclv.menu_label_surface.blit(button_img, button_pos)
        # deckname
        for surf, pos in rclv.deckname_rendered_and_positions:
            rclv.menu_label_surface.blit(surf, pos)
        for surf, pos in rclv.decksize_rendered_and_positions:
            rclv.menu_label_surface.blit(surf, pos)

    else:
        #searching is active
        graphics.render_rendered_surface_position_tuples(rclv.menu_label_surface, rclv.searching_description_text)
        rclv.searching_text_input.render(rclv.menu_label_surface)

    # bliting the widgets onto the label
    rclv.surface.blit(rclv.menu_label_surface, rclv.menu_label_surface_pos)

    # rendering the main list state info panel
    if rclv.palette.main_list_state_info_panel_shown and rclv.group_feature_state.main_list_state_info_panel_shown:
        rclv.render_main_list_state_info_panel(
            rclv.surface, rclv.main_list_state_info_panel_frame.x, rclv.main_list_state_info_panel_frame.y)

    rclv.fading_info_text_frame.render(rclv.surface)

    if rclv.state == DROPDOWN_MENU_ACTIVE or\
            (rclv.state == ENTER_PRESSED and rclv.prev_state == DROPDOWN_MENU_ACTIVE):

        rclv.dropdown_menu.render(rclv.surface)

    if rclv.state == FULL_IMAGE_SHOWN:
        rclv.surface.blit(rclv.full_image_surface, (0, 0))
    elif rclv.focused_text_input_subframe is not None:
        rclv.focused_text_input_subframe.render(rclv.surface)

    # checking for group deletion popup
    if rclv.state == GROUP_DELETION_POPUP_SHOWN:
        rclv.group_deletion_popup.render(rclv.surface)
    elif rclv.state == GROUP_IMPORTING_POPUP_SHOWN:
        rclv.group_importing_popup.render(rclv.surface)
    elif rclv.state in [
        CARDINFO_SLIDING_IN,
        CARDINFO_SHOWN,
        CARDINFO_SLIDING_OUT
    ]:

        rclv.cardinfo_frame.render(rclv.surface)

def renderable_card_listviewer_prerender_full_image(
                                                    rclv: RenderableCardListviewer,
                                                    custom_rect: pygame.Rect = None
                                                    ) -> tuple[pygame.Surface, point_t]:

    """
    Returns the rendered image and its position.
    """
    if rclv.n_cards_shown == 0:
        return

    if custom_rect is None:
        custom_rect = rclv.frame_dim

    rclv.full_image_surface.fill(
        (*rclv.palette.full_image_background_color, rclv.palette.full_image_background_alpha))
    # rendering the image
    main_list_card_idx = rclv.main_list_cards_dict[rclv.selected_card_index][0]
    cinfo = rclv.main_list_cards[main_list_card_idx][0].info()

    img_path = cinfo.card_image_path

    isurf, ipos = graphics.img_load_and_position_smoothscale(
        img_path, custom_rect)
    rclv.full_image_surface.blit(isurf, ipos)

    return (isurf, ipos)


#=========================
# RECALCULATION
#=========================

def renderable_card_listviewer_recalculate_main_list_positions(
                                                                rclv: RenderableCardListviewer,
                                                                keep_current_state: bool = False
                                                                ) -> None:
    """
    The method to recalculate
    the rectangles and positions of the card previews.

    if keep_current_state == True,
    the cards wont be reloaded, the yscroll will stay the same,
    and the selected index will only change if it is invalid.
    """
    # Keep cached resources when only the group/order changes. They depend
    # on the render dimensions, not on the card's screen position.
    previous_image_size = (rclv.cardimage_width, rclv.cardimage_height)
    previous_text_size = rclv._base_text_render_size

    # getting the separator width
    rclv.main_list_hseparator_width = int(
        rclv.inner_main_list_frame.width * rclv.palette.main_list_separator_h_percentage)
    rclv.main_list_vseparator_height = int(
        rclv.inner_main_list_frame.height * rclv.palette.main_list_separator_v_percentage)
    # getting the remaining width
    rclv.main_list_hseparator_size = (
        rclv.main_list_hseparator_width // (rclv.palette.cards_per_line-1) if rclv.palette.cards_per_line > 1 else 0)
    rclv.main_list_vseparator_size = (rclv.main_list_vseparator_height // (
        rclv.palette.cards_per_column-1) if rclv.palette.cards_per_column > 1 else 0)
    # calculating the shown cardsizes
    rclv.main_list_cwidth = (rclv.inner_main_list_frame.width -
                             rclv.main_list_hseparator_width) // rclv.palette.cards_per_line
    rclv.main_list_cheight = (rclv.inner_main_list_frame.height -
                              rclv.main_list_vseparator_height) // rclv.palette.cards_per_column

    # setting the movement offsets
    rclv.rendered_moving_cards_width_offset = rclv.main_list_cwidth // rclv.max_moving_cards_shown
    rclv.rendered_moving_cards_height_offset = rclv.main_list_cheight // rclv.max_moving_cards_shown

    if not keep_current_state:

        gcards = []
        gcardorder: cardorder_t = Cardgroup.cardorder(group=rclv.groups[rclv.shown_group])

        if rclv.main_list_view_state == SHOW_EACH_CARD or rclv.main_list_view_state == SHOW_SEARCH:
            # give each card its own entry
            gcards = []

            for (cclass, amount) in gcardorder:
                for i in range(amount):
                    gcards.append((cclass, 1))

        elif rclv.main_list_view_state == SHOW_WITH_AMOUNT:

            gcards = []

            #no cardorder needed, construct from cardlist
            clist: cardlist_t = Cardgroup.cardlist(group=rclv.groups[rclv.shown_group])

            for (cclass, amount) in clist.items():
                gcards.append((cclass, amount))

        if rclv.sorting_function is not SortingFunctions.no_order:
            #sort and reconstruct cardorder
            rclv.main_list_cards = rclv.sorting_function(gcards)
            #reset the sorting function
            rclv.sorting_function = SortingFunctions.no_order

            new_cardorder: cardorder_t = rclv.cardorder_from_main_list_cards()
            Cardgroup.cardorder(group=rclv.groups[rclv.shown_group], cardorder=new_cardorder)

            if (rclv.shown_group in rclv.selected_cards_to_amount):
                _reconstruct_selected_indices(rclv, new_cardorder)

        else:

            rclv.main_list_cards = gcards


        rclv.selected_card_index = 0
        rclv.main_list_yscroll = 0

    if rclv.main_list_view_state == SHOW_SEARCH:
        rclv.missing_cards_from_full_cardlist_indices = set()

    # rendering all cards, and adding their position
    rclv.subtext_width = 0
    rclv.subtext_height = 0
    rclv.cardimage_width = 0
    rclv.cardimage_height = 0
    rclv.main_list_card_height = 0

    if rclv.main_list_view_state == SHOW_WITH_AMOUNT:
        rclv.subtext_width = rclv.main_list_cwidth
        rclv.subtext_height = int(
            rclv.main_list_cheight * rclv.palette.subtext_margin)
        rclv.cardimage_width = rclv.main_list_cwidth
        rclv.cardimage_height = rclv.main_list_cheight - rclv.subtext_height
    else:
        rclv.subtext_width = 0
        rclv.subtext_height = 0
        rclv.cardimage_width = rclv.main_list_cwidth
        rclv.cardimage_height = rclv.main_list_cheight

    # Text surfaces are rendered into the standard text rectangle. During
    # the pressed-card animation, the cached result is scaled to the
    # animated rectangle instead of being rerendered at every size.
    base_text_rect = graphics.apply_margins(
        pygame.Rect(0, 0, rclv.subtext_width, rclv.subtext_height),
        rclv.palette.cardtext_hmargin,
        rclv.palette.cardtext_vmargin
    )
    rclv._base_text_render_size = base_text_rect.size

    current_image_size = (rclv.cardimage_width, rclv.cardimage_height)
    if previous_image_size != current_image_size:
        rclv.card_render_cache.clear()
        rclv.shadow_render_cache.clear()

    if previous_text_size != rclv._base_text_render_size:
        rclv.text_render_cache.clear()

    cx = rclv.inner_main_list_frame.x + \
        (rclv.inner_main_list_frame.width // 2 -
         rclv.main_list_cwidth // 2 if rclv.palette.cards_per_line == 1 else 0)
    cy = rclv.inner_main_list_frame.y + \
        (rclv.inner_main_list_frame.height // 2 -
         rclv.main_list_cheight // 2 if rclv.palette.cards_per_column == 1 else 0)

    main_list_cards_index = 0
    count = 0
    card_id_index = 0

    rclv.main_list_cards_dict = {}
    rclv.main_list_cards_rects = {}

    """
    Creating and assigning card previews.
    """

    searched_group_cardlist: cardlist_t = None
    current_search_group_cardlist: cardlist_t = None
    searching_missing_dict: dict[ Type[PlaysetEntity], int ] = None

    #to calculate which indices need to be shown as missing
    if rclv.searching_active:

        searched_group_cardlist = Cardgroup.cardlist(rclv.groups[rclv.searched_group])
        current_search_group_cardlist = Cardgroup.cardlist(rclv.groups[rclv.shown_group]) #shown group is the search group
        searching_missing_dict = {cclass: 0 for cclass in current_search_group_cardlist.keys()}

    for cardclass, amount in rclv.main_list_cards:

        if amount == 0:
            main_list_cards_index += 1
            continue

        if rclv.main_list_view_state == SHOW_WITH_AMOUNT:

            img_rect = pygame.Rect(
                cx, cy, rclv.cardimage_width, rclv.cardimage_height)
            text_rect = pygame.Rect(
                cx, cy + rclv.cardimage_height, rclv.subtext_width, rclv.subtext_height)
            # applying the margins
            text_rect = graphics.apply_margins(
                text_rect, rclv.palette.cardtext_hmargin, rclv.palette.cardtext_vmargin)

            if cy not in rclv.main_list_cards_rects:
                rclv.main_list_cards_rects[cy] = []

            rclv.main_list_cards_rects[cy].append(
                (card_id_index, main_list_cards_index, img_rect, text_rect))
            rclv.main_list_cards_dict[card_id_index] = (
                main_list_cards_index, img_rect, text_rect, cy)

            main_list_cards_index += 1
            card_id_index += 1

            cx += rclv.main_list_cwidth + rclv.main_list_hseparator_size

            if not (card_id_index) % rclv.palette.cards_per_line:

                cx = rclv.inner_main_list_frame.x + \
                    (rclv.inner_main_list_frame.width // 2 -
                     rclv.main_list_cwidth // 2 if rclv.palette.cards_per_line == 1 else 0)
                cy += rclv.main_list_cheight + rclv.main_list_vseparator_size

        elif rclv.main_list_view_state == SHOW_EACH_CARD or rclv.main_list_view_state == SHOW_SEARCH:

            #getting the max in the saved search group

            if rclv.main_list_view_state == SHOW_SEARCH:
                #look for missing indices
                if cardclass not in searching_missing_dict:
                    searching_missing_dict[cardclass] = 0

                if (cardclass not in searched_group_cardlist or searching_missing_dict[cardclass] >= searched_group_cardlist[cardclass]):
                    rclv.missing_cards_from_full_cardlist_indices.add(card_id_index)

                searching_missing_dict[cardclass] += 1 #amount is 1

            for cardcp in range(amount):

                img_rect = pygame.Rect(
                    cx, cy, rclv.cardimage_width, rclv.cardimage_height)
                text_rect = pygame.Rect(
                    cx, cy + rclv.cardimage_height, rclv.subtext_width, rclv.subtext_height)

                if cy not in rclv.main_list_cards_rects:
                    rclv.main_list_cards_rects[cy] = []

                rclv.main_list_cards_rects[cy].append(
                    (card_id_index, main_list_cards_index, img_rect, text_rect))
                rclv.main_list_cards_dict[card_id_index] = (
                    main_list_cards_index, img_rect, text_rect, cy)

                card_id_index += 1

                cx += rclv.main_list_cwidth + rclv.main_list_hseparator_size

                if not (card_id_index) % rclv.palette.cards_per_line:

                    cx = rclv.inner_main_list_frame.x + \
                        (rclv.inner_main_list_frame.width // 2 -
                         rclv.main_list_cwidth // 2 if rclv.palette.cards_per_line == 1 else 0)
                    cy += rclv.main_list_cheight + rclv.main_list_vseparator_size

            main_list_cards_index += 1

    rclv.n_cards_shown = card_id_index
    # Dict insertion order follows the ascending row positions generated
    # above, so this tuple is sorted and can be searched with bisect.
    rclv.main_list_row_positions = tuple(rclv.main_list_cards_rects)

    # rendering the name
    rclv.create_deckname_text()
    # rendering the decksize
    rclv.create_decksize_text()

    # checking the selected index
    if rclv.selected_card_index < 0 or rclv.selected_card_index >= rclv.n_cards_shown:
        rclv.selected_card_index = 0

    #deleting the selection state if invalid
    if not keep_current_state:

        if (rclv.shown_group in rclv.selection_state_selected_indices):
            rclv.selection_state_selected_indices[rclv.shown_group] = {SELECTED_CARDS_AMOUNT_KEY: 0}
            rclv.selected_cards_to_amount[rclv.shown_group] = {}

def renderable_card_listviewer_render_list_with_yscroll(rclv: RenderableCardListviewer) -> None:
    """
    Renders only visible card rows and reuses cached image, text, and
    shadow surfaces wherever possible.
    """
    rclv.rendered_card_previews = []

    row_positions = rclv.main_list_row_positions
    if not row_positions:
        return

    # Find the first and last rows intersecting the visible list area.
    # This avoids scanning every row when the card list is very large.
    visible_top = (
        rclv.inner_main_list_frame.y
        - rclv.main_list_yscroll
        - rclv.main_list_cheight
    )
    visible_bottom = (
        rclv.inner_main_list_frame.bottom
        - rclv.main_list_yscroll
    )
    first_row = bisect_left(row_positions, visible_top)
    after_last_row = bisect_right(row_positions, visible_bottom)

    for cy in row_positions[first_row:after_last_row]:
        for id_index, main_list_cards_idx, img_rect, text_rect in rclv.main_list_cards_rects[cy]:

            if rclv.card_moving_active:
                if id_index in rclv.moving_indices and rclv.moving_indices[id_index]:
                    continue

            rclv.render_individual_card(
                cy=cy,
                id_index=id_index,
                main_list_cards_idx=main_list_cards_idx,
                img_rect=img_rect,
                text_rect=text_rect
            )

    if rclv.card_moving_active:

        # getting the rects
        base_main_list_cards_index, \
            base_img_rect, \
            base_text_rect, \
            base_cy = rclv.main_list_cards_dict[rclv.selected_card_index]

        base_img_rect = base_img_rect.copy()
        base_text_rect = base_text_rect.copy()
        # getting the offset
        base_img_rect.x -= 2 * rclv.rendered_moving_cards_width_offset
        base_img_rect.y -= 2 * rclv.rendered_moving_cards_height_offset

        base_text_rect.x -= 2 * rclv.rendered_moving_cards_width_offset
        base_text_rect.y -= 2 * rclv.rendered_moving_cards_height_offset

        # adding offsets for showing the cards
        base_img_rect.x += len(rclv.rendered_moving_indices) * \
            rclv.rendered_moving_cards_width_offset
        base_img_rect.y -= len(rclv.rendered_moving_indices) * \
            rclv.rendered_moving_cards_height_offset

        base_text_rect.x += len(rclv.rendered_moving_indices) * \
            rclv.rendered_moving_cards_width_offset
        base_text_rect.y -= len(rclv.rendered_moving_indices) * \
            rclv.rendered_moving_cards_height_offset

        for id_index in rclv.rendered_moving_indices[::-1]:

            main_list_cards_idx, \
                img_rect, \
                text_rect, \
                cy = rclv.main_list_cards_dict[id_index]

            # render from back to front
            rclv.render_individual_card(
                cy=base_cy,
                id_index=id_index,
                main_list_cards_idx=main_list_cards_idx,
                img_rect=base_img_rect,
                text_rect=base_text_rect
            )

            # shifting
            base_img_rect.x -= rclv.rendered_moving_cards_width_offset
            base_img_rect.y += rclv.rendered_moving_cards_height_offset

            base_text_rect.x -= rclv.rendered_moving_cards_width_offset
            base_text_rect.y += rclv.rendered_moving_cards_height_offset

def renderable_card_listviewer_render_individual_card(
    rclv: RenderableCardListviewer,
    cy: int,
    id_index: int,
    main_list_cards_idx: int,
    img_rect: pygame.Rect,
    text_rect: pygame.Rect
) -> None:
    """
    Renders the individual card at id_index.
    """

    base_image_width = img_rect.width
    base_image_height = img_rect.height

    selected_image_width: int = int(0.7 * base_image_width)
    selected_image_height: int = int(0.7 * base_image_height)

    rclv.rendered_card_previews.append(
        (cy, id_index, main_list_cards_idx, img_rect, text_rect))
    cinfo = rclv.main_list_cards[main_list_cards_idx][0].info()

    # Cache the image at its normal layout size. Card-press
    # animation changes the rectangle every tick, so cache the
    # stable base surface and scale that surface for the animation.

    img_render_width: int = base_image_width
    img_render_height: int = base_image_height

    base_full_rect: pygame.Rect = pygame.Rect(0, 0,
                                              img_rect.width,
                                              img_rect.height
                                              )

    positioned_base_full_rect: pygame.Rect = base_full_rect.copy()

    positioned_base_full_rect.x = img_rect.x
    positioned_base_full_rect.y = img_rect.y + rclv.main_list_yscroll

    # changing appearance for selected cards
    if rclv.main_list_state == MainListState.SELECTION_STATE:
        if rclv.shown_group in rclv.selection_state_selected_indices:

            gsdict = rclv.selection_state_selected_indices[rclv.shown_group]

            if id_index in gsdict and gsdict[id_index]:

                img_render_width = selected_image_width
                img_render_height = selected_image_height


    keystr: str = cinfo.card_image_path

    if rclv.main_list_view_state == SHOW_SEARCH:
        if id_index in rclv.missing_cards_from_full_cardlist_indices:
            keystr = MISSING_KEYNAME(keystr)

    image_key = (
        keystr,
        img_render_width,
        img_render_height
    )
    cached_image = rclv.card_render_cache.get(image_key)
    if cached_image is None:

        img_size_rect: pygame.Rect = pygame.Rect(
            0, 0, image_key[1], image_key[2])
        img_surf, pos = graphics.img_load_and_position_smoothscale(
            cinfo.card_image_path,
            img_size_rect
        )

        if IS_MISSING_KEYNAME(keystr):
            img_surf = pygame.transform.grayscale(img_surf)

        # correcting the position
        cached_image = (img_surf, pos)
        rclv.card_render_cache[image_key] = cached_image
        if len(rclv.card_render_cache) > CARD_IMAGE_CACHE_LIMIT:
            rclv.card_render_cache.popitem(last=False)
    else:
        rclv.card_render_cache.move_to_end(image_key)

    img, base_img_pos = cached_image
    img_pos = base_img_pos

    img_render_pos = (
        img_rect.x + img_pos[0] + (img_rect.width - img_render_width) // 2,
        img_rect.y + img_pos[1] + (img_rect.height - img_render_height) // 2 + rclv.main_list_yscroll
    )

    if (
        rclv.selected_card_index == id_index
        and rclv.state == MAIN_LIST_FOCUSED
    ):
        # Scale the selected card slightly. Use integer dimensions
        # because pygame.transform.scale expects integer sizes.
        img_render_pos = (
                            img_render_pos[0] - int(rclv.palette.selected_card_size_increase_percentage * img.get_width()),
                            img_render_pos[1] - int(rclv.palette.selected_card_size_increase_percentage * img.get_height())
                            )
        img = graphics.scale_surface(img=img, scale=(1.0+rclv.palette.selected_card_size_increase_percentage), scale_function=pygame.transform.smoothscale)

    rendered_img_rect: pygame.Rect = pygame.Rect(
        img_render_pos[0],
        img_render_pos[1],
        img.get_width(),
        img.get_height()
    )

    shadow_rect = rendered_img_rect.copy()
    shadow_rect.x += int(rclv.palette.cardshadow_hoffset_p * shadow_rect.width)
    shadow_rect.y += int(rclv.palette.cardshadow_voffset_p * shadow_rect.height)

    shadow_color = (
        (*Colors.BLACK, rclv.palette.cardshadow_alpha)
        if (
            id_index != rclv.selected_card_index
            or rclv.state != MAIN_LIST_FOCUSED
        )
        else (*FadingInfoTextPalette.main_list_state_to_background_color_mapping[rclv.main_list_state], rclv.palette.selected_cardshadow_alpha)
    )

    # Shadow surfaces are identical for cards with equal size and
    # color; reuse them instead of allocating one every frame.
    shadow_key = (shadow_rect.size, shadow_color)
    shadow_surf = rclv.shadow_render_cache.get(shadow_key)
    if shadow_surf is None:
        shadow_surf = pygame.Surface(shadow_rect.size, pygame.SRCALPHA)
        shadow_surf.fill(shadow_color)
        rclv.shadow_render_cache[shadow_key] = shadow_surf
        if len(rclv.shadow_render_cache) > SHADOW_CACHE_LIMIT:
            rclv.shadow_render_cache.popitem(last=False)
    else:
        rclv.shadow_render_cache.move_to_end(shadow_key)

    # the selection color if this card is currently selected during selection state
    if rclv.main_list_state == MainListState.SELECTION_STATE\
            and rclv.shown_group in rclv.selection_state_selected_indices:
        # checking if this card is selected
        gsdict = rclv.selection_state_selected_indices[rclv.shown_group]

        if id_index in gsdict and\
                gsdict[id_index]:

            select_color: color_t = None

            if id_index != rclv.selected_card_index:
                select_color = (
                    *rclv.palette.card_selected_in_selection_state_color, rclv.palette.cardshadow_alpha)
            else:

                r1, g1, b1 = rclv.palette.card_selected_in_selection_state_color
                r2, g2, b2 = FadingInfoTextPalette.main_list_state_to_background_color_mapping[
                    rclv.main_list_state]

                select_color = (
                    (r1 + r2) // 2,
                    (g1 + g2) // 2,
                    (b1 + b2) // 2,
                    rclv.palette.cardshadow_alpha
                )

            selection_rect = graphics.apply_margins(rendered_img_rect, -0.25, -0.25)
            rclv.surface.fill(select_color, rect=selection_rect)

        else:
            rclv.surface.blit(shadow_surf, (shadow_rect.x, shadow_rect.y))

    else:
        rclv.surface.blit(shadow_surf, (shadow_rect.x, shadow_rect.y))

    rclv.surface.blit(img, img_render_pos)

    card_subtext: str = rclv.get_card_subtext(
        y_position=cy,
        id_index=id_index,
        main_list_index=main_list_cards_idx,
        img_rect=img_rect,
        text_rect=text_rect
    )


    if card_subtext is not None:

        base_text_width, base_text_height = text_rect.width, text_rect.height
        text_key = (card_subtext, base_text_width, base_text_height)
        trend = rclv.text_render_cache.get(text_key)

        if trend is None:
            trend = graphics.render_page_from_chars(
                rclv.palette.font,
                [card_subtext],
                pygame.Rect(0, 0, base_text_width, base_text_height),
                rclv.palette.card_text_description_color,
                centered=True,
                vertical_centered=True
            )
            #if we are in a enter pressed state do not cache
            if not (rclv.state == ENTER_PRESSED and rclv.selected_card_index == id_index):
                rclv.text_render_cache[text_key] = trend

        # The text rectangle also changes during the pressed-card
        # animation. Scale the cached text layout instead of
        # rendering the same string again at every animation step.

        for surf, pos in trend:

            rclv.surface.blit(
                surf,
                    (
                    pos[0] + text_rect.x,
                    pos[1] + text_rect.y + rclv.main_list_yscroll
                    )
                )


def renderable_card_listviewer_render_full_image(
                                                    rclv: RenderableCardListviewer,
                                                    cinfo: Renderable_CardInfo,
                                                    custom_rect: pygame.Rect = None
                                                    ) -> tuple[pygame.Surface, point_t]:
    """
    Renders the image of the given cardinfo as a full image.
    Returns the rendered image and its position.
    """
    if custom_rect is None:
        custom_rect = rclv.frame_dim

    cw, ch = custom_rect.width // 2, int(custom_rect.height * 0.9)
    center_frame = pygame.Rect(cw // 2, (custom_rect.height - ch) // 2, cw, ch)
    cimage = cinfo.get_card_image_rendered(center_frame)
    cpos = graphics.get_center_with_surface(cimage, center_frame)

    rclv.full_image_surface.fill((*Colors.BLACK, 200))
    rclv.full_image_surface.blit(cimage, cpos)

    return (cimage, cpos)

def renderable_card_listviewer_create_deckname_text(rclv: RenderableCardListviewer) -> None:
    """
    Creates rclv.deckname_rendered_and_positions.
    """

    rclv.deckname_rendered_and_positions = graphics.render_page_from_chars_color(
        font=rclv.palette.font,
        page=[[(rclv.shown_group, rclv.palette.menu_palette.menu_label_text_color)]],
        frame=rclv.deckname_frame,
        text_color=rclv.palette.menu_palette.menu_label_text_color,
        centered=True,
        vertical_centered=True
    )

def renderable_card_listviewer_create_decksize_text(rclv: RenderableCardListviewer) -> None:
    """
    Creates rclv.decksize_rendered_and_positions.
    """

    rclv.decksize_rendered_and_positions = graphics.render_page_from_chars_color(
        font=rclv.palette.font,
        page=[
            [("Decksize:", rclv.palette.menu_palette.menu_label_text_color)],
            [(str(rclv.get_shown_group_decksize(
            )), rclv.palette.menu_palette.menu_label_text_color)]
        ],
        frame=rclv.decksize_frame,
        text_color=rclv.palette.menu_palette.menu_label_text_color,
        centered=True,
        vertical_centered=True
    )

def renderable_card_listviewer_create_main_list_state_info_panel(rclv: RenderableCardListviewer) -> None:
    """
    Creates the info panel surface and all
    components necessary.
    """
    mlsip_width: int = int(
        rclv.palette.main_list_state_info_panel_width_p * rclv.main_list_frame.width)
    mlsip_height: int = int(
        rclv.palette.main_list_state_info_panel_height_p * rclv.main_list_frame.height)

    # getting the position for the info panel

    rclv.main_list_state_info_panel_frame = pygame.Rect(
        (rclv.main_list_frame.x + rclv.main_list_frame.width - mlsip_width),
        (rclv.main_list_frame.y +
         rclv.main_list_frame.height - mlsip_height),
        mlsip_width,
        mlsip_height
    )

    rclv.main_list_state_info_panel_inner_frame = graphics.apply_margins(
        rclv.main_list_state_info_panel_frame,
        rclv.palette.main_list_state_info_panel_hmargin,
        rclv.palette.main_list_state_info_panel_vmargin
    )

    # creating the surface
    rclv.main_list_state_info_panel_surface = pygame.Surface(
        (mlsip_width, mlsip_height), pygame.SRCALPHA)

    rclv.main_list_state_info_panel = Label(
        frame_dim=graphics.position_relative(
            anchor_rect=rclv.main_list_state_info_panel_frame,
            make_relative_rect=rclv.main_list_state_info_panel_inner_frame
        ),
        font=rclv.palette.font,
        label_page=rclv.get_main_list_state_info_panel_page(),
        background_color=rclv.palette.main_list_state_info_panel_background_color
    )

def renderable_card_listviewer_render_main_list_state_info_panel(rclv: RenderableCardListviewer, screen: pygame.Surface, x: int, y: int):
    """
    Renders the info panel.
    """

    rclv.main_list_state_info_panel_surface.set_alpha(255)
    rclv.main_list_state_info_panel_surface.fill(Colors.BLACK)

    pygame.draw.rect(
        rclv.main_list_state_info_panel_surface,
        rclv.palette.main_list_state_info_panel_outline_color,
        pygame.Rect(0, 0, rclv.main_list_state_info_panel_frame.width,
                    rclv.main_list_state_info_panel_frame.height)
    )

    # now drawing the label
    rclv.main_list_state_info_panel.render(
        rclv.main_list_state_info_panel_surface)
    rclv.main_list_state_info_panel_surface.set_alpha(
        rclv.palette.main_list_state_info_panel_alpha)

    screen.blit(rclv.main_list_state_info_panel_surface, (x, y))

def renderable_card_listviewer_get_main_list_state_info_panel_page(rclv: RenderableCardListviewer) -> colored_page_t:
    """
    Returns the page to be shown
    for the main list state info panel.
    """

    # dictionary
    main_list_state_to_page: dict[id_t, colored_page_t] = {

        MainListState.INFO_STATE: [[("Info State Active", rclv.palette.info_main_list_state_color)]],
        MainListState.SELECTION_STATE: [
            [("Selection State Active", rclv.palette.select_main_list_state_color)]],
        MainListState.EDITING_STATE: [
                                                    [("Editing State Active", rclv.palette.edit_main_list_state_color)]
                                                    ]

    }

    return main_list_state_to_page[rclv.main_list_state]

def renderable_card_listviewer_get_card_subtext(
                                                rclv: RenderableCardListviewer,
                                                y_position: int,
                                                id_index: int,
                                                main_list_index: int,
                                                img_rect: pygame.Rect,
                                                text_rect: pygame.Rect
                                                ) -> str:
    """
    Returns the subtext for the given cardinformation.
    """

    if rclv.main_list_view_state == SHOW_EACH_CARD:
        return None
    elif rclv.main_list_view_state == SHOW_WITH_AMOUNT:
        # returns the amount
        amount: int = rclv.main_list_cards[main_list_index][1]
        return f"x{amount}"

def create_searching_widgets(rclv: RenderableCardListviewer) -> None:
    """
    Creates the widgets used for searching.
    """

    #getting the frame dims

    rclv.searching_text_input = TextInput(
                                            frame_dim=rclv.searching_text_input_frame_dim,
                                            parent_frame=rclv,
                                            focus_group=rclv.focus_group,
                                            has_focus=False
                                            )

    sp_color: color_t = rclv.palette.menu_palette.group_name_color
    searching_page: colored_page_t = [
                                        [("Searching in", sp_color)],
                                        [(f"{rclv.shown_group}...", sp_color)]
                                        ]

    rclv.searching_description_text = graphics.render_page_from_chars_color(
                                                                            font=rclv.palette.font,
                                                                            page=searching_page,
                                                                            frame=rclv.searching_description_text_frame_dim,
                                                                            centered=True,
                                                                            vertical_centered=True
                                                                            )
    rclv.raise_prerender_flag()

def create_popup_menu(
                        rclv: RenderableCardListviewer,
                        text_page: page_t,
                        option_pages: list[page_t]
                        ) -> Popup:
    """
    Creates and returns a popup menu,
    using the palette from rclv.
    """

    new_popup = Popup(
                        frame_dim=rclv.popup_frame_dim,
                        data=rclv.data,
                        parent_frame=rclv,
                        focus_group=rclv.focus_group,
                        has_focus=True,
                        font=rclv.palette.font,
                        text=graphics.page_to_colored_page(page=text_page, text_color=rclv.palette.popup_text_color),
                        background_color=rclv.palette.popup_background_color,
                        options=[
                            Popup.Option(
                                option_text=graphics.page_to_colored_page(
                                                    option_page,
                                                    rclv.palette.popup_option_text_color
                                                    ),
                                highlighted_option_text=graphics.page_to_colored_page(
                                                    option_page,
                                                    rclv.palette.popup_option_highlighted_text_color
                                                    ),
                                background_color=rclv.palette.popup_option_background_color,
                                highlighted_background_color=rclv.palette.popup_option_highlighted_background_color
                            )
                            for option_page in option_pages
                        ]
                    )
    return new_popup
