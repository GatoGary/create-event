# src/app.py
__version__ = "1.0.0"

# ... resto de tu código
import sys
import requests
import re

from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QLineEdit, QHBoxLayout, QPlainTextEdit,
    QComboBox, QFormLayout, QMessageBox, QCheckBox, QTabWidget,
    QGridLayout 
)
from PySide6.QtCore import Qt

# ==================== ESTILOS VISUALES (QSS) ====================
ESTILO_OSCURO = """
QWidget {
    background-color: #000000;
    color: #E0E0E0;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}

/* --- Pestañas --- */
QTabWidget::pane {
    border: 1px solid #FFAA00;
    border-radius: 8px;
    background-color: #000000;
    margin-top: -1px;
}
QTabBar::tab {
    background-color: #000000;
    color: #FFAA00;
    border: 1px solid #FFAA00;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    padding: 10px 20px;
    margin-right: 4px;
}
QTabBar::tab:selected {
    background-color: #FFAA00;
    color: #000000;
    font-weight: bold;
}
QTabBar::tab:hover:!selected {
    background-color: #332200;
}

/* --- Botones --- */
QPushButton {
    background-color: #000000;
    color: #FFAA00;
    border: 2px solid #FFAA00;
    border-radius: 15px;
    padding: 8px 15px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #FFAA00;
    color: #000000;
}
QPushButton:pressed {
    background-color: #CC8800;
    border-color: #CC8800;
}
QPushButton:checked {
    background-color: #FFAA00;
    color: #000000;
}

/* --- Entradas de texto y Combos --- */
QLineEdit, QComboBox, QPlainTextEdit {
    background-color: #000000;
    border: 1px solid #000000;
    border-radius: 6px;
    padding: 6px;
    color: #FFFFFF;
}
QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus {
    border: 1px solid #FFAA00;
    background-color: #000000;
}

/* --- CheckBox --- */
QCheckBox {
    spacing: 8px;
    font-weight: bold;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #FFAA00;
    border-radius: 4px;
    background-color: #2C2C2C;
}
QCheckBox::indicator:checked {
    background-color: #FFAA00;
    image: url(); 
}
"""

# ==================== PESTAÑA 1: GENERADOR MANUAL ETS2 ====================
class TabManualETS2(QWidget):
    def __init__(self):
        super().__init__()
        self.dlcs_seleccionados = set()
        
        # Definimos las listas de DLCs para cada juego
        self.dlcs_ets2 = [
            "Beyond the Baltic Sea", "Going East!", "Iberia", "Italia",
            "Nordic Horizons", "Road to the Black Sea", "Scandinavia",
            "Vive la France!", "West Balkans", "Greece"
        ]
        self.dlcs_ats = [
            "Nuevo México", "Oregón", "Washington", "Utah", "Idaho", 
            "Colorado", "Montana", "Texas", "Oklahoma", "Kansas", 
            "Nebraska", "Arkansas", "Misuri", "Iowa", "Luisiana"
        ]
        
        self.init_ui()

    def init_ui(self):
        self.juego = QComboBox()
        self.juego.addItems(["Euro Truck Simulator 2", "American Truck Simulator"])
        
        # Conectamos el cambio de juego a la función que actualiza los DLCs
        self.juego.currentTextChanged.connect(self.actualizar_dlcs)

        self.tematica = QComboBox()
        self.tematica.addItems(["SunRise", "Tuning", "Special Transport", "Golden Edition"])

        self.servidor = QComboBox()
        self.servidor.addItems([
            "US Simulacion", "Simulacion 1", "Simulacion 2",
            "Arcade", "Promods", "Servidor SCS"
        ])

        # Campos de texto
        self.edit_inicio = QLineEdit()
        self.edit_inicio.setPlaceholderText("Calais")
        self.edit_zona_carga = QLineEdit()
        self.edit_zona_carga.setPlaceholderText("Trameri")
        self.edit_llegada = QLineEdit()
        self.edit_llegada.setPlaceholderText("Duisburg")
        self.edit_empresa = QLineEdit()
        self.edit_empresa.setPlaceholderText("LKW")
        self.edit_trailer = QComboBox()
        self.edit_trailer.addItems(["Tautliner", "Refrigerado", "Volquete", "Portacontenedor", "Ganado", "Combustible",
                                     "Plataforma Baja", "Cama Baja", "Plataforma de acero", "Silo Doble", "Silo Triple", 
                                     "Refrigerado Doble", "Refrigerado Bitren", "Forestal Doble", "Forestal Bitren", 
                                     "Volteo Lateral Con Grua", "Volteo Lateral Con Grua Bitren", "Tauliner Doble", 
                                     "Tauliner con Logo TMP","Portacontenedor Bitren", "Portacontenedor Doble"])
        self.edit_carga = QLineEdit()
        self.edit_carga.setPlaceholderText("Flores Cortadas")
        self.edit_ruta = QLineEdit()
        self.edit_ruta.setPlaceholderText("5")
        self.edit_notas = QLineEdit()
        self.edit_notas.setPlaceholderText("manejar con precaucion")

        # Layout en cuadrícula para los DLCs (Sustituye a los dlc_layout1 y 2)
        self.dlc_layout = QGridLayout()
        self.botones_dlc = {}

        self.btn_generar = QPushButton("Generar Evento")
        self.btn_copiar = QPushButton("Copiar al Portapapeles")

        self.texto = QPlainTextEdit()
        self.texto.setPlaceholderText("El evento generado aparecerá aquí...")

        # Formularios
        form1 = QFormLayout()
        form1.addRow("Juego:", self.juego)
        form1.addRow("Servidor:", self.servidor)
        form1.addRow("Temática:", self.tematica)

        form2 = QFormLayout()
        form2.addRow("Ciudad de Inicio:", self.edit_inicio)
        form2.addRow("Zona de carga:", self.edit_zona_carga)
        form2.addRow("Ciudad de Destino:", self.edit_llegada)
        form2.addRow("Empresa:", self.edit_empresa)
        form2.addRow("Tráiler:", self.edit_trailer)
        form2.addRow("Carga:", self.edit_carga)
        form2.addRow("Ruta (+puntos):", self.edit_ruta)
        form2.addRow("Notas:", self.edit_notas)

        # Layout principal de la pestaña
        main_layout = QVBoxLayout()
        main_layout.addLayout(form1)
        main_layout.addLayout(self.dlc_layout) # Agregamos el grid layout de DLCs
        main_layout.addLayout(form2)
        main_layout.addWidget(self.btn_generar)
        main_layout.addWidget(self.texto)
        main_layout.addWidget(self.btn_copiar)

        self.setLayout(main_layout)

        # Conexiones
        self.btn_generar.clicked.connect(self.generar_evento)
        self.btn_copiar.clicked.connect(self.copiar_texto)
        
        # Generar los botones por primera vez
        self.actualizar_dlcs(self.juego.currentText())

    # NUEVA FUNCIÓN: Actualiza los botones dependiendo del juego
    def actualizar_dlcs(self, juego_seleccionado):
        # 1. Limpiar el layout actual y eliminar botones viejos
        for i in reversed(range(self.dlc_layout.count())): 
            widget = self.dlc_layout.itemAt(i).widget()
            if widget is not None:
                widget.deleteLater()
        
        self.botones_dlc.clear()
        self.dlcs_seleccionados.clear()

        # 2. Elegir la lista de DLCs correspondiente
        if juego_seleccionado == "Euro Truck Simulator 2":
            dlcs = self.dlcs_ets2
        else:
            dlcs = self.dlcs_ats

        # 3. Crear los nuevos botones y acomodarlos en el Grid Layout (5 columnas máx)
        columnas_maximas = 5
        for i, nombre in enumerate(dlcs):
            btn = QPushButton(nombre)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, n=nombre: self.toggle_dlc(n))
            self.botones_dlc[nombre] = btn
            
            fila = i // columnas_maximas
            columna = i % columnas_maximas
            self.dlc_layout.addWidget(btn, fila, columna)

    def toggle_dlc(self, nombre: str):
        if nombre in self.dlcs_seleccionados:
            self.dlcs_seleccionados.remove(nombre)
        else:
            self.dlcs_seleccionados.add(nombre)

    def generar_evento(self):
        juego = self.juego.currentText()
        server = self.servidor.currentText()
        tema = self.tematica.currentText()
        notas = self.edit_notas.text().strip()

        dlcs_str = ", ".join(sorted(self.dlcs_seleccionados)) if self.dlcs_seleccionados else "Ninguno"
        dlc_texto = f"[{dlcs_str}](https://www.reddit.com/r/trucksim/comments/1p9rnfw/ets_2_v157_full_map/?tl=es-419)" if dlcs_str != "Ninguno" else "Ninguno"

        if tema == "SunRise":
            camion = "Cualquiera | [pintura sunrise en camión](https://imgur.com/a/pintura-sunrise-en-camion-sade-en-trailer-4vhRhlM)"
            remolque = f"{self.edit_trailer.currentText()} | https://discord.com/channels/982136816855576577/1141122311622234293/1353126099470651414"
        elif tema == "Tuning":
            camion = "Cualquiera | Con su mejor pintura"
            remolque = f"{self.edit_trailer.currentText()} | https://discord.com/channels/982136816855576577/1141122311622234293/1353126099470651414"
        elif tema == "Special Transport":
            camion = "Cualquiera | Heavy Cargo - https://discord.com/channels/982136816855576577/1141122311622234293/1353126099470651414"
            remolque = f"{self.edit_trailer.currentText()} | https://discord.com/channels/982136816855576577/1141122311622234293/1353126099470651414"
            notas = "Camión de 3 ejes (8x4) pintura Heavy Duty Universal" if not notas else notas + " | Camión de 3 ejes (8x4)"
        elif tema == "Golden Edition":
            camion = "[Mercedes Actros - Pintura: Vision](https://imgur.com/uxkDCT6)"
            remolque = "[Aislado - Pintura: Canopy](https://imgur.com/uxkDCT6)"
        else:
            camion = tema
            remolque = self.edit_trailer.currentText()

        texto = (
            "⚠️ Estar con media hora de anticipación ⏲️\n"
            "⚠️ Desactivar balizas, consumo realista, lluvia 🌧️\n"
            "⚠️ Marcar ruta y cargar tanque ⛽\n"
            "⚠️ [Crear o copiar la carga](https://www.youtube.com/watch?v=PeQQwRzlG40)\n\n"
            f"🚛 Juego: {juego}\n"
            f"🕹️ Server: {server}\n"
            f"❗ DLC: {dlc_texto}\n"
            f"🛰️ Ciudad: {self.edit_inicio.text()}\n"
            f"📦 Zona de carga y salida: {self.edit_zona_carga.text()}\n"
            f"🏁 Destino: {self.edit_llegada.text()} | {self.edit_empresa.text()}\n"
            f"🏭 Camión a utilizar: {camion}\n"
            f"🔧 Tráiler: {remolque}\n"
            f"⚙️ Carga: {self.edit_carga.text()}\n"
            f"🛣️ Ruta: La mejor +{self.edit_ruta.text()} puntos\n"
        )

        if notas:
            texto += f"📝 Notas: {notas}"

        self.texto.setPlainText(texto)

    def copiar_texto(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.texto.toPlainText())
        QMessageBox.information(self, "Copiado", "El texto se ha copiado al portapapeles.")


# ==================== PESTAÑA 2: GENERADOR API TRUCKERSMP ====================
class TabAPITruckersMP(QWidget):
    def __init__(self):
        super().__init__()
        self.evento = {}
        self.init_ui()

    def init_ui(self):
        self.enlace = QLineEdit()
        self.enlace.setPlaceholderText("https://truckersmp.com/events/33223 o solo el ID")

        self.tematica = QComboBox()
        self.tematica.addItems(["SunRise", "Golden Edition"])

        self.check_sin_datos = QCheckBox("Evento sin datos")
        self.check_sin_datos.setChecked(False)

        self.remolque_input = QComboBox()
        self.remolque_input.addItems(["Tautliner", "Refrigerado", "Volquete", "Portacontenedor", "Ganado", "Combustible",
                                     "Plataforma Baja", "Cama Baja", "Plataforma de acero", "Silo Doble", "Silo Triple", 
                                     "Refrigerado Doble", "Refrigerado Bitren", "Forestal Doble", "Forestal Bitren", 
                                     "Volteo Lateral Con Grua", "Volteo Lateral Con Grua Bitren", "Tauliner Doble", 
                                     "Tauliner con Logo TMP","Portacontenedor Bitren", "Portacontenedor Doble"])

        self.carga_input = QLineEdit()
        self.carga_input.setPlaceholderText("Alimentos")

        self.zona_carga_input = QLineEdit()
        self.zona_carga_input.setPlaceholderText("Tradeaux")

        self.slot_input = QLineEdit()
        self.slot_input.setPlaceholderText("#3")

        self.empresa_slot_input = QLineEdit()
        self.empresa_slot_input.setPlaceholderText("Tradeaux")

        self.referencia_input = QLineEdit()
        self.referencia_input.setPlaceholderText("https://imgur.com/9Td0ooq")

        self.ruta_input = QLineEdit()
        self.ruta_input.setPlaceholderText("5")

        self.notas_input = QLineEdit()
        self.notas_input.setPlaceholderText("Manejar con precaución")

        self.texto = QPlainTextEdit()
        self.texto.setPlaceholderText("El texto generado aparecerá aquí...")

        self.btn_cargar = QPushButton("Cargar Evento")
        self.btn_copiar = QPushButton("Copiar al Portapapeles")

        main_layout = QVBoxLayout()

        h_enlace = QHBoxLayout()
        h_enlace.addWidget(QLabel("Enlace/ID del evento:"))
        h_enlace.addWidget(self.enlace)
        main_layout.addLayout(h_enlace)

        main_layout.addWidget(self.tematica)
        main_layout.addWidget(self.check_sin_datos)

        self.form_layout = QFormLayout()
        self.form_layout.addRow("Tráiler:", self.remolque_input)
        self.form_layout.addRow("Carga:", self.carga_input)
        self.form_layout.addRow("Zona de carga:", self.zona_carga_input)
        self.form_layout.addRow("Slot:", self.slot_input)
        self.form_layout.addRow("Empresa de salida:", self.empresa_slot_input)
        self.form_layout.addRow("Imagen de referencia:", self.referencia_input)
        self.form_layout.addRow("Ruta (+puntos):", self.ruta_input)
        self.form_layout.addRow("Notas:", self.notas_input)

        main_layout.addLayout(self.form_layout)
        main_layout.addWidget(self.btn_cargar)
        main_layout.addWidget(self.texto)
        main_layout.addWidget(self.btn_copiar)

        self.setLayout(main_layout)

        self.check_sin_datos.toggled.connect(self.toggle_campos)
        self.btn_cargar.clicked.connect(self.cargar_y_generar)
        self.btn_copiar.clicked.connect(self.copiar_texto)

        self.toggle_campos(False)

    def obtener_id_evento(self, texto: str) -> str | None:
        texto = texto.strip()
        if texto.isdigit():
            return texto
        match = re.search(r"/events/(\d+)", texto)
        return match.group(1) if match else None

    def toggle_campos(self, checked: bool):
        visible = not checked
        filas_a_ocultar = [2, 3, 4, 5]

        for row in range(self.form_layout.rowCount()):
            label_item = self.form_layout.itemAt(row, QFormLayout.LabelRole)
            field_item = self.form_layout.itemAt(row, QFormLayout.FieldRole)

            if row in filas_a_ocultar:
                if label_item and label_item.widget():
                    label_item.widget().setVisible(visible)
                if field_item and field_item.widget():
                    field_item.widget().setVisible(visible)

    def cargar_evento(self) -> bool:
        texto = self.enlace.text().strip()
        evento_id = self.obtener_id_evento(texto)

        if not evento_id:
            QMessageBox.warning(self, "Error", "Ingrese un enlace o ID válido de TruckersMP.")
            return False

        url = f"https://api.truckersmp.com/v2/events/{evento_id}"

        try:
            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                QMessageBox.warning(self, "Error", f"Error de API: {response.status_code}")
                return False

            self.evento = response.json().get("response", {})
            QMessageBox.information(self, "Evento cargado", self.evento.get("name", "Sin nombre"))
            return True

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return False

    def generar_texto(self):
        if not self.evento:
            QMessageBox.warning(self, "Error", "Primero cargue un evento.")
            return

        juego = self.evento.get("game", "")
        juego = "Euro Truck Simulator 2" if juego == "ETS2" else "American Truck Simulator" if juego == "ATS" else juego

        servidor = self.evento.get("server", {}).get("name", "Por determinar")
        if servidor == "To be determined":
            servidor = "Por determinar"

        ciudad_salida = self.evento.get("departure", {}).get("city", "No especificado")
        destino = self.evento.get("arrive", {}).get("city", "No especificado")
        empresa_destino = self.evento.get("arrive", {}).get("location", "No especificado")

        dlcs = ", ".join(self.evento.get("dlcs", [])) or "Ninguno"
        dlc_texto = f"[{dlcs}](https://www.reddit.com/r/trucksim/comments/1p9rnfw/ets_2_v157_full_map/?tl=es-419)" if dlcs != "Ninguno" else "Ninguno"

        tema = self.tematica.currentText()
        if juego == "Euro Truck Simulator 2":
            trailer_texto = self.remolque_input.currentText()
            trailer_texto = f"{trailer_texto} | https://discord.com/channels/982136816855576577/1141122311622234293/1353126099470651414"
        elif juego == "American Truck Simulator":
            trailer_texto = self.remolque_input.currentText() # <- CORREGIDO a currentText para consistencia
            trailer_texto = f"{trailer_texto} | https://discord.com/channels/982136816855576577/1141124922173825124/1269450065852891177"
            
        if tema == "Golden Edition":
            camion = "[Mercedes Actros - Pintura: Vision](https://imgur.com/9Td0ooq)"
            trailer_final = "[Aislado - Pintura: Canopy](https://imgur.com/A3OBd29)"
        elif tema == "SunRise":
            if juego == "Euro Truck Simulator 2":
                camion = "Cualquiera | [Pintura sunrise en camión](https://imgur.com/a/pintura-sunrise-en-camion-sade-en-trailer-4vhRhlM)"
                trailer_final = trailer_texto
            elif juego == "American Truck Simulator":
                camion = "Cualquiera | [Pintura los andes en camión](https://media.discordapp.net/attachments/1102226615246794823/1141125748585930832/20230813222121_1.jpg?ex=6a4ccaeb&is=6a4b796b&hm=ea34d78a892fd9498e777740219d2135ba10dbafa76f723106b9da6fdf0c6ccc&=&format=webp&width=1521&height=856)"
                trailer_final = trailer_texto
        else:
            camion = tema
            trailer_final = trailer_texto

        slot = self.slot_input.text().strip()
        empresa_slot = self.empresa_slot_input.text().strip()
        referencia = self.referencia_input.text().strip()

        zona_salida = f"[slot {slot or '??'} - {empresa_slot or '??'}]({referencia})" if (slot or empresa_slot or referencia) else "A espera de asignación"
        zona_carga = self.zona_carga_input.text().strip() or "A espera de asignación"

        texto = (
            "⚠️ Estar con media hora de anticipación ⏲️\n"
            "⚠️ Desactivar balizas, consumo realista, lluvia 🌧️\n"
            "⚠️ Marcar ruta y cargar tanque ⛽\n"
            "⚠️ [Crear o copiar la carga](https://www.youtube.com/watch?v=PeQQwRzlG40)\n\n"
            f":loudspeaker: [Información de Convoy]({self.enlace.text().strip()})\n"
            f"🚛 Juego: {juego}\n"
            f"🕹️ Server: {servidor}\n"
            f"❗ DLC: {dlc_texto}\n"
            f"🛰️ Ciudad: {ciudad_salida}\n"
            f"📦 Zona de carga: {zona_carga}\n"
            f"🅿️ Zona de salida: {zona_salida}\n"
            f"🏁 Destino: {destino} | {empresa_destino}\n"
            f"🏭 Camión a utilizar: {camion}\n"
            f"🔧 Tráiler: {trailer_final}\n"
            f"⚙️ Carga: {self.carga_input.text().strip()}\n"
            f"🛣️ Ruta: La mejor +{self.ruta_input.text().strip()} puntos\n"
            f"⚠️ [Dar asistencia en Truckers MP]({self.enlace.text().strip()})"
        )

        if notas := self.notas_input.text().strip():
            texto += f"\n📝 Notas: {notas}"

        self.texto.setPlainText(texto)

    def cargar_y_generar(self):
        if self.cargar_evento():
            self.generar_texto()

    def copiar_texto(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.texto.toPlainText())
        QMessageBox.information(self, "Copiado", "Texto copiado al portapapeles.")


# ==================== APLICACIÓN PRINCIPAL ====================
class GeneradorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Suite de Eventos - Discord")
        self.resize(850, 750)
        self.setStyleSheet(ESTILO_OSCURO)

        # Crear el contenedor de pestañas
        self.tabs = QTabWidget()
        self.tab_manual = TabManualETS2()
        self.tab_api = TabAPITruckersMP()

        # Añadir las pestañas al widget principal
        self.tabs.addTab(self.tab_manual, "🚛 Generador Manual (ETS2)")
        self.tabs.addTab(self.tab_api, "🌐 Generador API (TruckersMP)")

        # Layout principal
        layout = QVBoxLayout(self)
        layout.addWidget(self.tabs)
        self.setLayout(layout)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    ventana = GeneradorApp()
    ventana.show()
    sys.exit(app.exec())