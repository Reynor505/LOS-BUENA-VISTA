# Sistema de Gestión de Participantes — Aldeas Infantiles SOS

Sistema de información de escritorio desarrollado en Python para administrar participantes, hogares, cuidadoras, egresos, seguimientos, usuarios y reportes de Aldeas Infantiles SOS.

> **Proyecto integrador** · Universidad Privada Franz Tamayo · Ingeniería de Sistemas e Innovación Digital · Primer semestre — Gestión 2-2026

## Índice

- [Descripción](#descripción)
- [Funcionalidades](#funcionalidades)
- [Tecnologías](#tecnologías)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Base de datos](#base-de-datos)
- [Configuración de la conexión](#configuración-de-la-conexión)
- [Ejecución](#ejecución)
- [Usuarios de prueba](#usuarios-de-prueba)
- [Pruebas](#pruebas)
- [Reportes](#reportes)
- [Estado de desarrollo](#estado-de-desarrollo)
- [Equipo](#equipo)
- [Documentación](#documentación)

## Descripción

El sistema permite registrar y consultar información relacionada con el funcionamiento de los hogares: participantes asignados, cuidadoras responsables, direcciones normalizadas, egresos y seguimiento posterior.

Incluye autenticación con contraseña cifrada SHA-256, control de intentos y bloqueo temporal, registro de accesos y distribución de funcionalidades según el rol del usuario.

## Funcionalidades

- Inicio de sesión y cierre de sesión.
- Configuración y comprobación de la conexión a MySQL desde la interfaz.
- Registro de participantes y asignación a hogares.
- Registro y consulta de cuidadoras.
- Registro y consulta de hogares.
- Resúmenes de participantes y hogares.
- Historial de asignaciones de participantes a hogares.
- Registro de egresos y seguimiento posterior.
- Registro de ingresos exitosos, fallidos y bloqueados.
- Panel con estadísticas, capacidad y ocupación de hogares.
- Matrices M₁ y C con distribución por edades y cupos.
- Cadena de Markov para proyecciones de participantes.
- Exportación de participantes, hogares, cuidadoras, accesos y análisis matemático a CSV.
- Vista previa y filtros dentro del centro de reportes.

## Tecnologías

| Tecnología | Uso |
| --- | --- |
| Python 3.10+ | Desarrollo del sistema |
| Tkinter | Interfaz gráfica de escritorio |
| MyPySQL / PyMySQL | Conexión con MySQL |
| Pillow | Carga y ajuste de los logotipos |
| MySQL 8.0.16+ | Motor de base de datos |
| SHA-256 | Cifrado de contraseñas |
| unittest | Pruebas unitarias |
| CSV | Exportación de reportes |
| MySQL Workbench | Ejecución de scripts SQL |

## Estructura del proyecto

```text
LOS-BUENA-VISTA/
├── main.py                         # Punto de entrada del sistema
├── Login2_0.py                     # Inicio de sesión, roles y bloqueo
├── Panel_Inicial.py                # Panel principal y navegación
├── Conexion.py                     # Conexión, consultas y configuración MySQL
├── config_db.json                  # Datos locales de conexión guardados
├── Componentes.py                  # Componentes reutilizables de Tkinter
├── Participantes.py                # Registro de participantes
├── Cuidadoras.py                   # Registro de cuidadoras
├── Hogares.py                      # Registro de hogares
├── Resumen_Participantes.py        # Consulta de participantes
├── Resumen_Hogares.py              # Consulta de hogares
├── Matematicas.py                  # Matrices M₁, C y cadena de Markov
├── Reportes.py                     # Centro de reportes y exportación CSV
├── Parte_Contable.py               # Apartado contable pendiente
├── Tabla.py                        # Tabla reutilizable con desplazamiento
├── test_sistema.py                 # Pruebas automatizadas
├── LOGO_ALDEAS_SOS.jpg
├── LOGO_NEGATIVO.png
├── BITACORA.md
├── base_de_datos/
│   ├── ddbb_Creacion_base_datos_..sql
│   └── ddbb_Insericion_de_datos.sql
└── mockups/                        # Diseños e imágenes de la interfaz
```

## Requisitos

- MySQL Server 8.0.16 o superior.
- Python 3.10 o superior.
- MySQL Workbench recomendado para cargar los scripts SQL.
- Las siguientes librerías:

```bash
pip install pymysql pillow
```

Verifica las instalaciones:

```bash
python --version
mysql --version
```

## Instalación

1. Clona el repositorio:

```bash
git clone https://github.com/Reynor505/LOS-BUENA-VISTA.git
cd LOS-BUENA-VISTA
```

2. Instala las dependencias:

```bash
python -m pip install pymysql pillow
```

3. Inicia el servicio de MySQL.

## Base de datos

La base utilizada por el sistema se llama `aldeas_sos` y está formada por tablas relacionadas para usuarios, roles, permisos, participantes, hogares, cuidadoras, egresos, seguimientos y direcciones normalizadas.

### Crear las tablas

Abre `base_de_datos/ddbb_Creacion_base_datos_..sql` en MySQL Workbench y ejecuta el script completo.

El script crea:

- `aldeas_sos` y sus tablas principales.
- Llaves primarias y foráneas.
- Restricciones `UNIQUE` y `CHECK`.
- Direcciones separadas por departamento, ciudad, zona, calle y número de puerta.

### Cargar los datos de prueba

Después ejecuta:

```text
base_de_datos/ddbb_Insericion_de_datos.sql
```

Ejecuta este script una sola vez. Si se repite sobre la misma base sin reiniciarla, pueden aparecer errores por registros duplicados.

Las tablas principales incluyen:

| Grupo | Tablas |
| --- | --- |
| Seguridad | `rol`, `permiso`, `rol_permiso`, `usuario`, `registro_acceso` |
| Institución | `hogar`, `cuidadora`, `participantes`, `asignacion_hogar`, `historial` |
| Egresos | `egreso`, `seguimiento_egreso`, `situacion`, `seguimiento_situacion` |
| Direcciones | `departamentos`, `ciudad`, `zona`, `calles`, `numero_puerta` |

### Reiniciar la base

> Esta operación elimina todos los datos de la base.

```sql
DROP DATABASE aldeas_sos;
```

Luego vuelve a ejecutar ambos scripts en el mismo orden.

## Configuración de la conexión

La aplicación tiene un botón **CONFIGURAR BASE DE DATOS** en la pantalla de inicio de sesión.

Desde esa ventana puedes configurar:

- Servidor / host.
- Puerto.
- Usuario.
- Contraseña.
- Nombre de la base de datos.

Los datos se guardan en [`config_db.json`](config_db.json). `Conexion.py` carga este archivo al iniciar el programa.

Antes de iniciar sesión:

1. Pulsa **CONFIGURAR BASE DE DATOS**.
2. Ingresa las credenciales de tu instalación local de MySQL.
3. Pulsa **PROBAR CONEXIÓN**.
4. Guarda la configuración si la conexión es correcta.

Ejemplo de configuración local:

```json
{
  "host": "localhost",
  "puerto": 3307,
  "usuario": "root",
  "contra": "TU_CONTRASEÑA",
  "base_de_datos": "aldeas_sos"
}
```

Por seguridad, no publiques contraseñas reales ni versiones de `config_db.json` que contengan credenciales personales.

## Ejecución

Desde la carpeta del proyecto ejecuta:

```bash
python main.py
```

En Windows también puedes utilizar:

```bash
py main.py
```

El flujo de inicio es:

```text
main.py
  └── Login2_0.py
      └── Login exitoso
          └── Panel_Inicial.py
              ├── Participantes
              ├── Cuidadoras
              ├── Hogares
              ├── Resúmenes
              ├── Apartado Matemático
              └── Centro de Reportes
```

## Usuarios de prueba

Las siguientes cuentas se crean con `ddbb_Insericion_de_datos.sql`:

| Usuario | Contraseña | Rol |
| --- | --- | --- |
| `admin` | `admin123` | Administrador |
| `rvillca` | `rvillca123` | Administrador |
| `psalvatierra` | `psalvatierra123` | Director |
| `cquispe` | `cquispe123` | Trabajador social |
| `ecaceres` | `ecaceres123` | Psicólogo |
| `lflores` | `lflores123` | Consulta |

Estas cuentas son únicamente para pruebas. Deben cambiarse las contraseñas antes de usar el sistema con datos reales.

Las contraseñas se almacenan como hashes SHA-256. El acceso registra el resultado en `registro_acceso`; a partir de tres intentos fallidos, el usuario puede quedar bloqueado temporalmente.

## Pruebas

El archivo `test_sistema.py` incluye pruebas de las matrices, la proyección de Markov, los reportes CSV, el panel inicial y el apartado contable.

Ejecuta:

```bash
python -m unittest test_sistema.py
```

Algunas pruebas utilizan Tkinter y requieren un entorno gráfico disponible.

## Reportes

El **Centro de Reportes y Exportación** permite visualizar y exportar:

- Participantes activos y egresados.
- Hogares y su ocupación.
- Cuidadoras registradas.
- Registro de accesos.
- Análisis matemático con matrices M₁, C, Markov T y Markov N.

Los resultados se pueden guardar como archivos CSV compatibles con Excel.

El apartado matemático también permite modificar el número de períodos `k` de la proyección y exportar el resultado directamente.

## Estado de desarrollo

- **Participantes, hogares y cuidadoras:** implementado.
- **Egresos y seguimientos:** disponible según las tablas y módulos de consulta.
- **Autenticación y roles:** implementado.
- **Reportes CSV:** implementado.
- **Análisis matemático:** implementado.
- **Parte contable:** incluida en el menú, pero actualmente muestra **“Próximamente”**.

## Equipo

- Callisaya Loza Miguel Mauricio
- Cruz Chino Ronald
- Machaca Flores Denilson Davis
- Saucedo Quispe Williams Rodrigo

## Documentación

- [BITACORA.md](BITACORA.md)
- [Mockups e imágenes de interfaz](mockups)
- [Scripts de base de datos](base_de_datos)
