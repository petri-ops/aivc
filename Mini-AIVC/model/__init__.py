"""Models for Mini-AIVC.

The naming is paper-anchored on purpose:

- ``ScGPTMini`` / ``GeneformerMini``: L0 representation reproductions.
- ``GearsMini`` / ``CpaMini`` / ``ScGenMini``: L1 perturbation reproductions.
- ``CellOTMini``: L2 cross-context reproduction.
- ``DadMini`` / ``RBioMini``: L4 closed-loop reproductions.

Phase 0 ships only the non-neural baselines; the reproductions are stubs until
their stages land.
"""

from model.baselines import MajorityModel, PCAModel
from model.cellot_mini import CellOTMini
from model.cpa_mini import CpaMini
from model.dad_mini import DadMini
from model.gears_mini import GearsMini
from model.geneformer_mini import GeneformerInSilico, GeneformerMini
from model.rbio_mini import RBioMini
from model.scgen_mini import ScGenMini
from model.scgpt_mini import ScGptGRN, ScGPTMini

__all__ = [
    "MajorityModel",
    "PCAModel",
    "ScGPTMini",
    "ScGptGRN",
    "GeneformerMini",
    "GeneformerInSilico",
    "GearsMini",
    "CpaMini",
    "ScGenMini",
    "CellOTMini",
    "DadMini",
    "RBioMini",
]
