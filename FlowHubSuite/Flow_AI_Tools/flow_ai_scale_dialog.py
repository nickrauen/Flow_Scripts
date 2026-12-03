"""Load the asset catalog without depending on Max's top-level ui module."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

__version__ = SCRIPT_VERSION = "1.27.0"

_spec = spec_from_file_location("_flow_ai_hub_asset_catalog", Path(__file__).parent / "ui" / "flow_ai_scale_dialog.py")
_catalog = module_from_spec(_spec)
_spec.loader.exec_module(_catalog)

FlowScaleGalleryDialog = _catalog.FlowScaleGalleryDialog
GALLERY_TRANSLATIONS = _catalog.GALLERY_TRANSLATIONS
ScaleCardWidget = _catalog.ScaleCardWidget

