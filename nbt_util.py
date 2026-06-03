
"""
nbt_util.py — 自包含 NBT 读写工具
基于 NbtStudio 兼容格式: [Magic=8:4][CompressedSize:4][zlib压缩的NBT数据]
支持 Bedrock Edition level.dat 编辑
"""

import struct
import gzip
import zlib
from typing import List, Dict, Union, Optional, Any, Tuple

# ============================================================
# NBT Tag Types
# ============================================================

class NbtTag:
    def __init__(self, value):
        self._value = value
    
    @property
    def type_id(self) -> int:
        raise NotImplementedError
    
    def to_bytes(self, little_endian: bool = False) -> bytes:
        raise NotImplementedError
    
    @classmethod
    def from_bytes(cls, data: bytes, offset: int, little_endian: bool) -> Tuple['NbtTag', int]:
        raise NotImplementedError
    
    def __str__(self) -> str:
        return str(self._value)
    
    def __repr__(self) -> str:
        return f"{type(self).__name__}({self._value})"

class NbtByte(NbtTag):
    type_id = 1
    @property
    def value(self): return self._value
    def to_bytes(self, le=False): return struct.pack('<b' if le else '>b', self._value)
    @classmethod
    def from_bytes(cls, data, offset, le):
        return cls(struct.unpack('<b' if le else '>b', data[offset:offset+1])[0]), offset + 1

class NbtShort(NbtTag):
    type_id = 2
    @property
    def value(self): return self._value
    def to_bytes(self, le=False): return struct.pack('<h' if le else '>h', self._value)
    @classmethod
    def from_bytes(cls, data, offset, le):
        return cls(struct.unpack('<h' if le else '>h', data[offset:offset+2])[0]), offset + 2

class NbtInt(NbtTag):
    type_id = 3
    @property
    def value(self): return self._value
    def to_bytes(self, le=False): return struct.pack('<i' if le else '>i', self._value)
    @classmethod
    def from_bytes(cls, data, offset, le):
        return cls(struct.unpack('<i' if le else '>i', data[offset:offset+4])[0]), offset + 4

class NbtLong(NbtTag):
    type_id = 4
    @property
    def value(self): return self._value
    def to_bytes(self, le=False): return struct.pack('<q' if le else '>q', self._value)
    @classmethod
    def from_bytes(cls, data, offset, le):
        return cls(struct.unpack('<q' if le else '>q', data[offset:offset+8])[0]), offset + 8

class NbtFloat(NbtTag):
    type_id = 5
    @property
    def value(self): return self._value
    def to_bytes(self, le=False): return struct.pack('<f' if le else '>f', self._value)
    @classmethod
    def from_bytes(cls, data, offset, le):
        return cls(struct.unpack('<f' if le else '>f', data[offset:offset+4])[0]), offset + 4

class NbtDouble(NbtTag):
    type_id = 6
    @property
    def value(self): return self._value
    def to_bytes(self, le=False): return struct.pack('<d' if le else '>d', self._value)
    @classmethod
    def from_bytes(cls, data, offset, le):
        return cls(struct.unpack('<d' if le else '>d', data[offset:offset+8])[0]), offset + 8

class NbtString(NbtTag):
    type_id = 8
    @property
    def value(self): return self._value
    def to_bytes(self, le=False):
        encoded = self._value.encode('utf-8')
        return struct.pack('<H' if le else '>H', len(encoded)) + encoded
    @classmethod
    def from_bytes(cls, data, offset, le):
        length = struct.unpack('<H' if le else '>H', data[offset:offset+2])[0]
        offset += 2
        val = data[offset:offset+length].decode('utf-8')
        return cls(val), offset + length

class NbtByteArray(NbtTag):
    type_id = 7
    @property
    def value(self): return self._value
    def to_bytes(self, le=False):
        return struct.pack('<i' if le else '>i', len(self._value)) + bytes(self._value)
    @classmethod
    def from_bytes(cls, data, offset, le):
        length = struct.unpack('<i' if le else '>i', data[offset:offset+4])[0]
        offset += 4
        return cls(list(data[offset:offset+length])), offset + length

class NbtIntArray(NbtTag):
    type_id = 11
    @property
    def value(self): return self._value
    def to_bytes(self, le=False):
        fmt = '<' if le else '>'
        return struct.pack(fmt + 'i', len(self._value)) + struct.pack(fmt + str(len(self._value)) + 'i', *self._value)
    @classmethod
    def from_bytes(cls, data, offset, le):
        length = struct.unpack('<i' if le else '>i', data[offset:offset+4])[0]
        offset += 4
        fmt = '<' if le else '>'
        vals = list(struct.unpack(fmt + str(length) + 'i', data[offset:offset+length*4]))
        return cls(vals), offset + length * 4

class NbtList(NbtTag):
    type_id = 9
    def __init__(self, value: List[NbtTag] = None, element_type: int = 0):
        super().__init__(value if value is not None else [])
        self._element_type = element_type
    
    def __len__(self): return len(self._value)
    def __getitem__(self, i): return self._value[i]
    def __iter__(self): return iter(self._value)
    
    @property
    def element_type(self):
        if self._element_type:
            return self._element_type
        if self._value:
            return self._value[0].type_id
        return 0
    
    def to_bytes(self, le=False):
        et = self.element_type
        data = struct.pack('<b' if le else '>b', et)
        data += struct.pack('<i' if le else '>i', len(self._value))
        for item in self._value:
            data += item.to_bytes(le)
        return data
    
    @classmethod
    def from_bytes(cls, data, offset, le):
        et = data[offset]; offset += 1
        length = struct.unpack('<i' if le else '>i', data[offset:offset+4])[0]
        offset += 4
        items = []
        for _ in range(length):
            tag, offset = _read_payload(et, data, offset, le)
            items.append(tag)
        return cls(items, et), offset

class NbtCompound(NbtTag):
    type_id = 10
    def __init__(self, value: Dict[str, NbtTag] = None):
        super().__init__(value if value is not None else {})
    
    def __len__(self): return len(self._value)
    def __getitem__(self, k): return self._value[k]
    def __contains__(self, k): return k in self._value
    def __iter__(self): return iter(self._value)
    def keys(self): return self._value.keys()
    def values(self): return self._value.values()
    def items(self): return self._value.items()
    def get(self, k, default=None): return self._value.get(k, default)
    def set(self, k, v):
        if not isinstance(v, NbtTag):
            raise ValueError("Value must be NbtTag")
        self._value[k] = v
    def delete(self, k):
        self._value.pop(k, None)
    
    def to_bytes(self, le=False):
        data = b''
        for key, val in self._value.items():
            data += struct.pack('<b' if le else '>b', val.type_id)
            encoded = key.encode('utf-8')
            data += struct.pack('<H' if le else '>H', len(encoded))
            data += encoded
            data += val.to_bytes(le)
        data += b'\x00'  # TAG_End
        return data
    
    @classmethod
    def from_bytes(cls, data, offset, le):
        elements = {}
        while offset < len(data):
            tag_type = data[offset]; offset += 1
            if tag_type == 0:  # TAG_End
                break
            name_len = struct.unpack('<H' if le else '>H', data[offset:offset+2])[0]
            offset += 2
            name = data[offset:offset+name_len].decode('utf-8')
            offset += name_len
            tag, offset = _read_payload(tag_type, data, offset, le)
            elements[name] = tag
        return cls(elements), offset


# Tag type registry for reading
TAG_CLASSES = {
    1: NbtByte, 2: NbtShort, 3: NbtInt, 4: NbtLong,
    5: NbtFloat, 6: NbtDouble, 7: NbtByteArray, 8: NbtString,
    9: NbtList, 10: NbtCompound, 11: NbtIntArray,
}

def _read_payload(tag_type: int, data: bytes, offset: int, le: bool) -> Tuple[NbtTag, int]:
    cls = TAG_CLASSES.get(tag_type)
    if cls is None:
        raise ValueError(f"Unknown tag type: {tag_type}")
    return cls.from_bytes(data, offset, le)


# ============================================================
# NbtPath
# ============================================================

class NbtPath:
    def __init__(self, path: Union[str, List]):
        if isinstance(path, str):
            self._arr = self._parse(path)
        elif isinstance(path, list):
            self._arr = list(path)
        else:
            self._arr = []
    
    def _parse(self, s: str) -> List:
        result = []
        cur = ""
        i = 0
        while i < len(s):
            c = s[i]
            if c == '.':
                if cur: result.append(cur); cur = ""
            elif c == '[':
                if cur: result.append(cur); cur = ""
                j = s.index(']', i)
                result.append(int(s[i+1:j]))
                i = j
            else:
                cur += c
            i += 1
        if cur: result.append(cur)
        return result
    
    @property
    def arr(self): return self._arr.copy()
    
    def pop(self, n=1):
        return NbtPath(self._arr[:-n])
    
    def last(self):
        return self._arr[-1] if self._arr else None
    
    def is_empty(self):
        return len(self._arr) == 0
    
    def __str__(self):
        s = ""
        for e in self._arr:
            if isinstance(e, str):
                s = s + "." + e if s else e
            else:
                s += f"[{e}]"
        return s
    
    def __repr__(self):
        return f"NbtPath({self._arr})"


# ============================================================
# NbtFile (NbtStudio compatible)
# ============================================================


def _read_root_tag(data: bytes, offset: int, le: bool) -> Tuple[NbtTag, int]:
    """读取根标签（含类型字节和名称）"""
    if offset >= len(data):
        raise ValueError("Unexpected end of data")
    tag_type = data[offset]; offset += 1
    if tag_type == 0:  # TAG_End
        raise ValueError("Unexpected TAG_End as root")
    name_len = struct.unpack('<H' if le else '>H', data[offset:offset+2])[0]
    offset += 2
    name = data[offset:offset+name_len].decode('utf-8') if name_len > 0 else ""
    offset += name_len
    tag, offset = _read_payload(tag_type, data, offset, le)
    # NBT root compound must be NbtCompound
    if not isinstance(tag, NbtCompound):
        raise ValueError("Root tag must be a compound")
    # Handle the case where the root has a name but our code stores it without
    # Bedrock uses empty name for root compound
    return tag, offset


class NbtFile:
    """NBT文件，自动保留原始格式"""
    
    def __init__(self, root: NbtCompound = None, compressed: bool = True):
        self.root = root if root is not None else NbtCompound()
        self.compressed = compressed
        self.has_bedrock_header = False
        self.storage_version = 8  # NbtStudio默认用magic=8
    
    def write(self) -> bytes:
        """写入NBT文件，保留原始头部格式"""
        # 写入根标签: type(0x0A=compound) + name_length(0) + children
        nbt_bytes = struct.pack('<B', 10)  # TAG_Compound
        nbt_bytes += struct.pack('<H', 0)  # empty name
        nbt_bytes += self.root.to_bytes(True)  # children + END
        
        if self.has_bedrock_header:
            if self.storage_version == 10:
                # 原版BDS格式: [StorageVersion=10:4][NBT数据大小:4][未压缩NBT数据]
                header = struct.pack('<II', 10, len(nbt_bytes))
                return header + nbt_bytes
            else:
                # NbtStudio格式: [Magic=8:4][压缩后大小:4][zlib压缩NBT]
                compressed = zlib.compress(nbt_bytes)
                return struct.pack('<II', 8, len(compressed)) + compressed
        else:
            # 无头部标准NBT: zlib压缩
            return zlib.compress(nbt_bytes)


def read_nbt_file(file_path: str) -> NbtFile:
    """读取NBT文件（自动检测各种格式）"""
    with open(file_path, 'rb') as f:
        raw = f.read()
    
    # === 检测 Bedrock 头部 ===
    # 格式1 (NbtStudio):  [Magic=8:4][CompressedSize:4][zlib压缩NBT]
    # 格式2 (原版BDS):    [StorageVersion=10:4][NBT大小:4][NBT数据]
    if len(raw) >= 12:
        first = struct.unpack('<I', raw[:4])[0]
        second = struct.unpack('<I', raw[4:8])[0]
        
        # NbtStudio格式: Magic=8
        if first == 8 and second <= len(raw) - 8:
            nbt_data = raw[8:8+second]
            if nbt_data[:2] in (b'\x78\x9c', b'\x78\xda'):
                decompressed = zlib.decompress(nbt_data)
            elif nbt_data[:2] == b'\x1f\x8b':
                decompressed = gzip.decompress(nbt_data)
            else:
                decompressed = nbt_data
            if decompressed and len(decompressed) > 0 and decompressed[0] == 0x0A:
                root, _ = _read_root_tag(decompressed, 0, True)
                nbt = NbtFile(root, compressed=True)
                nbt.has_bedrock_header = True
                nbt.storage_version = 8
                return nbt
        
        # 原版BDS格式: StorageVersion=10
        if first == 10 and len(raw) > 12 and raw[8] == 0x0A:
            root, _ = _read_root_tag(raw, 8, True)
            nbt = NbtFile(root, compressed=False)
            nbt.has_bedrock_header = True
            nbt.storage_version = 10  # 保留原始格式标识
            return nbt
    
    # === 标准格式（无Bedrock头部） ===
    if raw[:2] == b'\x1f\x8b':
        decompressed = gzip.decompress(raw)
        compressed = True
    elif raw[:2] in (b'\x78\x9c', b'\x78\xda'):
        decompressed = zlib.decompress(raw)
        compressed = True
    else:
        decompressed = raw
        compressed = False
    
    # 尝试小端
    try:
        root, _ = _read_root_tag(decompressed, 0, True)
        if len(root) > 0:
            nbt = NbtFile(root, compressed)
            nbt.has_bedrock_header = False
            return nbt
    except:
        pass
    
    # 尝试大端
    root, _ = _read_root_tag(decompressed, 0, False)
    nbt = NbtFile(root, compressed)
    nbt.has_bedrock_header = False
    return nbt


def write_nbt_file(file_path: str, nbt_file: NbtFile):
    """写入NBT文件"""
    with open(file_path, 'wb') as f:
        f.write(nbt_file.write())


def detect_file_format(file_path: str) -> dict:
    """检测NBT文件格式信息"""
    with open(file_path, 'rb') as f:
        raw = f.read(16)
    
    info = {
        'compression': 'none',
        'little_endian': False,
        'bedrock_header': False,
        'file_size': len(raw),
    }
    
    if raw[:2] == b'\x1f\x8b':
        info['compression'] = 'gzip'
    elif raw[:2] in (b'\x78\x9c', b'\x78\xda'):
        info['compression'] = 'zlib'
    elif len(raw) >= 8:
        magic = struct.unpack('<I', raw[:4])[0]
        if magic == 8:
            info['bedrock_header'] = True
            info['little_endian'] = True
            # 检测头部后的压缩
            with open(file_path, 'rb') as f2:
                rest = f2.read()[8:10]
            if rest == b'\x1f\x8b':
                info['compression'] = 'gzip'
            elif rest[:2] in (b'\x78\x9c', b'\x78\xda'):
                info['compression'] = 'zlib'
    
    return info


# ============================================================
# NBT Path Operations
# ============================================================

def get_node(tag: NbtTag, path: NbtPath) -> NbtTag:
    """按路径获取NBT节点"""
    node = tag
    for element in path.arr:
        if isinstance(node, NbtCompound) and isinstance(element, str):
            if element not in node:
                raise ValueError(f"Key '{element}' not found")
            node = node[element]
        elif isinstance(node, NbtList) and isinstance(element, int):
            node = node[element]
        else:
            raise ValueError(f"Cannot access '{element}' in {type(node).__name__}")
    return node


def apply_edit_tag(root: NbtTag, edit) -> None:
    """应用编辑操作到NBT树"""
    path = edit.path
    node = get_node(root, path.pop())
    last = path.last()
    
    if edit.type == 'set':
        if isinstance(node, NbtCompound) and isinstance(last, str):
            node.set(last, edit.new)
        elif isinstance(node, NbtList) and isinstance(last, int):
            node._value[last] = edit.new
    elif edit.type == 'add':
        if isinstance(node, NbtCompound) and isinstance(last, str):
            node.set(last, edit.value)
        elif isinstance(node, NbtList) and isinstance(last, int):
            node._value.insert(last, edit.value)
    elif edit.type == 'remove':
        if isinstance(node, NbtCompound) and isinstance(last, str):
            node.delete(last)
        elif isinstance(node, (NbtList, NbtByteArray, NbtIntArray)) and isinstance(last, int):
            del node._value[last]


class NbtEdit:
    def __init__(self, edit_type: str):
        self.type = edit_type

class NbtSetEdit(NbtEdit):
    def __init__(self, path, new_value):
        super().__init__('set')
        self.path = NbtPath(path) if not isinstance(path, NbtPath) else path
        self.new = new_value

class NbtAddEdit(NbtEdit):
    def __init__(self, path, value):
        super().__init__('add')
        self.path = NbtPath(path) if not isinstance(path, NbtPath) else path
        self.value = value

class NbtRemoveEdit(NbtEdit):
    def __init__(self, path):
        super().__init__('remove')
        self.path = NbtPath(path) if not isinstance(path, NbtPath) else path


def auto_convert_to_nbt(value: Any) -> NbtTag:
    """自动将Python值转换为NBT标签"""
    if isinstance(value, NbtTag):
        return value
    if isinstance(value, bool):
        return NbtByte(1 if value else 0)
    if isinstance(value, int):
        if -128 <= value <= 127: return NbtByte(value)
        if -32768 <= value <= 32767: return NbtShort(value)
        if -2147483648 <= value <= 2147483647: return NbtInt(value)
        return NbtLong(value)
    if isinstance(value, float):
        return NbtDouble(value)
    if isinstance(value, str):
        return NbtString(value)
    if isinstance(value, list):
        items = [auto_convert_to_nbt(v) for v in value]
        et = items[0].type_id if items else 0
        return NbtList(items, et)
    if isinstance(value, dict):
        d = {}
        for k, v in value.items():
            d[k] = auto_convert_to_nbt(v)
        return NbtCompound(d)
    raise ValueError(f"Cannot convert {type(value).__name__} to NBT")


def convert_value_with_type(value: str, nbt_type: str) -> NbtTag:
    """根据指定的类型将字符串值转换为NBT标签"""
    value = value.strip()
    
    if nbt_type == "auto":
        # auto 模式: 先试数字, 再试布尔, 最后字符串
        v_lower = value.lower()
        if v_lower in ("true", "false"):
            return NbtByte(1 if v_lower == "true" else 0)
        try:
            if value.startswith("0x") or value.startswith("0X"):
                return NbtInt(int(value, 16))
            if '.' in value:
                return NbtDouble(float(value))
            return NbtInt(int(value))
        except ValueError:
            pass
        return NbtString(value)
    
    type_map = {
        "byte": NbtByte, "short": NbtShort, "int": NbtInt,
        "long": NbtLong, "float": NbtFloat, "double": NbtDouble,
        "string": NbtString,
    }
    cls = type_map.get(nbt_type)
    if cls is None:
        return auto_convert_to_nbt(value)
    
    if nbt_type in ("byte", "short", "int", "long"):
        v_lower = value.lower()
        if v_lower in ("true", "1"): return cls(1)
        if v_lower in ("false", "0"): return cls(0)
        try:
            if value.startswith("0x") or value.startswith("0X"):
                return cls(int(value, 16))
            return cls(int(value))
        except ValueError:
            pass
    elif nbt_type in ("float", "double"):
        try:
            return cls(float(value))
        except ValueError:
            pass
    
    return NbtString(value)
