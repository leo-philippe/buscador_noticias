@echo off
echo === buscar-noticia: instalacao de dependencias ===
echo.

py -m venv venv
call venv\Scripts\activate.bat

echo Instalando dependencias leves...
pip install --upgrade pip -q
pip install feedparser requests openpyxl rich pytrends lxml beautifulsoup4 -q

echo Instalando PyTorch CPU (pode demorar)...
pip install torch --index-url https://download.pytorch.org/whl/cpu -q

echo Instalando transformers...
pip install transformers huggingface-hub -q

echo.
echo === Instalacao concluida! ===
echo Para rodar o projeto:
echo   venv\Scripts\activate
echo   python buscar_noticias.py
echo.
pause
