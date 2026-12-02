from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from auth import AuthStore
from petsus import config
from petsus.dashboard.navigation import navigation_for, navigation_key
from petsus.dashboard.patient_ui import _select_portal_page, render_portal_scroll_reset


@pytest.fixture
def portal_source(tmp_path, monkeypatch):
    source = pd.read_excel(config.DATA_FILE, sheet_name="base_processos", nrows=20)
    source.loc[source.index[0], ["desfecho", "urgente", "liminar"]] = ["Em andamento", "Não", "Não"]
    path = tmp_path / "demo.xlsx"
    source.to_excel(path, sheet_name="base_processos", index=False)
    database = tmp_path / "portal.db"
    monkeypatch.setattr(config, "DATA_FILE", path)
    monkeypatch.setattr(config, "DATABASE_FILE", database)
    monkeypatch.delenv("PETSUS_GESTOR_CPF", raising=False)
    monkeypatch.delenv("PETSUS_GESTOR_SENHA", raising=False)
    return source, AuthStore(database)


def authenticated_app(user):
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30)
    app.session_state["auth_user"] = user.__dict__
    app.session_state["auth_mfa_verified"] = True
    return app.run()


def navigate(app, page):
    return app.sidebar.button(key=navigation_key(page)).click().run()


def navigation_labels(app):
    return [button.label for button in app.sidebar.button if str(button.key).startswith("nav_")]


def test_page_change_requests_one_scroll_reset(monkeypatch):
    from petsus.dashboard import patient_ui

    state = {"dashboard_navigation": "Visão Geral"}
    rendered = []
    monkeypatch.setattr(patient_ui.st, "session_state", state)
    monkeypatch.setattr(patient_ui.components, "html", lambda *args, **kwargs: rendered.append((args, kwargs)))

    _select_portal_page("Processos")
    assert state["portal_scroll_to_top"] is True
    render_portal_scroll_reset()

    assert "portal_scroll_to_top" not in state
    assert len(rendered) == 1
    assert "stMain" in rendered[0][0][0]
    assert "stAppViewContainer" in rendered[0][0][0]
    assert "stMainBlockContainer" in rendered[0][0][0]
    assert "navigation revision: 1" in rendered[0][0][0]

    _select_portal_page("Processos")
    render_portal_scroll_reset()
    assert len(rendered) == 1

    _select_portal_page("Visão Geral")
    render_portal_scroll_reset()
    assert len(rendered) == 2
    assert "navigation revision: 2" in rendered[1][0][0]


def test_patient_portal_has_only_own_processes_and_no_analytics(portal_source):
    source, store = portal_source
    patient_id = str(source.iloc[0]["paciente_id"])
    user = store.create_user("12345678900", "senha-teste-segura", "Paciente de teste", "usuario", patient_id, email="patient@example.com")
    app = authenticated_app(user)
    assert not app.exception
    assert navigation_labels(app) == navigation_for(False)[0]
    app.sidebar.button(key="patient_tour_restart").click().run()
    assert not app.exception
    assert app.session_state["patient_tour_restart_count"] == 1
    assert not app.sidebar.radio
    assert not app.multiselect
    assert not app.date_input
    assert not app.get("plotly_chart")
    assert len(app.selectbox[0].options) == source[source["paciente_id"].astype(str).eq(patient_id)]["processo_id"].nunique()
    assert not any("Taxa de Procedência" in item.value for item in app.markdown)
    for page in navigation_for(False)[0][1:]:
        navigate(app, page)
        assert not app.exception, page
        assert not app.get("plotly_chart"), page
    assert app.text_area
    assert any(tab.label == "Tutorial em vídeo" for tab in app.tabs)
    assert len(app.get("video")) == 1


def test_feedback_is_registered_and_patient_can_track_own_report(portal_source):
    source, store = portal_source
    user = store.create_user("12345678900", "senha-teste-segura", "Paciente de teste", "usuario", str(source.iloc[0]["paciente_id"]), email="patient@example.com")
    app = authenticated_app(user)
    navigate(app, "Ajuda e contato")
    app.text_area[0].input("O prazo apresentado precisa ser conferido pela equipe.")
    next(button for button in app.button if button.label == "Registrar relato").click().run()
    assert not app.exception
    assert any("Relato #" in item.value for item in app.success)
    assert any("Recebido" in item.label for item in app.expander)


def test_state_and_municipality_filters_in_process_list(portal_source):
    _, store = portal_source
    user = store.create_user("98765432100", "senha-teste-segura", "Gestor de teste", "gestor", must_change_password=False)
    app = authenticated_app(user)
    assert app.multiselect(key="filter_uf") is not None
    assert app.multiselect(key="filter_municipio") is not None
    navigate(app, "Processos")
    states = app.multiselect(key="process_list_states")
    state = states.options[0]
    states.select(state).run()
    assert not app.exception
    view = app.dataframe[0].value
    assert set(view["Estado (UF)"]) == {state}
    municipalities = app.multiselect(key="process_list_municipalities")
    city = municipalities.options[0]
    municipalities.select(city).run()
    assert not app.exception
    assert set(app.dataframe[0].value["Município"]) == {city}


def test_every_manager_page_renders_and_empty_results_are_handled(portal_source):
    _, store = portal_source
    user = store.create_user("98765432100", "senha-teste-segura", "Gestor de teste", "gestor", must_change_password=False)
    app = authenticated_app(user)
    assert not app.exception
    app.sidebar.button(key="patient_tour_restart").click().run()
    assert not app.exception
    assert app.session_state["patient_tour_restart_page"] == "Visão Geral"
    for page in navigation_for(True)[0][1:]:
        navigate(app, page)
        assert not app.exception, page
    assert any(tab.label == "Tutorial em vídeo" for tab in app.tabs)
    assert len(app.get("video")) == 1
    navigate(app, "Visão Geral")
    app.text_input(key="filter_search").input("nenhum-resultado-inexistente").run()
    assert not app.exception
    assert any("Nenhum registro encontrado" in item.value for item in app.warning)
    app.button(key="clear_filters_button").click().run()
    assert not app.exception
    assert app.text_input(key="filter_search").value == ""
    assert not any("Nenhum registro encontrado" in item.value for item in app.warning)
    app.button(key="patient_contrast").click().run()
    assert not app.exception
    assert app.session_state["a11y_contrast"] is True
    assert navigation_labels(app) == navigation_for(True)[0]
    assert not app.sidebar.radio


def test_patient_missing_from_source_can_still_logout_and_report(portal_source):
    _, store = portal_source
    user = store.create_user("12345678900", "senha-teste-segura", "Paciente", "usuario", "PAC_REMOVIDO", email="missing@example.com")
    app = authenticated_app(user)
    assert not app.exception
    assert any("Não foram encontrados dados" in item.value for item in app.error)
    assert any(button.label == "Sair" for button in app.sidebar.button)
    navigate(app, "Ajuda e contato")
    assert not app.exception
    assert app.text_area
    assert app.selectbox[1].options == ["Sem processo específico"]


def test_report_shortcut_opens_help_with_the_selected_patient_process(portal_source):
    source, store = portal_source
    user = store.create_user("12345678900", "senha-teste-segura", "Paciente", "usuario", str(source.iloc[0]["paciente_id"]), email="patient@example.com")
    app = authenticated_app(user)
    selected_process = app.selectbox(key="patient_process").value
    app.button(key="patient_report_button").click().run()
    assert not app.exception
    assert app.session_state["dashboard_navigation"] == "Ajuda e contato"
    assert app.selectbox(key="feedback_process").value == selected_process


def test_patient_header_accessibility_controls_change_preferences(portal_source):
    source, store = portal_source
    user = store.create_user("12345678900", "senha-teste-segura", "Paciente", "usuario", str(source.iloc[0]["paciente_id"]), email="patient@example.com")
    app = authenticated_app(user)
    app.button(key="patient_text_large").click().run()
    assert not app.exception
    assert app.session_state["a11y_large_text"] is True
    app.button(key="patient_contrast").click().run()
    assert not app.exception
    assert app.session_state["a11y_contrast"] is True
    app.button(key="patient_text_small").click().run()
    assert not app.exception
    assert app.session_state["a11y_large_text"] is False
    assert app.session_state["dashboard_navigation"] == "Meu acompanhamento"
