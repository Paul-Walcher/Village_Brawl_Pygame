"""
The info text contains
functionality for showing the information text inside the
RenderableCardListviewer
"""

from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

from constants import Colors, R_ID

from Frames.frame import Frame
from Frames.frame_enums import FrameEnums

from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.fading_info_text_frame import FadingInfoText, FadingInfoTextFrame, FadingInfoTextSeverity


if TYPE_CHECKING:
    from constants import (
                            color_rgb_t,
                            color_rgba_t,
                            color_t,
                            id_t
                            )

class FadingInfoTextPalette:
    """
    The palette for the info text.
    """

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
    FULL_CARDLIST_INEDITABLE_INFO_TEXT: FadingInfoText = FadingInfoText(
                                                                            severity=FadingInfoTextSeverity.WARNING,
                                                                            page=[
                                                                                    "The Full Cardlist",
                                                                                    "cannot be edited"
                                                                                    ],
                                                                            fading_duration=STANDARD_INFO_TEXT_FADING_DURATION
                                                                            )

    @staticmethod
    def GET_CURRENT_ROW_SHOWN_INFO_TEXT(current_row: int, max_row: int) -> FadingInfoText:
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

    @staticmethod
    def GET_MAX_SELECTED_CARDS_REACHED_INFO_TEXT(currently_selected: int, max_selected: int) -> FadingInfoText:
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

    def __init__(
                    self,

                    # info text specifications
                    info_text_hlen_p: float = 0.3,  # horizontal length percentage
                    info_text_vlen_p: float = 0.15,  # vertical length percentage
                    background_color: color_rgba_t = Colors.rgba(Colors.BLACK, 255),
                    safe_color: color_rgb_t = Colors.WHITE,
                    warning_color: color_rgb_t = Colors.YELLOW,
                    error_color: color_rgb_t = Colors.RED,

                    info_text_hmargin: float = 0.2,
                    info_text_vmargin: float = 0.1,
                    outline_size_p: float = 0.025,
                    outline_color: color_rgba_t = Colors.rgba(Colors.BLACK, 255)
                    ):

        self.info_text_hlen_p: float = info_text_hlen_p
        """
        Width of the info text as a percentage relative to self.width.
        """
        self.info_text_vlen_p: float = info_text_vlen_p
        """
        Height of the info text as a percentage relative to self.height.
        """
        self.background_color: color_rgba_t = background_color
        """
        The info text background color, alpha included.
        """
        self.safe_color: color_rgb_t = safe_color
        """
        The standard info text color for the text.
        """
        self.warning_color: color_rgb_t = warning_color
        """
        The color for the info text for when a warning is displayed.
        """
        self.error_color: color_rgb_t = error_color
        """
        The color for the info text for when an error is displayed.
        """
        self.info_text_hmargin: float = info_text_hmargin
        """
        Inner horizontal margin for the text.
        """
        self.info_text_vmargin: float = info_text_vmargin
        """
        Inner vertical margin for the text.
        """
        self.outline_size_p: float = outline_size_p
        """
        Percentage of the outline size relative to min(self.width, self.height).
        """
        self.outline_color: color_rgba_t = outline_color
        """
        Color of the outline.
        """
