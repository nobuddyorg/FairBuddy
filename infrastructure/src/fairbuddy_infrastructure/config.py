"""Stack settings, read from the Pulumi config (namespace `fairbuddy`)."""

from dataclasses import dataclass
from urllib.parse import urlsplit

import pulumi

DEFAULT_SITE_URL = "https://nobuddy.org/FairBuddy"
DEFAULT_LAMBDA_PACKAGE = "../build/lambda/api"
LOCAL_ORIGIN = "http://localhost:3000"


@dataclass(frozen=True, slots=True)
class Settings:
    """Everything a stack varies on."""

    stack: str
    site_url: str = DEFAULT_SITE_URL
    protect: bool = False
    local_dev: bool = True
    lambda_package: str = DEFAULT_LAMBDA_PACKAGE

    @property
    def origin(self) -> str:
        """Scheme and host of the site, which the API allows for CORS."""
        parts = urlsplit(self.site_url)
        return f"{parts.scheme}://{parts.netloc}"

    @property
    def allowed_origins(self) -> list[str]:
        """Origins the API accepts; local dev adds the Next.js dev server."""
        return [self.origin, LOCAL_ORIGIN] if self.local_dev else [self.origin]

    @property
    def app_urls(self) -> list[str]:
        """Base URLs of the frontend, used for login callbacks and logout."""
        site = self.site_url.rstrip("/")
        return [site, LOCAL_ORIGIN] if self.local_dev else [site]


def load_settings() -> Settings:
    """Read the settings of the current stack.

    `fairbuddy:protect` (default false) turns on deletion protection for data and users, for production.
    `fairbuddy:localDev` (default: not protected) also allows http://localhost:3000.
    """
    config = pulumi.Config("fairbuddy")
    protect = config.get_bool("protect") or False
    local_dev = config.get_bool("localDev")
    return Settings(
        stack=pulumi.get_stack(),
        site_url=config.get("siteUrl") or DEFAULT_SITE_URL,
        protect=protect,
        local_dev=(not protect) if local_dev is None else local_dev,
        lambda_package=config.get("lambdaPackage") or DEFAULT_LAMBDA_PACKAGE,
    )
