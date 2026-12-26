# Tree shapes

The three `.npz` files are not in the repository; they belong in `$TFC_WORK/trees/`.

Three tree models from Poly Haven, boiled down to leaf positions and limbs for `../flora.py`:

| File | Model | Used for |
|---|---|---|
| `jacaranda_tree.npz` | [Jacaranda Tree](https://polyhaven.com/a/jacaranda_tree) | the spreading tree, and the far greenery |
| `tree_small_02.npz` | [Tree Small 02](https://polyhaven.com/a/tree_small_02) | the slender tree, and the far greenery |
| `island_tree_01.npz` | [Island Tree 01](https://polyhaven.com/a/island_tree_01) | the far greenery only |

License: CC0, public domain. Free for any use, no credit needed, and they may be passed on ([Poly Haven's license page](https://polyhaven.com/license), read 2026-12-24).

To add another tree: download its glTF (1k is plenty, only the shape is used) into `SOMEWHERE/NAME/` as `model.gltf` with its `.bin` beside it, then run `TFC_WORK=... python -I boil.py SOMEWHERE NAME`. Colors and light come from `flora.py`, not from the model.
