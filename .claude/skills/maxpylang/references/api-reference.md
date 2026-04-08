# MaxPyLang API Reference

## MaxPatch

The main class for creating and editing Max patches.

### Constructor

```python
import maxpylang as mp

# Create a new empty patch
patch = mp.MaxPatch()

# Load an existing patch
patch = mp.MaxPatch(load_file="existing.maxpat")

# Full signature
patch = mp.MaxPatch(template=None, load_file=None, reorder=True, verbose=True)
```

### Methods

#### `place(*objs, num_objs=1, spacing_type="grid", spacing=[80,80], starting_pos=None)`

Place objects into the patch. **Always returns a list** of `MaxObject`.

```python
# Single object — must index [0]
osc = patch.place("cycle~ 440")[0]

# Multiple identical objects
toggles = patch.place("toggle", num_objs=10, starting_pos=[0, 100])

# Multiple different objects
patch.place(obj1, obj2, obj3, spacing_type="custom",
            spacing=[(x1,y1), (x2,y2), (x3,y3)])

# With attributes (@ syntax)
filt = patch.place("lores~ 2000 0.5")[0]
metro = patch.place("metro 500 @active 1")[0]
```

Spacing types:
- `"grid"` (default) — grid layout with `spacing=[dx, dy]`
- `"custom"` — explicit positions via `spacing=[(x1,y1), (x2,y2), ...]`

#### `connect(*connections)`

Connect objects via their outlets and inlets.

```python
# Single connection
patch.connect([osc.outs[0], dac.ins[0]])

# Multiple connections
patch.connect(
    [osc.outs[0], gain.ins[0]],
    [gain.outs[0], dac.ins[0]],
    [gain.outs[0], dac.ins[1]],
)

# Tuple syntax also works
patch.connect((osc.outs[0], gain.ins[0]))
```

Each connection is `[source_outlet, destination_inlet]` — always source first, destination second.

#### `set_position(x, y)`

Set the cursor position for the next `place()` call.

```python
patch.set_position(30, 60)
obj = patch.place("cycle~ 440")[0]  # placed at (30, 60)
```

**Important:** Call this before each `place()` or objects will stack at (0, 0).

#### `save(filename, device_type=None, verbose=True, check=True)`

Save the patch to a file.

```python
# Standalone Max patch
patch.save("mypatch.maxpat")
patch.save("mypatch")  # .maxpat auto-appended

# Max for Live devices
patch.save("effect.amxd", device_type="audio_effect")
patch.save("synth.amxd", device_type="instrument")
patch.save("midi_fx.amxd", device_type="midi_effect")
```

Valid `device_type` values: `"audio_effect"`, `"midi_effect"`, `"instrument"`

#### `replace(key, new_obj_text, abstraction=False, keep_connections=True)`

Replace an existing object in the patch.

#### `delete(key)`

Delete an object from the patch.

#### `inspect()`

Print a summary of all objects and connections.

#### `check()`

Run validation checks on the patch.

### Properties

- `patch.objs` — dict of all objects in the patch (key -> MaxObject)


## MaxObject

Represents a single Max object.

### Constructor

```python
# From in-box text (standard usage via place())
osc = patch.place("cycle~ 440")[0]

# Direct construction
obj = mp.MaxObject("cycle~ 440")

# Abstraction (custom sub-patch)
synth = mp.MaxObject("my_synth", abstraction=True, inlets=2, outlets=2)

# With explicit position
obj = mp.MaxObject("cycle~ 440", patching_rect=[x, y, width, height])
```

### Properties

- `obj.name` / `obj._name` — the object name (e.g., `"cycle~"`)
- `obj.ins` — list of `Inlet` objects (0-indexed)
- `obj.outs` — list of `Outlet` objects (0-indexed)

### Methods

- `obj.edit(text_add="append", text=None, **extra_attribs)` — modify in-box text or attributes
- `obj.move(x, y)` — reposition the object
- `obj.notknown()` — returns `True` if the object name was not recognised (0 inlets/outlets)


## Inlet / Outlet

Represent connection points on objects.

### Properties

- `xlet.parent` — the parent MaxObject
- `xlet.index` — 0-based index
- `xlet.types` — connection types
- `inlet.sources` — connected outlets (Inlet only)
- `outlet.destinations` — connected inlets (Outlet only)


## Utility Functions

```python
# Import object stubs for IDE autocomplete
from maxpylang.objects import cycle_tilde, ezdac_tilde

# Naming convention for stubs:
#   ~ becomes _tilde
#   . becomes _
#   - becomes _

# Save/load .amxd files directly
mp.save_amxd(patcher_dict, filename, device_type)
mp.load_amxd(filename)  # returns (patcher_dict, device_type)
```


## Gotchas

1. **`place()` always returns a list** — always use `[0]` for a single object
2. **Set position before every `place()`** — or objects pile up at (0, 0)
3. **Object names are case-sensitive** — must match Max names exactly
4. **Inlet/outlet indices are 0-based** — `obj.ins[0]` is the first inlet
5. **Coordinates are floats** — but integers work fine too
6. **Typos cause `UnknownObjectWarning`** — the object gets 0 inlets/outlets
7. **Batch placement** — `num_objs=N` creates N copies; the list is iterable
