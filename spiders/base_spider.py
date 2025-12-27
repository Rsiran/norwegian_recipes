import scrapy
import extruct
import html
from w3lib.html import remove_tags

class BaseNorwegianSpider(scrapy.Spider):
    """
    The parent class for all Norwegian recipe spiders.
    Handles:
    1. JSON-LD extraction (Google standard)
    2. Text cleaning (fixing &oslash; -> ø)
    3. Error handling
    """

    def parse_recipe(self, response):
        # Extract structured data
        data = extruct.extract(response.text, syntaxes=['json-ld'])
        found_recipe = False

        if data.get('json-ld'):
            for item in data['json-ld']:
                # Handle single Recipe objects
                if item.get('@type') == 'Recipe':
                    yield self.normalize_recipe(item, response.url)
                    found_recipe = True
                # Handle Graph objects (where Recipe is nested inside a list)
                elif '@graph' in item:
                    for node in item['@graph']:
                        if node.get('@type') == 'Recipe':
                            yield self.normalize_recipe(node, response.url)
                            found_recipe = True

    def normalize_recipe(self, json_data, url):
        # 1. Clean category
        # Categories can be a list ["Dessert", "Jul"] or a string "Dessert"
        raw_cat = json_data.get('recipeCategory')
        category = "Ukjent" # Default

        if isinstance(raw_cat, list):
            # Join multiple categories (e.g., "Middag", "Tradisjon")
            category = ", ".join([self.clean_text(c) for c in raw_cat])
        elif isinstance(raw_cat, str):
            category = self.clean_text(raw_cat)
        
        # 2. Existing cleaning logic...
        image = json_data.get('image')
        image_url = None
        if isinstance(image, str):
            image_url = image
        elif isinstance(image, list) and image:
            first = image[0]
            if isinstance(first, dict):
                image_url = first.get('url')
            else:
                image_url = first
        elif isinstance(image, dict):
            image_url = image.get('url')

        clean_ingredients = [
            self.clean_text(ing)
            for ing in json_data.get('recipeIngredient', [])
        ]

        # 3. Return the data (Now includes 'category')
        return {
            'url': url,
            'title': self.clean_text(json_data.get('name')),
            'description': self.clean_text(json_data.get('description')),
            'category': category,
            'prep_time': self.parse_iso_duration(json_data.get('prepTime')),
            'image_url': image_url,
            'ingredients': clean_ingredients,
            'instructions': [
                self.clean_text(step.get('text') if isinstance(step, dict) else step)
                for step in json_data.get('recipeInstructions', [])
            ]
        }

    def clean_text(self, text):
        if not text:
            return None
        # Fixes &deg; -> °, &oslash; -> ø, and removes whitespace
        return html.unescape(text).strip()

    def parse_iso_duration(self, iso_duration):
        # Placeholder for time in parsing
        if not iso_duration: return None
        return 0
