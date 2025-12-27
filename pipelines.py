import psycopg2
from .normalizer import NorwegianIngredientParser

class PostgresPipeline:
    def __init__(self, host, user, password, dbname):
        self.host = host
        self.user = user
        self.password = password
        self.dbname = dbname
        self.parser = NorwegianIngredientParser()

    @classmethod
    def from_crawler(cls, crawler):
        # Pulls database credentials from settings.py
        return cls(
            host=crawler.settings.get('DB_HOST'),
            user=crawler.settings.get('DB_USER'),
            password=crawler.settings.get('DB_PASSWORD'),
            dbname=crawler.settings.get('DB_NAME')
        )
    
    def open_spider(self, spider):
        # Establish connection when spider starts
        self.connection = psycopg2.connect(
            host=self.host,
            user=self.user,
            password=self.password,
            dbname=self.dbname
        )
        self.cur = self.connection.cursor()

    def close_spider(self, spider):
        # Close connection when spider finishes
        self.cur.close()
        self.connection.close()

    def process_item(self, item, spider):
        try:
            # 1. Insert or UPDATE recipe
            self.cur.execute("""
                INSERT INTO recipes (url, title, description, category, prep_time_minutes, image_url)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (url) DO UPDATE SET
                    title = EXCLUDED.title,
                    description = EXCLUDED.description,
                    prep_time_minutes = EXCLUDED.prep_time_minutes,
                    category = EXCLUDED.category,
                    image_url = EXCLUDED.image_url,
                    scraped_at = NOW()
                RETURNING id;
            """, (
                item['url'],
                item['title'],
                item['description'],
                item['category'],
                item['prep_time'], # Ensure this is an int or None
                item['image_url'] # Make sure your spider yields this is available
            ))

            recipe_id = self.cur.fetchone()[0]
        
            # 2. CLEANUP: Delete our old child data for this recipe
            self.cur.execute("DELETE FROM recipe_ingredients WHERE recipe_id = %s", (recipe_id,))
            self.cur.execute("DELETE FROM instructions WHERE recipe_id =  %s", (recipe_id,))

            # 3. PROCESS INGREDIENTS
            for raw_ingredient in item.get('ingredients', []):
                # Normalize the text
                parsed = self.parser.parse(raw_ingredient)
                if not parsed or not parsed['name']:
                    continue

                # A. Insert Ingredient Name (if new)
                self.cur.execute("""
                    INSERT INTO ingredients (name)
                    VALUES (%s)
                    ON CONFLICT (name) DO NOTHING
                """, (parsed['name'],))

                # B. Get ingredient ID
                self.cur.execute("SELECT id FROM ingredients WHERE name = %s", (parsed['name'],))
                ingredient_id = self.cur.fetchone()[0]

                # C. Link recipe to ingredient
                self.cur.execute("""
                    INSERT INTO recipe_ingredients (recipe_id, ingredient_id, original_text, quantity, unit)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                """, (
                    recipe_id,
                    ingredient_id,
                    parsed['original'],
                    parsed['quantity'],
                    parsed['unit']
                ))

            # 4. PROCESS INSTRUCTIONS
            for index, step_text in enumerate(item.get('instructions', []), start=1):
                if step_text:
                    self.cur.execute("""
                        INSERT INTO instructions (recipe_id, step_number, instruction_text)
                        VALUES (%s, %s, %s)
                        ON CONFLICT DO NOTHING
                    """, (recipe_id, index, step_text))

            # Commit the transaction for this recipe
            self.connection.commit()

        except Exception as e:
            self.connection.rollback()
            spider.logger.error(f"Error saving recipe {item.get('url')}: {e}")

        return item