# Nexa Technology — Infraestructura de Red Empresarial Multisede

> **Integración, Alta Disponibilidad, Cifrado WAN y Automatización en PNETLab**  
> **Dominio corporativo:** `nexatech.com.do` · **Institución:** Instituto Tecnológico de Las Américas (ITLA) · **Docente:** Onel Luis Pelegrino

[![Plataforma](https://img.shields.io/badge/Simulador-PNETLab-0F172A?style=flat-square)](Lab/)
[![Routing](https://img.shields.io/badge/Routing-OSPFv2%20Multi%C3%A1rea-1E40AF?style=flat-square)](Configs/)
[![WAN](https://img.shields.io/badge/WAN-GRE%20%2B%20IPsec%20AES--256-047857?style=flat-square)](Configs/)
[![Redundancia](https://img.shields.io/badge/Redundancia-HSRP%20v2%20%7C%20LACP%20%7C%20RPVST%2B-B45309?style=flat-square)](Configs/)
[![Automatización](https://img.shields.io/badge/Automatizaci%C3%B3n-Python%203%20%2B%20Netmiko-334155?style=flat-square)](Configs/Anexos/03_respaldo_nexa.py)

---

## Índice Rápido

* [Descripción del Proyecto](#descripción-del-proyecto)
* [Topología e Inventario de Nodos](#topología-lógica-y-física-pnetlab)
* [Directorio y Acceso Directo a Carpetas](#directorio-y-acceso-directo-a-carpetas)
* [Puesta en Marcha y Automatización](#puesta-en-marcha-y-automatización)
* [Equipo de Ingeniería](#equipo-de-ingeniería--nexa-technology)

---

## Descripción del Proyecto

**Nexa Technology** diseñó e implementó una infraestructura de red corporativa multisitio que interconecta la sede central en **Santo Domingo (HQ)** con las sucursales de **Santiago** y **La Romana**, además de una salida simulada hacia Internet (`R-ISP`). 

La arquitectura responde a cinco requerimientos operativos:
1. **Escalabilidad a 5 años (+40%):** Plan de direccionamiento VLSM sumarizable por sede sobre el bloque privado `172.16.0.0/16` y público `133.0.0.0/27`, incluyendo bloques reservados para expansión futura en **Puerto Plata** y **Barahona**.
2. **Continuidad operativa:** Balanceo de puertas de enlace con **HSRP v2** (autenticación MD5), agregación de enlaces **EtherChannel LACP (`Po1`)** y convergencia rápida mediante **Rapid PVST+** alineado con las raíces de capa 3.
3. **Conectividad inter-sede cifrada:** Enrutamiento dinámico **OSPFv2 multiárea** (Áreas `0`, `1` y `2`) sobre túneles **GRE protegidos con IPsec** (IKEv1, AES-256, SHA, DH-14, MTU `1400` / MSS `1360`).
4. **Defensa en profundidad:** Control de acceso centralizado con **AAA / RADIUS**, administración exclusiva vía **SSHv2**, mitigación de ataques en capa 2 (**DHCP Snooping**, **DAI**, **BPDU Guard**, **Root Guard**, **Port-Security**) y filtrado granular con **ACLs nombradas**.
5. **Operación y calidad de servicio:** Priorización de tráfico VoIP del call center (`DSCP EF` / LLQ), servicios centrales en VLAN 60 y auditoría/respaldo automatizado mediante **Python (Netmiko)**, **TFTP** y **NFS**.

---

## Topología Lógica y Física (PNETLab)

![Topología Empresarial - Nexa Technology](Evidencias/Topología/Topología%20Empresarial%20-%20Nexa%20Technology.png)

### Inventario de Nodos por Ubicación

<details>
<summary><strong>Sede Central — Santo Domingo (HQ · Área OSPF 0 · Bloque 172.16.0.0/19)</strong></summary>
<br>

| Dispositivo | Rol en la Arquitectura | Archivo de Configuración |
| :--- | :--- | :--- |
| `R-HQ` | Router de borde, ASBR de OSPF, hub VPN (`Tunnel0` y `Tunnel1`), PAT y NAT estática (`133.0.0.3`) | [`R-HQ.txt`](Configs/HQ/R-HQ.txt) |
| `DSW1-HQ` | Switch multicapa (Núcleo/Distribución) — Activo HSRP y raíz STP para VLANs `10, 20, 50, 60, 99` | [`DSW1-HQ.txt`](Configs/HQ/DSW1-HQ.txt) |
| `DSW2-HQ` | Switch multicapa (Núcleo/Distribución) — Activo HSRP y raíz STP para VLANs `15, 30, 40, 70` | [`DSW2-HQ.txt`](Configs/HQ/DSW2-HQ.txt) |
| `ASW1-HQ` / `ASW2-HQ` | Switches de acceso del Edificio A con doble uplink y seguridad de puertos | [`ASW1-HQ.txt`](Configs/HQ/ASW1-HQ.txt) · [`ASW2-HQ.txt`](Configs/HQ/ASW2-HQ.txt) |
| `DCSW-HQ` | Switch de acceso del Centro de Datos (Edificio B) para la granja de servidores (VLAN 60) | [`DCSW-HQ.txt`](Configs/HQ/DCSW-HQ.txt) |

</details>

<details>
<summary><strong>Sucursal Santiago (Área OSPF 1 · Bloque sumarizado 172.16.32.0/19)</strong></summary>
<br>

| Dispositivo | Rol en la Arquitectura | Archivo de Configuración |
| :--- | :--- | :--- |
| `R-STI` | Router de borde, ABR Área 1, extremo `Tunnel0` hacia HQ y salida PAT local (`133.0.0.10`) | [`R-STI.txt`](Configs/Santiago/R-STI.txt) |
| `DSW1-STI` / `DSW2-STI` | Switches multicapa de distribución con HSRP v2, DHCP local (50/50) y raíces Rapid PVST+ | [`DSW1-STI.txt`](Configs/Santiago/DSW1-STI.txt) · [`DSW2-STI.txt`](Configs/Santiago/DSW2-STI.txt) |
| `ASW1-STI` / `ASW2-STI` | Switches de acceso departamental con doble uplink | [`ASW1-STI.txt`](Configs/Santiago/ASW1-STI.txt) · [`ASW2-STI.txt`](Configs/Santiago/ASW2-STI.txt) |

</details>

<details>
<summary><strong>Sucursal La Romana (Área OSPF 2 · Bloque sumarizado 172.16.64.0/21)</strong></summary>
<br>

| Dispositivo | Rol en la Arquitectura | Archivo de Configuración |
| :--- | :--- | :--- |
| `R-ROM` | Router de borde, ABR Área 2, Router-on-a-Stick, extremo `Tunnel1`, DHCP y PAT (`133.0.0.14`) | [`R-ROM.txt`](Configs/LaRomana/R-ROM.txt) |
| `ASW1-ROM` / `ASW2-ROM` | Switches de acceso interconectados mediante EtherChannel LACP (`Po1`) | [`ASW1-ROM.txt`](Configs/LaRomana/ASW1-ROM.txt) · [`ASW2-ROM.txt`](Configs/LaRomana/ASW2-ROM.txt) |

</details>

<details>
<summary><strong>Servicios Centralizados (VLAN 60) e Internet Simulado</strong></summary>
<br>

| Nodo | Dirección IP | Servicios Alojados | Documentación / Config |
| :--- | :--- | :--- | :--- |
| `SRV-INFRA` | `172.16.26.10/27` | DNS (`nexatech.com.do`) y DHCP centralizado | [`SRV-INFRA.txt`](Configs/Servidores/SRV-INFRA.txt) |
| `SRV-APPS` | `172.16.26.11/27` | Servidor Web (`133.0.0.3` NAT estática) y Correo (Postfix/Dovecot) | [`SRV-APPS.txt`](Configs/Servidores/SRV-APPS.txt) |
| `SRV-SECOPS` | `172.16.26.12/27` | RADIUS, NFS, Syslog, NTP (UTC-4), SNMP y servidor TFTP de respaldos | [`SRV-SECOPS.txt`](Configs/Servidores/SRV-SECOPS.txt) |
| `R-ISP` | `8.8.8.8/32` | Simulación de proveedor WAN (`133.0.0.0/27`) | [`R-ISP.txt`](Configs/ISP/R-ISP.txt) |

</details>

---

## Directorio y Acceso Directo a Carpetas

Haz clic en cualquiera de las secciones para navegar directamente a los archivos del repositorio:

| Carpeta / Subcarpeta | Acceso Directo | Contenido Principal |
| :--- | :--- | :--- |
| **Configuraciones (General)** | [`Configs/`](Configs/) | Directorio raíz con todas las configuraciones y scripts del proyecto |
| ↳ **Sede Central (HQ)** | [`Configs/HQ/`](Configs/HQ/) | `R-HQ.txt`, `DSW1-HQ.txt`, `DSW2-HQ.txt`, `ASW1-HQ.txt`, `ASW2-HQ.txt`, `DCSW-HQ.txt` |
| ↳ **Sucursal Santiago** | [`Configs/Santiago/`](Configs/Santiago/) | `R-STI.txt`, `DSW1-STI.txt`, `DSW2-STI.txt`, `ASW1-STI.txt`, `ASW2-STI.txt` |
| ↳ **Sucursal La Romana** | [`Configs/LaRomana/`](Configs/LaRomana/) | `R-ROM.txt`, `ASW1-ROM.txt`, `ASW2-ROM.txt` |
| ↳ **Proveedor ISP** | [`Configs/ISP/`](Configs/ISP/) | [`R-ISP.txt`](Configs/ISP/R-ISP.txt) (simulación WAN e Internet `8.8.8.8`) |
| ↳ **Servidores Linux** | [`Configs/Servidores/`](Configs/Servidores/) | [`SRV-INFRA.txt`](Configs/Servidores/SRV-INFRA.txt), [`SRV-APPS.txt`](Configs/Servidores/SRV-APPS.txt), [`SRV-SECOPS.txt`](Configs/Servidores/SRV-SECOPS.txt) |
| ↳ **Anexos y Automatización** | [`Configs/Anexos/`](Configs/Anexos/) | [`02_PCs_y_telefonos.txt`](Configs/Anexos/02_PCs_y_telefonos.txt) y [`03_respaldo_nexa.py`](Configs/Anexos/03_respaldo_nexa.py) |
| **Evidencias de Validación** | [`Evidencias/`](Evidencias/) | Capturas de verificación (`show` commands, túneles, NAT, ACLs y `ping`) |
| ↳ **Capturas HQ** | [`Evidencias/HQ/`](Evidencias/HQ/) | Validación de `R-HQ`, `DSW1-HQ`, `DSW2-HQ`, `ASW1-HQ`, `PC-HQ-ADM`, `PC-HQ-TI` |
| ↳ **Capturas Santiago** | [`Evidencias/STI/`](Evidencias/STI/) | Validación de `R-STI`, `DSW1-STI` y `PC-STI-ADM` |
| ↳ **Capturas La Romana** | [`Evidencias/ROM/`](Evidencias/ROM/) | Validación de `R-ROM` y subinterfaces ROAS |
| ↳ **Capturas Servidor SecOps** | [`Evidencias/SRV-SECOPS/`](Evidencias/SRV-SECOPS/) | Ejecución de auditoría SSH/AAA y respaldos TFTP/NFS |
| ↳ **Vista de Topología** | [`Evidencias/Topología/`](Evidencias/Topología/) | [`Topología Empresarial - Nexa Technology.png`](Evidencias/Topología/Topología%20Empresarial%20-%20Nexa%20Technology.png) |
| **Laboratorio PNETLab** | [`Lab/`](Lab/) | Topología exportada lista para importar: [`_Exports_pnetlab_export-20261206-014234.zip`](Lab/_Exports_pnetlab_export-20261206-014234.zip) |

---

## Puesta en Marcha y Automatización

1. **Laboratorio PNETLab:** Importar el archivo [`_Exports_pnetlab_export-20261206-014234.zip`](Lab/_Exports_pnetlab_export-20261206-014234.zip) desde la interfaz de PNETLab.
2. **Matriz de Endpoints:** Consultar las asignaciones de red de PCs y teléfonos IP en [`Configs/Anexos/02_PCs_y_telefonos.txt`](Configs/Anexos/02_PCs_y_telefonos.txt).
3. **Auditoría y Respaldo Automatizado:** Desde un equipo en la VLAN de TI (`VLAN 50`), ejecutar el script [`Configs/Anexos/03_respaldo_nexa.py`](Configs/Anexos/03_respaldo_nexa.py):
   ```bash
   pip install netmiko
   python3 Configs/Anexos/03_respaldo_nexa.py
   ```
   El script verifica conectividad SSH/AAA y almacena las configuraciones activas en `respaldos/YYYYMMDD_HHMMSS/`.

---

## Equipo de Ingeniería — Nexa Technology

* **Kenedy Espíritu** (`2025-2726`) — *Scrum Master e Ingeniero de Integración* (ceremonias, coordinación de sprints, integración general, pruebas e informe)
* **Luis Alexander Mancebo** (`2025-2111`) — *Arquitecto de Red* (plan VLSM +40%, VLANs, troncales, Rapid PVST+, EtherChannel, HSRP v2 y diagramas L2/L3)
* **Angel David Soto Sanchez** (`2025-2158`) — *Arquitecto de Red* (diseño de capa 2/3, redundancia y direccionamiento)
* **Albert Bravo Maria** (`2025-2715`) — *Ingeniero de Enrutamiento y WAN* (OSPFv2 multiárea, NAT/PAT, ISP simulado y túneles GRE sobre IPsec)
* **Erick Daniel Brito** (`2025-2731`) — *Ingeniero de Seguridad* (hardening, SSHv2, AAA/RADIUS, DHCP Snooping, DAI, Port-Security y ACLs)
* **Eddyson Isidro** (`2025-0774`) — *Ingeniero de Servicios y Operaciones* (DNS, DHCP, Web, Correo, RADIUS/NFS, NTP, Syslog, SNMP, TFTP, QoS y automatización)
