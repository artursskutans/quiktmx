"""
Data models for TMX entries
"""
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class TUV:
    """Translation Unit Variant"""
    lang: str
    text: str
    creationid: Optional[str] = None
    creationdate: Optional[str] = None
    
    def get_creation_datetime(self) -> Optional[datetime]:
        """Parse creationdate string to datetime object"""
        if not self.creationdate:
            return None
        try:
            # Try full format: YYYYMMDDTHHMMSSZ
            return datetime.strptime(self.creationdate, "%Y%m%dT%H%M%SZ")
        except ValueError:
            try:
                # Try date only: YYYYMMDD
                return datetime.strptime(self.creationdate, "%Y%m%d")
            except ValueError:
                return None


@dataclass
class TMEntry:
    """Translation Memory Entry"""
    tu_id: str
    source_tuv: TUV
    target_tuvs: List[TUV] = field(default_factory=list)
    
    def get_all_tuvs(self) -> List[TUV]:
        """Get all TUVs including source"""
        return [self.source_tuv] + self.target_tuvs
    
    def get_all_languages(self) -> List[str]:
        """Get all language codes"""
        langs = [self.source_tuv.lang]
        langs.extend([tuv.lang for tuv in self.target_tuvs])
        return list(set(langs))  # Remove duplicates
    
    def get_target_languages(self) -> List[str]:
        """Get target language codes only"""
        return [tuv.lang for tuv in self.target_tuvs]
    
    def find_text(self, search_text: str, case_sensitive: bool = False, 
                  whole_word: bool = False, use_regex: bool = False,
                  in_source: bool = True, in_target: bool = True) -> List[tuple]:
        """
        Find text in entry
        Returns list of (tuv, position) tuples where matches are found
        """
        matches = []
        
        if use_regex:
            # Regex mode - respect case_sensitive flag
            # Note: When case_sensitive=False, IGNORECASE flag is applied
            # This means [A-Z] will match both cases. For case-sensitive regex,
            # user should enable case-sensitive toggle.
            try:
                flags = 0 if case_sensitive else re.IGNORECASE
                if whole_word:
                    # For whole word with regex, wrap in word boundaries
                    # But only if pattern doesn't already have word boundaries
                    if not (search_text.startswith(r'\b') and search_text.endswith(r'\b')):
                        pattern = r'\b' + search_text + r'\b'
                    else:
                        pattern = search_text
                else:
                    pattern = search_text
                
                regex = re.compile(pattern, flags)
                
                if in_source:
                    if regex.search(self.source_tuv.text):
                        matches.append((self.source_tuv, 'source'))
                
                if in_target:
                    for tuv in self.target_tuvs:
                        if regex.search(tuv.text):
                            matches.append((tuv, 'target'))
            except re.error:
                # Invalid regex - return no matches
                return []
        else:
            # Normal text search
            search = search_text if case_sensitive else search_text.lower()
            
            if whole_word:
                pattern = r'\b' + re.escape(search) + r'\b'
                flags = 0 if case_sensitive else re.IGNORECASE
            else:
                pattern = re.escape(search)
                flags = 0 if case_sensitive else re.IGNORECASE
            
            if in_source:
                text = self.source_tuv.text if case_sensitive else self.source_tuv.text.lower()
                if whole_word:
                    if re.search(pattern, self.source_tuv.text, flags):
                        matches.append((self.source_tuv, 'source'))
                else:
                    if search in text:
                        matches.append((self.source_tuv, 'source'))
            
            if in_target:
                for tuv in self.target_tuvs:
                    text = tuv.text if case_sensitive else tuv.text.lower()
                    if whole_word:
                        if re.search(pattern, tuv.text, flags):
                            matches.append((tuv, 'target'))
                    else:
                        if search in text:
                            matches.append((tuv, 'target'))
        
        return matches
    
    def replace_text(self, find_text: str, replace_text: str, 
                    case_sensitive: bool = False, whole_word: bool = False,
                    use_regex: bool = False, in_source: bool = True, 
                    in_target: bool = True) -> int:
        """
        Replace text in entry
        Returns number of replacements made
        """
        replacements = 0
        
        if use_regex:
            # Regex mode
            try:
                flags = 0 if case_sensitive else re.IGNORECASE
                if whole_word:
                    pattern = r'\b' + find_text + r'\b'
                else:
                    pattern = find_text
                
                if in_source:
                    new_text, count = re.subn(pattern, replace_text, self.source_tuv.text, flags=flags)
                    if count > 0:
                        self.source_tuv.text = new_text
                        replacements += count
                
                if in_target:
                    for tuv in self.target_tuvs:
                        new_text, count = re.subn(pattern, replace_text, tuv.text, flags=flags)
                        if count > 0:
                            tuv.text = new_text
                            replacements += count
            except re.error:
                # Invalid regex - return 0 replacements
                return 0
        else:
            # Normal text replacement
            if whole_word:
                pattern = r'\b' + re.escape(find_text) + r'\b'
                flags = 0 if case_sensitive else re.IGNORECASE
            else:
                pattern = re.escape(find_text)
                flags = 0 if case_sensitive else re.IGNORECASE
            
            if in_source:
                if whole_word:
                    new_text, count = re.subn(pattern, replace_text, self.source_tuv.text, flags=flags)
                else:
                    if case_sensitive:
                        new_text = self.source_tuv.text.replace(find_text, replace_text)
                        count = (len(self.source_tuv.text) - len(new_text)) // len(find_text) if find_text else 0
                    else:
                        new_text, count = re.subn(re.escape(find_text), replace_text, 
                                                 self.source_tuv.text, flags=re.IGNORECASE)
                if count > 0:
                    self.source_tuv.text = new_text
                    replacements += count
            
            if in_target:
                for tuv in self.target_tuvs:
                    if whole_word:
                        new_text, count = re.subn(pattern, replace_text, tuv.text, flags=flags)
                    else:
                        if case_sensitive:
                            new_text = tuv.text.replace(find_text, replace_text)
                            count = (len(tuv.text) - len(new_text)) // len(find_text) if find_text else 0
                        else:
                            new_text, count = re.subn(re.escape(find_text), replace_text, 
                                                     tuv.text, flags=re.IGNORECASE)
                    if count > 0:
                        tuv.text = new_text
                        replacements += count
        
        return replacements
