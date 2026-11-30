"""
Provides the fading info text widget as a frame.
"""

from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

import pygame

import graphics
from constants import Colors, R_ID, Fonts
from clock import Clock

from Frames.frame import Frame
from Frames.frame_enums import FrameEnums

if TYPE_CHECKING:
    from constants import (
                            color_rgb_t,
                            color_rgba_t,
                            color_t,
                            id_t
                            )
    from graphics import (
                            page_t,
                            colored_page_t,
                            surface_with_position_t,
                            rendered_surface_position_tuples_t
                            )


class FadingInfoTextSeverity:

    SAFE: id_t = R_ID()
    WARNING: id_t = R_ID()
    ERROR: id_t = R_ID()

    CUSTOM: id_t = R_ID()

class FadingInfoText:

    """
    Specifications for a fading info text.
    """

    def __init__(
                    self,
                    severity: id_t,
                    page: page_t,
                    fading_duration: float,

                    custom_color: color_rgb_t = Colors.BLACK
                    ):

        self.severity: id_t = severity
        """
        Severity of the text.
        """
        self.page: page_t = page
        """
        The page rendered.
        """
        self.fading_duration: float = fading_duration
        """
        The duration until the text fades.
        """
        self.custom_color: color_rgb_t = custom_color
        """
        Color that will be used when the severity is CUSTOM.
        """


class FadingInfoTextFrame(Frame):

    """
    Provides a frame that shows a fading info text.
    The info text is settable and will be overwritten
    by using set_info_text().
    """

    def __init__(
                    self,

                    #Frame
                    frame_dim: pygame.Rect,
                    parent_frame: Frame = None,
                    focus_group: str = "",
                    has_focus: bool = True,

                    #FadingInfoTextFrame
                    font: pygame.font.Font = Fonts.STANDARD_FONT,
                    background_color: color_rgba_t = Colors.rgba(color=Colors.WHITE, alpha=255),
                    safe_color: color_rgb_t = Colors.WHITE,
                    warning_color: color_rgb_t = Colors.YELLOW,
                    error_color: color_rgb_t = Colors.RED,

                    info_text_hmargin: float = 0.2,
                    info_text_vmargin: float = 0.1,
                    outline_size_p: float = 0.025, #outline width
                    outline_color: color_rgba_t = Colors.rgba(color=Colors.BLACK, alpha=255)
                    ):

        Frame.__init__(
                        self,
                        frame_dim=frame_dim,
                        frame_enum=FrameEnums.RENDERABLE_CARDLIST_VIEWER_INFO_TEXT_WIDGET,
                        parent_frame=parent_frame,
                        focus_group=focus_group,
                        has_focus=has_focus
                        )


        self.inner_frame_dim: pygame.Rect = None
        """
        The inner frame dimension, without the outline
        and with the info_text_margins applied.
        Relative to self.frame_dim.
        """
        self.font: pygame.font.Font = font
        """
        The font used for the text.
        """
        self.background_color: color_rgba_t = background_color
        """
        The background color, alpha included.
        """

        #===========================
        # SEVERITY COLORS
        #===========================

        self.severity_to_color_mapping: dict[id_t, color_rgb_t]\
                                        = {
                                                FadingInfoTextSeverity.SAFE: safe_color,
                                                FadingInfoTextSeverity.WARNING: warning_color,
                                                FadingInfoTextSeverity.ERROR: error_color
                                            }
        """
        Color used for the severities for the text.
        """

        #===========================
        # MARGINS
        #===========================

        self.info_text_hmargin: float = info_text_hmargin
        """
        Horzontal margin for the info text.
        """
        self.info_text_vmargin: float = info_text_vmargin
        """
        Vertical margin for the info text.
        """

        #===========================
        # OUTLINE
        #===========================

        self.outline_size_p: float = outline_size_p
        """
        Percentage of the outline size relative to
        min(self.width, self.height).
        """
        self.outline_size: int = None
        """
        The true outline size.
        """
        self.outline_color: color_rgba_t = outline_color
        """
        Color of the outline.
        """

        #===========================
        # FADING FUNCTIONALITY
        #===========================

        self.rendered_text: rendered_surface_position_tuples_t = None
        """
        The rendered text.
        """
        self.clock: Clock = Clock()
        """
        The clock used for the fading animation.
        """
        self.alpha: int = 0
        """
        Alpha value of the frame, if
        it is inactive it is 0:
        """
        self.stored_fading_duration: float = None #in ms
        """
        The stored fading duration in ms.
        """

        self.rerender()

    @override
    def rerender(self):
        """
        @override rerender
        """

        #getting the outline size
        self.outline_size = int( min(self.width, self.height) * self.outline_size_p )
        #inner frame dim
        self.inner_frame_dim = pygame.Rect(
                                            self.x + self.outline_size,
                                            self.y + self.outline_size,
                                            self.width - 2 * self.outline_size,
                                            self.height - 2 * self.outline_size
                                            )

        self.inner_frame_dim = graphics.apply_margins(self.inner_frame_dim, self.info_text_hmargin, self.info_text_vmargin)
        self.inner_frame_dim = graphics.position_relative(anchor_rect=self.frame_dim, make_relative_rect=self.inner_frame_dim)

        #resetting
        self.alpha = 0
        self.stored_fading_duration = 0
        self.rendered_text = None

        self.raise_prerender_flag()

    @override
    def prerender(self):
        """
        @override prerender
        """
        if self.info_text_active():

            self.surface.fill(self.background_color)
            pygame.draw.rect(self.surface, self.outline_color, self.frame_dim, width=self.outline_size)

            graphics.render_rendered_surface_position_tuples(self.surface, self.rendered_text)

            self.surface.set_alpha(self.alpha)

    @override
    def tick(self) -> None:
        """
        @override tick
        """
        self.manage_pygame_events()

        if self.exit_flag_raised():
            if self.parent_frame is not None:
                self._next_frame = self.parent_frame
            return self._next_frame

        if (self.info_text_active()):
            self.info_text_tick()
            self.raise_prerender_flag()

        if self.prerender_flag_raised():
            self.prerender()
            self.reset_prerender_flag()

    def info_text_active(self) -> bool:
        """
        Returns True if an info text is currently shown,
        and has not yet faded.
        """
        return (self.alpha != 0 and self.rendered_text is not None)

    def set_info_text(
                        self,
                        fading_info_text: FadingInfoText
                        ) -> bool:
        """
        given the info text, it sets a new text
        and restarts the fading progress.

        Returns True if an animation was playing and was now overwritten,
        False otherwise.
        """

        if  (fading_info_text.severity != FadingInfoTextSeverity.CUSTOM)\
            and (fading_info_text.severity not in self.severity_to_color_mapping):

            raise RuntimeError("The given severity does not seem to exist in FadingInfoTextSeverity.")

        info_text_cancelled: bool = self.info_text_active()

        #getting the color
        tcolor: color_rgb_t = None
        if fading_info_text.severity == FadingInfoTextSeverity.CUSTOM:
            tcolor = fading_info_text.custom_color
        else:
            tcolor = self.severity_to_color_mapping[fading_info_text.severity]
        #getting the fading duration
        self.stored_fading_duration = fading_info_text.fading_duration

        #getting the text
        self.rendered_text = graphics.render_page_from_chars(
                                                                font=self.font,
                                                                page=fading_info_text.page,
                                                                frame=self.inner_frame_dim,
                                                                text_color=tcolor,
                                                                centered=True,
                                                                vertical_centered=True
                                                                )
        self.alpha = 255

        self.clock.start()

        return info_text_cancelled

    def info_text_tick(self) -> None:
        """
        Info text ticking function.
        """

        percentage: float = self.clock.elapsed() / self.stored_fading_duration

        if percentage >= 1.0:
            self.finalize_info_text()

        else:

            self.alpha = int((1.0 - percentage) * 255)

    def finalize_info_text(self) -> None:
        """
        Finalizes the info text.
        """

        self.alpha = 0
        self.stored_fading_duration = 0
        self.rendered_text = None
