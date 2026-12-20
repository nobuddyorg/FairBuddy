"""Settings shared by all infrastructure modules."""

from urllib.parse import urlsplit

import pulumi

SITE_URL = "https://nobuddy.org/FairBuddy"
LOCAL_URL = "http://localhost:3000"

stack = pulumi.get_stack()
prefix = f"fairbuddy-{stack}"
protect = pulumi.Config("fairbuddy").get_bool("protect") or False
app_urls = [SITE_URL] if protect else [SITE_URL, LOCAL_URL]
app_origins = [f"{url.scheme}://{url.netloc}" for url in map(urlsplit, app_urls)]
