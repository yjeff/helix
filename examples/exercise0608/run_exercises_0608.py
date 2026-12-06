"""PERT Network 全回路案例。"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import helix

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"

MODEL = """
HELIX 1

VAR ATRIB1 ENTITY

NETWORK
  CREATE(count=1) -> N1

N1: ASSIGN(ATRIB1=TNOW)
P1: PARALLEL
  PATH -> A1
  PATH -> A2
  PATH -> A3
END PARALLEL

A1: ACTIVITY(duration=TRIAG(1.0,3.0,5.0)) -> N2
A2: ACTIVITY(duration=TRIAG(3.0,6.0,9.0)) -> N3
A3: ACTIVITY(duration=TRIAG(10.0,13.0,19.0)) -> N4

N2: OBSERVE("Node 2", TNOW-ATRIB1)
P2: PARALLEL
  PATH -> A4
  PATH -> A5
END PARALLEL

A4: ACTIVITY(duration=TRIAG(3.0,9.0,12.0)) -> N5
A5: ACTIVITY(duration=TRIAG(1.0,3.0,8.0)) -> N3

N3: JOIN(count=2, merge=FIRST)
O3: OBSERVE("Node 3", TNOW-ATRIB1)
P3: PARALLEL
  PATH -> A6
  PATH -> A7
END PARALLEL

A6: ACTIVITY(duration=TRIAG(8.0,9.0,16.0)) -> N6
A7: ACTIVITY(duration=TRIAG(4.0,7.0,13.0)) -> N4

N4: JOIN(count=2, merge=FIRST)
O4: OBSERVE("Node 4", TNOW-ATRIB1)
A8: ACTIVITY(duration=TRIAG(1.0,3.0,8.0)) -> N6

N5: OBSERVE("Node 5", TNOW-ATRIB1)
A9: ACTIVITY(duration=TRIAG(3.0,6.0,9.0)) -> N6

N6: JOIN(count=3, merge=FIRST)
O6: OBSERVE("PROJ COMPLETION", TNOW-ATRIB1)
A0: ACTIVITY(duration=0) -> N1
END NETWORK
"""

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    # 1、先构造模型，便于在运行前检查语句/节点；也可以直接 
    # model = SLAM.Model.from_file(str(MODEL))
    model = helix.Model.from_source(MODEL)
    # 2、然后初始化变量和参数
    scenario = model.initialize()
    # 3、再运行
    result = scenario.run(end=8640, seed=4)
    OUT.mkdir(exist_ok=True)
    # 4、最后生成报告
    result.report(
        str(OUT / "report.md"),
        project="PERT Network",
    )
    print("report:", OUT / "report.md")

if __name__ == "__main__":
    main()