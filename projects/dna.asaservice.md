#!/usr/bin/env python3
“””
Website DNA Compression System 🧬
Ultra-lightweight website profiling without the styling
“””

import json
import gzip
import base64
import hashlib
import struct
import zlib
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from collections import Counter
import pickle
import lzma
import msgpack  # More compact than JSON

@dataclass
class WebsiteDNA:
“”“Compressed website structural DNA”””
domain: str
structure_hash: str
page_variants: Dict[str, str]  # page_type -> structure_hash
framework_stack: List[str]
evolution_timeline: List[Dict]
architectural_patterns: Dict[str, Any]
performance_profile: Dict[str, float]
accessibility_score: float
semantic_richness: float
created_at: str
last_updated: str

```
def get_size_bytes(self) -> int:
    """Calculate compressed size in bytes"""
    return len(self.compress())

def compress(self) -> bytes:
    """Compress DNA to ultra-compact format"""
    return WebsiteDNACompressor.compress_dna(self)

@classmethod
def decompress(cls, compressed_data: bytes) -> 'WebsiteDNA':
    """Decompress DNA from compact format"""
    return WebsiteDNACompressor.decompress_dna(compressed_data)
```

class StructuralHashGenerator:
“”“Generate ultra-compact structural signatures”””

```
@staticmethod
def generate_layout_hash(fingerprint: Dict) -> str:
    """Generate 8-character layout hash"""
    layout_features = [
        fingerprint.get('dom_depth', 0),
        len(fingerprint.get('css_classes', [])),
        fingerprint.get('element_counts', {}).get('div', 0),
        fingerprint.get('element_counts', {}).get('span', 0),
        len(fingerprint.get('content_regions', [])),
        len(fingerprint.get('navigation_structure', []))
    ]
    
    # Convert to compact binary representation
    layout_signature = struct.pack('6H', *[min(x, 65535) for x in layout_features])
    return hashlib.blake2b(layout_signature, digest_size=4).hexdigest()

@staticmethod
def generate_semantic_hash(fingerprint: Dict) -> str:
    """Generate semantic structure hash"""
    semantic_features = {
        'page_type': fingerprint.get('page_type', 'unknown'),
        'has_forms': len(fingerprint.get('form_structures', [])) > 0,
        'content_regions': sorted(fingerprint.get('content_regions', [])),
        'accessibility_features': sorted(fingerprint.get('accessibility_features', [])),
        'frameworks': sorted(fingerprint.get('framework_signatures', []))
    }
    
    semantic_string = json.dumps(semantic_features, sort_keys=True)
    return hashlib.blake2b(semantic_string.encode(), digest_size=4).hexdigest()

@staticmethod
def generate_evolution_hash(old_hash: str, new_hash: str, change_type: str) -> str:
    """Generate hash for structural evolution tracking"""
    evolution_data = f"{old_hash}:{new_hash}:{change_type}"
    return hashlib.blake2b(evolution_data.encode(), digest_size=3).hexdigest()
```

class WebsiteDNACompressor:
“”“Ultra-aggressive compression for website DNA”””

```
# Compression dictionaries for common patterns
FRAMEWORK_DICT = {
    'react': 0, 'vue': 1, 'angular': 2, 'jquery': 3, 
    'bootstrap': 4, 'tailwind': 5, 'webpack': 6, 'gatsby': 7,
    'nextjs': 8, 'svelte': 9, 'ember': 10, 'backbone': 11
}

PAGE_TYPE_DICT = {
    'homepage': 0, 'article': 1, 'product': 2, 'search': 3,
    'profile': 4, 'category': 5, 'login': 6, 'dashboard': 7,
    'contact': 8, 'about': 9, 'unknown': 255
}

ELEMENT_DICT = {
    'div': 0, 'span': 1, 'a': 2, 'p': 3, 'img': 4,
    'ul': 5, 'li': 6, 'h1': 7, 'h2': 8, 'h3': 9,
    'input': 10, 'button': 11, 'form': 12, 'section': 13,
    'header': 14, 'footer': 15, 'nav': 16, 'main': 17
}

@classmethod
def compress_fingerprint(cls, fingerprint: Dict) -> bytes:
    """Compress DOM fingerprint to binary format"""
    # Pack basic structure info
    basic_info = struct.pack('HHH', 
        fingerprint.get('dom_depth', 0),
        len(fingerprint.get('css_classes', [])),
        len(fingerprint.get('css_ids', []))
    )
    
    # Compress element counts using dictionary encoding
    element_counts = fingerprint.get('element_counts', {})
    element_data = b''
    for element, count in element_counts.items():
        if element in cls.ELEMENT_DICT and count > 0:
            element_data += struct.pack('BB', cls.ELEMENT_DICT[element], min(count, 255))
    
    # Compress frameworks using bit flags
    frameworks = fingerprint.get('framework_signatures', [])
    framework_flags = 0
    for fw in frameworks:
        if fw in cls.FRAMEWORK_DICT:
            framework_flags |= (1 << cls.FRAMEWORK_DICT[fw])
    framework_data = struct.pack('H', framework_flags)
    
    # Page type
    page_type = fingerprint.get('page_type', 'unknown')
    page_type_data = struct.pack('B', cls.PAGE_TYPE_DICT.get(page_type, 255))
    
    # Combine all data
    raw_data = basic_info + element_data + framework_data + page_type_data
    
    # Apply aggressive compression
    return lzma.compress(raw_data, preset=9)

@classmethod
def compress_dna(cls, dna: WebsiteDNA) -> bytes:
    """Compress entire website DNA"""
    # Convert to dictionary
    dna_dict = asdict(dna)
    
    # Use MessagePack for initial serialization (more compact than JSON)
    msgpack_data = msgpack.packb(dna_dict, use_bin_type=True)
    
    # Apply LZMA compression with maximum settings
    compressed = lzma.compress(msgpack_data, 
        preset=9, 
        check=lzma.CHECK_CRC32,
        format=lzma.FORMAT_XZ
    )
    
    return compressed

@classmethod
def decompress_dna(cls,
```