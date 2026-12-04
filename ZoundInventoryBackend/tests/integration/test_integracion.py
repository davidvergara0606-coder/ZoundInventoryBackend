def test_registro_de_dos_usuarios_se_guardan_por_separado(
    client, datos_usuario, buscar_usuario
):
    ana = datos_usuario()
    luis = datos_usuario(
        primer_nombre="Luis",
        documento="1002",
        correo="luis@zound.com",
        id_rol=2,
    )

    respuesta_ana = client.post("/auth/registro", json=ana)
    respuesta_luis = client.post("/auth/registro", json=luis)

    assert respuesta_ana.status_code == 201
    assert respuesta_luis.status_code == 201

    guardada_ana = buscar_usuario("1001")
    guardado_luis = buscar_usuario("1002")
    assert guardada_ana["correo"] == "ana@zound.com"
    assert guardada_ana["id_rol"] == 1
    assert guardado_luis["correo"] == "luis@zound.com"
    assert guardado_luis["id_rol"] == 2


def test_registro_fallido_se_puede_corregir(client, datos_usuario, buscar_usuario):
    datos = datos_usuario()
    sin_clave = datos_usuario()
    del sin_clave["password"]

    # Primer intento: falla y no debe guardar nada
    respuesta = client.post("/auth/registro", json=sin_clave)
    assert respuesta.status_code == 400
    assert buscar_usuario(datos["documento"]) is None

    # Segundo intento: con los datos completos sí se guarda
    respuesta = client.post("/auth/registro", json=datos)
    assert respuesta.status_code == 201
    assert buscar_usuario(datos["documento"]) is not None


def test_flujo_registro_y_login_usuario(client, datos_usuario, buscar_usuario):
    datos = datos_usuario(
        primer_nombre="Carlos",
        documento="2005",
        correo="carlos@zound.com",
        password="MiClave123",
        id_rol=2,
    )

    resp_registro = client.post("/auth/registro", json=datos)
    assert resp_registro.status_code == 201
    assert resp_registro.json == {"mensaje": "Usuario creado exitosamente"}

    guardado = buscar_usuario("2005")
    assert guardado is not None
    assert guardado["correo"] == "carlos@zound.com"
    assert guardado["id_rol"] == 2

    resp_login = client.post(
        "/auth/login",
        json={"documento": "2005", "password": "MiClave123"},
    )
    assert resp_login.status_code == 200
    assert resp_login.json == {
        "mensaje": "Login exitoso",
        "id": "2005",
        "usuario": "Carlos",
        "id_rol": "2",
    }
