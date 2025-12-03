import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText

import yfinance as yf
import pandas as pd
import numpy as np

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ======================================================================
# ======================= VARIABLES GLOBALES ===========================
# ======================================================================

current_figure = None      # Última figura generada (para guardar PNG)
last_report = ""           # Último informe técnico generado (para ver/guardar)


# ======================================================================
# ========================= OBTENCIÓN DE DATOS =========================
# ======================================================================

def obtener_datos(ticker, periodo):
    """
    Descarga datos históricos de Yahoo Finance y asegura columnas 1D.
    """
    df = yf.download(tickers=ticker, period=periodo, interval="1d")

    # Si yfinance devuelve columnas MultiIndex, aplastamos a un solo nivel
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [col[0] for col in df.columns]

    return df


# ======================================================================
# ========================= INDICADORES TÉCNICOS =======================
# ======================================================================

def calcular_medias_moviles(df):
    df["SMA20"] = df["Close"].rolling(window=20).mean()
    df["SMA50"] = df["Close"].rolling(window=50).mean()
    return df


def calcular_rsi(df, period=14):
    delta = df["Close"].diff()

    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)

    avg_gain = gain.rolling(window=period, min_periods=period).mean()
    avg_loss = loss.rolling(window=period, min_periods=period).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))

    df["RSI"] = rsi
    return df


def calcular_macd(df):
    ema12 = df["Close"].ewm(span=12, adjust=False).mean()
    ema26 = df["Close"].ewm(span=26, adjust=False).mean()

    df["MACD"] = ema12 - ema26
    df["Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    return df


def calcular_bollinger(df, window=20, num_std=2):
    mb = df["Close"].rolling(window).mean()
    std = df["Close"].rolling(window).std()

    df["MB"] = mb
    df["UpperBB"] = mb + num_std * std
    df["LowerBB"] = mb - num_std * std
    return df


# ======================================================================
# =============================== GRÁFICOS ==============================
# ======================================================================

def graficar_todo(df, frame_grafico, ticker):
    """
    Crea 5 subgráficos:
    1. Precio + SMA20 + SMA50
    2. RSI
    3. MACD
    4. Bandas de Bollinger
    5. Volumen
    """
    global current_figure

    for widget in frame_grafico.winfo_children():
        widget.destroy()

    fig = Figure(figsize=(10, 9), dpi=100)

    # ----- 1. Precio -----
    ax1 = fig.add_subplot(5, 1, 1)
    ax1.plot(df.index, df["Close"], label="Close")
    ax1.plot(df.index, df["SMA20"], label="SMA20")
    ax1.plot(df.index, df["SMA50"], label="SMA50")
    ax1.set_title(f"Precio de Cierre y Medias Móviles - {ticker}")
    ax1.set_ylabel("Precio")
    ax1.legend()
    ax1.grid(True)

    # ----- 2. RSI -----
    ax2 = fig.add_subplot(5, 1, 2, sharex=ax1)
    ax2.plot(df.index, df["RSI"], label="RSI")
    ax2.axhline(70, linestyle="--")
    ax2.axhline(30, linestyle="--")
    ax2.set_title("RSI (Índice de Fuerza Relativa)")
    ax2.set_ylabel("RSI")
    ax2.grid(True)

    # ----- 3. MACD -----
    ax3 = fig.add_subplot(5, 1, 3, sharex=ax1)
    ax3.plot(df.index, df["MACD"], label="MACD")
    ax3.plot(df.index, df["Signal"], label="Signal")
    ax3.axhline(0, linestyle="--")
    ax3.set_title("MACD")
    ax3.legend()
    ax3.grid(True)

    # ----- 4. Bandas de Bollinger -----
    ax4 = fig.add_subplot(5, 1, 4, sharex=ax1)
    ax4.plot(df.index, df["Close"], label="Close")
    ax4.plot(df.index, df["UpperBB"], label="UpperBB")
    ax4.plot(df.index, df["MB"], label="MiddleBB")
    ax4.plot(df.index, df["LowerBB"], label="LowerBB")
    ax4.set_title("Bandas de Bollinger")
    ax4.legend()
    ax4.grid(True)

    # ----- 5. Volumen -----
    ax5 = fig.add_subplot(5, 1, 5, sharex=ax1)
    vol = df["Volume"]
    if isinstance(vol, pd.DataFrame):
        vol = vol.iloc[:, 0]
    ax5.bar(df.index, vol)
    ax5.set_title("Volumen")
    ax5.set_ylabel("Volumen")
    ax5.grid(True)

    fig.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=frame_grafico)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    current_figure = fig


# ======================================================================
# ========================= INFORME TÉCNICO ============================
# ======================================================================

def generar_informe(df, ticker):
    """
    Devuelve un texto largo con descripción de indicadores,
    análisis y alertas.
    """
    if len(df) < 2:
        return "No hay suficientes datos para generar el informe."

    ultimo = df.iloc[-1]
    penultimo = df.iloc[-2]

    lineas = []

    lineas.append(f"INFORME TÉCNICO – {ticker}\n")
    lineas.append("Periodo analizado: desde {} hasta {}\n\n".format(
        df.index[0].date(), df.index[-1].date()
    ))

    lineas.append("DESCRIPCIÓN DE INDICADORES\n")
    lineas.append(
        "- Medias Móviles (SMA20 y SMA50): indican la tendencia general del precio.\n"
        "- RSI (Índice de Fuerza Relativa): mide la fuerza del movimiento (sobrecompra/sobreventa).\n"
        "- MACD: muestra cambios de momentum a través de cruces de medias móviles.\n"
        "- Bandas de Bollinger: indican volatilidad y posibles extremos de precio.\n"
        "- Volumen: confirma la intensidad de los movimientos.\n\n"
    )

    # --- Tendencia por medias móviles ---
    close = ultimo["Close"]
    sma20 = ultimo["SMA20"]
    sma50 = ultimo["SMA50"]

    lineas.append("ANÁLISIS DE TENDENCIA\n")
    if close > sma50 and sma20 > sma50:
        lineas.append(
            "• La acción muestra una TENDENCIA ALCISTA (precio y SMA20 por encima de SMA50).\n\n"
        )
    elif close < sma50 and sma20 < sma50:
        lineas.append(
            "• La acción presenta una TENDENCIA BAJISTA (precio y SMA20 por debajo de SMA50).\n\n"
        )
    else:
        lineas.append(
            "• La acción se encuentra en zona de CONSOLIDACIÓN o posible CAMBIO DE TENDENCIA.\n\n"
        )

    # --- RSI ---
    rsi = ultimo["RSI"]
    lineas.append("ALERTAS POR RSI\n")
    if pd.isna(rsi):
        lineas.append("• No hay suficientes datos para calcular el RSI.\n\n")
    else:
        if rsi > 70:
            lineas.append(f"• RSI actual: {rsi:.2f} → POSIBLE SOBRECOMPRA (RSI > 70).\n\n")
        elif rsi < 30:
            lineas.append(f"• RSI actual: {rsi:.2f} → POSIBLE SOBREVENTA (RSI < 30).\n\n")
        else:
            lineas.append(f"• RSI actual: {rsi:.2f} → Zona neutral, sin señales extremas.\n\n")

    # --- MACD ---
    macd_ult = ultimo["MACD"]
    macd_pen = penultimo["MACD"]
    sig_ult = ultimo["Signal"]
    sig_pen = penultimo["Signal"]

    lineas.append("ALERTAS POR MACD\n")
    if pd.notna(macd_ult) and pd.notna(macd_pen) and pd.notna(sig_ult) and pd.notna(sig_pen):
        if macd_pen < sig_pen and macd_ult > sig_ult:
            lineas.append("• Cruce ALCISTA del MACD sobre la línea de señal.\n\n")
        elif macd_pen > sig_pen and macd_ult < sig_ult:
            lineas.append("• Cruce BAJISTA del MACD por debajo de la línea de señal.\n\n")
        else:
            lineas.append("• No se observan cruces relevantes recientes entre MACD y señal.\n\n")
    else:
        lineas.append("• No hay suficientes datos para interpretar el MACD.\n\n")

    # --- Bandas de Bollinger ---
    upper = ultimo["UpperBB"]
    lower = ultimo["LowerBB"]

    lineas.append("ALERTAS POR BANDAS DE BOLLINGER\n")
    if pd.notna(upper) and pd.notna(lower):
        if close > upper:
            lineas.append(
                "• El precio se encuentra por ENCIMA de la banda superior → posible sobreextensión alcista.\n\n"
            )
        elif close < lower:
            lineas.append(
                "• El precio se encuentra por DEBAJO de la banda inferior → posible sobreextensión bajista.\n\n"
            )
        else:
            lineas.append("• El precio se mantiene dentro de las bandas sin señales extremas.\n\n")
    else:
        lineas.append("• No hay suficientes datos para evaluar las bandas de Bollinger.\n\n")

    # --- Volumen ---
    lineas.append("ANÁLISIS DE VOLUMEN\n")
    if "Volume" in df.columns:
        vol_ult = ultimo["Volume"]
        vol_med = df["Volume"].rolling(window=20).mean().iloc[-1]
        if pd.notna(vol_med) and vol_med > 0:
            if vol_ult > 1.5 * vol_med:
                lineas.append(
                    f"• Volumen ALTO (actual {vol_ult:.0f} vs promedio {vol_med:.0f}).\n\n"
                )
            elif vol_ult < 0.5 * vol_med:
                lineas.append(
                    f"• Volumen BAJO (actual {vol_ult:.0f} vs promedio {vol_med:.0f}).\n\n"
                )
            else:
                lineas.append(
                    f"• Volumen en niveles normales (actual {vol_ult:.0f} vs promedio {vol_med:.0f}).\n\n"
                )
        else:
            lineas.append("• No hay suficientes datos para evaluar el volumen promedio.\n\n")

    lineas.append("CONCLUSIÓN GENERAL\n")
    lineas.append(
        "Este análisis integra tendencia, fuerza (RSI), momentum (MACD), volatilidad (Bandas)\n"
        "y confirmación por volumen. Las señales sirven como apoyo para la toma de decisiones,\n"
        "pero no garantizan resultados futuros.\n"
    )

    return "".join(lineas)


# ======================================================================
# ============ NUEVA VENTANA Y GUARDADO DE INFORME / GRÁFICOS =========
# ======================================================================

def ver_informe_en_ventana():
    if not last_report.strip():
        messagebox.showinfo("Informe vacío", "Primero realiza un análisis para generar el informe.")
        return

    win = tk.Toplevel(root)
    win.title(f"Informe Técnico - {combo_ticker.get().strip()}")
    win.geometry("900x600")

    txt = ScrolledText(win, width=100, height=40)
    txt.pack(fill=tk.BOTH, expand=True)
    txt.insert(tk.END, last_report)
    txt.config(state="disabled")


def guardar_informe_txt():
    if not last_report.strip():
        messagebox.showinfo("Informe vacío", "No hay informe para guardar.")
        return

    ruta = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Archivo de texto", "*.txt")]
    )
    if not ruta:
        return

    with open(ruta, "w", encoding="utf-8") as f:
        f.write(last_report)

    messagebox.showinfo("Guardado", f"Informe guardado como TXT en:\n{ruta}")


def guardar_graficos_png():
    if current_figure is None:
        messagebox.showinfo("Sin gráficos", "Primero genera los gráficos con el botón Analizar.")
        return

    ruta = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("Imagen PNG", "*.png")]
    )
    if not ruta:
        return

    current_figure.savefig(ruta, dpi=300, bbox_inches="tight")
    messagebox.showinfo("Guardado", f"Gráficos guardados como imagen en:\n{ruta}")


# ======================================================================
# ========================== LÓGICA PRINCIPAL ==========================
# ======================================================================

def analizar_accion():
    global last_report

    ticker = combo_ticker.get().strip()
    periodo = combo_periodo.get().strip()

    if ticker == "":
        messagebox.showwarning("Error", "Selecciona un ticker.")
        return

    if periodo == "":
        messagebox.showwarning("Error", "Selecciona un período.")
        return

    df = obtener_datos(ticker, periodo)

    if df.empty:
        messagebox.showwarning("Sin datos", "El ticker no tiene datos disponibles.")
        return

    df = calcular_medias_moviles(df)
    df = calcular_rsi(df)
    df = calcular_macd(df)
    df = calcular_bollinger(df)

    graficar_todo(df, frame_grafico, ticker)

    # Generar y guardar el informe para usarlo con los botones
    last_report = generar_informe(df, ticker)


# ======================================================================
# ============================= INTERFAZ ===============================
# ======================================================================

root = tk.Tk()
root.title("Análisis Técnico de Acciones con yfinance")
root.geometry("1200x850")

# Estilo sencillo
style = ttk.Style()
try:
    style.theme_use("clam")
except tk.TclError:
    pass

root.configure(bg="#eceff4")

# ---- Controles superiores ----
frame_controles = tk.Frame(root, bg="#eceff4")
frame_controles.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

tk.Label(frame_controles, text="Ticker:", bg="#eceff4").grid(row=0, column=0, padx=5)
combo_ticker = ttk.Combobox(
    frame_controles,
    values=["AAPL", "MSFT", "TSLA", "AMZN", "GOOGL", "META", "NFLX"]
)
combo_ticker.set("AAPL")
combo_ticker.grid(row=0, column=1, padx=5)

tk.Label(frame_controles, text="Período:", bg="#eceff4").grid(row=0, column=2, padx=5)
combo_periodo = ttk.Combobox(
    frame_controles,
    values=["1mo", "3mo", "6mo", "1y", "5y"]
)
combo_periodo.set("6mo")
combo_periodo.grid(row=0, column=3, padx=5)

btn_analizar = tk.Button(frame_controles, text="Analizar", command=analizar_accion)
btn_analizar.grid(row=0, column=4, padx=10)

# Botones de informe y guardado, al costado de Analizar
btn_ver_informe = tk.Button(frame_controles, text="Ver informe",
                            command=ver_informe_en_ventana)
btn_ver_informe.grid(row=0, column=5, padx=10)

btn_guardar_txt = tk.Button(frame_controles, text="Guardar informe (TXT)",
                            command=guardar_informe_txt)
btn_guardar_txt.grid(row=0, column=6, padx=10)

btn_guardar_png = tk.Button(frame_controles, text="Guardar gráficos (PNG)",
                            command=guardar_graficos_png)
btn_guardar_png.grid(row=0, column=7, padx=10)

# ---- Zona de gráficos ----
frame_grafico = tk.Frame(root, bg="white")
frame_grafico.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

root.mainloop()
