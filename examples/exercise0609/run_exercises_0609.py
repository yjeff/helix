"""Traffic Light 全回路案例。"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import helix

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"

MODEL = """
HELIX 1

RESOURCE start1(capacity=1)
RESOURCE start2(capacity=1)
GATE light1(state=CLOSED)
GATE light2(state=CLOSED)
VAR cretime ENTITY
VAR xx1 global
VAR xx2 global

NETWORK
  ; Light 1 arrivals
			CREATE(interval=EXPON(9.0))
			ASSIGN(cretime=TNOW) 
			AWAIT(resource=start1)
			AWAIT(gate=light1)
			OBSERVE("WAIT TIME in LIGHT1", TNOW - cretime)
			IF TNOW > cretime -> L1_wait
        	ELSE -> L1_NO_WAIT
L1_wait: 	ACTIVITY(duration=2) -> L1_FREE
L1_NO_WAIT: ACTIVITY(duration=0) -> L1_FREE
L1_FREE: 	FREE(resource=start1) 
			EXIT

  ; Light 2 arrivals
			CREATE(interval=EXPON(12.0))
			ASSIGN(cretime=TNOW)
			AWAIT(resource=start2)
			AWAIT(gate=light2)
			OBSERVE("WAIT TIME in LIGHT2", TNOW - cretime) 
			IF TNOW > cretime -> L2_SERVICE
        	ELSE -> L2_NO_WAIT
L2_SERVICE: ACTIVITY(duration=2) -> L2_FREE
L2_NO_WAIT: ACTIVITY(duration=0) -> L2_FREE
L2_FREE: 	FREE(resource=start2) 
			EXIT

  ; Traffic light controller: one entity loops forever
 			CREATE(count=1)
			ACTIVITY(duration=55)
T_OPEN1: 	OPEN(gate=light1)
			ACTIVITY(duration=xx1)
			CLOSE(gate=light1)
			ACTIVITY(duration=55) 
			OPEN(gate=light2)
			ACTIVITY(duration=xx2)
			CLOSE(gate=light2)
			ACTIVITY(duration=55) -> T_OPEN1
END NETWORK
"""

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    # 1、先构造模型，便于在运行前检查语句/节点；也可以直接 
    # model = SLAM.Model.from_file(str(MODEL))
    model = helix.Model.from_source(str(MODEL))
    # 2、然后初始化变量和参数
    scenerio = model.initialize(
        initial={'xx1':60, 'xx2':45}
        )
    # 3、再运行
    result = scenerio.run(end=3600, seed=4)
    OUT.mkdir(exist_ok=True)
    # 4、最后生成报告
    result.report(
        str(OUT / "report.md"),
        project="Traffic Light",
    )
    print("report:", OUT / "report.md")

if __name__ == "__main__":
    main()