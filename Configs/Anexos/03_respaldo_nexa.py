#!/usr/bin/env python3
"""
Respaldo automatico de configuraciones - Nexa Technology (Modulo 14)
Se conecta por SSHv2 a cada equipo, guarda 'show running-config', 'show ip interface brief'
y 'show version' en una carpeta con fecha, y deja un resumen en el log.

Ejecutar desde un equipo de la VLAN de TI (por ejemplo PC-HQ-TI), porque las ACL de VTY solo lo permiten desde TI/Gestion:
    pip install netmiko
    python3 respaldo_nexa.py
"""
import os, datetime
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException

USUARIO = "admin"
CLAVE = "Nexa@Admin2026"
SECRETO = "Nexa@Cisco2026"

EQUIPOS = {
    "R-HQ": "172.16.26.65",    "DSW1-HQ": "172.16.26.34", "DSW2-HQ": "172.16.26.35",
    "ASW1-HQ": "172.16.26.36", "ASW2-HQ": "172.16.26.37", "DCSW-HQ": "172.16.26.38",
    "R-STI": "172.16.46.33",   "DSW1-STI": "172.16.46.2", "DSW2-STI": "172.16.46.3",
    "ASW1-STI": "172.16.46.4", "ASW2-STI": "172.16.46.5",
    "R-ROM": "172.16.65.193",  "ASW1-ROM": "172.16.65.194", "ASW2-ROM": "172.16.65.195",
}
COMANDOS = ["show running-config", "show ip interface brief", "show version"]

fecha = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
carpeta = os.path.join("respaldos", fecha)
os.makedirs(carpeta, exist_ok=True)
resumen = []

for nombre, ip in EQUIPOS.items():
    try:
        con = ConnectHandler(device_type="cisco_ios", host=ip, username=USUARIO,
                             password=CLAVE, secret=SECRETO, timeout=20)
        con.enable()
        with open(os.path.join(carpeta, f"{nombre}.txt"), "w") as f:
            for cmd in COMANDOS:
                f.write(f"\n===== {nombre} # {cmd} =====\n")
                f.write(con.send_command(cmd, read_timeout=60))
        con.disconnect()
        resumen.append(f"[OK]    {nombre:<9} {ip}")
    except (NetmikoTimeoutException, NetmikoAuthenticationException) as e:
        resumen.append(f"[ERROR] {nombre:<9} {ip}  {type(e).__name__}")
    except Exception as e:
        resumen.append(f"[ERROR] {nombre:<9} {ip}  {e}")

with open(os.path.join(carpeta, "resumen.log"), "w") as f:
    f.write("\n".join(resumen) + "\n")
print("\n".join(resumen))
print(f"Respaldos guardados en: {carpeta}")
