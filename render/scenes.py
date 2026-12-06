"""Draw editorial scenes and frame them for the front page."""

from typing import NamedTuple


class Scene(NamedTuple):
    sky: tuple[str, str]
    background: str
    subject: str


def path(d, fill, stroke=None, thickness=1):
    outline = f' stroke="{stroke}" stroke-width="{thickness}"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{outline}/>'


def rect(x, y, w, h, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'


def ellipse(x, y, rx, ry, fill):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}"/>'


def place(x, y, scale, shapes):
    return f'<g transform="translate({x} {y}) scale({scale})">{shapes}</g>'


def gradient(name, *colors, axis='x2="0" y2="1"'):
    stops = "".join(f'<stop offset="{i / (len(colors) - 1):.3f}" stop-color="{color}"/>'
                    for i, color in enumerate(colors))
    return f'<linearGradient id="@{name}" {axis}>{stops}</linearGradient>'


def skyline(buildings, base, fill, window):
    shapes = []
    for x, w, h in buildings:
        shapes.append(rect(x, base - h, w, h, fill))
        for row in range(base - h + 4, base - 2, 5):
            for col in range(x + 3, x + w - 2, 5):
                if (col * 7 + row * 3) % 11 < 5:
                    shapes.append(rect(col, row, 2, 2, window))
    return "".join(shapes)


def dam():
    night = skyline([(0, 15, 21), (16, 15, 29), (33, 22, 19), (56, 12, 24), (70, 19, 32),
                     (91, 11, 21), (104, 23, 17), (130, 12, 27), (145, 14, 20), (164, 19, 15),
                     (184, 10, 12), (219, 23, 17), (246, 14, 24), (263, 17, 29), (282, 8, 16),
                     (293, 17, 22), (312, 16, 18)], 57, "#202a42", "#c4a071")
    background = f"""
      <path d="M0 25Q66 12 104 30T222 30T328 41V78H0Z" fill="#273951"/>
      <path d="M0 47Q60 39 103 49T222 50T328 45V83H0Z" fill="#38445c"/>
      <ellipse cx="208" cy="38" rx="78" ry="51" fill="url(#@amber)"/>
      {night}
      <path d="M0 63Q84 67 145 62T328 66V137H0Z" fill="#304d65"/>
      <path d="M0 74H72m-49 5h61m-77 8h83m-79 10h43M254 73h69m-57 7h62m-44 11h25"
            fill="none" stroke="#7998aa" stroke-opacity=".55" stroke-width="1.5"/>
    """
    gates = "".join(place(x, 14, 1, """
      <path d="M0 57V26Q0 17 9 16H26Q35 16 35 25V58Z" fill="#10283e"/>
      <path d="M4 55V28Q4 22 10 21H25Q30 21 30 27V55Z" fill="#3d6e85"/>
      <path d="M7 31H28M7 37H28M7 43H28" stroke="#84b0b6" stroke-width="1.3"/>
      <path d="M27 49H5L1 59l-7 6 9 5 10-7 12-1 8-6Z" fill="#a8d6db"/>
      <path d="M5 57l-5 7m11-7-4 6m15-9-4 5" stroke="#e0f3e8" stroke-width="1.4"/>
      <path d="M35 11l8-1-2 51-7 1Z" fill="#bdc8bc"/>
      <path d="M43 10l5 4-3 46-4 1Z" fill="#5c7480"/>
    """) for x in (20, 66, 112, 158, 204, 250))
    subject = f"""
      {gradient("wall", "#d8c8a9", "#526b79")}
      <path d="M8 55 275 39l50 13v56L44 130 8 117Z" fill="#455f70"/>
      <path d="M8 55 275 39l50 13-281 19Z" fill="#d3c5a4"/>
      <path d="M8 55l36 16v59L8 117Z" fill="#6e817e"/>
      <path d="M14 60 285 43l40 9-281 19Z" fill="#b4b49e"/>
      <path d="M13 55l270-16m-249 30 284-19" stroke="#e8ddc2" stroke-width="2"/>
      <path d="M44 71 325 52v54L44 128Z" fill="url(#@wall)"/>
      <g transform="matrix(1 -.066 0 1.07 25 41)">{gates}</g>
      <path d="M33 66 316 47" stroke="#303b47" stroke-dasharray="7 3" stroke-width="1.5"/>
      <path d="M158 56V35l10-6 19 3v22Z" fill="#6b818b"/>
      <path d="m155 35 13-8 23 4-7 6Z" fill="#d4c3a2"/>
      <path d="M165 39h6v7h-6zm9 0h6v7h-6z" fill="#fcd18d"/>
      <path d="M289 4Q249 13 211 45M236 0q-20 14-43 38M328 12q-47 6-72 31"
            stroke="#e38460" stroke-width="3" fill="none" stroke-linecap="round"/>
      <path d="M284 6q-29 8-67 33M231 4l-34 30m116-20-54 24" stroke="#ffe0a0" stroke-width="1.6" fill="none"/>
      <path d="m212 42 9-8-2 12 12 1-11 4 1 10-8-7-7 5 1-9-11-3 12-2-3-12Z" fill="#ffc576"/>
      <path d="m213 43 2 4 6 1-5 3-2 5-2-6-5-1 5-2Z" fill="#fff6cf"/>
      <path d="M220 61l7-1m-26-3-5 2m39-15 6-2m-23-6 4-4" stroke="#fb9b59" stroke-width="1.6"/>
    """
    return Scene(("#111d35", "#3e5970"), background, subject)


def voter(color, wrap):
    return f"""
      <path d="M9 25q-5-6-2-14 2-8 10-8t10 8l-2 10-4 4 1 5q9 3 14 17l5 21H0l2-23q1-11 10-15Z" fill="{color}"/>
      <path d="M7 15Q4 0 17 0q9 0 12 13l-8-5-11 5-1 12Z" fill="{wrap}"/>
      <path d="M8 43q4-9 9-9m4 10 5 19" stroke="#edb989" stroke-opacity=".4" fill="none"/>
    """


def marbles():
    queue = "".join(place(x, y, s, voter(color, wrap)) for x, y, s, color, wrap in (
        (18, 45, 1, "#4c465b", "#cc8754"), (45, 38, 1.12, "#633f47", "#eab06a"),
        (72, 50, .83, "#426066", "#9c624e"), (238, 45, .83, "#826052", "#4c6a68"),
        (260, 38, 1.04, "#4c5657", "#dfad69"), (291, 37, 1.08, "#684b4b", "#b67550")))
    background = f"""
      <ellipse cx="153" cy="54" rx="129" ry="90" fill="url(#@amber)"/>
      <path d="M0 51 116 41l52 16 74-6 86-13v99H0Z" fill="#c49b69"/>
      <path d="M0 10 93 8l52 28H0Z" fill="#704950"/>
      <path d="M0 35H145v6H0Zm9 5h5v65H9Zm119 0h5v65h-5Z" fill="#795851"/>
      {queue}
      <path d="M0 91q83-7 156 6t172-7v47H0Z" fill="#b38160"/>
      <path d="M0 109q80-10 158 0t170-3" stroke="#edb77c" stroke-width="3" fill="none"/>
    """
    subject = f"""
      {gradient("drum", "#123c43", "#317e72", "#4b9783", "#154d53", axis='x2="1" y2=".1"')}
      {gradient("skin", "#eab182", "#b57352", "#75423d")}
      {ellipse(161, 110, 71, 10, "#604952")}
      <path d="M99 53H220V103C220 126 99 125 99 103Z" fill="url(#@drum)" stroke="#223f42" stroke-width="2"/>
      <path d="M103 71q50 17 112 1m-112 29q52 17 112 0" fill="none" stroke="#b1c5a1" stroke-width="3"/>
      <path d="M113 76v24m8-22v20m78-18v20m7-23v20" stroke="#75ad95" stroke-width="2"/>
      <ellipse cx="159" cy="53" rx="61" ry="16" fill="#9fbda6" stroke="#e6d4aa" stroke-width="2"/>
      <ellipse cx="159" cy="53" rx="49" ry="11" fill="#68a298"/>
      <path d="M133 30h50v23q-25 13-50 0Z" fill="url(#@drum)" stroke="#244c51" stroke-width="1.5"/>
      <ellipse cx="158" cy="30" rx="25" ry="8" fill="#d1d4b5" stroke="#486f66" stroke-width="1.5"/>
      <ellipse cx="158" cy="30" rx="17" ry="4.6" fill="#142f3a"/>
      <path d="M139 37v13m5-12v12" stroke="#90c0ae" stroke-width="2.4"/>
      <path d="M237-10h58l-35 26-28 2-24 8-21 4q-7-1-5-6l11-7-16 1-7 5q-5 4-9 1-3-3 2-8l14-12 29-5Z"
            fill="url(#@skin)" stroke="#6e4439" stroke-width="1"/>
      <path d="M177 5q19-3 34-4l14 6m-34 14 17-6 14-2m-56 7 6-4" fill="none" stroke="#efbc8b" stroke-width="1.4"/>
      <path d="M234-7h77l-42 29-40-6Z" fill="#324965"/>
      <path d="M234-1l51 9-8 6-47-9Z" fill="#6e8695"/>
      <circle cx="157" cy="20" r="6.5" fill="#64bfc1" stroke="#f3e6b0" stroke-width="1.4"/>
      <path d="M154 22q4 2 6-4m-6 0 2-1" stroke="#e0f8e0" fill="none" stroke-width="1.2"/>
      <path d="M155 7v4m-5 1 2 3" stroke="#ffe8b0" stroke-width="1.3" stroke-linecap="round"/>
    """
    return Scene(("#995447", "#edd296"), background, subject)


def intercept():
    city = skyline([(0, 27, 34), (29, 17, 42), (47, 22, 27), (71, 14, 34), (88, 21, 29),
                    (110, 13, 20), (161, 16, 24), (180, 25, 31), (208, 14, 22), (223, 16, 34),
                    (241, 25, 46), (267, 14, 31), (283, 19, 37), (306, 23, 19)],
                   116, "#393449", "#e4ba7b")
    background = f"""
      <path d="M0 37q77-16 129 3t122-5l77-3v19q-77-2-113 8T0 59Z" fill="#8c6177"/>
      <path d="M0 63q98-9 161 4t167-4v74H0Z" fill="#bc8b87"/>
      <ellipse cx="236" cy="34" rx="83" ry="51" fill="url(#@amber)"/>
      <path d="M0 104q62-23 124-16 75-7 123 6l81-7v50H0Z" fill="#775669"/>
      {city}
      <path d="M0 111l54-5 84 9 81-6 109 4v24H0Z" fill="#262e46"/>
    """
    subject = f"""
      {gradient("glass", "#28354d", "#657e97", "#b6bab4", "#535674", axis='x2="1" y2=".18"')}
      <path d="M110 119 114 52Q115 23 126 6q15-6 29 0 12 17 13 46l5 67Z
               M123 10q0 13 17 25 17-12 18-25Z" fill="url(#@glass)" fill-rule="evenodd" stroke="#333a53" stroke-width="1"/>
      <path d="M123 9q1 14 17 26c-10 0-18-11-21-19zm35 0q-2 14-18 26c11 0 19-11 21-19Z" fill="#83c1be"/>
      <path d="M125 7h31" stroke="#eedcb8" stroke-width="3"/>
      <path d="M118 45q-2 27-3 65m46-65 6 68m-45-66 1 67m28-67 4 68"
            stroke="#b3beb8" stroke-opacity=".7" fill="none" stroke-width="1.5"/>
      <path d="M117 47H164m-47 7h48m-48 7h49m-50 7h50m-50 7h51m-51 7h51m-52 7h53m-53 7h54"
            stroke="#343e57" stroke-opacity=".75" fill="none"/>
      <path d="M126 55h26m-27 14h30m-30 15h28m-27 14h32" stroke="#f0c483" stroke-dasharray="3 4" fill="none"/>
      <path d="M328 9q-50 4-89 24m-63 39q25-25 54-35" stroke="#e4a286" fill="none" stroke-width="3"/>
      <path d="M301 13q-38 7-61 20m-49 25q20-13 39-21" stroke="#fff0b5" fill="none" stroke-width="1.5"/>
      <path d="m236 19 3 11 13-5-8 10 11 7-13-3-5 13-2-12-13 5 9-10-8-7 11 3Z" fill="#ffd388"/>
      <circle cx="237" cy="35" r="4" fill="#fff8dc"/>
      <path d="m246 26 5-6m-23 5-4-5m31 27 6 4m-28-3-4 7" stroke="#ffd79d" stroke-width="1.5"/>
      <path d="M90 118h105m-94-5h16m53-1h28" stroke="#c99b79" stroke-opacity=".56" fill="none"/>
    """
    return Scene(("#302b4f", "#d39783"), background, subject)


def gate():
    stripes = "".join(path(f"M33 {13 + i * 2}l11 2 24-2v2l-24 2-11-2Z", "#c95c59")
                      for i in range(0, 7, 2))
    fence = "".join(path(f"M{x} 46l18 17m-18 0 18-17", "none", "#6b8486", .75)
                    for x in range(0, 244, 12))
    background = f"""
      <path d="M0 31q65 4 115-5t129 5v54H0Z" fill="#839997"/>
      <path d="M0 50q41-12 91-6 46-10 100-1l53-4v46H0Z" fill="#627e77"/>
      <path d="M0 62H244V85H0Z" fill="#91978b"/>
      <path d="M0 46H244M0 63H244M7 43v23m35-23v23m138-23v23m36-23v23"
            stroke="#475e65" stroke-width="2"/>
      {fence}
      <path d="M0 66H244" stroke="#c8b79b" stroke-width="3"/>
    """
    subject = f"""
      {gradient("brick", "#c89a73", "#855741")}
      <path d="M165 64V30h30v34m-26-41 11-12 17 12Z" fill="#535e62"/>
      <path d="M162 24l17-13 20 12v4h-37Z" fill="#364951"/>
      <path d="M168 28h7v9h-7zm10 0h8v9h-8zm11 0h5v9h-5z" fill="#b7cbd0"/>
      <path d="M176 41h4v23h-4zm11 0h3v23h-3z" fill="#c1a986"/>
      <path d="M31 10v51" stroke="#dad7c0" stroke-width="2"/>
      <path d="M33 11l11 2 24-2v14l-24 2-11-2Z" fill="#f5e4c9"/>
      {stripes}
      <path d="M33 11l12 2v7l-12-2Z" fill="#344c6a"/>
      <path d="M35 13l7 1m-7 2 7 1" stroke="#e9e8d3" stroke-width="1" stroke-dasharray="1 1"/>
      <path d="M15 50h143v20H15ZM19 29h16v35H19Zm119 0h16v35h-16Z" fill="url(#@brick)"/>
      <path d="M19 34h16m-16 5h16m-16 7h16m-16 7h16m103-19h16m-16 5h16m-16 7h16"
            stroke="#f0bf91" stroke-opacity=".6"/>
      <path d="M26 37h122v22H26Z" fill="#233e4a" stroke="#ddd2aa" stroke-width="2"/>
      <path d="M38 54V42h7m-7 5h6m5-3 2-2h3l2 2v8l-2 2h-3l-2-2Zm12 10V42h6l2 2v3l-2 2h-6m5 0 4 5m3-12h8m-4 0v12
               m12 0V42m8 12V42m-8 6h8m4-4 2-2h3l2 2v8l-2 2h-3l-2-2Zm11 0 2-2h3l2 2v8l-2 2h-3l-2-2Zm12-2h4l4 3v6l-4 3h-4Z"
            fill="none" stroke="#f3e2ae" stroke-width="1.5" stroke-linejoin="round"/>
    """
    return Scene(("#678697", "#dfc8a3"), background, subject)


def tunnel():
    background = """
      <path d="M0 29 22 11 51 8l26-9 51 12 21-4 40 19 55 7v52H0Z" fill="#68786a"/>
      <path d="M0 24 48 16 76 1 88 21l49-6 34 20 73 6v44H0Z" fill="#515d58"/>
      <path d="M0 42 41 26l29 3 43 19 28-11 42 9 61 3v36H0Z" fill="#45544f"/>
      <path d="M0 59l62-13 86 6 96 6v27H0Z" fill="#6c7265"/>
      <path d="M26 85 92 50l31 0 97 35Z" fill="#414c56"/>
      <path d="M76 85l32-28m59 28-45-28" stroke="#e7c785" stroke-width="2"
            stroke-dasharray="10 5" fill="none"/>
    """
    subject = f"""
      {gradient("stone", "#aeb5aa", "#515b58")}
      <path d="M39 63V43c0-23 18-34 46-34h32c24 0 42 13 42 34v20Z" fill="url(#@stone)" stroke="#aab3a2" stroke-width="2"/>
      <path d="M49 64V43c0-17 15-29 36-29h31c19 0 34 11 34 29v21Z" fill="#24262a"/>
      <path d="M41 42q5-30 44-30h30q36 0 41 28M44 53h5m101 0h6M55 26l-5-5m18-3-3-5m73 9 4-6"
            fill="none" stroke="#cfccad" stroke-width="1"/>
      <ellipse cx="100" cy="46" rx="48" ry="22" fill="url(#@amber)"/>
      <path d="M68 55q-4-7 2-16 1 12 7 7 4-3 6-14 4 4 5 11 5 4 6-4 10 12 6 16Z" fill="#ec7842"/>
      <path d="M72 54q6-2 9-11 2 7 6 6l5-5 4 10Z" fill="#ffdc86"/>
      <path d="M89 39Q77 31 89 25 80 19 93 16 88 9 103 7 108-3 121 1q8-6 21 0 17-1 21 6 14 0 17 9-7 9-24 7-4 7-17 4-8 8-29 8l-8 8Z"
            fill="#292a36"/>
      <path d="M96 28q8-8 19-5 7-8 18-6 10-7 25-4-3-6-16-5-6-7-20-2-9-3-14 6-10-1-14 8Z"
            fill="#4e4a51"/>
      <path d="M106 52l26-6 15 6v13l-38 2-4-4Z" fill="#9d503f" stroke="#312e38"/>
      <path d="M107 51l25-6 15 6-24 5Z" fill="#ded3b0"/>
      <path d="M109 53l14 2v7l-14-2Zm16 2 19-4v6l-19 4Z" fill="#87b0b0"/>
      <path d="M127 55v6m6-8v7m6-8v6" stroke="#474954"/>
      <path d="M110 63h4m7 1h3" stroke="#fff0a9" stroke-width="2"/>
      <path d="M110 67v2m30-5v3" stroke="#1f2830" stroke-width="4"/>
    """
    return Scene(("#727c72", "#9a9a81"), background, subject)


def water_cannon():
    background = """
      <path d="M0 24q68 4 115-2t129 4v13H0Z" fill="#bfdad5"/>
      <path d="M0 36q86-4 128 0t116-1v50H0Z" fill="#468394"/>
      <path d="M0 52q76-6 132 0t112 0v33H0Z" fill="#306778"/>
      <path d="M4 43h64m17 0h34m13 5h44m-11-8h43m-8 15h35M4 72h38m33 5h53m33-5h72"
            stroke="#a6d4cc" stroke-opacity=".68" stroke-width="1.6" fill="none"/>
    """
    subject = f"""
      {gradient("hull", "#fff4dc", "#bccdca")}
      <path d="M5 61q46-10 105-2l41-2-16 12-79 4Z" fill="#a8d9d7"/>
      <path d="M12 57 119 48l28 1-16 13-24 4H31Z" fill="url(#@hull)" stroke="#314e5c" stroke-width="1.5"/>
      <path d="M83 52l13-1-15 14H68Z" fill="#c64440"/>
      <path d="m93 51 4-1-13 15h-5Z" fill="#365b76"/>
      <path d="M35 47V37h22V25h33v8h16l7 16-77 8Z" fill="#d9e3d8" stroke="#4e6d73"/>
      <path d="M62 28H88v8H62ZM40 39H58v5H40Zm58-3h5l4 7h-9Z" fill="#305369"/>
      <path d="M66 29v6m6-6v6m7-6v6m7-6v6" stroke="#9fbcbb"/>
      <path d="M74 25V10m-6 8h19m-13-6 11-7m-5 16 9 5" stroke="#284b61" fill="none" stroke-width="1.5"/>
      <path d="M76 10h13v7H76Z" fill="#bd463e"/>
      <path d="m79 11 1 2 2 1h-3l-1 2v-3Z" fill="#ffd171"/>
      <path d="M42 47h22m39-1 19-2m-18-9 7 2 4-3" stroke="#5c7576" fill="none" stroke-width="2"/>
      <g transform="translate(0 -13)">
        <path d="M153 56l59-1 21-5-10 13-48 4Z" fill="#b6d9d3"/>
        <path d="M156 54 224 47l9 2-13 12-52 3Z" fill="#788893" stroke="#2c4f61"/>
        <path d="M175 52v-8h9v-6h16l8 8 12 2Z" fill="#a9b8b5" stroke="#506c75"/>
        <path d="M188 41h10l5 4h-15Zm-13 11 8-1-6 11-8 1Z" fill="#3c6279"/>
        <path d="M192 38v-8m1 1h9v4h-9" stroke="#344b5a" fill="none" stroke-width="1.4"/>
      </g>
      <path d="M116 34Q157-10 187 32" stroke="#7ebfc9" stroke-width="8" fill="none" opacity=".75"/>
      <path d="M116 34Q158-9 187 32" stroke="#e1f7ef" stroke-width="4.2" fill="none"/>
      <path d="M119 36Q160-5 190 33M178 36l-6-8m16 15 7-15m-1 13 13-7m-30 8-10-4"
            stroke="#e1f7ef" stroke-width="1.5" fill="none"/>
    """
    return Scene(("#79a9b1", "#c0e0d4"), background, subject)


def tanker():
    background = """
      <path d="M0 30q47-4 95 2t149-2v19H0Z" fill="#b1bdb2"/>
      <path d="M0 43q70-3 127 1t117-3v38H0Z" fill="#45727e"/>
      <path d="M0 60q68-5 125 0t119-2v21H0Z" fill="#2d596b"/>
      <path d="M4 49h33m38 0h36m55 0h64M0 70h41m26 4h31m73-2h39m4-15h30M120 78h47"
            stroke="#95b9b9" stroke-width="1.5" opacity=".75" fill="none"/>
    """
    subject = f"""
      {gradient("hull", "#334756", "#172936")}
      <path d="M28 65q67 4 194-4l11 2-37 8q-102 5-168-2Z" fill="#b6d2ca" opacity=".8"/>
      <path d="M24 51h174l25-6-8 12q-6 8-26 10H48q-16 0-24-16Z"
            fill="url(#@hull)" stroke="#263844" stroke-width="1.5"/>
      <path d="M33 60h176l-7 4-14 3H49q-10 0-16-7Z" fill="#a84e3c"/>
      <path d="M25 50h167l24-5h8l-5 4-25 7H29Z" fill="#d47e54"/>
      <path d="M44 49V33h9v-8h25v8h10v16Z" fill="#efe3cb" stroke="#546468"/>
      <path d="M55 28h21v5H55ZM49 37h35v4H49Z" fill="#345466"/>
      <path d="M60 29v4m6-4v4m5-4v4m-13 5v3m7-3v3m8-3v3" stroke="#abc2ba"/>
      <path d="M49 33v-13h-9v16Z" fill="#a44d3d" stroke="#853f36"/>
      <path d="M40 21h9v4h-9Z" fill="#303a43"/>
      <path d="M67 24V11m-7 7h14m-7-5 7 2m115 31v-9m-4 4h8" stroke="#283f4d" stroke-width="1.5"
            fill="none"/>
      <path d="M93 49v-4h42v4m-38-4v-4h46v5h36v3m-62-9v10m54-5v5m-43-7v4"
            stroke="#e2bc87" stroke-width="1.7" fill="none"/>
      <path d="M146 46q-2-7 6-12-10-6-7-12 4-7 13-6 7-9 20-5 9 2 16 10 16 0 23 5
               10 7-4 12-17 4-31-2-14-1-20 10Z" fill="#666d74" opacity=".86"/>
      <path d="M148 37q2-7 15-10-5-3 0-7 12-6 23 2 11 0 18 6-10 5-22 2-16-2-25 9Z"
            fill="#a1a7a8" opacity=".8"/>
      <path d="M91 8q35 12 61 30" stroke="#ed9a69" stroke-width="3.8" fill="none" stroke-linecap="round"/>
      <path d="M102 12q26 9 48 25" stroke="#fff1bb" stroke-width="1.7" fill="none" stroke-linecap="round"/>
      <path d="m151 34 3 5 6 1-5 4 4 3-8-1-6 2 2-5-5-2 7-1Z" fill="#ffcc79"/>
      <path d="m152 38 1 3 3 1-4 2-3-2Z" fill="#fff6d4"/>
    """
    return Scene(("#75919a", "#c7c8b0"), background, subject)


def bitcoin():
    background = """
      <path d="M0 9H244M0 24H244M0 39H244M0 54H244M0 69H244M20 0V85M48 0V85M76 0V85M104 0V85M132 0V85M160 0V85M188 0V85M216 0V85"
            stroke="#526077" stroke-opacity=".52"/>
      <path d="M0 46 24 38 45 43 62 30 83 38 112 22 138 31 156 23 174 27 203 30 220 23 244 29"
            fill="none" stroke="#427d79" stroke-width="1.4"/>
      <path d="M0 62 31 47 59 55 83 50 107 56 130 40 158 52 185 35 216 42 244 44"
            fill="none" stroke="#69576a" stroke-width="1.4"/>
    """
    subject = f"""
      {gradient("metal", "#fff4b2", "#e9ac43", "#d18034", "#f3c969", axis='x2=".68" y2="1"')}
      <path d="m130 24 18 7 16 13 13-4 19 25" fill="none" stroke="#f1665e" stroke-width="4"
            stroke-linejoin="round"/>
      <path d="m196 65 15-12 8 2 12-15m-10 4 10-4-2 11" fill="none" stroke="#81d2ac" stroke-width="4"
            stroke-linecap="round" stroke-linejoin="round"/>
      <ellipse cx="92" cy="36" rx="37" ry="31" fill="#7d4627" stroke="#2c2935" stroke-width="2"/>
      <path d="M57 44q11 30 58 14m-55-8q10 18 33 16" fill="none" stroke="#cf8438" stroke-width="2"/>
      <circle cx="88" cy="33" r="31" fill="url(#@metal)" stroke="#f5d16b" stroke-width="2.4"/>
      <circle cx="88" cy="33" r="26.5" fill="none" stroke="#965526" stroke-width="1.2"/>
      <circle cx="88" cy="33" r="24" fill="none" stroke="#ffedaf" stroke-width="1.5" stroke-dasharray="1.5 3"/>
      <g transform="rotate(9 88 33)" fill="none" stroke-linejoin="round">
        <path d="M78 19h14c10 0 12 14 2 14H80m12 0c15 0 14 15 1 15H77m5-29v29m3-35v6m8-6v6m-8 29v6m8-6v6"
              stroke="#fff0a5" stroke-width="4" transform="translate(1 1)"/>
        <path d="M78 19h14c10 0 12 14 2 14H80m12 0c15 0 14 15 1 15H77m5-29v29m3-35v6m8-6v6m-8 29v6m8-6v6"
              stroke="#774323" stroke-width="3.8"/>
      </g>
      <path d="m70 11 4-4m-9 10 3-3m44 33-4 4" stroke="#fff7c7" stroke-width="2" stroke-linecap="round"/>
    """
    return Scene(("#26304b", "#46566a"), background, subject)


def podium():
    stage = """
      <path d="M0 0H244V68H0Z" fill="#222c4a"/>
      <path d="M4 0h6v64H4ZM147 0h8v64h-8ZM224 0h8v64h-8Z" fill="#464873"/>
      <path d="M0 65h244v14H0Z" fill="#342e49"/>
      <path d="M0 69h244m-244 6h244" stroke="#a18a9b" stroke-width="1.5"/>
    """
    subject = f"""
      {gradient("screen", "#1e3764", "#405c91", "#8076ad", axis='x2="1" y2="1"')}
      <path d="M13 19h136v44H13Z" fill="#172439" stroke="#b3a2c2" stroke-width="2"/>
      <path d="M17 23h128v36H17Z" fill="url(#@screen)"/>
      <path d="M24 53q28-31 59-16t54 8M22 47q27-23 56-17t59 8M61 53h68m-45 3h34"
            fill="none" stroke="#b0bbec" stroke-opacity=".55" stroke-width="1.4"/>
      <path d="M21 29h109v21H21Z" fill="#802847" stroke="#b96a81"/>
      <text font-size="16.5" font-weight="bold" fill="#fff2de"><tspan x="24" y="45">DOHA FORUM</tspan></text>
      <path d="M157 54q4-15 15-17h13q13 4 15 17Z" fill="#6b344f" stroke="#211f3c" stroke-width="1.5"/>
      <path d="m174 35 4 6 6-5 3 7-8 9-9-10Z" fill="#edd5c5"/>
      <ellipse cx="180" cy="29" rx="8" ry="10" fill="#e5b8a0"/>
      <path d="M171 29q-2-11 8-12 9 0 10 10l-5-5-7 2-3 7-2 5Z" fill="#524047"/>
      <path d="m151 50 12-6h38l9 6-4 6h-51Z" fill="#dbc3a7"/>
      <path d="M153 52h54l-4 22h-46Z" fill="#364466" stroke="#222a45" stroke-width="1.5"/>
      <path d="M164 49V39l-9-6m42 16V38l9-5" fill="none" stroke="#1a223b" stroke-width="2.2"/>
      <path d="m152 32 5 3m47 0 5-3" stroke="#ece8ec" stroke-width="3.4" stroke-linecap="round"/>
      <path d="m180 58 4 4-4 4-4-4Z" fill="#edd5c5"/>
    """
    return Scene(("#252d53", "#50547b"), stage, subject)


def mine():
    hills = """
      <ellipse cx="177" cy="20" rx="98" ry="51" fill="url(#@amber)"/>
      <path d="M0 42 38 15l28 15 20-11 36 18 35-21 27 13 23-8 37 21v43H0Z" fill="#b08573"/>
      <path d="M0 42 31 27l15 9 21-5 36 14 41-3 34-9 16 5 18-7 32 19v35H0Z" fill="#a17d66"/>
      <path d="m37 17 15 16-21-7-18 7Zm122 0 20 12-29-2-14 8Z" fill="#dec09c"/>
      <path d="M0 53l74-10 45 9 69-7 56 9v31H0Z" fill="#c5a27d"/>
      <path d="M0 58l54 2 44-4 75 8 71-11v32H0Z" fill="#d2af81"/>
      <path d="M152 60l-13 7m61-14-12 5M0 69l33-5m2 2 21-4" stroke="#f0d2a2" stroke-width="2"/>
    """
    braces = "".join(path(f"M{x} {25 + i * 3}l13 11 4-7", "none", "#625552", 1.8)
                     for i, x in enumerate(range(96, 168, 12)))
    subject = f"""
      <path d="M88 23l94 24-4 13L84 34Z" fill="#827472" stroke="#413f42" stroke-width="2"/>
      <path d="M89 25l94 23-5 3-92-23Z" fill="#e4c498"/>
      {braces}
      <path d="M141 44v20m5-19 13 19m17-12v12" stroke="#605351" stroke-width="3"/>
      <path d="M48 65 65 12h30l16 53h-8L89 21H71L56 65Z" fill="#354650" stroke="#c09877" stroke-width="1.3"/>
      <path d="M59 62 93 32 66 26l33 24-39 6 37-15-32-5 41 27"
            stroke="#536773" stroke-width="3" fill="none"/>
      <path d="M52 65 67 19m26 2 14 43M62 40h37M58 54h47" stroke="#f2c58f" stroke-width="1.4" fill="none"/>
      <path d="M63 12h36v10H63Zm8-6h21l7 6H63Z" fill="#415363" stroke="#302f3c"/>
      <path d="M70 15h24m-20 2v3m7-3v3m8-3v3" stroke="#e9c693" stroke-width="1.4"/>
      <path d="M82 23v37" stroke="#303f48" stroke-width="1.8"/>
      <g transform="translate(0 4)">
        <path d="M13 55l8-7h21l7 4 10 1-3 7H18Z" fill="#6d765d" stroke="#3e463d" stroke-width="1.2"/>
        <path d="m22 48 5-6h13l8 7-6 4H22Z" fill="#889275"/>
        <path d="M28 44h11l3 3H27Z" fill="#354c54"/>
        <path d="M36 42v-7m-14 20h12m14 0h8" stroke="#3e463d"/>
        <circle cx="24" cy="60" r="4" fill="#37373a"/><circle cx="47" cy="60" r="4" fill="#37373a"/>
        <path d="M22 60h4m19 0h4" stroke="#b8ad8b" stroke-width="1.5"/>
      </g>
    """
    return Scene(("#ab796e", "#f0c994"), hills, subject)


def guayaquil():
    background = """
      <path d="M0 41V23h24v10h19V18h20v20h21V28h32v13h43V23h27v17h20V27h38v52H0Z" fill="#637e95"/>
      <path d="M0 54q63-12 121-4 63-5 123-1v30H0Z" fill="#456f86"/>
    """
    subject = """
      <path d="M27 60V39l25-15 31 14v24z" fill="#c09c82"/>
      <path d="m20 39 30-21 38 20-12 6-25-14-24 16z" fill="#845c68"/>
      <path d="M87 65V34l37-23 41 21v32z" fill="#eac499"/>
      <path d="m124 14 41 18v32h-35Z" fill="#ac8e89"/>
      <path d="m79 35 44-28 51 26-12 6-38-22-37 26Z" fill="#704d66"/>
      <path d="M38 43h10v19H38zm22-1h12v20H60zm39-5h12v21H99zm38-1h15v18h-15zm-22 10h12v18h-12z" fill="#53627b"/>
      <path d="M0 58q44-10 76-2l31 5 78-11 59 4v25H0Z" fill="#6b9aac"/>
      <path d="m0 71 91-8-18 9-73 4zm99 0 37-5 51 2-53 11-37-2zm77-11 46-7 22 5-14 5z" fill="#a8bcc1"/>
      <path d="m19 18-8 14m42-12-9 17m49-24-8 15m76-16-8 14m57-9-9 17m35-11-8 15"
            stroke="#bfced0" stroke-width="2" opacity=".8"/>
    """
    return Scene(("#3b5477", "#b6b5a7"), background, subject)


def tent(color, light, dark):
    return f"""
      <path d="M-5 60 34 8 75 12 107 57 67 62Z" fill="{color}" stroke="#6e8790" stroke-width="1.3"/>
      <path d="M-5 60 34 8l33 54Z" fill="{light}"/>
      <path d="M34 9l33 53 40-5-36-14Z" fill="#a9b7b5" fill-opacity=".46"/>
      <path d="M11 60 34 22l21 39Z" fill="{dark}" stroke="#bec3b4" stroke-width="1.2"/>
      <path d="M34 23v38m-1-51 34 51M5 53l-12 13m69-14 9 14m33-12 10 9" stroke="#71868a" fill="none"/>
      <path d="M5 61h23m13 2h26m-41 4h53" stroke="#c1d9d6" stroke-opacity=".76" stroke-width="1.4"/>
    """


def tents():
    rain = "".join(path(f"M{x} {y}l-8 15", "none", "#bdd6d7", .9)
                   for x, y in ((3, 0), (15, 21), (36, 1), (58, 7), (78, 1), (101, 14), (116, 3),
                                (132, 30), (148, 9), (165, 15), (186, 3), (201, 13), (222, 4), (238, 12),
                                (234, 32), (222, 46), (112, 49), (15, 46), (47, 37)))
    background = """
      <path d="M0 6q43 0 87 13 41-12 93-7l64 10v20H0Z" fill="#6c8192"/>
      <path d="M0 29q53-8 127 0 43 6 117-3v59H0Z" fill="#426f80"/>
      <path d="M0 42h85m93-4h61m-134 3h31M0 57h244M0 70h244" stroke="#7fa3aa" stroke-opacity=".6"/>
    """
    rows = "".join(place(x, y, s, tent("#b9c2bf", "#d6d7c8", "#596d79"))
                   for x, y, s in ((3, 29, .45), (108, 20, .55), (150, 22, .58), (197, 26, .52)))
    subject = f"""
      {rows}
      {place(112, 18, .74, tent("#c6d1ca", "#e6e4d6", "#435d6c"))}
      {place(33, -5, 1.05, tent("#d4dbd0", "#f5eee0", "#314955"))}
      <path d="M27 60l37 1m23 1 49 1M7 64h32m99-6 22-1m-43 10h40m38-4h33"
            stroke="#accccd" stroke-width="1.7" fill="none"/>
      <g opacity=".61">{rain}</g>
    """
    return Scene(("#425d78", "#92a6a7"), background, subject)


def traveler(jacket, trousers, bundle):
    return f"""
      <path d="M14 41l4 8-3 11-6 4H5v-3l4-4 1-9-4-7Zm5 1 7 7 6 9-1 5-7 1-1-2 4-2-8-9-5-5Z"
            fill="{trousers}" stroke="#293842" stroke-width="1.2"/>
      <path d="M11 16q-3-3-2-8 1-7 8-7 7 2 7 8l-4 9-1 4 6 6-3 17-19-2 2-17Z"
            fill="{jacket}" stroke="#283942" stroke-width="1.2"/>
      <path d="M10 8q2-8 9-6l5 4-3 8-3-1 1-4Z" fill="#402f35"/>
      <path d="M14 12l6-2-2 7-4 2Z" fill="#ae7959"/>
      <path d="M7 22q-7-5-13-2l-4 8 1 12q9 7 19 0l2-13Z" fill="{bundle}" stroke="#584547" stroke-width="1.2"/>
      <path d="m-5 20-2 22m9-21-2 23m5-22 9 14" fill="none" stroke="#e6c78e" stroke-width="1.5"/>
      <path d="M20 24l5 10 8 1-1 4-11-1-5-10" fill="{jacket}" stroke="#3a4647" stroke-width="1.2"/>
      <path d="M32 35l5 1-1 4-4-1Z" fill="#ae7959"/>
      <path d="M8 44l12 2" stroke="#d8b590" stroke-opacity=".6" stroke-width="1.2"/>
    """


def road():
    background = """
      <path d="M0 32 32 15l29 6 24-13 32 13 39 1 35-12 53 13v56H0Z" fill="#758c76"/>
      <path d="M0 41 28 26l36 3 29-7 52 14 99-13v56H0Z" fill="#527465"/>
      <path d="M128 37q64-9 116-7v38l-98-11Z" fill="#74a6ad"/>
      <path d="M162 37h30m-49 5h53m3 10h45m-64 5h58" stroke="#d0dfca" stroke-width="1.6" fill="none"/>
      <path d="M0 76q56-26 103-25t74-8l26 2-50 18-55 16H0Z" fill="#dab586"/>
      <path d="M32 79q51-14 82-18l47-11m-6 11 32-12" stroke="#f0cc9a" stroke-width="2.3" fill="none"/>
      <path d="M244 63q-23-8-56-9l-33 9-34 16h123Z" fill="#446754"/>
    """
    people = "".join(place(x, y, s, traveler(*colors)) for x, y, s, colors in (
        (150, 25, .36, ("#756386", "#314a52", "#d7a06e")), (125, 24, .46, ("#926657", "#3f4f59", "#dfbc84")),
        (97, 20, .59, ("#426278", "#354654", "#cd935e")), (63, 17, .74, ("#9d4c49", "#50566a", "#9b9c71")),
        (22, 6, 1.05, ("#437d78", "#3e4d60", "#bd884c"))))
    subject = f"""
      <path d="M172 49l-9 7m45-7-17 7" stroke="#614c3c" stroke-width="2.4"/>
      <path d="M179 41v23m49-23v23" stroke="#594333" stroke-width="3"/>
      <path d="M166 31h67l9 10-9 10h-67Z" fill="#365a58" stroke="#eee0b0" stroke-width="1.5"/>
      <text font-size="15.8" font-weight="bold" fill="#fff4d6"><tspan x="168" y="46">BURUNDI</tspan></text>
      {people}
    """
    return Scene(("#82a89b", "#efd5a0"), background, subject)


def convoy():
    trees = "".join(ellipse(x, 36, 10, 15, "#456955") for x in (10, 31, 55, 85, 110, 190, 219, 239))
    background = f"""
      <path d="M0 35 35 20l31 10 42-16 35 16 62-11 39 13v29H0Z" fill="#708d6b"/>
      {trees}
      <path d="M0 52H244V82H0Z" fill="#63706b"/>
      <path d="M0 66H244" stroke="#ddd3a8" stroke-dasharray="13 11" stroke-width="1.8"/>
    """
    car = """
      <path d="M1 20 9 11l15-7h37l13 10 18 4 2 14H0Z" fill="#304756" stroke="#202c39"/>
      <path d="m18 13 9-6h31l9 8H15Z" fill="#8aabae"/>
      <path d="M45 7v8M2 23h6m78 0h6" stroke="#e7d4a3" stroke-width="2"/>
      <circle cx="21" cy="32" r="6" fill="#202931"/><circle cx="73" cy="32" r="6" fill="#202931"/>
      <circle cx="21" cy="32" r="2.8" fill="#9bafb1"/><circle cx="73" cy="32" r="2.8" fill="#9bafb1"/>
    """
    return Scene(("#5b7d82", "#bed0a2"), background,
                 place(149, 33, .72, car) + place(41, 37, 1.18, car))


def pitch():
    stripes = "".join(rect(x, 0, 24.4, 74, "#538260") for x in (0, 48.8, 97.6, 146.4, 195.2))
    background = rect(0, 0, 244, 74, "#4a7857") + stripes
    markings = """
      <g fill="none" stroke="#e3e6c8" stroke-width="1.8">
        <path d="M9 7H235V67H9ZM122 7V67M9 23H42V51H9M235 23H202V51H235"/>
        <circle cx="122" cy="37" r="16"/>
      </g>
      <circle cx="122" cy="37" r="2" fill="#e3e6c8"/>
    """
    players = "".join(ellipse(x, y, 3.5, 3.5, color)
                      for x, y, color in ((76, 21, "#76bcf1"), (109, 42, "#76bcf1"), (156, 57, "#76bcf1"),
                                          (57, 53, "#f2a58d"), (137, 25, "#f2a58d"), (180, 39, "#f2a58d")))
    ball = ellipse(111, 49, 2.2, 2.2, "#fff9ec")
    return Scene(("#4a7857", "#4a7857"), background, markings + players + ball)


def race():
    background = """
      <path d="M0 0H244V74H0Z" fill="#384958"/>
      <path d="M0 19H244M0 61H244" stroke="#f7dec0" stroke-width="2"/>
      <path d="M0 25H244M0 55H244" stroke="#ab655f" stroke-width="3" stroke-dasharray="9 7"/>
      <path d="M84 29H114V45H84M143 36H173V52H143M189 29H219V45H189" fill="none" stroke="#92a2a3"/>
    """
    car = """
      <path d="M0 8 11 6l6-4h13l7 3 22 2v5l-22 2-7 3H17l-6-4L0 12Z" fill="#253748" stroke="#18232d"/>
      <path d="M5 8h18l6-4 10 3 16 2-16 1-10 4-6-3H5Z" fill="#cd6658"/>
      <path d="M38 8h18v3H38Z" fill="#f3ca74"/>
      <path d="M8 2h8v5H8Zm0 10h8v5H8ZM44 2h7v5h-7Zm0 10h7v5h-7Z" fill="#16252e"/>
    """
    return Scene(("#384958", "#384958"), background,
                 place(68, 28, 1.13, car) + place(142, 40, .68, car))


SCENES = {
    draw.__name__: draw() for draw in
    (dam, marbles, intercept, gate, tunnel, water_cannon, tanker, bitcoin, mine, podium,
     guayaquil, tents, road, convoy, pitch, race)
}

# Keep the original artwork coordinates and frame each subject for the shallower rows.
FRAMES = {
    "dam": (0, 8, 328, 117), "gate": (0, 6, 244, 65), "mine": (0, 4, 244, 64),
    "marbles": (0, 6, 328, 118), "intercept": (0, 0, 328, 112),
    "guayaquil": (0, 1, 244, 73), "road": (0, 2, 244, 70),
}


def illustration(name, x, y, width, height, seed):
    sky, background, subject = SCENES[name]
    frame_x, frame_y, w, h = FRAMES.get(name, (0, 0, 244, 73))
    prefix = f"scene-{name}"
    levels = "0 .09 .18 .27 .36 .45 .55 .64 .73 .82 .91 1"
    return f'''<svg id="{prefix}" x="{x}" y="{y}" width="{width}" height="{height}" overflow="hidden"
     viewBox="{frame_x} {frame_y} {w} {h}" preserveAspectRatio="none">
  <defs>
    <clipPath id="{prefix}-clip"><rect x="{frame_x}" y="{frame_y}" width="{w}" height="{h}"/></clipPath>
    {gradient("sky", *sky).replace("@", prefix + "-")}
    <radialGradient id="{prefix}-amber">
      <stop stop-color="#ffcf86" stop-opacity=".9"/><stop offset="1" stop-color="#f5a777" stop-opacity="0"/>
    </radialGradient>
    <filter id="{prefix}-paint" filterUnits="userSpaceOnUse" x="{frame_x - 5}" y="{frame_y - 5}" width="{w + 10}" height="{h + 10}"
            color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".034" numOctaves="3" seed="{seed}" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="2.2" xChannelSelector="R" yChannelSelector="G" result="warp"/>
      <feGaussianBlur in="warp" stdDeviation=".4" result="brush"/>
      <feDiffuseLighting in="noise" surfaceScale="1" diffuseConstant="1.03" lighting-color="#fff" result="relief">
        <feDistantLight azimuth="225" elevation="58"/>
      </feDiffuseLighting>
      <feComposite in="brush" in2="relief" operator="arithmetic" k1=".7" k2=".46" result="lit"/>
      <feComponentTransfer in="lit">
        <feFuncR type="discrete" tableValues="{levels}"/><feFuncG type="discrete" tableValues="{levels}"/>
        <feFuncB type="discrete" tableValues="{levels}"/>
      </feComponentTransfer>
    </filter>
  </defs>
  <g clip-path="url(#{prefix}-clip)">
    <g filter="url(#{prefix}-paint)">
      <rect x="{frame_x - 5}" y="{frame_y - 5}" width="{w + 10}" height="{h + 10}" fill="url(#{prefix}-sky)"/>
      {background.replace("@", prefix + "-")}
    </g>
    <g class="scene-subjects">{subject.replace("@", prefix + "-")}</g>
  </g>
</svg>'''
