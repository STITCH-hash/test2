import flet as ft
from datetime import datetime
from env.env_manager import eM
from utils.text_handle import text_handle_function


def function(s: str) -> str:
    sql_text, result = text_handle_function(s)
    return f"生成的sql指令为: {sql_text},\n模型再推理结果为: {result}"



# ──────────────────────────────────────────────────────────
#  主题配色
# ──────────────────────────────────────────────────────────
PRIMARY    = "#6C5CE7"
SURFACE    = "#1E1E2E"
CARD_BG    = "#2A2A3E"
INPUT_BG   = "#383854"
BAR_BG     = "#242438"
MUTED      = "#6C7086"
BORDER     = "#3D3D5C"
ACCENT_IN  = "#89B4FA"
ACCENT_ERR = "#F38BA8"

# Markdown 样式表
md_style = ft.MarkdownStyleSheet(
    code_text_style=ft.TextStyle(size=12, color="#F9E2AF"),
    p_text_style=ft.TextStyle(size=13, color="#CDD6F4"),
    h1_text_style=ft.TextStyle(size=20, weight=ft.FontWeight.BOLD, color="#CDD6F4"),
    h2_text_style=ft.TextStyle(size=16, weight=ft.FontWeight.BOLD, color="#89B4FA"),
    h3_text_style=ft.TextStyle(size=14, weight=ft.FontWeight.BOLD, color="#89B4FA"),
    blockquote_text_style=ft.TextStyle(size=13, color="#A6ADC8", italic=True),
    table_body_text_style=ft.TextStyle(size=12, color="#CDD6F4"),
    table_head_text_style=ft.TextStyle(size=12, weight=ft.FontWeight.BOLD, color="#CDD6F4"),
    strong_text_style=ft.TextStyle(size=13, weight=ft.FontWeight.BOLD, color="#CDD6F4"),
    em_text_style=ft.TextStyle(size=13, italic=True, color="#CDD6F4"),
    list_bullet_text_style=ft.TextStyle(size=13, color="#89B4FA"),
)


# ──────────────────────────────────────────────────────────
#  主程序
# ──────────────────────────────────────────────────────────
def desktop_main(page: ft.Page):
    page.title = "Text2SQL智能问答系统"
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = ft.Theme(
        color_scheme_seed=PRIMARY,
        font_family="Segoe UI",
    )
    page.bgcolor = SURFACE
    page.Padding = 0
    page.window.width = 720
    page.window.height = 660
    page.window.center()
    page.window.maximizable = False

    # ── 历史记录容器 ──
    history_col = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, expand=True)

    # ── 渲染 Markdown 的辅助函数 ──
    def make_md(source: str) -> ft.Markdown:
        return ft.Markdown(
            source,
            extension_set=ft.MarkdownExtensionSet.GITHUB_FLAVORED,
            code_theme=ft.MarkdownCodeTheme.DRACULA,
            selectable=True,
            md_style_sheet=md_style,
        )

    # ── 添加历史条目 ──
    def add_history(input_text: str, md_source: str, is_error: bool = False):
        idx = len(history_col.controls) + 1
        card = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Container(
                        content=ft.Text(f"#{idx}", size=11, weight=ft.FontWeight.BOLD,
                                        color=PRIMARY),
                        bgcolor=PRIMARY + "22",
                        border_radius=4,
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    ),
                    ft.Text("输入:", size=11, color=MUTED),
                    ft.Text(input_text, size=12,
                            color=ACCENT_IN if not is_error else ACCENT_ERR,
                            weight=ft.FontWeight.BOLD, expand=True, selectable=True),
                ]),
                ft.Container(
                    content=make_md(md_source),
                    bgcolor=INPUT_BG,
                    border_radius=8,
                    padding=ft.Padding.all(14),
                ),
            ]),
            bgcolor=CARD_BG,
            border_radius=10,
            padding=ft.Padding.all(14),
        )
        history_col.controls.append(card)
        page.update()

    # ── 清空历史 ──
    def clear_history(e=None):
        history_col.controls.clear()
        add_welcome_banner()
        count_text.value = "提交次数: 0"
        page.update()

    # ── 欢迎横幅 ──
    def add_welcome_banner():
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        welcome = (
            f"## 👋 欢迎使用\n\n"
            f"启动时间: `{now}`\n\n"
            f"在下方输入字符串并点击 **提交**，程序会将其传给模型，"
            f"返回结果将以 **Markdown** 格式渲染展示。\n\n"
            f"> 历史记录会保留每次提交的输入与渲染结果。\n\n"
            f"---\n\n"
        )
        history_col.controls.append(
            ft.Container(
                content=make_md(welcome),
                bgcolor=CARD_BG,
                border_radius=10,
                padding=ft.Padding.all(18),
            )
        )

    add_welcome_banner()
    submit_count = 0

    # ── 提交 ──
    import asyncio

    async def on_submit(e=None):
        nonlocal submit_count
        s = input_field.value
        if not s or not s.strip():
            return
        s = s.strip()
        input_field.value = ""
        submit_count += 1
        count_text.value = f"提交次数: {submit_count}"
        submit_btn.text = "● 处理中…"
        submit_btn.disabled = True
        input_field.hint_text = "请耐心等待结果…"
        input_field.disabled = True
        page.update()

        # 关键：让出控制权，让浏览器渲染更新
        await asyncio.sleep(0)

        try:
            # 如果 function 是同步的，用 run_in_executor
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, function, s)
            add_history(s, result)
        except Exception as ex:
            add_history(s, f"**错误**: `{ex}`", is_error=True)
        finally:
            submit_btn.text = "✚ 提交"
            submit_btn.disabled = False
            input_field.disabled = False
            input_field.hint_text = "在此输入字符串"
            input_field.focus()
            page.update()

    # ══════════════════════════════════════════════════════
    #  布局
    # ══════════════════════════════════════════════════════

    # ── Header ──
    header = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Icon(ft.Icons.TEXT_SNIPPET_OUTLINED, color=PRIMARY, size=28),
                ft.Text("Text2SQL智能问答系统", size=20, weight=ft.FontWeight.BOLD),
            ]),
            ft.Text(
                "输入字符串 → text2sql模型 → 渲染输出",
                size=12, color=MUTED, italic=True,
            ),
        ]),
        padding=ft.Padding.only(left=24, right=24, top=20, bottom=8),
    )

    # ── 输入区 ──
    input_field = ft.TextField(
        hint_text="在此输入字符串，结果将以 Markdown 渲染…",
        border_color=BORDER,
        focused_border_color=PRIMARY,
        cursor_color=PRIMARY,
        text_size=14,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        expand=True,
        on_submit=on_submit,
        autofocus=True,
    )

    submit_btn = ft.FilledButton(
        "提交",
        icon=ft.Icons.SEND,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=8),
            padding=ft.Padding.symmetric(horizontal=20, vertical=14),
        ),
        on_click=on_submit,
    )

    clear_btn = ft.TextButton(
        "清空历史",
        icon=ft.Icons.DELETE_OUTLINE,
        style=ft.ButtonStyle(color=MUTED),
        on_click=clear_history,
    )

    input_card = ft.Container(
        content=ft.Column([
            ft.Text("输入字符串", size=13, weight=ft.FontWeight.BOLD, color=PRIMARY),
            ft.Row([input_field, submit_btn], spacing=10),
            ft.Row([clear_btn], alignment=ft.MainAxisAlignment.END),
        ]),
        bgcolor=CARD_BG,
        border_radius=12,
        padding=ft.Padding.all(16),
        margin=ft.Padding.only(left=20, right=20, top=8, bottom=6),
    )

    # ── 历史记录区 ──
    history_card = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Icon(ft.Icons.HISTORY, size=18, color=PRIMARY),
                ft.Text("历史记录", size=13, weight=ft.FontWeight.BOLD, color=PRIMARY),
            ]),
            ft.Container(
                content=history_col,
                bgcolor=BAR_BG,
                border_radius=8,
                padding=ft.Padding.all(10),
                expand=True,
                height=320,
            ),
        ]),
        bgcolor=CARD_BG,
        border_radius=12,
        padding=ft.Padding.all(16),
        margin=ft.Padding.only(left=20, right=20, top=6, bottom=6),
        expand=True,
    )


    status_text = ft.Text("● 就绪", size=11, color=MUTED)
    count_text = ft.Text("提交次数: 0", size=11, color=MUTED)

    footer = ft.Container(
        content=ft.Row([status_text, count_text],
                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        padding=ft.Padding.only(left=24, right=24, top=4, bottom=14),
    )

    page.add(
        ft.Column([
            header,
            input_card,
            history_card,
            footer,
        ], spacing=0, expand=True),
    )

    page.update()


if __name__ == "__main__":
    ft.app(target=main)
