"""
Gestor de servicios: lectura/escritura de servicios.json
Almacena servicios del contrato con estructura flexible para INTERNET, DATOS, HOUSING.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Any


DEFAULT_GROUPS = [
    {
        "id": "G1",
        "nombre": "Agencias de mayor afluencia",
        "categoria": "Enlaces principales",
        "descripcion": "Enlaces de Internet en general de las agencias de mayor afluencia de la EMOV EP.",
        "activo": True,
    },
    {
        "id": "G2",
        "nombre": "Agencias de menor afluencia",
        "categoria": "Enlaces principales",
        "descripcion": "Enlaces de Internet y datos de las agencias de menor afluencia.",
        "activo": True,
    },
    {
        "id": "G3",
        "nombre": "Matriz, centro de datos y respaldo",
        "categoria": "Enlaces principales",
        "descripcion": (
            "Los enlaces más importantes: Internet de la Matriz (Misicata) y del centro de datos "
            "(El Cebollar), más el Internet de respaldo, que solo entra en funcionamiento si cae "
            "el enlace de Misicata."
        ),
        "activo": True,
    },
    {
        "id": "G4",
        "nombre": "Radares",
        "categoria": "Radares",
        "descripcion": "Servicios que conectan los radares.",
        "activo": True,
    },
    {
        "id": "G5",
        "nombre": "Paradas inteligentes",
        "categoria": "Paradas inteligentes",
        "descripcion": "Servicios de las paradas inteligentes.",
        "activo": True,
    },
]


class ServicesManager:
    """Gestiona la base de servicios en servicios.json"""

    def __init__(self, ruta_servicios: Optional[str] = None):
        """
        Inicializa el gestor de servicios.

        Args:
            ruta_servicios: Ruta completa a servicios.json. Si es None, usa OneDrive/EJECUCION/DATA
        """
        if ruta_servicios:
            self.ruta_servicios = ruta_servicios
        else:
            # Ruta por defecto en OneDrive
            self.ruta_servicios = (
                r"C:\Users\csigua\OneDrive\2A-JOB02-EMOVEP\2026\CONTRATOS\CONTRACTUAL"
                r"\EMOVEP-COMP-2026-006-CP\EJECUCION\DATA\servicios.json"
            )

        self.grupos = []
        self.servicios = []
        self.eventos = []
        self.pendientes = []
        self.metadata = {}

        # Cargar si existe
        if os.path.exists(self.ruta_servicios):
            self._load()
        else:
            self._init_estructura()

    def _init_estructura(self):
        """Inicializa estructura vacía."""
        self.metadata = {
            "contrato": "RE-CEP-EMOVEP-2026-03",
            "fecha_creacion": datetime.now().isoformat(),
            "duracion_meses": 36,
            "servicio_inicio": "2026-09-07",
            "servicio_fin": "2029-09-06",
        }
        self.grupos = [dict(g) for g in DEFAULT_GROUPS]
        self.servicios = []
        self.eventos = []
        self.pendientes = []

    def reload(self):
        """Vuelve al estado guardado en disco (descarta lo agregado en memoria que no se pudo guardar)."""
        if os.path.exists(self.ruta_servicios):
            self._load()
        else:
            self._init_estructura()

    def _load(self):
        """Lee servicios.json desde OneDrive."""
        try:
            with open(self.ruta_servicios, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.metadata = data.get("metadata", {})
            # Archivos anteriores a la tabla de grupos: se precarga G1–G5
            self.grupos = data.get("grupos") or [dict(g) for g in DEFAULT_GROUPS]
            self.servicios = data.get("servicios", [])
            self.eventos = data.get("eventos", [])
            self.pendientes = data.get("pendientes", [])
        except Exception as e:
            print(f"Error cargando servicios.json: {e}")
            self._init_estructura()

    def save(self):
        """Guarda servicios.json en OneDrive."""
        try:
            # Crear directorio si no existe
            directorio = os.path.dirname(self.ruta_servicios)
            os.makedirs(directorio, exist_ok=True)

            data = {
                "metadata": self.metadata,
                "grupos": self.grupos,
                "servicios": self.servicios,
                "eventos": self.eventos,
                "pendientes": self.pendientes,
            }

            # Guardar con indentación para legibilidad
            with open(self.ruta_servicios, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            return True, f"Guardado en {self.ruta_servicios}"
        except Exception as e:
            return False, f"Error guardando: {e}"

    def add_housing(
        self,
        cod_serv: str,
        grupo: str,
        fecha_inicio: str,
        fecha_fin: str,
        ubicacion: str,
        estado: str = "activo",
        rack: Optional[str] = None,
        u_fisica: Optional[int] = None,
        notas: Optional[str] = None,
    ) -> tuple[bool, str]:
        """Agrega un servicio de HOUSING."""
        if self._cod_existe(cod_serv):
            return False, f"Código {cod_serv} ya existe"

        servicio = {
            "cod_serv": cod_serv,
            "tipo": "HOUSING",
            "grupo": grupo,
            "categoria_grupo": self._get_categoria_grupo(grupo),
            "estado": estado,
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
            "detalles": {
                "ubicacion": ubicacion,
                "rack": rack,
                "u_fisica": u_fisica,
            },
            "notas": notas,
            "fecha_creacion": datetime.now().isoformat(),
        }

        self.servicios.append(servicio)
        return True, f"HOUSING {cod_serv} agregado"

    def add_internet(
        self,
        cod_serv: str,
        grupo: str,
        fecha_inicio: str,
        fecha_fin: str,
        bandwidth: str,
        agencia: str,
        ubicacion: str,
        estado: str = "activo",
        sdwan: bool = False,
        ip_publica: Optional[str] = None,
        gps: Optional[str] = None,
        notas: Optional[str] = None,
    ) -> tuple[bool, str]:
        """Agrega un servicio de INTERNET: una sola ubicación (como EnlaceInternet en models.py)."""
        if self._cod_existe(cod_serv):
            return False, f"Código {cod_serv} ya existe"

        servicio = {
            "cod_serv": cod_serv,
            "tipo": "INTERNET",
            "grupo": grupo,
            "categoria_grupo": self._get_categoria_grupo(grupo),
            "estado": estado,
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
            "detalles": {
                "bandwidth": bandwidth,
                "sdwan": sdwan,
                "agencia": agencia,
                "ubicacion": ubicacion,
                "ip_publica": ip_publica,
                "gps": gps,
            },
            "notas": notas,
            "fecha_creacion": datetime.now().isoformat(),
        }

        self.servicios.append(servicio)

        # La IP pública es opcional: si falta, queda como pendiente
        if not ip_publica:
            self._add_pendiente("IP_PUBLICA", cod_serv, "Falta IP pública")

        return True, f"INTERNET {cod_serv} agregado"

    def add_datos(
        self,
        cod_serv: str,
        grupo: str,
        fecha_inicio: str,
        fecha_fin: str,
        bandwidth: str,
        extremo_a_ubicacion: str,
        extremo_b_ubicacion: str,
        estado: str = "activo",
        tipo_enlace: str = "Punto a punto",
        extremo_a_vlan: Optional[str] = None,
        extremo_b_vlan: Optional[str] = None,
        isp: str = "ETAPA",
        notas: Optional[str] = None,
    ) -> tuple[bool, str]:
        """Agrega un servicio de DATOS. SIN IP pública (solo ubicaciones)."""
        if self._cod_existe(cod_serv):
            return False, f"Código {cod_serv} ya existe"

        servicio = {
            "cod_serv": cod_serv,
            "tipo": "DATOS",
            "grupo": grupo,
            "categoria_grupo": self._get_categoria_grupo(grupo),
            "estado": estado,
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
            "detalles": {
                "bandwidth": bandwidth,
                "tipo_enlace": tipo_enlace,
                "extremo_a": {
                    "ubicacion": extremo_a_ubicacion,
                    "vlan": extremo_a_vlan,
                    "isp": isp,
                },
                "extremo_b": {
                    "ubicacion": extremo_b_ubicacion,
                    "vlan": extremo_b_vlan,
                    "isp": isp,
                },
            },
            "notas": notas,
            "fecha_creacion": datetime.now().isoformat(),
        }

        self.servicios.append(servicio)

        # Marcar como pendiente de revisar direcciones si no están completas
        if not extremo_a_ubicacion or not extremo_b_ubicacion:
            self._add_pendiente(
                "DIRECCION_INCOMPLETA", cod_serv, "Falta revisar direcciones"
            )

        return True, f"DATOS {cod_serv} agregado"

    def add_evento(
        self,
        pago: str,
        tipo_evento: str,
        fecha: str,
        descripcion: str,
        servicios_afectados: Optional[List[str]] = None,
    ) -> tuple[bool, str]:
        """Agrega un evento de pago."""
        evento = {
            "pago": pago,
            "tipo_evento": tipo_evento,
            "fecha": fecha,
            "descripcion": descripcion,
            "servicios_afectados": servicios_afectados or [],
        }
        self.eventos.append(evento)
        return True, f"Evento {tipo_evento} en {pago} agregado"

    def get_servicios_por_pago(self, pago: str) -> List[Dict]:
        """Devuelve servicios activos en un período determinado (simplificado)."""
        # Lógica básica: devuelve todos los activos
        # Luego se puede mejorar con lógica de fechas
        return [s for s in self.servicios if s["estado"] == "activo"]

    def get_servicios_por_grupo(self, grupo: str) -> List[Dict]:
        """Devuelve servicios filtrados por grupo (G1, G2, etc.)."""
        return [s for s in self.servicios if s["grupo"] == grupo]

    def get_servicios_por_tipo(self, tipo: str) -> List[Dict]:
        """Devuelve servicios filtrados por tipo (INTERNET, DATOS, HOUSING)."""
        return [s for s in self.servicios if s["tipo"] == tipo]

    def get_servicios_por_categoria(self, categoria: str) -> List[Dict]:
        """Devuelve servicios filtrados por categoría (Enlaces principales, Radares, Paradas)."""
        return [s for s in self.servicios if s["categoria_grupo"] == categoria]

    def get_total_servicios(self) -> int:
        """Devuelve el total de servicios registrados."""
        return len(self.servicios)

    def get_total_por_tipo(self) -> Dict[str, int]:
        """Devuelve conteo por tipo."""
        conteo = {"INTERNET": 0, "DATOS": 0, "HOUSING": 0}
        for s in self.servicios:
            conteo[s["tipo"]] = conteo.get(s["tipo"], 0) + 1
        return conteo

    def _cod_existe(self, cod_serv: str) -> bool:
        """Verifica si el código ya existe."""
        return any(s["cod_serv"] == cod_serv for s in self.servicios)

    def get_groups(self, only_active: bool = True) -> List[Dict]:
        """Devuelve la tabla de grupos (por defecto solo los activos)."""
        return [g for g in self.grupos if g.get("activo", True) or not only_active]

    def get_group(self, group_id: str) -> Optional[Dict]:
        """Devuelve el grupo con ese id, o None."""
        return next((g for g in self.grupos if g["id"] == group_id), None)

    def _get_categoria_grupo(self, grupo: str) -> str:
        """Devuelve la categoría del grupo, tomada de la tabla de grupos."""
        group = self.get_group(grupo)
        return group["categoria"] if group else "Otros"

    def _add_pendiente(self, tipo: str, cod_serv: str, descripcion: str):
        """Agrega un pendiente a la lista."""
        pendiente = {
            "tipo": tipo,
            "cod_serv": cod_serv,
            "descripcion": descripcion,
            "fecha_creacion": datetime.now().isoformat(),
        }
        self.pendientes.append(pendiente)

    def get_pendientes(self) -> List[Dict]:
        """Devuelve lista de pendientes."""
        return self.pendientes

    def resolver_pendiente(self, cod_serv: str, tipo: str):
        """Marca un pendiente como resuelto (lo elimina)."""
        self.pendientes = [
            p
            for p in self.pendientes
            if not (p["cod_serv"] == cod_serv and p["tipo"] == tipo)
        ]
