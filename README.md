# Graph Algorithm Visualizer

An interactive Pygame app for building a graph by hand and watching classic
graph algorithms run over it step by step.

## Setup

```bash
cd ~/projects/graph-visualizer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

## Editing the graph

- **Click empty space** — add a node
- **Click a node, then click another node** — add an edge between them
  (click the same node twice to cancel)
- **Right-click a node** — set it as the START node
- **Shift+right-click a node** — set it as the END node
- **Right-click and drag a node** — move it
- **X** (while hovering a node or edge) — delete it
- **D** — toggle directed / undirected
- **W** — toggle weighted edges (prompts for a weight when adding an edge)
- **C** — clear the whole graph
- **S / L** — save / load the graph to `graph.json`

## Running an algorithm

Press a number key to pick an algorithm, then **Space** to play, **N** to
step forward, **P** to step back, **+/-** to change speed, **Esc** to reset
the run.

| Key | Algorithm | Needs |
|---|---|---|
| 1 | BFS | start (end optional) |
| 2 | DFS | start (end optional) |
| 3 | Dijkstra | start (end optional) |
| 4 | A* | start + end |
| 5 | Prim's MST | start |
| 6 | Kruskal's MST | — |
| 7 | Topological sort | directed graph |
| 8 | Cycle detection | — |

## Project layout

```
src/
  graph.py            graph data structure (nodes, weighted/directed edges)
  algorithms/          one file per algorithm, each a generator yielding Step
  visualizer/           Pygame app: rendering, sidebar UI, event handling
main.py                 entry point
```

Every algorithm is a plain generator function that yields a `Step` after
each meaningful unit of work (visit a node, relax an edge, ...). The app
just pulls steps off the generator and renders whatever fields are
populated, so adding a new algorithm doesn't require any visualizer changes
— write a generator, register it in `src/algorithms/__init__.py` and
`ALGO_FUNCS` in `src/visualizer/app.py`, and add it to the sidebar list in
`src/visualizer/ui.py`.

## License

MIT, see [LICENSE](LICENSE).
