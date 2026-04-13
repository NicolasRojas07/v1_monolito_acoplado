"""
README - Monolito Acoplado (Versión 1)
======================================
"""

# Monolito Acoplado - Versión 1

## Descripción

Esta es la **versión inicial** del sistema de gestión, donde toda la lógica está concentrada en un único archivo (`app.py`) sin separación clara de responsabilidades.

### Características

- Todo el código en un solo módulo
- Sin separación de responsabilidades
- Componentes accesan directamente entre sí
- Altamente acoplado
- Funcional pero difícil de mantener

## Estructura

```
v1_monolito_acoplado/
├── app.py              # Todo el sistema en un solo archivo
├── requirements.txt    # Dependencias
└── README.md          # Este archivo
```

## Ejecución

```bash
cd v1_monolito_acoplado
pip install -r requirements.txt
python app.py
```

## Problemas Identificados

### 1. Alto Acoplamiento
- Todas las funciones están en el mismo namespace
- No hay límites claros entre módulos
- Cambios en una parte afectan el resto del sistema

### 2. Falta de Separación de Responsabilidades
- Validación, persistencia y lógica de negocio están mezcladas
- Las funciones hacen múltiples cosas
- Difícil de testear

### 3. Acceso Directo a Estructuras de Datos
- Las funciones acceden directamente a diccionarios globales
- No hay interfaces o abstracciones
- Cambios en la estructura de datos rompen muchas funciones

### 4. Difícil de Mantener y Extender
- Agregar nuevas funcionalidades requiere modificar el mismo archivo
- Riesgo alto de introducir bugs
- Difícil de entender el flujo completo

### 5. Sin Testabilidad
- No hay forma de aislar componentes para pruebas unitarias
- Las dependencias están hardcodeadas

## Comparación con V2

Ver `docs/analisis_tecnico.md` y `docs/respuestas.md` para un análisis detallado de cómo V2 soluciona estos problemas.
