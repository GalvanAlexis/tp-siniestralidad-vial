"""
Pruebas para el generador del payload del dashboard (backend/build_dashboard_data.py).
"""

from pathlib import Path
import pandas as pd
import pytest

from build_dashboard_data import generate_dashboard_payload


@pytest.fixture
def sample_clean_df():
    data = {
        "anio": [2021, 2021, 2022],
        "mes_nombre": ["Enero", "Febrero", "Enero"],
        "dia_semana": ["Lunes", "Martes", "Domingo"],
        "crash_hour": [8, 14, 22],
        "severidad": ["Solo Daños", "Con Heridos", "Fatal"],
        "injuries_total": [0, 2, 1],
        "injuries_fatal": [0, 0, 1],
        "injuries_incapacitating": [0, 1, 0],
        "injuries_non_incapacitating": [0, 1, 0],
        "injuries_reported_not_evident": [0, 0, 0],
        "num_units": [2, 2, 3],
        "clima_grupo": ["CLEAR", "RAIN", "CLEAR"],
        "iluminacion_grupo": ["DAYLIGHT", "DAYLIGHT", "DARKNESS"],
        "calzada_grupo": ["DRY", "WET", "DRY"],
        "road_defect": ["NO DEFECTS", "NO DEFECTS", "RUT, HOLES"],
        "prim_contributory_cause": ["FOLLOWING TOO CLOSELY", "WEATHER", "FAILING TO YIELD"],
        "traffic_control_device": ["NO CONTROLS", "TRAFFIC SIGNAL", "STOP SIGN"],
        "trafficway_type": ["NOT DIVIDED", "DIVIDED", "FOUR WAY"],
        "interseccion": [False, True, True],
        "damage": ["OVER $1,500", "$501 - $1,500", "OVER $1,500"],
    }
    return pd.DataFrame(data)


def test_payload_contiene_las_cinco_vistas_obligatorias(sample_clean_df):
    payload = generate_dashboard_payload(sample_clean_df)
    assert "resumen" in payload
    assert "cuando" in payload
    assert "condiciones" in payload
    assert "por_que" in payload
    assert "severidad" in payload


def test_kpis_resumen_calculan_tasas_correctamente(sample_clean_df):
    payload = generate_dashboard_payload(sample_clean_df)
    resumen = payload["resumen"]
    assert resumen["total_siniestros"] == 3
    assert resumen["total_lesionados"] == 3
    assert resumen["total_fatales"] == 1
    assert resumen["solo_danos"] == 1
    assert resumen["con_heridos"] == 1


def test_heatmap_cubre_los_siete_dias_y_veinticuatro_horas(sample_clean_df):
    payload = generate_dashboard_payload(sample_clean_df)
    heatmap = payload["cuando"]["heatmap"]
    assert len(heatmap) == 7
    for fila in heatmap:
        assert len(fila["horas"]) == 24


def test_por_que_traduce_las_categorias_del_dataset_al_espanol(sample_clean_df):
    payload = generate_dashboard_payload(sample_clean_df)

    causas = {fila["causa"] for fila in payload["por_que"]["causas_top"]}
    assert "Sigue demasiado cerca" in causas
    assert "FOLLOWING TOO CLOSELY" not in causas

    dispositivos = {fila["dispositivo"] for fila in payload["por_que"]["dispositivos_top"]}
    assert "Sin control" in dispositivos
    assert "Semáforo" in dispositivos
    assert "NO CONTROLS" not in dispositivos

    vias = {fila["tipo_via"] for fila in payload["por_que"]["tipos_via_top"]}
    assert "No dividida" in vias
    assert "Cruce de cuatro vías" in vias
    assert "NOT DIVIDED" not in vias


def test_por_que_conserva_los_totales_al_traducir(sample_clean_df):
    payload = generate_dashboard_payload(sample_clean_df)
    assert sum(fila["total"] for fila in payload["por_que"]["causas_top"]) == 3
    assert sum(fila["total"] for fila in payload["por_que"]["dispositivos_top"]) == 3
    assert sum(fila["total"] for fila in payload["por_que"]["tipos_via_top"]) == 3


def test_condiciones_traduce_los_defectos_de_calzada(sample_clean_df):
    payload = generate_dashboard_payload(sample_clean_df)
    defectos = {fila["defecto"] for fila in payload["condiciones"]["defectos"]}
    assert "Sin defectos" in defectos
    assert "Huellas y baches" in defectos
    assert "NO DEFECTS" not in defectos
    assert "RUT, HOLES" not in defectos


def test_severidad_traduce_los_rangos_de_dano(sample_clean_df):
    payload = generate_dashboard_payload(sample_clean_df)
    rangos = {fila["rango_dano"] for fila in payload["severidad"]["danos_materiales"]}
    assert "Más de $1.500" in rangos
    assert "$501 a $1.500" in rangos
    assert "OVER $1,500" not in rangos


def test_metadatos_no_usan_terminos_en_ingles(sample_clean_df):
    payload = generate_dashboard_payload(sample_clean_df)
    assert "dashboard" not in payload["metadatos"]["descripcion"].lower()
