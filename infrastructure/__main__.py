"""The Pulumi entrypoint: builds the stack and exports its outputs."""

import pulumi
from fairbuddy_infrastructure.config import load_settings
from fairbuddy_infrastructure.stack import build

for key, value in build(load_settings()).items():
    pulumi.export(key, value)
