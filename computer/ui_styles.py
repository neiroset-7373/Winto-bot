"""
Winto Bot — Neon Holographic UI Theme
Wintozo Corporation 2026
"""
import customtkinter as ctk


def apply_theme():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")


COLORS = {
    "bg": "#0a0015",
    "surface": "#1a0033",
    "surface_transparent": "#150025",
    "primary": "#ff00ff",
    "primary_hover": "#ff33ff",
    "secondary": "#00ffff",
    "secondary_hover": "#33ffff",
    "bubble_user": "#ff00ff",
    "bubble_bot": "#1a0033",
    "text": "#ffffff",
    "text_glow": "#ff00ff",
    "text_secondary": "#ccccff",
    "neon_pink": "#ff00ff",
    "neon_cyan": "#00ffff",
    "neon_blue": "#0066ff",
    "neon_purple": "#9900ff",
}

FONTS = {
    "header": ("Segoe UI", 28, "bold"),
    "body": ("Segoe UI", 16),
    "message": ("Consolas", 14),
    "mono": ("Consolas", 13),
}

CORNER_RADIUS = 25
GLOW_RADIUS = 40