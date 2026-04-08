"""
Stereo Delay — Max for Live Audio Effect
=========================================
A stereo ping-pong style delay with independent L/R delay times,
feedback, and dry/wet mix. All parameters are exposed as Live
automatable controls.

Signal chain (per channel):
    plugin~ -> tapin~/tapout~ (with feedback) -> mix with dry -> clip~ -> plugout~
"""

import maxpylang as mp

patch = mp.MaxPatch()


# ========================================
# === HELPER: live.dial objects
# ========================================
# live.dial is a Max for Live UI object unknown to MaxPyLang's object
# database, so we construct it as an abstraction and patch its JSON
# dict to use the correct maxclass and parameter attributes.

def make_live_dial(varname, longname, shortname, unitstyle, initial, min_val, max_val):
    """Create a live.dial object with proper Max for Live JSON structure."""
    obj = mp.MaxObject("live.dial", abstraction=True, inlets=1, outlets=1)
    obj._dict["box"]["maxclass"] = "live.dial"
    obj._dict["box"]["text"] = ""
    obj._dict["box"]["varname"] = varname
    obj._dict["box"]["parameter_enable"] = 1
    obj._dict["box"]["saved_attribute_attributes"] = {
        "valueof": {
            "parameter_longname": longname,
            "parameter_shortname": shortname,
            "parameter_type": 1,
            "parameter_unitstyle": unitstyle,
            "parameter_initial": [initial],
            "parameter_initial_enable": 1,
            "parameter_mmin": min_val,
            "parameter_mmax": max_val,
        }
    }
    return obj


# ========================================
# === AUDIO INPUT
# ========================================
patch.set_position(30, 30)
patch.place("comment === AUDIO INPUT ===")[0]

patch.set_position(30, 60)
plugin = patch.place("plugin~")[0]

# ========================================
# === CONTROLS (live.dial for Ableton)
# ========================================
patch.set_position(30, 120)
patch.place("comment === CONTROLS ===")[0]

# Left delay time (ms) — unitstyle 2 = milliseconds
patch.set_position(30, 160)
dial_time_l = make_live_dial("delay_time_l", "Delay L", "Del L", 2, 375, 1.0, 2000.0)
patch.place(dial_time_l)[0]

# Right delay time (ms)
patch.set_position(170, 160)
dial_time_r = make_live_dial("delay_time_r", "Delay R", "Del R", 2, 500, 1.0, 2000.0)
patch.place(dial_time_r)[0]

# Feedback (0 - 0.95) — unitstyle 1 = float
patch.set_position(310, 160)
dial_feedback = make_live_dial("feedback", "Feedback", "FB", 1, 0.4, 0.0, 0.95)
patch.place(dial_feedback)[0]

# Dry/Wet mix (0 - 1)
patch.set_position(450, 160)
dial_mix = make_live_dial("mix", "Mix", "Mix", 1, 0.5, 0.0, 1.0)
patch.place(dial_mix)[0]

# ========================================
# === SIGNAL CONVERSION FOR CONTROLS
# ========================================
patch.set_position(30, 260)
patch.place("comment === SIGNAL CONVERSION ===")[0]

# Convert control values to signals for smooth interpolation
patch.set_position(30, 290)
sig_time_l = patch.place("sig~")[0]

patch.set_position(170, 290)
sig_time_r = patch.place("sig~")[0]

patch.set_position(310, 290)
sig_fb = patch.place("sig~")[0]

patch.set_position(450, 290)
sig_mix = patch.place("sig~")[0]

# Invert mix for dry amount: dry = 1 - wet
patch.set_position(560, 290)
inv_mix = patch.place("!-~ 1.")[0]

# ========================================
# === LEFT DELAY LINE
# ========================================
patch.set_position(30, 370)
patch.place("comment === LEFT DELAY ===")[0]

patch.set_position(30, 400)
tapin_l = patch.place("tapin~ 2000")[0]

patch.set_position(30, 440)
tapout_l = patch.place("tapout~")[0]

# Feedback path: delayed signal * feedback
patch.set_position(30, 480)
fb_mult_l = patch.place("*~")[0]

# Mix: delayed * wet + dry * (1-wet)
patch.set_position(30, 520)
wet_l = patch.place("*~")[0]

patch.set_position(170, 520)
dry_l = patch.place("*~")[0]

patch.set_position(30, 560)
mix_l = patch.place("+~")[0]

# ========================================
# === RIGHT DELAY LINE
# ========================================
patch.set_position(310, 370)
patch.place("comment === RIGHT DELAY ===")[0]

patch.set_position(310, 400)
tapin_r = patch.place("tapin~ 2000")[0]

patch.set_position(310, 440)
tapout_r = patch.place("tapout~")[0]

# Feedback path
patch.set_position(310, 480)
fb_mult_r = patch.place("*~")[0]

# Mix
patch.set_position(310, 520)
wet_r = patch.place("*~")[0]

patch.set_position(450, 520)
dry_r = patch.place("*~")[0]

patch.set_position(310, 560)
mix_r = patch.place("+~")[0]

# ========================================
# === OUTPUT
# ========================================
patch.set_position(30, 620)
patch.place("comment === OUTPUT ===")[0]

patch.set_position(30, 650)
clip_l = patch.place("clip~ -1. 1.")[0]

patch.set_position(310, 650)
clip_r = patch.place("clip~ -1. 1.")[0]

patch.set_position(170, 700)
plugout = patch.place("plugout~")[0]

# ========================================
# === CONNECTIONS
# ========================================

patch.connect(
    # --- Control dials to sig~ converters ---
    [dial_time_l.outs[0], sig_time_l.ins[0]],
    [dial_time_r.outs[0], sig_time_r.ins[0]],
    [dial_feedback.outs[0], sig_fb.ins[0]],
    [dial_mix.outs[0], sig_mix.ins[0]],

    # Invert mix for dry amount
    [sig_mix.outs[0], inv_mix.ins[0]],

    # --- Left channel delay ---
    # Input + feedback sum into tapin~
    [plugin.outs[0], tapin_l.ins[0]],
    [tapin_l.outs[0], tapout_l.ins[0]],

    # Delay time controls tapout~
    [sig_time_l.outs[0], tapout_l.ins[0]],

    # Feedback: tapout * feedback -> add back to tapin
    [tapout_l.outs[0], fb_mult_l.ins[0]],
    [sig_fb.outs[0], fb_mult_l.ins[1]],
    [fb_mult_l.outs[0], tapin_l.ins[0]],

    # Wet/dry mix for left
    [tapout_l.outs[0], wet_l.ins[0]],
    [sig_mix.outs[0], wet_l.ins[1]],
    [plugin.outs[0], dry_l.ins[0]],
    [inv_mix.outs[0], dry_l.ins[1]],
    [wet_l.outs[0], mix_l.ins[0]],
    [dry_l.outs[0], mix_l.ins[1]],

    # --- Right channel delay ---
    [plugin.outs[1], tapin_r.ins[0]],
    [tapin_r.outs[0], tapout_r.ins[0]],

    [sig_time_r.outs[0], tapout_r.ins[0]],

    [tapout_r.outs[0], fb_mult_r.ins[0]],
    [sig_fb.outs[0], fb_mult_r.ins[1]],
    [fb_mult_r.outs[0], tapin_r.ins[0]],

    [tapout_r.outs[0], wet_r.ins[0]],
    [sig_mix.outs[0], wet_r.ins[1]],
    [plugin.outs[1], dry_r.ins[0]],
    [inv_mix.outs[0], dry_r.ins[1]],
    [wet_r.outs[0], mix_r.ins[0]],
    [dry_r.outs[0], mix_r.ins[1]],

    # --- Safety clipping and output ---
    [mix_l.outs[0], clip_l.ins[0]],
    [mix_r.outs[0], clip_r.ins[0]],
    [clip_l.outs[0], plugout.ins[0]],
    [clip_r.outs[0], plugout.ins[1]],
)

# === SAVE ===
patch.save("stereo_delay.amxd", device_type="audio_effect")
print("Done! Drag stereo_delay.amxd onto an audio track in Ableton Live.")
