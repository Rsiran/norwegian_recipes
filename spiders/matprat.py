import scrapy
from scrapy.spiders import SitemapSpider
from .base_spider import BaseNorwegianSpider

class MatpratSitemapSpider(SitemapSpider, BaseNorwegianSpider):
    name = 'matprat'
    allowed_domains = ['matprat.no']
    sitemap_urls = ['https://www.matprat.no/sitemap.xml']

    sitemap_rules = [
        ('/oppskrifter/', 'parse_recipe'),
    ]

    custom_settings = {
        'ROBOTSTXT_OBEY': False,
        'DOWNLOAD_DELAY': 0.3,
        'USER_AGENT': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    }