"""
src package — aliases minecraft_nbt_editor package located in
minecraft_nbt_editor-0.3.0/src/
"""
import sys
import os

_ROOT = os.path.dirname(os.path.abspath(__file__))
_PKG_ROOT = os.path.normpath(os.path.join(_ROOT, "..", "minecraft_nbt_editor-0.3.0", "src"))

if _PKG_ROOT not in sys.path:
    sys.path.insert(0, _PKG_ROOT)

# Import the actual modules explicitly (avoid `from X import *` due to __all__/code mismatch)
import core
import core.operations

# Map modules so 'from src.core import X' and 'from src.core.operations import X' work
sys.modules["src"] = type(sys)("src")
sys.modules["src"].__path__ = [_PKG_ROOT]
sys.modules["src"].core = core
sys.modules["src"].utils = __import__("utils")

sys.modules["src.core"] = core
sys.modules["src.core.operations"] = core.operations

# Re-export the public names from core (explicit list to avoid __all__ mismatches)
from core import (  # noqa: F401, E402
    NbtPath, NbtFile, NbtTag, NbtCompound, NbtList,
    NbtByte, NbtShort, NbtInt, NbtLong, NbtFloat, NbtDouble, NbtString,
    NbtByteArray, NbtIntArray, NbtLongArray, NbtEnd,
    read_nbt_file, write_nbt_file, detect_file_format,
    get_node, set_value, add_value, remove_value, reverse_edit,
    apply_edit_tag,
)
from core.operations import (  # noqa: F401, E402
    auto_convert_to_nbt, NbtSetEdit, NbtAddEdit, NbtRemoveEdit,
)