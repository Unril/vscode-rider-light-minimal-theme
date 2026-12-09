# ColorAide Reference (`theme_gen` Baseline)

Compiled from the official ColorAide documentation and verified against the installed **`coloraide 8.17.1`** runtime in this repository (extracted 2026-12-09).

## Source Pages

| Topic | Documentation Page | Used in `theme_gen` |
| --- | --- | --- |
| Core `Color` Object & Defaults | [The Color Object](https://facelessuser.github.io/coloraide/color/) | `Color`, `clone()`, `convert()` |
| Coordinates, `NaN`, Achromatic | [Manipulating Colors](https://facelessuser.github.io/coloraide/manipulation/) | `get()`, `set()`, `coords()`, `alpha()`, `c[-1]` |
| Relative Luminance & Contrast | [Contrast](https://facelessuser.github.io/coloraide/contrast/) | `contrast()` (`wcag21`) |
| Interpolation, Mixing & Steps | [Color Interpolation](https://facelessuser.github.io/coloraide/interpolation/) | Premultiplied linear interpolation of fitted sRGB endpoints |
| Gamut Checks & Gamut Mapping | [Gamut Mapping](https://facelessuser.github.io/coloraide/gamut/) | `fit("srgb", method="raytrace")` |
| Color Harmonies & Wheel | [Color Harmonies](https://facelessuser.github.io/coloraide/harmonies/) | Background reference for the syntax palette's fixed 45° offsets |
| Compositing & Blending | [Compositing and Blending](https://facelessuser.github.io/coloraide/compositing/) | `Color.layer()` for emitted contrast, `TCol.over()` for full-precision compositing |
| String Serialization & Rounding | [String Output](https://facelessuser.github.io/coloraide/strings/) | `to_string()` vs `TCol._build_hex()` |
| Color Spaces Overview | [Color Spaces](https://facelessuser.github.io/coloraide/colors/) | Registered space graph & IDs |
| OkLCh Space | [OkLCh](https://facelessuser.github.io/coloraide/colors/oklch/) | Primary internal space of `TCol` |
| Lab D65 Space | [Lab D65](https://facelessuser.github.io/coloraide/colors/lab_d65/) | `TCol.from_lab_l()` perceptual lightness tiers |
| sRGB Space | [sRGB](https://facelessuser.github.io/coloraide/colors/srgb/) | Gamut target, contrast, hex output |
| Full Method Signatures | [Color API](https://facelessuser.github.io/coloraide/api/) | Method parameters, defaults, return types |

Additional upstream reference pages (not currently used directly in `theme_gen/`): [Color Distance (`delta_e`)](https://facelessuser.github.io/coloraide/distance/), [Chromatic Adaptation](https://facelessuser.github.io/coloraide/cat/), [Plugins](https://facelessuser.github.io/coloraide/plugins/), [Filters](https://facelessuser.github.io/coloraide/filters/), [Advanced Topics](https://facelessuser.github.io/coloraide/advanced/).

## Contents

- [Verified `coloraide 8.17.1` Defaults & Codebase Map](#verified-coloraide-8171-defaults--codebase-map)
- [The `Color` Object](#the-color-object)
- [Color Spaces Used by `theme_gen`](#color-spaces-used-by-theme_gen)
- [Manipulating Coordinates, `NaN`, and Achromatic Colors](#manipulating-coordinates-nan-and-achromatic-colors)
- [Contrast and Relative Luminance](#contrast-and-relative-luminance)
- [Gamut Checking and Gamut Mapping](#gamut-checking-and-gamut-mapping)
- [Interpolation, Mixing, and Steps](#interpolation-mixing-and-steps)
- [Color Harmonies](#color-harmonies)
- [Alpha Compositing and Blending](#alpha-compositing-and-blending)
- [String Serialization and Rounding](#string-serialization-and-rounding)
- [Key Gotchas for `theme_gen`](#key-gotchas-for-theme_gen)

---

## Verified `coloraide 8.17.1` Defaults & Codebase Map

### Runtime Defaults vs Upstream Doc Discrepancies

Verified directly against installed `coloraide 8.17.1` (note three stale defaults still printed in upstream doc tables):

| Class Attribute | Actual `8.17.1` Value | Upstream Doc Note |
| --- | --- | --- |
| `Color.FIT` | `"raytrace"` | `color/` and `api/` tables still list pre-8.0 `"lch-chroma"`; `gamut/` documents the 8.0 switch to `"raytrace"` |
| `Color.INTERPOLATE` | `"oklab"` | `api/` still lists `"lab"` in `interpolate`/`steps`/`discrete` tables; `color/` and `interpolation/` correctly state `"oklab"` |
| `Color.INTERPOLATOR` | `"linear"` | Matches docs |
| `Color.ROUNDING` | `"digits"` | `color/` still lists legacy `DECIMAL = True`; `strings/` documents `digits` / `sigfig` / `decimal` |
| `Color.PRECISION` | `5` | Significant figures / digits (`0` = integers, `-1` = full) |
| `Color.DELTA_E` | `"76"` | CIE76 default (`"2000"`, `"ok"`, etc. also registered) |
| `Color.HARMONY` | `"oklch"` | Matches docs |
| `Color.CONTRAST` | `"wcag21"` | Only `"wcag21"` is registered on default `Color` |
| `Color.AVERAGE` | `"srgb-linear"` | Matches docs |
| `Color.CHROMATIC_ADAPTATION` | `"bradford"` | Matches docs |
| `Color.CCT` | `"robertson-1968"` | Matches docs |
| `Color.POWERLESS` | `False` | Experimental CSS powerless-hue flag |
| `Color.CARRYFORWARD` | `False` | Experimental CSS carry-forward flag |

### Default Registered Plugins on `coloraide.Color` (`8.17.1`)

- **Color spaces (`27`):** `a98-rgb`, `a98-rgb-linear`, `display-p3`, `display-p3-linear`, `hsl`, `hsv`, `hwb`, `ictcp`, `jzazbz`, `jzczhz`, `lab`, `lab-d65`, `lch`, `lch-d65`, `oklab`, `oklch`, `prophoto-rgb`, `prophoto-rgb-linear`, `rec2020`, `rec2020-linear`, `rec2100-hlg`, `rec2100-linear`, `rec2100-pq`, `srgb`, `srgb-linear`, `xyz-d50`, `xyz-d65`.
- **Gamut mappers (`FIT_MAP` + built-in `clip`):** `clip` (reserved, cannot be unregistered), `lch-chroma`, `minde-chroma`, `oklch-chroma`, `raytrace` (default), `scale`, `scale-luminance`. (`ColorAll` additionally registers `hct-chroma` and `oklch-cubic`.)
- **Special gamuts (`GAMUT_MAP`):** `macadam-limits`, `pointer-gamut`, `visible-spectrum`.
- **Contrast (`CONTRAST_MAP`):** `wcag21` (default). (`ColorAll` additionally registers `lstar`.)
- **Interpolators (`INTERPOLATE_MAP`):** `bspline`, `continuous`, `css-linear`, `linear` (default), `monotone`, `natural`. (`ColorAll` additionally registers `catrom`, `spectral`, `spectral-continuous`.)
- **Delta E (`DE_MAP`):** `2000`, `76` (default), `94`, `cmc`, `hyab`, `itp`, `jz`, `ok`.
- **Filters (`FILTER_MAP`):** `brightness`, `contrast`, `deutan`, `grayscale`, `hue-rotate`, `invert`, `opacity`, `protan`, `saturate`, `sepia`, `tritan`.
- **CCT (`CCT_MAP`):** `ohno-2013`, `robertson-1968` (default).
- **Harmonies (`harmonies.SUPPORTED`):** `analogous`, `complement`, `mono`, `rectangle`, `split`, `square`, `triad`, `wheel`.

### Where `theme_gen` Calls ColorAide Directly

- [theme_gen/core/tcol.py](../theme_gen/core/tcol.py): construction, cloning, space conversion, raytrace gamut fitting, WCAG contrast, sRGB compositing and interpolation, and channel access.
- [theme_gen/palette/syntax.py](../theme_gen/palette/syntax.py): fixed 45° offsets assign the syntax hues independently of chroma, including a zero-chroma palette.
- [theme_gen/tests/test_theme.py](../theme_gen/tests/test_theme.py#L41): `Color(col.hex).convert("lab-d65").get("lightness")` and independent WCAG AA `Color(value.hex).contrast(background)` assertions.

---

## The `Color` Object

Sources: [The Color Object](https://facelessuser.github.io/coloraide/color/), [Color API](https://facelessuser.github.io/coloraide/api/).

### `Color` vs `ColorAll` and Subclassing

- `from coloraide import Color` registers the 27 core spaces and common plugins (lighter and faster for parsing/matching).
- `from coloraide.everything import ColorAll` registers every shipped plugin (all spaces, `lstar` contrast, `oklch-cubic`, `spectral`, etc.), intended for exploration rather than general production use.
- **Subclass before customizing:** Always subclass `Color` before changing class attributes (`FIT`, `INTERPOLATE`, `PRECISION`, etc.) or calling `register()` / `deregister()` so shared base defaults are not mutated globally.
  - `Color.register(plugin, *, overwrite=False, silent=False)` accepts a plugin or sequence of plugins.
  - `Color.deregister("category:name", *, silent=False)` supports 9 categories: `space`, `gamut`, `delta-e`, `cat`, `filter`, `contrast`, `interpolate`, `fit`, `cct` (plus `"*"` or `"category:*"`; `fit:clip` is reserved and raises `ValueError` unless `silent=True`).

### Construction & Input Formats

```python
Color(color: ColorInput, data: VectorLike | None = None, alpha: float = 1.0, **kwargs: Any)
```

1. **Numerical coordinates:** `Color("oklch", [0.6, 0.12, 262])` or `Color("srgb", [1.0, 0.5, 0.0], 0.8)`.
   - `srgb` numerical coordinates are **`[0, 1]`**, not `[0, 255]`.
   - Omitted `alpha` defaults to `1.0`. The `alpha` argument is **ignored** unless `data` is provided.
   - Missing trailing color coordinates become `NaN` (undefined), while `alpha` still defaults to `1.0`.
2. **CSS strings (Level 3 & Level 4):** `#RGB`, `#RGBA`, `#RRGGBB`, `#RRGGBBAA`, CSS named colors, `rgb(...)`, `oklch(...)`, `color(srgb ...)`, and non-CSS spaces via `color(--<id> ...)` (e.g., `color(--lab-d65 60 10 -20)`).
3. **Dictionaries:** `{"space": "oklch", "coords": [0.6, 0.12, 262], "alpha": 1.0}` (round-trips with `to_dict()`).
4. **Another `Color` instance:** `Color(existing)` creates a fresh clone (and can convert between `Color` subclasses).

### Mutability, Equality, and Copying

| Method | Mutates `self`? | Behavior |
| --- | --- | --- |
| `clone()` | No | Returns a deep copy in the same space |
| `convert(space, *, fit=False, in_place=False, norm=True)` | Only if `in_place=True` | Returns a clone if already in `space` (or `self` if `in_place=True`); `norm=False` skips achromatic hue→`NaN`. **`fit` parameter is deprecated** — chain `.convert(space).fit()` instead |
| `update(color, data=None, alpha=1.0, *, norm=True)` | **Yes** | Converts input into `self`'s **current** space and overwrites coordinates; returns `self` |
| `mutate(color, data=None, alpha=1.0)` | **Yes** | Replaces both space **and** coordinates from input; returns `self` |
| `set(name, value=None, *, nans=True)` | **Yes** | Modifies channel(s) in place; returns `self` for chaining |
| `fit(space=None, *, method=None, **kwargs)` | **Yes** | Gamut-maps in place; returns `self` |
| `clip(space=None)` | **Yes** | Clips out-of-gamut channels in place; returns `self` |
| `normalize(*, nans=True)` | **Yes** | Normalizes negative chroma/saturation and sets achromatic hue to `NaN` (unless `nans=False`); returns `self` |
| `mask(channel, *, invert=False, in_place=False)` | Only if `in_place=True` | Sets target channels (or non-target if `invert=True`) to `NaN` |
| `mix(color, percent=0.5, *, in_place=False, ...)` | Only if `in_place=True` | Returns new `Color` in interpolation `space` (or `out_space`); with `in_place=True`, replaces `self`'s space and coordinates via hotswap |

- **`Color` is mutable and unhashable** (`__hash__` is `None`). Value equality (`a == b`) compares space and coordinates. This is why `TCol` wraps `Color` in a frozen dataclass, defensively clones on input/access, and hashes/compares by `_hex`.
- **`Color.match(string, start=0, fullmatch=False)`** matches a color at `start` (does not scan the whole string) and returns `ColorMatch(color, start, end)` or `None`.
- **`Color.random(space, *, limits=None)`** generates a random color within the space's reference channel ranges (unbounded spaces like `oklch`/`lab-d65` should be gamut-fitted or constrained via `limits`).

---

## Color Spaces Used by `theme_gen`

Sources: [Color Spaces](https://facelessuser.github.io/coloraide/colors/), [OkLCh](https://facelessuser.github.io/coloraide/colors/oklch/), [Lab D65](https://facelessuser.github.io/coloraide/colors/lab_d65/), [sRGB](https://facelessuser.github.io/coloraide/colors/srgb/).

All three spaces used by `theme_gen` are registered by default in `Color` and share the **D65 / 2°** white point, avoiding chromatic adaptation when converting among them:

```text
srgb <-> srgb-linear <-> xyz-d65 <-> oklab <-> oklch
                            |
                            +------> lab-d65
```

| Space ID | White Point | Channels & Aliases | Reference Range | Bounded Gamut? | Default `to_string()` |
| --- | --- | --- | --- | --- | --- |
| `oklch` | D65 / 2° | `l` (`lightness`), `c` (`chroma`), `h` (`hue`) | `l`: `[0, 1]`, `c`: `[0, 0.4]`, `h`: `[0, 360)` | No (unbounded; `0.4` is Display P3 percentage ref) | `oklch(l c h / a)` (`color(--oklch ...)` with `color=True`) |
| `lab-d65` | D65 / 2° | `l` (`lightness`), `a`, `b` | `l`: `[0, 100]`, `a`: `[-130, 130]`, `b`: `[-130, 130]` | No (unbounded; `±130` is Display P3 percentage ref) | `color(--lab-d65 l a b / a)` |
| `srgb` | D65 / 2° | `r` (`red`), `g` (`green`), `b` (`blue`) | `r`, `g`, `b`: `[0, 1]` | **Yes** (`[0, 1]` in-gamut; extended range allowed unfitted) | `rgb(0..255 ... / a)` (`color(srgb 0..1 ...)` with `color=True`, `#rrggbb` with `hex=True`) |

- **Why `lab-d65` instead of `lab` (`lab` is D50):** CSS `lab` uses D50, requiring a Bradford chromatic adaptation round-trip to/from D65 (`xyz-d65 <-> xyz-d50 <-> lab`). Using `lab-d65` stays natively in D65 when solving CIELab `L*` tiers in `TCol.from_lab_l()`.
- **`alpha` is always the last channel** (index `-1`, name `"alpha"` in every space, range `[0, 1]`).

---

## Manipulating Coordinates, `NaN`, and Achromatic Colors

Sources: [Manipulating Colors](https://facelessuser.github.io/coloraide/manipulation/), [Color API](https://facelessuser.github.io/coloraide/api/).

### Coordinate Access Patterns

- **By channel name / alias:** `c['lightness']`, `c['l']`, `c['alpha']` (read or write).
- **By index / slice / iteration:** `c[0]`, `c[-1]` (always `alpha`), `c[:-1]` (color channels), `for v in c: ...`.
- **By type:**
  - `c.coords(*, nans=True, precision=None, rounding=None) -> list[float]` — color channels only (excludes alpha).
  - `c.alpha(*, nans=True, precision=None, rounding=None) -> float` — alpha only.
- **By `get()` / `set()`:**
  - `c.get(name, *, nans=True, precision=None, rounding=None)` accepts a channel name, a list/tuple of names, or cross-space `"space.channel"` (e.g., `c.get("lab-d65.lightness")`).
  - `c.set(name, value=None, *, nans=True)` accepts a single channel + scalar/callable, `"space.channel"`, or a `dict[str, float | Callable]` for bulk updates. Returns `self`.
  - **Bulk efficiency:** Group channels of the same foreign space together in one `get([...])` or `set({...})` call to avoid redundant space conversions. Cross-space `set()` converts to target space, mutates, and converts back (subject to round-trip error).
- **By context manager (`within()`, new in 8.1.0):**
  - `with c.within("oklch", norm=True, norm_out=None): ...` temporarily converts `c` to the target space and converts back on exit (no exception handling; faster than repeated cross-space `get`/`set`, slightly slower than manual `convert()`).

### Undefined (`NaN`) Channels & Achromatic Normalization

- Undefined channels are stored as `coloraide.NaN` (`float('nan')`). Arithmetic with `NaN` propagates `NaN`.
- **How `NaN` arises:**
  1. Converting an achromatic color to a cylindrical space (e.g., `srgb` gray → `oklch`) sets `hue` to `NaN` by default (`norm=True`).
  2. Calling `c.normalize()` sets negative chroma/saturation to positive form and sets achromatic hue to `NaN`.
  3. Omitting coordinates on numeric construction, parsing CSS `none`, or calling `c.mask(...)`.
- **Checking & resolving `NaN`:**
  - `c.is_nan("hue")` checks a channel (or `"space.channel"`).
  - `c.is_achromatic()` works universally across cylindrical and non-cylindrical spaces (using space-specific thresholds).
  - Passing **`nans=False`** to `get()`, `coords()`, `alpha()`, or `set()` (for callback inputs) resolves undefined channels to defined values (`0.0` in `srgb`/`oklch`/`lab-d65`, or space-specific neutral/black defaults in spaces like `cam16-jmh`/`acescct`).
  - Passing `norm=False` to `convert()`, `update()`, or `within()`, or `nans=False` to `normalize()`, suppresses setting achromatic hues to `NaN`.

---

## Contrast and Relative Luminance

Sources: [Contrast](https://facelessuser.github.io/coloraide/contrast/), [Color API](https://facelessuser.github.io/coloraide/api/).

### Relative Luminance (`luminance()` vs WCAG 2.1 Formula)

```python
c.luminance(*, white: VectorLike | None = (0.3127, 0.329)) -> float
```

- Returns CIE XYZ `Y` relative to **D65** by default (`0.0` black to `1.0` perfect white reflector). Passing `white=None` (or calling `c.Y()`) uses the color's own space white point.
- **Precision detail vs WCAG 2.1 spec:** ColorAide's `luminance()` uses full-precision sRGB→XYZ-D65 (`0.04045` transfer threshold and exact matrix), whereas the WCAG 2.1 text gives a rounded threshold (`0.03928`) and 4-decimal coefficients (`0.2126, 0.7152, 0.0722`). Example from ColorAide docs for `purple`: `0.061477` (WCAG text) vs `0.061484` (`Color('purple').luminance()`).

### `contrast(color, method=None)`

- **Argument order matters:** The **calling color** is **text** (foreground) and the **input argument** is **background** (`fg.contrast(bg)`). Always preserve this convention in case an asymmetric contrast method is ever used.
- **Alpha is completely ignored:** `Color('#00000000').contrast('#FFFFFF')` returns `21.0` — identical to opaque black. Any translucent foreground or overlay **must** be alpha-composited over an opaque backing surface first (e.g., `TCol.over(bg)` or `Color.layer([fg, bg], space='srgb')`).
- **Out-of-gamut colors are not automatically gamut-mapped** before luminance computation; `TCol.contrast()` correctly computes on pre-fitted `self._srgb` (`self._srgb.contrast(other._srgb)`).

| Method | Registered by Default? | Symmetrical? | Definition |
| --- | --- | --- | --- |
| `wcag21` | **Yes** (default) | Yes | `(L1 + 0.05) / (L2 + 0.05)` where `L1 >= L2` are D65 relative luminances clamped to `>= 0` (`1.0` to `21.0`) |
| `lstar` | No (`ColorAll` / plugin) | Yes | `abs(L*_1 - L*_2)` via `lch-d65.lightness` (D65 CIELab/HCT tone difference; upstream `contrast/` docs mention `lab`, but `8.17.1` queries `lch-d65`) |

---

## Gamut Checking and Gamut Mapping

Sources: [Gamut Mapping](https://facelessuser.github.io/coloraide/gamut/), [Color API](https://facelessuser.github.io/coloraide/api/).

### `in_gamut(space=None, *, tolerance=None, **kwargs)`

- Tests whether a color lies inside its own gamut (or `space`'s gamut after conversion).
- Unbounded spaces (`oklch`, `oklab`, `lab`, `lab-d65`) are always in their own gamut; pass `"srgb"` to test displayability (`c.in_gamut("srgb")`).
- **Default tolerance:** **`0.000075`** to absorb floating-point round-trip noise. Pass `tolerance=0` for an exact boundary check.
- For `hsl`/`hsv`/`hwb`, `in_gamut()` checks both sRGB and cylindrical bounds unless `"srgb"` is explicitly passed.

### `fit()` and `clip()` Behavior

```python
c.fit(space: str | None = None, *, method: str | None = None, **kwargs: Any) -> Self
c.clip(space: str | None = None) -> Self
```

- **Both mutate `self` in place** and return `self`. Clone first if immutability is required, or chain `c.convert("srgb").fit()` (which creates a fresh `srgb` clone before fitting in place; avoid the deprecated `fit=` keyword on `convert()`).
- Indirectly fitting a color from an unbounded space (e.g. `oklch_color.fit("srgb")`) converts to `srgb`, fits, and converts back to `oklch`, which can leave minor round-trip drift; converting to `srgb` first and then fitting (`oklch.convert("srgb").fit("srgb")`, as `TCol.__init__` does) avoids the extra back-conversion when you need fitted sRGB directly.

### Gamut Mapping Algorithms (`8.17.1`)

| Method | Default `Color`? | Strategy & Tradeoffs | Key Options |
| --- | --- | --- | --- |
| `raytrace` | **Yes (default since 8.0)** | Casts 4 slab-method rays in a perceptual space (default `oklch`) from the achromatic anchor to the RGB cube boundary (preferring linear RGB like `srgb-linear`), projecting back onto constant `L`/`H` each iteration, then clips FP noise. Fast, predictable time, constant `L`/`H` | `rays=4`, `pspace='oklch'`, `adaptive=0.0` |
| `minde-chroma` | Yes | Binary search chroma reduction in a perceptual space (`oklch` default) with early exit when clipped color is within `jnd` (`∆Eok`, `0.02`). Slower than `raytrace`, works on non-RGB gamuts | `pspace`, `de_options`, `jnd`, `adaptive=0.0` |
| `oklch-chroma` | Yes | Preset of `minde-chroma` in `oklch` (`∆Eok`, `jnd=0.02`, CSS Color 4 recommendation) | `jnd=0.02`, `adaptive=0.0` |
| `lch-chroma` | Yes | Preset of `minde-chroma` in `lch-d65` (`∆E2000`, `jnd=2`; blue→purple shift, stable far outside visible gamut) | `jnd=2`, `adaptive=0.0` |
| `oklch-cubic` | No (`ColorAll` / opt-in, new in 8.9, experimental) | Non-iterative Cardano cubic solver in `oklch` targeting linear RGB. Fastest OkLCh chroma reduction and slightly tighter `L`/`H` preservation than 4-ray `raytrace` | `cache=False` (max 1024 hues), `clear_cache=False` |
| `clip` | Yes (reserved) | Clamps each channel independently to gamut bounds. Fastest; favors saturation over lightness/hue | None |
| `scale` | Yes (new in 8.4) | Lifts negatives and scales channels in linear RGB to preserve dominant wavelength and colorfulness | `clip_negative=False`, `preserve_luminance=False` |
| `scale-luminance` | Yes (new in 8.4) | `scale` with `preserve_luminance=True` (preserves XYZ luminance + dominant wavelength) | `clip_negative=False` |
| `hct-chroma` | No (`ColorAll` / opt-in) | `minde-chroma` in Material HCT (`jnd=2`); docs recommend `raytrace` with `pspace='hct'` instead | `jnd=2` |

- **Adaptive lightness (`adaptive` option, experimental):** Supported on `raytrace` and `minde-chroma`. `0.0` keeps constant lightness; positive values (practical range `0`–`0.5`) bias chroma reduction toward `50%` lightness to preserve more chroma.
- **Special gamuts (all registered by default):** `pointer-gamut` (real reflective surface colors), `macadam-limits` (optimal color solid, 8.1), `visible-spectrum` (spectral locus chromaticity, 8.6, `xy_tolerance=1e-3`, `ignore_luminance=False`). Passing these to `fit()` ignores `method`.

---

## Interpolation, Mixing, and Steps

Sources: [Color Interpolation](https://facelessuser.github.io/coloraide/interpolation/), [Color API](https://facelessuser.github.io/coloraide/api/).

### Core Methods & Defaults

- **Default interpolation space:** `Color.INTERPOLATE == "oklab"`. Pass `space=...` to override and `out_space=...` to convert the output to a different space (if `out_space=None`, output is returned in `space`).
- **Default interpolation method:** `"linear"` (piecewise linear across 2+ colors, domain `[0, 1]`).
  - Other built-in methods: `continuous` (bridges `NaN` channels smoothly across multiple segments), `bspline` (smooth control-point spline, does not pass through intermediate points), `natural` (C2 spline passing through all points), `monotone` (C1 Hermite spline preventing overshoot/oscillation), `css-linear`.
  - Opt-in (`ColorAll`): `catrom` (C1 local spline), `spectral` & `spectral-continuous` (Kubelka-Munk paint-like mixing in XYZ-D65, new in 8.8).

### `mix()`, `weighted_mix()`, `average()`, `steps()`, `discrete()`

| Method | Key Signature / Behavior |
| --- | --- |
| `c.mix(other, percent=0.5, *, in_place=False, **interpolate_args)` | Thin wrapper over `interpolate([self, other], ...)`. `percent=0` → `self`, `percent=1` → `other`. Designed for two `ColorInput` values without inline `hint`s; any `domain` is normalized to `[0, 1]`. |
| `Color.weighted_mix(colors, weights=None, *, space=None, out_space=None, method=None, premultiplied=True, ...)` | Multi-color weighted blend (new in 8.8). Negative weights clamp to `0`; order-independent in rectangular spaces, order-dependent in polar spaces. Ignores `progress`, `domain`, `padding`, `extrapolate`. |
| `Color.average(colors, weights=None, *, space=None, out_space=None, premultiplied=True, ...)` | Defaults to **`srgb-linear`**. Uses circular mean for polar hues (order-independent) and always treats achromatic hues as `powerless`. With `premultiplied=False`, ignores fully transparent (`alpha=0`) colors. |
| `Color.steps(colors, *, steps=2, max_steps=1000, max_delta_e=0, delta_e=None, delta_e_args=None, **interpolate_args)` | Produces a list of discrete colors; `max_delta_e > 0` subdivides evenly until adjacent pairs are within `max_delta_e` (bounded by `max_steps`). |
| `Color.discrete(colors, *, steps=None, domain=None, ...)` | Returns a quantized `Interpolator` mapping input values to discrete bands. |

### Critical Options & Edge Cases

- **Premultiplied alpha (`premultiplied=True` by default):** Weights each color's channels by its alpha during interpolation so fading toward `transparent` (`rgb(0 0 0 / 0)`) does not muddy through black. Pass `premultiplied=False` only when matching an un-premultiplied system.
- **Clamping vs Extrapolation (`extrapolate=False` by default):** Inputs outside `[0, 1]` (or custom `domain`) are **clamped to the endpoints** (`Color('#000').mix('#FFF', -0.5, space='srgb')` → `#000000`, `1.5` → `#ffffff`). Passing `NaN` raises `RuntimeError` inside ColorAide. Clamping happens **before** any `progress` easing function.
- **Hue interpolation (`hue="shorter"` default):** `shorter` (`[-180, 180]`), `longer` (`[-360, -180]` or `[180, 360]`), `increasing` (`[0, 360]`), `decreasing` (`[-360, 0]`), `specified` (raw angle, no fixup).
- **`NaN` / Masking during linear interpolation:** If one color has `NaN` on a channel, the other color's defined value is held constant across the interpolation (useful with `c.mask(...)` to interpolate a single attribute such as hue). If both have `NaN`, the output channel is `NaN`.
- **`carryforward` and `powerless` (both `False` by default, experimental):**
  - `carryforward=True` preserves `NaN` across analogous channels when converting to the interpolation space.
  - `powerless=True` treats an explicitly numeric hue on an achromatic color (e.g. `oklch(1 0 0)`) as `NaN` so it does not drag interpolation through hue `0°`.
- **Stops, hints, easings, domains, padding:** Wrap stops with `stop(color, pos)`, shift midpoints with `hint(mid)`, pass `progress=ease_fn` (or per-channel `{"alpha": fn, "all": fn}` using `ease_in`, `ease_out`, `cubic_bezier`, etc.), set strictly monotonic `domain=[...]`, and trim/expand ends with `padding`.

---

## Color Harmonies

Sources: [Color Harmonies](https://facelessuser.github.io/coloraide/harmonies/), [Color API](https://facelessuser.github.io/coloraide/api/).

```python
c.harmony(name: str, *, space: str | None = None, out_space: str | None = None, **kwargs: Any) -> list[Self]
```

- **Default harmony space:** `Color.HARMONY == "oklch"` (chosen for uniform perceived lightness and wider gamut than HSL). Must be a cylindrical, Lab-like, or regular rectangular space.
- **Output space:** Returned colors are in `space` unless `out_space` is set.
- **Supported harmony names (`8`):**

| Name | Description | Extra Parameters |
| --- | --- | --- |
| `wheel` | Generates `count` evenly spaced colors around the hue wheel starting from `self` (`360° / count` apart in cylindrical spaces, keeping `L` and `C` constant) | `count` (default `12`) |
| `mono` | Tints & shades mixed toward white/black spaced via `∆E2000`; excludes pure black/white unless seed is achromatic | `count=5` |
| `complement` | 2 colors (`0°`, `+180°`) | — |
| `split` | 3 colors (seed + two adjacent to complement) | — |
| `analogous` | 3 adjacent colors | — |
| `triad` | 3 colors (`120°` apart) | — |
| `square` | 4 colors (`90°` apart) | — |
| `rectangle` | 4 colors (rectangular tetrad) | — |

- **Gamut note:** `harmony("wheel", space="oklch")` keeps the seed's `L` and `C` unchanged — resulting hues can fall outside the `srgb` gamut until gamut-fitted (which `TCol` handles automatically on construction).

---

## Alpha Compositing and Blending

Sources: [Compositing and Blending](https://facelessuser.github.io/coloraide/compositing/), [Color API](https://facelessuser.github.io/coloraide/api/).

```python
Color.layer(
    colors: Sequence[ColorInput],
    *,
    blend: str | bool = "normal",
    operator: str | bool = "source-over",
    space: str | None = None,
    out_space: str | None = None,
) -> Self
```

- Implements W3C Compositing and Blending Level 1 (plus experimental Level 2 `plus-lighter`, `plus-darker`).
- **Layer order:** **Leftmost** color in `colors` is on **top** (source); **rightmost** color is on the **bottom** (backdrop). `Color.layer([fg, bg], blend="normal", operator="source-over", space="srgb")` composites `fg` over `bg`.
- **RGB-ish spaces only:** Designed for RGB spaces (`srgb`, `display-p3`, `a98-rgb`, etc.); raises `ValueError` for non-`RGBish` spaces or an empty `colors` sequence. `space=None` defaults to **`"srgb"`** (even if input colors are in another space), and `out_space=None` defaults to `space`.
- **No automatic gamut mapping:** ColorAide's docs explicitly warn that `layer()` does **not** gamut-map inputs or outputs — ensure colors are in gamut before compositing.
- **Deprecation (7.0):** Passing `bool` for `blend` or `operator` is deprecated; pass explicit strings (`"normal"`, `"source-over"`, etc.).
- `TCol.over()` composites the full-precision gamut-fitted sRGB values. `TCol.rendered_contrast()` composites the emitted hex values before measuring contrast. Both use `Color.layer()` with an opaque backdrop.

---

## String Serialization and Rounding

Sources: [String Output](https://facelessuser.github.io/coloraide/strings/), [Color API](https://facelessuser.github.io/coloraide/api/).

### `to_string()` vs `serialize()`

- `to_string(**kwargs)` defaults to **`fit=True`** (gamut-maps before formatting).
- `serialize(*, fit=False, **kwargs)` (new in 8.9) defaults to **`fit=False`** (preserves out-of-gamut coordinates). Note: `hex=True` **always** gamut-maps regardless of `fit`, because 8-bit hex cannot represent out-of-gamut channels.

### Rounding Modes & Half-Up vs Banker's Rounding

- **Half-up rounding on output:** ColorAide's serialization (`to_string`, `serialize`, `coords(precision=...)`, `get(precision=...)`) uses CSS **"half up"** rounding (`0.5/255` → `#01`, `2.5/255` → `#03`), whereas internal float math and Python's built-in `round()` use **"half even" (banker's)** rounding (`round(0.5) == 0`, `round(2.5) == 2`).
- **Three `rounding` modes** (paired with `precision`, default `5`, `0` = integer, `-1` = full precision `17`, or per-channel sequence):
  1. `digits` (**default**): lowest precision of `sigfig` and `decimal` wins (scales smoothly across spaces of different magnitudes).
  2. `sigfig`: significant figures (non-leading-zero digits).
  3. `decimal`: fixed decimal places (negative values round to tens/hundreds).

### Key Formatting Options

| Parameter | Default | Effect |
| --- | --- | --- |
| `alpha` | `None` | `None`: omit if `1.0`, show if `< 1.0`; `True`: always show; `False`: always omit |
| `fit` | `True` (`to_string`) / `False` (`serialize`) | `bool`, gamut method name (`"raytrace"`, `"oklch-chroma"`, `"clip"`), or options `dict` |
| `color` | `False` | Force CSS `color(<space> ...)` format (highest precedence) |
| `hex` | `False` | sRGB only: `#rrggbb` / `#rrggbbaa` |
| `upper` | `False` | sRGB hex only: uppercase `#RRGGBB` / `#RRGGBBAA` |
| `compress` | `False` | sRGB hex only: `#RRGGBBAA` → `#RGBA` when compressible |
| `names` | `False` | sRGB only: return CSS named color if exact hex match |
| `comma` | `False` | sRGB/HSL legacy comma syntax (`rgba(...)` when alpha shown) |
| `percent` | Varies (`True` for HSL/HWB) | Format channels as percentages (or per-channel `Sequence[bool]`) |
| `none` | `False` | Output `NaN` channels as CSS `none` (disabled in legacy comma syntax) |
| `angle` | `"deg"` | Polar spaces: `"deg"`, `"rad"`, `"grad"`, `"turn"` |

---

## Key Gotchas for `theme_gen`

1. **Pin the methods that define theme output.** `TCol` explicitly uses `raytrace` for sRGB gamut fitting and `wcag21` for contrast. This keeps the methods consistent when ColorAide defaults differ across subclasses or versions. [tcol.py](../theme_gen/core/tcol.py)
2. **`fit()` and `clip()` mutate in place:** Always operate on a fresh/converted `Color` (never mutate `self._color` or `self._srgb` in place).
3. **Check contrast on the emitted values.** `TCol.contrast()` uses fitted floats and ignores alpha. `TCol.rendered_contrast()` reads the emitted hex and composites the foreground over the backing. `with_min_contrast()` accepts one backing or a sequence and verifies the floor on each. It refines the adjustment if rounding would miss the floor.
4. **Hex serializers round ties differently.** `_build_hex()` uses Python's half-even rounding. ColorAide's `to_string(hex=True, upper=True)` uses half-up rounding. Switching serializers can change snapshot channels by one step.
5. **`TCol.mix()` starts from each fitted sRGB color.** It uses linear interpolation with premultiplied alpha, keeps clamping finite amounts at the ends, and rejects nonfinite amounts before calling ColorAide.
6. **Validate undefined channels before fitting.** `TCol` rejects undefined lightness, chroma, and alpha. It resolves undefined hue to zero for numeric hue operations. The syntax palette computes its offsets from the requested seed hue even when chroma is zero.
7. **Lab targets apply before gamut fitting.** Black and white requests return achromatic endpoints. Other requests keep the specified chroma and hue during the solve and report a contextual error if the target is unreachable.
8. **`Color` is mutable and unhashable.** `TCol` clones it on input and access. `TCol` equality uses emitted hex, while full-precision alpha remains available for composition.
