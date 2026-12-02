# =============================
# components/header/user_session.py
# =============================
import flet as ft
from typing import Optional, Callable

from components.icon import icon
from config.theme import AppTheme as T


class UserSessionComponent:
    def __init__(
        self,
        user_name: str = "U",
        user_email: Optional[str] = None,
        avatar_url: Optional[str] = None,
        on_profile_click: Optional[Callable] = None,
        on_logout_click: Optional[Callable] = None,
        mobile_mode: bool = False
    ):
        self.user_name = user_name
        self.user_email = user_email
        self.avatar_url = avatar_url
        self.on_profile_click = on_profile_click
        self.on_logout_click = on_logout_click
        self.mobile_mode = mobile_mode

    def _menu_item(self, icon_name: str, text: str, handler, color: str | None = None) -> ft.PopupMenuItem:
        return ft.PopupMenuItem(
            content=ft.Row([icon(icon_name, size=14, color=color or T.ON_SURFACE_VARIANT),
                            ft.Text(text, size=T.TEXT, color=color or T.ON_SURFACE)],
                           spacing=T.SPACE_S),
            on_click=lambda _: handler() if handler else None,
        )

    def build(self):
        avatar = ft.CircleAvatar(
            content=ft.Text((self.user_name[:1] or "U").upper(), size=T.TEXT,
                            weight=ft.FontWeight.W_700, color=T.ON_PRIMARY),
            bgcolor=T.PRIMARY,
            radius=15,
        )
        return ft.PopupMenuButton(
            content=avatar,
            tooltip="Cuenta",
            items=[
                self._menu_item("person", "Mi perfil", self.on_profile_click),
                ft.PopupMenuItem(),  # separador
                self._menu_item("sign-out", "Cerrar sesión", self.on_logout_click, T.ERROR),
            ],
        )
