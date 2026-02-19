"""
TMX file parsing and loading
"""
import xml.etree.ElementTree as ET
from typing import List, Optional
from pathlib import Path
from src.models import TMEntry, TUV


class TMXParser:
    """Parser for TMX files"""
    
    def __init__(self):
        self.entries: List[TMEntry] = []
        self.file_path: Optional[str] = None
    
    def load_file(self, file_path: str) -> List[TMEntry]:
        """
        Load and parse a TMX file
        Returns list of TMEntry objects
        """
        self.file_path = file_path
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        # Find body element
        body = root.find('.//body')
        if body is None:
            raise ValueError("TMX file does not contain a <body> element")
        
        self.entries = []
        
        # Parse each <tu> element
        for idx, tu in enumerate(body.findall('tu')):
            entry = self._parse_tu(tu, str(idx))
            if entry:
                self.entries.append(entry)
        
        return self.entries
    
    def _parse_file(self, file_path: str):
        """Parse file and return ElementTree (for background loading)"""
        return ET.parse(file_path)
    
    def _parse_tu(self, tu_element: ET.Element, default_id: str) -> Optional[TMEntry]:
        """Parse a <tu> element into a TMEntry"""
        tu_id = tu_element.get('id', default_id)
        source_tuv = None
        target_tuvs = []
        
        # Find source language from srclang attribute or first tuv
        srclang = tu_element.get('srclang')
        
        # Parse all TUVs
        for tuv in tu_element.findall('.//tuv'):
            lang = tuv.get('{http://www.w3.org/XML/1998/namespace}lang') or tuv.get('xml:lang')
            if not lang:
                continue
            
            seg = tuv.find('seg')
            if seg is None:
                continue
            
            text = seg.text or ""
            creationid = tuv.get('creationid')
            creationdate = tuv.get('creationdate')
            
            tuv_obj = TUV(
                lang=lang,
                text=text,
                creationid=creationid,
                creationdate=creationdate
            )
            
            # Determine if this is source or target
            if srclang and lang == srclang:
                source_tuv = tuv_obj
            elif source_tuv is None:
                # If no srclang specified, first TUV is source
                source_tuv = tuv_obj
            else:
                target_tuvs.append(tuv_obj)
        
        if source_tuv is None:
            return None
        
        return TMEntry(
            tu_id=tu_id,
            source_tuv=source_tuv,
            target_tuvs=target_tuvs
        )
    
    def save_file(self, file_path: str, entries: List[TMEntry]):
        """Save entries to a TMX file"""
        # Create TMX structure
        root = ET.Element('tmx', version='1.4')
        header = ET.SubElement(root, 'header',
                              creationtool='quikTMX',
                              creationtoolversion='1.0',
                              datatype='PlainText',
                              segtype='block',
                              adminlang='en-us',
                              srclang='*all*')
        body = ET.SubElement(root, 'body')
        
        # Add entries
        for entry in entries:
            tu = ET.SubElement(body, 'tu', srclang=entry.source_tuv.lang)
            if entry.tu_id:
                tu.set('id', entry.tu_id)
            
            # Source TUV
            tuv_source = ET.SubElement(tu, 'tuv', 
                                      {'{http://www.w3.org/XML/1998/namespace}lang': entry.source_tuv.lang})
            if entry.source_tuv.creationid:
                tuv_source.set('creationid', entry.source_tuv.creationid)
            if entry.source_tuv.creationdate:
                tuv_source.set('creationdate', entry.source_tuv.creationdate)
            seg_source = ET.SubElement(tuv_source, 'seg')
            seg_source.text = entry.source_tuv.text
            
            # Target TUVs
            for target_tuv in entry.target_tuvs:
                tuv_target = ET.SubElement(tu, 'tuv',
                                         {'{http://www.w3.org/XML/1998/namespace}lang': target_tuv.lang})
                if target_tuv.creationid:
                    tuv_target.set('creationid', target_tuv.creationid)
                if target_tuv.creationdate:
                    tuv_target.set('creationdate', target_tuv.creationdate)
                seg_target = ET.SubElement(tuv_target, 'seg')
                seg_target.text = target_tuv.text
        
        # Write to file
        tree = ET.ElementTree(root)
        ET.indent(tree, space='  ')
        tree.write(file_path, encoding='utf-8', xml_declaration=True)
        self.file_path = file_path
