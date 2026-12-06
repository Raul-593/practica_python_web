"""Welcome to Reflex! This file outlines the steps to create a basic app."""

import httpx
import os
import reflex as rx
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


class State(rx.State):
    """Cargar los Partidos"""
    partidos: list[dict[str, str | int]] = []
    mensaje: str = "Cargando Partidos..."

    @rx.event
    async def cargar_partidos(self):
        url = os.environ["SUPABASE_URL"].rstrip("/")
        try:
            async with httpx.AsyncClient() as cliente:
                response = await cliente.get(
                    f"{url}/rest/v1/matches",
                    headers={"apikey": os.environ["SUPABASE_KEY"]},
                    params={
                        "select": "home_team_short_name, away_team_short_name, home_score, away_score, season, utc_date, matchday",
                        "matchday": "eq.2",
                        "competition_code": "eq.PL",
                        "order": "utc_date.asc",
                        },
                )
                response.raise_for_status()
                self.partidos = response.json()
        except httpx.HTTPError as exc:
            print(f"Supabase {exc.response.status_code}:{exc.response.text}")
            self.partidos = []
            self.mensaje = f"NO se pudo cargar los partidos(HTTP{exc.response.status_code})"
            return
        except httpx.RequestError as exc:
            print(f"Error de conexión: {exc}")
            self.partidos = []
            self.mensaje = "No se pudo conectar con Supabase"
            return
            
        self.mensaje = "" if self.partidos else " NO hay partidos divisibles."


def index() -> rx.Component:
    return rx.center(
        rx.heading("Pantalla Inicio", font_size="2em", margin="1em"),
        
        rx.text(State.mensaje),
        
        rx.box(
            rx.table.root(
                rx.table.header(
                    rx.table.row(
                        rx.table.column_header_cell("Equipo Local"),
                        rx.table.column_header_cell("Equipo Visitante"),
                        rx.table.column_header_cell("Goles a Favor"),
                        rx.table.column_header_cell("Goles en Contra"),
                        rx.table.column_header_cell("Season"),
                        rx.table.column_header_cell("Date"),
                    ),
                ),
                rx.table.body(
                    rx.foreach(
                        State.partidos,
                        lambda partidos: rx.table.row(
                            rx.table.cell(partidos["home_team_short_name"]),
                            rx.table.cell(partidos["away_team_short_name"]),
                            rx.table.cell(partidos["home_score"]),
                            rx.table.cell(partidos["away_score"]),
                            rx.table.cell(partidos["season"]),
                            rx.table.cell(partidos["utc_date"]),
                        ),
                    ),
                ),
            ),
        ),
        display="flex",
        flex_direction="column",
        align_items="center",
    )


app = rx.App()
app.add_page(index, on_load=State.cargar_partidos)
