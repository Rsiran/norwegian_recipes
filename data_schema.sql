-- 1. Recipe metadata
CREATE TABLE IF NOT EXISTS recipes (
    id SERIAL PRIMARY KEY,
    url TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    prep_time_minutes INT,
    total_time_minutes INT,
    difficulty_level VARCHAR(50), 
    rating DECIMAL(3, 2),
    image_url TEXT,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Ingredients (normalized)
CREATE TABLE IF NOT EXISTS ingredients (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL
);

-- 3. Junction table (recipe <-> ingredient)
CREATE TABLE IF NOT EXISTS recipe_ingredients (
    recipe_id INT REFERENCES recipes(id),
    ingredient_id INT REFERENCES ingredients(id), -- FIXED: references ingredients, not recipes
    original_text TEXT,
    quantity DECIMAL(10,2),
    unit VARCHAR(50),
    PRIMARY KEY (recipe_id, ingredient_id)
);

-- 4. Instructions
CREATE TABLE IF NOT EXISTS instructions(
    recipe_id INT REFERENCES recipes(id),
    step_number INT,
    instruction_text TEXT,
    PRIMARY KEY (recipe_id, step_number)
);
