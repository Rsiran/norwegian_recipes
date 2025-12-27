import scrapy
from scrapy.spiders import CrawlSpider, Rule
from scrapy.linkextractors import LinkExtractor
from .base_spider import BaseNorwegianSpider

class TineCrawlSpider(CrawlSpider, BaseNorwegianSpider):
    name = 'tine'
    allowed_domains = ['tine.no']
    start_urls = [
        'https://www.tine.no/oppskrifter/middag',
        'https://www.tine.no/oppskrifter/bakst',
        'https://www.tine.no/oppskrifter/dessert',
        'https://www.tine.no/oppskrifter/drikke',
        'https://www.tine.no/oppskrifter/frokost',
        'https://www.tine.no/oppskrifter/kake',
        'https://www.tine.no/oppskrifter/lunsj',
        'https://www.tine.no/oppskrifter/tilbehør'
        ]

    # These settings help the spider behave like a human to avoid getting blocked
    custom_settings = {
        'ROBOTSTXT_OBEY': False, # Tine doesn't have a robots.txt
        'DOWNLOAD_DELAY': 0.3, # Fast, but polite
        'USER_AGENT': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'DUPEFILTER_DEBUG': True,
    }

    rules = (
        # Rule 1. If a link looks like a reecipe (it has 'oppskrifter' and is deep), scrape it!
        # Example: /oppskrifter/kaker/gjærbakst/boller
        Rule(
            LinkExtractor(allow=r'/oppskrifter/.+/.+'),
            callback='parse_recipe', # Use the parsing logic from Base Spider
            follow=True
        ),

        # Rule 2. If a link looks like a category, just follow it to find more recipes
        # Example: /oppskrifter/kaker
        Rule(
            LinkExtractor(allow=r'/oppskrifter/'),
            follow=True
        ),   
    )