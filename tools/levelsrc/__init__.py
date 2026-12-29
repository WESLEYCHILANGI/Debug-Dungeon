"""Level source modules. Each act module exports LEVELS: list[dict]."""

from . import act1, act2, act3, act4, act5

ALL_LEVELS = act1.LEVELS + act2.LEVELS + act3.LEVELS + act4.LEVELS + act5.LEVELS
