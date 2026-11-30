import json

import os



with open("dashboard_data.json", "r", encoding="utf-8") as f:

    raw_data = f.read()




earnings_data = {}
if os.path.exists("earnings_calendar.json"):
    try:
        with open("earnings_calendar.json", "r", encoding="utf-8") as f:
            earnings_data = json.load(f)
    except Exception:
        pass

corporate_events_summary = {}
corporate_events_full = {}
if os.path.exists("events_data.json"):
    try:
        with open("events_data.json", "r", encoding="utf-8") as f:
            raw_events = json.load(f)
        corporate_events_full = raw_events
        for tk, ev_obj in raw_events.items():
            s_list = ev_obj.get("splits", []) or []
            i_list = ev_obj.get("inplits", []) or []
            b_list = ev_obj.get("bonuses", []) or []
            if s_list or i_list or b_list:
                corporate_events_summary[tk] = {
                    "company": ev_obj.get("company") or tk,
                    "splits": s_list,
                    "inplits": i_list,
                    "bonuses": b_list
                }
    except Exception:
        pass

ibov_info = {"aggregated_pe_all": 10.16, "weighted_pe": 17.00, "simple_pe": 19.22, "date": "2026-11-09"}

if os.path.exists("ibov_metric.json"):

    try:

        with open("ibov_metric.json", "r", encoding="utf-8") as f:

            ibov_info = json.load(f)

    except Exception:

        pass

ifr_cache = {}
if os.path.exists("entradas_ifr_cache.json"):
    try:
        with open("entradas_ifr_cache.json", "r", encoding="utf-8") as f:
            ifr_cache = json.load(f)
    except Exception:
        pass

macro_snapshot = {}
if os.path.exists("macro_data.json"):
    try:
        with open("macro_data.json", "r", encoding="utf-8") as f:
            macro_snapshot = json.load(f)
    except Exception:
        pass

macro_fiscal_cache = {}
if os.path.exists("macro_fiscal_cache.json"):
    try:
        with open("macro_fiscal_cache.json", "r", encoding="utf-8") as f:
            macro_fiscal_cache = json.load(f)
    except Exception:
        pass



template = """<!DOCTYPE html>

<html lang="pt-BR">

<head>

    <meta charset="UTF-8">

    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>Dashboard Fundamentalista IBOV / B3</title>

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">

    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js" integrity="sha384-vsrfeLOOY6KuIYKDlmVH5UiBmgIdB1oEf7p01YgWHuqmOHfZr374+odEv96n9tNC" crossorigin="anonymous"></script>
    <!-- Firebase SDK (Compat) para Leitura Pública em Tempo Real do Firestore -->
    <script src="https://www.gstatic.com/firebasejs/10.8.0/firebase-app-compat.js" integrity="sha384-4gq9w/AGf72FXdNQ3Kn3EqWP7633NbCMjpYHt8YCZyXf23o2opcuAr4cif41tLrC" crossorigin="anonymous"></script>
    <script src="https://www.gstatic.com/firebasejs/10.8.0/firebase-firestore-compat.js" integrity="sha384-Qgqc/HETq5lqJnRDqWnV1AZGw3pgMYNUVaqLLN1W/55XuWK94epwbCQrOvdoh1Zo" crossorigin="anonymous"></script>

    <style>

        :root {
            /* TEMA PADRÃO: OBSIDIAN DARK (Preto OLED / Terminal / Alta Performance) */
            --bg: #090a0f;
            --card-bg: #111319;
            --border: #222634;
            --text-main: #f1f5f9;
            --text-muted: #8492a6;
            --grid-color: rgba(255, 255, 255, 0.07);
            --slider-bg: rgba(17, 19, 25, 0.85);
            --slider-track: #1e2230;
            --accent-blue: #00d2ff;
            --accent-green: #00e676;
            --accent-orange: #ff9100;
            --accent-red: #ff3366;
            --accent-yellow: #ffd600;
            --mean-line: #94a3b8;
            --radius: 12px;
        }

        /* TEMA CLARO: PURE LIGHT (Clean / Institucional / Alta Legibilidade em Ambientes Iluminados) */
        body.theme-light {
            --bg: #f8fafc;
            --card-bg: #ffffff;
            --border: #cbd5e1;
            --text-main: #0f172a;
            --text-muted: #334155;
            --grid-color: rgba(15, 23, 42, 0.09);
            --slider-bg: #f1f5f9;
            --slider-track: #cbd5e1;
            --accent-blue: #0369a1;      /* Azul Royal de alto contraste */
            --accent-green: #15803d;     /* Verde Floresta escuro */
            --accent-orange: #c2410c;    /* Laranja queimado intenso */
            --accent-red: #b91c1c;       /* Vermelho vivo escuro */
            --accent-yellow: #a16207;    /* Dourado âmbar escuro */
            --mean-line: #475569;
            --color-pos: #15803d;        /* Verde positivo para tabelas */
            --color-neg: #b91c1c;        /* Vermelho negativo para tabelas */
        }

        body.theme-light .chart-box {
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.04);
        }

        body.theme-light .card {
            box-shadow: 0 1px 4px rgba(0, 0, 0, 0.03);
        }

        body.theme-light .period-selector {
            background: #e2e8f0 !important;
            border-color: #cbd5e1 !important;
        }

        body.theme-light .period-btn {
            color: #475569;
        }

        body.theme-light .period-btn.active {
            background: #0284c7;
            color: #ffffff;
        }

        body.theme-light select {
            color: #0f172a;
            background: #ffffff;
            border-color: #cbd5e1;
        }

        body.theme-light .title-area h1 {
            color: #0f172a;
        }

        body.theme-light .card-value {
            color: #0f172a;
        }

        body.theme-light .chart-slider-box {
            background: #f8fafc;
            border-color: #e2e8f0;
            color: #64748b;
        }

        body.theme-light .btn-reset-slider {
            background: #e2e8f0;
            color: #334155;
            border-color: #cbd5e1;
        }

        body.theme-light .time-slider-wrapper {
            background: #f8fafc !important;
            border-color: #cbd5e1 !important;
        }

        body.theme-light .btn-fullscreen {
            border-color: #cbd5e1;
            color: #64748b;
        }

        body.theme-light .btn-fullscreen:hover {
            background: #e2e8f0;
            color: #0f172a;
        }

        body.theme-light .earnings-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            font-size: 13px;
            font-weight: 500;
            color: var(--text-main);
            letter-spacing: 0.2px;
        }
        .timing-badge {
            font-weight: 600;
            padding: 2px 7px;
            border-radius: 4px;
            font-size: 11.5px;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }
        .timing-after {
            background: rgba(56, 189, 248, 0.15);
            color: #38bdf8;
            border: 1px solid rgba(56, 189, 248, 0.3);
        }
        .timing-before {
            background: rgba(251, 191, 36, 0.15);
            color: #fbbf24;
            border: 1px solid rgba(251, 191, 36, 0.3);
        }
        .timing-none {
            background: rgba(148, 163, 184, 0.15);
            color: #94a3b8;
            border: 1px solid rgba(148, 163, 184, 0.3);
        }
        .ibov-pe-badge {
            background: #e0f2fe;
            border-color: #bae6fd;
        }

        body.theme-light .ibov-pe-badge .tag {
            color: #0369a1;
        }

        body.theme-light .ibov-pe-badge .val {
            color: #0284c7;
        }

        body.theme-light .ibov-pe-badge .desc {
            color: #64748b;
        }

        body.theme-light span[id^="sliderVal"] {
            color: #0f172a !important;
        }


        * {

            margin: 0;

            padding: 0;

            box-sizing: border-box;

            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;

            -webkit-tap-highlight-color: transparent;

        }



        body {

            background-color: var(--bg);

            color: var(--text-main);

            padding: 16px;

            min-height: 100vh;

            display: flex;

            flex-direction: column;

        }



        @media (min-width: 768px) {

            body {

                padding: 24px;

            }

        }



        .container {
            max-width: 1440px;
            margin: 0 auto;
            width: 100%;
            padding: 0 12px;
            transition: max-width 0.25s ease-in-out;
        }

        /* Modos de Layout controlados via body class */
        body.mode-compact .container {
            max-width: 1180px;
        }

        body.mode-expanded .container {
            max-width: 98vw;
            padding: 0 12px;
        }



        /* Header Responsivo */

        .header {

            display: flex;

            flex-direction: column;

            gap: 16px;

            margin-bottom: 20px;

            padding-bottom: 16px;

            border-bottom: 1px solid var(--border);

        }



        @media (min-width: 992px) {

            .header {

                flex-direction: row;

                justify-content: space-between;

                align-items: center;

            }

        }



        .title-area h1 {

            font-size: 20px;

            font-weight: 700;

            color: #fff;

            display: flex;

            align-items: center;

            flex-wrap: wrap;

            gap: 8px;

        }



        @media (min-width: 768px) {

            .title-area h1 {

                font-size: 24px;

            }

        }



        .badge {

            font-size: 11px;

            background: #0284c7;

            color: #fff;

            padding: 3px 8px;

            border-radius: 6px;

            text-transform: uppercase;

            font-weight: 600;

        }



        .title-area p {

            font-size: 13px;

            color: var(--text-muted);

            margin-top: 4px;

        }



        /* Controles Responsivos (Filtros e Botões) */

        .controls {

            display: flex;

            flex-direction: column;

            gap: 12px;

            width: 100%;

        }



        @media (min-width: 640px) {

            .controls {

                flex-direction: row;

                align-items: center;

                flex-wrap: wrap;

            }

        }



        @media (min-width: 992px) {

            .controls {

                width: auto;

                justify-content: flex-end;

            }

        }



        .control-group {

            display: flex;

            align-items: center;

            gap: 8px;

            width: 100%;

        }



        @media (min-width: 640px) {

            .control-group {

                width: auto;

            }

        }



        select {

            background: var(--card-bg);

            color: #fff;

            border: 1px solid var(--border);

            padding: 10px 14px;

            border-radius: 8px;

            font-size: 14px;

            font-weight: 600;

            cursor: pointer;

            outline: none;

            width: 100%;

            transition: all 0.2s;

        }



        @media (min-width: 640px) {

            select {

                min-width: 220px;

                width: auto;

            }

        }



        /* Estilos do Combobox Pesquisável */
.custom-combobox-wrapper {
    position: relative;
    width: 100%;
    min-width: 260px;
}
@media (min-width: 640px) {
    .custom-combobox-wrapper {
        width: 320px;
    }
}
.combobox-input {
    width: 100%;
    background: var(--card-bg);
    color: #fff;
    border: 1px solid var(--border);
    padding: 10px 36px 10px 14px;
    border-radius: 8px;
    font-size: 13.5px;
    font-weight: 600;
    cursor: text;
    outline: none;
    transition: all 0.2s;
    box-sizing: border-box;
}
.combobox-input:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.25);
}
body.theme-light .combobox-input {
    background: #ffffff;
    color: #0f172a;
    border-color: #cbd5e1;
}
body.theme-light .combobox-input:focus {
    border-color: #0284c7;
    box-shadow: 0 0 0 2px rgba(2, 132, 199, 0.2);
}
.combobox-arrow {
    position: absolute;
    right: 12px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 10px;
    color: var(--text-muted);
    pointer-events: auto;
    cursor: pointer;
    transition: transform 0.2s;
    user-select: none;
}
.combobox-dropdown {
    display: none;
    position: absolute;
    top: calc(100% + 4px);
    left: 0;
    right: 0;
    max-height: 380px;
    overflow-y: auto;
    background: rgba(15, 23, 42, 0.98);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(56, 189, 248, 0.35);
    border-radius: 8px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.6);
    z-index: 1000;
}
body.theme-light .combobox-dropdown {
    background: #ffffff;
    border-color: #cbd5e1;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.15);
}
.combobox-item {
    padding: 9px 14px;
    font-size: 13px;
    color: var(--text-main);
    cursor: pointer;
    border-bottom: 1px solid rgba(148, 163, 184, 0.1);
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: background 0.15s;
}
.combobox-item:hover, .combobox-item.active {
    background: rgba(56, 189, 248, 0.18);
    color: var(--accent);
}
body.theme-light .combobox-item:hover, body.theme-light .combobox-item.active {
    background: #f0f9ff;
    color: #0284c7;
}
.combobox-item-ticker {
    font-weight: 700;
}
.combobox-item-name {
    font-size: 12px;
    color: var(--text-muted);
    margin-left: 8px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 170px;
}
.combobox-empty {
    padding: 16px;
    text-align: center;
    color: var(--text-muted);
    font-size: 13px;
}

select:focus {

            border-color: var(--accent-blue);

            box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.2);

        }



        /* Badge IBOV P/L Médio */

        .earnings-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            font-size: 13px;
            font-weight: 500;
            color: var(--text-main);
            letter-spacing: 0.2px;
        }
        .timing-badge {
            font-weight: 600;
            padding: 2px 7px;
            border-radius: 4px;
            font-size: 11.5px;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }
        .timing-after {
            background: rgba(56, 189, 248, 0.15);
            color: #38bdf8;
            border: 1px solid rgba(56, 189, 248, 0.3);
        }
        .timing-before {
            background: rgba(251, 191, 36, 0.15);
            color: #fbbf24;
            border: 1px solid rgba(251, 191, 36, 0.3);
        }
        .timing-none {
            background: rgba(148, 163, 184, 0.15);
            color: #94a3b8;
            border: 1px solid rgba(148, 163, 184, 0.3);
        }
        .ibov-pe-badge {
            display: flex;
            align-items: center;
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.95), rgba(15, 23, 42, 0.95));
            border: 1px solid var(--accent-blue);
            padding: 8px 16px;
            border-radius: 8px;
            gap: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.25);
            white-space: nowrap;
        }

        .ibov-pe-badge .tag {
            font-size: 13px;
            font-weight: 800;
            color: var(--accent-blue);
            text-transform: uppercase;
            letter-spacing: 0.6px;
        }

        .ibov-pe-badge .val {
            font-size: 18px;
            font-weight: 900;
            color: #ffffff;
            letter-spacing: 0.2px;
        }

        .ibov-pe-badge .desc {
            font-size: 12px;
            font-weight: 600;
            color: var(--text-muted);
        }


        .period-selector {

            display: flex;

            background: #0f172a;

            border: 1px solid var(--border);

            border-radius: 8px;

            padding: 3px;

            gap: 3px;

            width: 100%;

            overflow-x: auto;

            -webkit-overflow-scrolling: touch;

        }



        @media (min-width: 640px) {

            .period-selector {

                width: auto;

            }

        }



        .period-btn {

            flex: 1;

            text-align: center;

            white-space: nowrap;

            background: transparent;

            color: var(--text-muted);

            border: none;

            padding: 8px 12px;

            font-size: 12px;

            font-weight: 600;

            border-radius: 6px;

            cursor: pointer;

            transition: all 0.2s;

        }



        @media (min-width: 768px) {

            .period-btn {

                padding: 8px 14px;

                font-size: 13px;

            }

        }



        .period-btn:hover {

            color: #fff;

            background: rgba(255, 255, 255, 0.05);

        }



        .period-btn.active {

            background: var(--accent-blue);

            color: #0f172a;

            font-weight: 700;

        }



        /* Grid de Cards KPI */

        .cards-grid {

            display: grid;

            grid-template-columns: repeat(2, 1fr);

            gap: 12px;

            margin-bottom: 20px;

        }



        @media (min-width: 768px) {

            .cards-grid {

                grid-template-columns: repeat(3, 1fr);

                gap: 16px;

            }

        }



        @media (min-width: 1024px) {

            .cards-grid {

                grid-template-columns: repeat(5, 1fr);

            }

        }



        .card {

            background: var(--card-bg);

            border: 1px solid var(--border);

            border-radius: var(--radius);

            padding: 14px 16px;

            display: flex;

            flex-direction: column;

            gap: 4px;

            position: relative;

            overflow: hidden;

        }



        .card::before {

            content: "";

            position: absolute;

            top: 0;

            left: 0;

            width: 4px;

            height: 100%;

        }



        .card.card-blue::before { background: var(--accent-blue); }

        .card.card-green::before { background: var(--accent-green); }

        .card.card-orange::before { background: var(--accent-orange); }

        .card.card-yellow::before { background: var(--accent-yellow); }

        .card.card-red::before { background: var(--accent-red); }



        .card-label {

            font-size: 11px;

            font-weight: 600;

            color: var(--text-muted);

            text-transform: uppercase;

            letter-spacing: 0.5px;

        }



        .card-value {

            font-size: 20px;

            font-weight: 700;

            color: #fff;

        }



        @media (min-width: 768px) {

            .card-value {

                font-size: 22px;

            }

        }



        .card-sub {

            font-size: 11px;

            color: var(--text-muted);

        }



        /* Grid de Gráficos Responsivo */

        .charts-container {
            display: grid;
            grid-template-columns: 1fr;
            gap: 16px;
        }

        @media (min-width: 1024px) {
            .charts-container {
                grid-template-columns: repeat(2, 1fr);
                gap: 18px;
            }
        }

        /* No modo Expandido em telas grandes, usa 3 colunas para manter a proporção áurea */
        @media (min-width: 1560px) {
            body.mode-expanded .charts-container {
                grid-template-columns: repeat(3, 1fr);
                gap: 16px;
            }
        }

        .chart-box {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 16px;
            height: 360px;
            display: flex;
            flex-direction: column;
            transition: all 0.2s ease;
        }

        @media (min-width: 768px) {
            .chart-box {
                padding: 16px 18px;
                height: 380px;
            }
        }

        /* Ajustes de altura conforme o modo de visualização */
        body.mode-compact .chart-box {
            height: 340px;
            padding: 14px 16px;
        }

        body.mode-expanded .chart-box {
            height: 390px;
        }

        /* Suporte a tela cheia / maximização individual de gráfico */
        .chart-box.fullscreen-card {
            position: fixed !important;
            top: 20px !important;
            left: 20px !important;
            right: 20px !important;
            bottom: 20px !important;
            width: auto !important;
            height: auto !important;
            z-index: 9999 !important;
            box-shadow: 0 0 50px rgba(0, 0, 0, 0.85);
            border: 2px solid var(--accent-blue);
        }

        .btn-fullscreen {
            background: transparent;
            border: 1px solid rgba(255, 255, 255, 0.15);
            color: var(--text-muted);
            border-radius: 4px;
            padding: 2px 6px;
            font-size: 11px;
            cursor: pointer;
            transition: all 0.15s;
            display: inline-flex;
            align-items: center;
            gap: 4px;
        }

        .btn-fullscreen:hover {
            color: #fff;
            background: rgba(255, 255, 255, 0.1);
            border-color: var(--accent-blue);
        }


        .chart-header {

            display: flex;

            justify-content: space-between;

            align-items: center;

            margin-bottom: 12px;

            gap: 8px;

        }



        .chart-title {

            font-size: 14px;

            font-weight: 600;

            color: var(--text-main);

        }



        @media (min-width: 768px) {

            .chart-title {

                font-size: 15px;

            }

        }



        .chart-mean {

            font-size: 11px;

            background: rgba(255, 255, 255, 0.05);

            padding: 3px 8px;

            border-radius: 4px;

            color: var(--text-muted);

            white-space: nowrap;

        }



        /* Controles de Slider no Box do Gráfico (Dual Range Min & Max) */

        .chart-slider-box {

            display: flex;

            align-items: center;

            justify-content: space-between;

            background: rgba(15, 23, 42, 0.7);

            border: 1px solid rgba(51, 65, 85, 0.6);

            border-radius: 6px;

            padding: 5px 10px;

            margin-bottom: 8px;

            font-size: 11px;

            color: var(--text-muted);

            gap: 12px;

        }



        .dual-slider-container {

            position: relative;

            flex: 1;

            height: 18px;

            display: flex;

            align-items: center;

        }



        .slider-track {

            position: absolute;

            width: 100%;

            height: 4px;

            background: #334155;

            border-radius: 2px;

        }



        .slider-range-fill {

            position: absolute;

            height: 4px;

            background: var(--accent-blue);

            border-radius: 2px;

            pointer-events: none;

        }



        .dual-slider-container input[type="range"] {

            position: absolute;

            width: 100%;

            height: 4px;

            -webkit-appearance: none;

            appearance: none;

            background: transparent;

            pointer-events: none;

            outline: none;

            margin: 0;

        }



        .dual-slider-container input[type="range"]::-webkit-slider-thumb {

            -webkit-appearance: none;

            appearance: none;

            width: 14px;

            height: 14px;

            border-radius: 50%;

            background: #f8fafc;

            border: 2px solid var(--accent-blue);

            cursor: pointer;

            pointer-events: auto;

            box-shadow: 0 0 4px rgba(0,0,0,0.6);

            transition: transform 0.1s;

        }



        .dual-slider-container input[type="range"]::-webkit-slider-thumb:hover {

            transform: scale(1.25);

            background: var(--accent-blue);

        }



        .dual-slider-container input[type="range"]::-moz-range-thumb {

            width: 14px;

            height: 14px;

            border-radius: 50%;

            background: #f8fafc;

            border: 2px solid var(--accent-blue);

            cursor: pointer;

            pointer-events: auto;

            box-shadow: 0 0 4px rgba(0,0,0,0.6);

        }



        .chart-slider-box .btn-reset-slider {

            background: transparent;

            border: 1px solid rgba(148, 163, 184, 0.3);

            color: var(--text-muted);

            border-radius: 4px;

            padding: 2px 7px;

            font-size: 10px;

            cursor: pointer;

            transition: all 0.2s;

            white-space: nowrap;

        }



        .chart-slider-box .btn-reset-slider:hover {

            color: #fff;

            border-color: var(--accent-blue);

        }



        .chart-canvas-wrapper {

            position: relative;

            flex: 1;

            width: 100%;

            height: 100%;

        }



        .val-table-container {

            flex: 1;

            width: 100%;

            display: flex;

            flex-direction: column;

            justify-content: center;

            overflow-x: auto;

        }



        .val-table {

            width: 100%;

            border-collapse: collapse;

            font-size: 13px;

            color: var(--text-main);

        }



        .val-table th {

            text-align: left;

            padding: 8px 10px;

            color: var(--text-muted);

            border-bottom: 1px solid var(--border);

            font-weight: 500;

            font-size: 11px;

            text-transform: uppercase;

            letter-spacing: 0.5px;

        }



        .val-table td {

            padding: 9px 10px;

            border-bottom: 1px solid #33415533;

        }



        .val-table tr:last-child td {

            border-bottom: none;

        }



        .val-tag {

            display: inline-block;

            padding: 2px 7px;

            border-radius: 4px;

            font-size: 11px;

            font-weight: 600;

        }



        .val-tag-current {

            background: #38bdf820;

            color: #38bdf8;

            border: 1px solid #38bdf840;

        }



        .val-tag-mean {

            background: #4ade8020;

            color: #4ade80;

            border: 1px solid #4ade8040;

        }



        .val-tag-discount {

            background: #facc1520;

            color: #facc15;

            border: 1px solid #facc1540;

        }



        .val-tag-deep {

            background: #a855f720;

            color: #c084fc;

            border: 1px solid #a855f740;

        }



        .val-tag-max {

            background: #ef444420;

            color: #f87171;

            border: 1px solid #ef444440;

        }



        .val-tag-min {

            background: #0ea5e920;

            color: #38bdf8;

            border: 1px solid #0ea5e940;

        }

    
        /* Dual Slider Time Range thumb styles */
        #sliderTimeStart::-webkit-slider-thumb, #sliderTimeEnd::-webkit-slider-thumb {
            pointer-events: auto;
            -webkit-appearance: none;
            width: 16px;
            height: 16px;
            border-radius: 50%;
            background: #38bdf8;
            cursor: pointer;
            box-shadow: 0 0 6px rgba(56, 189, 248, 0.8);
            border: 2px solid #0f172a;
        }
        #sliderTimeStart::-moz-range-thumb, #sliderTimeEnd::-moz-range-thumb {
            pointer-events: auto;
            width: 16px;
            height: 16px;
            border-radius: 50%;
            background: #38bdf8;
            cursor: pointer;
            box-shadow: 0 0 6px rgba(56, 189, 248, 0.8);
            border: 2px solid #0f172a;
        }

        /* Alto contraste nas tags e escritas coloridas do Tema Claro */
        body.theme-light .val-tag-current {
            background: #e0f2fe;
            color: #0369a1;
            border-color: #7dd3fc;
            font-weight: 700;
        }

        body.theme-light .val-tag-mean {
            background: #dcfce7;
            color: #15803d;
            border-color: #86efac;
            font-weight: 700;
        }

        body.theme-light .val-tag-discount {
            background: #fef9c3;
            color: #854d0e;
            border-color: #fde047;
            font-weight: 700;
        }

        body.theme-light .val-tag-deep {
            background: #f3e8ff;
            color: #7e22ce;
            border-color: #d8b4fe;
            font-weight: 700;
        }

        body.theme-light .val-tag-max {
            background: #fee2e2;
            color: #b91c1c;
            border-color: #fca5a5;
            font-weight: 700;
        }

        body.theme-light .val-tag-min {
            background: #e0f2fe;
            color: #0284c7;
            border-color: #7dd3fc;
            font-weight: 700;
        }

        body.theme-light .chart-mean {
            background: #f1f5f9;
            color: #0f172a;
            border: 1px solid #cbd5e1;
            font-weight: 600;
        }

        body.theme-light .card.card-blue .card-label { color: #0369a1; font-weight: 700; }
        body.theme-light .card.card-green .card-label { color: #15803d; font-weight: 700; }
        body.theme-light .card.card-orange .card-label { color: #c2410c; font-weight: 700; }
        body.theme-light .card.card-yellow .card-label { color: #854d0e; font-weight: 700; }
        body.theme-light .card.card-red .card-label { color: #b91c1c; font-weight: 700; }

        body.theme-light .card-sub {
            color: #475569;
            font-weight: 600;
        }

        body.theme-light .val-table th {
            color: #334155;
            font-weight: 700;
            border-bottom: 2px solid #cbd5e1;
        }

        body.theme-light .val-table td {
            color: #0f172a;
            border-bottom: 1px solid #e2e8f0;
        }

        body.theme-light #timeSliderLabel {
            color: #0369a1 !important;
            font-weight: 800 !important;
        }

        /* Estilos do Histórico de Eventos Societários & Proventos (B3) */
        .btn-toggle-events {
            background: var(--bg-hover, rgba(255,255,255,0.05));
            border: 1px solid var(--border-color, rgba(255,255,255,0.15));
            color: var(--text-main);
            font-size: 12px;
            font-weight: 600;
            padding: 6px 14px;
            border-radius: 6px;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            transition: all 0.2s ease;
        }
        .btn-toggle-events:hover {
            background: rgba(56, 189, 248, 0.12);
            border-color: rgba(56, 189, 248, 0.4);
            color: #38bdf8;
        }
        .events-tab-btn {
            background: transparent;
            border: 1px solid transparent;
            color: var(--text-muted);
            font-size: 12px;
            font-weight: 600;
            padding: 5px 12px;
            border-radius: 6px;
            cursor: pointer;
            transition: all 0.2s ease;
        }
        .events-tab-btn:hover {
            color: var(--text-main);
            background: var(--bg-hover, rgba(255,255,255,0.05));
        }
        .events-tab-btn.active {
            background: rgba(56, 189, 248, 0.15);
            border-color: rgba(56, 189, 248, 0.35);
            color: var(--text-main);
        }
        .events-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 12px;
        }
        .events-table th {
            padding: 8px 10px;
            background: var(--bg-hover, rgba(255, 255, 255, 0.04));
            color: var(--text-muted);
            font-weight: 600;
            text-align: left;
            position: sticky;
            top: 0;
            z-index: 1;
            border-bottom: 1px solid var(--border-color, rgba(255,255,255,0.1));
        }
        .events-table td {
            padding: 7px 10px;
            border-bottom: 1px solid var(--border-color, rgba(255, 255, 255, 0.04));
            color: var(--text-main);
        }
        .events-table tr:hover td {
            background: var(--bg-hover, rgba(255, 255, 255, 0.03));
        }
        .event-badge {
            display: inline-block;
            padding: 2px 7px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.3px;
        }
        .badge-div {
            background: rgba(56, 189, 248, 0.15);
            color: #38bdf8;
            border: 1px solid rgba(56, 189, 248, 0.3);
        }
        .badge-jcp {
            background: rgba(34, 197, 94, 0.15);
            color: #22c55e;
            border: 1px solid rgba(34, 197, 94, 0.3);
        }
        .badge-split {
            background: rgba(245, 158, 11, 0.15);
            color: #f59e0b;
            border: 1px solid rgba(245, 158, 11, 0.3);
        }
        .badge-inplit {
            background: rgba(239, 68, 68, 0.15);
            color: #ef4444;
            border: 1px solid rgba(239, 68, 68, 0.3);
        }
        .badge-bonus {
            background: rgba(20, 184, 166, 0.15);
            color: #14b8a6;
            border: 1px solid rgba(20, 184, 166, 0.3);
        }
        .badge-other {
            background: rgba(168, 85, 247, 0.15);
            color: #a855f7;
            border: 1px solid rgba(168, 85, 247, 0.3);
        }

        body.theme-light .btn-toggle-events {
            background: #f1f5f9;
            border-color: #cbd5e1;
            color: #0f172a;
        }
        body.theme-light .btn-toggle-events:hover {
            background: #e2e8f0;
            border-color: #0284c7;
            color: #0284c7;
        }
        body.theme-light .events-tab-btn.active {
            background: rgba(2, 132, 199, 0.12);
            border-color: rgba(2, 132, 199, 0.3);
            color: #0284c7;
        }
        body.theme-light .events-table th {
            background: #f1f5f9;
            color: #475569;
            border-bottom: 2px solid #cbd5e1;
        }
        body.theme-light .events-table td {
            color: #0f172a;
            border-bottom: 1px solid #e2e8f0;
        }
        body.theme-light .badge-div {
            background: rgba(2, 132, 199, 0.12);
            color: #0284c7;
            border-color: rgba(2, 132, 199, 0.25);
        }
        body.theme-light .badge-jcp {
            background: rgba(22, 163, 74, 0.12);
            color: #16a34a;
            border-color: rgba(22, 163, 74, 0.25);
        }
        body.theme-light .badge-split {
            background: rgba(217, 119, 6, 0.12);
            color: #d97706;
            border-color: rgba(217, 119, 6, 0.25);
        }
        body.theme-light .badge-inplit {
            background: rgba(220, 38, 38, 0.12);
            color: #dc2626;
            border-color: rgba(220, 38, 38, 0.25);
        }
        body.theme-light .badge-bonus {
            background: rgba(13, 148, 136, 0.12);
            color: #0d9488;
            border-color: rgba(13, 148, 136, 0.25);
        }


        /* =========================================================
           ESTILOS DO HEATMAP DE MERCADO (POR SETOR & FAIXAS DE P/L)
           ========================================================= */
        .app-tab-nav {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 20px;
            border-bottom: 1px solid var(--border);
            padding-bottom: 12px;
        }

        .app-tab-btn {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 9px 18px;
            font-size: 14px;
            font-weight: 600;
            color: var(--text-muted);
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--border);
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.25s ease;
            user-select: none;
        }

        .app-tab-btn:hover {
            color: var(--text-main);
            background: rgba(255, 255, 255, 0.07);
            border-color: rgba(255, 255, 255, 0.2);
        }

        .app-tab-btn.active {
            color: #ffffff;
            background: linear-gradient(135deg, rgba(14, 165, 233, 0.35), rgba(59, 130, 246, 0.35));
            border-color: #38bdf8;
            box-shadow: 0 0 15px rgba(56, 189, 248, 0.3);
        }

        body.theme-light .app-tab-btn {
            background: #ffffff;
            border-color: #e2e8f0;
            color: #64748b;
        }

        body.theme-light .app-tab-btn:hover {
            background: #f1f5f9;
            color: #0f172a;
        }

        body.theme-light .app-tab-btn.active {
            color: #0369a1;
            background: #e0f2fe;
            border-color: #38bdf8;
            box-shadow: 0 2px 8px rgba(14, 165, 233, 0.2);
        }

        /* Container da Aba Heatmap */
        #tabHeatmapContent {
            display: none;
            width: 100%;
            animation: fadeInTab 0.3s ease;
        }

        #tabDetailContent {
            display: block;
            width: 100%;
            animation: fadeInTab 0.3s ease;
        }

        @keyframes fadeInTab {
            from { opacity: 0; transform: translateY(6px); }
            to { opacity: 1; transform: translateY(0); }
        }

        /* Cabeçalho de Filtros do Heatmap */
        .heatmap-header-card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 18px 24px;
            margin-bottom: 22px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 16px;
        }

        .heatmap-filters {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 12px;
        }

        .heatmap-search-box {
            position: relative;
            min-width: 240px;
        }

        .heatmap-search-box input {
            width: 100%;
            padding: 8px 14px 8px 32px;
            background: rgba(0, 0, 0, 0.25);
            border: 1px solid var(--border);
            border-radius: 6px;
            color: var(--text-main);
            font-size: 13px;
            outline: none;
            transition: all 0.2s ease;
        }

        body.theme-light .heatmap-search-box input {
            background: #ffffff;
            border-color: #cbd5e1;
        }

        .heatmap-search-box input:focus {
            border-color: #38bdf8;
            box-shadow: 0 0 10px rgba(56, 189, 248, 0.3);
        }

        .heatmap-search-icon {
            position: absolute;
            left: 10px;
            top: 50%;
            transform: translateY(-50%);
            font-size: 13px;
            color: var(--text-muted);
            pointer-events: none;
        }

        /* Legenda das Cores */
        .heatmap-legend {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 10px;
            font-size: 12px;
        }

        .legend-item {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 5px 12px;
            border-radius: 6px;
            font-weight: 600;
            border: 1px solid transparent;
            cursor: pointer;
            transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
            user-select: none;
        }

        .legend-item:hover {
            transform: translateY(-2px);
            filter: brightness(1.2);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
        }

        .legend-item.active {
            outline: 2px solid #ffffff;
            outline-offset: 2px;
            transform: scale(1.04);
            box-shadow: 0 0 15px rgba(255, 255, 255, 0.4);
        }

        body.theme-light .legend-item.active {
            outline: 2px solid #0f172a;
            box-shadow: 0 0 12px rgba(15, 23, 42, 0.3);
        }

        .legend-item-all {
            background: rgba(255, 255, 255, 0.08);
            border-color: var(--border);
            color: var(--text-main);
        }
        body.theme-light .legend-item-all {
            background: #e2e8f0;
            color: #1e293b;
        }

        /* Cores das Faixas — Sugestão A: Obsidian Velvet / TradingView Pro */
        /* 0 - 8 Esmeralda Profundo (Excelente Desconto) */
        .color-pl-limao {
            background: linear-gradient(160deg, rgba(16, 185, 129, 0.14), rgba(5, 150, 105, 0.08));
            border-color: rgba(16, 185, 129, 0.32) !important;
            color: #34d399 !important;
        }
        body.theme-light .color-pl-limao {
            background: linear-gradient(135deg, rgba(0, 200, 83, 0.15), rgba(16, 185, 129, 0.22));
            border-color: #00c853 !important;
            color: #008738 !important;
        }

        /* 8 - 15 Teal / Verde-Água Suave (Atrativo) */
        .color-pl-verde {
            background: linear-gradient(160deg, rgba(20, 184, 166, 0.12), rgba(13, 148, 136, 0.06));
            border-color: rgba(20, 184, 166, 0.28) !important;
            color: #2dd4bf !important;
        }
        body.theme-light .color-pl-verde {
            background: linear-gradient(135deg, rgba(22, 163, 74, 0.12), rgba(21, 128, 61, 0.18));
            border-color: #16a34a !important;
            color: #15803d !important;
        }

        /* 15 - 25 Azul-Ciano Calmo / Neutro Intermediário */
        .color-pl-claro {
            background: linear-gradient(160deg, rgba(56, 189, 248, 0.11), rgba(14, 165, 233, 0.05));
            border-color: rgba(56, 189, 248, 0.26) !important;
            color: #38bdf8 !important;
        }
        body.theme-light .color-pl-claro {
            background: linear-gradient(135deg, rgba(14, 165, 233, 0.10), rgba(2, 132, 199, 0.16));
            border-color: #0284c7 !important;
            color: #0369a1 !important;
        }

        /* 25 - 50 Âmbar Dourado Suave (Esticado) */
        .color-pl-vm-claro {
            background: linear-gradient(160deg, rgba(245, 158, 11, 0.12), rgba(217, 119, 6, 0.06));
            border-color: rgba(245, 158, 11, 0.28) !important;
            color: #fbbf24 !important;
        }
        body.theme-light .color-pl-vm-claro {
            background: linear-gradient(135deg, rgba(234, 88, 12, 0.12), rgba(220, 38, 38, 0.16));
            border-color: #ea580c !important;
            color: #c2410c !important;
        }

        /* > 50 ou Prejuízo Rosa-Rubi Suave / Alerta */
        .color-pl-vm-forte {
            background: linear-gradient(160deg, rgba(244, 63, 94, 0.13), rgba(190, 18, 60, 0.07));
            border-color: rgba(244, 63, 94, 0.30) !important;
            color: #fb7185 !important;
        }
        body.theme-light .color-pl-vm-forte {
            background: linear-gradient(135deg, rgba(220, 38, 38, 0.14), rgba(185, 28, 28, 0.22));
            border-color: #dc2626 !important;
            color: #b91c1c !important;
        }

        /* Sem dados de P/L */
        .color-pl-nd {
            background: rgba(39, 39, 42, 0.45);
            border-color: rgba(82, 82, 91, 0.35) !important;
            color: #94a3b8 !important;
        }
        body.theme-light .color-pl-nd {
            background: rgba(148, 163, 184, 0.12);
            border-color: rgba(148, 163, 184, 0.4) !important;
            color: #64748b !important;
        }

        /* Grid por Setores */
        .heatmap-sectors-container {
            display: flex;
            flex-direction: column;
            gap: 22px;
            width: 100%;
        }

        .sector-group {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 18px 20px 22px 20px;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.15);
        }

        .sector-title {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 14px;
            padding-bottom: 10px;
            border-bottom: 1px solid var(--border);
        }

        .sector-title-text {
            font-size: 15px;
            font-weight: 700;
            color: var(--text-main);
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .sector-count-badge {
            font-size: 11px;
            font-weight: 600;
            padding: 2px 8px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.08);
            color: var(--text-muted);
        }

        body.theme-light .sector-count-badge {
            background: #e2e8f0;
            color: #475569;
        }

        /* Grade de Cards das Ações */
        .sector-cards-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(138px, 1fr));
            gap: 10px;
        }

        .heatmap-stock-tile {
            position: relative;
            padding: 10px 10px 8px 10px;
            border-radius: 8px;
            border: 1px solid;
            cursor: pointer;
            transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            min-height: 82px;
            text-align: left;
            user-select: none;
            overflow: hidden;
        }

        .heatmap-stock-tile:hover {
            transform: translateY(-3px) scale(1.02);
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
            z-index: 10;
        }

        body.theme-light .heatmap-stock-tile:hover {
            box-shadow: 0 8px 18px rgba(0, 0, 0, 0.12);
        }

        .tile-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 4px;
        }

        .tile-ticker {
            font-size: 13px;
            font-weight: 700;
            letter-spacing: 0.02em;
            color: #f8fafc;
        }

        body.theme-light .tile-ticker {
            color: #0f172a;
        }

        .tile-price {
            font-size: 11px;
            font-weight: 600;
            color: #cbd5e1;
        }

        body.theme-light .tile-price {
            color: #334155;
        }

        .tile-name {
            font-size: 10px;
            color: #94a3b8;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            margin-bottom: 6px;
        }

        body.theme-light .tile-name {
            color: #475569;
            font-weight: 500;
        }

        .tile-bottom {
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            margin-top: auto;
            padding-top: 5px;
            border-top: 1px solid rgba(255, 255, 255, 0.06);
        }

        body.theme-light .tile-bottom {
            border-top: 1px solid rgba(0, 0, 0, 0.06);
        }

        .tile-pl-val {
            font-size: 14px;
            font-weight: 800;
        }

        .tile-pl-tag {
            font-size: 10.5px;
            font-weight: 700;
            letter-spacing: 0.2px;
            display: inline-flex;
            align-items: center;
            gap: 2px;
            padding: 2px 7px;
            border-radius: 999px;
            background: rgba(9, 9, 11, 0.45);
            border: 1px solid rgba(255, 255, 255, 0.05);
        }

        body.theme-light .tile-pl-tag {
            background: rgba(0, 0, 0, 0.05);
            border-color: rgba(0, 0, 0, 0.06);
        }

        .diff-tag-discount {
            color: #6ee7b7;
        }
        body.theme-light .diff-tag-discount {
            color: #15803d;
        }

        .diff-tag-premium {
            color: #fda4af;
        }
        body.theme-light .diff-tag-premium {
            color: #b91c1c;
        }

        .diff-tag-neutral {
            color: var(--text-muted);
        }

        /* Tooltip rápido ao pairar */
        .heatmap-stock-tile .tile-view-hint {
            position: absolute;
            right: 6px;
            top: 6px;
            font-size: 10px;
            opacity: 0;
            transition: opacity 0.2s ease;
        }

        .heatmap-stock-tile:hover .tile-view-hint {
            opacity: 0.9;
        }
    
</style>

<style id="glass-pro-design-system">
/* =====================================================================
   GLASS PRO DESIGN SYSTEM + RESPONSIVIDADE & CORREÇÃO DE OVERFLOW
   ===================================================================== */
:root {
    --bg: #09090b;                              /* zinc-950 */
    --card-bg: rgba(24, 24, 27, 0.55);          /* zinc-900/55 */
    --border: #27272a;                          /* zinc-800 */
    --border-strong: #3f3f46;                   /* zinc-700 */
    --text-main: #fafafa;                       /* zinc-50 */
    --text-muted: #a1a1aa;                      /* zinc-400 */
    --text-faint: #71717a;                      /* zinc-500 */
    --grid-color: rgba(255, 255, 255, 0.05);
    --slider-bg: rgba(24, 24, 27, 0.8);
    --slider-track: #27272a;
    --accent: #38bdf8;
    --accent-blue: #38bdf8;
    --accent-green: #34d399;
    --accent-orange: #fb923c;
    --accent-red: #fb7185;
    --accent-yellow: #fbbf24;
    --mean-line: #71717a;
    --radius: 14px;
    --glass-bg: rgba(24, 24, 27, 0.8);          /* bg-zinc-900/80 */
    --glass-border: #27272a;                    /* border-zinc-800 */
    --glass-blur: blur(12px);                   /* backdrop-blur-md */
    --surface-blur: blur(10px) saturate(140%);
    --surface-highlight: inset 0 1px 0 0 rgba(255, 255, 255, 0.04);
    --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.35);
    --shadow-lg: 0 24px 60px -16px rgba(0, 0, 0, 0.75);
    --hover-bg: rgba(255, 255, 255, 0.05);
    --inset-bg: rgba(9, 9, 11, 0.45);
    --font-sans: 'Inter', ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}

body.theme-light {
    --bg: #f4f4f5;                              /* zinc-100 */
    --card-bg: rgba(255, 255, 255, 0.72);
    --border: #e4e4e7;                          /* zinc-200 */
    --border-strong: #d4d4d8;                   /* zinc-300 */
    --text-main: #09090b;
    --text-muted: #52525b;                      /* zinc-600 */
    --text-faint: #71717a;
    --grid-color: rgba(9, 9, 11, 0.06);
    --accent: #0284c7;
    --mean-line: #71717a;
    --glass-bg: rgba(255, 255, 255, 0.82);
    --glass-border: #e4e4e7;
    --surface-highlight: inset 0 1px 0 0 rgba(255, 255, 255, 0.9);
    --shadow-sm: 0 1px 2px rgba(9, 9, 11, 0.06);
    --shadow-lg: 0 24px 60px -16px rgba(9, 9, 11, 0.22);
    --hover-bg: rgba(9, 9, 11, 0.04);
    --inset-bg: rgba(244, 244, 245, 0.75);
}

/* ---------- Base, Tipografia e Prevenção de Quebra Horizontal ---------- */
* { font-family: var(--font-sans); box-sizing: border-box; }
html, body {
    background: var(--bg);
    overflow-x: clip;
    max-width: 100vw;
}
body {
    background-color: var(--bg);
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    font-feature-settings: 'cv02', 'cv03', 'cv04', 'cv11';
    text-rendering: optimizeLegibility;
    position: relative;
    isolation: isolate;
}
::selection { background: rgba(56, 189, 248, 0.28); color: inherit; }
* { scrollbar-width: thin; scrollbar-color: #3f3f46 transparent; }
body.theme-light * { scrollbar-color: #d4d4d8 transparent; }
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #3f3f46; border-radius: 999px; border: 3px solid transparent; background-clip: content-box; }
body.theme-light ::-webkit-scrollbar-thumb { background: #d4d4d8; border: 3px solid transparent; background-clip: content-box; }
button:focus-visible, input:focus-visible, select:focus-visible { outline: 2px solid rgba(56, 189, 248, 0.55); outline-offset: 2px; }

/* IMPORTANTE: Desativa a transition de max-width no .container para que o Chart.js
   não leia larguras intermediárias de animação quando troca de Expandido -> Conforto/Compacto */
.container {
    transition: none !important;
    width: 100%;
    max-width: 1440px;
}
body.mode-compact .container {
    max-width: 1180px;
}
body.mode-expanded .container {
    max-width: 100%;
    padding: 0 12px;
}

/* Garante que filhos de Grid/Flex encolham em vez de estourar a página para a direita */
.charts-container > *,
.cards-grid > *,
.chart-box,
.card,
.chart-canvas-wrapper {
    min-width: 0 !important;
    max-width: 100%;
}
.charts-container {
    grid-template-columns: minmax(0, 1fr);
}
@media (min-width: 1024px) {
    .charts-container {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}
@media (min-width: 1560px) {
    body.mode-expanded .charts-container {
        grid-template-columns: repeat(3, minmax(0, 1fr));
    }
}
.cards-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
}
@media (min-width: 768px) {
    .cards-grid {
        grid-template-columns: repeat(3, minmax(0, 1fr));
    }
}
@media (min-width: 1024px) {
    .cards-grid {
        grid-template-columns: repeat(5, minmax(0, 1fr));
    }
}
.chart-canvas-wrapper {
    flex: 1 1 0% !important;
    min-height: 170px;
    height: auto !important;
    overflow: hidden;
}
.chart-canvas-wrapper canvas {
    max-width: 100% !important;
}

/* Ambiente: brilhos suaves + grade técnica esmaecida */
body::before {
    content: "";
    position: fixed;
    inset: 0;
    z-index: -1;
    pointer-events: none;
    background:
        radial-gradient(60rem 38rem at 8% -12%, rgba(56, 189, 248, 0.11), transparent 60%),
        radial-gradient(52rem 34rem at 96% -4%, rgba(139, 92, 246, 0.09), transparent 60%),
        radial-gradient(48rem 36rem at 50% 112%, rgba(16, 185, 129, 0.06), transparent 60%);
}
body::after {
    content: "";
    position: fixed;
    inset: 0;
    z-index: -1;
    pointer-events: none;
    background-image:
        linear-gradient(rgba(255, 255, 255, 0.028) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.028) 1px, transparent 1px);
    background-size: 44px 44px;
    -webkit-mask-image: radial-gradient(ellipse 80% 60% at 50% 0%, #000 35%, transparent 80%);
    mask-image: radial-gradient(ellipse 80% 60% at 50% 0%, #000 35%, transparent 80%);
}
body.theme-light::before {
    background:
        radial-gradient(60rem 38rem at 8% -12%, rgba(56, 189, 248, 0.16), transparent 60%),
        radial-gradient(52rem 34rem at 96% -4%, rgba(139, 92, 246, 0.10), transparent 60%),
        radial-gradient(48rem 36rem at 50% 112%, rgba(16, 185, 129, 0.08), transparent 60%);
}
body.theme-light::after {
    background-image:
        linear-gradient(rgba(9, 9, 11, 0.045) 1px, transparent 1px),
        linear-gradient(90deg, rgba(9, 9, 11, 0.045) 1px, transparent 1px);
}

@keyframes glassPopIn {
    from { opacity: 0; transform: translateY(-4px) scale(0.985); }
    to   { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes glassModalIn {
    from { opacity: 0; transform: scale(0.97); }
    to   { opacity: 1; transform: scale(1); }
}
@keyframes glassFadeIn {
    from { opacity: 0; }
    to   { opacity: 1; }
}

/* ---------- Barra de navegação superior (menu flutuante em vidro) ---------- */
.app-tab-nav {
    position: sticky;
    top: 10px;
    z-index: 900;
    gap: 4px;
    padding: 5px;
    margin-bottom: 20px;
    flex-wrap: wrap;
    background: var(--glass-bg);
    -webkit-backdrop-filter: var(--glass-blur) saturate(150%);
    backdrop-filter: var(--glass-blur) saturate(150%);
    border: 1px solid var(--glass-border);
    border-radius: 14px;
    box-shadow: 0 10px 30px -14px rgba(0, 0, 0, 0.65), var(--surface-highlight);
}
body.theme-light .app-tab-nav { box-shadow: 0 10px 30px -14px rgba(9, 9, 11, 0.18), var(--surface-highlight); }
.app-tab-theme-toggle {
    margin-left: auto;
    display: flex;
    align-items: center;
}
.brand {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 2px 6px 2px 3px;
    user-select: none;
}
.brand-mark {
    width: 28px;
    height: 28px;
    border-radius: 8px;
    display: inline-grid;
    place-items: center;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #ffffff;
    background: linear-gradient(135deg, #0ea5e9 0%, #6366f1 60%, #8b5cf6 100%);
    box-shadow: 0 4px 14px -4px rgba(99, 102, 241, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.25);
}
.brand-text { display: flex; flex-direction: column; line-height: 1.1; }
.brand-text strong { font-size: 13px; font-weight: 700; letter-spacing: -0.01em; color: var(--text-main); }
.brand-text small { font-size: 10px; font-weight: 500; color: var(--text-faint); letter-spacing: 0.04em; }
.app-tab-divider { width: 1px; height: 22px; background: var(--border); margin: 0 2px; }
.app-tab-btn {
    padding: 7px 10px;
    font-size: 12.5px;
    font-weight: 500;
    color: var(--text-muted);
    background: transparent;
    border: 1px solid transparent;
    border-radius: 10px;
    white-space: nowrap;
    transition: color 0.15s ease, background 0.15s ease, border-color 0.15s ease;
}
.app-tab-btn:hover { color: var(--text-main); background: var(--hover-bg); border-color: transparent; }
.app-tab-btn.active {
    color: #fafafa;
    background: #27272a;
    border-color: #3f3f46;
    box-shadow: var(--shadow-sm), inset 0 1px 0 rgba(255, 255, 255, 0.06);
}
body.theme-light .app-tab-btn { background: transparent; border-color: transparent; color: #52525b; }
body.theme-light .app-tab-btn:hover { background: rgba(9, 9, 11, 0.04); color: #09090b; }
body.theme-light .app-tab-btn.active {
    color: #09090b;
    background: #ffffff;
    border-color: #e4e4e7;
    box-shadow: 0 1px 3px rgba(9, 9, 11, 0.08);
}
.app-tab-btn .sector-count-badge {
    font-size: 10px;
    font-weight: 600;
    padding: 1px 6px;
    border: 1px solid var(--border);
    background: rgba(255, 255, 255, 0.04);
    font-variant-numeric: tabular-nums;
}

/* ---------- Header ---------- */
.header { border-bottom: 1px solid var(--border); padding-bottom: 18px; margin-bottom: 20px; }
.title-area h1 { font-weight: 700; letter-spacing: -0.025em; }
.badge {
    font-size: 10.5px;
    font-weight: 600;
    letter-spacing: 0.06em;
    padding: 3px 9px;
    border-radius: 999px;
    color: #7dd3fc;
    background: rgba(56, 189, 248, 0.1);
    border: 1px solid rgba(56, 189, 248, 0.25);
}
body.theme-light .badge { color: #0369a1; background: rgba(2, 132, 199, 0.08); border-color: rgba(2, 132, 199, 0.25); }
.title-area p { color: var(--text-muted); }
@media (min-width: 992px) {
    .header { gap: 24px; }
    .title-area { flex: 0 0 auto; }
    .controls { flex: 1 1 0; min-width: 0; }
}
.earnings-badge { flex-wrap: wrap; row-gap: 4px; }
.earnings-badge strong { font-variant-numeric: tabular-nums; }
.timing-badge { border-radius: 999px; font-size: 10.5px; padding: 2px 8px; }

/* Badge P/L IBOV */
.ibov-pe-badge,
body.theme-light .ibov-pe-badge {
    background: var(--card-bg);
    -webkit-backdrop-filter: var(--surface-blur);
    backdrop-filter: var(--surface-blur);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 7px 14px;
    box-shadow: var(--surface-highlight), var(--shadow-sm);
}
.ibov-pe-badge .tag { font-size: 11px; font-weight: 600; letter-spacing: 0.06em; color: var(--text-muted); }
.ibov-pe-badge .val { font-size: 17px; font-weight: 700; letter-spacing: -0.02em; color: var(--accent); font-variant-numeric: tabular-nums; }
.ibov-pe-badge .desc { font-size: 11px; font-weight: 500; color: var(--text-faint); }
body.theme-light .ibov-pe-badge .tag { color: #52525b; }
body.theme-light .ibov-pe-badge .val { color: #0284c7; }

/* ---------- Inputs / Combobox / Select ---------- */
select,
.combobox-input,
.heatmap-search-box input,
#heatmapSectorFilter {
    background: var(--card-bg) !important;
    color: var(--text-main) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    font-weight: 500;
    -webkit-backdrop-filter: var(--surface-blur);
    backdrop-filter: var(--surface-blur);
    box-shadow: var(--surface-highlight);
    transition: border-color 0.15s ease, box-shadow 0.15s ease, background 0.15s ease;
}
select:hover, .combobox-input:hover, .heatmap-search-box input:hover { border-color: var(--border-strong) !important; }
select:focus,
.combobox-input:focus,
.heatmap-search-box input:focus,
body.theme-light .combobox-input:focus {
    border-color: rgba(56, 189, 248, 0.6) !important;
    box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.15) !important;
    outline: none;
}
.combobox-input::placeholder, .heatmap-search-box input::placeholder { color: var(--text-faint); }
select option { background: #18181b; color: #fafafa; }
body.theme-light select option { background: #ffffff; color: #09090b; }

/* Popover do combobox — Glass (bg-zinc-900/80 backdrop-blur-md border-zinc-800) */
.combobox-dropdown,
body.theme-light .combobox-dropdown {
    top: calc(100% + 6px);
    padding: 4px;
    background: var(--glass-bg) !important;
    -webkit-backdrop-filter: var(--glass-blur) saturate(150%);
    backdrop-filter: var(--glass-blur) saturate(150%);
    border: 1px solid var(--glass-border) !important;
    border-radius: 12px;
    box-shadow: var(--shadow-lg), var(--surface-highlight) !important;
    animation: glassPopIn 0.16s cubic-bezier(0.16, 1, 0.3, 1);
    transform-origin: top center;
}
.combobox-item {
    border-bottom: none;
    border-radius: 8px;
    padding: 8px 10px;
    transition: background 0.12s ease, color 0.12s ease;
}
.combobox-item:hover, .combobox-item.active { background: rgba(255, 255, 255, 0.06); color: #fafafa; }
body.theme-light .combobox-item:hover, body.theme-light .combobox-item.active { background: rgba(9, 9, 11, 0.05); color: #09090b; }
.combobox-item-ticker { font-weight: 600; letter-spacing: 0.01em; }
.combobox-item-name { color: var(--text-faint); }
.combobox-arrow { color: var(--text-faint); font-size: 9px; }

/* ---------- Segmented controls (Tema / Layout / Período) ---------- */
.period-selector,
body.theme-light .period-selector {
    background: var(--card-bg) !important;
    -webkit-backdrop-filter: var(--surface-blur);
    backdrop-filter: var(--surface-blur);
    border: 1px solid var(--border) !important;
    border-radius: 10px;
    padding: 3px !important;
    gap: 2px;
    box-shadow: var(--surface-highlight);
}
.period-btn {
    color: var(--text-muted);
    font-weight: 500;
    border-radius: 7px;
    transition: color 0.15s ease, background 0.15s ease, box-shadow 0.15s ease;
}
.period-btn:hover { color: var(--text-main); background: var(--hover-bg); }
.period-btn.active {
    background: #27272a;
    color: #fafafa;
    font-weight: 600;
    box-shadow: var(--shadow-sm), inset 0 1px 0 rgba(255, 255, 255, 0.07);
}
body.theme-light .period-btn { color: #52525b; }
body.theme-light .period-btn.active {
    background: #ffffff;
    color: #09090b;
    box-shadow: 0 1px 3px rgba(9, 9, 11, 0.1), 0 0 0 1px rgba(9, 9, 11, 0.04);
}

/* ---------- Superfícies de vidro (KPI cards, gráficos, heatmap) ---------- */
.card,
.chart-box,
.heatmap-header-card,
.sector-group {
    background: var(--card-bg);
    -webkit-backdrop-filter: var(--surface-blur);
    backdrop-filter: var(--surface-blur);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--surface-highlight), var(--shadow-sm);
}
body.theme-light .card,
body.theme-light .chart-box,
body.theme-light .sector-group,
body.theme-light .heatmap-header-card {
    box-shadow: var(--surface-highlight), 0 1px 3px rgba(9, 9, 11, 0.05), 0 8px 24px -12px rgba(9, 9, 11, 0.08);
}
.chart-box {
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.chart-box:hover, .sector-group:hover { border-color: var(--border-strong); }

/* KPI cards */
.cards-grid { gap: 14px; margin-bottom: 22px; }
.card { padding: 16px 18px; gap: 6px; transition: border-color 0.2s ease, transform 0.2s ease; }
.card:hover { border-color: var(--border-strong); transform: translateY(-1px); }
.card.card-blue   { --card-accent: var(--accent-blue); }
.card.card-green  { --card-accent: var(--accent-green); }
.card.card-orange { --card-accent: var(--accent-orange); }
.card.card-yellow { --card-accent: var(--accent-yellow); }
.card.card-red    { --card-accent: var(--accent-red); }
.card.card-blue::before,
.card.card-green::before,
.card.card-orange::before,
.card.card-yellow::before,
.card.card-red::before {
    top: 0;
    left: 14px;
    right: 14px;
    width: auto;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--card-accent), transparent);
    opacity: 0.9;
}
.card::after {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    background: radial-gradient(120% 90% at 0% 0%, color-mix(in srgb, var(--card-accent, #38bdf8) 9%, transparent), transparent 60%);
}
.card-label {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.06em;
    color: var(--text-muted);
}
.card-label::before {
    content: "";
    width: 6px;
    height: 6px;
    border-radius: 999px;
    background: var(--card-accent, var(--accent));
    box-shadow: 0 0 10px var(--card-accent, var(--accent));
    flex-shrink: 0;
}
.card-value {
    font-size: 24px;
    font-weight: 650;
    letter-spacing: -0.025em;
    font-variant-numeric: tabular-nums;
    line-height: 1.2;
}
.card-sub { font-size: 11.5px; color: var(--text-faint); font-variant-numeric: tabular-nums; }

/* Cartões de gráfico + Altura especial para o Card de Preço que contém o Slider Temporal */
.chart-box { padding: 16px 18px; }
.chart-box:has(.time-slider-wrapper) {
    height: 440px;
}
@media (min-width: 768px) {
    .chart-box:has(.time-slider-wrapper) {
        height: 430px;
    }
}
body.mode-compact .chart-box:has(.time-slider-wrapper) {
    height: 405px;
}
body.mode-expanded .chart-box:has(.time-slider-wrapper) {
    height: 440px;
}
.charts-container { gap: 18px; }
.chart-header { margin-bottom: 10px; flex-wrap: wrap; }
.chart-title { font-size: 14px; font-weight: 600; letter-spacing: -0.01em; color: var(--text-main); }
.chart-mean,
body.theme-light .chart-mean {
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 500;
    padding: 3px 10px;
    border-radius: 999px;
    color: var(--text-muted);
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid var(--border);
    font-variant-numeric: tabular-nums;
}
body.theme-light .chart-mean { background: rgba(9, 9, 11, 0.03); color: #3f3f46; }
.btn-fullscreen,
body.theme-light .btn-fullscreen {
    min-width: 28px;
    height: 28px;
    justify-content: center;
    border-radius: 8px;
    border: 1px solid var(--border);
    color: var(--text-muted);
    background: transparent;
    transition: all 0.15s ease;
}
.btn-fullscreen:hover { color: var(--text-main); background: var(--hover-bg); border-color: var(--border-strong); }
body.theme-light .btn-fullscreen:hover { background: rgba(9, 9, 11, 0.05); color: #09090b; border-color: #d4d4d8; }

/* Sliders e Time Slider Wrapper (responsivo dentro do card) */
.chart-slider-box,
body.theme-light .chart-slider-box {
    background: var(--inset-bg);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 5px 10px;
    color: var(--text-faint);
    flex-shrink: 0;
}
.slider-track,
#containerTime .slider-track { background: #27272a !important; }
body.theme-light .slider-track,
body.theme-light #containerTime .slider-track { background: #e4e4e7 !important; }
.slider-range-fill { background: linear-gradient(90deg, #0ea5e9, #38bdf8); }
#fillTime { background: linear-gradient(90deg, #0ea5e9, #818cf8) !important; }
.dual-slider-container input[type="range"]::-webkit-slider-thumb,
#sliderTimeStart::-webkit-slider-thumb,
#sliderTimeEnd::-webkit-slider-thumb {
    background: #fafafa;
    border: 2px solid #0ea5e9;
    box-shadow: 0 0 0 4px rgba(14, 165, 233, 0.15), 0 2px 6px rgba(0, 0, 0, 0.5);
}
.dual-slider-container input[type="range"]::-moz-range-thumb,
#sliderTimeStart::-moz-range-thumb,
#sliderTimeEnd::-moz-range-thumb {
    background: #fafafa;
    border: 2px solid #0ea5e9;
    box-shadow: 0 0 0 4px rgba(14, 165, 233, 0.15), 0 2px 6px rgba(0, 0, 0, 0.5);
}
span[id^="sliderVal"] { font-family: var(--font-mono); font-size: 11px; font-variant-numeric: tabular-nums; }
.chart-slider-box .btn-reset-slider,
body.theme-light .btn-reset-slider {
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text-muted);
    border-radius: 7px;
    padding: 3px 9px;
    font-size: 10.5px;
    font-weight: 500;
}
.chart-slider-box .btn-reset-slider:hover { color: var(--text-main); border-color: var(--border-strong); background: var(--hover-bg); }
.time-slider-wrapper,
body.theme-light .time-slider-wrapper {
    background: var(--inset-bg) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    padding: 8px 12px !important;
    margin-top: 8px !important;
    flex-shrink: 0;
    width: 100%;
    overflow: hidden;
}
.time-slider-wrapper > div:first-child {
    flex-wrap: wrap;
    gap: 4px 8px;
}
.time-slider-wrapper > div:last-child {
    flex-wrap: wrap;
    gap: 2px 6px;
}
#timeSliderLabel {
    font-family: var(--font-mono) !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    color: var(--accent) !important;
    max-width: 100%;
    overflow-wrap: anywhere;
}

/* Tabela de precificação */
.val-table { font-size: 13px; font-variant-numeric: tabular-nums; }
.val-table th,
body.theme-light .val-table th {
    font-size: 10.5px;
    font-weight: 600;
    letter-spacing: 0.07em;
    color: var(--text-faint);
    border-bottom: 1px solid var(--border);
    padding: 9px 10px;
}
.val-table td { padding: 10px; border-bottom: 1px solid rgba(255, 255, 255, 0.04); }
body.theme-light .val-table td { border-bottom: 1px solid rgba(9, 9, 11, 0.06); }
.val-table tbody tr { transition: background 0.12s ease; }
.val-table tbody tr:hover td { background: var(--hover-bg); }
.val-tag { border-radius: 999px; padding: 3px 10px; font-size: 11px; font-weight: 500; letter-spacing: 0.01em; }

/* Modal de tela cheia — Glass + backdrop escurecido */
.chart-box.fullscreen-card {
    top: 16px !important;
    left: 16px !important;
    right: 16px !important;
    bottom: 16px !important;
    background: var(--glass-bg) !important;
    -webkit-backdrop-filter: var(--glass-blur) saturate(150%);
    backdrop-filter: var(--glass-blur) saturate(150%);
    border: 1px solid var(--glass-border) !important;
    border-radius: 18px;
    box-shadow: var(--shadow-lg), var(--surface-highlight) !important;
    animation: glassModalIn 0.22s cubic-bezier(0.16, 1, 0.3, 1);
}
body:has(.chart-box.fullscreen-card) { overflow: hidden; }
body:has(.chart-box.fullscreen-card) .charts-container::before {
    content: "";
    position: fixed;
    inset: 0;
    z-index: 9998;
    background: rgba(9, 9, 11, 0.55);
    -webkit-backdrop-filter: blur(6px);
    backdrop-filter: blur(6px);
    animation: glassFadeIn 0.2s ease;
}
body.theme-light:has(.chart-box.fullscreen-card) .charts-container::before { background: rgba(244, 244, 245, 0.55); }

/* Eventos societários (gaveta) */
.btn-toggle-events,
body.theme-light .btn-toggle-events {
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text-main);
    border-radius: 9px;
    font-weight: 500;
}
.btn-toggle-events:hover,
body.theme-light .btn-toggle-events:hover { background: var(--hover-bg); border-color: var(--border-strong); color: var(--text-main); }
.events-tab-btn { border-radius: 8px; font-weight: 500; }
.events-tab-btn.active,
body.theme-light .events-tab-btn.active { background: var(--hover-bg); border-color: var(--border); color: var(--text-main); }
.events-table { font-variant-numeric: tabular-nums; }
.events-table th,
body.theme-light .events-table th {
    background: var(--glass-bg);
    -webkit-backdrop-filter: var(--glass-blur);
    backdrop-filter: var(--glass-blur);
    color: var(--text-faint);
    font-size: 10.5px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    border-bottom: 1px solid var(--border);
}
.events-table td,
body.theme-light .events-table td { border-bottom: 1px solid var(--border); }
.event-badge { border-radius: 999px; font-weight: 600; padding: 2px 8px; }

/* Heatmap */
.heatmap-header-card { padding: 20px 24px; }
.sector-group { padding: 18px 20px 20px; }
.sector-title { border-bottom: 1px solid var(--border); }
.sector-title-text { font-size: 14px; font-weight: 600; letter-spacing: -0.01em; }
.sector-count-badge,
body.theme-light .sector-count-badge {
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text-muted);
    font-variant-numeric: tabular-nums;
}
.heatmap-stock-tile { border-radius: 10px; }
.heatmap-stock-tile:hover { transform: translateY(-2px); box-shadow: 0 12px 28px -10px rgba(0, 0, 0, 0.6); }
.tile-ticker { font-weight: 700; letter-spacing: 0.02em; }
.tile-price, .tile-pl-val { font-variant-numeric: tabular-nums; }
.tile-pl-tag { border-radius: 999px; }
.legend-item { border-radius: 999px; font-weight: 500; padding: 5px 12px; }
.legend-item-all { background: transparent; border-color: var(--border); }
body.theme-light .legend-item-all { background: #ffffff; color: #18181b; }
.legend-item.active { outline: 1.5px solid rgba(250, 250, 250, 0.75); box-shadow: none; transform: none; }
body.theme-light .legend-item.active { outline: 1.5px solid #18181b; box-shadow: none; }

/* Rodapé em pílula de vidro */
footer {
    width: fit-content;
    max-width: 100%;
    margin-left: auto !important;
    margin-right: auto !important;
    padding: 8px 16px;
    border-radius: 999px;
    background: var(--card-bg);
    -webkit-backdrop-filter: var(--surface-blur);
    backdrop-filter: var(--surface-blur);
    border: 1px solid var(--border);
    box-shadow: var(--surface-highlight);
}
footer strong { font-variant-numeric: tabular-nums; }

/* =====================================================================
   RESPONSIVIDADE MOBILE (< 640px)
   ===================================================================== */
@media (max-width: 640px) {
    body { padding: 8px 6px; }
    .container { padding: 0 2px; }
    .brand { display: none; }
    .app-tab-divider { display: none; }
    .app-tab-nav {
        top: 6px;
        padding: 4px 6px;
        gap: 6px;
        margin-bottom: 12px;
        flex-wrap: nowrap !important;
        overflow-x: auto;
        overflow-y: hidden;
        -webkit-overflow-scrolling: touch;
        scrollbar-width: thin;
    }
    .app-tab-nav::-webkit-scrollbar {
        height: 4px;
    }
    .app-tab-nav::-webkit-scrollbar-track {
        background: transparent;
    }
    .app-tab-nav::-webkit-scrollbar-thumb {
        background: rgba(148, 163, 184, 0.35);
        border-radius: 999px;
    }
    .app-tab-btn {
        flex: 0 0 auto;
        justify-content: center;
        padding: 6px 10px;
        font-size: 12px;
        gap: 5px;
        white-space: nowrap;
    }
    .app-tab-btn .sector-count-badge {
        font-size: 9.5px;
        padding: 1px 5px;
    }
    .app-tab-theme-toggle {
        margin-left: auto;
        flex-shrink: 0;
    }
    .app-tab-theme-toggle .period-btn {
        padding: 5px 8px !important;
        font-size: 13px !important;
    }
    .header { gap: 10px; padding-bottom: 12px; margin-bottom: 12px; }
    .title-area h1 { font-size: 16.5px; }
    .earnings-badge { font-size: 11px; }
    .controls {
        display: flex;
        flex-direction: column;
        gap: 8px;
        width: 100%;
    }
    .controls > .control-group:nth-child(2) label { display: none; }
    .custom-combobox-wrapper {
        min-width: 0 !important;
        width: 100% !important;
    }
    .ibov-pe-badge {
        width: 100%;
        justify-content: flex-start;
        padding: 7px 10px;
        gap: 6px;
    }
    .ibov-pe-badge .val { font-size: 15px; }
    /* Em mobile, oculta o seletor de modo de tela (Compacto/Conforto/Expandido) pois a tela já é 1 coluna */
    .control-group:has(#btnLayoutCompact) {
        display: none;
    }
    .cards-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 8px;
        margin-bottom: 14px;
    }
    .card { padding: 12px; }
    .card-value { font-size: 18px; }
    .card-label { font-size: 10px; }
    .card-sub { font-size: 10.5px; }
    /* Faz o 5º card (ROE) ocupar as 2 colunas em mobile para ficar simétrico */
    #kpiCardROE { grid-column: span 2; }
    .chart-box {
        padding: 12px;
        height: 330px;
    }
    .chart-box:has(.time-slider-wrapper) {
        height: 410px;
    }
    .chart-title { font-size: 13px; }
    .chart-mean { font-size: 10px; padding: 2px 7px; }
    .chart-slider-box {
        padding: 4px 8px;
        gap: 6px;
    }
    span[id^="sliderVal"] {
        min-width: 68px !important;
        font-size: 10px !important;
    }
    .time-slider-wrapper {
        padding: 7px 10px !important;
    }
    .time-slider-wrapper > div:first-child {
        font-size: 11px !important;
    }
    /* No celular, esconde o subtítulo longo "(Sincroniza todos os gráficos)" e a dica do meio */
    .time-slider-wrapper > div:last-child > span:nth-child(2) {
        display: none;
    }
    .val-table th, .val-table td {
        padding: 6px 4px;
        font-size: 11px;
    }
    .val-tag {
        font-size: 9.5px;
        padding: 2px 6px;
        white-space: normal;
        line-height: 1.25;
    }
    .heatmap-header-card { padding: 14px; }
    .heatmap-search-box { min-width: 0; width: 100%; }
    .sector-group { padding: 14px; }
    .sector-cards-grid {
        grid-template-columns: repeat(auto-fill, minmax(115px, 1fr));
        gap: 8px;
    }
    footer {
        border-radius: 14px;
        padding: 8px 12px;
        font-size: 11px;
    }
}
/* =====================================================================
   ABA 3: EVENTOS SOCIETÁRIOS B3 (SPLITS, INPLITS, BONIFICAÇÃO, CIS RED CAP)
   ===================================================================== */
#tabEventsContent {
    display: none;
    width: 100%;
    animation: fadeInTab 0.3s ease;
}
.color-ev-split {
    background: linear-gradient(135deg, rgba(0, 230, 118, 0.18), rgba(16, 185, 129, 0.26));
    border-color: rgba(0, 230, 118, 0.55) !important;
    color: #34d399 !important;
}
body.theme-light .color-ev-split {
    background: linear-gradient(135deg, rgba(0, 200, 83, 0.14), rgba(16, 185, 129, 0.22));
    border-color: #16a34a !important;
    color: #15803d !important;
}
.color-ev-inplit {
    background: linear-gradient(135deg, rgba(239, 68, 68, 0.20), rgba(185, 28, 28, 0.30));
    border-color: rgba(239, 68, 68, 0.60) !important;
    color: #f87171 !important;
}
body.theme-light .color-ev-inplit {
    background: linear-gradient(135deg, rgba(220, 38, 38, 0.14), rgba(185, 28, 28, 0.22));
    border-color: #dc2626 !important;
    color: #b91c1c !important;
}
.color-ev-bonus {
    background: linear-gradient(135deg, rgba(14, 165, 233, 0.18), rgba(20, 184, 166, 0.25));
    border-color: rgba(56, 189, 248, 0.55) !important;
    color: #38bdf8 !important;
}
body.theme-light .color-ev-bonus {
    background: linear-gradient(135deg, rgba(2, 132, 199, 0.13), rgba(13, 148, 136, 0.20));
    border-color: #0284c7 !important;
    color: #0369a1 !important;
}
.color-ev-cis {
    background: linear-gradient(135deg, rgba(168, 85, 247, 0.20), rgba(139, 92, 246, 0.28));
    border-color: rgba(168, 85, 247, 0.58) !important;
    color: #c084fc !important;
}
body.theme-light .color-ev-cis {
    background: linear-gradient(135deg, rgba(147, 51, 234, 0.13), rgba(126, 34, 206, 0.20));
    border-color: #9333ea !important;
    color: #7e22ce !important;
}
.color-ev-other {
    background: linear-gradient(135deg, rgba(245, 158, 11, 0.18), rgba(217, 119, 6, 0.25));
    border-color: rgba(245, 158, 11, 0.55) !important;
    color: #fbbf24 !important;
}
body.theme-light .color-ev-other {
    background: linear-gradient(135deg, rgba(217, 119, 6, 0.13), rgba(180, 83, 9, 0.20));
    border-color: #d97706 !important;
    color: #b45309 !important;
}
.events-cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
    gap: 10px;
}
.event-stock-tile {
    position: relative;
    padding: 11px 12px 9px 12px;
    border-radius: 10px;
    border: 1px solid;
    cursor: pointer;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 98px;
    text-align: left;
    user-select: none;
    overflow: hidden;
}
.event-stock-tile:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 28px -10px rgba(0, 0, 0, 0.6);
    z-index: 10;
}
body.theme-light .event-stock-tile:hover {
    box-shadow: 0 10px 22px -8px rgba(0, 0, 0, 0.15);
}
.event-tile-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    margin-bottom: 3px;
}
.event-tile-type-pill {
    font-size: 9.5px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    letter-spacing: 0.04em;
    background: rgba(0, 0, 0, 0.28);
    text-transform: uppercase;
    white-space: nowrap;
}
body.theme-light .event-tile-type-pill {
    background: rgba(255, 255, 255, 0.65);
}
.event-tile-desc {
    font-size: 10.5px;
    color: var(--text-main);
    opacity: 0.88;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-bottom: 6px;
    font-weight: 500;
}
.event-tile-bottom {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    margin-top: auto;
    padding-top: 5px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    gap: 6px;
}
body.theme-light .event-tile-bottom {
    border-top: 1px solid rgba(0, 0, 0, 0.08);
}
.event-tile-ratio {
    font-family: var(--font-mono);
    font-size: 13.5px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
}
.event-tile-date {
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 600;
    color: var(--text-main);
    opacity: 0.9;
    padding: 2px 6px;
    border-radius: 6px;
    background: rgba(0, 0, 0, 0.22);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
}
body.theme-light .event-tile-date {
    background: rgba(0, 0, 0, 0.06);
}
@media (max-width: 640px) {
    .events-cards-grid {
        grid-template-columns: repeat(auto-fill, minmax(145px, 1fr));
        gap: 8px;
    }
}
</style>

</head>

<body>



    <div class="container">


        <!-- Barra de Navegação Superior -->
        <div class="app-tab-nav">
            <div class="brand" onclick="switchAppTab('home')" style="cursor:pointer;" title="Voltar para a página inicial"><span class="brand-mark">P/L</span><span class="brand-text"><strong>Fundamentalista</strong><small>B3 · CVM</small></span></div><span class="app-tab-divider"></span>
            <button class="app-tab-btn active" id="btnTabDetail" onclick="switchAppTab('detail')">
                <span>Visão Detalhada</span>
            </button>
            <button class="app-tab-btn" id="btnTabHeatmap" onclick="switchAppTab('heatmap')">
                <span>Heatmap</span>
                <span class="sector-count-badge" id="badgeTotalStocksHeatmap">126 Ações</span>
            </button>
            <button class="app-tab-btn" id="btnTabEvents" onclick="switchAppTab('events')">
                <span>Eventos</span>
                <span class="sector-count-badge" id="badgeTotalEventsTab">233 Eventos</span>
            </button>
            <button class="app-tab-btn" id="btnTabMacro" onclick="switchAppTab('macro')">
                <span>Macro &amp; Juros</span>
                <span class="sector-count-badge" id="badgeMacroSelic">--%</span>
            </button>
            <button class="app-tab-btn" id="btnTabIfr" onclick="switchAppTab('ifr')">
                <span>Entradas IFR</span>
                <span class="sector-count-badge" id="badgeTotalAtivosIfr" style="display:inline-flex; align-items:center; gap:6px;">
                    <span class="ifr-pulse-dot"></span>
                    <span id="badgeIfrCountText">5 Ativos</span>
                </span>
            </button>
            <button class="app-tab-btn" id="btnTabLearn" onclick="switchAppTab('learn')">
                <span>Aprenda</span>
                <span class="sector-count-badge" id="badgeLearnProgress">0/6</span>
            </button>
            <button class="app-tab-btn" id="btnTabCycles" onclick="switchAppTab('cycles')">
                <span>Ciclos</span>
            </button>

            <!-- Alternador Global de Tema (Botão Único: 🌙 Escuro / ☀️ Claro) -->
            <div class="app-tab-theme-toggle" style="display: inline-flex; align-items: center; gap: 6px;">
                <button class="period-btn" id="btnContextualGuide" onclick="TutorialModule.startContextualGuide()" title="Iniciar guia interativo desta tela" style="font-size: 12px; padding: 6px 10px; display: inline-flex; align-items: center; gap: 5px; font-weight: 600; color: var(--accent);"><span class="hide-mobile-xs">Guia da Tela</span></button>
                <button class="period-btn" id="btnThemeToggle" onclick="toggleTheme()" title="Alternar para Modo Claro" aria-label="Alternar para Modo Claro" style="font-size: 14px; padding: 6px 10px;">☀️</button>
            </div>
        </div>
    
        <div id="tabDetailContent">
<!-- Header -->

        <div class="header">

            <div class="title-area">

                <h1 style="display:flex; align-items:center; flex-wrap:wrap; gap:8px;"><span id="headerBrandIcon"></span><span id="headerTitleText">ITUB4 - ITAUUNIBANCO</span> <span class="badge">B3 & CVM</span></h1>

                <p id="headerSubtitle"><span class="earnings-badge" id="earningsBadgeWrapper">📅 Próximo Resultado: <strong id="earningsDateVal">--/--/----</strong> • <span id="earningsTimingVal" class="timing-badge">--</span></span></p>

            </div>

            <div class="controls">

                <!-- P/L Médio IBOV (ao lado esquerdo da seleção de ação) -->

                <div class="control-group">

                    <div class="ibov-pe-badge" title="P/L Agregado Consolidado do IBOV (Earnings Yield ponderado incluindo empresas com prejuízo - Cobertura: 99.65%)">

                        <span class="tag">P/L IBOV:</span>

                        <span class="val" id="ibovPEVal">__IBOV_PE__x</span>

                        <span class="desc">(Agreg.)</span>

                    </div>

                </div>

                <div class="control-group">
                    <label for="tickerSearchInput" style="font-size: 13px; color: var(--text-muted); white-space: nowrap;">Ação / Índice:</label>
                    <div class="custom-combobox-wrapper" id="comboboxWrapper">
                        <input type="text" id="tickerSearchInput" class="combobox-input" placeholder="Buscar ou escolher ação..." autocomplete="off" spellcheck="false">
                        <span class="combobox-arrow" id="comboboxArrow" title="Abrir lista de ações">▼</span>
                        <div class="combobox-dropdown" id="comboboxDropdown">
                            <!-- Itens gerados dinamicamente via JS -->
                        </div>
                        <select id="tickerSelect" style="display:none;" onchange="changeTicker(this.value)"></select>
                    </div>
                </div>

                <!-- Seleção de Período On Demand -->



<!-- Seletor de Modo de Visualização da Tela -->
                <div class="control-group">
                    <div class="period-selector" style="background: rgba(15, 23, 42, 0.9);">
                        <button class="period-btn" id="btnLayoutCompact" onclick="setLayoutMode('compact', this)" title="Visualização compacta para leitura rápida">📱 Compacto</button>
                        <button class="period-btn active" id="btnLayoutNormal" onclick="setLayoutMode('normal', this)" title="Visualização confortável e equilibrada">🖥️ Conforto</button>
                        <button class="period-btn" id="btnLayoutExpanded" onclick="setLayoutMode('expanded', this)" title="Aproveita a tela inteira em 3 colunas balanceadas">📐 Expandido</button>
                    </div>
                </div>

<div class="control-group">

                    <div class="period-selector" id="detailPeriodSelector">

                        <button class="period-btn" data-period-years="1" onclick="setPeriod(1, this)">1 Ano</button>

                        <button class="period-btn" data-period-years="2" onclick="setPeriod(2, this)">2 Anos</button>

                        <button class="period-btn active" data-period-years="5" onclick="setPeriod(5, this)">5 Anos</button>

                        <button class="period-btn" data-period-years="10" onclick="setPeriod(10, this)">10 Anos</button>

                    </div>

    
                </div>

            </div>

        </div>



        <!-- 5 Cards KPI -->

        <div class="cards-grid">

            <div class="card card-blue" id="kpiCardPrice" style="position: relative;">
                <div style="display: flex; justify-content: space-between; align-items: center; width: 100%;">
                    <span class="card-label">Preço Atual</span>
                    <!-- Indicador / Triângulo de Anomalia do Ativo -->
                    <a id="tickerAnomalyBadge" href="anomalias.html" title="Anomalia detectada nesta ação" style="display: none; align-items: center; justify-content: center; width: 28px; height: 28px; border-radius: 6px; background: rgba(239, 68, 68, 0.15); border: 1px solid rgba(239, 68, 68, 0.45); color: #f87171; text-decoration: none; cursor: pointer; transition: all 0.25s ease;">
                        <svg id="tickerAnomalySvg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink: 0; filter: drop-shadow(0 0 5px rgba(239, 68, 68, 0.8));">
                            <path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/>
                            <line x1="12" y1="9" x2="12" y2="13"/>
                            <line x1="12" y1="17" x2="12.01" y2="17"/>
                        </svg>
                    </a>
                </div>
                <span class="card-value" id="kpiPrice">-</span>
                <span class="card-sub" id="kpiDate">-</span>
            </div>

            <div class="card card-yellow" id="kpiCardDY">

                <span class="card-label">Dividend Yield (TTM)</span>

                <span class="card-value" id="kpiDY">-</span>

                <span class="card-sub" id="kpiDYMean">Média: -</span>

            </div>

            <div class="card card-green" id="kpiCardPL">

                <span class="card-label">P/L (TTM)</span>

                <span class="card-value" id="kpiPL">-</span>

                <span class="card-sub" id="kpiPLMean">Média: -</span>

            </div>

            <div class="card card-orange" id="kpiCardPVP">

                <span class="card-label">P/VP Atual</span>

                <span class="card-value" id="kpiPVP">-</span>

                <span class="card-sub" id="kpiPVPMean">Média: -</span>

            </div>

            <div class="card card-red" id="kpiCardROE">

                <span class="card-label">ROE (TTM)</span>

                <span class="card-value" id="kpiROE">-</span>

                <span class="card-sub" id="kpiROEMean">Média: -</span>

            </div>

        </div>



        <!-- Gráficos -->

        <div class="charts-container">

            <div class="chart-box">

                <div class="chart-header">

                    <span class="chart-title">Preço de Fechamento (R$)</span>

                    <div style="display:flex; align-items:center; gap:8px;"><span class="chart-mean" id="badgeEMA50">EMA(50): -</span><button class="btn-fullscreen" onclick="toggleFullscreenChart(this)" title="Maximizar este gráfico em tela cheia">⛶</button></div>

                </div>

                <div class="chart-slider-box">

                    <span style="font-size: 11px; white-space: nowrap;">Eixo Y:</span>

                    <div class="dual-slider-container" id="containerPrice">

                        <div class="slider-track"></div>

                        <div class="slider-range-fill" id="fillPrice"></div>

                        <input type="range" id="sliderMinPrice" oninput="onDualSliderInput('chartPrice', 'min', 'R$ ')">

                        <input type="range" id="sliderMaxPrice" oninput="onDualSliderInput('chartPrice', 'max', 'R$ ')">

                    </div>

                    <span id="sliderValPrice" style="font-weight: 600; color: #fff; min-width: 90px; text-align: center;">Auto</span>

                    <button class="btn-reset-slider" onclick="resetDualSlider('chartPrice', 'R$ ')">Reset</button>

                </div>

                <div class="chart-canvas-wrapper">

                    <canvas id="chartPrice"></canvas>

                </div>
                <!-- Slider de Período Temporal (Controlador Global de Data) -->
                <div class="time-slider-wrapper" style="margin-top: 10px; padding: 10px 14px; background: rgba(15, 23, 42, 0.75); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 8px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; font-size: 12px;">
                        <span style="color: #94a3b8; display: flex; align-items: center; gap: 6px;">
                            📅 <b>Período Histórico (Sincroniza todos os gráficos):</b>
                        </span>
                        <span id="timeSliderLabel" style="font-weight: 700; color: #38bdf8; font-family: monospace; font-size: 12px;">Carregando...</span>
                    </div>
                    <div class="dual-slider-container" id="containerTime" style="height: 24px; position: relative; width: 100%;">
                        <div class="slider-track" style="height: 6px; background: #334155; border-radius: 3px; position: absolute; width: 100%; top: 9px;"></div>
                        <div class="slider-range-fill" id="fillTime" style="height: 6px; background: linear-gradient(90deg, #0284c7, #38bdf8); border-radius: 3px; position: absolute; top: 9px;"></div>
                        <input type="range" id="sliderTimeStart" min="0" max="100" value="0" oninput="onTimeSliderInput('start')" style="position: absolute; width: 100%; top: 0; pointer-events: none; -webkit-appearance: none; background: transparent; height: 24px; z-index: 3;">
                        <input type="range" id="sliderTimeEnd" min="0" max="100" value="100" oninput="onTimeSliderInput('end')" style="position: absolute; width: 100%; top: 0; pointer-events: none; -webkit-appearance: none; background: transparent; height: 24px; z-index: 4;">
                    </div>
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 4px; font-size: 10px; color: #64748b;">
                        <span id="timeSliderMinDate">-</span>
                        <span style="color: #94a3b8;">Arraste as pontas para filtrar data inicial e final</span>
                        <span id="timeSliderMaxDate">-</span>
                    </div>
                </div>

            </div>



            <div class="chart-box" id="boxChartPL">

                <div class="chart-header">

                    <span class="chart-title">Preço / Lucro (P/L TTM)</span>

                    <div style="display:flex; align-items:center; gap:8px;"><span class="chart-mean" id="badgeMeanPL">Média: -</span><button class="btn-fullscreen" onclick="toggleFullscreenChart(this)" title="Maximizar este gráfico em tela cheia">⛶</button></div>

                </div>

                <div class="chart-slider-box">

                    <span style="font-size: 11px; white-space: nowrap;">Eixo Y:</span>

                    <div class="dual-slider-container" id="containerPL">

                        <div class="slider-track"></div>

                        <div class="slider-range-fill" id="fillPL"></div>

                        <input type="range" id="sliderMinPL" oninput="onDualSliderInput('chartPL', 'min', '', 'x')">

                        <input type="range" id="sliderMaxPL" oninput="onDualSliderInput('chartPL', 'max', '', 'x')">

                    </div>

                    <span id="sliderValPL" style="font-weight: 600; color: #fff; min-width: 90px; text-align: center;">Auto</span>

                    <button class="btn-reset-slider" onclick="resetDualSlider('chartPL', '', 'x')">Reset</button>

                </div>

                <div class="chart-canvas-wrapper">

                    <canvas id="chartPL"></canvas>

                </div>

            </div>



            <div class="chart-box" id="boxChartPVP">

                <div class="chart-header">

                    <span class="chart-title">Preço / Valor Patrimonial (P/VP)</span>

                    <div style="display:flex; align-items:center; gap:8px;"><span class="chart-mean" id="badgeMeanPVP">Média: -</span><button class="btn-fullscreen" onclick="toggleFullscreenChart(this)" title="Maximizar este gráfico em tela cheia">⛶</button></div>

                </div>

                <div class="chart-slider-box">

                    <span style="font-size: 11px; white-space: nowrap;">Eixo Y:</span>

                    <div class="dual-slider-container" id="containerPVP">

                        <div class="slider-track"></div>

                        <div class="slider-range-fill" id="fillPVP"></div>

                        <input type="range" id="sliderMinPVP" oninput="onDualSliderInput('chartPVP', 'min', '', 'x')">

                        <input type="range" id="sliderMaxPVP" oninput="onDualSliderInput('chartPVP', 'max', '', 'x')">

                    </div>

                    <span id="sliderValPVP" style="font-weight: 600; color: #fff; min-width: 90px; text-align: center;">Auto</span>

                    <button class="btn-reset-slider" onclick="resetDualSlider('chartPVP', '', 'x')">Reset</button>

                </div>

                <div class="chart-canvas-wrapper">

                    <canvas id="chartPVP"></canvas>

                </div>

            </div>



            <div class="chart-box" id="boxChartROE">

                <div class="chart-header">

                    <span class="chart-title">ROE Histórico (TTM %)</span>

                    <div style="display:flex; align-items:center; gap:8px;"><span class="chart-mean" id="badgeMeanROE">Média: -</span><button class="btn-fullscreen" onclick="toggleFullscreenChart(this)" title="Maximizar este gráfico em tela cheia">⛶</button></div>

                </div>

                <div class="chart-slider-box">

                    <span style="font-size: 11px; white-space: nowrap;">Eixo Y:</span>

                    <div class="dual-slider-container" id="containerROE">

                        <div class="slider-track"></div>

                        <div class="slider-range-fill" id="fillROE"></div>

                        <input type="range" id="sliderMinROE" oninput="onDualSliderInput('chartROE', 'min', '', '%')">

                        <input type="range" id="sliderMaxROE" oninput="onDualSliderInput('chartROE', 'max', '', '%')">

                    </div>

                    <span id="sliderValROE" style="font-weight: 600; color: #fff; min-width: 90px; text-align: center;">Auto</span>

                    <button class="btn-reset-slider" onclick="resetDualSlider('chartROE', '', '%')">Reset</button>

                </div>

                <div class="chart-canvas-wrapper">

                    <canvas id="chartROE"></canvas>

                </div>

            </div>



            <div class="chart-box" id="boxChartDY">

                <div class="chart-header">

                    <span class="chart-title">Dividend Yield Histórico (% 12M)</span>

                    <div style="display:flex; align-items:center; gap:8px;"><span class="chart-mean" id="badgeMeanDY">Média: -</span><button class="btn-fullscreen" onclick="toggleFullscreenChart(this)" title="Maximizar este gráfico em tela cheia">⛶</button></div>

                </div>

                <div class="chart-slider-box">

                    <span style="font-size: 11px; white-space: nowrap;">Eixo Y:</span>

                    <div class="dual-slider-container" id="containerDY">

                        <div class="slider-track"></div>

                        <div class="slider-range-fill" id="fillDY"></div>

                        <input type="range" id="sliderMinDY" oninput="onDualSliderInput('chartDY', 'min', '', '%')">

                        <input type="range" id="sliderMaxDY" oninput="onDualSliderInput('chartDY', 'max', '', '%')">

                    </div>

                    <span id="sliderValDY" style="font-weight: 600; color: #fff; min-width: 90px; text-align: center;">Auto</span>

                    <button class="btn-reset-slider" onclick="resetDualSlider('chartDY', '', '%')">Reset</button>

                </div>

                <div class="chart-canvas-wrapper">

                    <canvas id="chartDY"></canvas>

                </div>

            </div>



            <!-- Box Precificação por P/L Médio (Para Ações Individuais, IBOV e IFNC) -->

            <div class="chart-box" id="boxValuationGeneral" style="height: auto; min-height: 320px;">

                <div class="chart-header">

                    <span class="chart-title" id="valCardTitle">Precificação Justa & Zonas de Compra (P/L)</span>

                    <div style="display:flex; align-items:center; gap:8px;"><span class="chart-mean" id="badgeLPA">LPA (TTM): -</span><button class="btn-fullscreen" onclick="toggleFullscreenChart(this)" title="Maximizar esta tabela em tela cheia">⛶</button></div>

                </div>

                <div class="val-table-container" id="containerValTableSingle">

                    <table class="val-table">

                        <thead>

                            <tr>

                                <th>Cenário</th>

                                <th style="text-align: center;">Múltiplo P/L</th>

                                <th style="text-align: center;">vs P/L Médio</th>

                                <th style="text-align: right;">Preço Estimado</th>

                                <th style="text-align: right;">Distância vs Atual</th>

                            </tr>

                        </thead>

                        <tbody id="valTableBody">

                            <!-- Preenchido via renderCharts() -->

                        </tbody>

                    </table>

                </div>

                <!-- Botão e Gaveta no final do Card: Histórico de Proventos e Eventos Societários (B3) -->
                <div id="boxCorporateEventsSection" style="margin-top: 22px; border-top: 1px dashed var(--border-color, rgba(255,255,255,0.08)); padding-top: 14px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
                        <div style="display: flex; align-items: center; gap: 8px;">
                            <span style="font-size: 13px; font-weight: 600; color: var(--text-muted); display: inline-flex; align-items: center; gap: 6px;">
                                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>
                                Histórico de Proventos, Splits & Grupamentos
                            </span>
                            <span id="badgeEventsCount" style="font-size: 11px; padding: 2px 8px; border-radius: 12px; background: rgba(56, 189, 248, 0.12); color: #38bdf8; font-weight: 600; display: none;"></span>
                        </div>
                        <button id="btnToggleEvents" class="btn-toggle-events" onclick="toggleCorporateEvents()" title="Consultar histórico oficial de dividendos, JCP, desdobramentos e grupamentos da B3">
                            <span id="txtToggleEvents">Ver Histórico B3</span>
                            <span id="iconToggleEvents" style="font-size: 10px; transition: transform 0.25s ease;">▼</span>
                        </button>
                    </div>

                    <!-- Gaveta Expansível -->
                    <div id="drawerCorporateEvents" style="display: none; margin-top: 16px;">
                        <!-- Abas de Navegação -->
                        <div style="display: flex; gap: 8px; border-bottom: 1px solid var(--border-color, rgba(255,255,255,0.08)); padding-bottom: 8px; margin-bottom: 12px;">
                            <button id="tabBtnDividends" class="events-tab-btn active" onclick="switchEventsTab('divs')">
                                💰 Proventos em Dinheiro (<span id="countTabDivs">0</span>)
                            </button>
                            <button id="tabBtnSplits" class="events-tab-btn" onclick="switchEventsTab('splits')">
                                🔄 Splits & Inplits (<span id="countTabSplits">0</span>)
                            </button>
                        </div>

                        <!-- Conteúdo da Aba 1: Proventos em Dinheiro -->
                        <div id="tabContentDividends" style="max-height: 320px; overflow-y: auto;">
                            <!-- Preenchido via renderEventsTable() -->
                        </div>

                        <!-- Conteúdo da Aba 2: Splits e Grupamentos -->
                        <div id="tabContentSplits" style="display: none; max-height: 320px; overflow-y: auto;">
                            <!-- Preenchido via renderEventsTable() -->
                        </div>
                    </div>
                </div>

            </div>

        </div>

        <!-- Seção Especial: 3 Cards Completos de Precificação (BBSE3, CXSE3, PSSA3) para o índice SEGUROS -->
        <div id="containerValCardsMulti" style="display: none; width: 100%; margin-top: 25px;">
            <!-- Preenchido dinamicamente quando SEGUROS estiver ativo -->
        </div>
        </div>


        <!-- Aba 2: Heatmap Completo de Mercado por Setores e Faixas de P/L -->
        <div id="tabHeatmapContent">
            <!-- Cabeçalho & Filtros do Heatmap -->
            <div class="heatmap-header-card">
                <div>
                    <h2 style="font-size: 20px; font-weight: 800; color: var(--text-main); margin-bottom: 4px; display: flex; align-items: center; flex-wrap: wrap; gap: 8px;">
                        🗺️ Heatmap do Mercado por P/L (TTM)
                        <button type="button" class="btn-tutorial-inline" onclick="TutorialModule.startContextualGuide()" title="Abrir guia interativo desta tela">🎓 Como ler esta tela</button>
                    </h2>
                    <p style="font-size: 12px; color: var(--text-muted); margin: 0;">
                        Todas as ações agrupadas por setor econômico. Clique em qualquer bloco para abrir a análise detalhada.
                    </p>
                </div>

                <div class="heatmap-filters">
                    <div class="heatmap-search-box">
                        <span class="heatmap-search-icon">🔍</span>
                        <input type="text" id="heatmapFilterInput" placeholder="Filtrar por ticker ou nome..." oninput="filterHeatmap(this.value)">
                    </div>

                    <div class="control-group" style="margin: 0;">
                        <select id="heatmapSectorFilter" onchange="filterHeatmapSector(this.value)" style="padding: 8px 14px; background: var(--card-bg); color: var(--text-main); border: 1px solid var(--border); border-radius: 6px; font-size: 13px; outline: none; cursor: pointer;">
                            <option value="ALL">🌐 Todos os Setores</option>
                        </select>
                    </div>

                    <div class="control-group" style="margin: 0;" title="Período utilizado para calcular o P/L Médio (Méd:) e o desconto/prêmio (%) de cada ação">
                        <div class="period-selector" id="heatmapPeriodSelector">
                            <button class="period-btn" data-period-years="1" onclick="setPeriod(1, this)">1 Ano</button>
                            <button class="period-btn" data-period-years="2" onclick="setPeriod(2, this)">2 Anos</button>
                            <button class="period-btn active" data-period-years="5" onclick="setPeriod(5, this)">5 Anos</button>
                            <button class="period-btn" data-period-years="10" onclick="setPeriod(10, this)">10 Anos</button>
                        </div>
                    </div>
                </div>

                <!-- Legenda Oficial e Filtro Interativo por Faixas de P/L -->
                <div class="heatmap-legend" id="heatmapLegendBar" style="width: 100%; padding-top: 10px; border-top: 1px solid var(--border); margin-top: 8px;">
                    <span style="color: var(--text-muted); font-weight: 600; margin-right: 4px;">Filtrar P/L:</span>
                    <span class="legend-item legend-item-all active" id="btnFilterPlAll" onclick="filterHeatmapPL('ALL', this)" title="Exibir todas as ações">🌐 Todas</span>
                    <span class="legend-item color-pl-limao" id="btnFilterPl_0_8" onclick="filterHeatmapPL('0_8', this)" title="Filtrar ações com P/L de 0 a 8x">🟢 0 a 8x</span>
                    <span class="legend-item color-pl-verde" id="btnFilterPl_8_15" onclick="filterHeatmapPL('8_15', this)" title="Filtrar ações com P/L de 8 a 15x">🟢 8 a 15x</span>
                    <span class="legend-item color-pl-claro" id="btnFilterPl_15_25" onclick="filterHeatmapPL('15_25', this)" title="Filtrar ações com P/L de 15 a 25x">🔵 15 a 25x</span>
                    <span class="legend-item color-pl-vm-claro" id="btnFilterPl_25_50" onclick="filterHeatmapPL('25_50', this)" title="Filtrar ações com P/L de 25 a 50x">🟠 25 a 50x</span>
                    <span class="legend-item color-pl-vm-forte" id="btnFilterPl_gt50" onclick="filterHeatmapPL('gt50', this)" title="Filtrar ações com P/L > 50x ou Prejuízo">🔴 > 50x / Prej.</span>
                    <span class="legend-item color-pl-nd" id="btnFilterPl_nd" onclick="filterHeatmapPL('nd', this)" title="Filtrar ações sem P/L">⚪ Sem P/L</span>
                </div>
            </div>

            <!-- Grade Dinâmica dos Setores e Ações -->
            <div class="heatmap-sectors-container" id="heatmapContainer">
                <!-- Preenchido dinamicamente via renderHeatmap() -->
            </div>
        </div>

        <!-- Aba 3: Mapa de Eventos Societários B3 (Splits, Inplits, Bonificações & Cisões) -->
        <div id="tabEventsContent">
            <div class="heatmap-header-card">
                <div>
                    <h2 style="font-size: 20px; font-weight: 800; color: var(--text-main); margin-bottom: 4px; display: flex; align-items: center; flex-wrap: wrap; gap: 8px;">
                        🔄 Histórico de Splits, Inplits, Bonificações & Cisões (B3)
                        <button type="button" class="btn-tutorial-inline" onclick="TutorialModule.startContextualGuide()" title="Abrir guia interativo desta tela">🎓 Como ler esta tela</button>
                    </h2>
                    <p style="font-size: 12px; color: var(--text-muted); margin: 0;">
                        Mapeamento oficial da B3 com data-com, data de aprovação e proporção/fator. Clique em qualquer card para abrir os gráficos da empresa.
                    </p>
                </div>

                <div class="heatmap-filters">
                    <div class="heatmap-search-box">
                        <span class="heatmap-search-icon">🔍</span>
                        <input type="text" id="eventsFilterInput" placeholder="Buscar ticker, empresa, fator ou ano..." oninput="filterEventsMap(this.value)">
                    </div>

                    <div class="control-group" style="margin: 0;">
                        <select id="eventsSectorFilter" onchange="filterEventsSector(this.value)" style="padding: 8px 14px; background: var(--card-bg); color: var(--text-main); border: 1px solid var(--border); border-radius: 6px; font-size: 13px; outline: none; cursor: pointer;">
                            <option value="ALL">🌐 Todos os Setores</option>
                        </select>
                    </div>

                    <div class="control-group" style="margin: 0;">
                        <select id="eventsYearFilter" onchange="filterEventsYear(this.value)" style="padding: 8px 14px; background: var(--card-bg); color: var(--text-main); border: 1px solid var(--border); border-radius: 6px; font-size: 13px; outline: none; cursor: pointer;">
                            <option value="ALL">📅 Todos os Períodos</option>
                            <option value="2025_2026">🔥 2025 – 2026 (Recentes)</option>
                            <option value="2020_2024">📆 2020 – 2024</option>
                            <option value="2015_2019">📆 2015 – 2019</option>
                            <option value="PRE_2015">🏛️ Antes de 2015</option>
                        </select>
                    </div>

                    <div class="control-group" style="margin: 0;">
                        <div class="period-selector" style="padding: 2px;">
                            <button class="period-btn active" id="btnEvViewTimeline" onclick="setEventsViewMode('timeline', this)" title="Ordenar do mais recente para o mais antigo">🕒 Linha do Tempo</button>
                            <button class="period-btn" id="btnEvViewSector" onclick="setEventsViewMode('sector', this)" title="Agrupar por Setor Econômico (Padrão Heatmap)">🏛️ Setores</button>
                        </div>
                    </div>
                </div>

                <!-- Legenda Oficial e Filtro Interativo por Tipo de Evento -->
                <div class="heatmap-legend" id="eventsLegendBar" style="width: 100%; padding-top: 10px; border-top: 1px solid var(--border); margin-top: 8px;">
                    <span style="color: var(--text-muted); font-weight: 600; margin-right: 4px;">Filtrar Evento:</span>
                    <span class="legend-item legend-item-all active" id="btnFilterEvAll" onclick="filterEventsType('ALL', this)" title="Exibir todos os eventos societários">🌐 Todos (<span id="cntEvAll">0</span>)</span>
                    <span class="legend-item color-ev-split" id="btnFilterEvSplit" onclick="filterEventsType('SPLIT', this)" title="Desdobramento de Ações (Split) - Multiplica quantidade de ações">🟢 Split / Desdobramento (<span id="cntEvSplit">0</span>)</span>
                    <span class="legend-item color-ev-inplit" id="btnFilterEvInplit" onclick="filterEventsType('INPLIT', this)" title="Grupamento de Ações (Inplit) - Consolida ações">🔴 Inplit / Grupamento (<span id="cntEvInplit">0</span>)</span>
                    <span class="legend-item color-ev-bonus" id="btnFilterEvBonus" onclick="filterEventsType('BONUS', this)" title="Bonificação em Ações">🔵 Bonificação (<span id="cntEvBonus">0</span>)</span>
                    <span class="legend-item color-ev-cis" id="btnFilterEvCis" onclick="filterEventsType('CIS', this)" title="Cisão com Redução de Capital (CIS RED CAP)">🟣 CIS RED CAP (<span id="cntEvCis">0</span>)</span>
                    <span class="legend-item color-ev-other" id="btnFilterEvOther" onclick="filterEventsType('OTHER', this)" title="Incorporação, Restituição de Capital e Resgate">🟡 Incorporação / Outros (<span id="cntEvOther">0</span>)</span>
                </div>
            </div>

            <!-- Container Dinâmico dos Cards de Eventos -->
            <div class="heatmap-sectors-container" id="eventsMapContainer">
                <!-- Preenchido dinamicamente via renderEventsHeatmap() -->
            </div>
        </div>

        <!-- Aba 4: Macro & Juros (Copom, Focus, Curva de Juros Tesouro Direto, Regimes & E se?) -->
        <div id="tabMacroContent">
            <!-- Hero Macro & KPIs em Tempo Real -->
            <div class="macro-hero-card macro-section">
                <div class="macro-hero-top">
                    <div>
                        <span class="macro-kicker">POLÍTICA MONETÁRIA · EXPECTATIVAS · CENÁRIOS</span>
                        <h2 class="macro-hero-title">Macro &amp; Juros (Brasil &amp; Global)</h2>
                        <p class="macro-hero-sub">O porquê por trás do preço das ações e índices: ciclo da Selic (Copom), expectativas do Boletim Focus ao vivo, curva de juros do Tesouro Direto com inflação implícita (breakeven), regimes de risco e mapa de transmissão para o mercado brasileiro.</p>
                    </div>
                    <div class="macro-live-pill" id="mcLiveStatusPill" title="Dados pré-carregados via Supabase + atualização automática ao vivo nas APIs do Banco Central">
                        <span class="macro-live-dot"></span>
                        <span id="mcLiveStatusText">Snapshot BCB/Tesouro</span>
                    </div>
                </div>

                <div class="macro-kpi-strip">
                    <div class="macro-kpi-chip highlight">
                        <span class="lbl">Selic Meta</span>
                        <strong id="mcKpiSelic">--%</strong>
                        <small id="mcKpiSelicSrc">BCB · SGS 432</small>
                    </div>
                    <div class="macro-kpi-chip">
                        <span class="lbl">CDI Efetivo</span>
                        <strong id="mcKpiCdi">--%</strong>
                        <small id="mcKpiCdiSrc">BCB · SGS 4389</small>
                    </div>
                    <div class="macro-kpi-chip">
                        <span class="lbl">IPCA 12M</span>
                        <strong id="mcKpiIpca12">--%</strong>
                        <small id="mcKpiIpcaSrc">IBGE · SGS 13522</small>
                    </div>
                    <div class="macro-kpi-chip">
                        <span class="lbl">Juro Real Ex-Post</span>
                        <strong id="mcKpiReal">--%</strong>
                        <small>Selic descontada pelo IPCA 12M</small>
                    </div>
                    <div class="macro-kpi-chip copom">
                        <span class="lbl">Próximo Copom</span>
                        <strong id="mcKpiNextCopom">--</strong>
                        <small id="mcKpiNextCopomSub">Contagem em dias úteis B3</small>
                    </div>
                </div>

                <div class="macro-subnav">
                    <button type="button" class="macro-subnav-btn" onclick="MacroModule.scrollToSection('macroSecJuros')">🏦 Copom &amp; Focus</button>
                    <button type="button" class="macro-subnav-btn" onclick="MacroModule.scrollToSection('macroSecCurva')">📈 Vértices DI1 &amp; Curva de Juros</button>
                    <button type="button" class="macro-subnav-btn" onclick="MacroModule.scrollToSection('macroSecRegimes')">🧭 Regimes de Risco</button>
                    <button type="button" class="macro-subnav-btn" onclick="MacroModule.scrollToSection('macroSecEse')">🔀 Mapa "E se…?"</button>
                    <button type="button" class="macro-subnav-btn" onclick="MacroModule.scrollToSection('macroSecFiscal')">🏛️ Fiscal &amp; Dívida/PIB</button>
                </div>
            </div>

            <!-- Bloco 1: Ciclo Copom + Boletim Focus -->
            <div id="macroSecJuros" class="macro-grid-2 macro-section">
                <div class="macro-panel">
                    <div class="macro-panel-head">
                        <div>
                            <span class="macro-kicker orange" id="mcCopomKicker">DECISÕES DO COPOM</span>
                            <h3>Trajetória da Taxa Selic</h3>
                        </div>
                        <div class="period-selector" style="padding: 2px;" id="mcCopomYearTabs">
                            <button type="button" class="period-btn active" onclick="MacroModule.setCopomYear(2026, this)">2026</button>
                            <button type="button" class="period-btn" onclick="MacroModule.setCopomYear(2027, this)">2027</button>
                        </div>
                    </div>
                    <div id="mcCopomChart" class="macro-svg-box"></div>
                    <p class="macro-note" id="mcCopomDesc">
                        Cada decisão do Copom impacta diretamente a ponta curta da curva DI, o CDI da renda fixa e o custo de capital das empresas domésticas na B3 (especialmente varejo, construção e endividadas).
                    </p>
                </div>

                <div class="macro-panel">
                    <div class="macro-panel-head">
                        <div>
                            <span class="macro-kicker">API OLINDA / BANCO CENTRAL</span>
                            <h3>Boletim Focus — Mediana do Mercado</h3>
                        </div>
                        <span class="macro-src-badge" id="mcFocusDate">carregando…</span>
                    </div>
                    <div class="macro-table-wrap">
                        <table class="macro-table">
                            <thead>
                                <tr>
                                    <th>Indicador</th>
                                    <th data-mc-focus-y="0">--</th>
                                    <th data-mc-focus-y="1">--</th>
                                    <th data-mc-focus-y="2">--</th>
                                </tr>
                            </thead>
                            <tbody id="mcFocusBody"></tbody>
                        </table>
                    </div>
                    <p class="macro-note">
                        Setas comparam com a pesquisa anterior (▲ subiu, ▼ caiu, = estável). Publicado às segundas-feiras pelo BCB reunindo projeções de mais de 100 instituições.
                    </p>
                </div>
            </div>

            <!-- Bloco 2: Vértices DI1 + Curva do Tesouro Direto & Breakeven -->
            <div id="macroSecCurva" class="macro-section">
                <div class="macro-panel" style="margin-bottom: 18px;">
                    <div class="macro-grid-12">
                        <div>
                            <span class="macro-kicker">ESTRUTURA A TERMO (DI1)</span>
                            <h3 style="margin: 4px 0 8px 0; font-size: 17px;">Como ler a curva de juros futuros</h3>
                            <p class="macro-note" style="margin-top: 0;">
                                Os contratos DI1 de janeiro são os vértices mais líquidos. A diferença entre a Selic atual e os vértices curtos mostra quanto corte (ou alta) o mercado já precifica. Vértices longos (F31, F33) refletem prêmio fiscal e inflação de prazo.
                            </p>
                            <ul style="margin: 12px 0 0 18px; padding: 0; font-size: 12px; color: var(--text-muted); line-height: 1.6;">
                                <li><strong class="macro-pos">Curva fechando</strong> (taxas caindo) ➔ alívio de valuation para bolsa, varejo e small caps.</li>
                                <li><strong class="macro-neg">Curva abrindo</strong> (taxas subindo) ➔ maior taxa de desconto, pressão nos múltiplos P/L.</li>
                                <li><strong style="color: var(--accent-orange);">Inclinação</strong> (longo − curto) ➔ termômetro de risco fiscal e prêmio de longo prazo.</li>
                            </ul>
                        </div>
                        <div>
                            <div style="margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center;">
                                <span class="macro-kicker" style="margin: 0;">VÉRTICES DI1 VIGENTES (CONTAGEM DU ANBIMA)</span>
                            </div>
                            <div id="mcDiVertices" class="macro-di-grid"></div>
                        </div>
                    </div>
                </div>

                <!-- Painel Curva do Tesouro Direto -->
                <div class="macro-panel" id="mcCurveWrap">
                    <div class="macro-panel-head">
                        <div>
                            <span class="macro-kicker green">CURVA PÚBLICA · TESOURO TRANSPARENTE</span>
                            <h3 id="mcCurveTitle">A curva de juros abriu ou fechou?</h3>
                        </div>
                        <div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center;">
                            <div class="period-selector" style="padding: 2px;">
                                <button type="button" class="period-btn active" data-mc-ck="pre" onclick="MacroModule.setCurveKind('pre', this)">Prefixada</button>
                                <button type="button" class="period-btn" data-mc-ck="ipca" onclick="MacroModule.setCurveKind('ipca', this)">IPCA+ (real)</button>
                            </div>
                            <div class="period-selector" style="padding: 2px;">
                                <button type="button" class="period-btn active" data-mc-cc="1" onclick="MacroModule.setCurveBack(1, this)">vs ontem</button>
                                <button type="button" class="period-btn" data-mc-cc="5" onclick="MacroModule.setCurveBack(5, this)">1 sem.</button>
                                <button type="button" class="period-btn" data-mc-cc="21" onclick="MacroModule.setCurveBack(21, this)">1 mês</button>
                            </div>
                        </div>
                    </div>

                    <div class="macro-grid-8-4">
                        <div id="mcCurveChart" class="macro-svg-box"></div>
                        <div>
                            <div id="mcCurveKpis" class="macro-curve-kpis"></div>
                            <span class="macro-kicker" style="margin-bottom: 6px;">Variação por vencimento</span>
                            <div id="mcCurveBars" style="margin-bottom: 10px;"></div>
                            <p id="mcCurveRead" class="macro-note"></p>
                        </div>
                    </div>

                    <!-- Bloco Inflação Implícita (Breakeven) -->
                    <div id="mcBeWrap" style="margin-top: 18px; padding-top: 16px; border-top: 1px solid var(--border); display: none;">
                        <div class="macro-panel-head">
                            <div>
                                <span class="macro-kicker orange">INFLAÇÃO IMPLÍCITA (BREAKEVEN)</span>
                                <h3 id="mcBeTitle">Quanta inflação o mercado está precificando?</h3>
                            </div>
                            <span class="macro-src-badge">Prefixado ÷ IPCA+ · média anual até o vencimento</span>
                        </div>
                        <div class="macro-grid-8-4">
                            <div id="mcBeBars"></div>
                            <div>
                                <div id="mcBeFocus" style="padding: 12px; border-radius: 10px; border: 1px solid var(--border); background: rgba(255,255,255,0.03); font-family: var(--font-mono); font-size: 11px;"></div>
                                <p id="mcBeRead" class="macro-note"></p>
                            </div>
                        </div>
                    </div>

                    <p class="macro-note" id="mcCurveSrc" style="font-family: var(--font-mono); font-size: 10.5px; margin-top: 14px; padding-top: 10px; border-top: 1px solid var(--border);"></p>
                </div>
            </div>

            <!-- Bloco 3: Regimes de Risco (Intermercados) -->
            <div id="macroSecRegimes" class="macro-panel macro-section">
                <div class="macro-panel-head" style="padding-bottom: 12px; border-bottom: 1px solid var(--border);">
                    <div>
                        <span class="macro-kicker">GUIA DE LEITURA · INTERMERCADOS</span>
                        <h3>Como os ativos costumam reagir em cada regime de risco</h3>
                    </div>
                    <div class="period-selector" style="padding: 2px;" id="mcRegimeBtns"></div>
                </div>
                <h4 id="mcRegimeTitle" style="margin: 12px 0 6px 0; font-size: 17px; font-weight: 700; color: var(--text-main);"></h4>
                <p id="mcRegimeDesc" class="macro-note" style="margin-top: 0;"></p>
                <div class="macro-risk-scale">
                    <div id="mcRegimeMarker" class="macro-risk-marker" style="left: 50%;"></div>
                </div>
                <div style="display: flex; justify-content: space-between; font-family: var(--font-mono); font-size: 10px; color: var(--text-muted); text-transform: uppercase;">
                    <span>Aversão (dólar, ouro, Treasuries)</span>
                    <span>Neutro</span>
                    <span>Apetite (Ibovespa, emergentes)</span>
                </div>
                <div id="mcRegimeGrid" class="macro-regime-grid"></div>
                <p class="macro-note" style="font-size: 11px;">Padrões históricos frequentes, não regras absolutas. Correlações mudam em cenários eleitorais ou choques fiscais.</p>
            </div>

            <!-- Bloco 4: "E se…?" Mapa de Reações & Conexão com Ações B3 -->
            <div id="macroSecEse" class="macro-section">
                <div class="macro-panel" style="margin-bottom: 16px;">
                    <div class="macro-panel-head">
                        <div>
                            <span class="macro-kicker">E SE…? · MAPA DE TRANSMISSÃO MACRO</span>
                            <h3>Como cada choque macro chega aos ativos da B3</h3>
                        </div>
                        <span class="macro-src-badge">REAÇÃO TÍPICA EDUCACIONAL</span>
                    </div>

                    <div class="macro-grid-tx">
                        <div id="mcTxEvents" class="macro-tx-list"></div>
                        <div style="border: 1px solid var(--border); border-radius: 12px; padding: 16px; background: rgba(255,255,255,0.02);">
                            <div id="mcTxHead" style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-start; gap: 10px; padding-bottom: 12px; border-bottom: 1px solid var(--border);"></div>
                            <div id="mcTxFlow"></div>
                            <div class="macro-grid-2" style="margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--border);">
                                <div>
                                    <span class="macro-kicker">👁️ O QUE OBSERVAR</span>
                                    <ul id="mcTxWatch" style="margin: 6px 0 0 16px; padding: 0; font-size: 12px; color: var(--text-muted); line-height: 1.55;"></ul>
                                </div>
                                <div>
                                    <span class="macro-kicker orange">⚠️ QUANDO A REGRA FALHA</span>
                                    <p id="mcTxFail" class="macro-note" style="margin-top: 6px;"></p>
                                </div>
                            </div>
                            <div class="macro-ticker-links" id="mcTxTickerLinks"></div>
                        </div>
                    </div>
                </div>

                <div class="macro-panel">
                    <div class="macro-panel-head">
                        <div>
                            <span class="macro-kicker">TABELA-RESUMO · CLIQUE NUMA LINHA PARA SIMULAR</span>
                            <h3>Matriz Rápida de Sensibilidade</h3>
                        </div>
                        <span class="macro-src-badge">▲ sobe · ▼ cai · ● ambíguo</span>
                    </div>
                    <div class="macro-table-wrap">
                        <table class="macro-table" style="min-width: 660px;">
                            <thead id="mcTxThead"></thead>
                            <tbody id="mcTxTbody"></tbody>
                        </table>
                    </div>
                </div>
            </div>

            <!-- Bloco 5: Receitas e Despesas do Governo Central vs. Dívida/PIB (%) -->
            <div id="macroSecFiscal" class="macro-panel macro-section">
                <div class="macro-panel-head">
                    <div>
                        <span class="macro-kicker green">POLÍTICA FISCAL · TESOURO NACIONAL (RTN) &amp; BCB</span>
                        <h3>Receitas e Despesas do Governo Central vs. Dívida/PIB (%)</h3>
                    </div>
                    <div style="display: flex; flex-wrap: wrap; gap: 10px; align-items: center;">
                        <div class="macro-live-pill" id="mcFiscalSyncBadge" title="Sincronizado diariamente às 03:00 BRT via GitHub Actions + Cloud Firestore">
                            <span class="macro-live-dot"></span>
                            <span id="mcFiscalSyncText">Sincronizado · Firebase Firestore (03:00 BRT)</span>
                        </div>
                        <div class="period-selector" style="padding: 2px;" id="mcFiscalPeriodBtns">
                            <button type="button" class="period-btn" onclick="MacroModule.setFiscalRange(5, this)">5A</button>
                            <button type="button" class="period-btn" onclick="MacroModule.setFiscalRange(10, this)">10A</button>
                            <button type="button" class="period-btn" onclick="MacroModule.setFiscalRange(20, this)">20A</button>
                            <button type="button" class="period-btn active" onclick="MacroModule.setFiscalRange(0, this)">MÁX (2003–2026)</button>
                        </div>
                    </div>
                </div>

                <div class="macro-kpi-strip" style="margin-top: 8px; margin-bottom: 16px;">
                    <div class="macro-kpi-chip" style="border-color: rgba(16, 185, 129, 0.35); background: rgba(16, 185, 129, 0.06);">
                        <span class="lbl">Receita Total (MM12M)</span>
                        <strong id="mcFiscalKpiRec" style="color: #10b981;">R$ -- bi</strong>
                        <small id="mcFiscalKpiRecSub">Deflacionado IPCA</small>
                    </div>
                    <div class="macro-kpi-chip" style="border-color: rgba(239, 68, 68, 0.35); background: rgba(239, 68, 68, 0.06);">
                        <span class="lbl">Despesa Primária (MM12M)</span>
                        <strong id="mcFiscalKpiDesp" style="color: #ef4444;">R$ -- bi</strong>
                        <small id="mcFiscalKpiDespSub">Deflacionado IPCA</small>
                    </div>
                    <div class="macro-kpi-chip" id="mcFiscalKpiPrimCard">
                        <span class="lbl">Resultado Primário</span>
                        <strong id="mcFiscalKpiPrim">R$ -- bi / mês</strong>
                        <small id="mcFiscalKpiPrimSub">Balanço Fiscal Mensal</small>
                    </div>
                    <div class="macro-kpi-chip copom">
                        <span class="lbl">Dívida Bruta / PIB</span>
                        <strong id="mcFiscalKpiDiv" style="color: #f59e0b;">--%</strong>
                        <small id="mcFiscalKpiDivSub">Série Encadeada FMI &amp; DBGG BCB</small>
                    </div>
                </div>

                <div style="position: relative; width: 100%; height: 390px;">
                    <canvas id="chartMacroFiscal"></canvas>
                </div>

                <p class="macro-note" id="mcFiscalFooterNote" style="margin-top: 12px; padding-top: 10px; border-top: 1px solid var(--border); font-family: var(--font-mono); font-size: 11px;">
                    Fonte: Tesouro Transparente (RTN - Série Histórica Mensal IPCA) e Banco Central do Brasil (SGS 4537 / 13762) · Valores mensais em média móvel de 12 meses corrigidos pelo IPCA (escala base constante 2003 de 0 a 80 bi e valores equivalentes atuais no tooltip).
                </p>
            </div>
        </div>


        <!-- =====================================================================
        ABA 5: Entradas > IFR (Estratégia Quantitativa & Rastreador Diário)
        ===================================================================== -->
        <div id="tabIfrContent">

            <!-- Selo de Conciliação Contábil Diária -->
            <div class="ifr-conciliacao-bar" id="ifrConciliacaoBar">
                <div class="ifr-conciliacao-left">
                    <span class="ifr-conciliacao-badge ok" id="ifrConciliacaoBadge">✅ Conciliado</span>
                    <span class="ifr-conciliacao-eq" id="ifrConciliacaoEq">NAV = Caixa + Valor de Mercado das Ações</span>
                </div>
                <div class="ifr-conciliacao-right">
                    <span id="ifrConciliacaoResiduo">Resíduo: R$ 0,00</span>
                    <span>•</span>
                    <span id="ifrConciliacaoHash" style="font-family: 'JetBrains Mono', monospace;">Hash: --</span>
                </div>
            </div>

            <!-- KPIs Contábeis no Topo (6 Blocos) -->
            <div class="ifr-kpi-grid ifr-kpi-grid-6" id="ifrKpiGrid">
                <div class="ifr-kpi-card">
                    <div class="ifr-kpi-title">
                        <span>Patrimônio Total (NAV)</span>
                        <span>🏦</span>
                    </div>
                    <div class="ifr-kpi-val" id="kpiIfrNav">R$ --</div>
                    <div class="ifr-kpi-sub" id="kpiIfrNavSub">Inicial: R$ 50.000,00</div>
                    <div class="ifr-kpi-micro" id="kpiIfrNavSplit">Resultado: -- · Aportes: --</div>
                </div>

                <div class="ifr-kpi-card">
                    <div class="ifr-kpi-title">
                        <span>Caixa Livre (D+0)</span>
                        <span>💵</span>
                    </div>
                    <div class="ifr-kpi-val" id="kpiIfrCaixa">R$ --</div>
                    <div class="ifr-kpi-sub" id="kpiIfrCaixaSub">Comprometido: R$ 0,00 · A receber: R$ 0,00</div>
                    <div class="ifr-kpi-micro" id="kpiIfrCaixaMov">Hoje: +R$ 0,00 / -R$ 0,00</div>
                </div>

                <div class="ifr-kpi-card">
                    <div class="ifr-kpi-title">
                        <span>Capital Investido</span>
                        <span>💼</span>
                    </div>
                    <div class="ifr-kpi-val" id="kpiIfrAllocated">R$ --</div>
                    <div class="ifr-kpi-sub" id="kpiIfrPositionsCount">(0 posições · 0% do NAV)</div>
                    <div class="ifr-kpi-micro" id="kpiIfrCostSub">Custo de aquisição: R$ --</div>
                </div>

                <div class="ifr-kpi-card">
                    <div class="ifr-kpi-title">
                        <span>Resultado Líquido</span>
                        <span>💰</span>
                    </div>
                    <div class="ifr-kpi-val" id="kpiIfrTotalProfit">R$ --</div>
                    <div class="ifr-kpi-sub" id="kpiIfrProfitBreakdown">Realiz: -- · Não Realiz: -- · Prov: --</div>
                    <div class="ifr-kpi-micro" id="kpiIfrDayResult">Resultado hoje: -- (Taxas: R$ 0,00)</div>
                </div>

                <div class="ifr-kpi-card">
                    <div class="ifr-kpi-title">
                        <span>Rentabilidade (Cota vs IBOV)</span>
                        <span>📈</span>
                    </div>
                    <div class="ifr-kpi-val" id="kpiIfrRentAcum">--%</div>
                    <div class="ifr-kpi-sub" id="kpiIfrRentSub">Dia: -- · Mês: -- · IBOV: --</div>
                    <div class="ifr-kpi-micro" id="kpiIfrDrawdownSub">Max Drawdown: --</div>
                </div>

                <div class="ifr-kpi-card">
                    <div class="ifr-kpi-title">
                        <span>Eficiência &amp; Radar</span>
                        <span>🎯</span>
                    </div>
                    <div class="ifr-kpi-val" id="kpiIfrWinRate">--%</div>
                    <div class="ifr-kpi-sub" id="kpiIfrScoreText">(0 Gains · 0 Stops)</div>
                    <div class="ifr-kpi-micro" id="kpiIfrProfitFactor">PF: -- · Radar IFR&lt;30: <strong id="kpiIfrRadarCount" style="color:#38bdf8;">0 Ações</strong></div>
                </div>
            </div>

            <!-- Gráfico de Evolução Patrimonial -->
            <div class="ifr-chart-card" id="ifrChartCard">
                <div class="ifr-chart-header">
                    <div>
                        <div class="ifr-chart-title">
                            📈 Curva de Evolução Patrimonial
                            <span class="ifr-chart-badge" id="ifrPatrimonioCurrentBadge">Patrimônio: R$ --</span>
                        </div>
                        <div style="font-size: 13px; color: var(--text-muted); margin-top: 4px;">
                            Fechamento contábil diário imutável desde 02/01/2026 com aportes mensais de R$ 500,00, proventos e marcação a mercado B3.
                        </div>
                    </div>
                    <div style="display:flex; align-items:center; gap:12px; flex-wrap:wrap;">
                        <div class="ifr-view-toggle">
                            <button class="ifr-view-btn active" id="btnIfrChartNav" onclick="IfrModule.setChartMode('nav', this)">💰 Patrimônio (R$)</button>
                            <button class="ifr-view-btn" id="btnIfrChartTwr" onclick="IfrModule.setChartMode('twr', this)">📊 Cota % vs IBOV</button>
                        </div>
                        <div style="font-size: 12px; color: var(--text-muted); font-family: 'JetBrains Mono', monospace;" id="ifrSyncStatusText">
                            🟢 Sincronizado com Firebase Firestore
                        </div>
                    </div>
                </div>
                <div class="ifr-chart-container">
                    <canvas id="chartIfrEvolucao"></canvas>
                </div>

                <!-- Linha do Tempo Operacional -->
                <div class="ifr-timeline-wrapper">
                    <div class="ifr-timeline-bar-header">
                        <div class="ifr-timeline-title">
                            <span>📍 Linha do Tempo Operacional &amp; Contábil</span>
                            <span class="ifr-timeline-count" id="ifrTimelineCount">0 Eventos</span>
                            <span class="ifr-timeline-sub">Clique em qualquer evento para navegar ao trade ou inspecionar o dia</span>
                        </div>
                        <div class="ifr-timeline-legend" id="ifrTimelineLegend">
                            <button type="button" class="ifr-legend-item" data-ev-type="COMPRA" onclick="IfrModule.toggleEventType('COMPRA', this)" title="Clique para ligar/desligar bolinhas de Compra"><span class="ifr-legend-dot dot-buy"></span>Compra</button>
                            <button type="button" class="ifr-legend-item" data-ev-type="GAIN" onclick="IfrModule.toggleEventType('GAIN', this)" title="Clique para ligar/desligar bolinhas de Gain"><span class="ifr-legend-dot dot-gain"></span>Gain</button>
                            <button type="button" class="ifr-legend-item" data-ev-type="STOP" onclick="IfrModule.toggleEventType('STOP', this)" title="Clique para ligar/desligar bolinhas de Stop"><span class="ifr-legend-dot dot-stop"></span>Stop</button>
                            <button type="button" class="ifr-legend-item" data-ev-type="PROVENTO" onclick="IfrModule.toggleEventType('PROVENTO', this)" title="Clique para ligar/desligar bolinhas de Provento"><span class="ifr-legend-dot dot-prov"></span>Provento</button>
                            <button type="button" class="ifr-legend-item" data-ev-type="APORTE" onclick="IfrModule.toggleEventType('APORTE', this)" title="Clique para ligar/desligar bolinhas de Aporte"><span class="ifr-legend-dot dot-aporte"></span>Aporte</button>
                            <button type="button" class="ifr-legend-item" data-ev-type="EVENTO_SOCIETARIO" onclick="IfrModule.toggleEventType('EVENTO_SOCIETARIO', this)" title="Clique para ligar/desligar bolinhas de Evento Societário"><span class="ifr-legend-dot dot-corp"></span>Ev. Societário</button>
                        </div>
                    </div>
                    <div class="ifr-timeline-scroll" id="ifrTimelineScroll">
                        <!-- Pílulas operacionais geradas dinamicamente -->
                    </div>
                </div>
            </div>

            <!-- Barra de Filtros e Alternador Compacto vs Conforto -->
            <div class="ifr-toolbar">
                <div class="ifr-filter-group">
                    <button class="ifr-filter-btn active" onclick="IfrModule.setFilter('TODOS', this)">🌐 Todos</button>
                    <button class="ifr-filter-btn" onclick="IfrModule.setFilter('E1', this)">🟢 Em Andamento 1/3</button>
                    <button class="ifr-filter-btn" onclick="IfrModule.setFilter('E2', this)">🟡 Preço Médio 2/3</button>
                    <button class="ifr-filter-btn" onclick="IfrModule.setFilter('E3', this)">🟠 Alerta 3/3</button>
                    <button class="ifr-filter-btn" onclick="IfrModule.setFilter('GAIN', this)">🟢 Encerrados (Gain)</button>
                    <button class="ifr-filter-btn" onclick="IfrModule.setFilter('STOP', this)">🔴 Encerrados (Stop)</button>
                </div>

                <div style="display:flex; align-items:center; gap: 12px; flex-wrap: wrap;">
                    <div style="position:relative;">
                        <input type="text" id="ifrSearchInput" placeholder="Buscar ticker..." oninput="IfrModule.onSearch(this.value)" style="padding: 7px 12px 7px 30px; border-radius: 8px; border: 1px solid var(--border); background: rgba(255,255,255,0.04); color: var(--text-main); font-size: 13px; outline: none; width: 140px;">
                        <span style="position:absolute; left:10px; top:50%; transform:translateY(-50%); font-size:12px; color:var(--text-muted);">🔍</span>
                    </div>

                    <div class="ifr-view-toggle">
                        <button class="ifr-view-btn" id="btnIfrViewCompact" onclick="IfrModule.setViewMode('compact', this)">📱 Compacto</button>
                        <button class="ifr-view-btn active" id="btnIfrViewComfort" onclick="IfrModule.setViewMode('comfort', this)">🖥️ Conforto</button>
                    </div>
                </div>
            </div>

            <!-- Lista de Cards de Operações -->
            <div class="ifr-trades-list" id="ifrTradesList">
                <!-- Renderizado dinamicamente por IfrModule -->
            </div>

            <!-- Painel Contábil: Posições & Concentração + Decomposição do NAV & Mensal -->
            <div class="ifr-accounting-grid">
                <div class="ifr-panel-card">
                    <div class="ifr-panel-header">
                        <div class="ifr-panel-title">💼 Capital Investido &amp; Concentração por Ativo</div>
                        <span class="ifr-panel-sub" id="ifrPosicoesResumo">0 posições</span>
                    </div>
                    <div class="ifr-table-wrap">
                        <table class="ifr-table">
                            <thead>
                                <tr>
                                    <th>Ativo</th>
                                    <th class="num">Qtd</th>
                                    <th class="num">PM</th>
                                    <th class="num">Atual</th>
                                    <th class="num">Custo</th>
                                    <th class="num">Mercado</th>
                                    <th class="num">% NAV</th>
                                    <th class="num">Não Realizado</th>
                                </tr>
                            </thead>
                            <tbody id="ifrPosicoesTableBody"></tbody>
                        </table>
                    </div>
                </div>

                <div class="ifr-panel-card">
                    <div class="ifr-panel-header">
                        <div class="ifr-panel-title">⚖️ Explicação da Variação do NAV &amp; Mensal vs IBOV</div>
                        <span class="ifr-panel-sub" id="ifrDeltaNavDiaSub">Variação diária conciliada</span>
                    </div>
                    <div class="ifr-delta-box" id="ifrDeltaNavBox"></div>
                    <div class="ifr-table-wrap" style="margin-top: 14px;">
                        <table class="ifr-table">
                            <thead>
                                <tr>
                                    <th>Mês</th>
                                    <th class="num">Carteira</th>
                                    <th class="num">IBOV</th>
                                    <th class="num">Alpha</th>
                                    <th class="num">Aportes</th>
                                    <th class="num">NAV Fim</th>
                                </tr>
                            </thead>
                            <tbody id="ifrMensalTableBody"></tbody>
                        </table>
                    </div>
                </div>
            </div>

            <!-- Livro Diário & Auditoria Contábil -->
            <div class="ifr-panel-card ifr-audit-card" id="ifrAuditCard">
                <div class="ifr-panel-header">
                    <div>
                        <div class="ifr-panel-title">📒 Livro Diário &amp; Auditoria Contábil</div>
                        <div class="ifr-panel-sub" id="ifrAuditSummaryText">Lançamentos imutáveis encadeados por hash SHA-256</div>
                    </div>
                    <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                        <select id="ifrLedgerTypeFilter" onchange="IfrModule.renderLedger()" class="ifr-select">
                            <option value="TODOS">Todos os Lançamentos</option>
                            <option value="COMPRA">Compras</option>
                            <option value="VENDA">Vendas</option>
                            <option value="PROVENTO">Proventos / JCP</option>
                            <option value="RENDIMENTO_CDI">Rendimento 90% CDI</option>
                            <option value="APORTE">Aportes</option>
                            <option value="EVENTO_SOCIETARIO">Eventos Societários</option>
                        </select>
                        <input type="text" id="ifrLedgerSearch" placeholder="Ticker ou data..." oninput="IfrModule.renderLedger()" class="ifr-input-sm">
                        <button class="ifr-filter-btn" onclick="IfrModule.exportAuditCsv()">📥 Exportar CSV</button>
                    </div>
                </div>
                <div class="ifr-day-inspector" id="ifrDayInspector" style="display:none;"></div>
                <div class="ifr-table-wrap" style="max-height: 360px; overflow-y: auto;">
                    <table class="ifr-table">
                        <thead>
                            <tr>
                                <th>Data</th>
                                <th>Tipo</th>
                                <th>Ativo</th>
                                <th>Descrição</th>
                                <th class="num">Qtd</th>
                                <th class="num">Preço</th>
                                <th class="num">Valor (R$)</th>
                                <th class="num">Caixa Depois</th>
                                <th class="num">Dia</th>
                            </tr>
                        </thead>
                        <tbody id="ifrLedgerTableBody"></tbody>
                    </table>
                </div>
            </div>

        </div>

        <!-- =====================================================================
        ABA 6: APRENDA A INVESTIR (/aprenda) — Tutorial Interativo
        ===================================================================== -->
        <div id="tabLearnContent" style="display: none;">
            <!-- Hero & Progresso -->
            <div class="learn-hero-card">
                <div class="learn-hero-grid">
                    <div class="learn-hero-copy">
                        <span class="learn-kicker">ACADEMIA VALOR DAS AÇÕES · METODOLOGIA P/L + ROE</span>
                        <h2 class="learn-hero-title">Aprenda a encontrar ações descontadas na Bolsa</h2>
                        <p class="learn-hero-sub">
                            Descubra como utilizar indicadores fundamentalistas e dados históricos para identificar empresas que podem estar sendo negociadas abaixo de seu valuation histórico.
                        </p>
                    </div>
                    <div class="learn-progress-panel">
                        <div class="learn-progress-head">
                            <span>Seu Progresso no Tutorial</span>
                            <strong id="learnProgressCount">0 de 6 módulos (0%)</strong>
                        </div>
                        <div class="learn-progress-track">
                            <div class="learn-progress-fill" id="learnProgressBarFill" style="width: 0%;"></div>
                        </div>
                        <div class="learn-progress-hint" id="learnProgressHint">
                            Comece pelo Módulo 1 ou escolha qualquer aula abaixo.
                        </div>
                        <div class="learn-progress-actions">
                            <button type="button" class="learn-btn-primary" id="btnLearnContinue" onclick="TutorialModule.continueCourse()">
                                ▶ Iniciar Curso
                            </button>
                            <button type="button" class="learn-btn-ghost" id="btnLearnReset" onclick="TutorialModule.resetProgress()" title="Reiniciar todo o progresso das aulas">
                                ↺ Reiniciar
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Grade dos 6 Módulos -->
            <div class="learn-section-block">
                <div class="learn-section-header">
                    <div>
                        <span class="learn-kicker">TRILHA PRÁTICA NO DASHBOARD</span>
                        <h3>6 Módulos Interativos</h3>
                    </div>
                    <span class="learn-section-note">O guia destaca os gráficos e filtros reais do sistema enquanto você aprende.</span>
                </div>
                <div class="learn-modules-grid" id="learnModulesGrid">
                    <!-- Preenchido dinamicamente por TutorialModule.renderLearnHome() -->
                </div>
            </div>

            <!-- Grandes Investidores ("Nos Ombros de Gigantes") -->
            <div class="learn-section-card">
                <div class="learn-section-header">
                    <div>
                        <span class="learn-kicker">FUNDAMENTAÇÃO CLÁSSICA · VALUE &amp; FACTOR INVESTING</span>
                        <h3>Grandes Investidores que Usam esta Filosofia</h3>
                    </div>
                    <span class="learn-section-note">Inspiração teórica da literatura financeira mundial</span>
                </div>
                <div class="learn-mentors-grid">
                    <div class="learn-mentor-card">
                        <div class="learn-mentor-top">
                            <strong>Benjamin Graham</strong>
                            <span class="learn-mentor-tag">Módulos 2 e 4</span>
                        </div>
                        <p class="learn-mentor-quote">“A margem de segurança é sempre dependente do preço pago.”</p>
                        <p class="learn-mentor-desc">Pai do Value Investing. Defende exigir desconto relevante (25% a 50%) sobre o múltiplo histórico para proteger contra erros de projeção.</p>
                        <span class="learn-mentor-pillar">Pilar: Margem de Segurança (P/L)</span>
                    </div>
                    <div class="learn-mentor-card">
                        <div class="learn-mentor-top">
                            <strong>Warren Buffett &amp; Munger</strong>
                            <span class="learn-mentor-tag">Módulo 3</span>
                        </div>
                        <p class="learn-mentor-quote">“É muito melhor comprar uma empresa maravilhosa a um preço justo do que uma empresa justa a um preço maravilhoso.”</p>
                        <p class="learn-mentor-desc">Priorizam negócios com vantagem competitiva medida por retorno consistente sobre o patrimônio líquido (ROE &gt; 15%).</p>
                        <span class="learn-mentor-pillar">Pilar: Qualidade &amp; ROE &gt; 15%</span>
                    </div>
                    <div class="learn-mentor-card">
                        <div class="learn-mentor-top">
                            <strong>Joel Greenblatt</strong>
                            <span class="learn-mentor-tag">Módulo 6</span>
                        </div>
                        <p class="learn-mentor-quote">“Compre empresas boas (alto retorno sobre o capital) quando estiverem baratas (baixo múltiplo de lucro).”</p>
                        <p class="learn-mentor-desc">Criador da Fórmula Mágica (Gotham Capital), demonstrou o poder estatístico de combinar exatamente P/L baixo + ROE alto.</p>
                        <span class="learn-mentor-pillar">Pilar: Fórmula P/L + ROE</span>
                    </div>
                    <div class="learn-mentor-card">
                        <div class="learn-mentor-top">
                            <strong>John Neff</strong>
                            <span class="learn-mentor-tag">Módulos 2, 5 e 6</span>
                        </div>
                        <p class="learn-mentor-quote">“O mercado exagera tanto no pessimismo quanto no otimismo; compre na compressão do múltiplo.”</p>
                        <p class="learn-mentor-desc">À frente do Fundo Windsor por 31 anos, comprava empresas sólidas com P/L comprimido vs. média e dividendos, vendendo na expansão.</p>
                        <span class="learn-mentor-pillar">Pilar: Reversão à Média + Proventos</span>
                    </div>
                </div>
            </div>

            <!-- Painel Duplo: Estudo de Caso ABEV3 + Simulador de Fundo /ifr -->
            <div class="learn-dual-grid">
                <!-- Estudo de Caso ABEV3 -->
                <div class="learn-section-card learn-case-card">
                    <div class="learn-section-header" style="margin-bottom: 12px;">
                        <div>
                            <span class="learn-kicker" style="color: var(--accent-yellow);">ESTUDO DE CASO · EXEMPLO HISTÓRICO DA CAPTURA</span>
                            <h3>ABEV3 — Diagnóstico pela Metodologia</h3>
                        </div>
                        <span class="learn-badge-soft">Referência didática (não é cotação atual)</span>
                    </div>

                    <div class="learn-case-metrics">
                        <div class="learn-metric-chip"><span>Preço Ref.</span><strong>R$ 15,79</strong></div>
                        <div class="learn-metric-chip"><span>P/L Atual</span><strong>15,57x</strong></div>
                        <div class="learn-metric-chip"><span>P/L Médio 24m</span><strong>14,24x</strong></div>
                        <div class="learn-metric-chip"><span>ROE</span><strong style="color: var(--accent-green);">18,0%</strong></div>
                        <div class="learn-metric-chip"><span>LPA Aprox.</span><strong>R$ 1,01</strong></div>
                    </div>

                    <div class="learn-case-zones">
                        <div class="learn-zone-box entry">
                            <span class="zone-lbl">P/L de Entrada (Média × 0,75)</span>
                            <strong>10,68x → R$ 10,84</strong>
                            <small>Preço estimado com desconto de 25% sobre P/L médio de 14,24x</small>
                        </div>
                        <div class="learn-zone-box exit">
                            <span class="zone-lbl">P/L de Saída (Média × 1,25)</span>
                            <strong>17,80x → ~R$ 17,98</strong>
                            <small>Preço estimado em zona de prêmio (+25% sobre P/L médio)</small>
                        </div>
                    </div>

                    <div class="learn-case-conclusion">
                        <strong>Conclusão didática:</strong> A empresa atende ao filtro de qualidade (<strong>ROE 18% &gt; 15%</strong>), mas <strong>não atende ao critério de desconto no P/L</strong> (15,57x está acima do P/L de entrada de 10,68x).
                    </div>

                    <div class="learn-case-live-strip" id="learnCaseLiveAbcv3">
                        <!-- Preenchido com dados reais de DATA['ABEV3'] se disponível -->
                    </div>

                    <div class="learn-card-footer-actions">
                        <button type="button" class="learn-btn-primary" onclick="TutorialModule.startModule(2)">▶ Ver ABEV3 no Guia Interativo</button>
                        <button type="button" class="learn-btn-ghost" onclick="TutorialModule.openCaseStudyDetail()">Abrir ABEV3 nos Gráficos ↗</button>
                    </div>
                </div>

                <!-- Simulador de Fundo Sistemático /ifr -->
                <div class="learn-section-card learn-ifr-card">
                    <div class="learn-section-header" style="margin-bottom: 12px;">
                        <div>
                            <span class="learn-kicker" style="color: var(--accent-green);">LABORATÓRIO VIVO NO DASHBOARD (/ifr)</span>
                            <h3>⚡ Simulador de Fundo Sistemático</h3>
                        </div>
                        <span class="learn-badge-soft ok">Conciliado Diariamente</span>
                    </div>

                    <p class="learn-ifr-desc">
                        Quer acompanhar a metodologia rodando com contabilidade real? A aba <strong>Entradas &gt; IFR</strong> (<code>/ifr</code>) simula um fundo sistemático que só abre posição quando o <strong>P/L atual está abaixo do P/L médio de 2 anos</strong> em conjunto com sinal técnico de sobrevenda (<code>IFR(21) &lt; 30</code>).
                    </p>

                    <div class="learn-case-metrics" style="grid-template-columns: repeat(auto-fit, minmax(125px, 1fr));">
                        <div class="learn-metric-chip"><span>Patrimônio (NAV)</span><strong id="learnIfrNav">R$ --</strong></div>
                        <div class="learn-metric-chip"><span>Rentabilidade Cota</span><strong id="learnIfrRent">--%</strong></div>
                        <div class="learn-metric-chip"><span>Trades Encerrados</span><strong id="learnIfrTrades">--</strong></div>
                    </div>

                    <div class="learn-case-conclusion" style="border-left-color: var(--accent-blue);">
                        <strong>Contabilidade Auditada:</strong> Capital inicial de <strong>R$ 50.000,00</strong> + aportes mensais de <strong>R$ 500,00</strong>, validando diariamente a equação <code>NAV = Caixa + Valor de Mercado das Ações</code>, com registro de proventos e livro-razão completo.
                    </div>

                    <div class="learn-card-footer-actions">
                        <button type="button" class="learn-btn-primary" onclick="TutorialModule.startModule(6, 1)">▶ Guiar-me no Fundo /ifr</button>
                        <button type="button" class="learn-btn-ghost" onclick="switchAppTab('ifr')">Explorar Aba /ifr ↗</button>
                    </div>
                </div>
            </div>

            <!-- Vitrine Comercial Premium (Sem bloqueios nesta v1) -->
            <div class="learn-premium-card">
                <div class="learn-premium-head">
                    <div>
                        <span class="learn-kicker" style="color: var(--accent-orange);">EVOLUÇÃO DA PLATAFORMA · EM BREVE NO PREMIUM</span>
                        <h3>Automatize sua busca por ações descontadas</h3>
                        <p>O tutorial e todas as ferramentas atuais são 100% gratuitos e sem bloqueios. Em breve, uma assinatura Premium trará automação completa da metodologia:</p>
                    </div>
                    <button type="button" class="learn-btn-premium" id="btnLearnPremiumInterest" onclick="TutorialModule.registerPremiumInterest()">
                        ✨ Tenho Interesse no Premium
                    </button>
                </div>
                <div class="learn-premium-grid">
                    <div class="learn-premium-item"><strong>🏆 Ranking Avançado</strong><span>Lista automática das ações mais descontadas no P/L com filtro de ROE.</span></div>
                    <div class="learn-premium-item"><strong>🎛️ Filtros Personalizados</strong><span>Combine múltiplos limites de P/L, ROE, Dividend Yield e setores.</span></div>
                    <div class="learn-premium-item"><strong>🔔 Alertas de Oportunidades</strong><span>Aviso automático quando uma ação entrar na sua zona de desconto.</span></div>
                    <div class="learn-premium-item"><strong>👁️ Acompanhamento</strong><span>Watchlist dedicada com distância percentual até o preço de entrada.</span></div>
                    <div class="learn-premium-item"><strong>📜 Histórico de Sinais</strong><span>Registro das oportunidades que atingiram desconto de 25% ou 50%.</span></div>
                    <div class="learn-premium-item"><strong>📊 Backtest da Metodologia</strong><span>Simule retornos históricos ajustando critérios de entrada e saída.</span></div>
                    <div class="learn-premium-item"><strong>💼 Gestão de Carteira</strong><span>Controle preço médio, metas de P/L de saída e proventos recebidos.</span></div>
                </div>
            </div>

            <!-- Disclaimer Educacional -->
            <div class="learn-disclaimer">
                ⚖️ <strong>Aviso Educacional:</strong> Todo o conteúdo deste tutorial é estritamente educacional e baseado em dados históricos públicos (B3 / CVM). Preços estimados dependem do Lucro por Ação utilizado e não representam garantias, previsões ou recomendações de compra ou venda de valores mobiliários.
            </div>
        </div>

        <!-- ABA 0: LANDING PAGE (/) -->
        <div id="tabHomeContent" style="display: none;">
            <style>
                .lp-wrap { max-width: 1100px; margin: 0 auto; padding: 24px 0 48px; }
                body.mode-expanded .lp-wrap { max-width: 100%; }
                body.mode-compact .lp-wrap { max-width: 960px; }
                .lp-badge { display: inline-flex; align-items: center; gap: 8px; padding: 6px 14px; border-radius: 9999px; border: 1px solid rgba(16, 185, 129, 0.3); background: rgba(16, 185, 129, 0.08); color: var(--accent-green); font-size: 0.78rem; font-weight: 600; }
                .lp-badge-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--accent-green); }
                .lp-hero { text-align: center; padding: 36px 0 28px; }
                .lp-h1 { font-size: clamp(2rem, 4vw, 3.25rem); line-height: 1.12; font-weight: 700; letter-spacing: -0.03em; color: var(--text-main); margin: 18px auto 16px; max-width: 22ch; text-wrap: balance; }
                .lp-sub { font-size: 1.0625rem; line-height: 1.65; color: var(--text-muted); max-width: 58ch; margin: 0 auto 28px; text-wrap: pretty; }
                .lp-cta { display: inline-flex; align-items: center; justify-content: center; gap: 8px; padding: 14px 28px; border-radius: 12px; border: none; background: var(--accent-green); color: #06281c; font: inherit; font-size: 1rem; font-weight: 700; cursor: pointer; transition: transform 0.15s ease, filter 0.15s ease; }
                .lp-cta:hover { transform: translateY(-1px); filter: brightness(1.08); }
                .lp-proof-line { margin-top: 12px; font-size: 0.8rem; color: var(--text-muted); }
                .lp-preview { background: var(--card-bg); border: 1px solid var(--border); border-radius: 18px; padding: 22px 24px; margin: 28px auto 0; max-width: 920px; box-shadow: 0 18px 40px -20px rgba(0,0,0,0.45); text-align: left; }
                .lp-preview-top { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; padding-bottom: 16px; border-bottom: 1px solid var(--border); }
                .lp-kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 18px; }
                @media (max-width: 768px) { .lp-kpis { grid-template-columns: repeat(2, 1fr); } }
                .lp-kpi { background: var(--bg); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px; }
                .lp-kpi-label { font-size: 0.75rem; color: var(--text-muted); }
                .lp-kpi-val { font-family: 'JetBrains Mono', monospace; font-size: 1.375rem; font-weight: 700; color: var(--text-main); margin-top: 4px; }
                .lp-tagline { margin: 44px 0; padding: 36px 24px; border-top: 1px solid var(--border); border-bottom: 1px solid var(--border); text-align: center; }
                .lp-tagline p { font-size: clamp(1.25rem, 2.5vw, 1.75rem); font-weight: 600; color: var(--text-main); max-width: 34ch; margin: 0 auto; text-wrap: balance; }
                .lp-grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 44px; }
                .lp-grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 44px; }
                @media (max-width: 768px) { .lp-grid-2, .lp-grid-3 { grid-template-columns: 1fr; } }
                .lp-card { background: var(--card-bg); border: 1px solid var(--border); border-radius: 16px; padding: 22px 24px; }
                .lp-card h3 { margin: 0 0 8px; font-size: 1.0625rem; font-weight: 600; color: var(--text-main); text-wrap: balance; }
                .lp-card p { margin: 0; font-size: 0.92rem; line-height: 1.6; color: var(--text-muted); text-wrap: pretty; }
                .lp-sec-head { margin-bottom: 18px; }
                .lp-sec-head h2 { margin: 0 0 6px; font-size: 1.5rem; font-weight: 700; color: var(--text-main); letter-spacing: -0.02em; text-wrap: balance; }
                .lp-sec-head p { margin: 0; font-size: 0.95rem; color: var(--text-muted); text-wrap: pretty; }
                .lp-faq { display: grid; gap: 12px; margin-bottom: 44px; }
                .lp-final { text-align: center; padding: 36px 24px; background: var(--card-bg); border: 1px solid var(--border); border-radius: 18px; }
                .lp-final h2 { margin: 0 0 10px; font-size: 1.75rem; font-weight: 700; color: var(--text-main); text-wrap: balance; }
                .lp-final p { margin: 0 0 22px; font-size: 0.98rem; color: var(--text-muted); text-wrap: pretty; }
            </style>
            <div class="lp-wrap">
                <section class="lp-hero">
                    <span class="lp-badge"><span class="lp-badge-dot"></span> Dados oficiais B3 e CVM atualizados às 19h30</span>
                    <h1 class="lp-h1">Compre ações descontadas sem depender de achismo</h1>
                    <p class="lp-sub">Compare o P/L atual de cada empresa da B3 com a própria média histórica de 24 meses, filtre por ROE acima de 15% e acompanhe sinais objetivos de entrada e saída.</p>
                    <button type="button" class="lp-cta" onclick="switchAppTab('detail')">Acessar o Dashboard Gratuito</button>
                    <div class="lp-proof-line">Cobertura de 99,65% do Ibovespa, além de IFNC, Seguros e Rastreador IFR&lt;30.</div>

                    <div class="lp-preview">
                        <div class="lp-preview-top">
                            <div style="display:flex; align-items:center; gap:10px;">
                                <span style="font-family:'JetBrains Mono',monospace; font-weight:700; padding:4px 10px; border-radius:8px; background:rgba(255,255,255,0.06); color:var(--text-main);">ABEV3</span>
                                <span style="font-size:0.9rem; color:var(--text-muted);">Ambev S.A. · Exemplo de leitura</span>
                            </div>
                            <div style="display:flex; gap:8px; font-family:'JetBrains Mono',monospace; font-size:0.75rem;">
                                <span style="padding:4px 10px; border-radius:9999px; background:rgba(16,185,129,0.14); color:var(--accent-green);">ROE 18,4%</span>
                                <span style="padding:4px 10px; border-radius:9999px; background:rgba(245,158,11,0.14); color:var(--accent-orange);">Desconto 27% vs. 24m</span>
                            </div>
                        </div>
                        <div class="lp-kpis">
                            <div class="lp-kpi"><div class="lp-kpi-label">P/L Atual</div><div class="lp-kpi-val">12,4x</div></div>
                            <div class="lp-kpi"><div class="lp-kpi-label">P/L Médio (24m)</div><div class="lp-kpi-val">17,0x</div></div>
                            <div class="lp-kpi"><div class="lp-kpi-label">Gatilho de Entrada</div><div class="lp-kpi-val" style="color:var(--accent-green);">12,7x</div></div>
                            <div class="lp-kpi"><div class="lp-kpi-label">Alvo de Saída</div><div class="lp-kpi-val" style="color:var(--accent-blue);">21,2x</div></div>
                        </div>
                    </div>
                </section>

                <div class="lp-tagline">
                    <p>Preço é o que você paga. Múltiplo histórico é o que mostra se está barato de verdade.</p>
                </div>

                <div class="lp-grid-2">
                    <div class="lp-card" style="border-color:rgba(239,68,68,0.28);">
                        <h3>O problema: olhar só a cotação engana</h3>
                        <p>Uma ação que caiu 30% pode continuar cara se o lucro encolheu junto. Sem o histórico de P/L, P/VP e ROE ajustado por proventos e grupamentos, você compra no escuro.</p>
                    </div>
                    <div class="lp-card" style="border-color:rgba(16,185,129,0.28);">
                        <h3>A solução: contexto fundamentalista em segundos</h3>
                        <p>Cruzamos os demonstrativos da CVM com as cotações da B3, calculamos os múltiplos diários e destacamos quando uma empresa rentável entra em zona de desconto.</p>
                    </div>
                </div>

                <div class="lp-sec-head">
                    <h2>Decisões mais rápidas com dados auditáveis</h2>
                    <p>Tudo o que você precisa para analisar a bolsa brasileira em uma única tela.</p>
                </div>
                <div class="lp-grid-3">
                    <div class="lp-card">
                        <h3>Heatmap de Desconto</h3>
                        <p><strong style="color:var(--text-main);">Encontre oportunidades em segundos:</strong> visualize empresas com P/L abaixo da própria média histórica e variação negativa no período.</p>
                    </div>
                    <div class="lp-card">
                        <h3>Rastreador IFR&lt;30</h3>
                        <p><strong style="color:var(--text-main);">Disciplina automatizada:</strong> acompanhe entradas e saídas com contabilidade diária, trava contra grupamentos e histórico completo.</p>
                    </div>
                    <div class="lp-card">
                        <h3>Macro e Ciclos</h3>
                        <p><strong style="color:var(--text-main);">Leitura completa do ciclo:</strong> compare múltiplos da bolsa com a curva de juros do Tesouro, Selic, Fed e resultado fiscal.</p>
                    </div>
                </div>

                <div class="lp-sec-head">
                    <h2>Como funciona na prática</h2>
                </div>
                <div class="lp-grid-3">
                    <div class="lp-card">
                        <span style="font-family:'JetBrains Mono',monospace; font-size:0.8rem; font-weight:700; color:var(--accent-green);">01</span>
                        <h3 style="margin-top:8px;">Filtre pelo Heatmap</h3>
                        <p>Identifique rapidamente ações com P/L baixo e desconto relevante em relação à média de 24 meses.</p>
                    </div>
                    <div class="lp-card">
                        <span style="font-family:'JetBrains Mono',monospace; font-size:0.8rem; font-weight:700; color:var(--accent-green);">02</span>
                        <h3 style="margin-top:8px;">Valide a qualidade</h3>
                        <p>Confirme se o ROE segue acima de 15% e verifique o histórico de lucros, proventos e eventos societários.</p>
                    </div>
                    <div class="lp-card">
                        <span style="font-family:'JetBrains Mono',monospace; font-size:0.8rem; font-weight:700; color:var(--accent-green);">03</span>
                        <h3 style="margin-top:8px;">Defina entrada e saída</h3>
                        <p>Use os cenários de valuation e o rastreador IFR para saber exatamente onde comprar e onde realizar lucro.</p>
                    </div>
                </div>

                <div class="lp-sec-head">
                    <h2>Perguntas frequentes</h2>
                </div>
                <div class="lp-faq">
                    <div class="lp-card">
                        <h3>De onde vêm os dados do dashboard?</h3>
                        <p>Todas as cotações e eventos societários vêm da B3, os demonstrativos financeiros vêm da CVM e os indicadores macroeconômicos vêm do Banco Central e Tesouro Transparente.</p>
                    </div>
                    <div class="lp-card">
                        <h3>Com que frequência os números são atualizados?</h3>
                        <p>O pipeline principal roda todos os dias úteis às 19h30 (horário de Brasília), com janelas extras ao longo do dia para a curva de juros e dados macro.</p>
                    </div>
                    <div class="lp-card">
                        <h3>O acesso ao dashboard exige cadastro ou cartão?</h3>
                        <p>Não. Você pode explorar os múltiplos históricos, índices e a academia interativa gratuitamente, sem cadastro prévio.</p>
                    </div>
                </div>

                <div class="lp-final">
                    <h2>Analise sua próxima ação com dados reais hoje mesmo</h2>
                    <p>Acesso imediato ao histórico completo de P/L, ROE, Heatmap e Rastreador IFR.</p>
                    <button type="button" class="lp-cta" onclick="switchAppTab('detail')">Acessar o Dashboard Gratuito</button>
                </div>
            </div>
        </div>

        <!-- ABA 7: CICLOS ECONÔMICOS (FED & SELIC NA B3) -->
        <div id="tabCyclesContent" style="display: none;">
            <style>
                .cycles-wrap { max-width: 100%; width: 100%; margin: 0 auto; padding: 12px 0 36px; }
                body.mode-expanded .cycles-grid { grid-template-columns: repeat(3, 1fr); }
                @media (max-width: 1024px) { body.mode-expanded .cycles-grid { grid-template-columns: 1fr 1fr; } }
                .cycles-head { margin-bottom: 24px; }
                .cycles-tag { display: inline-flex; align-items: center; gap: 6px; font-size: 0.75rem; font-weight: 600; padding: 5px 12px; border-radius: 9999px; border: 1px solid var(--border); color: var(--text-muted); background: rgba(255,255,255,0.03); letter-spacing: 0.01em; }
                .cycles-title { font-size: 1.875rem; line-height: 2.25rem; font-weight: 700; margin: 12px 0 6px; color: var(--text-main); letter-spacing: -0.025em; text-wrap: balance; }
                .cycles-sub { color: var(--text-muted); font-size: 0.95rem; line-height: 1.6; margin: 0; max-width: 68ch; text-wrap: pretty; }
                .cycles-sec-title { font-size: 1.125rem; line-height: 1.75rem; font-weight: 600; margin: 28px 0 12px; color: var(--text-main); display: flex; align-items: center; gap: 8px; letter-spacing: -0.01em; text-wrap: balance; }
                .cycles-card { background: var(--card-bg); border: 1px solid var(--border); border-radius: 16px; padding: 22px 24px; margin-bottom: 16px; box-shadow: 0 8px 24px -12px rgba(0, 0, 0, 0.35); transition: border-color 0.2s ease; }
                .cycles-card:hover { border-color: rgba(255, 255, 255, 0.14); }
                .cycles-card p { margin: 0 0 10px; color: var(--text-main); font-size: 0.9375rem; line-height: 1.6; text-wrap: pretty; }
                .cycles-card p:last-child { margin-bottom: 0; }
                .cycles-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
                @media (max-width: 768px) { .cycles-grid { grid-template-columns: 1fr; } }
                .cycles-tabs { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 14px; }
                .cycles-tabs button { flex: 1 1 140px; padding: 10px 14px; border: 1px solid var(--border); background: rgba(255,255,255,0.02); color: var(--text-main); border-radius: 12px; cursor: pointer; font: inherit; font-size: 0.875rem; font-weight: 600; transition: all 0.2s ease; }
                .cycles-tabs button:hover { border-color: var(--accent-blue); background: rgba(56, 189, 248, 0.06); }
                .cycles-tabs button.on { border-color: var(--accent-blue); background: rgba(56, 189, 248, 0.14); color: var(--accent-blue); box-shadow: 0 0 0 1px rgba(56, 189, 248, 0.2); }
                .cycles-buy h3 { color: var(--accent-green); margin: 0 0 12px; font-size: 1rem; font-weight: 600; }
                .cycles-sell h3 { color: var(--accent-red); margin: 0 0 12px; font-size: 1rem; font-weight: 600; }
                .cycles-list { list-style: none; padding: 0; margin: 0; }
                .cycles-item { margin: 0 0 14px; padding-bottom: 12px; border-bottom: 1px solid var(--border); }
                .cycles-item:last-child { margin-bottom: 0; padding-bottom: 0; border-bottom: none; }
                .cycles-item b { display: block; color: var(--text-main); font-size: 0.9375rem; font-weight: 600; }
                .cycles-item span.m { display: block; color: var(--text-muted); font-size: 0.84rem; margin: 4px 0 8px; line-height: 1.5; text-wrap: pretty; }
                .cycles-chip { display: inline-flex; align-items: center; gap: 4px; font-family: 'JetBrains Mono', monospace; font-size: 0.75rem; font-weight: 600; padding: 4px 10px; margin: 3px 5px 0 0; border-radius: 9999px; border: 1px solid var(--border); background: var(--bg); color: var(--text-muted); }
                .cycles-chip-link { cursor: pointer; color: var(--accent-blue); border-color: rgba(56, 189, 248, 0.4); background: rgba(56, 189, 248, 0.08); transition: all 0.18s ease; text-decoration: none; }
                .cycles-chip-link:hover { background: var(--accent-blue); color: #090a0f; transform: translateY(-1px); }
                .cycles-big { font-family: 'JetBrains Mono', monospace; font-size: 1.75rem; line-height: 2.1rem; font-weight: 700; margin: 8px 0 6px; color: var(--text-main); letter-spacing: -0.02em; }
                .cycles-sel-row { display: flex; gap: 14px; flex-wrap: wrap; margin: 14px 0; }
                .cycles-sel-row label { flex: 1 1 210px; font-size: 0.85rem; color: var(--text-muted); font-weight: 600; }
                .cycles-sel-row select { width: 100%; margin-top: 6px; padding: 10px 12px; border-radius: 12px; border: 1px solid var(--border); background: var(--bg); color: var(--text-main); font: inherit; }
                .cycles-note { background: var(--bg); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px; font-size: 0.9rem; line-height: 1.55; color: var(--text-main); }
                .cycles-warn { border-left: 3px solid var(--accent-orange); font-size: 0.86rem; color: var(--text-muted); }
                #cyclesChart { width: 100%; height: auto; display: block; margin-bottom: 12px; }
                .cycles-range { width: 100%; accent-color: var(--accent-blue); cursor: pointer; margin: 8px 0 12px; }
            </style>

            <div class="cycles-wrap">
                <div class="cycles-head" style="display:grid; grid-template-columns: 1.4fr 1fr; gap:20px; align-items:end; margin-bottom:28px;">
                    <div>
                        <span class="cycles-tag">Educacional · Não é recomendação</span>
                        <h2 class="cycles-title">Ciclo Econômico do Fed e Setores na B3</h2>
                        <p class="cycles-sub">Como a política monetária dos EUA e a Selic movem a rotação setorial. Clique em qualquer ticker destacado (<span style="color:var(--accent-blue);">↗</span>) para abrir o resumo fundamentalista em <strong>/detalhes</strong>.</p>
                    </div>
                    <div class="cycles-grid" style="gap:12px;">
                        <div class="cycles-card" style="margin-bottom:0; padding:16px 18px;">
                            <span class="cycles-tag">Fed · EUA</span>
                            <p class="cycles-big" id="cyclesFedRateVal" style="margin:8px 0 2px;">3,75% – 4,00%</p>
                            <p style="color:var(--text-muted); font-size:0.78rem; margin:0;">Fed Funds Rate</p>
                        </div>
                        <div class="cycles-card" style="margin-bottom:0; padding:16px 18px;">
                            <span class="cycles-tag">Selic · Brasil</span>
                            <p class="cycles-big" id="cyclesSelicRateVal" style="margin:8px 0 2px;">13,75% a.a.</p>
                            <p style="color:var(--text-muted); font-size:0.78rem; margin:0;" id="cyclesSelicSubText">Sincronizada com Macro</p>
                        </div>
                    </div>
                </div>

                <div class="cycles-card" id="cyclesAiBanner" style="border-color: rgba(56, 189, 248, 0.35); background: rgba(56, 189, 248, 0.05);">
                    <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:8px; margin-bottom:8px;">
                        <span class="cycles-tag" style="color:var(--accent-blue); border-color:rgba(56,189,248,0.4);">Diagnóstico Atual do Brasil</span>
                        <span id="cyclesAiSource" style="font-size:11.5px; color:var(--text-muted);">--</span>
                    </div>
                    <div style="font-size:1.125rem; font-weight:600; color:var(--text-main); letter-spacing:-0.01em;" id="cyclesAiTitle">Analisando ciclo atual...</div>
                    <p id="cyclesAiJust" style="color:var(--text-muted); font-size:0.9rem; margin-top:6px;"></p>
                </div>

                <div class="cycles-sec-title">Curva Interativa do Ciclo</div>
                <div class="cycles-card">
                    <svg id="cyclesChart" viewBox="0 0 800 340" role="img" aria-label="Curva do ciclo econômico com as quatro fases"></svg>
                    <label for="cyclesSlider" style="font-size:0.86rem; color:var(--text-muted); font-weight:600;">Arraste para percorrer o ciclo:</label>
                    <input id="cyclesSlider" class="cycles-range" type="range" min="0" max="100" value="12">
                    <label style="display:inline-flex; align-items:center; gap:7px; font-size:0.86rem; color:var(--text-muted); cursor:pointer;">
                        <input id="cyclesFedToggle" type="checkbox" checked style="accent-color:var(--accent-orange);"> Mostrar juros do Fed (defasados em relação à atividade)
                    </label>
                    <div class="cycles-tabs" id="cyclesPhaseTabs"></div>
                </div>

                <div class="cycles-card" id="cyclesPhaseInfo"></div>
                <div class="cycles-grid" id="cyclesPhaseLists"></div>

                <div class="cycles-sec-title">Simulador de Cenários: Fed e Selic</div>
                <div class="cycles-card">
                    <p>O diferencial entre as duas taxas sustenta o <strong>carry trade</strong>: investidores tomam dinheiro em dólar barato e aplicam em reais, o que tende a segurar o câmbio. Se o Fed aperta enquanto o BC brasileiro corta, esse diferencial encolhe e o real pode enfraquecer, pressionando a inflação e limitando novos cortes da Selic.</p>
                    <p><strong>Regra prática:</strong> a Selic manda no mercado doméstico (bancos, construtoras, varejo, FIIs, renda fixa). O Fed manda no dólar, no fluxo estrangeiro e nas commodities. Escolha abaixo a direção de cada uma:</p>
                    <div class="cycles-sel-row">
                        <label>Fed (EUA)
                            <select id="cyclesSelFed">
                                <option value="c">Cortando</option>
                                <option value="n" selected>Neutro / pausa</option>
                                <option value="t">Apertando</option>
                            </select>
                        </label>
                        <label>Selic (Brasil)
                            <select id="cyclesSelSelic">
                                <option value="c">Cortando</option>
                                <option value="n" selected>Neutra / pausa</option>
                                <option value="t">Subindo</option>
                            </select>
                        </label>
                    </div>
                    <div class="cycles-note" id="cyclesComboNote"></div>
                    <div class="cycles-grid" id="cyclesComboLists" style="margin-top:14px;"></div>
                </div>

                <div class="cycles-sec-title">Como funciona a transmissão para a B3</div>
                <div class="cycles-card">
                    <p>O Fed controla a taxa de juros dos EUA (<strong>Fed Funds</strong>). Juros baixos barateiam o crédito e empurram o capital para ativos de risco; juros altos fazem o contrário. A economia passa por quatro fases, e cada uma favorece setores diferentes (a chamada <strong>rotação setorial</strong>).</p>
                    <p>Para a B3 o canal principal é: <strong>Fed → dólar e juros globais → fluxo de capital estrangeiro → Ibovespa</strong>. Fed cortando e dólar fraco costumam ajudar emergentes; Fed apertando e dólar forte pressionam.</p>
                </div>

                <div class="cycles-card cycles-warn" style="margin-top:20px;">
                    <p><strong>Ressalva:</strong> O ciclo do Brasil tem lógica própria (Selic, inflação, fiscal, política). O Fed influencia, mas não manda. Os tickers exibidos são exemplos setoriais para estudo fundamentalista na plataforma e não constituem recomendação de compra ou venda.</p>
                </div>
            </div>
        </div>

        <!-- Rodapé Minimalista com Status de Atualização -->
        <footer style="margin-top: 35px; margin-bottom: 25px; display: flex; justify-content: center; align-items: center; flex-wrap: wrap; gap: 14px; font-size: 12px; color: var(--text-muted); opacity: 0.95;">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="display: inline-block; width: 8px; height: 8px; background-color: #22c55e; border-radius: 50%; box-shadow: 0 0 8px rgba(34, 197, 94, 0.7); animation: pulseGreen 2.2s infinite ease-in-out;"></span>
                <span>Última atualização: <strong style="color: var(--text-main); font-weight: 600;">__LAST_UPDATE_DATETIME__</strong></span>
            </div>
            <span style="color: var(--border-color, #222634); opacity: 0.7;">•</span>
            <!-- Botão / Badge Interativo de Auditoria de Anomalias -->
            <a id="anomalyFooterBadge" href="anomalias.html" title="Auditoria Contínua B3 & CVM" style="display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 20px; text-decoration: none; font-size: 11.5px; font-weight: 500; transition: all 0.2s ease; border: 1px solid rgba(255,255,255,0.08); background: rgba(255,255,255,0.03); color: var(--text-muted);">
                <svg id="anomalySvgIcon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink: 0; transition: all 0.3s ease;">
                    <path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/>
                    <line x1="12" y1="9" x2="12" y2="13"/>
                    <line x1="12" y1="17" x2="12.01" y2="17"/>
                </svg>
                <span id="anomalyStatusText">Auditoria</span>
            </a>
        </footer>

    </div>

    <!-- Camada Independente do Guia Interativo (Spotlight + Janela Explicativa) -->
    <div id="tutorialBackdrop" class="tutorial-backdrop" style="display: none;"></div>
    <div id="tutorialSpotlightRing" class="tutorial-spotlight-ring" style="display: none;"></div>
    <div id="tutorialPopover" class="tutorial-popover" role="dialog" aria-modal="false" aria-labelledby="tutStepTitle" style="display: none;">
        <div class="tut-pop-header">
            <div class="tut-pop-badges">
                <span class="tut-badge-mod" id="tutModuleBadge">Módulo 1 de 6</span>
                <span class="tut-badge-step" id="tutStepCounter">Passo 1 de 4</span>
            </div>
            <button type="button" class="tut-btn-close" onclick="TutorialModule.closeTour()" title="Fechar guia (progresso salvo)">✕ Fechar</button>
        </div>
        <div class="tut-pop-progress-track">
            <div class="tut-pop-progress-fill" id="tutProgressBarFill" style="width: 0%;"></div>
        </div>
        <div class="tut-pop-body">
            <h4 id="tutStepTitle">Título do Passo</h4>
            <p id="tutStepDesc">Descrição.</p>
            <div class="tut-fallback-note" id="tutFallbackNote" style="display: none;"></div>
            <div class="tut-live-data" id="tutLiveDataBox" style="display: none;"></div>
            <div class="tut-rule-box" id="tutRuleBox" style="display: none;"></div>
            <div class="tut-mentor-box" id="tutMentorBox" style="display: none;"></div>
        </div>
        <div class="tut-pop-footer">
            <div class="tut-dots" id="tutDots"></div>
            <div class="tut-actions">
                <button type="button" class="tut-btn-ghost" onclick="TutorialModule.skipModule()">Pular</button>
                <button type="button" class="tut-btn-sec" id="btnTutPrev" onclick="TutorialModule.prevStep()">← Anterior</button>
                <button type="button" class="tut-btn-pri" id="btnTutNext" onclick="TutorialModule.nextStep()">Próximo →</button>
            </div>
        </div>
    </div>

    <style>
    @keyframes pulseGreen {
        0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.7); }
        70% { transform: scale(1.15); box-shadow: 0 0 0 6px rgba(34, 197, 94, 0); }
        100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(34, 197, 94, 0); }
    }
    @keyframes pulseWarningGlow {
        0% { transform: scale(1); filter: drop-shadow(0 0 2px rgba(245, 158, 11, 0.6)); }
        50% { transform: scale(1.1); filter: drop-shadow(0 0 8px rgba(239, 68, 68, 0.95)); }
        100% { transform: scale(1); filter: drop-shadow(0 0 2px rgba(245, 158, 11, 0.6)); }
    }
    @keyframes pulseTickerAnomaly {
        0% { transform: scale(0.96); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.65); }
        50% { transform: scale(1.08); box-shadow: 0 0 10px rgba(239, 68, 68, 0.85); }
        100% { transform: scale(0.96); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.65); }
    }
    @keyframes pulseTickerWarning {
        0% { transform: scale(0.96); box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.65); }
        50% { transform: scale(1.08); box-shadow: 0 0 10px rgba(245, 158, 11, 0.85); }
        100% { transform: scale(0.96); box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.65); }
    }
    .badge-anomaly-active {
        background: rgba(239, 68, 68, 0.12) !important;
        border-color: rgba(239, 68, 68, 0.4) !important;
        color: #f87171 !important;
    }
    .badge-anomaly-active:hover {
        background: rgba(239, 68, 68, 0.22) !important;
        border-color: rgba(239, 68, 68, 0.7) !important;
    }
    .badge-anomaly-active svg {
        stroke: #ef4444 !important;
        animation: pulseWarningGlow 2s infinite ease-in-out;
    }
    .badge-anomaly-clean {
        background: rgba(34, 197, 94, 0.08) !important;
        border-color: rgba(34, 197, 94, 0.3) !important;
        color: #4ade80 !important;
    }
    .badge-anomaly-clean:hover {
        background: rgba(34, 197, 94, 0.16) !important;
    }
    .badge-anomaly-clean svg {
        stroke: #22c55e !important;
    }
    .ticker-anomaly-critical {
        display: inline-flex !important;
        animation: pulseTickerAnomaly 2s infinite ease-in-out;
        background: rgba(239, 68, 68, 0.18) !important;
        border-color: rgba(239, 68, 68, 0.6) !important;
        color: #ef4444 !important;
    }
    .ticker-anomaly-warning {
        display: inline-flex !important;
        animation: pulseTickerWarning 2.2s infinite ease-in-out;
        background: rgba(245, 158, 11, 0.18) !important;
        border-color: rgba(245, 158, 11, 0.6) !important;
        color: #f59e0b !important;
    }
    .ticker-anomaly-critical:hover, .ticker-anomaly-warning:hover {
        transform: scale(1.15) !important;
    }
    </style>

    <style>
    /* =====================================================================
       ABA 4: MACRO & JUROS (Copom, Focus, Curva DI / Tesouro, Regimes & E se?)
       ===================================================================== */
    #tabMacroContent {
        display: none;
        width: 100%;
        max-width: 100%;
        overflow-x: hidden;
        animation: fadeInTab 0.3s ease;
    }
    .macro-section {
        margin-bottom: 18px;
    }
    .macro-hero-card,
    .macro-panel {
        background: var(--card-bg);
        -webkit-backdrop-filter: var(--surface-blur);
        backdrop-filter: var(--surface-blur);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        box-shadow: var(--surface-highlight), var(--shadow-sm);
        padding: 18px 20px;
    }
    body.theme-light .macro-hero-card,
    body.theme-light .macro-panel {
        box-shadow: var(--surface-highlight), 0 1px 3px rgba(9, 9, 11, 0.05), 0 8px 24px -12px rgba(9, 9, 11, 0.08);
    }
    .macro-kicker {
        font-family: var(--font-mono);
        font-size: 10.5px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--accent-blue);
        display: inline-block;
        margin-bottom: 4px;
    }
    .macro-kicker.orange { color: var(--accent-orange); }
    .macro-kicker.green { color: var(--accent-green); }
    .macro-hero-top {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: flex-start;
        gap: 12px;
    }
    .macro-hero-title {
        font-size: 24px;
        font-weight: 800;
        letter-spacing: -0.025em;
        color: var(--text-main);
        margin: 0 0 6px 0;
    }
    .macro-hero-sub {
        font-size: 13px;
        color: var(--text-muted);
        max-width: 780px;
        line-height: 1.5;
        margin: 0;
    }
    .macro-live-pill {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 6px 12px;
        border-radius: 999px;
        font-family: var(--font-mono);
        font-size: 11px;
        font-weight: 600;
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid rgba(16, 185, 129, 0.35);
        color: #34d399;
        white-space: nowrap;
    }
    body.theme-light .macro-live-pill {
        background: rgba(21, 128, 61, 0.08);
        border-color: rgba(21, 128, 61, 0.3);
        color: #15803d;
    }
    .macro-live-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: currentColor;
        animation: pulseGreen 2.2s infinite ease-in-out;
    }
    .macro-kpi-strip {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 10px;
        margin-top: 14px;
    }
    .macro-kpi-chip {
        padding: 11px 13px;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid var(--border);
        display: flex;
        flex-direction: column;
        gap: 3px;
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .macro-kpi-chip:hover {
        transform: translateY(-2px);
        border-color: rgba(56, 189, 248, 0.45);
        box-shadow: 0 8px 20px -10px rgba(56, 189, 248, 0.28);
    }
    body.theme-light .macro-kpi-chip:hover {
        border-color: rgba(2, 132, 199, 0.45);
        box-shadow: 0 8px 20px -10px rgba(2, 132, 199, 0.22);
    }
    #tabMacroContent .chart-box:not(.fullscreen-card),
    #tabMacroContent .macro-section-card,
    #tabMacroContent .macro-panel {
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    #tabMacroContent .chart-box:not(.fullscreen-card):hover,
    #tabMacroContent .macro-section-card:hover,
    #tabMacroContent .macro-panel:hover {
        transform: translateY(-2px);
        border-color: rgba(56, 189, 248, 0.4);
        box-shadow: 0 12px 28px -14px rgba(56, 189, 248, 0.25);
    }
    body.theme-light .macro-kpi-chip {
        background: #f8fafc;
    }
    .macro-kpi-chip.highlight {
        border-color: rgba(56, 189, 248, 0.45);
        background: rgba(56, 189, 248, 0.08);
    }
    body.theme-light .macro-kpi-chip.highlight {
        border-color: rgba(2, 132, 199, 0.35);
        background: rgba(2, 132, 199, 0.06);
    }
    .macro-kpi-chip.copom {
        border-color: rgba(245, 158, 11, 0.45);
        background: rgba(245, 158, 11, 0.08);
    }
    .macro-kpi-chip span.lbl {
        font-family: var(--font-mono);
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.06em;
        color: var(--text-muted);
        text-transform: uppercase;
    }
    .macro-kpi-chip strong {
        font-family: var(--font-mono);
        font-size: 18px;
        font-weight: 800;
        color: var(--text-main);
        font-variant-numeric: tabular-nums;
    }
    .macro-kpi-chip small {
        font-size: 10.5px;
        color: var(--text-faint, var(--text-muted));
    }
    .macro-subnav {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 14px;
        padding-top: 12px;
        border-top: 1px solid var(--border);
    }
    .macro-subnav-btn {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid var(--border);
        color: var(--text-muted);
        padding: 6px 12px;
        border-radius: 8px;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.15s ease;
    }
    .macro-subnav-btn:hover {
        border-color: var(--accent-blue);
        color: var(--text-main);
    }
    body.theme-light .macro-subnav-btn {
        background: #f1f5f9;
        color: #334155;
    }
    .macro-grid-2 {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 16px;
        align-items: start;
    }
    .macro-grid-12 {
        display: grid;
        grid-template-columns: 5fr 7fr;
        gap: 18px;
        align-items: center;
    }
    .macro-grid-8-4 {
        display: grid;
        grid-template-columns: 8fr 4fr;
        gap: 18px;
        align-items: start;
    }
    .macro-grid-tx {
        display: grid;
        grid-template-columns: 4fr 8fr;
        gap: 16px;
        align-items: start;
    }
    .macro-panel-head {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        margin-bottom: 12px;
    }
    .macro-panel-head h3 {
        margin: 0;
        font-size: 16px;
        font-weight: 700;
        color: var(--text-main);
    }
    .macro-src-badge {
        font-family: var(--font-mono);
        font-size: 10px;
        color: var(--text-muted);
        padding: 3px 8px;
        border-radius: 6px;
        border: 1px solid var(--border);
        background: rgba(255, 255, 255, 0.03);
    }
    .macro-svg-box {
        background: rgba(9, 10, 15, 0.45);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 10px;
        overflow: hidden;
    }
    body.theme-light .macro-svg-box {
        background: #f8fafc;
    }
    .macro-svg-box svg {
        width: 100%;
        height: auto;
        display: block;
    }
    .macro-note {
        font-size: 12px;
        color: var(--text-muted);
        line-height: 1.55;
        margin: 10px 0 0 0;
    }
    .macro-table-wrap {
        width: 100%;
        overflow-x: auto;
        border: 1px solid var(--border);
        border-radius: 10px;
    }
    .macro-table {
        width: 100%;
        border-collapse: collapse;
        font-family: var(--font-mono);
        font-size: 12px;
        font-variant-numeric: tabular-nums;
    }
    .macro-table th {
        text-align: left;
        padding: 10px 12px;
        font-size: 10.5px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--text-muted);
        background: rgba(255, 255, 255, 0.04);
        border-bottom: 1px solid var(--border);
    }
    body.theme-light .macro-table th {
        background: #f1f5f9;
    }
    .macro-table td {
        padding: 10px 12px;
        border-bottom: 1px solid var(--border);
        color: var(--text-main);
    }
    .macro-table tr:last-child td { border-bottom: none; }
    .macro-table tr.clickable-row { cursor: pointer; transition: background 0.15s ease; }
    .macro-table tr.clickable-row:hover { background: rgba(56, 189, 248, 0.08); }
    .macro-table tr.active-row { background: rgba(56, 189, 248, 0.14); }
    .macro-pos { color: #34d399; font-weight: 700; }
    .macro-neg { color: #f87171; font-weight: 700; }
    .macro-neu { color: var(--text-muted); font-weight: 600; }
    body.theme-light .macro-pos { color: #15803d; }
    body.theme-light .macro-neg { color: #b91c1c; }

    .macro-di-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 8px;
    }
    .macro-di-card {
        padding: 10px 12px;
        border-radius: 9px;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid var(--border);
        font-family: var(--font-mono);
    }
    body.theme-light .macro-di-card { background: #f8fafc; }
    .macro-di-card strong { display: block; font-size: 13px; color: var(--text-main); }
    .macro-di-card span.dt { display: block; font-size: 10.5px; color: var(--text-muted); margin-top: 2px; }
    .macro-di-card span.du { display: block; font-size: 11px; font-weight: 700; color: var(--accent-blue); margin-top: 3px; }

    .macro-curve-kpis {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 8px;
        margin-bottom: 12px;
    }
    .macro-curve-kpi {
        padding: 10px 12px;
        border-radius: 9px;
        border: 1px solid var(--border);
        background: rgba(255, 255, 255, 0.03);
        font-family: var(--font-mono);
    }
    body.theme-light .macro-curve-kpi { background: #f8fafc; }
    .macro-curve-kpi span.lbl { display: block; font-size: 10px; color: var(--text-muted); text-transform: uppercase; }
    .macro-curve-kpi strong { display: block; font-size: 18px; margin: 2px 0; color: var(--text-main); }
    .macro-curve-kpi small { font-size: 10.5px; color: var(--text-muted); }

    .macro-bar-row {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 6px;
        font-family: var(--font-mono);
        font-size: 11px;
    }
    .macro-bar-track {
        position: relative;
        flex: 1;
        height: 10px;
        border-radius: 5px;
        background: rgba(255, 255, 255, 0.06);
        overflow: hidden;
    }
    body.theme-light .macro-bar-track { background: #e2e8f0; }

    .macro-be-bar-wrap { margin-bottom: 10px; }
    .macro-be-bar-head {
        display: flex;
        justify-content: space-between;
        font-family: var(--font-mono);
        font-size: 11px;
        margin-bottom: 4px;
    }
    .macro-be-track {
        position: relative;
        height: 14px;
        border-radius: 6px;
        background: rgba(255, 255, 255, 0.06);
        overflow: hidden;
    }
    body.theme-light .macro-be-track { background: #e2e8f0; }

    .macro-risk-scale {
        position: relative;
        height: 10px;
        border-radius: 999px;
        background: linear-gradient(90deg, #ef4444 0%, #f59e0b 50%, #10b981 100%);
        margin: 12px 0 6px 0;
    }
    .macro-risk-marker {
        position: absolute;
        top: -4px;
        width: 6px;
        height: 18px;
        border-radius: 3px;
        background: #ffffff;
        border: 2px solid #0f172a;
        transform: translateX(-50%);
        transition: left 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .macro-regime-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 10px;
        margin-top: 14px;
    }
    .macro-tx-list {
        display: flex;
        flex-direction: column;
        gap: 6px;
    }
    .macro-tx-btn {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 10px 12px;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid var(--border);
        border-left: 4px solid transparent;
        text-align: left;
        cursor: pointer;
        color: var(--text-main);
        transition: all 0.15s ease;
    }
    body.theme-light .macro-tx-btn { background: #f8fafc; }
    .macro-tx-btn:hover { border-color: var(--border-strong); }
    .macro-tx-btn.active {
        background: rgba(56, 189, 248, 0.12);
        border-color: rgba(56, 189, 248, 0.45);
        border-left-color: #f59e0b;
    }
    body.theme-light .macro-tx-btn.active {
        background: #0f172a;
        color: #ffffff;
    }
    .macro-tx-btn .tx-tag {
        display: block;
        font-family: var(--font-mono);
        font-size: 9.5px;
        font-weight: 700;
        color: var(--accent-blue);
        letter-spacing: 0.05em;
    }
    .macro-tx-btn.active .tx-tag { color: #fbbf24; }
    .macro-tx-btn .tx-title {
        display: block;
        font-size: 12.5px;
        font-weight: 700;
        line-height: 1.25;
    }
    .macro-flow-steps {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 10px;
        margin-top: 12px;
    }
    .macro-flow-step {
        padding: 11px 12px;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid var(--border);
    }
    body.theme-light .macro-flow-step { background: #f8fafc; }
    .macro-flow-step.first { border-left: 3px solid #f59e0b; }
    .macro-flow-chips {
        display: grid;
        grid-template-columns: repeat(7, minmax(0, 1fr));
        gap: 8px;
        margin-top: 12px;
    }
    .macro-asset-chip {
        padding: 8px 6px;
        border-radius: 8px;
        border: 1px solid var(--border);
        text-align: center;
        font-family: var(--font-mono);
    }
    .macro-asset-chip.up {
        border-color: rgba(34, 197, 94, 0.45);
        background: rgba(34, 197, 94, 0.1);
    }
    .macro-asset-chip.dn {
        border-color: rgba(239, 68, 68, 0.45);
        background: rgba(239, 68, 68, 0.1);
    }
    .macro-ticker-links {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 12px;
        padding-top: 12px;
        border-top: 1px solid var(--border);
        align-items: center;
    }
    .macro-ticker-pill {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 5px 10px;
        border-radius: 8px;
        font-family: var(--font-mono);
        font-size: 11.5px;
        font-weight: 700;
        cursor: pointer;
        border: 1px solid rgba(56, 189, 248, 0.35);
        background: rgba(56, 189, 248, 0.1);
        color: var(--accent-blue);
        transition: all 0.15s ease;
    }
    .macro-ticker-pill:hover {
        transform: translateY(-1px);
        background: rgba(56, 189, 248, 0.22);
    }
    @media (max-width: 980px) {
        .macro-grid-2,
        .macro-grid-12,
        .macro-grid-8-4,
        .macro-grid-tx {
            grid-template-columns: 1fr;
        }
        .macro-flow-steps { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .macro-flow-chips { grid-template-columns: repeat(4, minmax(0, 1fr)); }
    }
    @media (max-width: 640px) {
        .macro-hero-card, .macro-panel { padding: 14px 12px; }
        .macro-hero-title { font-size: 20px; }
        .macro-di-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .macro-regime-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .macro-flow-steps { grid-template-columns: 1fr; }
        .macro-flow-chips { grid-template-columns: repeat(3, minmax(0, 1fr)); }
        .macro-tx-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }

    /* =====================================================================
       ABA 5: ENTRADAS > IFR (Estratégia Quantitativa B3 + NoSQL Firestore)
       ===================================================================== */
    @keyframes pulseIfrDot {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.4; transform: scale(0.85); }
    }

    #tabIfrContent {
        display: none;
        width: 100%;
        animation: fadeInTab 0.3s ease;
    }

    /* Grid de KPIs no Topo */
    .ifr-kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 16px;
        margin-bottom: 24px;
    }

    .ifr-kpi-card {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 20px 22px;
        position: relative;
        overflow: hidden;
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }

    .ifr-kpi-card:hover {
        transform: translateY(-2px);
        border-color: rgba(56, 189, 248, 0.4);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
    }

    .ifr-kpi-title {
        font-size: 13px;
        font-weight: 600;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.04em;
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }

    .ifr-kpi-val {
        font-size: 26px;
        font-weight: 800;
        font-family: 'JetBrains Mono', monospace;
        color: var(--text-main);
        letter-spacing: -0.02em;
        margin-bottom: 6px;
    }

    .ifr-kpi-val.pos { color: #00e676; }
    .ifr-kpi-val.neg { color: #ff3366; }

    .ifr-kpi-sub {
        font-size: 13px;
        color: var(--text-muted);
        display: flex;
        align-items: center;
        gap: 6px;
    }

    .ifr-kpi-sub .tag-up {
        color: #00e676;
        font-weight: 700;
    }

    /* Selo de Conciliação Contábil */
    .ifr-conciliacao-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        padding: 12px 18px;
        margin-bottom: 18px;
        border-radius: var(--radius);
        background: rgba(16, 185, 129, 0.08);
        border: 1px solid rgba(16, 185, 129, 0.28);
        font-size: 13px;
    }
    .ifr-conciliacao-bar.err {
        background: rgba(239, 68, 68, 0.12);
        border-color: rgba(239, 68, 68, 0.45);
    }
    .ifr-conciliacao-left, .ifr-conciliacao-right {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
    }
    .ifr-conciliacao-badge {
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 12px;
    }
    .ifr-conciliacao-badge.ok {
        background: rgba(16, 185, 129, 0.18);
        color: #10b981;
    }
    .ifr-conciliacao-badge.err {
        background: rgba(239, 68, 68, 0.2);
        color: #ef4444;
    }
    .ifr-conciliacao-eq {
        font-family: 'JetBrains Mono', monospace;
        font-size: 12.5px;
        color: var(--text-main);
    }
    .ifr-conciliacao-right {
        font-size: 12px;
        color: var(--text-muted);
    }

    .ifr-kpi-grid-6 {
        grid-template-columns: repeat(3, 1fr);
    }
    .ifr-kpi-micro {
        margin-top: 6px;
        font-size: 12px;
        color: var(--text-muted);
        font-family: 'JetBrains Mono', monospace;
        opacity: 0.9;
    }

    .ifr-timeline-legend .ifr-legend-item {
        background: rgba(255,255,255,0.04);
        border: 1px solid var(--border);
        border-radius: 999px;
        padding: 4px 10px;
        color: var(--text-main);
        font-size: 12px;
        font-family: inherit;
        cursor: pointer;
        user-select: none;
        transition: all 0.18s ease;
    }
    .ifr-timeline-legend .ifr-legend-item:hover {
        border-color: rgba(56, 189, 248, 0.55);
        transform: translateY(-1px);
    }
    .ifr-timeline-legend .ifr-legend-item.inactive {
        opacity: 0.38;
        text-decoration: line-through;
        background: transparent;
    }

    .ifr-legend-dot.dot-prov { background: #06b6d4; }
    .ifr-legend-dot.dot-aporte { background: #3b82f6; }
    .ifr-legend-dot.dot-corp { background: #a855f7; }
    .ifr-timeline-pill.pill-prov { border-color: rgba(6, 182, 212, 0.45); background: rgba(6, 182, 212, 0.10); color: #22d3ee; }
    .ifr-timeline-pill.pill-aporte { border-color: rgba(59, 130, 246, 0.45); background: rgba(59, 130, 246, 0.10); color: #60a5fa; }
    .ifr-timeline-pill.pill-corp { border-color: rgba(168, 85, 247, 0.45); background: rgba(168, 85, 247, 0.10); color: #c084fc; }
    body.theme-light .ifr-timeline-pill.pill-prov { color: #0e7490; }
    body.theme-light .ifr-timeline-pill.pill-aporte { color: #1d4ed8; }
    body.theme-light .ifr-timeline-pill.pill-corp { color: #7e22ce; }

    /* Painel Contábil & Livro Diário */
    .ifr-accounting-grid {
        display: grid;
        grid-template-columns: 1.15fr 0.85fr;
        gap: 18px;
        margin-top: 24px;
    }
    .ifr-panel-card {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 20px 22px;
    }
    .ifr-audit-card {
        margin-top: 20px;
    }
    .ifr-panel-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 14px;
    }
    .ifr-panel-title {
        font-size: 15px;
        font-weight: 700;
        color: var(--text-main);
    }
    .ifr-panel-sub {
        font-size: 12px;
        color: var(--text-muted);
    }
    .ifr-table-wrap {
        width: 100%;
        overflow-x: auto;
    }
    .ifr-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 12.5px;
    }
    .ifr-table th {
        text-align: left;
        font-weight: 600;
        color: var(--text-muted);
        padding: 8px 10px;
        border-bottom: 1px solid var(--border);
        font-size: 11.5px;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        white-space: nowrap;
    }
    .ifr-table td {
        padding: 8px 10px;
        border-bottom: 1px solid rgba(255,255,255,0.04);
        color: var(--text-main);
        white-space: nowrap;
    }
    body.theme-light .ifr-table td {
        border-bottom-color: rgba(15, 23, 42, 0.06);
    }
    .ifr-table th.num, .ifr-table td.num {
        text-align: right;
        font-family: 'JetBrains Mono', monospace;
    }
    .ifr-delta-box {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 8px;
        background: rgba(255,255,255,0.02);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 12px;
        font-size: 12px;
    }
    .ifr-delta-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
    }
    .ifr-delta-row span { color: var(--text-muted); }
    .ifr-delta-row strong { font-family: 'JetBrains Mono', monospace; }
    .ifr-day-inspector {
        margin-bottom: 14px;
        padding: 12px 16px;
        border-radius: 10px;
        background: rgba(56, 189, 248, 0.08);
        border: 1px solid rgba(56, 189, 248, 0.3);
        font-size: 12.5px;
    }
    .ifr-select, .ifr-input-sm {
        padding: 6px 10px;
        border-radius: 8px;
        border: 1px solid var(--border);
        background: rgba(255,255,255,0.04);
        color: var(--text-main);
        font-size: 12.5px;
        outline: none;
    }
    body.theme-light .ifr-select, body.theme-light .ifr-input-sm {
        background: #f8fafc;
    }
    .ifr-tag-tipo {
        display: inline-block;
        padding: 2px 7px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
    }
    .ifr-tag-COMPRA { background: rgba(16, 185, 129, 0.15); color: #10b981; }
    .ifr-tag-VENDA { background: rgba(245, 158, 11, 0.15); color: #f59e0b; }
    .ifr-tag-PROVENTO { background: rgba(6, 182, 212, 0.15); color: #06b6d4; }
    .ifr-tag-APORTE, .ifr-tag-APORTE_INICIAL { background: rgba(59, 130, 246, 0.15); color: #3b82f6; }
    .ifr-tag-EVENTO_SOCIETARIO { background: rgba(168, 85, 247, 0.15); color: #a855f7; }

    @media (max-width: 1100px) {
        .ifr-kpi-grid-6 { grid-template-columns: repeat(2, 1fr); }
        .ifr-accounting-grid { grid-template-columns: 1fr; }
    }
    @media (max-width: 640px) {
        .ifr-kpi-grid-6 { grid-template-columns: 1fr; }
        .ifr-delta-box { grid-template-columns: 1fr; }
        .ifr-timeline-legend {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }
    }

    /* Card do Gráfico de Evolução Patrimonial */
    .ifr-chart-card {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 22px 24px;
        margin-bottom: 24px;
    }

    .ifr-chart-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        margin-bottom: 18px;
        border-bottom: 1px solid var(--border);
        padding-bottom: 14px;
    }

    .ifr-chart-title {
        font-size: 17px;
        font-weight: 700;
        color: var(--text-main);
        display: flex;
        align-items: center;
        gap: 10px;
    }

    .ifr-chart-badge {
        font-size: 12px;
        padding: 3px 10px;
        border-radius: 999px;
        background: rgba(0, 230, 118, 0.12);
        color: #00e676;
        border: 1px solid rgba(0, 230, 118, 0.3);
        font-family: 'JetBrains Mono', monospace;
        font-weight: 600;
    }

    .ifr-chart-container {
        position: relative;
        height: 280px;
        width: 100%;
    }

    /* Linha do Tempo Operacional (Variação 1) */
    .ifr-timeline-wrapper {
        margin-top: 18px;
        padding-top: 14px;
        border-top: 1px solid var(--border);
    }

    .ifr-timeline-bar-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 12px;
    }

    .ifr-timeline-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 13px;
        font-weight: 700;
        color: var(--text-main);
    }

    .ifr-timeline-count {
        font-size: 11px;
        padding: 2px 8px;
        border-radius: 999px;
        background: rgba(56, 189, 248, 0.12);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.3);
        font-family: 'JetBrains Mono', monospace;
        font-weight: 700;
    }

    .ifr-timeline-sub {
        font-size: 11px;
        color: var(--text-muted);
        font-weight: 400;
    }

    .ifr-timeline-legend {
        display: flex;
        align-items: center;
        gap: 14px;
        font-size: 11px;
        color: var(--text-muted);
    }

    .ifr-legend-item {
        display: inline-flex;
        align-items: center;
        gap: 5px;
    }

    .ifr-legend-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
    }

    .ifr-legend-dot.dot-buy { background: #10b981; }
    .ifr-legend-dot.dot-gain { background: #f59e0b; }
    .ifr-legend-dot.dot-stop { background: #ef4444; }

    .ifr-timeline-scroll {
        display: flex;
        align-items: center;
        gap: 8px;
        overflow-x: auto;
        padding-bottom: 8px;
        padding-top: 4px;
        scrollbar-width: thin;
        scrollbar-color: rgba(255, 255, 255, 0.15) transparent;
    }

    .ifr-timeline-scroll::-webkit-scrollbar {
        height: 6px;
    }

    .ifr-timeline-scroll::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.15);
        border-radius: 4px;
    }

    .ifr-timeline-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 11.5px;
        font-weight: 600;
        cursor: pointer;
        white-space: nowrap;
        transition: all 0.2s ease;
        border: 1px solid transparent;
        user-select: none;
        flex-shrink: 0;
    }

    .ifr-timeline-pill:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
    }

    .ifr-timeline-pill.pill-buy {
        background: rgba(16, 185, 129, 0.12);
        border-color: rgba(16, 185, 129, 0.35);
        color: #10b981;
    }

    .ifr-timeline-pill.pill-buy:hover {
        background: rgba(16, 185, 129, 0.25);
        border-color: #10b981;
    }

    .ifr-timeline-pill.pill-gain {
        background: rgba(245, 158, 11, 0.12);
        border-color: rgba(245, 158, 11, 0.4);
        color: #f59e0b;
    }

    .ifr-timeline-pill.pill-gain:hover {
        background: rgba(245, 158, 11, 0.25);
        border-color: #f59e0b;
    }

    .ifr-timeline-pill.pill-stop {
        background: rgba(239, 68, 68, 0.12);
        border-color: rgba(239, 68, 68, 0.35);
        color: #ef4444;
    }

    .ifr-timeline-pill.pill-stop:hover {
        background: rgba(239, 68, 68, 0.25);
        border-color: #ef4444;
    }

    /* Animação de destaque de pulso no trade selecionado */
    @keyframes tradeCardHighlightPulse {
        0% {
            box-shadow: 0 0 0 0 rgba(56, 189, 248, 0.8);
            border-color: #38bdf8;
        }
        50% {
            box-shadow: 0 0 0 12px rgba(56, 189, 248, 0);
            border-color: #38bdf8;
        }
        100% {
            box-shadow: 0 0 0 0 rgba(56, 189, 248, 0);
            border-color: var(--border);
        }
    }

    .highlight-trade-pulse {
        animation: tradeCardHighlightPulse 1.8s ease-out 2 !important;
        border-color: #38bdf8 !important;
    }

    /* Animações e Badges de Navegação Bidirecional (Card <-> Gráfico) */
    @keyframes chartCardPulse {
        0% {
            border-color: #38bdf8;
            box-shadow: 0 0 0 0 rgba(56, 189, 248, 0.7);
        }
        50% {
            border-color: #38bdf8;
            box-shadow: 0 0 0 10px rgba(56, 189, 248, 0);
        }
        100% {
            border-color: var(--border);
            box-shadow: 0 0 0 0 rgba(56, 189, 248, 0);
        }
    }

    .highlight-chart-pulse {
        animation: chartCardPulse 1.8s ease-out 1 !important;
        border-color: #38bdf8 !important;
    }

    @keyframes activePillPulse {
        0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(56, 189, 248, 0.8); }
        50% { transform: scale(1.08); box-shadow: 0 0 0 8px rgba(56, 189, 248, 0); }
        100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(56, 189, 248, 0); }
    }

    .active-pill-pulse {
        animation: activePillPulse 1.2s ease-out 2 !important;
        border-color: #38bdf8 !important;
    }

    .ifr-goto-chart-badge {
        font-size: 11px;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 999px;
        background: rgba(56, 189, 248, 0.12);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.35);
        cursor: pointer;
        display: inline-flex;
        align-items: center;
        gap: 4px;
        transition: all 0.2s ease;
        text-decoration: none;
    }

    .ifr-goto-chart-badge:hover {
        background: rgba(56, 189, 248, 0.25);
        border-color: #38bdf8;
        transform: translateY(-1px);
    }

    /* Suporte a Tema Claro */
    body.theme-light .ifr-timeline-scroll::-webkit-scrollbar-thumb {
        background: rgba(0, 0, 0, 0.2);
    }

    body.theme-light .ifr-timeline-pill.pill-buy {
        background: #dcfce7;
        border-color: #86efac;
        color: #15803d;
    }

    body.theme-light .ifr-timeline-pill.pill-gain {
        background: #fef3c7;
        border-color: #fde68a;
        color: #b45309;
    }

    body.theme-light .ifr-timeline-pill.pill-stop {
        background: #fee2e2;
        border-color: #fca5a5;
        color: #b91c1c;
    }

    body.theme-light .ifr-goto-chart-badge {
        background: #e0f2fe;
        color: #0284c7;
        border-color: #7dd3fc;
    }

    /* Barra de Filtros e Controles */
    .ifr-toolbar {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 14px 18px;
        margin-bottom: 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 14px;
    }

    .ifr-filter-group {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }

    .ifr-filter-btn {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 7px 14px;
        font-size: 13px;
        font-weight: 600;
        border-radius: 8px;
        border: 1px solid var(--border);
        background: rgba(255, 255, 255, 0.03);
        color: var(--text-muted);
        cursor: pointer;
        transition: all 0.2s ease;
        user-select: none;
    }

    .ifr-filter-btn:hover {
        background: rgba(255, 255, 255, 0.07);
        color: var(--text-main);
        border-color: rgba(255, 255, 255, 0.2);
    }

    .ifr-filter-btn.active {
        background: rgba(14, 165, 233, 0.2);
        border-color: #38bdf8;
        color: #ffffff;
        box-shadow: 0 0 12px rgba(56, 189, 248, 0.25);
    }

    body.theme-light .ifr-filter-btn {
        background: #f1f5f9;
        border-color: #e2e8f0;
        color: #475569;
    }

    body.theme-light .ifr-filter-btn:hover {
        background: #e2e8f0;
        color: #0f172a;
    }

    body.theme-light .ifr-filter-btn.active {
        background: #e0f2fe;
        border-color: #0284c7;
        color: #0369a1;
        box-shadow: 0 2px 6px rgba(14, 165, 233, 0.2);
    }

    .ifr-view-toggle {
        display: inline-flex;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 3px;
        gap: 4px;
    }

    .ifr-view-btn {
        border: none;
        background: transparent;
        color: var(--text-muted);
        padding: 6px 12px;
        font-size: 12px;
        font-weight: 600;
        border-radius: 6px;
        cursor: pointer;
        transition: all 0.2s ease;
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }

    .ifr-view-btn.active {
        background: #1e293b;
        color: #38bdf8;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
    }

    body.theme-light .ifr-view-btn.active {
        background: #ffffff;
        color: #0284c7;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
    }

    /* Cards e Linhas de Operações */
    .ifr-trades-list {
        display: flex;
        flex-direction: column;
        gap: 14px;
    }

    .ifr-trade-card {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 18px 24px;
        display: grid;
        grid-template-columns: 260px 1fr 240px;
        align-items: center;
        gap: 24px;
        transition: all 0.2s ease;
        cursor: pointer;
    }

    .ifr-trade-card:hover {
        border-color: rgba(56, 189, 248, 0.35);
        box-shadow: 0 6px 22px rgba(0, 0, 0, 0.2);
    }

    /* Coluna Esquerda: Ativo, Preço, P/L e IFR */
    .ifr-asset-col {
        display: flex;
        flex-direction: column;
        gap: 8px;
    }

    .ifr-asset-head {
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .ifr-asset-logo {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background: #ffffff;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 13px;
        color: #0f172a;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        flex-shrink: 0;
        letter-spacing: -0.02em;
    }

    .ifr-ticker-title {
        font-size: 18px;
        font-weight: 800;
        font-family: 'JetBrains Mono', monospace;
        color: var(--text-main);
        letter-spacing: -0.01em;
    }

    .ifr-sector-badge {
        font-size: 11px;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.08);
        color: var(--text-muted);
        border: 1px solid var(--border);
    }

    body.theme-light .ifr-sector-badge {
        background: #f1f5f9;
        color: #475569;
        border-color: #cbd5e1;
    }

    .ifr-asset-metrics {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 12px;
        font-size: 12px;
        color: var(--text-muted);
    }

    .ifr-metric-item strong {
        color: var(--text-main);
        font-family: 'JetBrains Mono', monospace;
    }

    .ifr-pill {
        padding: 2px 8px;
        border-radius: 6px;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
        font-size: 11px;
    }

    .ifr-pill.warn {
        background: rgba(245, 158, 11, 0.15);
        color: #f59e0b;
        border: 1px solid rgba(245, 158, 11, 0.35);
    }

    .ifr-pill.alert {
        background: rgba(239, 68, 68, 0.2);
        color: #ef4444;
        border: 1px solid rgba(239, 68, 68, 0.4);
        animation: pulseIfrDot 2s infinite ease-in-out;
    }

    .ifr-pill.ok {
        background: rgba(0, 230, 118, 0.15);
        color: #00e676;
        border: 1px solid rgba(0, 230, 118, 0.35);
    }

    /* Coluna Central: Visual 3-Step Progress Bar (Conforto) */
    .ifr-steps-wrap {
        display: flex;
        align-items: center;
        gap: 8px;
        width: 100%;
        position: relative;
    }

    .ifr-step-node {
        flex: 1;
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 10px 14px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 4px;
        text-align: center;
        position: relative;
        transition: all 0.2s ease;
    }

    .ifr-step-node.done {
        background: rgba(0, 230, 118, 0.08);
        border: 1.5px solid #00e676;
        box-shadow: 0 0 12px rgba(0, 230, 118, 0.15);
    }

    .ifr-step-node.pending {
        background: transparent;
        border: 1.5px dashed var(--border);
        opacity: 0.6;
    }

    .ifr-step-badge {
        font-size: 12px;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
        display: flex;
        align-items: center;
        gap: 6px;
    }

    .ifr-step-node.done .ifr-step-badge {
        color: #00e676;
    }

    .ifr-step-sub {
        font-size: 11px;
        color: var(--text-muted);
        font-family: 'JetBrains Mono', monospace;
    }

    .ifr-step-connector {
        width: 20px;
        height: 2px;
        background: var(--border);
        flex-shrink: 0;
    }

    .ifr-step-connector.done {
        background: #00e676;
        box-shadow: 0 0 6px rgba(0, 230, 118, 0.4);
    }

    /* Modo Compacto para Linhas */
    .ifr-trade-card.compact {
        padding: 14px 20px;
        grid-template-columns: 240px 1fr 220px;
        gap: 16px;
    }

    .ifr-compact-bar-wrap {
        display: flex;
        flex-direction: column;
        gap: 6px;
        width: 100%;
    }

    .ifr-compact-track {
        height: 6px;
        border-radius: 999px;
        background: var(--slider-track);
        position: relative;
        overflow: hidden;
    }

    .ifr-compact-fill {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #00e676, #00d2ff);
        transition: width 0.3s ease;
    }

    .ifr-compact-labels {
        display: flex;
        justify-content: space-between;
        font-size: 11px;
        color: var(--text-muted);
        font-family: 'JetBrains Mono', monospace;
    }

    /* Coluna Direita: Preço Médio, Alvos, Stop Geral & P&L % */
    .ifr-summary-col {
        display: flex;
        flex-direction: column;
        gap: 6px;
        text-align: right;
    }

    .ifr-summary-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 12px;
        color: var(--text-muted);
    }

    .ifr-summary-row strong {
        color: var(--text-main);
        font-family: 'JetBrains Mono', monospace;
        font-weight: 700;
    }

    .ifr-pnl-val {
        font-size: 18px;
        font-weight: 800;
        font-family: 'JetBrains Mono', monospace;
        letter-spacing: -0.01em;
        margin-top: 4px;
    }

    .ifr-pnl-val.pos { color: #00e676; }
    .ifr-pnl-val.neg { color: #ff3366; }

    @media (max-width: 1100px) {
        .ifr-kpi-grid { grid-template-columns: repeat(2, 1fr); }
        .ifr-trade-card {
            grid-template-columns: 1fr;
            gap: 18px;
        }
        .ifr-summary-col { text-align: left; }
    }

    @media (max-width: 650px) {
        .ifr-kpi-grid { grid-template-columns: 1fr; }
        .ifr-toolbar { flex-direction: column; align-items: stretch; }
    }

    /* --- Alto Contraste no Modo Claro (Tema Clean) para Entradas > IFR --- */
    .ifr-pulse-dot {
        display: inline-block;
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #00e676;
        box-shadow: 0 0 8px #00e676;
        animation: pulseIfrDot 2s infinite ease-in-out;
    }

    body.theme-light .ifr-pulse-dot {
        background: #15803d !important;
        box-shadow: 0 0 6px rgba(21, 128, 61, 0.5) !important;
    }

    body.theme-light .ifr-kpi-card {
        background: #ffffff !important;
        border-color: #cbd5e1 !important;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05) !important;
    }

    body.theme-light .ifr-kpi-card:hover {
        border-color: #0284c7 !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.08) !important;
    }

    body.theme-light .ifr-kpi-title {
        color: #475569 !important;
        font-weight: 700 !important;
    }

    body.theme-light .ifr-kpi-val {
        color: #0f172a !important;
    }

    body.theme-light .ifr-kpi-val.pos {
        color: #15803d !important; /* Verde Floresta de Alto Contraste */
    }

    body.theme-light .ifr-kpi-val.neg {
        color: #b91c1c !important; /* Vermelho Vivo Escuro */
    }

    body.theme-light .ifr-kpi-sub {
        color: #475569 !important;
    }

    body.theme-light .ifr-kpi-sub .tag-up {
        color: #15803d !important;
        font-weight: 800 !important;
    }

    body.theme-light .ifr-chart-card {
        background: #ffffff !important;
        border-color: #cbd5e1 !important;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05) !important;
    }

    body.theme-light .ifr-chart-badge {
        background: #dcfce7 !important;
        color: #15803d !important;
        border: 1px solid #86efac !important;
        font-weight: 700 !important;
    }

    body.theme-light .ifr-toolbar {
        background: #ffffff !important;
        border-color: #cbd5e1 !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03) !important;
    }

    body.theme-light #ifrSearchInput {
        background: #f8fafc !important;
        border-color: #cbd5e1 !important;
        color: #0f172a !important;
    }

    body.theme-light .ifr-trade-card {
        background: #ffffff !important;
        border-color: #cbd5e1 !important;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04) !important;
    }

    body.theme-light .ifr-trade-card:hover {
        border-color: #0284c7 !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08) !important;
    }

    body.theme-light .ifr-ticker-title {
        color: #0f172a !important;
    }

    body.theme-light .ifr-asset-metrics {
        color: #334155 !important;
    }

    body.theme-light .ifr-metric-item strong {
        color: #0f172a !important;
    }

    body.theme-light .ifr-pill.ok {
        background: #dcfce7 !important;
        color: #15803d !important;
        border: 1px solid #86efac !important;
        font-weight: 800 !important;
    }

    body.theme-light .ifr-pill.warn {
        background: #fef3c7 !important;
        color: #92400e !important;
        border: 1px solid #fcd34d !important;
        font-weight: 800 !important;
    }

    body.theme-light .ifr-pill.alert {
        background: #fee2e2 !important;
        color: #b91c1c !important;
        border: 1px solid #fca5a5 !important;
        font-weight: 800 !important;
    }

    body.theme-light .ifr-step-node {
        background: #f8fafc !important;
        border-color: #cbd5e1 !important;
    }

    body.theme-light .ifr-step-node.done {
        background: #f0fdf4 !important;
        border: 1.5px solid #15803d !important;
        box-shadow: 0 1px 5px rgba(21, 128, 61, 0.15) !important;
    }

    body.theme-light .ifr-step-node.done .ifr-step-badge {
        color: #15803d !important;
        font-weight: 800 !important;
    }

    body.theme-light .ifr-step-connector.done {
        background: #15803d !important;
        box-shadow: none !important;
    }

    body.theme-light .ifr-step-node.pending {
        background: #f8fafc !important;
        border: 1.5px dashed #94a3b8 !important;
        opacity: 0.85 !important;
    }

    body.theme-light .ifr-step-node.pending .ifr-step-badge {
        color: #475569 !important;
    }

    body.theme-light .ifr-step-sub {
        color: #334155 !important;
        font-weight: 600 !important;
    }

    body.theme-light .ifr-step-connector {
        background: #cbd5e1 !important;
    }

    body.theme-light .ifr-summary-row {
        color: #475569 !important;
    }

    body.theme-light .ifr-summary-row strong {
        color: #0f172a !important;
    }

    body.theme-light .ifr-pnl-val.pos {
        color: #15803d !important;
        font-weight: 800 !important;
    }

    body.theme-light .ifr-pnl-val.neg {
        color: #b91c1c !important;
        font-weight: 800 !important;
    }

    body.theme-light .ifr-compact-track {
        background: #e2e8f0 !important;
    }

    body.theme-light .ifr-compact-fill {
        background: linear-gradient(90deg, #15803d, #0284c7) !important;
    }

    body.theme-light .ifr-compact-labels {
        color: #334155 !important;
        font-weight: 600 !important;
    }

    /* =====================================================================
       ABA 6: APRENDA A INVESTIR (/aprenda) & GUIA INTERATIVO (SPOTLIGHT)
       ===================================================================== */
    .btn-tutorial-inline {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 4px 10px;
        font-size: 11.5px;
        font-weight: 600;
        color: var(--accent);
        background: rgba(56, 189, 248, 0.1);
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 999px;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    .btn-tutorial-inline:hover {
        background: rgba(56, 189, 248, 0.2);
        border-color: var(--accent);
    }
    body.theme-light .btn-tutorial-inline {
        color: #0369a1;
        background: rgba(2, 132, 199, 0.08);
        border-color: rgba(2, 132, 199, 0.3);
    }

    #tabLearnContent {
        width: 100%;
        max-width: 100%;
        overflow-x: hidden;
        animation: fadeInTab 0.3s ease;
        display: none;
        flex-direction: column;
        gap: 18px;
    }
    .learn-hero-card,
    .learn-section-card,
    .learn-premium-card {
        background: var(--card-bg);
        -webkit-backdrop-filter: var(--surface-blur);
        backdrop-filter: var(--surface-blur);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        box-shadow: var(--surface-highlight), var(--shadow-sm);
        padding: 20px 22px;
        margin-bottom: 18px;
    }
    .learn-section-block {
        margin-bottom: 18px;
    }
    .learn-kicker {
        display: inline-block;
        font-family: var(--font-mono);
        font-size: 10.5px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--accent);
        margin-bottom: 4px;
    }
    .learn-hero-grid {
        display: grid;
        grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr);
        gap: 20px;
        align-items: center;
    }
    .learn-hero-title {
        font-size: 24px;
        font-weight: 800;
        letter-spacing: -0.025em;
        color: var(--text-main);
        margin: 2px 0 8px 0;
        line-height: 1.25;
    }
    .learn-hero-sub {
        font-size: 13.5px;
        color: var(--text-muted);
        line-height: 1.55;
        margin: 0;
        max-width: 720px;
    }
    .learn-progress-panel {
        background: var(--inset-bg);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 16px;
        display: flex;
        flex-direction: column;
        gap: 10px;
    }
    .learn-progress-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        font-size: 12.5px;
        color: var(--text-main);
    }
    .learn-progress-head strong {
        color: var(--accent);
        font-variant-numeric: tabular-nums;
    }
    .learn-progress-track {
        width: 100%;
        height: 8px;
        border-radius: 999px;
        background: var(--border);
        overflow: hidden;
    }
    .learn-progress-fill {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #0ea5e9, #34d399);
        transition: width 0.35s ease;
    }
    .learn-progress-hint {
        font-size: 12px;
        color: var(--text-muted);
    }
    .learn-progress-actions,
    .learn-card-footer-actions {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
        margin-top: 2px;
    }
    .learn-btn-primary {
        padding: 8px 14px;
        font-size: 12.5px;
        font-weight: 600;
        color: #ffffff;
        background: linear-gradient(135deg, #0284c7, #0ea5e9);
        border: 1px solid rgba(56, 189, 248, 0.5);
        border-radius: 9px;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    .learn-btn-primary:hover {
        filter: brightness(1.08);
        transform: translateY(-1px);
    }
    .learn-btn-ghost {
        padding: 8px 12px;
        font-size: 12.5px;
        font-weight: 600;
        color: var(--text-main);
        background: var(--hover-bg);
        border: 1px solid var(--border);
        border-radius: 9px;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    .learn-btn-ghost:hover {
        border-color: var(--border-strong);
        background: rgba(255, 255, 255, 0.08);
    }
    body.theme-light .learn-btn-ghost:hover {
        background: rgba(9, 9, 11, 0.06);
    }
    .learn-section-header {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: flex-end;
        gap: 10px;
        margin-bottom: 14px;
    }
    .learn-section-header h3 {
        margin: 0;
        font-size: 17px;
        font-weight: 700;
        color: var(--text-main);
    }
    .learn-section-note {
        font-size: 12px;
        color: var(--text-muted);
    }
    .learn-modules-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 14px;
    }
    .learn-mod-card {
        background: var(--card-bg);
        -webkit-backdrop-filter: var(--surface-blur);
        backdrop-filter: var(--surface-blur);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        box-shadow: var(--surface-highlight), var(--shadow-sm);
        padding: 16px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 12px;
        transition: border-color 0.2s ease, transform 0.2s ease;
    }
    .learn-mod-card:hover {
        border-color: rgba(56, 189, 248, 0.45);
        transform: translateY(-2px);
    }
    .learn-mod-card.done {
        border-color: rgba(52, 211, 153, 0.45);
    }
    .learn-mod-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
    }
    .learn-mod-screen {
        font-size: 11px;
        font-weight: 700;
        color: var(--accent);
        font-family: var(--font-mono);
    }
    .learn-status-pill {
        font-size: 11px;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 999px;
        border: 1px solid var(--border);
        color: var(--text-muted);
        background: var(--inset-bg);
    }
    .learn-status-pill.done {
        color: #34d399;
        border-color: rgba(52, 211, 153, 0.4);
        background: rgba(16, 185, 129, 0.12);
    }
    .learn-status-pill.progress {
        color: #fbbf24;
        border-color: rgba(251, 191, 36, 0.4);
        background: rgba(245, 158, 11, 0.12);
    }
    body.theme-light .learn-status-pill.done { color: #15803d; }
    body.theme-light .learn-status-pill.progress { color: #a16207; }
    .learn-mod-title {
        font-size: 15px;
        font-weight: 700;
        color: var(--text-main);
        margin: 6px 0 4px 0;
    }
    .learn-mod-summary {
        font-size: 12.5px;
        color: var(--text-muted);
        line-height: 1.5;
        margin: 0;
    }
    .learn-mod-quote {
        font-size: 12px;
        font-style: italic;
        color: var(--text-main);
        background: var(--inset-bg);
        border: 1px solid var(--border);
        border-left: 3px solid var(--accent);
        border-radius: 8px;
        padding: 8px 10px;
        margin-top: 8px;
        line-height: 1.45;
    }
    .learn-mod-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        padding-top: 10px;
        border-top: 1px solid var(--border);
        font-size: 11.5px;
        color: var(--text-muted);
    }
    .learn-mentors-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 12px;
    }
    .learn-mentor-card {
        background: var(--inset-bg);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 14px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 8px;
    }
    .learn-mentor-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 6px;
        flex-wrap: wrap;
    }
    .learn-mentor-top strong {
        font-size: 13.5px;
        color: var(--text-main);
    }
    .learn-mentor-tag {
        font-size: 10.5px;
        font-weight: 600;
        padding: 2px 7px;
        border-radius: 999px;
        border: 1px solid var(--border);
        color: var(--text-muted);
    }
    .learn-mentor-quote {
        font-size: 12px;
        font-style: italic;
        color: var(--text-main);
        line-height: 1.45;
        margin: 0;
    }
    .learn-mentor-desc {
        font-size: 12px;
        color: var(--text-muted);
        line-height: 1.45;
        margin: 0;
    }
    .learn-mentor-pillar {
        font-size: 11.5px;
        font-weight: 700;
        color: var(--accent);
        padding-top: 4px;
    }
    .learn-dual-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 16px;
        margin-bottom: 18px;
    }
    .learn-dual-grid .learn-section-card {
        margin-bottom: 0;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 12px;
    }
    .learn-badge-soft {
        font-size: 11px;
        font-weight: 600;
        padding: 3px 9px;
        border-radius: 999px;
        border: 1px solid var(--border);
        background: var(--inset-bg);
        color: var(--text-muted);
    }
    .learn-badge-soft.ok {
        color: var(--accent-green);
        border-color: rgba(52, 211, 153, 0.4);
    }
    .learn-case-metrics {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 8px;
    }
    .learn-metric-chip {
        background: var(--inset-bg);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 9px 10px;
        display: flex;
        flex-direction: column;
        gap: 2px;
    }
    .learn-metric-chip span {
        font-size: 11px;
        color: var(--text-muted);
    }
    .learn-metric-chip strong {
        font-size: 14px;
        font-weight: 700;
        color: var(--text-main);
        font-variant-numeric: tabular-nums;
    }
    .learn-case-zones {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
    }
    .learn-zone-box {
        background: var(--inset-bg);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 11px 12px;
        display: flex;
        flex-direction: column;
        gap: 3px;
    }
    .learn-zone-box.entry { border-color: rgba(52, 211, 153, 0.4); }
    .learn-zone-box.exit { border-color: rgba(251, 146, 60, 0.4); }
    .learn-zone-box .zone-lbl { font-size: 11px; font-weight: 700; color: var(--accent-green); }
    .learn-zone-box.exit .zone-lbl { color: var(--accent-orange); }
    .learn-zone-box strong { font-size: 14.5px; color: var(--text-main); font-variant-numeric: tabular-nums; }
    .learn-zone-box small { font-size: 11.5px; color: var(--text-muted); }
    .learn-case-conclusion,
    .learn-case-live-strip {
        font-size: 12.5px;
        color: var(--text-muted);
        line-height: 1.5;
        background: var(--inset-bg);
        border: 1px solid var(--border);
        border-left: 3px solid var(--accent-yellow);
        border-radius: 9px;
        padding: 10px 12px;
    }
    .learn-case-live-strip {
        border-left-color: var(--accent-green);
        font-size: 12px;
    }
    .learn-ifr-desc {
        font-size: 12.5px;
        color: var(--text-muted);
        line-height: 1.55;
        margin: 0;
    }
    .learn-premium-head {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 14px;
        margin-bottom: 14px;
    }
    .learn-premium-head h3 { margin: 2px 0 4px 0; font-size: 18px; color: var(--text-main); }
    .learn-premium-head p { margin: 0; font-size: 12.5px; color: var(--text-muted); max-width: 720px; }
    .learn-btn-premium {
        padding: 10px 16px;
        font-size: 13px;
        font-weight: 700;
        color: #ffffff;
        background: linear-gradient(135deg, #f59e0b, #ea580c);
        border: 1px solid rgba(251, 191, 36, 0.5);
        border-radius: 10px;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    .learn-btn-premium:hover { filter: brightness(1.08); transform: translateY(-1px); }
    .learn-btn-premium.registered {
        background: linear-gradient(135deg, #16a34a, #059669);
        border-color: rgba(52, 211, 153, 0.55);
    }
    .learn-premium-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
        gap: 10px;
    }
    .learn-premium-item {
        background: var(--inset-bg);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 11px 12px;
        display: flex;
        flex-direction: column;
        gap: 4px;
    }
    .learn-premium-item strong { font-size: 12.5px; color: var(--text-main); }
    .learn-premium-item span { font-size: 11.5px; color: var(--text-muted); line-height: 1.4; }
    .learn-disclaimer {
        font-size: 12px;
        color: var(--text-muted);
        text-align: center;
        padding: 10px 14px;
        border-radius: 10px;
        border: 1px dashed var(--border);
        background: var(--inset-bg);
        line-height: 1.5;
    }

    /* Spotlight & Janela Explicativa do Guia Interativo */
    .tutorial-backdrop {
        position: fixed;
        inset: 0;
        z-index: 9990;
        background: rgba(4, 7, 15, 0.72);
        pointer-events: auto;
    }
    .tutorial-spotlight-ring {
        position: fixed;
        z-index: 9991;
        pointer-events: none;
        border-radius: 12px;
        border: 2px solid #38bdf8;
        box-shadow: 0 0 0 9999px rgba(4, 7, 15, 0.74), 0 0 24px rgba(56, 189, 248, 0.55);
        transition: top 0.25s ease, left 0.25s ease, width 0.25s ease, height 0.25s ease;
    }
    .tutorial-popover {
        position: fixed;
        z-index: 9995;
        width: 430px;
        max-width: calc(100vw - 24px);
        background: var(--glass-bg);
        -webkit-backdrop-filter: var(--glass-blur) saturate(160%);
        backdrop-filter: var(--glass-blur) saturate(160%);
        border: 1.5px solid rgba(56, 189, 248, 0.55);
        border-radius: 14px;
        box-shadow: 0 24px 60px rgba(0, 0, 0, 0.65);
        padding: 16px 18px;
        color: var(--text-main);
        display: flex;
        flex-direction: column;
        gap: 10px;
        animation: glassPopIn 0.2s ease;
    }
    body.theme-light .tutorial-popover {
        background: rgba(255, 255, 255, 0.96);
        box-shadow: 0 20px 50px rgba(15, 23, 42, 0.25);
        border-color: #0284c7;
    }
    .tut-pop-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
    }
    .tut-pop-badges {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
    }
    .tut-badge-mod {
        font-size: 11px;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 999px;
        background: #0284c7;
        color: #ffffff;
    }
    .tut-badge-step {
        font-size: 11.5px;
        font-weight: 600;
        color: var(--text-muted);
        font-variant-numeric: tabular-nums;
    }
    .tut-btn-close {
        font-size: 11.5px;
        font-weight: 600;
        padding: 4px 8px;
        border-radius: 7px;
        border: 1px solid var(--border);
        background: transparent;
        color: var(--text-muted);
        cursor: pointer;
    }
    .tut-btn-close:hover {
        color: var(--text-main);
        background: var(--hover-bg);
    }
    .tut-pop-progress-track {
        width: 100%;
        height: 4px;
        border-radius: 999px;
        background: var(--border);
        overflow: hidden;
    }
    .tut-pop-progress-fill {
        height: 100%;
        background: linear-gradient(90deg, #0ea5e9, #34d399);
        transition: width 0.25s ease;
    }
    .tut-pop-body h4 {
        margin: 0 0 6px 0;
        font-size: 15.5px;
        font-weight: 700;
        color: var(--text-main);
    }
    .tut-pop-body p {
        margin: 0;
        font-size: 12.5px;
        color: var(--text-muted);
        line-height: 1.55;
    }
    .tut-rule-box,
    .tut-mentor-box,
    .tut-live-data,
    .tut-fallback-note {
        margin-top: 8px;
        padding: 8px 10px;
        border-radius: 9px;
        font-size: 12px;
        line-height: 1.45;
        border: 1px solid var(--border);
        background: var(--inset-bg);
    }
    .tut-rule-box {
        border-left: 3px solid var(--accent-green);
        color: var(--text-main);
        font-weight: 600;
    }
    .tut-mentor-box {
        border-left: 3px solid var(--accent-yellow);
        color: var(--text-main);
    }
    .tut-live-data {
        border-left: 3px solid var(--accent);
        color: var(--text-main);
        font-family: var(--font-mono);
        font-size: 11.5px;
    }
    .tut-fallback-note {
        border-left: 3px solid var(--accent-orange);
        color: var(--accent-orange);
    }
    .tut-pop-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        padding-top: 8px;
        border-top: 1px solid var(--border);
        flex-wrap: wrap;
    }
    .tut-dots {
        display: flex;
        align-items: center;
        gap: 5px;
    }
    .tut-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--border-strong);
    }
    .tut-dot.active {
        background: var(--accent);
        transform: scale(1.25);
    }
    .tut-actions {
        display: flex;
        align-items: center;
        gap: 6px;
        margin-left: auto;
    }
    .tut-btn-ghost {
        padding: 6px 8px;
        font-size: 12px;
        color: var(--text-muted);
        background: transparent;
        border: none;
        cursor: pointer;
    }
    .tut-btn-ghost:hover { color: var(--text-main); }
    .tut-btn-sec {
        padding: 6px 10px;
        font-size: 12px;
        font-weight: 600;
        border-radius: 8px;
        border: 1px solid var(--border);
        background: var(--hover-bg);
        color: var(--text-main);
        cursor: pointer;
    }
    .tut-btn-sec:disabled {
        opacity: 0.45;
        cursor: not-allowed;
    }
    .tut-btn-pri {
        padding: 6px 12px;
        font-size: 12px;
        font-weight: 600;
        border-radius: 8px;
        border: 1px solid rgba(56, 189, 248, 0.5);
        background: #0284c7;
        color: #ffffff;
        cursor: pointer;
    }
    .tut-btn-pri:hover { filter: brightness(1.1); }

    @media (max-width: 1120px) {
        .learn-modules-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .learn-mentors-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .learn-dual-grid { grid-template-columns: minmax(0, 1fr); }
        .learn-hero-grid { grid-template-columns: minmax(0, 1fr); }
    }
    @media (max-width: 768px) {
        .app-tab-nav {
            scrollbar-width: none !important;
            -ms-overflow-style: none !important;
        }
        .app-tab-nav::-webkit-scrollbar {
            display: none !important;
        }
        .hide-mobile-xs { display: none; }
        .learn-modules-grid,
        .learn-mentors-grid,
        .learn-case-zones { grid-template-columns: minmax(0, 1fr); }
        .learn-case-metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .learn-hero-title { font-size: 20px; }
        .tutorial-popover {
            left: 8px !important;
            right: 8px !important;
            bottom: 8px !important;
            top: auto !important;
            width: auto !important;
            max-width: none !important;
            max-height: 55vh;
            overflow-y: auto;
        }
    }

    </style>

    <script>

        const DATA = __DATA_PLACEHOLDER__;
        const IFR_CACHE_DATA = __IFR_PLACEHOLDER__;
        const EARNINGS_CALENDAR = __EARNINGS_PLACEHOLDER__;
        const CORPORATE_EVENTS_MAP = __CORPORATE_EVENTS_PLACEHOLDER__;
        const EVENTS_ALL_DATA = __EVENTS_ALL_DATA_PLACEHOLDER__;
        const MACRO_DATA = __MACRO_PLACEHOLDER__;
        const MACRO_FISCAL_DATA = __MACRO_FISCAL_PLACEHOLDER__;

        // Glass Pro: tipografia e tooltips flutuantes dos gráficos alinhados ao design system (zinc-900/80 + border-zinc-800)
        function applyGlassChartTheme() {
            if (typeof Chart === 'undefined') return;
            const light = document.body.classList.contains('theme-light');
            Chart.defaults.font.family = "'Inter', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif";
            Chart.defaults.font.size = 11;
            const tt = Chart.defaults.plugins.tooltip;
            tt.backgroundColor = light ? 'rgba(255, 255, 255, 0.92)' : 'rgba(24, 24, 27, 0.88)';
            tt.borderColor = light ? '#e4e4e7' : '#27272a';
            tt.borderWidth = 1;
            tt.cornerRadius = 10;
            tt.padding = 12;
            tt.caretSize = 5;
            tt.boxPadding = 5;
            tt.usePointStyle = true;
            tt.titleColor = light ? '#09090b' : '#fafafa';
            tt.bodyColor = light ? '#3f3f46' : '#d4d4d8';
            tt.titleFont = { weight: '600', size: 12 };
            tt.bodyFont = { size: 11.5 };
            tt.titleMarginBottom = 8;
            Chart.defaults.elements.point.hoverBorderWidth = 2;
            Chart.defaults.elements.point.hoverBorderColor = light ? '#ffffff' : '#09090b';
        }
        applyGlassChartTheme();

        
        const COMPANY_DOMAINS = {
            'ABCB4': 'bancoabc.com.br', 'ABEV3': 'ambev.com.br', 'ALOS3': 'allos.co', 'ALPA4': 'alpargatas.com.br',
            'ALUP11': 'alupar.com.br', 'AMBP3': 'ambipar.com', 'ANIM3': 'animaeducacao.com.br', 'ARZZ3': 'azzas2154.com.br',
            'ASAI3': 'assai.com.br', 'AURE3': 'aurenenergia.com.br', 'AZUL4': 'voeazul.com.br', 'AZZA3': 'azzas2154.com.br',
            'B3SA3': 'b3.com.br', 'BBAS3': 'bb.com.br', 'BBDC3': 'bradesco.com.br', 'BBDC4': 'bradesco.com.br',
            'BBSE3': 'bbseguridade.com.br', 'BEEF3': 'minervafoods.com', 'BHIA3': 'casasbahia.com.br', 'BPAC11': 'btgpactual.com',
            'BPAN4': 'bancopan.com.br', 'BRAP4': 'bradespar.com', 'BRFS3': 'brf-global.com', 'BRKM5': 'braskem.com.br',
            'BRSR6': 'banrisul.com.br', 'CASH3': 'meliuz.com.br', 'CBAV3': 'cba.com.br', 'CCRO3': 'grupoccr.com.br',
            'CEAB3': 'cea.com.br', 'CIEL3': 'cielo.com.br', 'CMIG3': 'cemig.com.br', 'CMIG4': 'cemig.com.br',
            'CMIN3': 'cmin.com.br', 'COGN3': 'cogna.com.br', 'CPLE3': 'copel.com', 'CPLE6': 'copel.com',
            'CRFB3': 'carrefour.com.br', 'CSAN3': 'cosan.com.br', 'CSMG3': 'copasa.com.br', 'CSNA3': 'csn.com.br',
            'CURY3': 'cury.net', 'CVCB3': 'cvc.com.br', 'CXSE3': 'caixaseguridade.com.br', 'CYRE3': 'cyrela.com.br',
            'DASA3': 'dasa.com.br', 'DIRR3': 'direcional.com.br', 'DXCO3': 'dex.co', 'ECOR3': 'ecorodovias.com.br',
            'EGIE3': 'engie.com.br', 'ELET3': 'eletrobras.com', 'ELET6': 'eletrobras.com', 'EMBR3': 'embraer.com',
            'ENEV3': 'eneva.com.br', 'ENGI11': 'energisa.com.br', 'EQTL3': 'equatorialenergia.com.br', 'EZTC3': 'eztc.com.br',
            'FLRY3': 'fleury.com.br', 'FRAS3': 'frasle.com', 'GFSA3': 'gafisa.com.br', 'GGBR3': 'gerdau.com',
            'GGBR4': 'gerdau.com', 'GGPS3': 'gpssa.com.br', 'GMAT3': 'grupomateus.com.br', 'GOAU4': 'gerdau.com',
            'GUAR3': 'riachuelo.com.br', 'HAPV3': 'hapvida.com.br', 'HBSA3': 'hidroviasdobrasil.com', 'HYPE3': 'hypera.com.br',
            'IGTI11': 'iguatemi.com.br', 'INTB3': 'intelbras.com.br', 'IRBR3': 'irbre.com', 'ISAE4': 'isacteep.com.br',
            'ITSA3': 'itausa.com.br', 'ITSA4': 'itausa.com.br', 'ITUB3': 'itau.com.br', 'ITUB4': 'itau.com.br',
            'JBSS3': 'jbs.com.br', 'JHSF3': 'jhsf.com.br', 'JSLG3': 'jsl.com.br', 'KEPL3': 'kepler.com.br',
            'KLBN11': 'klabin.com.br', 'KLBN4': 'klabin.com.br', 'LEVE3': 'mahle.com', 'LJQQ3': 'lojasqueroquero.com.br',
            'LREN3': 'lojasrenner.com.br', 'LWSA3': 'locaweb.com.br', 'MDIA3': 'mdiasbranco.com.br', 'MGLU3': 'magazineluiza.com.br',
            'MILS3': 'mills.com.br', 'MOVI3': 'movida.com.br', 'MRFG3': 'marfrig.com.br', 'MRVE3': 'mrv.com.br',
            'MULT3': 'multiplan.com.br', 'MYPK3': 'iochpe.com.br', 'NEOE3': 'neoenergia.com', 'NTCO3': 'naturaeco.com',
            'ODPV3': 'odontoprev.com.br', 'ONCO3': 'oncoclinicas.com', 'ORVR3': 'orizonvr.com.br', 'PCAR3': 'gpabr.com',
            'PETR3': 'petrobras.com.br', 'PETR4': 'petrobras.com.br', 'PETZ3': 'petz.com.br', 'PGMN3': 'paguemenos.com.br',
            'PLPL3': 'planoeplano.com.br', 'POMO4': 'marcopolo.com.br', 'PORT3': 'wilsonsons.com.br', 'POSI3': 'meupositivo.com.br',
            'PRIO3': 'prio3.com.br', 'PSSA3': 'porto.com.br', 'QUAL3': 'qualicorp.com.br', 'RADL3': 'drogaraia.com.br',
            'RAIL3': 'rumolog.com', 'RAIZ4': 'raizen.com.br', 'RANI3': 'irani.com.br', 'RAPT4': 'rapi.com.br',
            'RDOR3': 'rededorsaoluiz.com.br', 'RECV3': 'petroreconcavo.com.br', 'RENT3': 'localiza.com', 'RRRP3': 'bravaenergia.com',
            'SANB11': 'santander.com.br', 'SANB4': 'santander.com.br', 'SAPR11': 'sanepar.com.br', 'SAPR4': 'sanepar.com.br',
            'SBFG3': 'centauro.com.br', 'SBSP3': 'sabesp.com.br', 'SIMH3': 'simpar.com.br', 'SLCE3': 'slcagricola.com.br',
            'SMFT3': 'smartfit.com.br', 'SMTO3': 'saomartinho.com.br', 'STBP3': 'santosbrasil.com.br', 'SUZB3': 'suzano.com.br',
            'TAEE11': 'taesa.com.br', 'TEND3': 'construtoratenda.com.br', 'TIMS3': 'tim.com.br', 'TOTS3': 'totvs.com',
            'TRPL4': 'isacteep.com.br', 'TTEN3': '3tentos.com.br', 'TUPY3': 'tupy.com.br', 'UGPA3': 'ultra.com.br',
            'UNIP6': 'unipar.com', 'USIM5': 'usiminas.com', 'VALE3': 'vale.com', 'VAMO3': 'vamos.com.br',
            'VBBR3': 'vibraenergia.com.br', 'VIVA3': 'vivara.com.br', 'VIVT3': 'vivo.com.br', 'VLID3': 'valid.com',
            'VULC3': 'vulcabras.com.br', 'VVEO3': 'viveo.com.br', 'WEGE3': 'weg.net', 'YDUQ3': 'yduqs.com.br'
        };

        function escHtml(v) {
            return String(v === null || v === undefined ? '' : v)
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;')
                .replace(/'/g, '&#39;');
        }

        function getHeaderBrandIconHtml(ticker, size = 38) {
            if (!ticker) return '';
            const safeTicker = escHtml(ticker);
            if (ticker === 'IBOV') return `<span class="header-brand-badge" style="display:inline-flex; align-items:center; justify-content:center; width:${size}px; height:${size}px; min-width:${size}px; border-radius:50%; background:rgba(56,189,248,0.15); border:1.5px solid rgba(56,189,248,0.4); font-size:18px; vertical-align:middle;">📊</span>`;
            if (ticker === 'IFNC') return `<span class="header-brand-badge" style="display:inline-flex; align-items:center; justify-content:center; width:${size}px; height:${size}px; min-width:${size}px; border-radius:50%; background:rgba(245,158,11,0.15); border:1.5px solid rgba(245,158,11,0.4); font-size:18px; vertical-align:middle;">🏦</span>`;
            if (ticker === 'SEGUROS') return `<span class="header-brand-badge" style="display:inline-flex; align-items:center; justify-content:center; width:${size}px; height:${size}px; min-width:${size}px; border-radius:50%; background:rgba(0,230,118,0.15); border:1.5px solid rgba(0,230,118,0.4); font-size:18px; vertical-align:middle;">🛡️</span>`;

            const cleanTicker = String(ticker).toUpperCase().replace(/[^A-Z0-9]/g, '');
            const rootTicker = cleanTicker.slice(0, 4);
            const fintzUrl = `https://raw.githubusercontent.com/thefintz/icones-b3/main/icones/${encodeURIComponent(cleanTicker)}.png`;
            const fintzRootUrl = `https://raw.githubusercontent.com/thefintz/icones-b3/main/icones/${encodeURIComponent(rootTicker)}.png`;
            const domain = COMPANY_DOMAINS[ticker] || (String(ticker).toLowerCase().replace(/[^a-z0-9.-]/g, '') + '.com.br');
            const fallbackUrl = `https://www.google.com/s2/favicons?domain=${encodeURIComponent(domain)}&sz=128`;
            const monogram = escHtml(String(ticker).slice(0, 4));

            return `<span style="position:relative; display:inline-flex; align-items:center; justify-content:center; width:${size}px; height:${size}px; min-width:${size}px; vertical-align:middle;">` +
                `<img src="${fintzUrl}" alt="${safeTicker}" class="header-brand-logo-img" ` +
                `style="width:${size}px; height:${size}px; min-width:${size}px; border-radius:50%; object-fit:contain; background:#ffffff; padding:3px; box-shadow:0 2px 8px rgba(0,0,0,0.22); border:1.5px solid var(--border); display:inline-block;" ` +
                `onerror="if(!this.dataset.fb){this.dataset.fb='1';this.src='${fintzRootUrl}';}else if(this.dataset.fb==='1'){this.dataset.fb='2';this.src='${fallbackUrl}';}else{this.style.display='none'; if(this.nextElementSibling) this.nextElementSibling.style.display='inline-flex';}">` +
                `<span class="header-brand-badge" style="display:none; align-items:center; justify-content:center; width:${size}px; height:${size}px; min-width:${size}px; border-radius:50%; background:rgba(56,189,248,0.15); border:1.5px solid rgba(56,189,248,0.35); color:var(--text-main); font-family:var(--font-mono); font-size:10px; font-weight:700;">${monogram}</span>` +
                `</span>`;
        }

        function updateHeaderSubtitle(ticker) {
            const iconEl = document.getElementById('headerBrandIcon');
            if (iconEl) {
                iconEl.innerHTML = getHeaderBrandIconHtml(ticker);
            }

            const titleEl = document.getElementById('headerTitleText');
            if (titleEl && DATA[ticker]) {
                const compName = DATA[ticker].company || '';
                titleEl.textContent = compName ? `${ticker} - ${compName}` : ticker;
            }
            const subtitleEl = document.getElementById('headerSubtitle');
            if (!subtitleEl) return;

            if (['IBOV', 'IFNC', 'SEGUROS'].includes(ticker)) {
                subtitleEl.innerHTML = '<span style="color:var(--text-muted); font-size:13px;">Índice da B3 • Métricas ponderadas e histórico consolidado</span>';
                return;
            }

            const base = (ticker || '').substring(0, 4);
            let ev = EARNINGS_CALENDAR[ticker];
            if (!ev) {
                for (const k in EARNINGS_CALENDAR) {
                    if (k.substring(0, 4) === base) {
                        ev = EARNINGS_CALENDAR[k];
                        break;
                    }
                }
            }

            if (ev && ev.date) {
                const isBefore = (ev.timing && ev.timing.toLowerCase().includes('antes'));
                const timingClass = isBefore ? 'timing-before' : 'timing-after';
                const timingLabel = ev.timing || 'Após o fechamento';
                subtitleEl.innerHTML = `<span class="earnings-badge">📅 Próximo Resultado: <strong style="color:var(--text-main); font-weight:700;">${ev.date}</strong> • <span class="timing-badge ${timingClass}">${timingLabel}</span></span>`;
            } else {
                subtitleEl.innerHTML = '<span class="earnings-badge">📅 Próximo Resultado: <span style="color:var(--text-muted); font-style:italic;">Data a confirmar</span></span>';
            }
        }


        let charts = {};

        let currentTicker = 'ITUB4';

        let currentYears = 5;

        let chartCustomLimits = {};
        let customDateStartIndex = null;
        let customDateEndIndex = null;
        let isTimeSliderActive = false;

        function updateTimeSliderFill() {
            const startInput = document.getElementById('sliderTimeStart');
            const endInput = document.getElementById('sliderTimeEnd');
            const fill = document.getElementById('fillTime');
            if (!startInput || !endInput || !fill) return;

            const min = parseFloat(startInput.min);
            const max = parseFloat(startInput.max);
            const val1 = parseFloat(startInput.value);
            const val2 = parseFloat(endInput.value);

            const pct1 = ((val1 - min) / (max - min)) * 100;
            const pct2 = ((val2 - min) / (max - min)) * 100;

            fill.style.left = `${Math.min(pct1, pct2)}%`;
            fill.style.width = `${Math.abs(pct2 - pct1)}%`;
        }

        function onTimeSliderInput(handle) {
            const d = DATA[currentTicker];
            if (!d || !d.dates || d.dates.length === 0) return;

            const startInput = document.getElementById('sliderTimeStart');
            const endInput = document.getElementById('sliderTimeEnd');
            let val1 = parseInt(startInput.value);
            let val2 = parseInt(endInput.value);

            if (handle === 'start' && val1 > val2 - 2) {
                val1 = Math.max(0, val2 - 2);
                startInput.value = val1;
            } else if (handle === 'end' && val2 < val1 + 2) {
                val2 = Math.min(d.dates.length - 1, val1 + 2);
                endInput.value = val2;
            }

            customDateStartIndex = val1;
            customDateEndIndex = val2;
            isTimeSliderActive = true;

            // Desmarca botões de período pré-definido
            document.querySelectorAll('.period-btn[onclick^="setPeriod"]').forEach(b => b.classList.remove('active'));

            updateTimeSliderFill();
            renderCharts();
            updateHeaderSubtitle(currentTicker);
            if (typeof updateEventsDrawerForTicker === 'function') updateEventsDrawerForTicker(currentTicker);
        }

        function syncTimeSliderWithData(dates, filteredStartIndex, filteredEndIndex) {
            const startInput = document.getElementById('sliderTimeStart');
            const endInput = document.getElementById('sliderTimeEnd');
            const label = document.getElementById('timeSliderLabel');
            const minDateLabel = document.getElementById('timeSliderMinDate');
            const maxDateLabel = document.getElementById('timeSliderMaxDate');
            if (!startInput || !endInput) return;

            const total = dates.length;
            startInput.min = 0;
            startInput.max = total - 1;
            endInput.min = 0;
            endInput.max = total - 1;

            startInput.value = filteredStartIndex;
            endInput.value = filteredEndIndex;

            if (minDateLabel && dates[0]) minDateLabel.textContent = dates[0];
            if (maxDateLabel && dates[total - 1]) maxDateLabel.textContent = dates[total - 1];

            const startDate = dates[filteredStartIndex] || '-';
            const endDate = dates[filteredEndIndex] || '-';
            const totalDays = (filteredEndIndex - filteredStartIndex + 1);
            if (label) {
                label.textContent = `${startDate}  ➔  ${endDate} (${totalDays} pregões)`;
            }

            updateTimeSliderFill();
        }
 // { chartId: { min: val, max: val } }



        function updateRangeFill(chartId) {

            const suffixId = chartId.replace('chart', '');

            const minInput = document.getElementById('sliderMin' + suffixId);

            const maxInput = document.getElementById('sliderMax' + suffixId);

            const fill = document.getElementById('fill' + suffixId);

            if (!minInput || !maxInput || !fill) return;



            const total = parseFloat(minInput.max) - parseFloat(minInput.min);

            if (total <= 0) return;



            const minPercent = ((parseFloat(minInput.value) - parseFloat(minInput.min)) / total) * 100;

            const maxPercent = ((parseFloat(maxInput.value) - parseFloat(minInput.min)) / total) * 100;



            fill.style.left = `${minPercent}%`;

            fill.style.width = `${Math.max(0, maxPercent - minPercent)}%`;

        }



        function onDualSliderInput(chartId, changedThumb, prefix = '', suffix = '') {

            const suffixId = chartId.replace('chart', '');

            const minInput = document.getElementById('sliderMin' + suffixId);

            const maxInput = document.getElementById('sliderMax' + suffixId);

            const valLabel = document.getElementById('sliderVal' + suffixId);

            const chart = charts[chartId];

            if (!chart || !minInput || !maxInput) return;



            let minVal = parseFloat(minInput.value);

            let maxVal = parseFloat(maxInput.value);



            // Garante que o min não ultrapasse o max e vice-versa

            if (changedThumb === 'min' && minVal > maxVal) {

                minVal = maxVal;

                minInput.value = minVal;

            } else if (changedThumb === 'max' && maxVal < minVal) {

                maxVal = minVal;

                maxInput.value = maxVal;

            }



            if (!chartCustomLimits[chartId]) chartCustomLimits[chartId] = {};

            chartCustomLimits[chartId].min = minVal;

            chartCustomLimits[chartId].max = maxVal;



            chart.options.scales.y.min = minVal;

            chart.options.scales.y.max = maxVal;

            chart.update();



            updateRangeFill(chartId);



            if (valLabel) {

                valLabel.textContent = `${prefix}${minVal.toFixed(1)}${suffix} ~ ${prefix}${maxVal.toFixed(1)}${suffix}`;

            }

        }



        function resetDualSlider(chartId, prefix = '', suffix = '') {

            const chart = charts[chartId];

            if (!chart) return;



            delete chartCustomLimits[chartId];

            delete chart.options.scales.y.min;

            delete chart.options.scales.y.max;

            chart.update();



            const suffixId = chartId.replace('chart', '');

            const minInput = document.getElementById('sliderMin' + suffixId);

            const maxInput = document.getElementById('sliderMax' + suffixId);

            const valLabel = document.getElementById('sliderVal' + suffixId);



            if (minInput && maxInput) {

                minInput.value = minInput.min;

                maxInput.value = maxInput.max;

                updateRangeFill(chartId);

            }

            if (valLabel) valLabel.textContent = 'Auto';

        }



        function setupDualSlider(chartId, values, prefix = '', suffix = '', allowNegative = false) {

            const valid = values.filter(x => x !== null && !isNaN(x));

            if (!valid.length) return;



            const minObserved = Math.min(...valid);

            const maxObserved = Math.max(...valid);

            const suffixId = chartId.replace('chart', '');

            const minInput = document.getElementById('sliderMin' + suffixId);

            const maxInput = document.getElementById('sliderMax' + suffixId);

            const valLabel = document.getElementById('sliderVal' + suffixId);



            if (!minInput || !maxInput) return;



            const sliderMin = allowNegative ? Math.floor(minObserved * 1.1) : Math.max(0, Math.floor(minObserved * 0.9));

            const sliderMax = Math.ceil(maxObserved * 1.15) || 10;

            const step = Number(((sliderMax - sliderMin) / 100).toFixed(2)) || 0.1;



            minInput.min = sliderMin;

            minInput.max = sliderMax;

            minInput.step = step;



            maxInput.min = sliderMin;

            maxInput.max = sliderMax;

            maxInput.step = step;



            if (chartCustomLimits[chartId]) {

                minInput.value = chartCustomLimits[chartId].min;

                maxInput.value = chartCustomLimits[chartId].max;

                if (valLabel) {

                    valLabel.textContent = `${prefix}${chartCustomLimits[chartId].min.toFixed(1)}${suffix} ~ ${prefix}${chartCustomLimits[chartId].max.toFixed(1)}${suffix}`;

                }

            } else {

                minInput.value = sliderMin;

                maxInput.value = sliderMax;

                if (valLabel) valLabel.textContent = 'Auto';

            }



            updateRangeFill(chartId);

        }



        function initSelect() {

            const select = document.getElementById('tickerSelect');

            const tickers = Object.keys(DATA).sort();



            // Recupera o último ticker e período salvos no localStorage (se existirem)

            const savedTicker = localStorage.getItem('fundamentalista_ticker');

            const savedYears = parseInt(localStorage.getItem('fundamentalista_years'));



            if (savedTicker && DATA[savedTicker]) {

                currentTicker = savedTicker;

            } else if (DATA['ITUB4']) {

                currentTicker = 'ITUB4';

            } else if (tickers.length > 0) {

                currentTicker = tickers[0];

            }



            if (savedYears && [1, 2, 5, 10].includes(savedYears)) {

                currentYears = savedYears;

            }



                        // Determina a data máxima mais recente negociada no banco de dados
            let latestMarketDateStr = '2000-01-01';
            Object.values(DATA).forEach(item => {
                if (item.dates && item.dates.length > 0) {
                    const lastD = item.dates[item.dates.length - 1];
                    if (lastD > latestMarketDateStr) latestMarketDateStr = lastD;
                }
            });

            // Limite de 7 dias antes do pregão mais recente
            const maxMarketDate = new Date(latestMarketDateStr);
            const cutoffTradingDate = new Date(maxMarketDate);
            cutoffTradingDate.setDate(cutoffTradingDate.getDate() - 7);
            const cutoffDateStr = cutoffTradingDate.toISOString().split('T')[0];

            // Filtra apenas tickers ativos negociados nos últimos 7 dias (mantendo sempre o IBOV no topo)
            const activeTickers = tickers.filter(t => {
                if (t === 'IBOV') return false; // adicionado manualmente no topo
                const item = DATA[t];
                if (!item || !item.dates || item.dates.length === 0) return false;
                const lastDate = item.dates[item.dates.length - 1];
                return lastDate >= cutoffDateStr;
            });

            // Coloca os índices com destaque no topo
            const indices = ['IBOV'];
            if (DATA['IFNC']) indices.push('IFNC');
            if (DATA['SEGUROS']) indices.push('SEGUROS');
            const sortedTickers = [...indices, ...activeTickers.filter(t => !['IBOV', 'IFNC', 'SEGUROS'].includes(t)).sort()];

            // Se o ticker salvo ou selecionado não estiver na lista ativa, fallback para ITUB4
            if (!sortedTickers.includes(currentTicker)) {
                currentTicker = sortedTickers.includes('ITUB4') ? 'ITUB4' : sortedTickers[0];
            }

            // Popula tanto o select oculto quanto a lista pesquisável
            sortedTickers.forEach(t => {
                if (!DATA[t]) return;
                const opt = document.createElement('option');
                opt.value = t;
                let displayLabel = `${t} - ${DATA[t].company}`;
                if (t === 'IBOV') displayLabel = `📊 IBOV - ${DATA[t].company}`;
                else if (t === 'IFNC') displayLabel = `🏦 IFNC - ${DATA[t].company}`;
                else if (t === 'SEGUROS') displayLabel = `🛡️ SEGUROS - ${DATA[t].company}`;
                opt.textContent = displayLabel;
                if (t === currentTicker) opt.selected = true;
                select.appendChild(opt);
            });

            // Inicializa o Combobox Pesquisável
            setupCombobox(sortedTickers);



            // Atualiza botões de período para refletir o último período salvo

            document.querySelectorAll('.period-btn[onclick^="setPeriod"]').forEach(b => {

                const onclickStr = b.getAttribute('onclick') || '';

                if (onclickStr.includes(`setPeriod(${currentYears}`)) {

                    b.classList.add('active');

                } else {

                    b.classList.remove('active');

                }

            });

        }



        let allAvailableTickers = [];

        function setupCombobox(tickersList) {
            allAvailableTickers = tickersList;
            const input = document.getElementById('tickerSearchInput');
            const dropdown = document.getElementById('comboboxDropdown');
            const arrow = document.getElementById('comboboxArrow');
            const select = document.getElementById('tickerSelect');

            if (!input || !dropdown) return;

            let selectedIndex = -1;

            // Define o valor inicial do input baseado no currentTicker
            updateComboboxInputValue(currentTicker);

            function updateComboboxInputValue(ticker) {
                if (!DATA[ticker]) return;
                let label = `${ticker} - ${DATA[ticker].company}`;
                if (ticker === 'IBOV') label = `📊 IBOV - ${DATA[ticker].company}`;
                else if (ticker === 'IFNC') label = `🏦 IFNC - ${DATA[ticker].company}`;
                else if (ticker === 'SEGUROS') label = `🛡️ SEGUROS - ${DATA[ticker].company}`;
                input.value = label;
            }

            function updateActiveItem(items) {
                items.forEach((it, idx) => {
                    if (idx === selectedIndex) {
                        it.classList.add('active');
                        it.scrollIntoView({ block: 'nearest' });
                    } else {
                        it.classList.remove('active');
                    }
                });
            }

            function renderDropdownItems(filterText = '') {
                const query = filterText.trim().toLowerCase();
                dropdown.innerHTML = '';
                selectedIndex = -1;

                const matches = allAvailableTickers.filter(t => {
                    if (!DATA[t]) return false;
                    if (!query) return true; // Mostra tudo se estiver vazio
                    const tUpper = t.toLowerCase();
                    const name = (DATA[t].company || '').toLowerCase();
                    return tUpper.includes(query) || name.includes(query);
                });

                if (matches.length === 0) {
                    dropdown.innerHTML = '<div class="combobox-empty">Nenhuma ação encontrada</div>';
                    return;
                }

                matches.forEach((t, idx) => {
                    const item = document.createElement('div');
                    item.className = 'combobox-item' + (t === currentTicker ? ' active' : '');
                    if (t === currentTicker) selectedIndex = idx;
                    
                    let icon = '';
                    if (t === 'IBOV') icon = '📊 ';
                    else if (t === 'IFNC') icon = '🏦 ';
                    else if (t === 'SEGUROS') icon = '🛡️ ';

                    item.innerHTML = `
                        <div style="display:flex; align-items:center;">
                            <span class="combobox-item-ticker">${icon}${t}</span>
                            <span class="combobox-item-name">${DATA[t].company}</span>
                        </div>
                    `;

                    item.addEventListener('click', () => {
                        changeTicker(t);
                        dropdown.style.display = 'none';
                        arrow.textContent = '▼';
                    });

                    item.addEventListener('mouseenter', () => {
                        selectedIndex = idx;
                        const items = dropdown.querySelectorAll('.combobox-item');
                        items.forEach((it, i) => it.classList.toggle('active', i === selectedIndex));
                    });

                    dropdown.appendChild(item);
                });

                // Se houver itens e nenhum estiver ativo por ser currentTicker, foca o primeiro
                if (selectedIndex === -1 && matches.length > 0) {
                    selectedIndex = 0;
                    const firstIt = dropdown.querySelector('.combobox-item');
                    if (firstIt) firstIt.classList.add('active');
                }
            }

            // Ao focar/clicar no input: limpa o campo e exibe a lista completa de opções
            input.addEventListener('focus', () => {
                input.value = '';
                renderDropdownItems('');
                dropdown.style.display = 'block';
                arrow.textContent = '▲';
            });

            input.addEventListener('click', () => {
                if (input.value !== '') {
                    input.value = '';
                    renderDropdownItems('');
                }
                dropdown.style.display = 'block';
                arrow.textContent = '▲';
            });

            // Ao digitar: filtra dinamicamente
            input.addEventListener('input', () => {
                dropdown.style.display = 'block';
                arrow.textContent = '▲';
                renderDropdownItems(input.value);
            });

            // Navegação por teclado: Setas Cima/Baixo, Enter e Escape
            input.addEventListener('keydown', (e) => {
                const items = dropdown.querySelectorAll('.combobox-item');
                if (dropdown.style.display !== 'block') {
                    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
                        dropdown.style.display = 'block';
                        arrow.textContent = '▲';
                        renderDropdownItems(input.value);
                        e.preventDefault();
                        return;
                    }
                }

                if (items.length > 0) {
                    if (e.key === 'ArrowDown') {
                        e.preventDefault();
                        selectedIndex = (selectedIndex + 1) % items.length;
                        updateActiveItem(items);
                    } else if (e.key === 'ArrowUp') {
                        e.preventDefault();
                        selectedIndex = (selectedIndex - 1 + items.length) % items.length;
                        updateActiveItem(items);
                    } else if (e.key === 'Enter') {
                        e.preventDefault();
                        if (selectedIndex >= 0 && selectedIndex < items.length) {
                            items[selectedIndex].click();
                        } else if (items.length > 0) {
                            items[0].click();
                        }
                        input.blur();
                    }
                }

                if (e.key === 'Escape') {
                    dropdown.style.display = 'none';
                    arrow.textContent = '▼';
                    updateComboboxInputValue(currentTicker);
                    input.blur();
                }
            });

            // Clique na setinha abre/fecha dropdown completo
            if (arrow) {
                arrow.addEventListener('click', (e) => {
                    e.stopPropagation();
                    if (dropdown.style.display === 'block') {
                        dropdown.style.display = 'none';
                        arrow.textContent = '▼';
                    } else {
                        renderDropdownItems('');
                        dropdown.style.display = 'block';
                        arrow.textContent = '▲';
                        input.focus();
                    }
                });
            }

            // Fechar ao clicar fora
            document.addEventListener('click', (e) => {
                if (!e.target.closest('#comboboxWrapper')) {
                    if (dropdown.style.display === 'block') {
                        dropdown.style.display = 'none';
                        arrow.textContent = '▼';
                        updateComboboxInputValue(currentTicker);
                    }
                }
            });
        }

        function changeTicker(ticker) {
            isTimeSliderActive = false;
            customDateStartIndex = null;
            customDateEndIndex = null;
            currentTicker = ticker;

            localStorage.setItem('fundamentalista_ticker', ticker);

            const select = document.getElementById('tickerSelect');
            if (select) select.value = ticker;

            const input = document.getElementById('tickerSearchInput');
            if (input && DATA[ticker]) {
                let label = `${ticker} - ${DATA[ticker].company}`;
                if (ticker === 'IBOV') label = `📊 IBOV - ${DATA[ticker].company}`;
                else if (ticker === 'IFNC') label = `🏦 IFNC - ${DATA[ticker].company}`;
                else if (ticker === 'SEGUROS') label = `🛡️ SEGUROS - ${DATA[ticker].company}`;
                input.value = label;
            }

            renderCharts();
            updateHeaderSubtitle(ticker);
            updateEventsDrawerForTicker(ticker);
            if (typeof TutorialModule !== 'undefined' && TutorialModule.track) {
                TutorialModule.track('user_selected_stock', { ticker: ticker });
            }
        }



        function setPeriod(years, btn) {
            isTimeSliderActive = false;
            customDateStartIndex = null;
            customDateEndIndex = null;
            currentYears = years;

            localStorage.setItem('fundamentalista_years', years);

            document.querySelectorAll('.period-btn[onclick^="setPeriod"]').forEach(b => {
                if (parseInt(b.getAttribute('data-period-years'), 10) === years) {
                    b.classList.add('active');
                } else {
                    b.classList.remove('active');
                }
            });

            renderCharts();
            if (typeof renderHeatmap === 'function') renderHeatmap();
            if (typeof updateEventsDrawerForTicker === 'function') updateEventsDrawerForTicker(currentTicker);
        }



        function calcMean(arr, allowNegative = false) {

            const valid = arr.filter(x => x !== null && !isNaN(x) && (allowNegative || x > 0));

            if (!valid.length) return 0;

            return valid.reduce((a, b) => a + b, 0) / valid.length;

        }



        function calcEMA(arr, period = 50) {

            const k = 2 / (period + 1);

            const ema = [];

            let prev = null;

            for (let i = 0; i < arr.length; i++) {

                const val = arr[i];

                if (val === null || val === undefined || isNaN(val)) {

                    ema.push(null);

                    continue;

                }

                if (prev === null) {

                    prev = val;

                } else {

                    prev = (val * k) + (prev * (1 - k));

                }

                ema.push(prev);

            }

            return ema;

        }



        function createOrUpdateChart(chartId, label, dates, values, color, isPercent = false, prefix = '', allowNegative = false, secondaryLine = null, secondaryLabel = null, secondaryColor = '#f59e0b', showBands = false, meanLineColor = null) {

            const ctx = document.getElementById(chartId).getContext('2d');
            applyGlassChartTheme();

            const mean = calcMean(values, allowNegative);

            const meanLine = dates.map(() => mean);



            if (charts[chartId]) {

                charts[chartId].destroy();
                const canvasEl = document.getElementById(chartId);
                if (canvasEl) {
                    canvasEl.style.width = '';
                    canvasEl.style.height = '';
                    canvasEl.removeAttribute('width');
                    canvasEl.removeAttribute('height');
                }

            }



            const isMobile = window.innerWidth < 768;

            const lastPointBubblePlugin = {
                id: 'lastPointBubble_' + chartId,
                afterDatasetsDraw(chart) {
                    const ds = chart.data && chart.data.datasets && chart.data.datasets[0];
                    const meta = chart.getDatasetMeta(0);
                    if (!ds || !meta || !meta.data || !meta.data.length) return;
                    let lastIdx = -1;
                    for (let i = ds.data.length - 1; i >= 0; i--) {
                        const v = ds.data[i];
                        if (v !== null && v !== undefined && !isNaN(v)) { lastIdx = i; break; }
                    }
                    if (lastIdx < 0 || !meta.data[lastIdx]) return;
                    const pt = meta.data[lastIdx];
                    const val = Number(ds.data[lastIdx]);
                    const area = chart.chartArea;
                    if (!area) return;

                    let txt;
                    if (chartId === 'chartPrice' && prefix === '' && !isPercent) {
                        txt = Math.round(val).toLocaleString('pt-BR') + ' pts';
                    } else {
                        const suffix = isPercent ? '%' : ((chartId === 'chartPL' || chartId === 'chartPVP') ? 'x' : '');
                        txt = `${prefix}${val.toFixed(2).replace('.', ',')}${suffix}`;
                    }

                    const c = chart.ctx;
                    const isLight = document.body.classList.contains('theme-light');
                    c.save();

                    // Ponto destacado na última cotação
                    c.beginPath();
                    c.arc(pt.x, pt.y, isMobile ? 3.5 : 4.2, 0, Math.PI * 2);
                    c.fillStyle = color;
                    c.fill();
                    c.lineWidth = 1.5;
                    c.strokeStyle = '#ffffff';
                    c.stroke();

                    // Balão com o valor
                    c.font = `700 ${isMobile ? 10 : 11}px "JetBrains Mono", monospace`;
                    const padX = 7;
                    const boxH = isMobile ? 19 : 21;
                    const boxW = Math.ceil(c.measureText(txt).width) + padX * 2;
                    let bx = pt.x - boxW - 8;
                    if (bx < area.left + 4) bx = Math.min(pt.x + 8, area.right - boxW - 4);
                    let by = pt.y - boxH / 2;
                    if (by < area.top + 4) by = area.top + 4;
                    if (by + boxH > area.bottom - 4) by = area.bottom - boxH - 4;

                    const r = 6;
                    c.beginPath();
                    c.moveTo(bx + r, by);
                    c.lineTo(bx + boxW - r, by);
                    c.quadraticCurveTo(bx + boxW, by, bx + boxW, by + r);
                    c.lineTo(bx + boxW, by + boxH - r);
                    c.quadraticCurveTo(bx + boxW, by + boxH, bx + boxW - r, by + boxH);
                    c.lineTo(bx + r, by + boxH);
                    c.quadraticCurveTo(bx, by + boxH, bx, by + boxH - r);
                    c.lineTo(bx, by + r);
                    c.quadraticCurveTo(bx, by, bx + r, by);
                    c.closePath();

                    c.fillStyle = isLight ? 'rgba(255, 255, 255, 0.95)' : 'rgba(15, 23, 42, 0.92)';
                    c.fill();
                    c.lineWidth = 1.4;
                    c.strokeStyle = color;
                    c.stroke();

                    c.fillStyle = isLight ? '#0f172a' : '#f8fafc';
                    c.textAlign = 'center';
                    c.textBaseline = 'middle';
                    c.fillText(txt, bx + boxW / 2, by + boxH / 2 + 0.5);
                    c.restore();
                }
            };

            charts[chartId] = new Chart(ctx, {

                type: 'line',
                plugins: [lastPointBubblePlugin],

                data: {

                    labels: dates,

                    datasets: (function() {

                        const ds = [

                            {

                                label: label,

                                data: values,

                                borderColor: color,

                                backgroundColor: function(c) {
                                    const area = c.chart.chartArea;
                                    if (!area) return color + '15';
                                    const g = c.chart.ctx.createLinearGradient(0, area.top, 0, area.bottom);
                                    g.addColorStop(0, color + '38');
                                    g.addColorStop(0.6, color + '0d');
                                    g.addColorStop(1, color + '00');
                                    return g;
                                },

                                borderWidth: 2,

                                pointRadius: 0,

                                pointHoverRadius: 4,

                                fill: true,

                                tension: 0.1

                            }

                        ];



                        if (secondaryLine) {

                            ds.push({

                                label: secondaryLabel || 'EMA(50)',

                                data: secondaryLine,

                                borderColor: secondaryColor,

                                borderWidth: 1.8,

                                borderDash: [4, 4],

                                pointRadius: 0,

                                pointHoverRadius: 4,

                                fill: false,

                                tension: 0.1

                            });

                        } else {

                            if (showBands) {

                                const plus50 = dates.map(() => mean * 1.50);

                                const plus25 = dates.map(() => mean * 1.25);

                                const minus25 = dates.map(() => mean * 0.75);

                                const minus50 = dates.map(() => mean * 0.50);



                                ds.push({

                                    label: `+50% (${(mean * 1.5).toFixed(2)})`,

                                    data: plus50,

                                    borderColor: 'rgba(148, 163, 184, 0.45)',

                                    borderWidth: 1.2,

                                    borderDash: [5, 5],

                                    pointRadius: 0,

                                    fill: false

                                });

                                ds.push({

                                    label: `+25% (${(mean * 1.25).toFixed(2)})`,

                                    data: plus25,

                                    borderColor: 'rgba(148, 163, 184, 0.65)',

                                    borderWidth: 1.2,

                                    borderDash: [5, 5],

                                    pointRadius: 0,

                                    fill: false

                                });

                            }



                            const defaultMeanBorder = getComputedStyle(document.body).getPropertyValue('--mean-line').trim() || '#cbd5e1';
                            const effectiveMeanColor = meanLineColor || defaultMeanBorder;
                            const isCustomMean = Boolean(meanLineColor);

                            ds.push({

                                label: `Média (${mean.toFixed(2)}${isPercent ? '%' : ''})`,

                                data: meanLine,

                                borderColor: effectiveMeanColor,

                                borderWidth: isCustomMean ? 2.2 : 1.6,

                                borderDash: [5, 5],

                                pointRadius: 0,

                                fill: false

                            });



                            if (showBands) {

                                const minus25 = dates.map(() => mean * 0.75);

                                const minus50 = dates.map(() => mean * 0.50);



                                ds.push({

                                    label: `-25% (${(mean * 0.75).toFixed(2)})`,

                                    data: minus25,

                                    borderColor: 'rgba(148, 163, 184, 0.65)',

                                    borderWidth: 1.2,

                                    borderDash: [5, 5],

                                    pointRadius: 0,

                                    fill: false

                                });

                                ds.push({

                                    label: `-50% (${(mean * 0.50).toFixed(2)})`,

                                    data: minus50,

                                    borderColor: 'rgba(148, 163, 184, 0.45)',

                                    borderWidth: 1.2,

                                    borderDash: [5, 5],

                                    pointRadius: 0,

                                    fill: false

                                });

                            }

                        }

                        return ds;

                    })()

                },

                options: {

                    responsive: true,
                    devicePixelRatio: Math.min(window.devicePixelRatio || 1, 2.5),

                    maintainAspectRatio: false,

                    interaction: {

                        mode: 'index',

                        intersect: false

                    },

                    plugins: {

                        legend: {

                            labels: { 

                                color: getComputedStyle(document.body).getPropertyValue('--text-muted').trim() || '#94a3b8', 

                                font: { size: isMobile ? 10 : 11 },

                                boxWidth: isMobile ? 12 : 20

                            }

                        },

                        tooltip: {

                            callbacks: {

                                label: function(context) {

                                    let val = context.parsed.y;

                                    if (val === null) return '';

                                    return `${context.dataset.label}: ${prefix}${val.toFixed(2)}${isPercent ? '%' : ''}`;

                                }

                            }

                        }

                    },

                    scales: {

                        x: {

                            grid: { color: getComputedStyle(document.body).getPropertyValue('--grid-color').trim() || '#33415522' },

                            ticks: {

                                color: getComputedStyle(document.body).getPropertyValue('--text-muted').trim() || '#94a3b8',

                                font: { size: isMobile ? 9 : 11 },

                                maxTicksLimit: isMobile ? 5 : 8

                            }

                        },

                        y: {

                            grid: { color: getComputedStyle(document.body).getPropertyValue('--grid-color').trim() || '#33415522' },

                            min: chartCustomLimits[chartId] ? chartCustomLimits[chartId].min : undefined,

                            max: chartCustomLimits[chartId] ? chartCustomLimits[chartId].max : undefined,

                            ticks: {

                                color: getComputedStyle(document.body).getPropertyValue('--text-muted').trim() || '#94a3b8',

                                font: { size: isMobile ? 9 : 11 },

                                callback: function(value) {

                                    return `${prefix}${value.toFixed(1)}${isPercent ? '%' : ''}`;

                                }

                            }

                        }

                    }

                }

            });



            return mean;

        }



        function renderCharts() {

            const d = DATA[currentTicker];

            if (!d) return;



            const n = d.dates.length;

            if (n === 0) return;



            let startIdx = 0;
            let endIdx = n - 1;

            if (isTimeSliderActive && customDateStartIndex !== null && customDateEndIndex !== null) {
                startIdx = Math.max(0, Math.min(customDateStartIndex, n - 1));
                endIdx = Math.max(startIdx, Math.min(customDateEndIndex, n - 1));
            } else {
                const lastDate = new Date(d.dates[n - 1]);
                const cutoffDate = new Date(lastDate);
                cutoffDate.setFullYear(cutoffDate.getFullYear() - currentYears);
                const cutoffStr = cutoffDate.toISOString().split('T')[0];

                for (let i = 0; i < n; i++) {
                    if (d.dates[i] >= cutoffStr) {
                        startIdx = i;
                        break;
                    }
                }
            }

            let fDates = [], fPrices = [], fPL = [], fPVP = [], fROE = [], fDY = [];
            for (let i = startIdx; i <= endIdx; i++) {
                fDates.push(d.dates[i]);
                fPrices.push(d.prices[i]);
                fPL.push(d.pl[i]);
                fPVP.push(d.pvp[i]);
                fROE.push(d.roe[i]);
                fDY.push(d.dy ? d.dy[i] : null);
            }

            syncTimeSliderWithData(d.dates, startIdx, endIdx);

            const isIndex = (currentTicker === 'IBOV' || currentTicker === 'IFNC' || currentTicker === 'SEGUROS');
            const isIBOV = (currentTicker === 'IBOV');
            const isIFNC = (currentTicker === 'IFNC');
            const isSEGUROS = (currentTicker === 'SEGUROS');
            const unitPrefix = (isIBOV || isSEGUROS) ? '' : 'R$ ';
            const unitSuffix = (isIBOV || isSEGUROS) ? ' pts' : '';

            const lastIdx = n - 1;
            const curPrice = d.prices[lastIdx];
            const curPL = d.pl[lastIdx];
            const curPVP = d.pvp[lastIdx];
            const curROE = d.roe[lastIdx];
            const curDY = d.dy ? d.dy[lastIdx] : null;
            const curDate = d.dates[lastIdx];

            document.getElementById('kpiPrice').textContent = curPrice ? (isIBOV ? `${curPrice.toLocaleString('pt-BR', {maximumFractionDigits: 0})} pts` : `R$ ${curPrice.toFixed(2)}`) : '-';
            document.getElementById('kpiDate').textContent = `Pregão: ${curDate}`;
            if (typeof updateTickerAnomalyIndicator === 'function') updateTickerAnomalyIndicator(currentTicker);

            document.getElementById('kpiPL').textContent = curPL ? `${curPL.toFixed(2)}x` : '-';
            document.getElementById('kpiPVP').textContent = curPVP ? `${curPVP.toFixed(2)}x` : (isIndex ? 'N/A (Índice)' : '-');
            document.getElementById('kpiROE').textContent = curROE ? `${curROE.toFixed(1)}%` : (isIndex ? 'N/A (Índice)' : '-');
            document.getElementById('kpiDY').textContent = (curDY !== null && curDY !== undefined) ? `${curDY.toFixed(2)}%` : (isIndex ? 'N/A (Índice)' : '-');

            const ema50Full = calcEMA(d.prices, 50);
            const startIndex = n - fDates.length;
            const fEMA50 = ema50Full.slice(startIndex);
            const lastEMA50 = fEMA50[fEMA50.length - 1];
            const emaValFormatted = lastEMA50 ? (isIBOV ? `${lastEMA50.toLocaleString('pt-BR', {maximumFractionDigits: 0})} pts` : `R$ ${lastEMA50.toFixed(2)}`) : '-';
            const emaLabel = `EMA(50) (${emaValFormatted})`;

                        const isLight = document.body.classList.contains('theme-light');
            const colorPrice = isLight ? '#0284c7' : '#38bdf8';
            const colorEMA = isLight ? '#c2410c' : '#f59e0b';
            const colorPL = isLight ? '#16a34a' : '#34d399';
            const colorPVP = isLight ? '#ea580c' : '#fb923c';
            const colorROE = isLight ? '#dc2626' : '#fb7185';
            const colorDY = isLight ? '#ca8a04' : '#fbbf24';

            let priceChartTitle = 'Preço Fechamento';
            if (isIBOV) priceChartTitle = 'Pontuação Ibovespa (^BVSP)';
            else if (isIFNC) priceChartTitle = 'Cotação Índice Financeiro (FIND11)';
            else if (isSEGUROS) priceChartTitle = 'Índice Seguros (Base 100 - Pesos Iguais)';
            createOrUpdateChart('chartPrice', priceChartTitle, fDates, fPrices, colorPrice, false, unitPrefix, false, fEMA50, emaLabel, colorEMA);
            document.getElementById('badgeEMA50').textContent = `EMA(50): ${emaValFormatted}`;
            setupDualSlider('chartPrice', fPrices, unitPrefix);

            const meanPL = createOrUpdateChart('chartPL', 'P/L (TTM)', fDates, fPL, colorPL, false, '', false, null, null, colorEMA, true, colorPrice);

            document.getElementById('kpiPLMean').textContent = `Média: ${meanPL.toFixed(2)}x`;

            const badgeMeanPLEl = document.getElementById('badgeMeanPL');
            badgeMeanPLEl.textContent = `Média: ${meanPL.toFixed(2)}x`;
            badgeMeanPLEl.style.borderColor = colorPrice;
            badgeMeanPLEl.style.color = colorPrice;

            setupDualSlider('chartPL', fPL, '', 'x');



                        // Exibir ou ocultar os gráficos e KPIs de P/VP, ROE e Dividend Yield quando IBOV estiver selecionado
            const boxPVP = document.getElementById('boxChartPVP');
            const boxROE = document.getElementById('boxChartROE');
            const boxDY = document.getElementById('boxChartDY');
            const cardDY = document.getElementById('kpiCardDY');
            const cardPVP = document.getElementById('kpiCardPVP');
            const cardROE = document.getElementById('kpiCardROE');

            if (isIndex) {
                if (boxPVP) boxPVP.style.display = 'none';
                if (boxROE) boxROE.style.display = 'none';
                if (boxDY) boxDY.style.display = 'none';
                if (cardDY) cardDY.style.display = 'none';
                if (cardPVP) cardPVP.style.display = 'none';
                if (cardROE) cardROE.style.display = 'none';
            } else {
                if (boxPVP) boxPVP.style.display = '';
                if (boxROE) boxROE.style.display = '';
                if (boxDY) boxDY.style.display = '';
                if (cardDY) cardDY.style.display = '';
                if (cardPVP) cardPVP.style.display = '';
                if (cardROE) cardROE.style.display = '';

                const meanPVP = createOrUpdateChart('chartPVP', 'P/VP', fDates, fPVP, colorPVP);
                document.getElementById('kpiPVPMean').textContent = `Média: ${meanPVP.toFixed(2)}x`;
                document.getElementById('badgeMeanPVP').textContent = `Média: ${meanPVP.toFixed(2)}x`;
                setupDualSlider('chartPVP', fPVP, '', 'x');

                const meanROE = createOrUpdateChart('chartROE', 'ROE (TTM)', fDates, fROE, colorROE, true, '', true);
                document.getElementById('kpiROEMean').textContent = `Média: ${meanROE.toFixed(1)}%`;
                document.getElementById('badgeMeanROE').textContent = `Média: ${meanROE.toFixed(1)}%`;
                setupDualSlider('chartROE', fROE, '', '%', true);

                const meanDY = createOrUpdateChart('chartDY', 'Dividend Yield TTM', fDates, fDY, colorDY, true);
                document.getElementById('kpiDYMean').textContent = `Média: ${meanDY.toFixed(2)}%`;
                document.getElementById('badgeMeanDY').textContent = `Média: ${meanDY.toFixed(2)}%`;
                setupDualSlider('chartDY', fDY, '', '%');
            }



            // Atualizar Tabela de Precificação por P/L
            const isIBOVIndex = (currentTicker === 'IBOV' || currentTicker === 'IFNC' || currentTicker === 'SEGUROS');
            const lpa = (curPrice && curPL && curPL > 0) ? (curPrice / curPL) : null;
            const lpaLabel = isIBOV ? 'Lucro por Ponto (IBOV)' : (isIFNC ? 'LPA / Cota (FIND11)' : (isSEGUROS ? 'Lucro por Ponto (Índice)' : 'LPA (TTM)'));
            const formatVal = (val) => {
                if (!val) return '-';
                if (isIBOV || isSEGUROS) {
                    return `${val.toFixed(2)} pts`;
                }
                return `R$ ${val.toFixed(2)}`;
            };

            document.getElementById('badgeLPA').textContent = lpa ? `${lpaLabel}: ${formatVal(lpa)}` : `${lpaLabel}: -`;

            const boxGeneral = document.getElementById('boxValuationGeneral');
            const singleContainer = document.getElementById('containerValTableSingle');
            const multiContainer = document.getElementById('containerValCardsMulti');
            const valCardTitle = document.getElementById('valCardTitle');
            const tbody = document.getElementById('valTableBody');

            if (currentTicker === 'SEGUROS') {
                if (boxGeneral) boxGeneral.style.display = 'none';
                if (multiContainer) {
                    multiContainer.style.display = 'flex';
                    multiContainer.style.flexDirection = 'column';
                    multiContainer.style.gap = '20px';

                    if (valCardTitle) valCardTitle.textContent = '🛡️ Zonas de Compra & Precificação das Ações do Setor (P/L Real)';
                    document.getElementById('badgeLPA').textContent = 'Sub-Índice Pesos Iguais (33.3%)';

                    const insuranceTickers = [
                        { ticker: 'BBSE3', name: 'BB Seguridade', icon: '🏦' },
                        { ticker: 'CXSE3', name: 'Caixa Seguridade', icon: '🏛️' },
                        { ticker: 'PSSA3', name: 'Porto Seguro', icon: '🚗' }
                    ];

                    const isLightMode = document.body.classList.contains('theme-light');
                    const colorPos = isLightMode ? '#15803d' : '#4ade80';
                    const colorNeg = isLightMode ? '#b91c1c' : '#f87171';
                    const colorYellow = isLightMode ? '#a16207' : '#facc15';
                    const colorPurple = isLightMode ? '#7e22ce' : '#c084fc';
                    const colorCyan = isLightMode ? '#0369a1' : '#38bdf8';
                    const colorText = isLightMode ? '#0f172a' : '#ffffff';
                    const cardBg = isLightMode ? '#f8fafc' : 'rgba(15, 23, 42, 0.6)';
                    const cardBorder = isLightMode ? '#cbd5e1' : 'rgba(56, 189, 248, 0.2)';

                    let multiCardsHtml = '';

                    insuranceTickers.forEach(item => {
                        const tData = DATA[item.ticker];
                        if (!tData) return;
                        const prices = tData.prices;
                        const pls = tData.pl;
                        const validPairs = [];
                        for (let i = 0; i < prices.length; i++) {
                            if (prices[i] && pls[i] && pls[i] > 0) validPairs.push({ p: prices[i], pl: pls[i] });
                        }
                        if (!validPairs.length) return;

                        const curP = validPairs[validPairs.length - 1].p;
                        const curPl = validPairs[validPairs.length - 1].pl;
                        const allPls = validPairs.map(x => x.pl);
                        const meanPl = allPls.reduce((a, b) => a + b, 0) / allPls.length;
                        const minPl = Math.min(...allPls);
                        const maxPl = Math.max(...allPls);
                        const stockLpa = curP / curPl;

                        const priceMax = maxPl * stockLpa;
                        const priceMean = meanPl * stockLpa;
                        const priceDisc25 = (meanPl * 0.75) * stockLpa;
                        const priceDisc50 = (meanPl * 0.50) * stockLpa;
                        const priceMin = minPl * stockLpa;

                        const calcDiffMean = (peVal) => {
                            const pct = ((peVal - meanPl) / meanPl) * 100;
                            const sign = pct > 0 ? '+' : '';
                            const colorStyle = pct < 0 ? `color: ${colorPos};` : (pct > 0 ? `color: ${colorNeg};` : 'color: var(--text-muted);');
                            return `<span style="${colorStyle} font-weight: 700;">${sign}${pct.toFixed(1)}%</span>`;
                        };

                        const calcDiffCurrent = (target) => {
                            if (!curP || !target) return '-';
                            const pct = ((target - curP) / curP) * 100;
                            const sign = pct > 0 ? '+' : '';
                            const colorStyle = pct < 0 ? `color: ${colorPos};` : (pct > 0 ? `color: ${colorNeg};` : 'color: var(--text-muted);');
                            return `<span style="${colorStyle} font-weight: 700;">${sign}${pct.toFixed(1)}%</span>`;
                        };

                        multiCardsHtml += `
                            <div class="chart-box" style="height: auto; min-height: auto; margin-bottom: 16px; border: 1px solid var(--border); box-shadow: 0 4px 16px rgba(0,0,0,0.15);">
                                <div class="chart-header" style="border-bottom: 1px solid var(--border); padding-bottom: 10px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center;">
                                    <div>
                                        <span class="chart-title" style="font-size: 16px; font-weight: 800; color: var(--accent);">${item.icon} ${item.ticker} - ${item.name}</span>
                                    </div>
                                    <div style="display: flex; align-items: center; gap: 10px;">
                                        <span class="chart-mean" style="font-size: 12px; font-weight: 600;">LPA (TTM): R$ ${stockLpa.toFixed(2)}</span>
                                        <button onclick="changeTicker('${item.ticker}')" style="background: rgba(56, 189, 248, 0.15); border: 1px solid rgba(56, 189, 248, 0.4); color: var(--accent); border-radius: 6px; padding: 4px 10px; font-size: 11px; cursor: pointer; font-weight: 700; transition: all 0.2s;" title="Abrir análise detalhada de ${item.ticker}">Ver Ação ↗</button>
                                    </div>
                                </div>
                                <div class="val-table-container">
                                    <table class="val-table">
                                        <thead>
                                            <tr>
                                                <th>Cenário</th>
                                                <th style="text-align: center;">Múltiplo P/L</th>
                                                <th style="text-align: center;">vs P/L Médio</th>
                                                <th style="text-align: right;">Preço Estimado</th>
                                                <th style="text-align: right;">Distância vs Atual</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            <tr>
                                                <td><span class="val-tag val-tag-max">🔥 Pico Máximo Histórico</span></td>
                                                <td style="text-align: center; font-weight: 500;">${maxPl.toFixed(2)}x</td>
                                                <td style="text-align: center;">${calcDiffMean(maxPl)}</td>
                                                <td style="text-align: right; font-weight: 700; color: ${colorNeg};">R$ ${priceMax.toFixed(2)}</td>
                                                <td style="text-align: right;">${calcDiffCurrent(priceMax)}</td>
                                            </tr>
                                            <tr>
                                                <td><span class="val-tag val-tag-current">Preço Atual</span></td>
                                                <td style="text-align: center; font-weight: 500;">${curPl.toFixed(2)}x</td>
                                                <td style="text-align: center;">${calcDiffMean(curPl)}</td>
                                                <td style="text-align: right; font-weight: 700; color: ${colorText};">R$ ${curP.toFixed(2)}</td>
                                                <td style="text-align: right;">${calcDiffCurrent(curP)}</td>
                                            </tr>
                                            <tr>
                                                <td><span class="val-tag val-tag-mean">P/L Médio Histórico</span></td>
                                                <td style="text-align: center; font-weight: 500;">${meanPl.toFixed(2)}x</td>
                                                <td style="text-align: center; color: var(--text-muted); font-weight: 500;">0.0%</td>
                                                <td style="text-align: right; font-weight: 700; color: ${colorPos};">R$ ${priceMean.toFixed(2)}</td>
                                                <td style="text-align: right;">${calcDiffCurrent(priceMean)}</td>
                                            </tr>
                                            <tr>
                                                <td><span class="val-tag val-tag-discount">Desconto de 25% no P/L Médio</span></td>
                                                <td style="text-align: center; font-weight: 500;">${(meanPl * 0.75).toFixed(2)}x</td>
                                                <td style="text-align: center; color: #4ade80; font-weight: 500;">-25.0%</td>
                                                <td style="text-align: right; font-weight: 700; color: ${colorYellow};">R$ ${priceDisc25.toFixed(2)}</td>
                                                <td style="text-align: right;">${calcDiffCurrent(priceDisc25)}</td>
                                            </tr>
                                            <tr>
                                                <td><span class="val-tag val-tag-deep">Desconto de 50% no P/L Médio</span></td>
                                                <td style="text-align: center; font-weight: 500;">${(meanPl * 0.50).toFixed(2)}x</td>
                                                <td style="text-align: center; color: #4ade80; font-weight: 500;">-50.0%</td>
                                                <td style="text-align: right; font-weight: 700; color: ${colorPurple};">R$ ${priceDisc50.toFixed(2)}</td>
                                                <td style="text-align: right;">${calcDiffCurrent(priceDisc50)}</td>
                                            </tr>
                                            <tr>
                                                <td><span class="val-tag val-tag-min">🧊 Pico Mínimo Histórico</span></td>
                                                <td style="text-align: center; font-weight: 500;">${minPl.toFixed(2)}x</td>
                                                <td style="text-align: center;">${calcDiffMean(minPl)}</td>
                                                <td style="text-align: right; font-weight: 700; color: ${colorCyan};">R$ ${priceMin.toFixed(2)}</td>
                                                <td style="text-align: right;">${calcDiffCurrent(priceMin)}</td>
                                            </tr>
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        `;
                    });

                    multiContainer.innerHTML = multiCardsHtml;
                }
            } else {
                if (boxGeneral) boxGeneral.style.display = '';
                if (singleContainer) singleContainer.style.display = '';
                if (multiContainer) multiContainer.style.display = 'none';
                if (valCardTitle) valCardTitle.textContent = 'Precificação Justa & Zonas de Compra (P/L)';

                if (tbody) {
                    if (!lpa || !meanPL || meanPL <= 0) {
                        tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; color: var(--text-muted); padding: 20px;">Dados insuficientes para cálculo de precificação.</td></tr>`;
                    } else {
                        const validPLs = fPL.filter(x => x !== null && !isNaN(x) && x > 0);
                        const maxPL = validPLs.length ? Math.max(...validPLs) : null;
                        const minPL = validPLs.length ? Math.min(...validPLs) : null;

                        const priceMax = maxPL ? lpa * maxPL : null;
                        const priceMin = minPL ? lpa * minPL : null;
                        const priceMean = lpa * meanPL;
                        const priceDisc25 = lpa * (meanPL * 0.75);
                        const priceDisc50 = lpa * (meanPL * 0.50);

                        const isLightMode = document.body.classList.contains('theme-light');
                        const colorPos = isLightMode ? '#15803d' : '#4ade80';
                        const colorNeg = isLightMode ? '#b91c1c' : '#f87171';
                        const colorYellow = isLightMode ? '#a16207' : '#facc15';
                        const colorPurple = isLightMode ? '#7e22ce' : '#c084fc';
                        const colorCyan = isLightMode ? '#0369a1' : '#38bdf8';
                        const colorText = isLightMode ? '#0f172a' : '#ffffff';

                        const calcDiffMean = (peVal) => {
                            const pct = ((peVal - meanPL) / meanPL) * 100;
                            const sign = pct > 0 ? '+' : '';
                            const colorStyle = pct < 0 ? `color: ${colorPos};` : (pct > 0 ? `color: ${colorNeg};` : 'color: var(--text-muted);');
                            return `<span style="${colorStyle} font-weight: 700;">${sign}${pct.toFixed(1)}%</span>`;
                        };

                        const calcDiffCurrent = (target) => {
                            if (!curPrice || !target) return '-';
                            const pct = ((target - curPrice) / curPrice) * 100;
                            const sign = pct > 0 ? '+' : '';
                            const colorStyle = pct < 0 ? `color: ${colorPos};` : (pct > 0 ? `color: ${colorNeg};` : 'color: var(--text-muted);');
                            return `<span style="${colorStyle} font-weight: 700;">${sign}${pct.toFixed(1)}%</span>`;
                        };

                        tbody.innerHTML = `
                            <tr>
                                <td><span class="val-tag val-tag-max">🔥 Pico Máximo Histórico</span></td>
                                <td style="text-align: center; font-weight: 500;">${maxPL ? maxPL.toFixed(2) + 'x' : '-'}</td>
                                <td style="text-align: center;">${maxPL ? calcDiffMean(maxPL) : '-'}</td>
                                <td style="text-align: right; font-weight: 700; color: ${colorNeg}; font-weight: 700;">${formatVal(priceMax)}</td>
                                <td style="text-align: right;">${calcDiffCurrent(priceMax)}</td>
                            </tr>
                            <tr>
                                <td><span class="val-tag val-tag-current">${isIBOV ? 'Pontuação Atual' : 'Preço Atual'}</span></td>
                                <td style="text-align: center; font-weight: 500;">${curPL.toFixed(2)}x</td>
                                <td style="text-align: center;">${calcDiffMean(curPL)}</td>
                                <td style="text-align: right; font-weight: 700; color: ${colorText}; font-weight: 700;">${formatVal(curPrice)}</td>
                                <td style="text-align: right;">${calcDiffCurrent(curPrice)}</td>
                            </tr>
                            <tr>
                                <td><span class="val-tag val-tag-mean">P/L Médio Histórico</span></td>
                                <td style="text-align: center; font-weight: 500;">${meanPL.toFixed(2)}x</td>
                                <td style="text-align: center; color: var(--text-muted); font-weight: 500;">0.0%</td>
                                <td style="text-align: right; font-weight: 700; color: ${colorPos}; font-weight: 700;">${formatVal(priceMean)}</td>
                                <td style="text-align: right;">${calcDiffCurrent(priceMean)}</td>
                            </tr>
                            <tr>
                                <td><span class="val-tag val-tag-discount">Desconto de 25% no P/L Médio</span></td>
                                <td style="text-align: center; font-weight: 500;">${(meanPL * 0.75).toFixed(2)}x</td>
                                <td style="text-align: center; color: #4ade80; font-weight: 500;">-25.0%</td>
                                <td style="text-align: right; font-weight: 700; color: ${colorYellow}; font-weight: 700;">${formatVal(priceDisc25)}</td>
                                <td style="text-align: right;">${calcDiffCurrent(priceDisc25)}</td>
                            </tr>
                            <tr>
                                <td><span class="val-tag val-tag-deep">Desconto de 50% no P/L Médio</span></td>
                                <td style="text-align: center; font-weight: 500;">${(meanPL * 0.50).toFixed(2)}x</td>
                                <td style="text-align: center; color: #4ade80; font-weight: 500;">-50.0%</td>
                                <td style="text-align: right; font-weight: 700; color: ${colorPurple}; font-weight: 700;">${formatVal(priceDisc50)}</td>
                                <td style="text-align: right;">${calcDiffCurrent(priceDisc50)}</td>
                            </tr>
                            <tr>
                                <td><span class="val-tag val-tag-min">🧊 Pico Mínimo Histórico</span></td>
                                <td style="text-align: center; font-weight: 500;">${minPL ? minPL.toFixed(2) + 'x' : '-'}</td>
                                <td style="text-align: center;">${minPL ? calcDiffMean(minPL) : '-'}</td>
                                <td style="text-align: right; font-weight: 700; color: ${colorCyan}; font-weight: 700;">${formatVal(priceMin)}</td>
                                <td style="text-align: right;">${calcDiffCurrent(priceMin)}</td>
                            </tr>
                        `;
                    }
                }
            }
        }

        
        
        
        // ==========================================
        // Histórico de Proventos & Eventos Societários (B3)
        // ==========================================
        let eventsCache = {};
        let activeEventsTab = 'divs';

        // Converte data padrão brasileiro (DD/MM/AAAA) para ISO (AAAA-MM-DD)
        function parseBRDateToISO(dateStr) {
            if (!dateStr || dateStr === '-') return '';
            const parts = dateStr.trim().split('/');
            if (parts.length === 3) {
                return `${parts[2]}-${parts[1].padStart(2, '0')}-${parts[0].padStart(2, '0')}`;
            }
            return dateStr;
        }

        // Obtém a data de corte inicial baseada no período atual (1A, 2A, 5A, 10A ou slider duplo)
        function getCurrentFilterCutoffDate() {
            const d = DATA[currentTicker];
            if (!d || !d.dates || d.dates.length === 0) return null;
            const n = d.dates.length;

            if (isTimeSliderActive && customDateStartIndex !== null) {
                const sIdx = Math.max(0, Math.min(customDateStartIndex, n - 1));
                return d.dates[sIdx];
            } else {
                const lastDate = new Date(d.dates[n - 1]);
                const cutoff = new Date(lastDate);
                cutoff.setFullYear(cutoff.getFullYear() - currentYears);
                return cutoff.toISOString().split('T')[0];
            }
        }

        // Inicializa cache em memória a partir de EVENTS_ALL_DATA embutido
        if (typeof EVENTS_ALL_DATA !== 'undefined' && EVENTS_ALL_DATA && Object.keys(EVENTS_ALL_DATA).length > 0) {
            eventsCache = Object.assign({}, EVENTS_ALL_DATA);
        }

        async function toggleCorporateEvents() {
            const drawer = document.getElementById('drawerCorporateEvents');
            const txt = document.getElementById('txtToggleEvents');
            const icon = document.getElementById('iconToggleEvents');
            if (!drawer) return;

            const isHidden = (drawer.style.display === 'none' || !drawer.style.display);
            if (isHidden) {
                drawer.style.display = 'block';
                if (txt) txt.textContent = 'Ocultar Histórico';
                if (icon) icon.style.transform = 'rotate(180deg)';
                await loadEventsForTicker(currentTicker);
            } else {
                drawer.style.display = 'none';
                if (txt) txt.textContent = 'Ver Histórico B3';
                if (icon) icon.style.transform = 'rotate(0deg)';
            }
        }

        function switchEventsTab(tab) {
            activeEventsTab = tab;
            const btnDivs = document.getElementById('tabBtnDividends');
            const btnSplits = document.getElementById('tabBtnSplits');
            const contentDivs = document.getElementById('tabContentDividends');
            const contentSplits = document.getElementById('tabContentSplits');

            if (tab === 'divs') {
                if (btnDivs) btnDivs.classList.add('active');
                if (btnSplits) btnSplits.classList.remove('active');
                if (contentDivs) contentDivs.style.display = 'block';
                if (contentSplits) contentSplits.style.display = 'none';
            } else {
                if (btnDivs) btnDivs.classList.remove('active');
                if (btnSplits) btnSplits.classList.add('active');
                if (contentDivs) contentDivs.style.display = 'none';
                if (contentSplits) contentSplits.style.display = 'block';
            }
        }

        // Função chamada sempre que o ativo muda, o período muda (1A/2A/5A/10A) ou no boot
        function updateEventsDrawerForTicker(ticker) {
            const section = document.getElementById('boxCorporateEventsSection');
            const drawer = document.getElementById('drawerCorporateEvents');
            const badgeCount = document.getElementById('badgeEventsCount');

            // Índices não possuem eventos societários corporativos individuais da B3
            if (['IBOV', 'IFNC', 'SEGUROS'].includes(ticker)) {
                if (section) section.style.display = 'none';
                if (drawer) drawer.style.display = 'none';
                if (badgeCount) badgeCount.style.display = 'none';
                return;
            }

            if (section) section.style.display = 'block';

            // Carrega e atualiza os dados do ativo selecionado com o filtro de período ativo
            loadEventsForTicker(ticker);
        }

        async function loadEventsForTicker(ticker) {
            if (!ticker || ['IBOV', 'IFNC', 'SEGUROS'].includes(ticker)) return;

            const contentDivs = document.getElementById('tabContentDividends');
            const contentSplits = document.getElementById('tabContentSplits');
            const badgeCount = document.getElementById('badgeEventsCount');

            // 1. Tenta recuperar do cache local em memória (populado via EVENTS_ALL_DATA ou requisições anteriores)
            if (eventsCache[ticker]) {
                renderEventsTable(ticker, eventsCache[ticker]);
                return;
            }

            // Exibe estado de carregamento se o drawer estiver visível
            const drawer = document.getElementById('drawerCorporateEvents');
            const isDrawerOpen = drawer && (drawer.style.display === 'block');
            if (isDrawerOpen) {
                if (contentDivs) contentDivs.innerHTML = '<div style="text-align:center; padding:18px; color:var(--text-muted); font-size:12px;">⏳ Carregando histórico da B3 para ' + ticker + '...</div>';
                if (contentSplits) contentSplits.innerHTML = '<div style="text-align:center; padding:18px; color:var(--text-muted); font-size:12px;">⏳ Carregando eventos societários da B3...</div>';
            }

            let data = null;
            // 2. Tenta carregar arquivo individual
            try {
                const resp = await fetch('events/' + ticker + '.json');
                if (resp.ok) {
                    data = await resp.json();
                }
            } catch(e) {}

            // 3. Fallback: tentar consolidado events_data.json
            if (!data) {
                try {
                    const respCons = await fetch('events_data.json');
                    if (respCons.ok) {
                        const allData = await respCons.json();
                        Object.assign(eventsCache, allData);
                        data = eventsCache[ticker] || null;
                    }
                } catch(e) {}
            }

            if (data) {
                eventsCache[ticker] = data;
                renderEventsTable(ticker, data);
            } else {
                // Fallback gracioso com objeto vazio para o ticker
                const emptyData = { ticker: ticker, company: (DATA[ticker] ? DATA[ticker].company : ticker), dividends: [], splits: [], inplits: [], bonuses: [] };
                eventsCache[ticker] = emptyData;
                renderEventsTable(ticker, emptyData);
            }
        }

        function renderEventsTable(ticker, data) {
            const contentDivs = document.getElementById('tabContentDividends');
            const contentSplits = document.getElementById('tabContentSplits');
            const countDivsEl = document.getElementById('countTabDivs');
            const countSplitsEl = document.getElementById('countTabSplits');
            const badgeCount = document.getElementById('badgeEventsCount');

            const allDivs = (data && data.dividends) ? data.dividends : [];
            const splits = (data && data.splits) ? data.splits : [];
            const inplits = (data && data.inplits) ? data.inplits : [];
            const bonuses = (data && data.bonuses) ? data.bonuses : [];
            const allCorporateActions = [...splits, ...inplits, ...bonuses];

            // Aplica filtro temporal sincronizado com o período selecionado (1A, 2A, 5A, 10A ou slider)
            const cutoffDateStr = getCurrentFilterCutoffDate();
            const divs = cutoffDateStr 
                ? allDivs.filter(d => {
                    const iso = parseBRDateToISO(d.date_com || d.date_approval || '');
                    return !iso || iso >= cutoffDateStr;
                })
                : allDivs;

            const corporateActions = cutoffDateStr
                ? allCorporateActions.filter(ev => {
                    const iso = parseBRDateToISO(ev.date_com || ev.date_approval || '');
                    return !iso || iso >= cutoffDateStr;
                })
                : allCorporateActions;

            if (countDivsEl) countDivsEl.textContent = divs.length;
            if (countSplitsEl) countSplitsEl.textContent = corporateActions.length;

            const periodLabel = isTimeSliderActive ? 'período customizado' : `${currentYears}A`;
            if (badgeCount) {
                badgeCount.style.display = 'inline-block';
                badgeCount.textContent = `${divs.length} proventos • ${corporateActions.length} eventos (${periodLabel})`;
            }

            // Renderizar Proventos
            if (contentDivs) {
                if (divs.length === 0) {
                    contentDivs.innerHTML = '<div style="text-align:center; padding:16px; color:var(--text-muted); font-size:12px;">Nenhum provento em dinheiro registrado na B3 para ' + escHtml(ticker) + ' no período selecionado (' + escHtml(periodLabel) + ').</div>';
                } else {
                    let html = '<table class="events-table"><thead><tr>';
                    html += '<th style="width: 140px;">Tipo de Provento</th>';
                    html += '<th style="text-align: right; width: 140px;">Valor por Ação (R$)</th>';
                    html += '<th style="text-align: center; width: 110px;">Data-Com</th>';
                    html += '<th style="text-align: center; width: 130px;">Data de Pagamento</th>';
                    html += '<th style="text-align: center; width: 110px;">Data Aprovação</th>';
                    html += '</tr></thead><tbody>';

                    divs.forEach(d => {
                        let badgeClass = 'badge-other';
                        const typeUpper = (d.type || '').toUpperCase();
                        if (typeUpper.includes('DIVIDENDO')) badgeClass = 'badge-div';
                        else if (typeUpper.includes('JRS') || typeUpper.includes('JCP') || typeUpper.includes('JUROS')) badgeClass = 'badge-jcp';

                        const valStr = (typeof d.value === 'number') ? 'R$ ' + d.value.toFixed(4) : escHtml(d.value || '-');
                        const pgtoStr = (d.date_payment && d.date_payment !== '-') ? `<strong style="color:var(--text-main);">${escHtml(d.date_payment)}</strong>` : '<span style="color:var(--text-muted); opacity:0.65;">Não informada</span>';

                        html += `<tr>
                            <td><span class="event-badge ${badgeClass}">${escHtml(d.type)}</span></td>
                            <td style="text-align: right; font-weight: 700; color: #22c55e;">${valStr}</td>
                            <td style="text-align: center; font-weight: 500;">${escHtml(d.date_com || '-')}</td>
                            <td style="text-align: center;">${pgtoStr}</td>
                            <td style="text-align: center; color: var(--text-muted);">${escHtml(d.date_approval || '-')}</td>
                        </tr>`;
                    });

                    html += '</tbody></table>';
                    contentDivs.innerHTML = html;
                }
            }

            // Renderizar Splits, Inplits e Bonificações
            if (contentSplits) {
                if (corporateActions.length === 0) {
                    contentSplits.innerHTML = '<div style="text-align:center; padding:16px; color:var(--text-muted); font-size:12px;">Nenhum evento de split, inplit ou bonificação registrado para ' + escHtml(ticker) + ' no período selecionado (' + escHtml(periodLabel) + ').</div>';
                } else {
                    let html = '<table class="events-table"><thead><tr>';
                    html += '<th style="width: 170px;">Evento Societário</th>';
                    html += '<th style="text-align: center; width: 130px;">Proporção / Fator</th>';
                    html += '<th>Efeito Prático</th>';
                    html += '<th style="text-align: center; width: 110px;">Data-Com</th>';
                    html += '<th style="text-align: center; width: 110px;">Data Aprovação</th>';
                    html += '</tr></thead><tbody>';

                    corporateActions.forEach(ev => {
                        let badgeClass = 'badge-other';
                        let labelText = ev.type || 'EVENTO';
                        const typeUpper = (ev.type || '').toUpperCase();
                        if (typeUpper.includes('DESDOBRAMENTO')) {
                            badgeClass = 'badge-split';
                            labelText = 'DESDOBRAMENTO (SPLIT)';
                        } else if (typeUpper.includes('GRUPAMENTO')) {
                            badgeClass = 'badge-inplit';
                            labelText = 'GRUPAMENTO (INPLIT)';
                        } else if (typeUpper.includes('BONIFICACAO') || typeUpper.includes('BONIFICAÇÃO')) {
                            badgeClass = 'badge-bonus';
                            labelText = 'BONIFICAÇÃO';
                        }

                        html += `<tr>
                            <td><span class="event-badge ${badgeClass}">${escHtml(labelText)}</span></td>
                            <td style="text-align: center; font-weight: 700; color: var(--text-main);">${escHtml(ev.ratio || '-')}</td>
                            <td style="color: var(--text-muted); font-weight: 500;">${escHtml(ev.description || '-')}</td>
                            <td style="text-align: center; font-weight: 600;">${escHtml(ev.date_com || '-')}</td>
                            <td style="text-align: center; color: var(--text-muted);">${escHtml(ev.date_approval || '-')}</td>
                        </tr>`;
                    });

                    html += '</tbody></table>';
                    contentSplits.innerHTML = html;
                }
            }
        }


        function updateThemeToggleButton(theme) {
            const btn = document.getElementById('btnThemeToggle');
            if (!btn) return;
            const isLight = theme === 'light';
            btn.textContent = isLight ? '🌙' : '☀️';
            btn.title = isLight ? 'Alternar para Modo Escuro (Obsidian)' : 'Alternar para Modo Claro';
            btn.setAttribute('aria-label', btn.title);
        }

        function setTheme(theme) {
            document.body.classList.remove('theme-light', 'theme-obsidian', 'theme-bloomberg', 'theme-emerald');
            if (theme === 'light') {
                document.body.classList.add('theme-light');
            }

            updateThemeToggleButton(theme);
            localStorage.setItem('fundamentalista_theme', theme);

            setTimeout(() => {
                if (typeof renderCharts === 'function') renderCharts();
                if (typeof MacroModule !== 'undefined' && MacroModule.onThemeChange) MacroModule.onThemeChange();
                if (typeof IfrModule !== 'undefined' && IfrModule.onThemeChange) IfrModule.onThemeChange();
            }, 50);
        }

        function toggleTheme() {
            const isLight = document.body.classList.contains('theme-light');
            setTheme(isLight ? 'obsidian' : 'light');
        }

        // Inicializa o tema salvo (padrão Obsidian)
        (function initTheme() {
            const savedTheme = localStorage.getItem('fundamentalista_theme') || 'obsidian';
            if (savedTheme === 'light') {
                document.body.classList.add('theme-light');
            }

            window.addEventListener('DOMContentLoaded', () => {
                updateThemeToggleButton(savedTheme);
            });
        })();


        function setLayoutMode(mode, btn) {
            Object.keys(charts).forEach(id => {
                if (charts[id]) {
                    try { charts[id].destroy(); } catch (e) {}
                    delete charts[id];
                }
                const c = document.getElementById(id);
                if (c) {
                    c.style.width = '';
                    c.style.height = '';
                    c.removeAttribute('width');
                    c.removeAttribute('height');
                }
            });
            document.body.classList.remove('mode-compact', 'mode-expanded');
            if (mode === 'compact') {
                document.body.classList.add('mode-compact');
            } else if (mode === 'expanded') {
                document.body.classList.add('mode-expanded');
            }

            document.querySelectorAll('#btnLayoutCompact, #btnLayoutNormal, #btnLayoutExpanded').forEach(b => b.classList.remove('active'));
            if (btn) btn.classList.add('active');

            localStorage.setItem('fundamentalista_layout_mode', mode);
            setTimeout(() => {
                if (typeof renderCharts === 'function') renderCharts();
            }, 100);
        }

        function toggleFullscreenChart(btn) {
            const card = btn.closest('.chart-box');
            if (!card) return;

            const isFullscreen = card.classList.contains('fullscreen-card');
            if (isFullscreen) {
                card.classList.remove('fullscreen-card');
                btn.textContent = '⛶';
                btn.title = 'Maximizar este gráfico em tela cheia';
            } else {
                document.querySelectorAll('.chart-box.fullscreen-card').forEach(c => c.classList.remove('fullscreen-card'));
                card.classList.add('fullscreen-card');
                btn.textContent = '✖ Fechar';
                btn.title = 'Sair da tela cheia';
            }

            setTimeout(() => {
                if (typeof renderCharts === 'function') renderCharts();
            }, 100);
        }

        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                const openCards = document.querySelectorAll('.chart-box.fullscreen-card');
                if (openCards.length > 0) {
                    openCards.forEach(c => {
                        c.classList.remove('fullscreen-card');
                        const b = c.querySelector('.btn-fullscreen');
                        if (b) {
                            b.textContent = '⛶';
                            b.title = 'Maximizar este gráfico em tela cheia';
                        }
                    });
                    setTimeout(() => {
                        if (typeof renderCharts === 'function') renderCharts();
                    }, 100);
                }
            }
        });

        // Recupera o modo de layout salvo
        (function initLayoutMode() {
            const saved = localStorage.getItem('fundamentalista_layout_mode') || 'normal';
            if (saved === 'compact') {
                document.body.classList.add('mode-compact');
            } else if (saved === 'expanded') {
                document.body.classList.add('mode-expanded');
            }
            window.addEventListener('DOMContentLoaded', () => {
                const btn = saved === 'compact' ? document.getElementById('btnLayoutCompact') :
                            saved === 'expanded' ? document.getElementById('btnLayoutExpanded') :
                            document.getElementById('btnLayoutNormal');
                if (btn) {
                    document.querySelectorAll('#btnLayoutCompact, #btnLayoutNormal, #btnLayoutExpanded').forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');
                }
            });
        })();


        
        /* =========================================================
           MAPA SETORIAL OFICIAL E LÓGICA DO HEATMAP
           ========================================================= */
        const SECTOR_MAP = {
            // Financeiro & Seguros
            'ABCB4': 'Financeiro & Seguros', 'B3SA3': 'Financeiro & Seguros', 'BBAS3': 'Financeiro & Seguros',
            'BBDC3': 'Financeiro & Seguros', 'BBDC4': 'Financeiro & Seguros', 'BBSE3': 'Financeiro & Seguros',
            'BPAC11': 'Financeiro & Seguros', 'BRSR6': 'Financeiro & Seguros',
            'CXSE3': 'Financeiro & Seguros', 'IRBR3': 'Financeiro & Seguros',
            'ITSA3': 'Financeiro & Seguros', 'ITSA4': 'Financeiro & Seguros', 'ITUB3': 'Financeiro & Seguros',
            'ITUB4': 'Financeiro & Seguros', 'PSSA3': 'Financeiro & Seguros', 'SANB11': 'Financeiro & Seguros',
            'SANB4': 'Financeiro & Seguros',

            // Petróleo, Gás & Biocombustíveis
            'CSAN3': 'Petróleo, Gás & Combustíveis', 'PETR3': 'Petróleo, Gás & Combustíveis', 'PETR4': 'Petróleo, Gás & Combustíveis',
            'PRIO3': 'Petróleo, Gás & Combustíveis', 'RAIZ4': 'Petróleo, Gás & Combustíveis',
            'RECV3': 'Petróleo, Gás & Combustíveis', 'UGPA3': 'Petróleo, Gás & Combustíveis', 'VBBR3': 'Petróleo, Gás & Combustíveis',

            // Energia Elétrica & Saneamento
            'ALUP11': 'Energia & Saneamento', 'AURE3': 'Energia & Saneamento',
            'CMIG3': 'Energia & Saneamento', 'CMIG4': 'Energia & Saneamento', 'CPLE3': 'Energia & Saneamento',
            'CSMG3': 'Energia & Saneamento', 'EGIE3': 'Energia & Saneamento',
            'ENEV3': 'Energia & Saneamento',
            'ENGI11': 'Energia & Saneamento', 'EQTL3': 'Energia & Saneamento', 'ISAE4': 'Energia & Saneamento',
            'ORVR3': 'Energia & Saneamento', 'SAPR11': 'Energia & Saneamento',
            'SAPR4': 'Energia & Saneamento', 'SBSP3': 'Energia & Saneamento', 'TAEE11': 'Energia & Saneamento', // Mineração, Siderurgia & Papel e Celulose
            'BRAP4': 'Mineração & Siderurgia', 'CBAV3': 'Mineração & Siderurgia', 'CMIN3': 'Mineração & Siderurgia',
            'CSNA3': 'Mineração & Siderurgia', 'DXCO3': 'Mineração & Siderurgia', 'GGBR3': 'Mineração & Siderurgia',
            'GGBR4': 'Mineração & Siderurgia', 'GOAU4': 'Mineração & Siderurgia', 'KLBN11': 'Mineração & Siderurgia',
            'KLBN4': 'Mineração & Siderurgia', 'RANI3': 'Mineração & Siderurgia', 'SUZB3': 'Mineração & Siderurgia',
            'UNIP6': 'Mineração & Siderurgia', 'USIM5': 'Mineração & Siderurgia', 'VALE3': 'Mineração & Siderurgia',
            'BRKM5': 'Mineração & Siderurgia',

            // Consumo Não Cíclico & Alimentos / Agro
            'ABEV3': 'Consumo & Alimentos', 'ASAI3': 'Consumo & Alimentos', 'BEEF3': 'Consumo & Alimentos',
            'GMAT3': 'Consumo & Alimentos',
            'MDIA3': 'Consumo & Alimentos', 'PCAR3': 'Consumo & Alimentos', 'SLCE3': 'Consumo & Alimentos', 'SMTO3': 'Consumo & Alimentos',
            'TTEN3': 'Consumo & Alimentos',

            // Varejo & Consumo Cíclico
            'ALPA4': 'Varejo & Consumo Cíclico', 'AMBP3': 'Varejo & Consumo Cíclico', 'AZZA3': 'Varejo & Consumo Cíclico', 'BHIA3': 'Varejo & Consumo Cíclico', 'CEAB3': 'Varejo & Consumo Cíclico',
            'LJQQ3': 'Varejo & Consumo Cíclico', 'LREN3': 'Varejo & Consumo Cíclico',
            'MGLU3': 'Varejo & Consumo Cíclico', 'SBFG3': 'Varejo & Consumo Cíclico', 'SMFT3': 'Varejo & Consumo Cíclico', 'VIVA3': 'Varejo & Consumo Cíclico', 'VULC3': 'Varejo & Consumo Cíclico',

            // Construção Civil & Shoppings
            'ALOS3': 'Construção & Imobiliário', 'CURY3': 'Construção & Imobiliário', 'CYRE3': 'Construção & Imobiliário',
            'DIRR3': 'Construção & Imobiliário', 'EZTC3': 'Construção & Imobiliário', 'GFSA3': 'Construção & Imobiliário',
            'IGTI11': 'Construção & Imobiliário', 'JHSF3': 'Construção & Imobiliário', 'MRVE3': 'Construção & Imobiliário',
            'MULT3': 'Construção & Imobiliário', 'PLPL3': 'Construção & Imobiliário', 'TEND3': 'Construção & Imobiliário',

            // Saúde & Cuidados
            'DASA3': 'Saúde & Cuidados', 'FLRY3': 'Saúde & Cuidados', 'HAPV3': 'Saúde & Cuidados',
            'HYPE3': 'Saúde & Cuidados', 'ONCO3': 'Saúde & Cuidados',
            'PGMN3': 'Saúde & Cuidados', 'QUAL3': 'Saúde & Cuidados', 'RADL3': 'Saúde & Cuidados',
            'RDOR3': 'Saúde & Cuidados', 'VVEO3': 'Saúde & Cuidados',

            // Bens Industriais, Transporte & Logística
            'CVCB3': 'Transporte & Bens Industriais',
            'ECOR3': 'Transporte & Bens Industriais', 'FRAS3': 'Transporte & Bens Industriais',
            'GGPS3': 'Transporte & Bens Industriais', 'HBSA3': 'Transporte & Bens Industriais', 'JSLG3': 'Transporte & Bens Industriais',
            'KEPL3': 'Transporte & Bens Industriais', 'LEVE3': 'Transporte & Bens Industriais', 'MILS3': 'Transporte & Bens Industriais',
            'MOVI3': 'Transporte & Bens Industriais', 'MYPK3': 'Transporte & Bens Industriais', 'POMO4': 'Transporte & Bens Industriais',
            'RAIL3': 'Transporte & Bens Industriais', 'RAPT4': 'Transporte & Bens Industriais',
            'RENT3': 'Transporte & Bens Industriais', 'SIMH3': 'Transporte & Bens Industriais', 'TUPY3': 'Transporte & Bens Industriais', 'VAMO3': 'Transporte & Bens Industriais', 'WEGE3': 'Transporte & Bens Industriais',

            // Tecnologia & Telecomunicações
            'CASH3': 'Tecnologia & Telecom', 'INTB3': 'Tecnologia & Telecom',
            'LWSA3': 'Tecnologia & Telecom', 'POSI3': 'Tecnologia & Telecom', 'TIMS3': 'Tecnologia & Telecom',
            'TOTS3': 'Tecnologia & Telecom', 'VIVT3': 'Tecnologia & Telecom', 'VLID3': 'Tecnologia & Telecom',

            // Educação
            'ANIM3': 'Educação', 'COGN3': 'Educação', 'YDUQ3': 'Educação'
        };

        const SECTOR_ICONS = {
            'Financeiro & Seguros': '🏦',
            'Petróleo, Gás & Combustíveis': '🛢️',
            'Energia & Saneamento': '⚡',
            'Mineração & Siderurgia': '⛏️',
            'Consumo & Alimentos': '🛒',
            'Varejo & Consumo Cíclico': '🛍️',
            'Construção & Imobiliário': '🏗️',
            'Saúde & Cuidados': '🩺',
            'Transporte & Bens Industriais': '🏭',
            'Tecnologia & Telecom': '💻',
            'Educação': '🎓',
            'Outros': '📦'
        };

        let currentAppTab = 'detail';
        let heatmapSearchQuery = '';
        let heatmapSelectedSector = 'ALL';
        let heatmapSelectedPL = 'ALL';

        function getHeatmapTier(pl) {
            if (pl === null || pl === undefined || isNaN(pl)) return 'nd';
            if (pl < 0 || pl > 50) return 'gt50';
            if (pl <= 8) return '0_8';
            if (pl <= 15) return '8_15';
            if (pl <= 25) return '15_25';
            if (pl <= 50) return '25_50';
            return 'gt50';
        }

        function filterHeatmapPL(tier, el) {
            if (heatmapSelectedPL === tier && tier !== 'ALL') {
                heatmapSelectedPL = 'ALL';
            } else {
                heatmapSelectedPL = tier;
            }

            document.querySelectorAll('.heatmap-legend .legend-item').forEach(item => item.classList.remove('active'));
            if (heatmapSelectedPL === 'ALL') {
                const btnAll = document.getElementById('btnFilterPlAll');
                if (btnAll) btnAll.classList.add('active');
            } else if (el) {
                el.classList.add('active');
            }
            renderHeatmap();
        }

        const TAB_TO_PATH = {
            home: '/',
            detail: '/detalhes',
            heatmap: '/heatmap',
            events: '/eventos',
            macro: '/macro',
            ifr: '/ifr',
            learn: '/aprenda',
            cycles: '/ciclos'
        };
        const PATH_TO_TAB = {
            '/': 'home',
            '/detalhes': 'detail',
            '/heatmap': 'heatmap',
            '/eventos': 'events',
            '/calendario': 'events',
            '/macro': 'macro',
            '/ifr': 'ifr',
            '/aprenda': 'learn',
            '/tutorial': 'learn',
            '/ciclos': 'cycles'
        };

        function resolveTabFromUrl() {
            const p = (window.location.pathname || '/').replace(/\/+$/, '') || '/';
            if (PATH_TO_TAB[p]) return PATH_TO_TAB[p];
            const h = (window.location.hash || '').replace(/^#/, '').toLowerCase();
            if (TAB_TO_PATH[h]) return h;
            return 'detail';
        }

        function switchAppTab(tab, updateUrl = true) {
            currentAppTab = tab;
            if (updateUrl !== false && window.history && window.history.pushState && TAB_TO_PATH[tab]) {
                const targetPath = TAB_TO_PATH[tab];
                if (window.location.pathname !== targetPath) {
                    window.history.pushState({ tab }, '', targetPath);
                }
            }
            const secHome = document.getElementById('tabHomeContent');
            const btnDetail = document.getElementById('btnTabDetail');
            const btnHeatmap = document.getElementById('btnTabHeatmap');
            const btnEvents = document.getElementById('btnTabEvents');
            const btnMacro = document.getElementById('btnTabMacro');
            const secDetail = document.getElementById('tabDetailContent');
            const secHeatmap = document.getElementById('tabHeatmapContent');
            const secEvents = document.getElementById('tabEventsContent');
            const secMacro = document.getElementById('tabMacroContent');
            const btnIfr = document.getElementById('btnTabIfr');
            const secIfr = document.getElementById('tabIfrContent');
            const btnLearn = document.getElementById('btnTabLearn');
            const secLearn = document.getElementById('tabLearnContent');
            const btnCycles = document.getElementById('btnTabCycles');
            const secCycles = document.getElementById('tabCyclesContent');

            if (secHome) secHome.style.display = 'none';
            if (btnDetail) btnDetail.classList.remove('active');
            if (btnHeatmap) btnHeatmap.classList.remove('active');
            if (btnEvents) btnEvents.classList.remove('active');
            if (btnMacro) btnMacro.classList.remove('active');
            if (secDetail) secDetail.style.display = 'none';
            if (secHeatmap) secHeatmap.style.display = 'none';
            if (secEvents) secEvents.style.display = 'none';
            if (secMacro) secMacro.style.display = 'none';
            if (btnIfr) btnIfr.classList.remove('active');
            if (secIfr) secIfr.style.display = 'none';
            if (btnLearn) btnLearn.classList.remove('active');
            if (secLearn) secLearn.style.display = 'none';
            if (btnCycles) btnCycles.classList.remove('active');
            if (secCycles) secCycles.style.display = 'none';

            if (tab === 'home') {
                if (secHome) secHome.style.display = 'block';
            } else if (tab === 'detail') {
                if (btnDetail) btnDetail.classList.add('active');
                if (secDetail) secDetail.style.display = 'block';
                setTimeout(() => {
                    if (typeof renderCharts === 'function') renderCharts();
                }, 50);
                if (typeof TutorialModule !== 'undefined' && TutorialModule.track) {
                    TutorialModule.track('user_opened_detail', { ticker: currentTicker });
                }
            } else if (tab === 'events') {
                if (btnEvents) btnEvents.classList.add('active');
                if (secEvents) secEvents.style.display = 'block';
                eventsMapViewMode = 'timeline';
                const btnTl = document.getElementById('btnEvViewTimeline');
                const btnSec = document.getElementById('btnEvViewSector');
                if (btnTl) btnTl.classList.add('active');
                if (btnSec) btnSec.classList.remove('active');
                renderEventsHeatmap();
            } else if (tab === 'macro') {
                if (btnMacro) btnMacro.classList.add('active');
                if (secMacro) secMacro.style.display = 'block';
                if (typeof MacroModule !== 'undefined') MacroModule.onOpen();
            } else if (tab === 'ifr') {
                if (btnIfr) btnIfr.classList.add('active');
                if (secIfr) secIfr.style.display = 'block';
                if (typeof IfrModule !== 'undefined') IfrModule.onOpen();
            } else if (tab === 'learn') {
                if (btnLearn) btnLearn.classList.add('active');
                if (secLearn) secLearn.style.display = 'block';
                if (typeof TutorialModule !== 'undefined' && TutorialModule.onOpenLearnTab) {
                    TutorialModule.onOpenLearnTab();
                }
            } else if (tab === 'cycles') {
                if (btnCycles) btnCycles.classList.add('active');
                if (secCycles) secCycles.style.display = 'block';
                if (typeof CyclesModule !== 'undefined' && CyclesModule.init) {
                    CyclesModule.init();
                }
            } else {
                if (btnHeatmap) btnHeatmap.classList.add('active');
                if (secHeatmap) secHeatmap.style.display = 'block';
                renderHeatmap();
                if (typeof TutorialModule !== 'undefined' && TutorialModule.track) {
                    TutorialModule.track('user_opened_heatmap');
                }
            }
        }

        function openTickerFromCycles(ticker) {
            if (!ticker || !DATA[ticker]) return;
            currentTicker = ticker;
            const searchInput = document.getElementById('tickerSearch');
            if (searchInput) {
                const name = DATA[ticker].company || DATA[ticker].company_name || '';
                searchInput.value = name ? `${ticker} - ${name}` : ticker;
            }
            if (typeof updateHeaderSubtitle === 'function') updateHeaderSubtitle(ticker);
            if (typeof updateDashboard === 'function') updateDashboard();
            switchAppTab('detail');
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }

        const CyclesModule = (function() {
            let initialized = false;
            const I = (n, m, t) => ({ n, m, t });
            const PH = [
                { n: "Recuperação", s: "Fed corta juros / afrouxa", c: "#10b981", a: 0, b: 25,
                  d: "Fundo da recessão passou. O Fed mantém juros baixos ou corta, o crédito volta e os lucros começam a se recuperar. Historicamente é a fase de melhor retorno em ações: o mercado sobe antes de a economia melhorar.",
                  buy: [
                      I("Bancos e financeiras", "Crédito volta a crescer, a inadimplência cai e o spread melhora com a economia reanimando.", "ITUB4,BBDC4,BBAS3,SANB11"),
                      I("Varejo e consumo discricionário", "Juro menor e emprego em alta aumentam compras a prazo. Varejistas têm dívida cara e ganham muito com a queda do custo financeiro.", "LREN3,MGLU3"),
                      I("Construção e imobiliário", "Financiamento mais barato destrava lançamentos e vendas. É o setor mais sensível ao juro.", "CYRE3,MRVE3,EZTC3,DIRR3"),
                      I("Small caps e tecnologia", "O capital volta para risco. Empresas de crescimento valem mais quando a taxa de desconto cai.", "TOTS3,LWSA3,SMLL11"),
                      I("Renda fixa prefixada e IPCA+ longa", "Travar a taxa antes de ela cair gera ganho de marcação a mercado.", "Tesouro Prefixado,Tesouro IPCA+ longo")
                  ],
                  sell: [
                      I("Defensivos já caros", "Elétricas e saneamento perdem atratividade relativa quando o apetite por risco volta.", "TAEE11,SBSP3,CPLE6"),
                      I("Dólar e ouro como proteção", "A demanda por proteção diminui com a economia melhorando.", "GOLD11"),
                      I("Pós-fixados", "Rendem menos conforme a Selic cai.", "Tesouro Selic,CDB")
                  ]
                },
                { n: "Expansão", s: "Fed neutro, juros estáveis", c: "#38bdf8", a: 25, b: 50,
                  d: "Economia crescendo, emprego forte, lucros em alta. O Fed começa a sinalizar normalização. Cíclicos e commodities lideram a bolsa.",
                  buy: [
                      I("Industriais e bens de capital", "Demanda por máquinas, motores e infraestrutura sobe com investimento e produção.", "WEGE3,ROMI3,RAIL3,EMBR3"),
                      I("Materiais básicos", "Crescimento global puxa a demanda por minério, aço e celulose, e as margens se expandem.", "VALE3,SUZB3,GGBR4,CMIN3"),
                      I("Petróleo e energia", "Atividade forte aumenta o consumo e sustenta o preço do barril.", "PETR4,PRIO3,RECV3"),
                      I("Exportadoras e tecnologia", "Lucros crescentes e receita em dólar ajudam as margens.", "KLBN11,TOTS3")
                  ],
                  sell: [
                      I("Defensivos de baixo crescimento", "Ficam para trás quando cíclicos sobem mais rápido.", "ABEV3,ASAI3"),
                      I("Prefixados longos", "Com a economia aquecida, a inflação e os juros tendem a subir, e os títulos perdem valor.", "Tesouro Prefixado longo")
                  ]
                },
                { n: "Fim de ciclo", s: "Fed aperta / juros altos", c: "#f59e0b", a: 50, b: 75,
                  d: "Inflação pressiona, o Fed sobe juros e o dólar tende a se fortalecer. Valuations ficam esticados e a volatilidade aumenta. É hora de reduzir risco e proteger a carteira.",
                  buy: [
                      I("Petróleo e commodities", "Historicamente são o melhor hedge contra inflação, e a receita é em dólar.", "PETR4,PRIO3,VALE3"),
                      I("Bancos com bom spread", "Juro alto alarga a margem financeira, desde que a inadimplência esteja controlada.", "ITUB4,BBAS3"),
                      I("Pós-fixados", "Rendem mais com Selic alta e não oscilam com a curva de juros.", "Tesouro Selic,CDB,LCI/LCA"),
                      I("Dólar e ouro", "Proteção contra volatilidade e saída de capital dos emergentes.", "GOLD11,IVVB11"),
                      I("Consumo básico e saúde, aos poucos", "Rotação gradual para negócios previsíveis antes da desaceleração.", "ABEV3,RADL3,RDOR3")
                  ],
                  sell: [
                      I("Small caps e crescimento endividado", "Dívida cara e taxa de desconto alta corroem lucro e valuation.", "SMLL11,LWSA3"),
                      I("Construção e imobiliário", "Financiamento caro reduz vendas e eleva o distrato.", "CYRE3,MRVE3,EZTC3"),
                      I("Varejo", "Juro alto encarece o crédito ao consumidor e comprime a margem.", "MGLU3,LREN3"),
                      I("Prefixados longos", "Perdem valor de mercado quando os juros sobem.", "Tesouro Prefixado longo")
                  ]
                },
                { n: "Recessão", s: "Fed começa a cortar", c: "#ef4444", a: 75, b: 100,
                  d: "Lucros caem, desemprego sobe e o Fed corta juros em resposta. O mercado costuma tocar o fundo antes da economia. Prevalece a defesa, e os primeiros cortes favorecem quem paga dividendos.",
                  buy: [
                      I("Utilities: energia e saneamento", "Receita regulada e previsível, pouco ligada ao PIB. Se beneficiam da queda de juros.", "TAEE11,SBSP3,CPLE6,EQTL3"),
                      I("Saúde e consumo básico", "Demanda estável mesmo com desemprego em alta.", "RADL3,RDOR3,ABEV3,ASAI3"),
                      I("Renda fixa longa", "Com cortes de juros à frente, prefixados e IPCA+ longos ganham valor.", "Tesouro IPCA+,Tesouro Prefixado"),
                      I("Dólar e ouro", "Refúgio durante estresse financeiro.", "GOLD11,IVVB11"),
                      I("Dividendos consistentes", "Caixa recorrente ajuda a atravessar a queda de lucros.", "BBSE3,ITSA4,TAEE11")
                  ],
                  sell: [
                      I("Cíclicas: siderurgia e mineração", "Demanda e preço de commodities caem junto com o PIB.", "CSNA3,USIM5,GGBR4"),
                      I("Construção e varejo", "Desemprego derruba vendas e o crédito encurta.", "CYRE3,MRVE3,MGLU3"),
                      I("Small caps alavancadas", "Risco de refinanciamento e queda de receita.", "SMLL11"),
                      I("Bancos com carteira frágil", "Inadimplência sobe e exige mais provisões.", "BPAN4,BMGB4")
                  ]
                }
            ];

            function renderChip(raw) {
                const tk = raw.trim();
                if (typeof DATA !== 'undefined' && DATA[tk]) {
                    return `<button type="button" class="cycles-chip cycles-chip-link" onclick="openTickerFromCycles('${tk}')" title="Ver resumo fundamentalista de ${tk} em /detalhes">${tk} ↗</button>`;
                }
                return `<span class="cycles-chip">${tk}</span>`;
            }

            const renderList = arr => arr.map(x =>
                `<li class="cycles-item"><b>${x.n}</b><span class="m">${x.m}</span><div>${x.t.split(',').map(renderChip).join('')}</div></li>`
            ).join('');

            const FM = {
                c: { b: [I("Mineração e commodities", "Dólar mais fraco e crédito global barato sustentam preços de minério e metais.", "VALE3,CMIN3,CSNA3"), I("Crescimento e small caps", "O dinheiro estrangeiro volta para emergentes e para ativos de maior risco.", "TOTS3,SMLL11")], s: [I("Dólar e ouro como proteção", "Perdem força se o apetite por risco melhora.", "GOLD11")] },
                n: { b: [I("Exportadoras, com cautela", "Receita em dólar protege, mas sem direção clara do câmbio.", "SUZB3,KLBN11")], s: [I("Apostas fortes em dólar", "Sem sinal do Fed, o câmbio tende a oscilar sem tendência.", "IVVB11")] },
                t: { b: [I("Dólar e ouro", "Dólar global forte e aversão a risco aumentam a procura por proteção.", "GOLD11,IVVB11"), I("Exportadoras com receita em dólar", "O real mais fraco aumenta a receita convertida em reais.", "SUZB3,KLBN11,PRIO3")], s: [I("Small caps e crescimento alavancado", "O capital sai de emergentes e a taxa de desconto sobe.", "SMLL11,LWSA3")] }
            };
            const SM = {
                c: { b: [I("Construtoras e varejo", "Juro menor barateia financiamento e crédito ao consumidor, e reduz o custo da dívida.", "MRVE3,CYRE3,LREN3,MGLU3"), I("FIIs de tijolo", "Taxa de desconto menor valoriza os imóveis e as cotas.", "HGLG11,XPLG11,KNRI11"), I("Prefixados e IPCA+ longos", "Ganho de marcação a mercado com a queda das taxas.", "Tesouro Prefixado,Tesouro IPCA+")], s: [I("Pós-fixados", "O CDI cai junto com a Selic.", "Tesouro Selic,CDB")] },
                n: { b: [I("Pós-fixados", "Rendimento alto e estável, sem risco de marcação a mercado.", "Tesouro Selic,CDB"), I("Bancos e pagadoras de dividendos", "Spread alto e fluxo de caixa previsível.", "ITUB4,BBAS3,TAEE11")], s: [I("Prefixados longos sem sinal de corte", "Sem perspectiva de queda de juros, o ganho não se materializa.", "Tesouro Prefixado")] },
                t: { b: [I("Pós-fixados", "Rendem mais a cada alta.", "Tesouro Selic,CDB"), I("Bancos com spread", "Margem financeira maior, se a inadimplência não subir.", "BBAS3,ITUB4")], s: [I("Construtoras, varejo e small caps", "Crédito caro derruba vendas e eleva a despesa financeira.", "CYRE3,MGLU3,SMLL11"), I("Prefixados longos", "Perdem valor de mercado quando os juros sobem.", "Tesouro Prefixado")] }
            };
            const CN = {
                cc: "Melhor cenário para a bolsa: juros caindo lá fora e aqui. Real tende a se sustentar e o múltiplo das ações sobe.",
                tc: "Risco: o diferencial de juros encolhe, o real pode enfraquecer e a inflação limita cortes da Selic.",
                ct: "Diferencial alto atrai carry trade e o real tende a se fortalecer, mas o juro doméstico pesa na bolsa.",
                tt: "Pior cenário para ativos de risco. Pós-fixados, dólar e ouro protegem."
            };

            function draw(cur) {
                const svg = document.getElementById('cyclesChart');
                const sl = document.getElementById('cyclesSlider');
                const ft = document.getElementById('cyclesFedToggle');
                if (!svg || !sl || !ft) return;

                const W = 800, H = 340, L = 40, R = 20, T = 20, B = 50, pw = W - L - R, ph = H - T - B;
                const X = v => L + v / 100 * pw;
                const Yv = v => T + (1 - v) * ph;
                const g = (x, m, s) => Math.exp(-((x - m) ** 2) / (2 * s * s));
                const act = x => g(x, 50, 20);
                const fed = x => g(x, 62, 17) * 0.85;
                const path = f => {
                    let d = '';
                    for (let x = 0; x <= 100; x += 1) {
                        d += (x ? 'L' : 'M') + X(x).toFixed(1) + ',' + Yv(f(x) * 0.9 + 0.05).toFixed(1);
                    }
                    return d;
                };

                let h = '';
                PH.forEach((p, i) => {
                    h += `<rect data-i="${i}" x="${X(p.a)}" y="${T}" width="${X(p.b) - X(p.a)}" height="${ph}" fill="${p.c}" opacity="${i === cur ? 0.20 : 0.06}" style="cursor:pointer"/>`;
                    h += `<text x="${(X(p.a) + X(p.b)) / 2}" y="${H - 28}" text-anchor="middle" font-size="14" font-weight="700" fill="var(--text-main)">${p.n}</text>`;
                    h += `<text x="${(X(p.a) + X(p.b)) / 2}" y="${H - 10}" text-anchor="middle" font-size="11" fill="var(--text-muted)">${p.s}</text>`;
                });
                h += `<path d="${path(act)}" fill="none" stroke="var(--accent-blue)" stroke-width="3"/>`;
                if (ft.checked) {
                    h += `<path d="${path(fed)}" fill="none" stroke="var(--accent-orange)" stroke-width="2.5" stroke-dasharray="6 4"/>`;
                }
                const v = +sl.value;
                h += `<line x1="${X(v)}" x2="${X(v)}" y1="${T}" y2="${T + ph}" stroke="var(--text-main)" stroke-width="1.5" stroke-dasharray="3 3"/>`;
                h += `<circle cx="${X(v)}" cy="${Yv(act(v) * 0.9 + 0.05)}" r="7" fill="var(--accent-blue)" stroke="var(--card-bg)" stroke-width="2"/>`;
                h += `<text x="${L + 8}" y="${T + 16}" font-size="12" font-weight="600" fill="var(--accent-blue)">— Atividade econômica</text>`;
                if (ft.checked) {
                    h += `<text x="${L + 8}" y="${T + 33}" font-size="12" font-weight="600" fill="var(--accent-orange)">- - Juros do Fed</text>`;
                }
                svg.innerHTML = h;
                svg.querySelectorAll('rect').forEach(r => {
                    r.onclick = () => {
                        const idx = Number(r.dataset.i);
                        sl.value = (PH[idx].a + PH[idx].b) / 2;
                        upd();
                    };
                });
            }

            function upd() {
                const sl = document.getElementById('cyclesSlider');
                if (!sl) return;
                const v = +sl.value;
                let cur = PH.findIndex(p => v >= p.a && v < p.b);
                if (cur < 0) cur = 3;
                document.querySelectorAll('#cyclesPhaseTabs button').forEach((b, i) => b.classList.toggle('on', i === cur));
                const p = PH[cur];
                const infoEl = document.getElementById('cyclesPhaseInfo');
                if (infoEl) {
                    infoEl.innerHTML = `<h3 style="font-size:1.12rem; margin:0 0 6px; color:var(--text-main);">${p.n} <span class="cycles-tag">${p.s}</span></h3><p>${p.d}</p>`;
                }
                const listsEl = document.getElementById('cyclesPhaseLists');
                if (listsEl) {
                    listsEl.innerHTML =
                        `<div class="cycles-card cycles-buy" style="margin-bottom:0;"><h3>▲ Tende a favorecer (comprar / aumentar)</h3><ul class="cycles-list">${renderList(p.buy)}</ul></div>` +
                        `<div class="cycles-card cycles-sell" style="margin-bottom:0;"><h3>▼ Tende a prejudicar (vender / reduzir)</h3><ul class="cycles-list">${renderList(p.sell)}</ul></div>`;
                }
                draw(cur);
            }

            function cmb() {
                const sf = document.getElementById('cyclesSelFed');
                const ss = document.getElementById('cyclesSelSelic');
                if (!sf || !ss) return;
                const f = sf.value, s = ss.value, k = f + s;
                const noteEl = document.getElementById('cyclesComboNote');
                if (noteEl) {
                    noteEl.textContent = CN[k] || 'Cenário de transição: sem direção clara em uma das duas taxas. Aguarde o próximo sinal e priorize a carteira diversificada.';
                }
                const listsEl = document.getElementById('cyclesComboLists');
                if (listsEl) {
                    listsEl.innerHTML =
                        `<div class="cycles-card cycles-buy" style="margin-bottom:0;"><h3>▲ Tende a favorecer</h3><ul class="cycles-list">${renderList(SM[s].b.concat(FM[f].b))}</ul></div>` +
                        `<div class="cycles-card cycles-sell" style="margin-bottom:0;"><h3>▼ Tende a prejudicar</h3><ul class="cycles-list">${renderList(SM[s].s.concat(FM[f].s))}</ul></div>`;
                }
            }

            let aiPhaseIdx = -1;

            function syncLiveMacroRates() {
                try {
                    const selicObj = (typeof MACRO_DATA !== 'undefined' && MACRO_DATA && MACRO_DATA.indicators && MACRO_DATA.indicators.selic) ? MACRO_DATA.indicators.selic : null;
                    if (selicObj && selicObj.valor !== undefined && selicObj.valor !== null) {
                        const selicEl = document.getElementById('cyclesSelicRateVal');
                        if (selicEl) selicEl.textContent = `${Number(selicObj.valor).toFixed(2).replace('.', ',')}% ao ano`;
                        const subEl = document.getElementById('cyclesSelicSubText');
                        if (subEl && selicObj.data) subEl.textContent = `Taxa básica atualizada via Macro (${selicObj.data}).`;
                    }

                    const cb = (typeof MACRO_DATA !== 'undefined' && MACRO_DATA && MACRO_DATA.ciclo_brasil) ? MACRO_DATA.ciclo_brasil : null;
                    const aiFase = (cb && cb.fase) ? cb.fase : 'Fim de ciclo';
                    const aiSlider = (cb && cb.slider !== undefined) ? Number(cb.slider) : 62;
                    const aiJust = (cb && cb.justificativa) ? cb.justificativa : 'Selic em patamar contracionista (13,75% a.a.) mantém postura defensiva e seletiva.';
                    const aiFonte = (cb && cb.fonte) ? cb.fonte : 'Modelo Macro Automático';

                    aiPhaseIdx = PH.findIndex(p => p.n.toLowerCase() === aiFase.toLowerCase());
                    if (aiPhaseIdx < 0) aiPhaseIdx = 2;

                    const sl = document.getElementById('cyclesSlider');
                    if (sl) sl.value = aiSlider;

                    const tEl = document.getElementById('cyclesAiTitle');
                    const jEl = document.getElementById('cyclesAiJust');
                    const sEl = document.getElementById('cyclesAiSource');
                    if (tEl) tEl.innerHTML = `Fase identificada: <span style="color:var(--accent-blue);">${PH[aiPhaseIdx].n}</span>`;
                    if (jEl) jEl.textContent = aiJust;
                    if (sEl) sEl.textContent = aiFonte;

                    document.querySelectorAll('#cyclesPhaseTabs button').forEach((b, i) => {
                        b.innerHTML = i === aiPhaseIdx ? `${PH[i].n} <span style="font-size:11px; color:var(--accent-blue);">● Brasil</span>` : PH[i].n;
                    });
                } catch (_) {}
            }

            function init() {
                if (!initialized) {
                    initialized = true;
                    const tabsEl = document.getElementById('cyclesPhaseTabs');
                    const sl = document.getElementById('cyclesSlider');
                    const ft = document.getElementById('cyclesFedToggle');
                    const sf = document.getElementById('cyclesSelFed');
                    const ss = document.getElementById('cyclesSelSelic');
                    if (tabsEl) {
                        tabsEl.innerHTML = PH.map((p, i) => `<button type="button" data-i="${i}">${p.n}</button>`).join('');
                        tabsEl.querySelectorAll('button').forEach(b => {
                            b.onclick = () => {
                                const p = PH[Number(b.dataset.i)];
                                if (sl) sl.value = (p.a + p.b) / 2;
                                upd();
                            };
                        });
                    }
                    if (sl) sl.oninput = upd;
                    if (ft) ft.onchange = upd;
                    if (sf) sf.onchange = cmb;
                    if (ss) ss.onchange = cmb;
                    syncLiveMacroRates();
                    cmb();
                }
                upd();
            }

            return { init };
        })();

        function getHeatmapClassForPL(pl) {
            if (pl === null || pl === undefined || isNaN(pl)) return 'color-pl-nd';
            if (pl < 0) return 'color-pl-vm-forte';
            if (pl <= 8) return 'color-pl-limao';
            if (pl <= 15) return 'color-pl-verde';
            if (pl <= 25) return 'color-pl-claro';
            if (pl <= 50) return 'color-pl-vm-claro';
            return 'color-pl-vm-forte';
        }

        function getHeatmapTagForPL(pl) {
            if (pl === null || pl === undefined || isNaN(pl)) return 'Sem P/L';
            if (pl < 0) return 'Prejuízo';
            if (pl <= 8) return '0 a 8x';
            if (pl <= 15) return '8 a 15x';
            if (pl <= 25) return '15 a 25x';
            if (pl <= 50) return '25 a 50x';
            return '> 50x';
        }

        function renderHeatmap() {
            const container = document.getElementById('heatmapContainer');
            if (!container) return;

            // Popular select de setores uma única vez se vazio
            const secSelect = document.getElementById('heatmapSectorFilter');
            if (secSelect && secSelect.options.length <= 1) {
                const uniqueSecs = Array.from(new Set(Object.values(SECTOR_MAP))).sort();
                uniqueSecs.forEach(s => {
                    const opt = document.createElement('option');
                    opt.value = s;
                    opt.textContent = `${SECTOR_ICONS[s] || '📁'} ${s}`;
                    secSelect.appendChild(opt);
                });
            }

            // Agrupar ações por setor
            const sectorGroups = {};
            let totalCount = 0;

            const q = heatmapSearchQuery.trim().toLowerCase();

            Object.keys(DATA).forEach(ticker => {
                if (ticker === 'IBOV' || ticker === 'IFNC' || ticker === 'SEGUROS') return;

                const item = DATA[ticker];
                const sector = SECTOR_MAP[ticker] || 'Outros';

                if (heatmapSelectedSector !== 'ALL' && sector !== heatmapSelectedSector) return;

                const compName = (item.company || '').toLowerCase();
                if (q && !ticker.toLowerCase().includes(q) && !compName.includes(q)) return;

                const validPrices = (item.prices || []).filter(p => p !== null && !isNaN(p));
                const validPls = (item.pl || []).filter(p => p !== null && !isNaN(p));
                const curPrice = validPrices.length ? validPrices[validPrices.length - 1] : null;
                const curPl = validPls.length ? validPls[validPls.length - 1] : null;

                if (heatmapSelectedPL !== 'ALL') {
                    const itemTier = getHeatmapTier(curPl);
                    if (itemTier !== heatmapSelectedPL) return;
                }

                // Calcular a média histórica do P/L respeitando o período selecionado (currentYears: 1, 2, 5 ou 10 anos)
                const datesArr = item.dates || [];
                const plArr = item.pl || [];
                let startIdxHm = 0;
                if (datesArr.length > 0) {
                    const lastDt = new Date(datesArr[datesArr.length - 1]);
                    const cutoffDt = new Date(lastDt);
                    cutoffDt.setFullYear(cutoffDt.getFullYear() - currentYears);
                    const cutoffStrHm = cutoffDt.toISOString().split('T')[0];
                    for (let i = 0; i < datesArr.length; i++) {
                        if (datesArr[i] >= cutoffStrHm) {
                            startIdxHm = i;
                            break;
                        }
                    }
                }
                const periodPositivePls = [];
                for (let i = startIdxHm; i < plArr.length; i++) {
                    const pVal = plArr[i];
                    if (pVal !== null && !isNaN(pVal) && pVal > 0) {
                        periodPositivePls.push(pVal);
                    }
                }
                const meanPl = periodPositivePls.length ? (periodPositivePls.reduce((a, b) => a + b, 0) / periodPositivePls.length) : null;
                let diffPct = null;
                if (curPl !== null && meanPl !== null && meanPl > 0) {
                    diffPct = ((curPl - meanPl) / meanPl) * 100;
                }

                if (!sectorGroups[sector]) sectorGroups[sector] = [];
                sectorGroups[sector].push({
                    ticker: ticker,
                    name: item.company || ticker,
                    price: curPrice,
                    pl: curPl,
                    meanPl: meanPl,
                    diffPct: diffPct
                });
                totalCount++;
            });

            const badgeTotal = document.getElementById('badgeTotalStocksHeatmap');
            if (badgeTotal) badgeTotal.textContent = `${totalCount} Ações`;

            // Ordenar ações dentro de cada setor por P/L crescente
            Object.keys(sectorGroups).forEach(sec => {
                sectorGroups[sec].sort((a, b) => {
                    const plA = a.pl === null ? 999999 : a.pl;
                    const plB = b.pl === null ? 999999 : b.pl;
                    return plA - plB;
                });
            });

            // Ordem dos setores
            const sectorOrder = [
                'Financeiro & Seguros', 'Petróleo, Gás & Combustíveis', 'Energia & Saneamento',
                'Mineração & Siderurgia', 'Consumo & Alimentos', 'Varejo & Consumo Cíclico',
                'Construção & Imobiliário', 'Saúde & Cuidados', 'Transporte & Bens Industriais',
                'Tecnologia & Telecom', 'Educação', 'Outros'
            ];

            let html = '';
            sectorOrder.forEach(secName => {
                const list = sectorGroups[secName];
                if (!list || list.length === 0) return;

                const icon = SECTOR_ICONS[secName] || '📁';
                html += `
                    <div class="sector-group">
                        <div class="sector-title">
                            <div class="sector-title-text">
                                <span>${icon}</span>
                                <span>${secName}</span>
                            </div>
                            <span class="sector-count-badge">${list.length} ativos</span>
                        </div>
                        <div class="sector-cards-grid">
                `;

                list.forEach(stock => {
                    const colorClass = getHeatmapClassForPL(stock.pl);
                    const plStr = stock.pl !== null ? `${stock.pl.toFixed(1)}x` : 'N/D';
                    const priceStr = stock.price !== null ? `R$ ${stock.price.toFixed(2)}` : '-';

                    // Formatar % vs Média Histórica da Ação
                    let diffBadgeHtml = '<span class="tile-pl-tag diff-tag-neutral">N/D</span>';
                    let meanInfoStr = 'Média Histórica: N/D';
                    if (stock.diffPct !== null && !isNaN(stock.diffPct)) {
                        const sign = stock.diffPct > 0 ? '+' : '';
                        const formattedPct = `${sign}${stock.diffPct.toFixed(1)}%`;
                        meanInfoStr = `Média Histórica: ${stock.meanPl.toFixed(1)}x (${formattedPct})`;
                        if (stock.diffPct < 0) {
                            diffBadgeHtml = `<span class="tile-pl-tag diff-tag-discount" title="Desconto de ${Math.abs(stock.diffPct).toFixed(1)}% vs Média Histórica (${stock.meanPl.toFixed(1)}x)">▼ ${formattedPct}</span>`;
                        } else if (stock.diffPct > 0) {
                            diffBadgeHtml = `<span class="tile-pl-tag diff-tag-premium" title="Prêmio de +${stock.diffPct.toFixed(1)}% vs Média Histórica (${stock.meanPl.toFixed(1)}x)">▲ ${formattedPct}</span>`;
                        } else {
                            diffBadgeHtml = `<span class="tile-pl-tag diff-tag-neutral">0.0%</span>`;
                        }
                    }

                    html += `
                        <div class="heatmap-stock-tile ${colorClass}" data-heatmap-ticker="${stock.ticker}" onclick="openDetailFromHeatmap('${stock.ticker}')" title="${stock.ticker} - ${stock.name}&#10;P/L Atual: ${plStr}&#10;${meanInfoStr}&#10;Cotação: ${priceStr}&#10;Clique para ver gráficos e valuation completos">
                            <span class="tile-view-hint">↗</span>
                            <div class="tile-header">
                                <span class="tile-ticker">${stock.ticker}</span>
                                <span class="tile-price">${priceStr}</span>
                            </div>
                            <div class="tile-name" title="${stock.name}">${stock.name}</div>
                            <div class="tile-bottom">
                                <span class="tile-pl-val">${plStr}</span>
                                ${diffBadgeHtml}
                            </div>
                        </div>
                    `;
                });

                html += `
                        </div>
                    </div>
                `;
            });

            if (html === '') {
                html = `
                    <div style="text-align: center; padding: 50px 20px; color: var(--text-muted); background: var(--card-bg); border-radius: var(--radius); border: 1px solid var(--border);">
                        <p style="font-size: 16px; font-weight: 600; margin-bottom: 6px;">Nenhuma ação encontrada para o filtro atual.</p>
                        <p style="font-size: 13px;">Tente buscar por outro termo ou selecione Todos os Setores.</p>
                    </div>
                `;
            }

            container.innerHTML = html;
        }

        function filterHeatmap(q) {
            heatmapSearchQuery = q;
            renderHeatmap();
        }

        function filterHeatmapSector(sec) {
            heatmapSelectedSector = sec;
            renderHeatmap();
        }

        function openDetailFromHeatmap(ticker) {
            switchAppTab('detail');
            changeTicker(ticker);
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }

        function openDetailAndEventsFromMap(ticker) {
            switchAppTab('detail');
            changeTicker(ticker);
            const drawer = document.getElementById('drawerCorporateEvents');
            const txt = document.getElementById('txtToggleEvents');
            const icon = document.getElementById('iconToggleEvents');
            if (drawer) {
                drawer.style.display = 'block';
                if (txt) txt.textContent = 'Ocultar Histórico';
                if (icon) icon.style.transform = 'rotate(180deg)';
                switchEventsTab('splits');
                loadEventsForTicker(ticker);
            }
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }

        let eventsMapSearchQuery = '';
        let eventsMapSelectedSector = 'ALL';
        let eventsMapSelectedYear = 'ALL';
        let eventsMapSelectedType = 'ALL';
        let eventsMapViewMode = 'timeline';

        function parseDateBRToISO(dtStr) {
            if (!dtStr || typeof dtStr !== 'string') return '0000-00-00';
            const parts = dtStr.trim().split('/');
            if (parts.length === 3) {
                return `${parts[2]}-${parts[1].padStart(2, '0')}-${parts[0].padStart(2, '0')}`;
            }
            return dtStr;
        }

        function classifyCorporateEvent(rawType) {
            const t = (rawType || '').toUpperCase();
            if (t.includes('DESDOBRAMENTO')) {
                return { category: 'SPLIT', colorClass: 'color-ev-split', shortLabel: 'SPLIT', icon: '🟢', fullLabel: 'Desdobramento (Split)' };
            }
            if (t.includes('GRUPAMENTO')) {
                return { category: 'INPLIT', colorClass: 'color-ev-inplit', shortLabel: 'INPLIT', icon: '🔴', fullLabel: 'Grupamento (Inplit)' };
            }
            if (t.includes('BONIFICA')) {
                return { category: 'BONUS', colorClass: 'color-ev-bonus', shortLabel: 'BONIFICAÇÃO', icon: '🔵', fullLabel: 'Bonificação em Ações' };
            }
            if (t.includes('CIS RED CAP') || t.includes('CISAO') || t.includes('CISÃO')) {
                return { category: 'CIS', colorClass: 'color-ev-cis', shortLabel: 'CIS RED CAP', icon: '🟣', fullLabel: 'Cisão / Redução de Capital' };
            }
            return { category: 'OTHER', colorClass: 'color-ev-other', shortLabel: t || 'EVENTO', icon: '🟡', fullLabel: t || 'Evento Societário' };
        }

        function formatEventRatioAndEffect(category, rawType, ratio, desc) {
            if (category === 'CIS') {
                const r = (ratio || '').toString().replace('%', '');
                return { ratioText: `${r}%`, effectText: `Cisão / Red. Cap. (${r}%)` };
            }
            if (category === 'OTHER') {
                const r = (ratio || '').toString();
                const d = (desc && desc !== ratio) ? desc : `${rawType}: Fator ${r}`;
                return { ratioText: r.includes('%') || r.includes(':') ? r : `${r}%`, effectText: d };
            }
            return { ratioText: ratio || '-', effectText: desc || rawType || '-' };
        }

        function buildAllFlatCorporateEvents() {
            const list = [];
            Object.keys(CORPORATE_EVENTS_MAP || {}).forEach(ticker => {
                const entry = CORPORATE_EVENTS_MAP[ticker];
                if (!entry) return;
                const compName = (DATA[ticker] && DATA[ticker].company) ? DATA[ticker].company : (entry.company || ticker);
                const sector = SECTOR_MAP[ticker] || 'Outros';
                const rawEvents = [
                    ...(entry.splits || []),
                    ...(entry.inplits || []),
                    ...(entry.bonuses || [])
                ];
                rawEvents.forEach(ev => {
                    const cls = classifyCorporateEvent(ev.type);
                    const isoDate = parseDateBRToISO((ev.date_com && ev.date_com !== '-') ? ev.date_com : ev.date_approval);
                    const yearNum = parseInt(isoDate.substring(0, 4), 10) || 0;
                    const fmt = formatEventRatioAndEffect(cls.category, ev.type, ev.ratio, ev.description);
                    list.push({
                        ticker: ticker,
                        company: compName,
                        sector: sector,
                        rawType: ev.type || 'EVENTO',
                        category: cls.category,
                        colorClass: cls.colorClass,
                        shortLabel: cls.shortLabel,
                        icon: cls.icon,
                        fullLabel: cls.fullLabel,
                        ratio: fmt.ratioText,
                        description: fmt.effectText,
                        dateCom: ev.date_com || '-',
                        dateApproval: ev.date_approval || '-',
                        isoDate: isoDate,
                        year: yearNum
                    });
                });
            });
            list.sort((a, b) => b.isoDate.localeCompare(a.isoDate));
            return list;
        }

        function filterEventsType(type, el) {
            if (eventsMapSelectedType === type && type !== 'ALL') {
                eventsMapSelectedType = 'ALL';
            } else {
                eventsMapSelectedType = type;
            }
            document.querySelectorAll('#tabEventsContent .heatmap-legend .legend-item').forEach(item => item.classList.remove('active'));
            if (eventsMapSelectedType === 'ALL') {
                const btnAll = document.getElementById('btnFilterEvAll');
                if (btnAll) btnAll.classList.add('active');
            } else if (el) {
                el.classList.add('active');
            }
            renderEventsHeatmap();
        }

        function filterEventsMap(q) {
            eventsMapSearchQuery = q || '';
            renderEventsHeatmap();
        }

        function filterEventsSector(sec) {
            eventsMapSelectedSector = sec || 'ALL';
            renderEventsHeatmap();
        }

        function filterEventsYear(yr) {
            eventsMapSelectedYear = yr || 'ALL';
            renderEventsHeatmap();
        }

        function setEventsViewMode(mode, btn) {
            eventsMapViewMode = mode;
            document.querySelectorAll('#btnEvViewSector, #btnEvViewTimeline').forEach(b => b.classList.remove('active'));
            if (btn) btn.classList.add('active');
            renderEventsHeatmap();
        }

        function renderEventsHeatmap() {
            const container = document.getElementById('eventsMapContainer');
            if (!container) return;

            const secSelect = document.getElementById('eventsSectorFilter');
            if (secSelect && secSelect.options.length <= 1) {
                const uniqueSecs = Array.from(new Set(Object.values(SECTOR_MAP))).sort();
                uniqueSecs.forEach(s => {
                    const opt = document.createElement('option');
                    opt.value = s;
                    opt.textContent = `${SECTOR_ICONS[s] || '📁'} ${s}`;
                    secSelect.appendChild(opt);
                });
            }

            const allEvents = buildAllFlatCorporateEvents();
            const q = eventsMapSearchQuery.trim().toLowerCase();
            const counts = { ALL: 0, SPLIT: 0, INPLIT: 0, BONUS: 0, CIS: 0, OTHER: 0 };

            const filtered = allEvents.filter(ev => {
                if (eventsMapSelectedSector !== 'ALL' && ev.sector !== eventsMapSelectedSector) return false;
                if (eventsMapSelectedYear !== 'ALL') {
                    if (eventsMapSelectedYear === '2025_2026' && (ev.year < 2025 || ev.year > 2026)) return false;
                    if (eventsMapSelectedYear === '2020_2024' && (ev.year < 2020 || ev.year > 2024)) return false;
                    if (eventsMapSelectedYear === '2015_2019' && (ev.year < 2015 || ev.year > 2019)) return false;
                    if (eventsMapSelectedYear === 'PRE_2015' && ev.year >= 2015) return false;
                }
                if (q) {
                    const hay = `${ev.ticker} ${ev.company} ${ev.rawType} ${ev.ratio} ${ev.description} ${ev.dateCom}`.toLowerCase();
                    if (!hay.includes(q)) return false;
                }
                counts.ALL++;
                counts[ev.category] = (counts[ev.category] || 0) + 1;
                if (eventsMapSelectedType !== 'ALL' && ev.category !== eventsMapSelectedType) return false;
                return true;
            });

            const setTxt = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
            setTxt('cntEvAll', counts.ALL);
            setTxt('cntEvSplit', counts.SPLIT);
            setTxt('cntEvInplit', counts.INPLIT);
            setTxt('cntEvBonus', counts.BONUS);
            setTxt('cntEvCis', counts.CIS);
            setTxt('cntEvOther', counts.OTHER);
            setTxt('badgeTotalEventsTab', `${filtered.length} Eventos`);

            const renderTile = (ev) => `
                <div class="event-stock-tile ${ev.colorClass}" onclick="openDetailAndEventsFromMap('${ev.ticker}')" title="${ev.ticker} - ${ev.company}&#10;Evento: ${ev.fullLabel}&#10;Proporção / Fator: ${ev.ratio} (${ev.description})&#10;Data-Com: ${ev.dateCom}&#10;Aprovação: ${ev.dateApproval}&#10;Clique para abrir os gráficos da ação">
                    <div class="event-tile-top">
                        <span class="tile-ticker">${ev.ticker}</span>
                        <span class="event-tile-type-pill">${ev.shortLabel}</span>
                    </div>
                    <div class="tile-name" title="${ev.company}">${ev.company}</div>
                    <div class="event-tile-desc" title="${ev.description}">${ev.description}</div>
                    <div class="event-tile-bottom">
                        <span class="event-tile-ratio" title="Proporção / Fator">${ev.ratio}</span>
                        <span class="event-tile-date" title="Data-Com na B3">📅 ${ev.dateCom}</span>
                    </div>
                </div>
            `;

            let html = '';

            if (eventsMapViewMode === 'timeline') {
                const byYear = {};
                filtered.forEach(ev => {
                    const yKey = ev.year > 0 ? String(ev.year) : 'Sem Data';
                    if (!byYear[yKey]) byYear[yKey] = [];
                    byYear[yKey].push(ev);
                });
                const yearsSorted = Object.keys(byYear).sort((a, b) => b.localeCompare(a));
                yearsSorted.forEach(yr => {
                    const list = byYear[yr];
                    html += `
                        <div class="sector-group">
                            <div class="sector-title">
                                <div class="sector-title-text">
                                    <span>🗓️</span>
                                    <span>Ano de ${yr}</span>
                                </div>
                                <span class="sector-count-badge">${list.length} eventos</span>
                            </div>
                            <div class="events-cards-grid">
                                ${list.map(renderTile).join('')}
                            </div>
                        </div>
                    `;
                });
            } else {
                const sectorGroups = {};
                filtered.forEach(ev => {
                    if (!sectorGroups[ev.sector]) sectorGroups[ev.sector] = [];
                    sectorGroups[ev.sector].push(ev);
                });
                const sectorOrder = [
                    'Financeiro & Seguros', 'Petróleo, Gás & Combustíveis', 'Energia & Saneamento',
                    'Mineração & Siderurgia', 'Consumo & Alimentos', 'Varejo & Consumo Cíclico',
                    'Construção & Imobiliário', 'Saúde & Cuidados', 'Transporte & Bens Industriais',
                    'Tecnologia & Telecom', 'Educação', 'Outros'
                ];
                sectorOrder.forEach(secName => {
                    const list = sectorGroups[secName];
                    if (!list || list.length === 0) return;
                    const icon = SECTOR_ICONS[secName] || '📁';
                    html += `
                        <div class="sector-group">
                            <div class="sector-title">
                                <div class="sector-title-text">
                                    <span>${icon}</span>
                                    <span>${secName}</span>
                                </div>
                                <span class="sector-count-badge">${list.length} eventos</span>
                            </div>
                            <div class="events-cards-grid">
                                ${list.map(renderTile).join('')}
                            </div>
                        </div>
                    `;
                });
            }

            if (html === '') {
                html = `
                    <div style="text-align: center; padding: 50px 20px; color: var(--text-muted); background: var(--card-bg); border-radius: var(--radius); border: 1px solid var(--border);">
                        <p style="font-size: 16px; font-weight: 600; margin-bottom: 6px;">Nenhum evento societário encontrado para o filtro selecionado.</p>
                        <p style="font-size: 13px;">Tente limpar a busca ou selecionar "Todos" na barra de tipos de evento.</p>
                    </div>
                `;
            }

            container.innerHTML = html;
        }
        window.addEventListener('DOMContentLoaded', () => {
            try {
                const totalEv = buildAllFlatCorporateEvents().length;
                const badge = document.getElementById('badgeTotalEventsTab');
                if (badge && totalEv > 0) badge.textContent = `${totalEv} Eventos`;
            } catch (e) {}
        });
    

        window.onload = function() {

            initSelect();

            renderCharts();
            updateHeaderSubtitle(currentTicker);
            updateEventsDrawerForTicker(currentTicker);

        };



                // Auditoria Continua: Dicionario de anomalias ativas por ticker
        var ACTIVE_ANOMALIES_BY_TICKER = {};

        function updateTickerAnomalyIndicator(ticker) {
            var badge = document.getElementById('tickerAnomalyBadge');
            var svg = document.getElementById('tickerAnomalySvg');
            if (!badge || !svg) return;

            var anomalies = ACTIVE_ANOMALIES_BY_TICKER[ticker] || [];
            if (anomalies.length > 0) {
                var hasCritical = anomalies.some(function(a) { return a.severity === 'CRITICAL'; });
                badge.className = hasCritical ? 'ticker-anomaly-critical' : 'ticker-anomaly-warning';
                var titles = anomalies.map(function(a) { return '[' + a.severity + '] ' + a.metric_name + ': ' + a.diagnosis; }).join(' | ');
                badge.title = 'Alerta: ' + anomalies.length + ' anomalia(s) detectada(s) em ' + ticker + ' — ' + titles + ' (Clique para abrir o Painel de Auditoria Detalhado)';
                badge.style.display = 'inline-flex';
                if (hasCritical) {
                    svg.style.filter = 'drop-shadow(0 0 6px rgba(239, 68, 68, 0.9))';
                    svg.setAttribute('stroke', '#ef4444');
                } else {
                    svg.style.filter = 'drop-shadow(0 0 6px rgba(245, 158, 11, 0.9))';
                    svg.setAttribute('stroke', '#f59e0b');
                }
            } else {
                badge.className = '';
                badge.style.display = 'none';
            }
        }

        (function initAnomalyBadge() {
            fetch('anomalies_data.json')
                .then(function(res) {
                    if (!res.ok) throw new Error('Status ' + res.status);
                    return res.json();
                })
                .then(function(data) {
                    ACTIVE_ANOMALIES_BY_TICKER = {};
                    if (data && data.anomalies) {
                        data.anomalies.forEach(function(a) {
                            if (!a.ticker) return;
                            if (!ACTIVE_ANOMALIES_BY_TICKER[a.ticker]) {
                                ACTIVE_ANOMALIES_BY_TICKER[a.ticker] = [];
                            }
                            ACTIVE_ANOMALIES_BY_TICKER[a.ticker].push(a);
                        });
                    }
                    if (typeof currentTicker !== 'undefined') {
                        updateTickerAnomalyIndicator(currentTicker);
                    }
                    var badge = document.getElementById('anomalyFooterBadge');
                    var textEl = document.getElementById('anomalyStatusText');
                    if (!badge || !textEl) return;
                    var total = data.total_active || 0;
                    var critical = data.critical_count || 0;
                    if (total > 0) {
                        badge.classList.add('badge-anomaly-active');
                        badge.classList.remove('badge-anomaly-clean');
                        textEl.textContent = total + (total > 1 ? ' anomalias' : ' anomalia');
                        badge.title = total + ' anomalias detectadas na auditoria. Clique para auditar.';
                    } else {
                        badge.classList.add('badge-anomaly-clean');
                        badge.classList.remove('badge-anomaly-active');
                        textEl.textContent = 'Sem anomalias ativas';
                        badge.title = 'Nenhuma anomalia ativa detectada. Base consistente.';
                    }
                })
                .catch(function(err) {
                    var badge = document.getElementById('anomalyFooterBadge');
                    var textEl = document.getElementById('anomalyStatusText');
                    if (badge && textEl) {
                        badge.classList.add('badge-anomaly-clean');
                        textEl.textContent = 'Auditoria';
                    }
                });
        })();

        const MacroModule = (function () {
            'use strict';

            let initialized = false;
            let liveLoaded = false;
            let copomYear = 2026;
            let curveKind = 'pre';
            let curveBack = 1;
            let txSelected = 0;
            let regimeSelected = 'base';

            const DEFAULT_COPOM = {
                2026: [
                    { date: '2026-01-28', rate: 15.0, label: '15,00% (manutenção)' },
                    { date: '2026-03-18', rate: 14.75, label: '14,75% (−0,25)' },
                    { date: '2026-04-29', rate: 14.5, label: '14,50% (−0,25)' },
                    { date: '2026-06-17', rate: 14.25, label: '14,25% (−0,25)' },
                    { date: '2026-08-05', rate: 14.0, label: '14,00% (−0,25)' },
                    { date: '2026-09-16', rate: 13.75, label: '13,75% (−0,25)' },
                    { date: '2026-11-04', rate: 13.75, label: '13,75% (manutenção)' },
                    { date: '2026-12-09', rate: null, label: null }
                ],
                2027: [
                    { date: '2027-01-27', rate: null, label: null },
                    { date: '2027-03-17', rate: null, label: null },
                    { date: '2027-04-28', rate: null, label: null },
                    { date: '2027-06-16', rate: null, label: null },
                    { date: '2027-08-04', rate: null, label: null },
                    { date: '2027-09-22', rate: null, label: null },
                    { date: '2027-10-27', rate: null, label: null },
                    { date: '2027-12-08', rate: null, label: null }
                ]
            };

            const DEFAULT_FOMC = [
                '2026-01-28', '2026-03-18', '2026-04-29', '2026-06-17',
                '2026-07-29', '2026-09-16', '2026-10-28', '2026-12-09',
                '2027-01-27', '2027-03-17', '2027-04-28', '2027-06-09',
                '2027-07-28', '2027-09-15', '2027-10-27', '2027-12-08'
            ];

            const state = {
                indicators: (MACRO_DATA && MACRO_DATA.indicators) ? JSON.parse(JSON.stringify(MACRO_DATA.indicators)) : {},
                copom_meetings: (MACRO_DATA && MACRO_DATA.copom_meetings) ? JSON.parse(JSON.stringify(MACRO_DATA.copom_meetings)) : JSON.parse(JSON.stringify(DEFAULT_COPOM)),
                fomc_dates: (MACRO_DATA && MACRO_DATA.fomc_dates && MACRO_DATA.fomc_dates.length) ? MACRO_DATA.fomc_dates : DEFAULT_FOMC,
                focus: (MACRO_DATA && MACRO_DATA.focus) ? JSON.parse(JSON.stringify(MACRO_DATA.focus)) : {},
                curva: (MACRO_DATA && MACRO_DATA.curva) ? MACRO_DATA.curva : { historico: {} },
                atualizado_em: (MACRO_DATA && MACRO_DATA.atualizado_em) ? MACRO_DATA.atualizado_em : ''
            };

            const MONTH_NAMES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
            const WEEKDAYS = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'];
            const esc = s => String(s == null ? '' : s)
                .replaceAll('&', '&amp;')
                .replaceAll('<', '&lt;')
                .replaceAll('>', '&gt;')
                .replaceAll('"', '&quot;')
                .replaceAll("'", '&#39;');
            const pad2 = n => String(n).padStart(2, '0');
            const fmtNum = (v, d = 2) => (v == null || isNaN(v)) ? '—' : Number(v).toLocaleString('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });
            const fmtPct = (v, d = 2) => (v == null || isNaN(v)) ? '—' : fmtNum(v, d) + '%';
            const isLight = () => document.body.classList.contains('theme-light');

            function nowBRT() {
                try {
                    const parts = new Intl.DateTimeFormat('en-CA', {
                        timeZone: 'America/Sao_Paulo', year: 'numeric', month: '2-digit', day: '2-digit',
                        hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false
                    }).formatToParts(new Date()).reduce((acc, p) => { acc[p.type] = p.value; return acc; }, {});
                    return new Date(+parts.year, +parts.month - 1, +parts.day, +parts.hour % 24, +parts.minute, +parts.second);
                } catch (_) {
                    return new Date();
                }
            }
            function todayBRT() {
                const n = nowBRT();
                return new Date(n.getFullYear(), n.getMonth(), n.getDate());
            }
            function parseISO(s) {
                const p = String(s || '').split('-').map(Number);
                return new Date(p[0], (p[1] || 1) - 1, p[2] || 1);
            }
            function toISO(d) { return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`; }
            function toBR(d) { return `${pad2(d.getDate())}/${pad2(d.getMonth() + 1)}/${d.getFullYear()}`; }
            function toBRShort(d) { return `${pad2(d.getDate())}/${pad2(d.getMonth() + 1)}`; }
            function addDays(d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); }

            const holidayCache = {};
            function easter(y) {
                const a = y % 19, b = Math.floor(y / 100), c = y % 100, d = Math.floor(b / 4), e = b % 4;
                const f = Math.floor((b + 8) / 25), g = Math.floor((b - f + 1) / 3), h = (19 * a + b - d - g + 15) % 30;
                const i = Math.floor(c / 4), k = c % 4, l = (32 + 2 * e + 2 * i - h - k) % 7;
                const m = Math.floor((a + 11 * h + 22 * l) / 451);
                const month = Math.floor((h + l - 7 * m + 114) / 31);
                const day = ((h + l - 7 * m + 114) % 31) + 1;
                return new Date(y, month - 1, day);
            }
            function b3Holidays(y, includeYearEnd = true) {
                const cacheKey = (includeYearEnd ? 'b' : 'n') + y;
                if (holidayCache[cacheKey]) return holidayCache[cacheKey];
                const e = easter(y);
                const s = new Set([
                    toISO(new Date(y, 0, 1)), toISO(addDays(e, -48)), toISO(addDays(e, -47)),
                    toISO(addDays(e, -2)), toISO(new Date(y, 3, 21)), toISO(new Date(y, 4, 1)),
                    toISO(addDays(e, 60)), toISO(new Date(y, 8, 7)), toISO(new Date(y, 9, 12)),
                    toISO(new Date(y, 10, 2)), toISO(new Date(y, 10, 15)), toISO(new Date(y, 11, 25))
                ]);
                if (y >= 2024) s.add(toISO(new Date(y, 10, 20)));
                if (includeYearEnd) {
                    s.add(`${y}-12-24`);
                    s.add(`${y}-12-31`);
                }
                holidayCache[cacheKey] = s;
                return s;
            }
            function isBusinessDay(d, b3 = true) {
                const wd = d.getDay();
                if (wd === 0 || wd === 6) return false;
                return !b3Holidays(d.getFullYear(), b3).has(toISO(d));
            }
            function nextBusinessDay(d, b3 = true) {
                let x = new Date(d);
                while (!isBusinessDay(x, b3)) x = addDays(x, 1);
                return x;
            }
            function businessDaysBetween(from, to, b3 = false) {
                let n = 0, d = addDays(from, 1);
                while (d <= to) {
                    if (isBusinessDay(d, b3)) n++;
                    d = addDays(d, 1);
                }
                return n;
            }
            function getDiJanuaryVertices(count = 8) {
                const today = todayBRT(), out = [];
                for (let y = today.getFullYear() + 1; out.length < count; y++) {
                    const exp = nextBusinessDay(new Date(y, 0, 1), true);
                    if (exp < today) continue;
                    out.push({ code: `DI1F${String(y).slice(2)}`, expiry: exp, du: businessDaysBetween(today, exp, false) });
                }
                return out;
            }
            function allCopomDatesFlat() {
                const out = [];
                Object.keys(state.copom_meetings || {}).sort().forEach(yr => {
                    (state.copom_meetings[yr] || []).forEach(item => { if (item && item.date) out.push(item.date); });
                });
                return out;
            }

            function renderTopBadgeAndKPIs() {
                const ind = state.indicators || {};
                const selicV = ind.selic ? ind.selic.value : null;
                const cdiV = ind.cdi ? ind.cdi.value : null;
                const ipcaV = ind.ipca12m ? ind.ipca12m.value : null;
                const realV = (selicV != null && ipcaV != null) ? (((1 + selicV / 100) / (1 + ipcaV / 100) - 1) * 100) : ind.realRate;

                const topBadge = document.getElementById('badgeMacroSelic');
                if (topBadge && selicV != null) topBadge.textContent = `Selic ${fmtPct(selicV)}`;

                const setTxt = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
                setTxt('mcKpiSelic', fmtPct(selicV));
                setTxt('mcKpiSelicSrc', ind.selic ? `${ind.selic.src || 'BCB'} · ${ind.selic.date || '--'}` : 'BCB · SGS 432');
                setTxt('mcKpiCdi', fmtPct(cdiV));
                setTxt('mcKpiCdiSrc', ind.cdi ? `${ind.cdi.src || 'BCB'} · ${ind.cdi.date || '--'}` : 'BCB · SGS 4389');
                setTxt('mcKpiIpca12', fmtPct(ipcaV));
                setTxt('mcKpiIpcaSrc', ind.ipca12m ? `${ind.ipca12m.src || 'IBGE'} · ${ind.ipca12m.date || '--'}` : 'IBGE · SGS 13522');
                setTxt('mcKpiReal', fmtPct(realV));

                const td = todayBRT();
                const nextDt = allCopomDatesFlat().map(parseISO).find(d => d >= td);
                if (nextDt) {
                    const du = businessDaysBetween(td, nextDt, true);
                    setTxt('mcKpiNextCopom', `${WEEKDAYS[nextDt.getDay()]} ${toBRShort(nextDt)}`);
                    setTxt('mcKpiNextCopomSub', `${du} dias úteis até a decisão`);
                } else {
                    setTxt('mcKpiNextCopom', 'A definir');
                }
            }

            function renderCopomChart() {
                const container = document.getElementById('mcCopomChart');
                if (!container) return;

                const curYear = todayBRT().getFullYear();
                const yearsAvail = Object.keys(state.copom_meetings || {}).map(Number).filter(Boolean).sort();
                if (!yearsAvail.includes(copomYear)) copomYear = yearsAvail.includes(curYear) ? curYear : (yearsAvail[0] || 2026);

                const meetings = (state.copom_meetings[String(copomYear)] || DEFAULT_COPOM[copomYear] || []);
                const kicker = document.getElementById('mcCopomKicker');
                if (kicker) kicker.textContent = `DECISÕES DO COPOM EM ${copomYear}`;

                const done = meetings.filter(m => m.rate != null && !isNaN(m.rate)).map(m => ({ d: parseISO(m.date), v: Number(m.rate), label: m.label || '' }));
                const pending = meetings.filter(m => m.rate == null || isNaN(m.rate)).map(m => ({ d: parseISO(m.date) }));
                const n = Math.max(1, done.length + pending.length);

                const vals = done.map(p => p.v);
                const minV = vals.length ? Math.floor((Math.min(...vals) - 0.75) * 2) / 2 : 12.5;
                const maxV = vals.length ? Math.ceil((Math.max(...vals) + 0.5) * 2) / 2 : 15.5;
                const span = Math.max(1.0, maxV - minV);

                const W = 640, H = 228, L = 48, R = 14, T = 20, B = 44;
                const x = i => L + (i + 0.5) * (W - L - R) / n;
                const y = v => T + (maxV - v) / span * (H - T - B);
                const light = isLight();
                const mutedColor = light ? '#475569' : '#94a3b8';
                const barBase = light ? '#0f172a' : '#1e3a5f';
                const accentBar = light ? '#0284c7' : '#00d2ff';
                const pendingClr = light ? '#c2410c' : '#ff9100';

                let s = `<svg viewBox="0 0 ${W} ${H}" style="font-family: var(--font-mono);" role="img" aria-label="Trajetória da Selic em ${copomYear}">`;
                const step = span > 3 ? 1.0 : 0.5;
                for (let g = Math.ceil(minV / step) * step; g <= maxV + 0.001; g += step) {
                    const yy = y(g).toFixed(1);
                    s += `<line x1="${L}" x2="${W - R}" y1="${yy}" y2="${yy}" stroke="${mutedColor}" stroke-opacity="0.22" stroke-dasharray="3 3"/>`;
                    s += `<text x="4" y="${Number(yy) + 3}" font-size="9.5" fill="${mutedColor}">${fmtNum(g, 2)}%</text>`;
                }

                const bw = Math.min(44, (W - L - R) / n * 0.56);
                done.forEach((p, i) => {
                    const isLast = (i === done.length - 1);
                    const topY = y(p.v);
                    const hBar = Math.max(2, (H - B) - topY);
                    s += `<rect x="${(x(i) - bw / 2).toFixed(1)}" y="${topY.toFixed(1)}" width="${bw.toFixed(1)}" height="${hBar.toFixed(1)}" rx="4" fill="${isLast ? accentBar : barBase}" opacity="${isLast ? '0.95' : '0.82'}"><title>${toBR(p.d)} · ${esc(p.label || fmtPct(p.v))}</title></rect>`;
                    s += `<text x="${x(i).toFixed(1)}" y="${(topY - 6).toFixed(1)}" font-size="10" font-weight="700" text-anchor="middle" fill="${isLast ? accentBar : mutedColor}">${fmtNum(p.v, 2)}</text>`;
                    s += `<text x="${x(i).toFixed(1)}" y="${H - 25}" font-size="9.5" text-anchor="middle" fill="${mutedColor}">${MONTH_NAMES[p.d.getMonth()]}</text>`;
                });

                pending.forEach((p, j) => {
                    const i = done.length + j;
                    s += `<rect x="${(x(i) - bw / 2).toFixed(1)}" y="${T + 10}" width="${bw.toFixed(1)}" height="${H - B - T - 10}" rx="4" fill="none" stroke="${pendingClr}" stroke-width="1.5" stroke-dasharray="4 3"/>`;
                    s += `<text x="${x(i).toFixed(1)}" y="${((H - B + T) / 2 + 4).toFixed(1)}" font-size="11" text-anchor="middle" fill="${pendingClr}" font-weight="700">?</text>`;
                    s += `<text x="${x(i).toFixed(1)}" y="${H - 25}" font-size="9.5" text-anchor="middle" fill="${pendingClr}">${toBRShort(p.d)}</text>`;
                });

                s += `<text x="${W - R}" y="${H - 5}" font-size="9" text-anchor="end" fill="${mutedColor}">Meta Selic (% a.a.) · BCB SGS 432 · tracejado = próximas reuniões</text></svg>`;
                container.innerHTML = s;

                const descEl = document.getElementById('mcCopomDesc');
                if (descEl) {
                    if (done.length) {
                        const lastM = done[done.length - 1];
                        const firstM = done[0];
                        descEl.innerHTML = `Em <strong>${copomYear}</strong>, o Copom iniciou em <strong>${fmtPct(firstM.v)}</strong> e encontra-se em <strong>${esc(lastM.label || fmtPct(lastM.v))}</strong> (reunião de <strong>${toBR(lastM.d)}</strong>). Cortes na Selic tendem a fechar a ponta curta da curva DI e reduzir a taxa de desconto das ações domésticas na B3.`;
                    } else {
                        descEl.textContent = `Calendário oficial do Copom para ${copomYear}: todas as 8 reuniões ainda estão programadas; os valores serão preenchidos automaticamente após cada comunicado via série SGS 432.`;
                    }
                }
            }

            function renderFocusTable() {
                const tbody = document.getElementById('mcFocusBody');
                if (!tbody) return;
                const y0 = todayBRT().getFullYear();
                const years = [y0, y0 + 1, y0 + 2];
                document.querySelectorAll('[data-mc-focus-y]').forEach(th => {
                    th.textContent = years[+th.dataset.mcFocusY] || '';
                });

                const ROWS = [
                    ['IPCA', 'IPCA (%)', 2],
                    ['Selic', 'Selic fim de ano (%)', 2],
                    ['PIB Total', 'PIB (% cresc.)', 2],
                    ['Câmbio', 'Câmbio (R$/US$)', 2],
                    ['IGP-M', 'IGP-M (%)', 2]
                ];

                tbody.innerHTML = ROWS.map(([k, label, dec]) => {
                    const entry = (state.focus || {})[k];
                    const tds = years.map(yr => {
                        const yrStr = String(yr);
                        const v = entry && entry.byYear ? entry.byYear[yrStr] : null;
                        const p = entry && entry.prevByYear ? entry.prevByYear[yrStr] : null;
                        if (v == null || isNaN(v)) return `<td class="macro-neu">—</td>`;
                        let arrow = '<span class="macro-neu">=</span>';
                        if (p != null && !isNaN(p) && Math.abs(v - p) >= 1e-6) {
                            arrow = v > p ? '<span class="macro-neg" title="Subiu vs semana anterior">▲</span>' : '<span class="macro-pos" title="Caiu vs semana anterior">▼</span>';
                        }
                        return `<td>${fmtNum(v, dec)} ${arrow}</td>`;
                    }).join('');
                    return `<tr><td style="font-weight: 700;">${esc(label)}</td>${tds}</tr>`;
                }).join('');

                const dates = Object.values(state.focus || {}).map(r => r && r.date).filter(Boolean).sort();
                const dateBadge = document.getElementById('mcFocusDate');
                if (dateBadge) {
                    const latest = dates.length ? dates[dates.length - 1] : null;
                    dateBadge.textContent = latest ? `PESQUISA DE ${latest.split('-').reverse().join('/')}` : 'SNAPSHOT BCB';
                }
            }

            function renderDiVertices() {
                const el = document.getElementById('mcDiVertices');
                if (!el) return;
                el.innerHTML = getDiJanuaryVertices(8).map(v => `
                    <div class="macro-di-card">
                        <strong>${esc(v.code)}</strong>
                        <span class="dt">Vence ${toBR(v.expiry)}</span>
                        <span class="du">${v.du.toLocaleString('pt-BR')} DU</span>
                    </div>
                `).join('');
            }

            const bpStr = v => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(Math.round(v * 100)) + ' bps';
            function interpRealRate(pts, anos) {
                if (!pts || !pts.length) return null;
                if (anos < pts[0].anos) return (pts[0].anos - anos <= 0.6) ? pts[0].taxa : null;
                if (anos > pts[pts.length - 1].anos) return (anos - pts[pts.length - 1].anos <= 0.6) ? pts[pts.length - 1].taxa : null;
                for (let i = 1; i < pts.length; i++) {
                    if (anos <= pts[i].anos) {
                        const p = pts[i - 1], q = pts[i];
                        const denom = q.anos - p.anos;
                        if (Math.abs(denom) < 1e-6) return p.taxa;
                        return p.taxa + (q.taxa - p.taxa) * (anos - p.anos) / denom;
                    }
                }
                return null;
            }
            function calcBreakeven(dateKey) {
                const hist = (state.curva && state.curva.historico) ? state.curva.historico : {};
                const foto = hist[dateKey];
                if (!foto || !(foto.pre || []).length || !(foto.ipca || []).length) return [];
                return foto.pre.map(p => {
                    const real = interpRealRate(foto.ipca, p.anos);
                    if (real == null || (1 + real / 100) <= 0) return null;
                    return { venc: p.venc, anos: p.anos, v: ((1 + p.taxa / 100) / (1 + real / 100) - 1) * 100 };
                }).filter(Boolean);
            }

            function renderCurveSection() {
                const wrap = document.getElementById('mcCurveWrap');
                const chartEl = document.getElementById('mcCurveChart');
                if (!wrap || !chartEl) return;

                const hist = (state.curva && state.curva.historico) ? state.curva.historico : {};
                const datas = Object.keys(hist).filter(d => ((hist[d] && hist[d][curveKind]) || []).length > 0).sort();
                if (!datas.length) {
                    chartEl.innerHTML = `<div style="padding: 30px; text-align: center; color: var(--text-muted); font-size: 13px;">Curva do Tesouro Direto ainda sem histórico suficiente no cache.</div>`;
                    return;
                }

                const dH = datas[datas.length - 1];
                const dA = datas[Math.max(0, datas.length - 1 - curveBack)];
                const H = hist[dH][curveKind] || [];
                const A = (dA !== dH && hist[dA]) ? (hist[dA][curveKind] || []) : [];
                const mapA = Object.fromEntries(A.map(p => [p.venc, p]));
                const pares = H.map(p => ({ ...p, ant: mapA[p.venc] ? mapA[p.venc].taxa : p.taxa }));

                document.querySelectorAll('[data-mc-cc]').forEach(btn => {
                    const ok = datas.length > +btn.dataset.mcCc;
                    btn.disabled = !ok;
                    btn.style.opacity = ok ? '1' : '0.4';
                    btn.style.cursor = ok ? 'pointer' : 'not-allowed';
                });

                const narrow = (chartEl.clientWidth || 640) < 520;
                const W = narrow ? 360 : 640, Hh = narrow ? 250 : 295, L = 44, R = 14, T = 20, B = 34;
                const selicVal = (curveKind === 'pre' && state.indicators && state.indicators.selic) ? Number(state.indicators.selic.value) : null;
                const ys = H.map(p => p.taxa).concat(A.map(p => p.taxa)).concat(selicVal ? [selicVal] : []);
                const minRaw = ys.length ? Math.min(...ys) : 5;
                const maxRaw = ys.length ? Math.max(...ys) : 15;
                const y0 = Math.floor(minRaw * 2) / 2 - 0.25;
                const y1 = Math.max(y0 + 1.0, Math.ceil(maxRaw * 2) / 2 + 0.25);
                const x1 = Math.max(1, Math.ceil(Math.max(...H.map(p => p.anos), ...(A.length ? A.map(p => p.anos) : [1]))));

                const X = a => L + (a / x1) * (W - L - R);
                const Y = v => T + ((y1 - v) / (y1 - y0)) * (Hh - T - B);
                const pathOf = pts => pts.map((p, i) => (i ? 'L' : 'M') + X(p.anos).toFixed(1) + ' ' + Y(p.taxa).toFixed(1)).join(' ');

                const light = isLight();
                const mutedClr = light ? '#64748b' : '#94a3b8';
                const gridClr = light ? 'rgba(15,23,42,0.1)' : 'rgba(255,255,255,0.08)';
                const mainLine = light ? '#0284c7' : '#00d2ff';
                const prevLine = light ? '#94a3b8' : '#64748b';
                const dotText = light ? '#0f172a' : '#f1f5f9';
                const selicClr = light ? '#c2410c' : '#ff9100';

                let grid = '';
                const step = (y1 - y0) > 3 ? 1.0 : 0.5;
                for (let v = Math.ceil(y0 / step) * step; v <= y1 + 0.001; v += step) {
                    grid += `<line x1="${L}" x2="${W - R}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" stroke="${gridClr}" stroke-width="1"/>`;
                    grid += `<text x="${L - 6}" y="${(Y(v) + 3).toFixed(1)}" text-anchor="end" fill="${mutedClr}" font-size="10">${fmtNum(v, step < 1 ? 1 : 0)}%</text>`;
                }
                for (let a = 0; a <= x1; a += (x1 > 12 ? 5 : 1)) {
                    grid += `<text x="${X(a).toFixed(1)}" y="${Hh - B + 16}" text-anchor="middle" fill="${mutedClr}" font-size="10">${a}a</text>`;
                }

                const lbl = iso => toBRShort(parseISO(iso));
                const dots = H.map(p => {
                    const ant = mapA[p.venc];
                    const d = ant ? p.taxa - ant.taxa : 0;
                    return `<g><circle cx="${X(p.anos).toFixed(1)}" cy="${Y(p.taxa).toFixed(1)}" r="4.5" fill="${mainLine}"><title>${esc(p.titulo)} · ${fmtNum(p.taxa, 2)}% a.a.${ant ? ' · ' + bpStr(d) + ' vs ' + lbl(dA) : ''}</title></circle><text x="${X(p.anos).toFixed(1)}" y="${(Y(p.taxa) - 9).toFixed(1)}" text-anchor="middle" font-size="10" font-weight="700" fill="${dotText}">${fmtNum(p.taxa, 2)}</text></g>`;
                }).join('');

                chartEl.innerHTML = `<svg viewBox="0 0 ${W} ${Hh}" style="font-family: var(--font-mono);" role="img" aria-label="Curva de juros do Tesouro">
                    ${grid}
                    ${selicVal ? `<line x1="${L}" x2="${W - R}" y1="${Y(selicVal).toFixed(1)}" y2="${Y(selicVal).toFixed(1)}" stroke="${selicClr}" stroke-dasharray="4 4" stroke-width="1.5"/><text x="${W - R}" y="${(Y(selicVal) - 5).toFixed(1)}" text-anchor="end" fill="${selicClr}" font-size="10" font-weight="700">Selic ${fmtNum(selicVal, 2)}%</text>` : ''}
                    ${A.length ? `<path d="${pathOf(A)}" fill="none" stroke="${prevLine}" stroke-width="2" stroke-dasharray="5 4"/>` : ''}
                    <path d="${pathOf(H)}" fill="none" stroke="${mainLine}" stroke-width="2.5"/>
                    ${dots}
                    <g font-size="10" transform="translate(${L + 8},${T + 2})">
                        <line x1="0" x2="18" y1="0" y2="0" stroke="${mainLine}" stroke-width="2.5"/>
                        <text x="23" y="3" fill="${dotText}">${lbl(dH)}</text>
                        ${A.length ? `<line x1="72" x2="90" y1="0" y2="0" stroke="${prevLine}" stroke-width="2" stroke-dasharray="5 4"/><text x="95" y="3" fill="${mutedClr}">${lbl(dA)}</text>` : ''}
                    </g>
                </svg>`;

                const media = pares.reduce((acc, p) => acc + (p.taxa - p.ant), 0) / (pares.length || 1);
                const inc = H.length > 1 ? H[H.length - 1].taxa - H[0].taxa : 0;
                const incA = pares.length > 1 ? pares[pares.length - 1].ant - pares[0].ant : 0;
                const clsDelta = v => v > 0.005 ? 'macro-neg' : (v < -0.005 ? 'macro-pos' : 'macro-neu');

                const kpisEl = document.getElementById('mcCurveKpis');
                if (kpisEl) {
                    kpisEl.innerHTML = `
                        <div class="macro-curve-kpi">
                            <span class="lbl">Média</span>
                            <strong class="${clsDelta(media)}">${bpStr(media)}</strong>
                            <small>${media > 0.005 ? 'abriu' : (media < -0.005 ? 'fechou' : 'estável')} vs ${lbl(dA)}</small>
                        </div>
                        <div class="macro-curve-kpi">
                            <span class="lbl">Inclinação</span>
                            <strong>${Math.round(inc * 100)} bps</strong>
                            <small>longo − curto · ${bpStr(inc - incA)}</small>
                        </div>
                    `;
                }

                const barsEl = document.getElementById('mcCurveBars');
                if (barsEl) {
                    const mx = Math.max(0.05, ...pares.map(p => Math.abs(p.taxa - p.ant)));
                    barsEl.innerHTML = pares.map(p => {
                        const d = p.taxa - p.ant;
                        const w = Math.min(50, (Math.abs(d) / mx) * 50);
                        const barStyle = d >= 0 ? `left: 50%; width: ${w}%; background: #ef4444;` : `right: 50%; width: ${w}%; background: #22c55e;`;
                        return `<div class="macro-bar-row">
                            <span style="width: 38px; color: var(--text-muted);">${p.venc.slice(0, 4)}</span>
                            <div class="macro-bar-track">
                                <div style="position: absolute; top: 0; bottom: 0; left: 50%; width: 1px; background: var(--border-strong, #475569);"></div>
                                <div style="position: absolute; top: 0; bottom: 0; ${barStyle}"></div>
                            </div>
                            <span style="width: 58px; text-align: right;" class="${clsDelta(d)}">${bpStr(d)}</span>
                        </div>`;
                    }).join('');
                }

                const titleEl = document.getElementById('mcCurveTitle');
                if (titleEl) {
                    titleEl.textContent = Math.abs(media) < 0.02
                        ? 'Curva praticamente estável no período'
                        : (media > 0 ? `Curva abriu ${bpStr(media)} em média` : `Curva fechou ${bpStr(Math.abs(media)).replace('+', '')} em média`);
                }

                const readEl = document.getElementById('mcCurveRead');
                if (readEl) {
                    const curto = pares[0], longo = pares[pares.length - 1];
                    const dc = curto ? curto.taxa - curto.ant : 0;
                    const dl = longo ? longo.taxa - longo.ant : 0;
                    const forma = Math.abs(dl - dc) < 0.05
                        ? (media > 0.02 ? 'a curva subiu de forma paralela' : media < -0.02 ? 'a curva caiu de forma paralela' : 'a curva permaneceu estável')
                        : (dl > dc
                            ? (media > 0 ? 'os vértices longos subiram mais que os curtos (maior prêmio fiscal/inflação à frente)' : 'os curtos caíram mais que os longos (mercado precifica mais cortes de Selic)')
                            : (media > 0 ? 'os juros curtos subiram mais que os longos (curva achatou com Selic mais alta por mais tempo)' : 'os juros longos caíram mais que os curtos (alívio no prêmio de risco)'));
                    const impacto = curveKind === 'pre'
                        ? (media > 0.02 ? 'Juros maiores tendem a comprimir múltiplos P/L em ações domésticas, varejo e construção.' : media < -0.02 ? 'Juros menores tendem a aliviar o custo de capital e apoiar ações ligadas à economia local.' : '')
                        : 'A curva IPCA+ mostra o juro real livre de inflação paga pelo Tesouro.';
                    readEl.innerHTML = `<strong>Leitura:</strong> desde ${lbl(dA)}, ${forma}. ${impacto}`;
                }

                const srcEl = document.getElementById('mcCurveSrc');
                if (srcEl) {
                    srcEl.textContent = `Fonte: Tesouro Nacional / Tesouro Transparente (taxas oficiais de compra · títulos sem cupom) · Comparando ${lbl(dH)} vs ${lbl(dA)}.`;
                }

                renderBreakeven(dH, dA, lbl);
            }

            function renderBreakeven(dH, dA, lbl) {
                const wrap = document.getElementById('mcBeWrap');
                const barsEl = document.getElementById('mcBeBars');
                if (!wrap || !barsEl) return;

                const H = calcBreakeven(dH);
                const A = Object.fromEntries(calcBreakeven(dA).map(x => [x.venc, x.v]));
                if (!H.length) {
                    wrap.style.display = 'none';
                    return;
                }
                wrap.style.display = 'block';

                const maxB = Math.max(7, Math.ceil(Math.max(...H.map(x => x.v)) + 0.5));
                const pctW = v => Math.max(0, Math.min(100, (v / maxB) * 100));
                const metaClr = isLight() ? '#0f172a' : '#ffffff';

                barsEl.innerHTML = H.map(x => {
                    const prevV = A[x.venc];
                    const diff = prevV != null ? x.v - prevV : null;
                    const hot = x.v > 4.5;
                    const barClr = hot ? '#ef4444' : '#f59e0b';
                    const diffHtml = diff != null
                        ? ` <span class="${diff > 0.005 ? 'macro-neg' : (diff < -0.005 ? 'macro-pos' : 'macro-neu')}">${diff > 0 ? '+' : diff < 0 ? '−' : ''}${Math.abs(Math.round(diff * 100))} bps</span>`
                        : '';
                    return `<div class="macro-be-bar-wrap">
                        <div class="macro-be-bar-head">
                            <span style="color: var(--text-muted);">${x.venc.slice(0, 4)} <small>(${fmtNum(x.anos, 1)}a)</small></span>
                            <span><strong class="${hot ? 'macro-neg' : ''}">${fmtNum(x.v, 2)}% a.a.</strong>${diffHtml}</span>
                        </div>
                        <div class="macro-be-track">
                            <div style="position: absolute; top: 0; bottom: 0; left: ${pctW(1.5)}%; width: ${pctW(4.5) - pctW(1.5)}%; background: rgba(34,197,94,0.22);" title="Intervalo de tolerância da meta (1,5% a 4,5%)"></div>
                            <div style="position: absolute; top: 3px; bottom: 3px; left: 0; width: ${pctW(x.v)}%; background: ${barClr}; border-radius: 3px;"></div>
                            <div style="position: absolute; top: 0; bottom: 0; left: ${pctW(3.0)}%; width: 2px; background: ${metaClr};" title="Centro da meta de inflação: 3,0%"></div>
                            ${prevV != null ? `<div style="position: absolute; top: 0; bottom: 0; left: ${pctW(prevV)}%; width: 2px; background: #94a3b8;" title="${lbl(dA)}: ${fmtNum(prevV, 2)}%"></div>` : ''}
                        </div>
                    </div>`;
                }).join('') + `<div style="display: flex; flex-wrap: wrap; gap: 12px; font-family: var(--font-mono); font-size: 10px; color: var(--text-muted); margin-top: 6px;">
                    <span><strong style="color: var(--text-main);">|</strong> Meta 3,0%</span>
                    <span><span style="display:inline-block;width:10px;height:10px;background:rgba(34,197,94,0.35);vertical-align:middle;border-radius:2px;"></span> Tolerância 1,5%–4,5%</span>
                    <span><strong style="color: #94a3b8;">|</strong> Referência ${lbl(dA)}</span>
                </div>`;

                const fx = (state.focus || {}).IPCA;
                const yrs = (fx && fx.byYear) ? Object.keys(fx.byYear).filter(y => fx.byYear[y] != null).sort().slice(0, 4) : [];
                const beFocusEl = document.getElementById('mcBeFocus');
                if (beFocusEl) {
                    beFocusEl.innerHTML = `<span class="macro-kicker" style="margin-bottom: 6px;">FOCUS · IPCA ESPERADO</span>` +
                        (yrs.length
                            ? `<div style="display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 6px; text-align: center;">${yrs.map(y => `<div><span style="display:block;font-size:10px;color:var(--text-muted);">${y}</span><strong style="font-size:13px;">${fmtNum(fx.byYear[y], 2)}%</strong></div>`).join('')}</div>`
                            : `<span style="color: var(--text-muted);">Aguardando Focus BCB…</span>`);
                }

                const mediaBe = H.reduce((acc, x) => acc + x.v, 0) / H.length;
                const fmed = yrs.length ? yrs.reduce((acc, y) => acc + Number(fx.byYear[y]), 0) / yrs.length : null;
                const beTitleEl = document.getElementById('mcBeTitle');
                if (beTitleEl) beTitleEl.textContent = `Mercado precifica ~${fmtNum(mediaBe, 1)}% de inflação média ao ano`;

                const beReadEl = document.getElementById('mcBeRead');
                if (beReadEl) {
                    const statusStr = mediaBe > 4.5
                        ? 'a inflação implícita está <strong>acima do teto da meta (4,5%)</strong>.'
                        : (mediaBe > 3.5 ? 'a inflação implícita está acima do centro de 3%, dentro do intervalo de tolerância.' : 'a inflação implícita está próxima da meta de 3% (ancoragem favorável).');
                    const focusDiff = fmed != null
                        ? ` O Focus projeta média de ~${fmtNum(fmed, 1)}% ao ano${(mediaBe - fmed > 0.4) ? ' (a diferença extra reflete prêmio de risco exigido na curva).' : ' (mercado alinhado ao consenso).'}`
                        : '';
                    beReadEl.innerHTML = `<strong>Leitura:</strong> ${statusStr}${focusDiff}`;
                }
            }

            const REGIMES = {
                base: {
                    label: 'Base / Neutro',
                    marker: '50%',
                    title: 'Regime neutro: fluxo seletivo, juros domésticos guiam a bolsa.',
                    desc: 'Sem choque global dominante, a B3 responde principalmente a Copom, inflação e agenda fiscal. Setores sensíveis a juros (varejo, construção, small caps) reagem mais ao DI do que ao exterior.',
                    grid: [['IBOV / WIN', 'Lateral / segue DI', 'macro-neu'], ['Dólar / WDO', 'Ancorado no carry', 'macro-neu'], ['DI curto', 'Segue Copom', 'macro-neu'], ['Ouro', 'Estável', 'macro-neu']]
                },
                off: {
                    label: 'Risk-off (Aversão)',
                    marker: '15%',
                    title: 'Aversão a risco: investidores fogem para dólar, Treasuries e ouro.',
                    desc: 'Choques globais (recessão, conflitos, Fed mais duro) fortalecem o DXY. Mercados emergentes sofrem saída de capital: o dólar sobe, o Ibovespa cai e os vértices longos da curva DI abrem.',
                    grid: [['IBOV / WIN', 'Queda ▼', 'macro-neg'], ['Dólar / WDO', 'Alta ▲', 'macro-pos'], ['DI longo', 'Abre ▲', 'macro-neg'], ['Ouro', 'Alta ▲', 'macro-pos']]
                },
                on: {
                    label: 'Risk-on (Apetite)',
                    marker: '85%',
                    title: 'Apetite a risco: capital estrangeiro busca retorno em emergentes.',
                    desc: 'Com juros globais em queda e dólar global fraco, o diferencial de juros atrai fluxo para a B3. A bolsa sobe puxada por bancos e commodities, o real se aprecia e a curva DI fecha.',
                    grid: [['IBOV / WIN', 'Alta ▲', 'macro-pos'], ['Dólar / WDO', 'Queda ▼', 'macro-neg'], ['Curva DI', 'Fecha ▼', 'macro-pos'], ['Commodities', 'Alta ▲', 'macro-pos']]
                }
            };

            function setRegime(key) {
                regimeSelected = REGIMES[key] ? key : 'base';
                const btnsEl = document.getElementById('mcRegimeBtns');
                if (btnsEl) {
                    btnsEl.innerHTML = Object.entries(REGIMES).map(([k, v]) =>
                        `<button type="button" class="period-btn ${k === regimeSelected ? 'active' : ''}" onclick="MacroModule.setRegime('${k}')">${esc(v.label)}</button>`
                    ).join('');
                }
                const r = REGIMES[regimeSelected];
                const marker = document.getElementById('mcRegimeMarker');
                if (marker) marker.style.left = r.marker;
                const titleEl = document.getElementById('mcRegimeTitle');
                if (titleEl) titleEl.textContent = r.title;
                const descEl = document.getElementById('mcRegimeDesc');
                if (descEl) descEl.textContent = r.desc;
                const gridEl = document.getElementById('mcRegimeGrid');
                if (gridEl) {
                    gridEl.innerHTML = r.grid.map(([a, val, cls]) =>
                        `<div class="macro-di-card"><span style="font-size:10px;color:var(--text-muted);text-transform:uppercase;">${esc(a)}</span><strong class="${cls}" style="margin-top:4px;font-size:13.5px;">${esc(val)}</strong></div>`
                    ).join('');
                }
            }

            const TX_ASSETS = [
                ['WIN', 'IBOV / WIN'], ['WDO', 'Dólar'], ['DIc', 'DI curto'],
                ['DIl', 'DI longo'], ['VAR', 'Varejo'], ['BAN', 'Bancos'], ['CMD', 'VALE · PETR']
            ];
            const txNextOf = list => {
                const tISO = toISO(todayBRT());
                const found = (list || []).find(x => x >= tISO);
                return found ? parseISO(found) : null;
            };
            const txFirstWeekday = (wd) => {
                const t = todayBRT();
                for (let k = 0; k < 2; k++) {
                    const d = new Date(t.getFullYear(), t.getMonth() + k, 1);
                    while (d.getDay() !== wd) d.setDate(d.getDate() + 1);
                    if (d >= t) return d;
                }
                return null;
            };
            const txNextIPCA = () => {
                const t = todayBRT();
                let d = new Date(t.getFullYear(), t.getMonth(), 10);
                if (d < t) d = new Date(t.getFullYear(), t.getMonth() + 1, 10);
                return d;
            };

            const TX_SCENARIOS = [
                {
                    icon: '✂️', tag: 'COPOM', title: 'Copom corta mais que o esperado', short: 'Copom mais brando',
                    when: () => ['Próximo Copom', txNextOf(allCopomDatesFlat())],
                    steps: [
                        ['Gatilho', 'Corte maior que o consenso ou sinalização dovish'],
                        ['Juros', 'DI curto fecha forte; CDI futuro recua'],
                        ['Câmbio', 'Diferencial de juros encolhe e pressiona o dólar'],
                        ['Bolsa', 'Custo de capital cai: domésticas e varejo ganham']
                    ],
                    m: { WIN: 1, WDO: 1, DIc: -2, DIl: -1, VAR: 1, BAN: 0, CMD: 0 },
                    watch: ['Reação dos vértices DI1F27/F28 logo após o comunicado (18h30)', 'Se dólar sobe junto por perda de carry ou cai por entrada de fluxo', 'Tom sobre ancoragem de expectativas de inflação'],
                    fail: 'Se o mercado interpretar o corte como precipitado diante de inflação alta, o DI longo abre, o dólar dispara e a bolsa devolve a alta.',
                    tickers: ['IBOV', 'IFNC', 'MGLU3', 'CYRE3', 'ITUB4']
                },
                {
                    icon: '🛑', tag: 'COPOM', title: 'Copom mais duro que o esperado', short: 'Copom mais duro',
                    when: () => ['Próximo Copom', txNextOf(allCopomDatesFlat())],
                    steps: [
                        ['Gatilho', 'Pausa nos cortes, alta da Selic ou comunicado duro'],
                        ['Juros', 'DI curto abre; ponta longa pode achatar por credibilidade'],
                        ['Câmbio', 'Carry mais atrativo fortalece o real (dólar recua)'],
                        ['Bolsa', 'Taxa de desconto sobe: múltiplos P/L sofrem pressão']
                    ],
                    m: { WIN: -1, WDO: -1, DIc: 2, DIl: 0, VAR: -1, BAN: 0, CMD: 0 },
                    watch: ['Inclinação da curva (curto subindo e longo caindo = credibilidade)', 'Desempenho de varejo e construtoras na abertura seguinte', 'Revisões de Selic terminal no Boletim Focus'],
                    fail: 'Se o aperto for visto como insuficiente para conter o fiscal/inflação, o DI longo abre junto e o dólar também sobe.',
                    tickers: ['IBOV', 'IFNC', 'MGLU3', 'LREN3', 'BBAS3']
                },
                {
                    icon: '🔥', tag: 'INFLAÇÃO', title: 'IPCA acima do consenso', short: 'IPCA acima',
                    when: () => ['Próximo IPCA (≈ dia 10)', txNextIPCA()],
                    steps: [
                        ['Gatilho', 'Inflação mensal acima das projeções de mercado'],
                        ['Expectativa', 'Menor espaço para cortes ou maior risco de alta na Selic'],
                        ['Juros', 'DI curto e intermediário abrem às 9h'],
                        ['Bolsa', 'Setores sensíveis a juros perdem tração']
                    ],
                    m: { WIN: -1, WDO: 0, DIc: 1, DIl: 1, VAR: -1, BAN: 0, CMD: 0 },
                    watch: ['Qualidade da surpresa: núcleo e inflação de serviços pesam mais', 'Magnitude da surpresa (> 0,10 p.p. costuma movimentar o pregão)', 'Reação inicial do DI curto antes da abertura da bolsa'],
                    fail: 'Quando a alta decorre de itens voláteis (alimentos in natura, energia) com núcleos comportados, o efeito se dissipa rápido.',
                    tickers: ['IBOV', 'MGLU3', 'CYRE3', 'RADL3']
                },
                {
                    icon: '❄️', tag: 'INFLAÇÃO', title: 'IPCA abaixo do consenso', short: 'IPCA abaixo',
                    when: () => ['Próximo IPCA (≈ dia 10)', txNextIPCA()],
                    steps: [
                        ['Gatilho', 'Inflação mensal abaixo das projeções'],
                        ['Expectativa', 'Abre espaço para alívio monetário'],
                        ['Juros', 'Curva DI fecha em toda a estrutura'],
                        ['Bolsa', 'Varejo, construção e cíclicos domésticos ganham']
                    ],
                    m: { WIN: 1, WDO: 0, DIc: -1, DIl: -1, VAR: 1, BAN: 0, CMD: 0 },
                    watch: ['Desaceleração em serviços subjacentes', 'Se a bolsa acompanha o fechamento do DI ou é travada pelo exterior'],
                    fail: 'Inflação muito baixa decorrente de recessão forte assusta quanto à revisão de lucros corporativos.',
                    tickers: ['IBOV', 'IFNC', 'MGLU3', 'CYRE3', 'WEGE3']
                },
                {
                    icon: '🦅', tag: 'EUA', title: 'Fed duro / payroll forte', short: 'Fed duro',
                    when: () => ['Próximo FOMC', txNextOf(state.fomc_dates), 'Payroll (1ª sexta)', txFirstWeekday(5)],
                    steps: [
                        ['Gatilho', 'Juros dos EUA altos por mais tempo ou emprego forte'],
                        ['Global', 'Treasuries (US10Y) e dólar global (DXY) sobem'],
                        ['Fluxo', 'Redução de alocação estrangeira em emergentes'],
                        ['Brasil', 'Dólar sobe, DI longo abre e Ibovespa recua']
                    ],
                    m: { WIN: -1, WDO: 1, DIc: 0, DIl: 1, VAR: -1, BAN: 0, CMD: -1 },
                    watch: ['US10Y e DXY no minuto da divulgação (9h30 ou 10h30 BRT)', 'S&P 500 futuro e moedas pares (MXN/BRL)'],
                    fail: 'Emprego forte com inflação comportada pode sinalizar pouso suave, impulsionando o S&P 500 e anulando a queda local.',
                    tickers: ['IBOV', 'VALE3', 'PETR4', 'WEGE3']
                },
                {
                    icon: '🕊️', tag: 'EUA', title: 'Fed brando / payroll fraco', short: 'Fed brando',
                    when: () => ['Próximo FOMC', txNextOf(state.fomc_dates), 'Payroll (1ª sexta)', txFirstWeekday(5)],
                    steps: [
                        ['Gatilho', 'Fed sinaliza cortes ou desaceleração controlada nos EUA'],
                        ['Global', 'US10Y e DXY recuam; apetite global a risco cresce'],
                        ['Fluxo', 'Capital externo retorna a emergentes e commodities'],
                        ['Brasil', 'Dólar recua, DI longo fecha e bolsa avança']
                    ],
                    m: { WIN: 1, WDO: -1, DIc: 0, DIl: -1, VAR: 1, BAN: 0, CMD: 1 },
                    watch: ['Enfraquecimento amplo do DXY', 'Fluxo estrangeiro na B3 e avanço de commodities'],
                    fail: 'Payroll fraco demais pode acender temores de recessão global, disparando aversão a risco (risk-off).',
                    tickers: ['IBOV', 'VALE3', 'PETR4', 'ITUB4', 'BBAS3']
                },
                {
                    icon: '⚠️', tag: 'FISCAL', title: 'Risco fiscal no Brasil', short: 'Risco fiscal',
                    when: () => ['Sem data fixa', null],
                    steps: [
                        ['Gatilho', 'Expansão de gastos ou afrouxamento da meta fiscal'],
                        ['Prêmio', 'Investidores exigem maior prêmio de risco país'],
                        ['Juros & Câmbio', 'DI longo abre forte e dólar dispara simultaneamente'],
                        ['Bolsa', 'Estatais, bancos e varejo sofrem compressão de múltiplos']
                    ],
                    m: { WIN: -1, WDO: 2, DIc: 1, DIl: 2, VAR: -1, BAN: -1, CMD: 0 },
                    watch: ['DI longo (DI1F31+) e dólar subindo juntos', 'Resiliência relativa de exportadoras com receita em dólar'],
                    fail: 'Ambiente externo extremamente benigno (dólar global desabando) pode mascarar o ruído fiscal temporariamente.',
                    tickers: ['IBOV', 'IFNC', 'PETR4', 'BBAS3', 'WEGE3']
                },
                {
                    icon: '🏭', tag: 'CHINA', title: 'China anuncia estímulos', short: 'China estimula',
                    when: () => ['Sem data fixa', null],
                    steps: [
                        ['Gatilho', 'Pacote de crédito, infraestrutura ou juros na China'],
                        ['Commodities', 'Minério de ferro, aço e petróleo aceleram alta'],
                        ['Brasil', 'Mineradoras, siderúrgicas e óleo puxam o Ibovespa'],
                        ['Câmbio', 'Saldo comercial mais forte valoriza o real']
                    ],
                    m: { WIN: 1, WDO: -1, DIc: 0, DIl: 0, VAR: 0, BAN: 0, CMD: 2 },
                    watch: ['Cotação do minério em Dalian/Singapura durante a madrugada', 'Participação de VALE3 e siderúrgicas no fluxo comprador'],
                    fail: 'Pacotes abaixo da expectativa sem medidas fiscais concretas costumam devolver a alta já na abertura da B3.',
                    tickers: ['IBOV', 'VALE3', 'GGBR4', 'CSNA3', 'PRIO3']
                }
            ];

            function txArrow(v) {
                if (v === 2) return '<span class="macro-pos">▲▲</span>';
                if (v === 1) return '<span class="macro-pos">▲</span>';
                if (v === -1) return '<span class="macro-neg">▼</span>';
                if (v === -2) return '<span class="macro-neg">▼▼</span>';
                return '<span class="macro-neu">●</span>';
            }

            function renderTxScenario(scrollHead = false) {
                const listEl = document.getElementById('mcTxEvents');
                const headEl = document.getElementById('mcTxHead');
                const flowEl = document.getElementById('mcTxFlow');
                const watchEl = document.getElementById('mcTxWatch');
                const failEl = document.getElementById('mcTxFail');
                const linksEl = document.getElementById('mcTxTickerLinks');
                const theadEl = document.getElementById('mcTxThead');
                const tbodyEl = document.getElementById('mcTxTbody');
                if (!listEl || !headEl || !flowEl) return;

                const e = TX_SCENARIOS[txSelected] || TX_SCENARIOS[0];
                listEl.innerHTML = TX_SCENARIOS.map((x, idx) => `
                    <button type="button" class="macro-tx-btn ${idx === txSelected ? 'active' : ''}" onclick="MacroModule.pickTx(${idx})">
                        <span style="font-size: 18px; flex-shrink: 0;">${x.icon}</span>
                        <span>
                            <span class="tx-tag">${esc(x.tag)}</span>
                            <span class="tx-title">${esc(x.title)}</span>
                        </span>
                    </button>
                `).join('');

                const w = e.when();
                const dateChips = [];
                for (let k = 0; k < w.length; k += 2) {
                    const dt = w[k + 1];
                    dateChips.push(`<span class="macro-src-badge">📅 ${esc(w[k])}${dt ? `: <strong style="color:var(--text-main);">${WEEKDAYS[dt.getDay()]} ${toBRShort(dt)}</strong>` : ''}</span>`);
                }
                headEl.innerHTML = `
                    <div>
                        <span class="macro-kicker orange" style="margin-bottom:2px;">CENÁRIO SELECIONADO</span>
                        <h3 style="margin:0; font-size:17px; color:var(--text-main);">${e.icon} ${esc(e.title)}?</h3>
                    </div>
                    <div style="display:flex; flex-wrap:wrap; gap:6px;">${dateChips.join('')}</div>
                `;

                const stepsHtml = `<div class="macro-flow-steps">${e.steps.map(([stTitle, stDesc], idx) => `
                    <div class="macro-flow-step ${idx === 0 ? 'first' : ''}">
                        <span class="macro-kicker" style="font-size:9.5px;">${idx + 1}. ${esc(stTitle)}</span>
                        <p style="margin: 4px 0 0 0; font-size: 12px; color: var(--text-main); line-height: 1.4;">${esc(stDesc)}</p>
                    </div>
                `).join('')}</div>`;

                const chipsHtml = `<div style="margin-top: 14px;">
                    <span class="macro-kicker" style="margin-bottom: 4px;">📊 IMPACTO TÍPICO NOS ATIVOS</span>
                    <div class="macro-flow-chips">${TX_ASSETS.map(([k, lbl]) => {
                        const v = e.m[k];
                        const cls = v > 0 ? 'up' : (v < 0 ? 'dn' : '');
                        return `<div class="macro-asset-chip ${cls}"><span style="display:block;font-size:10px;color:var(--text-muted);">${esc(lbl)}</span><span style="font-size:14px;">${txArrow(v)}</span></div>`;
                    }).join('')}</div>
                </div>`;

                flowEl.innerHTML = stepsHtml + chipsHtml;
                if (watchEl) watchEl.innerHTML = e.watch.map(wItem => `<li>${esc(wItem)}</li>`).join('');
                if (failEl) failEl.textContent = e.fail;

                if (linksEl) {
                    const available = (e.tickers || []).filter(tk => typeof DATA !== 'undefined' && DATA[tk]);
                    linksEl.innerHTML = available.length
                        ? `<span style="font-size:11px;color:var(--text-muted);font-weight:600;">Ver no Dashboard:</span>` +
                          available.map(tk => `<button type="button" class="macro-ticker-pill" onclick="MacroModule.openTicker('${tk}')">${esc(tk)} ↗</button>`).join('')
                        : '';
                }

                if (theadEl) {
                    theadEl.innerHTML = `<tr><th>Evento</th>${TX_ASSETS.map(a => `<th style="text-align:center;">${esc(a[1])}</th>`).join('')}</tr>`;
                }
                if (tbodyEl) {
                    tbodyEl.innerHTML = TX_SCENARIOS.map((x, idx) => `
                        <tr class="clickable-row ${idx === txSelected ? 'active-row' : ''}" onclick="MacroModule.pickTx(${idx}, true)">
                            <td style="font-family: inherit; font-weight: 600; white-space: nowrap;">${x.icon} ${esc(x.short)}</td>
                            ${TX_ASSETS.map(a => `<td style="text-align: center;">${txArrow(x.m[a[0]])}</td>`).join('')}
                        </tr>
                    `).join('');
                }

                if (scrollHead) headEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }

            async function getJSONWithTimeout(url, ms = 9000) {
                const ctl = new AbortController();
                const timer = setTimeout(() => ctl.abort(), ms);
                try {
                    const resp = await fetch(url, { signal: ctl.signal, cache: 'no-store' });
                    if (!resp.ok) throw new Error('HTTP ' + resp.status);
                    return await resp.json();
                } finally {
                    clearTimeout(timer);
                }
            }

            async function refreshLiveFromBCB() {
                const statusEl = document.getElementById('mcLiveStatusText');
                const CACHE_KEY = 'fundamentalista_macro_live_v1';
                try {
                    const cachedRaw = localStorage.getItem(CACHE_KEY);
                    if (cachedRaw) {
                        const cached = JSON.parse(cachedRaw);
                        if (cached && cached.ts && (Date.now() - cached.ts) < 15 * 60 * 1000) {
                            if (cached.indicators) Object.assign(state.indicators, cached.indicators);
                            if (cached.focus && Object.keys(cached.focus).length) state.focus = cached.focus;
                            if (cached.copom_meetings) state.copom_meetings = cached.copom_meetings;
                            renderAll();
                            if (statusEl) statusEl.textContent = 'Dados Oficiais BCB (cache 15m)';
                            return;
                        }
                    }
                } catch (_) {}

                if (statusEl) statusEl.textContent = 'Sincronizando APIs BCB…';

                const td = todayBRT();
                const endDt = addDays(td, 2);
                const endBR = `${pad2(endDt.getDate())}/${pad2(endDt.getMonth() + 1)}/${endDt.getFullYear()}`;
                let anyOk = false;

                try {
                    const selicRows = await getJSONWithTimeout(
                        `https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados?formato=json&dataInicial=01/01/2026&dataFinal=${endBR}`,
                        9000
                    );
                    if (Array.isArray(selicRows) && selicRows.length) {
                        const map432 = {};
                        const validToday = [];
                        selicRows.forEach(item => {
                            const val = parseFloat(String(item.valor).replace(',', '.'));
                            map432[item.data] = val;
                            const parts = item.data.split('/');
                            const dObj = new Date(+parts[2], +parts[1] - 1, +parts[0]);
                            if (dObj <= td) validToday.push({ d: dObj, v: val });
                        });
                        if (validToday.length) {
                            validToday.sort((a, b) => a.d - b.d);
                            const last = validToday[validToday.length - 1];
                            state.indicators.selic = { value: last.v, date: toBR(last.d), src: 'BCB · SGS 432' };
                        }
                        // Atualiza dinamicamente decisões do Copom passadas
                        Object.keys(state.copom_meetings || {}).forEach(yr => {
                            state.copom_meetings[yr] = (state.copom_meetings[yr] || []).map(m => {
                                const mDt = parseISO(m.date);
                                if (mDt > td) return { date: m.date, rate: null, label: null };
                                const dAfter = toBR(addDays(mDt, 1));
                                const dSame = toBR(mDt);
                                if (map432[dAfter] != null) {
                                    const rAfter = map432[dAfter];
                                    const rBefore = map432[dSame];
                                    let lbl = fmtPct(rAfter);
                                    if (rBefore != null) {
                                        const diff = Math.round((rAfter - rBefore) * 100) / 100;
                                        lbl = Math.abs(diff) < 1e-6
                                            ? `${fmtPct(rAfter)} (manutenção)`
                                            : `${fmtPct(rAfter)} (${diff > 0 ? '+' : '−'}${fmtNum(Math.abs(diff), 2)})`;
                                    }
                                    return { date: m.date, rate: rAfter, label: lbl };
                                }
                                return m;
                            });
                        });
                        anyOk = true;
                    }
                } catch (_) {}

                const sgsJobs = [
                    [4389, 'cdi', false, 'BCB · SGS 4389'],
                    [13522, 'ipca12m', true, 'IBGE via BCB · SGS 13522'],
                    [433, 'ipcaMes', true, 'IBGE via BCB · SGS 433']
                ].map(async ([code, key, monthly, src]) => {
                    const rows = await getJSONWithTimeout(`https://api.bcb.gov.br/dados/serie/bcdata.sgs.${code}/dados/ultimos/1?formato=json`, 8000);
                    if (Array.isArray(rows) && rows[0]) {
                        const val = parseFloat(String(rows[0].valor).replace(',', '.'));
                        const dStr = monthly ? String(rows[0].data).slice(3) : rows[0].data;
                        state.indicators[key] = { value: val, date: dStr, src: src };
                        anyOk = true;
                    }
                });

                const yrsFocus = [td.getFullYear(), td.getFullYear() + 1, td.getFullYear() + 2, td.getFullYear() + 3];
                const focusJobs = ['IPCA', 'Selic', 'PIB Total', 'Câmbio', 'IGP-M'].map(async ind => {
                    const flt = encodeURIComponent(`Indicador eq '${ind}' and baseCalculo eq 0`);
                    const url = `https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais?$top=50&$filter=${flt}&$orderby=Data%20desc&$format=json&$select=Indicador,IndicadorDetalhe,Data,DataReferencia,Mediana`;
                    const j = await getJSONWithTimeout(url, 11000);
                    const rows = (j.value || []).filter(r => !r.IndicadorDetalhe || r.IndicadorDetalhe === 'null');
                    if (rows.length) {
                        const entry = { date: rows[0].Data, byYear: {}, prevByYear: {} };
                        yrsFocus.forEach(y => {
                            const ys = String(y);
                            const sameY = rows.filter(r => String(r.DataReferencia) === ys);
                            if (sameY[0]) entry.byYear[ys] = Number(sameY[0].Mediana);
                            const prev = sameY.find(r => r.Data < (sameY[0] && sameY[0].Data));
                            if (prev) entry.prevByYear[ys] = Number(prev.Mediana);
                        });
                        state.focus[ind] = entry;
                        anyOk = true;
                    }
                });

                await Promise.allSettled([...sgsJobs, ...focusJobs]);

                if (anyOk) {
                    try {
                        localStorage.setItem(CACHE_KEY, JSON.stringify({
                            ts: Date.now(),
                            indicators: state.indicators,
                            copom_meetings: state.copom_meetings,
                            focus: state.focus
                        }));
                    } catch (_) {}
                    if (statusEl) statusEl.textContent = 'BCB Ao Vivo Conectado';
                } else if (statusEl) {
                    statusEl.textContent = 'Snapshot Consolidado (BCB/Tesouro)';
                }
                renderAll();
            }

            let fiscalData = (typeof MACRO_FISCAL_DATA !== "undefined" && MACRO_FISCAL_DATA && Array.isArray(MACRO_FISCAL_DATA.series))
                ? MACRO_FISCAL_DATA
                : { kpis: {}, series: [] };
            let fiscalYearsRange = 0;
            let fiscalChartInstance = null;

            function formatFiscalMonth(ym) {
                if (!ym || ym.length < 7) return ym || "";
                const parts = ym.split("-");
                return parts[1] + "/" + parts[0];
            }

            function renderFiscalSection() {
                const seriesAll = (fiscalData && Array.isArray(fiscalData.series)) ? fiscalData.series : [];
                if (!seriesAll.length) return;

                const latest = seriesAll[seriesAll.length - 1];
                const kpis = fiscalData.kpis || {};
                const recBi = (kpis.receita_bi !== undefined) ? kpis.receita_bi : latest.rec;
                const despBi = (kpis.despesa_bi !== undefined) ? kpis.despesa_bi : latest.desp;
                const primBi = (kpis.resultado_primario_bi !== undefined) ? kpis.resultado_primario_bi : (recBi - despBi);
                const divPct = (kpis.divida_pib_pct !== undefined) ? kpis.divida_pib_pct : latest.div;
                const divBcb = (kpis.divida_bcb_pct !== undefined) ? kpis.divida_bcb_pct : latest.div_bcb;
                const refMonth = formatFiscalMonth(fiscalData.reference_month || latest.m);

                const elRec = document.getElementById("mcFiscalKpiRec");
                const elRecSub = document.getElementById("mcFiscalKpiRecSub");
                const elDesp = document.getElementById("mcFiscalKpiDesp");
                const elDespSub = document.getElementById("mcFiscalKpiDespSub");
                const elPrim = document.getElementById("mcFiscalKpiPrim");
                const elPrimSub = document.getElementById("mcFiscalKpiPrimSub");
                const elPrimCard = document.getElementById("mcFiscalKpiPrimCard");
                const elDiv = document.getElementById("mcFiscalKpiDiv");
                const elDivSub = document.getElementById("mcFiscalKpiDivSub");

                if (elRec) elRec.textContent = "R$ " + Number(recBi).toFixed(1).replace(".", ",") + " bi";
                if (elRecSub) elRecSub.textContent = "Deflacionado IPCA (" + refMonth + ")";
                if (elDesp) elDesp.textContent = "R$ " + Number(despBi).toFixed(1).replace(".", ",") + " bi";
                if (elDespSub) elDespSub.textContent = "Deflacionado IPCA (" + refMonth + ")";

                if (elPrim) {
                    const sign = primBi >= 0 ? "+" : "-";
                    elPrim.textContent = sign + "R$ " + Math.abs(primBi).toFixed(1).replace(".", ",") + " bi / mês";
                    elPrim.style.color = primBi >= 0 ? "#10b981" : "#ef4444";
                }
                if (elPrimSub) {
                    elPrimSub.textContent = primBi >= 0 ? "Superávit Primário (MM12M)" : "Déficit Primário (MM12M)";
                }
                if (elPrimCard) {
                    elPrimCard.style.borderColor = primBi >= 0 ? "rgba(16, 185, 129, 0.35)" : "rgba(239, 68, 68, 0.35)";
                    elPrimCard.style.background = primBi >= 0 ? "rgba(16, 185, 129, 0.06)" : "rgba(239, 68, 68, 0.06)";
                }
                if (elDiv) elDiv.textContent = Number(divPct).toFixed(1).replace(".", ",") + "%";
                if (elDivSub) {
                    elDivSub.textContent = divBcb ? ("FMI: " + Number(divPct).toFixed(1).replace(".", ",") + "% · DBGG BCB: " + Number(divBcb).toFixed(1).replace(".", ",") + "%") : "Série Histórica BCB";
                }

                const filtered = fiscalYearsRange > 0
                    ? seriesAll.slice(-Math.min(seriesAll.length, fiscalYearsRange * 12))
                    : seriesAll;

                const labels = filtered.map(item => formatFiscalMonth(item.m));
                const dataRec = filtered.map(item => item.rec);
                const dataDesp = filtered.map(item => item.desp);
                const dataDiv = filtered.map(item => item.div);

                const canvas = document.getElementById("chartMacroFiscal");
                if (!canvas || typeof Chart === "undefined") return;

                const isLight = document.body.classList.contains("theme-light");
                const gridColor = isLight ? "rgba(15, 23, 42, 0.07)" : "rgba(148, 163, 184, 0.1)";
                const tickColor = isLight ? "#475569" : "#94a3b8";

                // Escala dinâmica do eixo Y esquerdo (evita vácuo inferior conforme a janela temporal)
                let yMinVal = 20;
                if (fiscalYearsRange === 5) {
                    yMinVal = 45;
                } else if (fiscalYearsRange === 10) {
                    yMinVal = 40;
                }

                if (fiscalChartInstance) {
                    fiscalChartInstance.destroy();
                    fiscalChartInstance = null;
                }

                fiscalChartInstance = new Chart(canvas.getContext("2d"), {
                    type: "line",
                    data: {
                        labels: labels,
                        datasets: [
                            {
                                label: "Receita",
                                data: dataRec,
                                borderColor: "#10b981",
                                backgroundColor: "rgba(16, 185, 129, 0.12)",
                                borderWidth: 2.4,
                                pointRadius: 0,
                                pointHoverRadius: 5,
                                pointHoverBackgroundColor: "#10b981",
                                tension: 0.25,
                                yAxisID: "y"
                            },
                            {
                                label: "Despesa",
                                data: dataDesp,
                                borderColor: "#ef4444",
                                backgroundColor: "rgba(239, 68, 68, 0.12)",
                                borderWidth: 2.4,
                                pointRadius: 0,
                                pointHoverRadius: 5,
                                pointHoverBackgroundColor: "#ef4444",
                                tension: 0.25,
                                yAxisID: "y"
                            },
                            {
                                label: "Dívida/PIB (%)",
                                data: dataDiv,
                                borderColor: "#f59e0b",
                                backgroundColor: "rgba(245, 158, 11, 0.1)",
                                borderWidth: 2.0,
                                borderDash: [5, 4],
                                pointRadius: 0,
                                pointHoverRadius: 5,
                                pointHoverBackgroundColor: "#f59e0b",
                                tension: 0.25,
                                yAxisID: "y1"
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        interaction: {
                            mode: "index",
                            intersect: false
                        },
                        plugins: {
                            legend: {
                                display: true,
                                position: "top",
                                labels: {
                                    color: isLight ? "#0f172a" : "#e2e8f0",
                                    usePointStyle: true,
                                    pointStyle: "circle",
                                    padding: 18,
                                    font: { family: "Inter, sans-serif", size: 12, weight: "600" }
                                }
                            },
                            tooltip: {
                                callbacks: {
                                    label: function(context) {
                                        const val = context.parsed.y;
                                        if (val === null || val === undefined) return "";
                                        const idx = context.dataIndex;
                                        const item = filtered[idx] || {};
                                        if (context.dataset.label === "Receita") {
                                            const extra = item.rec_atual ? " (Preços atuais: R$ " + Number(item.rec_atual).toFixed(1).replace(".", ",") + " bi)" : "";
                                            return "Receita: R$ " + Number(val).toFixed(1).replace(".", ",") + " bi" + extra;
                                        }
                                        if (context.dataset.label === "Despesa") {
                                            const extra = item.desp_atual ? " (Preços atuais: R$ " + Number(item.desp_atual).toFixed(1).replace(".", ",") + " bi)" : "";
                                            return "Despesa: R$ " + Number(val).toFixed(1).replace(".", ",") + " bi" + extra;
                                        }
                                        return "Dívida/PIB (%): " + Number(val).toFixed(1).replace(".", ",") + "%";
                                    }
                                }
                            }
                        },
                        scales: {
                            x: {
                                grid: { display: false },
                                ticks: {
                                    color: tickColor,
                                    maxTicksLimit: 14,
                                    font: { family: "JetBrains Mono, monospace", size: 10.5 }
                                }
                            },
                            y: {
                                type: "linear",
                                display: true,
                                position: "left",
                                min: yMinVal,
                                max: 80,
                                title: {
                                    display: true,
                                    text: "R$ (bilhões – deflacionado)",
                                    color: tickColor,
                                    font: { family: "Inter, sans-serif", size: 11, weight: "600" }
                                },
                                grid: { color: gridColor },
                                ticks: {
                                    color: tickColor,
                                    stepSize: (yMinVal >= 40) ? 5 : 10,
                                    callback: function(v) { return v + " bi"; },
                                    font: { family: "JetBrains Mono, monospace", size: 10.5 }
                                }
                            },
                            y1: {
                                type: "linear",
                                display: true,
                                position: "right",
                                min: 0,
                                max: 100,
                                title: {
                                    display: true,
                                    text: "Dívida / PIB (%)",
                                    color: tickColor,
                                    font: { family: "Inter, sans-serif", size: 11, weight: "600" }
                                },
                                grid: { drawOnChartArea: false },
                                ticks: {
                                    color: tickColor,
                                    stepSize: 20,
                                    callback: function(v) { return v + "%"; },
                                    font: { family: "JetBrains Mono, monospace", size: 10.5 }
                                }
                            }
                        }
                    }
                });
            }

            function renderAll() {
                renderTopBadgeAndKPIs();
                renderCopomChart();
                renderFocusTable();
                renderDiVertices();
                renderCurveSection();
                setRegime(regimeSelected);
                renderTxScenario(false);
                renderFiscalSection();
            }

            return {
                initBadgeOnly: function () {
                    renderTopBadgeAndKPIs();
                },
                onOpen: function () {
                    if (!initialized) {
                        initialized = true;
                        renderAll();
                    } else {
                        renderCopomChart();
                        renderCurveSection();
                        renderFiscalSection();
                    }
                    if (!liveLoaded) {
                        liveLoaded = true;
                        refreshLiveFromBCB();
                    }
                },
                onThemeChange: function () {
                    if (initialized) {
                        renderCopomChart();
                        renderCurveSection();
                        renderTxScenario(false);
                        renderFiscalSection();
                    }
                },
                onResize: function () {
                    if (initialized && typeof currentAppTab !== 'undefined' && currentAppTab === 'macro') {
                        renderCurveSection();
                        if (fiscalChartInstance) fiscalChartInstance.resize();
                    }
                },
                setFiscalRange: function (yrs, btn) {
                    fiscalYearsRange = yrs;
                    document.querySelectorAll('#mcFiscalPeriodBtns .period-btn').forEach(b => b.classList.remove('active'));
                    if (btn) btn.classList.add('active');
                    renderFiscalSection();
                },
                updateFiscalFromFirestore: function (docData) {
                    if (docData && Array.isArray(docData.series) && docData.series.length > 0) {
                        fiscalData = docData;
                        const syncEl = document.getElementById('mcFiscalSyncText');
                        if (syncEl) syncEl.textContent = 'Sincronizado Ao Vivo · Firebase Firestore (03:00 BRT)';
                        if (initialized) renderFiscalSection();
                    }
                },
                setCopomYear: function (yr, btn) {
                    copomYear = yr;
                    document.querySelectorAll('#mcCopomYearTabs .period-btn').forEach(b => b.classList.remove('active'));
                    if (btn) btn.classList.add('active');
                    renderCopomChart();
                },
                setCurveKind: function (kind, btn) {
                    curveKind = kind;
                    document.querySelectorAll('[data-mc-ck]').forEach(b => b.classList.remove('active'));
                    if (btn) btn.classList.add('active');
                    renderCurveSection();
                },
                setCurveBack: function (days, btn) {
                    curveBack = days;
                    document.querySelectorAll('[data-mc-cc]').forEach(b => b.classList.remove('active'));
                    if (btn) btn.classList.add('active');
                    renderCurveSection();
                },
                setRegime: setRegime,
                pickTx: function (idx, scrollHead = false) {
                    txSelected = idx;
                    renderTxScenario(scrollHead);
                },
                scrollToSection: function (id) {
                    const el = document.getElementById(id);
                    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
                },
                openTicker: function (ticker) {
                    if (typeof DATA !== 'undefined' && DATA[ticker] && typeof openDetailFromHeatmap === 'function') {
                        openDetailFromHeatmap(ticker);
                    }
                }
            };
        })();

        window.addEventListener('DOMContentLoaded', () => {
            if (typeof MacroModule !== 'undefined') MacroModule.initBadgeOnly();
        });

        let macroResizeTimer = null;
        window.addEventListener('resize', () => {
            clearTimeout(macroResizeTimer);
            macroResizeTimer = setTimeout(() => {
                if (typeof MacroModule !== 'undefined') MacroModule.onResize();
            }, 150);
        });

        window.onresize = function() {

            renderCharts();

        };


        /* =====================================================================
           MÓDULO: IfrModule (Entradas > IFR)
           Lógica do Frontend, Integração Firestore e Renderização de Gráficos
           ===================================================================== */
        const IfrModule = (function () {
            'use strict';

            let currentFilter = 'TODOS';
            let currentViewMode = 'comfort'; // 'comfort' ou 'compact'
            let chartMode = 'nav'; // 'nav' ou 'twr'
            let isMobileScreen = typeof window !== 'undefined' && window.innerWidth ? window.innerWidth <= 768 : false;
            let visibleEventTypes = {
                COMPRA: !isMobileScreen,
                GAIN: true,
                STOP: !isMobileScreen,
                PROVENTO: false,
                APORTE: false,
                EVENTO_SOCIETARIO: false
            };
            let searchQuery = '';
            let chartInstance = null;
            let firestoreDb = null;

            // Dados em memória carregados do cache ou Firestore
            let ifrData = {
                config: {
                    capital_inicial: 50000,
                    caixa_livre: 50000,
                    capital_alocado_atual: 0,
                    lucro_realizado_acumulado: 0,
                    total_trades_finalizados: 0,
                    total_gains: 0,
                    total_stops: 0,
                    taxa_acerto_pct: 0,
                    quantidade_ativos_posicionados: 0
                },
                ativos: {},
                trades: {},
                evolucao: [],
                fechamentos_resumo: [],
                ultimo_fechamento: null,
                ledger: []
            };

            const LOGO_COLORS = {
                'ITUB4': { bg: '#ec7000', color: '#ffffff', text: 'itau' },
                'PETR4': { bg: '#008542', color: '#ffcc00', text: 'BR' },
                'VALE3': { bg: '#007e7a', color: '#ffffff', text: 'VALE' },
                'WEGE3': { bg: '#005792', color: '#ffffff', text: 'WEG' },
                'BBAS3': { bg: '#ffed00', color: '#003882', text: 'BB' },
                'BBDC4': { bg: '#cc092f', color: '#ffffff', text: 'BBDC' },
                'PRIO3': { bg: '#111319', color: '#00e676', text: 'PRIO' }
            };

            function syncLegendButtons() {
                const legendEl = document.getElementById('ifrTimelineLegend');
                if (!legendEl) return;
                legendEl.querySelectorAll('.ifr-legend-item').forEach(btn => {
                    const type = btn.getAttribute('data-ev-type');
                    if (type && type in visibleEventTypes) {
                        btn.classList.toggle('inactive', !visibleEventTypes[type]);
                    }
                });
            }

            function initData() {
                if (typeof window !== 'undefined') {
                    if (window.innerWidth <= 768) {
                        // No Mobile (<= 768px): somente Gain ligado; todos os demais desligados
                        visibleEventTypes.COMPRA = false;
                        visibleEventTypes.GAIN = true;
                        visibleEventTypes.STOP = false;
                        visibleEventTypes.PROVENTO = false;
                        visibleEventTypes.APORTE = false;
                        visibleEventTypes.EVENTO_SOCIETARIO = false;
                    } else {
                        // Em outras resoluções (Desktop / Tablet > 768px): Gain, Compra e Stop ligados; Provento, Aporte e Ev. Societário desligados
                        visibleEventTypes.COMPRA = true;
                        visibleEventTypes.GAIN = true;
                        visibleEventTypes.STOP = true;
                        visibleEventTypes.PROVENTO = false;
                        visibleEventTypes.APORTE = false;
                        visibleEventTypes.EVENTO_SOCIETARIO = false;
                    }
                }
                syncLegendButtons();
                if (typeof IFR_CACHE_DATA !== 'undefined' && IFR_CACHE_DATA && IFR_CACHE_DATA.config) {
                    ifrData = IFR_CACHE_DATA;
                }
            }

            window.FIREBASE_CONFIG = {
                apiKey: "AIzaSyAHUDyH4qRLfi_M7Lzw7hnwUoW14UL1dqI",
                authDomain: "dashboard-b3-estrategia-448bd.firebaseapp.com",
                projectId: "dashboard-b3-estrategia-448bd",
                storageBucket: "dashboard-b3-estrategia-448bd.firebasestorage.app",
                messagingSenderId: "314996311829",
                appId: "1:314996311829:web:a0890814ec08b94b1f8b1c"
            };

            function initFirebaseClient() {
                const onFirestoreError = (scope, err) => {
                    console.warn(`Aviso Firebase (${scope}):`, err && err.message ? err.message : err);
                    const syncEl = document.getElementById('ifrSyncStatusText');
                    if (syncEl) {
                        syncEl.textContent = '🟡 Cache Local (Firebase offline)';
                    }
                };
                try {
                    if (window.FIREBASE_CONFIG && typeof firebase !== 'undefined' && !firebase.apps.length) {
                        firebase.initializeApp(window.FIREBASE_CONFIG);
                        firestoreDb = firebase.firestore();
                        console.log('⚡ Firebase Firestore conectado no cliente web!');

                        // Listeners em tempo real com proteção contra sobrescrita vazia e tratamento de erro
                        firestoreDb.collection('macro_fiscal').doc('governo_central_historico').onSnapshot(doc => {
                            if (doc.exists && typeof MacroModule !== 'undefined' && MacroModule.updateFiscalFromFirestore) {
                                MacroModule.updateFiscalFromFirestore(doc.data());
                            }
                        }, err => onFirestoreError('macro_fiscal', err));

                        firestoreDb.collection('configuracao_ifr').doc('estado_global').onSnapshot(doc => {
                            if (doc.exists && doc.data()) {
                                ifrData.config = Object.assign({}, ifrData.config || {}, doc.data());
                                renderKPIs();
                            }
                        }, err => onFirestoreError('configuracao_ifr', err));

                        firestoreDb.collection('fechamentos_resumo').onSnapshot(snap => {
                            const serie = [];
                            snap.forEach(d => {
                                const data = d.data();
                                if (Array.isArray(data.serie)) serie.push(...data.serie);
                            });
                            serie.sort((a, b) => String(a.d || '').localeCompare(String(b.d || '')));
                            if (serie.length > 0) {
                                ifrData.fechamentos_resumo = serie;
                                renderChart();
                                renderTimeline();
                                renderAccountingDetails();
                            }
                        }, err => onFirestoreError('fechamentos_resumo', err));

                        firestoreDb.collection('fechamentos_ifr').orderBy('data', 'desc').limit(1).onSnapshot(snap => {
                            if (!snap.empty) {
                                ifrData.ultimo_fechamento = snap.docs[0].data();
                                renderKPIs();
                                renderAccountingDetails();
                            }
                        }, err => onFirestoreError('fechamentos_ifr', err));

                        firestoreDb.collection('ledger_ifr').onSnapshot(snap => {
                            const items = [];
                            snap.forEach(d => items.push(d.data()));
                            if (items.length > 0) {
                                ifrData.ledger = items;
                                renderLedger();
                            }
                        }, err => onFirestoreError('ledger_ifr', err));

                        firestoreDb.collection('trades_ifr').onSnapshot(snap => {
                            const trs = {};
                            snap.forEach(d => { trs[d.id] = d.data(); });
                            if (Object.keys(trs).length > 0) {
                                ifrData.trades = trs;
                                renderKPIs();
                                renderChart();
                                renderTimeline();
                                renderTrades();
                            }
                        }, err => onFirestoreError('trades_ifr', err));
                    }
                } catch (e) {
                    onFirestoreError('init', e);
                }
            }

            function formatMoney(val) {
                if (val === null || val === undefined || isNaN(val)) return 'R$ --';
                const n = Number(val);
                const sign = n < 0 ? '-' : '';
                return sign + 'R$ ' + Math.abs(n).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
            }

            function formatSignedMoney(val) {
                if (val === null || val === undefined || isNaN(val)) return 'R$ --';
                const n = Number(val);
                return (n >= 0 ? '+' : '-') + 'R$ ' + Math.abs(n).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
            }

            function formatPct(val, withSign = true) {
                if (val === null || val === undefined || isNaN(val)) return '--%';
                const n = Number(val);
                const s = withSign && n >= 0 ? '+' : '';
                return s + n.toFixed(2).replace('.', ',') + '%';
            }

            function fmtDateBr(dStr) {
                if (!dStr) return '--';
                const p = String(dStr).split('-');
                return p.length === 3 ? `${p[2]}/${p[1]}/${p[0]}` : dStr;
            }

            function getSeries() {
                if (Array.isArray(ifrData.fechamentos_resumo) && ifrData.fechamentos_resumo.length > 0) {
                    return ifrData.fechamentos_resumo;
                }
                return (ifrData.evolucao || []).map(p => ({
                    d: p.data,
                    nav: p.patrimonio_total,
                    caixa: p.caixa_livre,
                    vm: p.valor_mercado_posicoes,
                    custo: p.capital_alocado,
                    r_acum: p.variacao_pct_total || 0,
                    ibov_acum: 0,
                    ev: []
                }));
            }

            function renderKPIs() {
                const cfg = ifrData.config || {};
                const ult = ifrData.ultimo_fechamento;

                // 0. Selo de Conciliação Diária
                const barEl = document.getElementById('ifrConciliacaoBar');
                const badgeEl = document.getElementById('ifrConciliacaoBadge');
                const eqEl = document.getElementById('ifrConciliacaoEq');
                const resEl = document.getElementById('ifrConciliacaoResiduo');
                const hashEl = document.getElementById('ifrConciliacaoHash');

                if (ult && ult.patrimonio) {
                    const ok = ult.conciliado !== false;
                    if (barEl) barEl.className = 'ifr-conciliacao-bar ' + (ok ? '' : 'err');
                    if (badgeEl) {
                        badgeEl.className = 'ifr-conciliacao-badge ' + (ok ? 'ok' : 'err');
                        badgeEl.innerText = ok ? `✅ Conciliado (${fmtDateBr(ult.data)})` : `❌ Divergência (${fmtDateBr(ult.data)})`;
                    }
                    if (eqEl) {
                        eqEl.innerText = `NAV ${formatMoney(ult.patrimonio.nav)} = Caixa ${formatMoney(ult.caixa.saldo)} + Ações ${formatMoney(ult.investido.valor_mercado)}`;
                    }
                    if (resEl) {
                        resEl.innerText = `Resíduo: ${formatMoney(ult.residuo_contabil || 0)}`;
                    }
                    if (hashEl) {
                        hashEl.innerText = `Hash: ${(ult.hash || '--').slice(0, 12)}…`;
                    }
                }

                // 1. Patrimônio (NAV)
                const nav = ult ? ult.patrimonio.nav : (cfg.patrimonio_total || ((cfg.caixa_livre || 0) + (cfg.valor_mercado_posicoes || cfg.capital_alocado_atual || 0)));
                const navIni = ult ? ult.patrimonio.nav_inicial : (cfg.capital_inicial || 50000);
                const varTot = ult ? ult.patrimonio.variacao_total : (nav - navIni);
                const varRes = ult ? ult.patrimonio.variacao_por_resultado : (cfg.lucro_realizado_acumulado || 0);
                const varAp = ult ? ult.patrimonio.variacao_por_aportes : (cfg.aportes_acumulados || 0);

                const kpiNav = document.getElementById('kpiIfrNav');
                const kpiNavSub = document.getElementById('kpiIfrNavSub');
                const kpiNavSplit = document.getElementById('kpiIfrNavSplit');
                if (kpiNav) {
                    kpiNav.innerText = formatMoney(nav);
                    kpiNav.className = 'ifr-kpi-val ' + (varTot >= 0 ? 'pos' : 'neg');
                }
                if (kpiNavSub) kpiNavSub.innerText = `Inicial: ${formatMoney(navIni)} · Var: ${formatSignedMoney(varTot)}`;
                if (kpiNavSplit) kpiNavSplit.innerText = `Resultado: ${formatSignedMoney(varRes)} · Aportes: ${formatSignedMoney(varAp)}`;

                // 2. Caixa
                const cx = ult ? ult.caixa : { livre: cfg.caixa_livre || 0, comprometido: 0, a_receber_vendas: 0, a_receber_proventos: 0, entradas_dia: 0, saidas_dia: 0, entradas_possiveis: Math.floor((cfg.caixa_livre || 0) / 3300) };
                const kpiCx = document.getElementById('kpiIfrCaixa');
                const kpiCxSub = document.getElementById('kpiIfrCaixaSub');
                const kpiCxMov = document.getElementById('kpiIfrCaixaMov');
                const aReceber = (cx.a_receber_vendas || 0) + (cx.a_receber_proventos || 0);
                if (kpiCx) kpiCx.innerText = formatMoney(cx.livre);
                if (kpiCxSub) kpiCxSub.innerText = `Comprometido: ${formatMoney(cx.comprometido)} · A receber: ${formatMoney(aReceber)}`;
                if (kpiCxMov) kpiCxMov.innerText = `Hoje: +${formatMoney(cx.entradas_dia)} / -${formatMoney(cx.saidas_dia)} · Cap: ${cx.entradas_possiveis || 0} entradas`;

                // 3. Capital Investido
                const inv = ult ? ult.investido : { valor_mercado: cfg.valor_mercado_posicoes || cfg.capital_alocado_atual || 0, custo_aquisicao: cfg.capital_alocado_atual || 0, pct_investido: 0, n_posicoes: cfg.quantidade_ativos_posicionados || 0 };
                const kpiAlloc = document.getElementById('kpiIfrAllocated');
                const kpiPositions = document.getElementById('kpiIfrPositionsCount');
                const kpiCostSub = document.getElementById('kpiIfrCostSub');
                if (kpiAlloc) kpiAlloc.innerText = formatMoney(inv.valor_mercado);
                if (kpiPositions) kpiPositions.innerText = `(${inv.n_posicoes} posições · ${(inv.pct_investido || 0).toFixed(1).replace('.', ',')}% do NAV)`;
                if (kpiCostSub) kpiCostSub.innerText = `Custo de aquisição: ${formatMoney(inv.custo_aquisicao)}`;

                // 4. Resultados
                const res = ult ? ult.resultados : { resultado_liquido: cfg.lucro_realizado_acumulado || 0, realizado_acum: cfg.lucro_realizado_acumulado || 0, nao_realizado: cfg.lucro_nao_realizado || 0, proventos_acum: cfg.proventos_acumulados || 0, resultado_dia: 0, custos_acum: 0, impostos_acum: 0 };
                const kpiProfit = document.getElementById('kpiIfrTotalProfit');
                const kpiProfitBreak = document.getElementById('kpiIfrProfitBreakdown');
                const kpiDayRes = document.getElementById('kpiIfrDayResult');
                if (kpiProfit) {
                    kpiProfit.innerText = formatSignedMoney(res.resultado_liquido);
                    kpiProfit.className = 'ifr-kpi-val ' + (res.resultado_liquido >= 0 ? 'pos' : 'neg');
                }
                if (kpiProfitBreak) kpiProfitBreak.innerText = `Realiz: ${formatSignedMoney(res.realizado_acum)} · MtM: ${formatSignedMoney(res.nao_realizado)} · Prov: ${formatMoney(res.proventos_acum)} · CDI 90%: ${formatMoney(res.cdi_acum || 0)}`;
                if (kpiDayRes) kpiDayRes.innerText = `Resultado hoje: ${formatSignedMoney(res.resultado_dia)} (Taxas: ${formatMoney((res.custos_acum || 0) + (res.impostos_acum || 0))})`;

                // 5. Rentabilidade (Cota TWR vs IBOV)
                const rent = ult ? ult.rentabilidade : { rent_acum: cfg.rentabilidade_acumulada_pct || 0, rent_dia: 0, rent_mes: 0, ibov_acum: 0, max_drawdown: 0, max_drawdown_data: '--' };
                const kpiRent = document.getElementById('kpiIfrRentAcum');
                const kpiRentSub = document.getElementById('kpiIfrRentSub');
                const kpiDdSub = document.getElementById('kpiIfrDrawdownSub');
                const series = getSeries();
                const nPregoes = series.length > 1 ? series.length - 1 : 0;
                const lastS = series.length > 0 ? series[series.length - 1] : null;
                const cotaAtual = (rent.cota && rent.cota > 0) ? rent.cota : (lastS && lastS.cota > 0 ? lastS.cota : (1 + (rent.rent_acum || 0) / 100));
                let rentAnual = rent.rent_anualizada;
                if (rentAnual === undefined || rentAnual === null || (rentAnual === 0 && (rent.rent_acum || 0) !== 0)) {
                    if (lastS && lastS.r_anual !== undefined && lastS.r_anual !== null && lastS.r_anual !== 0) {
                        rentAnual = lastS.r_anual;
                    } else if (nPregoes > 0 && cotaAtual > 0) {
                        rentAnual = (Math.pow(cotaAtual, 252 / nPregoes) - 1) * 100;
                    } else {
                        rentAnual = 0;
                    }
                }
                let ibovAnual = rent.ibov_anualizada;
                if ((ibovAnual === undefined || ibovAnual === null || (ibovAnual === 0 && (rent.ibov_acum || 0) !== 0)) && nPregoes > 0 && rent.ibov_acum !== undefined && rent.ibov_acum !== null) {
                    const ibovFactor = 1 + (rent.ibov_acum / 100);
                    if (ibovFactor > 0) ibovAnual = (Math.pow(ibovFactor, 252 / nPregoes) - 1) * 100;
                }
                if (kpiRent) {
                    kpiRent.innerText = formatPct(rent.rent_acum);
                    kpiRent.className = 'ifr-kpi-val ' + (rent.rent_acum >= 0 ? 'pos' : 'neg');
                }
                if (kpiRentSub) kpiRentSub.innerText = `Anualizada: ${formatPct(rentAnual || 0)} a.a. · Dia: ${formatPct(rent.rent_dia)} · Mês: ${formatPct(rent.rent_mes)}`;
                if (kpiDdSub) kpiDdSub.innerText = `IBOV: ${formatPct(rent.ibov_acum)} (${formatPct(ibovAnual || 0)} a.a.) · Alpha: ${formatPct(rent.alpha_acum)} · Max DD: ${formatPct(rent.max_drawdown, false)}`;

                // 6. Eficiência & Radar
                const ef = ult ? ult.eficiencia : { taxa_acerto: cfg.taxa_acerto_pct || 0, vencedoras: cfg.total_gains || 0, perdedoras: cfg.total_stops || 0, profit_factor: 0, retorno_medio_capital_pct: 0 };
                const kpiWin = document.getElementById('kpiIfrWinRate');
                const kpiScore = document.getElementById('kpiIfrScoreText');
                const kpiPf = document.getElementById('kpiIfrProfitFactor');
                const badgeCount = document.getElementById('badgeIfrCountText');
                if (kpiWin) {
                    kpiWin.innerText = (ef.taxa_acerto || 0).toFixed(1).replace('.', ',') + '%';
                    kpiWin.className = 'ifr-kpi-val ' + (ef.taxa_acerto >= 50 ? 'pos' : '');
                }
                if (kpiScore) kpiScore.innerText = `(${ef.vencedoras} Gains · ${ef.perdedoras} Stops · Méd ${formatPct(ef.retorno_medio_capital_pct)})`;
                const radarCount = Object.values(ifrData.ativos || {}).filter(a => a.ifr_21 && a.ifr_21 < 30 && !a.teve_inplit_2a).length || 0;
                if (kpiPf) {
                    const pfStr = ef.profit_factor === null || ef.profit_factor === undefined ? '∞' : Number(ef.profit_factor).toFixed(2).replace('.', ',');
                    kpiPf.innerHTML = `PF: ${pfStr} · Radar IFR&lt;30: <strong id="kpiIfrRadarCount" style="color:#38bdf8;">${radarCount} Ações</strong>`;
                }
                const activeCount = Object.values(ifrData.trades || {}).filter(t => t.status === 'ABERTO').length || inv.n_posicoes || 0;
                if (badgeCount) badgeCount.innerText = `${activeCount} Ativos`;
            }

            function getOperationalEvents() {
                const allTrades = Object.values(ifrData.trades || {});
                const events = [];
                const seenTradeKey = new Set();

                allTrades.forEach(t => {
                    (t.entradas || []).forEach(e => {
                        if (e.data) {
                            const key = `${e.data}|COMPRA|${t.ticker}|${e.nivel || 1}`;
                            seenTradeKey.add(`${e.data}|COMPRA|${t.ticker}`);
                            events.push({
                                data: e.data,
                                ticker: t.ticker,
                                tipo: 'E' + (e.nivel || 1),
                                preco: e.preco,
                                qtd: e.quantidade,
                                aporte: e.aporte_real,
                                tradeId: t.id,
                                status: t.status
                            });
                        }
                    });

                    if (t.data_encerramento) {
                        const isGain = t.status === 'FINALIZADO_GAIN';
                        seenTradeKey.add(`${t.data_encerramento}|VENDA|${t.ticker}`);
                        events.push({
                            data: t.data_encerramento,
                            ticker: t.ticker,
                            tipo: isGain ? 'GAIN' : 'STOP',
                            preco: t.preco_saida || t.preco_fechamento_atual,
                            resultado_rs: t.resultado_realizado_rs,
                            resultado_pct: t.resultado_realizado_pct,
                            motivo: t.motivo_encerramento || (isGain ? 'Alvo IFR Atingido' : 'Stop Loss -50%'),
                            tradeId: t.id,
                            status: t.status
                        });
                    }
                });

                // Eventos contábeis diários (Proventos, Aportes Mensais, Eventos Societários)
                getSeries().forEach(pt => {
                    (pt.ev || []).forEach(ev => {
                        const tipo = ev.t || ev.tipo;
                        if (tipo === 'RENDIMENTO_CDI') return;
                        const ticker = ev.tk || ev.ticker || 'CAIXA';
                        if (tipo === 'COMPRA' || tipo === 'VENDA') {
                            if (seenTradeKey.has(`${pt.d}|${tipo}|${ticker}`)) return;
                        }
                        events.push({
                            data: pt.d,
                            ticker,
                            tipo: tipo === 'VENDA' ? (ev.cl === 'STOP' ? 'STOP' : 'GAIN') : (tipo === 'COMPRA' && ev.n ? 'E' + ev.n : tipo),
                            preco: ev.p,
                            qtd: ev.q,
                            valor: ev.v,
                            resultado_rs: ev.rl,
                            resultado_pct: ev.rp,
                            descricao: ev.m || ev.descricao,
                            tradeId: ev.id || ev.trade_id || null
                        });
                    });
                });

                events.sort((a, b) => a.data.localeCompare(b.data));
                return events;
            }

            function eventCategoryOf(ev) {
                const t = ev && ev.tipo ? ev.tipo : '';
                if (t === 'GAIN') return 'GAIN';
                if (t === 'STOP') return 'STOP';
                if (t === 'PROVENTO') return 'PROVENTO';
                if (t === 'APORTE') return 'APORTE';
                if (t === 'EVENTO_SOCIETARIO') return 'EVENTO_SOCIETARIO';
                return 'COMPRA';
            }

            function getVisibleOperationalEvents() {
                return getOperationalEvents().filter(ev => visibleEventTypes[eventCategoryOf(ev)] !== false);
            }

            function renderTimeline() {
                const scrollEl = document.getElementById('ifrTimelineScroll');
                const countEl = document.getElementById('ifrTimelineCount');
                if (!scrollEl) return;

                const allEvents = getOperationalEvents();
                const events = allEvents.filter(ev => visibleEventTypes[eventCategoryOf(ev)] !== false);
                if (countEl) {
                    countEl.innerText = events.length === allEvents.length
                        ? `${events.length} Eventos`
                        : `${events.length}/${allEvents.length} Eventos`;
                }

                if (events.length === 0) {
                    scrollEl.innerHTML = '<span style="font-size:12px; color:var(--text-muted); padding:4px 8px;">Nenhum evento registrado ainda.</span>';
                    return;
                }

                function fmtShort(dStr) {
                    if (!dStr) return '';
                    const p = dStr.split('-');
                    return p.length === 3 ? `${p[2]}/${p[1]}` : dStr;
                }

                let html = '';
                events.forEach(ev => {
                    const isBuy = ev.tipo.startsWith('E') || ev.tipo === 'COMPRA';
                    const isGain = ev.tipo === 'GAIN';
                    const isStop = ev.tipo === 'STOP';
                    const isProv = ev.tipo === 'PROVENTO';
                    const isAporte = ev.tipo === 'APORTE';
                    const isCorp = ev.tipo === 'EVENTO_SOCIETARIO';
                    const pillClass = isBuy ? 'pill-buy' : (isGain ? 'pill-gain' : (isStop ? 'pill-stop' : (isProv ? 'pill-prov' : (isAporte ? 'pill-aporte' : 'pill-corp'))));

                    let desc = '';
                    if (isBuy) {
                        desc = `${ev.ticker} • ${ev.tipo} (${formatMoney(ev.preco)})`;
                    } else if (isGain) {
                        const pct = ev.resultado_pct !== undefined ? ev.resultado_pct.toFixed(1).replace('.', ',') : '0';
                        desc = `${ev.ticker} • Gain ${Number(ev.resultado_pct) >= 0 ? '+' : ''}${pct}%`;
                    } else if (isStop) {
                        const pct = ev.resultado_pct !== undefined ? ev.resultado_pct.toFixed(1).replace('.', ',') : '-50';
                        desc = `${ev.ticker} • Stop ${pct}%`;
                    } else if (isProv) {
                        desc = `${ev.ticker} • Prov +${formatMoney(ev.valor)}`;
                    } else if (isAporte) {
                        desc = `Aporte +${formatMoney(ev.valor)}`;
                    } else if (isCorp) {
                        desc = `${ev.ticker} • Ev. Societário`;
                    } else {
                        desc = `${ev.ticker} • ${ev.tipo}`;
                    }

                    const safeTradeId = escHtml(ev.tradeId || '');
                    const safeData = escHtml(ev.data || '');
                    const safeDesc = escHtml(desc);

                    html += `
                        <div class="ifr-timeline-pill ${pillClass}" data-trade-id="${safeTradeId}" data-date="${safeData}" onclick="if(this.dataset.tradeId){IfrModule.onTimelinePillClick(this.dataset.tradeId,this.dataset.date)}else{IfrModule.inspectDay(this.dataset.date,true)}" title="${safeData}: ${safeDesc}">
                            <span>${escHtml(fmtShort(ev.data))}</span>
                            <strong>${safeDesc}</strong>
                            <span style="font-size:11px; opacity:0.85;">↗</span>
                        </div>
                    `;
                });

                scrollEl.innerHTML = html;
            }

            function renderChart() {
                const ctx = document.getElementById('chartIfrEvolucao');
                if (!ctx) return;

                const evoList = getSeries();
                if (evoList.length === 0) return;

                const allEvents = getVisibleOperationalEvents();
                const eventsByDate = {};
                allEvents.forEach(ev => {
                    if (!eventsByDate[ev.data]) eventsByDate[ev.data] = [];
                    eventsByDate[ev.data].push(ev);
                });

                const labels = evoList.map(p => {
                    const parts = p.d.split('-');
                    return parts.length === 3 ? `${parts[2]}/${parts[1]}/${parts[0].slice(2)}` : p.d;
                });
                const isTwr = chartMode === 'twr';
                const dataValues = evoList.map(p => isTwr ? (p.r_acum || 0) : p.nav);
                const ibovValues = evoList.map(p => p.ibov_acum || 0);
                const lastPoint = evoList[evoList.length - 1];

                const currentBadge = document.getElementById('ifrPatrimonioCurrentBadge');
                if (currentBadge && lastPoint) {
                    const varPct = lastPoint.r_acum || 0;
                    currentBadge.innerText = `Patrimônio: ${formatMoney(lastPoint.nav)} (Cota: ${varPct >= 0 ? '+' : ''}${varPct.toFixed(2).replace('.', ',')}%)`;
                }

                if (chartInstance) {
                    chartInstance.destroy();
                }

                const isLight = document.body.classList.contains('theme-light');
                const lineColor = isLight ? '#15803d' : '#00e676';
                const gridColor = isLight ? 'rgba(0,0,0,0.08)' : 'rgba(255,255,255,0.06)';
                const textColor = isLight ? '#1e293b' : '#8492a6';

                const canvasCtx = ctx.getContext('2d');
                const gradient = canvasCtx.createLinearGradient(0, 0, 0, 260);
                if (isLight) {
                    gradient.addColorStop(0, 'rgba(21, 128, 61, 0.22)');
                    gradient.addColorStop(1, 'rgba(21, 128, 61, 0.00)');
                } else {
                    gradient.addColorStop(0, 'rgba(0, 230, 118, 0.28)');
                    gradient.addColorStop(1, 'rgba(0, 230, 118, 0.00)');
                }

                const isMobile = typeof window !== 'undefined' && window.innerWidth <= 768;
                const pointRadii = evoList.map(pt => {
                    const evs = eventsByDate[pt.d];
                    return (evs && evs.length > 0) ? (isMobile ? 4.5 : 6) : 0;
                });

                const pointHoverRadii = evoList.map(pt => {
                    const evs = eventsByDate[pt.d];
                    return (evs && evs.length > 0) ? (isMobile ? 7 : 9.5) : (isMobile ? 3.5 : 5);
                });

                const pointBgColors = evoList.map(pt => {
                    const evs = eventsByDate[pt.d];
                    if (!evs || evs.length === 0) return lineColor;
                    if (evs.some(e => e.tipo === 'STOP')) return '#ef4444';
                    if (evs.some(e => e.tipo === 'GAIN')) return '#f59e0b';
                    if (evs.some(e => e.tipo.startsWith('E') || e.tipo === 'COMPRA')) return isLight ? '#15803d' : '#10b981';
                    if (evs.some(e => e.tipo === 'EVENTO_SOCIETARIO')) return '#a855f7';
                    if (evs.some(e => e.tipo === 'PROVENTO')) return '#06b6d4';
                    if (evs.some(e => e.tipo === 'APORTE')) return '#3b82f6';
                    return lineColor;
                });

                const pointBorderColors = evoList.map(() => '#ffffff');
                const pointBorderWidths = evoList.map(pt => {
                    const evs = eventsByDate[pt.d];
                    return (evs && evs.length > 0) ? 2 : 0;
                });

                const datasets = [{
                    label: isTwr ? 'Carteira (Cota TWR %)' : 'Patrimônio Total (R$)',
                    data: dataValues,
                    borderColor: lineColor,
                    borderWidth: 2.3,
                    fill: !isTwr,
                    backgroundColor: isTwr ? 'transparent' : gradient,
                    tension: 0.2,
                    pointRadius: pointRadii,
                    pointHoverRadius: pointHoverRadii,
                    pointBackgroundColor: pointBgColors,
                    pointBorderColor: pointBorderColors,
                    pointBorderWidth: pointBorderWidths
                }];

                if (isTwr) {
                    datasets.push({
                        label: 'IBOV (%)',
                        data: ibovValues,
                        borderColor: '#94a3b8',
                        borderWidth: 1.8,
                        borderDash: [5, 4],
                        fill: false,
                        tension: 0.2,
                        pointRadius: 0,
                        pointHoverRadius: 4
                    });
                }

                chartInstance = new Chart(ctx, {
                    type: 'line',
                    data: { labels, datasets },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        interaction: {
                            intersect: false,
                            mode: 'index'
                        },
                        onClick: function (evt, elements) {
                            if (!elements || elements.length === 0) return;
                            const idx = elements[0].index;
                            const pt = evoList[idx];
                            if (!pt) return;
                            const evs = eventsByDate[pt.d];
                            if (evs && evs.length > 0 && evs[0].tradeId) {
                                IfrModule.scrollToTrade(evs[0].tradeId);
                            } else {
                                IfrModule.inspectDay(pt.d, true);
                            }
                        },
                        plugins: {
                            legend: { display: isTwr, labels: { color: textColor, boxWidth: 14 } },
                            tooltip: {
                                backgroundColor: isLight ? 'rgba(255, 255, 255, 0.98)' : 'rgba(17, 19, 25, 0.96)',
                                titleColor: isLight ? '#0f172a' : '#f1f5f9',
                                bodyColor: isLight ? '#334155' : '#8492a6',
                                borderColor: isLight ? '#cbd5e1' : '#222634',
                                borderWidth: 1,
                                padding: 12,
                                displayColors: false,
                                callbacks: {
                                    title: function (items) {
                                        if (!items || items.length === 0) return '';
                                        const idx = items[0].dataIndex;
                                        const pt = evoList[idx] || {};
                                        const evs = eventsByDate[pt.d] || [];
                                        if (evs.length > 0) {
                                            return `📅 ${items[0].label} • ${evs.length} Evento(s)`;
                                        }
                                        return `📅 ${items[0].label}`;
                                    },
                                    label: function (context) {
                                        if (context.datasetIndex > 0) {
                                            return `IBOV Acum.: ${formatPct(context.raw)}`;
                                        }
                                        const idx = context.dataIndex;
                                        const pt = evoList[idx] || {};
                                        return [
                                            `NAV: ${formatMoney(pt.nav)} = Caixa ${formatMoney(pt.caixa)} + Ações ${formatMoney(pt.vm)}`,
                                            `Cota TWR: ${formatPct(pt.r_acum)} · IBOV: ${formatPct(pt.ibov_acum)}`,
                                            `Resultado Dia: ${formatSignedMoney(pt.res_dia)} · Conciliado: ${pt.ok !== false ? '✅' : '❌'}`
                                        ];
                                    },
                                    afterBody: function (items) {
                                        if (!items || items.length === 0) return [];
                                        const idx = items[0].dataIndex;
                                        const pt = evoList[idx] || {};
                                        const evs = eventsByDate[pt.d] || [];
                                        if (evs.length === 0) return [];

                                        const lines = ['', '── EVENTOS DO DIA ──'];
                                        evs.forEach(ev => {
                                            if (ev.tipo === 'GAIN') {
                                                const pct = ev.resultado_pct !== undefined ? ev.resultado_pct.toFixed(1) + '%' : '';
                                                lines.push(`🎯 Venda Gain: ${ev.ticker} (${formatSignedMoney(ev.resultado_rs)} | ${pct})`);
                                            } else if (ev.tipo === 'STOP') {
                                                const pct = ev.resultado_pct !== undefined ? ev.resultado_pct.toFixed(1) + '%' : '';
                                                lines.push(`🚨 Stop Loss: ${ev.ticker} (${formatSignedMoney(ev.resultado_rs)} | ${pct})`);
                                            } else if (ev.tipo.startsWith('E') || ev.tipo === 'COMPRA') {
                                                lines.push(`🟢 Compra ${ev.tipo}: ${ev.ticker} (${ev.qtd || ''} @ ${formatMoney(ev.preco || ev.valor)})`);
                                            } else if (ev.tipo === 'PROVENTO') {
                                                lines.push(`💧 Provento: ${ev.ticker} (+${formatMoney(ev.valor)})`);
                                            } else if (ev.tipo === 'APORTE') {
                                                lines.push(`🏦 Aporte Mensal: +${formatMoney(ev.valor)}`);
                                            } else {
                                                lines.push(`📌 ${ev.tipo}: ${ev.ticker || ''} ${ev.descricao || ''}`);
                                            }
                                        });
                                        lines.push('👉 Clique no ponto para navegar/inspecionar');
                                        return lines;
                                    }
                                }
                            }
                        },
                        scales: {
                            x: {
                                grid: { color: gridColor },
                                ticks: { color: textColor, maxTicksLimit: 12, font: { size: 11, family: "'JetBrains Mono', monospace" } }
                            },
                            y: {
                                grid: { color: gridColor },
                                ticks: {
                                    color: textColor,
                                    font: { size: 11, family: "'JetBrains Mono', monospace" },
                                    callback: function (val) {
                                        return isTwr ? (val.toFixed(1) + '%') : ('R$ ' + (val / 1000).toFixed(1) + 'k');
                                    }
                                }
                            }
                        }
                    }
                });
            }

            function renderTrades() {
                const listEl = document.getElementById('ifrTradesList');
                if (!listEl) return;

                const allTrades = Object.values(ifrData.trades || {});
                const ativosMap = ifrData.ativos || {};

                // Filtrar conforme o filtro selecionado
                let filtered = allTrades.filter(t => {
                    if (currentFilter === 'TODOS') return true;
                    if (currentFilter === 'E1') return t.status === 'ABERTO' && t.etapa_atual === 1;
                    if (currentFilter === 'E2') return t.status === 'ABERTO' && t.etapa_atual === 2;
                    if (currentFilter === 'E3') return t.status === 'ABERTO' && t.etapa_atual === 3;
                    if (currentFilter === 'GAIN') return t.status === 'FINALIZADO_GAIN';
                    if (currentFilter === 'STOP') return t.status === 'FINALIZADO_STOP';
                    return true;
                });

                if (searchQuery.trim()) {
                    const q = searchQuery.trim().toUpperCase();
                    filtered = filtered.filter(t => t.ticker.includes(q) || (t.empresa && t.empresa.toUpperCase().includes(q)));
                }

                if (filtered.length === 0) {
                    listEl.innerHTML = `
                        <div style="background:var(--card-bg); border:1px solid var(--border); border-radius:var(--radius); padding:40px; text-align:center; color:var(--text-muted);">
                            <div style="font-size:32px; margin-bottom:10px;">🔍</div>
                            <div style="font-size:16px; font-weight:600; color:var(--text-main);">Nenhuma operação encontrada</div>
                            <div style="font-size:13px; margin-top:4px;">Ajuste os filtros ou aguarde os próximos pregões monitorados.</div>
                        </div>
                    `;
                    return;
                }

                let html = '';
                for (const t of filtered) {
                    const ativo = ativosMap[t.ticker] || {};
                    const logo = LOGO_COLORS[t.ticker] || { bg: '#ffffff', color: '#0f172a', text: t.ticker.slice(0, 4) };

                    const currentPrice = t.preco_fechamento_atual || ativo.ultimo_preco || t.preco_medio_atual;
                    const ifr = ativo.ifr_21 !== undefined ? ativo.ifr_21 : 45.0;
                    const ifrClass = ifr < 30 ? 'alert' : (ifr > 70 ? 'ok' : 'warn');

                    const pnlPct = t.status === 'ABERTO'
                        ? (t.resultado_nao_realizado_pct || 0)
                        : (t.resultado_realizado_pct || 0);
                    const pnlClass = pnlPct >= 0 ? 'pos' : 'neg';
                    const pnlSign = pnlPct >= 0 ? '+' : '';

                    const e1 = (t.entradas && t.entradas[0]) || { preco: currentPrice, data: t.data_abertura || '--' };
                    const e2 = (t.entradas && t.entradas[1]) || null;
                    const e3 = (t.entradas && t.entradas[2]) || null;

                    const pm = t.preco_medio_atual || currentPrice;
                    const stopPrice = t.stop_geral_preco || Number((pm * 0.50).toFixed(2));
                    const alvoDesc = t.alvo_saida_desc || 'IFR > 70';

                    // Formatar data abreviada (DD/MM)
                    function fmtDate(dStr) {
                        if (!dStr || dStr === '--') return '--';
                        const p = dStr.split('-');
                        return p.length === 3 ? `${p[2]}/${p[1]}` : dStr;
                    }

                    // Data da última operação para navegação ao gráfico
                    const lastEntry = (t.entradas && t.entradas.length > 0) ? t.entradas[t.entradas.length - 1] : null;
                    const lastOpDate = t.data_encerramento || (lastEntry ? lastEntry.data : t.data_abertura);

                    if (currentViewMode === 'comfort') {
                        // Modo Conforto
                        const isFinalizado = (t.status === 'FINALIZADO_GAIN' || t.status === 'FINALIZADO_STOP');
                        const isGain = (t.status === 'FINALIZADO_GAIN');
                        const e1Done = true;
                        const e2Done = Boolean(e2 && (t.etapa_atual >= 2));
                        const e3Done = Boolean(e3 && (t.etapa_atual >= 3));

                        const nextE2Price = Number((e1.preco * 0.90).toFixed(2));
                        const nextE3Price = e2 ? Number((e2.preco * 0.90).toFixed(2)) : Number((e1.preco * 0.81).toFixed(2));

                        let statusBadgeHtml = '';
                        if (isFinalizado) {
                            statusBadgeHtml = isGain 
                                ? '<span style="font-size:11px; font-weight:700; padding:2px 8px; border-radius:999px; background:#dcfce7; color:#15803d; border:1px solid #86efac;">ENCERRADO (GAIN) 🎯</span>'
                                : '<span style="font-size:11px; font-weight:700; padding:2px 8px; border-radius:999px; background:#fee2e2; color:#b91c1c; border:1px solid #fca5a5;">ENCERRADO (STOP) 🚨</span>';
                        }

                        // Textos descritivos das etapas
                        let e2SubText = 'Aguardando ' + formatMoney(nextE2Price);
                        if (e2Done && e2) {
                            e2SubText = `${fmtDate(e2.data)} ${formatMoney(e2.preco)}`;
                        } else if (isFinalizado) {
                            e2SubText = 'Não necessária';
                        }

                        let e3SubText = 'Aguardando ' + formatMoney(nextE3Price);
                        if (e3Done && e3) {
                            e3SubText = `${fmtDate(e3.data)} ${formatMoney(e3.preco)}`;
                        } else if (isFinalizado) {
                            e3SubText = 'Não necessária';
                        }

                        // Coluna da Direita adaptada para abertos vs encerrados
                        let col3Html = '';
                        if (isFinalizado) {
                            const resRealizadoRs = t.resultado_realizado_rs !== null && t.resultado_realizado_rs !== undefined
                                ? t.resultado_realizado_rs
                                : (t.valor_mercado_atual - t.capital_total_alocado);
                            const resSign = resRealizadoRs >= 0 ? '+' : '';

                            col3Html = `
                                <div class="ifr-summary-row">
                                    <span>Preço Entrada (PM)</span>
                                    <span onclick="event.stopPropagation(); IfrModule.scrollToChartDate('${t.data_encerramento}', '${t.id}')" title="Ver saída (${fmtDate(t.data_encerramento)}) no gráfico de patrimônio" style="cursor:pointer; text-decoration:underline; color:#38bdf8;">Saída em ${fmtDate(t.data_encerramento)} ↗</span>
                                </div>
                                <div class="ifr-summary-row">
                                    <strong>${formatMoney(pm)}</strong>
                                    <strong style="color:${isGain ? 'var(--accent-green)' : 'var(--accent-red)'};">${formatMoney(t.preco_saida || currentPrice)}</strong>
                                </div>
                                <div class="ifr-summary-row" style="margin-top:6px;">
                                    <span>Motivo Saída:</span>
                                    <span style="font-size:11px; font-weight:600; color:${isGain ? 'var(--accent-green)' : 'var(--accent-red)'};">${t.motivo_encerramento || alvoDesc}</span>
                                </div>
                                <div class="ifr-pnl-val ${pnlClass}">
                                    Resultado: ${resSign}${formatMoney(resRealizadoRs)} (${pnlSign}${pnlPct.toFixed(1).replace('.', ',')}%)
                                </div>
                            `;
                        } else {
                            col3Html = `
                                <div class="ifr-summary-row">
                                    <span>Preço Médio Atual</span>
                                    <span>Stop Geral (-50%)</span>
                                </div>
                                <div class="ifr-summary-row">
                                    <strong>${formatMoney(pm)}</strong>
                                    <strong style="color:var(--accent-red);">${formatMoney(stopPrice)}</strong>
                                </div>
                                <div class="ifr-summary-row" style="margin-top:6px;">
                                    <span>Alvo de Saída:</span>
                                    <span style="font-size:11px; font-weight:600; color:#38bdf8;">${alvoDesc}</span>
                                </div>
                                <div class="ifr-pnl-val ${pnlClass}">
                                    P&amp;L: ${pnlSign}${pnlPct.toFixed(1).replace('.', ',')}%
                                </div>
                            `;
                        }

                        html += `
                        <div class="ifr-trade-card" id="ifr-trade-${t.id}" onclick="IfrModule.onTradeCardClick(event, '${t.id}', '${lastOpDate}')" title="Clique para ver a última operação (${fmtDate(lastOpDate)}) no gráfico de patrimônio">
                            <!-- Coluna 1: Ativo, Preço, P/L e IFR -->
                            <div class="ifr-asset-col">
                                <div class="ifr-asset-head">
                                    ${getHeaderBrandIconHtml(t.ticker, 36)}
                                    <div>
                                        <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                                            <span class="ifr-ticker-title">${t.ticker}</span>
                                            <span class="ifr-sector-badge">${t.setor || 'Geral'}</span>
                                            ${statusBadgeHtml}
                                            <span class="ifr-goto-chart-badge" title="Ver última operação (${fmtDate(lastOpDate)}) no gráfico de patrimônio" onclick="event.stopPropagation(); IfrModule.scrollToChartDate('${lastOpDate}', '${t.id}')">📈 Gráfico (${fmtDate(lastOpDate)}) ↗</span>
                                        </div>
                                    </div>
                                </div>
                                <div class="ifr-asset-metrics">
                                    <span class="ifr-metric-item">Preço: <strong>${formatMoney(currentPrice)}</strong></span>
                                    <span class="ifr-metric-item">P/L: <strong>${ativo.ultimo_pl ? ativo.ultimo_pl + 'x' : '--'}</strong> vs Méd 2A: <strong>${(ativo.pl_medio_historico_2a || ativo.pl_medio_historico) ? (ativo.pl_medio_historico_2a || ativo.pl_medio_historico) + 'x' : '--'}</strong></span>
                                    <span class="ifr-pill ${ifrClass}">IFR: ${ifr.toFixed(1)}</span>
                                </div>
                            </div>

                            <!-- Coluna 2: Progressão das 3 Entradas (E1, E2, E3) -->
                            <div class="ifr-steps-wrap">
                                <!-- E1 -->
                                <div class="ifr-step-node done" onclick="event.stopPropagation(); IfrModule.scrollToChartDate('${e1.data}', '${t.id}')" title="Ver Entrada E1 (${fmtDate(e1.data)}) no gráfico" style="cursor:pointer;">
                                    <div class="ifr-step-badge">✓ E1 R$ 3.300 ↗</div>
                                    <div class="ifr-step-sub">${fmtDate(e1.data)} ${formatMoney(e1.preco)}</div>
                                </div>

                                <div class="ifr-step-connector ${e2Done ? 'done' : ''}"></div>

                                <!-- E2 -->
                                <div class="ifr-step-node ${e2Done ? 'done' : 'pending'}" ${e2Done && e2 ? `onclick="event.stopPropagation(); IfrModule.scrollToChartDate('${e2.data}', '${t.id}')" title="Ver Aporte E2 (${fmtDate(e2.data)}) no gráfico" style="cursor:pointer;"` : ''}>
                                    <div class="ifr-step-badge">${e2Done ? '✓ ' : ''}E2 R$ 3.300 ${e2Done ? '↗' : ''}</div>
                                    <div class="ifr-step-sub">${e2SubText}</div>
                                </div>

                                <div class="ifr-step-connector ${e3Done ? 'done' : ''}"></div>

                                <!-- E3 -->
                                <div class="ifr-step-node ${e3Done ? 'done' : 'pending'}" ${e3Done && e3 ? `onclick="event.stopPropagation(); IfrModule.scrollToChartDate('${e3.data}', '${t.id}')" title="Ver Aporte E3 (${fmtDate(e3.data)}) no gráfico" style="cursor:pointer;"` : ''}>
                                    <div class="ifr-step-badge">${e3Done ? '✓ ' : ''}E3 R$ 3.300 ${e3Done ? '↗' : ''}</div>
                                    <div class="ifr-step-sub">${e3SubText}</div>
                                </div>
                            </div>

                            <!-- Coluna 3: Métricas de Fechamento ou Posição Aberta -->
                            <div class="ifr-summary-col">
                                ${col3Html}
                            </div>
                        </div>
                        `;
                    } else {
                        // Modo Compacto
                        const progressPct = t.etapa_atual === 1 ? 33 : (t.etapa_atual === 2 ? 66 : 100);

                        html += `
                        <div class="ifr-trade-card compact" id="ifr-trade-${t.id}" onclick="IfrModule.onTradeCardClick(event, '${t.id}', '${lastOpDate}')" title="Clique para ver no gráfico de patrimônio (última data: ${fmtDate(lastOpDate)})">
                            <div class="ifr-asset-col">
                                <div class="ifr-asset-head">
                                    ${getHeaderBrandIconHtml(t.ticker, 28)}
                                    <span class="ifr-ticker-title" style="font-size:15px;">${t.ticker}</span>
                                    <span class="ifr-sector-badge">${t.setor || 'Geral'}</span>
                                    <span class="ifr-goto-chart-badge" style="font-size:10px; padding:1px 6px;" title="Ver no gráfico (${fmtDate(lastOpDate)})" onclick="event.stopPropagation(); IfrModule.scrollToChartDate('${lastOpDate}', '${t.id}')">📈 ${fmtDate(lastOpDate)} ↗</span>
                                </div>
                                <div class="ifr-asset-metrics">
                                    <span>${formatMoney(currentPrice)}</span>
                                    <span class="ifr-pill ${ifrClass}" style="padding:1px 6px; font-size:10px;">IFR ${ifr.toFixed(1)}</span>
                                </div>
                            </div>

                            <div class="ifr-compact-bar-wrap">
                                <div class="ifr-compact-track">
                                    <div class="ifr-compact-fill" style="width: ${progressPct}%;"></div>
                                </div>
                                <div class="ifr-compact-labels">
                                    <span>E1 (${fmtDate(e1.data)})</span>
                                    <span>${e2 ? 'E2 (' + fmtDate(e2.data) + ')' : 'E2 (-10%)'}</span>
                                    <span>${e3 ? 'E3 (' + fmtDate(e3.data) + ')' : 'E3 (-10%)'}</span>
                                </div>
                            </div>

                            <div class="ifr-summary-col">
                                <div class="ifr-summary-row">
                                    <span>PM: <strong>${formatMoney(pm)}</strong></span>
                                    <span class="ifr-pnl-val ${pnlClass}" style="font-size:15px; margin:0;">
                                        ${pnlSign}${pnlPct.toFixed(1).replace('.', ',')}%
                                    </span>
                                </div>
                            </div>
                        </div>
                        `;
                    }
                }

                listEl.innerHTML = html;
            }

            function scrollToTrade(tradeId) {
                if (!tradeId) return;

                // 1. Se o trade estiver oculto pelo filtro atual, muda temporariamente para TODOS
                const allTrades = Object.values(ifrData.trades || {});
                const trade = allTrades.find(t => t.id === tradeId);
                if (trade) {
                    let shouldReset = false;
                    if (currentFilter === 'E1' && (trade.status !== 'ABERTO' || trade.etapa_atual !== 1)) shouldReset = true;
                    if (currentFilter === 'E2' && (trade.status !== 'ABERTO' || trade.etapa_atual !== 2)) shouldReset = true;
                    if (currentFilter === 'E3' && (trade.status !== 'ABERTO' || trade.etapa_atual !== 3)) shouldReset = true;
                    if (currentFilter === 'GAIN' && trade.status !== 'FINALIZADO_GAIN') shouldReset = true;
                    if (currentFilter === 'STOP' && trade.status !== 'FINALIZADO_STOP') shouldReset = true;

                    if (shouldReset) {
                        currentFilter = 'TODOS';
                        document.querySelectorAll('.ifr-filter-btn').forEach(b => b.classList.remove('active'));
                        const btnTodos = document.querySelector('.ifr-filter-btn');
                        if (btnTodos) btnTodos.classList.add('active');
                        renderTrades();
                    }
                }

                // 2. Rolar suavemente e aplicar animação de pulso no card
                setTimeout(() => {
                    const el = document.getElementById('ifr-trade-' + tradeId);
                    if (el) {
                        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
                        el.classList.add('highlight-trade-pulse');
                        setTimeout(() => {
                            el.classList.remove('highlight-trade-pulse');
                        }, 3600);
                    }
                }, 60);
            }

            function scrollToChartDate(targetDate, tradeId) {
                if (!targetDate) return;

                // 1. Encontrar o índice no gráfico de evolução patrimonial
                const evoList = getSeries();
                let idx = evoList.findIndex(p => p.d === targetDate);

                // Se a data exata não constar, busca a data mais próxima
                if (idx === -1 && evoList.length > 0) {
                    let bestDiff = Infinity;
                    const targetTime = new Date(targetDate).getTime();
                    evoList.forEach((p, i) => {
                        const ptTime = new Date(p.d).getTime();
                        const diff = Math.abs(ptTime - targetTime);
                        if (diff < bestDiff) {
                            bestDiff = diff;
                            idx = i;
                        }
                    });
                }

                // 2. Rolar suavemente até o card do gráfico
                const chartCard = document.querySelector('.ifr-chart-card');
                const chartCanvas = document.getElementById('chartIfrEvolucao');
                const scrollTarget = chartCard || chartCanvas;
                if (scrollTarget) {
                    scrollTarget.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    if (chartCard) {
                        chartCard.classList.add('highlight-chart-pulse');
                        setTimeout(() => chartCard.classList.remove('highlight-chart-pulse'), 2500);
                    }
                }

                // 3. Ativar e abrir o tooltip da bolinha correspondente no Chart.js
                if (chartInstance && idx !== -1) {
                    try {
                        chartInstance.setActiveElements([{ datasetIndex: 0, index: idx }]);
                        if (chartInstance.tooltip) {
                            chartInstance.tooltip.setActiveElements([{ datasetIndex: 0, index: idx }]);
                        }
                        chartInstance.update();
                    } catch (e) {
                        console.warn('Aviso Chart.js foco:', e);
                    }
                }

                // 4. Sincronizar e pulsar a pílula correspondente na Linha do Tempo
                const pills = document.querySelectorAll('.ifr-timeline-pill');
                pills.forEach(p => p.classList.remove('active-pill-pulse'));

                let targetPill = null;
                if (tradeId && targetDate) {
                    targetPill = document.querySelector(`.ifr-timeline-pill[data-trade-id="${tradeId}"][data-date="${targetDate}"]`);
                }
                if (!targetPill && tradeId) {
                    targetPill = document.querySelector(`.ifr-timeline-pill[data-trade-id="${tradeId}"]`);
                }
                if (!targetPill && targetDate) {
                    targetPill = document.querySelector(`.ifr-timeline-pill[data-date="${targetDate}"]`);
                }

                if (targetPill) {
                    targetPill.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
                    targetPill.classList.add('active-pill-pulse');
                    setTimeout(() => targetPill.classList.remove('active-pill-pulse'), 3500);
                }
            }

            function onTradeCardClick(event, tradeId, lastOpDate) {
                // Não disparar se o usuário clicou em botão, link ou input interno
                if (event && event.target && event.target.closest('button, a, input, select')) return;
                scrollToChartDate(lastOpDate, tradeId);
            }

            function onTimelinePillClick(tradeId, targetDate) {
                // Rola até o trade e também ativa a bolinha no gráfico
                scrollToTrade(tradeId);
                // Ativar elemento no gráfico
                if (chartInstance && targetDate) {
                    const evoList = getSeries();
                    const idx = evoList.findIndex(p => p.d === targetDate);
                    if (idx !== -1) {
                        try {
                            chartInstance.setActiveElements([{ datasetIndex: 0, index: idx }]);
                            if (chartInstance.tooltip) {
                                chartInstance.tooltip.setActiveElements([{ datasetIndex: 0, index: idx }]);
                            }
                            chartInstance.update();
                        } catch (e) {}
                    }
                }
            }

            function renderAccountingDetails() {
                const ult = ifrData.ultimo_fechamento;
                const serie = getSeries();

                // 1. Posições & Concentração
                const posTbody = document.getElementById('ifrPosicoesTableBody');
                const posResumo = document.getElementById('ifrPosicoesResumo');
                if (posTbody) {
                    const posicoes = (ult && ult.investido && ult.investido.posicoes) ? ult.investido.posicoes : [];
                    if (posResumo) {
                        const pctInv = ult && ult.investido ? (ult.investido.pct_investido || 0).toFixed(1).replace('.', ',') : '0,0';
                        posResumo.innerText = `${posicoes.length} posições · ${pctInv}% do NAV investido`;
                    }
                    if (!posicoes.length) {
                        posTbody.innerHTML = '<tr><td colspan="8" style="text-align:center; color:var(--text-muted); padding:16px;">Nenhuma posição em aberto.</td></tr>';
                    } else {
                        posTbody.innerHTML = posicoes.map(p => {
                            const cls = p.nao_realizado >= 0 ? 'color:#10b981;' : 'color:#ef4444;';
                            return `
                                <tr>
                                    <td><strong>${escHtml(p.ticker)}</strong></td>
                                    <td class="num">${escHtml(p.quantidade)}</td>
                                    <td class="num">${formatMoney(p.preco_medio)}</td>
                                    <td class="num">${formatMoney(p.preco)}</td>
                                    <td class="num">${formatMoney(p.custo)}</td>
                                    <td class="num">${formatMoney(p.valor_mercado)}</td>
                                    <td class="num">${(p.pct_nav || 0).toFixed(1).replace('.', ',')}%</td>
                                    <td class="num" style="font-weight:700; ${cls}">${formatSignedMoney(p.nao_realizado)} (${formatPct(p.nao_realizado_pct)})</td>
                                </tr>
                            `;
                        }).join('');
                    }
                }

                // 2. Explicação da Variação do NAV (Dia + Acumulado)
                const deltaBox = document.getElementById('ifrDeltaNavBox');
                const deltaSub = document.getElementById('ifrDeltaNavDiaSub');
                if (deltaBox && ult && ult.delta_nav) {
                    const dn = ult.delta_nav;
                    const pat = ult.patrimonio;
                    if (deltaSub) deltaSub.innerText = `Pregão ${fmtDateBr(ult.data)} · Resíduo: ${formatMoney(dn.residuo || 0)}`;
                    deltaBox.innerHTML = `
                        <div class="ifr-delta-row"><span>Δ NAV do Dia</span><strong>${formatSignedMoney(dn.total)}</strong></div>
                        <div class="ifr-delta-row"><span>Δ NAV Desde Início</span><strong>${formatSignedMoney(pat.variacao_total)}</strong></div>
                        <div class="ifr-delta-row"><span>Lucro/Prej. Posições (MtM)</span><strong>${formatSignedMoney(dn.por_resultado_posicoes)}</strong></div>
                        <div class="ifr-delta-row"><span>Resultado Líq. Acumulado</span><strong>${formatSignedMoney(pat.variacao_por_resultado)}</strong></div>
                        <div class="ifr-delta-row"><span>Resultado Realizado (Dia)</span><strong>${formatSignedMoney(dn.por_realizado)}</strong></div>
                        <div class="ifr-delta-row"><span>Aportes Acumulados</span><strong>${formatSignedMoney(pat.variacao_por_aportes)}</strong></div>
                        <div class="ifr-delta-row"><span>Proventos / JCP (Dia)</span><strong>${formatSignedMoney(dn.por_proventos)}</strong></div>
                        <div class="ifr-delta-row"><span>Custos &amp; Impostos</span><strong>${formatSignedMoney(dn.por_custos_impostos)}</strong></div>
                    `;
                }

                // 3. Rentabilidade Mensal vs IBOV
                const mensalTbody = document.getElementById('ifrMensalTableBody');
                if (mensalTbody) {
                    if (!serie.length) {
                        mensalTbody.innerHTML = '<tr><td colspan="6" style="text-align:center; color:var(--text-muted); padding:14px;">Sem série diária.</td></tr>';
                    } else {
                        const porMes = {};
                        serie.forEach((pt, i) => {
                            const mes = pt.d.slice(0, 7);
                            if (!porMes[mes]) {
                                const prev = i > 0 ? serie[i - 1] : null;
                                porMes[mes] = {
                                    mes,
                                    cotaBase: prev && prev.cota ? prev.cota : 1,
                                    ibovAcumBase: prev && prev.ibov_acum !== undefined ? prev.ibov_acum : 0,
                                    aportesBase: prev ? (prev.apt || 0) : 0,
                                    ultimo: pt
                                };
                            }
                            porMes[mes].ultimo = pt;
                        });
                        const rows = Object.values(porMes).map(m => {
                            const u = m.ultimo;
                            const rentM = m.cotaBase > 0 && u.cota ? ((u.cota / m.cotaBase) - 1) * 100 : 0;
                            const ibovM = ((1 + (u.ibov_acum || 0) / 100) / (1 + (m.ibovAcumBase || 0) / 100) - 1) * 100;
                            const alphaM = rentM - ibovM;
                            const aportesM = (u.apt || 0) - m.aportesBase;
                            const [yr, mo] = m.mes.split('-');
                            return `
                                <tr>
                                    <td><strong>${mo}/${yr}</strong></td>
                                    <td class="num" style="color:${rentM >= 0 ? '#10b981' : '#ef4444'}; font-weight:700;">${formatPct(rentM)}</td>
                                    <td class="num">${formatPct(ibovM)}</td>
                                    <td class="num" style="color:${alphaM >= 0 ? '#10b981' : '#ef4444'};">${formatPct(alphaM)}</td>
                                    <td class="num">${formatMoney(aportesM)}</td>
                                    <td class="num">${formatMoney(u.nav)}</td>
                                </tr>
                            `;
                        }).reverse();
                        mensalTbody.innerHTML = rows.join('');
                    }
                }
            }

            function getSortedLedgerWithBalance() {
                const ordemTipo = { APORTE_INICIAL: 0, APORTE: 1, RETIRADA: 2, PROVENTO: 3, EVENTO_SOCIETARIO: 4, VENDA: 5, COMPRA: 6 };
                const raw = [...(ifrData.ledger || [])];
                raw.sort((a, b) => {
                    const da = (a.data || '').localeCompare(b.data || '');
                    if (da !== 0) return da;
                    const oa = ordemTipo[a.tipo] ?? 9;
                    const ob = ordemTipo[b.tipo] ?? 9;
                    if (oa !== ob) return oa - ob;
                    return (a.id || '').localeCompare(b.id || '');
                });
                let saldo = 0;
                return raw.map((l, idx) => {
                    const vc = Number(l.valor_caixa !== undefined ? l.valor_caixa : (l.valor || 0));
                    const antes = saldo;
                    saldo = Number((saldo + vc).toFixed(2));
                    return { ...l, seq: l.seq || (idx + 1), valor_caixa: vc, caixa_antes: antes, caixa_depois: saldo };
                });
            }

            function renderLedger() {
                const tbody = document.getElementById('ifrLedgerTableBody');
                const sumEl = document.getElementById('ifrAuditSummaryText');
                if (!tbody) return;

                const typeFilter = (document.getElementById('ifrLedgerTypeFilter') || {}).value || 'TODOS';
                const q = ((document.getElementById('ifrLedgerSearch') || {}).value || '').trim().toUpperCase();

                let list = getSortedLedgerWithBalance().reverse();
                if (sumEl) sumEl.innerText = `${list.length} lançamentos imutáveis no livro diário`;

                if (typeFilter !== 'TODOS') list = list.filter(l => l.tipo === typeFilter);
                if (q) {
                    list = list.filter(l =>
                        (l.ticker || '').toUpperCase().includes(q) ||
                        (l.data || '').includes(q) ||
                        (l.descricao || '').toUpperCase().includes(q)
                    );
                }

                if (!list.length) {
                    tbody.innerHTML = '<tr><td colspan="9" style="text-align:center; color:var(--text-muted); padding:16px;">Nenhum lançamento encontrado.</td></tr>';
                    return;
                }

                tbody.innerHTML = list.map(l => {
                    const cls = l.valor_caixa >= 0 ? 'color:#10b981;' : 'color:#ef4444;';
                    const safeTipo = escHtml(String(l.tipo || '').replace(/[^A-Za-z0-9_-]/g, ''));
                    const safeData = escHtml(l.data || '');
                    return `
                        <tr>
                            <td style="font-family:'JetBrains Mono', monospace;">${escHtml(fmtDateBr(l.data))}</td>
                            <td><span class="ifr-tag-tipo ifr-tag-${safeTipo}">${escHtml(l.tipo)}</span></td>
                            <td><strong>${escHtml(l.ticker || 'CAIXA')}</strong></td>
                            <td style="max-width:260px; white-space:normal;">${escHtml(l.descricao || '')}</td>
                            <td class="num">${escHtml(l.quantidade || '--')}</td>
                            <td class="num">${l.preco ? formatMoney(l.preco) : '--'}</td>
                            <td class="num" style="font-weight:700; ${cls}">${formatSignedMoney(l.valor_caixa)}</td>
                            <td class="num">${formatMoney(l.caixa_depois)}</td>
                            <td class="num"><button class="ifr-filter-btn" style="padding:3px 8px; font-size:11px;" data-date="${safeData}" onclick="IfrModule.inspectDay(this.dataset.date, false)">🔍</button></td>
                        </tr>
                    `;
                }).join('');
            }

            async function inspectDay(targetDate, scrollToInspector = true) {
                const box = document.getElementById('ifrDayInspector');
                if (!box || !targetDate) return;

                let fech = (ifrData.ultimo_fechamento && ifrData.ultimo_fechamento.data === targetDate) ? ifrData.ultimo_fechamento : null;
                if (!fech && firestoreDb) {
                    try {
                        const doc = await firestoreDb.collection('fechamentos_ifr').doc(targetDate).get();
                        if (doc.exists) fech = doc.data();
                    } catch (e) {}
                }

                const resumo = getSeries().find(p => p.d === targetDate);
                if (!fech && !resumo) return;

                if (fech) {
                    const dn = fech.delta_nav || {};
                    box.innerHTML = `
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:6px;">
                            <strong>🔍 Inspeção Contábil — ${fmtDateBr(fech.data)} (${fech.conciliado ? '✅ Conciliado' : '❌ Divergência'})</strong>
                            <button class="ifr-filter-btn" style="padding:2px 8px; font-size:11px;" onclick="document.getElementById('ifrDayInspector').style.display='none'">Fechar ✕</button>
                        </div>
                        <div style="font-family:'JetBrains Mono', monospace; font-size:12px;">
                            NAV ${formatMoney(fech.patrimonio.nav)} = Caixa ${formatMoney(fech.caixa.saldo)} + Ações ${formatMoney(fech.investido.valor_mercado)} | Resíduo: ${formatMoney(fech.residuo_contabil || 0)}<br>
                            Δ Dia: ${formatSignedMoney(dn.total)} (MtM: ${formatSignedMoney(dn.por_resultado_posicoes)} · Realiz: ${formatSignedMoney(dn.por_realizado)} · Prov: ${formatSignedMoney(dn.por_proventos)} · Aportes: ${formatSignedMoney(dn.por_aportes_retiradas)})<br>
                            Cota: ${(fech.rentabilidade.cota || 1).toFixed(6)} (${formatPct(fech.rentabilidade.rent_acum)}) · IBOV: ${fech.rentabilidade.ibov} (${formatPct(fech.rentabilidade.ibov_acum)}) · Hash: ${(fech.hash || '').slice(0, 16)}…
                        </div>
                    `;
                } else {
                    box.innerHTML = `
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                            <strong>🔍 Pregão ${fmtDateBr(resumo.d)} (${resumo.ok !== false ? '✅ Conciliado' : '❌ Divergência'})</strong>
                            <button class="ifr-filter-btn" style="padding:2px 8px; font-size:11px;" onclick="document.getElementById('ifrDayInspector').style.display='none'">Fechar ✕</button>
                        </div>
                        <div style="font-family:'JetBrains Mono', monospace; font-size:12px; margin-top:4px;">
                            NAV ${formatMoney(resumo.nav)} = Caixa ${formatMoney(resumo.caixa)} + Ações ${formatMoney(resumo.vm)} | Resultado Dia: ${formatSignedMoney(resumo.res_dia)} | Cota: ${formatPct(resumo.r_acum)} vs IBOV: ${formatPct(resumo.ibov_acum)}
                        </div>
                    `;
                }
                box.style.display = 'block';
                if (scrollToInspector) {
                    box.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            }

            function exportAuditCsv() {
                const list = getSortedLedgerWithBalance();
                if (!list.length) return;
                const header = ['seq', 'data', 'tipo', 'ticker', 'trade_id', 'quantidade', 'preco', 'valor_caixa', 'caixa_antes', 'caixa_depois', 'descricao'];
                const lines = [header.join(';')];
                list.forEach(l => {
                    lines.push(header.map(k => {
                        let s = String(l[k] ?? '');
                        if (/^[=+\-@\\t\\r]/.test(s)) s = "'" + s;
                        return `"${s.replace(/"/g, '""')}"`;
                    }).join(';'));
                });
                const blob = new Blob([String.fromCharCode(0xFEFF) + lines.join('\\n')], { type: 'text/csv;charset=utf-8;' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `auditoria_ifr_${new Date().toISOString().slice(0, 10)}.csv`;
                a.click();
                URL.revokeObjectURL(url);
            }

            return {
                init: function () {
                    initData();
                    initFirebaseClient();
                },
                onThemeChange: function () {
                    renderChart();
                    renderTimeline();
                    renderTrades();
                    renderAccountingDetails();
                    renderLedger();
                },
                onOpen: function () {
                    initData();
                    renderKPIs();
                    renderChart();
                    renderTimeline();
                    renderTrades();
                    renderAccountingDetails();
                    renderLedger();
                },
                onResize: function () {
                    syncLegendButtons();
                    if (chartInstance) chartInstance.resize();
                },
                setChartMode: function (mode, btnEl) {
                    chartMode = mode || 'nav';
                    const bNav = document.getElementById('btnIfrChartNav');
                    const bTwr = document.getElementById('btnIfrChartTwr');
                    if (bNav) bNav.classList.toggle('active', chartMode === 'nav');
                    if (bTwr) bTwr.classList.toggle('active', chartMode === 'twr');
                    renderChart();
                },
                toggleEventType: function (type, btnEl) {
                    if (!(type in visibleEventTypes)) return;
                    visibleEventTypes[type] = !visibleEventTypes[type];
                    if (btnEl) btnEl.classList.toggle('inactive', !visibleEventTypes[type]);
                    renderChart();
                    renderTimeline();
                },
                setFilter: function (filter, btnEl) {
                    currentFilter = filter;
                    document.querySelectorAll('.ifr-filter-btn').forEach(b => b.classList.remove('active'));
                    if (btnEl) btnEl.classList.add('active');
                    renderTrades();
                },
                setViewMode: function (mode, btnEl) {
                    currentViewMode = mode;
                    document.querySelectorAll('.ifr-view-btn').forEach(b => b.classList.remove('active'));
                    if (btnEl) btnEl.classList.add('active');
                    renderTrades();
                },
                onSearch: function (val) {
                    searchQuery = val || '';
                    renderTrades();
                },
                scrollToTrade: scrollToTrade,
                scrollToChartDate: scrollToChartDate,
                onTradeCardClick: onTradeCardClick,
                onTimelinePillClick: onTimelinePillClick,
                renderTimeline: renderTimeline,
                renderLedger: renderLedger,
                inspectDay: inspectDay,
                exportAuditCsv: exportAuditCsv
            };
        })();

        /* =====================================================================
           MÓDULO: TutorialModule (Academia Valor das Ações & Guia Interativo)
           ===================================================================== */
        const TutorialModule = (function () {
            'use strict';

            const STORAGE_KEY = 'valor_acoes_tutorial_v1';
            const ANALYTICS_KEY = 'valor_acoes_tutorial_analytics_v1';

            let state = {
                completedModules: [],
                inProgressModule: null,
                lastModuleId: 1,
                lastStepIdx: 0,
                tutorialStarted: false,
                premiumInterested: false
            };

            let tourActive = false;
            let activeModuleId = 1;
            let activeStepIdx = 0;
            let currentTargetEl = null;
            let renderTimer = null;
            let valuationTrackedThisView = false;

            function loadState() {
                try {
                    const raw = localStorage.getItem(STORAGE_KEY);
                    if (raw) {
                        const parsed = JSON.parse(raw);
                        if (parsed && typeof parsed === 'object') {
                            state.completedModules = Array.isArray(parsed.completedModules) ? parsed.completedModules : [];
                            state.inProgressModule = parsed.inProgressModule || null;
                            state.lastModuleId = parsed.lastModuleId || 1;
                            state.lastStepIdx = Number.isInteger(parsed.lastStepIdx) ? parsed.lastStepIdx : 0;
                            state.tutorialStarted = !!parsed.tutorialStarted;
                            state.premiumInterested = !!parsed.premiumInterested;
                        }
                    }
                } catch (e) {}
            }

            function saveState() {
                try {
                    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
                } catch (e) {}
            }

            function track(eventName, payload) {
                const info = payload || {};
                try {
                    const existing = JSON.parse(localStorage.getItem(ANALYTICS_KEY) || '[]');
                    existing.push({ event: eventName, payload: info, ts: new Date().toISOString() });
                    if (existing.length > 50) existing.splice(0, existing.length - 50);
                    localStorage.setItem(ANALYTICS_KEY, JSON.stringify(existing));
                } catch (e) {}
                try {
                    if (typeof window.gtag === 'function') window.gtag('event', eventName, info);
                    if (typeof window.va === 'function') window.va('event', Object.assign({ name: eventName }, info));
                    if (Array.isArray(window.dataLayer)) window.dataLayer.push(Object.assign({ event: eventName }, info));
                    window.dispatchEvent(new CustomEvent('valoracoes:analytics', { detail: { event: eventName, payload: info } }));
                } catch (e) {}
            }

            function fmtBrMoney(v) {
                if (v === null || v === undefined || isNaN(v)) return 'N/D';
                return 'R$ ' + Number(v).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
            }

            function fmtBrPct(v, signed) {
                if (v === null || v === undefined || isNaN(v)) return 'N/D';
                const n = Number(v);
                const s = signed && n > 0 ? '+' : '';
                return s + n.toFixed(2).replace('.', ',') + '%';
            }

            function getLiveMetrics(ticker, years) {
                const tk = ticker && DATA[ticker] ? ticker : (DATA['ABEV3'] ? 'ABEV3' : (DATA['ITUB4'] ? 'ITUB4' : null));
                if (!tk || !DATA[tk]) return null;
                const d = DATA[tk];
                const dates = d.dates || [];
                const prices = d.prices || [];
                const pls = d.pl || [];
                const roes = d.roe || [];
                const dys = d.dy || [];
                const n = dates.length;
                if (!n) return null;

                let startIdx = 0;
                const yr = years || 2;
                const lastDt = new Date(dates[n - 1]);
                const cutoffDt = new Date(lastDt);
                cutoffDt.setFullYear(cutoffDt.getFullYear() - yr);
                const cutoffStr = cutoffDt.toISOString().split('T')[0];
                for (let i = 0; i < n; i++) {
                    if (dates[i] >= cutoffStr) {
                        startIdx = i;
                        break;
                    }
                }

                const validPL = [];
                for (let i = startIdx; i < n; i++) {
                    const val = pls[i];
                    if (val !== null && !isNaN(val) && val > 0) validPL.push(val);
                }
                const meanPL = validPL.length ? (validPL.reduce((a, b) => a + b, 0) / validPL.length) : null;
                const curPrice = prices[n - 1];
                const curPL = pls[n - 1];
                const curROE = roes[n - 1];
                const curDY = dys.length ? dys[n - 1] : null;
                const lpa = (curPrice && curPL && curPL > 0) ? (curPrice / curPL) : null;
                const entryPL = meanPL ? meanPL * 0.75 : null;
                const exitPL = meanPL ? meanPL * 1.25 : null;
                const entryPrice = (lpa && entryPL) ? lpa * entryPL : null;
                const exitPrice = (lpa && exitPL) ? lpa * exitPL : null;

                return {
                    ticker: tk,
                    date: dates[n - 1],
                    curPrice,
                    curPL,
                    meanPL,
                    curROE,
                    curDY,
                    lpa,
                    entryPL,
                    exitPL,
                    entryPrice,
                    exitPrice
                };
            }

            function getIfrLiveSummary() {
                const src = (typeof IFR_CACHE_DATA !== 'undefined' && IFR_CACHE_DATA) ? IFR_CACHE_DATA : {};
                const cfg = src.config || {};
                const ult = src.ultimo_fechamento || null;
                const serie = Array.isArray(src.fechamentos_resumo) && src.fechamentos_resumo.length
                    ? src.fechamentos_resumo
                    : (Array.isArray(src.evolucao) ? src.evolucao : []);
                const lastPt = serie.length ? serie[serie.length - 1] : null;

                const nav = ult && ult.patrimonio ? ult.patrimonio.nav : (lastPt ? (lastPt.nav || lastPt.patrimonio_total) : (cfg.patrimonio_total || null));
                const rent = ult && ult.rentabilidade ? ult.rentabilidade.rent_acum : (lastPt ? (lastPt.r_acum !== undefined ? lastPt.r_acum : lastPt.variacao_pct_total) : null);
                const gains = cfg.total_gains !== undefined ? cfg.total_gains : 0;
                const stops = cfg.total_stops !== undefined ? cfg.total_stops : 0;
                const total = cfg.total_trades_finalizados !== undefined ? cfg.total_trades_finalizados : (gains + stops);
                return { nav, rent, gains, stops, total };
            }

            const MODULES = [
                {
                    id: 1,
                    title: '1. Encontrando oportunidades no mercado',
                    screenLabel: 'Heatmap de Mercado (P/L)',
                    mentorTag: 'Triagem Setorial',
                    summary: 'Organização por setor econômico, identificação do ticker, filtros de P/L, comparação de períodos e seleção para análise.',
                    quote: 'Visualize o mercado de forma organizada e encontre empresas que merecem uma investigação mais profunda.',
                    steps: [
                        {
                            tab: 'heatmap',
                            selector: '#heatmapContainer',
                            title: 'Organização por Setor Econômico',
                            desc: 'No Heatmap, todas as ações da B3 aparecem agrupadas por setor econômico. Comparar empresas do mesmo setor evita distorções entre bancos, elétricas e varejo.',
                            rule: 'Mensagem principal: Visualize o mercado de forma organizada e encontre empresas que merecem investigação mais profunda.',
                            mentorNote: '💡 Dica prática: comece pelos setores que você compreende melhor e observe quais blocos exibem desconto frente à média histórica.'
                        },
                        {
                            tab: 'heatmap',
                            selector: '#heatmapLegendBar',
                            title: 'Interpretação e Filtros por Faixa de P/L',
                            desc: 'As cores representam faixas de Preço/Lucro (0 a 8x, 8 a 15x, 15 a 25x, etc.). Clique em qualquer item da legenda para filtrar instantaneamente empresas negociadas a múltiplos menores.',
                            rule: 'Foco educacional: múltiplos menores indicam preço mais baixo relativo ao lucro atual, mas exigem verificação de qualidade.',
                            mentorNote: '💡 Benjamin Graham: múltiplos baixos são o ponto de partida da triagem quantitativa, nunca o critério único.'
                        },
                        {
                            tab: 'heatmap',
                            selector: '#heatmapPeriodSelector',
                            title: 'Comparação entre Períodos Históricos',
                            desc: 'Alternar entre 1, 2, 5 e 10 anos recalcula o P/L médio de referência e o desconto/prêmio percentual (▼ desconto ou ▲ prêmio) exibido em cada bloco.',
                            rule: 'Base da metodologia: utilize 2 Anos (24 meses) para medir o comportamento recente de valuation de cada empresa.',
                            mentorNote: '💡 Se uma ação está com desconto relevante em 2 Anos, ela merece ir para a análise detalhada.'
                        },
                        {
                            tab: 'heatmap',
                            selector: '[data-heatmap-ticker="ABEV3"], .heatmap-stock-tile',
                            title: 'Identificando o Ticker e Abrindo Detalhes',
                            desc: 'Cada cartão exibe o ticker, a cotação atual, o P/L (TTM) e, logo ao lado, o desconto ou prêmio percentual (▼ -%) em relação à média do período selecionado. Na triagem, busque ações com P/L baixo combinado a um percentual negativo — quanto mais negativo, maior o desconto frente ao próprio histórico (especialmente a partir de -25%). Clicar em qualquer ação abre sua Visão Detalhada.',
                            rule: 'O que buscar no card: P/L baixo + percentual negativo (▼) vs. a média do período selecionado — quanto mais negativo, maior o desconto histórico.',
                            mentorNote: '💡 Estudo de caso: a ABEV3 será usada como referência didática nos próximos módulos — você também pode testar qualquer ação real.'
                        }
                    ]
                },
                {
                    id: 2,
                    title: '2. Entendendo o Preço/Lucro',
                    screenLabel: 'Visão Detalhada do Ativo',
                    mentorTag: 'Benjamin Graham & John Neff',
                    summary: 'Significado do P/L, relação entre preço e lucro por ação, média histórica de 24 meses e identificação de desconto/prêmio.',
                    quote: 'Descubra quanto o mercado está pagando atualmente pelos lucros da empresa em comparação com seu próprio histórico.',
                    steps: [
                        {
                            tab: 'detail',
                            needsStock: true,
                            preferredPeriod: 2,
                            selector: '#kpiCardPL',
                            title: 'O que é Preço/Lucro (P/L) e Leitura Atual',
                            desc: 'O P/L divide o preço da ação pelo Lucro por Ação (LPA) dos últimos 12 meses. Ele indica quantos anos de lucro atual equivalem ao preço pago hoje — e aqui já é comparado à média histórica.',
                            rule: 'Mensagem principal: Descubra quanto o mercado paga hoje pelos lucros em comparação com o próprio histórico.',
                            mentorNote: '💡 Exemplo de captura (ABEV3): Preço R$ 15,79 com LPA ~R$ 1,01 resulta em P/L de 15,57x (acima da média de 14,24x).',
                            liveDataFn: function (tk) {
                                const m = getLiveMetrics(tk, 2);
                                if (!m || !m.curPL) return null;
                                return 'Dados reais (' + m.ticker + '): P/L Atual ' + m.curPL.toFixed(2) + 'x | Média 24m ' + (m.meanPL ? m.meanPL.toFixed(2) + 'x' : 'N/D');
                            }
                        },
                        {
                            tab: 'detail',
                            needsStock: true,
                            preferredPeriod: 2,
                            selector: '#detailPeriodSelector',
                            title: 'Comparação com o Histórico de 24 Meses',
                            desc: 'Selecionamos a janela de 2 Anos (24 meses) para medir o múltiplo médio recente da empresa, evitando distorções de ciclos muito antigos ou anomalias pontuais.',
                            rule: 'Parâmetro temporal padrão: janela de 24 meses (2 Anos).',
                            mentorNote: '💡 Você também pode ajustar o slider temporal abaixo do gráfico de preço para inspecionar intervalos específicos.'
                        },
                        {
                            tab: 'detail',
                            needsStock: true,
                            preferredPeriod: 2,
                            selector: '#boxChartPL',
                            title: 'Identificando Desconto e Prêmio no Gráfico de P/L',
                            desc: 'Compare a linha verde do P/L diário com a linha média tracejada. Quando o P/L atual cai 25% ou mais abaixo da média de 24 meses, identifica-se uma potencial zona de desconto; acima da média, há prêmio.',
                            rule: 'Regra da metodologia: P/L atual <= P/L médio de 24 meses × 0,75',
                            mentorNote: '💡 John Neff (Fundo Windsor): comprava empresas sólidas quando o P/L comprimia abaixo da sua média histórica.',
                            liveDataFn: function (tk) {
                                const m = getLiveMetrics(tk, 2);
                                if (!m || !m.meanPL) return null;
                                const status = m.curPL && m.curPL <= m.entryPL ? 'DENTRO DA ZONA DE DESCONTO' : 'ACIMA DA ZONA DE ENTRADA';
                                return m.ticker + ' (24m): P/L Entrada (0,75x) = ' + m.entryPL.toFixed(2) + 'x | Atual = ' + (m.curPL ? m.curPL.toFixed(2) + 'x' : 'N/D') + ' (' + status + ')';
                            }
                        }
                    ]
                },
                {
                    id: 3,
                    title: '3. Identificando empresas rentáveis',
                    screenLabel: 'ROE Histórico (TTM %)',
                    mentorTag: 'Warren Buffett & Munger',
                    summary: 'Conceito e interpretação do ROE, evolução histórica, critério mínimo de 15% e relação com dívida e patrimônio líquido.',
                    quote: 'Não procure somente empresas baratas. Procure empresas que também demonstrem capacidade de gerar retorno sobre o capital dos acionistas.',
                    steps: [
                        {
                            tab: 'detail',
                            needsStock: true,
                            preferredPeriod: 2,
                            selector: '#kpiCardROE',
                            title: 'Conceito e Interpretação do ROE Atual',
                            desc: 'O ROE (Return on Equity) mede quanto lucro líquido a empresa gera para cada real de patrimônio líquido dos acionistas. Ele separa empresas boas e descontadas de armadilhas baratas ("value traps").',
                            rule: 'Critério de qualidade da metodologia: ROE > 15%',
                            mentorNote: '💡 Warren Buffett: priorizar negócios com retorno elevado e consistente sobre o capital próprio.',
                            liveDataFn: function (tk) {
                                const m = getLiveMetrics(tk, 2);
                                if (!m || m.curROE === null || m.curROE === undefined) return null;
                                return 'ROE real (' + m.ticker + '): ' + m.curROE.toFixed(1) + '% (' + (m.curROE > 15 ? '✅ Atende > 15%' : '❌ Abaixo de 15%') + ')';
                            }
                        },
                        {
                            tab: 'detail',
                            needsStock: true,
                            preferredPeriod: 2,
                            selector: '#boxChartROE',
                            title: 'Evolução Histórica, Dívida e Patrimônio Líquido',
                            desc: 'Avalie se o ROE permanece acima de 15% de forma recorrente. Atenção: um ROE artificialmente alto pode ocorrer quando o patrimônio líquido encolhe por prejuízos passados ou excesso de dívida — analise sempre a saúde financeira junto.',
                            rule: 'Estudo ABEV3 (captura): ROE de 18% atende ao filtro de rentabilidade (> 15%), mas exige preço descontado no P/L.',
                            mentorNote: '💡 Mensagem principal: Nunca olhe apenas para o P/L baixo sem confirmar que a empresa é rentável e sustentável.'
                        }
                    ]
                },
                {
                    id: 4,
                    title: '4. Descobrindo possíveis preços de entrada',
                    screenLabel: 'Precificação Justa & Zonas de Compra',
                    mentorTag: 'Margem de Segurança',
                    summary: 'Lucro por ação (LPA), P/L médio, descontos de 25% e 50%, preços estimados e diferença para valor intrínseco.',
                    quote: 'Converta múltiplos históricos em faixas objetivas de preço usando o Lucro por Ação atual — sempre com transparência sobre suas premissas.',
                    steps: [
                        {
                            tab: 'detail',
                            needsStock: true,
                            preferredPeriod: 2,
                            selector: '#badgeLPA',
                            title: 'O Papel do Lucro por Ação (LPA)',
                            desc: 'A tabela de precificação multiplica o Lucro por Ação (LPA TTM) pelos múltiplos históricos da própria empresa (Preço Estimado = LPA × Múltiplo P/L).',
                            rule: 'Atenção: os preços estimados dependem diretamente do LPA utilizado e NÃO representam garantias ou previsões.',
                            mentorNote: '💡 Se os lucros da empresa caírem nos próximos trimestres, os preços estimados também recuam proporcionalmente.',
                            liveDataFn: function (tk) {
                                const m = getLiveMetrics(tk, 2);
                                if (!m || !m.lpa) return null;
                                return m.ticker + ' ao vivo: Preço ' + fmtBrMoney(m.curPrice) + ' | LPA TTM ~' + fmtBrMoney(m.lpa);
                            }
                        },
                        {
                            tab: 'detail',
                            needsStock: true,
                            preferredPeriod: 2,
                            selector: '#boxValuationGeneral',
                            title: 'Zonas de Desconto (-25% e -50%) vs. Valor Intrínseco',
                            desc: 'Veja as linhas de P/L Médio, Desconto de 25% (entrada) e Desconto de 50% (desconto profundo). Lembre-se: valuation histórico compara o preço ao histórico de múltiplos da empresa, enquanto valor intrínseco estima fluxos de caixa futuros.',
                            rule: 'Exemplo ABEV3 (captura): LPA ~R$ 1,01 × 10,68x (-25%) = R$ 10,84 de entrada estimada (vs. preço ref. R$ 15,79).',
                            mentorNote: '💡 Benjamin Graham: quanto maior a margem de segurança exigida, menor o risco de pagar caro por projeções otimistas.',
                            liveDataFn: function (tk) {
                                const m = getLiveMetrics(tk, 2);
                                if (!m || !m.entryPrice) return null;
                                return m.ticker + ' (Base 24m): P/L Entrada ' + m.entryPL.toFixed(2) + 'x → Estimado ' + fmtBrMoney(m.entryPrice);
                            }
                        }
                    ]
                },
                {
                    id: 5,
                    title: '5. Analisando dividendos e eventos',
                    screenLabel: 'Dividend Yield + Splits & Eventos',
                    mentorTag: 'Ajustes Históricos B3',
                    summary: 'Dividend Yield, histórico de dividendos, proventos, desdobramentos (splits), grupamentos (inplits) e cuidados históricos.',
                    quote: 'Proventos compõem o retorno total, e eventos societários explicam saltos aparentes em séries não ajustadas.',
                    steps: [
                        {
                            tab: 'detail',
                            needsStock: true,
                            preferredPeriod: 2,
                            selector: '#kpiCardDY',
                            title: 'Dividend Yield (TTM) e Proventos',
                            desc: 'O Dividend Yield (DY) mostra quanto a empresa distribuiu em dividendos e JCP nos últimos 12 meses em proporção ao preço atual da ação.',
                            rule: 'Dica: quando o preço cai com lucros estáveis, o DY tende a subir — reforçando a atratividade da margem de segurança.',
                            mentorNote: '💡 John Neff somava o Dividend Yield à taxa de crescimento dos lucros para avaliar o retorno total potencial.',
                            liveDataFn: function (tk) {
                                const m = getLiveMetrics(tk, 2);
                                if (!m || m.curDY === null || m.curDY === undefined) return null;
                                return 'Dividend Yield atual (' + m.ticker + '): ' + m.curDY.toFixed(2) + '%';
                            }
                        },
                        {
                            tab: 'detail',
                            needsStock: true,
                            preferredPeriod: 2,
                            selector: '#boxChartDY',
                            title: 'Histórico de Dividendos e Proventos da B3',
                            desc: 'Acompanhe o comportamento do DY no gráfico histórico. Logo abaixo, na gaveta "Histórico de Proventos, Splits & Grupamentos", você confere cada pagamento oficial da B3 (Data-Com e valor).',
                            rule: 'Cuidado: dividendos extraordinários pontuais podem inflar o DY de 12M temporariamente — observe sempre a média.',
                            mentorNote: '💡 Verifique consistência de pagamentos antes de assumir que um DY elevado se repetirá todos os anos.'
                        },
                        {
                            tab: 'events',
                            selector: '#eventsLegendBar',
                            title: 'Desdobramentos (Splits), Grupamentos (Inplits) e Comparações',
                            desc: 'Um Split (desdobramento) multiplica a quantidade de ações e divide preço e LPA; um Inplit (grupamento) consolida ações e multiplica preço e LPA. Comparações históricas só são válidas com ajuste retroativo oficial.',
                            rule: 'Cuidado histórico: nunca compare preços ou LPA antigos sem verificar se houve Split, Inplit ou Bonificação no período.',
                            mentorNote: '💡 Nesta aba você audita todos os eventos societários oficiais da B3 que o sistema já ajusta nas séries históricas.'
                        }
                    ]
                },
                {
                    id: 6,
                    title: '6. Transformando dados em uma estratégia',
                    screenLabel: 'Estratégia Completa + Simulador /ifr',
                    mentorTag: 'Joel Greenblatt + Simulador /ifr',
                    summary: 'Combinação P/L + ROE, entrada e saída (1,25x média), riscos, diversificação e prática ao vivo no fundo simulado /ifr.',
                    quote: 'Disciplina de entrada, critério claro de saída, diversificação e reavaliação constante transformam indicadores em método.',
                    steps: [
                        {
                            tab: 'detail',
                            needsStock: true,
                            preferredPeriod: 2,
                            selector: '#boxValuationGeneral',
                            title: 'Critérios Completos de Entrada, Saída e Riscos',
                            desc: 'Entrada: ROE > 15% + P/L <= Média 24m × 0,75. Saída: quando a ação retorna a prêmio elevado (P/L >= Média 24m × 1,25 — na captura da ABEV3: 17,80x ≈ R$ 17,98). Diversifique entre setores e reavalie sempre que os lucros ou fundamentos mudarem.',
                            rule: 'Regra de saída: P/L de saída >= P/L médio de 24 meses × 1,25 | Reavaliar se fundamentos piorarem.',
                            mentorNote: '💡 Joel Greenblatt (Fórmula Mágica): combinar rentabilidade alta + múltiplo baixo de forma disciplinada evita decisões emocionais.'
                        },
                        {
                            tab: 'ifr',
                            selector: '#ifrConciliacaoBar',
                            title: 'Laboratório Vivo: O Simulador de Fundo (/ifr)',
                            desc: 'A aba Entradas > IFR (/ifr) simula diariamente um fundo sistemático real (R$ 50.000 iniciais + aportes de R$ 500/mês) que utiliza exatamente o filtro fundamentalista de P/L abaixo da média de 2 anos combinado ao timing técnico IFR(21) < 30.',
                            rule: 'Contabilidade auditada: NAV = Caixa + Valor de Mercado das Ações validado a cada pregão.',
                            mentorNote: '💡 Veja na prática como regras sistemáticas eliminam achismos na execução diária de carteira.',
                            liveDataFn: function () {
                                const ifr = getIfrLiveSummary();
                                if (!ifr.nav) return null;
                                return 'Fundo /ifr ao vivo: NAV ' + fmtBrMoney(ifr.nav) + ' | Cota ' + fmtBrPct(ifr.rent, true) + ' | Gains: ' + ifr.gains;
                            }
                        },
                        {
                            tab: 'ifr',
                            selector: '#ifrKpiGrid',
                            title: 'Gestão de Caixa, Diversificação e Riscos na Prática',
                            desc: 'Observe como o simulador controla caixa livre (D+0), capital alocado por posição, resultado líquido e taxa de acerto (Gains vs. Stops). Nenhuma metodologia dispensa controle de risco, diversificação e reserva de liquidez.',
                            rule: 'Risco da metodologia: lucros passados podem cair ("value trap"); acompanhe balanços trimestrais na CVM.',
                            mentorNote: '💡 Acompanhar resultados reais evita manter capital preso em empresas cujo fundamento se deteriorou.'
                        },
                        {
                            tab: 'ifr',
                            selector: '#ifrChartCard',
                            title: 'Acompanhamento de Resultados e Próximos Passos',
                            desc: 'Na curva patrimonial você acompanha cada compra, dividendo recebido, aporte e saída no lucro. Parabéns por concluir os 6 módulos! Visite a aba APRENDA A INVESTIR para revisar seu progresso ou conhecer os futuros recursos Premium.',
                            rule: 'Tutorial concluído: agora você domina o fluxo completo do Heatmap à Estratégia + Simulador /ifr.',
                            mentorNote: '💡 Na página inicial do tutorial você pode registrar interesse nos alertas, rankings automáticos e backtests do plano Premium.'
                        }
                    ]
                }
            ];

            function syncProgressBadges() {
                const doneCount = state.completedModules.length;
                const total = MODULES.length;
                const pct = Math.round((doneCount / total) * 100);

                const navBadge = document.getElementById('badgeLearnProgress');
                if (navBadge) navBadge.textContent = doneCount + '/' + total;

                const countEl = document.getElementById('learnProgressCount');
                if (countEl) countEl.textContent = doneCount + ' de ' + total + ' módulos (' + pct + '%)';

                const fillEl = document.getElementById('learnProgressBarFill');
                if (fillEl) fillEl.style.width = pct + '%';

                const hintEl = document.getElementById('learnProgressHint');
                if (hintEl) {
                    if (doneCount === total) {
                        hintEl.textContent = 'Parabéns! Você concluiu todos os 6 módulos da metodologia.';
                    } else if (state.inProgressModule) {
                        hintEl.textContent = 'Aula em andamento: Módulo ' + state.inProgressModule + '. Retome de onde parou.';
                    } else if (doneCount > 0) {
                        hintEl.textContent = 'Ótimo ritmo! Continue para o próximo módulo disponível.';
                    } else {
                        hintEl.textContent = 'Comece pelo Módulo 1 ou escolha qualquer aula abaixo.';
                    }
                }

                const btnContinue = document.getElementById('btnLearnContinue');
                if (btnContinue) {
                    if (doneCount === total) {
                        btnContinue.textContent = '↺ Revisar Curso Completo';
                    } else if (state.inProgressModule) {
                        btnContinue.textContent = '▶ Retomar Módulo ' + state.inProgressModule;
                    } else {
                        const nextMod = MODULES.find(m => !state.completedModules.includes(m.id)) || MODULES[0];
                        btnContinue.textContent = (doneCount === 0 && !state.tutorialStarted) ? '▶ Iniciar Curso' : ('▶ Continuar Módulo ' + nextMod.id);
                    }
                }

                const btnPrem = document.getElementById('btnLearnPremiumInterest');
                if (btnPrem) {
                    if (state.premiumInterested) {
                        btnPrem.textContent = '✓ Interesse Registrado!';
                        btnPrem.classList.add('registered');
                    } else {
                        btnPrem.textContent = '✨ Tenho Interesse no Premium';
                        btnPrem.classList.remove('registered');
                    }
                }
            }

            function renderLearnHome() {
                syncProgressBadges();

                const grid = document.getElementById('learnModulesGrid');
                if (grid) {
                    grid.innerHTML = MODULES.map(mod => {
                        const isDone = state.completedModules.includes(mod.id);
                        const isProg = !isDone && state.inProgressModule === mod.id;
                        const statusClass = isDone ? 'done' : (isProg ? 'progress' : '');
                        const statusText = isDone ? 'Concluído ✓' : (isProg ? 'Em andamento ⏳' : 'Não iniciado');
                        const btnLabel = isDone ? 'Revisar Aula' : (isProg ? 'Retomar ▶' : 'Iniciar Aula ▶');

                        return '<div class="learn-mod-card ' + statusClass + '">' +
                            '<div>' +
                                '<div class="learn-mod-top">' +
                                    '<span class="learn-mod-screen">' + escHtml(mod.screenLabel) + '</span>' +
                                    '<span class="learn-status-pill ' + statusClass + '">' + statusText + '</span>' +
                                '</div>' +
                                '<h4 class="learn-mod-title">' + escHtml(mod.title) + '</h4>' +
                                '<p class="learn-mod-summary">' + escHtml(mod.summary) + '</p>' +
                                '<div class="learn-mod-quote">“' + escHtml(mod.quote) + '”</div>' +
                            '</div>' +
                            '<div class="learn-mod-footer">' +
                                '<span>🎓 ' + escHtml(mod.mentorTag) + ' · ' + mod.steps.length + ' passos</span>' +
                                '<button type="button" class="learn-btn-primary" style="padding: 6px 12px; font-size: 12px;" onclick="TutorialModule.startModule(' + mod.id + ')">' + btnLabel + '</button>' +
                            '</div>' +
                        '</div>';
                    }).join('');
                }

                // Preencher dados reais ao vivo da ABEV3 na comparação do estudo de caso
                const liveStrip = document.getElementById('learnCaseLiveAbcv3');
                if (liveStrip) {
                    const abev = getLiveMetrics('ABEV3', 2);
                    if (abev && abev.curPrice && abev.curPL) {
                        const roeOk = abev.curROE !== null && abev.curROE > 15;
                        const plOk = abev.entryPL !== null && abev.curPL <= abev.entryPL;
                        liveStrip.innerHTML =
                            '<strong>📡 Dados Atuais no Sistema (ABEV3 · 24 meses em ' + escHtml(abev.date) + '):</strong> ' +
                            'Preço <strong>' + fmtBrMoney(abev.curPrice) + '</strong> · ' +
                            'P/L <strong>' + abev.curPL.toFixed(2) + 'x</strong> · ' +
                            'Média 24m <strong>' + (abev.meanPL ? abev.meanPL.toFixed(2) + 'x' : 'N/D') + '</strong> · ' +
                            'ROE <strong>' + (abev.curROE !== null ? abev.curROE.toFixed(1) + '%' : 'N/D') + '</strong> · ' +
                            'Entrada (-25%): <strong>' + (abev.entryPrice ? fmtBrMoney(abev.entryPrice) : 'N/D') + '</strong> ' +
                            '(' + (roeOk ? '✅ ROE > 15%' : '⚠️ ROE <= 15%') + ' · ' + (plOk ? '✅ No desconto' : '⏳ Acima da entrada') + ')';
                        liveStrip.style.display = 'block';
                    } else {
                        liveStrip.style.display = 'none';
                    }
                }

                // Preencher dados reais do Simulador /ifr
                const ifr = getIfrLiveSummary();
                const ifrNavEl = document.getElementById('learnIfrNav');
                const ifrRentEl = document.getElementById('learnIfrRent');
                const ifrTrEl = document.getElementById('learnIfrTrades');
                if (ifrNavEl) ifrNavEl.textContent = ifr.nav ? fmtBrMoney(ifr.nav) : 'R$ 50.000,00+';
                if (ifrRentEl) {
                    ifrRentEl.textContent = (ifr.rent !== null && ifr.rent !== undefined) ? fmtBrPct(ifr.rent, true) : '--%';
                    ifrRentEl.style.color = (ifr.rent || 0) >= 0 ? 'var(--accent-green)' : 'var(--accent-red)';
                }
                if (ifrTrEl) ifrTrEl.textContent = ifr.total ? (ifr.total + ' (' + ifr.gains + ' Gains)') : '--';
            }

            function ensureContextForStep(mod, step) {
                const targetTab = step.tab || 'detail';
                if (currentAppTab !== targetTab) {
                    switchAppTab(targetTab);
                }
                if (step.needsStock) {
                    if (['IBOV', 'IFNC', 'SEGUROS'].includes(currentTicker)) {
                        const fallbackTk = DATA['ABEV3'] ? 'ABEV3' : (DATA['ITUB4'] ? 'ITUB4' : Object.keys(DATA)[0]);
                        if (fallbackTk && typeof changeTicker === 'function') {
                            changeTicker(fallbackTk);
                        }
                    }
                }
                if (step.preferredPeriod && typeof currentYears !== 'undefined' && currentYears !== step.preferredPeriod) {
                    if (typeof setPeriod === 'function') {
                        setPeriod(step.preferredPeriod, null);
                    }
                }
                if (targetTab === 'heatmap' && step.selector && step.selector.includes('data-heatmap-ticker')) {
                    const exists = document.querySelector(step.selector);
                    if (!exists && typeof filterHeatmapSector === 'function') {
                        heatmapSelectedSector = 'ALL';
                        heatmapSearchQuery = '';
                        heatmapSelectedPL = 'ALL';
                        const secSel = document.getElementById('heatmapSectorFilter');
                        const inp = document.getElementById('heatmapFilterInput');
                        if (secSel) secSel.value = 'ALL';
                        if (inp) inp.value = '';
                        renderHeatmap();
                    }
                }
            }

            function updateSpotlightGeometry() {
                if (!tourActive) return;
                const pop = document.getElementById('tutorialPopover');
                const ring = document.getElementById('tutorialSpotlightRing');
                const backdrop = document.getElementById('tutorialBackdrop');
                const fbNote = document.getElementById('tutFallbackNote');
                if (!pop || !ring || !backdrop) return;

                const isMobile = window.innerWidth <= 768;
                let rect = null;
                if (currentTargetEl && document.body.contains(currentTargetEl)) {
                    const r = currentTargetEl.getBoundingClientRect();
                    if (r.width > 0 && r.height > 0) {
                        rect = r;
                    }
                }

                if (rect) {
                    const pad = 6;
                    const top = Math.max(4, rect.top - pad);
                    const left = Math.max(4, rect.left - pad);
                    const width = Math.min(window.innerWidth - 8, rect.width + pad * 2);
                    const height = Math.min(window.innerHeight - 8, rect.height + pad * 2);

                    ring.style.display = 'block';
                    ring.style.top = top + 'px';
                    ring.style.left = left + 'px';
                    ring.style.width = width + 'px';
                    ring.style.height = height + 'px';
                    backdrop.style.display = 'none';
                    if (fbNote) fbNote.style.display = 'none';

                    if (!isMobile) {
                        pop.style.transform = '';
                        const popRect = pop.getBoundingClientRect();
                        const popW = popRect.width || 430;
                        const popH = popRect.height || 300;
                        const margin = 14;

                        let pTop = rect.bottom + margin;
                        let pLeft = rect.left;

                        if (pTop + popH > window.innerHeight - 12) {
                            const aboveTop = rect.top - popH - margin;
                            if (aboveTop >= 12) {
                                pTop = aboveTop;
                            } else {
                                pTop = Math.max(12, Math.min(window.innerHeight - popH - 12, rect.top));
                                const rightLeft = rect.right + margin;
                                const leftLeft = rect.left - popW - margin;
                                if (rightLeft + popW <= window.innerWidth - 12) {
                                    pLeft = rightLeft;
                                } else if (leftLeft >= 12) {
                                    pLeft = leftLeft;
                                }
                            }
                        }

                        pLeft = Math.max(12, Math.min(window.innerWidth - popW - 12, pLeft));
                        pTop = Math.max(12, Math.min(window.innerHeight - popH - 12, pTop));
                        pop.style.top = pTop + 'px';
                        pop.style.left = pLeft + 'px';
                        pop.style.right = 'auto';
                        pop.style.bottom = 'auto';
                    } else {
                        pop.style.top = '';
                        pop.style.left = '';
                        pop.style.right = '';
                        pop.style.bottom = '';
                        pop.style.transform = '';
                    }
                } else {
                    ring.style.display = 'none';
                    backdrop.style.display = 'block';
                    if (fbNote) {
                        fbNote.textContent = 'ℹ️ Elemento não disponível na visualização atual — exibindo explicação alternativa para que você possa continuar.';
                        fbNote.style.display = 'block';
                    }
                    if (!isMobile) {
                        pop.style.top = '50%';
                        pop.style.left = '50%';
                        pop.style.right = 'auto';
                        pop.style.bottom = 'auto';
                        pop.style.transform = 'translate(-50%, -50%)';
                    }
                }
            }

            function renderCurrentStep() {
                const mod = MODULES.find(m => m.id === activeModuleId);
                if (!mod) return closeTour();
                const step = mod.steps[activeStepIdx];
                if (!step) return closeTour();

                state.lastModuleId = activeModuleId;
                state.lastStepIdx = activeStepIdx;
                if (!state.completedModules.includes(activeModuleId)) {
                    state.inProgressModule = activeModuleId;
                }
                saveState();
                syncProgressBadges();

                ensureContextForStep(mod, step);

                const pop = document.getElementById('tutorialPopover');
                if (!pop) return;

                document.getElementById('tutModuleBadge').textContent = 'Módulo ' + mod.id + ' de ' + MODULES.length;
                document.getElementById('tutStepCounter').textContent = 'Passo ' + (activeStepIdx + 1) + ' de ' + mod.steps.length;
                document.getElementById('tutProgressBarFill').style.width = Math.round(((activeStepIdx + 1) / mod.steps.length) * 100) + '%';
                document.getElementById('tutStepTitle').textContent = step.title;
                document.getElementById('tutStepDesc').textContent = step.desc;

                const ruleBox = document.getElementById('tutRuleBox');
                if (ruleBox) {
                    if (step.rule) {
                        ruleBox.textContent = step.rule;
                        ruleBox.style.display = 'block';
                    } else {
                        ruleBox.style.display = 'none';
                    }
                }

                const mentorBox = document.getElementById('tutMentorBox');
                if (mentorBox) {
                    if (step.mentorNote) {
                        mentorBox.textContent = step.mentorNote;
                        mentorBox.style.display = 'block';
                    } else {
                        mentorBox.style.display = 'none';
                    }
                }

                const liveBox = document.getElementById('tutLiveDataBox');
                if (liveBox) {
                    const liveTxt = typeof step.liveDataFn === 'function' ? step.liveDataFn(currentTicker) : null;
                    if (liveTxt) {
                        liveBox.textContent = '📡 ' + liveTxt;
                        liveBox.style.display = 'block';
                    } else {
                        liveBox.style.display = 'none';
                    }
                }

                const dotsEl = document.getElementById('tutDots');
                if (dotsEl) {
                    dotsEl.innerHTML = mod.steps.map((_, idx) =>
                        '<span class="tut-dot ' + (idx === activeStepIdx ? 'active' : '') + '"></span>'
                    ).join('');
                }

                const btnPrev = document.getElementById('btnTutPrev');
                if (btnPrev) btnPrev.disabled = (activeModuleId === 1 && activeStepIdx === 0);

                const btnNext = document.getElementById('btnTutNext');
                if (btnNext) {
                    const isLastStep = activeStepIdx === mod.steps.length - 1;
                    btnNext.textContent = isLastStep
                        ? (mod.id === MODULES.length ? 'Concluir Tutorial ✓' : 'Concluir Módulo →')
                        : 'Próximo →';
                }

                pop.style.display = 'flex';

                if (renderTimer) clearTimeout(renderTimer);
                renderTimer = setTimeout(() => {
                    currentTargetEl = step.selector ? document.querySelector(step.selector) : null;
                    if (currentTargetEl) {
                        const r = currentTargetEl.getBoundingClientRect();
                        if (r.width > 0 && r.height > 0) {
                            currentTargetEl.scrollIntoView({
                                behavior: 'smooth',
                                block: window.innerWidth <= 768 ? 'start' : 'center',
                                inline: 'nearest'
                            });
                        }
                    }
                    updateSpotlightGeometry();
                    setTimeout(updateSpotlightGeometry, 280);
                }, 140);
            }

            function startModule(moduleId, stepIdx) {
                const mod = MODULES.find(m => m.id === moduleId) || MODULES[0];
                if (!state.tutorialStarted) {
                    state.tutorialStarted = true;
                    track('tutorial_started', { module: mod.id });
                }
                tourActive = true;
                activeModuleId = mod.id;
                activeStepIdx = Number.isInteger(stepIdx) ? Math.max(0, Math.min(stepIdx, mod.steps.length - 1)) : 0;
                track('module_started', { module: mod.id, title: mod.title });
                renderCurrentStep();
            }

            function continueCourse() {
                if (state.inProgressModule) {
                    const resumeIdx = (state.lastModuleId === state.inProgressModule) ? state.lastStepIdx : 0;
                    startModule(state.inProgressModule, resumeIdx);
                    return;
                }
                const nextMod = MODULES.find(m => !state.completedModules.includes(m.id));
                if (nextMod) {
                    startModule(nextMod.id, 0);
                } else {
                    startModule(1, 0);
                }
            }

            function nextStep() {
                const mod = MODULES.find(m => m.id === activeModuleId);
                if (!mod) return closeTour();
                if (activeStepIdx < mod.steps.length - 1) {
                    activeStepIdx += 1;
                    renderCurrentStep();
                } else {
                    if (!state.completedModules.includes(mod.id)) {
                        state.completedModules.push(mod.id);
                    }
                    if (state.inProgressModule === mod.id) state.inProgressModule = null;
                    saveState();
                    track('module_completed', { module: mod.id, title: mod.title });

                    if (mod.id < MODULES.length) {
                        activeModuleId = mod.id + 1;
                        activeStepIdx = 0;
                        track('module_started', { module: activeModuleId });
                        renderCurrentStep();
                    } else {
                        track('tutorial_completed', { total_modules: MODULES.length });
                        closeTour();
                        switchAppTab('learn');
                    }
                }
            }

            function prevStep() {
                if (activeStepIdx > 0) {
                    activeStepIdx -= 1;
                    renderCurrentStep();
                } else if (activeModuleId > 1) {
                    activeModuleId -= 1;
                    const prevMod = MODULES.find(m => m.id === activeModuleId);
                    activeStepIdx = prevMod ? prevMod.steps.length - 1 : 0;
                    renderCurrentStep();
                }
            }

            function skipModule() {
                const mod = MODULES.find(m => m.id === activeModuleId);
                if (mod && mod.id < MODULES.length) {
                    activeModuleId = mod.id + 1;
                    activeStepIdx = 0;
                    track('module_started', { module: activeModuleId, skipped_from: mod.id });
                    renderCurrentStep();
                } else {
                    closeTour();
                }
            }

            function closeTour() {
                tourActive = false;
                currentTargetEl = null;
                if (renderTimer) clearTimeout(renderTimer);
                const pop = document.getElementById('tutorialPopover');
                const ring = document.getElementById('tutorialSpotlightRing');
                const backdrop = document.getElementById('tutorialBackdrop');
                if (pop) pop.style.display = 'none';
                if (ring) ring.style.display = 'none';
                if (backdrop) backdrop.style.display = 'none';
                if (currentAppTab === 'learn') {
                    renderLearnHome();
                } else {
                    syncProgressBadges();
                }
            }

            function resetProgress() {
                state.completedModules = [];
                state.inProgressModule = null;
                state.lastModuleId = 1;
                state.lastStepIdx = 0;
                state.tutorialStarted = false;
                saveState();
                renderLearnHome();
            }

            function startContextualGuide() {
                if (currentAppTab === 'heatmap') {
                    startModule(1, 0);
                } else if (currentAppTab === 'detail') {
                    startModule(2, 0);
                } else if (currentAppTab === 'events') {
                    startModule(5, 2);
                } else if (currentAppTab === 'ifr') {
                    startModule(6, 1);
                } else {
                    continueCourse();
                }
            }

            function openCaseStudyDetail() {
                switchAppTab('detail');
                if (DATA['ABEV3'] && typeof changeTicker === 'function') {
                    changeTicker('ABEV3');
                }
                if (typeof setPeriod === 'function') {
                    setPeriod(2, null);
                }
                window.scrollTo({ top: 0, behavior: 'smooth' });
            }

            function registerPremiumInterest() {
                state.premiumInterested = true;
                saveState();
                track('premium_interest_clicked', { source: currentAppTab });
                syncProgressBadges();
            }

            function setupValuationObserver() {
                if (typeof IntersectionObserver === 'undefined') return;
                const valBox = document.getElementById('boxValuationGeneral');
                if (!valBox) return;
                const obs = new IntersectionObserver(entries => {
                    entries.forEach(entry => {
                        if (entry.isIntersecting && currentAppTab === 'detail' && !valuationTrackedThisView) {
                            valuationTrackedThisView = true;
                            track('user_visited_valuation', { ticker: currentTicker });
                        }
                    });
                }, { threshold: 0.35 });
                obs.observe(valBox);
            }

            return {
                init: function () {
                    loadState();
                    syncProgressBadges();
                    setupValuationObserver();
                    window.addEventListener('resize', updateSpotlightGeometry);
                    window.addEventListener('scroll', updateSpotlightGeometry, true);
                    document.addEventListener('keydown', function (e) {
                        if (!tourActive) return;
                        const tag = (e.target && e.target.tagName) ? e.target.tagName.toUpperCase() : '';
                        if (tag === 'INPUT' || tag === 'SELECT' || tag === 'TEXTAREA') return;
                        if (e.key === 'Escape') closeTour();
                        else if (e.key === 'ArrowRight') nextStep();
                        else if (e.key === 'ArrowLeft') prevStep();
                    });
                },
                onOpenLearnTab: function () {
                    renderLearnHome();
                },
                startModule: startModule,
                continueCourse: continueCourse,
                nextStep: nextStep,
                prevStep: prevStep,
                skipModule: skipModule,
                closeTour: closeTour,
                resetProgress: resetProgress,
                startContextualGuide: startContextualGuide,
                openCaseStudyDetail: openCaseStudyDetail,
                registerPremiumInterest: registerPremiumInterest,
                track: track
            };
        })();

        // Inicializar IfrModule, TutorialModule e rota inicial da URL no carregamento
        document.addEventListener('DOMContentLoaded', () => {
            if (typeof IfrModule !== 'undefined') IfrModule.init();
            if (typeof TutorialModule !== 'undefined') TutorialModule.init();
            const initialTab = resolveTabFromUrl();
            if (initialTab !== 'detail') {
                switchAppTab(initialTab, false);
            } else if (window.history && window.history.replaceState && (window.location.pathname === '/' || window.location.pathname === '/index.html')) {
                window.history.replaceState({ tab: 'detail' }, '', '/detalhes');
            }
        });
        window.addEventListener('popstate', () => {
            switchAppTab(resolveTabFromUrl(), false);
        });
        
    </script>

</body>

</html>

"""



from datetime import datetime

html_final = template.replace("__DATA_PLACEHOLDER__", raw_data)
html_final = html_final.replace("__EARNINGS_PLACEHOLDER__", json.dumps(earnings_data, ensure_ascii=False))
html_final = html_final.replace("__CORPORATE_EVENTS_PLACEHOLDER__", json.dumps(corporate_events_summary, ensure_ascii=False))
html_final = html_final.replace("__EVENTS_ALL_DATA_PLACEHOLDER__", json.dumps(corporate_events_full, ensure_ascii=False))
html_final = html_final.replace("__MACRO_PLACEHOLDER__", json.dumps(macro_snapshot, ensure_ascii=False))
html_final = html_final.replace("__MACRO_FISCAL_PLACEHOLDER__", json.dumps(macro_fiscal_cache, ensure_ascii=False))
html_final = html_final.replace("__IFR_PLACEHOLDER__", json.dumps(ifr_cache, ensure_ascii=False))

_parsed_data = json.loads(raw_data)
ibov_pl_series = [v for v in (_parsed_data.get("IBOV", {}).get("pl") or []) if v is not None]
ibov_val = ibov_pl_series[-1] if ibov_pl_series else (ibov_info.get("aggregated_pe_all") or ibov_info.get("weighted_pe", 10.16))
html_final = html_final.replace("__IBOV_PE__", f"{float(ibov_val):.2f}")

now_str = datetime.now().strftime("%d/%m/%Y às %H:%M")
html_final = html_final.replace("__LAST_UPDATE_DATETIME__", now_str)



with open("dashboard.html", "w", encoding="utf-8") as f:

    f.write(html_final)



print("dashboard.html atualizado com layout 100% responsivo (Mobile, Tablet, Desktop)!")

