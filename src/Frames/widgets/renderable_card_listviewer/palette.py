"""
This file provides a palette, meaning all visual information for the RenderableCardListviewer.
"""
from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

from constants import (
                        Colors,
                        Fonts
                        )

from Frames.widgets.renderable_card_listviewer.menu.menu_palette import MenuPalette
from Frames.widgets.renderable_card_listviewer.fading_info_text_palette import FadingInfoTextPalette

if TYPE_CHECKING:
    from constants import (
                            id_t,
                            color_rgb_t,
                            color_rgba_t,
                            color_t
                            )

class Palette:

    def __init__(
                    self,
                    #the used font
                    font: pygame.font.Font = Fonts.STANDARD_FONT,
                    #scroll speed
                    xscroll_speed_multiplier: float = 5.0,
                    yscroll_speed_multiplier: float = 20.0,

                    wheel_pressed_xscroll_full_speed_percentage: float = 0.2,
                    wheel_pressed_yscroll_full_speed_percentage: float = 0.2,
                    max_wheel_pressed_scroll_speed_multiplier: float = 2.0,
                    # card dimensions
                    cards_per_line: int = 8,
                    cards_per_column: int = 4,

                    # full image data
                    full_image_background_color: color_rgb_t = Colors.BLACK,
                    full_image_background_alpha: int = 180,

                    #cards
                    #the margins for the subtext of the card previews.
                    cardtext_hmargin: float = 0.2,
                    cardtext_vmargin: float = 0.2,
                    # description text shown under a card
                    card_text_description_color: color_rgb_t = Colors.BLACK,
                    # margin between the image and any text rendered below
                    subtext_margin: float = 0.2,

                    # shadow offsets for the cards, relative to tbe card length
                    cardshadow_hoffset_p: float = 0.075,
                    cardshadow_voffset_p: float = 0.075,
                    cardshadow_alpha: int = 120,
                    selected_card_size_increase_percentage: float = 0.05,
                    selected_cardshadow_alpha: int = 120,
                    # percentage when card is selected for the selection animation.
                    card_pressed_size_change_percentage: float = 0.25,

                    #main list

                    # background color of the list
                    main_list_color: color_rgba_t = Colors.rgba(Colors.CYAN, 255),

                    # margins for the main list
                    main_list_hmargin: float = 0.1,
                    main_list_vmargin: float = 0.1,
                    # margins for the cards inside the main list
                    inner_frame_hmargin: float = 0.1,
                    inner_frame_vmargin: float = 0.05,

                    # how much the cards should be separated, based on the cardlist width and height
                    #e.g. if the percentage = 0.1, 10% of pixels will be used for the space between cards
                    main_list_separator_h_percentage: float = 0.1,
                    main_list_separator_v_percentage: float = 0.1,

                    #border

                    # what percentage of width and height is used for the border
                    border_frame_margin: float = 0.02,
                    # fill color of the border
                    border_frame_color: color_rgb_t = Colors.DARK_CYAN,
                    # the frame outline is drawn once on the outer edge and once in the inner edge
                    border_frame_outline_margin: float = 0.2, #relative to the whole border size
                    border_frame_outline_color: color_rgb_t = Colors.BLACK,

                    #popup

                    # popup margins
                    popup_hmargin: float = 0.5,  # Horizontal margin for the popup frame dim
                    popup_vmargin: float = 0.4,  # Vertical margin for the popup frame dim

                    # main list state

                    # colors for the main list states
                    info_main_list_state_color: color_rgb_t = Colors.WHITE,
                    select_main_list_state_color: color_rgb_t = Colors.ORANGE,
                    # color for the the cards in the selected state
                    card_selected_in_selection_state_color: color_rgb_t = Colors.YELLOW,
                    #color for editing state
                    edit_main_list_state_color: color_rgb_t = Colors.RED,

                    # main list state info panel

                    # Percentage of width used relative to self.main_list_frame.
                    main_list_state_info_panel_width_p: float = 0.2,
                    # Percentage of height used relative too self.main_list_frame.
                    main_list_state_info_panel_height_p: float = 0.1,
                    # Horizontal margin for the info panel
                    main_list_state_info_panel_hmargin: float = 0.1,
                    # Vertical margin for the info panel
                    main_list_state_info_panel_vmargin: float = 0.25,
                    # Alpha value for the info panel.
                    main_list_state_info_panel_alpha: int = 200,
                    # Background color for the info panel.
                    main_list_state_info_panel_background_color: color_rgb_t = Colors.BLACK,
                    # Outline color of the info panel.
                    main_list_state_info_panel_outline_color: color_rgb_t = Colors.BLACK,
                    # if the info panel starts out shown or not.
                    main_list_state_info_panel_shown: bool = True,

                    #editing card amount specs

                    #the size of the full card, where it will be rendered into graphics.apply_margins(rclv.framedim, full_card_managing_size_percentage, ...
                    full_card_managing_size_percentage: float = 0.5,
                    card_amount_menu_bar_width_p: float = 0.25,
                    card_amount_menu_bar_height_p: float = 0.1,
                    card_amount_menu_bar_background_color: color_rgba_t = (*Colors.BLACK, 100),
                    card_amount_menu_bar_text_hmargin: float = 0.5,
                    card_amount_menu_bar_text_vmargin: float = 0.25,
                    card_amount_menu_bar_lt_amount_gt_split: list[float] = None, #[lt, space, middle_text, space, gt]
                    card_amount_menu_bar_text_color: color_rgb_t = Colors.WHITE,
                    card_amount_key_delay: float = 250,#ms, defines how long between keypresses are detected.

                    #popup
                    popup_text_color: color_rgb_t = Colors.WHITE,
                    popup_background_color: color_rgb_t = Colors.BLACK,
                    popup_option_text_color: color_rgb_t = Colors.WHITE,
                    popup_option_background_color: color_rgb_t = Colors.BLACK,
                    popup_option_highlighted_text_color: color_rgb_t = Colors.BLACK,
                    popup_option_highlighted_background_color: color_rgb_t = Colors.CYAN,
                    #animation times

                    # ms when scrolling one row upor down, this is the duration it takes
                    rowscrolling_duration: float = 300,
                    rowscrolling_all_duration: float = 500,  # ms #rowscrolling all rows up
                    fastscroll_duration: float = 50,  # ms for fast scrolling

                    # ms, time it takes for a card to snap back and do the card pressed animation in reverse
                    card_snapback_duration: float = 200,
                    cardinfo_frame_sliding_duration: float = 400,  # ms
                    # ms, how long until the long enter state is reached
                    time_until_long_enter_pressed: float = 400,

                    #the menu palette
                    menu_palette: MenuPalette = None,
                    fading_info_text_palette: FadingInfoTextPalette = None
                ):

        self.xscroll_speed_multiplier: float = xscroll_speed_multiplier
        """
        How much faster the xscroll becomes.
        """
        self.yscroll_speed_multiplier: float = yscroll_speed_multiplier
        """
        How much faster the yscroll becomes.
        """
        self.wheel_pressed_xscroll_full_speed_percentage: float = wheel_pressed_xscroll_full_speed_percentage
        """
        If whilst holding the mouse wheel pressed
        the mouse moved:

        max_x_reg: int = int(renderable_card_listviewer.width * wheel_pressed_xscroll_full_speed_percentage)
        restrict: Callable[[int, int], int] = lambda x, mxr: max(-mxr, min(x, mxr))

        x_scroll += restrict((new_x - prev_x), max_x_reg) / max_x_reg
        """
        self.wheel_pressed_yscroll_full_speed_percentage: float = wheel_pressed_yscroll_full_speed_percentage
        """
        If whilst holding the mouse wheel pressed
        the mouse moved:

        max_y_reg: int = int(renderable_card_listviewer.height * wheel_pressed_yscroll_full_speed_percentage)
        restrict: Callable[[int, int], int] = lambda y, myr: max(-myr, min(y, myr))

        y_scroll += restrict((new_y - prev_y), max_y_reg) / max_y_reg
        """
        self.max_wheel_pressed_scroll_speed_multiplier: float = max_wheel_pressed_scroll_speed_multiplier
        """
        How many times faster the wheel pressed scroll can be compared to the
        normal scroll.
        """
        self.cards_per_line: int = cards_per_line
        """
        Number of cards per line shown in the editor.
        """
        self.cards_per_column: int = cards_per_column
        """
        Number of cards per column shown in the editor.
        """
        self.font: pygame.font.Font = font
        """
        The font used for all text.
        """
        self.card_text_description_color: color_rgb_t = card_text_description_color
        """
        The color used for any description text under the card images shown.
        """

        # ==================================
        # POPUP
        # ==================================

        self.popup_hmargin: float = popup_hmargin
        """
        Horizontal margin for the popup frame dim,
        relative to self.inner_frame.
        """
        self.popup_vmargin: float = popup_vmargin
        """
        Vertical margin for the popup frame dim,
        relative to self.inner_frame.
        """

        # ==================================
        # AMOUNT MANAGING
        # ==================================

        self.full_card_managing_size_percentage: float = full_card_managing_size_percentage
        """
        The percentage of the size of the width, height of the rect to
        render the full card into, relative to RenderableCardListviewer.frame_dim.
        """
        self.card_amount_menu_bar_width_p: float = card_amount_menu_bar_width_p
        """
        Width percentage of the menu bar, relative to RenderableCardListviewer.width.
        """
        self.card_amount_menu_bar_height_p: float = card_amount_menu_bar_height_p
        """
        Height percentage of the menu bar, relative to RenderableCardListviewer.height.
        """
        self.card_amount_menu_bar_background_color: color_rgba_t = card_amount_menu_bar_background_color
        """
        Background color for the card amount menu bar.
        """
        self.card_amount_menu_bar_text_hmargin: float = card_amount_menu_bar_text_hmargin
        """
        The margin applied horizontally to the menu bar for the text rect.
        """
        self.card_amount_menu_bar_text_vmargin: float = card_amount_menu_bar_text_vmargin
        """
        The margin applied vertically to the menu bar for the text rect.
        """
        self.card_amount_menu_bar_lt_amount_gt_split: list[float] = card_amount_menu_bar_lt_amount_gt_split
        """
        The splits used for: < 3/8 >, to position <, MAIN_TEXT, >.
        """
        self.card_amount_menu_bar_text_color: color_rgb_t = card_amount_menu_bar_text_color
        """
        The text color the text will be rendered in.
        """
        self.card_amount_key_delay: float = card_amount_key_delay
        """
        The delay between increase/decrease key inputs.
        """

        if (self.card_amount_menu_bar_lt_amount_gt_split is None):
            self.card_amount_menu_bar_lt_amount_gt_split = [0.1, 0.15, 0.5, 0.15, 0.1]
        else:
            if (len(self.card_amount_menu_bar_lt_amount_gt_split != 5)):
                raise RuntimeError("card_amount_menu_bar_lt_amount_gt_split needs to look like: [lt, space, middle_text, space, gt]")

        # ==================================
        # POPUP
        # ==================================

        #popup
        self.popup_text_color: color_rgb_t = popup_text_color
        """
        Text color of the popup.
        """
        self.popup_background_color: color_rgb_t = popup_background_color
        """
        Background color of the popup.
        """
        self.popup_option_background_color: color_rgb_t = popup_option_background_color
        """
        Background color for an unhighlighted option.
        """
        self.popup_option_text_color: color_rgb_t = popup_option_text_color
        """
        Text color for an unhighlighted option
        """
        self.popup_option_highlighted_background_color: color_rgb_t = popup_option_highlighted_background_color
        """
        Background color for an highlighted option
        """
        self.popup_option_highlighted_text_color: color_rgb_t = popup_option_highlighted_text_color
        """
        Text color for an highlighted option
        """

        # ==================================
        # MAIN LIST
        # ==================================

        self.main_list_hmargin: float = main_list_hmargin
        """
        Horizontal margin for creating self.inner_main_list_frame.
        """
        self.main_list_vmargin: float = main_list_vmargin
        """
        Vertical margin for creating self.inner_main_list_frame.
        """
        self.main_list_separator_h_percentage: float = main_list_separator_h_percentage
        """
        Percentage of the width used for separating the card images as a
        percentage of self.inner_main_list_frame.width.
        """
        self.main_list_separator_v_percentage: float = main_list_separator_v_percentage
        """
        Percentage of the height used for separating the card images as a
        percentage of self.inner_main_list_frame.height.
        """
        self.main_list_color: color_rgba_t = main_list_color
        """
        Background color of the main list.
        """
        self.card_pressed_size_change_percentage: float = card_pressed_size_change_percentage
        """
        The percentage of size change of the card for its pressed animation.
        """

        # ==================================
        # BORDER
        # ==================================

        self.border_frame_margin: float = border_frame_margin
        """
        For calculating the size of the border, relative to self.width and self.height.
        """
        self.border_frame_color: color_rgb_t = border_frame_color
        """
        Color of the border frame.
        """
        self.border_frame_outline_margin: float = border_frame_outline_margin
        """
        The percentage used to calculate the border outline size.
        Relative to self.border_width, self.border_height.
        """
        self.border_frame_outline_color: color_rgb_t = border_frame_outline_color
        """
        The color of the outline of the border frame.
        """

        # ==================================
        # FULL IMAGE
        # ==================================

        self.full_image_background_color: color_rgb_t = full_image_background_color
        """
        Background color when rendering the full image of a card.
        """
        self.full_image_background_alpha: color_t = full_image_background_alpha
        """
        The alpha value applied to the background when rendering the full image of a card.
        """

        # ==================================
        # MAIN LIST STATE COLORS
        # ==================================

        self.info_main_list_state_color: color_rgb_t = info_main_list_state_color
        """
        Color of the text inside the info panel for the info main list state.
        """
        self.select_main_list_state_color: color_rgb_t = select_main_list_state_color
        """
        Color of the text inside the info panel for the selection main list state.
        """
        self.edit_main_list_state_color: color_rgb_t = edit_main_list_state_color
        """
        Color for the text inside the info panel for card editing.
        """
        self.card_selected_in_selection_state_color: color_rgb_t = card_selected_in_selection_state_color
        """
        Color of the cards selected in the selection state.
        """

        # ==================================
        # MAIN LIST STATE INFO PANEL
        # ==================================

        self.main_list_state_info_panel_width_p: float = main_list_state_info_panel_width_p
        """
        Percentage of width used relative to self.main_list_frame.
        """
        self.main_list_state_info_panel_height_p: float = main_list_state_info_panel_height_p
        """
        Percentage of height used relative too self.main_list_frame.
        """
        self.main_list_state_info_panel_hmargin: float = main_list_state_info_panel_hmargin
        """
        Horizontal margin for the info panel
        """
        self.main_list_state_info_panel_vmargin: float = main_list_state_info_panel_vmargin
        """
        Vertical margin for the info panel
        """
        self.main_list_state_info_panel_alpha: int = main_list_state_info_panel_alpha
        """
        Alpha value for the info panel.
        """
        self.main_list_state_info_panel_background_color: color_rgb_t = main_list_state_info_panel_background_color
        """
        Background color for the info panel.
        """
        self.main_list_state_info_panel_outline_color: color_rgb_t = main_list_state_info_panel_outline_color
        """
        Outline color of the info panel.
        """
        self.main_list_state_info_panel_shown: bool = main_list_state_info_panel_shown
        """
        If the info panel is shown or not.
        """

        # ==================================
        # CARD PREVIEW
        # ==================================

        self.cardtext_hmargin: float = cardtext_hmargin
        """
        The cardtext horizontal margin applied to the rectangle
        the cards description text will be rendered into.
        """
        self.cardtext_vmargin: float = cardtext_vmargin
        """
        The cardtext vertical margin applied to the rectangle
        the cards description text will be rendered into.
        """
        self.cardshadow_hoffset_p: float = cardshadow_hoffset_p
        """
        The percentage of the horizontal offset of the cardshadow vs the card.
        """
        self.cardshadow_voffset_p: float = cardshadow_voffset_p
        """
        The percentage of the vertical offset of the cardshadow vs the card.
        """
        self.cardshadow_alpha: int = cardshadow_alpha
        """
        The alpha value of the cardshadow.
        """
        self.subtext_margin: float = subtext_margin
        """
        The percentage of height the description text of a card occupies.
        Relative to self.main_list_cheight.
        """
        self.selected_card_size_increase_percentage: float = selected_card_size_increase_percentage
        """
        The percentage of the size increase when a card is in the selected state.
        """
        self.selected_cardshadow_alpha: int = selected_cardshadow_alpha
        """
        Alpha value of the selected cardshadow.
        """

        # ==================================
        # ANIMATION DURATION
        # ==================================

        self.cardinfo_frame_sliding_duration: float = cardinfo_frame_sliding_duration
        """
        Sliding duration of the cardinfo frame.
        """
        self.rowscrolling_duration: float = rowscrolling_duration
        """
        Duration of the rowscrolling animation of one row.
        """
        self.rowscrolling_all_duration: float = rowscrolling_all_duration
        """
        The duration of the animation when scrolling up all rows.
        """
        self.fastscroll_duration: float = fastscroll_duration
        """
        The scrolling duration for when fastscroll is enabled.
        """
        self.time_until_long_enter_pressed: float = time_until_long_enter_pressed
        """
        If enter is pressed, after self.time_until_long_enter_pressed
        ms of pressing enter the enter press is considered  a long enter pressed.
        """
        self.card_snapback_duration: float = card_snapback_duration
        """
        The duration of the snapback duration of a card.
        """

        # ==================================
        # PALETTES
        # ==================================

        self.menu_palette: MenuPalette = menu_palette
        """
        The menu palette.
        """
        self.fading_info_text_palette: FadingInfoTextPalette = fading_info_text_palette
        """
        The info text palette.
        """

        #default if necessary
        if self.menu_palette is None:
            self.menu_palette = MenuPalette()
        if self.fading_info_text_palette is None:
            self.fading_info_text_palette = FadingInfoTextPalette()
