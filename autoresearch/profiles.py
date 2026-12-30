"""Reviewed study adapters. New studies must specify their own evidence checks."""
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path
from typing import Callable

from .p03 import summarize


@dataclass(frozen=True)
class Study:
    name: str
    package: str
    folder: Path
    summary: Callable
    archived: bool = False

    @property
    def protocol(self):
        return Path("research") / f"{self.name}-protocol.md"

    @property
    def choices(self):
        return Path("research") / f"{self.name}-choices.json"

    @property
    def archive(self):
        return Path("research") / f"{self.name}.json"


STUDIES = {"H4-P03": Study("H4-P03", "combined", Path("runs/P03"), summarize, True)}
from .p04 import summarize as summarize_p04
STUDIES["H4-P04"] = Study("H4-P04", "contextual", Path("runs/P04"), summarize_p04, True)
from .p05 import summarize as summarize_p05
STUDIES['H4-P05'] = Study('H4-P05', 'acquisition', Path('runs/P05'), summarize_p05, True)
from .p06 import summarize as summarize_p06
STUDIES['H4-P06'] = Study('H4-P06', 'hindsight', Path('runs/P06'), summarize_p06, True)
def _lazy_summary(module: str, name: str = "summary"):
    def summarize(data, choices):
        return getattr(import_module(module), name)(data, choices)

    return summarize


summarize_lm_p01 = _lazy_summary("autoresearch.lm_p01", "summarize")
STUDIES['LM-P01'] = Study('LM-P01', 'progressive', Path('runs/LM-P01'), summarize_lm_p01, True)

summarize_lm_p02 = _lazy_summary("autoresearch.lm_p02", "summarize")
STUDIES['LM-P02'] = Study('LM-P02', 'progressive2', Path('runs/LM-P02'), summarize_lm_p02, True)

summarize_lm_i01 = _lazy_summary("autoresearch.lm_i01", "summarize")
STUDIES['LM-I01'] = Study('LM-I01', 'instructstudy', Path('runs/LM-I01'), summarize_lm_i01, True)

summarize_lm_n01 = _lazy_summary("autoresearch.lm_n01", "summarize")
STUDIES['LM-N01'] = Study('LM-N01', 'naturalstudy', Path('runs/LM-N01'), summarize_lm_n01, True)

recall_summary = _lazy_summary("recallstudy.score")
STUDIES['LM-N02'] = Study('LM-N02', 'recallstudy', Path('runs/LM-N02'), recall_summary, True)


matched_summary = _lazy_summary("matchedstudy.score")
STUDIES['LM-N03'] = Study('LM-N03', 'matchedstudy', Path('runs/LM-N03'), matched_summary, True)

continual_summary = _lazy_summary("continualstudy.score")
STUDIES['LM-N04'] = Study('LM-N04', 'continualstudy', Path('runs/LM-N04'), continual_summary, True)

sequence_summary = _lazy_summary("sequence5.score")
STUDIES['LM-N05'] = Study('LM-N05', 'sequence5', Path('runs/LM-N05'), sequence_summary, True)

from ruletransfer.score import summary as rule_summary
STUDIES['LM-N06'] = Study('LM-N06', 'ruletransfer', Path('runs/LM-N06'), rule_summary, True)

from rulepractice.score import summary as practice_summary
STUDIES['LM-N07'] = Study('LM-N07','rulepractice',Path('runs/LM-N07'),practice_summary,True)

from protection8.score import summary as protection_summary
STUDIES['LM-N08']=Study('LM-N08','protection8',Path('runs/LM-N08'),protection_summary,True)

from journey9.score import summary as journey_summary
STUDIES['LM-N09'] = Study('LM-N09','journey9',Path('runs/LM-N09'),journey_summary,True)
from journey10.score import summary as calendar_summary
STUDIES['LM-N10'] = Study('LM-N10','journey10',Path('runs/LM-N10'),calendar_summary,True)

from style11.score import summary as style_summary
STUDIES["LM-N11"] = Study("LM-N11", "style11", Path("runs/LM-N11"), style_summary, True)

from style12.score import summary as trained_style_summary
STUDIES["LM-N12"] = Study("LM-N12", "style12", Path("runs/LM-N12"), trained_style_summary, True)

from resourcechoice.score import summary as choice_summary
STUDIES["MC-01"] = Study("MC-01", "resourcechoice", Path("runs/MC-01"), choice_summary, True)

from interface02.score import summary as interface_summary
STUDIES["MC-02"] = Study("MC-02", "interface02", Path("runs/MC-02"), interface_summary, True)

from skills03.score import summary as skills_summary
STUDIES["MC-03"] = Study("MC-03", "skills03", Path("runs/MC-03"), skills_summary, True)

from encoding04.score import summary as encoding_summary
STUDIES["MC-04"] = Study("MC-04", "encoding04", Path("runs/MC-04"), encoding_summary, True)

from promptaudit.score import summary as prompt_summary
STUDIES["PA-01"] = Study("PA-01", "promptaudit", Path("runs/PA-01"), prompt_summary, True)

from naturalio.score import summary as natural_interface_summary
STUDIES["PA-02"] = Study("PA-02","naturalio",Path("runs/PA-02"),natural_interface_summary,True)

from recovery01.score import summary as recovery_summary
STUDIES["RC-01"] = Study("RC-01","recovery01",Path("runs/RC-01"),recovery_summary,True)

from life.score import summary as life_summary
STUDIES["LIFE-01"] = Study("LIFE-01","life",Path("runs/LIFE-01"),life_summary,True)


from life02.score import summary as recovery_life_summary
STUDIES["LIFE-02"] = Study("LIFE-02","life02",Path("runs/LIFE-02"),recovery_life_summary,True)


from life03.score import summary as daily_summary
STUDIES["LIFE-03"] = Study("LIFE-03","life03",Path("runs/LIFE-03"),daily_summary,True)


from life04.score import summary as destination_summary
STUDIES["LIFE-04"] = Study("LIFE-04","life04",Path("runs/LIFE-04"),destination_summary,True)


from life05.score import summary as layout_summary
STUDIES["LIFE-05"] = Study("LIFE-05","life05",Path("runs/LIFE-05"),layout_summary,True)


from life06.score import summary as component_summary
STUDIES["LIFE-06"] = Study("LIFE-06","life06",Path("runs/LIFE-06"),component_summary,True)


from life07.score import summary as history_summary
STUDIES["LIFE-07"] = Study("LIFE-07","life07",Path("runs/LIFE-07"),history_summary,True)


from life08.score import summary as episodic_summary
STUDIES["LIFE-08"] = Study("LIFE-08","life08",Path("runs/LIFE-08"),episodic_summary,True)

from life09.score import summary as aging_summary
STUDIES["LIFE-09"] = Study("LIFE-09","life09",Path("runs/LIFE-09"),aging_summary,True)
from life10.score import summary as seeking_summary
STUDIES["LIFE-10"] = Study("LIFE-10","life10",Path("runs/LIFE-10"),seeking_summary,True)
from life11.score import summary as feedback_summary
STUDIES["LIFE-11"] = Study("LIFE-11","life11",Path("runs/LIFE-11"),feedback_summary,True)
from life11b.score import summary as demo_summary
STUDIES["LIFE-11B"] = Study("LIFE-11B","life11b",Path("runs/LIFE-11B"),demo_summary,True)
from life12.score import summary as foundation_summary
STUDIES["LIFE-12"] = Study("LIFE-12","life12",Path("runs/LIFE-12"),foundation_summary,True)
from life13.score import summary as library_summary
STUDIES["LIFE-13"] = Study("LIFE-13","life13",Path("runs/LIFE-13"),library_summary,True)
from life14.score import summary as campus_summary
STUDIES["LIFE-14"] = Study("LIFE-14","life14",Path("runs/LIFE-14"),campus_summary,True)
from life15.score import summary as rehearsal_summary
STUDIES["LIFE-15"] = Study("LIFE-15","life15",Path("runs/LIFE-15"),rehearsal_summary,True)
from life16.score import summary as practice_summary
STUDIES["LIFE-16"] = Study("LIFE-16","life16",Path("runs/LIFE-16"),practice_summary,True)
from life17.score import summary as credit_summary
STUDIES["LIFE-17"] = Study("LIFE-17","life17",Path("runs/LIFE-17"),credit_summary,True)
from life18.score import summary as recovery18_summary
STUDIES["LIFE-18"] = Study("LIFE-18","life18",Path("runs/LIFE-18"),recovery18_summary,True)
from life19.score import summary as reconsider_summary
STUDIES["LIFE-19"] = Study("LIFE-19","life19",Path("runs/LIFE-19"),reconsider_summary,True)
from pa03.score import summary as prompt3_summary
STUDIES["PA-03"] = Study("PA-03","pa03",Path("runs/PA-03"),prompt3_summary,True)
from pa04.score import summary as pipeline4_summary
STUDIES["PA-04"] = Study("PA-04","pa04",Path("runs/PA-04"),pipeline4_summary,True)
from pa05.score import summary as plain5_summary
STUDIES["PA-05"] = Study("PA-05","pa05",Path("runs/PA-05"),plain5_summary,True)
from genesis01.score import summary as genesis_summary
STUDIES["GENESIS-01"] = Study("GENESIS-01","genesis01",Path("runs/GENESIS-01"),genesis_summary,True)
from genesis02.score import summary as foundation2_summary
STUDIES["GENESIS-02"] = Study("GENESIS-02","genesis02",Path("runs/GENESIS-02"),foundation2_summary,True)
from genesis03.score import summary as diagnosis_summary
STUDIES["GENESIS-03"] = Study("GENESIS-03","genesis03",Path("runs/GENESIS-03"),diagnosis_summary,True)
from genesis04.score import summary as qwen_summary
STUDIES["GENESIS-04"] = Study("GENESIS-04","genesis04",Path("runs/GENESIS-04"),qwen_summary,True)
from genesis05.score import summary as sorting_summary
STUDIES["GENESIS-05"] = Study("GENESIS-05","genesis05",Path("runs/GENESIS-05"),sorting_summary,True)
from genesis06.score import summary as judgment_summary
STUDIES["GENESIS-06"] = Study("GENESIS-06","genesis06",Path("runs/GENESIS-06"),judgment_summary,True)
from genesis07.score import summary as evidence_summary
STUDIES["GENESIS-07"] = Study("GENESIS-07","genesis07",Path("runs/GENESIS-07"),evidence_summary,True)
from genesis08.score import summary as matched8_summary
STUDIES["GENESIS-08"] = Study("GENESIS-08","genesis08",Path("runs/GENESIS-08"),matched8_summary,True)
from genesis09.score import summary as terminal9_summary
STUDIES["GENESIS-09"] = Study("GENESIS-09","genesis09",Path("runs/GENESIS-09"),terminal9_summary,True)
from genesis10.score import summary as paired10_summary
STUDIES["GENESIS-10"] = Study("GENESIS-10","genesis10",Path("runs/GENESIS-10"),paired10_summary)
from .genesis11 import summary as genesis11_summary
STUDIES["GENESIS-11"] = Study("GENESIS-11","genesis11",Path("runs/GENESIS-11"),genesis11_summary,True)
from genesis12.score import summary as genesis12_summary
STUDIES["GENESIS-12"] = Study("GENESIS-12","genesis12",Path("runs/GENESIS-12"),genesis12_summary,True)
from genesis13.score import summary as genesis13_summary
STUDIES["GENESIS-13"] = Study("GENESIS-13","genesis13",Path("runs/GENESIS-13"),genesis13_summary,True)

from genesis14.score import summary as genesis14_summary
STUDIES["GENESIS-14"] = Study("GENESIS-14","genesis14",Path("runs/GENESIS-14"),genesis14_summary,True)

from genesis15.score import summary as genesis15_summary
STUDIES["GENESIS-15"] = Study("GENESIS-15","genesis15",Path("runs/GENESIS-15"),genesis15_summary,True)


from genesis16r1.score import summary as genesis16r1_summary
STUDIES["GENESIS-16R1"] = Study("GENESIS-16R1","genesis16r1",Path("runs/GENESIS-16R1"),genesis16r1_summary,True)

from genesis17.score import summary as genesis17_summary
STUDIES["GENESIS-17"] = Study("GENESIS-17","genesis17",Path("runs/GENESIS-17"),genesis17_summary,True)

from genesis18.score import summary as genesis18_summary
STUDIES["GENESIS-18"] = Study("GENESIS-18","genesis18",Path("runs/GENESIS-18"),genesis18_summary,True)

from genesis18r1.score import summary as genesis18r1_summary
STUDIES["GENESIS-18R1"] = Study("GENESIS-18R1","genesis18r1",Path("runs/GENESIS-18R1"),genesis18r1_summary,True)

from genesis19.score import summary as genesis19_summary
STUDIES["GENESIS-19"] = Study("GENESIS-19","genesis19",Path("runs/GENESIS-19"),genesis19_summary,True)

from genesis19r1.score import summary as genesis19r1_summary
STUDIES["GENESIS-19R1"] = Study("GENESIS-19R1","genesis19r1",Path("runs/GENESIS-19R1"),genesis19r1_summary,True)

from genesis19r2.score import summary as genesis19r2_summary
STUDIES["GENESIS-19R2"] = Study("GENESIS-19R2","genesis19r2",Path("runs/GENESIS-19R2"),genesis19r2_summary,True)

from genesis19r3.score import summary as genesis19r3_summary
STUDIES["GENESIS-19R3"] = Study("GENESIS-19R3","genesis19r3",Path("runs/GENESIS-19R3"),genesis19r3_summary,True)

from genesis19r4.score import summary as genesis19r4_summary
STUDIES["GENESIS-19R4"] = Study("GENESIS-19R4","genesis19r4",Path("runs/GENESIS-19R4"),genesis19r4_summary,False)

from genesis20.score import summary as genesis20_summary
STUDIES["GENESIS-20"] = Study("GENESIS-20","genesis20",Path("runs/GENESIS-20"),genesis20_summary,True)

from genesis21.score import summary as genesis21_summary
STUDIES["GENESIS-21"] = Study("GENESIS-21","genesis21",Path("runs/GENESIS-21"),genesis21_summary,False)

from genesis22.score import summary as genesis22_summary
STUDIES["GENESIS-22"] = Study("GENESIS-22","genesis22",Path("runs/GENESIS-22"),genesis22_summary,False)

from genesis23.score import summary as genesis23_summary
STUDIES["GENESIS-23"] = Study("GENESIS-23","genesis23",Path("runs/GENESIS-23"),genesis23_summary,True)
STUDIES["GENESIS-23R1"] = Study("GENESIS-23R1","genesis23",Path("runs/GENESIS-23R1"),genesis23_summary,False)

from genesis24.score import summary as genesis24_summary
STUDIES["GENESIS-24"] = Study("GENESIS-24","genesis24",Path("runs/GENESIS-24-retry-01"),genesis24_summary,False)
