"""
MONOLITO ACOPLADO - Sistema de Gestión (Versión 1)
==================================================
Este archivo contiene toda la lógica del sistema en un solo módulo.
NO hay separación de responsabilidades, todo está mezclado.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

# ============================================================================
# SIMULACIÓN DE BASE DE DATOS (Diccionarios en memoria)
# ============================================================================

usuarios_db: Dict[str, Dict] = {}
pedidos_db: Dict[str, Dict] = {}
pagos_db: Dict[str, Dict] = {}


# ============================================================================
# UTILIDADES MEZCLADAS CON LA LÓGICA DE NEGOCIO
# ============================================================================

def generar_id():
    return str(uuid.uuid4())

def formatear_fecha(fecha: datetime) -> str:
    return fecha.strftime("%Y-%m-%d %H:%M:%S")

def validar_email(email: str) -> bool:
    return "@" in email and "." in email


# ============================================================================
# LÓGICA DE USUARIOS (Mezclada con el resto)
# ============================================================================

def crear_usuario(nombre: str, email: str, telefono: str = "") -> Dict:
    if not nombre or not email:
        raise ValueError("Nombre y email son requeridos")
    
    if not validar_email(email):
        raise ValueError("Email inválido")
    
    for usuario in usuarios_db.values():
        if usuario["email"] == email:
            raise ValueError("El email ya está registrado")
    
    usuario = {
        "id": generar_id(),
        "nombre": nombre,
        "email": email,
        "telefono": telefono,
        "fecha_registro": datetime.now(),
        "pedidos": []
    }
    
    usuarios_db[usuario["id"]] = usuario
    
    # También actualizamos la lista de pedidos del usuario
    # ACOPLAMIENTO: accedemos directamente a la estructura de pedidos
    return usuario


def obtener_usuario(usuario_id: str) -> Optional[Dict]:
    return usuarios_db.get(usuario_id)


def listar_usuarios() -> List[Dict]:
    return list(usuarios_db.values())


def actualizar_usuario(usuario_id: str, **kwargs) -> Optional[Dict]:
    usuario = usuarios_db.get(usuario_id)
    if not usuario:
        return None
    
    # ACOPLAMIENTO: verificamos emails en la misma función
    if "email" in kwargs:
        nuevo_email = kwargs["email"]
        if not validar_email(nuevo_email):
            raise ValueError("Email inválido")
        for u in usuarios_db.values():
            if u["email"] == nuevo_email and u["id"] != usuario_id:
                raise ValueError("El email ya está registrado")
        usuario["email"] = nuevo_email
    
    if "nombre" in kwargs:
        usuario["nombre"] = kwargs["nombre"]
    if "telefono" in kwargs:
        usuario["telefono"] = kwargs["telefono"]
    
    return usuario


# ============================================================================
# LÓGICA DE PEDIDOS (Mezclada con usuarios y pagos)
# ============================================================================

def crear_pedido(usuario_id: str, productos: List[Dict], direccion_envio: str) -> Dict:
    usuario = usuarios_db.get(usuario_id)
    if not usuario:
        raise ValueError("Usuario no encontrado")
    
    if not productos:
        raise ValueError("El pedido debe tener al menos un producto")
    
    total = 0
    for producto in productos:
        if producto.get("precio", 0) <= 0:
            raise ValueError("El precio del producto debe ser mayor a 0")
        total += producto["precio"] * producto.get("cantidad", 1)
    
    # ACOPLAMIENTO: acceso directo a la estructura de pagos
    # Suponemos que el pago es automático al crear el pedido
    estado_pago = "completado"
    if total > 1000:
        estado_pago = "pendiente"
    
    # También aquí accedemos a la base de datos de pagos directamente
    pago_id = generar_id()
    pago = {
        "id": pago_id,
        "pedido_id": None,  # Se actualizará después
        "monto": total,
        "estado": estado_pago,
        "metodo": "tarjeta",
        "fecha": datetime.now()
    }
    pagos_db[pago_id] = pago
    
    pedido = {
        "id": generar_id(),
        "usuario_id": usuario_id,
        "productos": productos,
        "total": total,
        "direccion_envio": direccion_envio,
        "estado": "confirmado" if estado_pago == "completado" else "pendiente_pago",
        "fecha_creacion": datetime.now(),
        "pago_id": pago_id
    }
    
    # ACOPLAMIENTO: actualización directa de la lista del usuario
    pedido["pedido_id"] = pedido["id"]
    pago["pedido_id"] = pedido["id"]
    
    pedidos_db[pedido["id"]] = pedido
    usuario["pedidos"].append(pedido["id"])
    
    return pedido


def obtener_pedido(pedido_id: str) -> Optional[Dict]:
    return pedidos_db.get(pedido_id)


def listar_pedidos(usuario_id: Optional[str] = None) -> List[Dict]:
    if usuario_id:
        return [p for p in pedidos_db.values() if p["usuario_id"] == usuario_id]
    return list(pedidos_db.values())


def cancelar_pedido(pedido_id: str) -> Optional[Dict]:
    pedido = pedidos_db.get(pedido_id)
    if not pedido:
        return None
    
    if pedido["estado"] == "enviado":
        raise ValueError("No se puede cancelar un pedido ya enviado")
    
    pedido["estado"] = "cancelado"
    
    # ACOPLAMIENTO: cancelación directa del pago asociado
    pago_id = pedido.get("pago_id")
    if pago_id and pago_id in pagos_db:
        pagos_db[pago_id]["estado"] = "reembolsado"
    
    return pedido


# ============================================================================
# LÓGICA DE PAGOS (Totalmente ACOPLADA con pedidos y usuarios)
# ============================================================================

def procesar_pago(pedido_id: str, metodo_pago: str = "tarjeta") -> Dict:
    pedido = pedidos_db.get(pedido_id)
    if not pedido:
        raise ValueError("Pedido no encontrado")
    
    if pedido["estado"] == "cancelado":
        raise ValueError("No se puede pagar un pedido cancelado")
    
    if pedido["estado"] == "enviado":
        raise ValueError("El pedido ya fue enviado")
    
    # ACOPLAMIENTO: accedemos directamente a pagos_db
    pago_id = pedido.get("pago_id")
    if not pago_id or pago_id not in pagos_db:
        raise ValueError("Pago no encontrado")
    
    pago = pagos_db[pago_id]
    
    # Lógica de validación de pago mezclada
    if metodo_pago == "tarjeta":
        pago["metodo"] = "tarjeta"
        pago["estado"] = "completado"
    elif metodo_pago == "efectivo":
        pago["metodo"] = "efectivo"
        pago["estado"] = "completado"
    elif metodo_pago == "transferencia":
        pago["metodo"] = "transferencia"
        pago["estado"] = "completado"
    else:
        raise ValueError("Método de pago no válido")
    
    # ACOPLAMIENTO: actualizamos estado del pedido directamente
    if pago["estado"] == "completado":
        pedido["estado"] = "confirmado"
    
    pago["fecha_procesamiento"] = datetime.now()
    
    return pago


def obtener_pago(pago_id: str) -> Optional[Dict]:
    return pagos_db.get(pago_id)


def reembolsar_pago(pago_id: str) -> Optional[Dict]:
    pago = pagos_db.get(pago_id)
    if not pago:
        return None
    
    if pago["estado"] != "completado":
        raise ValueError("Solo se pueden reembolsar pagos completados")
    
    pago["estado"] = "reembolsado"
    
    # ACOPLAMIENTO: búsqueda del pedido asociado para actualizarlo
    pedido_asociado = None
    for pedido in pedidos_db.values():
        if pedido.get("pago_id") == pago_id:
            pedido_asociado = pedido
            break
    
    if pedido_asociado and pedido_asociado["estado"] != "cancelado":
        pedido_asociado["estado"] = "cancelado"
    
    return pago


def generar_reporte_ventas(fecha_inicio: datetime, fecha_fin: datetime) -> Dict:
    total_ventas = 0
    total_pedidos = 0
    pagos_completados = 0
    pagos_reembolsados = 0
    
    # ACOPLAMIENTO: iteración directa sobre ambas bases de datos
    for pago in pagos_db.values():
        if fecha_inicio <= pago.get("fecha", datetime.min) <= fecha_fin:
            if pago["estado"] == "completado":
                total_ventas += pago["monto"]
                pagos_completados += 1
            elif pago["estado"] == "reembolsado":
                pagos_reembolsados += 1
    
    for pedido in pedidos_db.values():
        if fecha_inicio <= pedido.get("fecha_creacion", datetime.min) <= fecha_fin:
            total_pedidos += 1
    
    return {
        "total_ventas": total_ventas,
        "total_pedidos": total_pedidos,
        "pagos_completados": pagos_completados,
        "pagos_reembolsados": pagos_reembolsados,
        "ganancia_neta": total_ventas,
        "periodo": f"{fecha_inicio} - {fecha_fin}"
    }


# ============================================================================
# INTERFAZ DE CONSOLA (Todo mezclado)
# ============================================================================

def menu_principal():
    while True:
        print("\n" + "=" * 50)
        print("SISTEMA DE GESTIÓN - MONOLITO ACOPLADO")
        print("=" * 50)
        print("1. Gestionar Usuarios")
        print("2. Gestionar Pedidos")
        print("3. Gestionar Pagos")
        print("4. Reportes")
        print("5. Salir")
        
        opcion = input("\nSeleccione una opción: ")
        
        if opcion == "1":
            menu_usuarios()
        elif opcion == "2":
            menu_pedidos()
        elif opcion == "3":
            menu_pagos()
        elif opcion == "4":
            menu_reportes()
        elif opcion == "5":
            print("¡Hasta luego!")
            break
        else:
            print("Opción no válida")


def menu_usuarios():
    while True:
        print("\n--- Gestión de Usuarios ---")
        print("1. Crear usuario")
        print("2. Listar usuarios")
        print("3. Ver usuario")
        print("4. Actualizar usuario")
        print("5. Volver")
        
        opcion = input("Seleccione: ")
        
        if opcion == "1":
            nombre = input("Nombre: ")
            email = input("Email: ")
            telefono = input("Teléfono (opcional): ")
            try:
                usuario = crear_usuario(nombre, email, telefono)
                print(f"[OK] Usuario creado: {usuario['id']}")
            except ValueError as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "2":
            usuarios = listar_usuarios()
            if usuarios:
                for u in usuarios:
                    print(f"- ID: {u['id']}")
                    print(f"  Nombre: {u['nombre']}")
                    print(f"  Email: {u['email']}")
                    print(f"  Pedidos: {len(u['pedidos'])}")
                    print()
            else:
                print("No hay usuarios registrados")
        
        elif opcion == "3":
            usuario_id = input("ID del usuario: ")
            usuario = obtener_usuario(usuario_id)
            if usuario:
                print(f"Nombre: {usuario['nombre']}")
                print(f"Email: {usuario['email']}")
                print(f"Pedidos: {len(usuario['pedidos'])}")
            else:
                print("Usuario no encontrado")
        
        elif opcion == "4":
            usuario_id = input("ID del usuario: ")
            nombre = input("Nuevo nombre (Enter para omitir): ")
            email = input("Nuevo email (Enter para omitir): ")
            kwargs = {}
            if nombre:
                kwargs["nombre"] = nombre
            if email:
                kwargs["email"] = email
            try:
                actualizar_usuario(usuario_id, **kwargs)
                print("[OK] Usuario actualizado")
            except ValueError as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "5":
            break


def menu_pedidos():
    while True:
        print("\n--- Gestión de Pedidos ---")
        print("1. Crear pedido")
        print("2. Listar pedidos")
        print("3. Ver pedido")
        print("4. Cancelar pedido")
        print("5. Volver")
        
        opcion = input("Seleccione: ")
        
        if opcion == "1":
            usuario_id = input("ID del usuario: ")
            direccion = input("Dirección de envío: ")
            print("Productos (separados por coma, formato: nombre:precio:cantidad)")
            productos_input = input("Productos: ")
            
            productos = []
            for prod in productos_input.split(","):
                parts = prod.strip().split(":")
                if len(parts) >= 2:
                    productos.append({
                        "nombre": parts[0],
                        "precio": float(parts[1]),
                        "cantidad": int(parts[2]) if len(parts) > 2 else 1
                    })
            
            try:
                pedido = crear_pedido(usuario_id, productos, direccion)
                print(f"[OK] Pedido creado: {pedido['id']}")
                print(f"  Total: ${pedido['total']}")
                print(f"  Estado: {pedido['estado']}")
            except ValueError as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "2":
            usuario_id = input("Filtrar por usuario (Enter para todos): ")
            pedidos = listar_pedidos(usuario_id if usuario_id else None)
            for p in pedidos:
                print(f"- Pedido {p['id'][:8]}... | Total: ${p['total']} | Estado: {p['estado']}")
        
        elif opcion == "3":
            pedido_id = input("ID del pedido: ")
            pedido = obtener_pedido(pedido_id)
            if pedido:
                print(f"Usuario: {pedido['usuario_id']}")
                print(f"Total: ${pedido['total']}")
                print(f"Estado: {pedido['estado']}")
                print(f"Productos: {pedido['productos']}")
            else:
                print("Pedido no encontrado")
        
        elif opcion == "4":
            pedido_id = input("ID del pedido: ")
            try:
                cancelar_pedido(pedido_id)
                print("[OK] Pedido cancelado")
            except ValueError as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "5":
            break


def menu_pagos():
    while True:
        print("\n--- Gestión de Pagos ---")
        print("1. Procesar pago")
        print("2. Ver pago")
        print("3. Reembolsar pago")
        print("4. Volver")
        
        opcion = input("Seleccione: ")
        
        if opcion == "1":
            pedido_id = input("ID del pedido: ")
            metodo = input("Método (tarjeta/efectivo/transferencia): ")
            try:
                pago = procesar_pago(pedido_id, metodo)
                print(f"[OK] Pago procesado: {pago['id']}")
                print(f"  Estado: {pago['estado']}")
            except ValueError as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "2":
            pago_id = input("ID del pago: ")
            pago = obtener_pago(pago_id)
            if pago:
                print(f"Monto: ${pago['monto']}")
                print(f"Estado: {pago['estado']}")
                print(f"Método: {pago['metodo']}")
            else:
                print("Pago no encontrado")
        
        elif opcion == "3":
            pago_id = input("ID del pago: ")
            try:
                reembolsar_pago(pago_id)
                print("[OK] Pago reembolsado")
            except ValueError as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "4":
            break


def menu_reportes():
    print("\n--- Reportes ---")
    
    # Mostrar resumen general (sin filtro de fechas para simplificar)
    total_ventas = 0
    total_pedidos = 0
    pagos_completados = 0
    pagos_reembolsados = 0
    
    for pago in pagos_db.values():
        if pago["estado"] == "completado":
            total_ventas += pago["monto"]
            pagos_completados += 1
        elif pago["estado"] == "reembolsado":
            pagos_reembolsados += 1
    
    total_pedidos = len(pedidos_db)
    
    print(f"\nTotal Ventas: ${total_ventas}")
    print(f"Total Pedidos: {total_pedidos}")
    print(f"Pagos Completados: {pagos_completados}")
    print(f"Pagos Reembolsados: {pagos_reembolsados}")


# ============================================================================
# EJECUCIÓN PRINCIPAL
# ============================================================================

if __name__ == "__main__":
    print("=" * 50)
    print("MONOLITO ACOPLADO - Sistema de Gestión")
    print("=" * 50)
    print("\n[ADVERTENCIA] Este sistema tiene alto acoplamiento")
    print("   Toda la lógica está en un solo archivo.")
    
    if len(usuarios_db) == 0:
        print("\nCreando datos de prueba...")
        u1 = crear_usuario("Juan Pérez", "juan@email.com", "123456789")
        u2 = crear_usuario("María García", "maria@email.com", "987654321")
        
        p1 = crear_pedido(u1["id"], [
            {"nombre": "Laptop", "precio": 1500, "cantidad": 1}
        ], "Calle Principal 123")
        
        p2 = crear_pedido(u2["id"], [
            {"nombre": "Mouse", "precio": 50, "cantidad": 2},
            {"nombre": "Teclado", "precio": 100, "cantidad": 1}
        ], "Avenida Central 456")
        
        # Procesar pagos de los pedidos creados
        try:
            procesar_pago(p1["id"], "tarjeta")
            procesar_pago(p2["id"], "transferencia")
        except:
            pass
        
        print(f"[OK] Datos de prueba creados")
        print(f"  - 2 usuarios")
        print(f"  - 2 pedidos")
        print(f"  - 2 pagos procesados")
    
    menu_principal()
