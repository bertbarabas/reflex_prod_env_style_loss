from typing import Any
import reflex as rx
from reflex.style import set_color_mode, color_mode

from custom_components.reflex_react_data_grid import (
    react_data_grid,
    Column,
)


class State(rx.State):
    @rx.var
    def rows(self) -> list[dict[str, Any]]:
        rows = [[1, "12121", "2010-01-23", "This is my description", 42, "D"]]
        return [
            {
                "TransactionLineNumber": row[0],
                "AccountID": row[1],
                "EffectiveDate": row[2],
                "Description": row[3],
                "Amount": row[4],
                "AmountType": row[5],
            }
            for row in rows
        ]

    @rx.var
    def columns(self) -> list[Column]:
        return [
            Column(
                key="TransactionLineNumber",
                name="Trans. Line #",
                frozen=True,
                resizable=True,
            ),
            Column(
                key="AccountID",
                name="Account ID",
                frozen=True,
            ),
            Column(
                key="EffectiveDate",
                name="Effective",
            ),
            Column(
                key="Description",
                name="Description",
            ),
            Column(
                key="Amount",
                name="Amount",
            ),
            Column(
                key="AmountType",
                name="Type",
            ),
        ]


def dark_mode_toggle() -> rx.Component:
    return rx.segmented_control.root(
        rx.segmented_control.item(
            rx.icon(tag="monitor", size=20),
            value="system",
        ),
        rx.segmented_control.item(
            rx.icon(tag="sun", size=20),
            value="light",
        ),
        rx.segmented_control.item(
            rx.icon(tag="moon", size=20),
            value="dark",
        ),
        on_change=set_color_mode,
        variant="classic",
        radius="large",
        value=color_mode,
    )


def index() -> rx.Component:
    return rx.cond(
        rx.State.is_hydrated,
        rx.vstack(
            rx.center(
                rx.center(
                    rx.heading("--env prod style loss with", size="5"),
                    rx.heading("Reflex Custom Component Wrapping", size="5"),
                    spacing="0",
                    direction="column",
                ),
                dark_mode_toggle(),
                direction="column",
                spacing="3",
                width="100%",
            ),
            grid(),
            width="100vw",
            height="100vh",
            spacing="4",
            padding_top="10px",
        ),
    )


@rx.memo
def grid():
    return react_data_grid(
        id="TestWrapStyle",
        columns=State.columns,
        rows=State.rows,
        width="100%",
        height="100%",
    )


app = rx.App()

app.add_page(index)
