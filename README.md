📈 Análisis Técnico de Acciones con Python & yfinance

Aplicación de escritorio desarrollada en Python, Tkinter y Matplotlib, que permite realizar un análisis técnico completo de acciones utilizando datos históricos descargados desde Yahoo Finance.

Este proyecto genera gráficos profesionales e indicadores clave usados en los mercados financieros, junto con un informe técnico automático que interpreta las señales del mercado.

🚀 Funcionalidades Principales
✔ Descarga de datos con yfinance

Obtiene datos históricos de acciones (AAPL, MSFT, TSLA, AMZN, META, etc.) según el periodo elegido:

1 mes

3 meses

6 meses

1 año

5 años

📊 Indicadores Técnicos Calculados

La aplicación calcula automáticamente los indicadores esenciales del análisis técnico:

🔹 SMA20 y SMA50

Medias móviles simples para detectar tendencia general.

🔹 RSI (Relative Strength Index)

Indica zonas de sobrecompra (>70) o sobreventa (<30).

🔹 MACD y línea Signal

Detecta cruces alcistas/bajistas y cambios de momentum.

🔹 Bandas de Bollinger

Detectan volatilidad y posibles extremos de precio.

🔹 Volumen

Confirma la fuerza de los movimientos del mercado.

🖼️ Gráficos generados

La interfaz muestra 5 paneles:

1️⃣ Precio + SMA20 + SMA50
2️⃣ RSI
3️⃣ MACD
4️⃣ Bollinger Bands
5️⃣ Volumen

Todos se actualizan automáticamente al hacer clic en Analizar.

📝 Informe Técnico Automático

Luego del análisis, el sistema genera un informe con:

Explicación de cada indicador

Interpretación de señales

Alertas de mercado:

Sobrecompra / Sobreventa

Cruces del MACD

Toques a las bandas de Bollinger

Volumen inusual

Conclusión general

El informe puede:

✔ Abrirse en una ventana aparte
✔ Guardarse como archivo TXT
✔ Exportarse los gráficos como PNG

🖥️ Interfaz de Usuario

La app fue construida con Tkinter, incluye un menú superior con:

Selección de ticker

Selección de periodo

Botón Analizar

Botón Ver Informe

Botón Guardar TXT

Botón Guardar gráficos PNG

📦 Tecnologías Utilizadas

Python 3.x

Tkinter

Matplotlib

pandas

numpy

yfinance

▶ Cómo ejecutar el proyecto

Clonar el repositorio

git clone https://github.com/rosalesdev928/analisis_tecnico.git

Entrar al directorio

cd analisis_tecnico

Crear entorno virtual

python -m venv venv

Activarlo

venv\Scripts\activate # Windows

Instalar dependencias

pip install yfinance matplotlib pandas numpy

Ejecutar la app

python main.py

🧑‍💻 Autor

Leonardo Rosales
Estudiante de Ingeniería de Sistemas
Desarrollador en formación
GitHub: https://github.com/rosalesdev928

⭐ Si te gusta este proyecto, dale una estrella en GitHub

¡Ayuda a que más estudiantes puedan encontrarlo! ⭐
