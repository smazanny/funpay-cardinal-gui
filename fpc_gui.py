import os
import re
import sys

if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")
import csv
import json
import time
import urllib.request
import urllib.parse
import webbrowser
from datetime import datetime, timedelta
if os.name == "nt":
    import winsound
import ctypes
import threading
import subprocess
import configparser
import webview
import pystray
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_PATH = os.path.join(BASE_DIR, "Cardinal.ico")
ANSI_ESCAPE = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')

HTML_CONTENT = '<!DOCTYPE html>\n<html lang="ru">\n<head>\n<meta charset="UTF-8">\n<title>FunPay Cardinal GUI</title>\n<style>\n  :root {\n    --bg-main: #090814;\n    --bg-panel: #111022;\n    --bg-card: #16152c;\n    --bg-input: #0d0c1b;\n    --border-subtle: rgba(139, 92, 246, 0.22);\n    --text-main: #f3f4f6;\n    --text-muted: #9ca3af;\n    --grad-main: linear-gradient(90deg, #8b5cf6 0%, #c084fc 50%, #fbbf24 100%);\n    --grad-border: linear-gradient(135deg, #22d3ee 0%, #8b5cf6 50%, #fbbf24 100%);\n    --green: #4ade80;\n    --red: #f87171;\n    --yellow: #facc15;\n    --cyan: #38bdf8;\n  }\n  * { box-sizing: border-box; margin: 0; padding: 0; font-family: \'Segoe UI\', system-ui, -apple-system, sans-serif; }\n  body {\n    background: radial-gradient(circle at 15% 15%, #1c1338 0%, #090814 55%, #070611 100%);\n    color: var(--text-main);\n    height: 100vh;\n    overflow: hidden;\n    display: flex;\n    user-select: none;\n  }\n\n  /* Sidebar */\n  .sidebar {\n    width: 260px;\n    background: rgba(15, 14, 30, 0.92);\n    border-right: 1px solid var(--border-subtle);\n    display: flex;\n    flex-direction: column;\n    padding: 18px 14px;\n    flex-shrink: 0;\n  }\n  .brand-card {\n    position: relative;\n    padding: 2px;\n    border-radius: 16px;\n    background: var(--grad-border);\n    margin-bottom: 14px;\n  }\n  .brand-inner {\n    background: #121024;\n    border-radius: 14px;\n    padding: 12px;\n    display: flex;\n    align-items: center;\n    gap: 12px;\n  }\n  .brand-avatar {\n    width: 48px;\n    height: 48px;\n    border-radius: 50%;\n    object-fit: cover;\n    border: 2px solid #22d3ee;\n    box-shadow: 0 0 12px rgba(34, 211, 238, 0.35);\n  }\n  .brand-info h1 {\n    font-size: 15px;\n    font-weight: 700;\n    letter-spacing: 0.2px;\n  }\n  .brand-info .author {\n    font-size: 11px;\n    color: #c084fc;\n    font-weight: 600;\n    margin-top: 2px;\n  }\n  .status-pill {\n    display: inline-flex;\n    align-items: center;\n    gap: 6px;\n    font-size: 11px;\n    font-weight: 600;\n    margin-top: 4px;\n    padding: 2px 8px;\n    border-radius: 99px;\n    background: rgba(255,255,255,0.06);\n  }\n  .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--red); }\n  .dot.on { background: var(--green); box-shadow: 0 0 8px var(--green); }\n\n  .nav {\n    flex: 1;\n    overflow-y: auto;\n    display: flex;\n    flex-direction: column;\n    gap: 4px;\n    padding-right: 2px;\n  }\n  .nav::-webkit-scrollbar { width: 4px; }\n  .nav::-webkit-scrollbar-thumb { background: rgba(139,92,246,0.3); border-radius: 4px; }\n\n  .nav-btn {\n    background: transparent;\n    border: 1px solid transparent;\n    color: var(--text-muted);\n    padding: 9px 12px;\n    border-radius: 10px;\n    text-align: left;\n    font-size: 13px;\n    font-weight: 500;\n    cursor: pointer;\n    transition: all 0.18s ease;\n    display: flex;\n    align-items: center;\n    gap: 9px;\n  }\n  .nav-btn:hover {\n    background: rgba(139, 92, 246, 0.12);\n    color: #fff;\n  }\n  .nav-btn.active {\n    background: linear-gradient(90deg, rgba(139,92,246,0.28), rgba(251,191,36,0.12));\n    border-color: rgba(192, 132, 252, 0.45);\n    color: #fff;\n    font-weight: 600;\n    box-shadow: 0 0 14px rgba(139, 92, 246, 0.18);\n  }\n\n  .bot-controls {\n    margin-top: 12px;\n    padding-top: 12px;\n    border-top: 1px solid var(--border-subtle);\n    display: flex;\n    flex-direction: column;\n    gap: 7px;\n  }\n  .ctrl-row { display: flex; gap: 7px; }\n  .btn {\n    border: none;\n    border-radius: 10px;\n    padding: 9px 12px;\n    font-size: 12.5px;\n    font-weight: 600;\n    cursor: pointer;\n    color: #fff;\n    transition: transform 0.12s ease, opacity 0.15s ease, box-shadow 0.15s ease;\n  }\n  .btn:active { transform: scale(0.97); }\n  .btn-grad {\n    background: var(--grad-main);\n    color: #0b0a18;\n    font-weight: 700;\n    box-shadow: 0 4px 16px rgba(139, 92, 246, 0.35);\n  }\n  .btn-grad:hover { opacity: 0.92; }\n  .btn-dark {\n    background: rgba(255,255,255,0.07);\n    border: 1px solid rgba(255,255,255,0.12);\n    color: #e5e7eb;\n  }\n  .btn-dark:hover { background: rgba(255,255,255,0.13); }\n  .btn-danger {\n    background: rgba(239, 68, 68, 0.18);\n    border: 1px solid rgba(239, 68, 68, 0.4);\n    color: #fca5a5;\n  }\n  .btn-danger:hover { background: rgba(239, 68, 68, 0.3); }\n  .btn-sm { padding: 6px 10px; font-size: 12px; }\n  .w-full { width: 100%; }\n\n  /* Main content */\n  .main {\n    flex: 1;\n    display: flex;\n    flex-direction: column;\n    padding: 18px 22px;\n    overflow: hidden;\n  }\n  .tab-view {\n    display: none;\n    flex-direction: column;\n    height: 100%;\n    overflow: hidden;\n  }\n  .tab-view.active { display: flex; }\n\n  .header-row {\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    margin-bottom: 14px;\n    flex-shrink: 0;\n  }\n  .header-row h2 {\n    font-size: 20px;\n    font-weight: 700;\n    background: var(--grad-main);\n    -webkit-background-clip: text;\n    -webkit-text-fill-color: transparent;\n  }\n\n  /* Neon Card */\n  .neon-frame {\n    padding: 1.5px;\n    border-radius: 16px;\n    background: var(--grad-border);\n    display: flex;\n    flex-direction: column;\n    flex: 1;\n    min-height: 0;\n  }\n  .neon-inner {\n    background: var(--bg-panel);\n    border-radius: 14.5px;\n    padding: 16px;\n    flex: 1;\n    display: flex;\n    flex-direction: column;\n    min-height: 0;\n    overflow-y: auto;\n  }\n  .neon-inner::-webkit-scrollbar { width: 6px; }\n  .neon-inner::-webkit-scrollbar-thumb { background: rgba(139,92,246,0.35); border-radius: 6px; }\n\n  /* Console */\n  #log-output {\n    flex: 1;\n    background: #080712;\n    border: 1px solid rgba(255,255,255,0.08);\n    border-radius: 10px;\n    padding: 12px;\n    font-family: \'Consolas\', \'Cascadia Code\', monospace;\n    font-size: 12.5px;\n    line-height: 1.48;\n    overflow-y: auto;\n    user-select: text;\n    white-space: pre-wrap;\n    word-break: break-word;\n  }\n  .log-info { color: #93c5fd; }\n  .log-success { color: #4ade80; }\n  .log-warn { color: #facc15; }\n  .log-error { color: #f87171; }\n  .log-sys { color: #c084fc; }\n\n  /* Grid of switches */\n  .section-title {\n    font-size: 13px;\n    text-transform: uppercase;\n    letter-spacing: 0.8px;\n    color: #c084fc;\n    margin: 14px 0 8px 0;\n    font-weight: 700;\n  }\n  .section-title:first-child { margin-top: 0; }\n\n  .switch-grid {\n    display: grid;\n    grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));\n    gap: 10px;\n  }\n  .switch-card {\n    background: var(--bg-card);\n    border: 1px solid rgba(255,255,255,0.08);\n    border-radius: 12px;\n    padding: 12px 14px;\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    gap: 12px;\n  }\n  .switch-card .lbl { font-size: 13px; font-weight: 500; }\n  .switch-card .sub { font-size: 11px; color: var(--text-muted); margin-top: 2px; }\n\n  /* Toggle */\n  .toggle {\n    position: relative;\n    width: 42px;\n    height: 22px;\n    flex-shrink: 0;\n  }\n  .toggle input { opacity: 0; width: 0; height: 0; }\n  .slider {\n    position: absolute;\n    cursor: pointer;\n    inset: 0;\n    background: #272540;\n    border-radius: 99px;\n    transition: 0.2s;\n  }\n  .slider:before {\n    position: absolute;\n    content: "";\n    height: 16px;\n    width: 16px;\n    left: 3px;\n    bottom: 3px;\n    background: #fff;\n    border-radius: 50%;\n    transition: 0.2s;\n  }\n  .toggle input:checked + .slider { background: var(--grad-main); }\n  .toggle input:checked + .slider:before { transform: translateX(20px); }\n\n  /* Inputs & Textareas */\n  .field-group { margin-bottom: 12px; }\n  .field-group label { display: block; font-size: 12.5px; color: var(--text-muted); margin-bottom: 5px; }\n  input[type="text"], input[type="password"], select, textarea {\n    width: 100%;\n    background: var(--bg-input);\n    border: 1px solid rgba(139, 92, 246, 0.3);\n    border-radius: 10px;\n    color: #fff;\n    padding: 9px 12px;\n    font-size: 13px;\n    outline: none;\n    user-select: text;\n  }\n  input:focus, select:focus, textarea:focus {\n    border-color: #c084fc;\n    box-shadow: 0 0 0 2px rgba(192, 132, 252, 0.2);\n  }\n  textarea.code-area {\n    font-family: \'Consolas\', monospace;\n    min-height: 280px;\n    flex: 1;\n    resize: none;\n    line-height: 1.45;\n  }\n\n  .toolbar { display: flex; gap: 8px; align-items: center; margin-bottom: 10px; flex-wrap: wrap; }\n  .toolbar select { width: auto; min-width: 220px; }\n\n  .plugin-item {\n    background: var(--bg-card);\n    border: 1px solid rgba(255,255,255,0.08);\n    border-radius: 10px;\n    padding: 10px 14px;\n    margin-bottom: 8px;\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    font-size: 13.5px;\n  }\n\n  .toast {\n    position: fixed;\n    bottom: 20px;\n    right: 24px;\n    background: #1a1733;\n    border: 1px solid #c084fc;\n    color: #fff;\n    padding: 10px 16px;\n    border-radius: 10px;\n    font-size: 13px;\n    box-shadow: 0 8px 24px rgba(0,0,0,0.5);\n    opacity: 0;\n    transform: translateY(10px);\n    transition: all 0.2s ease;\n    pointer-events: none;\n    z-index: 999;\n  }\n  .toast.show { opacity: 1; transform: translateY(0); }\n\n  .footer-credit {\n    text-align: center;\n    font-size: 11px;\n    color: rgba(156, 163, 175, 0.6);\n    margin-top: 8px;\n  }\n\n  /* Dashboard & Sales */\n  .stats-row {\n    display: grid;\n    grid-template-columns: repeat(4, 1fr);\n    gap: 10px;\n    margin-bottom: 14px;\n  }\n  .stat-card {\n    background: var(--bg-card);\n    border: 1px solid rgba(139, 92, 246, 0.25);\n    border-radius: 12px;\n    padding: 12px 14px;\n  }\n  .stat-card .s-lbl { font-size: 11.5px; color: var(--text-muted); }\n  .stat-card .s-val { font-size: 20px; font-weight: 700; margin-top: 4px; color: #fff; }\n  .stat-card .s-val.green { color: var(--green); }\n  .stat-card .s-val.cyan { color: var(--cyan); }\n  .stat-card .s-val.gold { color: var(--yellow); }\n\n  .calc-box {\n    background: rgba(139, 92, 246, 0.08);\n    border: 1px solid rgba(192, 132, 252, 0.3);\n    border-radius: 12px;\n    padding: 12px 14px;\n    margin-bottom: 14px;\n  }\n  .calc-grid {\n    display: grid;\n    grid-template-columns: 1fr 1fr 1fr 1.4fr;\n    gap: 10px;\n    align-items: end;\n  }\n  .calc-result {\n    background: #0d0c1b;\n    border: 1px solid rgba(74, 222, 128, 0.35);\n    border-radius: 10px;\n    padding: 8px 12px;\n    font-size: 12.5px;\n    line-height: 1.45;\n  }\n\n  .sales-table-wrap {\n    flex: 1;\n    overflow-y: auto;\n    border: 1px solid rgba(255,255,255,0.08);\n    border-radius: 10px;\n    background: #0b0a17;\n  }\n  table.sales-tbl {\n    width: 100%;\n    border-collapse: collapse;\n    font-size: 12.5px;\n  }\n  table.sales-tbl th {\n    position: sticky;\n    top: 0;\n    background: #16152c;\n    color: #c084fc;\n    text-align: left;\n    padding: 9px 10px;\n    font-weight: 600;\n    border-bottom: 1px solid rgba(139, 92, 246, 0.25);\n  }\n  table.sales-tbl td {\n    padding: 7px 10px;\n    border-bottom: 1px solid rgba(255,255,255,0.05);\n    vertical-align: middle;\n  }\n  table.sales-tbl tr:hover { background: rgba(139, 92, 246, 0.08); }\n  .cost-input {\n    width: 90px !important;\n    padding: 5px 8px !important;\n    font-size: 12.5px !important;\n    text-align: right;\n  }\n  .profit-pos { color: var(--green); font-weight: 700; }\n  .profit-neg { color: var(--red); font-weight: 700; }\n  .profit-none { color: var(--text-muted); }\n\n\n  /* Profit Chart */\n  .chart-box {\n    background: #0d0c1b;\n    border: 1px solid rgba(139, 92, 246, 0.25);\n    border-radius: 12px;\n    padding: 12px 14px;\n    margin-bottom: 14px;\n  }\n  .chart-header {\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    margin-bottom: 8px;\n  }\n  .chart-bars {\n    display: flex;\n    align-items: flex-end;\n    gap: 6px;\n    height: 110px;\n    padding-top: 18px;\n  }\n  .bar-col {\n    flex: 1;\n    display: flex;\n    flex-direction: column;\n    align-items: center;\n    height: 100%;\n    justify-content: flex-end;\n    position: relative;\n  }\n  .bar-val {\n    font-size: 10px;\n    color: #e5e7eb;\n    margin-bottom: 3px;\n    white-space: nowrap;\n  }\n  .bar-fill {\n    width: 100%;\n    max-width: 34px;\n    border-radius: 6px 6px 2px 2px;\n    background: linear-gradient(180deg, #4ade80 0%, #22d3ee 100%);\n    min-height: 3px;\n    transition: height 0.25s ease;\n  }\n  .bar-fill.neg {\n    background: linear-gradient(180deg, #f87171 0%, #dc2626 100%);\n  }\n  .bar-fill.zero {\n    background: rgba(255,255,255,0.12);\n  }\n  .bar-lbl {\n    font-size: 10px;\n    color: var(--text-muted);\n    margin-top: 5px;\n  }\n\n  /* Translator */\n  .trans-grid {\n    display: grid;\n    grid-template-columns: 1fr 1fr;\n    gap: 14px;\n    flex: 1;\n    min-height: 0;\n  }\n  .trans-col {\n    background: var(--bg-card);\n    border: 1px solid rgba(139, 92, 246, 0.22);\n    border-radius: 12px;\n    padding: 14px;\n    display: flex;\n    flex-direction: column;\n    gap: 10px;\n  }\n  .trans-col textarea {\n    flex: 1;\n    min-height: 180px;\n    resize: none;\n  }\n\n  /* Lots Bulk Controls */\n  .bulk-bar {\n    background: rgba(139, 92, 246, 0.09);\n    border: 1px solid rgba(192, 132, 252, 0.3);\n    border-radius: 12px;\n    padding: 10px 12px;\n    margin-bottom: 12px;\n    display: flex;\n    flex-wrap: wrap;\n    gap: 8px;\n    align-items: center;\n  }\n  .bulk-bar input[type="text"] { width: 140px; padding: 7px 10px; }\n  .bulk-bar select { width: auto; padding: 7px 10px; }\n\n\n  /* Privacy Mode */\n  body.privacy-on .priv {\n    filter: blur(7px);\n    transition: filter 0.18s ease;\n    user-select: none;\n  }\n  body.privacy-on .priv:hover {\n    filter: none;\n    user-select: text;\n  }\n  .priv-btn {\n    position: absolute;\n    top: 8px;\n    right: 8px;\n    background: rgba(255,255,255,0.06);\n    border: 1px solid rgba(255,255,255,0.12);\n    color: var(--text-muted);\n    border-radius: 8px;\n    padding: 4px 7px;\n    font-size: 13px;\n    cursor: pointer;\n    transition: all 0.15s;\n  }\n  .priv-btn:hover { background: rgba(139,92,246,0.22); color: #fff; }\n  body.privacy-on .priv-btn {\n    background: rgba(248, 113, 113, 0.22);\n    border-color: rgba(248, 113, 113, 0.5);\n    color: #fca5a5;\n  }\n\n  /* Theme Cards */\n  .theme-grid {\n    display: grid;\n    grid-template-columns: repeat(3, 1fr);\n    gap: 12px;\n    margin-bottom: 14px;\n  }\n  .theme-card {\n    background: var(--bg-card);\n    border: 2px solid rgba(255,255,255,0.08);\n    border-radius: 14px;\n    padding: 12px;\n    cursor: pointer;\n    transition: transform 0.15s, border-color 0.15s;\n  }\n  .theme-card:hover { transform: translateY(-2px); border-color: rgba(255,255,255,0.28); }\n  .theme-card.active { border-color: #4ade80; box-shadow: 0 0 14px rgba(74,222,128,0.25); }\n  .theme-preview {\n    height: 54px;\n    border-radius: 9px;\n    margin-bottom: 8px;\n    position: relative;\n    overflow: hidden;\n    border: 1px solid rgba(255,255,255,0.1);\n  }\n  .theme-preview .tp-bar {\n    position: absolute;\n    bottom: 8px; left: 10px; right: 10px;\n    height: 8px;\n    border-radius: 6px;\n  }\n  .theme-name { font-size: 13px; font-weight: 700; color: #fff; }\n  .theme-sub { font-size: 11px; color: var(--text-muted); margin-top: 2px; }\n\n  /* Cloner & Keyword Rules */\n  .clone-box {\n    background: rgba(56, 189, 248, 0.07);\n    border: 1px solid rgba(56, 189, 248, 0.28);\n    border-radius: 12px;\n    padding: 10px 12px;\n    margin-bottom: 12px;\n  }\n  .kw-rule-card {\n    background: var(--bg-card);\n    border: 1px solid var(--border-subtle);\n    border-radius: 10px;\n    padding: 10px 12px;\n    margin-bottom: 8px;\n    display: flex;\n    flex-direction: column;\n    gap: 6px;\n  }\n\n\n  /* Plati & Suppliers */\n  .btn-plati-buy {\n    background: linear-gradient(90deg, #10b981 0%, #06b6d4 100%);\n    color: #051318;\n    font-weight: 700;\n    border: none;\n    border-radius: 7px;\n    padding: 4px 9px;\n    font-size: 11.5px;\n    cursor: pointer;\n    white-space: nowrap;\n  }\n  .btn-plati-buy:hover { filter: brightness(1.12); }\n  .btn-plati-search {\n    background: rgba(56, 189, 248, 0.14);\n    color: #7dd3fc;\n    border: 1px solid rgba(56, 189, 248, 0.35);\n    border-radius: 7px;\n    padding: 4px 9px;\n    font-size: 11.5px;\n    cursor: pointer;\n    white-space: nowrap;\n  }\n  .btn-plati-search:hover { background: rgba(56, 189, 248, 0.28); color: #fff; }\n  .btn-plati-link {\n    background: rgba(255,255,255,0.06);\n    color: #c4b5fd;\n    border: 1px solid rgba(255,255,255,0.12);\n    border-radius: 7px;\n    padding: 4px 6px;\n    font-size: 11.5px;\n    cursor: pointer;\n  }\n  .btn-plati-link:hover { background: rgba(139, 92, 246, 0.25); color: #fff; }\n\n  .suppliers-box {\n    background: rgba(16, 185, 129, 0.07);\n    border: 1px solid rgba(16, 185, 129, 0.3);\n    border-radius: 12px;\n    padding: 12px;\n    margin-bottom: 12px;\n  }\n  .sup-chip-list {\n    display: flex;\n    flex-direction: column;\n    gap: 6px;\n    max-height: 170px;\n    overflow-y: auto;\n    margin-top: 8px;\n  }\n  .sup-row {\n    display: flex;\n    align-items: center;\n    gap: 8px;\n    background: var(--bg-input);\n    border: 1px solid rgba(255,255,255,0.07);\n    border-radius: 8px;\n    padding: 6px 10px;\n    font-size: 12px;\n  }\n\n  .modal-backdrop {\n    position: fixed;\n    inset: 0;\n    background: rgba(5, 4, 12, 0.76);\n    backdrop-filter: blur(4px);\n    display: none;\n    align-items: center;\n    justify-content: center;\n    z-index: 9999;\n  }\n  .modal-backdrop.open { display: flex; }\n  .modal-card {\n    width: 460px;\n    max-width: 92vw;\n    background: var(--bg-panel);\n    border: 1px solid rgba(139, 92, 246, 0.45);\n    border-radius: 16px;\n    padding: 18px;\n    box-shadow: 0 20px 60px rgba(0,0,0,0.65);\n  }\n\n\n  /* Theme Background Image Layer (True Glassmorphism) */\n  body.bg-img-on {\n    background-size: cover !important;\n    background-position: center !important;\n    background-repeat: no-repeat !important;\n  }\n  body.bg-img-on::before {\n    content: "";\n    position: fixed;\n    inset: 0;\n    background: rgba(6, 5, 14, var(--bg-dim, 0.20));\n    pointer-events: none;\n    z-index: 0;\n  }\n  body.bg-img-on .sidebar,\n  body.bg-img-on .main {\n    position: relative;\n    z-index: 1;\n  }\n  body.bg-img-on .sidebar {\n    background: rgba(10, 10, 22, 0.42) !important;\n    backdrop-filter: blur(8px);\n  }\n  body.bg-img-on .neon-inner {\n    background: rgba(10, 10, 22, 0.34) !important;\n    backdrop-filter: blur(5px);\n  }\n  body.bg-img-on .theme-card,\n  body.bg-img-on .switch-card,\n  body.bg-img-on .stat-card,\n  body.bg-img-on .trans-col,\n  body.bg-img-on .kw-rule-card,\n  body.bg-img-on .bg-controls-row,\n  body.bg-img-on .brand-card {\n    background: rgba(14, 14, 28, 0.46) !important;\n    backdrop-filter: blur(6px);\n  }\n  body.bg-img-on .chart-box,\n  body.bg-img-on .calc-box,\n  body.bg-img-on .clone-box,\n  body.bg-img-on .suppliers-box {\n    background: rgba(12, 12, 26, 0.48) !important;\n  }\n  body.bg-img-on .console-box,\n  body.bg-img-on .sales-table-wrap,\n  body.bg-img-on textarea,\n  body.bg-img-on input[type="text"],\n  body.bg-img-on select {\n    background: rgba(8, 8, 18, 0.56) !important;\n  }\n  .theme-preview {\n    background-size: cover !important;\n    background-position: center !important;\n  }\n  .bg-controls-row {\n    display: flex;\n    flex-wrap: wrap;\n    gap: 10px;\n    align-items: center;\n    margin-top: 10px;\n    background: var(--bg-card);\n    border: 1px solid var(--border-subtle);\n    border-radius: 12px;\n    padding: 12px 14px;\n  }\n\n\n  /* Plati Price & Stock Checker Badges */\n  .sup-badge {\n    display: inline-flex;\n    align-items: center;\n    gap: 4px;\n    padding: 2px 7px;\n    border-radius: 6px;\n    font-size: 11px;\n    font-weight: 700;\n    white-space: nowrap;\n  }\n  .sup-badge.ok { background: rgba(74, 222, 128, 0.16); color: #4ade80; border: 1px solid rgba(74, 222, 128, 0.35); }\n  .sup-badge.out { background: rgba(248, 113, 113, 0.18); color: #f87171; border: 1px solid rgba(248, 113, 113, 0.45); }\n  .sup-badge.up { background: rgba(251, 146, 60, 0.18); color: #fb923c; border: 1px solid rgba(251, 146, 60, 0.45); }\n  .sup-badge.down { background: rgba(34, 211, 238, 0.16); color: #22d3ee; border: 1px solid rgba(34, 211, 238, 0.35); }\n  .sup-badge.err { background: rgba(156, 163, 175, 0.15); color: #9ca3af; border: 1px solid rgba(156, 163, 175, 0.3); }\n  .btn-plati-buy.warn-out {\n    background: linear-gradient(90deg, #ef4444 0%, #f97316 100%);\n    color: #fff;\n  }\n  .sup-row.row-out {\n    border-color: rgba(248, 113, 113, 0.5) !important;\n    background: rgba(248, 113, 113, 0.08) !important;\n  }\n  .sup-row.row-up {\n    border-color: rgba(251, 146, 60, 0.45) !important;\n  }\n\n\n  /* ===== AAA DESKTOP APP DESIGN SYSTEM (v17) ===== */\n  :root {\n    --aaa-glass: rgba(16, 15, 29, 0.78);\n    --aaa-glass-strong: rgba(20, 19, 36, 0.90);\n    --aaa-stroke: rgba(255, 255, 255, 0.08);\n    --aaa-stroke-hi: rgba(255, 255, 255, 0.16);\n    --aaa-accent: #a855f7;\n    --aaa-accent-glow: rgba(168, 85, 247, 0.35);\n    --aaa-gold: #fbbf24;\n    --aaa-cyan: #22d3ee;\n  }\n\n  body {\n    font-family: \'Inter\', \'Segoe UI Variable Display\', \'Segoe UI\', system-ui, -apple-system, sans-serif;\n    letter-spacing: -0.01em;\n    -webkit-font-smoothing: antialiased;\n    position: relative;\n  }\n\n  /* Subtle ambient AAA depth lighting behind workspace */\n  body::after {\n    content: "";\n    position: fixed;\n    top: -180px;\n    right: -120px;\n    width: 620px;\n    height: 620px;\n    background: radial-gradient(circle, rgba(139, 92, 246, 0.13) 0%, rgba(34, 211, 238, 0.05) 45%, transparent 70%);\n    pointer-events: none;\n    z-index: 0;\n    animation: aaaAmbientFloat 14s ease-in-out infinite alternate;\n  }\n  @keyframes aaaAmbientFloat {\n    0% { transform: translate(0, 0) scale(1); opacity: 0.75; }\n    100% { transform: translate(-40px, 35px) scale(1.12); opacity: 1; }\n  }\n\n  .sidebar, .main { position: relative; z-index: 1; }\n\n  /* Sleek AAA Sidebar */\n  .sidebar {\n    width: 268px;\n    background: linear-gradient(180deg, rgba(14, 13, 27, 0.96) 0%, rgba(10, 9, 20, 0.98) 100%) !important;\n    backdrop-filter: blur(22px);\n    border-right: 1px solid rgba(255, 255, 255, 0.07) !important;\n    box-shadow: 6px 0 32px rgba(0, 0, 0, 0.45);\n    padding: 16px 12px;\n  }\n\n  /* Brand Card with subtle animated sheen */\n  .brand-card {\n    padding: 1.5px;\n    border-radius: 16px;\n    background: linear-gradient(135deg, rgba(34, 211, 238, 0.7), rgba(139, 92, 246, 0.8), rgba(251, 191, 36, 0.7));\n    box-shadow: 0 8px 26px rgba(0, 0, 0, 0.45), 0 0 20px rgba(139, 92, 246, 0.16);\n    transition: transform 0.22s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.22s ease;\n  }\n  .brand-card:hover {\n    transform: translateY(-1px);\n    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55), 0 0 26px rgba(139, 92, 246, 0.28);\n  }\n  .brand-inner {\n    background: linear-gradient(145deg, #131126 0%, #0c0b1a 100%) !important;\n    border-radius: 14.5px;\n    padding: 12px;\n  }\n  .brand-avatar {\n    width: 46px;\n    height: 46px;\n    border: 2px solid rgba(34, 211, 238, 0.85);\n    box-shadow: 0 0 16px rgba(34, 211, 238, 0.35);\n    transition: transform 0.25s ease;\n  }\n  .brand-card:hover .brand-avatar { transform: scale(1.04); }\n\n  /* Pulsing radar status dot */\n  .dot {\n    position: relative;\n    width: 8px;\n    height: 8px;\n    border-radius: 50%;\n    transition: background 0.3s ease;\n  }\n  .dot.on {\n    background: #4ade80;\n    box-shadow: 0 0 10px rgba(74, 222, 128, 0.9);\n  }\n  .dot.on::after {\n    content: "";\n    position: absolute;\n    inset: -3px;\n    border-radius: 50%;\n    border: 1.5px solid rgba(74, 222, 128, 0.7);\n    animation: aaaPulseRing 1.9s cubic-bezier(0.215, 0.61, 0.355, 1) infinite;\n  }\n  @keyframes aaaPulseRing {\n    0% { transform: scale(0.85); opacity: 0.9; }\n    100% { transform: scale(2.1); opacity: 0; }\n  }\n\n  /* Privacy button */\n  .priv-btn {\n    background: rgba(255, 255, 255, 0.06) !important;\n    border: 1px solid rgba(255, 255, 255, 0.1) !important;\n    border-radius: 8px !important;\n    width: 28px;\n    height: 28px;\n    display: inline-flex;\n    align-items: center;\n    justify-content: center;\n    color: #9ca3af;\n    transition: all 0.18s ease;\n  }\n  .priv-btn:hover {\n    background: rgba(139, 92, 246, 0.22) !important;\n    border-color: rgba(192, 132, 252, 0.45) !important;\n    color: #fff;\n    transform: scale(1.06);\n  }\n\n  /* Sidebar Category Headers */\n  .nav-group {\n    font-size: 10px;\n    font-weight: 700;\n    letter-spacing: 0.12em;\n    text-transform: uppercase;\n    color: rgba(156, 163, 175, 0.55);\n    padding: 10px 10px 4px 10px;\n    user-select: none;\n  }\n  .nav-group:first-child { padding-top: 2px; }\n\n  /* AAA Navigation Buttons + Custom SVG Icons */\n  .nav { gap: 3px; padding-right: 4px; }\n  .nav-btn {\n    position: relative;\n    background: transparent;\n    border: 1px solid transparent;\n    color: #a1a7b8;\n    padding: 8px 11px;\n    border-radius: 10px;\n    font-size: 12.8px;\n    font-weight: 500;\n    cursor: pointer;\n    display: flex;\n    align-items: center;\n    gap: 10px;\n    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);\n    overflow: hidden;\n  }\n  .nav-btn .nav-ico {\n    width: 26px;\n    height: 26px;\n    border-radius: 7px;\n    display: inline-flex;\n    align-items: center;\n    justify-content: center;\n    background: rgba(255, 255, 255, 0.04);\n    border: 1px solid rgba(255, 255, 255, 0.06);\n    color: #94a3b8;\n    flex-shrink: 0;\n    transition: all 0.2s ease;\n  }\n  .nav-btn .nav-ico svg { width: 15px; height: 15px; stroke-width: 1.9; }\n  .nav-btn:hover {\n    background: rgba(255, 255, 255, 0.05);\n    color: #f8fafc;\n    transform: translateX(3px);\n  }\n  .nav-btn:hover .nav-ico {\n    background: rgba(139, 92, 246, 0.18);\n    border-color: rgba(192, 132, 252, 0.35);\n    color: #e9d5ff;\n  }\n  .nav-btn.active {\n    background: linear-gradient(90deg, rgba(139, 92, 246, 0.22) 0%, rgba(139, 92, 246, 0.06) 100%) !important;\n    border-color: rgba(192, 132, 252, 0.34) !important;\n    color: #ffffff !important;\n    font-weight: 600;\n    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;\n  }\n  .nav-btn.active::before {\n    content: "";\n    position: absolute;\n    left: 0;\n    top: 20%;\n    bottom: 20%;\n    width: 3px;\n    border-radius: 0 4px 4px 0;\n    background: var(--grad-main);\n    box-shadow: 0 0 10px rgba(192, 132, 252, 0.85);\n  }\n  .nav-btn.active .nav-ico {\n    background: var(--grad-main);\n    border-color: transparent;\n    color: #0b0a18;\n    box-shadow: 0 0 12px rgba(139, 92, 246, 0.45);\n  }\n  .nav-pill-new {\n    margin-left: auto;\n    font-size: 9.5px;\n    font-weight: 800;\n    letter-spacing: 0.05em;\n    padding: 2px 6px;\n    border-radius: 99px;\n    background: linear-gradient(90deg, #10b981, #06b6d4);\n    color: #041318;\n  }\n\n  /* Tab Enter Animation */\n  .tab-view.active {\n    display: flex;\n    animation: aaaTabEnter 0.28s cubic-bezier(0.16, 1, 0.3, 1);\n  }\n  @keyframes aaaTabEnter {\n    0% { opacity: 0; transform: translateY(10px) scale(0.995); }\n    100% { opacity: 1; transform: translateY(0) scale(1); }\n  }\n\n  /* AAA Elevated Glass Cards */\n  .card {\n    background: linear-gradient(160deg, rgba(24, 22, 44, 0.82) 0%, rgba(15, 14, 30, 0.90) 100%) !important;\n    backdrop-filter: blur(14px);\n    border: 1px solid rgba(255, 255, 255, 0.08) !important;\n    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.06) !important;\n    border-radius: 14px !important;\n    transition: border-color 0.22s ease, box-shadow 0.22s ease;\n  }\n  .card:hover {\n    border-color: rgba(168, 85, 247, 0.26) !important;\n  }\n\n  /* Juicy AAA Buttons with Hover Sheen */\n  .btn {\n    position: relative;\n    overflow: hidden;\n    display: inline-flex;\n    align-items: center;\n    justify-content: center;\n    gap: 7px;\n    border-radius: 10px;\n    font-weight: 600;\n    letter-spacing: 0.01em;\n    transition: transform 0.16s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.2s ease, filter 0.2s ease, background 0.2s ease;\n  }\n  .btn svg { width: 14px; height: 14px; stroke-width: 2.1; flex-shrink: 0; }\n  .btn:hover:not(:disabled) { transform: translateY(-1px); }\n  .btn:active:not(:disabled) { transform: translateY(0) scale(0.97); }\n  .btn:disabled { opacity: 0.52; cursor: not-allowed; }\n\n  .btn-grad {\n    background: var(--grad-main);\n    color: #090814 !important;\n    font-weight: 700;\n    box-shadow: 0 4px 18px rgba(139, 92, 246, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.35);\n  }\n  .btn-grad::after {\n    content: "";\n    position: absolute;\n    top: 0;\n    left: -120%;\n    width: 65%;\n    height: 100%;\n    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.42), transparent);\n    transform: skewX(-24deg);\n    transition: left 0.55s ease;\n  }\n  .btn-grad:hover:not(:disabled)::after { left: 150%; }\n  .btn-grad:hover:not(:disabled) {\n    box-shadow: 0 8px 24px rgba(139, 92, 246, 0.48), inset 0 1px 0 rgba(255, 255, 255, 0.45);\n    filter: brightness(1.05);\n  }\n\n  .btn-dark {\n    background: rgba(255, 255, 255, 0.06);\n    border: 1px solid rgba(255, 255, 255, 0.11);\n    color: #e2e8f0;\n  }\n  .btn-dark:hover:not(:disabled) {\n    background: rgba(255, 255, 255, 0.11);\n    border-color: rgba(192, 132, 252, 0.38);\n    color: #fff;\n    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);\n  }\n\n  .btn-danger {\n    background: linear-gradient(135deg, rgba(239, 68, 68, 0.22), rgba(185, 28, 28, 0.28));\n    border: 1px solid rgba(248, 113, 113, 0.42);\n    color: #fecaca;\n  }\n  .btn-danger:hover:not(:disabled) {\n    background: linear-gradient(135deg, rgba(239, 68, 68, 0.38), rgba(185, 28, 28, 0.42));\n    box-shadow: 0 4px 16px rgba(239, 68, 68, 0.32);\n    color: #fff;\n  }\n\n  /* Polished Inputs & Selects */\n  input[type="text"], input[type="number"], input[type="password"], select, textarea {\n    background: rgba(9, 8, 20, 0.82) !important;\n    border: 1px solid rgba(255, 255, 255, 0.11) !important;\n    border-radius: 9px !important;\n    color: #f8fafc !important;\n    transition: border-color 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;\n  }\n  input[type="text"]:focus, input[type="number"]:focus, input[type="password"]:focus, select:focus, textarea:focus {\n    outline: none !important;\n    border-color: rgba(192, 132, 252, 0.7) !important;\n    box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.2) !important;\n    background: rgba(12, 11, 26, 0.96) !important;\n  }\n\n  /* AAA Table Polish */\n  table.tbl { border-collapse: separate; border-spacing: 0; }\n  table.tbl thead th {\n    position: sticky;\n    top: 0;\n    z-index: 2;\n    background: rgba(15, 14, 30, 0.96);\n    backdrop-filter: blur(8px);\n    text-transform: uppercase;\n    font-size: 10.5px;\n    letter-spacing: 0.06em;\n    color: #94a3b8;\n    padding: 9px 10px;\n    border-bottom: 1px solid rgba(255, 255, 255, 0.09);\n  }\n  table.tbl tbody tr {\n    transition: background 0.16s ease;\n  }\n  table.tbl tbody tr:hover {\n    background: rgba(139, 92, 246, 0.09) !important;\n  }\n  table.tbl tbody td {\n    padding: 8px 10px;\n    border-bottom: 1px solid rgba(255, 255, 255, 0.045);\n    vertical-align: middle;\n  }\n\n  /* Console Log AAA Frame */\n  #console-box, .console-output {\n    background: rgba(6, 6, 14, 0.88) !important;\n    border: 1px solid rgba(255, 255, 255, 0.08) !important;\n    box-shadow: inset 0 2px 18px rgba(0, 0, 0, 0.55) !important;\n    border-radius: 13px !important;\n  }\n\n  /* Headers */\n  .header, .header-row {\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    margin-bottom: 14px;\n    padding-bottom: 10px;\n    border-bottom: 1px solid rgba(255, 255, 255, 0.07);\n  }\n  .header h1, .header-row h2 {\n    font-size: 20px;\n    font-weight: 800;\n    letter-spacing: -0.02em;\n    background: linear-gradient(90deg, #ffffff 0%, #c4b5fd 100%);\n    -webkit-background-clip: text;\n    -webkit-text-fill-color: transparent;\n  }\n\n  /* Custom Scrollbars */\n  ::-webkit-scrollbar { width: 6px; height: 6px; }\n  ::-webkit-scrollbar-track { background: transparent; }\n  ::-webkit-scrollbar-thumb {\n    background: rgba(148, 163, 184, 0.24);\n    border-radius: 99px;\n  }\n  ::-webkit-scrollbar-thumb:hover { background: rgba(192, 132, 252, 0.52); }\n\n  /* SteamGifts Discount Publisher Specific UI */\n  .sg-disc-pill {\n    display: inline-flex;\n    align-items: center;\n    justify-content: center;\n    padding: 3px 8px;\n    border-radius: 7px;\n    font-size: 11.5px;\n    font-weight: 800;\n    background: linear-gradient(135deg, rgba(16, 185, 129, 0.24), rgba(6, 182, 212, 0.24));\n    border: 1px solid rgba(52, 211, 153, 0.45);\n    color: #4ade80;\n  }\n  .sg-game-thumb {\n    width: 72px;\n    height: 34px;\n    border-radius: 6px;\n    object-fit: cover;\n    border: 1px solid rgba(255, 255, 255, 0.12);\n    background: rgba(255, 255, 255, 0.04);\n    flex-shrink: 0;\n  }\n  .aaa-progress-wrap {\n    width: 100%;\n    height: 8px;\n    background: rgba(255, 255, 255, 0.08);\n    border-radius: 99px;\n    overflow: hidden;\n    margin-top: 8px;\n    display: none;\n  }\n  .aaa-progress-bar {\n    height: 100%;\n    width: 0%;\n    background: var(--grad-main);\n    border-radius: 99px;\n    transition: width 0.25s ease;\n    box-shadow: 0 0 12px rgba(192, 132, 252, 0.65);\n  }\n\n\n  /* ===== FIX SCROLLING ON STEAMGIFTS & DISCOUNTS TABS (v22) ===== */\n  #tab-steamgifts, #tab-sg_discounts {\n    overflow-y: auto !important;\n    padding-right: 6px;\n  }\n  #tab-steamgifts > *, #tab-sg_discounts > * {\n    flex-shrink: 0;\n  }\n  #tab-sg_discounts .card:last-child {\n    min-height: 280px;\n  }\n\n\n  /* ===== FIX SELECT & INPUT WIDTHS IN STEAMGIFTS GRIDS (v27) ===== */\n  #tab-sg_discounts input[type="text"],\n  #tab-sg_discounts input[type="number"],\n  #tab-sg_discounts select,\n  #tab-steamgifts input[type="text"],\n  #tab-steamgifts input[type="number"],\n  #tab-steamgifts input[type="password"],\n  #tab-steamgifts select {\n    width: 100%;\n    min-width: 0;\n    box-sizing: border-box;\n  }\n  #tab-sg_discounts .card > div[style*="grid"] > div,\n  #tab-steamgifts .card > div[style*="grid"] > div {\n    min-width: 0;\n  }\n  #sgd-region {\n    min-width: 118px;\n    padding: 6px 8px;\n    font-weight: 600;\n  }\n\n\n  /* ===== LUXURY UNIVERSAL GLASS & TOPOGRAPHY SYSTEM (v33) ===== */\n  :root {\n    --lux-accent: #e2c792;\n    --lux-accent-soft: rgba(226, 199, 146, 0.14);\n    --lux-border: rgba(255, 255, 255, 0.11);\n    --lux-border-strong: rgba(255, 255, 255, 0.22);\n    --lux-glass-sidebar: rgba(11, 11, 15, 0.62);\n    --lux-glass-panel: rgba(12, 12, 16, 0.54);\n    --lux-glass-card: rgba(18, 18, 24, 0.64);\n    --lux-glass-card2: rgba(10, 10, 14, 0.72);\n    --lux-btn-text: #09090b;\n  }\n  #topo-bg-canvas {\n    position: fixed;\n    inset: 0;\n    width: 100vw;\n    height: 100vh;\n    z-index: 0;\n    pointer-events: none;\n    display: none;\n  }\n  body.topo-anim-on #topo-bg-canvas {\n    display: block;\n  }\n  body.lux-ui .sidebar,\n  body.lux-ui .main {\n    position: relative;\n    z-index: 1;\n  }\n  body.lux-ui {\n    background: var(--bg-main) !important;\n    color: #f4f4f5;\n  }\n  body.lux-ui .sidebar {\n    background: var(--lux-glass-sidebar) !important;\n    backdrop-filter: blur(13px) saturate(120%);\n    border-right: 1px solid var(--lux-border) !important;\n    box-shadow: 4px 0 30px rgba(0, 0, 0, 0.48);\n  }\n  body.lux-ui .brand-card {\n    padding: 1px !important;\n    background: var(--grad-border) !important;\n    border-radius: 14px;\n    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);\n  }\n  body.lux-ui .brand-inner {\n    background: rgba(12, 12, 16, 0.78) !important;\n    backdrop-filter: blur(10px);\n    border-radius: 13px;\n  }\n  body.lux-ui .brand-avatar {\n    border: 1.5px solid var(--lux-accent) !important;\n    box-shadow: 0 0 14px var(--lux-accent-soft) !important;\n  }\n  body.lux-ui .brand-info .author {\n    color: var(--lux-accent) !important;\n    letter-spacing: 0.4px;\n  }\n  body.lux-ui .nav-btn {\n    color: #a1a1aa;\n    border-radius: 9px;\n    border: 1px solid transparent;\n  }\n  body.lux-ui .nav-btn:hover {\n    background: rgba(255, 255, 255, 0.06) !important;\n    border-color: rgba(255, 255, 255, 0.08);\n    color: #fafafa;\n  }\n  body.lux-ui .nav-btn.active {\n    background: linear-gradient(90deg, rgba(255, 255, 255, 0.10) 0%, var(--lux-accent-soft) 100%) !important;\n    border-color: var(--lux-border-strong) !important;\n    color: #ffffff !important;\n    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.12) !important;\n  }\n  body.lux-ui .neon-frame {\n    padding: 1px !important;\n    border-radius: 16px;\n    background: var(--grad-border) !important;\n    box-shadow: 0 14px 40px rgba(0, 0, 0, 0.48);\n  }\n  body.lux-ui .neon-inner {\n    background: var(--lux-glass-panel) !important;\n    backdrop-filter: blur(11px) saturate(115%);\n    border-radius: 15px;\n  }\n  body.lux-ui .card,\n  body.lux-ui .chart-box,\n  body.lux-ui .sales-table-wrap {\n    background: linear-gradient(165deg, var(--lux-glass-card) 0%, var(--lux-glass-card2) 100%) !important;\n    backdrop-filter: blur(12px) saturate(115%);\n    border: 1px solid var(--lux-border) !important;\n    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.40), inset 0 1px 0 rgba(255, 255, 255, 0.07) !important;\n    border-radius: 14px;\n  }\n  body.lux-ui .switch-card,\n  body.lux-ui .stat-card,\n  body.lux-ui .theme-card,\n  body.lux-ui .trans-col,\n  body.lux-ui .kw-rule-card,\n  body.lux-ui .bg-controls-row {\n    background: rgba(15, 15, 20, 0.58) !important;\n    backdrop-filter: blur(10px);\n    border: 1px solid var(--lux-border) !important;\n    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.05);\n  }\n  body.lux-ui .theme-card.active {\n    border-color: var(--lux-accent) !important;\n    box-shadow: 0 0 18px var(--lux-accent-soft) !important;\n  }\n  body.lux-ui input[type="text"],\n  body.lux-ui input[type="number"],\n  body.lux-ui input[type="password"],\n  body.lux-ui select,\n  body.lux-ui textarea {\n    background: rgba(8, 8, 12, 0.72) !important;\n    border: 1px solid rgba(255, 255, 255, 0.12) !important;\n    color: #f4f4f5 !important;\n    border-radius: 9px;\n  }\n  body.lux-ui input:focus,\n  body.lux-ui select:focus,\n  body.lux-ui textarea:focus {\n    border-color: var(--lux-accent) !important;\n    box-shadow: 0 0 0 2px var(--lux-accent-soft) !important;\n    outline: none;\n  }\n  body.lux-ui .btn-grad {\n    background: var(--grad-main) !important;\n    color: var(--lux-btn-text) !important;\n    font-weight: 700;\n    letter-spacing: 0.2px;\n    border: 1px solid rgba(255, 255, 255, 0.35) !important;\n    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.55) !important;\n  }\n  body.lux-ui .btn-grad:hover {\n    filter: brightness(1.07);\n    transform: translateY(-1px);\n  }\n  body.lux-ui .btn-dark {\n    background: rgba(255, 255, 255, 0.06) !important;\n    border: 1px solid rgba(255, 255, 255, 0.13) !important;\n    color: #e4e4e7 !important;\n    backdrop-filter: blur(6px);\n  }\n  body.lux-ui .btn-dark:hover {\n    background: rgba(255, 255, 255, 0.12) !important;\n    border-color: rgba(255, 255, 255, 0.24) !important;\n  }\n  body.lux-ui .header-row h2 {\n    font-weight: 700;\n    letter-spacing: -0.2px;\n    color: #fafafa;\n  }\n  body.lux-ui .section-title {\n    color: var(--lux-accent) !important;\n    letter-spacing: 0.7px;\n    text-transform: uppercase;\n    font-size: 11px;\n  }\n  body.lux-ui .console-box,\n  body.lux-ui #log-output {\n    background: rgba(7, 7, 10, 0.66) !important;\n    border: 1px solid rgba(255, 255, 255, 0.08) !important;\n  }\n  body.lux-ui .sales-tbl th {\n    color: var(--lux-accent) !important;\n    border-bottom: 1px solid rgba(255, 255, 255, 0.10) !important;\n  }\n  body.lux-ui .bar-fill {\n    background: var(--grad-main) !important;\n    box-shadow: 0 0 12px var(--lux-accent-soft);\n  }\n  body.lux-ui .bar-fill.zero {\n    background: rgba(255, 255, 255, 0.10) !important;\n    box-shadow: none;\n  }\n  body.lux-ui ::-webkit-scrollbar-thumb {\n    background: rgba(255, 255, 255, 0.18) !important;\n  }\n  .chart-mode-pills {\n    display: inline-flex;\n    background: rgba(0, 0, 0, 0.35);\n    border: 1px solid rgba(255, 255, 255, 0.10);\n    border-radius: 8px;\n    padding: 2px;\n    gap: 2px;\n  }\n  .chart-mode-pill {\n    background: transparent;\n    border: none;\n    color: #9ca3af;\n    font-size: 11px;\n    font-weight: 600;\n    padding: 4px 10px;\n    border-radius: 6px;\n    cursor: pointer;\n    transition: all 0.15s;\n  }\n  .chart-mode-pill.active {\n    background: rgba(255, 255, 255, 0.13);\n    color: #fff;\n  }\n  .s-sub {\n    font-size: 11px;\n    color: #9ca3af;\n    margin-top: 3px;\n  }\n\n\n  /* Compact Language Switcher in Sidebar */\n  .lang-bar {\n    display: flex;\n    gap: 4px;\n    margin-top: 8px;\n    padding: 3px;\n    background: rgba(255, 255, 255, 0.04);\n    border: 1px solid rgba(255, 255, 255, 0.09);\n    border-radius: 9px;\n  }\n  .lang-pill {\n    flex: 1;\n    background: transparent;\n    border: 1px solid transparent;\n    color: #9ca3af;\n    font-size: 11px;\n    font-weight: 700;\n    padding: 4px 0;\n    border-radius: 6px;\n    cursor: pointer;\n    transition: all 0.15s ease;\n    letter-spacing: 0.04em;\n  }\n  .lang-pill:hover {\n    color: #fff;\n    background: rgba(255, 255, 255, 0.06);\n  }\n  .lang-pill.active {\n    background: rgba(255, 255, 255, 0.13);\n    border-color: rgba(255, 255, 255, 0.22);\n    color: #fff;\n  }\n\n</style>\n</head>\n<body>\n<canvas id="topo-bg-canvas"></canvas>\n\n<div class="sidebar">\n  <div class="brand-card" style="position:relative;">\n      <button class="priv-btn" id="priv-btn" title="Режим приватности (размыть баланс и ники)" onclick="togglePrivacy()"><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg></button>\n    <div class="brand-inner">\n      <div class="brand-avatar" style="width:46px;height:46px;border-radius:50%;background:radial-gradient(circle at 30% 30%, #1c1c24, #09090c);flex-shrink:0;display:flex;align-items:center;justify-content:center;overflow:hidden;">\n        <svg viewBox="0 0 64 64" width="38" height="38" fill="none" xmlns="http://www.w3.org/2000/svg">\n          <polygon points="32,4 60,32 32,60 4,32" fill="#14141a" stroke="#e2c792" stroke-width="2.4"/>\n          <polygon points="32,12 38,26 52,32 38,38 32,52 26,38 12,32 26,26" fill="url(#fcGoldGrad)"/>\n          <circle cx="32" cy="32" r="6" fill="#0b0b0f" stroke="#f4f4f5" stroke-width="2"/>\n          <defs>\n            <linearGradient id="fcGoldGrad" x1="12" y1="12" x2="52" y2="52" gradientUnits="userSpaceOnUse">\n              <stop offset="0%" stop-color="#f4f4f5"/>\n              <stop offset="50%" stop-color="#e2c792"/>\n              <stop offset="100%" stop-color="#b89452"/>\n            </linearGradient>\n          </defs>\n        </svg>\n      </div>\n      <div class="brand-info">\n        <h1>FunPay Cardinal</h1>\n        <a class="author" href="https://github.com/smazanny" onclick="event.preventDefault(); pywebview.api.open_external_url(\'https://github.com/smazanny\');" style="display:inline-block; text-decoration:none; cursor:pointer;" title="Открыть GitHub автора">by smazanny ↗</a>\n        <div class="status-pill">\n          <span id="status-dot" class="dot"></span>\n          <span id="status-text">Остановлен</span>\n        </div>\n      </div>\n    </div>\n  </div>\n\n  <div class="nav">\n    <div class="nav-group">Основное</div>\n    <button class="nav-btn active" onclick="switchTab(\'console\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg></span> Консоль и логи</button>\n    <button class="nav-btn" onclick="switchTab(\'dashboard\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg></span> Продажи и прибыль</button>\n\n    <div class="nav-group">Торговля</div>\n    <button class="nav-btn" onclick="switchTab(\'lots\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/></svg></span> Лоты и цены</button>\n    <button class="nav-btn" onclick="switchTab(\'translator\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg></span> Переводчик лотов</button>\n\n    <div class="nav-group">Автоматизация</div>\n    <button class="nav-btn" onclick="switchTab(\'autoresponse\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="10" rx="2"/><circle cx="12" cy="5" r="2"/><path d="M12 7v4"/><line x1="8" y1="16" x2="8" y2="16"/><line x1="16" y1="16" x2="16" y2="16"/></svg></span> Автоответ</button>\n    <button class="nav-btn" onclick="switchTab(\'autodelivery\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg></span> Автовыдача и товары</button>\n    <button class="nav-btn" onclick="switchTab(\'messages\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg></span> Приветствие и отзывы</button>\n    <button class="nav-btn" onclick="switchTab(\'templates_bl\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg></span> Заготовки и ЧС</button>\n\n    <div class="nav-group">Система и стиль</div>\n    <button class="nav-btn" onclick="switchTab(\'themes\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><circle cx="13.5" cy="6.5" r=".5"/><circle cx="17.5" cy="10.5" r=".5"/><circle cx="8.5" cy="7.5" r=".5"/><circle cx="6.5" cy="12.5" r=".5"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"/></svg></span> Темы оформления</button>\n    <button class="nav-btn" onclick="switchTab(\'globals\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg></span> Переключатели</button>\n    <button class="nav-btn" onclick="switchTab(\'notifications\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg></span> Уведомления и вид</button>\n    <button class="nav-btn" onclick="switchTab(\'system\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg></span> Прокси и юзеры</button>\n    <button class="nav-btn" onclick="switchTab(\'plugins\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg></span> Плагины</button>\n    <button class="nav-btn" onclick="switchTab(\'configs\', this)"><span class="nav-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg></span> Все конфиги (.cfg)</button>\n  </div>\n\n  <div class="bot-controls">\n    <button class="btn btn-grad w-full" onclick="pywebview.api.start_bot()"><svg viewBox="0 0 24 24" fill="currentColor"><polygon points="6 4 20 12 6 20 6 4"/></svg> Запустить бота</button>\n    <div class="ctrl-row">\n      <button class="btn btn-dark w-full" onclick="pywebview.api.restart_bot()"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg> Рестарт</button>\n      <button class="btn btn-danger w-full" onclick="pywebview.api.stop_bot()"><svg viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="6" width="12" height="12" rx="2"/></svg> Стоп</button>\n    </div>\n    <div class="ctrl-row">\n      <button class="btn btn-dark btn-sm w-full" onclick="pywebview.api.hide_to_tray()">В трей</button>\n      <button class="btn btn-dark btn-sm w-full" onclick="pywebview.api.quit_app()">Выход</button>\n    </div>\n    <div class="lang-bar" title="Язык интерфейса / Interface Language / Мова інтерфейсу">\n      <button class="lang-pill active" id="lang-btn-ru" onclick="setGuiLang(\'ru\', true)">RU</button>\n      <button class="lang-pill" id="lang-btn-en" onclick="setGuiLang(\'en\', true)">EN</button>\n      <button class="lang-pill" id="lang-btn-uk" onclick="setGuiLang(\'uk\', true)">UK</button>\n    </div>\n    <div class="footer-credit" style="letter-spacing:0.08em; text-transform:uppercase; font-size:10px; opacity:0.65;">FunPay Cardinal GUI • v1.2</div>\n  </div>\n</div>\n\n<div class="main">\n  <!-- 1. CONSOLE -->\n  <div id="tab-console" class="tab-view active">\n    <div class="header-row">\n      <h2>Консоль и логи</h2>\n      <div style="display:flex; gap:10px; align-items:center;">\n        <label style="font-size:12.5px; color:#9ca3af; display:flex; align-items:center; gap:6px; cursor:pointer;">\n          <input type="checkbox" id="autoscroll" checked> Автопрокрутка\n        </label>\n        <button class="btn btn-dark btn-sm" onclick="clearLogs()">Очистить</button>\n      </div>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner" style="padding:10px;">\n        <div id="log-output"></div>\n      </div>\n    </div>\n  </div>\n\n\n  <!-- 1.5 DASHBOARD -->\n  <div id="tab-dashboard" class="tab-view">\n    <div class="header-row">\n      <h2>Продажи и прибыль</h2>\n      <div style="display:flex; gap:8px; align-items:center;">\n        <select id="withdraw-fee-sel" onchange="saveWithdrawFee()" title="Комиссия на вывод с FunPay" style="width:auto; padding:6px 10px; font-size:12px;">\n          <option value="0">Вывод: 0%</option>\n          <option value="2">Вывод: 2%</option>\n          <option value="3" selected>Вывод: 3%</option>\n          <option value="4">Вывод: 4%</option>\n          <option value="5">Вывод: 5%</option>\n          <option value="6">Вывод: 6%</option>\n        </select>\n        <button class="btn btn-dark btn-sm" onclick="exportSalesCSV()">Экспорт (.csv)</button>\n        <button class="btn btn-dark btn-sm" onclick="toggleManualOrder()">+ Заказ вручную</button>\n        <button class="btn btn-grad btn-sm" id="btn-dash-sync" onclick="syncAndLoadDashboard()">Обновить с FunPay</button>\n      </div>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <div class="stats-row">\n          <div class="stat-card">\n            <div class="s-lbl">Баланс FunPay</div>\n            <div class="s-val cyan priv" id="st-balance">—</div>\n            <div class="s-sub" id="st-orders-cnt">Заказов: 0</div>\n          </div>\n          <div class="stat-card">\n            <div class="s-lbl">Сегодня</div>\n            <div class="s-val green" id="st-today">0 ₽</div>\n            <div class="s-sub" id="st-today-sub">Чистыми: —</div>\n          </div>\n          <div class="stat-card">\n            <div class="s-lbl">За 7 дней</div>\n            <div class="s-val gold" id="st-week">0 ₽</div>\n            <div class="s-sub" id="st-week-sub">Чистыми: —</div>\n          </div>\n          <div class="stat-card">\n            <div class="s-lbl">За 30 дней</div>\n            <div class="s-val" id="st-month">0 ₽</div>\n            <div class="s-sub" id="st-month-sub">Чистыми: —</div>\n          </div>\n        </div>\n\n        <div class="chart-box">\n          <div class="chart-header">\n            <div style="display:flex; align-items:center; gap:12px;">\n              <div class="section-title" style="margin:0;" id="chart-title-lbl">График продаж по дням (14 дней)</div>\n              <div class="chart-mode-pills">\n                <button class="chart-mode-pill active" id="pill-mode-rev" onclick="setChartMode(\'revenue\')">Выручка</button>\n                <button class="chart-mode-pill" id="pill-mode-prof" onclick="setChartMode(\'profit\')">Чистая прибыль</button>\n              </div>\n            </div>\n            <span id="chart-total-14" style="font-size:12px; color:#d4d4d8; font-weight:600;"></span>\n          </div>\n          <div class="chart-bars" id="profit-chart"></div>\n        </div>\n\n        <div id="manual-order-box" style="display:none; background:rgba(16,16,22,0.72); border:1px solid rgba(255,255,255,0.14); border-radius:12px; padding:12px; margin-bottom:12px;">\n          <div style="display:grid; grid-template-columns: 1.5fr 1fr 0.8fr 0.8fr auto; gap:8px; align-items:end;">\n            <div class="field-group" style="margin:0;"><label>Лот / Игра</label><input type="text" id="mo-lot" placeholder="Название игры"></div>\n            <div class="field-group" style="margin:0;"><label>Покупатель</label><input type="text" id="mo-buyer" placeholder="Ник"></div>\n            <div class="field-group" style="margin:0;"><label>Продажа (₽)</label><input type="text" id="mo-sale" placeholder="500"></div>\n            <div class="field-group" style="margin:0;"><label>Закупка (₽)</label><input type="text" id="mo-cost" placeholder="250"></div>\n            <button class="btn btn-grad btn-sm" onclick="submitManualOrder()">Добавить</button>\n          </div>\n        </div>\n\n        <div class="sales-table-wrap">\n          <table class="sales-tbl">\n            <thead>\n              <tr>\n                <th>Дата</th>\n                <th>Заказ / Покупатель</th>\n                <th>Лот</th>\n                <th>Продажа</th>\n                <th>Закупка (₽)</th>\n                <th>Прибыль</th>\n                <th></th>\n              </tr>\n            </thead>\n            <tbody id="sales-tbody"></tbody>\n          </table>\n        </div>\n      </div>\n    </div>\n  </div>\n\n\n  <!-- 1.6 LOTS & BULK PRICES -->\n  <div id="tab-lots" class="tab-view">\n    <div class="header-row">\n      <h2>Массовое изменение цен и экспорт лотов</h2>\n      <div style="display:flex; gap:8px;">\n        <button class="btn btn-dark btn-sm" onclick="exportLots(\'json\')">💾 Бэкап (.json)</button>\n        <button class="btn btn-dark btn-sm" onclick="exportLots(\'csv\')">📊 Экспорт (.csv)</button>\n        <button class="btn btn-grad btn-sm" onclick="loadLotsFromFunPay()">🔄 Загрузить лоты с FunPay</button>\n      </div>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <div class="bulk-bar">\n          <input type="text" id="lots-search" placeholder="Поиск игры / лота..." style="width:200px;" oninput="renderLotsTable()">\n          <select id="bulk-mode">\n            <option value="add_rub">Прибавить / убавить (₽)</option>\n            <option value="pct">Изменить на (%)</option>\n            <option value="set_rub">Установить точную цену (₽)</option>\n          </select>\n          <input type="text" id="bulk-val" placeholder="Напр. 50 или -10" style="width:130px;">\n          <button class="btn btn-grad btn-sm" id="btn-apply-bulk" onclick="applyBulkPrices()">⚡ Применить цену</button>\n          <button class="btn btn-dark btn-sm" onclick="bulkLotAction(\'enable\')" title="Включить выбранные лоты">✅ Вкл</button>\n          <button class="btn btn-dark btn-sm" onclick="bulkLotAction(\'disable\')" title="Скрыть/выключить выбранные лоты">⏸️ Скрыть</button>\n          <button class="btn btn-danger btn-sm" onclick="bulkLotAction(\'delete\')" title="Удалить выбранные лоты">🗑️ Удалить</button>\n          <span id="lots-status" style="font-size:12px; color:#c084fc; margin-left:auto;">Нажми «Загрузить лоты с FunPay»</span>\n        </div>\n\n        <div class="clone-box">\n          <div style="display:flex; gap:8px; align-items:center;">\n            <span style="font-size:12.5px; font-weight:700; color:#38bdf8; white-space:nowrap;">🧬 Клонирование лота:</span>\n            <input type="text" id="clone-url" placeholder="Вставь ссылку на любой лот FunPay (https://funpay.com/lots/offer?id=...)" style="flex:1; padding:7px 10px;">\n            <button class="btn btn-grad btn-sm" id="btn-clone-fetch" onclick="fetchCloneLot()">Вытянуть данные</button>\n          </div>\n          <div id="clone-result" style="display:none; margin-top:10px; border-top:1px solid rgba(56,189,248,0.2); padding-top:10px;">\n            <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px;">\n              <div>\n                <div style="display:flex; justify-content:space-between; margin-bottom:4px;">\n                  <label style="font-size:11.5px; color:#9ca3af;">Название лота:</label>\n                  <button class="btn btn-dark btn-sm" style="padding:2px 7px;" onclick="copyField(\'cl-title\')">📋</button>\n                </div>\n                <input type="text" id="cl-title">\n              </div>\n              <div>\n                <div style="display:flex; justify-content:space-between; margin-bottom:4px;">\n                  <label style="font-size:11.5px; color:#9ca3af;">Цена / Категория:</label>\n                  <button class="btn btn-dark btn-sm" style="padding:2px 7px;" onclick="sendCloneToTranslator()">🌍 В переводчик</button>\n                </div>\n                <input type="text" id="cl-meta" readonly>\n              </div>\n            </div>\n            <div style="margin-top:8px;">\n              <div style="display:flex; justify-content:space-between; margin-bottom:4px;">\n                <label style="font-size:11.5px; color:#9ca3af;">Описание лота:</label>\n                <button class="btn btn-dark btn-sm" style="padding:2px 7px;" onclick="copyField(\'cl-desc\')">📋 Копировать описание</button>\n              </div>\n              <textarea id="cl-desc" style="min-height:90px;"></textarea>\n            </div>\n          </div>\n        </div>\n\n        <div class="sales-table-wrap">\n          <table class="sales-tbl">\n            <thead>\n              <tr>\n                <th style="width:34px;"><input type="checkbox" id="lots-check-all" onchange="toggleAllLots(this.checked)"></th>\n                <th>Категория</th>\n                <th>Название лота</th>\n                <th style="width:120px;">Цена</th>\n              </tr>\n            </thead>\n            <tbody id="lots-tbody">\n              <tr><td colspan="4" style="text-align:center; color:#9ca3af; padding:24px;">Лоты ещё не загружены. Нажми «Загрузить лоты с FunPay» сверху.</td></tr>\n            </tbody>\n          </table>\n        </div>\n      </div>\n    </div>\n  </div>\n\n\n  <!-- 1.65 STEAMGIFTS PRICE SYNC -->\n  <div id="tab-steamgifts" class="tab-view">\n    <div class="header">\n      <h1>🎁 SteamGifts.ru — Автосинхронизация цен (Белый список)</h1>\n      <div style="display:flex; gap:8px;">\n        <button class="btn btn-dark btn-sm" onclick="sgCheckBalance()">🔑 Проверить токен / баланс</button>\n        <button class="btn btn-grad btn-sm" id="btn-sg-sync-all" onclick="sgSyncAll()">🔄 Синхронизировать цены сейчас</button>\n      </div>\n    </div>\n\n    <div class="card" style="margin-bottom:14px;">\n      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">\n        <div style="font-weight:700; color:#c084fc;">⚙️ Настройки API и наценки</div>\n        <div id="sg-balance-badge" style="font-size:12px; color:#9ca3af;">Баланс: не проверен</div>\n      </div>\n\n      <div style="display:grid; grid-template-columns: 2fr 1fr 1fr; gap:10px; margin-bottom:10px;">\n        <div>\n          <label style="font-size:11.5px; color:#9ca3af; display:block; margin-bottom:4px;">Partner API Token (Bearer)</label>\n          <input type="password" id="sg-token" placeholder="Вставь токен из кабинета steamgifts.ru">\n        </div>\n        <div>\n          <label style="font-size:11.5px; color:#9ca3af; display:block; margin-bottom:4px;">Режим доставки по умолчанию</label>\n          <select id="sg-delivery-method">\n            <option value="legacy">legacy (Стандартный по регионам)</option>\n            <option value="replay">replay (Универсальная цена)</option>\n          </select>\n        </div>\n        <div>\n          <label style="font-size:11.5px; color:#9ca3af; display:block; margin-bottom:4px;">Округление цены FunPay</label>\n          <select id="sg-round-mode">\n            <option value="ceil1">До целого (1 ₽)</option>\n            <option value="ceil10">До десятков (10 ₽)</option>\n            <option value="end9">Красиво до ...9 ₽</option>\n            <option value="none">Без округления</option>\n          </select>\n        </div>\n      </div>\n\n      <div style="display:grid; grid-template-columns: repeat(4, 1fr); gap:10px; margin-bottom:10px;">\n        <div>\n          <label style="font-size:11.5px; color:#9ca3af; display:block; margin-bottom:4px;">Наценка + ₽ (фикс)</label>\n          <input type="number" id="sg-markup-rub" value="250">\n        </div>\n        <div>\n          <label style="font-size:11.5px; color:#9ca3af; display:block; margin-bottom:4px;">Наценка + %</label>\n          <input type="number" id="sg-markup-pct" value="0">\n        </div>\n        <div>\n          <label style="font-size:11.5px; color:#9ca3af; display:block; margin-bottom:4px;">Учёт комиссии (%)</label>\n          <input type="number" id="sg-fee-pct" value="3" title="Например, 3% на вывод (в FunPay вводится цена на руки)">\n        </div>\n        <div>\n          <label style="font-size:11.5px; color:#9ca3af; display:block; margin-bottom:4px;">Автосинхрон (мин)</label>\n          <input type="number" id="sg-interval" value="30" min="5">\n        </div>\n      </div>\n\n      <div style="margin-bottom:10px; padding:10px; border-radius:10px; background:rgba(0,0,0,0.22); border:1px solid rgba(168,85,247,0.22);">\n        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">\n          <label style="display:flex; align-items:center; gap:7px; cursor:pointer; font-size:12.5px; font-weight:700; color:#fbbf24;">\n            <input type="checkbox" id="sg-use-tiers" checked> Лесенка наценки по цене игры на SteamGifts (вместо фикс. +₽)\n          </label>\n          <span style="font-size:11px; color:#94a3b8;">Формат строки: ОТ-ДО: НАЦЕНКА</span>\n        </div>\n        <textarea id="sg-tiers-text" style="width:100%; height:76px; font-size:12px; padding:6px 8px; font-family:Consolas, monospace; line-height:1.35; resize:vertical;"></textarea>\n      </div>\n\n      <div style="display:flex; flex-wrap:wrap; gap:16px; align-items:center; justify-content:space-between;">\n        <div style="display:flex; flex-wrap:wrap; gap:14px; align-items:center; font-size:12.5px;">\n          <label style="display:flex; align-items:center; gap:6px; cursor:pointer;">\n            <input type="checkbox" id="sg-auto-sync"> Автосинхронизация в фоне\n          </label>\n          <label style="display:flex; align-items:center; gap:6px; cursor:pointer;">\n            <input type="checkbox" id="sg-disable-unavail"> Выключать лот FP, если нет в наличии\n          </label>\n          <label style="display:flex; align-items:center; gap:6px; cursor:pointer;">\n            <input type="checkbox" id="sg-enable-avail"> Включать обратно, когда появится\n          </label>\n        </div>\n        <button class="btn btn-grad btn-sm" onclick="sgSaveSettings()">💾 Сохранить настройки</button>\n      </div>\n    </div>\n\n    <div class="card" style="margin-bottom:14px;">\n      <div style="font-weight:700; color:#4ade80; margin-bottom:8px;">➕ Привязать лот FunPay к товару SteamGifts (обновляются ТОЛЬКО добавленные сюда лоты)</div>\n      <div style="display:grid; grid-template-columns: 2fr 1.6fr 0.8fr 0.9fr 0.9fr; gap:8px; margin-bottom:8px;">\n        <div>\n          <label style="font-size:11px; color:#9ca3af; display:block; margin-bottom:3px;">Твой лот FunPay (или ID вручную)</label>\n          <div style="display:flex; gap:4px;">\n            <select id="sg-fp-lot-select" style="flex:1;" onchange="sgOnSelectFpLot()">\n              <option value="">-- Выбери лот (или нажми 🔄) --</option>\n            </select>\n            <button class="btn btn-dark btn-sm" title="Загрузить список твоих лотов с FunPay" onclick="sgLoadFpLots()">🔄</button>\n          </div>\n          <input type="text" id="sg-fp-lot-id" placeholder="ID лота FunPay (например 60695167)" style="margin-top:4px; font-size:11.5px; padding:4px 8px;">\n        </div>\n\n        <div>\n          <label style="font-size:11px; color:#9ca3af; display:block; margin-bottom:3px;">Поиск игры на SteamGifts.ru</label>\n          <div style="display:flex; gap:4px;">\n            <input type="text" id="sg-search-q" placeholder="Название игры..." onkeydown="if(event.key===\'Enter\') sgSearchProducts()">\n            <button class="btn btn-dark btn-sm" onclick="sgSearchProducts()">🔍</button>\n          </div>\n          <div style="display:flex; gap:4px; margin-top:4px;">\n            <select id="sg-id-type" style="width:92px; font-size:11.5px; padding:4px;">\n              <option value="package">package_id</option>\n              <option value="bundle">bundle_id</option>\n            </select>\n            <input type="text" id="sg-prod-id" placeholder="ID товара SG" style="flex:1; font-size:11.5px; padding:4px 8px;">\n          </div>\n        </div>\n\n        <div>\n          <label style="font-size:11px; color:#9ca3af; display:block; margin-bottom:3px;">Регион SG</label>\n          <select id="sg-region">\n            <option value="RU">RU</option>\n            <option value="KZ">KZ</option>\n            <option value="UA">UA</option>\n            <option value="CIS">CIS</option>\n            <option value="TR">TR</option>\n            <option value="EU">EU</option>\n            <option value="AR">AR</option>\n            <option value="US">US</option>\n          </select>\n        </div>\n\n        <div>\n          <label style="font-size:11px; color:#9ca3af; display:block; margin-bottom:3px;">Режим</label>\n          <select id="sg-item-method">\n            <option value="default">По умолч.</option>\n            <option value="legacy">legacy</option>\n            <option value="replay">replay</option>\n          </select>\n        </div>\n\n        <div>\n          <label style="font-size:11px; color:#9ca3af; display:block; margin-bottom:3px;">Своя +₽ (опц.)</label>\n          <input type="number" id="sg-item-markup" placeholder="Общая">\n          <button class="btn btn-grad btn-sm" style="width:100%; margin-top:4px;" onclick="sgAddMapping()">✅ Привязать</button>\n        </div>\n      </div>\n\n      <input type="hidden" id="sg-prod-name" value="">\n      <div id="sg-search-results" style="display:none; max-height:170px; overflow-y:auto; background:rgba(0,0,0,0.28); border:1px solid rgba(139,92,246,0.3); border-radius:8px; padding:6px; margin-top:6px;"></div>\n    </div>\n\n    <div class="card">\n      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">\n        <div style="display:flex; align-items:center; gap:10px;"><div style="font-weight:700;">📋 Привязанные лоты (<span id="sg-map-count">0</span>)</div><button class="btn btn-dark btn-sm" style="padding:3px 9px; font-size:11px;" onclick="sgPruneDeleted()" title="Удалить из списка лоты, которых больше нет на FunPay">Очистить удалённые</button><button class="btn btn-dark btn-sm" id="btn-sg-fix-lots" style="padding:3px 9px; font-size:11px; border-color:rgba(251,191,36,0.45); color:#fbbf24;" onclick="sgFixAmountAndEditions()" title="Проставить наличие 99 шт. и исправить «Тип издания» (Deluxe/Ultimate/Gold и т.д.) у всех привязанных лотов без пересоздания">Починить 99 шт. и издания</button></div>\n        <div id="sg-sync-status" style="font-size:12px; color:#9ca3af;">Остальные твои лоты FunPay не затрагиваются</div>\n      </div>\n      <div style="max-height:320px; overflow-y:auto;">\n        <table class="tbl" style="width:100%; font-size:12px;">\n          <thead>\n            <tr>\n              <th>Лот FunPay</th>\n              <th>Товар SteamGifts</th>\n              <th>Регион / Режим</th>\n              <th>Цена SG</th>\n              <th>Цена FP</th>\n              <th>Статус</th>\n              <th>Действия</th>\n            </tr>\n          </thead>\n          <tbody id="sg-mappings-body">\n            <tr><td colspan="7" style="text-align:center; color:#9ca3af; padding:16px;">Пока нет привязанных лотов. Добавь нужные лоты выше.</td></tr>\n          </tbody>\n        </table>\n      </div>\n    </div>\n  </div>\n\n\n  <!-- 1.68 STEAMGIFTS DISCOUNTS MASS PUBLISHER -->\n  <div id="tab-sg_discounts" class="tab-view">\n    <div class="header">\n      <h1>Скидки SteamGifts → Массовое выставление лотов</h1>\n      <div style="display:flex; gap:8px;">\n        <button class="btn btn-dark btn-sm" onclick="sgdLoadDonorLots()">Обновить мои лоты</button>\n        <button class="btn btn-grad btn-sm" id="btn-sgd-fetch" onclick="sgdFetchDiscounts()">Загрузить скидки SteamGifts</button>\n      </div>\n    </div>\n\n    <div style="display:grid; grid-template-columns: 1.15fr 1fr; gap:12px; margin-bottom:12px;">\n      <!-- LEFT: FILTERS & DONOR -->\n      <div class="card" style="padding:13px;">\n        <div style="font-weight:700; color:#c084fc; margin-bottom:8px; font-size:12.5px; text-transform:uppercase; letter-spacing:0.05em;">Фильтры скидок и категория FunPay</div>\n        <div style="display:grid; grid-template-columns: 1.55fr 0.85fr 1fr 0.9fr; gap:8px; margin-bottom:8px;">\n          <div>\n            <label style="font-size:11px; color:#94a3b8; display:block; margin-bottom:3px;">Регион SG</label>\n            <select id="sgd-region" onchange="sgdRecalcPreview()">\n              <option value="RU">RU (Россия)</option>\n              <option value="KZ">KZ (Казахстан)</option>\n              <option value="UA">UA (Украина)</option>\n              <option value="CIS">CIS (СНГ)</option>\n              <option value="TR">TR (Турция)</option>\n              <option value="EU">EU (Европа)</option>\n            </select>\n          </div>\n          <div>\n            <label style="font-size:11px; color:#94a3b8; display:block; margin-bottom:3px;">Мин. скидка %</label>\n            <input type="number" id="sgd-min-disc" value="20" min="1" max="99">\n          </div>\n          <div>\n            <label style="font-size:11px; color:#94a3b8; display:block; margin-bottom:3px;">Макс. цена SG (₽)</label>\n            <input type="number" id="sgd-max-price" value="2500" placeholder="Любая">\n          </div>\n          <div>\n            <label style="font-size:11px; color:#94a3b8; display:block; margin-bottom:3px;">Страница (по 50)</label>\n            <input type="number" id="sgd-page" value="1" min="1">\n          </div>\n        </div>\n\n        <div style="display:grid; grid-template-columns: 1.4fr 1fr; gap:8px; margin-bottom:8px;">\n          <div>\n            <label style="font-size:11px; color:#94a3b8; display:block; margin-bottom:3px;">Лот-донор FunPay (копирует раздел, регион и поля формы)</label>\n            <select id="sgd-donor-lot">\n              <option value="">-- Загрузи свои лоты сверху --</option>\n            </select>\n          </div>\n          <div>\n            <label style="font-size:11px; color:#94a3b8; display:block; margin-bottom:3px;">Поиск по названию (опц.)</label>\n            <input type="text" id="sgd-search" placeholder="Например: Resident, Dark..." onkeydown="if(event.key===\'Enter\') sgdFetchDiscounts()">\n          </div>\n        </div>\n\n        <div style="display:flex; flex-wrap:wrap; gap:14px; font-size:12px; color:#cbd5e1;">\n          <label style="display:flex; align-items:center; gap:6px; cursor:pointer;"><input type="checkbox" id="sgd-only-ru" checked> Только с русским языком</label>\n          <label style="display:flex; align-items:center; gap:6px; cursor:pointer;"><input type="checkbox" id="sgd-auto-en" checked> Автоперевод RU → EN</label>\n          <label style="display:flex; align-items:center; gap:6px; cursor:pointer;"><input type="checkbox" id="sgd-auto-sync" checked> Добавить в автосинхрон SG</label>\n          <label style="display:flex; align-items:center; gap:6px; cursor:pointer;"><input type="checkbox" id="sgd-skip-dups" checked> Пропускать уже выставленные</label>\n          <label style="display:flex; align-items:center; gap:6px; cursor:pointer; color:#fbbf24; font-weight:600;" title="Если у тебя уже есть гифт-лот в разделе «Ключи <Игра>», выставит туда. Иначе — в выбранный раздел-донор (Ключи прочих игр)."><input type="checkbox" id="sgd-smart-route" checked> Авто-роутинг по всему FunPay + авто-поля (Игра/PC/Подарком)</label>\n        </div>\n      </div>\n\n      <!-- RIGHT: USER\'S SIGNATURE LOT STYLE TEMPLATE -->\n      <div class="card" style="padding:13px;">\n        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">\n          <div style="font-weight:700; color:#fbbf24; font-size:12.5px; text-transform:uppercase; letter-spacing:0.05em;">Твой стиль оформления лотов</div>\n          <button class="btn btn-dark btn-sm" style="padding:3px 9px; font-size:11px;" onclick="sgdSaveTemplate()">Сохранить шаблон</button>\n        </div>\n        <label style="font-size:10.5px; color:#94a3b8; display:block; margin-bottom:3px;">Краткое описание (переменные: {GAME}, {REGION_CAPS}, {REGION})</label>\n        <input type="text" id="sgd-tpl-title" style="width:100%; font-size:12px; padding:6px 8px; margin-bottom:6px;">\n        <label style="font-size:10.5px; color:#94a3b8; display:block; margin-bottom:3px;">Подробное описание</label>\n        <textarea id="sgd-tpl-desc" style="width:100%; height:92px; font-size:11.5px; padding:6px 8px; line-height:1.35; resize:vertical;"></textarea>\n      </div>\n    </div>\n\n    <!-- TABLE OF DISCOUNTED GAMES -->\n    <div class="card" style="flex:1; display:flex; flex-direction:column; min-height:0; padding:12px;">\n      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; gap:10px;">\n        <div style="display:flex; align-items:center; gap:10px;">\n          <span style="font-weight:700; font-size:13.5px;">Найденные скидки (<span id="sgd-found-cnt">0</span>)</span>\n          <span style="font-size:12px; color:#94a3b8;" id="sgd-sel-cnt">Выбрано: 0</span>\n        </div>\n        <div style="display:flex; align-items:center; gap:8px;">\n          <span id="sgd-pub-status" style="font-size:12px; color:#94a3b8;">Наценка берётся из вкладки «SteamGifts Синхрон»</span>\n          <button class="btn btn-grad btn-sm" id="btn-sgd-publish" onclick="sgdPublishSelected()">Выставить выбранные на FunPay</button>\n        </div>\n      </div>\n\n      <div class="aaa-progress-wrap" id="sgd-prog-wrap">\n        <div class="aaa-progress-bar" id="sgd-prog-bar"></div>\n      </div>\n\n      <div style="flex:1; overflow-y:auto; margin-top:8px;">\n        <table class="tbl" style="width:100%; font-size:12px;">\n          <thead>\n            <tr>\n              <th style="width:32px; text-align:center;"><input type="checkbox" id="sgd-chk-all" onchange="sgdToggleAll(this.checked)"></th>\n              <th>Игра (SteamGifts)</th>\n              <th style="width:85px;">Скидка</th>\n              <th style="width:95px;">Закупка SG</th>\n              <th style="width:105px;">Цена FunPay</th>\n              <th style="width:95px;">Профит</th>\n            </tr>\n          </thead>\n          <tbody id="sgd-table-body">\n            <tr><td colspan="6" style="text-align:center; color:#94a3b8; padding:26px;">Нажми «Загрузить скидки SteamGifts» сверху — подтянутся игры со скидками, обложками и твоей ценой для FunPay.</td></tr>\n          </tbody>\n        </table>\n      </div>\n    </div>\n  </div>\n\n  <!-- 1.7 TRANSLATOR -->\n  <div id="tab-translator" class="tab-view">\n    <div class="header-row">\n      <h2>Переводчик лотов на английский (RU → EN)</h2>\n      <div style="display:flex; gap:8px;">\n        <button class="btn btn-dark btn-sm" onclick="clearTranslator()">Очистить</button>\n        <button class="btn btn-grad btn-sm" id="btn-translate" onclick="runTranslate()">✨ Перевести на английский</button>\n      </div>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <div class="trans-grid">\n          <div class="trans-col">\n            <div class="section-title" style="margin:0;">🇷🇺 Русский текст</div>\n            <div class="field-group" style="margin:0;">\n              <label>Краткое описание (Название лота):</label>\n              <input type="text" id="tr-ru-title" placeholder="Например: GTA 5 ключ Social Club • Автовыдача">\n            </div>\n            <div class="field-group" style="margin:0; flex:1; display:flex; flex-direction:column;">\n              <label>Подробное описание:</label>\n              <textarea id="tr-ru-desc" placeholder="Вставь сюда описание лота на русском..."></textarea>\n            </div>\n          </div>\n\n          <div class="trans-col">\n            <div class="section-title" style="margin:0;">🇬🇧 Готовый перевод для FunPay</div>\n            <div class="field-group" style="margin:0;">\n              <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:5px;">\n                <label style="margin:0;">Short description (EN):</label>\n                <button class="btn btn-dark btn-sm" style="padding:3px 8px;" onclick="copyField(\'tr-en-title\')">📋 Копировать</button>\n              </div>\n              <input type="text" id="tr-en-title" placeholder="Здесь появится перевод названия...">\n            </div>\n            <div class="field-group" style="margin:0; flex:1; display:flex; flex-direction:column;">\n              <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:5px;">\n                <label style="margin:0;">Detailed description (EN):</label>\n                <button class="btn btn-dark btn-sm" style="padding:3px 8px;" onclick="copyField(\'tr-en-desc\')">📋 Копировать</button>\n              </div>\n              <textarea id="tr-en-desc" placeholder="Здесь появится перевод описания..."></textarea>\n            </div>\n          </div>\n        </div>\n      </div>\n    </div>\n  </div>\n\n\n  <!-- 1.8 THEMES -->\n  <div id="tab-themes" class="tab-view">\n    <div class="header-row">\n      <h2>Темы оформления панели</h2>\n      <button class="btn btn-grad btn-sm" onclick="applyRandomTheme()">🎲 Случайная тема</button>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <div class="section-title" style="margin-top:0;">Коллекция тем</div>\n        <div class="theme-grid" id="theme-grid"></div>\n        <div class="section-title">Анимация и приватность</div>\n        <div class="switch-grid">\n          <div class="switch-card">\n            <div><div class="lbl">Живые линии топографии</div><div class="sub">Плавная анимация контурных линий на фоне окна</div></div>\n            <label class="toggle"><input type="checkbox" id="theme-topo-toggle" checked onchange="toggleTopoAnim(this.checked)"><span class="slider"></span></label>\n          </div>\n          <div class="switch-card">\n            <div><div class="lbl">Режим приватности</div><div class="sub">Размывает баланс, ники и ID заказов (наведение мышки снимает размытие)</div></div>\n            <label class="toggle"><input type="checkbox" id="theme-priv-toggle" onchange="togglePrivacy(this.checked)"><span class="slider"></span></label>\n          </div>\n        </div>\n      </div>\n    </div>\n  </div>\n\n  <!-- 2. GLOBALS -->\n  <div id="tab-globals" class="tab-view">\n    <div class="header-row">\n      <h2>Глобальные переключатели</h2>\n      <button class="btn btn-grad btn-sm" onclick="saveMainSettings()">Сохранить настройки</button>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <div class="section-title">Основные функции FunPay</div>\n        <div class="switch-grid" id="globals-grid"></div>\n      </div>\n    </div>\n  </div>\n\n  <!-- 3. NOTIFICATIONS -->\n  <div id="tab-notifications" class="tab-view">\n    <div class="header-row">\n      <h2>Уведомления и вид сообщений</h2>\n      <button class="btn btn-grad btn-sm" onclick="saveMainSettings()">Сохранить настройки</button>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <div class="section-title">Вид уведомлений о новых сообщениях (NewMessageView)</div>\n        <div class="switch-grid" id="msgview-grid"></div>\n        <div class="section-title">Прочие параметры уведомлений (Telegram)</div>\n        <div class="switch-grid" id="notif-grid"></div>\n\n        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:16px; margin-bottom:8px;">\n          <div class="section-title" style="margin:0;">🖥️ Звук и уведомления Windows (в самой панели)</div>\n          <button class="btn btn-dark btn-sm" onclick="testWinAlert()">🔊 Тест звука и уведомления</button>\n        </div>\n        <div class="switch-grid">\n          <div class="switch-card">\n            <div><div class="lbl">Звуковой сигнал</div><div class="sub">Проигрывать звук при событиях</div></div>\n            <label class="toggle"><input type="checkbox" id="gui-sound" onchange="saveGuiPrefs()"><span class="slider"></span></label>\n          </div>\n          <div class="switch-card">\n            <div><div class="lbl">Уведомления Windows</div><div class="sub">Всплывашка в углу экрана</div></div>\n            <label class="toggle"><input type="checkbox" id="gui-toast" onchange="saveGuiPrefs()"><span class="slider"></span></label>\n          </div>\n          <div class="switch-card">\n            <div><div class="lbl">На новые заказы</div><div class="sub">Сигнал, когда кто-то оплатил лот</div></div>\n            <label class="toggle"><input type="checkbox" id="gui-notify-orders" onchange="saveGuiPrefs()"><span class="slider"></span></label>\n          </div>\n          <div class="switch-card">\n            <div><div class="lbl">На новые сообщения</div><div class="sub">Сигнал, когда написали в чат</div></div>\n            <label class="toggle"><input type="checkbox" id="gui-notify-msgs" onchange="saveGuiPrefs()"><span class="slider"></span></label>\n          </div>\n        </div>\n      </div>\n    </div>\n  </div>\n\n  <!-- 4. MESSAGES (GREETING / ORDER CONFIRM / REVIEWS) -->\n  <div id="tab-messages" class="tab-view">\n    <div class="header-row">\n      <h2>Приветствие, подтверждение заказа и отзывы</h2>\n      <button class="btn btn-grad btn-sm" onclick="saveMainSettings()">Сохранить настройки</button>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <div class="section-title">👋 Приветственное сообщение (Greetings)</div>\n        <div class="switch-grid" id="greetings-switches" style="margin-bottom:10px;"></div>\n        <div class="field-group">\n          <label>Текст приветствия:</label>\n          <textarea id="cfg-Greetings-greetingsText" rows="3"></textarea>\n        </div>\n\n        <div class="section-title">✅ Ответ на подтверждение заказа (OrderConfirm)</div>\n        <div class="switch-grid" id="orderconfirm-switches" style="margin-bottom:10px;"></div>\n        <div class="field-group">\n          <label>Текст ответа при подтверждении заказа:</label>\n          <textarea id="cfg-OrderConfirm-replyText" rows="3"></textarea>\n        </div>\n\n        <div class="section-title">⭐ Ответ на отзывы (ReviewReply)</div>\n        <div class="switch-grid" id="review-switches" style="margin-bottom:10px;"></div>\n        <div class="field-group"><label>Ответ на 5 звёзд:</label><input type="text" id="cfg-ReviewReply-star5ReplyText"></div>\n        <div class="field-group"><label>Ответ на 4 звезды:</label><input type="text" id="cfg-ReviewReply-star4ReplyText"></div>\n        <div class="field-group"><label>Ответ на 3 звезды:</label><input type="text" id="cfg-ReviewReply-star3ReplyText"></div>\n        <div class="field-group"><label>Ответ на 2 звезды:</label><input type="text" id="cfg-ReviewReply-star2ReplyText"></div>\n        <div class="field-group"><label>Ответ на 1 звезду:</label><input type="text" id="cfg-ReviewReply-star1ReplyText"></div>\n      </div>\n    </div>\n  </div>\n\n  <!-- 5. AUTO RESPONSE -->\n  <div id="tab-autoresponse" class="tab-view">\n    <div class="header-row">\n      <h2>Настройки автоответа (auto_response.cfg)</h2>\n      <div style="display:flex; gap:8px;">\n        <button class="btn btn-dark btn-sm" onclick="loadAutoResponse()">Обновить</button>\n        <button class="btn btn-grad btn-sm" onclick="saveAutoResponse()">Сохранить</button>\n      </div>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <textarea id="autoresponse-editor" class="code-area"></textarea>\n        <div style="margin-top:16px; border-top:1px solid rgba(139,92,246,0.25); padding-top:12px;">\n          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">\n            <div>\n              <div class="section-title" style="margin:0;">🧠 Умный автоответ по ключевым словам (не точное совпадение)</div>\n              <div style="font-size:11.5px; color:#9ca3af;">Срабатывает, даже если слово просто есть внутри фразы (например: «привет, ты тут? можно купить?»). Работает через плагин <b>gui_keyword_autoresponse.py</b>.</div>\n            </div>\n            <button class="btn btn-grad btn-sm" onclick="addKeywordRule()">+ Добавить правило</button>\n          </div>\n          <div id="kw-rules-list"></div>\n          <div style="margin-top:8px; display:flex; justify-content:flex-end;">\n            <button class="btn btn-grad btn-sm" onclick="saveKeywordRules()">💾 Сохранить правила ключевых слов</button>\n          </div>\n        </div>\n      </div>\n    </div>\n  </div>\n\n  <!-- 6. AUTO DELIVERY & PRODUCTS -->\n  <div id="tab-autodelivery" class="tab-view">\n    <div class="header-row">\n      <h2>Автовыдача и файлы товаров (.txt)</h2>\n      <div style="display:flex; gap:8px;">\n        <button class="btn btn-dark btn-sm" onclick="pywebview.api.open_folder(\'storage/products\')">Открыть папку</button>\n        <button class="btn btn-grad btn-sm" onclick="saveCurrentProduct()">Сохранить файл</button>\n      </div>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <div class="toolbar">\n          <select id="product-select" onchange="loadProductFile()"></select>\n          <button class="btn btn-dark btn-sm" onclick="refreshProducts()">Обновить список</button>\n          <input type="text" id="new-product-name" placeholder="новый_товар.txt" style="width:180px;">\n          <button class="btn btn-dark btn-sm" onclick="createProductFile()">+ Создать</button>\n        </div>\n        <textarea id="product-editor" class="code-area" placeholder="Каждая строка — один выдаваемый товар (ключ/аккаунт)..."></textarea>\n      </div>\n    </div>\n  </div>\n\n  <!-- 7. TEMPLATES & BLACKLIST -->\n  <div id="tab-templates_bl" class="tab-view">\n    <div class="header-row">\n      <h2>Заготовки ответов и чёрный список</h2>\n      <button class="btn btn-grad btn-sm" onclick="saveTemplatesAndBL()">Сохранить всё</button>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <div class="section-title">🚫 Настройки чёрного списка (BlockList)</div>\n        <div class="switch-grid" id="blocklist-switches" style="margin-bottom:12px;"></div>\n        <div class="field-group">\n          <label>Ники в чёрном списке (каждый с новой строки):</label>\n          <textarea id="blacklist-editor" rows="5"></textarea>\n        </div>\n        <div class="section-title">📝 Заготовки ответов (templates.json)</div>\n        <div class="field-group">\n          <label>Каждая заготовка с новой строки (или JSON-массив):</label>\n          <textarea id="templates-editor" rows="6"></textarea>\n        </div>\n      </div>\n    </div>\n  </div>\n\n  <!-- 8. SYSTEM (LANGUAGE, PROXY, AUTH USERS) -->\n  <div id="tab-system" class="tab-view">\n    <div class="header-row">\n      <h2>Прокси и Авторизованные пользователи</h2>\n      <button class="btn btn-grad btn-sm" onclick="saveSystemSettings()">Сохранить настройки</button>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <select id="cfg-Other-language" style="display:none;">\n          <option value="ru">ru</option>\n          <option value="en">en</option>\n          <option value="uk">uk</option>\n        </select>\n\n        <div class="section-title">🌐 Прокси (Proxy)</div>\n        <div class="switch-grid" id="proxy-switches" style="margin-bottom:10px;"></div>\n        <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px;">\n          <div class="field-group"><label>IP / Хост:</label><input type="text" id="cfg-Proxy-ip"></div>\n          <div class="field-group"><label>Порт:</label><input type="text" id="cfg-Proxy-port"></div>\n          <div class="field-group"><label>Логин:</label><input type="text" id="cfg-Proxy-login"></div>\n          <div class="field-group"><label>Пароль:</label><input type="password" id="cfg-Proxy-password"></div>\n        </div>\n\n        <div class="section-title">👥 Авторизованные пользователи Telegram</div>\n        <div class="field-group">\n          <label>Содержимое storage/cache/tg_authorized_users.json:</label>\n          <textarea id="auth-users-editor" rows="5" style="font-family:Consolas,monospace;"></textarea>\n        </div>\n      </div>\n    </div>\n  </div>\n\n  <!-- 9. PLUGINS -->\n  <div id="tab-plugins" class="tab-view">\n    <div class="header-row">\n      <h2>Установленные плагины</h2>\n      <div style="display:flex; gap:8px;">\n        <button class="btn btn-dark btn-sm" onclick="loadPlugins()">Обновить</button>\n        <button class="btn btn-grad btn-sm" onclick="pywebview.api.open_folder(\'plugins\')">Открыть папку plugins</button>\n      </div>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner" id="plugins-list"></div>\n    </div>\n  </div>\n\n  <!-- 10. ALL CONFIGS -->\n  <div id="tab-configs" class="tab-view">\n    <div class="header-row">\n      <h2>Редактор всех конфигов (.cfg)</h2>\n      <div style="display:flex; gap:8px;">\n        <button class="btn btn-dark btn-sm" onclick="pywebview.api.open_folder(\'configs\')">Открыть папку</button>\n        <button class="btn btn-grad btn-sm" onclick="saveRawConfig()">Сохранить</button>\n      </div>\n    </div>\n    <div class="neon-frame">\n      <div class="neon-inner">\n        <div class="toolbar">\n          <select id="config-select" onchange="loadRawConfig()"></select>\n          <button class="btn btn-dark btn-sm" onclick="refreshConfigs()">Обновить список</button>\n        </div>\n        <textarea id="config-editor" class="code-area"></textarea>\n      </div>\n    </div>\n  </div>\n</div>\n\n<div id="toast" class="toast"></div>\n\n<script>\nconst SWITCH_DEFS = {\n  globals: [\n    [\'FunPay\', \'autoRaise\', \'Автоподнятие лотов\', \'Автоматически поднимает предложения\'],\n    [\'FunPay\', \'autoResponse\', \'Автоответчик\', \'Отвечать на команды из auto_response.cfg\'],\n    [\'FunPay\', \'autoDelivery\', \'Автовыдача товаров\', \'Выдавать товары сразу после оплаты\'],\n    [\'FunPay\', \'multiDelivery\', \'Мультивыдача\', \'Выдавать несколько штук за один заказ\'],\n    [\'FunPay\', \'autoRestore\', \'Автовосстановление лотов\', \'Включать лот обратно после покупки\'],\n    [\'FunPay\', \'autoDisable\', \'Автодеактивация лотов\', \'Выключать лот, если товары закончились\'],\n    [\'FunPay\', \'oldMsgGetMode\', \'Старый режим получения сообщений\', \'Альтернативный парсинг чатов\'],\n    [\'FunPay\', \'keepSentMessagesUnread\', \'Не помечать отправленные прочитанными\', \'Оставлять чаты непрочитанными\'],\n  ],\n  msgview: [\n    [\'NewMessageView\', \'includeMyMessages\', \'Показывать мои сообщения\', \'Включать ваши сообщения в уведомления\'],\n    [\'NewMessageView\', \'includeFPMessages\', \'Показывать сообщения FunPay\', \'Системные уведомления площадки\'],\n    [\'NewMessageView\', \'includeBotMessages\', \'Показывать сообщения бота\', \'Сообщения от самого Кардинала\'],\n    [\'NewMessageView\', \'notifyOnlyMyMessages\', \'Уведомлять только о моих\', \'Фильтр уведомлений\'],\n    [\'NewMessageView\', \'notifyOnlyFPMessages\', \'Уведомлять только о FunPay\', \'Фильтр уведомлений\'],\n    [\'NewMessageView\', \'notifyOnlyBotMessages\', \'Уведомлять только о боте\', \'Фильтр уведомлений\'],\n    [\'NewMessageView\', \'showImageName\', \'Показывать имена картинок\', \'Отображать имя прикреплённого файла\'],\n  ],\n  notif: [\n    [\'Telegram\', \'enabled\', \'Telegram-бот включён\', \'Основной тумблер TG-бота\'],\n  ],\n  greetings: [\n    [\'Greetings\', \'sendGreetings\', \'Включить приветствие\', \'Отправлять приветствие новым покупателям\'],\n    [\'Greetings\', \'ignoreSystemMessages\', \'Игнорировать системные сообщения\', \'Не отвечать на системные события\'],\n  ],\n  orderconfirm: [\n    [\'OrderConfirm\', \'sendReply\', \'Отвечать на подтверждение заказа\', \'Отправлять сообщение после подтверждения\'],\n  ],\n  review: [\n    [\'ReviewReply\', \'star5Reply\', \'Отвечать на 5 ★\', \'Автоответ на 5 звёзд\'],\n    [\'ReviewReply\', \'star4Reply\', \'Отвечать на 4 ★\', \'Автоответ на 4 звезды\'],\n    [\'ReviewReply\', \'star3Reply\', \'Отвечать на 3 ★\', \'Автоответ на 3 звезды\'],\n    [\'ReviewReply\', \'star2Reply\', \'Отвечать на 2 ★\', \'Автоответ на 2 звезды\'],\n    [\'ReviewReply\', \'star1Reply\', \'Отвечать на 1 ★\', \'Автоответ на 1 звезду\'],\n  ],\n  blocklist: [\n    [\'BlockList\', \'blockDelivery\', \'Блокировать автовыдачу\', \'Не выдавать товары людям из ЧС\'],\n    [\'BlockList\', \'blockResponse\', \'Блокировать автоответ\', \'Не отвечать людям из ЧС\'],\n    [\'BlockList\', \'blockNewMessageNotification\', \'Скрыть увед. о сообщениях\', \'Не слать увед. от ЧС\'],\n    [\'BlockList\', \'blockNewOrderNotification\', \'Скрыть увед. о заказах\', \'Не слать увед. о заказах от ЧС\'],\n    [\'BlockList\', \'blockCommandNotification\', \'Скрыть увед. о командах\', \'Не слать увед. о командах от ЧС\'],\n  ],\n  proxy: [\n    [\'Proxy\', \'enable\', \'Использовать прокси\', \'Включить прокси для FunPay\'],\n    [\'Proxy\', \'check\', \'Проверять прокси при запуске\', \'Тест соединения перед стартом\'],\n  ]\n};\n\nfunction showToast(msg) {\n  const t = document.getElementById(\'toast\');\n  t.textContent = msg;\n  t.classList.add(\'show\');\n  setTimeout(() => t.classList.remove(\'show\'), 2600);\n}\n\nfunction renderSwitchGrid(containerId, items) {\n  const el = document.getElementById(containerId);\n  el.innerHTML = items.map(([sec, key, title, sub]) => `\n    <div class="switch-card">\n      <div>\n        <div class="lbl">${title}</div>\n        <div class="sub">${sub}</div>\n      </div>\n      <label class="toggle">\n        <input type="checkbox" id="sw-${sec}-${key}" data-sec="${sec}" data-key="${key}">\n        <span class="slider"></span>\n      </label>\n    </div>\n  `).join(\'\');\n}\n\nfunction initSwitches() {\n  renderSwitchGrid(\'globals-grid\', SWITCH_DEFS.globals);\n  renderSwitchGrid(\'msgview-grid\', SWITCH_DEFS.msgview);\n  renderSwitchGrid(\'notif-grid\', SWITCH_DEFS.notif);\n  renderSwitchGrid(\'greetings-switches\', SWITCH_DEFS.greetings);\n  renderSwitchGrid(\'orderconfirm-switches\', SWITCH_DEFS.orderconfirm);\n  renderSwitchGrid(\'review-switches\', SWITCH_DEFS.review);\n  renderSwitchGrid(\'blocklist-switches\', SWITCH_DEFS.blocklist);\n  renderSwitchGrid(\'proxy-switches\', SWITCH_DEFS.proxy);\n}\n\nfunction switchTab(name, btn) {\n  document.querySelectorAll(\'.tab-view\').forEach(v => v.classList.remove(\'active\'));\n  document.querySelectorAll(\'.nav-btn\').forEach(b => b.classList.remove(\'active\'));\n  document.getElementById(\'tab-\' + name).classList.add(\'active\');\n  if (btn) btn.classList.add(\'active\');\n\n  if ([\'globals\', \'notifications\', \'messages\', \'templates_bl\', \'system\'].includes(name)) {\n    loadMainSettings();\n  }\n  if (name === \'autoresponse\') loadAutoResponse();\n  if (name === \'steamgifts\') loadSteamGiftsTab();\n  if (name === \'sg_discounts\') loadSgDiscountsTab();\n  if (name === \'autodelivery\') refreshProducts();\n  if (name === \'templates_bl\') loadTemplatesAndBL();\n  if (name === \'system\') loadAuthUsers();\n  if (name === \'plugins\') loadPlugins();\n  if (name === \'configs\') refreshConfigs();\n  if (name === \'dashboard\') loadDashboard();\n  if (name === \'notifications\') loadGuiPrefs();\n  if (name === \'themes\') renderThemeGrid();\n  if (name === \'autoresponse\') loadKeywordRules();\n}\n\nfunction appendLog(text, cls) {\n  const box = document.getElementById(\'log-output\');\n  const span = document.createElement(\'span\');\n  if (cls) span.className = \'log-\' + cls;\n  span.textContent = text;\n  box.appendChild(span);\n  if (document.getElementById(\'autoscroll\').checked) {\n    box.scrollTop = box.scrollHeight;\n  }\n}\n\nfunction clearLogs() {\n  document.getElementById(\'log-output\').innerHTML = \'\';\n}\n\nfunction setBotStatus(running) {\n  const dot = document.getElementById(\'status-dot\');\n  const txt = document.getElementById(\'status-text\');\n  if (running) {\n    dot.classList.add(\'on\');\n    txt.textContent = \'Работает\';\n    txt.style.color = \'#4ade80\';\n  } else {\n    dot.classList.remove(\'on\');\n    txt.textContent = \'Остановлен\';\n    txt.style.color = \'#f87171\';\n  }\n}\n\nasync function loadMainSettings() {\n  const data = await pywebview.api.get_main_cfg();\n  document.querySelectorAll(\'input[type="checkbox"][data-sec]\').forEach(cb => {\n    const sec = cb.dataset.sec, key = cb.dataset.key;\n    const val = (data[sec] && data[sec][key]) ? String(data[sec][key]).toLowerCase() : \'0\';\n    cb.checked = (val === \'1\' || val === \'true\' || val === \'yes\');\n  });\n  const textFields = [\n    [\'Greetings\', \'greetingsText\'],\n    [\'OrderConfirm\', \'replyText\'],\n    [\'ReviewReply\', \'star5ReplyText\'],\n    [\'ReviewReply\', \'star4ReplyText\'],\n    [\'ReviewReply\', \'star3ReplyText\'],\n    [\'ReviewReply\', \'star2ReplyText\'],\n    [\'ReviewReply\', \'star1ReplyText\'],\n    [\'Other\', \'language\'],\n    [\'Proxy\', \'ip\'], [\'Proxy\', \'port\'], [\'Proxy\', \'login\'], [\'Proxy\', \'password\']\n  ];\n  textFields.forEach(([sec, key]) => {\n    const el = document.getElementById(`cfg-${sec}-${key}`);\n    if (el && data[sec] && data[sec][key] !== undefined) {\n      el.value = data[sec][key];\n    }\n  });\n}\n\nasync function saveMainSettings() {\n  const updates = {};\n  document.querySelectorAll(\'input[type="checkbox"][data-sec]\').forEach(cb => {\n    const sec = cb.dataset.sec, key = cb.dataset.key;\n    if (!updates[sec]) updates[sec] = {};\n    updates[sec][key] = cb.checked ? \'1\' : \'0\';\n  });\n  const textFields = [\n    [\'Greetings\', \'greetingsText\'],\n    [\'OrderConfirm\', \'replyText\'],\n    [\'ReviewReply\', \'star5ReplyText\'],\n    [\'ReviewReply\', \'star4ReplyText\'],\n    [\'ReviewReply\', \'star3ReplyText\'],\n    [\'ReviewReply\', \'star2ReplyText\'],\n    [\'ReviewReply\', \'star1ReplyText\'],\n    [\'Other\', \'language\'],\n    [\'Proxy\', \'ip\'], [\'Proxy\', \'port\'], [\'Proxy\', \'login\'], [\'Proxy\', \'password\']\n  ];\n  textFields.forEach(([sec, key]) => {\n    const el = document.getElementById(`cfg-${sec}-${key}`);\n    if (el) {\n      if (!updates[sec]) updates[sec] = {};\n      updates[sec][key] = el.value;\n    }\n  });\n  const res = await pywebview.api.save_main_cfg(updates);\n  showToast(res.ok ? \'Сохранено! Перезапусти бота для применения.\' : \'Ошибка: \' + res.error);\n}\n\nasync function loadAutoResponse() {\n  document.getElementById(\'autoresponse-editor\').value = await pywebview.api.read_rel_file(\'configs/auto_response.cfg\');\n}\nasync function saveAutoResponse() {\n  const res = await pywebview.api.write_rel_file(\'configs/auto_response.cfg\', document.getElementById(\'autoresponse-editor\').value);\n  showToast(res.ok ? \'auto_response.cfg сохранён!\' : \'Ошибка: \' + res.error);\n}\n\nasync function refreshProducts() {\n  const files = await pywebview.api.list_files(\'storage/products\', \'.txt\');\n  const sel = document.getElementById(\'product-select\');\n  sel.innerHTML = files.length ? files.map(f => `<option value="${f}">${f}</option>`).join(\'\') : \'<option value="">Нет файлов</option>\';\n  loadProductFile();\n}\nasync function loadProductFile() {\n  const name = document.getElementById(\'product-select\').value;\n  document.getElementById(\'product-editor\').value = name ? await pywebview.api.read_rel_file(\'storage/products/\' + name) : \'\';\n}\nasync function saveCurrentProduct() {\n  const name = document.getElementById(\'product-select\').value;\n  if (!name) return showToast(\'Сначала выбери или создай файл\');\n  const res = await pywebview.api.write_rel_file(\'storage/products/\' + name, document.getElementById(\'product-editor\').value);\n  showToast(res.ok ? `Файл ${name} сохранён!` : \'Ошибка: \' + res.error);\n}\nasync function createProductFile() {\n  let name = document.getElementById(\'new-product-name\').value.trim();\n  if (!name) return showToast(\'Введи название файла\');\n  if (!name.endsWith(\'.txt\')) name += \'.txt\';\n  await pywebview.api.write_rel_file(\'storage/products/\' + name, \'\');\n  document.getElementById(\'new-product-name\').value = \'\';\n  await refreshProducts();\n  document.getElementById(\'product-select\').value = name;\n  loadProductFile();\n  showToast(`Создан файл ${name}`);\n}\n\nasync function loadTemplatesAndBL() {\n  const bl = await pywebview.api.read_json_list(\'storage/cache/blacklist.json\');\n  document.getElementById(\'blacklist-editor\').value = bl.join(\'\\n\');\n  const tpl = await pywebview.api.read_json_list(\'storage/cache/templates.json\');\n  document.getElementById(\'templates-editor\').value = tpl.join(\'\\n\');\n}\nasync function saveTemplatesAndBL() {\n  await saveMainSettings();\n  const blLines = document.getElementById(\'blacklist-editor\').value.split(\'\\n\').map(s => s.trim()).filter(Boolean);\n  const tplLines = document.getElementById(\'templates-editor\').value.split(\'\\n\').map(s => s.trim()).filter(Boolean);\n  await pywebview.api.write_json_list(\'storage/cache/blacklist.json\', blLines);\n  await pywebview.api.write_json_list(\'storage/cache/templates.json\', tplLines);\n  showToast(\'ЧС, заготовки и переключатели сохранены!\');\n}\n\nasync function loadAuthUsers() {\n  document.getElementById(\'auth-users-editor\').value = await pywebview.api.read_rel_file(\'storage/cache/tg_authorized_users.json\');\n}\nasync function saveSystemSettings() {\n  await saveMainSettings();\n  const raw = document.getElementById(\'auth-users-editor\').value.trim();\n  if (raw) await pywebview.api.write_rel_file(\'storage/cache/tg_authorized_users.json\', raw);\n  showToast(\'Язык, прокси и пользователи сохранены!\');\n}\n\nasync function loadPlugins() {\n  const files = await pywebview.api.list_files(\'plugins\', \'.py\');\n  const box = document.getElementById(\'plugins-list\');\n  if (!files.length) {\n    box.innerHTML = \'<div style="color:#9ca3af; padding:12px;">Плагинов в папке plugins пока нет.</div>\';\n    return;\n  }\n  box.innerHTML = files.map(f => `<div class="plugin-item"><span>🧩 ${f}</span><span style="color:#4ade80; font-size:12px;">Установлен</span></div>`).join(\'\');\n}\n\nasync function refreshConfigs() {\n  const files = await pywebview.api.list_files(\'configs\', \'.cfg\');\n  const sel = document.getElementById(\'config-select\');\n  sel.innerHTML = files.length ? files.map(f => `<option value="${f}">${f}</option>`).join(\'\') : \'<option value="">Нет файлов</option>\';\n  loadRawConfig();\n}\nasync function loadRawConfig() {\n  const name = document.getElementById(\'config-select\').value;\n  document.getElementById(\'config-editor\').value = name ? await pywebview.api.read_rel_file(\'configs/\' + name) : \'\';\n}\nasync function saveRawConfig() {\n  const name = document.getElementById(\'config-select\').value;\n  if (!name) return;\n  const res = await pywebview.api.write_rel_file(\'configs/\' + name, document.getElementById(\'config-editor\').value);\n  showToast(res.ok ? `${name} сохранён!` : \'Ошибка: \' + res.error);\n}\n\n\nfunction recalcMargin() {\n  const buy = parseFloat(document.getElementById(\'calc-buy\').value.replace(\',\', \'.\'));\n  const want = parseFloat(document.getElementById(\'calc-want\').value.replace(\',\', \'.\'));\n  const fee = parseFloat(document.getElementById(\'calc-fee\').value.replace(\',\', \'.\')) || 0;\n  const out = document.getElementById(\'calc-out\');\n  if (isNaN(buy) || isNaN(want) || fee >= 100) {\n    out.innerHTML = \'Введи цену закупки и желаемую прибыль\';\n    return;\n  }\n  const sellPrice = Math.ceil((buy + want) / (1 - fee / 100));\n  const feeRub = Math.round(sellPrice * (fee / 100));\n  const net = sellPrice - feeRub - buy;\n  out.innerHTML = `Ставить на FunPay: <b style="color:#4ade80; font-size:14px;">${sellPrice} ₽</b><br>Комиссия ~${feeRub} ₽ • Чистыми: <b style="color:#fbbf24;">+${net} ₽</b>`;\n}\n\nfunction toggleManualOrder() {\n  const box = document.getElementById(\'manual-order-box\');\n  box.style.display = box.style.display === \'none\' ? \'block\' : \'none\';\n}\n\nasync function addManualOrder() {\n  const lot = document.getElementById(\'mo-lot\').value.trim();\n  const buyer = document.getElementById(\'mo-buyer\').value.trim() || \'Вручную\';\n  const sale = parseFloat(document.getElementById(\'mo-sale\').value.replace(\',\', \'.\'));\n  const costRaw = document.getElementById(\'mo-cost\').value.trim();\n  const cost = costRaw === \'\' ? null : parseFloat(costRaw.replace(\',\', \'.\'));\n  if (!lot || isNaN(sale)) return showToast(\'Укажи название лота и сумму продажи\');\n  await pywebview.api.add_manual_order(lot, buyer, sale, isNaN(cost) ? null : cost);\n  document.getElementById(\'mo-lot\').value = \'\';\n  document.getElementById(\'mo-buyer\').value = \'\';\n  document.getElementById(\'mo-sale\').value = \'\';\n  document.getElementById(\'mo-cost\').value = \'\';\n  toggleManualOrder();\n  loadDashboard();\n  showToast(\'Заказ добавлен!\');\n}\n\nlet DASH_CHART_MODE = \'revenue\'; // \'revenue\' or \'profit\'\nlet LAST_DASH_DATA = null;\nlet _DASH_SYNCED_ONCE = false;\n\nfunction setChartMode(mode) {\n  DASH_CHART_MODE = mode;\n  const pRev = document.getElementById(\'pill-mode-rev\');\n  const pProf = document.getElementById(\'pill-mode-prof\');\n  const lbl = document.getElementById(\'chart-title-lbl\');\n  if (pRev) pRev.classList.toggle(\'active\', mode === \'revenue\');\n  if (pProf) pProf.classList.toggle(\'active\', mode === \'profit\');\n  if (lbl) lbl.textContent = mode === \'revenue\' ? \'График выручки по дням (14 дней)\' : \'График чистой прибыли по дням (14 дней)\';\n  if (LAST_DASH_DATA) renderProfitChart(LAST_DASH_DATA.daily || []);\n}\n\nasync function syncAndLoadDashboard() {\n  const btn = document.getElementById(\'btn-dash-sync\');\n  if (btn) { btn.disabled = true; btn.textContent = \'Загружаю...\'; }\n  try {\n    const res = await pywebview.api.sync_funpay_sales();\n    if (res && res.ok) {\n      _DASH_SYNCED_ONCE = true;\n      if (res.added > 0) showToast(`Загружено продаж с FunPay: +${res.added}`);\n    } else if (res && res.error) {\n      showToast(\'FunPay: \' + res.error);\n    }\n  } catch (e) {}\n  if (btn) { btn.disabled = false; btn.textContent = \'Обновить с FunPay\'; }\n  await loadDashboard(true);\n}\n\nasync function loadDashboard(skipAutoSync) {\n  let data = await pywebview.api.get_dashboard_data();\n  if (!skipAutoSync && !_DASH_SYNCED_ONCE && (!data.orders || data.orders.length === 0)) {\n    _DASH_SYNCED_ONCE = true;\n    try {\n      const sres = await pywebview.api.sync_funpay_sales();\n      if (sres && sres.ok) data = await pywebview.api.get_dashboard_data();\n    } catch (e) {}\n  }\n  LAST_DASH_DATA = data;\n\n  document.getElementById(\'st-balance\').textContent = data.balance || \'—\';\n  const cntEl = document.getElementById(\'st-orders-cnt\');\n  if (cntEl) cntEl.textContent = `Заказов в базе: ${(data.orders || []).length}`;\n  const wfSel = document.getElementById(\'withdraw-fee-sel\');\n  if (wfSel && data.withdraw_fee !== undefined) wfSel.value = String(data.withdraw_fee);\n\n  const fmtRub = (v) => `${Math.round(v || 0).toLocaleString(\'ru-RU\')} ₽`;\n  const fmtProf = (v, has) => has ? `Чистыми: ${v >= 0 ? \'+\' : \'\'}${Math.round(v).toLocaleString(\'ru-RU\')} ₽` : \'Укажи закупки для расчёта\';\n\n  document.getElementById(\'st-today\').textContent = fmtRub(data.rev_today);\n  document.getElementById(\'st-week\').textContent = fmtRub(data.rev_week);\n  document.getElementById(\'st-month\').textContent = fmtRub(data.rev_month);\n  document.getElementById(\'st-today-sub\').textContent = fmtProf(data.profit_today, data.has_cost_today);\n  document.getElementById(\'st-week-sub\').textContent = fmtProf(data.profit_week, data.has_cost_week);\n  document.getElementById(\'st-month-sub\').textContent = fmtProf(data.profit_month, data.has_cost_month);\n\n  renderProfitChart(data.daily || []);\n  const tbody = document.getElementById(\'sales-tbody\');\n  if (!data.orders || !data.orders.length) {\n    tbody.innerHTML = \'<tr><td colspan="7" style="text-align:center; color:#9ca3af; padding:24px;">Пока нет заказов. Нажми «Обновить с FunPay» вверху справа, чтобы подгрузить реальные продажи с аккаунта.</td></tr>\';\n    return;\n  }\n  tbody.innerHTML = data.orders.map(o => {\n    const costVal = (o.cost !== null && o.cost !== undefined) ? o.cost : \'\';\n    let profitHtml = \'<span class="profit-none">—</span>\';\n    if (costVal !== \'\') {\n      const wFee = data.withdraw_fee || 0;\n      const netSale = o.sale * (1 - wFee / 100);\n      const p = Math.round(netSale - o.cost);\n      profitHtml = `<span class="${p >= 0 ? \'profit-pos\' : \'profit-neg\'}" title="С учётом вывода ${wFee}%">${p >= 0 ? \'+\' : \'\'}${p} ₽</span>`;\n    }\n    return `<tr>\n      <td style="color:#9ca3af; white-space:nowrap;">${o.date}</td>\n      <td class="priv"><b>${o.id}</b><div style="font-size:11px; color:#9ca3af;">${o.buyer}</div></td>\n      <td style="max-width:340px; overflow:hidden; text-overflow:ellipsis;">${o.lot}</td>\n      <td style="font-weight:600; white-space:nowrap;">${Math.round(o.sale)} ₽</td>\n      <td><input class="cost-input" type="text" value="${costVal}" placeholder="Закупка" onchange="updateOrderCost(\'${o.id}\', this.value)" onkeydown="if(event.key===\'Enter\'){this.blur();}"></td>\n      <td style="white-space:nowrap;">${profitHtml}</td>\n      <td><button class="btn btn-dark btn-sm" style="padding:3px 7px;" onclick="deleteOrder(\'${o.id}\')">✕</button></td>\n    </tr>`;\n  }).join(\'\');\n}\n\nasync function updateOrderCost(orderId, val) {\n  const num = val.trim() === \'\' ? null : parseFloat(val.replace(\',\', \'.\'));\n  if (val.trim() !== \'\' && isNaN(num)) return showToast(\'Введи число\');\n  await pywebview.api.update_order_cost(orderId, num);\n  loadDashboard(true);\n}\n\nasync function deleteOrder(orderId) {\n  await pywebview.api.delete_order(orderId);\n  loadDashboard(true);\n}\n\nfunction renderProfitChart(daily) {\n  const box = document.getElementById(\'profit-chart\');\n  if (!box) return;\n  const vals = daily.map(d => DASH_CHART_MODE === \'revenue\' ? (d.revenue || 0) : (d.profit || 0));\n  const maxAbs = Math.max(100, ...vals.map(v => Math.abs(v)));\n  const total14 = vals.reduce((acc, v) => acc + v, 0);\n  const sign = (DASH_CHART_MODE === \'profit\' && total14 >= 0) ? \'+\' : \'\';\n  document.getElementById(\'chart-total-14\').textContent = `Итого за 14 дн: ${sign}${Math.round(total14).toLocaleString(\'ru-RU\')} ₽`;\n\n  box.innerHTML = daily.map((d, idx) => {\n    const val = vals[idx];\n    const h = Math.max(4, Math.round((Math.abs(val) / maxAbs) * 76));\n    const cls = val > 0 ? \'\' : (val < 0 ? \'neg\' : \'zero\');\n    const vText = val === 0 ? \'\' : `${DASH_CHART_MODE === \'profit\' && val > 0 ? \'+\' : \'\'}${Math.round(val)}`;\n    return `<div class="bar-col" title="${d.full_date}: ${Math.round(val)} ₽ (заказов: ${d.count || 0})">\n      <div class="bar-val">${vText}</div>\n      <div class="bar-fill ${cls}" style="height:${val === 0 ? 4 : h}px;"></div>\n      <div class="bar-lbl">${d.label}</div>\n    </div>`;\n  }).join(\'\');\n}\n\nasync function exportSalesCSV() {\n  const res = await pywebview.api.export_sales_csv();\n  showToast(res.ok ? `Экспортировано: ${res.filename}` : \'Ошибка: \' + res.error);\n}\n\n// --- GUI Windows Notifications & Sound ---\nasync function loadGuiPrefs() {\n  const p = await pywebview.api.get_gui_prefs();\n  document.getElementById(\'gui-sound\').checked = !!p.sound;\n  document.getElementById(\'gui-toast\').checked = !!p.toast;\n  document.getElementById(\'gui-notify-orders\').checked = !!p.notify_orders;\n  document.getElementById(\'gui-notify-msgs\').checked = !!p.notify_msgs;\n}\nasync function saveGuiPrefs() {\n  await pywebview.api.save_gui_prefs({\n    sound: document.getElementById(\'gui-sound\').checked,\n    toast: document.getElementById(\'gui-toast\').checked,\n    notify_orders: document.getElementById(\'gui-notify-orders\').checked,\n    notify_msgs: document.getElementById(\'gui-notify-msgs\').checked,\n  });\n  showToast(\'Настройки уведомлений Windows сохранены\');\n}\nasync function testWinAlert() {\n  await pywebview.api.test_win_alert();\n}\n\n// --- Translator ---\nasync function runTranslate() {\n  const title = document.getElementById(\'tr-ru-title\').value.trim();\n  const desc = document.getElementById(\'tr-ru-desc\').value.trim();\n  if (!title && !desc) return showToast(\'Вставь текст на русском\');\n  const btn = document.getElementById(\'btn-translate\');\n  btn.disabled = true;\n  btn.textContent = \'Перевожу...\';\n  try {\n    const res = await pywebview.api.translate_lot(title, desc);\n    if (res.ok) {\n      document.getElementById(\'tr-en-title\').value = res.title;\n      document.getElementById(\'tr-en-desc\').value = res.desc;\n      showToast(\'Перевод готов!\');\n    } else {\n      showToast(\'Ошибка перевода: \' + res.error);\n    }\n  } finally {\n    btn.disabled = false;\n    btn.textContent = \'✨ Перевести на английский\';\n  }\n}\nfunction clearTranslator() {\n  [\'tr-ru-title\',\'tr-ru-desc\',\'tr-en-title\',\'tr-en-desc\'].forEach(id => document.getElementById(id).value = \'\');\n}\nfunction copyField(id) {\n  const el = document.getElementById(id);\n  if (!el.value) return showToast(\'Поле пустое\');\n  navigator.clipboard.writeText(el.value).then(() => showToast(\'Скопировано в буфер!\'));\n}\n\n// --- Lots & Bulk Prices ---\nlet LOADED_LOTS = [];\nlet SELECTED_LOT_IDS = new Set();\n\nasync function loadLotsFromFunPay() {\n  const st = document.getElementById(\'lots-status\');\n  st.textContent = \'Загружаю лоты с FunPay...\';\n  const res = await pywebview.api.fetch_fp_lots();\n  if (!res.ok) {\n    st.textContent = \'Ошибка загрузки\';\n    return showToast(\'Ошибка: \' + res.error);\n  }\n  LOADED_LOTS = res.lots;\n  SELECTED_LOT_IDS.clear();\n  document.getElementById(\'lots-check-all\').checked = false;\n  st.textContent = `Загружено лотов: ${LOADED_LOTS.length}`;\n  renderLotsTable();\n  showToast(`Загружено ${LOADED_LOTS.length} лотов!`);\n}\n\nfunction renderLotsTable() {\n  const q = (document.getElementById(\'lots-search\').value || \'\').toLowerCase().trim();\n  const tbody = document.getElementById(\'lots-tbody\');\n  const filtered = LOADED_LOTS.filter(l => !q || l.title.toLowerCase().includes(q) || l.category.toLowerCase().includes(q));\n  if (!filtered.length) {\n    tbody.innerHTML = \'<tr><td colspan="4" style="text-align:center; color:#9ca3af; padding:20px;">Ничего не найдено</td></tr>\';\n    return;\n  }\n  tbody.innerHTML = filtered.map(l => {\n    const pNum = parseFloat(l.price);\n    const pStr = isNaN(pNum) ? l.price : Number(pNum.toFixed(2)).toString();\n    return `\n    <tr>\n      <td><input type="checkbox" ${SELECTED_LOT_IDS.has(l.id) ? \'checked\' : \'\'} onchange="toggleLotSelect(${l.id}, this.checked)"></td>\n      <td style="color:#c084fc; font-size:12px;">${l.category}</td>\n      <td>${l.title}</td>\n      <td style="font-weight:700; white-space:nowrap;">${pStr} ${l.currency}</td>\n    </tr>\n  `;\n  }).join(\'\');\n}\n\nfunction toggleLotSelect(id, checked) {\n  if (checked) SELECTED_LOT_IDS.add(id);\n  else SELECTED_LOT_IDS.delete(id);\n}\n\nfunction toggleAllLots(checked) {\n  const q = (document.getElementById(\'lots-search\').value || \'\').toLowerCase().trim();\n  const filtered = LOADED_LOTS.filter(l => !q || l.title.toLowerCase().includes(q) || l.category.toLowerCase().includes(q));\n  filtered.forEach(l => {\n    if (checked) SELECTED_LOT_IDS.add(l.id);\n    else SELECTED_LOT_IDS.delete(l.id);\n  });\n  renderLotsTable();\n}\n\nasync function applyBulkPrices() {\n  const ids = Array.from(SELECTED_LOT_IDS);\n  if (!ids.length) return showToast(\'Отметь галочками хотя бы один лот\');\n  const mode = document.getElementById(\'bulk-mode\').value;\n  const val = parseFloat(document.getElementById(\'bulk-val\').value.replace(\',\', \'.\'));\n  if (isNaN(val)) return showToast(\'Введи корректное число\');\n  const btn = document.getElementById(\'btn-apply-bulk\');\n  const st = document.getElementById(\'lots-status\');\n  btn.disabled = true;\n  st.textContent = `Обновляю ${ids.length} лот(ов)... подожди`;\n  try {\n    const res = await pywebview.api.bulk_update_prices(ids, mode, val);\n    if (res.ok) {\n      st.textContent = `Готово! Обновлено: ${res.updated}, ошибок: ${res.errors}`;\n      showToast(`Цены обновлены (${res.updated} шт.)`);\n      await loadLotsFromFunPay();\n    } else {\n      st.textContent = \'Ошибка обновления\';\n      showToast(\'Ошибка: \' + res.error);\n    }\n  } finally {\n    btn.disabled = false;\n  }\n}\n\nasync function exportLots(fmt) {\n  if (!LOADED_LOTS.length) return showToast(\'Сначала нажми «Загрузить лоты с FunPay»\');\n  const res = await pywebview.api.export_lots_file(LOADED_LOTS, fmt);\n  showToast(res.ok ? `Сохранено: ${res.filename}` : \'Ошибка: \' + res.error);\n}\n\n\n// --- THEMES & PRIVACY ---\nconst THEME_BGS = {"neon_ring": "data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%201200%20720%27%3E%0A%20%20%20%20%20%20%3Cdefs%3E%0A%20%20%20%20%20%20%20%20%3CradialGradient%20id%3D%27g1%27%20cx%3D%2750%25%27%20cy%3D%2748%25%27%20r%3D%2758%25%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%232e1065%27/%3E%3Cstop%20offset%3D%2755%25%27%20stop-color%3D%27%230f0a24%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%23070510%27/%3E%3C/radialGradient%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27ring%27%20x1%3D%270%25%27%20y1%3D%270%25%27%20x2%3D%27100%25%27%20y2%3D%27100%25%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%2322d3ee%27/%3E%3Cstop%20offset%3D%2750%25%27%20stop-color%3D%27%23a855f7%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%23fbbf24%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%20%20%3Cfilter%20id%3D%27blur%27%3E%3CfeGaussianBlur%20stdDeviation%3D%2714%27/%3E%3C/filter%3E%0A%20%20%20%20%20%20%3C/defs%3E%0A%20%20%20%20%20%20%3Crect%20width%3D%271200%27%20height%3D%27720%27%20fill%3D%27url%28%23g1%29%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27660%27%20cy%3D%27350%27%20r%3D%27220%27%20fill%3D%27none%27%20stroke%3D%27url%28%23ring%29%27%20stroke-width%3D%2726%27%20filter%3D%27url%28%23blur%29%27%20opacity%3D%270.65%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27660%27%20cy%3D%27350%27%20r%3D%27220%27%20fill%3D%27none%27%20stroke%3D%27url%28%23ring%29%27%20stroke-width%3D%278%27%20opacity%3D%270.95%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27220%27%20cy%3D%27140%27%20r%3D%272%27%20fill%3D%27%23fff%27%20opacity%3D%27.7%27/%3E%3Ccircle%20cx%3D%27980%27%20cy%3D%27180%27%20r%3D%272.5%27%20fill%3D%27%23c084fc%27%20opacity%3D%27.8%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%271060%27%20cy%3D%27520%27%20r%3D%272%27%20fill%3D%27%23fbbf24%27%20opacity%3D%27.7%27/%3E%3Ccircle%20cx%3D%27340%27%20cy%3D%27580%27%20r%3D%272%27%20fill%3D%27%2338bdf8%27%20opacity%3D%27.7%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27880%27%20cy%3D%2790%27%20r%3D%271.8%27%20fill%3D%27%23fff%27%20opacity%3D%27.6%27/%3E%3Ccircle%20cx%3D%27140%27%20cy%3D%27460%27%20r%3D%271.8%27%20fill%3D%27%23fff%27%20opacity%3D%27.5%27/%3E%0A%20%20%20%20%3C/svg%3E", "aurora": "data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%201200%20720%27%3E%0A%20%20%20%20%20%20%3Cdefs%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27sky%27%20x1%3D%270%27%20y1%3D%270%27%20x2%3D%270%27%20y2%3D%271%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%2304131c%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%23072630%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27a1%27%20x1%3D%270%27%20y1%3D%270%27%20x2%3D%271%27%20y2%3D%270%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%2306b6d4%27%20stop-opacity%3D%270%27/%3E%3Cstop%20offset%3D%2735%25%27%20stop-color%3D%27%2322d3ee%27%20stop-opacity%3D%27.75%27/%3E%3Cstop%20offset%3D%2765%25%27%20stop-color%3D%27%234ade80%27%20stop-opacity%3D%27.7%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%2310b981%27%20stop-opacity%3D%270%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%20%20%3Cfilter%20id%3D%27b%27%3E%3CfeGaussianBlur%20stdDeviation%3D%2724%27/%3E%3C/filter%3E%0A%20%20%20%20%20%20%3C/defs%3E%0A%20%20%20%20%20%20%3Crect%20width%3D%271200%27%20height%3D%27720%27%20fill%3D%27url%28%23sky%29%27/%3E%0A%20%20%20%20%20%20%3Cpath%20d%3D%27M-50%20260%20Q%20300%2080%20620%20220%20T%201260%20150%20L%201260%20360%20Q%20860%20220%20560%20350%20T%20-50%20390%20Z%27%20fill%3D%27url%28%23a1%29%27%20filter%3D%27url%28%23b%29%27/%3E%0A%20%20%20%20%20%20%3Cpath%20d%3D%27M0%20340%20Q%20420%20190%20780%20310%20T%201250%20240%20L%201250%20420%20Q%20780%20340%20420%20430%20T%200%20440%20Z%27%20fill%3D%27url%28%23a1%29%27%20filter%3D%27url%28%23b%29%27%20opacity%3D%27.6%27/%3E%0A%20%20%20%20%20%20%3Cpath%20d%3D%27M0%20610%20L180%20510%20L350%20580%20L560%20470%20L770%20570%20L980%20490%20L1200%20590%20L1200%20720%20L0%20720%20Z%27%20fill%3D%27%23041016%27/%3E%0A%20%20%20%20%3C/svg%3E", "sakura": "data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%201200%20720%27%3E%0A%20%20%20%20%20%20%3Cdefs%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27sk%27%20x1%3D%270%27%20y1%3D%270%27%20x2%3D%271%27%20y2%3D%271%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%23240b19%27/%3E%3Cstop%20offset%3D%2755%25%27%20stop-color%3D%27%23170812%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%230e050b%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%20%20%3CradialGradient%20id%3D%27moon%27%20cx%3D%2750%25%27%20cy%3D%2750%25%27%20r%3D%2750%25%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%23fbcfe8%27/%3E%3Cstop%20offset%3D%2775%25%27%20stop-color%3D%27%23f472b6%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%23ec4899%27%20stop-opacity%3D%270%27/%3E%3C/radialGradient%3E%0A%20%20%20%20%20%20%3C/defs%3E%0A%20%20%20%20%20%20%3Crect%20width%3D%271200%27%20height%3D%27720%27%20fill%3D%27url%28%23sk%29%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27860%27%20cy%3D%27210%27%20r%3D%27160%27%20fill%3D%27url%28%23moon%29%27%20opacity%3D%27.45%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27860%27%20cy%3D%27210%27%20r%3D%2795%27%20fill%3D%27%23fce7f3%27%20opacity%3D%27.85%27/%3E%0A%20%20%20%20%20%20%3Cellipse%20cx%3D%27320%27%20cy%3D%27180%27%20rx%3D%2710%27%20ry%3D%275%27%20transform%3D%27rotate%28-25%20320%20180%29%27%20fill%3D%27%23f9a8d4%27%20opacity%3D%27.75%27/%3E%0A%20%20%20%20%20%20%3Cellipse%20cx%3D%27540%27%20cy%3D%27290%27%20rx%3D%279%27%20ry%3D%274.5%27%20transform%3D%27rotate%2835%20540%20290%29%27%20fill%3D%27%23f472b6%27%20opacity%3D%27.7%27/%3E%0A%20%20%20%20%20%20%3Cellipse%20cx%3D%27740%27%20cy%3D%27430%27%20rx%3D%2711%27%20ry%3D%275%27%20transform%3D%27rotate%28-15%20740%20430%29%27%20fill%3D%27%23fbcfe8%27%20opacity%3D%27.65%27/%3E%0A%20%20%20%20%20%20%3Cellipse%20cx%3D%27960%27%20cy%3D%27370%27%20rx%3D%278%27%20ry%3D%274%27%20transform%3D%27rotate%2845%20960%20370%29%27%20fill%3D%27%23f9a8d4%27%20opacity%3D%27.7%27/%3E%0A%20%20%20%20%20%20%3Cellipse%20cx%3D%27420%27%20cy%3D%27510%27%20rx%3D%2710%27%20ry%3D%275%27%20transform%3D%27rotate%2820%20420%20510%29%27%20fill%3D%27%23f472b6%27%20opacity%3D%27.6%27/%3E%0A%20%20%20%20%20%20%3Cpath%20d%3D%27M0%20640%20Q%20320%20560%20660%20620%20T%201200%20580%20L%201200%20720%20L%200%20720%20Z%27%20fill%3D%27%2310050c%27/%3E%0A%20%20%20%20%3C/svg%3E", "red_sunset": "data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%201200%20720%27%3E%0A%20%20%20%20%20%20%3Cdefs%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27rs%27%20x1%3D%270%27%20y1%3D%270%27%20x2%3D%270%27%20y2%3D%271%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%231a070b%27/%3E%3Cstop%20offset%3D%2755%25%27%20stop-color%3D%27%23450a0a%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%237c2d12%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27sun%27%20x1%3D%270%27%20y1%3D%270%27%20x2%3D%270%27%20y2%3D%271%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%23facc15%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%23ef4444%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%3C/defs%3E%0A%20%20%20%20%20%20%3Crect%20width%3D%271200%27%20height%3D%27720%27%20fill%3D%27url%28%23rs%29%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27640%27%20cy%3D%27380%27%20r%3D%27165%27%20fill%3D%27url%28%23sun%29%27%20opacity%3D%27.82%27/%3E%0A%20%20%20%20%20%20%3Cpath%20d%3D%27M0%20520%20L210%20390%20L420%20490%20L680%20350%20L920%20470%20L1110%20380%20L1200%20440%20L1200%20720%20L0%20720%20Z%27%20fill%3D%27%231c070a%27%20opacity%3D%27.88%27/%3E%0A%20%20%20%20%20%20%3Cpath%20d%3D%27M0%20610%20L290%20500%20L560%20580%20L870%20480%20L1200%20590%20L1200%20720%20L0%20720%20Z%27%20fill%3D%27%230e0406%27/%3E%0A%20%20%20%20%3C/svg%3E", "night_forest": "data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%201200%20720%27%3E%0A%20%20%20%20%20%20%3Cdefs%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27nf%27%20x1%3D%270%27%20y1%3D%270%27%20x2%3D%270%27%20y2%3D%271%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%2304100b%27/%3E%3Cstop%20offset%3D%2760%25%27%20stop-color%3D%27%230a261c%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%2305140e%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%20%20%3CradialGradient%20id%3D%27glow%27%20cx%3D%2775%25%27%20cy%3D%2724%25%27%20r%3D%2735%25%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%2334d399%27%20stop-opacity%3D%27.45%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%2305140e%27%20stop-opacity%3D%270%27/%3E%3C/radialGradient%3E%0A%20%20%20%20%20%20%3C/defs%3E%0A%20%20%20%20%20%20%3Crect%20width%3D%271200%27%20height%3D%27720%27%20fill%3D%27url%28%23nf%29%27/%3E%0A%20%20%20%20%20%20%3Crect%20width%3D%271200%27%20height%3D%27720%27%20fill%3D%27url%28%23glow%29%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27900%27%20cy%3D%27170%27%20r%3D%2755%27%20fill%3D%27%23d1fae5%27%20opacity%3D%27.8%27/%3E%0A%20%20%20%20%20%20%3Cpath%20d%3D%27M0%20600%20L80%20460%20L160%20600%20L240%20430%20L320%20600%20L420%20480%20L510%20600%20L610%20420%20L700%20600%20L800%20470%20L890%20600%20L990%20440%20L1090%20600%20L1160%20490%20L1200%20560%20L1200%20720%20L0%20720%20Z%27%20fill%3D%27%2304120c%27/%3E%0A%20%20%20%20%3C/svg%3E", "lunar": "data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%201200%20720%27%3E%0A%20%20%20%20%20%20%3Cdefs%3E%0A%20%20%20%20%20%20%20%20%3CradialGradient%20id%3D%27ln%27%20cx%3D%2772%25%27%20cy%3D%2726%25%27%20r%3D%2760%25%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%2327272a%27/%3E%3Cstop%20offset%3D%2750%25%27%20stop-color%3D%27%23111216%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%2308090c%27/%3E%3C/radialGradient%3E%0A%20%20%20%20%20%20%20%20%3CradialGradient%20id%3D%27lm%27%20cx%3D%2750%25%27%20cy%3D%2750%25%27%20r%3D%2750%25%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%23fef08a%27/%3E%3Cstop%20offset%3D%2765%25%27%20stop-color%3D%27%23eab308%27%20stop-opacity%3D%27.35%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%23eab308%27%20stop-opacity%3D%270%27/%3E%3C/radialGradient%3E%0A%20%20%20%20%20%20%3C/defs%3E%0A%20%20%20%20%20%20%3Crect%20width%3D%271200%27%20height%3D%27720%27%20fill%3D%27url%28%23ln%29%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27860%27%20cy%3D%27190%27%20r%3D%27170%27%20fill%3D%27url%28%23lm%29%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27860%27%20cy%3D%27190%27%20r%3D%2770%27%20fill%3D%27%23fef9c3%27%20opacity%3D%27.9%27/%3E%0A%20%20%20%20%20%20%3Cpath%20d%3D%27M0%20570%20Q%20340%20490%20680%20560%20T%201200%20520%20L%201200%20720%20L%200%20720%20Z%27%20fill%3D%27%23090a0d%27/%3E%0A%20%20%20%20%3C/svg%3E", "retrowave": "data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%201200%20720%27%3E%0A%20%20%20%20%20%20%3Cdefs%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27rw%27%20x1%3D%270%27%20y1%3D%270%27%20x2%3D%270%27%20y2%3D%271%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%23120428%27/%3E%3Cstop%20offset%3D%2755%25%27%20stop-color%3D%27%233b0764%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%230f0524%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27rwsun%27%20x1%3D%270%27%20y1%3D%270%27%20x2%3D%270%27%20y2%3D%271%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%23fde047%27/%3E%3Cstop%20offset%3D%2750%25%27%20stop-color%3D%27%23f43f5e%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%23a855f7%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%3C/defs%3E%0A%20%20%20%20%20%20%3Crect%20width%3D%271200%27%20height%3D%27720%27%20fill%3D%27url%28%23rw%29%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27620%27%20cy%3D%27340%27%20r%3D%27155%27%20fill%3D%27url%28%23rwsun%29%27/%3E%0A%20%20%20%20%20%20%3Cg%20fill%3D%27%232a064a%27%3E%3Crect%20x%3D%27450%27%20y%3D%27340%27%20width%3D%27340%27%20height%3D%278%27/%3E%3Crect%20x%3D%27450%27%20y%3D%27362%27%20width%3D%27340%27%20height%3D%2710%27/%3E%3Crect%20x%3D%27450%27%20y%3D%27388%27%20width%3D%27340%27%20height%3D%2712%27/%3E%3Crect%20x%3D%27450%27%20y%3D%27418%27%20width%3D%27340%27%20height%3D%2716%27/%3E%3C/g%3E%0A%20%20%20%20%20%20%3Crect%20x%3D%270%27%20y%3D%27450%27%20width%3D%271200%27%20height%3D%27270%27%20fill%3D%27%23110424%27/%3E%0A%20%20%20%20%20%20%3Cg%20stroke%3D%27%23ec4899%27%20stroke-width%3D%271.5%27%20opacity%3D%27.55%27%3E%0A%20%20%20%20%20%20%20%20%3Cline%20x1%3D%270%27%20y1%3D%27470%27%20x2%3D%271200%27%20y2%3D%27470%27/%3E%3Cline%20x1%3D%270%27%20y1%3D%27505%27%20x2%3D%271200%27%20y2%3D%27505%27/%3E%3Cline%20x1%3D%270%27%20y1%3D%27555%27%20x2%3D%271200%27%20y2%3D%27555%27/%3E%3Cline%20x1%3D%270%27%20y1%3D%27625%27%20x2%3D%271200%27%20y2%3D%27625%27/%3E%0A%20%20%20%20%20%20%20%20%3Cline%20x1%3D%27600%27%20y1%3D%27450%27%20x2%3D%2750%27%20y2%3D%27720%27/%3E%3Cline%20x1%3D%27600%27%20y1%3D%27450%27%20x2%3D%27320%27%20y2%3D%27720%27/%3E%3Cline%20x1%3D%27600%27%20y1%3D%27450%27%20x2%3D%27600%27%20y2%3D%27720%27/%3E%3Cline%20x1%3D%27600%27%20y1%3D%27450%27%20x2%3D%27880%27%20y2%3D%27720%27/%3E%3Cline%20x1%3D%27600%27%20y1%3D%27450%27%20x2%3D%271150%27%20y2%3D%27720%27/%3E%0A%20%20%20%20%20%20%3C/g%3E%0A%20%20%20%20%3C/svg%3E", "neon_city": "data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%201200%20720%27%3E%0A%20%20%20%20%20%20%3Cdefs%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27nc%27%20x1%3D%270%27%20y1%3D%270%27%20x2%3D%270%27%20y2%3D%271%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%2306081a%27/%3E%3Cstop%20offset%3D%2765%25%27%20stop-color%3D%27%23171038%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%23090617%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%3C/defs%3E%0A%20%20%20%20%20%20%3Crect%20width%3D%271200%27%20height%3D%27720%27%20fill%3D%27url%28%23nc%29%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27920%27%20cy%3D%27180%27%20r%3D%27120%27%20fill%3D%27%2338bdf8%27%20opacity%3D%27.14%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27300%27%20cy%3D%27240%27%20r%3D%27160%27%20fill%3D%27%23f43f5e%27%20opacity%3D%27.14%27/%3E%0A%20%20%20%20%20%20%3Cg%20fill%3D%27%23090b1c%27%3E%0A%20%20%20%20%20%20%20%20%3Crect%20x%3D%2740%27%20y%3D%27340%27%20width%3D%27110%27%20height%3D%27380%27/%3E%3Crect%20x%3D%27170%27%20y%3D%27260%27%20width%3D%2795%27%20height%3D%27460%27/%3E%3Crect%20x%3D%27290%27%20y%3D%27380%27%20width%3D%27130%27%20height%3D%27340%27/%3E%0A%20%20%20%20%20%20%20%20%3Crect%20x%3D%27450%27%20y%3D%27210%27%20width%3D%27115%27%20height%3D%27510%27/%3E%3Crect%20x%3D%27590%27%20y%3D%27320%27%20width%3D%27140%27%20height%3D%27400%27/%3E%3Crect%20x%3D%27760%27%20y%3D%27240%27%20width%3D%27105%27%20height%3D%27480%27/%3E%0A%20%20%20%20%20%20%20%20%3Crect%20x%3D%27890%27%20y%3D%27360%27%20width%3D%27135%27%20height%3D%27360%27/%3E%3Crect%20x%3D%271050%27%20y%3D%27290%27%20width%3D%27110%27%20height%3D%27430%27/%3E%0A%20%20%20%20%20%20%3C/g%3E%0A%20%20%20%20%20%20%3Cg%20fill%3D%27%2322d3ee%27%20opacity%3D%27.65%27%3E%0A%20%20%20%20%20%20%20%20%3Crect%20x%3D%27190%27%20y%3D%27290%27%20width%3D%2714%27%20height%3D%278%27/%3E%3Crect%20x%3D%27220%27%20y%3D%27290%27%20width%3D%2714%27%20height%3D%278%27/%3E%3Crect%20x%3D%27190%27%20y%3D%27320%27%20width%3D%2714%27%20height%3D%278%27/%3E%0A%20%20%20%20%20%20%20%20%3Crect%20x%3D%27475%27%20y%3D%27245%27%20width%3D%2716%27%20height%3D%278%27/%3E%3Crect%20x%3D%27510%27%20y%3D%27245%27%20width%3D%2716%27%20height%3D%278%27/%3E%3Crect%20x%3D%27475%27%20y%3D%27285%27%20width%3D%2716%27%20height%3D%278%27/%3E%0A%20%20%20%20%20%20%20%20%3Crect%20x%3D%27785%27%20y%3D%27275%27%20width%3D%2716%27%20height%3D%278%27/%3E%3Crect%20x%3D%27820%27%20y%3D%27275%27%20width%3D%2716%27%20height%3D%278%27/%3E%0A%20%20%20%20%20%20%3C/g%3E%0A%20%20%20%20%20%20%3Cg%20fill%3D%27%23f472b6%27%20opacity%3D%27.65%27%3E%0A%20%20%20%20%20%20%20%20%3Crect%20x%3D%27615%27%20y%3D%27355%27%20width%3D%2718%27%20height%3D%278%27/%3E%3Crect%20x%3D%27655%27%20y%3D%27355%27%20width%3D%2718%27%20height%3D%278%27/%3E%3Crect%20x%3D%27920%27%20y%3D%27395%27%20width%3D%2718%27%20height%3D%278%27/%3E%0A%20%20%20%20%20%20%3C/g%3E%0A%20%20%20%20%3C/svg%3E", "event_horizon": "data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%201200%20720%27%3E%0A%20%20%20%20%20%20%3Cdefs%3E%0A%20%20%20%20%20%20%20%20%3CradialGradient%20id%3D%27eh%27%20cx%3D%2756%25%27%20cy%3D%2748%25%27%20r%3D%2755%25%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%23431407%27/%3E%3Cstop%20offset%3D%2745%25%27%20stop-color%3D%27%23140a08%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%23050406%27/%3E%3C/radialGradient%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27disk%27%20x1%3D%270%27%20y1%3D%270%27%20x2%3D%271%27%20y2%3D%270%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%23f97316%27%20stop-opacity%3D%270%27/%3E%3Cstop%20offset%3D%2725%25%27%20stop-color%3D%27%23fb923c%27/%3E%3Cstop%20offset%3D%2750%25%27%20stop-color%3D%27%23fef08a%27/%3E%3Cstop%20offset%3D%2775%25%27%20stop-color%3D%27%23f97316%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%23f97316%27%20stop-opacity%3D%270%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%20%20%3Cfilter%20id%3D%27ehb%27%3E%3CfeGaussianBlur%20stdDeviation%3D%2712%27/%3E%3C/filter%3E%0A%20%20%20%20%20%20%3C/defs%3E%0A%20%20%20%20%20%20%3Crect%20width%3D%271200%27%20height%3D%27720%27%20fill%3D%27url%28%23eh%29%27/%3E%0A%20%20%20%20%20%20%3Cellipse%20cx%3D%27670%27%20cy%3D%27355%27%20rx%3D%27360%27%20ry%3D%2755%27%20fill%3D%27none%27%20stroke%3D%27url%28%23disk%29%27%20stroke-width%3D%2726%27%20filter%3D%27url%28%23ehb%29%27%20opacity%3D%27.85%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27670%27%20cy%3D%27355%27%20r%3D%27112%27%20fill%3D%27none%27%20stroke%3D%27%23fbbf24%27%20stroke-width%3D%2710%27%20filter%3D%27url%28%23ehb%29%27%20opacity%3D%27.75%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27670%27%20cy%3D%27355%27%20r%3D%27105%27%20fill%3D%27%23030305%27/%3E%0A%20%20%20%20%20%20%3Cellipse%20cx%3D%27670%27%20cy%3D%27355%27%20rx%3D%27350%27%20ry%3D%2744%27%20fill%3D%27none%27%20stroke%3D%27url%28%23disk%29%27%20stroke-width%3D%278%27%20opacity%3D%27.95%27/%3E%0A%20%20%20%20%3C/svg%3E", "purple_mountains": "data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%201200%20720%27%3E%0A%20%20%20%20%20%20%3Cdefs%3E%0A%20%20%20%20%20%20%20%20%3ClinearGradient%20id%3D%27pm%27%20x1%3D%270%27%20y1%3D%270%27%20x2%3D%270%27%20y2%3D%271%27%3E%3Cstop%20offset%3D%270%25%27%20stop-color%3D%27%23110726%27/%3E%3Cstop%20offset%3D%2755%25%27%20stop-color%3D%27%233b1259%27/%3E%3Cstop%20offset%3D%27100%25%27%20stop-color%3D%27%2319072b%27/%3E%3C/linearGradient%3E%0A%20%20%20%20%20%20%3C/defs%3E%0A%20%20%20%20%20%20%3Crect%20width%3D%271200%27%20height%3D%27720%27%20fill%3D%27url%28%23pm%29%27/%3E%0A%20%20%20%20%20%20%3Ccircle%20cx%3D%27880%27%20cy%3D%27180%27%20r%3D%2770%27%20fill%3D%27%23e9d5ff%27%20opacity%3D%27.85%27/%3E%0A%20%20%20%20%20%20%3Cpath%20d%3D%27M0%20490%20L190%20340%20L370%20450%20L590%20290%20L810%20430%20L1020%20320%20L1200%20440%20L1200%20720%20L0%20720%20Z%27%20fill%3D%27%23280c42%27%20opacity%3D%27.85%27/%3E%0A%20%20%20%20%20%20%3Cpath%20d%3D%27M0%20570%20L250%20430%20L480%20540%20L740%20410%20L980%20530%20L1200%20460%20L1200%20720%20L0%20720%20Z%27%20fill%3D%27%23180629%27/%3E%0A%20%20%20%20%20%20%3Cpath%20d%3D%27M0%20640%20L320%20550%20L620%20630%20L920%20540%20L1200%20620%20L1200%20720%20L0%20720%20Z%27%20fill%3D%27%230d0417%27/%3E%0A%20%20%20%20%3C/svg%3E"};\nconst THEMES = [\n  {\n    id: \'obsidian_topo\', name: \'Обсидиан Топо\', sub: \'Графит + платина и шампань\',\n    bg: \'#09090b\', panel: \'#111115\', card: \'#16161b\', input: \'#0c0c0f\',\n    border: \'rgba(255, 255, 255, 0.12)\', accent: \'#e2c792\', accentSoft: \'rgba(226, 199, 146, 0.16)\',\n    gradMain: \'linear-gradient(135deg, #f4f4f5 0%, #d4d4d8 48%, #e2c792 100%)\',\n    gradBorder: \'linear-gradient(135deg, rgba(255,255,255,0.22) 0%, rgba(226,199,146,0.26) 50%, rgba(255,255,255,0.08) 100%)\',\n    topoBg: [\'#141418\', \'#09090b\', \'#050507\'], topoMajor: \'rgba(242, 244, 248, 0.34)\', topoMinor: \'rgba(218, 222, 232, 0.16)\'\n  },\n  {\n    id: \'emerald_carbon\', name: \'Изумрудный Карбон\', sub: \'Глубокий малахит и серебро\',\n    bg: \'#060d0b\', panel: \'#0b1613\', card: \'#10201b\', input: \'#07100e\',\n    border: \'rgba(52, 211, 153, 0.18)\', accent: \'#6ee7b7\', accentSoft: \'rgba(52, 211, 153, 0.16)\',\n    gradMain: \'linear-gradient(135deg, #d1fae5 0%, #6ee7b7 50%, #10b981 100%)\',\n    gradBorder: \'linear-gradient(135deg, rgba(110,231,183,0.32) 0%, rgba(16,185,129,0.20) 50%, rgba(255,255,255,0.08) 100%)\',\n    topoBg: [\'#0b1c17\', \'#060d0b\', \'#030806\'], topoMajor: \'rgba(110, 231, 183, 0.34)\', topoMinor: \'rgba(52, 211, 153, 0.15)\'\n  },\n  {\n    id: \'royal_sapphire\', name: \'Королевский Сапфир\', sub: \'Ночной сапфир и ледяная сталь\',\n    bg: \'#060913\', panel: \'#0b1020\', card: \'#11182d\', input: \'#070b17\',\n    border: \'rgba(96, 165, 250, 0.20)\', accent: \'#93c5fd\', accentSoft: \'rgba(96, 165, 250, 0.17)\',\n    gradMain: \'linear-gradient(135deg, #e0f2fe 0%, #93c5fd 50%, #3b82f6 100%)\',\n    gradBorder: \'linear-gradient(135deg, rgba(147,197,253,0.34) 0%, rgba(59,130,246,0.22) 50%, rgba(255,255,255,0.08) 100%)\',\n    topoBg: [\'#0d1730\', \'#060913\', \'#03050a\'], topoMajor: \'rgba(147, 197, 253, 0.34)\', topoMinor: \'rgba(96, 165, 250, 0.15)\'\n  },\n  {\n    id: \'burgundy_gold\', name: \'Бургунди & Золото\', sub: \'Тёмный рубин и тёплое золото\',\n    bg: \'#100709\', panel: \'#190b0f\', card: \'#231015\', input: \'#13080b\',\n    border: \'rgba(244, 63, 94, 0.20)\', accent: \'#fda4af\', accentSoft: \'rgba(244, 63, 94, 0.16)\',\n    gradMain: \'linear-gradient(135deg, #ffe4e6 0%, #fb7185 52%, #e2c792 100%)\',\n    gradBorder: \'linear-gradient(135deg, rgba(251,113,133,0.32) 0%, rgba(226,199,146,0.26) 50%, rgba(255,255,255,0.08) 100%)\',\n    topoBg: [\'#220c12\', \'#100709\', \'#090305\'], topoMajor: \'rgba(253, 164, 175, 0.32)\', topoMinor: \'rgba(226, 199, 146, 0.16)\'\n  },\n  {\n    id: \'amethyst_lux\', name: \'Аметист Люкс\', sub: \'Графитовый фиолет и платина\',\n    bg: \'#0b0813\', panel: \'#130e20\', card: \'#1a142b\', input: \'#0e0a18\',\n    border: \'rgba(192, 132, 252, 0.20)\', accent: \'#d8b4fe\', accentSoft: \'rgba(192, 132, 252, 0.17)\',\n    gradMain: \'linear-gradient(135deg, #f3e8ff 0%, #c084fc 52%, #a855f7 100%)\',\n    gradBorder: \'linear-gradient(135deg, rgba(216,180,254,0.34) 0%, rgba(168,85,247,0.22) 50%, rgba(255,255,255,0.08) 100%)\',\n    topoBg: [\'#1a1130\', \'#0b0813\', \'#06040a\'], topoMajor: \'rgba(216, 180, 254, 0.33)\', topoMinor: \'rgba(168, 85, 247, 0.15)\'\n  },\n  {\n    id: \'amber_onyx\', name: \'Янтарный Оникс\', sub: \'Чёрный оникс и литая бронза\',\n    bg: \'#0d0906\', panel: \'#16100b\', card: \'#1f160f\', input: \'#100b08\',\n    border: \'rgba(251, 191, 36, 0.20)\', accent: \'#fcd34d\', accentSoft: \'rgba(245, 158, 11, 0.16)\',\n    gradMain: \'linear-gradient(135deg, #fef3c7 0%, #fbbf24 52%, #d97706 100%)\',\n    gradBorder: \'linear-gradient(135deg, rgba(252,211,77,0.34) 0%, rgba(217,119,6,0.24) 50%, rgba(255,255,255,0.08) 100%)\',\n    topoBg: [\'#1f140a\', \'#0d0906\', \'#070503\'], topoMajor: \'rgba(252, 211, 77, 0.32)\', topoMinor: \'rgba(245, 158, 11, 0.15)\'\n  },\n  {\n    id: \'arctic_titan\', name: \'Арктический Титан\', sub: \'Холодный титан и бирюза\',\n    bg: \'#060c0f\', panel: \'#0b151a\', card: \'#101f26\', input: \'#081014\',\n    border: \'rgba(34, 211, 238, 0.20)\', accent: \'#67e8f9\', accentSoft: \'rgba(34, 211, 238, 0.16)\',\n    gradMain: \'linear-gradient(135deg, #ecfeff 0%, #67e8f9 50%, #06b6d4 100%)\',\n    gradBorder: \'linear-gradient(135deg, rgba(103,232,249,0.34) 0%, rgba(6,182,212,0.22) 50%, rgba(255,255,255,0.08) 100%)\',\n    topoBg: [\'#0b1e26\', \'#060c0f\', \'#030608\'], topoMajor: \'rgba(103, 232, 249, 0.34)\', topoMinor: \'rgba(34, 211, 238, 0.15)\'\n  },\n  {\n    id: \'kyoto_sakura\', name: \'Киото Сакура\', sub: \'Ночной шёлк и розовый жемчуг\',\n    bg: \'#10080d\', panel: \'#1a0e16\', card: \'#24141f\', input: \'#130a10\',\n    border: \'rgba(244, 114, 182, 0.20)\', accent: \'#f9a8d4\', accentSoft: \'rgba(244, 114, 182, 0.16)\',\n    gradMain: \'linear-gradient(135deg, #fce7f3 0%, #f472b6 52%, #db2777 100%)\',\n    gradBorder: \'linear-gradient(135deg, rgba(249,168,212,0.34) 0%, rgba(219,39,119,0.22) 50%, rgba(255,255,255,0.08) 100%)\',\n    topoBg: [\'#210f1b\', \'#10080d\', \'#080407\'], topoMajor: \'rgba(249, 168, 212, 0.32)\', topoMinor: \'rgba(244, 114, 182, 0.15)\'\n  },\n  {\n    id: \'monochrome_gold\', name: \'Золотой Монолит\', sub: \'Матовый чёрный и 24K золото\',\n    bg: \'#070708\', panel: \'#0f0f11\', card: \'#151518\', input: \'#0a0a0c\',\n    border: \'rgba(212, 175, 55, 0.24)\', accent: \'#eab308\', accentSoft: \'rgba(212, 175, 55, 0.16)\',\n    gradMain: \'linear-gradient(135deg, #fef08a 0%, #eab308 50%, #a16207 100%)\',\n    gradBorder: \'linear-gradient(135deg, rgba(254,240,138,0.35) 0%, rgba(212,175,55,0.28) 50%, rgba(255,255,255,0.08) 100%)\',\n    topoBg: [\'#14120c\', \'#080809\', \'#040405\'], topoMajor: \'rgba(234, 197, 102, 0.36)\', topoMinor: \'rgba(212, 175, 55, 0.16)\'\n  },\n];\nlet CURRENT_THEME = \'neon_ring\';\nlet BG_IMAGE_ENABLED = true;\nlet CUSTOM_BG_DATA = \'\';\nlet BG_DIM = 20;\n\nlet TOPO_ANIM_ENABLED = true;\nlet _TOPO_RAF = null;\n\nfunction _startTopoAnimation() {\n  const canvas = document.getElementById(\'topo-bg-canvas\');\n  if (!canvas) return;\n  if (_TOPO_RAF) return;\n  const ctx = canvas.getContext(\'2d\');\n  let w = 0, h = 0, dpr = 1;\n\n  function resize() {\n    dpr = Math.min(window.devicePixelRatio || 1, 1.5);\n    w = window.innerWidth;\n    h = window.innerHeight;\n    canvas.width = Math.floor(w * dpr);\n    canvas.height = Math.floor(h * dpr);\n    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);\n  }\n  resize();\n  window.addEventListener(\'resize\', resize);\n\n  // Smooth organic scalar field producing flowing topographic contour rings\n  function field(x, y, t) {\n    return (\n      Math.sin(x * 1.35 + t * 0.32) * Math.cos(y * 1.15 - t * 0.24) +\n      0.62 * Math.sin(x * 0.72 - y * 0.94 + t * 0.21) +\n      0.45 * Math.cos(Math.hypot(x - 2.1 + Math.sin(t * 0.16) * 0.7, y - 1.4 + Math.cos(t * 0.19) * 0.6) * 1.55) +\n      0.38 * Math.sin(Math.hypot(x + 1.6 - Math.cos(t * 0.14) * 0.6, y + 1.2 + Math.sin(t * 0.17) * 0.5) * 1.35)\n    );\n  }\n\n  const cols = 58, rows = 36;\n  const grid = new Float32Array((cols + 1) * (rows + 1));\n  const levels = [-1.45, -1.02, -0.58, -0.15, 0.28, 0.72, 1.16, 1.58];\n  let lastFrame = 0;\n\n  function draw(now) {\n    if (!TOPO_ANIM_ENABLED) {\n      _TOPO_RAF = null;\n      return;\n    }\n    _TOPO_RAF = requestAnimationFrame(draw);\n    if (now - lastFrame < 33) return; // ~30 FPS, ultra-smooth & low CPU\n    lastFrame = now;\n\n    const t = now * 0.00055;\n    ctx.clearRect(0, 0, w, h);\n\n    const activeT = THEMES.find(x => x.id === CURRENT_THEME) || THEMES[0];\n    const tBg = activeT.topoBg || [\'#141418\', \'#09090b\', \'#050507\'];\n    const tMaj = activeT.topoMajor || \'rgba(242, 244, 248, 0.34)\';\n    const tMin = activeT.topoMinor || \'rgba(218, 222, 232, 0.16)\';\n\n    const grad = ctx.createRadialGradient(w * 0.25, h * 0.2, 40, w * 0.5, h * 0.5, Math.max(w, h) * 0.85);\n    grad.addColorStop(0, tBg[0]);\n    grad.addColorStop(0.55, tBg[1]);\n    grad.addColorStop(1, tBg[2]);\n    ctx.fillStyle = grad;\n    ctx.fillRect(0, 0, w, h);\n\n    const scaleX = 4.6 / cols;\n    const scaleY = (4.6 * (h / Math.max(w, 1))) / rows;\n    for (let j = 0; j <= rows; j++) {\n      const fy = j * scaleY - 1.5;\n      const rowOff = j * (cols + 1);\n      for (let i = 0; i <= cols; i++) {\n        grid[rowOff + i] = field(i * scaleX - 2.0, fy, t);\n      }\n    }\n\n    const cw = w / cols;\n    const ch = h / rows;\n    ctx.lineCap = \'round\';\n    ctx.lineJoin = \'round\';\n\n    for (let li = 0; li < levels.length; li++) {\n      const lv = levels[li];\n      const isMajor = (li % 2 === 0);\n      ctx.beginPath();\n      ctx.strokeStyle = isMajor ? tMaj : tMin;\n      ctx.lineWidth = isMajor ? 1.75 : 1.15;\n\n      for (let j = 0; j < rows; j++) {\n        const y0 = j * ch;\n        const y1 = y0 + ch;\n        const r0 = j * (cols + 1);\n        const r1 = r0 + (cols + 1);\n        for (let i = 0; i < cols; i++) {\n          const v0 = grid[r0 + i];\n          const v1 = grid[r0 + i + 1];\n          const v2 = grid[r1 + i + 1];\n          const v3 = grid[r1 + i];\n\n          let idx = 0;\n          if (v0 > lv) idx |= 1;\n          if (v1 > lv) idx |= 2;\n          if (v2 > lv) idx |= 4;\n          if (v3 > lv) idx |= 8;\n          if (idx === 0 || idx === 15) continue;\n\n          const x0 = i * cw;\n          const x1 = x0 + cw;\n          const topX = x0 + ((lv - v0) / (v1 - v0 || 1e-6)) * cw;\n          const rightY = y0 + ((lv - v1) / (v2 - v1 || 1e-6)) * ch;\n          const botX = x0 + ((lv - v3) / (v2 - v3 || 1e-6)) * cw;\n          const leftY = y0 + ((lv - v0) / (v3 - v0 || 1e-6)) * ch;\n\n          switch (idx) {\n            case 1: case 14: ctx.moveTo(x0, leftY); ctx.lineTo(topX, y0); break;\n            case 2: case 13: ctx.moveTo(topX, y0); ctx.lineTo(x1, rightY); break;\n            case 3: case 12: ctx.moveTo(x0, leftY); ctx.lineTo(x1, rightY); break;\n            case 4: case 11: ctx.moveTo(x1, rightY); ctx.lineTo(botX, y1); break;\n            case 5:\n              ctx.moveTo(x0, leftY); ctx.lineTo(topX, y0);\n              ctx.moveTo(x1, rightY); ctx.lineTo(botX, y1);\n              break;\n            case 6: case 9: ctx.moveTo(topX, y0); ctx.lineTo(botX, y1); break;\n            case 7: case 8: ctx.moveTo(x0, leftY); ctx.lineTo(botX, y1); break;\n            case 10:\n              ctx.moveTo(topX, y0); ctx.lineTo(x1, rightY);\n              ctx.moveTo(x0, leftY); ctx.lineTo(botX, y1);\n              break;\n          }\n        }\n      }\n      ctx.stroke();\n    }\n  }\n  _TOPO_RAF = requestAnimationFrame(draw);\n}\n\nfunction _stopTopoAnimation() {\n  if (_TOPO_RAF) {\n    cancelAnimationFrame(_TOPO_RAF);\n    _TOPO_RAF = null;\n  }\n}\n\nasync function toggleTopoAnim(isOn) {\n  TOPO_ANIM_ENABLED = !!isOn;\n  applyThemeBackground();\n  const prefs = await pywebview.api.get_gui_prefs();\n  prefs.topo_anim = TOPO_ANIM_ENABLED;\n  await pywebview.api.save_gui_prefs(prefs);\n  showToast(TOPO_ANIM_ENABLED ? \'Анимация топографии включена\' : \'Анимация топографии выключена\');\n}\n\nfunction applyThemeBackground() {\n  const t = THEMES.find(x => x.id === CURRENT_THEME) || THEMES[0];\n  document.documentElement.style.setProperty(\'--bg-dim\', (BG_DIM / 100).toFixed(2));\n  document.body.classList.add(\'lux-ui\');\n  const topoChk = document.getElementById(\'theme-topo-toggle\');\n  if (topoChk) topoChk.checked = !!TOPO_ANIM_ENABLED;\n\n  if (CUSTOM_BG_DATA && BG_IMAGE_ENABLED) {\n    document.body.classList.remove(\'topo-anim-on\');\n    _stopTopoAnimation();\n    document.body.classList.add(\'bg-img-on\');\n    document.body.style.backgroundImage = `url("${CUSTOM_BG_DATA}")`;\n    return;\n  }\n\n  if (TOPO_ANIM_ENABLED) {\n    document.body.classList.add(\'topo-anim-on\');\n    document.body.classList.remove(\'bg-img-on\');\n    document.body.style.backgroundImage = \'\';\n    _startTopoAnimation();\n    return;\n  }\n\n  document.body.classList.remove(\'topo-anim-on\');\n  _stopTopoAnimation();\n  document.body.classList.remove(\'bg-img-on\');\n  document.body.style.backgroundImage = \'\';\n}\n\nfunction applyThemeObj(t) {\n  CURRENT_THEME = t.id;\n  const r = document.documentElement.style;\n  r.setProperty(\'--bg-main\', t.bg);\n  r.setProperty(\'--bg-panel\', t.panel);\n  r.setProperty(\'--bg-card\', t.card);\n  r.setProperty(\'--bg-input\', t.input);\n  r.setProperty(\'--border-subtle\', t.border);\n  r.setProperty(\'--grad-main\', t.gradMain);\n  r.setProperty(\'--grad-border\', t.gradBorder);\n  r.setProperty(\'--lux-accent\', t.accent || \'#e2c792\');\n  r.setProperty(\'--lux-accent-soft\', t.accentSoft || \'rgba(226,199,146,0.16)\');\n  r.setProperty(\'--lux-border\', t.border || \'rgba(255,255,255,0.12)\');\n  applyThemeBackground();\n}\n\nasync function selectTheme(id) {\n  const t = THEMES.find(x => x.id === id) || THEMES[0];\n  applyThemeObj(t);\n  renderThemeGrid();\n  const prefs = await pywebview.api.get_gui_prefs();\n  prefs.theme = t.id;\n  await pywebview.api.save_gui_prefs(prefs);\n  showToast(`Тема «${t.name}» применена`);\n}\n\nfunction applyRandomTheme() {\n  const others = THEMES.filter(t => t.id !== CURRENT_THEME);\n  const pick = others[Math.floor(Math.random() * others.length)] || THEMES[0];\n  selectTheme(pick.id);\n}\n\nasync function toggleThemeBg(isOn) {\n  BG_IMAGE_ENABLED = !!isOn;\n  applyThemeBackground();\n  const prefs = await pywebview.api.get_gui_prefs();\n  prefs.bg_enabled = BG_IMAGE_ENABLED;\n  await pywebview.api.save_gui_prefs(prefs);\n  showToast(BG_IMAGE_ENABLED ? \'Фоновая картинка включена\' : \'Фоновая картинка выключена\');\n}\n\nasync function updateBgDim(val, save) {\n  BG_DIM = isNaN(parseInt(val)) ? 20 : parseInt(val);\n  const lbl = document.getElementById(\'theme-bg-dim-val\');\n  if (lbl) lbl.textContent = BG_DIM + \'%\';\n  applyThemeBackground();\n  if (save) {\n    const prefs = await pywebview.api.get_gui_prefs();\n    prefs.bg_dim = BG_DIM;\n    await pywebview.api.save_gui_prefs(prefs);\n  }\n}\n\nasync function pickCustomBg() {\n  const res = await pywebview.api.pick_custom_bg();\n  if (res.ok && res.data_url) {\n    CUSTOM_BG_DATA = res.data_url;\n    BG_IMAGE_ENABLED = true;\n    const bt = document.getElementById(\'theme-bg-toggle\');\n    if (bt) bt.checked = true;\n    applyThemeBackground();\n    showToast(\'Своя фоновая картинка установлена!\');\n  } else if (res.error) {\n    showToast(\'Ошибка: \' + res.error);\n  }\n}\n\nasync function resetCustomBg() {\n  await pywebview.api.clear_custom_bg();\n  CUSTOM_BG_DATA = \'\';\n  applyThemeBackground();\n  showToast(\'Возвращена стандартная картинка темы\');\n}\n\nfunction renderThemeGrid() {\n  const grid = document.getElementById(\'theme-grid\');\n  if (!grid) return;\n  grid.innerHTML = THEMES.map(t => {\n    const bg0 = (t.topoBg && t.topoBg[0]) || t.bg;\n    const bg1 = (t.topoBg && t.topoBg[2]) || \'#050507\';\n    const maj = t.topoMajor || \'rgba(255,255,255,0.35)\';\n    const min = t.topoMinor || \'rgba(255,255,255,0.16)\';\n    return `\n    <div class="theme-card ${t.id === CURRENT_THEME ? \'active\' : \'\'}" onclick="selectTheme(\'${t.id}\')">\n      <div class="theme-preview" style="background:radial-gradient(circle at 25% 25%, ${bg0}, ${bg1}); position:relative; overflow:hidden; border:1px solid ${t.border};">\n        <svg viewBox="0 0 220 70" preserveAspectRatio="none" style="position:absolute; inset:0; width:100%; height:100%; opacity:0.95;">\n          <path d="M-10,55 C35,20 75,65 130,35 C170,12 200,32 230,15" fill="none" stroke="${maj}" stroke-width="1.6"/>\n          <path d="M-10,32 C45,5 95,48 150,20 C185,5 205,22 230,8" fill="none" stroke="${min}" stroke-width="1.2"/>\n          <ellipse cx="62" cy="36" rx="34" ry="16" fill="none" stroke="${maj}" stroke-width="1.4"/>\n          <ellipse cx="172" cy="48" rx="40" ry="18" fill="none" stroke="${min}" stroke-width="1.2"/>\n        </svg>\n        <div class="tp-bar" style="background:${t.gradMain}; position:relative; z-index:2;"></div>\n      </div>\n      <div class="theme-name">${t.name}</div>\n      <div class="theme-sub">${t.sub}</div>\n    </div>`;\n  }).join(\'\');\n  const pt = document.getElementById(\'theme-priv-toggle\');\n  if (pt) pt.checked = document.body.classList.contains(\'privacy-on\');\n  const bt = document.getElementById(\'theme-bg-toggle\');\n  if (bt) bt.checked = BG_IMAGE_ENABLED;\n  const sl = document.getElementById(\'theme-bg-dim\');\n  if (sl) sl.value = BG_DIM;\n  const lbl = document.getElementById(\'theme-bg-dim-val\');\n  if (lbl) lbl.textContent = BG_DIM + \'%\';\n}\n\nasync function togglePrivacy(forceState) {\n  const isOn = typeof forceState === \'boolean\' ? forceState : !document.body.classList.contains(\'privacy-on\');\n  document.body.classList.toggle(\'privacy-on\', isOn);\n  const pt = document.getElementById(\'theme-priv-toggle\');\n  if (pt) pt.checked = isOn;\n  const prefs = await pywebview.api.get_gui_prefs();\n  prefs.privacy = isOn;\n  await pywebview.api.save_gui_prefs(prefs);\n  showToast(isOn ? \'Режим приватности включён\' : \'Режим приватности выключен\');\n}\n\nasync function saveWithdrawFee() {\n  const val = parseFloat(document.getElementById(\'withdraw-fee-sel\').value) || 0;\n  const prefs = await pywebview.api.get_gui_prefs();\n  prefs.withdraw_fee = val;\n  await pywebview.api.save_gui_prefs(prefs);\n  loadDashboard();\n  showToast(`Комиссия на вывод установлена: ${val}%`);\n}\n\n// --- BULK LOT ACTIONS (ENABLE / DISABLE / DELETE) ---\nasync function bulkLotAction(action) {\n  const ids = Array.from(SELECTED_LOT_IDS);\n  if (!ids.length) return showToast(\'Отметь галочками хотя бы один лот\');\n  if (action === \'delete\' && !confirm(`Точно удалить ${ids.length} лот(ов) с FunPay? Это действие нельзя отменить!`)) return;\n  const st = document.getElementById(\'lots-status\');\n  st.textContent = `Выполняю действие для ${ids.length} лот(ов)...`;\n  const res = await pywebview.api.bulk_lot_action(ids, action);\n  if (res.ok) {\n    st.textContent = `Готово! Обработано: ${res.updated}, ошибок: ${res.errors}`;\n    showToast(`Готово (${res.updated} шт.)`);\n    await loadLotsFromFunPay();\n  } else {\n    st.textContent = \'Ошибка\';\n    showToast(\'Ошибка: \' + res.error);\n  }\n}\n\n// --- LOT CLONER ---\nasync function fetchCloneLot() {\n  const url = document.getElementById(\'clone-url\').value.trim();\n  if (!url) return showToast(\'Вставь ссылку на лот FunPay\');\n  const btn = document.getElementById(\'btn-clone-fetch\');\n  btn.disabled = true;\n  btn.textContent = \'Загружаю...\';\n  try {\n    const res = await pywebview.api.clone_lot_from_url(url);\n    if (res.ok) {\n      document.getElementById(\'cl-title\').value = res.title;\n      document.getElementById(\'cl-desc\').value = res.desc;\n      document.getElementById(\'cl-meta\').value = `${res.price} | ${res.category}`;\n      document.getElementById(\'clone-result\').style.display = \'block\';\n      showToast(\'Данные лота вытянуты!\');\n    } else {\n      showToast(\'Ошибка: \' + res.error);\n    }\n  } finally {\n    btn.disabled = false;\n    btn.textContent = \'Вытянуть данные\';\n  }\n}\n\nfunction sendCloneToTranslator() {\n  document.getElementById(\'tr-ru-title\').value = document.getElementById(\'cl-title\').value;\n  document.getElementById(\'tr-ru-desc\').value = document.getElementById(\'cl-desc\').value;\n  const navBtn = Array.from(document.querySelectorAll(\'.nav-btn\')).find(b => b.textContent.includes(\'Переводчик\'));\n  if (navBtn) switchTab(\'translator\', navBtn);\n  showToast(\'Текст перенесён в переводчик!\');\n}\n\n// --- KEYWORD AUTO-RESPONSE RULES ---\nlet KW_RULES = [];\nasync function loadKeywordRules() {\n  KW_RULES = await pywebview.api.get_keyword_rules();\n  renderKeywordRules();\n}\nfunction renderKeywordRules() {\n  const box = document.getElementById(\'kw-rules-list\');\n  if (!box) return;\n  if (!KW_RULES.length) {\n    box.innerHTML = \'<div style="font-size:12px; color:#9ca3af; padding:10px;">Правил пока нет. Нажми «+ Добавить правило».</div>\';\n    return;\n  }\n  box.innerHTML = KW_RULES.map((r, i) => `\n    <div class="kw-rule-card">\n      <div style="display:flex; gap:8px; align-items:center;">\n        <input type="checkbox" ${r.enabled ? \'checked\' : \'\'} onchange="KW_RULES[${i}].enabled=this.checked" title="Вкл/выкл">\n        <input type="text" value="${(r.keywords || \'\').replace(/"/g, \'&quot;\')}" placeholder="Ключевые слова через | (напр: тут|на месте|в наличии|можно купить)" style="flex:1;" oninput="KW_RULES[${i}].keywords=this.value">\n        <input type="text" value="${r.cooldown || 60}" placeholder="КД сек" title="Пауза между срабатываниями в одном чате (сек)" style="width:70px;" oninput="KW_RULES[${i}].cooldown=parseInt(this.value)||60">\n        <button class="btn btn-danger btn-sm" style="padding:4px 8px;" onclick="KW_RULES.splice(${i},1); renderKeywordRules();">✕</button>\n      </div>\n      <input type="text" value="${(r.response || \'\').replace(/"/g, \'&quot;\')}" placeholder="Текст ответа покупателю..." oninput="KW_RULES[${i}].response=this.value">\n    </div>\n  `).join(\'\');\n}\nfunction addKeywordRule() {\n  KW_RULES.push({ enabled: true, keywords: \'тут|на месте|в наличии|можно купить\', response: \'Ожидайте, продавец скоро подойдёт и обязательно вам ответит.\', cooldown: 120 });\n  renderKeywordRules();\n}\nasync function saveKeywordRules() {\n  const res = await pywebview.api.save_keyword_rules(KW_RULES);\n  showToast(res.ok ? \'Правила сохранены! Нажми Рестарт, если ставил плагин впервые.\' : \'Ошибка: \' + res.error);\n}\n\n\n// --- PLATI SEARCH & SUPPLIERS ---\nlet SUPPLIERS_LIST = [];\n\nasync function loadSuppliers() {\n  try {\n    SUPPLIERS_LIST = await pywebview.api.get_suppliers();\n  } catch (e) {\n    SUPPLIERS_LIST = [];\n  }\n  renderSuppliersList();\n}\n\nfunction findSupplierMatch(lotName, category) {\n  const hay = ((lotName || \'\') + \' \' + (category || \'\')).toLowerCase();\n  let best = null;\n  for (const s of SUPPLIERS_LIST) {\n    const kw = (s.keyword || \'\').trim().toLowerCase();\n    if (!kw) continue;\n    if (hay.includes(kw)) {\n      if (!best || kw.length > (best.keyword || \'\').length) {\n        best = s;\n      }\n    }\n  }\n  return best;\n}\n\nfunction escJsArg(str) {\n  return String(str || \'\').replace(/\\\\/g, \'\\\\\\\\\').replace(/\'/g, "\\\\\'").replace(/"/g, \'&quot;\').replace(/\\n/g, \' \');\n}\n\nfunction renderPlatiCell(lotName, category) {\n  const match = findSupplierMatch(lotName, category);\n  const safeLot = escJsArg(lotName || category || \'\');\n  const safeSuggest = escJsArg((category && category !== \'Steam\' && category !== \'Прочие игры\') ? category : (lotName || \'\'));\n  if (match) {\n    const isOut = (match.in_stock === false);\n    const priceStr = (match.last_price !== undefined && match.last_price !== null) ? ` (${Math.round(match.last_price)} ₽)` : \'\';\n    const statusStr = isOut ? \'❌ НЕТ В НАЛИЧИИ! \' : (match.in_stock === true ? \'✅ В наличии\' : \'\');\n    const tip = `${statusStr}${match.keyword}${priceStr}${match.note ? \' — \' + match.note : \'\'}\\n${match.url}`.replace(/"/g, \'&quot;\');\n    const safeUrl = escJsArg(match.url);\n    const safeKw = escJsArg(match.keyword);\n    const safeNote = escJsArg(match.note || \'\');\n    const btnCls = isOut ? \'btn-plati-buy warn-out\' : \'btn-plati-buy\';\n    const btnTxt = isOut ? \'⚠️ Нет!\' : `🛒 Купить${priceStr}`;\n    return `<div style="display:flex; gap:4px; align-items:center;">\n      <button class="${btnCls}" title="${tip}" onclick="openSupplierUrl(\'${safeUrl}\')">${btnTxt}</button>\n      <button class="btn-plati-link" title="Изменить ссылку поставщика" onclick="openSupplierModal(\'${safeKw}\', \'${safeUrl}\', \'${safeNote}\')">🔗</button>\n    </div>`;\n  }\n  return `<div style="display:flex; gap:4px; align-items:center;">\n    <button class="btn-plati-search" title="Найти игру на Plati.market" onclick="searchPlatiLot(\'${safeLot}\')">🔍 Plati</button>\n    <button class="btn-plati-link" title="Привязать ссылку поставщика" onclick="openSupplierModal(\'${safeSuggest}\', \'\', \'\')">🔗</button>\n  </div>`;\n}\n\nfunction toggleSuppliersBox() {\n  const box = document.getElementById(\'suppliers-box\');\n  box.style.display = box.style.display === \'none\' ? \'block\' : \'none\';\n  if (box.style.display === \'block\') loadSuppliers();\n}\n\nfunction renderSuppliersList() {\n  const box = document.getElementById(\'suppliers-list\');\n  if (!box) return;\n  if (!SUPPLIERS_LIST.length) {\n    box.innerHTML = \'<div style="font-size:12px; color:#9ca3af; padding:4px 2px;">Сохранённых поставщиков пока нет. Нажми 🔗 рядом с любым заказом или добавь игру выше.</div>\';\n    return;\n  }\n  box.innerHTML = SUPPLIERS_LIST.map(s => {\n    const safeUrl = escJsArg(s.url);\n    const safeKw = escJsArg(s.keyword);\n    const safeNote = escJsArg(s.note || \'\');\n    let badges = \'\';\n    let rowCls = \'sup-row\';\n    if (s.check_error) {\n      badges += `<span class="sup-badge err" title="${String(s.check_error).replace(/"/g, \'&quot;\')}">⚠️ Ошибка</span>`;\n    } else {\n      if (s.in_stock === false) {\n        badges += `<span class="sup-badge out">❌ Нет в наличии</span>`;\n        rowCls += \' row-out\';\n      } else if (s.in_stock === true) {\n        badges += `<span class="sup-badge ok">✅ В наличии</span>`;\n      }\n      if (s.last_price !== undefined && s.last_price !== null) {\n        badges += `<span class="sup-badge" style="background:rgba(255,255,255,0.08); color:#fff;">${Math.round(s.last_price)} ₽</span>`;\n      }\n      if (s.price_diff && Math.abs(s.price_diff) >= 1) {\n        if (s.price_diff > 0) {\n          badges += `<span class="sup-badge up" title="Цена выросла по сравнению с прошлой проверкой">🔺 +${Math.round(s.price_diff)} ₽</span>`;\n          if (s.in_stock !== false) rowCls += \' row-up\';\n        } else {\n          badges += `<span class="sup-badge down" title="Цена снизилась">🔻 ${Math.round(s.price_diff)} ₽</span>`;\n        }\n      }\n    }\n    const timeBadge = s.checked_at ? `<span style="font-size:10.5px; color:#6b7280; white-space:nowrap;">${s.checked_at}</span>` : \'\';\n    return `<div class="${rowCls}">\n      <b style="color:#4ade80; min-width:115px;">${s.keyword}</b>\n      <span style="color:#9ca3af; flex:1; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" title="${s.url}">${s.note ? s.note + \' • \' : \'\'}${s.url}</span>\n      ${badges}\n      ${timeBadge}\n      <button class="btn-plati-link" title="Проверить цену и наличие сейчас" onclick="checkOneSupplierPlati(\'${safeKw}\')">🔄</button>\n      <button class="btn-plati-buy" style="padding:3px 8px;" onclick="openSupplierUrl(\'${safeUrl}\')">🛒</button>\n      <button class="btn-plati-link" onclick="openSupplierModal(\'${safeKw}\', \'${safeUrl}\', \'${safeNote}\')">✏️</button>\n      <button class="btn btn-dark btn-sm" style="padding:3px 7px;" onclick="deleteSupplier(\'${safeKw}\')">✕</button>\n    </div>`;\n  }).join(\'\');\n}\n\nasync function saveSupplierFromBox() {\n  const kw = document.getElementById(\'sup-kw\').value.trim();\n  const url = document.getElementById(\'sup-url\').value.trim();\n  const note = document.getElementById(\'sup-note\').value.trim();\n  if (!kw || !url) return showToast(\'Укажи название игры и ссылку на Plati\');\n  SUPPLIERS_LIST = await pywebview.api.save_supplier(kw, url, note);\n  document.getElementById(\'sup-kw\').value = \'\';\n  document.getElementById(\'sup-url\').value = \'\';\n  document.getElementById(\'sup-note\').value = \'\';\n  renderSuppliersList();\n  loadDashboard();\n  if (LOADED_LOTS.length) renderLotsTable();\n  showToast(`Поставщик для «${kw}» сохранён!`);\n}\n\nfunction openSupplierModal(kw, url, note) {\n  document.getElementById(\'sm-kw\').value = kw || \'\';\n  document.getElementById(\'sm-url\').value = url || \'\';\n  document.getElementById(\'sm-note\').value = note || \'\';\n  document.getElementById(\'supplier-modal\').classList.add(\'open\');\n}\n\nfunction closeSupplierModal() {\n  document.getElementById(\'supplier-modal\').classList.remove(\'open\');\n}\n\nasync function saveSupplierFromModal() {\n  const kw = document.getElementById(\'sm-kw\').value.trim();\n  const url = document.getElementById(\'sm-url\').value.trim();\n  const note = document.getElementById(\'sm-note\').value.trim();\n  if (!kw || !url) return showToast(\'Укажи ключевое слово и ссылку\');\n  SUPPLIERS_LIST = await pywebview.api.save_supplier(kw, url, note);\n  closeSupplierModal();\n  renderSuppliersList();\n  loadDashboard();\n  if (LOADED_LOTS.length) renderLotsTable();\n  showToast(`Ссылка для «${kw}» привязана!`);\n}\n\nasync function deleteSupplier(kw) {\n  SUPPLIERS_LIST = await pywebview.api.delete_supplier(kw);\n  renderSuppliersList();\n  loadDashboard();\n  if (LOADED_LOTS.length) renderLotsTable();\n  showToast(\'Поставщик удалён\');\n}\n\nasync function openSupplierUrl(url) {\n  await pywebview.api.open_url(url);\n}\n\nasync function searchPlatiLot(lotName) {\n  await pywebview.api.search_plati(lotName, true);\n}\n\nasync function searchPlatiRaw(q) {\n  if (!q || !q.trim()) return showToast(\'Введи название игры\');\n  await pywebview.api.search_plati(q.trim(), false);\n}\n\n\n\nasync function autoMatchPlatiFromLots() {\n  if (!LOADED_LOTS.length) {\n    showToast(\'Сначала загружаю твои лоты с FunPay...\');\n    await loadLotsFromFunPay();\n    if (!LOADED_LOTS.length) return;\n  }\n  const targetLots = SELECTED_LOT_IDS.size > 0\n    ? LOADED_LOTS.filter(l => SELECTED_LOT_IDS.has(l.id))\n    : LOADED_LOTS;\n\n  const btn = document.getElementById(\'btn-automatch-lots\');\n  const st = document.getElementById(\'lots-status\');\n  btn.disabled = true;\n  btn.textContent = \'Ищу на Plati...\';\n  st.textContent = `Автоподбор поставщиков для ${targetLots.length} лот(ов)... подожди`;\n  try {\n    const res = await pywebview.api.auto_match_plati_suppliers(targetLots);\n    if (res.ok) {\n      SUPPLIERS_LIST = res.items;\n      renderSuppliersList();\n      renderLotsTable();\n      st.textContent = `Автоподбор готов: найдено ${res.matched}, уже были ${res.skipped}, не найдено ${res.not_found}`;\n      showToast(`Подобрано поставщиков: ${res.matched} (уже были: ${res.skipped})`);\n    } else {\n      st.textContent = \'Ошибка автоподбора\';\n      showToast(\'Ошибка: \' + res.error);\n    }\n  } finally {\n    btn.disabled = false;\n    btn.textContent = \'🤖 Автоподбор Plati\';\n  }\n}\n\nasync function autoMatchPlatiFromDashboard() {\n  const btn = document.getElementById(\'btn-automatch-dash\');\n  btn.disabled = true;\n  btn.textContent = \'Загружаю лоты...\';\n  try {\n    let lots = LOADED_LOTS;\n    if (!lots.length) {\n      const lres = await pywebview.api.fetch_fp_lots();\n      if (!lres.ok) return showToast(\'Ошибка загрузки лотов FunPay: \' + lres.error);\n      LOADED_LOTS = lres.lots;\n      lots = LOADED_LOTS;\n    }\n    if (!lots.length) return showToast(\'На аккаунте FunPay не найдено активных лотов\');\n    btn.textContent = `Ищу (${lots.length})...`;\n    const res = await pywebview.api.auto_match_plati_suppliers(lots);\n    if (res.ok) {\n      SUPPLIERS_LIST = res.items;\n      renderSuppliersList();\n      loadDashboard();\n      if (LOADED_LOTS.length) renderLotsTable();\n      showToast(`Готово! Подобрано: ${res.matched} • Уже были: ${res.skipped} • Не найдено: ${res.not_found}`);\n    } else {\n      showToast(\'Ошибка: \' + res.error);\n    }\n  } finally {\n    btn.disabled = false;\n    btn.textContent = \'🤖 Автоподбор по лотам\';\n  }\n}\n\n\nlet SG_DATA = null;\n\n\nlet SGD_ITEMS = [];\nlet SGD_SELECTED = new Set();\n\nconst SGD_DEFAULT_TITLE = "🟥▬▬ι═══════ﺤ🟥🔴⭕{GAME}🔴⭕ 💛{REGION_CAPS}💛🎁Подарком в Steam🎁";\nconst SGD_DEFAULT_DESC = `👉Пожалуйста! Перед покупкой напишите продавцу.\n\n⬇️ Способ получения товара:\n🟦Оплатите заказ и пришлите ссылку на ваш стим профиль\n🟦Примите заявку в друзья и получите подарок\n🟦После получения подтвердите выполнения заказа.\n🕗Срок выполнения - 5-10 минут.\n\n🔺Только для аккаунтов с регионом {REGION}\nПроверить ваш регион аккаунта можно здесь - https://store.steampowered.com/account\n\n✏️Если вам нужны другие игры, издания или дополнения - Пишите👌`;\n\nasync function loadSgDiscountsTab() {\n  const res = await pywebview.api.sg_get_state();\n  if (res.ok) {\n    SG_DATA = res.data;\n    const tpl = (SG_DATA.template) || {};\n    document.getElementById(\'sgd-tpl-title\').value = tpl.title || SGD_DEFAULT_TITLE;\n    document.getElementById(\'sgd-tpl-desc\').value = tpl.desc || SGD_DEFAULT_DESC;\n  }\n  sgdPopulateDonorLots();\n  if (!LOADED_LOTS || !LOADED_LOTS.length) {\n    await sgdLoadDonorLots();\n  }\n}\n\nfunction sgdPopulateDonorLots() {\n  const sel = document.getElementById(\'sgd-donor-lot\');\n  if (!sel) return;\n  const prev = sel.value;\n  const lots = LOADED_LOTS || [];\n  if (!lots.length) {\n    sel.innerHTML = \'<option value="">-- Нажми «Обновить мои лоты» --</option>\';\n    return;\n  }\n  sel.innerHTML = lots.map(l => `<option value="${l.id}">[${l.category}] #${l.id} • ${(l.title || \'\').slice(0, 48)}</option>`).join(\'\');\n  if (prev && lots.some(l => String(l.id) === String(prev))) {\n    sel.value = prev;\n  } else {\n    // Prefer "Прочие игры" / "Ключи прочих игр" (gift lot first) as default fallback donor\n    const isOtherGames = (c) => /прочи[хе]\\s+игр/i.test(c || \'\');\n    const giftLot =\n      lots.find(l => isOtherGames(l.category) && /подарк/i.test(l.title || \'\')) ||\n      lots.find(l => isOtherGames(l.category)) ||\n      lots.find(l => /подарки.*steam|gifts.*steam/i.test(l.category || \'\')) ||\n      lots.find(l => /^ключи steam$/i.test((l.category || \'\').trim()));\n    if (giftLot) sel.value = giftLot.id;\n  }\n}\n\nasync function sgdLoadDonorLots() {\n  showToast(\'Загружаю твои лоты FunPay для выбора категории-донора...\');\n  const res = await pywebview.api.fetch_fp_lots();\n  if (res.ok) {\n    LOADED_LOTS = res.lots;\n    sgdPopulateDonorLots();\n    showToast(`Загружено твоих лотов: ${res.lots.length}`);\n  } else {\n    showToast(\'Ошибка загрузки лотов: \' + res.error);\n  }\n}\n\nasync function sgdSaveTemplate() {\n  const title = document.getElementById(\'sgd-tpl-title\').value;\n  const desc = document.getElementById(\'sgd-tpl-desc\').value;\n  const res = await pywebview.api.sgd_save_template(title, desc);\n  if (res.ok) showToast(\'Шаблон оформления сохранён\');\n  else showToast(\'Ошибка: \' + res.error);\n}\n\nasync function sgdFetchDiscounts() {\n  const btn = document.getElementById(\'btn-sgd-fetch\');\n  btn.disabled = true;\n  btn.textContent = \'Загружаю скидки...\';\n  const body = document.getElementById(\'sgd-table-body\');\n  body.innerHTML = \'<tr><td colspan="6" style="text-align:center; color:#94a3b8; padding:24px;">Запрашиваю игры со скидками из SteamGifts Partner API...</td></tr>\';\n  try {\n    const params = {\n      region: document.getElementById(\'sgd-region\').value,\n      min_discount: parseInt(document.getElementById(\'sgd-min-disc\').value) || 0,\n      max_price: parseFloat(document.getElementById(\'sgd-max-price\').value) || 0,\n      only_ru: document.getElementById(\'sgd-only-ru\').checked,\n      search: document.getElementById(\'sgd-search\').value.trim(),\n      page: Math.max(1, parseInt(document.getElementById(\'sgd-page\').value) || 1)\n    };\n    const res = await pywebview.api.sgd_fetch_discounts(params);\n    if (!res.ok) {\n      body.innerHTML = `<tr><td colspan="6" style="text-align:center; color:#f87171; padding:24px;">Ошибка: ${res.error}</td></tr>`;\n      return showToast(\'Ошибка: \' + res.error);\n    }\n    SGD_ITEMS = res.items || [];\n    SGD_SELECTED.clear();\n    document.getElementById(\'sgd-chk-all\').checked = false;\n    sgdRenderTable();\n    showToast(`Найдено игр со скидками: ${SGD_ITEMS.length}`);\n  } finally {\n    btn.disabled = false;\n    btn.textContent = \'Загрузить скидки SteamGifts\';\n  }\n}\n\nfunction sgdRecalcPreview() {\n  if (SGD_ITEMS.length) sgdFetchDiscounts();\n}\n\nfunction sgdToggleAll(checked) {\n  SGD_SELECTED.clear();\n  if (checked) {\n    SGD_ITEMS.forEach(it => SGD_SELECTED.add(it.key));\n  }\n  sgdRenderTable();\n}\n\nfunction sgdToggleOne(key, checked) {\n  if (checked) SGD_SELECTED.add(key);\n  else SGD_SELECTED.delete(key);\n  document.getElementById(\'sgd-sel-cnt\').textContent = `Выбрано: ${SGD_SELECTED.size}`;\n}\n\nfunction sgdRenderTable() {\n  const body = document.getElementById(\'sgd-table-body\');\n  document.getElementById(\'sgd-found-cnt\').textContent = SGD_ITEMS.length;\n  document.getElementById(\'sgd-sel-cnt\').textContent = `Выбрано: ${SGD_SELECTED.size}`;\n  if (!SGD_ITEMS.length) {\n    body.innerHTML = \'<tr><td colspan="6" style="text-align:center; color:#94a3b8; padding:24px;">По этим фильтрам скидок не найдено. Попробуй снизить мин. скидку или увеличить макс. цену.</td></tr>\';\n    return;\n  }\n  body.innerHTML = SGD_ITEMS.map(it => {\n    const chk = SGD_SELECTED.has(it.key) ? \'checked\' : \'\';\n    const imgHtml = it.pic_header\n      ? `<img class="sg-game-thumb" src="${it.pic_header}" referrerpolicy="no-referrer" onerror="if(!this.dataset.fb){this.dataset.fb=\'1\';this.src=this.src.replace(\'cdn.akamai.steamstatic.com\',\'shared.fastly.steamstatic.com\').replace(\'shared.akamai.steamstatic.com\',\'shared.fastly.steamstatic.com\');}else{this.style.display=\'none\';}">`\n      : \'\';\n    const dupTag = it.already_exists ? `<span class="sup-badge up" style="margin-left:6px;">Уже есть лот</span>` : \'\';\n    const profColor = it.net_profit >= 0 ? \'#4ade80\' : \'#f87171\';\n    return `<tr>\n      <td style="text-align:center;"><input type="checkbox" ${chk} onchange="sgdToggleOne(\'${it.key}\', this.checked)"></td>\n      <td>\n        <div style="display:flex; align-items:center; gap:10px;">\n          ${imgHtml}\n          <div>\n            <div style="font-weight:700; color:#f8fafc;">${it.name}${dupTag}</div>\n            <div style="font-size:11px; color:#94a3b8;">${it.id_type}:${it.prod_id}${it.discount_end ? \' • до \' + String(it.discount_end).slice(0, 10) : \'\'}</div>\n          </div>\n        </div>\n      </td>\n      <td><span class="sg-disc-pill">-${it.discount}%</span></td>\n      <td style="font-weight:700;">${Math.round(it.sg_price)} ₽</td>\n      <td style="font-weight:800; color:#fbbf24;">${Math.round(it.fp_price)} ₽</td>\n      <td style="font-weight:700; color:${profColor};">+${Math.round(it.net_profit)} ₽</td>\n    </tr>`;\n  }).join(\'\');\n}\n\nfunction sgdUpdateProgress(done, total, label) {\n  const wrap = document.getElementById(\'sgd-prog-wrap\');\n  const bar = document.getElementById(\'sgd-prog-bar\');\n  const st = document.getElementById(\'sgd-pub-status\');\n  if (!wrap || !bar) return;\n  wrap.style.display = \'block\';\n  const pct = total > 0 ? Math.round((done / total) * 100) : 0;\n  bar.style.width = pct + \'%\';\n  if (st && label) st.textContent = label;\n}\n\nasync function sgdPublishSelected() {\n  if (!SGD_SELECTED.size) return showToast(\'Отметь галочками игры, которые хочешь выставить\');\n  const donorId = document.getElementById(\'sgd-donor-lot\').value;\n  if (!donorId) return showToast(\'Выбери лот-донор FunPay (нажми «Обновить мои лоты»)\');\n\n  const chosen = SGD_ITEMS.filter(it => SGD_SELECTED.has(it.key));\n  const donorObj = (LOADED_LOTS || []).find(l => String(l.id) === String(donorId));\n  const donorCat = donorObj ? (donorObj.category || \'\') : \'\';\n  const smartRoute = document.getElementById(\'sgd-smart-route\').checked;\n  const isGeneralCat = /подарк|gift|ключи steam|прочи[хе]\\s+игр/i.test(donorCat);\n  if (!isGeneralCat && chosen.length > 1) {\n    if (!confirm(`⚠️ ВНИМАНИЕ! Выбранный лот-донор находится в разделе «${donorCat}», а не в «Ключи прочих игр»!\\n\\nНе найденные по своим разделам игры выставятся именно в «${donorCat}». Точно продолжить?`)) return;\n  } else {\n    const routeNote = smartRoute ? ` (с авто-роутингом в «Ключи <Игра>», остальные → «${donorCat || \'выбранный\'}»)` : ` в раздел «${donorCat || \'выбранный\'}»`;\n    if (!confirm(`Выставить на FunPay ${chosen.length} новых лот(ов)${routeNote}?`)) return;\n  }\n\n  await sgdSaveTemplate();\n\n  const btn = document.getElementById(\'btn-sgd-publish\');\n  btn.disabled = true;\n  btn.textContent = \'Выставляю лоты...\';\n  sgdUpdateProgress(0, chosen.length, `Подготовка к публикации ${chosen.length} лотов...`);\n\n  try {\n    const payload = {\n      donor_lot_id: String(donorId),\n      region: document.getElementById(\'sgd-region\').value,\n      tpl_title: document.getElementById(\'sgd-tpl-title\').value,\n      tpl_desc: document.getElementById(\'sgd-tpl-desc\').value,\n      auto_en: document.getElementById(\'sgd-auto-en\').checked,\n      auto_sync: document.getElementById(\'sgd-auto-sync\').checked,\n      skip_dups: document.getElementById(\'sgd-skip-dups\').checked,\n      smart_route: smartRoute,\n      items: chosen\n    };\n    const res = await pywebview.api.sgd_publish_lots(payload);\n    if (res.ok) {\n      sgdUpdateProgress(chosen.length, chosen.length, `Готово! Создано: ${res.created} • Пропущено: ${res.skipped} • Ошибок: ${res.errors}`);\n      showToast(`Готово! Выставлено лотов: ${res.created} (синхронизировано: ${res.linked})`);\n      if (res.created > 0) {\n        await sgdLoadDonorLots();\n      }\n    } else {\n      showToast(\'Ошибка публикации: \' + res.error);\n    }\n  } finally {\n    btn.disabled = false;\n    btn.textContent = \'Выставить выбранные на FunPay\';\n  }\n}\n\nasync function loadSteamGiftsTab() {\n  const res = await pywebview.api.sg_get_state();\n  if (!res.ok) return showToast(\'Ошибка загрузки SteamGifts: \' + res.error);\n  SG_DATA = res.data;\n  const s = SG_DATA.settings || {};\n  document.getElementById(\'sg-token\').value = s.token || \'\';\n  document.getElementById(\'sg-delivery-method\').value = s.delivery_method || \'legacy\';\n  document.getElementById(\'sg-round-mode\').value = s.round_mode || \'ceil1\';\n  document.getElementById(\'sg-markup-rub\').value = s.markup_rub ?? 250;\n  document.getElementById(\'sg-markup-pct\').value = s.markup_pct ?? 0;\n  document.getElementById(\'sg-fee-pct\').value = s.fee_pct ?? 3;\n  document.getElementById(\'sg-interval\').value = s.interval_min ?? 30;\n  document.getElementById(\'sg-auto-sync\').checked = !!s.auto_sync;\n  document.getElementById(\'sg-disable-unavail\').checked = !!s.disable_unavailable;\n  document.getElementById(\'sg-enable-avail\').checked = !!s.enable_available;\n  document.getElementById(\'sg-use-tiers\').checked = (s.use_tiers !== undefined ? !!s.use_tiers : true);\n  document.getElementById(\'sg-tiers-text\').value = s.tiers_text || \'100-800: 200\\n800-1600: 300\\n1600-2600: 400\\n2600-3600: 500\\n3600-4600: 600\\n4600-6000: 800\\n6000-7000: 1000\\n7000-10000: 1500\';\n  sgPopulateFpSelect();\n  sgRenderMappings();\n}\n\nfunction sgPopulateFpSelect() {\n  const sel = document.getElementById(\'sg-fp-lot-select\');\n  if (!sel) return;\n  const cur = sel.value;\n  sel.innerHTML = \'<option value="">-- Выбери лот FunPay (или введи ID ниже) --</option>\' +\n    (LOADED_LOTS || []).map(l => `<option value="${l.id}">#${l.id} • ${Math.round(l.price)} ₽ • ${(l.title || \'\').slice(0, 60)}</option>`).join(\'\');\n  if (cur) sel.value = cur;\n}\n\nasync function sgLoadFpLots() {\n  showToast(\'Загружаю твои лоты с FunPay...\');\n  const res = await pywebview.api.fetch_fp_lots();\n  if (res.ok) {\n    LOADED_LOTS = res.lots;\n    sgPopulateFpSelect();\n    showToast(`Загружено лотов FunPay: ${res.lots.length}`);\n  } else {\n    showToast(\'Ошибка загрузки лотов: \' + res.error);\n  }\n}\n\nfunction sgOnSelectFpLot() {\n  const sel = document.getElementById(\'sg-fp-lot-select\');\n  if (sel.value) {\n    document.getElementById(\'sg-fp-lot-id\').value = sel.value;\n  }\n}\n\nasync function sgSaveSettings() {\n  const cfg = {\n    token: document.getElementById(\'sg-token\').value.trim(),\n    delivery_method: document.getElementById(\'sg-delivery-method\').value,\n    round_mode: document.getElementById(\'sg-round-mode\').value,\n    markup_rub: parseFloat(document.getElementById(\'sg-markup-rub\').value) || 0,\n    markup_pct: parseFloat(document.getElementById(\'sg-markup-pct\').value) || 0,\n    fee_pct: parseFloat(document.getElementById(\'sg-fee-pct\').value) || 0,\n    interval_min: Math.max(5, parseInt(document.getElementById(\'sg-interval\').value) || 30),\n    auto_sync: document.getElementById(\'sg-auto-sync\').checked,\n    disable_unavailable: document.getElementById(\'sg-disable-unavail\').checked,\n    enable_available: document.getElementById(\'sg-enable-avail\').checked,\n    use_tiers: document.getElementById(\'sg-use-tiers\').checked,\n    tiers_text: document.getElementById(\'sg-tiers-text\').value.trim()\n  };\n  const res = await pywebview.api.sg_save_settings(cfg);\n  if (res.ok) showToast(\'✅ Настройки SteamGifts сохранены\');\n  else showToast(\'Ошибка: \' + res.error);\n}\n\nasync function sgCheckBalance() {\n  await sgSaveSettings();\n  const badge = document.getElementById(\'sg-balance-badge\');\n  badge.textContent = \'Проверяю API...\';\n  const res = await pywebview.api.sg_check_balance();\n  if (res.ok) {\n    const avail = res.goods_available ? \'✅ Продажи активны\' : \'⚠️ Продажи отключены\';\n    badge.innerHTML = `<span style="color:#4ade80; font-weight:700;">Баланс: ${res.amount} ${res.currency}</span> • ${avail}`;\n    showToast(`Токен работает! Баланс: ${res.amount} ${res.currency}`);\n  } else {\n    badge.innerHTML = `<span style="color:#f87171;">Ошибка: ${res.error}</span>`;\n    showToast(\'Ошибка API: \' + res.error);\n  }\n}\n\nasync function sgSearchProducts() {\n  const q = document.getElementById(\'sg-search-q\').value.trim();\n  if (!q) return showToast(\'Введи название игры для поиска\');\n  const box = document.getElementById(\'sg-search-results\');\n  box.style.display = \'block\';\n  box.innerHTML = \'<div style="color:#9ca3af; padding:6px;">Ищу на steamgifts.ru...</div>\';\n  const res = await pywebview.api.sg_search_products(q);\n  if (!res.ok) {\n    box.innerHTML = `<div style="color:#f87171; padding:6px;">Ошибка: ${res.error}</div>`;\n    return;\n  }\n  if (!res.items.length) {\n    box.innerHTML = \'<div style="color:#9ca3af; padding:6px;">Ничего не найдено</div>\';\n    return;\n  }\n  box.innerHTML = res.items.map(it => {\n    const idLabel = it.id_type === \'bundle\' ? `bundle:${it.prod_id}` : `pkg:${it.prod_id}`;\n    const pRu = it.price_RU != null ? `RU: ${it.price_RU}₽` : \'RU: —\';\n    const pKz = it.price_KZ != null ? `KZ: ${it.price_KZ}₽` : \'\';\n    const pRep = it.replay_price != null ? `Replay: ${it.replay_price}₽` : \'\';\n    const st = it.is_available ? \'✅\' : \'❌\';\n    return `<div style="display:flex; justify-content:space-between; align-items:center; padding:5px 8px; border-bottom:1px solid rgba(255,255,255,0.06); cursor:pointer;" onclick="sgPickSearchResult(\'${it.id_type}\', \'${it.prod_id}\', \'${escJsArg(it.name)}\')">\n      <span>${st} <b>${it.name}</b> <span style="color:#9ca3af; font-size:11px;">(${idLabel})</span></span>\n      <span style="color:#4ade80; font-size:11.5px; white-space:nowrap;">${[pRu, pKz, pRep].filter(Boolean).join(\' • \')}</span>\n    </div>`;\n  }).join(\'\');\n}\n\nfunction sgPickSearchResult(idType, prodId, name) {\n  document.getElementById(\'sg-id-type\').value = idType;\n  document.getElementById(\'sg-prod-id\').value = prodId;\n  document.getElementById(\'sg-prod-name\').value = name;\n  document.getElementById(\'sg-search-q\').value = name;\n  document.getElementById(\'sg-search-results\').style.display = \'none\';\n  showToast(`Выбран товар: ${name} (${prodId})`);\n}\n\nasync function sgAddMapping() {\n  const fpId = document.getElementById(\'sg-fp-lot-id\').value.trim();\n  const prodId = document.getElementById(\'sg-prod-id\').value.trim();\n  if (!fpId) return showToast(\'Выбери лот FunPay или введи его ID\');\n  if (!prodId) return showToast(\'Найди товар на SteamGifts или введи его package_id / bundle_id\');\n\n  const fpTitle = (LOADED_LOTS || []).find(l => String(l.id) === String(fpId))?.title || (`Лот #${fpId}`);\n  const item = {\n    fp_lot_id: String(fpId),\n    fp_title: fpTitle,\n    id_type: document.getElementById(\'sg-id-type\').value,\n    sg_id: String(prodId),\n    sg_name: document.getElementById(\'sg-prod-name\').value || document.getElementById(\'sg-search-q\').value.trim() || `ID ${prodId}`,\n    region: document.getElementById(\'sg-region\').value,\n    delivery_method: document.getElementById(\'sg-item-method\').value,\n    custom_markup_rub: document.getElementById(\'sg-item-markup\').value.trim()\n  };\n\n  const res = await pywebview.api.sg_add_mapping(item);\n  if (res.ok) {\n    SG_DATA = res.data;\n    sgRenderMappings();\n    document.getElementById(\'sg-fp-lot-id\').value = \'\';\n    document.getElementById(\'sg-prod-id\').value = \'\';\n    document.getElementById(\'sg-prod-name\').value = \'\';\n    document.getElementById(\'sg-item-markup\').value = \'\';\n    showToast(\'✅ Привязка добавлена в белый список!\');\n  } else {\n    showToast(\'Ошибка: \' + res.error);\n  }\n}\n\nasync function sgFixAmountAndEditions() {\n  if (!confirm(\'Обновить наличие (99 шт.) и «Тип издания» (Deluxe/Ultimate/Gold и т.д.) у всех привязанных лотов прямо на FunPay?\\n\\nПересоздавать ничего не нужно — прога сама обновит только те лоты, где нужно исправление.\')) return;\n  const btn = document.getElementById(\'btn-sg-fix-lots\');\n  const st = document.getElementById(\'sg-sync-status\');\n  btn.disabled = true;\n  btn.textContent = \'Чиню лоты...\';\n  st.textContent = \'Обновляю наличие (99 шт.) и издания на FunPay...\';\n  try {\n    const res = await pywebview.api.sg_fix_amount_and_editions();\n    if (res.ok) {\n      SG_DATA = res.data;\n      sgRenderMappings();\n      const msg = `Готово! Исправлено: ${res.fixed} • Уже в норме: ${res.skipped} • Ошибок: ${res.errors}`;\n      st.textContent = msg;\n      showToast(msg);\n    } else {\n      st.textContent = \'Ошибка: \' + res.error;\n      showToast(\'Ошибка: \' + res.error);\n    }\n  } finally {\n    btn.disabled = false;\n    btn.textContent = \'Починить 99 шт. и издания\';\n  }\n}\n\nasync function sgPruneDeleted() {\n  const res = await pywebview.api.sg_prune_deleted();\n  if (res.ok) {\n    SG_DATA = res.data;\n    sgRenderMappings();\n    showToast(res.removed > 0 ? `Удалено мёртвых привязок: ${res.removed}` : \'Удалённых лотов в списке не найдено\');\n  } else {\n    showToast(\'Ошибка: \' + res.error);\n  }\n}\n\nasync function sgDeleteMapping(fpId) {\n  const res = await pywebview.api.sg_delete_mapping(fpId);\n  if (res.ok) {\n    SG_DATA = res.data;\n    sgRenderMappings();\n    showToast(\'Привязка удалена\');\n  }\n}\n\nasync function sgSyncOne(fpId) {\n  showToast(`Синхронизирую лот #${fpId}...`);\n  const res = await pywebview.api.sg_sync_prices([String(fpId)]);\n  if (res.ok) {\n    SG_DATA = res.data;\n    sgRenderMappings();\n    showToast(`Готово! Обновлено: ${res.updated}, пропущено: ${res.skipped}, ошибок: ${res.errors}`);\n  } else {\n    showToast(\'Ошибка: \' + res.error);\n  }\n}\n\nasync function sgSyncAll() {\n  const btn = document.getElementById(\'btn-sg-sync-all\');\n  const st = document.getElementById(\'sg-sync-status\');\n  btn.disabled = true;\n  btn.textContent = \'Синхронизирую...\';\n  st.textContent = \'Обновляю цены выбранных лотов...\';\n  try {\n    const res = await pywebview.api.sg_sync_prices(null);\n    if (res.ok) {\n      SG_DATA = res.data;\n      sgRenderMappings();\n      const msg = `Готово: обновлено ${res.updated} • без изм. ${res.skipped} • ошибок ${res.errors}`;\n      st.textContent = msg;\n      showToast(msg);\n    } else {\n      st.textContent = \'Ошибка: \' + res.error;\n      showToast(\'Ошибка: \' + res.error);\n    }\n  } finally {\n    btn.disabled = false;\n    btn.textContent = \'🔄 Синхронизировать цены сейчас\';\n  }\n}\n\nfunction sgRenderMappings() {\n  const body = document.getElementById(\'sg-mappings-body\');\n  const maps = (SG_DATA && SG_DATA.mappings) || [];\n  document.getElementById(\'sg-map-count\').textContent = maps.length;\n  if (!maps.length) {\n    body.innerHTML = \'<tr><td colspan="7" style="text-align:center; color:#9ca3af; padding:16px;">Пока нет привязанных лотов. Добавь нужные лоты выше.</td></tr>\';\n    return;\n  }\n  body.innerHTML = maps.map(m => {\n    const sgP = m.last_sg_price != null ? `${Math.round(m.last_sg_price)} ₽` : \'—\';\n    const fpP = m.last_fp_price != null ? `${m.last_fp_price} ₽` : \'—\';\n    const mStr = m.delivery_method === \'default\' ? \'по умолч.\' : m.delivery_method;\n    const mk = m.custom_markup_rub !== \'\' && m.custom_markup_rub != null ? ` (+${m.custom_markup_rub}₽)` : \'\';\n    const stText = m.last_status || \'—\';\n    const stTime = m.last_sync_at ? ` <span style="color:#6b7280;">(${m.last_sync_at})</span>` : \'\';\n    return `<tr>\n      <td><b>#${m.fp_lot_id}</b><div style="color:#9ca3af; font-size:11px; max-width:220px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" title="${(m.fp_title||\'\').replace(/"/g,\'&quot;\')}">${m.fp_title || \'\'}</div></td>\n      <td><b>${m.sg_name || \'\'}</b><div style="color:#9ca3af; font-size:11px;">${m.id_type}:${m.sg_id}${mk}</div></td>\n      <td><span class="sup-badge ok">${m.region}</span> <span style="color:#9ca3af; font-size:11px;">${mStr}</span></td>\n      <td><b>${sgP}</b></td>\n      <td style="color:#4ade80; font-weight:700;">${fpP}</td>\n      <td style="font-size:11.5px;">${stText}${stTime}</td>\n      <td style="white-space:nowrap;">\n        <button class="btn btn-dark btn-sm" title="Синхронизировать этот лот" onclick="sgSyncOne(\'${m.fp_lot_id}\')">🔄</button>\n        <button class="btn btn-dark btn-sm" title="Удалить из списка" onclick="sgDeleteMapping(\'${m.fp_lot_id}\')">✕</button>\n      </td>\n    </tr>`;\n  }).join(\'\');\n}\n\nasync function checkAllSuppliersPlati() {\n  if (!SUPPLIERS_LIST.length) return showToast(\'Сначала добавь хотя бы одного поставщика\');\n  const btn = document.getElementById(\'btn-check-all-plati\');\n  btn.disabled = true;\n  btn.textContent = \'Проверяю Plati...\';\n  try {\n    const res = await pywebview.api.check_all_suppliers_plati();\n    if (res.ok) {\n      SUPPLIERS_LIST = res.items;\n      renderSuppliersList();\n      loadDashboard();\n      if (LOADED_LOTS.length) renderLotsTable();\n      let msg = `Проверено: ${res.checked}`;\n      if (res.out_of_stock) msg += ` • ❌ Нет в наличии: ${res.out_of_stock}`;\n      if (res.price_up) msg += ` • 🔺 Подорожали: ${res.price_up}`;\n      showToast(msg);\n    } else {\n      showToast(\'Ошибка проверки: \' + res.error);\n    }\n  } finally {\n    btn.disabled = false;\n    btn.textContent = \'🔄 Проверить цены и наличие\';\n  }\n}\n\nasync function checkOneSupplierPlati(kw) {\n  showToast(`Проверяю «${kw}» на Plati...`);\n  const res = await pywebview.api.check_single_supplier_plati(kw);\n  if (res.ok) {\n    SUPPLIERS_LIST = res.items;\n    renderSuppliersList();\n    loadDashboard();\n    if (LOADED_LOTS.length) renderLotsTable();\n    const s = res.item;\n    if (s.check_error) showToast(`Ошибка (${kw}): ${s.check_error}`);\n    else showToast(`${kw}: ${s.in_stock === false ? \'❌ Нет в наличии\' : \'✅ В наличии\'}${s.last_price != null ? \' • \' + Math.round(s.last_price) + \' ₽\' : \'\'}`);\n  } else {\n    showToast(\'Ошибка: \' + res.error);\n  }\n}\n\nasync function quickSearchPlati() {\n  const q = document.getElementById(\'plati-quick-q\').value.trim();\n  if (!q) return showToast(\'Введи название игры для поиска\');\n  await pywebview.api.search_plati(q, false);\n}\n\n\n// ===== REAL-TIME GUI LANGUAGE ENGINE (RU / EN / UK) =====\nlet CURRENT_LANG = \'ru\';\n\nconst GUI_I18N = {\n  en: {\n    // Sidebar groups\n    \'Основное\': \'Main\',\n    \'Торговля\': \'Trading\',\n    \'Торговля и SteamGifts\': \'Trading & SteamGifts\',\n    \'Автоматизация\': \'Automation\',\n    \'Система и стиль\': \'System & Style\',\n    // Sidebar nav\n    \'Консоль и логи\': \'Console & Logs\',\n    \'Продажи и прибыль\': \'Sales & Profit\',\n    \'Лоты и цены\': \'Lots & Prices\',\n    \'Переводчик лотов\': \'Lot Translator\',\n    \'Автоответ\': \'Auto-Response\',\n    \'Автовыдача и товары\': \'Auto-Delivery\',\n    \'Приветствие и отзывы\': \'Greeting & Reviews\',\n    \'Заготовки и ЧС\': \'Templates & Blacklist\',\n    \'Темы оформления\': \'Themes\',\n    \'Переключатели\': \'Switches\',\n    \'Уведомления и вид\': \'Notifications & View\',\n    \'Прокси и юзеры\': \'Proxy & Users\',\n    \'Плагины\': \'Plugins\',\n    \'Все конфиги (.cfg)\': \'All Configs (.cfg)\',\n    // Bot controls & status\n    \'Запустить бота\': \'Start Bot\',\n    \'Рестарт\': \'Restart\',\n    \'Стоп\': \'Stop\',\n    \'В трей\': \'To Tray\',\n    \'Выход\': \'Exit\',\n    \'Работает\': \'Running\',\n    \'Остановлен\': \'Stopped\',\n    // Headers\n    \'Консоль FunPay Cardinal\': \'FunPay Cardinal Console\',\n    \'Массовое изменение цен и экспорт лотов\': \'Bulk Price Editor & Lot Export\',\n    \'Темы оформления панели\': \'Panel Themes\',\n    \'Прокси и Авторизованные пользователи\': \'Proxy & Authorized Users\',\n    \'Переводчик лотов (RU → EN)\': \'Lot Translator (RU → EN)\',\n    // Buttons & common labels\n    \'Очистить\': \'Clear\',\n    \'Сохранить настройки\': \'Save Settings\',\n    \'Обновить с FunPay\': \'Sync FunPay\',\n    \'Экспорт (.csv)\': \'Export (.csv)\',\n    \'+ Заказ вручную\': \'+ Manual Order\',\n    \'Случайная тема\': \'Random Theme\',\n    \'Загрузить лоты с FunPay\': \'Load FunPay Lots\',\n    \'Применить цену\': \'Apply Price\',\n    \'Вкл\': \'Enable\',\n    \'Скрыть\': \'Hide\',\n    \'Удалить\': \'Delete\',\n    \'Вытянуть данные\': \'Fetch Data\',\n    \'Бэкап (.json)\': \'Backup (.json)\',\n    // Dashboard\n    \'Баланс FunPay\': \'FunPay Balance\',\n    \'Сегодня\': \'Today\',\n    \'За 7 дней\': \'Last 7 Days\',\n    \'За 30 дней\': \'Last 30 Days\',\n    \'Выручка\': \'Revenue\',\n    \'Чистая прибыль\': \'Net Profit\',\n    \'График продаж по дням (14 дней)\': \'Daily Sales Chart (14 Days)\',\n    \'График выручки по дням (14 дней)\': \'Daily Revenue Chart (14 Days)\',\n    \'График чистой прибыли по дням (14 дней)\': \'Daily Net Profit Chart (14 Days)\',\n    \'Дата\': \'Date\',\n    \'Заказ / Покупатель\': \'Order / Buyer\',\n    \'Лот\': \'Lot\',\n    \'Продажа\': \'Sale\',\n    \'Закупка (₽)\': \'Cost (₽)\',\n    \'Прибыль\': \'Profit\',\n    // Lots table\n    \'Категория\': \'Category\',\n    \'Название лота\': \'Lot Title\',\n    \'Цена\': \'Price\',\n    // Themes tab\n    \'Коллекция тем\': \'Theme Collection\',\n    \'Анимация и приватность\': \'Animation & Privacy\',\n    \'Живые линии топографии\': \'Animated Topography Lines\',\n    \'Плавная анимация контурных линий на фоне окна\': \'Smooth animated contour lines in the background\',\n    \'Режим приватности\': \'Privacy Mode\',\n    \'Размывает баланс, ники и ID заказов (наведение мышки снимает размытие)\': \'Blurs balance, usernames, and order IDs (hover to reveal)\',\n    // Proxy tab\n    \'Прокси (Proxy)\': \'Proxy\',\n    \'Использовать прокси\': \'Use Proxy\',\n    \'Включить прокси для FunPay\': \'Enable proxy for FunPay\',\n    \'Проверять прокси при запуске\': \'Check proxy on startup\',\n    \'Тест соединения перед стартом\': \'Test connection before launch\',\n    \'IP / Хост:\': \'IP / Host:\',\n    \'Порт:\': \'Port:\',\n    \'Логин:\': \'Login:\',\n    \'Пароль:\': \'Password:\',\n    \'Авторизованные пользователи Telegram\': \'Authorized Telegram Users\'\n  },\n  uk: {\n    // Sidebar groups\n    \'Основное\': \'Основне\',\n    \'Торговля\': \'Торгівля\',\n    \'Торговля и SteamGifts\': \'Торгівля та SteamGifts\',\n    \'Автоматизация\': \'Автоматизація\',\n    \'Система и стиль\': \'Система та стиль\',\n    // Sidebar nav\n    \'Консоль и логи\': \'Консоль і логи\',\n    \'Продажи и прибыль\': \'Продажі та прибуток\',\n    \'Лоты и цены\': \'Лоти та ціни\',\n    \'Переводчик лотов\': \'Перекладач лотів\',\n    \'Автоответ\': \'Автовідповідь\',\n    \'Автовыдача и товары\': \'Автовидача і товари\',\n    \'Приветствие и отзывы\': \'Привітання та відгуки\',\n    \'Заготовки и ЧС\': \'Заготовки і ЧС\',\n    \'Темы оформления\': \'Теми оформлення\',\n    \'Переключатели\': \'Перемикачі\',\n    \'Уведомления и вид\': \'Сповіщення і вигляд\',\n    \'Прокси и юзеры\': \'Проксі та юзери\',\n    \'Плагины\': \'Плагіни\',\n    \'Все конфиги (.cfg)\': \'Усі конфіги (.cfg)\',\n    // Bot controls & status\n    \'Запустить бота\': \'Запустити бота\',\n    \'Рестарт\': \'Рестарт\',\n    \'Стоп\': \'Стоп\',\n    \'В трей\': \'У трей\',\n    \'Выход\': \'Вихід\',\n    \'Работает\': \'Працює\',\n    \'Остановлен\': \'Зупинено\',\n    // Headers\n    \'Консоль FunPay Cardinal\': \'Консоль FunPay Cardinal\',\n    \'Массовое изменение цен и экспорт лотов\': \'Масова зміна цін та експорт лотів\',\n    \'Темы оформления панели\': \'Теми оформлення панелі\',\n    \'Прокси и Авторизованные пользователи\': \'Проксі та авторизовані користувачі\',\n    \'Переводчик лотов (RU → EN)\': \'Перекладач лотів (RU → EN)\',\n    // Buttons & common labels\n    \'Очистить\': \'Очистити\',\n    \'Сохранить настройки\': \'Зберегти налаштування\',\n    \'Обновить с FunPay\': \'Оновити з FunPay\',\n    \'Экспорт (.csv)\': \'Експорт (.csv)\',\n    \'+ Заказ вручную\': \'+ Замовлення вручну\',\n    \'Случайная тема\': \'Випадкова тема\',\n    \'Загрузить лоты с FunPay\': \'Завантажити лоти з FunPay\',\n    \'Применить цену\': \'Застосувати ціну\',\n    \'Вкл\': \'Увімк\',\n    \'Скрыть\': \'Сховати\',\n    \'Удалить\': \'Видалити\',\n    \'Вытянуть данные\': \'Витягнути дані\',\n    \'Бэкап (.json)\': \'Бекап (.json)\',\n    // Dashboard\n    \'Баланс FunPay\': \'Баланс FunPay\',\n    \'Сегодня\': \'Сьогодні\',\n    \'За 7 дней\': \'За 7 днів\',\n    \'За 30 дней\': \'За 30 днів\',\n    \'Выручка\': \'Виручка\',\n    \'Чистая прибыль\': \'Чистий прибуток\',\n    \'График продаж по дням (14 дней)\': \'Графік продажів по днях (14 днів)\',\n    \'График выручки по дням (14 дней)\': \'Графік виручки по днях (14 днів)\',\n    \'График чистой прибыли по дням (14 дней)\': \'Графік чистого прибутку (14 днів)\',\n    \'Дата\': \'Дата\',\n    \'Заказ / Покупатель\': \'Замовлення / Покупець\',\n    \'Лот\': \'Лот\',\n    \'Продажа\': \'Продаж\',\n    \'Закупка (₽)\': \'Закупівля (₽)\',\n    \'Прибыль\': \'Прибуток\',\n    // Lots table\n    \'Категория\': \'Категорія\',\n    \'Название лота\': \'Назва лоту\',\n    \'Цена\': \'Ціна\',\n    // Themes tab\n    \'Коллекция тем\': \'Колекція тем\',\n    \'Анимация и приватность\': \'Анімація та приватність\',\n    \'Живые линии топографии\': \'Живі лінії топографії\',\n    \'Плавная анимация контурных линий на фоне окна\': \'Плавна анімація контурних ліній на фоні вікна\',\n    \'Режим приватности\': \'Режим приватності\',\n    \'Размывает баланс, ники и ID заказов (наведение мышки снимает размытие)\': \'Розмиває баланс, ніки та ID замовлень (наведення знімає розмиття)\',\n    // Proxy tab\n    \'Прокси (Proxy)\': \'Проксі (Proxy)\',\n    \'Использовать прокси\': \'Використовувати проксі\',\n    \'Включить прокси для FunPay\': \'Увімкнути проксі для FunPay\',\n    \'Проверять прокси при запуске\': \'Перевіряти проксі при запуску\',\n    \'Тест соединения перед стартом\': \'Тест зʼєднання перед стартом\',\n    \'IP / Хост:\': \'IP / Хост:\',\n    \'Порт:\': \'Порт:\',\n    \'Логин:\': \'Логін:\',\n    \'Пароль:\': \'Пароль:\',\n    \'Авторизованные пользователи Telegram\': \'Авторизовані користувачі Telegram\'\n  }\n};\n\nfunction _translateTextNode(node, lang) {\n  const raw = node.nodeValue;\n  if (!raw || !raw.trim()) return;\n  if (node._i18nOrig === undefined) {\n    node._i18nOrig = raw;\n  }\n  const orig = node._i18nOrig;\n  if (lang === \'ru\') {\n    if (node.nodeValue !== orig) node.nodeValue = orig;\n    return;\n  }\n  const dict = GUI_I18N[lang];\n  if (!dict) return;\n  const trimmed = orig.trim();\n  // Exact match\n  if (dict[trimmed]) {\n    node.nodeValue = orig.replace(trimmed, dict[trimmed]);\n    return;\n  }\n  // Match without leading emoji/symbols\n  const m = trimmed.match(/^([^\\p{L}\\p{N}+]+)(.+)$/u);\n  if (m && dict[m[2].trim()]) {\n    node.nodeValue = orig.replace(m[2].trim(), dict[m[2].trim()]);\n  }\n}\n\nfunction applyGuiLang(lang) {\n  CURRENT_LANG = (lang === \'en\' || lang === \'uk\') ? lang : \'ru\';\n  [\'ru\', \'en\', \'uk\'].forEach(code => {\n    const b = document.getElementById(\'lang-btn-\' + code);\n    if (b) b.classList.toggle(\'active\', code === CURRENT_LANG);\n  });\n  const sel = document.getElementById(\'cfg-Other-language\');\n  if (sel) sel.value = CURRENT_LANG;\n\n  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {\n    acceptNode(n) {\n      const p = n.parentElement;\n      if (!p) return NodeFilter.FILTER_REJECT;\n      const tag = p.tagName;\n      if (tag === \'SCRIPT\' || tag === \'STYLE\' || tag === \'TEXTAREA\' || tag === \'OPTION\') return NodeFilter.FILTER_REJECT;\n      if (p.id === \'log-output\' || p.closest(\'#log-output\')) return NodeFilter.FILTER_REJECT;\n      return NodeFilter.FILTER_ACCEPT;\n    }\n  });\n  let n;\n  while ((n = walker.nextNode())) {\n    _translateTextNode(n, CURRENT_LANG);\n  }\n}\n\nasync function setGuiLang(lang, save) {\n  applyGuiLang(lang);\n  if (save) {\n    try {\n      const prefs = await pywebview.api.get_gui_prefs();\n      prefs.lang = CURRENT_LANG;\n      await pywebview.api.save_gui_prefs(prefs);\n      if (pywebview.api.set_bot_language) {\n        await pywebview.api.set_bot_language(CURRENT_LANG);\n      }\n    } catch (e) {}\n    const msg = CURRENT_LANG === \'en\' ? \'Language: English\' : (CURRENT_LANG === \'uk\' ? \'Мова: Українська\' : \'Язык: Русский\');\n    showToast(msg);\n  }\n}\n\nwindow.addEventListener(\'pywebviewready\', async () => {\n  try {\n    const gp = await pywebview.api.get_gui_prefs();\n    BG_IMAGE_ENABLED = (gp.bg_enabled !== undefined) ? !!gp.bg_enabled : true;\n    BG_DIM = (gp.bg_dim !== undefined) ? parseInt(gp.bg_dim) : 20;\n    try {\n      const cbg = await pywebview.api.get_custom_bg();\n      if (cbg && cbg.data_url) CUSTOM_BG_DATA = cbg.data_url;\n    } catch (e) {}\n    TOPO_ANIM_ENABLED = (gp.topo_anim !== undefined) ? !!gp.topo_anim : true;\n    let initThemeId = gp.theme || \'obsidian_topo\';\n    if (!gp.ui_v32_topo) {\n      initThemeId = \'obsidian_topo\';\n      TOPO_ANIM_ENABLED = true;\n      gp.theme = \'obsidian_topo\';\n      gp.topo_anim = true;\n      gp.ui_v32_topo = true;\n      try { await pywebview.api.save_gui_prefs(gp); } catch (e) {}\n    }\n    const t = THEMES.find(x => x.id === initThemeId) || THEMES[0];\n    applyThemeObj(t);\n    if (gp.privacy) document.body.classList.add(\'privacy-on\');\n    if (gp.lang) applyGuiLang(gp.lang);\n  } catch (e) {}\n  initSwitches();\n  loadMainSettings();\n  pywebview.api.on_ui_ready();\n});\n</script>\n\n</body>\n</html>\n'


def set_windows_icon(title_text, ico_path):
    if os.name != "nt" or not os.path.exists(ico_path):
        return
    try:
        user32 = ctypes.windll.user32
        hwnd = user32.FindWindowW(None, title_text)
        if not hwnd:
            return
        IMAGE_ICON = 1
        LR_LOADFROMFILE = 0x0010
        WM_SETICON = 0x0080
        hicon_big = user32.LoadImageW(0, ico_path, IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
        hicon_small = user32.LoadImageW(0, ico_path, IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
        if hicon_big:
            user32.SendMessageW(hwnd, WM_SETICON, 1, hicon_big)
        if hicon_small:
            user32.SendMessageW(hwnd, WM_SETICON, 0, hicon_small)
    except Exception:
        pass


class CardinalAPI:
    def __init__(self):
        self.window = None
        self.process = None
        self.tray_icon = None
        self.started_once = False
        threading.Thread(target=self._sg_autosync_loop, daemon=True).start()

    def _eval_js(self, code):
        if self.window:
            try:
                self.window.evaluate_js(code)
            except Exception:
                pass

    def _log(self, text, cls=""):
        clean = ANSI_ESCAPE.sub("", text)
        if not cls:
            up = clean.upper()
            if "ERROR" in up or "TRACEBACK" in up or "CRITICAL" in up:
                cls = "error"
            elif "WARNING" in up or "WARN" in up:
                cls = "warn"
            elif "УСПЕШНО" in up or "ЗАПУЩЕН" in up or "ПОДНЯТ" in up:
                cls = "success"
            elif "[INFO]" in up:
                cls = "info"
        try:
            self._parse_log_for_sales(clean)
        except Exception:
            pass
        self._eval_js(f"appendLog({json.dumps(clean)}, {json.dumps(cls)})")

    def _set_status(self, running):
        self._eval_js(f"setBotStatus({'true' if running else 'false'})")

    def on_ui_ready(self):
        threading.Timer(0.4, lambda: set_windows_icon("FunPay Cardinal GUI", ICON_PATH)).start()
        if not self.started_once:
            self.started_once = True
            self.start_bot()

    def start_bot(self):
        if self.process and self.process.poll() is None:
            return
        try:
            _, was_repaired = self._load_cfg_safe(os.path.join(BASE_DIR, "configs", "_main.cfg"))
            if was_repaired:
                self._log("[GUI] Формат _main.cfg автоматически исправлен (= -> :).\n", "sys")
        except Exception:
            pass
        main_py = os.path.join(BASE_DIR, "main.py")
        if not os.path.exists(main_py):
            self._log("[GUI] Ошибка: файл main.py не найден в папке!\n", "error")
            return

        py_exe = sys.executable
        if py_exe.lower().endswith("pythonw.exe"):
            cand = py_exe[:-5] + ".exe"
            if os.path.exists(cand):
                py_exe = cand

        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0

        self._log("[GUI] Запуск FunPay Cardinal...\n", "sys")
        try:
            self.process = subprocess.Popen(
                [py_exe, "-u", main_py],
                cwd=BASE_DIR,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                creationflags=flags
            )
            self._set_status(True)
            threading.Thread(target=self._read_loop, daemon=True).start()
        except Exception as e:
            self._log(f"[GUI] Ошибка запуска: {e}\n", "error")
            self._set_status(False)

    def _read_loop(self):
        proc = self.process
        if not proc or not proc.stdout:
            return
        for line in iter(proc.stdout.readline, ""):
            if not line:
                break
            self._log(line)
        proc.wait()
        self._set_status(False)
        self._log(f"[GUI] Бот остановлен (код {proc.returncode}).\n", "sys")

    def stop_bot(self):
        if self.process and self.process.poll() is None:
            self._log("[GUI] Остановка бота...\n", "sys")
            self.process.terminate()
            try:
                self.process.wait(timeout=4)
            except subprocess.TimeoutExpired:
                self.process.kill()
        self._set_status(False)

    def restart_bot(self):
        self.stop_bot()
        threading.Timer(0.5, self.start_bot).start()

    def _load_cfg_safe(self, path):
        cfg = configparser.ConfigParser(delimiters=(":",), interpolation=None, empty_lines_in_values=False)
        cfg.optionxform = str
        if not os.path.exists(path):
            return cfg, False
        try:
            cfg.read(path, encoding="utf-8")
            if cfg.has_option("Other", "watermark") and cfg.get("Other", "watermark").strip() == "0":
                cfg.set("Other", "watermark", "")
                with open(path, "w", encoding="utf-8") as f:
                    cfg.write(f)
            return cfg, False
        except configparser.ParsingError:
            # Repair file if it was previously saved with '=' delimiter
            fallback = configparser.ConfigParser(delimiters=("=", ":"), interpolation=None, empty_lines_in_values=False)
            fallback.optionxform = str
            fallback.read(path, encoding="utf-8")
            repaired = configparser.ConfigParser(delimiters=(":",), interpolation=None, empty_lines_in_values=False)
            repaired.optionxform = str
            for sec in fallback.sections():
                repaired.add_section(sec)
                for k, v in fallback.items(sec):
                    repaired.set(sec, k, v)
            with open(path, "w", encoding="utf-8") as f:
                repaired.write(f)
            return repaired, True

    def get_main_cfg(self):
        path = os.path.join(BASE_DIR, "configs", "_main.cfg")
        cfg, was_repaired = self._load_cfg_safe(path)
        if was_repaired:
            self._log("[GUI] Формат _main.cfg автоматически исправлен (= -> :).\n", "sys")
        return {sec: dict(cfg.items(sec)) for sec in cfg.sections()}

    def save_main_cfg(self, updates):
        path = os.path.join(BASE_DIR, "configs", "_main.cfg")
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            cfg, _ = self._load_cfg_safe(path)
            for sec, kvs in updates.items():
                if not cfg.has_section(sec):
                    cfg.add_section(sec)
                for k, v in kvs.items():
                    cfg.set(sec, k, str(v))
            with open(path, "w", encoding="utf-8") as f:
                cfg.write(f)
            self._log("[GUI] Настройки _main.cfg сохранены.\n", "sys")
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def list_files(self, rel_dir, ext):
        full = os.path.join(BASE_DIR, rel_dir)
        if not os.path.isdir(full):
            return []
        return sorted([f for f in os.listdir(full) if f.endswith(ext)])

    def read_rel_file(self, rel_path):
        full = os.path.join(BASE_DIR, rel_path)
        if not os.path.isfile(full):
            return ""
        with open(full, "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    def write_rel_file(self, rel_path, content):
        full = os.path.join(BASE_DIR, rel_path)
        try:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                f.write(content)
            self._log(f"[GUI] Файл {rel_path} сохранён.\n", "sys")
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def read_json_list(self, rel_path):
        full = os.path.join(BASE_DIR, rel_path)
        if not os.path.isfile(full):
            return []
        try:
            with open(full, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def write_json_list(self, rel_path, items):
        full = os.path.join(BASE_DIR, rel_path)
        try:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                json.dump(items, f, ensure_ascii=False, indent=2)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}


    def _sales_path(self):
        return os.path.join(BASE_DIR, "storage", "cache", "gui_sales.json")

    def _load_sales_db(self):
        p = self._sales_path()
        if os.path.isfile(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    data.setdefault("balance", "—")
                    data.setdefault("orders", [])
                    data.setdefault("lot_costs", {})
                    return data
            except Exception:
                pass
        return {"balance": "—", "orders": [], "lot_costs": {}}

    def _save_sales_db(self, data):
        p = self._sales_path()
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _parse_log_for_sales(self, line):
        # 1. Balance: "* Ваш текущий баланс: 6960.1 RUB | ..."
        m_bal = re.search(r"Ваш текущий баланс:\s*([0-9.,]+\s*RUB)", line)
        if m_bal:
            db = self._load_sales_db()
            db["balance"] = m_bal.group(1)
            self._save_sales_db(db)
            return

        # 2. New order in FPC logs (e.g. "Новый заказ #ABC12345 от User: LotName (1500.0 RUB)")
        m_ord = re.search(r"Новый заказ\s*#([A-Z0-9]+).*?(?:от|покупатель:?)\s*([^\s:,]+).*?[:\-]\s*(.+?)\s*\(([0-9.,]+)\s*(?:₽|RUB|руб)", line, re.IGNORECASE)
        if m_ord:
            oid, buyer, lot, sale_s = m_ord.group(1), m_ord.group(2), m_ord.group(3).strip(), m_ord.group(4).replace(",", ".")
            try:
                sale = float(sale_s)
            except ValueError:
                return
            db = self._load_sales_db()
            if any(o["id"] == f"#{oid}" for o in db["orders"]):
                return
            cost = db["lot_costs"].get(lot)
            db["orders"].insert(0, {
                "id": f"#{oid}",
                "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
                "ts": datetime.now().timestamp(),
                "buyer": buyer,
                "lot": lot,
                "sale": sale,
                "cost": cost
            })
            self._save_sales_db(db)
            self._trigger_win_alert("order", f"Новый заказ #{oid} ({sale} ₽)", f"{buyer}: {lot}")
            return

        # 3. New chat message detection for Windows alert
        if "Новое сообщение" in line or "новое сообщение" in line:
            clean_msg = re.sub(r"^\[[^\]]+\]>\s*[IWE]:\s*", "", line).strip()
            self._trigger_win_alert("msg", "Новое сообщение FunPay", clean_msg[:140])

    def sync_funpay_sales(self):
        """Fetch real recent sales from FunPay (last ~2 pages) and merge into sales_db.json."""
        try:
            acc = self._get_fp_account()
            db = self._load_sales_db()

            # Refresh balance too
            try:
                bal = getattr(acc, "balance", None)
                if bal is not None:
                    rub = getattr(bal, "total_rub", None)
                    if rub is not None:
                        db["balance"] = f"{rub} RUB"
            except Exception:
                pass

            # Build SteamGifts cost lookup (game name -> last_sg_price)
            sg_costs = {}
            try:
                sg_data = self._sg_load()
                for mp in sg_data.get("mappings") or []:
                    pr = mp.get("last_sg_price")
                    nm = str(mp.get("sg_name") or "").strip().lower()
                    if nm and pr is not None and float(pr) > 0:
                        sg_costs[nm] = float(pr)
            except Exception:
                pass

            existing_by_id = {str(o.get("id")): o for o in db.get("orders", [])}
            added = 0
            next_id = None

            for _page in range(2):
                res = acc.get_sells(
                    start_from=next_id,
                    include_paid=True,
                    include_closed=True,
                    include_refunded=False
                )
                if not res or len(res) < 2:
                    break
                next_id, orders = res[0], res[1]
                if not orders:
                    break

                for o in orders:
                    oid = str(getattr(o, "id", "") or "").strip()
                    if not oid:
                        continue
                    if not oid.startswith("#"):
                        oid = "#" + oid
                    if oid in existing_by_id:
                        continue

                    price = float(getattr(o, "price", 0) or 0)
                    buyer = str(getattr(o, "buyer_username", "") or "Покупатель")
                    lot = str(getattr(o, "description", "") or getattr(o, "title", "") or "Лот FunPay").strip()
                    dt = getattr(o, "date", None)
                    if hasattr(dt, "strftime"):
                        date_str = dt.strftime("%d.%m.%Y %H:%M")
                        ts = dt.timestamp()
                    else:
                        date_str = datetime.now().strftime("%d.%m.%Y %H:%M")
                        ts = datetime.now().timestamp()

                    # Auto-fill purchase cost if previously saved or matched in SteamGifts
                    cost = db.get("lot_costs", {}).get(lot)
                    if cost is None and sg_costs:
                        lot_low = lot.lower()
                        for gnm, gpr in sg_costs.items():
                            if len(gnm) >= 4 and gnm in lot_low:
                                cost = gpr
                                break

                    rec = {
                        "id": oid,
                        "date": date_str,
                        "ts": ts,
                        "buyer": buyer,
                        "lot": lot,
                        "sale": price,
                        "cost": cost
                    }
                    db["orders"].append(rec)
                    existing_by_id[oid] = rec
                    added += 1

                if not next_id:
                    break
                time.sleep(0.6)

            # Sort newest first
            db["orders"].sort(key=lambda x: float(x.get("ts") or 0), reverse=True)
            self._save_sales_db(db)
            return {"ok": True, "added": added, "total": len(db["orders"])}
        except Exception as e:
            return {"ok": False, "error": self._short_fp_err(e)}

    def get_dashboard_data(self):
        db = self._load_sales_db()
        now = datetime.now()
        today_str = now.strftime("%d.%m.%Y")
        ts_7d = (now - timedelta(days=7)).timestamp()
        ts_30d = (now - timedelta(days=30)).timestamp()

        w_fee = float(self.get_gui_prefs().get('withdraw_fee', 3))
        p_today = p_week = p_month = 0.0
        r_today = r_week = r_month = 0.0
        hc_today = hc_week = hc_month = False

        daily_map = {}
        for i in range(13, -1, -1):
            d = now - timedelta(days=i)
            key = d.strftime("%d.%m.%Y")
            daily_map[key] = {"full_date": key, "label": d.strftime("%d.%m"), "profit": 0.0, "revenue": 0.0, "count": 0}

        for o in db["orders"]:
            sale = float(o.get("sale") or 0)
            ts = float(o.get("ts") or 0)
            d_str = str(o.get("date", ""))
            d_key = d_str[:10]
            has_cost = o.get("cost") is not None
            profit = (sale * (1.0 - w_fee / 100.0) - float(o["cost"])) if has_cost else 0.0

            if d_str.startswith(today_str):
                r_today += sale
                if has_cost:
                    p_today += profit
                    hc_today = True
            if ts >= ts_7d:
                r_week += sale
                if has_cost:
                    p_week += profit
                    hc_week = True
            if ts >= ts_30d:
                r_month += sale
                if has_cost:
                    p_month += profit
                    hc_month = True

            if d_key in daily_map:
                daily_map[d_key]["revenue"] += sale
                daily_map[d_key]["count"] += 1
                if has_cost:
                    daily_map[d_key]["profit"] += profit

        return {
            "balance": db.get("balance", "—"),
            "rev_today": r_today,
            "rev_week": r_week,
            "rev_month": r_month,
            "profit_today": p_today,
            "profit_week": p_week,
            "profit_month": p_month,
            "has_cost_today": hc_today,
            "has_cost_week": hc_week,
            "has_cost_month": hc_month,
            "orders": db["orders"],
            "daily": list(daily_map.values()),
            "withdraw_fee": w_fee
        }

    def update_order_cost(self, order_id, cost):
        db = self._load_sales_db()
        for o in db["orders"]:
            if o["id"] == order_id:
                o["cost"] = cost
                if cost is not None:
                    db["lot_costs"][o["lot"]] = cost
                break
        self._save_sales_db(db)
        return {"ok": True}

    def add_manual_order(self, lot, buyer, sale, cost):
        db = self._load_sales_db()
        if cost is None and lot in db["lot_costs"]:
            cost = db["lot_costs"][lot]
        elif cost is not None:
            db["lot_costs"][lot] = cost
        oid = f"#M{int(datetime.now().timestamp()) % 100000}"
        db["orders"].insert(0, {
            "id": oid,
            "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "ts": datetime.now().timestamp(),
            "buyer": buyer,
            "lot": lot,
            "sale": float(sale),
            "cost": cost
        })
        self._save_sales_db(db)
        return {"ok": True}

    def delete_order(self, order_id):
        db = self._load_sales_db()
        db["orders"] = [o for o in db["orders"] if o["id"] != order_id]
        self._save_sales_db(db)
        return {"ok": True}


    def export_sales_csv(self):
        try:
            db = self._load_sales_db()
            out_dir = os.path.join(BASE_DIR, "storage", "cache")
            os.makedirs(out_dir, exist_ok=True)
            fname = f"sales_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.csv"
            fpath = os.path.join(out_dir, fname)
            with open(fpath, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f, delimiter=";")
                w.writerow(["Дата", "ID заказа", "Покупатель", "Лот", "Продажа (RUB)", "Закупка (RUB)", "Чистая прибыль (RUB)"])
                for o in db["orders"]:
                    cost = o.get("cost")
                    w_fee = float(self.get_gui_prefs().get("withdraw_fee", 3))
                    profit = round(float(o["sale"]) * (1.0 - w_fee / 100.0) - float(cost), 2) if cost is not None else ""
                    w.writerow([o.get("date", ""), o.get("id", ""), o.get("buyer", ""), o.get("lot", ""), o.get("sale", ""), cost if cost is not None else "", profit])
            if os.name == "nt":
                os.startfile(out_dir)
            return {"ok": True, "filename": fname}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    # --- GUI PREFS & WINDOWS NOTIFICATIONS ---
    def _prefs_path(self):
        return os.path.join(BASE_DIR, "storage", "cache", "gui_prefs.json")

    def open_external_url(self, url):
        try:
            u = str(url or "").strip()
            if u.startswith("https://") or u.startswith("http://"):
                webbrowser.open(u)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def set_bot_language(self, lang):
        try:
            lang = str(lang or "ru").strip().lower()
            if lang not in ("ru", "en", "uk"):
                lang = "ru"
            cfg_path = os.path.join(BASE_DIR, "configs", "_main.cfg")
            if os.path.exists(cfg_path):
                cfg = configparser.ConfigParser(interpolation=None)
                cfg.optionxform = str
                cfg.read(cfg_path, encoding="utf-8")
                if not cfg.has_section("Other"):
                    cfg.add_section("Other")
                cfg.set("Other", "language", lang)
                with open(cfg_path, "w", encoding="utf-8") as f:
                    cfg.write(f)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def get_gui_prefs(self):
        p = self._prefs_path()
        defaults = {"sound": True, "toast": True, "notify_orders": True, "notify_msgs": True, "theme": "neon_ring", "privacy": False, "withdraw_fee": 3, "bg_enabled": True, "bg_dim": 20}
        if os.path.isfile(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    defaults.update(data)
            except Exception:
                pass
        return defaults

    def save_gui_prefs(self, prefs):
        p = self._prefs_path()
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(prefs, f, ensure_ascii=False, indent=2)
        return {"ok": True}

    def _play_sound(self, kind="order"):
        if os.name != "nt":
            return
        try:
            if kind == "order":
                winsound.Beep(880, 110)
                winsound.Beep(1174, 170)
            else:
                winsound.Beep(660, 110)
        except Exception:
            try:
                winsound.MessageBeep()
            except Exception:
                pass

    def _show_win_toast(self, title, message):
        if os.name != "nt":
            return
        if self.tray_icon is not None:
            try:
                self.tray_icon.notify(message, title)
                return
            except Exception:
                pass
        def _ps_balloon():
            try:
                safe_t = title.replace("'", "''").replace('"', '')
                safe_m = message.replace("'", "''").replace('"', '')
                ico_ps = ICON_PATH.replace("'", "''")
                ps_script = (
                    "Add-Type -AssemblyName System.Windows.Forms; "
                    "$n = New-Object System.Windows.Forms.NotifyIcon; "
                    f"if (Test-Path '{ico_ps}') {{ $n.Icon = New-Object System.Drawing.Icon('{ico_ps}') }} "
                    "else { $n.Icon = [System.Drawing.SystemIcons]::Information }; "
                    "$n.Visible = $true; "
                    f"$n.ShowBalloonTip(4500, '{safe_t}', '{safe_m}', [System.Windows.Forms.ToolTipIcon]::Info); "
                    "Start-Sleep -Seconds 5; $n.Dispose()"
                )
                subprocess.Popen(
                    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
            except Exception:
                pass
        threading.Thread(target=_ps_balloon, daemon=True).start()

    def _trigger_win_alert(self, kind, title, message):
        prefs = self.get_gui_prefs()
        if kind == "order" and not prefs.get("notify_orders", True):
            return
        if kind == "msg" and not prefs.get("notify_msgs", True):
            return
        if prefs.get("sound", True):
            threading.Thread(target=self._play_sound, args=(kind,), daemon=True).start()
        if prefs.get("toast", True):
            self._show_win_toast(title, message)

    def test_win_alert(self):
        self._trigger_win_alert("order", "FunPay Cardinal — Тест", "Звук и уведомления Windows работают отлично!")
        return {"ok": True}

    # --- TRANSLATOR (RU -> EN) ---
    def _gt_translate(self, text):
        if not text.strip():
            return ""
        lines = text.splitlines()
        out_lines = []
        chunk = []
        chunk_len = 0
        def flush_chunk(c_lines):
            joined = "\n".join(c_lines)
            url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=ru&tl=en&dt=t&q=" + urllib.parse.quote(joined)
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            translated = "".join(part[0] for part in data[0] if part[0])
            return translated

        for ln in lines:
            if chunk_len + len(ln) > 1200 and chunk:
                out_lines.append(flush_chunk(chunk))
                chunk = []
                chunk_len = 0
            chunk.append(ln)
            chunk_len += len(ln) + 1
        if chunk:
            out_lines.append(flush_chunk(chunk))
        return "\n".join(out_lines)

    def translate_lot(self, title, desc):
        try:
            en_title = self._gt_translate(title) if title else ""
            en_desc = self._gt_translate(desc) if desc else ""
            return {"ok": True, "title": en_title, "desc": en_desc}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    # --- LOTS & BULK PRICE EDITOR (via local FunPayAPI) ---
    def _get_fp_account(self):
        if BASE_DIR not in sys.path:
            sys.path.insert(0, BASE_DIR)
        from FunPayAPI import Account
        cfg, _ = self._load_cfg_safe(os.path.join(BASE_DIR, "configs", "_main.cfg"))
        gk = cfg.get("FunPay", "golden_key", fallback="").strip()
        ua = cfg.get("FunPay", "user_agent", fallback="").strip() or None
        if not gk:
            raise ValueError("golden_key не найден в configs/_main.cfg")
        acc = Account(gk, user_agent=ua).get()
        return acc

    def fetch_fp_lots(self):
        try:
            acc = self._get_fp_account()
            profile = acc.get_user(acc.id)
            lots = []
            for lot in profile.get_lots():
                cat_name = ""
                if getattr(lot, "subcategory", None) is not None:
                    cat_name = getattr(lot.subcategory, "fullname", None) or getattr(lot.subcategory, "name", "")
                lots.append({
                    "id": int(lot.id),
                    "category": str(cat_name),
                    "title": str(getattr(lot, "description", "") or getattr(lot, "title", "")),
                    "price": float(lot.price),
                    "currency": str(getattr(lot, "currency", "₽"))
                })
            lots.sort(key=lambda x: (x["category"].lower(), x["title"].lower()))
            return {"ok": True, "lots": lots}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def bulk_update_prices(self, lot_ids, mode, val):
        try:
            acc = self._get_fp_account()
            updated = 0
            errors = 0
            for lid in lot_ids:
                try:
                    fields = acc.get_lot_fields(int(lid))
                    old_p = float(fields.price)
                    if mode == "add_rub":
                        new_p = old_p + float(val)
                    elif mode == "pct":
                        new_p = old_p * (1.0 + float(val) / 100.0)
                    else:
                        new_p = float(val)
                    new_p = max(1.0, round(new_p, 2))
                    fields.price = new_p
                    acc.save_lot(fields)
                    updated += 1
                    time.sleep(1.2)
                except Exception as e:
                    errors += 1
                    self._log(f"[GUI] Ошибка обновления лота #{lid}: {e}\n", "warn")
            self._log(f"[GUI] Массовое обновление цен завершено: обновлено {updated}, ошибок {errors}.\n", "sys")
            return {"ok": True, "updated": updated, "errors": errors}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def export_lots_file(self, lots, fmt):
        try:
            out_dir = os.path.join(BASE_DIR, "storage", "cache")
            os.makedirs(out_dir, exist_ok=True)
            ts = datetime.now().strftime("%Y-%m-%d_%H-%M")
            if fmt == "json":
                fname = f"lots_backup_{ts}.json"
                fpath = os.path.join(out_dir, fname)
                with open(fpath, "w", encoding="utf-8") as f:
                    json.dump(lots, f, ensure_ascii=False, indent=2)
            else:
                fname = f"lots_export_{ts}.csv"
                fpath = os.path.join(out_dir, fname)
                with open(fpath, "w", encoding="utf-8-sig", newline="") as f:
                    w = csv.writer(f, delimiter=";")
                    w.writerow(["ID лота", "Категория", "Название", "Цена", "Валюта"])
                    for l in lots:
                        w.writerow([l["id"], l["category"], l["title"], l["price"], l["currency"]])
            if os.name == "nt":
                os.startfile(out_dir)
            return {"ok": True, "filename": fname}
        except Exception as e:
            return {"ok": False, "error": str(e)}


    def bulk_lot_action(self, lot_ids, action):
        try:
            acc = self._get_fp_account()
            updated = 0
            errors = 0
            for lid in lot_ids:
                try:
                    if action == "delete":
                        acc.delete_lot(int(lid))
                    else:
                        fields = acc.get_lot_fields(int(lid))
                        fields.active = (action == "enable")
                        acc.save_lot(fields)
                    updated += 1
                    time.sleep(1.2)
                except Exception as e:
                    errors += 1
                    self._log(f"[GUI] Ошибка действия '{action}' для лота #{lid}: {e}\n", "warn")
            self._log(f"[GUI] Массовое действие '{action}': успешно {updated}, ошибок {errors}.\n", "sys")
            return {"ok": True, "updated": updated, "errors": errors}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def clone_lot_from_url(self, url):
        try:
            import html as html_mod
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})
            with urllib.request.urlopen(req, timeout=12) as resp:
                page = resp.read().decode("utf-8", errors="replace")

            def strip_tags(s):
                s = re.sub(r"<br\s*/?>", "\n", s, flags=re.IGNORECASE)
                s = re.sub(r"<[^>]+>", "", s)
                return html_mod.unescape(s).strip()

            title = ""
            m_t = re.search(r'<div class="param-item">\s*<h5>Краткое описание</h5>\s*<div>(.*?)</div>', page, re.S)
            if m_t:
                title = strip_tags(m_t.group(1))
            if not title:
                m_h1 = re.search(r'<h1[^>]*>(.*?)</h1>', page, re.S)
                if m_h1:
                    title = strip_tags(m_h1.group(1))

            desc = ""
            m_d = re.search(r'<div class="param-item">\s*<h5>Подробное описание</h5>\s*<div>(.*?)</div>', page, re.S)
            if m_d:
                desc = strip_tags(m_d.group(1))

            price = "—"
            m_p = re.search(r'class="payment-value"[^>]*>(.*?)<', page, re.S)
            if not m_p:
                m_p = re.search(r'data-price="([^"]+)"', page)
            if m_p:
                price = strip_tags(m_p.group(1))

            cat = "FunPay"
            m_c = re.search(r'<a[^>]*class="inside"[^>]*>(.*?)</a>', page, re.S)
            if m_c:
                cat = strip_tags(m_c.group(1))

            if not title and not desc:
                return {"ok": False, "error": "Не удалось распарсить страницу лота (проверь ссылку)"}
            return {"ok": True, "title": title, "desc": desc, "price": price, "category": cat}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    # --- KEYWORD AUTO-RESPONSE RULES ---
    def _kw_path(self):
        return os.path.join(BASE_DIR, "configs", "gui_keywords.json")

    def get_keyword_rules(self):
        p = self._kw_path()
        if os.path.isfile(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    return data
            except Exception:
                pass
        return []

    def save_keyword_rules(self, rules):
        try:
            p = self._kw_path()
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                json.dump(rules, f, ensure_ascii=False, indent=2)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}


    # --- PLATI SEARCH & SUPPLIER LINKS ---
    def _suppliers_path(self):
        return os.path.join(BASE_DIR, "storage", "cache", "gui_suppliers.json")

    def get_suppliers(self):
        p = self._suppliers_path()
        if os.path.isfile(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    return data
            except Exception:
                pass
        return []

    def _write_suppliers(self, items):
        p = self._suppliers_path()
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)

    def save_supplier(self, keyword, url, note=""):
        kw = str(keyword).strip()
        u = str(url).strip()
        if u and not re.match(r"^https?://", u, re.IGNORECASE):
            u = "https://" + u
        items = self.get_suppliers()
        updated = False
        for item in items:
            if str(item.get("keyword", "")).strip().lower() == kw.lower():
                item["keyword"] = kw
                item["url"] = u
                item["note"] = str(note).strip()
                updated = True
                break
        if not updated:
            items.insert(0, {"keyword": kw, "url": u, "note": str(note).strip()})
        self._write_suppliers(items)
        return items

    def delete_supplier(self, keyword):
        kw_low = str(keyword).strip().lower()
        items = [x for x in self.get_suppliers() if str(x.get("keyword", "")).strip().lower() != kw_low]
        self._write_suppliers(items)
        return items

    def open_url(self, url):
        u = str(url).strip()
        if u:
            if not re.match(r"^https?://", u, re.IGNORECASE):
                u = "https://" + u
            webbrowser.open(u)
        return {"ok": True}

    def _clean_plati_query(self, text):
        s = str(text or "").strip()
        # Take main segment before common FunPay separators if present
        s = re.split(r"[|•🔥✅⭐💎🔑🎮📌⚡]", s)[0].strip()
        # Strip noisy marketplace words
        noise = r"\b(автовыдача|мгновенно|быстро|ключ|гифт|подарок|лицензия|рф|снг|ру|ru|cis|global|region\s*free)\b"
        cleaned = re.sub(noise, " ", s, flags=re.IGNORECASE)
        cleaned = re.sub(r"[^\w\s:\-+&']", " ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        return (cleaned or s)[:70]

    def search_plati(self, query, clean=True):
        q = self._clean_plati_query(query) if clean else str(query or "").strip()
        if not q:
            return {"ok": False}
        url = "https://plati.market/search/" + urllib.parse.quote(q)
        webbrowser.open(url)
        return {"ok": True, "url": url}


    # --- CUSTOM BACKGROUND IMAGE ---
    def _custom_bg_path(self):
        return os.path.join(BASE_DIR, "storage", "cache", "gui_custom_bg.txt")

    def get_custom_bg(self):
        p = self._custom_bg_path()
        if os.path.isfile(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    return {"data_url": f.read().strip()}
            except Exception:
                pass
        return {"data_url": ""}

    def clear_custom_bg(self):
        p = self._custom_bg_path()
        if os.path.isfile(p):
            try:
                os.remove(p)
            except Exception:
                pass
        return {"ok": True}

    def pick_custom_bg(self):
        try:
            if not self.window:
                return {"ok": False, "error": "Окно не готово"}
            files = self.window.create_file_dialog(
                webview.OPEN_DIALOG,
                allow_multiple=False,
                file_types=("Изображения (*.png;*.jpg;*.jpeg;*.webp)", "Все файлы (*.*)")
            )
            if not files:
                return {"ok": False}
            fpath = files[0]
            ext = os.path.splitext(fpath)[1].lower().lstrip(".")
            mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}.get(ext, "image/png")
            import base64 as b64_mod
            with open(fpath, "rb") as f:
                b64 = b64_mod.b64encode(f.read()).decode("ascii")
            data_url = f"data:{mime};base64,{b64}"
            p = self._custom_bg_path()
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(data_url)
            prefs = self.get_gui_prefs()
            prefs["bg_enabled"] = True
            self.save_gui_prefs(prefs)
            return {"ok": True, "data_url": data_url}
        except Exception as e:
            return {"ok": False, "error": str(e)}


    def _extract_plati_id(self, url):
        u = str(url or "").strip()
        # Match /itm/slug/1234567 or /itm/1234567 or idd=1234567 or id_d=1234567
        m = re.search(r"/itm/(?:[^/?#]+/)?(\d+)", u)
        if m:
            return m.group(1)
        m = re.search(r"[?&](?:idd|id_d|id)=(\d+)", u)
        if m:
            return m.group(1)
        return None

    def _fetch_plati_item_info(self, url):
        pid = self._extract_plati_id(url)
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "ru-RU,ru;q=0.9",
        }

        # 1. Digiseller JSON API (exact RUB price & stock)
        if pid:
            for api_url in (
                f"https://api.digiseller.ru/api/products/{pid}/data?format=json&currency=RUR",
                f"https://api.digiseller.ru/api/products/{pid}/data?format=json",
            ):
                try:
                    req = urllib.request.Request(api_url, headers=headers)
                    with urllib.request.urlopen(req, timeout=10) as resp:
                        raw = resp.read().decode("utf-8", errors="replace")
                    data = json.loads(raw)
                    prod = data.get("product") or {}
                    if not prod:
                        continue

                    price = None
                    prices = prod.get("prices") or {}
                    for k in ("initial", "default"):
                        sub = prices.get(k)
                        if isinstance(sub, dict):
                            for cur_k in ("RUB", "RUR", "rub", "rur"):
                                if sub.get(cur_k) is not None:
                                    price = float(str(sub[cur_k]).replace(",", ".").replace(" ", ""))
                                    break
                        if price is not None:
                            break
                    if price is None and prod.get("price_rur") is not None:
                        price = float(str(prod["price_rur"]).replace(",", ".").replace(" ", ""))
                    if price is None and prod.get("price") is not None:
                        cur = str(prod.get("currency", "")).upper()
                        if cur in ("RUB", "RUR", "₽"):
                            price = float(str(prod["price"]).replace(",", ".").replace(" ", ""))

                    in_stock = True
                    if prod.get("is_available") is not None:
                        in_stock = bool(int(prod["is_available"]))
                    elif prod.get("in_stock") is not None:
                        in_stock = bool(int(prod["in_stock"]))

                    if price is not None:
                        return {"ok": True, "price": round(price, 2), "in_stock": in_stock}
                except Exception:
                    continue

        # 2. Fallback: scrape Plati HTML with RUB cookie
        try:
            html_headers = {
                "User-Agent": headers["User-Agent"],
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "ru-RU,ru;q=0.9",
                "Cookie": "currency=RUR; lang=ru-RU",
            }
            req = urllib.request.Request(url, headers=html_headers)
            with urllib.request.urlopen(req, timeout=12) as resp:
                page = resp.read().decode("utf-8", errors="replace")

            in_stock = True
            low = page.lower()
            if "товар закончился" in low or "нет в наличии" in low or "outofstock" in low:
                in_stock = False

            price = None
            # Prefer explicit RUB prices on the page
            for pat in (
                r'"priceCurrency"\s*:\s*"RUB"[^}]{0,120}"price"\s*:\s*"?([0-9]+(?:[.,][0-9]+)?)"?',
                r'"price"\s*:\s*"?([0-9]+(?:[.,][0-9]+)?)"?[^}]{0,120}"priceCurrency"\s*:\s*"RUB"',
                r'itemprop="price"\s+content="([0-9.,]+)"[^>]*>\s*[^<]{0,20}₽',
                r'class="[^"]*price[^"]*"[^>]*>\s*([0-9][0-9\s]{0,9}(?:[.,][0-9]+)?)\s*₽',
            ):
                mp = re.search(pat, page, re.IGNORECASE)
                if mp:
                    price = float(mp.group(1).replace(" ", "").replace(",", "."))
                    break

            if price is None and in_stock:
                return {"ok": False, "error": "Не удалось получить цену в ₽"}
            return {"ok": True, "price": round(price, 2) if price is not None else None, "in_stock": in_stock}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def _update_supplier_check(self, item):
        res = self._fetch_plati_item_info(item.get("url", ""))
        item["checked_at"] = datetime.now().strftime("%H:%M")
        if not res.get("ok"):
            item["check_error"] = res.get("error", "Ошибка")
            return item
        item["check_error"] = ""
        new_p = res.get("price")
        old_p = item.get("last_price")
        if new_p is not None:
            if old_p is not None and abs(float(new_p) - float(old_p)) >= 0.5:
                item["prev_price"] = old_p
                item["price_diff"] = round(float(new_p) - float(old_p), 2)
            elif old_p is None:
                item["price_diff"] = 0
            item["last_price"] = new_p
        item["in_stock"] = res.get("in_stock", True)
        return item

    def check_single_supplier_plati(self, keyword):
        try:
            items = self.get_suppliers()
            kw_low = str(keyword).strip().lower()
            target = None
            for it in items:
                if str(it.get("keyword", "")).strip().lower() == kw_low:
                    self._update_supplier_check(it)
                    target = it
                    break
            if target is None:
                return {"ok": False, "error": "Поставщик не найден"}
            self._write_suppliers(items)
            return {"ok": True, "items": items, "item": target}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def check_all_suppliers_plati(self):
        try:
            items = self.get_suppliers()
            checked = 0
            out_of_stock = 0
            price_up = 0
            for it in items:
                self._update_supplier_check(it)
                checked += 1
                if it.get("in_stock") is False:
                    out_of_stock += 1
                if (it.get("price_diff") or 0) > 0:
                    price_up += 1
                time.sleep(0.35)
            self._write_suppliers(items)
            if out_of_stock > 0 or price_up > 0:
                self._trigger_win_alert(
                    "order",
                    "Чекер Plati — внимание!",
                    f"Нет в наличии: {out_of_stock} | Подорожали: {price_up}"
                )
            return {
                "ok": True,
                "items": items,
                "checked": checked,
                "out_of_stock": out_of_stock,
                "price_up": price_up
            }
        except Exception as e:
            return {"ok": False, "error": str(e)}


    def _extract_game_keyword_from_lot(self, lot):
        cat = str(lot.get("category", "") or "").strip()
        title = str(lot.get("title", "") or "").strip()
        # Strip subcategory suffixes like "Ключи", "Гифты", "Аккаунты", "Прочее"
        generic_cats = {
            "steam", "epic games", "xbox", "playstation", "ea app", "origin", "ubisoft",
            "прочие игры", "ключи", "гифты", "игры", "аккаунты", "пополнение", "разное", "funpay"
        }
        cat_base = re.split(r"[,/•|—\-]", cat)[0].strip()
        if cat_base and cat_base.lower() not in generic_cats and len(cat_base) >= 3:
            return cat_base
        cleaned = self._clean_plati_query(title)
        return cleaned

    def _search_plati_cheapest_item(self, query, lot_title="", lot_price=0.0):
        q = str(query or "").strip()
        if not q:
            return None
        lot_low = str(lot_title or "").lower()

        # Exclude offline activations / accounts / rentals / DLCs / upgrades / currency unless the FunPay lot itself is one
        stop_words = []
        if not any(w in lot_low for w in ("оффлайн", "offline", "активац", "общий")):
            stop_words.extend(["оффлайн", "offline", "активация", "activation", "общий аккаунт"])
        if not any(w in lot_low for w in ("аренд", "rent")):
            stop_words.extend(["аренда", "rent"])
        if not any(w in lot_low for w in ("аккаунт", "account", "акк")):
            stop_words.extend(["аккаунт", "account"])
        if not any(w in lot_low for w in (
            "dlc", "длс", "дополнен", "season pass", "сезонный пропуск", "upgrade", "апгрейд",
            "pack", "пак", "набор", "скин", "skin", "валют", "coins", "credits", "points",
            "саундтрек", "soundtrack", "артбук", "artbook", "expansion", "доп.", "pass"
        )):
            stop_words.extend([
                "dlc", "длс", "дополнение", "дополнения", "add-on", "addon",
                "season pass", "сезонный пропуск", "battle pass", "боевой пропуск",
                "upgrade", "апгрейд", "улучшение до", "обновление до",
                "soundtrack", "саундтрек", "ost", "artbook", "артбук",
                "expansion", "starter pack", "стартовый набор", "скин", "skin",
                "coins", "монет", "credits", "кредит", "points", "валюта", "bonus", "бонус",
                "pre-order bonus", "предзаказ бонус", "cosmetic", "косметик", "bundle upgrade"
            ])

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "ru-RU,ru;q=0.9",
        }

        candidates = []
        for host in ("plati.io", "plati.market"):
            try:
                api_url = f"https://{host}/api/search.ashx?query={urllib.parse.quote(q)}&pagesize=35&response=json"
                req = urllib.request.Request(api_url, headers=headers)
                with urllib.request.urlopen(req, timeout=10) as resp:
                    data = json.loads(resp.read().decode("utf-8", errors="replace"))
                items = data.get("items") or []
                for it in items:
                    url = it.get("url") or ""
                    if not url and it.get("id"):
                        url = f"https://plati.market/itm/{it['id']}"
                    if not url:
                        continue
                    name = str(it.get("name", "") or "").strip()
                    name_low = name.lower()

                    price = None
                    for pk in ("price_rur", "price_rub", "price"):
                        if it.get(pk) is not None:
                            try:
                                price = round(float(str(it[pk]).replace(",", ".").replace(" ", "")), 2)
                                break
                            except ValueError:
                                pass
                    if price is None or price <= 0:
                        continue

                    # Skip stop-worded items (DLCs, upgrades, offline activations, accounts, etc.)
                    if any(sw in name_low for sw in stop_words):
                        continue

                    candidates.append({
                        "url": url,
                        "price": price,
                        "name": name
                    })
                if candidates:
                    break
            except Exception:
                continue

        if candidates:
            candidates.sort(key=lambda x: x["price"])
            # Price sanity floor: filter out bait 1-35 RUB prices AND suspiciously cheap DLCs (<30% of FunPay lot price)
            lp = float(lot_price or 0.0)
            min_sane = max(35.0, lp * 0.30) if lp >= 200.0 else 35.0
            sane_cands = [c for c in candidates if c["price"] >= min_sane]
            if sane_cands:
                return sane_cands[0]
            real_cands = [c for c in candidates if c["price"] >= 35.0]
            return real_cands[0] if real_cands else candidates[0]

        # Fallback: scrape search HTML page for first /itm/ link
        try:
            search_url = "https://plati.market/search/" + urllib.parse.quote(q)
            req = urllib.request.Request(search_url, headers={
                "User-Agent": headers["User-Agent"],
                "Cookie": "currency=RUR; lang=ru-RU"
            })
            with urllib.request.urlopen(req, timeout=12) as resp:
                page = resp.read().decode("utf-8", errors="replace")
            m_itm = re.search(r'href="(https?://plati\.market/itm/[^"]+|/itm/[^"]+)"', page)
            if m_itm:
                u = m_itm.group(1)
                if u.startswith("/"):
                    u = "https://plati.market" + u
                info = self._fetch_plati_item_info(u)
                return {
                    "url": u,
                    "price": info.get("price") if info.get("ok") else None,
                    "name": ""
                }
        except Exception:
            pass
        return None

    def auto_match_plati_suppliers(self, lots_list):
        try:
            items = self.get_suppliers()
            by_kw = {str(x.get("keyword", "")).strip().lower(): x for x in items}
            seen_queries = set()
            matched = 0
            skipped = 0
            not_found = 0

            for lot in (lots_list or []):
                kw = self._extract_game_keyword_from_lot(lot)
                if not kw or len(kw) < 2:
                    continue
                kw_low = kw.lower()
                if kw_low in seen_queries:
                    continue
                seen_queries.add(kw_low)

                # Skip manually added suppliers, but allow updating previous "Автоподбор" entries
                existing = by_kw.get(kw_low)
                if existing is not None and existing.get("note") != "Автоподбор":
                    skipped += 1
                    continue
                if existing is None and any(
                    ek and (ek in kw_low or kw_low in ek) and by_kw[ek].get("note") != "Автоподбор"
                    for ek in by_kw
                ):
                    skipped += 1
                    continue

                found = self._search_plati_cheapest_item(kw, lot.get("title", ""), lot.get("price", 0))
                if found and found.get("url"):
                    if existing is not None:
                        existing["url"] = found["url"]
                        existing["last_price"] = found.get("price")
                        existing["in_stock"] = True
                        existing["checked_at"] = datetime.now().strftime("%H:%M")
                        existing["price_diff"] = 0
                        existing["check_error"] = ""
                    else:
                        new_item = {
                            "keyword": kw,
                            "url": found["url"],
                            "note": "Автоподбор",
                            "last_price": found.get("price"),
                            "in_stock": True,
                            "checked_at": datetime.now().strftime("%H:%M"),
                            "price_diff": 0,
                            "check_error": ""
                        }
                        items.insert(0, new_item)
                        by_kw[kw_low] = new_item
                    matched += 1
                    self._log(f"[GUI] Автоподбор (дешевле, без DLC) Plati: {kw} -> {found['url']} ({found.get('price') or '?'} ₽)\n", "sys")
                else:
                    not_found += 1
                time.sleep(0.4)

            self._write_suppliers(items)
            return {
                "ok": True,
                "items": items,
                "matched": matched,
                "skipped": skipped,
                "not_found": not_found
            }
        except Exception as e:
            return {"ok": False, "error": str(e)}


    # --- STEAMGIFTS.RU PARTNER API PRICE SYNC (WHITELIST ONLY) ---
    def _sg_path(self):
        return os.path.join(BASE_DIR, "storage", "cache", "gui_steamgifts.json")

    def _sg_load(self):
        default = {
            "settings": {
                "token": "",
                "delivery_method": "legacy",
                "round_mode": "ceil1",
                "markup_rub": 250,
                "markup_pct": 0,
                "fee_pct": 3,
                "interval_min": 30,
                "auto_sync": False,
                "disable_unavailable": False,
                "enable_available": False,
                "use_tiers": True,
                "tiers_text": '100-800: 200\n800-1600: 300\n1600-2600: 400\n2600-3600: 500\n3600-4600: 600\n4600-6000: 800\n6000-7000: 1000\n7000-10000: 1500'
            },
            "mappings": []
        }
        p = self._sg_path()
        if os.path.isfile(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    d = json.load(f)
                if isinstance(d, dict):
                    default["settings"].update(d.get("settings") or {})
                    if isinstance(d.get("mappings"), list):
                        default["mappings"] = d["mappings"]
            except Exception:
                pass
        return default

    def _sg_save(self, data):
        p = self._sg_path()
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _sg_api_get(self, path_and_query, token):
        tok = str(token or "").strip()
        if not tok:
            raise ValueError("Не указан Partner API Token от steamgifts.ru")
        url = "https://api.steamgifts.ru/partner/api/v1" + path_and_query
        req = urllib.request.Request(url, headers={
            "Authorization": f"Bearer {tok}",
            "Accept": "application/json",
            "User-Agent": "FunPayCardinalGUI/16"
        })
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read().decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            try:
                j = json.loads(body)
                msg = (j.get("error") or {}).get("message") or body
            except Exception:
                msg = body
            raise RuntimeError(f"HTTP {e.code}: {msg[:180]}")

    def sg_get_state(self):
        try:
            return {"ok": True, "data": self._sg_load()}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def sg_save_settings(self, cfg):
        try:
            data = self._sg_load()
            data["settings"].update(cfg or {})
            self._sg_save(data)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def sg_check_balance(self):
        try:
            data = self._sg_load()
            res = self._sg_api_get("/balance", data["settings"].get("token"))
            bal = res.get("balance") or {}
            sales = res.get("sales") or {}
            return {
                "ok": True,
                "amount": bal.get("amount", 0),
                "currency": bal.get("currency", "RUB"),
                "goods_available": bool(sales.get("goods_available", True))
            }
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def sg_search_products(self, query):
        try:
            data = self._sg_load()
            tok = data["settings"].get("token")
            dm = data["settings"].get("delivery_method", "legacy")
            q = urllib.parse.quote(str(query or "").strip())
            res = self._sg_api_get(f"/products?v=2&output_format=flat&limit=15&delivery_method={dm}&search={q}", tok)
            out = []
            for p in (res.get("products") or []):
                is_bundle = (p.get("product_type") == 2) or (p.get("bundleid") is not None and p.get("packageid") is None)
                out.append({
                    "id_type": "bundle" if is_bundle else "package",
                    "prod_id": str(p.get("bundleid") if is_bundle else p.get("packageid") or ""),
                    "name": str(p.get("name") or p.get("title") or ""),
                    "price_RU": p.get("price_RU"),
                    "price_KZ": p.get("price_KZ"),
                    "price_UA": p.get("price_UA"),
                    "replay_price": p.get("replay_price"),
                    "is_available": bool(p.get("is_available", True))
                })
            return {"ok": True, "items": out}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def sg_add_mapping(self, item):
        try:
            data = self._sg_load()
            fp_id = str(item.get("fp_lot_id", "")).strip()
            raw_sg = str(item.get("sg_id", "")).strip()
            m_pkg = re.search(r"packageid=(\d+)", raw_sg)
            m_bnd = re.search(r"bundleid=(\d+)", raw_sg)
            if m_bnd:
                item["id_type"] = "bundle"
                item["sg_id"] = m_bnd.group(1)
            elif m_pkg:
                item["id_type"] = "package"
                item["sg_id"] = m_pkg.group(1)
            else:
                item["sg_id"] = re.sub(r"\D+", "", raw_sg)

            maps = [m for m in data["mappings"] if str(m.get("fp_lot_id")) != fp_id]
            maps.insert(0, item)
            data["mappings"] = maps
            self._sg_save(data)
            return {"ok": True, "data": data}
        except Exception as e:
            return {"ok": False, "error": str(e)}


    def _short_fp_err(self, e):
        s = str(e or "")
        m_json_err = re.search(r'"error"\s*:\s*"([^"]+)"', s)
        if m_json_err:
            try:
                return json.loads('"' + m_json_err.group(1) + '"')[:160]
            except Exception:
                return m_json_err.group(1)[:160]
        if "Предложение не найдено" in s or "Offer not found" in s:
            return "Лот удалён на FunPay (Предложение не найдено)"
        if "429" in s or "Too Many Requests" in s:
            return "HTTP 429 (лимит запросов FunPay)"
        m_lead = re.search(r'<p class="lead">\s*(.*?)\s*</p>', s, re.S)
        if m_lead:
            return re.sub(r"<[^>]+>", "", m_lead.group(1)).strip()[:140]
        if "Текст ответа:" in s:
            s = s.split("Текст ответа:")[0].strip()
        s = re.sub(r"\s+", " ", s).strip()
        return s[:160]

    def _trim_utf16(self, text, max_units=96):
        s = str(text or "")
        while len(s.encode("utf-16-le")) // 2 > max_units and len(s) > 0:
            s = s[:-1]
        return s.strip()


    def sg_fix_amount_and_editions(self):
        try:
            data = self._sg_load()
            maps = data.get("mappings") or []
            acc = self._get_fp_account()

            # 1. Fetch ALL alive lots on profile in 1 request
            profile = acc.get_user(acc.id)
            alive_lots = profile.get_lots()
            alive_by_id = {str(l.id): l for l in alive_lots}
            map_by_id = {str(m.get("fp_lot_id")): m for m in maps if str(m.get("fp_lot_id") or "").isdigit()}

            ed_detect_kws = (
                "ultimate", "deluxe", "gold", "goty", "game of the year", "complete",
                "premium", "anniversary", "collector", "director", "definitive",
                "remastered", "legendary", "master", "special", "galactic", "palace", "blood edition"
            )

            # Build candidate list:
            # - ALL alive lots from SteamGifts mappings
            # - PLUS any alive gift lot on the entire profile that has an edition keyword in its title while showing "Standard Edition"
            candidate_ids = []
            seen_ids = set()

            for l in alive_lots:
                lid = str(l.id)
                desc_low = str(getattr(l, "description", "") or getattr(l, "title", "")).lower()
                is_gift = ("подарк" in desc_low) or ("gift" in desc_low)
                has_ed_kw = any(kw in desc_low for kw in ed_detect_kws)
                has_std = ("standard edition" in desc_low) or ("стандарт" in desc_low)
                if is_gift and has_ed_kw and has_std:
                    candidate_ids.append(lid)
                    seen_ids.add(lid)

            for m in maps:
                lid = str(m.get("fp_lot_id") or "").strip()
                if lid in alive_by_id and lid not in seen_ids:
                    candidate_ids.append(lid)
                    seen_ids.add(lid)

            if not candidate_ids:
                return {"ok": True, "data": data, "fixed": 0, "skipped": 0, "errors": 0}

            self._log(f"[SteamGifts] Запуск умной починки (99 шт. и издания) для {len(candidate_ids)} живых лотов...\n", "sys")

            form_cache = {}
            fixed = 0
            skipped = 0
            errors = 0

            for fp_id in candidate_ids:
                m = map_by_id.get(fp_id)
                try:
                    fields = acc.get_lot_fields(int(fp_id))
                    fdict = dict(fields.fields) if isinstance(fields.fields, dict) else {}
                    real_title = str(getattr(fields, "title_ru", "") or fdict.get("fields[summary][ru]", "") or (m.get("sg_name") if m else "") or "").strip()
                    changed = False
                    changes_desc = []

                    # 1. Fix amount -> 99
                    cur_amount = getattr(fields, "amount", None)
                    if cur_amount != 99 and str(fdict.get("amount", "")).strip() != "99":
                        if hasattr(fields, "amount"):
                            fields.amount = 99
                        if "amount" in fdict:
                            fdict["amount"] = "99"
                        changed = True
                        changes_desc.append("99 шт.")

                    # 2. Fix Edition dropdown using ACTUAL lot title (works for "Тип издания", "Тип предложения", etc.)
                    nid = int(fdict.get("node_id") or getattr(fields, "subcategory_id", 0) or 0)
                    if nid > 0 and any(kw in real_title.lower() for kw in ed_detect_kws):
                        if nid not in form_cache:
                            try:
                                form_cache[nid] = self._fp_fetch_node_form(acc, nid)
                                time.sleep(0.35)
                            except Exception:
                                form_cache[nid] = None
                        fmeta = form_cache.get(nid)
                        if fmeta:
                            for sel in fmeta.get("selects") or []:
                                if not self._fp_is_edition_select(sel):
                                    continue
                                sname = sel["name"]
                                opts = [(v, t) for v, t in sel["options"] if str(v).strip() != ""]
                                new_val, new_txt = self._fp_match_edition_option(opts, real_title, allow_standard_fallback=False)
                                if new_val is not None and str(fdict.get(sname, "")) != str(new_val):
                                    fdict[sname] = new_val
                                    changed = True
                                    changes_desc.append(f"издание → {new_txt}")
                                break

                    if not changed:
                        skipped += 1
                        continue

                    if hasattr(fields, "set_fields"):
                        fields.set_fields(fdict)
                    elif hasattr(fields, "_LotFields__fields"):
                        fields._LotFields__fields = fdict
                    else:
                        fields.fields.update(fdict)

                    if hasattr(fields, "amount"):
                        fields.amount = 99

                    last_err = None
                    for attempt in range(3):
                        try:
                            acc.save_lot(fields)
                            last_err = None
                            break
                        except Exception as se:
                            last_err = se
                            if "429" in str(se) or "Too Many Requests" in str(se):
                                time.sleep(6 * (attempt + 1))
                                continue
                            break
                    if last_err is not None:
                        raise last_err

                    info_str = ", ".join(changes_desc) or "обновлён"
                    if m is not None:
                        m["last_status"] = f"✅ {info_str[:38]}"
                        m["last_sync_at"] = datetime.now().strftime("%H:%M")
                    self._log(f"[SteamGifts] Починен лот #{fp_id} ({real_title[:48]}): {info_str}\n", "sys")
                    fixed += 1
                    time.sleep(1.3)
                except Exception as e:
                    short_e = self._short_fp_err(e)
                    if m is not None:
                        if "Предложение не найдено" in short_e:
                            m["last_status"] = "🗑️ Удалён на FP"
                        else:
                            m["last_status"] = f"❌ {short_e[:42]}"
                    self._log(f"[SteamGifts] Ошибка починки #{fp_id}: {short_e}\n", "warn")
                    errors += 1

            self._sg_save(data)
            return {"ok": True, "data": data, "fixed": fixed, "skipped": skipped, "errors": errors}
        except Exception as e:
            return {"ok": False, "error": self._short_fp_err(e)}

    def sg_prune_deleted(self):
        try:
            data = self._sg_load()
            maps = data.get("mappings") or []
            acc = self._get_fp_account()
            profile = acc.get_user(acc.id)
            alive_ids = {str(l.id) for l in profile.get_lots()}
            before = len(maps)
            data["mappings"] = [
                m for m in maps
                if str(m.get("fp_lot_id")) in alive_ids and "Удалён на FP" not in str(m.get("last_status", ""))
            ]
            removed = before - len(data["mappings"])
            self._sg_save(data)
            return {"ok": True, "data": data, "removed": removed}
        except Exception as e:
            return {"ok": False, "error": self._short_fp_err(e)}

    def sg_delete_mapping(self, fp_lot_id):
        try:
            data = self._sg_load()
            fid = str(fp_lot_id).strip()
            data["mappings"] = [m for m in data["mappings"] if str(m.get("fp_lot_id")) != fid]
            self._sg_save(data)
            return {"ok": True, "data": data}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def _sg_resolve_tier_markup(self, sg_price, settings):
        raw = str(settings.get("tiers_text") or "").strip()
        tiers = []
        for line in raw.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*[:=]\s*(\d+(?:\.\d+)?)\s*$", line)
            if m:
                tiers.append((float(m.group(1)), float(m.group(2)), float(m.group(3))))
        if not tiers:
            return float(settings.get("markup_rub", 250))
        tiers.sort(key=lambda x: x[0])
        p = float(sg_price)
        for lo, hi, add in tiers:
            if lo <= p <= hi:
                return add
        if p < tiers[0][0]:
            return tiers[0][2]
        return tiers[-1][2]

    def _sg_calc_fp_price(self, sg_price, settings, custom_markup_rub):
        import math
        if str(custom_markup_rub or "").strip() != "":
            add_rub = float(custom_markup_rub)
        elif settings.get("use_tiers", True):
            add_rub = self._sg_resolve_tier_markup(sg_price, settings)
        else:
            add_rub = float(settings.get("markup_rub", 250))

        add_pct = float(settings.get("markup_pct", 0))
        fee_pct = min(float(settings.get("fee_pct", 0)), 50.0)
        val = (float(sg_price) + add_rub) * (1.0 + add_pct / 100.0)
        if fee_pct > 0:
            val = val / (1.0 - fee_pct / 100.0)
        rm = settings.get("round_mode", "ceil1")
        if rm == "ceil1":
            val = float(math.ceil(val))
        elif rm == "ceil10":
            val = float(math.ceil(val / 10.0) * 10)
        elif rm == "end9":
            base = math.ceil(val / 10.0) * 10 - 1
            if base < val:
                base += 10
            val = float(base)
        else:
            val = round(val, 2)
        return max(1.0, val)

    def sg_sync_prices(self, only_fp_ids=None):
        try:
            data = self._sg_load()
            settings = data["settings"]
            tok = settings.get("token", "").strip()
            if not tok:
                return {"ok": False, "error": "Сначала укажи и сохрани Partner API Token"}

            maps = data["mappings"]
            if not maps:
                return {"ok": True, "data": data, "updated": 0, "skipped": 0, "errors": 0}

            acc = self._get_fp_account()
            updated = 0
            skipped = 0
            errors = 0

            for m in maps:
                fp_id = str(m.get("fp_lot_id"))
                if only_fp_ids is not None and fp_id not in only_fp_ids:
                    continue
                try:
                    dm = m.get("delivery_method", "default")
                    if dm == "default":
                        dm = settings.get("delivery_method", "legacy")
                    id_param = "bundle_id" if m.get("id_type") == "bundle" else "package_id"
                    sg_id = str(m.get("sg_id"))
                    reg = str(m.get("region", "RU")).upper()

                    res = self._sg_api_get(f"/products?output_format=flat&{id_param}={sg_id}&delivery_method={dm}", tok)
                    prods = res.get("products") or []
                    m["last_sync_at"] = datetime.now().strftime("%H:%M")

                    if not prods:
                        m["last_status"] = "⚠️ Товар не найден в SG"
                        errors += 1
                        continue

                    prod = prods[0]
                    is_avail = bool(prod.get("is_available", True))
                    sg_price = prod.get(f"price_{reg}")
                    if dm == "replay" and sg_price is None:
                        sg_price = prod.get("replay_price")

                    m["last_sg_price"] = sg_price

                    if not is_avail or sg_price is None or float(sg_price) <= 0:
                        m["last_status"] = "⏸️ Нет в наличии"
                        if settings.get("disable_unavailable"):
                            fields = acc.get_lot_fields(int(fp_id))
                            if fields.active:
                                fields.active = False
                                acc.save_lot(fields)
                                m["last_status"] = "⏸️ Выключен на FP"
                                updated += 1
                                time.sleep(1.1)
                            else:
                                skipped += 1
                        else:
                            skipped += 1
                        continue

                    target_fp = self._sg_calc_fp_price(sg_price, settings, m.get("custom_markup_rub"))
                    m["last_fp_price"] = target_fp

                    fields = acc.get_lot_fields(int(fp_id))
                    cur_fp = float(fields.price or 0)
                    need_save = False
                    if abs(cur_fp - target_fp) >= 0.5:
                        fields.price = target_fp
                        need_save = True
                    if settings.get("enable_available") and not fields.active:
                        fields.active = True
                        need_save = True

                    if need_save:
                        acc.save_lot(fields)
                        m["last_status"] = f"✅ Обновлён ({cur_fp:.0f} → {target_fp:.0f} ₽)"
                        self._log(f"[SteamGifts] Лот #{fp_id} ({m.get('sg_name')}): SG {sg_price}₽ -> FP {target_fp}₽\n", "sys")
                        updated += 1
                        time.sleep(1.1)
                    else:
                        m["last_status"] = "✅ Актуален"
                        skipped += 1
                except Exception as e:
                    short_e = self._short_fp_err(e)
                    if "Предложение не найдено" in short_e:
                        m["last_status"] = "🗑️ Удалён на FP"
                        self._log(f"[SteamGifts] Лот #{fp_id} удалён на FunPay — нажми «Очистить удалённые»\n", "warn")
                    else:
                        m["last_status"] = f"❌ {short_e[:42]}"
                        self._log(f"[SteamGifts] Ошибка лота #{fp_id}: {short_e}\n", "warn")
                    errors += 1

            self._sg_save(data)
            return {"ok": True, "data": data, "updated": updated, "skipped": skipped, "errors": errors}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def _sg_autosync_loop(self):
        last_run = 0.0
        while True:
            time.sleep(30)
            try:
                data = self._sg_load()
                s = data["settings"]
                if not s.get("auto_sync") or not s.get("token") or not data["mappings"]:
                    continue
                interval_sec = max(300, int(s.get("interval_min", 30)) * 60)
                if time.time() - last_run >= interval_sec:
                    last_run = time.time()
                    self._log("[SteamGifts] Запуск фоновой синхронизации цен...\n", "sys")
                    self.sg_sync_prices(None)
            except Exception:
                pass


    # --- STEAMGIFTS DISCOUNTS -> MASS FUNPAY LOT PUBLISHER (v17) ---
    def sgd_save_template(self, title, desc):
        try:
            data = self._sg_load()
            data["template"] = {"title": str(title or ""), "desc": str(desc or "")}
            self._sg_save(data)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def sgd_fetch_discounts(self, params):
        try:
            data = self._sg_load()
            settings = data["settings"]
            tok = settings.get("token", "").strip()
            if not tok:
                return {"ok": False, "error": "Сначала укажи и сохрани Partner API Token во вкладке «SteamGifts Синхрон»"}

            reg = str(params.get("region", "RU")).upper()
            min_disc = int(params.get("min_discount", 0) or 0)
            max_price = float(params.get("max_price", 0) or 0)
            only_ru = bool(params.get("only_ru", True))
            search_q = str(params.get("search", "") or "").strip()
            page = max(1, int(params.get("page", 1) or 1))
            dm = settings.get("delivery_method", "legacy")

            # Build progressive fallback queries in case SteamGifts API throws HTTP 500 on certain v=2 filter combos
            q_enc = urllib.parse.quote(search_q) if search_q else ""
            attempts = []

            # Attempt 1: v=2 with clean documented params (no limit / hide_unavailable / filter_game that may trigger 500)
            q1 = ["v=2", "output_format=flat", "filter_discount=1", f"page={page}"]
            if only_ru:
                q1.append("filter_russian=1")
            if max_price > 0:
                q1.append(f"price_max={int(max_price)}")
            if q_enc:
                q1.append(f"search={q_enc}")
            attempts.append("/products?" + "&".join(q1))

            # Attempt 2: minimal v=2 with just filter_discount=1
            q2 = ["v=2", "output_format=flat", "filter_discount=1", f"page={page}"]
            if q_enc:
                q2.append(f"search={q_enc}")
            attempts.append("/products?" + "&".join(q2))

            # Attempt 3: v=1 flat catalog fallback (filter discounts locally in Python)
            q3 = ["output_format=flat", "limit=500", "with_total=0", f"page={page}"]
            if dm:
                q3.append(f"delivery_method={dm}")
            if q_enc:
                q3.append(f"search={q_enc}")
            attempts.append("/products?" + "&".join(q3))

            res = None
            last_err = None
            for ep in attempts:
                try:
                    res = self._sg_api_get(ep, tok)
                    if isinstance(res, dict) and "products" in res:
                        break
                except Exception as e:
                    last_err = e
                    self._log(f"[SteamGifts] Попытка {ep} -> {e}, пробую запасной запрос...\n", "warn")
                    continue

            if res is None:
                return {"ok": False, "error": str(last_err or "API не ответил")}

            prods = res.get("products") or []
            existing_sg_ids = {str(m.get("sg_id")) for m in (data.get("mappings") or [])}

            out = []
            fee_pct = min(float(settings.get("fee_pct", 3) or 0), 50.0)
            for p in prods:
                if not p.get("is_available", True):
                    continue
                # Skip DLCs that require base game
                req_apps = p.get("required_appids")
                if isinstance(req_apps, list) and len(req_apps) > 0:
                    continue
                disc = int(p.get("discount") or 0)
                if disc < min_disc:
                    continue
                sg_price = p.get(f"price_{reg}")
                if dm == "replay" and sg_price is None:
                    sg_price = p.get("replay_price")
                if sg_price is None or float(sg_price) <= 0:
                    continue
                sg_price = float(sg_price)
                if max_price > 0 and sg_price > max_price:
                    continue

                is_bundle = (p.get("product_type") == 2) or (p.get("bundleid") is not None and p.get("packageid") is None)
                prod_id = str(p.get("bundleid") if is_bundle else p.get("packageid") or "")
                if not prod_id:
                    continue

                fp_price = self._sg_calc_fp_price(sg_price, settings, "")
                net_profit = round(fp_price * (1.0 - fee_pct / 100.0) - sg_price, 1)

                out.append({
                    "key": f"{'b' if is_bundle else 'p'}_{prod_id}",
                    "id_type": "bundle" if is_bundle else "package",
                    "prod_id": prod_id,
                    "name": str(p.get("name") or p.get("title") or "").strip(),
                    "discount": disc,
                    "discount_end": p.get("discount_end"),
                    "pic_header": p.get("pic_header") or "",
                    "sg_price": sg_price,
                    "fp_price": fp_price,
                    "net_profit": net_profit,
                    "already_exists": prod_id in existing_sg_ids
                })

            out.sort(key=lambda x: (-x["discount"], x["sg_price"]))
            return {"ok": True, "items": out}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def _fp_fetch_node_form(self, acc, node_id):
        """Fetch clean FunPay offerEdit form for node_id and parse hidden inputs + select dropdowns."""
        from bs4 import BeautifulSoup
        resp = acc.method("get", f"lots/offerEdit?node={int(node_id)}", {}, {})
        soup = BeautifulSoup(resp.text, "html.parser")
        form = soup.find("form", class_="form-offer-editor") or soup.find("form")
        if not form:
            raise RuntimeError(f"Форма создания лота не найдена для node={node_id}")

        base_fields = {}
        for inp in form.find_all("input"):
            name = inp.get("name")
            if not name:
                continue
            itype = (inp.get("type") or "text").lower()
            if itype in ("checkbox", "radio"):
                if inp.has_attr("checked"):
                    base_fields[name] = inp.get("value", "on")
            else:
                base_fields[name] = inp.get("value", "")

        for ta in form.find_all("textarea"):
            name = ta.get("name")
            if name:
                base_fields[name] = ta.text or ""

        selects = []
        for sel in form.find_all("select"):
            name = sel.get("name")
            if not name:
                continue
            # Find label text
            lbl_text = ""
            grp = sel.find_parent(class_="form-group")
            if grp:
                lbl = grp.find("label")
                if lbl:
                    lbl_text = lbl.get_text(" ", strip=True)
            opts = []
            for opt in sel.find_all("option"):
                val = opt.get("value", "")
                txt = opt.get_text(" ", strip=True)
                opts.append((val, txt))
            selects.append({"name": name, "label": lbl_text, "options": opts})
            # Default to first non-empty option if available
            non_empty = [v for v, _t in opts if str(v).strip() != ""]
            base_fields[name] = non_empty[0] if non_empty else ""

        base_fields["offer_id"] = "0"
        base_fields["node_id"] = str(int(node_id))
        base_fields.pop("deleted", None)
        if "amount" in base_fields:
            base_fields["amount"] = "99"
        return {"fields": base_fields, "selects": selects}

    def _fp_is_edition_select(self, sel):
        """Detect edition dropdown by label, name, OR option contents (handles 'Тип издания', 'Тип предложения', 'Версия', etc.)."""
        nlow = (sel.get("name") or "").lower()
        llow = (sel.get("label") or "").lower()
        opts = [(v, t) for v, t in (sel.get("options") or []) if str(v).strip() != ""]
        if not opts:
            return False
        # Exclude obvious non-edition selects
        if any(k in llow for k in ("платформ", "способ", "получен", "регион", "лаунчер", "сервер", "игра", "game", "platform", "region", "launcher")):
            return False
        if any(k in nlow for k in ("platform", "method", "delivery", "region", "launcher", "game", "server")):
            return False
        if "edition" in nlow or "издан" in llow or "верси" in llow or "предложен" in llow:
            return True
        # Inspect option texts: if options contain edition words and NOT delivery words
        all_txt = " | ".join(t.lower() for _v, t in opts)
        if any(k in all_txt for k in ("подарк", "цифровой ключ", "аккаунт с игрой")):
            return False
        if any(k in all_txt for k in ("standard", "deluxe", "ultimate", "gold", "premium", "goty", "definitive", "стандарт", "edition", "улучшение издания", "dlc")):
            return True
        return False

    def _fp_match_edition_option(self, opts, game_title, allow_standard_fallback=True):
        """Pick the best matching option value for a game title's edition."""
        gn_low = re.sub(r"[™®©:–—\-]+", " ", str(game_title or "").lower())
        gn_low = re.sub(r"\s+", " ", gn_low).strip()
        # Ordered from most specific to general
        ed_rules = [
            ("super deluxe", [r"super\s*deluxe", r"deluxe"]),
            ("digital deluxe", [r"digital\s*deluxe", r"deluxe"]),
            ("game of the year", [r"game of the year", r"goty"]),
            ("goty", [r"goty", r"game of the year"]),
            ("2 year anniversary", [r"2.?year", r"anniversary"]),
            ("1 year anniversary", [r"1.?year", r"anniversary"]),
            ("ultimate", [r"ultimate"]),
            ("deluxe", [r"deluxe"]),
            ("gold", [r"gold"]),
            ("premium", [r"premium"]),
            ("definitive", [r"definitive"]),
            ("complete", [r"complete"]),
            ("anniversary", [r"anniversary"]),
            ("legendary", [r"legendary"]),
            ("collector", [r"collector"]),
            ("director", [r"director"]),
            ("remastered", [r"remastered"]),
            ("special", [r"special"]),
            ("galactic", [r"galactic", r"deluxe"]),
            ("palace", [r"palace", r"deluxe"]),
            ("master", [r"master", r"deluxe"]),
            ("blood edition", [r"blood", r"deluxe"]),
        ]
        matched_pats = []
        for kw, pats in ed_rules:
            if kw in gn_low:
                matched_pats.extend(pats)
        if matched_pats:
            for pat in matched_pats:
                for val, txt in opts:
                    if re.search(pat, txt, re.I):
                        return val, txt
            return None, None
        if allow_standard_fallback:
            for pat in (r"standard", r"стандарт", r"базов", r"обычн", r"^игра$"):
                for val, txt in opts:
                    if re.search(pat, txt, re.I):
                        return val, txt
        return None, None

    def _fp_fill_selects(self, form_meta, game_name, reg_ru):
        """Auto-select matching options for Игра, Платформа, Способ получения, Издание, Регион."""
        fields = dict(form_meta["fields"])
        gn_low = re.sub(r"[™®©:–—\-]+", " ", game_name.lower())
        gn_low = re.sub(r"\s+", " ", gn_low).strip()
        gn_words = [w for w in gn_low.split() if len(w) >= 2]

        def pick_by_patterns(opts, patterns):
            for pat in patterns:
                for val, txt in opts:
                    if not str(val).strip():
                        continue
                    if re.search(pat, txt, re.I):
                        return val
            return None

        for sel in form_meta["selects"]:
            name = sel["name"]
            nlow = name.lower()
            llow = (sel["label"] or "").lower()
            opts = sel["options"]
            non_empty = [(v, t) for v, t in opts if str(v).strip() != ""]
            if not non_empty:
                continue

            # 1. Game dropdown ("Игра" / "Game")
            if "game" in nlow or "игра" in llow or "game" in llow:
                best_val = None
                best_score = 0
                for val, txt in non_empty:
                    t_clean = re.sub(r"[™®©:–—\-]+", " ", txt.lower())
                    t_clean = re.sub(r"\s+", " ", t_clean).strip()
                    if not t_clean:
                        continue
                    if t_clean == gn_low:
                        best_val = val
                        best_score = 1000
                        break
                    if t_clean in gn_low or gn_low in t_clean:
                        sc = 100 + len(t_clean)
                        if sc > best_score:
                            best_score = sc
                            best_val = val
                    else:
                        t_words = [w for w in t_clean.split() if len(w) >= 2]
                        if t_words:
                            common = sum(1 for w in t_words if w in gn_words)
                            if common >= 2 or (len(t_words) == 1 and common == 1 and len(t_words[0]) >= 4):
                                sc = common * 20
                                if sc > best_score:
                                    best_score = sc
                                    best_val = val
                if best_val is None:
                    best_val = pick_by_patterns(non_empty, [r"^друг", r"^other", r"проч"])
                if best_val is not None:
                    fields[name] = best_val
                continue

            # 2. Platform dropdown ("Платформа" / "Platform")
            if "platform" in nlow or "платформ" in llow:
                v = pick_by_patterns(non_empty, [r"pc.*steam", r"^steam$", r"^pc$", r"пк", r"windows"])
                if v is not None:
                    fields[name] = v
                continue

            # 3. Edition ("Тип издания" / "Тип предложения" / "Издание" / option-based detection)
            if self._fp_is_edition_select(sel):
                v, _t = self._fp_match_edition_option(non_empty, game_name, allow_standard_fallback=True)
                if v is not None:
                    fields[name] = v
                continue

            # 4. Delivery method ("Способ получения" / "Тип" / "Method")
            if "method" in nlow or "delivery" in nlow or "способ" in llow or "получен" in llow or ("тип" in llow and "издан" not in llow):
                v = pick_by_patterns(non_empty, [r"подарк", r"gift"])
                if v is not None:
                    fields[name] = v
                continue

            # 5. Region ("Регион" / "Region")
            if "region" in nlow or "регион" in llow or "стран" in llow:
                pats = [re.escape(reg_ru)]
                if reg_ru.lower() == "россия":
                    pats += [r"росси", r"rf", r"ru", r"снг", r"global", r"весь мир"]
                else:
                    pats += [r"снг", r"global", r"весь мир", r"any"]
                v = pick_by_patterns(non_empty, pats)
                if v is not None:
                    fields[name] = v
                continue

        return fields

    def sgd_publish_lots(self, payload):
        try:
            donor_id = int(payload.get("donor_lot_id"))
            reg = str(payload.get("region", "RU")).upper()
            tpl_title = str(payload.get("tpl_title") or "")
            tpl_desc = str(payload.get("tpl_desc") or "")
            auto_en = bool(payload.get("auto_en", True))
            auto_sync = bool(payload.get("auto_sync", True))
            skip_dups = bool(payload.get("skip_dups", True))
            smart_route = bool(payload.get("smart_route", True))
            items = payload.get("items") or []

            reg_names = {
                "RU": ("Россия", "РОССИЯ"),
                "KZ": ("Казахстан", "КАЗАХСТАН"),
                "UA": ("Украина", "УКРАИНА"),
                "CIS": ("СНГ", "СНГ"),
                "TR": ("Турция", "ТУРЦИЯ"),
                "EU": ("Европа", "ЕВРОПА")
            }
            reg_ru, reg_caps = reg_names.get(reg, (reg, reg))

            acc = self._get_fp_account()
            profile_before = acc.get_user(acc.id)
            existing_lots = profile_before.get_lots()
            existing_ids_before = {int(l.id) for l in existing_lots}
            existing_titles_low = {str(getattr(l, "description", "") or getattr(l, "title", "")).lower() for l in existing_lots}
            existing_game_regions = set()

            # Get fallback node_id from donor lot
            donor_fields = acc.get_lot_fields(donor_id)
            try:
                _df_dict = donor_fields.fields if isinstance(donor_fields.fields, dict) else {}
            except Exception:
                _df_dict = {}
            fallback_node_id = int(_df_dict.get("node_id") or getattr(donor_fields, "subcategory_id", 0) or 0)

            # Build FULL FunPay catalog index for ALL "Ключи <Game>" categories (all 900+ games!)
            route_index = []
            if smart_route:
                skip_general = ("подарки", "gifts", "ключи steam", "прочих игр", "прочие игры")
                cat_map = {}
                all_cats = []
                if hasattr(acc, "categories") and acc.categories:
                    all_cats = list(acc.categories)
                elif hasattr(acc, "get_sorted_categories"):
                    try:
                        all_cats = list(acc.get_sorted_categories().values())
                    except Exception:
                        all_cats = []

                for cat in all_cats:
                    cat_name = str(getattr(cat, "name", "") or "").strip()
                    subs = []
                    if hasattr(cat, "get_subcategories"):
                        try:
                            subs = cat.get_subcategories() or []
                        except Exception:
                            subs = []
                    elif hasattr(cat, "subcategories"):
                        subs = getattr(cat, "subcategories") or []

                    for sub in subs:
                        sname = str(getattr(sub, "name", "") or "").strip()
                        sfull = str(getattr(sub, "fullname", None) or f"{sname} {cat_name}").strip()
                        slow = sname.lower()
                        sfull_low = sfull.lower()
                        if "ключ" not in slow and "key" not in slow:
                            continue
                        if any(sg in sfull_low for sg in skip_general):
                            continue
                        base_game = cat_name.lower().strip()
                        if len(base_game) < 3:
                            continue
                        # Avoid Steam / Origin / Ubisoft general launcher categories
                        if base_game in ("steam", "epic games", "ea app", "origin", "ubisoft", "gog", "xbox", "playstation"):
                            continue
                        cat_map[base_game] = (int(sub.id), sfull)

                # Sort by longest game name first ("resident evil 4" before "resident evil")
                route_index = sorted(cat_map.items(), key=lambda kv: -len(kv[0]))
                self._log(f"[SteamGifts → FP] Загружен каталог FunPay для авто-роутинга: {len(route_index)} игровых разделов.\n", "sys")

            def _pick_node_for_game(gname):
                if not smart_route or not route_index:
                    return fallback_node_id, "Прочие игры / донор"
                gn_clean = re.sub(r"[™®©:–—\-]+", " ", gname.lower())
                gn_clean = re.sub(r"\s+", " ", gn_clean).strip()
                for base_game, (nid, cname) in route_index:
                    bg_clean = re.sub(r"[™®©:–—\-]+", " ", base_game)
                    bg_clean = re.sub(r"\s+", " ", bg_clean).strip()
                    if bg_clean and (
                        gn_clean == bg_clean
                        or gn_clean.startswith(bg_clean + " ")
                        or (" " + bg_clean + " ") in (" " + gn_clean + " ")
                    ):
                        return nid, cname
                return fallback_node_id, "Прочие игры / донор"

            # Pre-translate the static description once per batch
            desc_ru_rendered = tpl_desc.replace("{REGION}", reg_ru).replace("{REGION_CAPS}", reg_caps)
            desc_en_cached = ""
            if auto_en and desc_ru_rendered.strip() and "{GAME}" not in desc_ru_rendered:
                try:
                    desc_en_cached = self._gt_translate(desc_ru_rendered)
                except Exception:
                    desc_en_cached = ""

            form_cache = {}
            full_nodes = set()
            created = 0
            skipped = 0
            errors = 0
            created_records = []
            total = len(items)

            for idx, it in enumerate(items, 1):
                game_name = str(it.get("name") or "").strip()
                if not game_name:
                    skipped += 1
                    continue

                self._eval_js(f"sgdUpdateProgress({idx - 1}, {total}, {json.dumps(f'Выставляю {idx}/{total}: {game_name}...', ensure_ascii=False)})")

                dup_tag_sig = f"{game_name.lower()}|{reg.lower()}"
                if skip_dups and (
                    dup_tag_sig in existing_game_regions
                    or any(
                        game_name.lower() in t
                        and (
                            (reg == "UA" and ("украин" in t or "ukraine" in t))
                            or (reg == "KZ" and ("казахст" in t or "kazakhstan" in t))
                            or (reg == "CIS" and ("снг" in t or "cis" in t))
                            or (reg == "TR" and ("турц" in t or "turkey" in t))
                            or (reg == "EU" and ("европ" in t or "eu" in t))
                            or (reg == "RU" and ("росси" in t or "russia" in t or not any(k in t for k in ("украин", "ukraine", "казахст", "kazakhstan", "снг", "cis", "турц", "turkey", "европ"))))
                        )
                        for t in existing_titles_low
                    )
                ):
                    skipped += 1
                    self._log(f"[SteamGifts → FP] Пропущен дубль: {game_name}\n", "sys")
                    continue

                try:
                    import copy
                    target_node_id, target_cat_label = _pick_node_for_game(game_name)
                    if target_node_id in full_nodes:
                        skipped += 1
                        continue

                    if target_node_id not in form_cache:
                        form_cache[target_node_id] = self._fp_fetch_node_form(acc, target_node_id)
                        time.sleep(0.5)

                    form_meta = form_cache[target_node_id]
                    filled_fields = self._fp_fill_selects(form_meta, game_name, reg_ru)

                    fields = copy.deepcopy(donor_fields)
                    fields.lot_id = 0
                    if hasattr(fields, "subcategory_id"):
                        fields.subcategory_id = target_node_id
                    if hasattr(fields, "set_fields"):
                        fields.set_fields(filled_fields)
                    elif hasattr(fields, "_LotFields__fields"):
                        fields._LotFields__fields = filled_fields
                    else:
                        fields.fields.clear()
                        fields.fields.update(filled_fields)

                    title_ru = self._trim_utf16(
                        tpl_title.replace("{GAME}", game_name).replace("{REGION}", reg_ru).replace("{REGION_CAPS}", reg_caps),
                        96
                    )

                    desc_ru = desc_ru_rendered.replace("{GAME}", game_name)
                    title_en = ""
                    desc_en = desc_en_cached
                    if auto_en:
                        try:
                            title_en = self._trim_utf16(self._gt_translate(title_ru), 96)
                            if not desc_en and desc_ru.strip():
                                desc_en = self._gt_translate(desc_ru)
                        except Exception:
                            pass

                    fields.title_ru = title_ru
                    fields.description_ru = desc_ru
                    if title_en:
                        fields.title_en = title_en
                    if desc_en:
                        fields.description_en = desc_en
                    fields.price = float(it.get("fp_price") or 100.0)
                    if hasattr(fields, "amount"):
                        fields.amount = 99
                    fields.active = True

                    # Retry automatically on 429 Too Many Requests with backoff
                    last_save_err = None
                    for attempt in range(3):
                        try:
                            acc.save_lot(fields)
                            last_save_err = None
                            break
                        except Exception as se:
                            last_save_err = se
                            if "429" in str(se) or "Too Many Requests" in str(se):
                                wait_s = 6 * (attempt + 1)
                                self._log(f"[SteamGifts → FP] 429 на '{game_name}', жду {wait_s} сек и повторяю...\n", "warn")
                                time.sleep(wait_s)
                                continue
                            break
                    if last_save_err is not None:
                        raise last_save_err

                    created += 1
                    existing_titles_low.add(title_ru.lower())
                    existing_game_regions.add(f"{game_name.lower()}|{reg.lower()}")
                    created_records.append({
                        "game_name": game_name,
                        "title_ru": title_ru,
                        "id_type": it.get("id_type", "package"),
                        "prod_id": str(it.get("prod_id")),
                        "sg_price": it.get("sg_price"),
                        "fp_price": float(it.get("fp_price") or 100.0)
                    })
                    self._log(f"[SteamGifts → FP] Создан лот [{target_cat_label}]: {game_name} ({fields.price:.0f} ₽, скидка -{it.get('discount')}%)\n", "sys")
                    time.sleep(2.5)
                except Exception as e:
                    short_e = self._short_fp_err(e)
                    errors += 1
                    if "Много предложений в разделе" in short_e:
                        full_nodes.add(target_node_id)
                        self._log(f"[SteamGifts → FP] Лимит лотов в разделе [{target_cat_label}]: {short_e} (пропускаю остальные для этого раздела)\n", "warn")
                    else:
                        self._log(f"[SteamGifts → FP] Ошибка создания '{game_name}' [{target_cat_label}]: {short_e}\n", "warn")

            # Auto-link newly created lots to SteamGifts price sync whitelist
            linked = 0
            if auto_sync and created_records:
                try:
                    time.sleep(1.0)
                    profile_after = acc.get_user(acc.id)
                    new_lots = [l for l in profile_after.get_lots() if int(l.id) not in existing_ids_before]
                    sg_data = self._sg_load()
                    maps = sg_data.get("mappings") or []
                    existing_map_ids = {str(m.get("fp_lot_id")) for m in maps}
                    for rec in sorted(created_records, key=lambda r: -len(r.get("game_name", ""))):
                        g_low = rec["game_name"].lower()
                        match_lot = None
                        for nl in new_lots:
                            nt = str(getattr(nl, "description", "") or getattr(nl, "title", "")).lower()
                            if g_low in nt and str(nl.id) not in existing_map_ids:
                                match_lot = nl
                                break
                        if match_lot:
                            maps.insert(0, {
                                "fp_lot_id": str(match_lot.id),
                                "fp_title": rec["title_ru"],
                                "id_type": rec["id_type"],
                                "sg_id": rec["prod_id"],
                                "sg_name": rec["game_name"],
                                "region": reg,
                                "delivery_method": "default",
                                "custom_markup_rub": "",
                                "last_sg_price": rec["sg_price"],
                                "last_fp_price": rec["fp_price"],
                                "last_status": "✅ Выставлен со скидкой",
                                "last_sync_at": datetime.now().strftime("%H:%M")
                            })
                            existing_map_ids.add(str(match_lot.id))
                            linked += 1
                    sg_data["mappings"] = maps
                    self._sg_save(sg_data)
                except Exception as e:
                    self._log(f"[SteamGifts → FP] Автопривязка новых лотов: {self._short_fp_err(e)}\n", "warn")

            return {"ok": True, "created": created, "skipped": skipped, "errors": errors, "linked": linked}
        except Exception as e:
            return {"ok": False, "error": self._short_fp_err(e)}

    def open_folder(self, rel_dir):
        full = os.path.join(BASE_DIR, rel_dir)
        os.makedirs(full, exist_ok=True)
        if os.name == "nt":
            os.startfile(full)

    def hide_to_tray(self):
        if self.window:
            self.window.hide()
        if self.tray_icon is not None:
            return
        img = Image.open(ICON_PATH) if os.path.exists(ICON_PATH) else Image.new("RGB", (64, 64), "#8b5cf6")
        menu = pystray.Menu(
            pystray.MenuItem("Открыть панель", self.restore_from_tray, default=True),
            pystray.MenuItem("Перезапустить бота", lambda i, it: self.restart_bot()),
            pystray.MenuItem("Выход", lambda i, it: self.quit_app())
        )
        self.tray_icon = pystray.Icon("FunPayCardinal", img, "FunPay Cardinal GUI", menu)
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def restore_from_tray(self, icon=None, item=None):
        if self.tray_icon:
            self.tray_icon.stop()
            self.tray_icon = None
        if self.window:
            self.window.show()

    def quit_app(self):
        self.stop_bot()
        if self.tray_icon:
            self.tray_icon.stop()
            self.tray_icon = None
        if self.window:
            self.window.destroy()
        os._exit(0)


if __name__ == "__main__":
    try:
        api = CardinalAPI()
        window = webview.create_window(
            "FunPay Cardinal GUI",
            html=HTML_CONTENT,
            js_api=api,
            width=1180,
            height=740,
            min_size=(960, 620),
            background_color="#090814"
        )
        api.window = window

        def on_closing():
            api.hide_to_tray()
            return False

        window.events.closing += on_closing
        webview.start()
    except Exception:
        import traceback
        err_text = traceback.format_exc()
        try:
            with open(os.path.join(BASE_DIR, "gui_error.log"), "w", encoding="utf-8") as f:
                f.write(err_text)
        except Exception:
            pass
        if os.name == "nt":
            ctypes.windll.user32.MessageBoxW(0, err_text, "FunPay Cardinal GUI — Ошибка", 0x10)
