from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

import pygame

import graphics
from templates.renderable_cardinfo import Renderable_CardInfo
from templates.playset_entity import PlaysetEntity
from cardgroup import Cardgroup

from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.renderable_card_listviewer.constants import *

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer import RenderableCardListviewer
    from cardgroup import (group_t, cardlist_t, cardorder_t)
    from constants import (point_t)
    from graphics import (
                            colored_text_t,
                            page_t,
                            colored_page_t,
                            surface_with_position_t,
                            rendered_surface_position_tuples_t
                            )

def initialize_final_popup(rclv: RenderableCardListviewer) -> None:
    """
    Initializes the final popup state.
    """

    #creating the popup
    prev_amount: int = Cardgroup.cardlist(rclv.groups[rclv.shown_group])[rclv.amount_managed_card]
    rclv.amount_managed_final_popup = rclv.create_popup_menu(
                                                                text_page=[
                                                                            "Confirm",
                                                                            graphics.page_to_str(rclv.amount_managed_card.info().name),
                                                                            f"{prev_amount} -> {rclv.amount_managed_card_current_amount}"
                                                                            ],
                                                                option_pages=[
                                                                                ["YES"],
                                                                                ["NO"],
                                                                                ["CANCEL"]
                                                                                ]
                                                                )
    rclv.amount_managed_final_popup.select_option(0)
    rclv.amount_managed_final_popup.focus()

    rclv.clear_pygame_events()
    rclv.state = MANAGING_CARD_AMOUNT_FINAL_POPUP_SHOWN
    rclv.raise_prerender_flag()

def handle_final_popup_decision(rclv: RenderableCardListviewer, decision_idx: int) -> None:
    """
    Handles the final popup decision.
    """

    if decision_idx == 0: #YES
        rclv.finalize_managing_card_amount(change_card_amount=True)

    elif decision_idx == 1: #NO
        rclv.finalize_managing_card_amount(change_card_amount=False)

    elif decision_idx == 2: #CANCEL

        rclv.amount_managed_final_popup = None
        rclv.state = MANAGING_CARD_AMOUNT
        rclv.raise_prerender_flag()

    rclv.focus()
    rclv.key_clock.start()


def _prerender_amount_managed_surface(rclv: RenderableCardListviewer) -> None:
    """
    Prerenders the managing amount surface.
    Only needs to be done once.
    """

    foreground_surface: pygame.Surface = pygame.Surface((rclv.width, rclv.height), pygame.SRCALPHA)
    foreground_surface.fill(
                                (
                                *rclv.palette.full_image_background_color,
                                rclv.palette.full_image_background_alpha
                                )
                            )

    #rendering the image
    rclv.amount_managed_card_preview_surface,\
    rclv.amount_managed_card_preview_pos = graphics.img_load_and_position(
                                                                            rclv.amount_managed_card.info().card_image_path,
                                                                            rclv.amount_managed_card_preview_rect
                                                                            )
    foreground_surface.blit(rclv.amount_managed_card_preview_surface, rclv.amount_managed_card_preview_pos)


    rclv.render_managing_card_amount_text_surface()
    rclv.amount_managed_background_surface.blit(foreground_surface, (0, 0))

def render_managing_card_amount_text_surface(rclv: RenderableCardListviewer) -> None:
    """
    Renders the text for card amount managing.
    """

    left_text: str = "<"
    right_text: str = ">"

    middle_text: str = f"{rclv.amount_managed_card_current_amount}/{rclv.amount_managed_card_max_amount}"

    left_page: colored_page_t = graphics.str_to_colored_page(left_text, rclv.palette.card_amount_menu_bar_text_color)
    middle_page: colored_page_t = graphics.str_to_colored_page(middle_text, rclv.palette.card_amount_menu_bar_text_color)
    right_page: colored_page_t = graphics.str_to_colored_page(right_text, rclv.palette.card_amount_menu_bar_text_color)

    if rclv.amount_managed_card_current_amount == 0:
        rclv.amount_managed_lt_rendered = None
    else:
        rclv.amount_managed_lt_rendered = graphics.render_page_from_chars_color(
                                                                                    font=rclv.palette.font,
                                                                                    page=left_page,
                                                                                    frame=rclv.amount_managed_lt_rect,
                                                                                    centered=True,
                                                                                    vertical_centered=True
                                                                                    )

    if rclv.amount_managed_card_current_amount == rclv.amount_managed_card_max_amount:
        rclv.amount_managed_gt_rendered = None
    else:
        rclv.amount_managed_gt_rendered = graphics.render_page_from_chars_color(
                                                                                   font=rclv.palette.font,
                                                                                   page=right_page,
                                                                                   frame=rclv.amount_managed_gt_rect,
                                                                                   centered=True,
                                                                                   vertical_centered=True
                                                                                   )

    rclv.amount_managed_text_rendered = graphics.render_page_from_chars_color(
                                                                                font=rclv.palette.font,
                                                                                page=middle_page,
                                                                                frame=rclv.amount_managed_text_rect,
                                                                                centered=True,
                                                                                vertical_centered=True
                                                                                )

    rclv.amount_managed_menu_bar_surface.fill(rclv.palette.card_amount_menu_bar_background_color)

    if rclv.amount_managed_lt_rendered is not None:
        graphics.render_rendered_surface_position_tuples(rclv.amount_managed_menu_bar_surface, rclv.amount_managed_lt_rendered)

    graphics.render_rendered_surface_position_tuples(rclv.amount_managed_menu_bar_surface, rclv.amount_managed_text_rendered)

    if rclv.amount_managed_gt_rendered is not None:
        graphics.render_rendered_surface_position_tuples(rclv.amount_managed_menu_bar_surface, rclv.amount_managed_gt_rendered)


def initialize_managing_card_amount(rclv: RenderableCardListviewer) -> None:
    """
    Initializes the managing card amount pipeline.
    """

    #getting the managed card
    ple: Type[PlaysetEntity] = None
    amount: int = None

    ple, amount = rclv.get_selected_card_with_amount()

    rclv.amount_managed_card = ple
    rclv.amount_managed_card_current_amount = Cardgroup.cardlist(rclv.groups[rclv.shown_group])[ple]

    #getting the max. amount
    full_cardgroup: group_t = rclv.groups[FULL_CARDLIST_NAME]
    fclist: cardlist_t = Cardgroup.cardlist(full_cardgroup)
    rclv.amount_managed_card_max_amount = fclist[rclv.amount_managed_card]

    #copying the background
    rclv.amount_managed_background_surface = rclv.surface.copy()
    rclv.amount_managed_menu_bar_surface = pygame.Surface(
                                                            (
                                                                rclv.amount_managed_menu_bar_rect.width,
                                                                rclv.amount_managed_menu_bar_rect.height
                                                            ),
                                                            pygame.SRCALPHA
                                                            )
    #rendering
    _prerender_amount_managed_surface(rclv)

    #already rendering the

    rclv.state = MANAGING_CARD_AMOUNT
    rclv.raise_prerender_flag()
    rclv.key_clock.start()

def finalize_managing_card_amount(
                                    rclv: RenderableCardListviewer,
                                    change_card_amount: bool = False
                                    ) -> None:
    """
    Deinitializes the managing card amount pipeline.
    If change_card_amount == True, the amount in the shown group will be changed.
    """

    if change_card_amount:

        cgroup: group_t = rclv.groups[rclv.shown_group]
        old_clist: cardlist_t = Cardgroup.cardlist(cgroup)
        old_amount: int = old_clist[rclv.amount_managed_card]

        new_group: group_t = None

        if (rclv.amount_managed_card_current_amount < old_amount):

            new_group = Cardgroup.remove_first_n_of_same_type_from_group(
                                                                            group=cgroup,
                                                                            type_to_remove=rclv.amount_managed_card,
                                                                            amount_to_remove=(old_amount - rclv.amount_managed_card_current_amount)
                                                                            )
        elif (rclv.amount_managed_card_current_amount > old_amount):

            added_cards: int = rclv.amount_managed_card_current_amount - old_amount

            new_group = Cardgroup.add_cards_to_group(
                                                        group=cgroup,
                                                        cardlist={rclv.amount_managed_card: added_cards}
                                                        )


        if (new_group is not None):
            rclv.groups[rclv.shown_group] = new_group

    rclv.amount_managed_card = None
    rclv.amount_managed_card_current_amount = None
    rclv.amount_managed_card_max_amount = None

    rclv.amount_managed_background_surface = None
    rclv.managing_card_amount_final_popup = None
    rclv.amount_managed_card_preview_surface = None
    rclv.amount_managed_menu_bar_surface = None
    rclv.amount_managed_lt_rendered = None
    rclv.amount_managed_text_rendered = None
    rclv.amount_managed_gt_rendered = None


    rclv.state = NOTHING_FOCUSED
    rclv.selected_card_index = -1

    if (change_card_amount):
        rclv.reload_current_group(keep_current_state=False)
