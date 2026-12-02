# =============================
# components/header/tools_component.py
# =============================
import flet as ft
from typing import List, Callable, Optional

from components.panel import icon_button
from config.theme import AppTheme as T


class ToolButton:
    def __init__(
        self,
        icon_name: str,
        tooltip: str,
        on_click: Optional[Callable] = None,
        badge_count: Optional[int] = None,
        mobile_priority: int = 0  # 0=ocultar en móvil, 1=mostrar siempre, 2=mostrar en hamburger
    ):
        self.icon_name = icon_name     # nombre en components/icon.py (Codicons)
        self.tooltip = tooltip
        self.on_click = on_click
        self.badge_count = badge_count
        self.mobile_priority = mobile_priority


class ToolsComponent:
    def __init__(self, tools: List[ToolButton], mobile_mode: bool = False):
        self.tools = tools
        self.mobile_mode = mobile_mode

    def build(self):
        visible = [t for t in self.tools if t.mobile_priority == 1] if self.mobile_mode else self.tools
        buttons = []
        for tool in visible:
            button = icon_button(tool.icon_name, tool.tooltip, tool.on_click)
            if tool.badge_count:
                badge = ft.Container(
                    content=ft.Text(str(tool.badge_count), size=9, weight=ft.FontWeight.W_700,
                                    color=T.ON_PRIMARY, font_family=T.FONT_NUMBERS),
                    bgcolor=T.ACCENT,
                    border_radius=7,
                    width=14,
                    height=14,
                    alignment=ft.alignment.center,
                    right=2,
                    top=2,
                )
                buttons.append(ft.Stack([button, badge]))
            else:
                buttons.append(button)
        return ft.Row(buttons, spacing=T.SPACE_XS)
