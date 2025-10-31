try:
    from PySide6 import QtCore, QtGui, QtWidgets
    from shiboken6 import wrapInstance
except:
    from PySide2 import QtCore, QtGui, QtWidgets
    from shiboken2 import wrapInstance

import maya.cmds as cmds
import maya.OpenMayaUI as omui
import random
import os

ICON_PATH = r"C:/Users/Acer/Documents/maya/2024/scripts/Final/icon"

def maya_main_window():
    ptr = omui.MQtUtil.mainWindow()
    return wrapInstance(int(ptr), QtWidgets.QWidget)

class SmartSceneToolDialog(QtWidgets.QDialog):
    def __init__(self, parent=maya_main_window()):
        super().__init__(parent)
        self.setWindowTitle("Smart Scene Toolkit")
        self.resize(420, 450)
        self.setStyleSheet("background-color: #2E2E2E; color: white; font-family: Segoe UI;")

        self.mainLayout = QtWidgets.QVBoxLayout(self)
        self.stack = QtWidgets.QStackedWidget()
        self.mainLayout.addWidget(self.stack)

        # Create all pages
        self.menuPage = self.create_main_menu()
        self.cleanupPage = self.create_cleanup_page()
        self.randomizerPage = self.create_randomizer_page()
        self.materialPage = self.create_material_page()

        # Add to stack
        self.stack.addWidget(self.menuPage)
        self.stack.addWidget(self.cleanupPage)
        self.stack.addWidget(self.randomizerPage)
        self.stack.addWidget(self.materialPage)

        self.stack.setCurrentWidget(self.menuPage)

    def create_main_menu(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)

        title = QtWidgets.QLabel("✨ Smart Scene Toolkit ✨")
        title.setAlignment(QtCore.Qt.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #FFD700; margin: 15px;")
        layout.addWidget(title)

        grid = QtWidgets.QGridLayout()
        layout.addLayout(grid)

        # --- Create image buttons ---
        btn_cleanup = self.create_icon_button("cleanup.png", "Scene Cleanup")
        btn_random = self.create_icon_button("randomizer.png", "Randomizer")
        btn_material = self.create_icon_button("material.png", "Material Assigner")

        grid.addWidget(btn_cleanup, 0, 0)
        grid.addWidget(btn_random, 0, 1)
        grid.addWidget(btn_material, 1, 0, 1, 2)

        btn_cleanup.clicked.connect(lambda: self.stack.setCurrentWidget(self.cleanupPage))
        btn_random.clicked.connect(lambda: self.stack.setCurrentWidget(self.randomizerPage))
        btn_material.clicked.connect(lambda: self.stack.setCurrentWidget(self.materialPage))

        layout.addStretch()
        return page

    def create_icon_button(self, icon_file, text):
        icon_path = os.path.join(ICON_PATH, icon_file)
        btn = QtWidgets.QToolButton()
        btn.setIcon(QtGui.QIcon(icon_path))
        btn.setIconSize(QtCore.QSize(100, 100))
        btn.setText(text)
        btn.setToolButtonStyle(QtCore.Qt.ToolButtonTextUnderIcon)
        btn.setStyleSheet("""
            QToolButton {
                background-color: #3C3C3C;
                color: white;
                font-weight: bold;
                border-radius: 10px;
                padding: 8px;
            }
            QToolButton:hover { background-color: #CE3804; }
            QToolButton:pressed { background-color: #00C0BF; }
        """)
        return btn

    def create_cleanup_page(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)

        title = self.make_title("🧹 Scene Cleanup")
        layout.addWidget(title)

        self.chk_history = QtWidgets.QCheckBox("Delete History")
        self.chk_freeze = QtWidgets.QCheckBox("Freeze Transform")
        self.chk_center = QtWidgets.QCheckBox("Center Pivot")
        self.chk_unused = QtWidgets.QCheckBox("Delete Unused Nodes")

        for c in [self.chk_history, self.chk_freeze, self.chk_center, self.chk_unused]:
            layout.addWidget(c)

        btn_clean = QtWidgets.QPushButton("Clean Scene")
        btn_clean.setStyleSheet(self.button_style())
        btn_clean.clicked.connect(self.clean_scene)
        layout.addWidget(btn_clean)

        btn_back = self.back_button()
        layout.addWidget(btn_back)
        layout.addStretch()
        return page

    def clean_scene(self):
        sel = cmds.ls(sl=True)
        if not sel:
            sel = cmds.ls(geometry=True)
        for obj in sel:
            if self.chk_history.isChecked():
                cmds.delete(obj, ch=True)
            if self.chk_freeze.isChecked():
                cmds.makeIdentity(obj, apply=True, t=1, r=1, s=1, n=0)
            if self.chk_center.isChecked():
                cmds.xform(obj, cp=True)
        if self.chk_unused.isChecked():
            for t in ["unknown", "unknownDag", "displayLayer"]:
                for n in cmds.ls(type=t):
                    try: cmds.delete(n)
                    except: pass
        cmds.inViewMessage(amg="✅ Scene Cleaned!", pos="midCenter", fade=True)

    def create_randomizer_page(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QFormLayout(page)

        title = self.make_title("🎲 Object Randomizer")
        layout.addRow(title)

        self.spin_trans = QtWidgets.QDoubleSpinBox()
        self.spin_trans.setRange(0, 100)
        self.spin_trans.setValue(5)

        self.spin_rot = QtWidgets.QDoubleSpinBox()
        self.spin_rot.setRange(0, 360)
        self.spin_rot.setValue(45)

        self.spin_smin = QtWidgets.QDoubleSpinBox()
        self.spin_smin.setRange(0.1, 10)
        self.spin_smin.setValue(0.8)

        self.spin_smax = QtWidgets.QDoubleSpinBox()
        self.spin_smax.setRange(0.1, 10)
        self.spin_smax.setValue(1.2)

        btn_random = QtWidgets.QPushButton("Randomize Selected")
        btn_random.setStyleSheet(self.button_style())
        btn_random.clicked.connect(self.randomize_objects)

        btn_back = self.back_button()

        layout.addRow("Translate ±", self.spin_trans)
        layout.addRow("Rotate ±", self.spin_rot)
        layout.addRow("Scale Min", self.spin_smin)
        layout.addRow("Scale Max", self.spin_smax)
        layout.addRow(btn_random)
        layout.addRow(btn_back)
        return page

    def randomize_objects(self):
        sel = cmds.ls(sl=True)
        if not sel:
            cmds.warning("Please select something!")
            return
        t = self.spin_trans.value()
        r = self.spin_rot.value()
        smin = self.spin_smin.value()
        smax = self.spin_smax.value()
        for obj in sel:
            cmds.move(random.uniform(-t, t), random.uniform(-t, t), random.uniform(-t, t), obj, r=True)
            cmds.rotate(random.uniform(-r, r), random.uniform(-r, r), random.uniform(-r, r), obj, r=True)
            scale_val = random.uniform(smin, smax)
            cmds.scale(scale_val, scale_val, scale_val, obj, r=True)
        cmds.inViewMessage(amg="🎲 Randomized!", pos="midCenter", fade=True)

    def create_material_page(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)

        title = self.make_title("🎨 Material Assigner")
        layout.addWidget(title)

        self.combo_mat = QtWidgets.QComboBox()
        self.combo_mat.addItems(["lambert", "blinn", "phong", "aiStandardSurface"])

        self.btn_color = QtWidgets.QPushButton("Pick Color")
        self.btn_color.setStyleSheet(self.button_style())
        self.btn_color.clicked.connect(self.pick_color)
        self.color_val = (0.8, 0.8, 0.8)

        btn_assign = QtWidgets.QPushButton("Assign Material")
        btn_assign.setStyleSheet(self.button_style())
        btn_assign.clicked.connect(self.assign_material)

        btn_back = self.back_button()

        layout.addWidget(QtWidgets.QLabel("Material Type:"))
        layout.addWidget(self.combo_mat)
        layout.addWidget(self.btn_color)
        layout.addWidget(btn_assign)
        layout.addWidget(btn_back)
        layout.addStretch()
        return page

    def pick_color(self):
        color = QtWidgets.QColorDialog.getColor()
        if color.isValid():
            self.color_val = (color.redF(), color.greenF(), color.blueF())
            self.btn_color.setStyleSheet(f"background-color: rgb({color.red()},{color.green()},{color.blue()}); color:white;")

    def assign_material(self):
        sel = cmds.ls(sl=True)
        if not sel:
            cmds.warning("Please select objects.")
            return
        mat_type = self.combo_mat.currentText()
        color = self.color_val
        shader = cmds.shadingNode(mat_type, asShader=True, name=f"{mat_type}_MAT")
        sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=f"{shader}SG")
        cmds.connectAttr(shader + ".outColor", sg + ".surfaceShader", f=True)
        cmds.setAttr(shader + ".color", color[0], color[1], color[2], type="double3")
        cmds.sets(sel, e=True, forceElement=sg)
        cmds.inViewMessage(amg=f"🎨 Assigned {mat_type}", pos="midCenter", fade=True)

    def make_title(self, text):
        lbl = QtWidgets.QLabel(text)
        lbl.setAlignment(QtCore.Qt.AlignCenter)
        lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #FFD700; margin: 10px;")
        return lbl

    def button_style(self):
        return """
        QPushButton {
            background-color: #D95138;
            color: white;
            border-radius: 8px;
            font-weight: bold;
            padding: 6px;
        }
        QPushButton:hover { background-color: #FF7043; }
        QPushButton:pressed { background-color: #8B0000; }
        """

    def back_button(self):
        btn = QtWidgets.QPushButton("⬅ Back to Menu")
        btn.setStyleSheet("""
            QPushButton {
                background-color: #555;
                color: white;
                border-radius: 8px;
                padding: 5px;
            }
            QPushButton:hover { background-color: #777; }
        """)
        btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.menuPage))
        return btn

def run():
    global ui
    try:
        ui.close()
    except:
        pass

    ui = SmartSceneToolDialog()
    ui.show()

run()