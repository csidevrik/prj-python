# =============================
# logic/facs_downloader.py
# =============================
"""
Descargador de facturas ETAPA via Outlook local.
No requiere cuenta Microsoft paga ni configuración de Azure.
Solo necesita Outlook instalado y configurado con la cuenta.

El recorrido de los correos (`procesar_mensajes`) no depende de Outlook:
recibe objetos con SenderEmailAddress, ReceivedTime y Attachments, así se
prueba con correos falsos (tests/test_facs_downloader.py).
"""
import os
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Callable, Iterable, Optional

from logic.outlook_service import obtener_carpeta

SALTAR = "saltar"   # si el archivo ya existe, no se descarga de nuevo
COPIA = "copia"     # si ya existe, se guarda otra copia con fecha y hora en el nombre


@dataclass
class ResultadoDescarga:
    correos: int = 0       # correos del remitente revisados (dentro del rango de fechas)
    descargados: int = 0   # archivos XML/PDF guardados
    saltados: int = 0      # archivos que ya existían y no se volvieron a guardar


def _fecha_correo(message) -> Optional[date]:
    """Fecha de recepción del correo como `date`, o None si no se puede leer."""
    recibido = getattr(message, "ReceivedTime", None)
    if recibido is None:
        return None
    try:
        return date(recibido.year, recibido.month, recibido.day)
    except (AttributeError, ValueError, TypeError):
        return None


def procesar_mensajes(
    mensajes: Iterable,
    carpeta_guardar: str,
    correo_remitente: str,
    log: Callable[[str], None],
    desde: Optional[date] = None,
    si_existe: str = COPIA,
) -> ResultadoDescarga:
    """Guarda los adjuntos XML/PDF de los correos del remitente.

    - `desde`: si se indica, solo se revisan los correos recibidos ese día o después.
    - `si_existe`: SALTAR no vuelve a guardar un archivo que ya está en la carpeta;
      COPIA guarda otra copia con fecha y hora en el nombre (comportamiento anterior).
    """
    if si_existe not in (SALTAR, COPIA):
        raise ValueError(f"si_existe debe ser '{SALTAR}' o '{COPIA}', no {si_existe!r}")

    Path(carpeta_guardar).mkdir(parents=True, exist_ok=True)
    remitente = correo_remitente.lower()
    resultado = ResultadoDescarga()

    for message in mensajes:
        # Elementos que no son correos (citas, avisos) no tienen remitente.
        enviado_por = (getattr(message, "SenderEmailAddress", "") or "").lower()
        if remitente not in enviado_por:
            continue
        if desde is not None:
            fecha = _fecha_correo(message)
            if fecha is None or fecha < desde:
                continue

        resultado.correos += 1
        for attachment in message.Attachments:
            filename = attachment.FileName
            if not filename.lower().endswith((".xml", ".pdf")):
                continue

            filepath = os.path.join(carpeta_guardar, filename)
            if os.path.exists(filepath):
                if si_existe == SALTAR:
                    resultado.saltados += 1
                    log(f"Ya existía, se salta: {filename}")
                    continue
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                name, ext = os.path.splitext(filename)
                filename = f"{name}_{ts}{ext}"
                filepath = os.path.join(carpeta_guardar, filename)

            attachment.SaveAsFile(filepath)
            resultado.descargados += 1
            log(f"Descargado: {filename}")

    return resultado


class DescargadorFacturas:
    def __init__(self, log_callback: Optional[Callable[[str], None]] = None):
        self._log = log_callback or print

        import win32com.client
        self._log("Conectando a Outlook...")
        self.outlook = win32com.client.Dispatch("Outlook.Application")
        self.namespace = self.outlook.GetNamespace("MAPI")
        self._log(f"Conectado a Outlook - usuario: {self.namespace.CurrentUser.Name}")

    def descargar_facturas_etapa(
        self,
        carpeta_outlook: str = "Inbox\\CONTRACT\\ETAPA\\FACS",
        carpeta_guardar: str = "D:\\Facturas_ETAPA",
        correo_remitente: str = "info@comunicados-etapa.com",
        desde: Optional[date] = None,
        si_existe: str = COPIA,
    ) -> ResultadoDescarga:
        folder = self._get_folder(carpeta_outlook)
        rango = f" desde el {desde:%d/%m/%Y}" if desde else ""
        self._log(f"Buscando facturas en: {carpeta_outlook}{rango}")

        resultado = procesar_mensajes(
            folder.Items, carpeta_guardar, correo_remitente, self._log,
            desde=desde, si_existe=si_existe,
        )

        self._log(
            f"Total: {resultado.correos} correos, {resultado.descargados} archivos descargados, "
            f"{resultado.saltados} ya existían"
        )
        self._log(f"Guardados en: {carpeta_guardar}")
        return resultado

    def _get_folder(self, folder_path: str):
        """Carpeta de Outlook para una ruta corta (Inbox\\…) o completa (\\\\cuenta\\…)."""
        return obtener_carpeta(self.namespace, folder_path)
