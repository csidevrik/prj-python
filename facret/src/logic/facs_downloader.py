# =============================
# logic/facs_downloader.py
# =============================
"""
Descargador de facturas ETAPA via Outlook local.
No requiere cuenta Microsoft paga ni configuración de Azure.
Solo necesita Outlook instalado y configurado con la cuenta.

El recorrido de los correos (`process_messages`) no depende de Outlook:
recibe objetos con SenderEmailAddress, ReceivedTime y Attachments, así se
prueba con correos falsos (tests/test_facs_downloader.py).
"""
import os
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Callable, Iterable, Optional

from logic.outlook_service import get_folder

SKIP = "saltar"   # si el archivo ya existe, no se descarga de nuevo
COPY = "copia"     # si ya existe, se guarda otra copia con fecha y hora en el nombre


@dataclass
class DownloadResult:
    emails: int = 0       # correos del remitente revisados (dentro del rango de fechas)
    downloaded: int = 0   # archivos XML/PDF guardados
    skipped: int = 0      # archivos que ya existían y no se volvieron a guardar


def _received_date(message) -> Optional[date]:
    """Fecha de recepción del correo como `date`, o None si no se puede leer."""
    received = getattr(message, "ReceivedTime", None)
    if received is None:
        return None
    try:
        return date(received.year, received.month, received.day)
    except (AttributeError, ValueError, TypeError):
        return None


def process_messages(
    messages: Iterable,
    carpeta_guardar: str,
    correo_remitente: str,
    log: Callable[[str], None],
    since: Optional[date] = None,
    if_exists: str = COPY,
) -> DownloadResult:
    """Guarda los adjuntos XML/PDF de los correos del remitente.

    - `desde`: si se indica, solo se revisan los correos recibidos ese día o después.
    - `if_exists`: SKIP no vuelve a guardar un archivo que ya está en la carpeta;
      COPY guarda otra copia con fecha y hora en el nombre (comportamiento anterior).
    """
    if if_exists not in (SKIP, COPY):
        raise ValueError(f"si_existe debe ser '{SKIP}' o '{COPY}', no {if_exists!r}")

    Path(carpeta_guardar).mkdir(parents=True, exist_ok=True)
    sender = correo_remitente.lower()
    result = DownloadResult()

    for message in messages:
        # Elementos que no son correos (citas, avisos) no tienen remitente.
        sent_by = (getattr(message, "SenderEmailAddress", "") or "").lower()
        if sender not in sent_by:
            continue
        if since is not None:
            received_on = _received_date(message)
            if received_on is None or received_on < since:
                continue

        result.emails += 1
        for attachment in message.Attachments:
            filename = attachment.FileName
            if not filename.lower().endswith((".xml", ".pdf")):
                continue

            filepath = os.path.join(carpeta_guardar, filename)
            if os.path.exists(filepath):
                if if_exists == SKIP:
                    result.skipped += 1
                    log(f"Ya existía, se salta: {filename}")
                    continue
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                name, ext = os.path.splitext(filename)
                filename = f"{name}_{ts}{ext}"
                filepath = os.path.join(carpeta_guardar, filename)

            attachment.SaveAsFile(filepath)
            result.downloaded += 1
            log(f"Descargado: {filename}")

    return result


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
        since: Optional[date] = None,
        if_exists: str = COPY,
    ) -> DownloadResult:
        folder = self._get_folder(carpeta_outlook)
        range_text = f" desde el {since:%d/%m/%Y}" if since else ""
        self._log(f"Buscando facturas en: {carpeta_outlook}{range_text}")

        result = process_messages(
            folder.Items, carpeta_guardar, correo_remitente, self._log,
            since=since, if_exists=if_exists,
        )

        self._log(
            f"Total: {result.emails} correos, {result.downloaded} archivos descargados, "
            f"{result.skipped} ya existían"
        )
        self._log(f"Guardados en: {carpeta_guardar}")
        return result

    def _get_folder(self, folder_path: str):
        """Carpeta de Outlook para una ruta corta (Inbox\\…) o completa (\\\\cuenta\\…)."""
        return get_folder(self.namespace, folder_path)
