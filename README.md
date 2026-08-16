# Organizador de Descargas

Script en Python que organiza automáticamente los archivos de la carpeta de Descargas de Windows, clasificándolos en subcarpetas temáticas según su nombre y tipo de archivo.

## ¿Qué hace?

Analiza cada archivo de la carpeta y lo mueve a una subcarpeta según palabras clave (documentos, instaladores, imágenes, PDFs, etc.), usando un sistema de categorización por keywords.

## ¿Qué problema resuelve?

La carpeta de Descargas acumula años de archivos sin ningún orden, lo que hace casi imposible encontrar algo rápido. Este script pone orden en segundos, cada vez que se ejecuta.

## Cómo se usa

Se ejecuta manualmente (`python organizar_descargas.py`) cuando quieras limpiar la carpeta. No corre en segundo plano ni de forma automática — es una herramienta bajo demanda.

## Cómo se hizo

Desarrollado de forma iterativa: se fue probando con archivos reales, corrigiendo errores de categorización y ajustando las reglas de clasificación hasta conseguir un resultado fiable.
