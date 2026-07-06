# Supply Chain Risk Analysis

식품 제조 공급망의 원재료 병목을 찾기 위한 그래프 분석 리포트입니다.

## Files

- `index.html`: 인터랙티브 공급망 리스크 대시보드
- `supply_nodes.csv`: 공급망 노드 목록
- `supply_edges.csv`: 공급망 엣지 목록
- `compute_supply_risk.py`: 원재료별 리스크 점수 계산 스크립트

## Main Question

원재료 하나가 중단됐을 때 어떤 중간재, 제품, 공장, 물류센터, 채널까지 영향이 전파되는지 계산해
최우선 관리 원재료를 선정합니다.

## Result

최우선 관리 대상은 다음 3개입니다.

1. 팜유
2. 소맥분(밀가루)
3. 포장필름

## How To View

브라우저에서 `index.html`을 열면 전체 78개 노드와 178개 엣지 공급망 네트워크를 확인할 수 있습니다.

## How To Recalculate

```bash
python compute_supply_risk.py
```

`networkx`가 없는 환경에서도 기본 계산 로직은 실행되도록 구성했습니다.
