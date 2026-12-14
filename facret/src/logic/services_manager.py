"""
Gestor de servicios: lectura/escritura de servicios.json
Almacena servicios del contrato con estructura flexible para INTERNET, DATOS, HOUSING.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Any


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
        self.servicios = []
        self.eventos = []
        self.pendientes = []

    def _load(self):
        """Lee servicios.json desde OneDrive."""
        try:
            with open(self.ruta_servicios, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.metadata = data.get("metadata", {})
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
        f_inicio: str,
        f_fin: str,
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
            "f_inicio": f_inicio,
            "f_fin": f_fin,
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
        f_inicio: str,
        f_fin: str,
        bandwidth: str,
        extremo_a_nombre: str,
        extremo_a_ubicacion: str,
        extremo_b_nombre: str,
        extremo_b_ubicacion: str,
        estado: str = "activo",
        sdwan: bool = False,
        extremo_a_ip: Optional[str] = None,
        extremo_a_gps: Optional[str] = None,
        extremo_b_ip: Optional[str] = None,
        extremo_b_gps: Optional[str] = None,
        notas: Optional[str] = None,
    ) -> tuple[bool, str]:
        """Agrega un servicio de INTERNET."""
        if self._cod_existe(cod_serv):
            return False, f"Código {cod_serv} ya existe"

        servicio = {
            "cod_serv": cod_serv,
            "tipo": "INTERNET",
            "grupo": grupo,
            "categoria_grupo": self._get_categoria_grupo(grupo),
            "estado": estado,
            "f_inicio": f_inicio,
            "f_fin": f_fin,
            "detalles": {
                "bandwidth": bandwidth,
                "sdwan": sdwan,
                "extremo_a": {
                    "nombre": extremo_a_nombre,
                    "ubicacion": extremo_a_ubicacion,
                    "ip_publica": extremo_a_ip,
                    "gps": extremo_a_gps,
                },
                "extremo_b": {
                    "nombre": extremo_b_nombre,
                    "ubicacion": extremo_b_ubicacion,
                    "ip_publica": extremo_b_ip,
                    "gps": extremo_b_gps,
                },
            },
            "notas": notas,
            "fecha_creacion": datetime.now().isoformat(),
        }

        self.servicios.append(servicio)

        # Agregar pendientes si falta IP
        if not extremo_a_ip:
            self._add_pendiente("IP_PUBLICA", cod_serv, f"Falta IP pública extremo A")
        if not extremo_b_ip:
            self._add_pendiente("IP_PUBLICA", cod_serv, f"Falta IP pública extremo B")

        return True, f"INTERNET {cod_serv} agregado"

    def add_datos(
        self,
        cod_serv: str,
        grupo: str,
        f_inicio: str,
        f_fin: str,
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
            "f_inicio": f_inicio,
            "f_fin": f_fin,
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

    def _get_categoria_grupo(self, grupo: str) -> str:
        """Devuelve la categoría jerárquica según el grupo."""
        categorias = {
            "G1": "Enlaces principales",
            "G2": "Enlaces principales",
            "G3": "Enlaces principales",
            "G4": "Radares",
            "G5": "Paradas inteligentes",
        }
        return categorias.get(grupo, "Otros")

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
