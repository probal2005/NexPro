"""Names exported by the built-in module loader."""

from nexpro.host import HOST_MODULES
from nexpro.interop import ANALYTICS_MODULES
from nexpro.standard import STANDARD_MODULES
from nexpro.web_api import WEB_MODULES

MODULES = STANDARD_MODULES | HOST_MODULES | ANALYTICS_MODULES | WEB_MODULES
