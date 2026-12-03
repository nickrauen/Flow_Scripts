"""Painel local de limpeza pós-importação para o 3ds Max."""

from base64 import b64decode
from collections import defaultdict
from dataclasses import dataclass
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory

import pymxs
import qtmax

try:
    from PySide6 import QtCore, QtGui, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtGui, QtWidgets


rt = pymxs.runtime
WINDOW_NAME = "FlowImportOptimizationPreview"
FLOW_LOGO_PNG = "iVBORw0KGgoAAAANSUhEUgAAACwAAAAsCAYAAAAehFoBAAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAARbSURBVFhH3ZnPb9NmGMcDG9qJ/QnbZVfEYRIadE3sNBOatnGYNFG026SNaccdthPqNE2TOAwJJKYh7TZpiNJmddI4tbvGDbS0GqAWUQad0KAMKLQjDEioml/vnu8bp8TJGzuOsTvtK32V1H5/fPL4eZ/XdkP/O30wOPgCPvddndq+Z+RH3xxibEvjfO5FA4Q15YvoGS0X1kbKkXS86qdpjkqEHM2ml3qSwztDAwNbTRJnxc6OvyJlRvN8sLFfWOCmeeVJdbEedVv1poffiWhKRTiQT+7TFSYJjstG6pFtpHePDr0a0YOFBehcbpW9mY4Lz8uZdtB0UJoYLYg6+ekwgULfX1sQRhnpIY0rgy3pQb/w883I2Y+mM6zKkZnwPPd4omwBRimJZsdywsY+GdFEdPOlEoctV6tsXyYlbFsLZPywiVuTpCklYWMfHNVGWPKvGxy0WflSkX1yzmjtM6Xfff3EiW0cdpf608tBpEMvRXTuwSqrUDTthGgXKPKfzWY3+kraSJXDQthpvALLFLUwfWK1O/mN1BA7NDdr4ln1+z851pMe5uNZ5kAe19UtMP1qDjC7eo89LZd4ZBC9Tn2nkGdPKAUg9N07nhDOw+0VeLc6zBYePqAVbn9526lKgPixB87ozlUC9gKMXFwrl81p3AuA316+uDEe9N2VeXEdrrtb4B6CLdDl96Kb+ceWMc/ev8uj3Xisxd0AI2cxeDs5JQfOLz8t0DjWcVHmbKMLdwOM1Y3FItKVhzmejzFNEbqPXK8korEd3Q3wD4sLJp5VMyv3nCPk1W6BkQ6i2OLYW3R7KOrzXO0WuHesdlfVrMfFIl1mhwXzPOwW+L0JlRf3uvANVm7d8D8dYLfAp29e56D1RXdwxmC7aBFiIcH/uRxeL1c46PuGygGx03158Ry7TdsrtuVipcJKDo55yXW3wI/W1+m+lEqbOsQu/L3CI/0sQeyFbfir+d+8XQU3wJgI9TOmJyiPa5F2o/trBeG4ruw2wvuzWttNw07oYXsX1qndRZhqsA0szuGsyMeuXhKO6dpugKdXlmnqVgEUu9ynM5PsQ9qWD2R11k/G1YCxVYvG68qdAuMlByLVLMB+TM9eLU8GfrlT4K/nz7cA4+8juH8NChbuFPgO3Q6KJGrrqzsBxuUWpcPK2pqlXSDuBBg5KqoOx69dDub+odGNwK+pR1/Cu9nGBgD6+c8/TMRnQi1+d2LUOlgAljOpJ5aXghE9UW5udJDKlWizaG4XhCVdmd8Axrs1OTu2JGqo3l4yMRm/wcGjjqidz66GtfjbHLaucOrUjua0qBvpESXQrp/HPFrSE6WW160DjG2VDXVR1GGTXYmog/0mZpMoR/CaXtBpc0yVSzJSCkXX5h80eBOfIeg2G0lg5rCqYqkMbUX5Ik+mT/LKETR4Os6kX5PFqJHsb8lbW9Uab5GN5Dd9U/oyCrefRp0NU+mKTaf31gA8KGIYL5pf/ZVjREOhfwFXwprJhbYOzwAAAABJRU5ErkJggg=="
WINDOW_WIDTH = 275
WINDOW_HEIGHT = 780
PREVIEW_LIMIT = 50
DELETE_BATCH_SIZE = 250
FLOW_STYLE = """
QWidget {
    background: #0F1113; color: #E6E8EA;
    font-family: "Segoe UI", Arial; font-size: 10px;
}
#OptimizationHeader { border-bottom: 1px solid #292E34; }
#FlowTitle { font-size: 11.5px; font-weight: 700; }
#FlowSubtitle { color: #3FB8AF; font-size: 8.5px; font-weight: 700; }
#OptimizationSection {
    background: #23282E; border: 1px solid #37635F;
    border-bottom-color: #294441; border-radius: 6px 6px 0 0;
    text-align: left; padding: 0 8px; font-size: 9.5px; font-weight: 700;
}
#OptimizationSection:hover { border-color: #3FB8AF; }
#OptimizationSection:!checked {
    background: #1C2024; border-color: #292E34; border-radius: 6px;
}
#OptimizationBody {
    background: #16191D; border: 1px solid #37635F;
    border-top: none; border-radius: 0 0 6px 6px;
}
QLabel { background: transparent; }
#OptimizationHint, #OptimizationSummary { color: #CBD5E1; }
#OptimizationFooter { border-top: 1px solid #292E34; }
#OptimizationStatus { color: #8B9399; font-size: 9px; font-weight: 600; }
QPushButton {
    background: #1C2024; border: 1px solid #292E34; border-radius: 11px;
    padding: 0 7px; min-height: 22px; font-size: 9.5px; font-weight: 600;
}
QPushButton:hover, QPushButton:focus { border-color: #3FB8AF; }
QPushButton:disabled { color: #8B9399; background: #16191D; border-color: #262A30; }
#AnalyzeSelection { color: #0F1113; background: #3FB8AF; border-color: #3FB8AF; }
#AnalyzeSelection:hover, #AnalyzeSelection:focus { background: #61CCC4; }
#ClosePreview { padding: 0; min-height: 16px; border-radius: 8px; font-size: 10px; }
QTreeWidget {
    background: #16191D; alternate-background-color: #1C2024;
    border: 1px solid #292E34; border-radius: 5px;
    selection-background-color: #25403F; selection-color: #E6E8EA;
}
QTreeWidget::item { min-height: 20px; }
QTreeWidget::item:selected { background: #25403F; color: #E6E8EA; }
QTreeWidget::indicator { width: 12px; height: 12px; }
QTreeWidget::indicator:unchecked { background: #0F1113; border: 1px solid #69747A; border-radius: 3px; }
QTreeWidget::indicator:checked { background: #3FB8AF; border: 1px solid #3FB8AF; border-radius: 3px; }
QTreeWidget::indicator:indeterminate { background: #25403F; border: 1px solid #3FB8AF; border-radius: 3px; }
QHeaderView::section { background: #1C2024; color: #CBD5E1; padding: 3px; border: none; }
QToolTip { background: #16191D; color: #E6E8EA; border: 1px solid #37635F; }
"""

OPEN_SPLINES = "Splines abertas"
CLOSED_SPLINES = "Splines com contorno fechado"
EMPTY_SHAPES = "Splines sem segmentos"
EMPTY_MESHES = "Malhas sem faces"


@dataclass
class Inspection:
    node: object
    layer: str
    kind: str = ""
    vertices: int = 0
    faces: int = 0
    knots: int = 0
    eligible: bool = False


def can_remove(node):
    return (
        not node.isFrozen
        and not node.isHidden
        and not node.children.count
        and not any(dependent != node for dependent in rt.refs.dependentNodes(node))
    )


def inspect_node(node):
    info = Inspection(node, str(node.layer.name))
    family = rt.superClassOf(node)
    if family == rt.Shape and rt.classOf(node.baseObject) in (rt.SplineShape, rt.Line):
        segments = 0
        has_closed_spline = False
        for index in range(1, rt.numSplines(node) + 1):
            info.knots += rt.numKnots(node, index)
            segments += rt.numSegments(node, index)
            has_closed_spline = has_closed_spline or rt.isClosed(node, index)
        if not segments:
            info.kind = EMPTY_SHAPES
        else:
            info.kind = CLOSED_SPLINES if has_closed_spline else OPEN_SPLINES
        info.eligible = (
            not node.modifiers.count
            and not any(
                rt.isProperty(node, rt.Name(prop)) and rt.getProperty(node, rt.Name(prop))
                for prop in ("render_renderable", "render_displayRenderMesh")
            )
            and can_remove(node)
        )
    elif family == rt.GeometryClass:
        counts = rt.getPolygonCount(node)
        if counts is not None:
            info.faces, info.vertices = counts[0], counts[1]
            if (
                not info.faces
                and not node.modifiers.count
                and rt.classOf(node.baseObject) in (rt.Editable_mesh, rt.Editable_Poly)
            ):
                info.kind = EMPTY_MESHES
                info.eligible = can_remove(node)
    return info


def scan(nodes):
    records = []
    unavailable = 0
    for node in nodes:
        if not rt.isValidNode(node):
            continue
        try:
            records.append(inspect_node(node))
        except (RuntimeError, TypeError):
            unavailable += 1
    return records, unavailable


def counts(records):
    return (
        len(records),
        sum(record.faces for record in records),
        sum(record.vertices for record in records),
        sum(record.knots for record in records),
    )


def format_counts(values):
    return "{} obj. · {} faces · {} vért. · {} nós".format(*values)


def batch_plan_text(marked):
    if not marked:
        return f"Até {DELETE_BATCH_SIZE} objetos por lote · um Undo"
    full_batches, remainder = divmod(marked, DELETE_BATCH_SIZE)
    total_batches = full_batches + bool(remainder)
    if total_batches == 1:
        return f"1 lote de {marked} objetos · um Undo"
    if remainder:
        return (
            f"{total_batches} lotes automáticos · até {DELETE_BATCH_SIZE} objetos por lote\n"
            f"Último lote: {remainder} objetos · um Undo"
        )
    return f"{total_batches} lotes automáticos de {DELETE_BATCH_SIZE} objetos · um Undo"



PROXY_CLASSES = {
    "coronaproxy": ("fileName", "file", "meshFile"),
    "vrayproxy": ("fileName", "meshFile", "file"),
}
BITMAP_CLASSES = {
    "bitmaptexture": ("filename",),
    "coronabitmap": ("filename", "file"),
    "vraybitmap": ("HDRIMapName", "fileName"),
    "vrayhdri": ("HDRIMapName",),
}
IMAGE_FORMATS = {".png", ".jpg", ".jpeg", ".tif", ".tiff"}
MATERIAL_CLASSES = {"standardmaterial", "physicalmaterial", "coronaphysicalmtl", "vraymtl", "multimaterial"}
SIGNATURE_CLASSES = MATERIAL_CLASSES | {"bitmaptexture", "uvwgen", "standardxyzgen", "standarduvwgen", "standarduvgen",
                                        "standardtextureoutput"}
PATH_PROPERTIES = {"filename", "file", "hdrimapname", "meshfile"}


def class_name(value):
    return str(rt.classOf(value)).casefold().replace(" ", "_")


def asset_property(value, names):
    for name in names:
        prop = rt.Name(name)
        if rt.isProperty(value, prop):
            path = rt.getProperty(value, prop)
            if isinstance(path, str) and path.strip():
                return prop, path
    return None, ""


def resolve_asset(source):
    if not source:
        return None
    path = Path(source)
    if path.is_file():
        return path.resolve()
    try:
        resolved = rt.mapPaths.getFullFilePath(source)
        if isinstance(resolved, str) and resolved and Path(resolved).is_file():
            return Path(resolved).resolve()
    except RuntimeError:
        pass
    return None


def inspect_proxies(nodes):
    groups = defaultdict(list)
    for node in nodes:
        obj = node.baseObject
        candidates = PROXY_CLASSES.get(class_name(obj))
        if candidates:
            _, source = asset_property(obj, candidates)
            path = resolve_asset(source) if source else None
            groups[str(path or source), bool(path)].append(node)
    return groups


def bitmap_assets(nodes):
    groups = defaultdict(list)
    seen = set()
    for node in nodes:
        mat = node.material
        if mat is None:
            continue
        mat_handle = rt.getHandleByAnim(mat)
        if mat_handle in seen:
            continue
        seen.add(mat_handle)
        for name, properties in BITMAP_CLASSES.items():
            cls = getattr(rt, name, None)
            if cls is None:
                continue
            try:
                maps = rt.getClassInstances(cls, target=mat)
            except RuntimeError:
                continue
            for bitmap in maps:
                prop, source = asset_property(bitmap, properties)
                path = resolve_asset(source) if source else None
                if path:
                    group = groups[path]
                    handle = rt.getHandleByAnim(bitmap)
                    if all(rt.getHandleByAnim(entry[0]) != handle for entry in group):
                        group.append((bitmap, prop, source))
    return groups


def opaque_png(image):
    if not image.hasAlphaChannel():
        return True
    rgba = image.convertToFormat(QtGui.QImage.Format_RGBA8888)
    view = rgba.constBits()
    size = rgba.sizeInBytes()
    if hasattr(view, "setsize"):
        view.setsize(size)
    return bytes(view)[3::4].count(255) == image.width() * image.height()


def image_copy(path, max_side, make_jpeg):
    reader = QtGui.QImageReader(str(path))
    if reader.imageCount() > 1:
        raise ValueError("Arquivo com múltiplas imagens.")
    image = reader.read()
    if image.isNull():
        raise ValueError(reader.errorString())
    if make_jpeg and (path.suffix.lower() != ".png" or not opaque_png(image)):
        raise ValueError("O JPEG exige um PNG completamente opaco.")
    needs_resize = max_side is not None and max(image.width(), image.height()) > max_side
    if not needs_resize and not make_jpeg:
        raise ValueError("A textura já está dentro do limite escolhido.")
    if needs_resize:
        image = image.scaled(max_side, max_side, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
    if make_jpeg:
        image = image.convertToFormat(QtGui.QImage.Format_RGB888)
    suffix = ".jpg" if make_jpeg else path.suffix.lower()
    stem = f"{path.stem}_{max_side}px" if needs_resize else f"{path.stem}_opaco"
    serial = 0
    while True:
        token = f"_{serial}" if serial else ""
        target = path.with_name(stem + token + suffix)
        try:
            with target.open("xb"):
                pass
            break
        except FileExistsError:
            serial += 1
    saved = image.save(str(target), "JPEG", 92) if make_jpeg else image.save(str(target))
    if not saved:
        target.unlink()
        raise ValueError("Falha ao gravar a cópia.")
    return target


def material_signature(value, active=frozenset()):
    if value is None or isinstance(value, (bool, int, float, str)):
        return type(value).__name__, value
    kind = class_name(value)
    components = {"color": "rgba", "point2": "xy", "point3": "xyz", "point4": "xyzw"}
    if kind in components:
        return kind, tuple(float(getattr(value, axis)) for axis in components[kind])
    if kind == "matrix3":
        return kind, tuple(material_signature(getattr(value, f"row{index}"), active)
                           for index in range(1, 5))
    if kind == "time":
        return kind, int(value.ticks)
    if kind in {"name", "bitarray"}:
        return kind, str(value)
    if kind in {"array", "arrayparameter"}:
        return kind, tuple(material_signature(entry, active) for entry in value)
    if kind not in SIGNATURE_CLASSES:
        raise ValueError(f"Tipo sem comparação: {kind}")
    handle = rt.getHandleByAnim(value)
    if handle in active:
        raise ValueError("Referências circulares")
    active = active | {handle}
    params = []
    for prop in sorted(rt.getPropNames(value), key=lambda name: str(name).casefold()):
        key = str(prop).casefold()
        if key == "name":
            continue
        controller = rt.getPropertyController(value, prop)
        if controller is not None:
            raise ValueError(f"Parâmetro com controller: {prop}")
        entry = rt.getProperty(value, prop)
        if key in PATH_PROPERTIES and isinstance(entry, str) and entry:
            path = resolve_asset(entry)
            if path is None:
                raise ValueError("Caminho de mapa indisponível")
            entry = str(path).casefold()
        if key == "bitmap" and kind == "bitmaptexture" and entry is not None:
            assigned_file = resolve_asset(str(value.filename))
            bitmap_file = resolve_asset(str(entry.filename))
            if assigned_file is None or bitmap_file != assigned_file:
                raise ValueError("Bitmap sem um arquivo de origem confirmado.")
            params.append((key, str(bitmap_file).casefold()))
        else:
            params.append((key, material_signature(entry, active)))
    return kind, tuple(params)


def inspect_materials(nodes):
    usages = {}
    for node in nodes:
        mat = node.material
        if mat is not None:
            entry = usages.setdefault(rt.getHandleByAnim(mat), (mat, []))
            entry[1].append(node)
    groups = defaultdict(list)
    skipped = []
    for mat, users in usages.values():
        try:
            groups[material_signature(mat)].append((mat, users))
        except (RuntimeError, TypeError, ValueError, IndexError, AttributeError, SystemError):
            skipped.append(str(mat.name))
    return [group for group in groups.values() if len(group) > 1], skipped


class ImportCheckDialog(QtWidgets.QDialog):
    def __init__(self, owner, title):
        super().__init__(owner, QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setWindowTitle(title)
        self.resize(460, 460)
        self.setStyleSheet(FLOW_STYLE)
        self.layout_ = QtWidgets.QVBoxLayout(self)
        self.table = QtWidgets.QTreeWidget()
        self.table.setAlternatingRowColors(True)
        self.layout_.addWidget(self.table)
        self.status = QtWidgets.QLabel()
        self.status.setWordWrap(True)
        self.layout_.addWidget(self.status)

    def row(self, *values):
        row = QtWidgets.QTreeWidgetItem(self.table, values)
        for column, value in enumerate(values):
            row.setToolTip(column, value)
        return row


def proxy_dialog(owner, nodes):
    dialog = ImportCheckDialog(owner, "Flow | Verificar proxies")
    dialog.table.setHeaderLabels(("Arquivo", "Estado", "Objetos"))
    dialog.table.header().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
    found = inspect_proxies(nodes)
    for (source, exists), users in sorted(found.items()):
        dialog.row(source or "Sem arquivo", "Encontrado" if exists else "Ausente", str(len(users)))
    dialog.status.setText(f"{len(found)} caminho(s) de proxy Corona ou V-Ray no escopo.")
    return dialog


class TextureDialog(ImportCheckDialog):
    def __init__(self, owner, nodes):
        super().__init__(owner, "Flow | Texturas grandes")
        self.nodes = nodes
        self.table.setHeaderLabels(("Arquivo", "Resolução", "MB"))
        self.table.header().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        self.paths = []
        self.assets = {}
        self.copies = {}
        filters = QtWidgets.QHBoxLayout()
        filters.addWidget(QtWidgets.QLabel("Lado maior acima de"))
        self.threshold = QtWidgets.QSpinBox()
        self.threshold.setRange(1, 32768)
        self.threshold.setValue(4096)
        filters.addWidget(self.threshold)
        self.scan_button = QtWidgets.QPushButton("Buscar")
        filters.addWidget(self.scan_button)
        self.layout_.insertLayout(0, filters)
        self.scan_button.clicked.connect(self.scan)
        actions = QtWidgets.QHBoxLayout()
        self.destination = QtWidgets.QComboBox()
        self.destination.addItems(["4096", "2048"])
        actions.addWidget(self.destination)
        self.resize_button = QtWidgets.QPushButton("Criar cópias menores")
        self.resize_button.clicked.connect(lambda: self.create_copies(False))
        actions.addWidget(self.resize_button)
        self.jpeg_button = QtWidgets.QPushButton("PNG opaco → JPG")
        self.jpeg_button.clicked.connect(lambda: self.create_copies(True))
        actions.addWidget(self.jpeg_button)
        self.layout_.addLayout(actions)
        self.relink_button = QtWidgets.QPushButton("Religar marcadas às cópias")
        self.relink_button.clicked.connect(self.relink)
        self.layout_.addWidget(self.relink_button)
        self.scan()

    def scan(self):
        self.table.clear()
        self.paths.clear()
        self.assets = bitmap_assets(self.nodes)
        self.copies.clear()
        results = []
        for path in self.assets:
            reader = QtGui.QImageReader(str(path))
            size = reader.size()
            if size.isValid() and max(size.width(), size.height()) > self.threshold.value():
                results.append((size.width() * size.height(), path, size))
        for _, path, size in sorted(results, reverse=True):
            row = self.row(path.name, f"{size.width()} × {size.height()}", f"{path.stat().st_size / 1e6:.2f}")
            row.setToolTip(0, str(path))
            if path.suffix.lower() in IMAGE_FORMATS:
                row.setCheckState(0, QtCore.Qt.Unchecked)
            self.paths.append(path)
        self.status.setText(f"{len(results)} textura(s) acima do limite. Marque os arquivos que deseja copiar.")

    def marked(self):
        for index, path in enumerate(self.paths):
            row = self.table.topLevelItem(index)
            if row.checkState(0) == QtCore.Qt.Checked:
                yield path, row

    def create_copies(self, jpeg):
        marked = list(self.marked())
        if not marked:
            self.status.setText("Marque pelo menos um arquivo.")
            return
        if jpeg and QtWidgets.QMessageBox.question(
            self, "Converter texturas de cor",
            "As texturas marcadas são mapas de cor que podem usar compressão JPEG? "
            "Arquivos com transparência serão pulados."
        ) != QtWidgets.QMessageBox.Yes:
            return
        created = 0
        issues = []
        for path, row in marked:
            try:
                if jpeg and any(class_name(bitmap) != "bitmaptexture" or int(bitmap.alphaSource) != 2
                                for bitmap, _, _ in self.assets[path]):
                    raise ValueError("Uso do canal alpha ativo ou não confirmado.")
                limit = None if jpeg else int(self.destination.currentText())
                target = image_copy(path, limit, jpeg)
                if jpeg and target.stat().st_size >= path.stat().st_size:
                    target.unlink()
                    raise ValueError("O JPEG não ficou menor.")
                self.copies[path] = target
                row.setText(2, f"{path.stat().st_size / 1e6:.2f} → {target.stat().st_size / 1e6:.2f}")
                row.setToolTip(2, str(target))
                created += 1
            except (OSError, ValueError, RuntimeError, TypeError) as exc:
                row.setToolTip(2, str(exc))
                issues.append(str(exc))
        message = f"{created} cópia(s) criada(s)."
        if issues:
            message += f" {len(issues)} pulada(s). {issues[0]}"
        self.status.setText(message)

    def relink(self):
        changes = [(bitmap, prop, source, self.copies[path]) for path, _ in self.marked()
                   if path in self.copies for bitmap, prop, source in self.assets[path]]
        if not changes:
            self.status.setText("Marque os arquivos com cópias criadas.")
            return
        if QtWidgets.QMessageBox.question(
            self, "Religar texturas",
            "Religar os mapas marcados? Materiais compartilhados na cena também usarão a cópia."
        ) != QtWidgets.QMessageBox.Yes:
            return
        try:
            for bitmap, prop, source, target in changes:
                if not target.is_file() or rt.getProperty(bitmap, prop) != source:
                    raise ValueError("Os arquivos ou mapas mudaram. Faça uma nova busca.")
            failure = None
            with pymxs.undo(True, "Religar texturas"):
                try:
                    for bitmap, prop, _, target in changes:
                        rt.setProperty(bitmap, prop, str(target))
                except RuntimeError as exc:
                    failure = exc
                    raise
            if failure:
                raise failure
            self.status.setText(f"{len(changes)} mapa(s) religado(s). Ctrl+Z restaura os vínculos.")
        except (ValueError, RuntimeError) as exc:
            self.status.setText(str(exc))


class MaterialsDialog(ImportCheckDialog):
    def __init__(self, owner, nodes):
        super().__init__(owner, "Flow | Materiais duplicados")
        self.groups, skipped = inspect_materials(nodes)
        self.selectors = []
        self.table.setHeaderLabels(("Materiais equivalentes", "Manter"))
        self.table.header().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        for group in self.groups:
            row = self.row(f"{len(group)} materiais equivalentes")
            selector = QtWidgets.QComboBox()
            selector.addItem("Pular")
            for mat, users in group:
                label = f"{mat.name} ({len(users)} obj.)"
                selector.addItem(label)
                QtWidgets.QTreeWidgetItem(row, (label,))
            self.table.setItemWidget(row, 1, selector)
            self.selectors.append(selector)
        self.status.setText(f"{len(self.groups)} grupo(s) · {len(skipped)} material(is) sem comparação completa.")
        self.status.setToolTip("\n".join(skipped))
        apply = QtWidgets.QPushButton("Unificar escolhidos")
        apply.setEnabled(bool(self.groups))
        apply.clicked.connect(self.apply)
        self.layout_.addWidget(apply)

    def apply(self):
        try:
            changes = []
            for group, selector in zip(self.groups, self.selectors):
                index = selector.currentIndex() - 1
                if index < 0:
                    continue
                keep = group[index][0]
                signature = material_signature(keep)
                for mat, users in group:
                    if material_signature(mat) != signature:
                        raise ValueError("Os materiais mudaram. Faça uma nova busca.")
                    if mat != keep:
                        for node in users:
                            if not rt.isValidNode(node) or node.material != mat:
                                raise ValueError("O uso dos materiais mudou. Faça uma nova busca.")
                            changes.append((node, keep))
            if not changes:
                self.status.setText("Escolha o material a manter em pelo menos um grupo.")
                return
            failure = None
            with pymxs.undo(True, "Unificar materiais"):
                try:
                    with pymxs.redraw(False):
                        for node, keep in changes:
                            node.material = keep
                except RuntimeError as exc:
                    failure = exc
                    raise
            if failure:
                raise failure
            self.status.setText(f"{len(changes)} objeto(s) atualizado(s). Ctrl+Z restaura os materiais.")
            self.table.setEnabled(False)
            self.sender().setEnabled(False)
        except (ValueError, RuntimeError, TypeError, IndexError, AttributeError, SystemError) as exc:
            self.status.setText(str(exc))



def maxscript_path(path):
    return '"' + Path(path).as_posix().replace('"', '\\"') + '"'


def sketchup_worker_script(source, staged_max, status):
    return f"""(
        fn report value = (
            local stream = createFile {maxscript_path(status)} encoding:#utf8
            format "%" value to:stream
            close stream
        )
        try (
            resetMaxFile #noPrompt
            if objects.count != 0 do throw "A sessao auxiliar precisa iniciar vazia."
            report "Importando SKP com o importador nativo..."
            local imported = with undo off (
                with redraw off (importFile {maxscript_path(source)} #noPrompt using:ATF_SKETCHUP_Import)
            )
            if imported != true or geometry.count == 0 do throw "A importacao nao gerou geometria."
            local meshes = geometry.count
            local splines = shapes.count
            report "Gravando a copia sem splines..."
            local retained = for node in objects where (superClassOf node != Shape) collect node
            if not (saveNodes retained {maxscript_path(staged_max)} quiet:true) do
                throw "Nao foi possivel gravar o arquivo otimizado."
            report ("OK|" + (meshes as string) + "|" + (splines as string))
        ) catch (report ("ERRO|" + (getCurrentException() as string)))
        quitMax #noPrompt
    )"""


class SketchUpImportDialog(QtWidgets.QDialog):
    def __init__(self, owner):
        super().__init__(owner, QtCore.Qt.Tool)
        self.setWindowTitle("Flow | Importar SketchUp")
        self.setStyleSheet(FLOW_STYLE)
        self.resize(310, 165)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.result = None
        self.merged = False
        self.workspace = None
        self.process = QtCore.QProcess(self)
        self.process.setStandardOutputFile(QtCore.QProcess.nullDevice())
        self.process.setStandardErrorFile(QtCore.QProcess.nullDevice())
        self.process.finished.connect(self.finish)
        self.process.errorOccurred.connect(self.process_error)
        self.timer = QtCore.QTimer(self)
        self.timer.setInterval(750)
        self.timer.timeout.connect(self.poll_status)
        layout = QtWidgets.QVBoxLayout(self)
        self.message = QtWidgets.QLabel(
            "Importe um SKP em uma sessão auxiliar e grave um MAX sem splines."
        )
        self.message.setWordWrap(True)
        layout.addWidget(self.message)
        self.import_button = QtWidgets.QPushButton("Importar SKP e otimizar")
        self.import_button.clicked.connect(self.start)
        layout.addWidget(self.import_button)
        self.merge_button = QtWidgets.QPushButton("Merge da cópia otimizada")
        self.merge_button.setEnabled(False)
        self.merge_button.clicked.connect(self.merge_copy)
        layout.addWidget(self.merge_button)

    def start(self):
        source, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Escolher SketchUp", "", "SketchUp (*.skp)"
        )
        if not source:
            return
        source = Path(source)
        dest, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, "Salvar cópia otimizada", str(source.with_name(source.stem + "_sem_splines.max")),
            "Cena do 3ds Max (*.max)", options=QtWidgets.QFileDialog.DontConfirmOverwrite
        )
        if not dest:
            return
        self.destination = Path(dest).with_suffix(".max")
        if self.destination.exists():
            self.message.setText("Já existe um arquivo com esse nome. Escolha outro destino.")
            return
        try:
            self.workspace = TemporaryDirectory(prefix="flow_skp_", dir=str(self.destination.parent))
            directory = Path(self.workspace.name)
            self.staged = directory / "optimized.max"
            self.report_path = directory / "status.txt"
            script = directory / "import.ms"
            script.write_text(
                sketchup_worker_script(source, self.staged, self.report_path), encoding="utf-8-sig"
            )
            project_path = self.destination.with_name(self.destination.stem + "_assets")
            project_path.mkdir(exist_ok=True)
            executable = Path(str(rt.getDir(rt.Name("maxroot")))) / "3dsmax.exe"
            if not executable.is_file():
                raise OSError("Executável do 3ds Max não localizado.")
        except (OSError, RuntimeError) as exc:
            self.reset_worker()
            self.message.setText(str(exc))
            return
        self.result = None
        self.merged = False
        self.import_button.setEnabled(False)
        self.merge_button.setEnabled(False)
        self.message.setText("Abrindo uma sessão auxiliar do 3ds Max…")
        self.timer.start()
        project = QtCore.QProcessEnvironment.systemEnvironment()
        project.insert("ADSK_3DSMAX_PROJECT_FOLDER_DIR", str(project_path))
        self.process.setProcessEnvironment(project)
        self.process.start(str(executable), [
            "-q", "-mi", "-silent", "-safescene", "ON", "-U", "MAXScript", str(script)
        ])

    def read_status(self):
        try:
            message = self.report_path.read_text(encoding="utf-8-sig").strip()
        except OSError:
            return ""
        if message and "|" not in message:
            self.message.setText(message)
        return message

    def poll_status(self):
        report = self.read_status()
        if report.startswith("OK|") and self.result is None:
            try:
                self.publish(report)
            except (OSError, ValueError) as exc:
                self.message.setText(str(exc))

    def publish(self, report):
        _, meshes, splines = report.split("|")
        if not self.staged.is_file():
            raise ValueError("A sessão auxiliar não gerou a cópia.")
        self.staged.rename(self.destination)
        self.result = self.destination
        self.merge_button.setEnabled(True)
        self.message.setText(
            f"Cópia gravada. {int(meshes):,} malhas · {int(splines):,} formas omitidas."
        )

    def finish(self, *_):
        if self.workspace is None:
            return
        try:
            if self.result is None:
                report = self.read_status()
                if not report.startswith("OK|"):
                    raise ValueError(report.removeprefix("ERRO|") or "A sessão auxiliar encerrou sem gerar a cópia.")
                self.publish(report)
        except (OSError, ValueError) as exc:
            self.message.setText(str(exc))
        finally:
            self.reset_worker()

    def reset_worker(self):
        self.timer.stop()
        if self.workspace is not None:
            self.workspace.cleanup()
            self.workspace = None
        self.import_button.setEnabled(True)
        self.merge_button.setEnabled(self.result is not None and not self.merged)

    def process_error(self, error):
        if error == QtCore.QProcess.FailedToStart:
            self.message.setText("A sessão auxiliar do 3ds Max não pôde ser iniciada.")
            self.reset_worker()

    def merge_copy(self):
        if self.result is None:
            return
        try:
            merged = rt.mergeMAXFile(
                str(self.result), rt.Name("autoRenameDups"), rt.Name("renameMtlDups"),
                rt.Name("neverReparent"), quiet=True,
            )
            if not merged:
                raise ValueError("O 3ds Max não concluiu o Merge.")
            self.merged = True
            self.message.setText("A cópia otimizada foi adicionada à cena atual.")
            self.merge_button.setEnabled(False)
        except (RuntimeError, ValueError) as exc:
            self.message.setText(str(exc))

    def closeEvent(self, event):
        if self.workspace is not None:
            self.hide()
            event.ignore()
        else:
            super().closeEvent(event)


class OptimizationTab(QtWidgets.QWidget):
    """Widget reutilizável em um QTabWidget."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.scope = []
        self.items = {}
        self.update_timer = QtCore.QTimer(self)
        self.update_timer.setSingleShot(True)
        self.update_timer.timeout.connect(self.update_actions)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(0)
        section = QtWidgets.QPushButton("▾  OTIMIZAÇÃO")
        section.setObjectName("OptimizationSection")
        section.setCheckable(True)
        section.setChecked(True)
        section.setFixedHeight(30)
        self.sketchup_dialog = None
        sketchup = QtWidgets.QPushButton("Importar e otimizar SketchUp")
        sketchup.clicked.connect(self.open_sketchup)
        layout.addWidget(sketchup)
        layout.addWidget(section)

        body = QtWidgets.QFrame()
        body.setObjectName("OptimizationBody")
        layout.addWidget(body, 1)
        content = QtWidgets.QVBoxLayout(body)
        content.setContentsMargins(6, 6, 6, 6)
        content.setSpacing(5)
        section.toggled.connect(body.setVisible)
        section.toggled.connect(
            lambda expanded: section.setText("▾  OTIMIZAÇÃO" if expanded else "▸  OTIMIZAÇÃO")
        )
        footer = QtWidgets.QFrame()
        footer.setObjectName("OptimizationFooter")
        footer_layout = QtWidgets.QHBoxLayout(footer)
        footer_layout.setContentsMargins(6, 4, 6, 4)
        self.status = QtWidgets.QLabel("Pronto")
        self.status.setObjectName("OptimizationStatus")
        self.status.setWordWrap(True)
        footer_layout.addWidget(self.status)

        checks = QtWidgets.QPushButton("▸  TEXTURAS E CONFERÊNCIA DE MERGE")
        checks.setObjectName("OptimizationSection")
        checks.setCheckable(True)
        checks.setFixedHeight(30)
        layout.addWidget(checks)
        check_body = QtWidgets.QFrame()
        check_body.setObjectName("OptimizationBody")
        check_layout = QtWidgets.QVBoxLayout(check_body)
        check_layout.setContentsMargins(6, 6, 6, 6)
        check_layout.setSpacing(4)
        for title, tool in (
            ("Buscar texturas grandes", TextureDialog),
            ("Verificar proxies", proxy_dialog),
            ("Buscar materiais duplicados", MaterialsDialog),
        ):
            button = QtWidgets.QPushButton(title)
            button.clicked.connect(lambda checked=False, tool=tool: self.open_check(tool))
            check_layout.addWidget(button)
        check_body.hide()
        checks.toggled.connect(check_body.setVisible)
        checks.toggled.connect(lambda on: checks.setText(
            ("▾" if on else "▸") + "  TEXTURAS E CONFERÊNCIA DE MERGE"
        ))
        layout.addWidget(check_body)
        layout.addStretch()
        layout.addWidget(footer)

        hint = QtWidgets.QLabel(
            "Selecione os objetos importados, analise a seleção e marque o que deseja remover."
        )
        hint.setObjectName("OptimizationHint")
        hint.setWordWrap(True)
        content.addWidget(hint)
        self.analyze_button = QtWidgets.QPushButton("Analisar seleção")
        self.analyze_button.setObjectName("AnalyzeSelection")
        self.analyze_button.clicked.connect(self.analyze_selection)
        content.addWidget(self.analyze_button)
        self.layer_scope = QtWidgets.QCheckBox("Incluir as camadas da seleção")
        self.layer_scope.setToolTip(
            "Use um objeto como referência para analisar a camada inteira. "
            "Pode incluir objetos que já estavam na cena."
        )
        content.addWidget(self.layer_scope)

        self.tree = QtWidgets.QTreeWidget()
        self.tree.setHeaderLabels(("Camada / objeto", "Nós / vért."))
        self.tree.setIndentation(13)
        self.tree.setUniformRowHeights(True)
        self.tree.setAlternatingRowColors(True)
        self.tree.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.tree.header().setStretchLastSection(False)
        self.tree.header().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        self.tree.header().setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
        self.tree.itemChanged.connect(lambda *_: self.update_timer.start(0))
        self.tree.itemSelectionChanged.connect(self.update_actions)
        content.addWidget(self.tree, 1)

        self.summary = QtWidgets.QLabel("Nenhuma seleção analisada.")
        self.summary.setObjectName("OptimizationSummary")
        self.summary.setWordWrap(True)
        content.addWidget(self.summary)
        self.batch_plan = QtWidgets.QLabel()
        self.batch_plan.setObjectName("OptimizationSummary")
        self.batch_plan.setWordWrap(True)
        self.batch_plan.setMinimumHeight(30)
        content.addWidget(self.batch_plan)

        actions = QtWidgets.QHBoxLayout()
        actions.setSpacing(4)
        self.preview = QtWidgets.QPushButton("Ver na viewport")
        self.preview.setToolTip("Seleciona a camada ou o objeto destacado na lista.")
        self.preview.clicked.connect(self.preview_selection)
        self.apply = QtWidgets.QPushButton("Remover marcados")
        self.apply.clicked.connect(self.remove_checked)
        actions.addWidget(self.preview, 1)
        actions.addWidget(self.apply, 1)
        content.addLayout(actions)
        self.update_actions()

    def open_sketchup(self):
        if self.sketchup_dialog is None:
            self.sketchup_dialog = SketchUpImportDialog(self)
            self.sketchup_dialog.destroyed.connect(self.clear_sketchup_dialog)
        self.sketchup_dialog.show()
        self.sketchup_dialog.raise_()

    def clear_sketchup_dialog(self, *_):
        self.sketchup_dialog = None

    def open_check(self, tool):
        nodes = list(rt.selection)
        if not nodes:
            self.status.setText("Selecione os objetos que deseja conferir.")
            return
        for active_dialog in self.findChildren(ImportCheckDialog):
            active_dialog.close()
        dialog = tool(self, nodes)
        dialog.show()

    def analyze_selection(self):
        self.scope = list(rt.selection)
        if self.layer_scope.isChecked() and self.scope:
            layers = {str(node.layer.name) for node in self.scope}
            self.scope = [node for node in rt.objects if str(node.layer.name) in layers]
        records, unavailable = scan(self.scope)
        self.refresh(records, unavailable)
        if not self.scope:
            self.status.setText("Selecione os objetos importados na viewport.")
        elif not self.items and not unavailable:
            self.status.setText("Nenhum candidato à limpeza nesta seleção.")

    def refresh(self, records, unavailable):
        groups = defaultdict(list)
        for record in records:
            if record.kind:
                groups[record.layer, record.kind].append(record)

        self.tree.blockSignals(True)
        try:
            self.items.clear()
            self.tree.clear()
            for (layer, kind), members in sorted(groups.items()):
                group = QtWidgets.QTreeWidgetItem(
                    self.tree, (f"{layer} · {kind}", str(sum(
                        member.knots + member.vertices for member in members
                    )))
                )
                group.setToolTip(0, f"{layer} · {kind} · {len(members)} objeto(s)")
                for member in sorted(members, key=lambda entry: str(entry.node.name).casefold()):
                    item = QtWidgets.QTreeWidgetItem(group, (
                        str(member.node.name) if member.eligible else f"{member.node.name} (protegido)",
                        str(member.knots + member.vertices),
                    ))
                    item.setToolTip(0, item.text(0))
                    self.items[item] = member
                    if member.eligible:
                        item.setCheckState(0, QtCore.Qt.Unchecked)
                if any(member.eligible for member in members):
                    group.setCheckState(0, QtCore.Qt.Unchecked)
                    group.setFlags(group.flags() | QtCore.Qt.ItemIsAutoTristate)
        finally:
            self.tree.blockSignals(False)
        totals = counts(records)
        totals = (totals[0] + unavailable, *totals[1:])
        self.summary.setText("Análise: " + format_counts(totals))
        self.status.setText(
            f"{unavailable} objeto(s) sem leitura de geometria." if unavailable else ""
        )
        self.update_actions()

    def checked_records(self):
        for row in range(self.tree.topLevelItemCount()):
            group = self.tree.topLevelItem(row)
            for index in range(group.childCount()):
                item = group.child(index)
                record = self.items[item]
                if record.eligible and item.checkState(0) == QtCore.Qt.Checked:
                    yield record

    def update_actions(self, *_):
        marked = sum(1 for _ in self.checked_records())
        self.apply.setEnabled(bool(marked))
        self.apply.setText(f"Remover ({marked})" if marked else "Remover marcados")
        self.preview.setEnabled(bool(self.tree.selectedItems()))
        self.batch_plan.setText(batch_plan_text(marked))

    def preview_selection(self):
        item = self.tree.currentItem()
        if item is None:
            return
        items = [item.child(i) for i in range(item.childCount())] if item.childCount() else [item]
        nodes = (self.items[child].node for child in items)
        visible = (
            node for node in nodes
            if rt.isValidNode(node) and not node.isHidden and not node.isFrozen
        )
        sample = list(islice(visible, PREVIEW_LIMIT + 1))
        if sample:
            rt.select(sample[:PREVIEW_LIMIT])
        if len(sample) > PREVIEW_LIMIT:
            self.status.setText(
                f"Amostra de {PREVIEW_LIMIT} objetos. A remoção usa todas as marcações da lista."
            )
        else:
            self.status.setText(f"{len(sample)} objeto(s) disponíveis para seleção na viewport.")

    def remove_checked(self):
        marked = list(self.checked_records())
        if not marked:
            return
        before, unavailable = scan(self.scope)
        by_handle = {rt.getHandleByAnim(record.node): record for record in before}
        targets = []
        for entry in marked:
            if not rt.isValidNode(entry.node):
                continue
            current = by_handle.get(rt.getHandleByAnim(entry.node))
            if current and current.eligible and current.kind == entry.kind and current.layer == entry.layer:
                targets.append(current.node)
        if len(targets) != len(marked):
            self.refresh(before, unavailable)
            self.status.setText("Os candidatos mudaram. Confira a análise atualizada e marque novamente.")
            return

        error = None
        try:
            with pymxs.undo(True, "Otimização de importação"):
                # pymxs.undo can suppress exceptions after rollback.
                try:
                    with pymxs.redraw(False):
                        for offset in range(0, len(targets), DELETE_BATCH_SIZE):
                            batch = targets[offset:offset + DELETE_BATCH_SIZE]
                            self.status.setText(
                                f"Removendo objetos {offset + 1}–{offset + len(batch)} de {len(targets)}…"
                            )
                            self.status.repaint()
                            rt.delete(batch)
                except Exception as exc:
                    error = str(exc)
                    raise
        except RuntimeError as exc:
            error = str(exc)

        after, unavailable_after = scan(self.scope)
        self.refresh(after, unavailable_after)
        before_totals = counts(before)
        after_totals = counts(after)
        self.summary.setText(
            "Antes: " + format_counts((before_totals[0] + unavailable, *before_totals[1:]))
            + "\nDepois: " + format_counts((after_totals[0] + unavailable_after, *after_totals[1:]))
        )
        removed = sum(not rt.isValidNode(node) for node in targets)
        if error:
            self.status.setText("Erro durante a limpeza: " + error)
        else:
            self.status.setText(f"{removed} de {len(targets)} objeto(s) removido(s). Use Ctrl+Z para desfazer.")


class PreviewHeader(QtWidgets.QFrame):
    def __init__(self, window):
        super().__init__(window)
        self.drag_offset = None
        self.setObjectName("OptimizationHeader")
        row = QtWidgets.QHBoxLayout(self)
        row.setContentsMargins(8, 5, 8, 5)
        row.setSpacing(6)

        pixmap = QtGui.QPixmap()
        pixmap.loadFromData(b64decode(FLOW_LOGO_PNG))
        icon = QtGui.QIcon(pixmap)
        logo = QtWidgets.QLabel()
        logo.setPixmap(icon.pixmap(22, 22))
        row.addWidget(logo)
        window.setWindowIcon(icon)

        branding = QtWidgets.QVBoxLayout()
        branding.setSpacing(0)
        title = QtWidgets.QLabel("FLOW AI TOOLS")
        title.setObjectName("FlowTitle")
        subtitle = QtWidgets.QLabel("FLOW SCRIPTS")
        subtitle.setObjectName("FlowSubtitle")
        branding.addWidget(title)
        branding.addWidget(subtitle)
        row.addLayout(branding)
        row.addStretch(1)

        close = QtWidgets.QPushButton("✕")
        close.setObjectName("ClosePreview")
        close.setAccessibleName("Fechar")
        close.setFixedSize(18, 18)
        close.clicked.connect(window.close)
        row.addWidget(close)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            point = event.globalPosition().toPoint() if hasattr(event, "globalPosition") else event.globalPos()
            self.drag_offset = point - self.window().frameGeometry().topLeft()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None and event.buttons() & QtCore.Qt.LeftButton:
            point = event.globalPosition().toPoint() if hasattr(event, "globalPosition") else event.globalPos()
            self.window().move(point - self.drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.drag_offset = None
        super().mouseReleaseEvent(event)


def show():
    parent = qtmax.GetQMaxMainWindow()
    existing = parent.findChild(QtWidgets.QDialog, WINDOW_NAME)
    if existing:
        existing.showNormal()
        existing.raise_()
        existing.activateWindow()
        return existing
    dialog = QtWidgets.QDialog(parent, QtCore.Qt.Tool | QtCore.Qt.FramelessWindowHint)
    dialog.setObjectName(WINDOW_NAME)
    dialog.setAttribute(QtCore.Qt.WA_DeleteOnClose)
    dialog.setWindowTitle("Flow AI Tools | Otimização")
    dialog.setFixedWidth(WINDOW_WIDTH)
    dialog.setMinimumHeight(400)
    dialog.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
    dialog.setStyleSheet(FLOW_STYLE)
    layout = QtWidgets.QVBoxLayout(dialog)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(0)
    layout.addWidget(PreviewHeader(dialog))
    layout.addWidget(OptimizationTab(dialog), 1)
    dialog.show()
    return dialog


if __name__ == "__main__":
    show()

