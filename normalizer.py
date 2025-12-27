import re
import unicodedata

class NorwegianIngredientParser:
    def __init__(self):
        # 1. Define Unit Mappings (Norwegian -> Standard DB Code)
        # We normalize to the most common local unit (e.g. 'ss')
        # Conversion to SI (ml/g) can happen later if needed
        self.unit_map = {
            'ss': 'ss', 'spiseskje': 'ss', 'sps': 'ss',
            'ts': 'ts', 'teskje': 'ts', 'ts': 'ts',
            'l': 'l', 'liter': 'l',
            'dl': 'dl', 'desiliter': 'dl', 'dls': 'dl',
            'cl': 'cl', 'centiliter': 'cl', 'cls': 'cl',
            'ml': 'ml', 'milliliter': 'ml', 'mls': 'ml',
            'g': 'g', 'gram': 'g', 'gs': 'g',
            'hg': 'hg', 'hektogram': 'hg', 'hgs': 'hg',
            'pk': 'pk', 'pakke': 'pk', 'pks': 'pk',
            'boks': 'boks', 'bokser': 'boks', 'bks': 'boks',
            'fedd': 'fedd', 
            'stk': 'stk', 'stykk': 'stk',
            'kg': 'kg', 'kilogram': 'kg', 'kgs': 'kg',
            'mg': 'mg', 'milligram': 'mg', 'mgs': 'mg',
            'µg': 'µg', 'mikrogram': 'µg', 'µgs': 'µg',
            'kg': 'kg', 'kilogram': 'kg', 'kgs': 'kg', 'kilo': 'kg', 
        }
    
    def parse(self, raw_text):
        """
        Input: "ca. 2,5 dl hvetemel"
        Output: {'quantity': 2.5, 'unit': 'dl', 'ingredient': 'hvetemel'}
        """
        if not raw_text: 
            return None
        
        # Step 1: Clean noise
        text = raw_text.strip()
        text = re.sub(r'\b(ca\.?|cirka|omtrent)\s+', '', text)
        text = re.sub(r'\b(lite|noe|omtrent)\s+', '', text)
        text = re.sub(r'\b(mer|mere|mer enn)\s+', '', text)
        text = re.sub(r'\b(mindre|mindre enn)\s+', '', text)
        text = re.sub(r'\b(omtrent)\s+', '', text)
        text = re.sub(r'\b(cirka)\s+', '', text)
        text = re.sub(r'\b(ca)\s+', '', text)
        text = re.sub(r'\b(ca)\s+', '', text)

        # Step 2: Extract quantity
        qty, remainder = self._extract_quantity(text)

        # Step 3: Extract unit
        unit, ingredient = self._extract_unit(remainder)

        return {
            'original': raw_text,
            'quantity': qty,
            'unit': unit, # e.g., 'dl'
            'name': ingredient, # e.g., 'hvetemel'
        }

    def _extract_quantity(self, text):
        # Regex for specific number formats

        # A. Ranges: "2-3" or "2 til 3" -> takes average (2.5)
        match_range = re.match(r'^(\d+(?:[.,]\d+)?)(?:\s*[-–]\s*|\s+til\s+)(\d+(?:[.,]\d+)?)', text)
        if match_range:
            num1 = float(match_range.group(1).replace(',', '.'))
            num2 = float(match_range.group(2).replace(',', '.'))
            # Return the rest of the string after the match
            return (num1 + num2) / 2, text[match_range.end():].strip()

        # B. Fractions: "1/2" -> 0.5
        match_frac = re.match(r'^(\d+)\/(\d+)', text)
        if match_frac:
            val = float(match_frac.group(1)) / float(match_frac.group(2))
            return val, text[match_frac.end():].strip()

        # C. Vulgar fractions:
        # Checks first character to check if unicode number
        try:
            if text and unicodedata.numeric(text[0]):
                val = unicodedata.numeric(text[0])
                return val, text[1:].strip()
        except (TypeError, ValueError):
            pass

        # D. Standard Decimals/Integers: "2.5" or "100"
        match_num = re.match(r'^(\d+(?:[.,]\d+)?)', text)
        if match_num:
            val = float(match_num.group(1).replace(',', '.'))
            return val, text[match_num.end():].strip()

        # Default: No quantity found (e.g., "Salt og pepper")
        return None, text
    
    def _extract_unit(self, text):
        # Split the first word to see if it's a unit
        parts = text.split(' ', 1)
        first_word = parts[0].replace('.', ' ') # handle dl.

        if first_word in self.unit_map:
            # Found a unit
            std_unit = self.unit_map[first_word]
            ingredients_name = parts[1] if len(parts) > 1 else ""
            return std_unit, ingredients_name.strip()

        # No unit found (e.g., "3 egg" -> Unit is implicitly 'stk' or None)
        # If quantity exists but no unit, we often default to 'stk' or Leave Empty
        return None, text