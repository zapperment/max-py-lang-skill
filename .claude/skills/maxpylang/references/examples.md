# MaxPyLang Examples

## Hello World — Standalone Patch

A minimal sine oscillator patch.

```python
import maxpylang as mp

patch = mp.MaxPatch()
osc = patch.place("cycle~ 440")[0]
dac = patch.place("ezdac~")[0]
patch.connect([osc.outs[0], dac.ins[0]])
patch.save("hello_world.maxpat")
```

## Max for Live Audio Effect — Stereo Lowpass Filter

A lowpass filter running as an M4L audio effect.

```python
"""
Signal chain:
    plugin~ (stereo) -> lores~ (lowpass) -> clip~ -> plugout~ (stereo)
"""
import maxpylang as mp

patch = mp.MaxPatch()

# Audio input
patch.set_position(30, 30)
patch.place("comment === AUDIO INPUT ===")[0]
patch.set_position(30, 60)
plugin = patch.place("plugin~")[0]

# Left channel filter
patch.set_position(30, 120)
patch.place("comment === FILTER ===")[0]
patch.set_position(30, 150)
filt_l = patch.place("lores~ 2000 0.5")[0]

# Right channel filter
patch.set_position(200, 150)
filt_r = patch.place("lores~ 2000 0.5")[0]

# Safety limiting
patch.set_position(30, 220)
patch.place("comment === OUTPUT ===")[0]
patch.set_position(30, 250)
clip_l = patch.place("clip~ -1. 1.")[0]
patch.set_position(200, 250)
clip_r = patch.place("clip~ -1. 1.")[0]

# Output
patch.set_position(30, 290)
plugout = patch.place("plugout~")[0]

# Connections
patch.connect(
    [plugin.outs[0], filt_l.ins[0]],
    [plugin.outs[1], filt_r.ins[0]],
    [filt_l.outs[0], clip_l.ins[0]],
    [filt_r.outs[0], clip_r.ins[0]],
    [clip_l.outs[0], plugout.ins[0]],
    [clip_r.outs[0], plugout.ins[1]],
)

patch.save("m4l_audio_effect.amxd", device_type="audio_effect")
```

## Max for Live Instrument — Sine Synth

A minimal MIDI-controlled sine synth.

```python
"""
Signal chain:
    notein -> mtof -> cycle~ -> clip~ -> plugout~ (stereo)
"""
import maxpylang as mp

patch = mp.MaxPatch()

# MIDI input
patch.set_position(30, 30)
patch.place("comment === MIDI INPUT ===")[0]
patch.set_position(30, 60)
notein = patch.place("notein")[0]
patch.set_position(30, 100)
mtof = patch.place("mtof")[0]

# Oscillator
patch.set_position(30, 160)
patch.place("comment === OSCILLATOR ===")[0]
patch.set_position(30, 190)
osc = patch.place("cycle~")[0]

# Output
patch.set_position(30, 250)
patch.place("comment === OUTPUT ===")[0]
patch.set_position(30, 280)
clip = patch.place("clip~ -1. 1.")[0]
patch.set_position(30, 320)
plugout = patch.place("plugout~")[0]

# Connections
patch.connect(
    [notein.outs[0], mtof.ins[0]],
    [mtof.outs[0], osc.ins[0]],
    [osc.outs[0], clip.ins[0]],
    [clip.outs[0], plugout.ins[0]],
    [clip.outs[0], plugout.ins[1]],
)

patch.save("m4l_instrument.amxd", device_type="instrument")
```

## Generative Patch — Random Pitch Generator

Demonstrates batch object creation and iterative connections.

```python
import maxpylang as mp

patch = mp.MaxPatch()

numNotes = 12

tg = patch.place("toggle", num_objs=1, starting_pos=[0, -1])[0]
multislider = patch.place("multislider", num_objs=1, starting_pos=[0, 100])[0]

# Build unpack string dynamically
unpHelper = "unpack" + " 0." * numNotes
unp = patch.place(unpHelper, num_objs=1, starting_pos=[0, 250])[0]

# Batch-create parallel chains
mtr = patch.place("metro 100", num_objs=numNotes, starting_pos=[0, 315])
rnd = patch.place("random 500", num_objs=numNotes, starting_pos=[0, 345])
add = patch.place("+ 500", num_objs=numNotes, starting_pos=[0, 375])
num = patch.place("number", num_objs=numNotes, starting_pos=[0, 405])
cyc = patch.place("cycle~ ", num_objs=numNotes, starting_pos=[0, 435])
gn = patch.place("gain~ ", num_objs=numNotes, starting_pos=[0, 505])

mult = patch.place("*~ 0.05", num_objs=1, starting_pos=[0, 665])[0]
ez = patch.place("ezdac~ ", num_objs=1, starting_pos=[0, 700])[0]

# Connect parallel chains with zip()
patch.connect([multislider.outs[0], unp.ins[0]])

for m, r in zip(mtr, rnd):
    patch.connect([m.outs[0], r.ins[0]])
for r, a in zip(rnd, add):
    patch.connect([r.outs[0], a.ins[0]])
for a, n in zip(add, num):
    patch.connect([a.outs[0], n.ins[0]])
for n, c in zip(num, cyc):
    patch.connect([n.outs[0], c.ins[0]])
for c, g in zip(cyc, gn):
    patch.connect([c.outs[0], g.ins[0]])
for g in gn:
    patch.connect([g.outs[0], mult.ins[0]])
for m in mtr:
    patch.connect([tg.outs[0], m.ins[0]])

patch.connect(
    [mult.outs[0], ez.ins[0]],
    [mult.outs[0], ez.ins[1]],
)

# Connect unpack outlets to gain inlets
for i, g in enumerate(gn):
    patch.connect([unp.outs[i], g.ins[0]])

patch.save("random_pitch_generator.maxpat")
```

## Loading and Editing an Existing Patch

```python
import maxpylang as mp

patch = mp.MaxPatch(load_file="existing.maxpat")

# Iterate over objects
for key, obj in patch.objs.items():
    print(f"{key}: {obj.name}")

# Find a specific object by name
for k, v in patch.objs.items():
    if v._name == "makenote":
        makenote = patch.objs[k]
        break

# Add new objects and connections
csv = patch.place("csvReader")[0]
toggle = patch.place("toggle")[0]
patch.connect(
    (csv.outs[0], makenote.ins[1]),
    (toggle.outs[0], csv.ins[0]),
)

patch.save("modified.maxpat")
```

## Using Abstractions

Reference custom sub-patches that may not exist locally.

```python
import maxpylang as mp

patch = mp.MaxPatch()

# Declare an abstraction with known I/O count
synth = mp.MaxObject("my-custom-synth", abstraction=True, inlets=2, outlets=2)
patch.place(synth)

patch.save("uses_abstraction.maxpat")
```

## Using Custom Placement

Position objects precisely with `spacing_type="custom"`.

```python
import maxpylang as mp

patch = mp.MaxPatch()

obj1 = mp.MaxObject("cycle~ 440", patching_rect=[0, 0, 100, 22])
obj2 = mp.MaxObject("message hello", patching_rect=[0, 0, 40, 20])
obj3 = mp.MaxObject("number", patching_rect=[0, 0, 50, 22])

patch.place(obj1, obj2, obj3,
            spacing_type="custom",
            spacing=[(100, 100), (100, 75), (200, 75)])

patch.save("custom_layout.maxpat")
```
